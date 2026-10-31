"""Writes pglib-dispatched/: PGLib-OPF cases with an operating point, for
power flow.

    python3 scripts/pglib_dispatch.py pglib/pglib_opf_case10000_goc.m solution.json "<who solved it>"

A PGLib case is an OPF problem, not an operating point: its generators'
PG is not a dispatch (generation misses load by up to 222 GW on
case13659_pegase, all of which a power flow puts on the slack) and every VG
is 1.0. A power flow on it diverges, or solves a point nobody operates.

This takes the dispatch from a solution of the case's own AC-OPF, which is
feasible for the case's limits, and writes it into a copy of the case:
PG, QG of every online generator, VG = the solved voltage magnitude at its
bus, and the solved VM, VA of every bus. Nothing else changes (topology,
loads, shunts, limits, costs), so the copy is still the PGLib case, now at
its optimum. A power flow on it (PG fixed but the slack's, VG fixed at PV
buses) has the OPF's voltages as its solution, up to the OPF's tolerance,
which the slack absorbs.

`solution.json` is grid-bench's solution dump of an OPF solve
(`results*/solutions/<tool>/pglib_opf_<case>.json`): `vm` and `va_deg` per
bus number, `pg_mw` and `qg_mvar` per gen row (0-based, online generators
only). Every bus and every online generator must be in it, and nothing else.

Only the numbers in the changed columns are rewritten, in place; every other
character of the file is kept. Standard library only; deterministic.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pglib-dispatched"
BUS_I, VM, VA = 0, 7, 8                               # 0-based bus columns
GEN_BUS, PG, QG, VG, GEN_STATUS = 0, 1, 2, 5, 7       # 0-based gen columns


def _block(lines: list[str], name: str) -> range:
    """Line indices of the rows of `mpc.<name> = [ ... ];`."""
    start = next(i for i, ln in enumerate(lines) if re.match(rf"\s*mpc\.{name}\s*=\s*\[", ln))
    end = next(i for i in range(start, len(lines)) if "];" in lines[i])
    assert lines[start].rstrip().endswith("[") and lines[end].strip() == "];", f"mpc.{name}: one row per line expected"
    return range(start + 1, end)


def _rewrite(line: str, values: dict[int, float]) -> tuple[list[float], str]:
    """The row's numbers, and the line with the columns in `values` replaced."""
    data, sep, comment = line.partition("%")
    spans = list(re.finditer(r"[-+0-9.eE]+|Inf|NaN", data))
    row = [float(m.group()) for m in spans]
    for col in sorted(values, reverse=True):
        m = spans[col]
        data = data[:m.start()] + repr(float(values[col])) + data[m.end():]
    return row, data + sep + comment


def dispatch(src: Path, sol: dict, solved_by: str) -> str:
    lines = src.read_text().splitlines()
    vm, va = sol["vm"], sol["va_deg"]
    pg, qg = sol["pg_mw"], sol["qg_mvar"]
    buses = _block(lines, "bus")
    assert len(buses) == len(vm) == len(va), "the solution must have every bus, and only those"
    bus_vm = {}
    for i in buses:
        row, _ = _rewrite(lines[i], {})
        b = str(int(row[BUS_I]))
        bus_vm[b] = vm[b]
        _, lines[i] = _rewrite(lines[i], {VM: vm[b], VA: va[b]})
    online = []
    for k, i in enumerate(_block(lines, "gen")):
        row, _ = _rewrite(lines[i], {})
        if row[GEN_STATUS] > 0:
            online.append(str(k))
            _, lines[i] = _rewrite(lines[i], {PG: pg[str(k)], QG: qg[str(k)], VG: bus_vm[str(int(row[GEN_BUS]))]})
    assert sorted(online) == sorted(pg) == sorted(qg), "the solution must have every online generator, and only those"
    header = [f"%   Operating point: PG, QG, VG of every online generator and VM, VA of",
              f"%   every bus from an AC-OPF solution of {src.name} ({solved_by}),",
              f"%   written by benchmark-grids' scripts/pglib_dispatch.py; nothing else changed."]
    first = next(i for i, ln in enumerate(lines) if ln.startswith("function"))
    return "\n".join(lines[:first + 1] + header + lines[first + 1:]) + "\n"


def main(src: str, solution: str, solved_by: str) -> None:
    src = Path(src)
    OUT.mkdir(exist_ok=True)
    out = OUT / src.name
    out.write_text(dispatch(src, json.loads(Path(solution).read_text()), solved_by))
    print(out)


if __name__ == "__main__":
    main(*sys.argv[1:])
