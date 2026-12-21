# Compass daughterboard V4

**Prototype for bench validation.** Open [v4.kicad_pro](v4.kicad_pro) in KiCad 9. Use the [schematic](exports/v4-schematic.pdf), [component map](exports/v4-assembly.svg) and [top view](exports/v4-top.png) together. The project includes local symbols and footprints. For 3D models keep the repository's `3D_models` directory in place and use the KiCad 9 model library.

**Read the [20 December verification report](verification/README.md) before ordering.** The PCB passes the KiCad checks. C17 falls short of the 47 µF target on its typical bias curve. The 5 V rail needs a light-load check with C12 fitted and open. Review the MPU6050 ground return before production. The PDF and BOM describe the existing prototype.

## Copper revision · 21 December 2026

The [rear via map](verification/vias.png) identifies all 77 vias. See the [per-via measurements](verification/vias.csv) and [connectivity check](verification/README.md#via-audit--21-december-2026) for both sides.

[Inspect the current copper map](verification/planes.png) with both sides viewed from above. The only front fill is GND. The rear power pours are 3.3 V and LED5 after R15. Local rear ground returns include the area under U1 required by the [TI layout guidance](../../Datasheets/tps61023.pdf#page=18). R15 still isolates V5 from LED5.

All 44 front ground pads now use thermal relief. TP5, TP6 and TP7 each have four 0.25 mm spokes. Other test pads use individual traces. Short ground routes supplement constrained spokes, including at the battery slot on both sides. Vias remain solid. See the [pad audit and battery reconnect tests](verification/reconnect.md) for exceptions to four-way symmetry and outstanding risks.

The refreshed [manufacturing ZIP](exports/v4-Gerbers.zip) includes 77 vias and two battery drills. The [STEP](exports/v4.step) includes the new via. The older verification figures, assembly renders and guide illustrations predate this change. Use the board and current map for copper and drill locations. Earlier electrical qualification concerns still apply.

## Full-brightness needle · 19 December 2026

**Fit 2.7 kΩ at R12 before using brightness 255/255.** The 25 compass patterns retain their original colours and pixel positions. On a board with 4.42 kΩ at R12, keep the previous firmware or set BRIGHTNESS to 50 and rebuild. The 56-pixel full-white pattern exceeds the design budget. The [R12 and R21 parts](https://in.element14.com/yageo/rc0603fr-072k7l/res-2k7-1-0-1w-0603-thick-film/dp/9238530) are identical 0603, 1%, 100 mW resistors. One 10-piece pack covers both positions on five boards.

This package incorporates the edited VIN widths near U1, the via at (113.25, 65.25) mm and the revised C20 and rear probe labels. Use the updated fabrication ZIP with the matching schematic, BOM and firmware.

## Compact V4 · 20 December 2026

**37.85 × 33.00 mm bare PCB.** The left edge is at X = 84.45 mm, 0.05 mm farther in than the 37.90 mm revision. The right edge stays at X = 122.30 mm. This leaves 0.850 mm of board outside the left mounting hole and 0.836 mm outside the right one. The XIAO projects another 0.05 mm beyond the board, so the assembled USB-to-matrix span stays the same. KiCad job metadata includes the 0.05 mm outline stroke and reports 37.90 × 33.05 mm. Route the outline on its centreline.

The compact U3 footprint omits the two unused carrier lands for MTDI and MTDO (17 and 18). The Seeed module needs no modification. A front copper keepout leaves the board clear beneath those contacts. Pads 1–16 and 19–22 retain their positions. Keep the compact footprint when updating from the library. The original full footprint extends past the new edge.

The XIAO, MPU6050, QMC5883L, connectors, three mounting holes, internal battery slot, both logos and all seven rear probes retain their positions. The XIAO still omits only the two unused debug lands. All fitted parts remain on the front. Use the matching ZIP, stencil, placement file and STEP model.

## Reading the revised layout

Open the [purchasing and 5 V guide](exports/V4_Compass_BOM_and_Power_Guide.pdf) for the illustrated power paths, protection limits, supplier links and order estimates. Page 9 shows the rear probe map. Pages 10 and 11 cover the simulations and matrix checks. [Page 12](exports/V4_Compass_BOM_and_Power_Guide.pdf#page=12) explains U5 and U6 side by side and lists the roles of all 51 fitted parts and two unpopulated positions. The [design BOM](exports/v4-BOM.csv) explains each part’s function. The BOM now pairs the schematic part number or LED seller code with an order code and selection status. Suggested codes are sourcing options. The [purchasing CSV](exports/v4-purchasing.csv) adds vendors, guide pages and pack sizes. Prices and stock are snapshots. Check stock and pack sizes before ordering. See [page 13](exports/V4_Compass_BOM_and_Power_Guide.pdf#page=13) for R16 pulse limits and [page 14](exports/V4_Compass_BOM_and_Power_Guide.pdf#page=14) for V4 current and display limits. [Page 15](exports/V4_Compass_BOM_and_Power_Guide.pdf#page=15) gives the resistance drift criteria and bench procedure.

### Shopping for one board

Use the [Excel checklist](../../outputs/v4-bom-checklist/V4_BOM_Checklist.xlsx) or [consolidated shopping list](exports/v4-shopping-list.csv) to order each part once. The shopping list includes **36 board codes** for 51 placements and four accessory lines. Quantities exclude spares. Check minimum packs and the separate harness requirements. The workbook retains earlier sourcing records, found and purchased states. Use **Cart review** to distinguish those records from new recommendations, particularly C4, C5, C9, C15 and R19. A Robu cart search is a part-number lookup based on the supplied cart. It does not confirm live stock.

| Order code | Qty | Locations |
| --- | ---: | --- |
| 0603X106K160NT | 2 | C1, C4 |
| GRM188R71H104KA93D | 6 | C5, C6, C8, C18, C20, C21 |
| CL05B104KO5NNNC | 1 | C11 only, 0402 |
| RC0603FR-074K7L | 3 | R4, R5, R19 |
| RC0603FR-07100KL | 4 | R2, R6, R7, R18 |
| RC0603FR-072K7L | 2 | R12, R21 |
| RC0603JR-070RL | 3 | R13, R14, R15 |

R6 and R7 remain fitted. The ADC pin sees half the cell voltage, nominally 2.1 V at 4.2 V. The firmware does not yet report battery level. U4 pin 9 (AD0) connects to ground directly, keeping address 0x68 without R3.

For C9 use **220 nF**. [GRM188R71H224KAC4D](https://in.element14.com/murata/grm188r71h224kac4d/cap-0-22-f-50v-10-x7r-0603/dp/2688525) is the 50 V option. The earlier cart entry ending in 223KA01D is 22 nF. Skip the duplicate 10 Ω entries, 7 pF, 10 pF, 2.2 nH, 121 kΩ, 560 Ω and 0402 1 kΩ for this build. R20 takes 1 kΩ in 0603.

With USB on the left, J1 reads DIN (3), 5V (2), GND (1) from top to bottom. The housing covers these front legends after assembly. DIN identifies the matrix destination of the board's DOUT signal. J3 has + above −. The 5V, MPU and MAG labels sit beside their respective LEDs.

**18 December 2026 indicator revision.** D1 monitors the boost output at TP4, before R15. U6 is the [Microchip TCM809LENB713](https://ww1.microchip.com/downloads/en/devicedoc/21661e.pdf). Its active-low reset output goes high after V5 stays above the threshold for 140–560 ms. The threshold is 4.63 V nominal, 4.56–4.70 V at 25 °C and 4.50–4.75 V over temperature. A sustained undervoltage turns D1 off. Very brief dips can be filtered. Check TP4 and TP7 against TP5 for voltage accuracy and load droop. This detector cannot indicate overvoltage or an open R15.

U6 pin 1 is ground, pin 2 drives R19 and pin 3 senses V5 with C18 nearby. [element14 India lists U6](https://in.element14.com/microchip/tcm809lenb713/reset-monitor-4-63v-sot-23b-3/dp/9762744) as order code 9762744, supplied from the UK. The detector does not control the converter. R9 pulls EN directly to VIN. There is no separate 2.93 V boost cutoff. Use a protected 1S pack and test low-charge startup and recovery.

The original [SN74AHCT1G125DBVR](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf) accepts a logic high from 2 V and runs from LED5 (4.5–5.5 V). U2 pins 1 and 3 go to ground, 2 to DATA, 4 to R17 and 5 to LED5. C20 bypasses pin 5. Order the DBV package with 0.95 mm pitch. The [DCKR variant](https://www.ti.com/lit/ds/symlink/sn74ahct1g125.pdf#page=23) uses 0.65 mm pitch and will not fit. [element14 India](https://in.element14.com/texas-instruments/sn74ahct1g125dbvr/ic-74ahct-single-gate-smd/dp/3119389) listed a five-piece minimum at ₹68.25 before shipping. Recheck price and UK dispatch. TI also lists [TPS61023DRLT](https://www.ti.com/product/TPS61023/part-details/TPS61023DRLT) as a carrier option for U1.

The GND legend at J1 moved down 0.03 mm for silk clearance. TP1 remains at (103.80, 42.85) mm and TP6 reads 3V3 on the V3V3 net.

The V3 redstone graphics are board silkscreen polygons. The back keeps the original centre at (96.4, 46.4) mm. The front keeps the original size and X coordinate, with its centre 2.15 mm lower at (116.5, 69.65) mm to clear U2 and C20. Both are visible in the board previews. The assembly map remains a component locator.

The [bottom view](exports/v4-bottom.png) shows the seven 1 mm test pads, each marked with its TP number and signal. Probe from the back with USB on the right. The SW probe location remains the top-side L1 termination, with no separate test pad or stub.

All fitted parts are on the front. The area beneath the XIAO is clear of printed labels. Use the [assembly map](exports/v4-assembly.svg) for references omitted from the silkscreen. The five-pin level shifter U2 sits below L1, just left of the lower-right mounting hole with USB on the left. See section 08 of the [schematic](exports/v4-schematic.pdf) for the signal path from GPIO3 through U2 and R17 to J1 pin 3.

The power stage follows the orientation of [TPS61023 Figure 10-1, page 18](../../Datasheets/tps61023.pdf#page=18) rotated 90° counterclockwise. C2 and C3 bridge V5 and GND above U1. C1 and C11 bypass VIN below U1. L1 is to the right and the feedback divider is to the left. L1 moved 0.15 mm toward U1. Widened local VIN and V5 traces and stitching vias support the power paths. The optional snubber, via count and pour shapes differ from the example.

## Passive sizes and placement

All 51 fitted components, including the hot-plug protection, are on the front for single-sided reflow. The [BOM](exports/v4-BOM.csv) and [placement file](exports/v4-positions.csv) match this revision. Use the new paste layer when ordering a stencil.

| Fitted resistors and capacitors | Count | Placement |
| --- | ---: | --- |
| 0603 | 32 | 17 capacitors and 15 resistors, including C5, C12, C15 and R19 |
| 0402 | 4 | C11 clears L1 and C1 at VIN. R9 clears C1 and the wide VIN route. R10 and R11 keep the OV sense network between R13, R14, R16 and U5. |
| 0805 and 1206 | 2 | R16 and C17 retain their pulse and capacitance requirements |

The fitted passives use 23 distinct order codes. D1–D3 remain 0402 LEDs. **Fit C12, 220 pF C0G. Leave R8 and C13 empty.** These two 0402 snubber positions are available for hand tuning next to SW if measurements show ringing.

[TI section 8.2.2.4](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=15) recommends a 1 kHz feedforward zero above 40 µF. The carrier and main matrix have 44 + 5.6 = 49.6 µF nominal. At 5 V, the [Samsung bias curve](https://product.samsungsem.com/mlcc/CL10A226MO7JZN.do) suggests about 13.68 µF on the carrier. Even adding 5.6 µF for the matrix gives only about 19.28 µF. The large-capacitance recommendation alone cannot justify C12. For the prototype, 732 kΩ and 220 pF give a 988 Hz zero (932–1051 Hz from initial tolerances). Scope V5 at TP4 on startup and load steps, including with the matrix disconnected. Verify effective capacitance and loop stability before production.

**C15** uses [Yageo CC0603JRX7R9BB332](https://yageogroup.com/download/specsheet/CC0603JRX7R9BB332), 3.3 nF ±5%, 50 V X7R 0603. [Robu R143632](https://robu.in/product/cc0603jrx7r9bb332-yageo-cap-ceramic-0-0033uf-50v-x7r-5-pad-smd-0603-125c-t-r/) lists both cut tape and a 4,000-piece reel minimum. Confirm the small-quantity price at checkout. A same-size C0G fallback is [Kemet C0603C332G5GACTU](https://in.element14.com/kemet/c0603c332g5gactu/cap-mlcc-3300pf-50v-c0g-np0-0603/dp/4758241).

[TI equation 3](https://www.ti.com/lit/ds/symlink/tps2595.pdf#page=21) estimates 12.73 V/ms or 12.12–13.40 V/ms with initial C15 tolerance. At nominal C1 + C11 this corresponds to 122–135 mA of capacitor charging alone. [Table 7.6](https://www.ti.com/lit/ds/symlink/tps2595.pdf#page=8) gives 10 V/ms typical at 3.3 V with 1 µF and 100 Ω. Measure C15 under bias and check TP2, TP4 and total input current at 3.1, 3.7 and 4.2 V with cold and warm starts. The estimate excludes X7R temperature and bias changes, the running boost and the separate R16 plug-in pulse.

The [MPU6050 circuit on page 22](../../Datasheets/MPU-6050-QFN-24-3-Axis-GyroAccelerometer-IC-1.pdf#page=22) calls for **10 nF at VLOGIC**. Fit that value at C22 instead of the previous 100 nF. Use 2.2 nF X7R rated for 50 V at C7. C5 filters REGOUT and C6 bypasses VDD. With C5 enlarged, the REGOUT trace is 1.60 mm to the pad centre (previously 1.48 mm). C5 has a nearby ground via shared with AD0. C22 moved 0.19 mm toward U4.

C9 now aligns with IC1 pin 8. The SETP path shortens from 2.71 to 2.04 mm and the SETC path from 6.06 to 5.39 mm excluding via barrels. The magnetometer reservoir C10 connects directly to IC1 pin 10 on the front. The MPU interrupt and 3.3 V feed no longer cross the center of IC1. See the [QMC5883L guidance on page 8](../../Datasheets/C976032_5B9A2F3901E175046CBA037B1F18A1F2.pdf#page=8) for magnetic materials and capacitor ESR. Verify heading with the actual assembled hardware and the matrix running.

## Harness and assembly

Keep the repinned V3 harness. With the battery and USB removed, check continuity between J3 pin 1 and TP5. Measure the disconnected pack's polarity separately before plugging it in. No reverse-polarity protection is fitted.

| Connector | Pin 1 | Pin 2 | Pin 3 |
| --- | --- | --- | --- |
| J3 battery, SH 1.0 mm | GND | BAT+, 1S 4.2 V max | — |
| J1 matrix, SH 1.0 mm | GND | LED5 | DOUT to DIN |

- [Fabrication ZIP](exports/v4-Gerbers.zip) contains the two copper layers, masks, paste, legends, routed edges, mixed drill file and Gerber job. Board thickness is 1.6 mm. Specify plated half-holes at the **internal XIAO battery slot**. Confirm the fabricator can machine this feature after plating. The three mounting holes are on Edge.Cuts.
- [BOM](exports/v4-BOM.csv) and [placement](exports/v4-positions.csv) cover 51 parts on the front. R8 and C13 are unpopulated. Exclude TP1–TP7 from assembly. Verify pad 1 against the supplier's tape orientation. Use the order code column for passive candidates and check package, value and ratings before substitution. U5 pad 9 must be soldered to ground.
- Relative to the 41 mm board, compact V4 trims 1.45 mm at the USB edge and 1.70 mm at the matrix edge. The three mounting holes, battery slot, connectors, sensors and XIAO retain their previous coordinates. XIAO pads 3 and 4 are shortened by 0.15 mm at the slot edge, moving their centers 0.075 mm. Pads 15 and 16 combine the old lands and plated half-holes, with centers aligned to the original drills, 0.055 mm from the old SMD centers. The 1.20 mm lands around 0.80 mm drills give a nominal 0.20 mm annulus before routing. Each battery contact has two small stencil windows on supported copper clear of the drills. Inspect the joints through the slot and touch up by hand if needed. R8 and C13 have no stencil openings.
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

**Battery input at J3 is 3.7 V nominal and 4.2 V fully charged. The regulated output at TP4 is 5 V nominal.** V4 keeps the original TPS61023 feedback divider with R1 at 732 kOhm and R2 at 100 kOhm. Using the typical feedback voltages in [TI's electrical characteristics](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=5), the divider gives about 4.95 V in PWM mode and 5.00 V in power-saving mode. The actual voltage varies with load and component tolerances.

The BatteryPower net class defaults to 0.80 mm for BAT, BAT_F and VIN. XiaoBattery defaults to 0.60 mm for CELL. These are routing defaults. Check local widths again after editing.

- BAT runs at 0.80 mm from J3 to R14 and R13. The XIAO feed from R14 to U3 uses 0.60 mm with two 0.30 mm drilled vias at each layer transition. The thinner CELL branch feeds the R7 measurement divider.
- BAT_F uses 0.80 mm from R13 toward C16, with a 0.55 mm branch into U5 pin 4 and a 0.40 mm connection to pin 3. The narrow R10 trace is a sense connection. Check transients at U5.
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

R16 and C17 form a series damping branch across BAT. C17 is 100 µF nominal. The [Murata chart](https://datasheet.octopart.com/GRM31CR61A107ME05L-Murata-datasheet-138746337.pdf#page=2) indicates about 30 µF at 4.2 V, below the 47 µF design target. Requalify this network before use. Qualify R16 for the actual plug-in pulse. Charging an ideal 100 µF from 0 to 4.2 V stores 0.882 mJ and can dissipate comparable energy in the series path. Verify C2 and C3 together at 5 V against TI's effective capacitance requirements. C12 is fitted for feedback compensation. The optional R8/C13 snubber stays empty.

## Firmware

Open [firmware_v4.ino](../../firmware_v4/firmware_v4.ino) with ESP32 Arduino 3.3.12 and Adafruit NeoPixel 1.15.5. Keep USB CDC enabled and use USB serial at 115200. GPIO20 drives D3, so do not use it for an external UART receiver.

```sh
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32C3 firmware_v4
```

GPIO6/7 are SDA/SCL. GPIO4 listens to MPU INT and GPIO10 to QMC DRDY. Successful ready checks and full I²C reads produce 50 ms pulses on GPIO5 and GPIO20, at most four per second. A failed sensor retries independently. Missing samples blank the needle. GPIO3 drives the 56-pixel matrix through U2. Recalibrate after assembly, particularly the magnetic offsets, and compare readings with the converter loaded and unloaded.

## Verification record

KiCad 9.0.4 ERC, DRC, schematic parity and an additional 0.10 mm silk clearance check passed. Of 60 footprints, 54 retain the previous placement and pad geometry. C5, C9, C12, C15, C22 and R19 have updated footprints, stencil or placement. The 106 tracks on BAT, BAT_F, CELL, VIN, V5, SW, EN and FB match the previous routes. Verify the internal plated slot with the fabricator and check startup and transients on hardware.

### Historical release check · 20 December 2026

Run `python test_code/v4_release_check.py` from the repository root with KiCad 9.0.4 on PATH. On Windows supply `--cli "C:/Program Files/KiCad/9.0/bin/kicad-cli.exe"` if needed. The check uses temporary files. It compares the current schematic, BOM, orders, SVG references, placements and fresh fabrication outputs with the release ZIP. It also runs ERC, DRC and schematic parity. It ignores export dates.

- 51 front placements, 2 empty footprints and 7 rear probes agree. The checker verifies AD0, battery sensing, C12, 0402 exceptions, shared order codes and per-board purchasing quantities.
- All 360 tracks use horizontal, vertical or 45° directions. The two perpendicular connections are at the centres of U5 pin 3 and C4 pad 1. The 71 vias and two XIAO battery drills match the mixed drill file. The three mounting holes are routed outlines. Confirm the internal plated half-holes with the fabricator.
- Reviewed the [TPS61023 layout example](../../Datasheets/tps61023.pdf#page=18) against V4. C2 and C3 bridge V5 and GND beside U1 pins 6 and 4. C11 is next to VIN pin 3. L1 remains on the front. All 11 fabrication files match fresh KiCad outputs except timestamps. The compact STEP geometry, renders and placement file were regenerated.
- Hardware checks remain open for startup, loop stability, total battery current, contact bounce, 5 V under load, heading calibration and thermal rise. No enclosure fit check was performed.

### Calculations and simulations

The board has 51 fitted parts, 2 tuning positions and 7 probe pads. The XIAO firmware compiled. Earlier simulated reads exercised independent MPU and QMC activity, missing samples, invalid status, short transfers, overflow and timeout. These checks exercise software logic only.

Run from the repository root using Python 3 with NumPy and ngspice. The scripts check key BOM values. The first repeats the passive plug-in simulation at 5 and 10 ns. The R16 script writes the [324-case pulse comparison](exports/v4-r16-pulse.csv). The matrix script writes the [75-case load table](exports/v4-matrix-load.csv) from the actual sketch. The SPICE deck independently tests one battery step and the data input.

```sh
python test_code/v4_power_check.py
python test_code/v4_r16_pulse.py
python test_code/v4_r16_drift.py
python test_code/v4_matrix_load.py
ngspice -b test_code/v4_input_and_data.cir
```

- **Regulation needs measurement.** Combining [U1's PWM reference limits](https://www.ti.com/lit/ds/symlink/tps61023.pdf#page=5) with opposite 1% R1/R2 tolerances gives 4.742–5.165 V before loop error, ripple, feedback leakage or cable drop. The low corner falls below the 4.75 V test target. Keep the original nominal 5 V circuit for prototype tests. Do not assume every unit meets the target.
- **Matrix current.** At 85% assumed efficiency with the low U5 estimate and 5 mA reserved for the other 5 V loads, the matrix budgets are 372, 445 and 506 mA at 3.1, 3.7 and 4.2 V **at TP2 under load**. Cell, connector, trace and eFuse drops reduce TP2. All 25 frames fit on average even at the 5.165 V output corner, where the lowest budget falls to 360 mA.
- **Short pulses.** With the 2 kHz pulses aligned, page15 briefly reaches 391 mA. At TP2 = 3.1 V, the 5 V model shows a 0.903 µC deficit, requiring about 4.51 µF effective for 0.20 V droop. The corresponding estimate at 5.165 V is 7.35 µF. Keep C2 and C3 fitted at 22 µF each and check their effective capacitance at bias. These are charge estimates only. They omit control-loop response, ESR, wire impedance, shutdown and input storage. The calculated divider alone can miss the 4.75 V target.
- **Plug-in model.** A 4.2 V step into the passive input network gave peak BAT readings of 4.15–4.49 V across 36 assumed combinations of lead resistance (0.05–0.30 ohm), inductance (0.1–1 µH), effective C16 (0.5–1 µF) and C17 (47–100 µF). The highest predicted lead current was 16.50 A transient. R16 peaked at 15.85 A with up to 0.723 mJ in 200 µs. An independent ngspice 44 run at 50 mΩ, 0.1 µH, 1 µF and 100 µF gave 16.50 A in the lead, 15.85 A through R16 and 0.7226 mJ dissipated. These are ideal-source transient estimates. Halving the time step from 10 to 5 ns changed peak results by less than 0.1%. See [AN88](https://www.analog.com/media/en/technical-documentation/application-notes/an88f.pdf) for the lead-inductance effect.
- **R16 prototype option.** [Vishay Dale RCWE0805R220FKEA](https://in.element14.com/vishay/rcwe0805r220fkea/current-sense-res-0r22-1-250-mw/dp/1838638) is 0.22 Ω, 1%, 0805, 0.25 W at 70 °C. Element14 India lists cut tape under 1838638. Recheck the UK dispatch, pack and price. The V4 footprint uses 1.025 × 1.40 mm pads and a 0.80 mm gap. [Vishay page 2](https://www.vishay.com/docs/20019/rcwe.pdf#page=2) suggests 0.80 × 1.40 mm with a 1.00 mm gap. Check solder wetting and alignment on a sample.
- **Pulse comparison.** The [equal-peak, equal-energy method](https://www.vishay.com/docs/20103/geninfo.pdf#page=3) gives 55.3 W for 13.1 µs for the example above. The [0805 single-pulse trace](https://www.vishay.com/docs/20019/rcwe.pdf#page=3) reads about 160 W there. All 324 cases fall below that curve at their respective widths. The 400 µs sweep includes the original 36 cases and adds 25 mΩ leads, 1.1 µF at C16, 120 µF at C17 and ±1% at R16. The largest simulated peak is 69.1 W. The results use log interpolation of approximate chart readings.
- **Supplier datasheet check.** Vishay 20019, 24 Oct 2023, page 3 shows the orange RCWE0805 line in the lower single-pulse graph. The script interpolates its first three points on logarithmic axes and saves the result in `approx_2023_single_W`. All 324 equivalent pulses fall below the line. The smallest curve-to-model ratio is 2.91 in the original set and 2.24 overall (about 155 W versus 69.1 W for 13.83 µs). Only the [16 Dec 2026 revision](https://www.vishay.com/docs/20019/rcwe.pdf#page=4) of the two sheets contains the repeated-pulse curves used here.
- **Voltage check pending.** A different case gives the highest voltage, 3.91 V across R16 at an equivalent width of 13.92 µs. Page 3 gives `Upeak = Umax × (1 + 2.5 / (1 + 100t))` with t in seconds. Solving for the minimum Umax gives 1.1182 V across the sweep (`required_Umax_V` in the CSV). This is a calculated requirement. The sheet gives no separate numeric limiting element voltage for this exact part. Including the drift cases below raises the largest required Umax to 1.128 V. Ask Vishay which Umax applies and whether RCWE0805R220FKEA permits a 3.95 V, 14.1 µs square pulse, rounded up from the simulation. Actual pulses and repetitions also need checking. The 0.235 V continuous value from √(0.25 W × 0.22 Ω) and the insulation test voltage do not establish pulse capability.
- **Repeated connection.** The [repetitive curves](https://www.vishay.com/docs/20019/rcwe.pdf#page=4) use fixed duty ratios. At 1 in 100 the example draws 0.55 W on average and exceeds the 0.25 W continuous rating. At that duty ratio only 135 of 324 cases meet both the pulse-power curve and the 0.25 W average limit. At 1 in 1,000 the estimate is 315 of 324. These ratios illustrate sensitivity to repetition. Actual contact bounce can produce a different train of pulses. Measure the actual waveform across R16, check pulse spacing, confirm the applicable peak voltage limit with Vishay, apply thermal derating and check resistance drift. Neither the curve comparison nor the connector rating qualifies repeated hot plugging.
- **Limits of the model.** The model omits contact bounce, disconnects, residual charge, the XIAO, battery protection and the active converter. BAT is upstream of U5. The eFuse does not limit the initial R16/C17 pulse. The calculated [U5 rising OV threshold](https://www.ti.com/lit/ds/symlink/tps2595.pdf#page=8) is 4.69–5.29 V including divider tolerance and excluding pin leakage. Check the measured R16 waveform against the applicable limits and confirm capacitor bias curves before relying on the design. These calculations cannot establish hot-plug safety.

KiCad 9.0.4 [ERC](exports/ERC.txt) and [DRC](exports/DRC.txt) passed, including schematic parity, with zero unconnected pads. The XIAO firmware compiled. The [host simulation](../../test_code/v4_host/main.cpp) passed at brightness 255 and exercised fresh and stale samples, pulse timing, short transfers, overflow, timeout, recovery and all frame indices.

The [compact STEP](exports/v4.step) has a 37.85 x 33.00 mm PCB profile. The XIAO overhangs the trimmed USB edge. The earlier case check covered the wider board. Verify module support, the USB opening, cable routing, rear probe access and the right screw boss on the compact revision. The narrowest nominal material between the right mounting hole and outer edge is 0.836 mm. Validate the case fit and mechanical strength before ordering a batch. KiCad reported one unresolved source reference each while loading the U6 and U2 STEP models. The exported assembly contains all 51 reference designators and no dangling STEP entity IDs. FreeCAD reopened it and found 336 valid solids, including both device bodies. The PCB body spans X = 84.45–122.30 mm and Y = −72 to −39 mm. Enclosure fit was excluded.

### R16 resistance change

The [pulse test](https://www.vishay.com/docs/20019/rcwe.pdf#page=3) rejects visible damage or a change above 1% plus 0.5 mΩ. The [performance table](https://www.vishay.com/docs/20019/rcwe.pdf#page=6) is on page 4 of the supplied 24 Oct 2023 revision. For an initial value of 220.0 mΩ, the separate change limits are 1.6 mΩ for the 0.50 W, 1 s overload test, 2.7 mΩ for the pulse or solder heat tests and 4.9 mΩ for the 1,000 h operating life test. They describe different stresses. Do not add these limits together or interpret them as drift per plug-in.

The [drift sensitivity results](exports/v4-r16-drift.csv) use seven resistance endpoints with 108 lead and capacitor combinations each. With the 1% initial tolerance and the operating life limits, the endpoints span 212.944 to 227.144 mΩ. A separate example uses +100 ppm/°C over a 100 °C rise. The 756 cases gave a minimum ratio of 2.24 against the published single-pulse plot, up to 69.53 W and a separate worst voltage of 3.9424 V at 14.03 µs equivalent. The model varies resistance only. It does not predict aging, temperature rise or the device's power limit when hot. Derate continuous power above 70 °C.

With all supplies disconnected, discharge the board and confirm zero voltage. Take a [four-wire reading](https://www.keysight.com/us/en/use-cases/measure-resistance-using-four-wire-measurement.html) at the resistor terminals before and after controlled testing at the same temperature. Record instrument uncertainty and inspect the joints. During the powered test use a differential probe across R16. Neither terminal is ground. Capture peak, pulse spacing and duration on the actual harness. If the measured change plus uncertainty approaches the test limit, investigate before further cycling.

### Check the external matrix before assembly

The V4 daughterboard and the external 56-pixel matrix are separate designs. Keep V4 R1 at 732 kΩ and R17 at 100 Ω. Confirm the fitted matrix before energising J1.

| Matrix PCB under KiCAD | Series R1 on matrix | Nominal matrix capacitors | Action |
| --- | --- | --- | --- |
| `new_ledMatrix/new_ledMatrix.kicad_pcb` | 470 Ω | 56 × 100 nF | The tested matrix worked with 470 Ω at R1. The PCB and schematic now match. |
| `ledMatrix/new_ledMatrix.kicad_pcb` | 420 Ω | 1000 µF | Check start-up and loop stability with the actual capacitance. |
| `new_ledMatrix/new_ledMatrix.kicad_pcb(2).kicad_pcb` | 420 Ω | 1000 µF plus 12 × 100 nF | Same bulk-capacitor check. |

The ngspice input test drives 300 ns and 900 ns high pulses through V4 R17 and the matrix resistor into 15 pF. With the tested 470 Ω matrix resistor and 100 Ω at R17, both simulated pulses reach 5 V. The first 3.5 V crossing occurs 10.3 ns after the source midpoint. The alternate 420 Ω versions reach 5 V with a 9.4 ns delay. This ideal source omits wiring and buffer impedance. Check the waveform at the first pixel. The [TPS61023 recommended effective output capacitance](../../Datasheets/tps61023.pdf#page=4) extends to 1000 µF. A 1000 µF matrix plus the daughterboard exceeds that figure by nominal sum. Check actual effective values, startup and [feedback compensation](../../Datasheets/tps61023.pdf#page=15) before relying on that combination. The 220 pF prototype choice assumes the main 56-pixel matrix. Revalidate with any alternate display.

## Bench tests still required

A V3 short from BAT to GND with no matrix attached implicates the daughterboard. The inductor makes a failed SW-to-GND switch look like an input short. Other candidates include C1, the XIAO battery circuit and solder bridges. With all power removed and the rails discharged, isolate the inductor and compare resistance on each side to ground. Check again after isolating U1 if needed. Do not reconnect the LiPo to a shorted board. A resistance reading cannot identify the transient that caused a failure.

1. Inspect the unpowered V4 assembly and measure BAT, VIN and V5 resistance to ground after capacitor settling. Check J3 polarity and the XIAO slot. Start with R14 and R15 open, no USB and no battery. Use a current-limited bench supply, first at 3.7 V with a low current limit. Stop on a persistent current limit or heating. Verify TP2, TP3 and TP4 before connecting loads. At a steady 5 V on TP4, allow 560 ms for D1. It should work even with R14 and R15 open.
2. Capture both plug and unplug events using a battery simulator, the actual lead and a short ground spring at U1. Measure VIN, EN, VOUT and SW at the device, including rapid reconnects with residual output charge. Check 3.1, 3.7 and 4.2 V. Target 4.75–5.25 V in regulation. Keep VIN and VOUT inside their operating ranges and check measured peaks and durations against [TI section 6.1](https://www.ti.com/lit/ds/symlink/tps61023.pdf). Do not use absolute maximum ratings as design targets.
3. With power off between changes, fit R14 and then R15. Test the XIAO and sensors first, then the intended matrix. Run all 25 orientations at 255/255, holding frames 6 and 15 and checking transitions. Record total J3 current, loaded TP2 voltage and temperature at U1, U5, L1, J3 and the VIN necks. Stop if the harness or pack rating is exceeded, U5 cycles or a part overheats. With the compass needle running, measure TP4, TP7 and the matrix input relative to their local grounds at 3.1, 3.7 and 4.2 V input. Check for 4.75 to 5.25 V during steady operation and record the lowest voltage during frame changes. Check 20 controlled reconnects at each input voltage with and without the matrix. Record overshoot, startup current, voltage droop, thermal rise, eFuse cycling and any unexpected resets. A bench supply can mask battery transients. Repeat with the verified protected pack only once the bench tests pass.
4. Verify charging with the correct pack and no bench supply attached. Check USB insertion and removal, charge termination, and operation near low battery. Use test firmware to suppress one sensor read at a time. Only its activity light should stop. Check D1 independently of the firmware. Confirm D1, indicator visibility and heading stability with the matrix off and running. Record results before releasing a production batch.

References: [TPS61023 layout guide](https://www.ti.com/lit/an/slvaes4/slvaes4.pdf), [TPS259573 eFuse](https://www.ti.com/lit/ds/symlink/tps2595.pdf), [hot-plug transients](https://www.analog.com/media/en/technical-documentation/application-notes/an88f.pdf), [XIAO battery charging](https://wiki.seeedstudio.com/XIAO_ESP32C3_Getting_Started/).
