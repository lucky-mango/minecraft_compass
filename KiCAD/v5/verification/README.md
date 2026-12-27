# V5 verification record

28 December 2026. KiCad 9.0.4. The physical prototype has not been measured.

| Check | Result |
| --- | --- |
| [ERC](../exports/ERC.txt), [DRC and schematic parity](../exports/DRC.txt) | Zero reported violations, opens or mismatches after fill. No exclusions. |
| Outline and registration | V4 edge drawings and land geometry for U3, U4, IC1, J1 and J3 match. V4 files stayed unchanged during V5 generation. |
| Silkscreen | 46 R/C references at 0.8 × 0.8 mm with 0.15 mm strokes. 0.10 mm project silk clearance. Checked reference and probe text against drill centres. |
| [Gerber audit](vias.csv) | 89 vias across 24 nets, including 29 ground vias. No detected copper bridges or split via nets. Minimum drill edge to mask aperture 0.135 mm front and 0.0977 mm rear. Confirm tenting and registration with the fabricator. |
| Placement and purchasing | 49 front, 11 back, 37 order lines. 7 bare probes. The ZIP matches all 11 files in the Gerber directory. |
| Firmware | XIAO ESP32-C3 build passed. 361,436 bytes flash and 17,732 bytes static RAM. Host stubs passed 25 frames, sensor timeouts, short reads, overflow, recovery, USB inhibit, idle timing, GPIO4 selection, motion arm abort, KEY sequencing and register masks. |

## Power calculations

The [frame calculation](../exports/v5-matrix-load.csv) evaluates the actual 56-pixel frame writes. It assumes 0.7 mA per pixel idle, 16 mA per channel, 5 mA auxiliary output load and 85% conversion efficiency. It stresses full brightness even at 3.1 V. At most 10 pixels and 22 channels are active. The worst matrix average is 327.827 mA, with up to 391.2 mA instantaneous if PWM aligns. Estimated mean boost input reaches 632 mA at 3.1 V on TP2 and 5 V output. The XIAO branch is additional.

With R12 at 2.7 kΩ the estimated U5 current limit is 0.715–0.847 A. Only about 153 mA remains for the other branch at the high limit under a 1 A total constraint. This estimate assumes [JST SH](https://www.jst-mfg.com/product/index.php?lang=2&series=231) with suitable 28 AWG wiring. Measure total current, including boot and radio peaks. Do not extrapolate to all pixels white.

At 3.1 V input the aligned 2 kHz PWM model needs 4.51 µF effective capacitance for 200 mV droop at 5 V, or 7.93 µF at 5.2 V. This accounts only for charge deficit. The initial voltage, effective MLCC capacitance, wire drop, ESR, switching ripple and control response determine the real margins. The IP5306 data sheet provides typical performance. A validated switching model was unavailable. Neither the old TPS61023 simulations nor this calculation establishes V5 voltage compliance.

The [input model](../exports/v5-input.csv) covers the unchanged damping circuit. All 756 mismatch, temperature and drift cases passed the existing pulse screen at 55, 200 and 240 µF. Worst BAT peak was 4.621 V against a 4.694 V comparison threshold. Worst per-resistor power was 18.42 W and maximum per-resistor energy was 529 µJ in brief modeled pulses. The 324 bias sensitivity cases reached 4.295 V peak. Both tests cross-checked 5 and 10 ns integration. These are passive 4.2 V step estimates. They exclude contact bounce, XIAO and eFuse turn-on, capacitor parasitics and converter dynamics. Keep at least 55 µF effective across C17 and C23 together. Repeated-pulse aging remains unqualified.

## Required on the prototype

Use the procedure on page 6 of the [guide](../exports/V5_Compass_BOM_and_Power_Guide.pdf). Confirm the exact chip and pinout, exposed-pad soldering, no USB backfeed or unintended charging, cold start through U5, low battery behavior, standby drain and repeated shake wake. Check bus levels and leakage with U1 asleep or without input. Confirm D1 threshold separately from sensor activity. Verify heading with the inductor switching.

Measure TP4, TP7 and the matrix end over the usable cell range and all frames. Target 4.90–5.10 V steady and 4.80–5.20 V during regulated transients. Capture startup and shutdown overshoot, switch-node ringing, current-limit cycling and heating. Verify actual cable current, pack protection, pulse drift and DC bias before any production run.

## Repeat from repository root

Use KiCad 9 Python for the board check, system Python with Shapely 2 and NumPy for the remaining scripts, and a C++17 compiler for the host tests. V5 reuses V4 passive-model functions without writing V4 outputs.

```powershell
kicad-cli sch erc --exit-code-violations -o "$env:TEMP/v5-erc.txt" KiCAD/v5/v5.kicad_sch
kicad-cli pcb drc --schematic-parity --all-track-errors --exit-code-violations -o "$env:TEMP/v5-drc.txt" KiCAD/v5/v5.kicad_pcb
& "C:/Program Files/KiCad/9.0/bin/python.exe" test_code/v5_release_check.py
python test_code/v5_via_audit.py
python test_code/v5_power_check.py
g++ -std=c++17 -Itest_code/v5_host test_code/v5_host/main.cpp -o "$env:TEMP/v5-host.exe"
& "$env:TEMP/v5-host.exe"
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32C3:CDCOnBoot=default,DebugLevel=none firmware_v5
```
