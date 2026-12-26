# V4 power qualification · 22 December 2026

**Prototype only.** A typical TPS61023 met the requested window in simulation. The fixed divider failed the high reference sensitivity. There are no physical measurements. Hold production and live battery connection.

## Bench supply and acceptance limits

Connect J3 with the bench supply off and USB disconnected. Start with R14 and R15 isolated. Use a current-limited programmable supply with a linear 0 to 4.2 V rise over 10 ms. Verify the ramp at J3. A switch or direct battery insertion can still produce a fast edge.

Run `python -B test_code/v4_qualification.py` from the repository root. Across 108 passive ramp cases the maximum lead current was 100.93 mA, BAT reached 4.201 V and the whole damping bank absorbed at most 14.91 µJ over 11 ms. The 50 and 100 ns integrations agreed within 0.1%. This excludes active loads. If U5 simultaneously draws 847 mA, only about 52 mA remains for other paths against the 1 A connector rating. Measure total current, startup, recovery and temperature after reconnecting each branch with power off. The ramp requires an external source. Direct battery connection remains unqualified.

The same script checks saved switching results at 3.1, 3.7 and 4.2 V. For the stricter test of every TP4 sample during the final 200 µs of load, 0/12 fixed endpoint cases and 11/12 adjusted cases fit 4.90–5.10 V. The 73.2 kΩ high-reference proxy at 3.1 V with direct load reached 5.10338 V. This peak alone cannot establish a DC error. Measure the settled mean and ripple separately at TP4 and J1. Include instrument uncertainty in the limits.

Even ideal fixed feedback gain would need to be at least 4.90/0.580 = 8.4483 and at most 5.10/0.610 = 8.3607 for the full PWM specification. Those intervals do not overlap. Select R1 per prototype only after measuring loaded DC. A guaranteed ±0.10 V across unscreened units requires tighter regulation.

## Divider comparison · 22 December

Run the rail command below with --compare or --low-cell. [18 nominal runs](dividers.csv) use the wired 289 mA step, 16.418 µF, and 3.1, 3.7 and 4.2 V. All nine open-C12 runs met the outer limits. Adding 220 pF to 732 kΩ / 100 kΩ exceeded 5.20 V at every input, peaking at 5.264 V.

[Six low-cell sensitivities](low-cell.csv) use opposing 1% tolerances for the original pair and 0.1% for both lower impedance pairs, with ±20 nA leakage sensitivity scaled by the upper resistor. They approximate reference changes with equivalent gain. For 732 kΩ / 100 kΩ the low endpoint failed to reach 4.90 V (zero in the minimum field is a failure marker), the high endpoint reached 5.301 V. For 73.2 kΩ / 10 kΩ the J1 low was 4.809 V and the TP4 high 5.202 V. The 75 kΩ / 10.2 kΩ pair gave 4.818 V and 5.220 V respectively. At the far cable end its low fell to 4.781 V. Keep the current pair for the larger low-side margin and use individual screening below. Fixed production approval remains blocked. The model excludes the MCU and the USB sensing circuit. The existing replug results cover the same power components and do not simulate extracted parasitics.

## Choosing R1

**Use the [expanded voltage screen](rail-window.md) for the current decision.** The older table and plot below cover TP4 and J1 only. With the far end included, three more fixed-divider cases miss the outer window. The expanded heavy-load sweep also reveals a weak-cell failure with an adjusted divider. Keep the electrical hold.

