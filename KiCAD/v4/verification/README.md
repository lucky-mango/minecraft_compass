# Compact V4 verification · 26 December 2026

**Start with the [revised battery network](reconnect.md).** Assembly remains on hold for the reference spread and physical pulse, thermal and stability checks. Earlier simulations below retain their original test conditions.

## Silkscreen verification · 26 December 2026

The local board has 30 front and 18 rear resistor and capacitor labels. Twelve of the rear labels are boxed to identify front components. All 48 are visible KiCad reference fields. Field centres are within 3.29 mm of the corresponding footprint origins. The connector legends use the same 0.8 × 0.8 mm size and 0.15 mm stroke.

KiCad ERC, DRC, schematic parity and a separate 0.10 mm silk-clearance run passed. The extra geometry check found no reference or connector text crossing a via drill or solder-mask opening. R1 has about 0.054 mm to the nearest mask opening and the battery plus mark about 0.070 mm. Check the fabricator's silk clipping preview at both points and at J1 along the board edge. Physical print registration remains untested.

The new local Gerbers differ from the preceding local release only on the two silkscreen layers. All 11 archive files passed comparison with fresh KiCad exports. The via audit again found continuity on all 23 via nets and no bridges. This artwork update leaves the electrical qualification below unchanged.

## Local routing checks · 26 December 2026

The incoming KiCad board had four DRC errors. The VIN segment beside C1 had 0.120 mm clearance to its ground pad and 0.1505 mm to the front pour. The added GND via had a 0.40 mm land and 0.20 mm drill. The revised VIN segment is 0.40 mm wide, with 0.185 mm to C1 and at least 0.180 mm to the ground pour. Via 72 at (113.95, 61.90) mm has a 0.55 mm land, a 0.30 mm drill and 0.205 mm to VIN. The project rules and exclusions were unchanged.

The BAT_F feed to U5 pin 4 now measures 0.40 mm throughout the short branch. Removed a coincident 0.25 mm segment and a near-zero V5 segment inside U1. The 0.22 mm VIN and V5 runs terminate at TP2 and TP4. All 428 track sections are axial or diagonal within 0.00001 mm. The BOOT2 via moved 0.40 mm clear of the XIAO pad. The previous ZIP failed the new solder-mask check there.

| Bypass path | Incoming rotated board | Corrected local board |
|---|---:|---:|
| C11 to U1 VIN | 1.70 mm | 1.66 mm |
| C11 to U1 GND | 6.76 mm | 6.65 mm |
| C1 to U1 VIN / GND | 1.77 / 8.78 mm | 1.77 / 8.78 mm |
| C2 to U1 VOUT / GND | 1.44 / 1.21 mm | 1.44 / 1.21 mm |

