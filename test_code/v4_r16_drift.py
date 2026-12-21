"""Sensitivity of the V4 input network to RCWE0805 resistance changes.

Vishay 20019, supplier revision 24 Oct 2023 pp. 1-4. Each row is a
separate hypothetical endpoint, never a prediction of accumulated wear.
"""
import csv
from itertools import product
from pathlib import Path

import numpy as np

from v4_power_check import check_bom
from v4_r16_pulse import compare

EXPORTS = Path(__file__).resolve().parents[1] / "KiCAD/v4/exports"
NOMINAL = 0.120


def endpoints():
    # Start with each 1% incoming tolerance extreme. For the drift limits,
    # use the starting resistance as the reference, plus the fixed 0.5 mOhm.
    for sign in [-1, 1]:
        initial = NOMINAL * (1 + sign * 0.01)
        for name, fraction in [("overload", 0.005), ("pulse_boundary", 0.01),
                               ("life", 0.02)]:
            yield name, initial, initial + sign * (fraction * initial + 0.0005)
    # Separate reversible change, using the positive 100 ppm/K coefficient.
    yield "25_to_125_C", NOMINAL, NOMINAL * (1 + 100e-6 * 100)


def main():
    check_bom()
    with (EXPORTS / "v4-BOM.csv").open(encoding="utf-8-sig") as f:
        assert [r["Part number"] for r in csv.DictReader(f)
                if r["References"] == "R16, R22"] == ["RCWE0805R120FKEA"]
    corners = list(endpoints())
    harness = list(product([0.025, 0.05, 0.15, 0.30], [0.1, 0.5, 1.0],
                           [0.5, 1, 1.1], [48, 200, 240]))
    cases = [(*h, 2 * resistance) for _, _, resistance in corners for h in harness]
    data = compare(cases, 5)
    np.testing.assert_allclose(data, compare(cases, 10), rtol=0.001)
    with (EXPORTS / "v4-r16-drift.csv").open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(["scenario", "initial_mOhm", "assumed_mOhm", "cases",
                         "max_peak_A", "max_peak_V", "max_peak_W", "max_energy_mJ",
                         "min_single_power_ratio_2023", "max_required_Umax_V",
                         "equiv_us_at_max_peak_V"])
        for (name, initial, resistance), rows in zip(corners, np.split(data, len(corners))):
            # Independent extrema can occur on different harnesses.
            ratio = rows[:, -2] / rows[:, 7]
            results = [initial * 1000, resistance * 1000, len(rows),
                       *rows[:, 5:9].max(axis=0), ratio.min(), rows[:, -1].max(),
                       rows[rows[:, 6].argmax(), 9]]
            writer.writerow([name, *(round(x, 6) for x in results)])
    print(len(cases), "sensitivity cases. Curves unchanged, no thermal or aging model.")
    print((EXPORTS / "v4-r16-drift.csv").read_text())


if __name__ == "__main__":
    main()
