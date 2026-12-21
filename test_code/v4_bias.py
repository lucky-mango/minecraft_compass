"""C17 charging sensitivity and an independent phase-by-phase matrix budget check."""
from itertools import product

import numpy as np

from v4_matrix_load import frames, screen
from v4_power_check import hotplug, matrix_budget_ma


def biased_c17(voltage, scale):
    # Approximate readings, Murata GRM31CR61A107ME05L chart p. 2, 25 C, 0.5 Vrms.
    # Use the small-signal curve as differential C. See KiCAD/v4/verification.
    volts = [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.2, 4.5, 5, 6, 8, 10]
    uf = [93, 89, 80, 69, 59, 49, 42, 36, 32, 30, 28, 25, 21, 15, 11]
    return np.interp(np.abs(voltage), volts, uf) * 2 * scale / 100  # C17 and C23 in parallel


def bias_screen():
    # The fourth field is percent of the typical curve when using biased_c17.
    cases = list(product([0.025, 0.05, 0.15, 0.30], [0.1, 0.5, 1.0],
                         [0.5, 1, 1.1], [80, 100, 120], [0.2376, 0.24, 0.2424]))
    peaks = hotplug(5, cases, 400, biased_c17)
    np.testing.assert_allclose(peaks, hotplug(10, cases, 400, biased_c17), rtol=0.001)
    r16 = np.array(cases)[:, 4]
    print(len(cases), "C17 curve cases. 80/100/120 percent are sensitivities only.")
    print("C17 + C23 at 4.2 V (uF)", biased_c17(4.2, np.array([80, 100, 120])))
    print("Max BAT V, branch A, each resistor W, each energy uJ",
          peaks[1].max(), peaks[4].max(), (peaks[4]**2 * r16).max()/2, peaks[3].max()/2)
    for scale in [80, 100, 120]:
        group = np.flatnonzero(np.array(cases)[:, 3] == scale)
        worst = group[peaks[1, group].argmax()]
        print("Peak BAT V, count above 4.694 V, worst inputs", peaks[1, worst],
              np.count_nonzero(peaks[1, group] > 4.694), cases[worst])


def pwm_replay():
    rows = list(screen())
    assert len(rows) == 75
    for page, codes in frames():
        duty = np.arange(255)[:, None] < np.array(codes)[None, :]
        load = 56 * 0.7 + 16 * duty.sum(axis=1)
        for row in (r for r in rows if r[0] == page):
            np.testing.assert_allclose([load.mean(), load.max()], row[3:5], atol=0.00051)
            for volts, index in [(5, 7), (5.165, 11)]:
                deficit = np.maximum(load - matrix_budget_ma(row[1], volts), 0)
                np.testing.assert_allclose(deficit.mean() * 500 / 200, row[index], atol=0.00051)
    print("255-phase matrix replay matched", len(rows), "budget cases")


if __name__ == "__main__":
    pwm_replay()
    bias_screen()
