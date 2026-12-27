"""V5 matrix load screen. Run from the repository root with Python 3 and NumPy.

Use the pixels actually written by showPage and integer Adafruit brightness
scaling. Compare average demand with a deliberately severe synchronized-PWM
case. This is a charge budget, not a converter control-loop simulation.
"""
import csv
import re
from pathlib import Path

import numpy as np

# Only the passive input circuit and eFuse calculation are shared.
from v4_power_check import AUX_MA, EFFICIENCY, J3_AMPS, matrix_budget_ma, input_limits
from v4_bias import bias_screen
from v4_r16_pulse import CORNERS, evaluate
from v4_r16_drift import SCENARIOS

EXPORTS = Path(__file__).resolve().parents[1] / "KiCAD/v5/exports"


def check_bom():
    with (EXPORTS / "v5-BOM.csv").open() as f:
        values = {r: row["Value"] for row in csv.DictReader(f) for r in row["References"].split()}
    assert len(values) == 60
    for ref, value in {"R12": "2.7k", "C17": "100uF 10V", "C23": "100uF 10V",
                       "C16": "1uF", "C15": "3.3nF", "U1": "IP5306-I2C",
                       "R13": "0R", "R14": "0R", "R15": "0R"}.items():
        assert values[ref] == value
    assert all(values[r] == "1R HP" for r in ["R16", "R22", "R23", "R24"])


def damping():
    cases = [(*corner, first, peers) for _, first, peers in SCENARIOS for corner in CORNERS]
    data = evaluate(cases, 5)
    np.testing.assert_allclose(data, evaluate(cases, 10), rtol=.001)
    with (EXPORTS / "v5-input.csv").open("w", newline="") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow("scenario cases peak_BAT_V peak_bank_A peak_one_W max_one_uJ pulse_screen_passes".split())
        for (label, _, _), rows in zip(SCENARIOS, np.split(data, len(SCENARIOS))):
            w.writerow([label, len(rows), *np.round(rows.max(axis=0)[[1,2,5,6]], 5), int(rows[:, -1].sum())])
    print("Input cases, max BAT voltage, max W per resistor", len(data), max(data[:, 1]), max(data[:, 5]))
    assert data[:, -1].all() and data[:, 1].max() < 4.694
    bias_screen()



def frames():
    path = Path(__file__).resolve().parents[1] / "firmware_v5/firmware_v5.ino"
    code = re.sub(r"//[^\n]*|/\*.*?\*/", "", path.read_text(encoding="utf-8"), flags=re.S)
    brightness = int(re.search(r"int BRIGHTNESS = (\d+);", code)[1])
    count = int(re.search(r"int LED_COUNT = (\d+);", code)[1])
    assert brightness == 255 and count == 56 and "strip.setBrightness(BRIGHTNESS)" in code
    colors = {name: [int(x) for x in rgb.split(",")]
              for name, rgb in re.findall(r"#define\s+(\w+)\s+strip.Color\(([\d, ]+)\)", code)}
    pages = dict(re.findall(r"const LEDState (page\d+)\[\] = \{(.*?)\};", code, re.S))
    order = re.findall(r"page\d+", re.search(r"pages\[\] = \{(.*?)\};", code, re.S)[1])
    assert len(set(order)) == len(order) == len(pages) == 25
    for page in order:
        pixels = {}
        entries = re.findall(r"\{\s*(\d+),\s*(\w+)\s*\}", pages[page])
        assert entries and len(entries) == pages[page].count("{")
        for index, color in entries:
            assert 0 <= int(index) < count
            pixels[int(index)] = colors[color]
        yield page, [(v * (brightness + 1)) >> 8 for rgb in pixels.values() for v in rgb if v]


def aligned_charge(codes, budget_ma):
    # 2 kHz boundary. The longest over-budget interval starts at phase zero
    # when all channels turn on together. Full value uses 255 duty steps.
    deficit_nc = 0
    last = 0
    for end in sorted(set(codes)):
        load_ma = 56 * 0.7 + 16 * sum(v >= end for v in codes)
        deficit_nc += max(0, load_ma - budget_ma) * (end - last) * 500 / 255
        last = end
    return deficit_nc


def screen():
    check_bom()
    for page, codes in frames():
        mean = 56 * 0.7 + 16 * sum(codes) / 255
        peak = 56 * 0.7 + 16 * len(codes)
        for vin in (3.1, 3.7, 4.2):
            budget = matrix_budget_ma(vin)
            high_v_budget = matrix_budget_ma(vin, 5.2)
            assert mean < high_v_budget, f"{page} exceeds the average budget at {vin} V"
            branch_ma = (mean + AUX_MA) * 5 / (vin * EFFICIENCY)
            charge = aligned_charge(codes, budget)
            # Nominal 5.0 V PWM rail to 4.80 V target, no ESR or wire losses.
            yield [page, vin, len(codes), round(mean, 3), round(peak, 3),
                   round(budget, 3), round(charge / 1000, 3), round(charge / 200, 3),
                   round(branch_ma, 3), round(J3_AMPS * 1000 - branch_ma, 3),
                   round(high_v_budget, 3), round(aligned_charge(codes, high_v_budget) / 200, 3)]


if __name__ == "__main__":
    rows = list(screen())
    path = Path(__file__).resolve().parents[1] / "KiCAD/v5/exports/v5-matrix-load.csv"
    with path.open("w", encoding="utf8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["frame", "vin_V", "active_channels", "matrix_mean_mA",
                         "aligned_peak_mA", "estimated_5V_budget_mA",
                         "aligned_deficit_uC", "effective_uF_for_200mV",
                         "estimated_boost_input_mean_mA", "J3_remaining_at_mean_mA",
                         "budget_at_5V2_mA", "effective_uF_for_200mV_at_5V2"])
        writer.writerows(rows)
    print("Worst aligned charge deficit at 5 V, by TP2 voltage")
    for vin in (3.1, 3.7, 4.2):
        worst = max((row for row in rows if row[1] == vin), key=lambda row: row[6])
        print(vin, "V", worst[0] if worst[6] else "no deficit", worst[6], "uC", worst[7], "uF")
    print("Max mean mA", max(row[3] for row in rows))
    print("Max boost mean input at 5.0 V (mA)", max(row[8] for row in rows))
    print("Max effective uF at 5.2 V for 200 mV droop", max(row[11] for row in rows))
    print("Estimated U5 limit (A)", input_limits())
    damping()
