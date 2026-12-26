# Compass daughterboard V4

**Prototype for bench validation.** Open [v4.kicad_pro](v4.kicad_pro) in KiCad 9. Use the [schematic](exports/v4-schematic.pdf), [component map](exports/v4-assembly.svg) and [top view](exports/v4-top.png) together. The project includes local symbols and footprints. For 3D models keep the repository's `3D_models` directory in place and use the KiCad 9 model library.

**Prototype only. Hold fabrication and live battery tests.** All 15 nominal cases stayed within 4.80–5.20 V. The fixed divider missed that window in 9 of 12 reference tests when the matrix cable was included. TP4 reached 5.240 V and a separate case dipped to 4.782 V at the matrix. Read the [voltage results and R1 decision table](verification/rail-window.md) and [bench procedure](verification/reconnect.md) before approving a build. A heavy direct load at low input also failed with an adjusted R1.

## Reading the silkscreen · 26 December 2026

All 22 capacitors and 26 resistors have a reference using V3's 0.8 × 0.8 mm lettering and 0.15 mm strokes. See the [front](exports/v4-top.png) and [back](exports/v4-bottom.png) with components installed.

- **Unboxed** references are on the component side. The six fitted rear parts are R23–R27 and C24.
- **BOX = FRONT** on the back identifies nearby front parts where a full-size label would cover a pad or component. The five boxes identify R19/R20, R22, R11/R10, R17/R18 and the group C13/C3/R8/C2/C11. Flip the board left to right to locate these parts. Keep the USB connector on the left when reading the front and on the right when reading the back.
- **Leave C12, C13 and R8 empty** for the initial build. A box indicates the mounting side only. Use the [assembly map](exports/v4-assembly.svg) to confirm the exact pads.

Use the local [Gerber archive](exports/v4-Gerbers.zip) for this artwork. The signed Cuprio V4-2 revision 1 archive predates these labels and omits the local U3 and U5 stencil windows.

## Local routing revision · 26 December 2026

Use the local [board](v4.kicad_pcb) with the [updated placement file](exports/v4-positions.csv). C11 is at (114.60, 62.05) mm, rotated 90° beside U1. Its VIN end faces C1. The new ground via beside it has a 0.55 mm land and 0.30 mm drill. The VIN run between C1 and C20 is 0.40 mm wide. The BOOT2 drill now clears the XIAO pad. The firmware, BOM and three empty tuning positions are unchanged. This revision is local to the KiCad project and its Git exports. The signed Cuprio V4-2 import used this copper before the local silkscreen update.

