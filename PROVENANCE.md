# benchmark-grids provenance

This repo exists to give gridoxide (and any other project benchmarking
against real power-system test-case grids) a fixed, version-controlled copy
of the grids it uses — vendored here rather than fetched from a live URL at
benchmark time.

## `matpower/`

Twenty-seven MATPOWER-format `.m` case files: twelve meshed transmission
cases (14 to 9,241 buses), used by gridoxide's `scripts/bench/run_case_suite.py`
(see that project's `scripts/bench/README.md` for the full benchmark
methodology and results), and fifteen radial distribution feeders (4 to 141
buses) that MATPOWER bundles from the distribution-grid literature, used by
grid-bench.

- **Upstream**: https://github.com/m-mirz/matpower (a fork of
  [MATPOWER](https://github.com/MATPOWER/matpower), maintained by the same
  author as this repo)
- **Commit**: `95d5a6fabb663167cf7eaff7f67acb41cddbad94`
- **Path in upstream**: `data/<filename>.m`

| Case name (as used by gridoxide) | MATPOWER filename | Buses |
|---|---|---|
| `case14` | `case14.m` | 14 |
| `case118` | `case118.m` | 118 |
| `case_illinois200` | `case_ACTIVSg200.m` | 200 |
| `case300` | `case300.m` | 300 |
| `case1354pegase` | `case1354pegase.m` | 1,354 |
| `case1888rte` | `case1888rte.m` | 1,888 |
| `case2848rte` | `case2848rte.m` | 2,848 |
| `case2869pegase` | `case2869pegase.m` | 2,869 |
| `case3120sp` | `case3120sp.m` | 3,120 |
| `case6495rte` | `case6495rte.m` | 6,495 |
| `case6515rte` | `case6515rte.m` | 6,515 |
| `case9241pegase` | `case9241pegase.m` | 9,241 |

Distribution cases, same upstream commit and path, filename = case name.
All radial as operated; the three with more branches than `buses - 1` carry
out-of-service tie switches (`status = 0`) for reconfiguration studies.

| Case | Buses | Branches | Source (from the file header) |
|---|---|---|---|
| `case4_dist` | 4 | 3 | MATPOWER's own 4-bus radial example |
| `case12da` | 12 | 11 | Das et al. |
| `case15da` | 15 | 14 | Das et al. |
| `case15nbr` | 15 | 14 | Battu et al. |
| `case18` | 18 | 17 | Grady, Samotyj, Noyola |
| `case18nbr` | 18 | 17 | Battu et al. |
| `case22` | 22 | 21 | Raju et al. |
| `case28da` | 28 | 27 | Das et al. |
| `case33bw` | 33 | 37 | Baran & Wu (network reconfiguration) |
| `case33mg` | 33 | 37 | Kashem et al. |
| `case69` | 69 | 68 | Baran & Wu (capacitor placement) |
| `case85` | 85 | 84 | Das et al. |
| `case118zh` | 118 | 132 | Zhang et al. |
| `case136ma` | 136 | 156 | Mantovani et al. |
| `case141` | 141 | 140 | Khodr et al. (Caracas metropolitan area) |

