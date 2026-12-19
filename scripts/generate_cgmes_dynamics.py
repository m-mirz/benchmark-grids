"""Writes the CGMES models of cgmes-dynamics/: kundur13/ and ieee14/, each as EQ, SSH, TP and DY.

Both are cases Dynawo has recorded curves for, under dynawo/. kundur13 is Kundur's Example 13.2
(SetPoint): a round rotor machine without controls, a transformer and two lines to an infinite bus,
which is an ExternalNetworkInjection here. Its data is below. ieee14 is read from the files in
dynawo/ieee14_fault. Their data is MPL-2.0; see PROVENANCE.md, which says what CGMES states otherwise.

    python3 scripts/generate_cgmes_dynamics.py
"""

import re
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cgmes-dynamics"
CIM = "http://iec.ch/TC57/CIM100#"
PROFILES = {
    "EQ": ["http://iec.ch/TC57/ns/CIM/CoreEquipment-EU/3.0"],
    "SSH": ["http://iec.ch/TC57/ns/CIM/SteadyStateHypothesis-EU/3.0"],
    "TP": ["http://iec.ch/TC57/ns/CIM/Topology-EU/3.0"],
    "DY": ["http://iec.ch/TC57/ns/CIM/Dynamics-EU/1.0"],
}


# s, where Dynawo's regulators act at once.
LAG = 0.001


class Ref(str):
    """An object referred to by its key, or an enumeration's value by its name."""


