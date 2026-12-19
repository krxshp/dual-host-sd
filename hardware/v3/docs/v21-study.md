# v2.1 architecture study for v3 (7 Dec 2026, America/Toronto)

Planning notes only. No Page edit, no repo edits. Sources: `krxshp/dual-host-sd` v2.1 EasyEDA PCB (`PCB_dualhostsd_v2.1_2026-11-08.json`) and schematic (`SCH_dualhostsd_v2.1_2026-11-07.json`), flex ordering notes, v2 BOM, `/workspace/dualhostsd/PINOUT.md`, firmware `PINOUT-TRUTH.md` (pins confirmed 18 Oct 2026), and project capability notes. Apiary firmware was read only and stays private.

This study records earlier design decisions. [Current AC placement and direct-mate pinout](../../../docs/AC_NO_MCU.md).

## Decisions locked 7 Dec 2026, America/Toronto

Krish approved the backup relay (t4006u, "sure do whats best"). These are the final v3 plan decisions for review. The living Page is the Dual-Host SD v3 plan. 120 V North America only. Apiary firmware stays private. No prints or heating without Krish's OK.

- AC board switches the outlet with a triac, plus a backup relay in series. The relay cuts power if the triac fails stuck on. This is a safety backup, not a thermal bypass around the triac, so the triac carries the load while the outlet is on and needs a real heatsink. Everyday on/off still uses the triac (relay closes first, then the triac fires; on turn-off the triac goes off first, then the relay opens with no current).
- Energy meter is the BL0942. No supervisor MCU on the AC board; a hardware overcurrent trip latch drops the outlet. Isolated UART and enable link to the MCU board. 9-pin connector.
- Outlet is normally open: off at power-up, and only on when the MCU or a host command turns it on. Kit firmware still holds the outlet if the MCU goes silent mid-job (no cancel by cutting power).
- Power in via a C20 20 A inlet (3-prong C19 cord). Power out is a North American 3-prong outlet. Spacing and creepage at 120 V only.
- MCU board keeps the v2.1 architecture with a smarter layout and no module pin cutting.
- Smaller ESP32-P4 module (P4-Core class), with our own Ethernet, camera connector, and SD routing on the MCU board. Waveshare P4-ETH is for prototyping only. No chip-down in v3. No ESP32-C6.
- Printer keeps its muxed SD card (socket + mux + GL823K + 110 mm flex). The MCU's TF cache card is replaced by 8 GB of onboard eMMC.

## What v2.1 actually is

One board, two halves. The left half is wall power (C14 inlet, 10 A-class fuse path, IRM-20-12 12 V brick, HLK-2M05 5 V module just for the meter, AP63205 5 V buck, XL1509 3.3 V buck, SRD-03VDC relay K1, HLW8032 meter, EL817 optos, printer outlet). The right half is the MCU and the card path. They share one PCB today. v3 splits them.

The MCU is a Waveshare ESP32-P4-ETH dev board (U9, 2×20 header, board profile `waveshare_p4_poe_eth`). It is not an RP2040 and not an ESP32-C6. The root README is stale on that point. The module already carries Ethernet (IP101 PHY and RJ45), a MIPI camera connector, a USB-C programming port, and its own TF / microSD slot.

## The two SD cards

There are two cards, but only one of them is on our PCB.

1. Printer-facing "farm" card (U3, JBL push-push microSD socket). A PI3A27518 six-channel mux (U4) switches its data and clock lines between:
   - the printer, through FPC1 (8-pin 1 mm, AFA07-S08FCA-00) and the 110 mm flex that plugs into the A1 Mini slot, and
   - a GL823K USB card-reader chip (U5). The P4 talks to the GL823K as a USB full-speed host on its native USB pins (GPIO26 / GPIO27), not through the P4's own SD controller.
2. MCU storage card. This is the TF slot on the Waveshare module itself, not a second socket on our board. Firmware uses it as a cache (a 64 GB SDXC, FAT32, `/cache` was in use). Jobs can land in memory, on this module card, or on the farm card.

Mux and power rules, confirmed live 18 Oct 2026:

- GPIO14 (MUX): low (and the 100 kΩ pull-down at reset) = card to the printer. High = card to the GL823K.
- GPIO16 enables printer-side card power (U11 TPS22917, VIN from the printer on FPC1 pin 5, `HEADER_VDD`).
- GPIO15 enables reader-side card power (U13 TPS22917, VIN from the GL823K `PMOS` pin).
- Both switches feed `VDD_REAL` on U3 pin 4. Never turn both on. Order: both off, set the mux, then turn on one side. High = on (this replaced the old AO3401 polarity).

Schematic comment on the v2.1 sheet: "MUX setup: Real SD -> SD to USB or SD card flex."

## The pin that gets cut

U9 pin 33 is a GND pin on the Waveshare 2×20 header. On the v2.1 layout the pad is off-grid (it sits between the two header rows, almost in line with USB D− on pin 9). The USB D− / D+ traces from the GL823K need a short, matched run to pins 9 and 7, and that GND pin is in the way. The written fix was F07: snip the module pin, and do not put the hole back on-grid. v3 should keep the module and route around the pin so nothing has to be cut.

