# V4 output voltage and R1 selection

**Hold production and battery testing.** Keep R1 at 75 kΩ, R2 at 10.2 kΩ (both 0603, 0.1%) and C12 empty for the first bench test. Keep three identical CL10A226MO7JZNC 22 µF 0603 parts at C2, C3 and C24. No copper, protection, firmware or fitted part changed.

## Choosing a resistor on the bench

Use a current-limited lab setup, a scope with short ground returns and the [power-up sequence](reconnect.md#choosing-r1). If these are unavailable, have a lab run the tests. A series resistor and meter can screen for faults but cannot qualify load steps. Disconnect USB, isolate R14 and R15 and test TP4 with a controlled load first. Power down between changes. Refit R14 then R15 in stages only after each stage passes. Test the connector under a dummy load before adding the actual matrix.

| Repeated observation | Next step |
| --- | --- |
| Loaded TP4 stays at 4.90–5.10 V | Keep 75 kΩ. Check the other nodes and transients separately. |
| Loaded TP4 consistently above 5.10 V | Check the fitted values and FB joints. If correct, try **73.2 kΩ** in place of R1. |
| Loaded TP4 consistently below 4.90 V | Rule out input sag and U5 limiting. If the setpoint is low, try **76.8 kΩ** in place of R1. |
| Only J1 or the matrix is low | Check R15, the cable, contacts and ground return. Raising TP4 could overdrive the unloaded board. |
| Only a spike, dip or intermittent collapse fails | Stop. Capture TP2, TP4, J1 and load current together. Check wiring, current limiting, effective output capacitance and loop response. Leave R1 alone. |

The two [optional replacements](../exports/v4-shopping-list.csv) fit the same position. Never combine them. Each moves the nominal setpoint by about 105 mV. Selection by reference endpoint in simulation assumes advance knowledge of the offset. A real unit may behave differently over temperature or load. Retest after any replacement.

At 3.1, 3.4, 3.7 and 4.2 V input record TP4, J1 pin 2 (TP7) and the matrix input against local ground. Require **4.90–5.10 V settled** and **4.80–5.20 V during operation** at every connected node. Capture startup peaks, idle, load application and release, all 25 frames, brightness changes and controlled reconnects. Include cold and warm tests, J3 total current, supply limiting and temperature. Stop for excursions, cycling, resets or heat. A passing measurement on one unit does not qualify other units.

## Why a fixed divider cannot meet the settled target

[TI table 6.5](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=5) gives 580–610 mV for the PWM reference. Even with ideal resistors, the gain 1 + R1/R2 must be at least 4.90/0.580 = 8.448 and at most 5.10/0.610 = 8.361. These requirements conflict. TI specifies no PFM reference maximum. The earliest specified overvoltage trip is 5.5 V, above the requested 5.20 V ceiling.

Calculated endpoints below include opposing ±0.1% tolerances and a ±20 nA feedback leakage sensitivity times the actual upper resistance. These numbers represent DC setpoints before wiring loss and switching effects. A tick only admits a pair to the capacitor comparison.

| R1 (kΩ) | R2 (kΩ) | Low (V) | High (V) | Within 4.80–5.20 V |
| ---: | ---: | ---: | ---: | :---: |
| 73.2 | 10 | 4.816 | 5.086 | ✓ |
| 73.2 | 10.2 | 4.733 | 4.998 | — |
| 74.1 | 10 | 4.868 | 5.141 | ✓ |
| 74.1 | 10.2 | 4.784 | 5.052 | — |
| 75 | 10 | 4.920 | 5.196 | ✓ |
| 75 | 10.2 | 4.835 | 5.106 | ✓ |
| 75.9 | 10 | 4.972 | 5.251 | — |
| 75.9 | 10.2 | 4.886 | 5.160 | ✓ |
| 76.8 | 10 | 5.024 | 5.306 | — |
| 76.8 | 10.2 | 4.937 | 5.214 | — |

[Samsung's bias data](https://product.samsungsem.com/mlcc/CL10A226MO7JZN.do) underlies the existing 20.523 µF typical combined estimate and 16.418 µF sensitivity at 5 V. The 30 and 39 µF trials assume three equal capacitors providing 10 or 13 µF **each after bias**. No substitute was qualified. More capacitance cannot correct the divider's DC error. [TI section 8.2.2.4](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=15) discusses a 1 kHz zero above 40 µF. The existing 220 pF option at 75 kΩ creates a 9.65 kHz zero. There is no measured phase margin supporting it here. Keep C12 open. See the [earlier C12 comparison](dividers.csv).

## Switching evidence

The rerun matched all 12 [fixed-divider rows](rail-corners.csv). At 3.7 V with the high reference proxy, direct load and 16.418 µF, TP4 peaked at **5.24032 V** on release and J1 reached **5.23893 V**. Six high-reference cases failed locally. Three low-reference wired cases failed only at the matrix, down to **4.78175 V**. Across wired cases the remote peak reached **5.22225 V**. The [15 nominal cases](rail.csv) still pass the outer window, including the remote node.

All **79** new transients completed, including the repeats. Passing requires both the operating window and the loaded mean at all connected nodes.

| Group | Passed | What changed |
| --- | ---: | --- |
| caps | 2/20 | Five fixed pairs at 30 and 39 µF, each at low reference with 3.1 V wired and high reference with 3.7 V direct. No pair passed both endpoints at either capacitance. |
| trim | 24/24 | For 580 mV use 76.8 kΩ, for 610 mV use 73.2 kΩ. R2 stays 10.2 kΩ. At 289 mA additional load, operating range was 4.88316–5.13543 V and loaded means were 4.92493–5.03753 V. |
| heavy | 23/24 | Same combinations with a 352 mA step. All 12 wired cases passed, spanning 4.86469–5.11912 V with means of 4.91235–5.03060 V. One direct case failed. |
| recheck | 7/8 | Four low-cell timestep tests, then both adjusted endpoints direct and wired at 3.4 V. All four at 3.4 V passed. |
| refine | 2/3 | Two finer low-cell timesteps passed. The rejected 75 kΩ / 10 kΩ divider still reached 5.29805 V with 30 µF at a 20 ns maximum step, close to 5.29858 V at 40 ns. |

The **trim** and **heavy** groups each cover three inputs (3.1, 3.7 and 4.2 V), both reference proxies, both existing capacitance estimates and direct and wired loads. At 75 kΩ / 10.2 kΩ the hypothetical 39 µF bank lowered the high-reference peak to 5.19086 V, but the loaded TP4 mean was still 5.14919 V. At the opposite endpoint the matrix averaged 4.83292 V. A larger bank alone does not resolve the issue.

**Unresolved low-cell case.** At 3.1 V, 16.418 µF, 73.2 kΩ and the high reference proxy, the direct heavy load gave a J1 minimum of 2.51095 V twice at a 20 ns maximum step. The 5, 7.5, 10, 30 and 40 ns runs passed. At 5 and 7.5 ns the J1 means agreed within 1 mV (5.00792 and 5.00705 V). The result depends on the integration step. It neither confirms nor excludes a physical dropout. Keep this case in the bench tests.

Check the input budget too. The [power model](../../../test_code/v4_power_check.py) estimates only 372 mA available to the matrix at 3.1 V **at TP2** and 5 V output, using 85% efficiency and the lower U5 current-limit estimate. A 3.1 V cell can leave even less at TP2. The sustained heavy test can exceed this allowance. Check for U5 limiting and TP2 sag before attributing any observed drop to R1.

**Ripple check.** In two of the 24 trim cases, instantaneous TP4 ripple exceeded 5.10 V during the loaded interval, reaching 5.10565 V. All 24 means met the DC target. If the tighter window is required on every loaded sample, only 22 of 24 pass that test at TP4. The archive does not include equivalent loaded ripple extrema at J1 or the far end.

### Model and limits

- [New switching CSV](rail-window.csv) uses the existing TI macromodels with a 600 mV model reference. Only the equivalent feedback gain changes to approximate the calculated endpoint. Order by R1_k and R2_k. Never fit model_R1_k. These are sensitivities, not process or temperature simulations.
- The source rises in 1 µs through 0.15 Ω and 0.5 µH. J1 adds 30 mΩ and 100 nF. Wired cases add 100 mΩ, 200 nH and 5.6 µF at the matrix. A 113 Ω idle load receives an additional 289 or 352 mA from 2.0 to 2.8 ms with 1 µs edges. The step_ns field is the **maximum integration timestep**. Runs end at 3.45 ms.
- Outer limits include peaks from time zero and dips after each node first reaches 4.90 V. Zero in a minimum column flags a missed threshold before the 2 ms step. It is not a measured zero. The settled check uses time-weighted means from 2.6 to 2.8 ms. Inspect steady_min_V and steady_max_V for instantaneous TP4 ripple. Passing a mean does not guarantee the ripple stays within the narrower band.
- The [matrix budget](../exports/v4-matrix-load.csv) and 255-phase replay cover 25 frames at three voltages. At full brightness the worst estimated frame averages 327.827 mA and the aligned peak is 391.2 mA. The two switching loads approximate 333 and 396 mA near 5 V. They stress sustained current separately from the frame calculations. The model omits actual PWM timing, XIAO current, temperature and extracted parasitics. Firmware dims below 3.40 V and restores full brightness above 3.55 V. This does not guarantee protection against a sustained heavy load.

## Reproduce from the repository root

Use Windows PowerShell, KiCad 9, Python 3.13 with NumPy 2 and the [two hash-checked TI model archives](../../../test_code/v4_transient.py). Run the following with the archive paths adjusted to their local locations. Compare new files before replacing stored reports.

~~~powershell
python -B test_code/v4_rail.py slvmd68a.zip slvmcb2a.zip --corners | Set-Content -Encoding ascii baseline.csv
python -B test_code/v4_rail_window.py slvmd68a.zip slvmcb2a.zip all --jobs 6 | Set-Content -Encoding ascii results.csv
python -B -c "import sys,pathlib; sys.path.insert(0,'test_code'); import v4_rail_window as w; print(*w.dividers(),sep='\n'); w.audit(pathlib.Path('results.csv'))"
python -B test_code/test_v4_rail_window.py
python -B test_code/v4_qualification.py
python -B test_code/v4_bias.py
~~~

The script also accepts individual group names. The audit checks complete coverage, finite measurements and classifications. An electrical hold can coexist with valid files and successful numerical integration. PowerShell flagged redirected ngspice diagnostics on the original runs, including a missing spinit warning. Two capacitor initializations needed true gmin stepping after dynamic stepping failed. All new runs reached 3.45 ms with finite data. The 20 ns repeat of the dropout is retained as a separate row.
