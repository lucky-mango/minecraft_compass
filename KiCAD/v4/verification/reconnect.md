# V4 battery input and reconnect tests · 21 December 2026

**Engineering hold.** Simulated input overshoot improved. The resistor pulse voltage, 5 V output, real lead and connector transients and component temperatures remain unqualified. The earlier V3 short after reconnecting has no confirmed cause. Do not apply battery power until the pulse voltage is resolved.

![Cold connection at 4.2 V, V3 and V4 VIN versus time and V4 delayed startup](reconnect.png)

## What changed electrically

V3 tied U1 VIN and EN directly to the battery. V4 uses U5 for the boost branch and R9 to enable U1 from protected VIN. The damping branch and XIAO feed remain upstream. In this revision **BAT → R16 → MID → R22 → DAMP → (C17 ∥ C23) → GND**. R16 and R22 are 0.12 Ω each. Charging current passes through both. U5 cannot limit that pulse. The damping resistors do not set normal display current.

## Ordering and qualification

- **Capacitors.** Two GRM31CR61A107ME05L, 100 µF 10 V X5R 1206. [Murata's typical curve](https://datasheet.octopart.com/GRM31CR61A107ME05L-Murata-datasheet-138746337.pdf#page=2) gives approximately 30 µF each at 4.2 V. Together the 80%, 100% and 120% sensitivity cases give 48, 60 and 72 µF. These factors are not lifetime guarantees. Require at least 47 µF total under operating bias, temperature and aging. [Mouser India](https://www.mouser.in/en/ProductDetail/Murata-Electronics/GRM31CR61A107ME05L?qs=chTDxNqvsylSo93CzdbYkQ%3D%3D) flags this suffix as obsolete. Check [legacy supply](https://www.lcsc.com/product-image/C312983.html?whichImg=0). The A8L substitute on the tracker needs its own curve and test.
- **Resistors.** Two [RCWE0805R120FKEA](https://www.mouser.in/en/ProductDetail/Vishay-Dale/RCWE0805R120FKEA?qs=iXYFI82YUcXBxGC00%2FR2Kg%3D%3D), 1%, 0.25 W each at 70 °C. [Vishay 20019](https://www.vishay.com/docs/20019/rcwe.pdf#page=2) gives √(P × R) for operating voltage. If that is Umax in the pulse formula, the ceiling is about 0.61 V for short pulses. The worst modeled resistor sees 2.054 V. Obtain explicit part-specific confirmation covering pulse amplitude, shape and repetition or redesign before battery use. Do not qualify these parts from their power graph alone.
- **Evidence needed.** Measure total effective capacitance with DC bias, resistor pulse voltage with a differential probe, repetition, temperature at each solder joint and four-wire resistance drift at a common temperature. The nominal pulse-test drift criterion is 1.7 mΩ per part. A 1% tolerance part is not guaranteed to remain inside that initial band after stress.

### Question for Vishay before ordering

For RCWE0805R120FKEA, what value of Umax applies in the pulse-voltage equation in document 20019? One modeled corner reaches 2.054 V across one resistor for an energy-equivalent rectangular width of 28.38 µs. Across separate cases the maxima are 34.59 W and 0.966 mJ per resistor, rounded up. Can this part withstand the decaying charge pulse and bursts of up to four closures separated by 5 or 100 µs? Please specify the allowed repetition rate, temperature derating and expected resistance change. The [drift table](../exports/v4-r16-drift.csv) and [burst table](bounce.csv) show the modeled conditions. Confirm the final waveform on hardware before relying on a rectangular-pulse comparison.

## Calculations and contact bounce

| Screen | Result | Limit |
|---|---|---|
| 324 voltage-dependent capacitance cases | BAT ≤4.420 V, below 4.694 V in all cases. Worst resistor 34.32 W and 0.686 mJ. | Passive 4.2 V connection only. Compare the previous 5.007 V peak using the same bias model. |
| [324 fixed capacitance cases](../exports/v4-r16-pulse.csv) | 48, 200 and 240 µF combined. Single-pulse curve passed 324. At 1% duty 307 passed the curve and 261 also passed average power. At 0.1% and 0.01%, 324 passed both power checks. | Square-pulse approximation, no voltage or temperature approval. Each resistor can see 0.963 mJ. |
| [756 drift sensitivities](../exports/v4-r16-drift.csv) | Up to 2.054 V per part, needing Umax ≥0.589 V rounded up. | Both resistors varied together. No simulated aging or thermal equilibrium. |
| [432 contact chatter runs](bounce.csv) | Three interrupted connections then a sustained connection. BAT ≤4.420 V. Peak lead current 17.94 A. Per-part maxima 2.047 V, 34.58 W and 0.692 mJ. | 1, 10 or 50 µs on, 5 or 100 µs off. Opening discards lead current but retains charge. No arc, cable flyback, active load or thermal model. These cases cannot qualify the connector or pack. |

Run `python test_code/v4_r16_pulse.py`, then `v4_r16_drift.py`, `v4_bias.py` and `v4_bounce.py` from the same directory of scripts. Bias cases use 5 and 10 ns steps. Chatter uses 10 and 20 ns with independent resistor tolerances. Maxima need not coincide. Check the per-part figures against measured pulses and the actual vendor revision.

## TI switching models

| Test with 4.2 V source | V3 peak VIN | V4 peak VIN | Interpretation |
|---|---:|---:|---|
| Cold start, 25 mΩ and 1 µH, no matrix, 1.8 ms | 8.015 V | 4.234 V | V3 exceeds the [7 V absolute maximum on VIN and EN](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=4). |
| Same first 100 µs, 2 ns maximum step | 8.015 V | 0.003 V | V4 battery node reached 4.563 V while U5 held the converter off. |
| Cold start and load step, 150 mΩ and 0.5 µH | 5.561 V | 4.209 V | V3 exceeds the recommended 5.5 V input ceiling in this case. |
| Reconnect after 0.5 ms open, 150 mΩ and 0.5 µH | 5.397 V | 4.209 V | V4 output peaked at 5.373 V. |
| Reconnect after 0.5 ms open, 25 mΩ and 1 µH | 7.739 V | 4.274 V | U5 was already on. A cold start alone misses this case. |

**Residual stress.** The V4 non-fault runs reached about 5.990 V at SW and 5.379 V at VOUT. Measure SW ringing, VIN, TP4 and TP7 using short probe returns. Verify the 4.75–5.25 V target with C12 fitted and open. The switching model holds capacitance fixed and omits layout parasitics. Its 4.563 V pre-eFuse cold peak uses 30 µF per capacitor throughout startup, whereas the passive bias model starts at about 93 µF per part.

**Injected failure, simulation only.** A 30 mΩ path from SW to ground at 1.9 ms represents a switch that has already failed. VIN collapsed to about 21 mV by the end and mean lead current over the last 100 µs was 0.46 A. The model also produced an initial 12.7 A inductor peak and −3.35 V at VIN, far outside the valid pin range. Treat those extrema as a warning about local stored energy. The idealized fault lacks realistic clamps and inductor saturation. These numbers cannot predict damage, guarantee a current limit or prove thermal shutdown. See [U5 fault response](https://www.ti.com/lit/ds/symlink/tps2595.pdf#page=21). Do not reproduce this short on hardware.

## Simulation record

**16 of 20 attempts completed, covering all 14 distinct circuit scenarios.** All nine V4 attempts completed. The V3 low-resistance load runs failed at 40 and 20 ns maximum steps and completed at 10 and 30 ns. The corresponding V3 replug failed at 40 and 30 ns and completed at 10 ns. The V4 replug used 40 ns. Failed rows have blank metrics. The severe V3 replug result is especially sensitive to model and solver assumptions. Treat values outside operating limits as stress flags.

Run `python test_code/v4_reconnect.py slvmd68a.zip slvmcb2a.zip` from the repository root with Python 3.11+, NumPy, KiCad 9 for Windows and the [same TI archives and ngspice adaptations](../../../test_code/v4_transient.py) as the [prior sweep](README.md). The [case definitions](../../../test_code/v4_reconnect.py) use a 1 µs source rise, 1 µH boost inductor with 15 mΩ DCR, 13.682 µF effective output capacitance, 0.1 fF numerical shunts and fixed capacitances for each run. Nominal and lower effective input values bracket scenarios. V3 omits U5, the damping branch and C12. V4 includes C12 at 220 pF. C17 and C23 are both present, each at the capacitance in the CSV. The model omits the XIAO, matrix wiring, battery protection, PCB parasitics and thermal effects.

- **Edge and light** use 1 kΩ for 100 µs and 1.8 ms respectively.
- **Load** uses 113 Ω plus a 289 mA pulse from 2 to 2.8 ms. **Fault** uses 113 Ω without the pulse.
- **Replug** uses 113 Ω with a 1 mΩ closed contact and 100 pF across it. The contact opens at about 1.5 ms and closes at 2 ms. [CSV](reconnect.csv) extrema for these rows cover the second connection only. Other rows include startup. Tail current is the final sample except for the fault average. Source peaks include capacitor charging upstream of U5.

## Copper and release checks

- [All 45 front ground pads](front-ground.csv) use thermal relief. The audit counts separate copper intersections on a contour 0.10 mm outside each pad before and after adding traces. Sampled lengths are along that contour. They are approximate and adjacent routes can merge. U4 pins 9, 11 and 22 each have one effective exit. Four distinct spokes would require additional routing or placement changes. The inner MPU keepout is intact.
- U3 pin 16 has three exits on each side of the battery slot. U5's exposed ground pad has two 0.52 mm bridges and a nearby ground via. Check its temperature under load. Ground vias remain solid. VIN pads clear GND by at least 0.18 mm on both layers.
- The revision has 198 pads and 77 vias. C15 reaches U5 pin 1 in 1.32 mm and the exposed ground pad in 2.32 mm. The [copper map](planes.png), [via audit](vias.csv) and exported pours agree after refill.
- [TI page 18](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=18) prioritizes the output loop. C2 still reaches U1 VOUT in 1.44 mm and GND in 1.21 mm on the front with no vias. Rear ground remains under U1. C11 and C1 input ground routes measure 7.52 and 8.52 mm, each with two vias. C5/C6 to MPU ground measure 13.16/11.23 mm. These detours still merit attention. Path lengths use the [previous grid method](README.md).
- Zero ERC, DRC, parity or connectivity findings. Separate 0.10 mm silk clearance and matrix DRC passed. BOM, purchasing data, placements, assembly references and all 11 [fabrication files](../exports/v4-Gerbers.zip) passed comparison. Drill count is 79. STEP import returned 342 valid solids and a 37.85 × 33 mm board. KiCad reported unresolved source model references at U2 and U6. No enclosure fit check.
- The firmware host checks passed all 25 frames. Matrix load, DIN and power calculations were repeated. The 470 Ω data path predicted 10.31 ns to 3.5 V with 15 pF. The input deck predicted 15.20 A through the pair and 0.731 mJ per resistor on a single nominal step.

## Before connecting a battery

Resolve the voltage hold first. Follow the [staged bench procedure](../README.md) with R14/R15 initially open and USB disconnected. Check unpowered resistance and polarity first. Use a current-limited supply and capture BAT, TP2, TP4 and SW with short probe returns. Stop on sustained current limiting, overheating, excessive ringing or abnormal rail voltage. Verify startup, reconnect and full-brightness load transitions at 3.1, 3.7 and 4.2 V. Record U1, U5, L1, R16, R22 and J3 temperatures and both resistor pulse waveforms. If V3 is available, isolate its short on the unpowered board before attributing the fault to U1.
