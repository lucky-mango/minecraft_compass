"""V4 matrix load screen. Run from the repository root with Python 3 and NumPy.

Use the pixels actually written by showPage and integer Adafruit brightness
scaling. Compare average demand with a deliberately severe synchronized-PWM
case. This is a charge budget, not a converter control-loop simulation.
"""
import csv
import re
from pathlib import Path

from v4_power_check import AUX_MA, EFFICIENCY, J3_AMPS, check_bom, matrix_budget_ma


def frames():
    path = Path(__file__).resolve().parents[1] / "firmware_v4/firmware_v4.ino"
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
            high_v_budget = matrix_budget_ma(vin, 5.165)
            assert mean < high_v_budget, f"{page} exceeds the average budget at {vin} V"
            branch_ma = (mean + AUX_MA) * 5 / (vin * EFFICIENCY)
            charge = aligned_charge(codes, budget)
            # Nominal 4.95 V PWM rail to 4.75 V target, no ESR or wire losses.
            yield [page, vin, len(codes), round(mean, 3), round(peak, 3),
                   round(budget, 3), round(charge / 1000, 3), round(charge / 200, 3),
                   round(branch_ma, 3), round(J3_AMPS * 1000 - branch_ma, 3),
                   round(high_v_budget, 3), round(aligned_charge(codes, high_v_budget) / 200, 3)]


if __name__ == "__main__":
    rows = list(screen())
    path = Path(__file__).resolve().parents[1] / "KiCAD/v4/exports/v4-matrix-load.csv"
    with path.open("w", encoding="utf8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["frame", "vin_V", "active_channels", "matrix_mean_mA",
                         "aligned_peak_mA", "estimated_5V_budget_mA",
                         "aligned_deficit_uC", "effective_uF_for_200mV",
                         "estimated_boost_input_mean_mA", "J3_remaining_at_mean_mA",
                         "budget_at_5V165_mA", "effective_uF_for_200mV_at_5V165"])
        writer.writerows(rows)
    print("Worst aligned charge deficit at 5 V, by TP2 voltage")
    for vin in (3.1, 3.7, 4.2):
        worst = max((row for row in rows if row[1] == vin), key=lambda row: row[6])
        print(vin, "V", worst[0] if worst[6] else "no deficit", worst[6], "uC", worst[7], "uF")
    print("Max mean mA", max(row[3] for row in rows))
