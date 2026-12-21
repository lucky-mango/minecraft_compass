# V4 ground pads and battery reconnection · 21 December 2026

**Prototype only.** V4 substantially reduced simulated input overshoot at the TPS61023. The V3 failure was a battery-to-ground short after reconnecting. We have no measurement identifying the failed part or proving the cause. The model cannot demonstrate survival.

![Cold connection at 4.2 V, V3 and V4 VIN versus time and V4 delayed startup](reconnect.png)

## What changed electrically

V3 connects boost VIN and EN directly to the battery. In V4 the R16/C17 branch damps the input, U5 delays and ramps VIN and R9 enables U1 from the protected rail. U5 limits only the boost branch. The battery connector, damping network and XIAO feed through R14 are upstream. The thermal revision leaves the schematic, part values and net assignments unchanged. These simulations compare circuit designs and cannot quantify the effect of changing copper.

| Test with 4.2 V source | V3 peak VIN | V4 peak VIN | Interpretation |
|---|---:|---:|---|
| Cold start, 25 mΩ and 1 µH, no matrix, 1.8 ms | 8.015 V | 4.231 V | V3 exceeds the [7 V absolute maximum on VIN and EN](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=4). |
| Same first 100 µs, 2 ns maximum step | 8.015 V | 0.003 V | V4 battery node reached 5.024 V while U5 held the converter off. |
| Cold start and load step, 150 mΩ and 0.5 µH | 5.561 V | 4.211 V | V3 exceeds the recommended 5.5 V input ceiling in this case. |
| Reconnect after 0.5 ms open, 150 mΩ and 0.5 µH | 5.397 V | 4.207 V | V4 output peaked at 5.385 V. |
| Reconnect after 0.5 ms open, 25 mΩ and 1 µH | 7.739 V | 4.484 V | U5 was already on. A cold start alone misses this case. |

**Residual stress.** The normal V4 runs reached about 5.995 V at SW. Parasitic ringing, IC clamps, saturation and temperature are poorly represented. V4 output peaks exceed the project's 5.25 V target in several cases. A transient above the target warrants measurement with C12 fitted and open. This alone does not establish part failure. [C17's typical bias curve](https://datasheet.octopart.com/GRM31CR61A107ME05L-Murata-datasheet-138746337.pdf#page=2) suggests about 30 µF at 4.2 V against the 47 µF project target.

**Injected failure, simulation only.** A 30 mΩ path from SW to ground at 1.9 ms represents a switch that has already failed. VIN collapsed to about 21 mV by the end and mean lead current over the last 100 µs was 0.46 A. The model also produced an initial 12.7 A inductor peak and −3.35 V at VIN, far outside the valid pin range. Treat those extrema as a warning about local stored energy. The idealized fault lacks realistic clamps and inductor saturation. These numbers cannot predict damage, guarantee a current limit or prove thermal shutdown. See [U5 fault response](https://www.ti.com/lit/ds/symlink/tps2595.pdf#page=21). Do not reproduce this short on hardware.

## Simulation record

**16 of 20 attempts completed, covering all 14 distinct circuit scenarios.** All nine V4 attempts completed. The V3 low-resistance load runs failed at 40 and 20 ns maximum steps and completed at 10 and 30 ns. The corresponding V3 replug failed at 40 and 30 ns and completed at 10 ns. The V4 replug used 40 ns. Failed rows have blank metrics. The severe V3 replug result is especially sensitive to model and solver assumptions. Treat values outside operating limits as stress flags.

Run `python test_code/v4_reconnect.py slvmd68a.zip slvmcb2a.zip` from the repository root with Python 3.11+, NumPy, KiCad 9 for Windows and the [same TI archives and ngspice adaptations](../../../test_code/v4_transient.py) as the [prior sweep](README.md). The [case definitions](../../../test_code/v4_reconnect.py) use a 1 µs source rise, 1 µH boost inductor with 15 mΩ DCR, 13.682 µF effective output capacitance, 0.1 fF numerical shunts and fixed capacitances for each run. Nominal and lower effective input values bracket scenarios. V3 omits U5, R16/C17 and C12. V4 includes C12 at 220 pF. The model omits the XIAO, matrix wiring, battery protection, PCB parasitics and thermal effects.

- **Edge and light** use 1 kΩ for 100 µs and 1.8 ms respectively.
- **Load** uses 113 Ω plus a 289 mA pulse from 2 to 2.8 ms. **Fault** uses 113 Ω without the pulse.
- **Replug** uses 113 Ω with a 1 mΩ closed contact and 100 pF across it. The contact opens at about 1.5 ms and closes at 2 ms. [CSV](reconnect.csv) extrema for these rows cover the second connection only. Other rows include startup. Tail current is the final sample except for the fault average. Source peaks include capacitor charging upstream of U5.

## Copper and release checks

- [All 44 front ground pads](front-ground.csv) use thermal relief. Removed 25 solid overrides. The audit counts separate copper intersections on a contour 0.10 mm outside each pad before and after adding traces. Sampled lengths are along that contour. They are approximate and adjacent routes can merge. U4 pins 9, 11 and 22 each have one effective exit. Four distinct spokes would require additional routing or placement changes. The inner MPU keepout is intact.
- U3 pin 16 has three exits on each side of the battery slot. U5's exposed ground pad has two 0.52 mm bridges and a nearby ground via. Check its temperature under load. Ground vias remain solid. VIN pads clear GND by at least 0.18 mm on both layers.
- All 194 pads, 359 existing trace segments and 76 previous vias match the prior revision. Ten short ground segments and one ground via supplement the pour. The rear local return links the battery area to J3. [Both layers](planes.png) passed a fresh refill and the exported pour polygons matched the board.
- [TI page 18](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=18) prioritizes the output loop. C2 still reaches U1 VOUT in 1.44 mm and GND in 1.21 mm on the front with no vias. Rear ground remains under U1. C11 and C1 input ground routes measure 7.52 and 8.52 mm, each with two vias. C5/C6 to MPU ground measure 13.16/11.23 mm. These detours still merit attention. Path lengths use the [previous grid method](README.md).
- Zero ERC, DRC, parity or connectivity findings. Separate 0.10 mm silk clearance and matrix DRC passed. BOM, purchasing data, placements, assembly references and all 11 [fabrication files](../exports/v4-Gerbers.zip) passed comparison. Drill count is 79. STEP import returned 336 valid solids and a 37.85 × 33 mm board. KiCad reported unresolved source model references at U2 and U6. No enclosure fit check.
- Firmware build and host checks for all 25 frames passed. Repeated power, matrix load, R16 pulse and drift, bias and DIN screens. The 470 Ω DIN estimate was 10.3 ns to 3.5 V with 15 pF. All 324 single-pulse cases were below the R16 power curve. Only 135 met both repetitive power and average limits at 1% duty. Drift is a sensitivity estimate. Hardware qualification remains open.

## Before connecting a battery

Follow the [staged bench procedure](../README.md) with R14/R15 initially open and USB disconnected. Check unpowered resistance and polarity first. Use a current-limited supply and capture BAT, TP2, TP4 and SW with short probe returns. Stop on sustained current limiting, overheating, excessive ringing or abnormal rail voltage. Verify startup, reconnect and full-brightness load transitions at 3.1, 3.7 and 4.2 V. Record U1, U5, L1, R16 and J3 temperatures and the R16 pulse waveform. If V3 is available, isolate its short on the unpowered board before attributing the fault to U1.