These are approximate pad-centre paths on the 25 µm copper grid. Each input ground return uses two vias. Compared with the earlier published horizontal C11, the VIN path grew from about 0.65 mm and the ground path shortened from 7.52 mm. The nearest U1/C11 pad edges are 0.94 mm apart. The [TI page 18](../../../Datasheets/tps61023.pdf#page=18) critical C2 loop stays on the front, the SW path is unchanged and the rear GND pour covers the U1 body. The paths do not establish ripple or stability.

ERC, board DRC, schematic parity and the separate 0.10 mm silkscreen check passed. All 11 files match fresh exports. A second fill and the plotted zones match the saved pours. All 52 pad-layer contacts retain thermal relief. C1 and C11 now each have two ground spokes, down from three in the earlier horizontal layout. FreeCAD validated 359 STEP solids. The XIAO build and host tests passed. The 75 matrix cases, 36 passive input steps and 108 controlled ramps were repeated. The existing switching data still have six of twelve fixed-divider endpoint cases above 5.20 V. No new hardware measurements or switching simulations were made.

## Earlier pin revision · 24 December 2026

ERC, DRC, schematic parity, a separate 0.10 mm silk-clearance run and the 11-member fabrication comparison pass. The fitted BOM, purchasing totals and positions agree at 58 parts. All existing footprint poses match the user's starting board. R27 is the only added footprint. A pre-existing BAT_F open between U5 pins 3 and 4 was repaired. U1/C11 and the TI page 18 power-stage placement stay fixed. The decoupler locations and switching loop have not moved.

The final fill audit checks [52 pad-layer contacts](thermal-relief.csv), including R27.2 on rear 3.3 V. All show thermal relief. The [45 front ground pads](front-ground.csv) retain thermal exits, with tracks supplementing restricted spokes. Vias remain solid. An independent refill and Gerber polygons match the saved pours. FreeCAD reads 359 valid solids, with the existing U6/U2 source-model warnings. No enclosure fit test.

The XIAO build passes with USB CDC enabled and debug output disabled. Host tests pass all 25 frames, sensor readiness, timing, short reads, recovery, ADC GPIO3, USB GPIO8 and DATA GPIO21. MPU INT GPIO4 and QMC DRDY GPIO10 remain connected. Boot-ROM GPIO21 behavior, GPIO8 manual download and cold boot need physical tests. The application cannot control the ROM UART waveform before setup.

The unchanged power-model checks still report 15/15 nominal cases in range, 6/12 fixed-divider endpoint sensitivities above 5.20 V, and 12/12 adjusted endpoint cases in range. These pin edits do not resolve the existing electrical qualification hold. No physical voltage, pulse, temperature or stability result has been added. Cuprio revision 11 reports no layout or schematic warnings and 139/139 connections, with VIN/V5/3.3 V unmeasured and fabrication advisories still open. Its copper and local KiCad are independent revisions with matching pin assignments.

## Via audit · 26 December 2026

**No bare-board short between GND and either 5 V net.** The [numbered rear view](vias.png) uses the front-view coordinate system. The [83-row audit](vias.csv) lists the copper touching each via, its nearest other net on each layer and rear power clearances. There are 34 ground vias. The GPIO pin revision includes the new BOOT2 and relocated USB_ON transitions. The DATA transition reuses the former USB_ON via.

| Rear power net | Closest ground via | X, Y in mm | Via edge to power copper |
|---|---:|---:|---:|
| LED5 after R15 | 71 | 113.95, 56.95 | 0.3812 mm |
| V5 before R15 | 50 | 107.35, 59.35 | 1.2337 mm |
| V3V3 | 75 | 115.35, 49.45 | 0.3605 mm |

The measurements start at each via's outer copper edge. Ground fill can extend beyond that edge, so the actual etched gap between pours can be narrower. Across all vias the minimum distance to another net was 0.1500 mm on the front and 0.1703 mm on the rear. The project minimum is 0.15 mm. KiCad checked the entire layout with no DRC exclusions. An independent refill matched all via results.

Run `python test_code/v4_via_audit.py` from the repository root with Shapely 2 and Python 3.11 or newer. The [checker](../../../test_code/v4_via_audit.py) reads both copper layers, both solder-mask layers and the mixed drill file from the fabrication ZIP. It checks via positions, diameters, drills and net labels against the saved board. It first joins touching copper shapes and plated holes by geometry, then checks the labels on each connected group. All 23 nets containing vias were continuous. In the previous revision an in-memory bridge between via 68 and LED5 triggered a short failure as expected. No test bridge was written to the board or ZIP.

Minimum nominal drill-edge gaps to mask openings are 0.135 mm front and 0.133 mm rear. This checks artwork only. The smallest annular ring is 0.10 mm. Confirm that the selected fabricator supports this and the plated battery slot. A 0.15 mm ring requirement would need further layout work. ERC, DRC, schematic parity and the 11-file release comparison passed. These checks cover design data. Inspect and measure the assembled board before applying power.

## Historical results before R22 and C23

The remaining sections describe the earlier PCB. Current CSVs and scripts use the revised circuit. For the original files see commit 048400d.

**21 December copper update.** See the [thermal relief and battery reconnect report](reconnect.md) and [revised layer map](planes.png). The results below describe the earlier board. The C6 ground route now measures about 11.23 mm, C5 about 13.16 mm and C18 about 9.91 mm using the same grid method. C2 retains 1.44 mm to VOUT and 1.21 mm to ground.

**Board tested · 938a0d1 · 37.85 × 33 mm.** The release checks passed. Hold production sign-off. C17 misses the design target on its published typical curve. The switching model flags possible high voltage at light load. The MPU6050 ground return deserves a layout revision. The fabrication files, PCB, firmware and BOM are unchanged.

| Priority | Evidence | Next action |
|---|---|---|
| Battery input | C17 is about 30 µF at 4.2 V against a 47 µF target. The revised plug-in model reaches 4.80 V on the typical curve. | Requalify the damping network or select a capacitor with verified bias margin. Repeat R16 checks after any change. |
| 5 V output | The 220 pF C12 model reached 5.41 V at TP4 with only local capacitance. A wired matrix case reached 5.306 V at the load. | Start with R14 and R15 isolated, use a dummy load and compare C12 fitted and open. Keep the actual matrix disconnected until the rail is verified. |
| Sensor noise | C6 to VDD is about 1.6 mm. The estimated ground route to MPU pin 18 is about 18.2 mm. | Prioritize a continuous ground return near U4. Check heading and sensor noise with changing LED loads. |

## TPS61023 placement and bypass paths

The [TI example on page 18](../../../Datasheets/tps61023.pdf#page=18) gives layout priorities without a maximum length in mm. V4 follows the orientation of Figure 10-1 rotated 90° counterclockwise. L1 is on the front to the right, feedback is on the left away from SW, C1/C11 sit below VIN and C2/C3 bridge VOUT and ground above U1.

- **Critical output loop looks good.** C2 reaches both pins directly on the front. C3 is beside it. The back layer directly under the regulator is ground. The V5 and VIN pours provide local copper. Via density, SW geometry and thermal performance differ from TI's example.
- **Input return could improve.** C11 is very close to VIN. Both input capacitors use two ground transitions to get around the SW copper. Preserve the output loop and look for a shorter ground connection at the input. The SW path to L1 is about 4.4 mm including part of the large inductor pad. The R8 pad adds switch-node copper even with the snubber unpopulated. Minimize that area and check ringing on the prototype.
- **Supply-side proximity alone misses return detours.** Most local bypass pins are within 2.3 mm along copper. The long U4 and U6 returns below are the exceptions to a generally compact layout. None is a connectivity error.

![Actual V4 pours, traces and vias, with selected ground paths drawn in navy](copper.png)

The navy lines trace C2 and C11 to U1.4, C6 to U4.18 and C8 to IC1.9. Back views use the same coordinates as the front. Lengths below are approximate pad-centre paths in mm. A return marked with two vias includes 3.2 mm of vertical travel. For two-terminal signal capacitors the second column of lengths goes to the indicated second pin.

| Part | First pin | mm | Second pin | mm | Vias first / second |
|---|---|---:|---|---:|---|
| C11 | U1.3 VIN | 0.65 | U1.4 GND | 7.49 | 0 / 2 |
| C1 | U1.3 VIN | 1.77 | U1.4 GND | 8.49 | 0 / 2 |
| C2 | U1.6 VOUT | 1.44 | U1.4 GND | 1.21 | 0 / 0 |
| C3 | U1.6 VOUT | 2.99 | U1.4 GND | 2.76 | 0 / 0 |
| C12 | U1.6 VOUT | 3.73 | U1.1 FB | 3.71 | 0 / 0 |
| C15 | U5.1 dV/dt | 1.55 | U5.9 ground pad | 2.54 | 0 / 0 |
| C16 | U5.4 BAT_F | 1.63 | U5.9 ground pad | 2.36 | 0 / 0 |
| C5 | U4.10 REGOUT | 1.59 | U4.18 GND | 14.74 | 0 / 2 |
| C6 | U4.13 VDD | 1.55 | U4.18 GND | 18.20 | 0 / 2 |
| C7 | U4.20 CPOUT | 1.61 | U4.18 GND | 2.43 | 0 / 0 |
| C22 | U4.8 VLOGIC | 2.00 | U4.18 GND | 15.53 | 0 / 2 |
| C4 | U4.13 VDD, bulk | 12.22 | U4.18 GND | 18.87 | 2 / 2 |
| C8 | IC1.2 VDD | 2.06 | IC1.9 GND | 8.91 | 0 / 0 |
| C21 | IC1.13 VDDIO | 2.23 | IC1.11 GND | 4.26 | 0 / 0 |
| C9 | IC1.8 SETP | 2.02 | IC1.12 SETC | 8.57 | 0 / 2 |
| C10 | IC1.10 | 2.29 | IC1.11 GND | 2.29 | 0 / 0 |
| C18 | U6.3 V5 | 1.95 | U6.1 GND | 15.63 | 0 / 0 |
| C20 | U2.5 LED5 | 2.07 | U2.3 GND | 4.52 | 0 / 0 |

**MPU6050.** C5/C6 at 100 nF, C22 at 10 nF and C7 at 2.2 nF match the [MPU circuit on page 22](../../../Datasheets/MPU-6050-QFN-24-3-Axis-GyroAccelerometer-IC-1.pdf#page=22). C4 provides bulk storage. The grounded AD0 and FSYNC pins cannot count as the package's ground pin. Rear routing cuts across the direct return between the C6 via and pin 18. The sampled path goes through vias near (109.20, 67.45) and (103.20, 64.43). A nearby via by itself cannot bridge that cut. Reroute the obstructing tracks to leave a continuous ground corridor before moving C6.

**QMC5883L.** The return around C9 makes C8 less local than its supply distance suggests. C9 is the 220 nF set/reset capacitor, with the longer SETC leg on two layers. Both ground pins were checked for C8, C21 and C10. The central 1.7 × 1.7 mm under IC1 is ground on both layers. Nearby signal and supply escapes still warrant care under [QST section 4.4](../../../Datasheets/C976032_5B9A2F3901E175046CBA037B1F18A1F2.pdf#page=7). Avoid running load current near the sensor and check magnetic error with the boost and matrix operating.

**Method.** KiCad 9 exported filled polygons, tracks, pads and vias from the saved board. An eight-direction shortest-path search used a 25 µm grid and an 8 mm margin around each pair, clipped to the board area. A 12.5 µm spot check on eight returns including C6 agreed within 0.02 mm. The grid approximates curves, pads, via centres and diagonal distances. Real current spreads across copper and takes frequency-dependent paths. These lengths cannot determine impedance, loop inductance, EMI or sensor noise.

## 5 V switching model

**Replay update, 21 December.** All 30 operating cases now have at least one full trace. Nine of the ten original stops completed with both alternative settings. The remaining case is sensitive to solver settings. See the [startup replay](#startup-replay) below.

[Samsung's CL10A226MO7JZN curve](https://product.samsungsem.com/mlcc/CL10A226MO7JZN.do) gives about −68.9% at 5 V under its 120 Hz, 0.5 V test. Two 22 µF capacitors then give **13.68 µF typical**. A further 20% reduction gives 10.95 µF as a sensitivity. The two values exceed [TI's 4 µF effective minimum](../../../Datasheets/tps61023.pdf#page=14), without a guaranteed margin across temperature, tolerance, frequency and age. Even treating all 56 remote 100 nF capacitors as local gives only about 19.28 µF. The 49.6 µF nameplate total is a poor basis for choosing C12.

[TI section 8.2.2.4](../../../Datasheets/tps61023.pdf#page=15) recommends a 1 kHz zero above 40 µF. R1 and C12 give 988 Hz nominal. TI's large-capacitance recommendation does not settle the choice here. The current BOM fits C12 for prototyping. Check both configurations with the actual load before freezing the build.

![3.7 V startup and switched load, with enlarged regulation-band view](rail.png)

The [original simulation](transients.csv) recorded **20 completed and 10 stopped**. Complete means the solver reached 3.45 ms. The table gives the highest output across startup, load and release. A source voltage in this table is upstream of U5. The earlier frame budget instead fixes TP2.

| Output model | C12 | Peak at 3.1 V | Peak at 3.7 V | Peak at 4.2 V |
|---|---|---:|---:|---:|
| Local 13.68 µF, TP4 | 220 pF | 5.379 | 5.413 | 5.331 |
| Local 13.68 µF, TP4 | open | 5.157 | 5.154 | 5.140 |
| Lumped 19.28 µF, TP4 | 220 pF | 5.279 | 5.289 | 5.260 |
| Local 13.68 µF plus wired 5.6 µF, remote end | 220 pF | 5.292 | 5.306 | 5.270 |
| Lumped 25 µF, TP4 | 220 pF | 5.226 | 5.229 | 5.217 |

The [WS2812B-MINI sheet, page 2](../../../Datasheets/WS2812B-MINI.pdf#page=2) gives 5.3 V as the upper supply limit, despite a 5.5 V test condition elsewhere. Use the lower figure for screening. The modeled 6 mV excess at the remote end is within numerical and model uncertainty. The local-only cases have no LED matrix attached. Their peaks flag a regulation concern when effective capacitance is low. The lowest loaded TP4 in the completed cases was 4.950 V. Static component corners still allow about 4.742 V.

- A 10 µF output sensitivity at 3.1 V peaked at 5.511 V and 5.503 V with 40 and 25 ns maximum steps. With input capacitance reduced from 10.1 to 5.1 µF, TP2 dipped to 2.63 V after the step in one case. Verify C1 under bias. The model assumes fixed capacitances for each run.
- The 49.6 µF cases, the 19.28 µF and wired cases with C12 open, and one reduced-input case stopped during startup. Those original runs remain incomplete and are preserved for comparison. The replay below records the additional evidence. An independent rerun of the 3.7 V local fitted case reproduced 5.4129 V. A repeatable model result cannot establish hardware behavior or phase margin.
- The transient uses the [TPS61023](https://www.ti.com/lit/zip/slvmd68a) and [TPS259573](https://www.ti.com/lit/zip/slvmcb2a) TI PSpice models in KiCad 9 ngspice. Compatibility edits rename duplicate blocks, disambiguate the 10 A source suffix, specify zero diode series resistance and insert 50 ps in an algebraic one-shot loop. No native PSpice correlation was available. Gear integration at 1% relative tolerance is a screening setup.
- The source ramps in 100 µs. U5 uses 2.7 kΩ and 3.3 nF. L1 is 1 µH with 15 mΩ assumed total series resistance. Output ESR is 5 mΩ. A 113 Ω load draws about 44 mA at 5 V. A 289 mA step from 2.0 to 2.8 ms has 1 µs edges. The wired case puts the load and 5.6 µF behind an assumed 100 mΩ and 200 nH. Wiring, inductor resistance and ESR are estimates. This tests a load comparable to the highest mean frame. Individual pixel PWM, XIAO current, hot-plug damping, PCB parasitics, temperature and cell impedance are outside this transient.

### Startup replay

The **10 stopped** entries describe numerical failures in the original run. At 3.7 V with 19.282 µF and C12 open, the original settings reproduced a time-step collapse near 0.402 ms inside U1's precharge model. The load step starts at 2 ms. An interrupted run cannot predict the loaded rail.

The [replay data](startup-replay.csv) preserve the original case numbers in [the baseline CSV](transients.csv), counting data rows from 1. Each of the ten stopped cases was attempted separately with two [ngspice numerical options](https://ngspice.sourceforge.io/docs/ngspice-manual.pdf#page=324). The board, component values, source, load, 1% relative tolerance and TI model adaptations were held fixed.

- **cshunt** adds 0.1 fF from each simulated node to ground, including internal model nodes. It changes the numerical circuit slightly. It is not a PCB capacitor.
- **gmin** uses a 1 nS minimum conductance for the alternative calculation. Neither option was applied silently to the baseline.
- The maximum time step is 40 ns unless indicated. Incomplete traces have blank measurement fields. A row marked complete reached 3.45 ms, including the load step and release. The CSV includes failed retries and three previously completed control cases. It does not count short troubleshooting probes as full runs.

| Original cases | Configuration | Outcome |
|---|---|---|
| 4, 12, 20 | 19.282 µF lumped, C12 open | Both settings completed at 3.1, 3.7 and 4.2 V. TP4 peaked between 5.110 and 5.162 V across the runs. |
| 6, 14, 22 | 13.682 µF local plus wired 5.6 µF, C12 open | Both settings completed. Remote voltage peaked between 5.118 and 5.136 V. |
| 30 | 3.1 V, 19.282 µF lumped, C12 open, 5.1 µF input | Both completed. TP2 fell to about 2.43 V during startup. |
| 16, 24 | 49.6 µF lumped, 220 pF fitted, 3.7 and 4.2 V | Both completed, with TP4 peaks below 5.14 V. |
| 8 | 49.6 µF lumped, 220 pF fitted, 3.1 V | Both settings stopped near 0.775 ms. Only cshunt completed with a 10 ns limit. Treat this result as provisional. |

**Case 8 deserves a bench check.** The only complete trace shows TP2 falling from near 3.1 V to 0.454 V at about 0.793 ms before recovering. TP4 first reaches 4.75 V at 1.62 ms. This dip occurs near the modeled undervoltage transition. The 49.6 µF case assumes full nameplate capacitance at the converter. It is a stress case, not a prediction of the assembled matrix. The new startup column measures the minimum TP2 after it first reaches 90% of the source voltage and before the load step. The older post-step metric misses this dip.

**C12 comparison.** In the 3.7 V wired replay with the same cshunt setting, the matrix peak was 5.305 V fitted and 5.123 V open. The three control cases (9, 10 and 13) reproduced the original peak values to within 4 mV, though loaded minima differed by up to 22.2 mV. The two numerical settings differed by 40 mV on one lumped-capacitance startup peak. These are model sensitivities. Verify light-load voltage, startup, transient response and loop stability before deciding on C12.

**Reproduce a wired case** with the original archives and the script below.

~~~powershell
python test_code/v4_transient.py tmp/slvmd68a.zip tmp/slvmcb2a.zip --case 3.7 13.682 0 --wire --solver cshunt
~~~

Use --solver gmin for the independent setting. Omit --solver for the original run. A smaller step can be selected with --step 10. No PCB, firmware or fabrication changes were made.

## Battery input and R16

[C17, Murata GRM31CR61A107ME05L, chart page 2](https://datasheet.octopart.com/GRM31CR61A107ME05L-Murata-datasheet-138746337.pdf#page=2) shows about **30 µF at 4.2 V**, 25 °C and 0.5 Vrms. This falls below the project's 47 µF target. The new simulation approximates differential capacitance from this typical curve throughout charging. Multipliers are sensitivity cases only.

| Curve scale | C at 4.2 V | Peak BAT | Cases exceeding 4.694 V |
|---|---:|---:|---:|
| 80% | 24 µF | 5.007 V | 16 / 108 |
| 100% | 30 µF | 4.800 V | 9 / 108 |
| 120% | 36 µF | 4.658 V | 0 / 108 |

The highest peaks use 25 mΩ, 1 µH leads, 1.1 µF C16 and 217.8 mΩ R16. A 4.2 V ideal step drives the passive network for 400 µs. Repeating at 5 and 10 ns agreed within 0.1%. The equivalent older 324 fixed-capacitance cases peaked at 4.761 V. The original narrower 36 cases still give 4.148–4.494 V. In the new sweep R16 peaked at 17.79 A, 68.94 W and 0.684 mJ across cases. These are short branch pulses. U5 is downstream. Crossing the estimated low overvoltage threshold does not predict whether U5 trips. The model omits its response, battery protection, contact bounce, capacitor ESR/ESL, residual charge and XIAO load.

The [original R16 pulse screen](../exports/v4-r16-pulse.csv) still clears the single-pulse power curve in 324/324 cases. Including the average-power check, 135/324 cleared 1:100 repetition, 315/324 cleared 1:1000 and 324/324 cleared 1:10000. The [756 resistance sensitivities](../exports/v4-r16-drift.csv) require up to 1.128 V for the Umax parameter in the [Vishay curve check](https://www.vishay.com/docs/20019/rcwe.pdf). Verify the applicable pulse voltage, repetition and temperature limits. Real resistance drift needs four-wire measurements before and after representative pulses at a common temperature.

## Regression record

| Check | Result |
|---|---|
| KiCad 9.0.4 | ERC, DRC and schematic parity clean. Zero unconnected pads. Extra 0.10 mm silk-clearance run and main matrix DRC clean. |
| Release contents | 51 fitted placements, C12 paste present, R8/C13 paste omitted, 73 drill hits. All 11 ZIP members matched fresh exports after metadata normalization. |
| Geometry | 60 footprints, 194 pads, 71 vias. Relative to the previous revision only C5/C9/C12/C15/C22/R19 changed pose or footprint and R3 was removed. Anchors, slot, rear probes and artwork retained. 128 segments across BAT, BAT_F, CELL, VIN, EN, FB, SW, V5 and LED5 unchanged. All 360 segments are axial or diagonal within 1 nm. Two perpendicular joins are inside U5.3 and C4.1. |
| Export integrity | FreeCAD read 336 valid solids and a 37.85 × 33 mm board body. Prior U2/U6 STEP source warnings remain documented. Rendered 15 guide pages and the schematic. Three workbook sheets, 92 checkbox controls and 49 ticks. Supplier stock and enclosure fit excluded. |
| Firmware | XIAO ESP32C3 build passed. Host tests passed for 50 ms activity pulses, independent data readiness, overflow, short transfers, timeout, recovery, heading wrap and all 25 frames at brightness 255. At most 10 pixels and 22 active channels. |
| Matrix | All 75 mean-load cases passed the assumed budget. Independent 255-phase replay agreed. Worst mean 327.827 mA, aligned peak 391.2 mA. At TP2 = 3.1 V the charge-only estimate needs 4.51 µF at 5 V or 7.35 µF at 5.165 V for 200 mV droop. The LED-only budget excludes the XIAO. |
| Input and data | Legacy ngspice R16 test repeated at 15.85 A and 0.723 mJ. With R17 and the measured 470 Ω matrix resistor, the modeled DIN pulses reached 5 V with about 10.3 ns threshold delay. |
| U5 | C15 initial tolerance gives 12.12–13.40 V/ms by calculation. The estimated U5 limit is 0.715–0.847 A. Only about 153 mA remains at the upper limit for other loads on a 1 A J3. Measure total current including XIAO and radio peaks. |

## Reproduction and remaining checks

Use the [existing release and regression commands](../README.md#verification-record) from the repository root. Additional commands below use KiCad 9 Python for geometry export, standard Python with NumPy 2, SciPy and OpenCV for analysis, and a C++17 compiler. For transient replay on Windows place the two original TI ZIP downloads in tmp under the names shown. The script checks the archive hashes and uses a temporary working directory. Do not redistribute the model libraries.

~~~powershell
& 'C:\Program Files\KiCad\9.0\bin\python.exe' test_code/v4_extract_copper.py
python -B test_code/v4_copper_paths.py
python -B test_code/v4_bias.py
g++ -std=c++17 -I firmware_v4 -I test_code/v4_host test_code/v4_host/main.cpp -o tmp/host.exe
.\tmp\host.exe
python test_code/v4_transient.py tmp/slvmd68a.zip tmp/slvmcb2a.zip --case 3.7 13.682 220
~~~

The case arguments are source volts, local µF and C12 pF (0 or 220). Use --wire for the remote branch, --cin for input µF and --step for the maximum step in ns. Use the CSV to reproduce other rows. Failed cases return an error.

Before production, confirm the plated slot with the fabricator. Scope BAT, TP2, TP4 and TP7 through startup and load changes with short ground connections. Establish safe voltage on a dummy load first. Check SW ringing, stability, connector current, temperature, sensor noise and heading with the final harness. Validate the C17 replacement or damping change and recheck R16 before qualifying battery hot-plug operation.