`case_illinois200` is Texas A&M's synthetic ACTIVSg200 grid, bundled in
MATPOWER under the `case_ACTIVSg200` filename instead of matching its own
case name — kept as `case_illinois200` here for consistency with the
downstream case-name lists that reference it (e.g. gridoxide's
`scripts/bench/cases.py`, lightsim2grid's own benchmark case list).

### Licensing

MATPOWER's own `LICENSE` file draws an explicit distinction: the *code* is
3-clause BSD, but the *case files* are **not** covered by that license —
"In most cases, the data has either been included with permission or has
been converted from data available from a public source." Copied here on
that same basis as MATPOWER's own distribution, not under a separate,
clearer grant — anyone redistributing further should look at the
provenance notes MATPOWER itself carries for each case (most are public
grid models or synthetic grids like ACTIVSg200 built explicitly for public
research use, not proprietary utility data).

### Updating

To refresh from a newer upstream commit, re-download each file listed above
from `https://raw.githubusercontent.com/m-mirz/matpower/<new-commit>/data/<filename>`
and update the commit hash here.

## `matpower-plain/`

Derived, not downloaded: thirteen of the fifteen distribution files store
the literature's data as published (branch impedance in ohm, load in kW)
and convert it to per unit in MATLAB statements after the matrices
(case141 also derives Q from a 0.85 power factor). A power-flow tool's
MATPOWER importer parses the matrices and does not run that code, so it
would read a different grid. `scripts/evaluate_matpower_code.py` applies
exactly those statements (the four kinds that occur; it refuses any other
code) and writes the result as plain-data files here, with the evaluated
statements quoted in each file's header. `case4_dist` and `case18` are
plain data as shipped and have no copy.

Checked against the literature: power flows of `case33bw` and `case69`
give 202.68 kW and 224.99 kW of losses and a minimum voltage of 0.91309
p.u. at bus 18 and 0.90919 p.u. at bus 65, Baran & Wu's figures.

## `generated/`

Synthetic radial MV/LV distribution grids at scales the literature feeders
do not reach, generated here rather than downloaded. Regenerate with

    python3 scripts/generate_distribution.py            # stdlib only
    python3 scripts/generate_distribution.py --check    # + numpy, scipy, power-grid-model

Both steps are deterministic (fixed seed 42); the output is byte-identical
on every run.

| Case | Buses | `--target-nodes` | LV grids | Load (MW) | |V| MV/LV (p.u.) |
|---|---|---|---|---|---|
| `mvlv1004` | 1,004 | 1,500 | 1 | 158.4 | 0.67 to 0.76 |
| `mvlv2606` | 2,606 | 4,000 | 3 | 158.1 | 0.67 to 0.77 |
| `mvlv10616` | 10,616 | 13,000 | 13 | 149.7 | 0.71 to 0.82 |
| `mvlv29840` | 29,840 | 30,000 | 37 | 129.7 | 0.78 to 0.89 |

One 150 kV source feeds four parallel 150/10.5 kV transformers, twenty MV
feeders with loads, and 10.5/0.42 kV secondary substations each supplying
an LV grid of ~800 nodes with single-phase loads. Voltages are low
(table): this is power-grid-model's own benchmark loading, kept as
generated, not rescaled to a realistic operating point. It is a well-posed
power flow and a harder one than a lightly loaded feeder.

1. **Generator**: `scripts/gridoxide_generate_grid.py`, vendored unmodified
   (apart from a provenance header) from gridoxide 0.0.2 (Apache-2.0), file
   `python/gridoxide/generate_grid.py` of the PyPI sdist
   (sdist sha256 `19f9ef42a6268415a0ef16bc15a77b0b539b9ababd974c6651f37bbb0061f60e`,
   body sha256 in the file header). It ports power-grid-model's C++
   `FictionalGridGenerator` with the option values of power-grid-model's
   release-mode benchmark, and writes a power-grid-model `input` JSON.
2. **Export**: `scripts/pgm_to_matpower.py` turns that JSON into a MATPOWER
   case; its docstring lists every modelling decision. The ones that change
   the problem: single-phase loads become balanced loads of the same total
   power, every load is constant power, vector-group phase shifts are
   dropped (radial, so no flow or magnitude changes), and line dielectric
   losses become bus shunt conductance.
3. **Check**: `scripts/check_export.py` solves the generated grid with
   power-grid-model (with the same simplifications applied to its input)
   and evaluates that solution against the exported case's own power-flow
   equations, using a bus admittance matrix built from the `.m` file alone
   (MATPOWER's `makeYbus` conventions). All four cases: largest mismatch
   under 2e-10 MVA, i.e. the `.m` file is the same power-flow problem as
   power-grid-model's.

## `pglib/`

Twenty-two AC optimal-power-flow cases from PGLib-OPF, the IEEE PES task
force's OPF benchmark library, used by grid-bench's OPF benchmark and by
gridoxide's OPF tests. Copied
unmodified (byte-identical to the release), in the release's own layout:
typical operating conditions at the top level, congested (`api/`) and small
angle-difference (`sad/`) variants below.

- **Upstream**: https://github.com/power-grid-lib/pglib-opf
- **Release**: `v23.07` (2023-07-24), commit
  `dc6be4b2f85ca0e776952ec22cbd4c22396ea5a3`
- **Archive**: `https://codeload.github.com/power-grid-lib/pglib-opf/tar.gz/refs/tags/v23.07`,
  sha256 `f1421ce22f0a7b9de8a8b2111776b496348220192ad24aace392c3bf608706c2`
- **Also copied**: `BASELINE.md` (the release's reference results, from
  which the reference objectives below are taken) and `LICENSE`.

| File | Buses | Generators | Branches | Reference AC objective ($/h) |
|---|---|---|---|---|
| `pglib_opf_case3_lmbd.m` | 3 | 3 | 3 | 5.8126e+03 |
| `pglib_opf_case5_pjm.m` | 5 | 5 | 6 | 1.7552e+04 |
| `pglib_opf_case14_ieee.m` | 14 | 5 | 20 | 2.1781e+03 |
| `pglib_opf_case30_ieee.m` | 30 | 6 | 41 | 8.2085e+03 |
| `pglib_opf_case118_ieee.m` | 118 | 54 | 186 | 9.7214e+04 |
| `pglib_opf_case300_ieee.m` | 300 | 69 | 411 | 5.6522e+05 |
| `pglib_opf_case1354_pegase.m` | 1,354 | 260 | 1,991 | 1.2588e+06 |
| `pglib_opf_case2869_pegase.m` | 2,869 | 510 | 4,582 | 2.4628e+06 |
| `pglib_opf_case9241_pegase.m` | 9,241 | 1,445 | 16,049 | 6.2431e+06 |
| `pglib_opf_case10000_goc.m` | 10,000 | 2,089 | 13,193 | 1.3540e+06 |
| `pglib_opf_case10480_goc.m` | 10,480 | 777 | 18,559 | 2.3146e+06 |
| `pglib_opf_case13659_pegase.m` | 13,659 | 4,092 | 20,467 | 8.9480e+06 |
| `pglib_opf_case19402_goc.m` | 19,402 | 971 | 34,704 | 1.9778e+06 |
| `pglib_opf_case24464_goc.m` | 24,464 | 1,591 | 37,816 | 2.6295e+06 |
| `pglib_opf_case30000_goc.m` | 30,000 | 3,526 | 35,393 | 1.1423e+06 |
| `pglib_opf_case78484_epigrids.m` | 78,484 | 6,873 | 126,146 | 1.5316e+07 |
| `api/pglib_opf_case14_ieee__api.m` | 14 | 5 | 20 | 5.9994e+03 |
| `api/pglib_opf_case118_ieee__api.m` | 118 | 54 | 186 | 2.4961e+05 |
| `api/pglib_opf_case300_ieee__api.m` | 300 | 69 | 411 | 6.8604e+05 |
| `sad/pglib_opf_case14_ieee__sad.m` | 14 | 5 | 20 | 2.7768e+03 |
| `sad/pglib_opf_case118_ieee__sad.m` | 118 | 54 | 186 | 1.0516e+05 |
| `sad/pglib_opf_case300_ieee__sad.m` | 300 | 69 | 411 | 5.6570e+05 |

All are plain data (no MATLAB code), use quadratic polynomial costs
(`gencost` model 2, 3 coefficients), and give every branch a thermal limit
(`rateA > 0`) and angle-difference limits (`angmin`, `angmax`).

The reference objectives are PGLib's own baseline: PowerModels.jl v0.19.9
with Ipopt 3.14.4 (HSL ma27), AC polar formulation. They are locally
optimal solutions, not proven global optima, and `BASELINE.md` gives them to
five significant digits only, so they cannot resolve a relative difference
below about 5e-5.

### Licensing

PGLib-OPF's data is licensed under Creative Commons Attribution 4.0
International (`pglib/LICENSE`); each file's header names its original
source and copyright holders, which that license requires to be kept.

### Updating

Download a newer release archive from the URL pattern above, copy the same
files from it, and update the release, commit, archive hash and the table's
reference objectives (from that release's `BASELINE.md`).

## `pglib-dispatched/`

Derived, not downloaded: `pglib/`'s case19402_goc with an operating point,
for power flow. A PGLib case is an OPF problem, not an operating point: its
generators' PG is no dispatch (115.4 GW against 158.1 GW of load, a gap a
power flow would put on the slack) and every VG is 1.0.
`scripts/pglib_dispatch.py` writes a copy of the case with PG, QG and VG of
every online generator and VM, VA of every bus taken from a solution of the
case's own AC-OPF, and changes nothing else (topology, loads, shunts, limits
and costs are byte-identical; the file's header says so and names the
solver). A power flow on the copy has the OPF's voltages as its solution.

| File | Buses | Dispatch from | Objective vs PGLib's reference |
|---|---|---|---|
| `pglib_opf_case19402_goc.m` | 19,402 | PowerModels.jl 0.21.6, Ipopt 3.14.19 (MUMPS) | +7.8e-6 |

The solution is grid-bench's (commit `e88b746`, its solution dumps), graded
feasible by its OPF oracle. The reference objective is rounded to five
digits, so the gap is within its rounding.

MATPOWER 8.1's Newton-Raphson solves it from a flat start (VM 1, VA 0, PV
buses at VG) in 6 iterations, to the OPF's voltages within 1e-11 p.u. Of the
other large PGLib cases, only case10480_goc does so too, and it is close in
size to case9241_pegase; case10000_goc, case24464_goc, case30000_goc and
case13659_pegase do not converge from a flat start.