Start with 75 kΩ and 10.2 kΩ (R1 and R2, 0603, 0.1%). Keep C12 open. C2 and C3 remain beside U1. C24 adds one more of the same 22 µF 0603 parts on the back. The [Samsung bias curve](https://product.samsungsem.com/mlcc/CL10A226MO7JZN.do) suggests about 20.52 µF combined at 5 V. Use the actual three capacitors and verify loop stability. The [TI 1 kHz recommendation](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=15) is for larger effective capacitance. At 75 kΩ the former 220 pF gives 9.65 kHz.

| Switching test | Result at TP4 and J1 |
|---|---|
| [15 current configurations](rail.csv) | All inside 4.80–5.20 V. Combined range 4.87879–5.14847 V. TP4 settled to 4.99364–5.09348 V in the last 200 µs of the applied load. |
| [12 endpoint sensitivities](rail-corners.csv) | Six within limits. All six high-reference cases exceeded 5.20 V. Overall range 4.80026–5.24032 V. |
| [12 adjusted endpoint sensitivities](rail-trim.csv) | All 12 met the 4.80–5.20 V limits, spanning 4.87992–5.13692 V. This requires selecting R1 for each tested unit. |

![Comparison of calculated rail limits](voltage-window.png)

The 15 tests combine 3.1, 3.7 and 4.2 V, 16.418 and 20.523 µF effective output, direct and wired loads, plus three heavier wired tests. A 113 Ω idle load receives a 289 or 352 mA step. J1 assumes 30 mΩ from V5, a 100 nF bypass, and optional 100 mΩ, 200 nH cable feeding 5.6 µF. For each output include the peak from time zero and count dips from its first 4.90 V crossing, which must occur before 2 ms. The last six rows in rail.csv compare two local capacitors with C12 open or fitted. They are excluded from the three-capacitor result. In the earlier two-capacitor screen a reduced-capacitance case reached 5.195 V. A separate exploration at 3.7 V, 20.523 µF and wired load stopped in the solver. The final circuit with explicit J1 completed.

The [PWM reference](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=5) spans 580–610 mV. To estimate sensitivity, the scripts shift feedback gain at a 600 mV model reference to approximate each endpoint with opposing 0.1% divider tolerances and ±1.51 mV output leakage allowance. Use **fitted_R1_k** to identify hardware. **model_R1_k** is the equivalent simulation resistance only. This changes feedback gain and does not model internal process or temperature. The maximum PFM reference is unspecified. The results cannot guarantee every chip, transient or cable.

1. With power off, check resistance, polarity and the slot. Isolate R14/R15 and USB. Use a current-limited source, dummy load and short probe returns. Verify U1 startup, TP2, SW, TP4, U5 limit and recovery. Check the matrix only after the rail is stable.
2. Target 4.90–5.10 V under load. For a consistently high DC output with the nominal pair, test a single [73.2 kΩ R1](https://in.element14.com/panasonic/era3aeb7322v/res-73k2-0-1-0-1w-0603-thin-film/dp/4756899). For a consistently low output, test [76.8 kΩ](https://in.element14.com/te-connectivity/cpf0603b76k8e1/res-76k8-0-1-0-063w-0603-thin/dp/2331367). These are optional **replacements**. At nominal reference they shift the output by approximately 105 mV. A transient alone requires investigation of loop response, layout, load and wiring.
3. Repeat after any change with R14 then R15 fitted, including all 25 frames, idle, load release and controlled reapplication at each input voltage. Reject peaks above 5.20 V or running dips below 4.80 V at TP4, J1 and the connected matrix. Check J3 current including XIAO and charging separately. With U5 at 0.847 A only 153 mA remains against [JST's 1 A rating with 28 AWG](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf). U5 bypass paths include R14 and the damping bank. Stop on unexpected limiting, heat, ringing or resets.

## Battery protection

BAT → (R16 ∥ R22 ∥ R23 ∥ R24) → DAMP → (C17 ∥ C23) → GND. Fit all four 1 Ω [CRCW0805-HP](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=5) parts and both [GRM31CR61A107MEA8L capacitors](https://store.comet.bg/download-file.php?id=26081#page=3). R23, R24 and C24 are rear components. The XIAO charging path is preserved. No reverse-polarity protection is fitted.

| Screen | Result |
|---|---|
| [Minimum capacitance](../exports/v4-input-floor.csv) | 47 µF crossed the 4.694 V eFuse estimate twice in 252 cases. Require ≥55 µF combined under bias, aging and temperature. At 55 µF BAT peaked at 4.621 V. |
| Approximate Murata curve, 324 cases | At 4.2 V use 42 µF per capacitor typical. The 80% sensitivity gives 67.2 µF total. Peak BAT 4.295 V. Verify with a biased measurement. |
| [324 fixed cases](../exports/v4-r16-pulse.csv) and [756 resistance variations](../exports/v4-r16-drift.csv) | Passed the conservative rectangular screen. Across mismatches each part reached up to 4.214 V, 18.42 W, 0.529 mJ and 0.185 W at 1% duty. Maxima need not coincide. |
| [432 bounce cases](bounce.csv) | BAT up to 4.295 V, lead peak 17.66 A, worst resistor 17.21 W. Three 1, 10 or 50 µs closures with 5 or 100 µs gaps, then one held. Opening discards lead current. No arc, flyback or thermal simulation. |

Use the equivalent rectangular width E/Ppeak. Compare 1–100 µs against conservative 30 W and 150 V limits below the single, continuous and voltage curves, and average power against 0.5 W at 70 °C. This estimate assumes equal trace parasitics and instantaneous sharing. Verify actual pulses and current distribution, solder temperature, derating and drift. Use a differential probe across each resistor and isolated four-wire readings at a common temperature before and after stress. Do not treat a power-curve screen as proof of connector or pack capability. The [input step deck](../../../test_code/v4_input_and_data.cir) shows 15.73 A lead peak and 3.71 A per resistor for the 50 mΩ, 0.1 µH step. These are charging pulses. Keep J3 de-energized while mating. Do not reproduce the simulated fault on hardware.

## Reconnect and layout

![V3 and V4 cold start comparison](reconnect.png)

[TI switching results](reconnect.csv) include 20 attempts and all 14 distinct scenarios. Nine V4 attempts completed. Four V3 attempts stopped and other step sizes completed those scenarios. The 25 mΩ, 1 µH cold case reached 8.015 V at V3 VIN and 4.249 V at V4 VIN under light load. The V4 low-resistance replug reached 4.254 V at VIN. The highest V4 replug output was 5.13447 V versus 5.37901 V previously. Non-fault SW reached 5.745 V rounded up. The simulated SW short drives VIN negative, outside the valid model range. It cannot establish the cause of the V3 failure.

[TI page 18](../../../Datasheets/tps61023.pdf#page=18) prioritizes C2 and the switching loop. C2 retains 1.44 mm to VOUT and 1.21 mm to GND on top, both without vias. C24 supplements those local capacitors. The longer ground paths for C1/C11 (8.78/6.65 mm after the 26 December rotation and routing corrections) and C5/C6 (13.16/11.23 mm) remain. All 45 front ground pads use thermal relief. Some have fewer than four exits. See the [measurements](front-ground.csv), [via map](vias.png) and [copper](planes.png). FreeCAD 1.0 imported 359 valid solids including the USB divider, R27 and pads. The 24 December pin revision keeps MPU INT on GPIO4, moves ADC to GPIO3, DATA to GPIO21 and USB sense to GPIO8. GPIO2 has a fitted 4.7 kΩ pull-up. Reset, ROM DATA activity and manual USB download require hardware checks, as described on guide page 21. KiCad logged pre-existing source warnings for U6 and U2. No enclosure fit check.

## Repeating the tests

Use Python 3.13 with NumPy 2 and KiCad 9.0.4 for Windows from the repository root. Use the original TI archives with the hashes pinned in [v4_transient.py](../../../test_code/v4_transient.py). That script retains the older baseline deck. Use the following current entry points.

~~~text
python test_code/v4_power_check.py
python test_code/v4_r16_pulse.py
python test_code/v4_r16_drift.py
python test_code/v4_bounce.py
python test_code/v4_matrix_load.py
python test_code/v4_bias.py
python test_code/v4_reconnect.py slvmd68a.zip slvmcb2a.zip
python test_code/v4_rail.py slvmd68a.zip slvmcb2a.zip
python test_code/v4_rail.py slvmd68a.zip slvmcb2a.zip --corners
python test_code/v4_rail.py slvmd68a.zip slvmcb2a.zip --trim
~~~

The last four commands emit CSV to stdout. Retain incomplete rows and review all measurements before replacing reports. The switched models use fixed effective capacitances, a 1 µs source rise and idealized load steps. EMI, thermal rise, actual battery cutoff, cable parasitics, component lot variation and final hardware behavior remain unverified.
