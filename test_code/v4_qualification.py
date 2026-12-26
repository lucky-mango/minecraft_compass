"""Audit stored switching results and simulate a controlled bench supply rise."""
import csv
from itertools import product
from pathlib import Path

import numpy as np

from v4_bias import biased_c17
from v4_power_check import hotplug
from v4_rail_window import audit as audit_window, bounds


def audit(name):
    path = Path(__file__).resolve().parents[1] / "KiCAD/v4/verification" / name
    with path.open(encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
    expected = set(product(["3.1", "3.7", "4.2"], ["False", "True"], ["580", "610"]))
    for row in rows:
        expected.remove((row["cell_V"], row["wire"], row["reference_proxy_mV"]))
        if row["status"] != "complete":
            raise ValueError(row)
    if expected:
        raise ValueError(expected)
    for r1 in sorted({row["fitted_R1_k"] for row in rows}):
        group = [row for row in rows if row["fitted_R1_k"] == r1]
        hard = [4.8 <= v <= 5.2 for row in group for v in bounds(row)]
        steady = [row for row in group if 4.9 <= float(row["steady_min_V"])
                  <= float(row["steady_max_V"]) <= 5.1]
        print(name, r1, "kOhm, all hard limits met", all(hard),
              "TP4 settled ripple inside target", len(steady), "/", len(group),
              min(float(row["steady_min_V"]) for row in group),
              max(float(row["steady_max_V"]) for row in group))


def ramp():
    cases = list(product([.025, .15, .30], [.1, .5, 1], [.5, 1.1],
                         [80, 100, 120], [.2475, .2525]))
    peaks = hotplug(50, cases, 11000, biased_c17, rise_us=10000)
    coarse = hotplug(100, cases, 11000, biased_c17, rise_us=10000)
    np.testing.assert_allclose(peaks, coarse, rtol=.001)
    print(len(cases), "ramp cases, maxima A, V, V, uJ, A", peaks.max(axis=1))


if __name__ == "__main__":
    audit("rail-corners.csv")
    audit("rail-trim.csv")
    audit_window(Path(__file__).resolve().parents[1] / "KiCAD/v4/verification/rail-window.csv")
    ramp()
