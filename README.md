# benchmark-grids

Real power-system test-case grids, vendored here as a fixed, version-controlled
copy rather than fetched from a live URL at benchmark time. See
[PROVENANCE.md](./PROVENANCE.md) for where each grid actually comes from and
its licensing.

- `matpower/` — 27 MATPOWER-format `.m` case files: 12 meshed transmission
  cases (14 to 9,241 buses), used by
  [gridoxide](https://github.com/m-mirz/gridoxide)'s
  `scripts/bench/run_case_suite.py`, and 15 radial distribution feeders (4 to
  141 buses), used by [grid-bench](https://github.com/m-mirz/grid-bench).
- `matpower-plain/` — the 13 distribution cases whose files convert units in
  MATLAB code, with that code evaluated (plain data for importers that do not
  run MATLAB); regenerate with `scripts/evaluate_matpower_code.py`.
- `generated/` — 4 synthetic radial MV/LV distribution grids (1,004 to 29,840
  buses) in MATPOWER format, from power-grid-model's grid generator;
  regenerate with `scripts/generate_distribution.py`.
- `pglib/` — 22 AC optimal-power-flow cases from
  [PGLib-OPF](https://github.com/power-grid-lib/pglib-opf) v23.07 (3 to
  78,484 buses; typical, congested and small angle-difference variants),
  with the release's reference objectives (`BASELINE.md`), used by
  grid-bench's OPF benchmark and gridoxide's OPF tests.
- `pglib-dispatched/` — `pglib/`'s case19402_goc at an AC-OPF optimum, for
  power flow; written by `scripts/pglib_dispatch.py`.
- `powsybl-open-rao/` — [OpenRAO](https://github.com/powsybl/powsybl-open-rao)'s
  Cucumber suite with every network, CRAC and parameter file it names, plus
  UCTE, IIDM and CRAC files from its unit tests (MPL-2.0), used by
  gridoxide's importer and remedial action optimization tests.
- `powsybl-psse/` — 14 PSS/E files of versions 32, 33 and 35 (5 to 300 buses)
  from [powsybl-core](https://github.com/powsybl/powsybl-core)'s tests, three
  of them another one's case as JSON (`.rawx`), and six with the network
  powsybl reads from them (MPL-2.0), for cimoxide's PSS/E importer.
- `entsoe-cgmes-2.4.15/` — ENTSO-E's MicroGrid and MiniGrid test configurations
  in CGMES 2.4.15, for cimoxide's converter to CGMES 3.0.
- `dynawo/` — cases from [Dynawo](https://github.com/dynawo/dynawo)
  (Kundur Example 13.2, WSCC 9, IEEE 14, 30, 57 and 118) with Dynawo's own reference
  curves (MPL-2.0), used by gridoxide's Dynawo reader and RMS dynamics
  tests.
- `cgmes-dynamics/` — two of the Dynawo cases as CGMES with a DY profile, the
  machines' dynamic data: Kundur's Example 13.2 and IEEE 14 (MPL-2.0), used by
  gridoxide's CGMES dynamics tests.
- `scripts/` — the generators, the exporter and its check, the code evaluator,
  the PGLib dispatcher.