Licensing as `pglib/` (CC BY 4.0, headers kept). To regenerate, run the
script on the `pglib/` file with a solution dump, as its docstring shows.

## `powsybl-open-rao/`

Test resources from powsybl-open-rao, the open-source remedial action
optimizer (OpenRAO), used by gridoxide's UCTE and IIDM importers and its
remedial action optimization tests. Copied unmodified (byte-identical to the
commit below) except for `converted/`.

- **Upstream**: https://github.com/powsybl/powsybl-open-rao
- **Commit**: `46d286f4f1d88ede9077911d62b6cbe0e5484121` on `main`
  (2026-08-17, `git describe`: `v7.3.0-24-g46d286f4f`). Not a release: it is
  the commit gridoxide's expectations were measured against.
- **Archive**: `https://codeload.github.com/powsybl/powsybl-open-rao/tar.gz/46d286f4f1d88ede9077911d62b6cbe0e5484121`,
  sha256 `d42bd4a15853c5eadc96c1b6187b7d698f7392eb30453a878b8b17bd4e3dc446`
  when downloaded on 2026-10-02 (GitHub does not guarantee archive bytes are
  stable; the commit is the authoritative pin).

| Path | Upstream path | What it is |
|---|---|---|
| `features/` | `tests/src/test/resources/com/powsybl/openrao/tests/features/` | OpenRAO's Cucumber suite, 109 `.feature` files, whole. |
| `files/` | `tests/src/test/resources/files/` | Everything those features name (networks, CRACs, `RaoParameters`, GLSKs, reference results), 821 files, whole. Step text such as `epic15/SL_ep15us3case1.json` resolves under `files/crac/`, `files/cases/` and `files/configurations/`. |
| `modules/` | same path, relative to the repository root | 11 files from individual modules' unit-test resources: five CRACs spanning the JSON format's versions, three UCTE and three IIDM networks. |
| `converted/` | — | **Not upstream.** Three IIDM networks converted from the UCTE files of the same name by pypowsybl, for checking a UCTE and an IIDM importer against each other. |

