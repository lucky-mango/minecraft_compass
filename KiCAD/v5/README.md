# Compass daughterboard V5

Open [v5.kicad_pro](v5.kicad_pro) in KiCad 9. This is an independent prototype. The [assembly and power guide](exports/V5_Compass_BOM_and_Power_Guide.pdf) has the placement maps, linked shopping list, wake sequence and first-power checks. **Hold production and unrestricted cell testing until the bench checks pass.**

## What changed

- The 37.85 × 33.00 mm outline preserves the V4 holes, slot, XIAO, MPU6050, QMC5883L, J1 and J3. Only 0.850 and 0.836 mm remain beyond the outer holes. Moving either side inward would reduce those margins.
- U1 is the **IP5306-I2C, C488349**. Confirm the exact I²C variant with the seller. The standard device cannot run the V5 control sequence. The old TPS61023 divider, feed-forward capacitor and snubber footprints are gone. The old output voltage sweeps do not apply.
- J3 feeds the XIAO through R14 and the boost branch through R13 and U5. The XIAO is the only intended USB charger. U1 VIN (pin 1) goes only to C26. The net named VIN on this carrier is U5's protected battery output. Keep it separate from USB. R28 feeds U1 BAT sense, while L1 takes switching current directly from the protected rail.
- U1 follows the [I²C application circuit and register supplement, figure 8](https://datasheet.lcsc.com/datasheet/pdf/3c9b0ee5c86c2cb32831b6055fabae83.pdf?productCode=C488349) with changes for the XIAO. Pin 4 IRQ is unused. R4 and R5 pull the shared bus to 3.3 V through 2.2 kΩ each. Verify thresholds and idle leakage during boost sleep and eFuse shutdown. The vendor's battery-referenced example alone does not qualify this combination.
- L1 stays on top. Its 0.80 mm wide switching trace is 2.44 mm long with no vias. The [XEL4030-102MEC](https://www.coilcraft.com/en-us/products/power/high-voltage-inductors/xel/xel4030/xel4030-102/) is a compact 1 µH alternative to the reference inductor, with 9.8 mΩ maximum DCR and 9 A typical saturation at 30% drop. Verify actual startup peaks and heating. The board uses a 2.10 mm square exposed pad and four paste windows. Check the supplied package drawing before stencil ordering.
- The front is the main ground pour. The back has supply zones and local ground returns. Zone connections use thermal relief, including the U1 ground pad. Spoke count varies with geometry and direct routed ground connections. No teardrops were added. The rear logo was reduced to clear U7 and C27. Rear boxes identify front-side parts. All seven test points are on the back.

## U1 in the 3D Viewer

The [local STEP](Compass.3dshapes/IP5306-I2C_ESOP8.step) and [detail preview](exports/v5-U1-preview.png) use the IP5306-I2C package drawing on page 10. The FreeCAD model has a 3.90 × 4.90 mm body, 6.00 mm lead span, 1.27 mm pitch, 2.09 mm square exposed pad and 1.50 mm modeled height. Allow 1.65 mm maximum height. Markings and lead bends are illustrative. Enable SMD models in the 3D Viewer appearance panel if the parts are hidden.

## Battery voltage

The [Injoinic data sheet, pages 4–5](https://datasheet.lcsc.com/datasheet/pdf/3c9b0ee5c86c2cb32831b6055fabae83.pdf?productCode=C488349#page=4) lists two supply paths. The 4.5 V rising threshold and 4.75–5.5 V recommended range apply to the USB charger input on pin 1. Boost mode accepts 3.0–4.4 V on the battery side. V5 uses a protected 3.7 V nominal single cell with a 4.2 V charge ceiling. Measure TP2 under load to check for battery, connector and eFuse voltage drop. The 3.10 V firmware display cutoff senses the cell upstream of U5.

## Firmware

Build [firmware_v5](../../firmware_v5/firmware_v5.ino) with Arduino ESP32 3.3.12 and Adafruit NeoPixel. Upload only to V5. The XIAO and sensors must remain powered while the matrix sleeps.

1. GPIO2 stays high at reset via R27. U7 is a [non-inverting open-drain buffer](https://www.ti.com/lit/ds/symlink/sn74lvc1g07.pdf). The MCU releases its input between clicks. R9 is the 10 kΩ series path to KEY. TP3 to TP5 provides the same request manually.
2. The firmware reads and verifies IP5306 registers at 0x75. It selects double-press shutdown and enables boost and continuous output while disabling charging. If configuration fails, the matrix data pin stays low. A wake attempt uses a 100 ms low pulse, with retries spaced by at least 10 s. An ACK cannot establish the actual output voltage.
3. The 25 compass frames use brightness 255. The display dims below 3.40 V, returns above 3.55 V and blanks below 3.10 V. USB blanks the compass and inhibits idle sleep. While awake, a separate three-peak shake displays the battery gauge for three seconds. The gauge uses the XIAO ADC. It cannot measure charging current.
4. After 60 s stationary on battery the firmware changes MPU INT from sample-ready to latched motion, stops QMC conversion, requests boost standby with a double click when accessible and enters deep sleep. MPU INT drives GPIO4 high to wake the XIAO. Reboot restores sensor settings and requests the rail. Hardware motion detection can respond to a single jolt. Tune the threshold and duration on the assembled compass. A failed MPU arm or already-high INT aborts sleep.
5. If U1 stops answering in standby, the MCU can still use KEY. A persistent failure may also mean a missing supply, bus fault or wrong variant. Check TP2 and the I²C bus. Briefly bridge TP3 to TP5 for 100 ms to test manual recovery. A missing ACK is insufficient evidence of successful standby.

## Outputs

- [Schematic PDF](exports/v5-schematic.pdf), [top](exports/v5-top.png), [bottom](exports/v5-bottom.png), [STEP](exports/v5.step) and [assembly layers](exports/v5-assembly.svg)
- [Prototype Gerbers and drill](exports/v5-Gerbers.zip), [placements](exports/v5-positions.csv), [BOM](exports/v5-BOM.csv) and [supplier links and cable accessories](exports/v5-purchasing.csv)
- [Excel shopping checklist](../../outputs/v5-bom-checklist/V5_BOM_Checklist.xlsx) with empty/checked drop-downs for Found and Purchased. All 60 placements are intended to be fitted. Recheck pricing, availability, wire gauge and mating pin order. Some inherited Indian supplier links lead to categories.
- [Verification results, repeatable checks and limits](verification/README.md)
