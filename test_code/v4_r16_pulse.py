"""Per-element screen for four parallel CRCW0805-HP resistors. No hardware."""
import csv
from itertools import product
from pathlib import Path

import numpy as np

from v4_power_check import check_bom, hotplug

EXPORTS = Path(__file__).resolve().parents[1] / "KiCAD/v4/exports"
CORNERS = list(product([.025, .05, .15, .30], [.1, .5, 1.0], [.5, 1, 1.1], [55, 200, 240]))


def evaluate(cases, step_ns):
    # The first element may be an outlier. Other three resistances are equal.
    single, peer = np.array(cases).T[-2:]
    bank = 1 / (1 / single + 3 / peer)
    circuit = [(*c[:4], r) for c, r in zip(cases, bank)]
    peak = hotplug(step_ns, circuit, duration_us=400)
    voltage = peak[4] * bank
    minimum = np.minimum(single, peer)
    power = voltage**2 / minimum
    energy = peak[3] * bank / minimum
    width = energy / power
    # Conservative common rectangle inside both curves, Vishay 20043 pp. 5-6.
    # 1-100 us equivalent width, 30 W, 150 V. P70 = 0.5 W. Screen only.
    passed = ((width >= 1) & (width <= 100) & (power <= 30) & (voltage <= 150)
              & (power * .01 <= .5))
    return np.column_stack((bank, peak[1], peak[4], voltage, voltage / minimum,
                            power, energy, width, power * .01, passed))


if __name__ == "__main__":
    check_bom()
    cases = [(*c, r, r) for c in CORNERS for r in (.99, 1., 1.01)]
    data = evaluate(cases, 5)
    np.testing.assert_allclose(data, evaluate(cases, 10), rtol=.001)
    with (EXPORTS / "v4-r16-pulse.csv").open("w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow("lead_ohm lead_uH C16_uF bank_uF outlier_ohm peer_ohm bank_ohm BAT_V bank_A each_V "
                   "worst_A worst_W worst_uJ equiv_us avg_W_at_1pct screen_pass".split())
        for case, result in zip(cases, data):
            w.writerow([*case, *np.round(result, 7)])
    print(len(data), "cases, maxima", data.max(axis=0), "width min", data[:, 7].min())
    assert data[:, -1].all() and data[:, 1].max() < 4.694
