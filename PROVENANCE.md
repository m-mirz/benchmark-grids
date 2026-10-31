# benchmark-grids provenance

This repo exists to give gridoxide (and any other project benchmarking
against real power-system test-case grids) a fixed, version-controlled copy
of the grids it uses — vendored here rather than fetched from a live URL at
benchmark time.

## `matpower/`

Thirty MATPOWER-format `.m` case files: fifteen meshed transmission
cases (14 to 70,000 buses), twelve of them used by gridoxide's
`scripts/bench/run_case_suite.py` (see that project's `scripts/bench/README.md`
for the full benchmark methodology and results) and the three largest by
grid-bench's GPU benchmarks, and fifteen radial distribution feeders (4 to 141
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
| `case13659pegase` | `case13659pegase.m` | 13,659 |
| `case_ACTIVSg25k` | `case_ACTIVSg25k.m` | 25,000 |
| `case_ACTIVSg70k` | `case_ACTIVSg70k.m` | 70,000 |

The last three were added later from the same upstream commit (SHA-256:
`6b4f7fec7a509db8291b0e3b2acefa0b164fdfc595085af9eda9634be65271dd`,
`0b7c131ff6434491f5c0f76dedf67bff155d9cbb91ce67aef5ce275fd8bf3004`,
`5df8c785c75f174555d307e05ae279c51f888ebbd85c469dab3265baf3e96293`):
PEGASE's European grid with step-up transformers (Josz, Fliscounakis,
Maeght, Panciatici), and Texas A&M's synthetic grids of the US Northeast
(25k) and Eastern interconnection (70k) (Birchfield et al.), the files'
headers citing each. Plain data; the ACTIVSg files also carry `gentype`,
`genfuel` and `bus_name` cell arrays. A plain Newton-Raphson from flat start
solves ACTIVSg25k; case13659pegase and ACTIVSg70k diverge from it (their
angles span 132 and 213 degrees) and solve in 6 iterations from their own
VM/VA.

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

Twenty-one AC optimal-power-flow cases from PGLib-OPF, the IEEE PES task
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

Derived, not downloaded: five of the `pglib/` cases with an operating
point, for power flow. A PGLib case is an OPF problem, not an operating
point: its generators' PG is no dispatch (generation misses load by 20 to
47 GW on these five, all of which a power flow would put on the slack) and
every VG is 1.0. `scripts/pglib_dispatch.py` writes a copy of the case with
PG, QG and VG of every online generator and VM, VA of every bus taken from a
solution of the case's own AC-OPF, and changes nothing else (topology,
loads, shunts, limits and costs are byte-identical; each file's header says
so and names the solver). A power flow on the copy has the OPF's voltages
as its solution.

The OPF solutions are grid-bench's (commit `e88b746`, its solution dumps),
each graded feasible by its OPF oracle:

| File | Buses | Dispatch from | Objective vs PGLib's reference |
|---|---|---|---|
| `pglib_opf_case10000_goc.m` | 10,000 | PowerModels.jl 0.21.6, Ipopt 3.14.19 (MUMPS) | +2.3e-5 |
| `pglib_opf_case10480_goc.m` | 10,480 | PowerModels.jl 0.21.6, Ipopt 3.14.19 (MUMPS) | +2.1e-5 |
| `pglib_opf_case19402_goc.m` | 19,402 | PowerModels.jl 0.21.6, Ipopt 3.14.19 (MUMPS) | +7.8e-6 |
| `pglib_opf_case24464_goc.m` | 24,464 | ExaModelsPower.jl 0.3.1, MadNLP 0.9.2 (MUMPS, CPU) | +1.2e-5 |
| `pglib_opf_case30000_goc.m` | 30,000 | PowerModels.jl 0.21.6, Ipopt 3.14.19 (MUMPS) | +2.8e-5 |

PowerModels is PGLib's own reference tool; on case24464_goc it stops at
its 200-iteration limit, so that case takes ExaModelsPower's solution. On
the other four the two solvers reach the same optimum (dispatch within
0.04 MW, voltages within 1e-4 p.u.). The reference objectives are rounded
to five digits, so these gaps are within their rounding.

Checked with a plain Newton-Raphson from flat start (no reactive limits,
single slack): case10480_goc and case19402_goc reach the OPF's voltages to
within 1e-11 p.u.; case10000_goc, case24464_goc and case30000_goc diverge from
flat start, and solve from the OPF's voltages. case13659_pegase is not
included: from flat start it reaches another root (angles spanning 260
against the OPF's 97 degrees), and MATPOWER's own `case13659pegase` is in
`matpower/`.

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

## `dynawo/`

Two example cases from Dynawo, RTE's open-source time-domain simulator, used
by gridoxide's Dynawo `.dyd`/`.par` reader and its RMS dynamics reference
tests. Copied unmodified (byte-identical to the commit below); only
`reference_setpoint.csv` is renamed.

- **Upstream**: https://github.com/dynawo/dynawo
- **Commit**: `6c7e694ab654296b539ebce5a5f9871c8b3a1852` on `master`
  (2026-10-05). Not a release. The pin was recovered by comparing blob hashes
  after the files had been copied: this is the newest commit at which all
  eight files match. The very next commit that touches them (`11ddacc`,
  2026-10-16) renames the `.crv` bus voltage variables and rewrites the
  `.dyd` `OMEGA_REF` connections of `ieee14/`.

| Path | Upstream path | What it is |
|---|---|---|
| `ieee14/IEEE14.{dyd,par,crv,iidm}` | `examples/DynaWaltz/IEEE14/IEEE14_GeneratorDisconnections/` | The IEEE 14-bus case: its IIDM network, model architecture, parameters and recorded curves. Five machines, three `GeneratorSynchronousFourWindings` and two `GeneratorSynchronousThreeWindings`. |
| `kundur13/KundurExample13_SetPoint.dyd`, `KundurExample13.{par,crv}` | `examples/DynaSwing/Kundur_Example13/` | Kundur's *Power System Stability and Control* Example 13.2: one machine with no regulators against an infinite bus over two parallel lines, a bolted fault and a line trip. |
| `kundur13/reference_setpoint.csv` | `examples/DynaSwing/Kundur_Example13/reference/outputs_SetPoint/curves/curves.csv` | Dynawo's own solver's trajectories for that case, as committed upstream. |

The IEEE 14 case's own timeline records `PMIN : activation` on two
generators: its governors hit their minimum-power limits. A consumer that
does not model those limits should expect it to diverge from Dynawo for that
reason.

### Licensing

Mozilla Public License 2.0 (`dynawo/LICENSE`, copied from the repository
root's `LICENSE.txt`). Copyright (c) RTE, 2015-2019 or 2015-2020 as each
file's own header states.

### Updating

Copy the same paths from a newer commit and update the commit and date above.
Check `ieee14/` against its consumers first: upstream renames variables in
these files.