The Cucumber suite is copied whole, not just the scenarios a consumer runs,
so that selecting more scenarios never requires changing this repository.

`converted/` was produced with
`pp.network.load("<name>.uct").save("<name>.xiidm", format="XIIDM")` from
`files/cases/` and `modules/` copies of the same networks (IIDM schema 1_17,
2026-08-18). The pypowsybl version was not recorded.

### Licensing

Mozilla Public License 2.0 (`powsybl-open-rao/LICENSE`, copied from the
repository root), including `converted/`, which are derived works. MPL-2.0 is
a per-file copyleft: it covers these files and not the code that reads them.

### Updating

Download the archive for a newer commit, replace `features/`, `files/` and the
`modules/` files at their upstream paths, and update the commit, date and
archive hash above. Regenerate `converted/` if the UCTE sources changed.

## `powsybl-psse/`

PSS/E `.raw` and `.rawx` files from powsybl-core's test resources, for
cimoxide's PSS/E importer. Copied unmodified (byte-identical to the commit
below), under their upstream names.

- **Upstream**: https://github.com/powsybl/powsybl-core
- **Commit**: `c2a3c5e0ca8624cef9b7bd8bd0bfdf0356411397` on `main`
  (2026-12-10). Not a release.

| Path | Upstream path |
|---|---|
| `*.raw`, `*.rawx`, `*.xiidm` | `psse/psse-converter/src/test/resources/`, `psse/psse-model/src/test/resources/` or `psse/psse-model-test/src/main/resources/` |
| `illinois/` | `psse/psse-model-test/src/main/resources/illinois/`, three of its files and the `README.md` of `synthetic/` |

