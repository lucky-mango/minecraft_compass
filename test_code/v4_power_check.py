"""V4 design estimates. Run with Python 3 and NumPy. No hardware is driven."""

from itertools import product
from pathlib import Path
import csv

import numpy as np


R12_OHMS = 2700
EFFICIENCY = 0.85
AUX_MA = 5.0  # U2, U6, D1 and the feedback network. XIAO is on R14.
J3_AMPS = 1.0  # JST SH with 28 AWG. Verify the actual pack and harness.


def input_limits():
    """TPS2595 equation 4. Estimated corners, not characterised 1S limits."""
    def limit(tolerance):
        return 2000 / (R12_OHMS * (1 + tolerance)) + 0.04

    return limit(0.01) * 0.925, limit(0), limit(-0.01) * 1.075


def matrix_budget_ma(vin, vout=5.0):
    """VIN at TP2 under load, after battery, harness and eFuse drops."""
    return 1000 * vin * input_limits()[0] * EFFICIENCY / vout - AUX_MA


def check_bom():
    path = Path(__file__).resolve().parents[1] / "KiCAD/v4/exports/v4-BOM.csv"
    with path.open(encoding="utf-8-sig") as f:
        values = {ref.strip(): row["Value"] for row in csv.DictReader(f)
                  if row["Assembly"] == "Fit" for ref in row["References"].split(",")}
    for ref, expected in {
        "C24": "22uF", "C15": "3.3nF", "R6": "100k", "R7": "100k",
        "C1": "10uF", "C11": "100nF",
        "R1": "75k 0.1%", "R2": "10.2k 0.1%", "R10": "31.6k 0.1%", "R11": "10k 0.1%",
        "R12": f"{R12_OHMS / 1000:g}k",
        **{r: "1R HP" for r in ("R16", "R22", "R23", "R24")}, "C23": "100uF 10V", "C16": "1uF", "C17": "100uF 10V",
        "U1": "TPS61023DRLR", "U5": "TPS259573DSGR",
        "U2": "SN74AHCT1G125DBVR", "U6": "TCM809LENB713",
        "C2": "22uF", "C3": "22uF", "C18": "100nF", "C20": "100nF",
        "R17": "100R", "R19": "4.7k", "R9": "47k", "R15": "0R",
    }.items():
        if values.get(ref) != expected:
            raise ValueError(f"Recheck assumptions for {ref} before using this calculation")


def plug_cases():
    return list(product([0.05, 0.15, 0.30], [0.1, 0.5, 1.0], [0.5, 1], [55, 200], [0.25]))


def hotplug(step_ns, cases=None, duration_us=200, c17_curve=None, rise_us=0):
    # Ideal 4.2 V step or linear ramp through the lead. At BAT, C16
    # shunts the resistor bank in series with C17 || C23. R13 is fitted. Ignore XIAO, eFuse
    # turn-on, protection cutoff, contact bounce and capacitor parasitics.
    # Time in us, L in uH, C in uF, R in ohms and energy in uJ.
    r, inductance, c16, c17, r16 = np.array(plug_cases() if cases is None else cases).T
    dt = step_ns / 1000

    def derivative(state, time_us):
        current, bat, reservoir, _ = state
        branch = (bat - reservoir) / r16
        capacitance = c17 if c17_curve is None else c17_curve(reservoir, c17)
        source = 4.2 * min(time_us / rise_us, 1) if rise_us else 4.2
        return np.array([(source - current * r - bat) / inductance,
                         (current - branch) / c16, branch / capacitance, branch**2 * r16])

    state = np.zeros((4, len(r)))
    peak = np.zeros((5, len(r)))
    for index in range(round(duration_us / dt)):
        t = index * dt
        k1 = derivative(state, t)
        k2 = derivative(state + dt * k1 / 2, t + dt / 2)
        k3 = derivative(state + dt * k2 / 2, t + dt / 2)
        k4 = derivative(state + dt * k3, t + dt)
        state += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        np.maximum(peak[:4], state, out=peak[:4])
        np.maximum(peak[4], np.abs(state[1] - state[2]) / r16, out=peak[4])
    return peak


def compensation_and_ramp():
    # TI TPS61023 eq. 10. A zero near 1 kHz does not prove phase margin.
    zero = 1 / (2 * np.pi * 75e3 * 220e-12)
    print(f"C12 not fitted. Optional 220 pF zero {zero:.1f} Hz, tolerance-only range "
          f"{zero/(1.001*1.05):.1f} to {zero/(0.999*0.95):.1f} Hz")
    print("C2 + C3 + C24 at 5 V: ~20.52 uF typical from Samsung's bias curve. "
          "71.6 uF including the matrix is the nameplate total only.")
    # TPS2595 eq. 3. Isolate the passive C1 + C11 charging component.
    # Table 7.6 gives 10 V/ms typical at 3.3 V with 3300 pF and a 1 uF load.
    # No converter, matrix startup, temperature or DC bias model.
    for factor in (0.95, 1.0, 1.05):
        slew = 42000 / (3300 * factor)
        print(f"C15 {3300*factor:.0f} pF: ideal {slew:.2f} V/ms, "
              f"10.1 uF charging current {10.1*slew:.1f} mA, "
              f"3.1/3.7/4.2 V full ramps (us) "
              + "/".join(f"{vin*1000/slew:.0f}" for vin in (3.1, 3.7, 4.2)))


if __name__ == "__main__":
    check_bom()
    compensation_and_ramp()
    for mode, ref in [("PWM", 0.595), ("PFM", 0.601)]:
        print(f"{mode} typical {ref * (1 + 75/10.2):.3f} V")
    for label, ratio, tol, low, high in [
        ("V5 PWM", 75/10.2, 0.001, 0.580, 0.610),
        ("U5 OV rising", 3.16, 0.001, 1.13, 1.27),
    ]:
        k = (1 + tol) / (1 - tol)
        print(f"{label} divider only {low*(1+ratio/k):.3f} to {high*(1+ratio*k):.3f} V")
    low, nominal, high = input_limits()
    print(f"U5 estimated min/typ/max {low:.4f}/{nominal:.4f}/{high:.4f} A")
    print(f"At upper limit, J3 remaining for R14 and other loads: {1000*(J3_AMPS-high):.1f} mA")
    for vin in [3.1, 3.7, 4.2]:
        print(f"{vin} V at TP2: {matrix_budget_ma(vin):.1f} mA for matrix at 5 V")
    peak = hotplug(5)
    np.testing.assert_allclose(peak, hotplug(10), rtol=0.001)
    print(f"{peak.shape[1]} hypothetical steps. Peak BAT {peak[1].min():.3f} to {peak[1].max():.3f} V")
    print(f"Max lead current {peak[0].max():.2f} A, bank energy {peak[3].max():.1f} uJ over 200 us")
    print(f"Max bank current {peak[4].max():.2f} A during the simulated edge")
