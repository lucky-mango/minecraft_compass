"""Resistance mismatch, drift and temperature sensitivities. No aging prediction."""
import csv

import numpy as np

from v4_r16_pulse import CORNERS, EXPORTS, evaluate

# ±1% initial, ±4% long-term sensitivity (Vishay 20043 p. 1),
# ±1% temperature proxy for 100 ppm/K over 100 K. Include adverse sharing.
SCENARIOS = [("nominal", 1., 1.), ("initial", .99, 1.01), ("cold", .99**2, 1.01**2),
             ("low", .99**2*.96, .99**2*.96), ("high", 1.01**2*1.04, 1.01**2*1.04),
             ("one_low", .99**2*.96, 1.01**2*1.04), ("one_high", 1.01**2*1.04, .99**2*.96)]

if __name__ == "__main__":
    # Keep the failed former 47 uF floor visible alongside the revised minimum.
    with (EXPORTS / "v4-input-floor.csv").open("w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["bank_uF", "cases", "max_BAT_V", "at_or_above_4V694"])
        floors = [47, 50, 55, 60]
        screen = [(*c[:3], uf, r, peers) for uf in floors for _, r, peers in SCENARIOS
                  for c in CORNERS if c[3] == 55]
        for uf, group in zip(floors, np.split(evaluate(screen, 10), len(floors))):
            w.writerow([uf, len(group), round(group[:, 1].max(), 6), sum(group[:, 1] >= 4.694)])
    cases = [(*c, r, peers) for _, r, peers in SCENARIOS for c in CORNERS]
    data = evaluate(cases, 5)
    np.testing.assert_allclose(data, evaluate(cases, 10), rtol=.001)
    with (EXPORTS / "v4-r16-drift.csv").open("w", newline="") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow("scenario outlier_ohm peer_ohm cases max_BAT_V max_bank_A max_each_V max_each_A "
                   "max_each_W max_each_uJ max_equiv_us max_avg_W_at_1pct passed".split())
        for scenario, rows in zip(SCENARIOS, np.split(data, len(SCENARIOS))):
            w.writerow([*scenario, len(rows), *np.round(rows.max(axis=0)[1:-1], 6), int(rows[:, -1].sum())])
    print(len(data), "cases, maxima", data.max(axis=0))
    assert data[:, -1].all() and data[:, 1].max() < 4.694