An `.xiidm` is the network powsybl's importer makes of the `.raw` of the same
name, as powsybl's own tests expect it. A `.rawx` next to a `.raw` of the same
name is the same case as JSON, so that the two can be compared.

The files under `illinois/` come from the Illinois Center for a Smarter
Electric Grid's public power flow cases
(https://icseg.iti.illinois.edu/power-cases/), as powsybl's tests say.

Most files hold a solved state. "Mismatch" is the largest power imbalance of a
bus at the file's own voltages, active power at every bus and reactive power at
the load buses, from a one-off script that is not kept here.

| File | Version | Buses | What it is here for | Mismatch, MVA |
|---|---|---|---|---|
| `IEEE_30_bus.raw` | 32 | 30 | version 32 | 0.03 |
| `illinois/literature-based/IEEE 39 bus.RAW` | 33 | 39 | values separated by blanks where a comma is missing, in the machines' records | 0.2 |
| `illinois/literature-based/IEEE300Bus.raw` | 33 | 300 | tap control of every kind, a DC link; `case300` in `matpower/` | 18, its DC link not counted |
| `illinois/synthetic/Illinois200.RAW` | 33 | 200 | the closest to its stored state; `case_illinois200` in `matpower/` | 0.003 |
| `IEEE_14_bus_completed_rev35.raw` | 35 | 14 | records in nearly every section | 0.01, its DC links and FACTS not counted |
| `IEEE_14_bus_nodeBreaker_rev35.raw` | 35 | 14 | substations with nodes and switches | 0.01 |
| `IEEE_14_bus_rev35.rawx` | 35 | 14 | the JSON variant of the format | not checked |
| `twoSubstations_rev35.raw` | 35 | 5 | a three-winding transformer with a solved state, substations | 0.06, the reference bus not counted |
| `ThreeMIB_T3W_phase.raw` | 33 | 7 | a three-winding transformer with `CW` 2, `CZ` 3, `CM` 2 and phase control | not solved |
| `SwitchedShunt.raw` | 33 | 7 | switched shunts with several steps | not solved |
| `remoteControl.raw` | 33 | 9 | blank-separated records, remote voltage control | not checked |

Upstream has many more: other IEEE cases, synthetic grids of up to 2,007
buses, powsybl's own exports and small files for single records. An importer's
tests can hold the last as text.

### Licensing

Mozilla Public License 2.0 (`powsybl-psse/LICENSE`, copied from the repository
root's `LICENSE.txt`). The IEEE cases and those under `illinois/` are older
public test cases and synthetic grids, which upstream redistributes without
stating a licence of their own.
`illinois/synthetic/README.md` names the papers to cite.

### Updating

Copy the same paths from a newer commit and update the commit and date above.

## `entsoe-cgmes-2.4.15/`

Test configurations of ENTSO-E's CGMES conformity assessment, in CGMES 2.4.15,
for cimoxide's converter to CGMES 3.0. Copied unmodified (byte-identical to the
commit below) from powsybl-core, under their upstream names. Each directory is
a complete model set, so the boundary files are there twice.

- **Source**: ENTSO-E
- **Upstream**: https://github.com/powsybl/powsybl-core
- **Commit**: `c2a3c5e0ca8624cef9b7bd8bd0bfdf0356411397` on `main`
  (2026-12-10). Not a release.
- **Upstream path**:
  `cgmes/cgmes-conformity/src/main/resources/conformity/cas-1.1.3-data-4.0.3/`

| Directory | Below the upstream path, each `CGMES_v2.4.15_…` | What it is here for |
|---|---|---|
| `microgrid-bc/` | `MicroGrid/BaseCase/`: `…BC_Assembled_v2`, `…BD_v2` | two areas and their boundary, no connectivity nodes |
| `microgrid-t4/` | `MicroGrid/Type4_T4/`: `…T4_BE_BB_Complete_v2`, `…BD_v2` | the Belgian area with phase shifters of several kinds and an SVC; the only one with DL, GL and DY files |
| `minigrid/` | `MiniGrid/NodeBreaker/`: `…BaseCase_Complete_v3`, `…Boundary_v3` | nodes and switches, short-circuit data, a transformer with its impedance at end 2 |

Left out of the other sets are their DL, GL and DY files, and MiniGrid's
bus-branch variant. SmallGrid is not here: it is 4.7 MB a variant, and all it
has beyond these sets is HVDC links in one of them. ENTSO-E's CGMES 3.0 versions of
these grids are in its CGMES-Test-Configurations; the data differs in places,
not only the format.

### Licensing

The models are owned by ENTSO-E, as each file's `Model.description` says:
provided "as it is", without liability, and any use must include a reference to
ENTSO-E. powsybl-core redistributes them under the Mozilla Public License 2.0
(`entsoe-cgmes-2.4.15/LICENSE`, its `LICENSE.txt`).

### Updating

Copy the same paths from a newer commit and update the commit and date above.

## `dynawo/`

Cases from Dynawo, RTE's open-source time-domain simulator, each
with the curves its own solver recorded, used by gridoxide's Dynawo
`.dyd`/`.par` reader and its RMS dynamics reference tests. Copied unmodified
(byte-identical to the commits below); only the reference curves are renamed.

- **Upstream**: https://github.com/dynawo/dynawo
- **Commit of `kundur13/`**: `6c7e694ab654296b539ebce5a5f9871c8b3a1852` on
  `master` (2026-10-05). Not a release. The pin was recovered by comparing blob
  hashes after the files had been copied.
- **Commit of the others**: `ee3e8412b7461501acd8d2d937f81eedb29e917b`.

| Path | Upstream path | What it is |
|---|---|---|
| `kundur13/KundurExample13_SetPoint.dyd`, `KundurExample13.{par,crv}` | `examples/DynaSwing/Kundur_Example13/` | Kundur's *Power System Stability and Control* Example 13.2: one machine with no regulators against an infinite bus over two parallel lines, a bolted fault and a line trip. |
| `kundur13/reference_setpoint.csv` | `examples/DynaSwing/Kundur_Example13/reference/outputs_SetPoint/curves/curves.csv` | Dynawo's own solver's trajectories for that case, as committed upstream. |
| `wscc9_fault/WSCC9.{dyd,par,crv,iidm}` | `examples/DynaSwing/WSCC9/WSCC9_Fault/` | WSCC's nine buses and three machines, with saturation, step-up transformers inside the generators and loads that follow the voltage by an exponent. A fault at bus 2 from 1.0 to 1.1 s, with a reactance of 1e-4 pu. |
| `ieee14_fault/IEEE14.{dyd,par,crv,iidm}` | `examples/DynaSwing/IEEE14/IEEE14_Fault/` | The IEEE 14-bus case with the same parts in its five machines and its loads, and the same fault at bus 2. |
| `ieee57/IEEE57.{dyd,par,iidm}` | `nrt/data/IEEE57/IEEE57_BasicTestCases/IEEE57_2_DisconnectGroup/` | The IEEE 57-bus case, seven machines with the same parts, from Dynawo's regression tests. Its loads have no model, and follow the voltage by the exponents in the network's parameters. Four events have curves for it, below. |
| `ieee57/reference_fault.csv` | `examples/DynaSwing/IEEE57/IEEE57_Fault/reference/outputs/curves/curves.csv` | A fault at bus 12 from 1.0 to 1.1 s, with a resistance and a reactance of 1e-4 pu each. |
| `ieee57/reference_machine_trip.csv` | `nrt/data/IEEE57/IEEE57_BasicTestCases/IEEE57_2_DisconnectGroup/reference/outputs/curves/curves.csv` | The machine at bus 12 disconnected at 1.0 s. |
| `ieee57/reference_line_trip.csv` | `nrt/data/IEEE57/IEEE57_BasicTestCases/IEEE57_3_DisconnectLine/reference/outputs/curves/curves.csv` | The line from bus 6 to bus 8 opened at bus 6 at 1.0 s, and left energised from bus 8. |
| `ieee57/reference_load_step.csv` | `nrt/data/IEEE57/IEEE57_BasicTestCases/IEEE57_1_StepLoad/reference/outputs/curves/curves.csv` | The load at bus 9 doubled at 1.0 s, from 121 MW and 26 Mvar. |
| `ieee30_fault/IEEE30.{dyd,par,crv,iidm}` | `nrt/data/IEEE30/IEEE30_BasicTestCases/IEEE30_NodeFault/` | The IEEE 30-bus case, six machines, from Dynawo's regression tests. The same fault at bus 2. |
| `ieee118_fault/IEEE118.{dyd,par,crv,iidm}` | `nrt/data/IEEE118/IEEE118_BasicTestCases/IEEE118_NodeFault/` | The IEEE 118-bus case, 54 machines, from Dynawo's regression tests. The same fault at bus 19. |
| `reference.csv` of the other cases | `reference/outputs/curves/curves.csv` of each | Dynawo's own solver's trajectories, as committed upstream. |

The four IEEE 57 cases upstream have the same network and the same parameters of
machines and loads, so their inputs are here once. The `.dyd` states the machine
trip; the other events are in the table.

### Licensing

Mozilla Public License 2.0 (`dynawo/LICENSE`, copied from the repository
root's `LICENSE.txt`). Copyright (c) RTE, with the years in each
file's own header.

### Updating

Copy the same paths from a newer commit and update the commit and date above.

## `cgmes-dynamics/`

Two of the cases in [`dynawo/`](#dynawo) written as CGMES 3.0 EQ, SSH, TP and DY
files, for reading machines' dynamic data from CGMES. Not copies:
`scripts/generate_cgmes_dynamics.py` writes them, the same bytes each time. The
curves to check them against are Dynawo's, in `dynawo/`.

| Path | Grid | Made from | Curves |
|---|---|---|---|
| `kundur13/` | Kundur's *Power System Stability and Control* Example 13.2: one machine without regulators, a transformer and two lines to an infinite bus, at 50 Hz | `examples/DynaSwing/Kundur_Example13/` (SetPoint); the data is in the script | `dynawo/kundur13/reference_setpoint.csv` |
| `ieee14/` | The IEEE 14-bus case: five machines of both rotor types, four of which saturate, with regulators and governors, and loads that follow the voltage by an exponent | `dynawo/ieee14_fault/`, which the script reads | `dynawo/ieee14_fault/reference.csv` |

What CGMES states otherwise in `ieee14/`:

- Dynawo's regulators and governors act at once. The nearest classes, `ExcSEXS`
  and `GovSteam0`, require time constants above zero, which are 1 ms here.
- Saturation is given by its factors at 1.0 and 1.2 per unit, which Dynawo's
  curve goes through. Salient poles have none on the q axis.
- The step-up transformer inside four of the machines is a branch, so there are
  18 buses. Each machine holds the voltage it has at its own side of it, from
  the bus voltage and power the IIDM file records.
- Load 4 gives 3.9 Mvar, which a CGMES load must not. A capacitor gives it here,
  with the square of the voltage instead of the load's power of 2.5.

Both grids pass CGMES 3.0's SHACL constraints (`cimox validate --not-solved`),
but for a note that there is no boundary file.

### Licensing

Mozilla Public License 2.0 (`cgmes-dynamics/LICENSE`): the files derive from
Dynawo's (Copyright (c) RTE and others).

### Updating

Run `scripts/generate_cgmes_dynamics.py` after a change to it or to
`dynawo/ieee14_fault/`.
