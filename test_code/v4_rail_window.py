"""Voltage-window screen for the existing V4 footprints. See verification/rail-window.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from itertools import product
from math import isfinite
from pathlib import Path
import sys
import tempfile

from v4_rail import FIELDS, run
from v4_transient import BOOST, FUSE, adapt, library

R1 = (73.2, 74.1, 75, 75.9, 76.8)
R2 = (10, 10.2)
CELLS = (3.1, 3.7, 4.2)
CAPS = (16.418, 20.523)
EXTRA = ["TP4_mean_V", "J1_mean_V", "remote_mean_V"]
HEADER = ["group", "R1_k", "proxy_mV", *FIELDS, *EXTRA, "outer", "settled"]


def target(r1, r2, ref):
    # Opposing 0.1% tolerances and +/-20 nA sensitivity, R in kilohms.
    sign = {580: -1, 610: 1}[ref]
    top = r1 * (1 + sign * .001)
    return ref / 1000 * (1 + top / (r2 * (1 - sign * .001))) + sign * top * 20e-6


def dividers():
    for r1, r2 in product(R1, R2):
        low, high = (target(r1, r2, mv) for mv in (580, 610))
        yield r1, r2, round(low, 6), round(high, 6), low >= 4.8 and high <= 5.2, low >= 4.9 and high <= 5.1


def cases(group):
    if group == "caps":
        # Test the only pairs still inside the ideal outer window at both
        # ends. Larger totals are hypothetical biased values, not orders.
        for r1, r2, _, _, possible, _ in dividers():
            if possible:
                for cap, (cell, wire, ref) in product((30, 39), ((3.1, True, 580), (3.7, False, 610))):
                    yield r1, r2, ref, cell, cap, wire, 289
    elif group in ("trim", "heavy"):
        for ref, cell, cap, wire in product((580, 610), CELLS, CAPS, (False, True)):
            yield (76.8 if ref == 580 else 73.2), 10.2, ref, cell, cap, wire, (352 if group == "heavy" else 289)
    elif group == "recheck":
        # Repeat the weak-cell direct-load outlier and bracket the integration step.
        for dt in (10, 20, 30, 40):
            yield 73.2, 10.2, 610, 3.1, CAPS[0], False, 352, dt
        for ref, wire in product((580, 610), (False, True)):
            yield (76.8 if ref == 580 else 73.2), 10.2, ref, 3.4, CAPS[0], wire, 352, 20
    elif group == "refine":
        for dt in (5, 7.5):
            yield 73.2, 10.2, 610, 3.1, CAPS[0], False, 352, dt
        yield 75, 10, 610, 3.7, 30, False, 289, 20


def bounds(row, *, loaded=False):
    if row["status"] != "complete" or str(row["wire"]) not in ("False", "True"):
        raise ValueError(row)
    count = 3 if str(row["wire"]) == "True" else 2
    keys = EXTRA if loaded else ["min_running_V", "peak_V", "J1_min_V",
                                  "J1_max_V", "remote_min_V", "remote_max_V"]
    values = [float(row[k]) for k in keys[:count if loaded else 2 * count]]
    if not all(map(isfinite, values)):
        raise ValueError(row)
    return min(values), max(values)


def check(row):
    if row["status"] != "complete":
        return "incomplete", "incomplete"
    low, high = bounds(row)
    outer = low >= 4.8 and high <= 5.2
    low, high = bounds(row, loaded=True)
    dc = low >= 4.9 and high <= 5.1
    return ("pass" if outer else "fail"), ("pass" if dc else "fail")


def inputs(spec):
    r1, r2, ref, cell, cap, wire, ma, *override = spec
    effective = round(r2 * (target(r1, r2, ref) / .600 - 1), 6)
    dt = override[0] if override else (40 if ma == 289 else 20)
    return (cell, cap, wire, 0, dt, ma, effective, r2)


def test(job):
    folder, group, spec = job
    data = [group, spec[0], spec[2], *run((folder, inputs(spec)), include_means=True)]
    return [*data, *check(dict(zip(HEADER[:-2], data, strict=True)))]


GROUPS = ("caps", "trim", "heavy", "recheck", "refine")


def audit(path):
    with path.open(encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != HEADER:
            raise ValueError("Unexpected rail-window header")
        rows = list(reader)
    expected = {tuple(map(str, (g, s[0], s[2], *inputs(s))))
                for g in GROUPS for s in cases(g)}
    for row in rows:
        expected.remove(tuple(row[k] for k in HEADER[:HEADER.index("status")]))
        if row["status"] != "complete" or check(row) != (row["outer"], row["settled"]):
            raise ValueError(row)
        for key in (*FIELDS[FIELDS.index("peak_V"):], *EXTRA):
            if key.startswith("remote_") and row["wire"] == "False":
                if row[key] != "":
                    raise ValueError(f"Unexpected cable measurement at {key}")
            elif not isfinite(float(row[key])):
                raise ValueError(f"Invalid voltage at {key}")
        if not float(row["steady_min_V"]) <= float(row["TP4_mean_V"]) <= float(row["steady_max_V"]):
            raise ValueError(f"Loaded TP4 mean outside ripple range: {row}")
    if expected:
        raise ValueError(f"Missing {len(expected)} simulations")
    for group in GROUPS:
        sample = [r for r in rows if r["group"] == group]
        passed = sum(r["outer"] == r["settled"] == "pass" for r in sample)
        print(f"{group}: {passed}/{len(sample)} within both voltage windows")
        if group != "caps" and passed != len(sample):
            print("Electrical hold: investigate failed voltage cases before release.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("boost", type=Path)
    p.add_argument("fuse", type=Path)
    p.add_argument("group", choices=(*GROUPS, "all"))
    p.add_argument("--jobs", type=int, default=6)
    args = p.parse_args()
    a, b = adapt(library(args.boost, BOOST), library(args.fuse, FUSE))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(HEADER)
    with tempfile.TemporaryDirectory(prefix="v4window-") as tmp:
        root = Path(tmp)
        (root / "b3.lib").write_text(a)
        (root / "ef.lib").write_text(b)
        groups = GROUPS if args.group == "all" else (args.group,)
        jobs = [(root, g, spec) for g in groups for spec in cases(g)]
        with ProcessPoolExecutor(max_workers=args.jobs, max_tasks_per_child=1) as pool:
            for result in pool.map(test, jobs):
                writer.writerow(result)
                sys.stdout.flush()


if __name__ == "__main__":
    main()
