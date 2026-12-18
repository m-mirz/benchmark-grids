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
- `pglib/` — 21 AC optimal-power-flow cases from
  [PGLib-OPF](https://github.com/power-grid-lib/pglib-opf) v23.07 (3 to
  30,000 buses; typical, congested and small angle-difference variants),
  with the release's reference objectives (`BASELINE.md`), used by
  grid-bench's OPF benchmark and gridoxide's OPF tests.
- `powsybl-open-rao/` — [OpenRAO](https://github.com/powsybl/powsybl-open-rao)'s
  Cucumber suite with every network, CRAC and parameter file it names, plus
  UCTE, IIDM and CRAC files from its unit tests (MPL-2.0), used by
  gridoxide's importer and remedial action optimization tests.
- `dynawo/` — four [Dynawo](https://github.com/dynawo/dynawo) example cases
  (IEEE 14 twice, Kundur Example 13.2 and WSCC 9) with Dynawo's own reference
  curves for all but the first (MPL-2.0), used by gridoxide's Dynawo reader and RMS dynamics
  tests.
- `cgmes-dynamics/` — two small grids as CGMES with a DY profile, the machines'
  dynamic data: Kundur's Example 13.2 and his two-area system, the second with
  reference curves from ANDES (MPL-2.0), used by gridoxide's CGMES dynamics
  tests and cimlens; regenerate with `scripts/generate_cgmes_dynamics.py`.
- `scripts/` — the generators, the exporter and its check, the code evaluator.