class Model:
    def __init__(self, name, frequency, s_base):
        self.name, self.s_base = name, s_base
        self.out = {p: [] for p in PROFILES}
        self.n_terminals = {}
        self.kv = {}
        self.voltage_levels = {}
        self.responses = set()
        self.add("EQ", "BaseFrequency", "frequency", frequency=frequency)
        self.add("EQ", "GeographicalRegion", "region", name="Region")
        self.add("EQ", "SubGeographicalRegion", "subregion", name="Subregion", Region=Ref("region"))

    def id(self, key):
        return str(uuid.uuid5(uuid.NAMESPACE_URL, f"gridoxide/{self.name}/{key}"))

    def add(self, profile, cls, key, about=False, **fields):
        """One object. A field is qualified with the class declaring it, or else with `cls`."""
        attribute = f'rdf:about="#_{self.id(key)}"' if about else f'rdf:ID="_{self.id(key)}"'
        lines = [f"  <cim:{cls} {attribute}>"]
        if not about:
            lines.append(f"    <cim:IdentifiedObject.mRID>{self.id(key)}</cim:IdentifiedObject.mRID>")
        for field, value in fields.items():
            field = "IdentifiedObject.name" if field == "name" else field.replace("__", ".")
            tag = field if "." in field else f"{cls}.{field}"
            if isinstance(value, Ref):
                target = CIM + value if re.fullmatch(r"[A-Z]\w+\.\w+", value) else f"#_{self.id(value)}"
                lines.append(f'    <cim:{tag} rdf:resource="{target}"/>')
            else:
                value = str(value).lower() if isinstance(value, bool) else value
                value = f"{value:.12g}" if isinstance(value, float) else value
                lines.append(f"    <cim:{tag}>{value}</cim:{tag}>")
        lines.append(f"  </cim:{cls}>")
        self.out[profile].append("\n".join(lines))

    def node(self, name, kv, substation):
        if kv not in self.kv.values():
            self.add("EQ", "BaseVoltage", f"base {kv}", name=f"{kv:g} kV", nominalVoltage=float(kv))
        if substation not in self.voltage_levels.values():
            self.add("EQ", "Substation", substation, name=substation, Region=Ref("subregion"))
        self.kv[name], self.voltage_levels[name] = kv, substation
        self.add("EQ", "VoltageLevel", f"level {name}", name=name,
                 Substation=Ref(substation), BaseVoltage=Ref(f"base {kv}"))
        self.add("EQ", "ConnectivityNode", f"connectivity {name}", name=name,
                 ConnectivityNodeContainer=Ref(f"level {name}"))
        self.add("TP", "ConnectivityNode", f"connectivity {name}", about=True,
                 TopologicalNode=Ref(f"node {name}"))
        self.add("TP", "TopologicalNode", f"node {name}", name=name,
                 BaseVoltage=Ref(f"base {kv}"), ConnectivityNodeContainer=Ref(f"level {name}"))

    def terminals(self, key, *nodes):
        for i, node in enumerate(nodes, 1):
            t = f"terminal {key} {i}"
            self.add("EQ", "Terminal", t, name=f"{key} {i}",
                     ACDCTerminal__sequenceNumber=i, ConductingEquipment=Ref(key),
                     ConnectivityNode=Ref(f"connectivity {node}"))
            self.add("SSH", "Terminal", t, about=True, ACDCTerminal__connected=True)
            self.add("TP", "Terminal", t, about=True, TopologicalNode=Ref(f"node {node}"))

    def line(self, name, a, b, r, x, bch):
        z = self.kv[a] ** 2 / self.s_base
        self.add("EQ", "Line", f"route {name}", name=name, Region=Ref("subregion"))
        self.add("EQ", "ACLineSegment", name, name=name, r=r * z, x=x * z, bch=bch / z, gch=0.0,
                 Conductor__length=1.0, Equipment__EquipmentContainer=Ref(f"route {name}"),
                 ConductingEquipment__BaseVoltage=Ref(f"base {self.kv[a]}"))
        self.terminals(name, a, b)
        self.add("SSH", "ACLineSegment", name, about=True, Equipment__inService=True)

    def transformer(self, name, ends, x, rated_mva, of_unit=False):
        """`ends` are (node, rated kV), the high voltage first; `x` is in ohms at that end, where
        CGMES has the whole impedance."""
        self.add("EQ", "PowerTransformer", name, name=name, isPartOfGeneratorUnit=of_unit,
                 Equipment__EquipmentContainer=Ref(self.voltage_levels[ends[0][0]]))
        self.terminals(name, *(node for node, _ in ends))
        self.add("SSH", "PowerTransformer", name, about=True, Equipment__inService=True)
        for i, (node, kv) in enumerate(ends, 1):
            self.add("EQ", "PowerTransformerEnd", f"end {name} {i}", name=f"{name} {i}",
                     TransformerEnd__endNumber=i, TransformerEnd__Terminal=Ref(f"terminal {name} {i}"),
                     TransformerEnd__BaseVoltage=Ref(f"base {self.kv[node]}"),
                     PowerTransformer=Ref(name), ratedU=float(kv), ratedS=float(rated_mva), r=0.0,
                     x=x if i == 1 else 0.0, b=0.0, g=0.0,
                     connectionKind=Ref("WindingConnection.Yn" if i == 1 else "WindingConnection.D"))

    def step_up(self, name, high, low, x, rated_mva):
        """A unit's transformer, `x` in per unit of `rated_mva`."""
        # A machine can have the higher voltage of the two.
        ends = sorted(((node, self.kv[node]) for node in (high, low)), key=lambda end: -end[1])
        self.transformer(name, ends, x * ends[0][1]**2 / rated_mva, rated_mva, True)

    def shunt(self, name, node, b):
        """`b` in siemens, above zero for a capacitor."""
        self.add("EQ", "LinearShuntCompensator", name, name=name,
                 Equipment__EquipmentContainer=Ref(f"level {node}"), ShuntCompensator__grounded=False,
                 ShuntCompensator__maximumSections=1, ShuntCompensator__normalSections=1,
                 ShuntCompensator__nomU=float(self.kv[node]), bPerSection=b, gPerSection=0.0)
        self.terminals(name, node)
        self.add("SSH", "LinearShuntCompensator", name, about=True, Equipment__inService=True,
                 RegulatingCondEq__controlEnabled=False, ShuntCompensator__sections=1)

    def load_response(self, name, alpha, beta):
        self.add("EQ", "LoadResponseCharacteristic", name, name=name, exponentModel=True,
                 pVoltageExponent=alpha, qVoltageExponent=beta, pFrequencyExponent=0.0, qFrequencyExponent=0.0)

    def load(self, name, node, p, q, response):
        self.add("EQ", "EnergyConsumer", name, name=name, LoadResponse=Ref(response),
                 Equipment__EquipmentContainer=Ref(f"level {node}"))
        self.terminals(name, node)
        self.add("SSH", "EnergyConsumer", name, about=True, Equipment__inService=True, p=p, q=q)

    def held(self, name, node, v):
        """The control that holds `node` at `v` per unit, and the fields that join it."""
        self.add("EQ", "RegulatingControl", f"control {name}", name=f"{name} voltage",
                 mode=Ref("RegulatingControlModeKind.voltage"), Terminal=Ref(f"terminal {name} 1"))
        self.add("SSH", "RegulatingControl", f"control {name}", about=True, discrete=False,
                 enabled=True, targetValue=v * self.kv[node],
                 targetValueUnitMultiplier=Ref("UnitMultiplier.k"))

    def machine(self, name, node, mva, p, v, priority, slack=True, q=(-9999.0, 9999.0), **rating):
        self.add("EQ", "ThermalGeneratingUnit", f"unit {name}", name=f"{name} unit",
                 Equipment__EquipmentContainer=Ref(self.voltage_levels[node]),
                 GeneratingUnit__minOperatingP=0.0, GeneratingUnit__maxOperatingP=float(mva),
                 GeneratingUnit__initialP=p)
        self.add("SSH", "ThermalGeneratingUnit", f"unit {name}", about=True,
                 Equipment__inService=True, GeneratingUnit__normalPF=float(slack))
        self.add("EQ", "SynchronousMachine", name, name=name,
                 Equipment__EquipmentContainer=Ref(f"level {node}"),
                 RegulatingCondEq__RegulatingControl=Ref(f"control {name}"),
                 RotatingMachine__GeneratingUnit=Ref(f"unit {name}"),
                 RotatingMachine__ratedS=float(mva), RotatingMachine__ratedU=float(self.kv[node]),
                 minQ=q[0], maxQ=q[1], type=Ref("SynchronousMachineKind.generator"), **rating)
        self.terminals(name, node)
        self.held(name, node, v)
        self.add("SSH", "SynchronousMachine", name, about=True, Equipment__inService=True,
                 RegulatingCondEq__controlEnabled=True, RotatingMachine__p=-p, RotatingMachine__q=0.0,
                 operatingMode=Ref("SynchronousMachineOperatingMode.generator"),
                 referencePriority=priority)

    def infinite_bus(self, name, node, v):
        self.add("EQ", "ExternalNetworkInjection", name, name=name,
                 Equipment__EquipmentContainer=Ref(f"level {node}"),
                 RegulatingCondEq__RegulatingControl=Ref(f"control {name}"), governorSCD=0.0,
                 minP=-99999.0, maxP=99999.0, minQ=-99999.0, maxQ=99999.0)
        self.terminals(name, node)
        self.held(name, node, v)
        self.add("SSH", "ExternalNetworkInjection", name, about=True, Equipment__inService=True,
                 RegulatingCondEq__controlEnabled=True, p=0.0, q=0.0, referencePriority=1)

    def detailed(self, name, rotor, h, ra, xl, saturation, **of_rotor):
        """`saturation` is an axis's factors at 1.0 and 1.2 per unit, for d and then for q. Salient
        poles have none for q in CGMES."""
        (s1, s12), *q = saturation
        axis_q = {f"SynchronousMachineDetailed__saturationFactor{k}": v
                  for pair in q for k, v in zip(("QAxis", "120QAxis"), pair)}
        self.add("DY", "SynchronousMachineTimeConstantReactance", f"dynamics {name}", name=name,
                 DynamicsFunctionBlock__enabled=True,
                 SynchronousMachineDynamics__SynchronousMachine=Ref(name),
                 RotatingMachineDynamics__inertia=h, RotatingMachineDynamics__damping=0.0,
                 RotatingMachineDynamics__statorResistance=ra,
                 RotatingMachineDynamics__statorLeakageReactance=xl,
                 RotatingMachineDynamics__saturationFactor=s1,
                 RotatingMachineDynamics__saturationFactor120=s12, **axis_q,
                 SynchronousMachineDetailed__efdBaseRatio=1.0,
                 SynchronousMachineDetailed__ifdBaseType=Ref("IfdBaseKind.ifag"),
                 rotorType=Ref(f"RotorKind.{rotor}"), modelType=Ref("SynchronousMachineModelKind.subtransient"),
                 ks=0.0, tc=0.0, **of_rotor)

    def regulators(self, name, gain, efd, droop, power, mw_base):
        """A proportional voltage regulator and governor. CGMES has neither, and requires the time
        constants of the nearest ones above zero: each is a lag of 1 ms here."""
        self.add("DY", "ExcSEXS", f"exciter {name}", name=f"{name} exciter",
                 DynamicsFunctionBlock__enabled=True,
                 ExcitationSystemDynamics__SynchronousMachineDynamics=Ref(f"dynamics {name}"),
                 k=gain, tatb=1.0, tb=1.0, te=LAG, kc=0.08, tc=0.0,
                 emin=efd[0], emax=efd[1], efdmin=efd[0], efdmax=efd[1])
        self.add("DY", "GovSteam0", f"governor {name}", name=f"{name} governor",
                 DynamicsFunctionBlock__enabled=True,
                 TurbineGovernorDynamics__SynchronousMachineDynamics=Ref(f"dynamics {name}"),
                 mwbase=mw_base, r=droop, t1=LAG, t2=1.0, t3=1.0, dt=0.0, vmin=power[0], vmax=power[1])

    def write(self):
        folder = OUT / self.name
        folder.mkdir(exist_ok=True)
        for profile, objects in self.out.items():
            depends = {"EQ": [], "TP": ["SSH"]}.get(profile, ["EQ"])
            lines = [
                '<?xml version="1.0" encoding="UTF-8"?>',
                f'<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:cim="{CIM}" '
                'xmlns:md="http://iec.ch/TC57/61970-552/ModelDescription/1#">',
                f'  <md:FullModel rdf:about="urn:uuid:{self.id("model " + profile)}">',
                "    <md:Model.created>2026-12-18T00:00:00Z</md:Model.created>",
                "    <md:Model.scenarioTime>2026-12-18T00:00:00Z</md:Model.scenarioTime>",
                f"    <md:Model.description>{self.name}, a test grid for dynamics</md:Model.description>",
                "    <md:Model.version>1</md:Model.version>",
                "    <md:Model.modelingAuthoritySet>https://github.com/m-mirz/gridoxide</md:Model.modelingAuthoritySet>",
                *(f"    <md:Model.profile>{uri}</md:Model.profile>" for uri in PROFILES[profile]),
                *(f'    <md:Model.DependentOn rdf:resource="urn:uuid:{self.id("model " + d)}"/>' for d in depends),
                "  </md:FullModel>",
                *objects,
                "</rdf:RDF>",
            ]
            (folder / f"{self.name}_{profile}.xml").write_text("\n".join(lines) + "\n")


