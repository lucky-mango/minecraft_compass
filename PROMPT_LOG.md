# Compass project prompt log

Entries summarize requests and results by milestone. The log starts with the V4 redesign.

## 2026-12-17 · V4 daughterboard and firmware

**Request.** Investigate a battery-to-ground short after reconnecting the V3 battery. Design a drop-in, two-layer replacement with automatic startup, a 5 V indicator and separate LEDs for verified MPU6050 and QMC5883L samples. Keep the repinned battery harness.

**Work.** Created the [V4 KiCad project](KiCAD/v4/v4.kicad_pro) and [firmware](firmware_v4/firmware_v4.ino). Added an eFuse on the boost branch, input damping, delayed enable, isolation links, test points and three indicators. Documented [assembly and bench tests](KiCAD/v4/README.md).

**Checks and open issues.** The design record reports a firmware build, simulated sensor checks and a case-fit review. The failed V3 component and failure mechanism remain unconfirmed. V4 still needs bench testing under load and during battery reconnection.

## 2026-12-17 · Converter layout and silkscreen

**Request.** Resume the PCB work, review page 18 of the TPS61023 datasheet, label capacitors and ICs, and avoid right-angle trace bends.

**Work.** Retained the rotated converter arrangement, added VIN and V5 copper pours and two ground vias, and chamfered 13 bends. Added front labels where space allowed and a [rear reference map](KiCAD/v4/exports/v4-bottom.png). Regenerated previews, Gerbers and drills.

**Checks and open issues.** [DRC](KiCAD/v4/exports/DRC.txt) and [ERC](KiCAD/v4/exports/ERC.txt) passed with no unconnected pads or schematic mismatches. No right angles remained at two-segment joins. Outline, mask and paste coordinates were unchanged. The STEP model predates the two extra vias. Check the static rear labels after any placement change.

## 2026-12-17 · Project history

**Request.** Commit and push major iterations across projects and keep a Markdown record of prompts and results.

**Work.** Configured the global Codex instructions, started this log and excluded V4 editor backups, locks and caches from version control.

**Checks.** Confirmed the global instructions were loaded and reviewed the V4 files selected for the initial commit.