See [the routing measurements](verification/README.md#local-routing-checks--26-december-2026) for the thermal spokes, bypass paths and remaining manufacturing limits.

## GPIO boot fix · 24 December 2026

Use the matching PCB and firmware revision. Battery ADC moves from GPIO2 to GPIO3, matrix DATA from GPIO3 to GPIO21, and USB presence from GPIO21 to GPIO8. R27 is a fitted rear 4.7 kΩ 0603 pull-up from GPIO2 to 3.3 V. It shares RC0603FR-074K7L with R4, R5 and R19. MPU INT stays on GPIO4 for future wake work, QMC DRDY on GPIO10, activity LEDs on GPIO5/20 and I²C on GPIO6/7.

The 24 December pin change kept U1 and C11 in place. The later local rotation of C11 is shown above. Cuprio's overlap came from its oversized imported U1 body. The corrected maximum body is 1.3 × 1.7 × 0.6 mm from TI DRL0006A. The local footprint already had the correct body. The local BAT_F open between U5 pins 3 and 4 was repaired with a short trace. The user's routing, via and silk edits are included in the matching exports.

GPIO2 high at reset follows Espressif's glitch recommendation. GPIO8 must be high for ROM download with GPIO9 low. The USB divider provides about 3.0 V at 5 V VBUS. Check battery cold boot, USB insertion, reset and manual USB download on hardware. GPIO21 is also ROM UART TX and may produce serial activity before setup. Firmware drives it low immediately and uses USB CDC, but first-pixel reset flashes still need a scope check. Do not burn eFuses to suppress logs. Hardware shake-to-wake remains future firmware work.

The [21-page guide](exports/V4_Compass_BOM_and_Power_Guide.pdf) includes the revised rear map, R27, pin assignments and startup checks. The complete build has six rear parts, R23-R27 and C24, and 58 fitted parts total. C12, C13 and R8 remain DNP. Cuprio revision 11 has the same functional pin map and 139/139 connections. Its copper was routed separately. Use local KiCad and its checked ZIP as the local manufacturing reference. Cuprio review still flags annular rings for PCBWay, edge-clearance settings and small labels. Confirm the chosen fabricator's capability and the battery slot before release.

## USB sensing and shake display · 22 December 2026

Fit R25 (100 kΩ) and R26 (150 kΩ) on the back under the XIAO. VBUS drives D8/GPIO8 through this divider at 60% of VBUS. Use USB CDC. Earlier boards lack this divider and can read a floating input with this firmware. The XIAO charger still uses the bottom contacts. The boost stays on when the display blanks. Verify charge termination and net charge current with the display dark and during animation.

USB presence blanks the needle after 100 ms. In either mode three alternating acceleration peaks on one axis within 600 ms bring up a three-second voltage gauge. It runs independently of the magnetometer. USB flashes the next bar when available. This indicates USB power only. Verify the pack is present. The gauge estimates terminal voltage including any loading or charging offset. Calibrate against a meter before relying on it. See guide p. 16 for thresholds. A low reading halves the needle colour codes below 3.40 V and restores full brightness above 3.55 V. Below 3.10 V the display blanks. These are provisional thresholds, with no hardware cutoff or closed-loop current control.

[All 52 pad-layer contacts](verification/thermal-relief.csv) show thermal relief in the final pours. The audit samples zone copper 0.10 mm outside each pad, separately from routed tracks. A second refill and the Gerber polygons matched the saved zone geometry.

## 5 V regulation and battery protection · 21 December 2026

Use 75 kΩ and 10.2 kΩ precision 0603 resistors at R1 and R2. Leave C12, C13 and R8 empty. R16, R22, R23 and R24 now form a parallel bank feeding C17 and C23. C24 adds a third identical 22 µF output capacitor. Use only matching artwork, placement data and stencils. The outline, holes, slot, modules, connectors and U1 switching loop are unchanged.

## Copper revision · 21 December 2026

The [rear via map](verification/vias.png) identifies all 83 vias. See the [per-via measurements](verification/vias.csv) and [connectivity check](verification/README.md#via-audit--26-december-2026) for both sides.

[Inspect the current copper map](verification/planes.png) with both sides viewed from above. The only front fill is GND. The rear power pours are 3.3 V and LED5 after R15. Local rear ground returns include the area under U1 required by the [TI layout guidance](../../Datasheets/tps61023.pdf#page=18). R15 still isolates V5 from LED5.

All 45 front ground pads now use thermal relief. TP5, TP6 and TP7 each have four 0.25 mm spokes. Other test pads use individual traces. Short ground routes supplement constrained spokes, including at the battery slot on both sides. Vias remain solid. See the [pad audit and battery reconnect tests](verification/reconnect.md) for exceptions to four-way symmetry and outstanding risks.

The [fabrication ZIP](exports/v4-Gerbers.zip) includes 83 vias and two battery drills. The [STEP](exports/v4.step), [top](exports/v4-top.png) and [bottom](exports/v4-bottom.png) show the revised board. The ZIP is for design review pending electrical qualification.

## Full-brightness needle · 19 December 2026

**Fit 2.7 kΩ at R12 before using brightness 255/255.** The 25 compass patterns retain their original colours and pixel positions. On a board with 4.42 kΩ at R12, keep the previous firmware or set BRIGHTNESS to 50 and rebuild. The 56-pixel full-white pattern exceeds the design budget. The [R12 and R21 parts](https://in.element14.com/yageo/rc0603fr-072k7l/res-2k7-1-0-1w-0603-thick-film/dp/9238530) are identical 0603, 1%, 100 mW resistors. One 10-piece pack covers both positions on five boards.

This package incorporates the edited VIN widths near U1, the via at (113.25, 65.25) mm and the revised C20 and rear probe labels. Use the updated fabrication ZIP with the matching schematic, BOM and firmware.

## Compact V4 · 20 December 2026

**37.85 × 33.00 mm bare PCB.** The left edge is at X = 84.45 mm, 0.05 mm farther in than the 37.90 mm revision. The right edge stays at X = 122.30 mm. This leaves 0.850 mm of board outside the left mounting hole and 0.836 mm outside the right one. The XIAO projects another 0.05 mm beyond the board, so the assembled USB-to-matrix span stays the same. KiCad job metadata includes the 0.05 mm outline stroke and reports 37.90 × 33.05 mm. Route the outline on its centreline.

The compact U3 footprint omits the two unused carrier lands for MTDI and MTDO (17 and 18). The Seeed module needs no modification. A front copper keepout leaves the board clear beneath those contacts. Pads 1–16 and 19–22 retain their positions. Keep the compact footprint when updating from the library. The original full footprint extends past the new edge.

The XIAO, MPU6050, QMC5883L, connectors, three mounting holes, internal battery slot, both logos and all seven rear probes retain their positions. The XIAO still omits only the two unused debug lands. Fit R23 through R27 and C24 on the rear. Use the matching ZIP, stencil, placement file and STEP model.

## Reading the revised layout

See the [component guide](exports/V4_Compass_BOM_and_Power_Guide.pdf) for the power map, protection limits, annotated BOM, supplier links, probes, matrix and component roles. The [purchasing CSV](exports/v4-purchasing.csv) lists alternatives and ordering units. Verify pricing, availability and minimum quantities. Pages 13 and 15 explain the input pulse and voltage tests.

### Shopping for one board

Start with **one 75 kΩ R1**. The [shopping CSV](exports/v4-shopping-list.csv) includes two zero-quantity replacement options for troubleshooting. They share that one position. Leave the Excel checklist's standard order intact. Only consider a replacement after repeatable loaded TP4 measurements as described on [page 15](exports/V4_Compass_BOM_and_Power_Guide.pdf#page=15).

Pages 17 to 19 of the [guide](exports/V4_Compass_BOM_and_Power_Guide.pdf#page=17) show the tuning procedure and separate front and rear placement maps. C12, R8 and C13 are optional bench spares. Their fitted quantity is zero in the BOM and the shopping checklist.

Use the [Excel checklist](../../outputs/v4-bom-checklist/V4_BOM_Input_Revision.xlsx) or [consolidated shopping list](exports/v4-shopping-list.csv) to order each part once. The shopping list includes **37 board codes** for 58 placements and four accessory lines. Quantities exclude spares. Check minimum packs and the separate harness requirements. The workbook retains earlier sourcing records, found and purchased states. Use **Cart review** to distinguish those records from new recommendations, particularly C4, C5, C9, C15 and R19. A Robu cart search is a part-number lookup based on the supplied cart. It does not confirm live stock.

| Order code | Qty | Locations |
| --- | ---: | --- |
| 0603X106K160NT | 2 | C1, C4 |
| GRM188R71H104KA93D | 6 | C5, C6, C8, C18, C20, C21 |
| CL05B104KO5NNNC | 1 | C11 only, 0402 |
| RC0603FR-074K7L | 4 | R4, R5, R19, R27 |
| RC0603FR-07100KL | 4 | R6, R7, R18, R25 |
| CL10A226MO7JZNC | 3 | C2, C3, C24 |
| RC0603FR-072K7L | 2 | R12, R21 |
| RC0603JR-070RL | 3 | R13, R14, R15 |

R6 and R7 remain fitted. The ADC pin sees half the cell voltage, nominally 2.1 V at 4.2 V. Shake for the approximate voltage display. U4 pin 9 (AD0) connects to ground directly, keeping address 0x68 without R3.

For C9 use **220 nF**. [GRM188R71H224KAC4D](https://in.element14.com/murata/grm188r71h224kac4d/cap-0-22-f-50v-10-x7r-0603/dp/2688525) is the 50 V option. The earlier cart entry ending in 223KA01D is 22 nF. Skip the duplicate 10 Ω entries, 7 pF, 10 pF, 2.2 nH, 121 kΩ, 560 Ω and 0402 1 kΩ for this build. R20 takes 1 kΩ in 0603.

With USB on the left, J1 reads DIN (3), 5V (2), GND (1) from top to bottom. The labels run along the right edge of the connector on the front. Read them before plugging in the cable. DIN identifies the matrix destination of the board's DOUT signal. J3 has + above −. The 5V, MPU and MAG labels sit beside their respective LEDs.

**18 December 2026 indicator revision.** D1 monitors the boost output at TP4, before R15. U6 is the [Microchip TCM809LENB713](https://ww1.microchip.com/downloads/en/devicedoc/21661e.pdf). Its active-low reset output goes high after V5 stays above the threshold for 140–560 ms. The threshold is 4.63 V nominal, 4.56–4.70 V at 25 °C and 4.50–4.75 V over temperature. A sustained undervoltage turns D1 off. Very brief dips can be filtered. Check TP4 and TP7 against TP5 for voltage accuracy and load droop. This detector cannot indicate overvoltage or an open R15.

U6 pin 1 is ground, pin 2 drives R19 and pin 3 senses V5 with C18 nearby. [element14 India lists U6](https://in.element14.com/microchip/tcm809lenb713/reset-monitor-4-63v-sot-23b-3/dp/9762744) as order code 9762744, supplied from the UK. The detector does not control the converter. R9 pulls EN directly to VIN. There is no separate 2.93 V boost cutoff. Use a protected 1S pack and test low-charge startup and recovery.

The original [SN74AHCT1G125DBVR](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf) accepts a logic high from 2 V and runs from LED5 (4.5–5.5 V). U2 pins 1 and 3 go to ground, 2 to DATA, 4 to R17 and 5 to LED5. C20 bypasses pin 5. Order the DBV package with 0.95 mm pitch. The [DCKR variant](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf#page=23) uses 0.65 mm pitch and will not fit. [element14 India](https://in.element14.com/texas-instruments/sn74ahct1g125dbvr/ic-74ahct-single-gate-smd/dp/3119389) listed a five-piece minimum at ₹68.25 before shipping. Recheck price and UK dispatch. TI also lists [TPS61023DRLT](https://www.ti.com/product/TPS61023/part-details/TPS61023DRLT) as a carrier option for U1.

TP1 remains at (103.80, 42.85) mm and TP6 reads 3V3 on the V3V3 net.

The V3 redstone graphics are board silkscreen polygons. The back keeps the original centre at (96.4, 46.4) mm. The front keeps the original size and X coordinate, with its centre 2.15 mm lower at (116.5, 69.65) mm to clear U2 and C20. Both are visible in the board previews. The assembly map remains a component locator.

The [bottom view](exports/v4-bottom.png) shows the seven 1 mm test pads, each marked with its TP number and signal. Probe from the back with USB on the right. The SW probe location remains the top-side L1 termination, with no separate test pad or stub.

R23 through R27 and C24 are on the rear. Use the [assembly map](exports/v4-assembly.svg) for IC and module positions. The five-pin level shifter U2 sits below L1, just left of the lower-right mounting hole with USB on the left. See section 08 of the [schematic](exports/v4-schematic.pdf) for the signal path from GPIO21 through U2 and R17 to J1 pin 3.

The power stage follows the orientation of [TPS61023 Figure 10-1, page 18](../../Datasheets/tps61023.pdf#page=18) rotated 90° counterclockwise. C2 and C3 bridge V5 and GND above U1. C1 below U1 and C11 to its right bypass VIN. L1 is to the right and the feedback divider is to the left. L1 moved 0.15 mm toward U1. Widened local VIN and V5 traces and stitching vias support the power paths. The optional snubber, via count and pour shapes differ from the example.

## Passive sizes and placement

Fit 52 components on top. After front reflow, hand-solder R23 and R24 opposite the two front damping resistors, then C24 near TP4 on the back. Rear paste data are included for two-sided production. Complete both sides before any powered test.

| Fitted resistors and capacitors | Count | Placement |
| --- | ---: | --- |
| 0603 | 32 | 17 capacitors and 15 resistors. C24 is on the rear |
| 0402 | 4 | C11 clears L1 and C1 at VIN. R9 clears C1 and the wide VIN route. R10 and R11 keep the OV sense network between R13, R14, R16 and U5. |
| 0805 and 1206 | 6 | Four parallel 1 Ω resistors and two parallel 100 µF capacitors |

The fitted passives use 24 distinct order codes. D1–D3 remain 0402 LEDs. Leave C12, R8 and C13 empty. Their footprints have no stencil openings.

[TI section 8.2.2.4](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=15) recommends a feedforward zero near 1 kHz above 40 µF. The three local capacitors total 66 µF nominal, approximately 20.52 µF at 5 V from the [Samsung bias curve](https://product.samsungsem.com/mlcc/CL10A226MO7JZN.do). Even adding 5.6 µF nominal for the main matrix gives 26.12 µF. With 75 kΩ, 220 pF would place the zero at 9.65 kHz. Keep C12 open and verify loop response on hardware.

**C15** uses [Yageo CC0603JRX7R9BB332](https://yageogroup.com/download/specsheet/CC0603JRX7R9BB332), 3.3 nF ±5%, 50 V X7R 0603. [Robu R143632](https://robu.in/product/cc0603jrx7r9bb332-yageo-cap-ceramic-0-0033uf-50v-x7r-5-pad-smd-0603-125c-t-r/) lists both cut tape and a 4,000-piece reel minimum. Confirm the small-quantity price at checkout. A same-size C0G fallback is [Kemet C0603C332G5GACTU](https://in.element14.com/kemet/c0603c332g5gactu/cap-mlcc-3300pf-50v-c0g-np0-0603/dp/4758241).

[TI equation 3](https://www.ti.com/lit/ds/symlink/tps2595.pdf#page=21) estimates 12.73 V/ms or 12.12–13.40 V/ms with initial C15 tolerance. At nominal C1 + C11 this corresponds to 122–135 mA of capacitor charging alone. [Table 7.6](https://www.ti.com/lit/ds/symlink/tps2595.pdf#page=8) gives 10 V/ms typical at 3.3 V with 1 µF and 100 Ω. Measure C15 under bias and check TP2, TP4 and total input current at 3.1, 3.7 and 4.2 V with cold and warm starts. The estimate excludes X7R temperature and bias changes, the running boost and the separate resistor bank charging pulse.

The [MPU6050 circuit on page 22](../../Datasheets/MPU-6050-QFN-24-3-Axis-GyroAccelerometer-IC-1.pdf#page=22) calls for **10 nF at VLOGIC**. Fit that value at C22 instead of the previous 100 nF. Use 2.2 nF X7R rated for 50 V at C7. C5 filters REGOUT and C6 bypasses VDD. With C5 enlarged, the REGOUT trace is 1.60 mm to the pad centre (previously 1.48 mm). C5 has a nearby ground via shared with AD0. C22 moved 0.19 mm toward U4.

C9 now aligns with IC1 pin 8. The SETP path shortens from 2.71 to 2.04 mm and the SETC path from 6.06 to 5.39 mm excluding via barrels. The magnetometer reservoir C10 connects directly to IC1 pin 10 on the front. The MPU interrupt and 3.3 V feed no longer cross the center of IC1. See the [QMC5883L guidance on page 8](../../Datasheets/C976032_5B9A2F3901E175046CBA037B1F18A1F2.pdf#page=8) for magnetic materials and capacitor ESR. Verify heading with the actual assembled hardware and the matrix running.

## Harness and assembly

Keep the repinned V3 harness. With the battery and USB removed, check continuity between J3 pin 1 and TP5. Measure the disconnected pack's polarity separately before plugging it in. No reverse-polarity protection is fitted.

| Connector | Pin 1 | Pin 2 | Pin 3 |
| --- | --- | --- | --- |
| J3 battery, SH 1.0 mm | GND | BAT+, 1S 4.2 V max | — |
| J1 matrix, SH 1.0 mm | GND | LED5 | DOUT to DIN |

- [Fabrication ZIP](exports/v4-Gerbers.zip) contains the two copper layers, masks, paste, legends, routed edges, mixed drill file and Gerber job. Board thickness is 1.6 mm. Specify plated half-holes at the **internal XIAO battery slot**. Confirm the fabricator can machine this feature after plating. The three mounting holes are on Edge.Cuts.
- [BOM](exports/v4-BOM.csv) and [placement](exports/v4-positions.csv) cover 52 front and 3 rear parts. C12, R8 and C13 are unpopulated. Exclude TP1–TP7 from assembly. Verify pad 1 against the supplier's tape orientation. Use the order code column for passive candidates and check package, value and ratings before substitution. U5 pad 9 must be soldered to ground.
- Relative to the 41 mm board, compact V4 trims 1.45 mm at the USB edge and 1.70 mm at the matrix edge. The three mounting holes, battery slot, connectors, sensors and XIAO retain their previous coordinates. XIAO pads 3 and 4 are shortened by 0.15 mm at the slot edge, moving their centers 0.075 mm. Pads 15 and 16 combine the old lands and plated half-holes, with centers aligned to the original drills, 0.055 mm from the old SMD centers. The 1.20 mm lands around 0.80 mm drills give a nominal 0.20 mm annulus before routing. Each battery contact has two small stencil windows on supported copper clear of the drills. Inspect the joints through the slot and touch up by hand if needed. C12, R8 and C13 have no stencil openings.
- The three 0402 LEDs run left to right in the top view with USB on the left. D1 green shows that V5 has cleared the U6 threshold. D2 blue indicates an MPU6050 sample and D3 orange indicates a QMC5883L sample. The sensor LEDs require the V4 sketch. D1 does not establish output accuracy under load.

## Ordering the indicators in India

Order one pack of each from the [RoboticsDNA SMD LED catalogue](https://roboticsdna.in/shop/?filter_category=smd-led&post_type=product). Each pack contains 100 LEDs. The BOM lists the seller's SKU for these three rows. Each board uses one LED of each colour.

| LED | 0402 colour | RoboticsDNA SKU | Series resistor |
| --- | --- | --- | --- |
| D1 | Green | RDNA-B34.4 | R19, 4.7 kΩ |
| D2 | Blue | RDNA-C40.3 | R20, 1 kΩ |
| D3 | Orange | RDNA-B34.2 | R21, 2.7 kΩ |

Orange replaces amber for the magnetometer. These are generic parts. The listing does not specify forward voltage, polarity markings or light output at the board's low drive currents. Test one of each with a meter for polarity and check the lands against a sample before reflow. Pad 1 is the cathode toward the top edge with USB on the left. Confirm visibility on one powered board before assembling a batch, especially blue on the 3.3 V GPIO. The original options remain D1 APHHS1005LCGCK, D2 APHHS1005LQBC/D-V and D3 150040AS73240 (amber).

## Power path and design limits

**J3 accepts a protected 1S battery, 4.2 V full. TP4 is the nominal 5 V output.** The [TPS61023](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=5) regulates through R1 and R2. Their ratio gives 4.970 V typical in PWM and 5.020 V in PFM. The PWM reference plus 0.1% divider endpoints give about 4.836–5.104 V before leakage and transient effects. The light-load PFM maximum is unspecified. D1 is a threshold indicator, not a precision voltage check.

The BatteryPower net class defaults to 0.80 mm for BAT, BAT_F and VIN. XiaoBattery defaults to 0.60 mm for CELL. These are routing defaults. Check local widths again after editing.

- BAT runs at 0.80 mm from J3 toward R14 and R13. CELL has a short 0.50 mm connection to the two 0.30 mm drilled vias at R14 and 0.60 mm along the main run. The thinner branch feeds R7.
- BAT_F uses 0.80 mm from R13 toward C16, with a 0.40 mm branch into U5 pin 4 and a 0.40 mm connection to pin 3. The narrow R10 trace is a sense connection. Check transients at U5.
- VIN leaves U5 on a short 0.35 mm escape and expands to 0.65 mm and then 0.80 mm. Check voltage drop under load, including the 0.52 mm run near the feedback network and the 0.32 and 0.50 mm SW sections.
- A 45° routing grid applies to track directions. Three-way branches and multiple connections inside pads can still have perpendicular arms. Verify voltage drop and temperature at the intended load before production.

J3 feeds two separate branches. R14 links the XIAO battery pad and charger directly to the pack. R13 feeds the TPS259573 eFuse, followed by the TPS61023 and R15 to the matrix. The XIAO USB 5 V pin is isolated from V5. Remove links only with all power disconnected. Leave R14 installed for normal charging. The eFuse protects only the boost branch.

| Point | Function |
| --- | --- |
| TP1 / TP5 | Battery input (4.2 V maximum) / common ground |
| TP2 | Protected input VIN feeding U1 and L1 |
| TP3 | Boost enable pulled up to VIN through R9 (47 kΩ) |
| TP4 | Regulated V5 before R15, nominal 5 V |
| TP6 | XIAO 3.3 V |
| TP7 | Matrix supply LED5 after R15, nominal 5 V |
| L1 pad 2 | SW probe point on the left inductor termination. Use the existing pad to avoid a stub. |

R10 and R11 set nominal overvoltage shutdown near 4.99 V. C15 controls input slew. With R12 at 2.7 kΩ, [TI equation 4](https://www.ti.com/lit/ds/symlink/tps2595.pdf#page=21) gives a nominal **0.781 A boost input limit**. The calculation uses 2000 divided by R12 in ohms plus 0.04 A. Combining ±1% resistance with an assumed ±7.5% limit error gives 0.715 to 0.847 A. Confirm the actual trip current at single-cell voltages. These estimates exclude temperature drift of R12 and brief overcurrent before U5 responds.

At 3.1 V on TP2 the heaviest frame draws an estimated 632 mA average through the boost branch. The XIAO and sensors draw separately through R14. At the upper U5 estimate just 153 mA remains for all other loads against the [JST SH rating](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) of 1 A with AWG 28. Check the actual wire gauge, contacts, pack and total current at J3. The [WLY-103443 sheet](https://robu.in/wp-content/uploads/2025/03/R177573.pdf#page=4) lists 1.5 A maximum discharge. An overload on the XIAO branch bypasses U5.

The [WS2812B-Mini sheet](../../Datasheets/WS2812B-MINI.pdf#page=3) gives 16 mA per colour channel and 0.7 mA idle per pixel as reference figures. At brightness 255, frames 6, 17, 18 and 19 each average about 328 mA including idle. The current peaks depend on PWM alignment. These figures apply to the specified LEDs and needle patterns.

BAT → (R16 ∥ R22 ∥ R23 ∥ R24) → DAMP → (C17 ∥ C23) → GND. Require at least 55 µF effective at 4.2 V. See [input and voltage tests](verification/reconnect.md).

## Firmware

Open [firmware_v4.ino](../../firmware_v4/firmware_v4.ino) with ESP32 Arduino 3.3.12 and Adafruit NeoPixel 1.15.5. Keep USB CDC enabled and use USB serial at 115200. GPIO20 drives D3, so do not use it for an external UART receiver.

```sh
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32C3:CDCOnBoot=default,DebugLevel=none firmware_v4
```

GPIO6/7 are SDA/SCL. GPIO4 listens to MPU INT and GPIO10 to QMC DRDY. Successful ready checks and full I²C reads produce 50 ms pulses on GPIO5 and GPIO20, at most four per second. A failed sensor retries independently. Missing samples blank the needle. GPIO21 drives the 56-pixel matrix through U2. Recalibrate after assembly, particularly the magnetic offsets, and compare readings with the converter loaded and unloaded.

## Verification record

The [release checker](../../test_code/v4_release_check.py) tests schematic and BOM data, placement, paste and the 11 fabrication files with KiCad 9.0.4. Run from the repository root. The revised board has 58 fitted components, three empty positions and seven rear probes. ERC, schematic parity, DRC, the separate 0.10 mm silk check, matrix DRC and the [83-via audit](verification/vias.csv) passed. Confirm manufacturing of the slot and plated half-holes before ordering. No enclosure fit check.

The [test report](verification/reconnect.md) records all current rail, drift and protection tests. The [75 matrix cases](exports/v4-matrix-load.csv) cover the 25 compass frames at three battery levels. The ideal 2 kHz pulse estimate reaches 391 mA on page15 and needs 4.51 µF for a 0.20 V droop at TP2 = 3.1 V and 5 V output. Test with the real wiring and load. Firmware host tests passed timing, short transfers, overflow, timeout, wrap and recovery.

### Matrix variants

### Check the external matrix before assembly

The V4 daughterboard and the external 56-pixel matrix are separate designs. Start with V4 R1 at 75 kΩ and R17 at 100 Ω. Confirm the fitted matrix before energising J1.

| Matrix PCB under KiCAD | Series R1 on matrix | Nominal matrix capacitors | Action |
| --- | --- | --- | --- |
| `new_ledMatrix/new_ledMatrix.kicad_pcb` | 470 Ω | 56 × 100 nF | The tested matrix worked with 470 Ω at R1. The PCB and schematic now match. |
| `ledMatrix/new_ledMatrix.kicad_pcb` | 420 Ω | 1000 µF | Check start-up and loop stability with the actual capacitance. |
| `new_ledMatrix/new_ledMatrix.kicad_pcb(2).kicad_pcb` | 420 Ω | 1000 µF plus 12 × 100 nF | Same bulk-capacitor check. |

The ngspice input test drives 300 ns and 900 ns high pulses through V4 R17 and the matrix resistor into 15 pF. With the tested 470 Ω matrix resistor and 100 Ω at R17, both simulated pulses reach 5 V. The first 3.5 V crossing occurs 10.3 ns after the source midpoint. The alternate 420 Ω versions reach 5 V with a 9.4 ns delay. This ideal source omits wiring and buffer impedance. Check the waveform at the first pixel. The [TPS61023 recommended effective output capacitance](../../Datasheets/tps61023.pdf#page=4) extends to 1000 µF. A 1000 µF matrix plus the daughterboard exceeds that figure by nominal sum. Check actual effective values, startup and [feedback compensation](../../Datasheets/tps61023.pdf#page=15) before relying on that combination. The open C12 choice assumes the main 56-pixel matrix. Revalidate with any alternate display.

## Bench tests still required

A V3 short from BAT to GND with no matrix attached implicates the daughterboard. The inductor makes a failed SW-to-GND switch look like an input short. Other candidates include C1, the XIAO battery circuit and solder bridges. With all power removed and the rails discharged, isolate the inductor and compare resistance on each side to ground. Check again after isolating U1 if needed. Do not reconnect the LiPo to a shorted board. A resistance reading cannot identify the transient that caused a failure.

**Prototype tests only.** Use the [input and output qualification procedure](verification/reconnect.md). Verify J3, R16 and R22–R24 transient limits and the voltage window before connecting a battery.

1. Inspect the unpowered V4 assembly and measure BAT, VIN and V5 resistance to ground after capacitor settling. Check J3 polarity and the XIAO slot. Start with R14 and R15 open, no USB and no battery. Use a current-limited bench supply, first at 3.7 V with a low current limit. Stop on a persistent current limit or heating. Verify TP2, TP3 and TP4 before connecting loads. At a steady 5 V on TP4, allow 560 ms for D1. It should work even with R14 and R15 open.
2. Capture both plug and unplug events using a battery simulator, the actual lead and a short ground spring at U1. Measure VIN, EN, VOUT and SW at the device, including rapid reconnects with residual output charge. Check 3.1, 3.7 and 4.2 V. Target 4.90–5.10 V in steady operation. Include startup peaks and reject operating excursions beyond 4.80–5.20 V. Keep VIN and VOUT inside their operating ranges and check measured peaks and durations against [TI section 6.1](https://www.ti.com/lit/ds/symlink/tps61023.pdf). Do not use absolute maximum ratings as design targets.
3. With power off between changes, fit R14 and then R15. Test the XIAO and sensors first, then the intended matrix. Run all 25 orientations at 255/255, holding frames 6 and 15 and checking transitions. Record total J3 current, loaded TP2 voltage and temperature at U1, U5, L1, J3 and the VIN necks. Stop if the harness or pack rating is exceeded, U5 cycles or a part overheats. With the compass needle running, measure TP4, TP7 and the matrix input relative to their local grounds at 3.1, 3.7 and 4.2 V input. Require 4.90 to 5.10 V settled. Record dips and peaks during frame changes and reject excursions outside 4.80 to 5.20 V. Check 20 controlled reconnects at each input voltage with and without the matrix. Record overshoot, startup current, voltage droop, thermal rise, eFuse cycling and any unexpected resets. A bench supply can mask battery transients. Repeat with the verified protected pack only once the bench tests pass.
4. Verify charging with the correct pack and no bench supply attached. Check USB insertion and removal, charge termination, and operation near low battery. Use test firmware to suppress one sensor read at a time. Only its activity light should stop. Check D1 independently of the firmware. Confirm D1, indicator visibility and heading stability with the matrix off and running. Record results before releasing a production batch.

See the [TPS61023 layout guide](https://www.ti.com/lit/an/slvaes4/slvaes4.pdf), [TPS259573 eFuse](https://www.ti.com/lit/ds/symlink/tps2595.pdf), [hot-plug transients](https://www.analog.com/media/en/technical-documentation/application-notes/an88f.pdf), [XIAO battery charging](https://wiki.seeedstudio.com/XIAO_ESP32C3_Getting_Started/).