def kundur13():
    m = Model("kundur13", 50.0, 100.0)
    m.node("Infinite bus", 400, "Grid")
    m.node("HT", 400, "Power station")
    m.node("LT", 24, "Power station")
    m.line("Line 1", "Infinite bus", "HT", 0.0, 0.022522, 0.0)
    m.line("Line 2", "Infinite bus", "HT", 0.0, 0.04189, 0.0)
    m.step_up("Transformer", "HT", "LT", 0.00675, 100.0)
    m.infinite_bus("External network", "Infinite bus", 0.90081)
    m.machine("SM", "LT", 2220, 1998.0, 1.0, 0)
    m.detailed("SM", "roundRotor", 3.5, 0.003, 0.15, [(0.0, 0.0), (0.0, 0.0)],
               xDirectSync=1.81, xDirectTrans=0.3, xDirectSubtrans=0.23,
               xQuadSync=1.76, xQuadTrans=0.65, xQuadSubtrans=0.25, tpdo=8.0, tppdo=0.03, tpqo=1.0, tppqo=0.07)
    m.write()


def ieee14():
    """Dynawo's IEEE14_Fault. A step-up transformer is inside its machines, and a branch here."""
    case = ROOT / "dynawo" / "ieee14_fault"
    iidm = "{http://www.itesla_project.eu/schema/iidm/1_0}"
    dynawo = "{http://www.rte-france.com/dynawo}"
    network = ET.parse(case / "IEEE14.iidm").getroot()
    models = {m.get("staticId"): m for m in ET.parse(case / "IEEE14.dyd").getroot().iter(f"{dynawo}blackBoxModel")}
    sets = {s.get("id"): {p.get("name"): p.get("value") for p in s.iter(f"{dynawo}par")}
            for s in ET.parse(case / "IEEE14.par").getroot().iter(f"{dynawo}set")}

    def number(element, name):
        return float(element.get(name))

    def label(name):
        """BUS____2_TN as Bus 2."""
        kind, number = name.strip("_").rsplit("_", 1)[0].split("_", 1)
        return f"{kind.capitalize()} {number.strip('_')}"

    m = Model("ieee14", 50.0, 100.0)
    # The buses a transformer joins are in one substation.
    solved = {}
    for substation in network.iter(f"{iidm}substation"):
        buses = [(level, level.find(f".//{iidm}bus")) for level in substation.iter(f"{iidm}voltageLevel")]
        name = "Substation " + min((label(bus.get("id")).split()[1] for _, bus in buses), key=int)
        for level, bus in buses:
            m.node(label(bus.get("id")), number(level, "nominalV"), name)
            solved[bus.get("id")] = number(bus, "v")

    for line in network.iter(f"{iidm}line"):
        a, b = label(line.get("bus1")), label(line.get("bus2"))
        z = m.kv[a] ** 2 / m.s_base
        m.line(f"Line {a.split()[1]}-{b.split()[1]}", a, b, number(line, "r") / z, number(line, "x") / z,
               (number(line, "b1") + number(line, "b2")) * z)
    for t in network.iter(f"{iidm}twoWindingsTransformer"):
        a, b = label(t.get("bus1")), label(t.get("bus2"))
        taps = t.find(f"{iidm}ratioTapChanger")
        step = taps.findall(f"{iidm}step")[int(taps.get("tapPosition")) - int(taps.get("lowTapPosition"))]
        # A ratio of rho at the first end is a rated voltage 1/rho times as high there. IIDM has the
        # impedance at the second.
        high, low = number(t, "ratedU1") / number(step, "rho"), number(t, "ratedU2")
        m.transformer(f"Transformer {a.split()[1]}-{b.split()[1]}", [(a, high), (b, low)],
                      number(t, "x") * (high / low) ** 2, 100.0)
    for bank in network.iter(f"{iidm}shunt"):
        bus = label(bank.get("bus"))
        m.shunt(f"Bank {bus.split()[1]}", bus, number(bank, "bPerSection"))
    for load in network.iter(f"{iidm}load"):
        bus = label(load.get("bus"))
        data = sets[models[load.get("id")].get("parId")]
        response = f"P ~ U^{data['load_alpha']}, Q ~ U^{data['load_beta']}"
        if response not in m.responses:
            m.load_response(response, float(data["load_alpha"]), float(data["load_beta"]))
            m.responses.add(response)
        p, q = number(load, "p0"), number(load, "q0")
        if q < 0.0:
            # CGMES has no load that gives reactive power: a capacitor does.
            m.shunt(f"Bank {bus.split()[1]}", bus, -q / solved[load.get("bus")] ** 2)
            q = 0.0
        m.load(f"Load {bus.split()[1]}", bus, p, q, response)

    for generator in network.iter(f"{iidm}generator"):
        bus = label(generator.get("bus"))
        at = bus.split()[1]
        name = f"Gen {at}"
        model = models[generator.get("id")]
        data = {k.split("_", 1)[1]: float(v) for k, v in sets[model.get("parId")].items() if v not in ("true", "false")}
        rated, v = data["SNom"], solved[generator.get("bus")] / m.kv[bus]
        # The voltage Dynawo starts from is the bus's; its regulator has the machine's.
        if data["XTfPu"] > 0.0:
            node = f"{name} terminal"
            m.node(node, data["UNom"], m.voltage_levels[bus])
            m.step_up(f"Transformer {name}", bus, node, data["XTfPu"], rated)
            s = -complex(number(generator, "p"), number(generator, "q")) / rated
            v = abs(v + 1j * data["XTfPu"] * (s / v).conjugate())
        else:
            node = bus
        m.machine(name, node, rated, number(generator, "targetP"), v, 1 if at == "1" else 0, at == "1",
                  RotatingMachine__ratedPowerFactor=data["PNomTurb"] / rated)
        axis = {a: (data[f"m{a}"], data[f"m{a}"] * 1.2 ** data[f"n{a}"]) for a in "dq"}
        salient = "ThreeWindings" in model.get("lib")
        of_rotor = {} if salient else {"xQuadTrans": data["XpqPu"], "tpqo": data["Tpq0"]}
        m.detailed(name, "salientPole" if salient else "roundRotor", data["H"], data["RaPu"], data["XlPu"],
                   [axis["d"]] if salient else [axis["d"], axis["q"]],
                   xDirectSync=data["XdPu"], xDirectTrans=data["XpdPu"], xDirectSubtrans=data["XppdPu"],
                   xQuadSync=data["XqPu"], xQuadSubtrans=data["XppqPu"],
                   tpdo=data["Tpd0"], tppdo=data["Tppd0"], tppqo=data["Tppq0"], **of_rotor)
        # The governor's per unit is the turbine's.
        m.regulators(name, data["Gain"], (data["EfdMinPu"], data["EfdMaxPu"]), 1.0 / data["KGover"],
                     (data["PMin"] / data["PNom"], data["PMax"] / data["PNom"]), data["PNomTurb"])
    m.write()


kundur13()
ieee14()
