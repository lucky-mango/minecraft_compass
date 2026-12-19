"""Compare V4 battery insertion with the Vishay RCWE0805 pulse-power plots.

Run from the repository root. The repetition ratios below are comparisons of
independent square pulses, not a prediction of what contact bounce looks like.
"""
import csv
from itertools import product
from pathlib import Path

import numpy as np

from v4_power_check import check_bom, hotplug, plug_cases

# Approximate chart readings in W, read from Vishay document 20019
# (16 Dec 2026), red 0805 traces on pp. 3-5, https://www.vishay.com/docs/20019/rcwe.pdf
# Equal peak voltage and energy method, https://www.vishay.com/docs/20103/geninfo.pdf
WIDTH_US = [1, 5, 10, 15, 20, 30, 50, 100]
CURVES = {
    "single": [1440, 350, 190, 147, 122, 94, 68, 44],
    "1:100": [192, 92, 64, 49.5, 40, 30, 21, 14],
    "1:1000": [336, 124, 80, 60, 49, 36, 25, 17],
    "1:10000": [720, 215, 128, 94, 74, 53, 36, 24],
}


def compare(cases, step_ns):
    # Extend beyond the existing 200 us check to include the slower RC tails.
    peak = hotplug(step_ns, cases, duration_us=400)
    resistance = np.array(cases)[:, 4]
    watts = peak[4]**2 * resistance
    width = peak[3] / watts  # microjoules / watts
    if width.min() < WIDTH_US[0] or width.max() > WIDTH_US[-1]:
        raise ValueError("Equivalent pulse outside digitised range")
    curves = [np.exp(np.interp(np.log(width), np.log(WIDTH_US), np.log(w)))
              for w in CURVES.values()]
    return np.column_stack((cases, peak[4], peak[4] * resistance,
                            watts, peak[3] / 1000, width, *curves))


def main():
    check_bom()
    base = plug_cases()
    # Sensitivity only: 25 mOhm lead, larger C16/C17 and +/-1% R16.
    cases = list(product([0.025, 0.05, 0.15, 0.30], [0.1, 0.5, 1.0],
                         [0.5, 1, 1.1], [47, 100, 120], [0.2178, 0.22, 0.2222]))
    data = compare(cases, 5)
    np.testing.assert_allclose(data, compare(cases, 10), rtol=0.001)
    baseline = [case in base for case in cases]
    assert sum(baseline) == 36
    print("Curve ratios do not verify voltage, temperature or contact bounce.")
    for label, rows in [("Original", data[baseline]), ("Extended", data)]:
        print(label, len(rows), "cases. Peak A, V, W and energy mJ", rows[:, 5:9].max(axis=0))
        for i, name in enumerate(CURVES):
            ratios = rows[:, 10+i] / rows[:, 7]
            print(name, "minimum ratio", round(min(ratios), 2),
                  "below curve", sum(ratios > 1), "of", len(rows))
            if name != "single":
                period_ratio = int(name.split(":")[1])
                average = rows[:, 7] / period_ratio
                print("  Also within 0.25 W at 70 C:",
                      sum((ratios > 1) & (average <= 0.25)), "of", len(rows))
    path = Path(__file__).resolve().parents[1] / "KiCAD/v4/exports/v4-r16-pulse.csv"
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["baseline", "lead_ohm", "lead_uH", "C16_uF", "C17_uF", "R16_ohm",
                         "peak_A", "peak_V", "peak_W", "energy_mJ", "equiv_us",
                         "approx_single_W", "approx_1_in_100_W", "approx_1_in_1000_W",
                         "approx_1_in_10000_W"])
        for original, row in zip(baseline, data):
            writer.writerow([int(original), *np.round(row, 6)])


if __name__ == "__main__":
    main()