## Power, camera, Ethernet

- 12 V from the IRM-20-12 brick feeds the blower header (12 V, not 5 V) and the two bucks.
- Board 5 V (AP63205) feeds the P4-ETH module (header pin 19), the GL823K, the servo, and the aux header.
- Board 3.3 V (XL1509) feeds the mux, the relay coil, the WS2812 chain, and some pull-ups. The module's own 3.3 V pin is not tied to the board 3.3 V. They share ground only.
- The meter has its own 5 V (HLK-2M05), referenced to mains neutral, and talks to the MCU through an opto (inverted UART, GPIO23, 4800 8E1).
- Camera and Ethernet are not routed on our carrier. They live on the P4-ETH module (2-lane MIPI-CSI camera connector, OV5647-class camera in the plan; Ethernet PHY and jack on the module). Production firmware has not shipped a camera client yet; that work was on a separate branch.
- Other MCU-side I/O on our board: three buttons (GPIO2 / 3 / 32), red and green 0603 LEDs (GPIO4 / 5), four WS2812B-2020 (GPIO33), 12 V blower with PWM and tach (GPIO21 / 22), servo header (GPIO20), two spare GPIOs on H2 (GPIO18 / 19), relay drive GPIO17.

## What carries over to the v3 SD MCU board

Keep these as-is in function, and keep the pin map close so firmware barely changes:

- The muxed farm-card path: socket + PI3A27518 + GL823K on the P4's native full-speed USB + 8-pin 1 mm FPC and the 110 mm flex class.
- The two TPS22917 reverse-blocking card-power switches, HIGH = on, never both on, same enable order.
- Mux default pulled low so the card stays with the printer at reset.
- MCU cache is 8 GB of onboard eMMC, not a second SD or TF card. The only removable card is the printer's farm card.
- A smaller P4-only module (P4-Core class), not a C6, and not chip-down. We route Ethernet, the camera connector, and the SD path on our MCU board. The Waveshare P4-ETH is for prototyping only.
- Buttons, status LEDs, WS2812 chain, blower header, servo header, aux header.
- The shared firmware rules: dashboard is the only start / pause / stop authority; no auto-start; hold when offline; no cancel by cutting power; e-stop is local; the busy-race fix (publish done and idle together).

Move off the SD MCU board onto the new AC board:

- Inlet, fuse, brick, meter, relay / solid-state switch, outlet, and the wall-side 12 V / 5 V / 3.3 V supplies.

## v2.1 problems v3 should fix

- Layout that forces a snipped module pin (U9 pin 33 GND vs USB D−). Route so the pin can stay.
- USB D+ / D− have no series resistors and no ESD parts.
- Opening the module USB-C serial port hard-resets the P4. GPIO17 boots low, so a relay that was on can drop and cut the printer. Moving the outlet to the AC board, with a normally-open default and a watchdog that does not auto-start, is the right fix.
- Spacing fails on the wall side (a neutral via about 0.21 mm from an earth track, an earth via about 0.56 mm from a neutral track). Do not put wall power on the MCU board. Start the AC layout with a spacing check. Keep the v2.1 / SRED hold for wall power on the already-ordered boards.
- The relay opto (U14) shares ground with both sides, so it is a driver, not isolation.
- WS2812B parts run from 3.3 V, below the usual supply range.
- Board 3.3 V and module 3.3 V are separate.
- Camera is on the module but not in production firmware yet.
- Root README still describes an RP2040 and two sockets on our PCB.

## C6 vs P4

The ESP32-C6 cannot do this job. It has no camera interface (no MIPI CSI), no Ethernet MAC for a PHY, and no large in-package memory like the P4. Mounting a C6 directly, or swapping the module for a C6, would drop camera and Ethernet. Stay on a P4 module. Krish's "keep the same thing, just don't cut the pin" fits the Waveshare ESP32-P4-ETH (or a pin-compatible P4 module with a smarter header layout).

A smaller P4-only module (P4-Core class) is locked for production. Ethernet, the camera connector, and SD routing go on our MCU board. The TF cache slot is replaced by 8 GB of onboard eMMC. The Waveshare P4-ETH stays a prototyping board only.

## Still open

The relay, module path, eMMC-vs-TF, C20 inlet, North American 3-prong outlet type, normally-open default, meter, hardware trip, isolated UART, and 9-pin connector are locked. Leftovers:

1. Standalone AC board price target. Landed cost is about $22 before a larger heatsink, enclosure, cord, shipping, and certification. A $34.95 idea was floated; Krish has not picked a number.
2. USB MCU board job. The placeholder BOM assumes USB port handoff. This does not block the AC board or the SD MCU board.
3. Exact North American 3-prong outlet part, and whether the standalone board ships in an enclosure with a cord or as a bare board after a certifier has quoted.
4. Exact 8 GB eMMC part, camera connector pinout, and a 100-piece quote for the smaller P4 module. Pick these at schematic time.
5. Heatsink size and the final current rating, set by a thermal test, because the series backup relay means the triac carries the load continuously. The small clip-on sink in the first-pass BOM is only a placeholder.
