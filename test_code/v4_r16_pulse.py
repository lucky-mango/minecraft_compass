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
# Supplier copy of Vishay 20019 (24 Oct 2023), p. 3, lower orange
# RCWE0805 line. These are the first three vertices on log-log axes.
# This revision has no repetitive-pulse plots.
SUPPLIER_US = [1, 10, 100]
SUPPLIER_W = [1440, 190.9, 43.82]


def compare(cases, step_ns):
    # Extend beyond the existing 200 us check to include the slower RC tails.
    peak = hotplug(step_ns, cases, duration_us=400)
    resistance = np.array(cases)[:, 4] / 2  # equal series pair, report each part
    watts = peak[4]**2 * resistance
    width = peak[3] / 2 / watts  # microjoules / watts
    if width.min() < WIDTH_US[0] or width.max() > WIDTH_US[-1]:
        raise ValueError("Equivalent pulse outside digitised range")
    curves = [np.exp(np.interp(np.log(width), np.log(WIDTH_US), np.log(w)))
              for w in CURVES.values()]
    supplier = np.exp(np.interp(np.log(width), np.log(SUPPLIER_US), np.log(SUPPLIER_W)))
    voltage = peak[4] * resistance
    # Invert the p. 3 pulse-voltage equation with duration in seconds.
    # Required Umax is a question for Vishay, not an assigned part rating.
    required_umax = voltage / (1 + 2.5 / (1 + 100 * width * 1e-6))
    return np.column_stack((cases, peak[4], voltage, watts, peak[3] / 2000,
                            width, *curves, supplier, required_umax))


def main():
    check_bom()
    exports = Path(__file__).resolve().parents[1] / "KiCAD/v4/exports"
    with (exports / "v4-BOM.csv").open(encoding="utf-8-sig") as f:
        r16 = [r["Part number"] for r in csv.DictReader(f) if set(r["References"].replace(",", " ").split()) == {"R16", "R22"}]
    if r16 != ["RCWE0805R120FKEA"]:
        raise ValueError("Recheck pulse curves for the fitted R16 part number")
    base = plug_cases()
    # Sensitivity only: 25 mOhm lead, larger C16 and capacitor bank and +/-1% R16.
    cases = list(product([0.025, 0.05, 0.15, 0.30], [0.1, 0.5, 1.0],
                         [0.5, 1, 1.1], [48, 200, 240], [0.2376, 0.24, 0.2424]))
    data = compare(cases, 5)
    np.testing.assert_allclose(data, compare(cases, 10), rtol=0.001)
    baseline = [case in base for case in cases]
    assert sum(baseline) == 36
    print("Curve ratios do not verify voltage, temperature or contact bounce.")
    for label, rows in [("Original", data[baseline]), ("Extended", data)]:
        print(label, len(rows), "cases. Peak A, V, W and energy mJ", rows[:, 5:9].max(axis=0))
        ratio = rows[:, -2] / rows[:, 7]
        worst = rows[ratio.argmin()]
        print(f"2023 single pulse: {sum(ratio > 1)}/{len(rows)} below curve. "
              f"Lowest ratio {ratio.min():.2f} ({worst[-2]:.1f} W vs "
              f"{worst[7]:.1f} W at {worst[9]:.2f} us)")
        print(f"Required Umax across this set: {rows[:, -1].max():.4f} V")
        for i, name in enumerate(CURVES):
            ratios = rows[:, 10+i] / rows[:, 7]
            print(name, "minimum ratio", round(min(ratios), 2),
                  "below curve", sum(ratios > 1), "of", len(rows))
            if name != "single":
                period_ratio = int(name.split(":")[1])
                average = rows[:, 7] / period_ratio
                print("  Also within 0.25 W at 70 C:",
                      sum((ratios > 1) & (average <= 0.25)), "of", len(rows))
    path = exports / "v4-r16-pulse.csv"
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["baseline", "lead_ohm", "lead_uH", "C16_uF", "bank_uF", "pair_ohm",
                         "peak_A", "peak_V", "peak_W", "energy_mJ", "equiv_us",
                         "approx_single_W", "approx_1_in_100_W", "approx_1_in_1000_W",
                         "approx_1_in_10000_W", "approx_2023_single_W", "required_Umax_V"])
        for original, row in zip(baseline, data):
            writer.writerow([int(original), *np.round(row, 6)])


if __name__ == "__main__":
    main()
