# DHSD v3 USB MCU board (schematics only)

KiCad 10 hierarchical schematic project for the USB flash drive version of the Dual-Host SD v3 MCU board. No PCB layout is included in this revision.

The board runs on SELV power from the 120 V AC board through the same polarized right-angle Molex Micro-Fit BMI header (`44428-1005`) and 10-pin pinout as the SD MCU board. Line, neutral, protective earth, and mains-referenced logic remain on the AC board.

## Architecture

Instead of muxing a microSD card through a GL823K reader and 8-pin FPC, this variant shares a **real USB flash drive** plugged into a right-angle USB Type-A female receptacle (`J4`, XUNPU `USB-231-ARY`, LCSC `C720525`) between:

1. **The 3D printer's USB host port** (`J9`, SHOU HAN 16-pin USB Type-C UFP receptacle, LCSC `C2765186`, with 5.1 kΩ `Rd` pull-downs on `CC1`/`CC2` so a standard USB-A-to-C or C-to-C cable connects cleanly to the printer).
2. **The MCU acting as a USB 2.0 High-Speed (480 Mbps) host** on the ESP32-P4's dedicated integrated UTMI High-Speed OTG PHY (`USBD_N` pin 35, `USBD_P` pin 36).

### MCU choice and justification

Kept the **Waveshare ESP32-P4-Core** (`U1`, 24 × 20 mm 76-pin stamp, 16 MB flash, 32 MB PSRAM):

- **Native USB 2.0 High-Speed OTG Host (480 Mbps):** Pins 35 (`USBD_N`) and 36 (`USBD_P`) bring out the ESP32-P4's integrated UTMI High-Speed PHY directly at adjacent castellated pads. The MCU mounts the shared USB flash drive natively as a Mass Storage Class host at 480 Mbps without any external bridge IC (the GL823K from the SD board is removed).
- **Platform commonality:** Retains the exact RMII Ethernet PHY (`IP101GRI` + `HR911105A`), 15-pin Raspberry Pi MIPI-CSI camera interface, 8 GB 3.3 V onboard eMMC cache (`THGBMJG6C1LBAIL`), 12 V blower driver, servo/aux/UART0 headers, buttons, 5 V WS2812B-2020 chain, and AC-board interconnect of the SD MCU board. Firmware keeps the same peripheral drivers and pin map for every shared function.
- **Sourcing flag:** Not stocked on LCSC; sourced direct from Waveshare (same open 100-piece quote status as the SD board).

### USB 2.0 High-Speed data path

- **Mux:** TI `TS3USB221DRCR` (`U4`, VSON-10 3 × 3 mm, LCSC `C324071`), 900 MHz typical bandwidth, ~6 Ω `RON`, 5.5 V tolerant I/O, `IOFF` power-off isolation.
  - Common (`D+`/`D-`, pins 8/7) → Flash drive `J4`.
  - Port 1 (`1D+`/`1D-`, pins 1/2) → 3D printer `J9` (selected when `USB_MUX_SEL` = LOW).
  - Port 2 (`2D+`/`2D-`, pins 3/4) → ESP32-P4 `USBD_P`/`USBD_N` (selected when `USB_MUX_SEL` = HIGH).
  - `S` (`USB_MUX_SEL`, GPIO6) has a 100 kΩ pull-down to GND (pre-selects Printer Port 1).
  - `OE#` (`USB_MUX_OE_N`, GPIO27) has a 100 kΩ pull-up to `+3V3` (Hi-Z disconnect at reset so no unpowered-drive glitch hits the printer host).
- **Series damping:** Per Espressif's ESP32-P4 USB 2.0 High-Speed OTG hardware checklist, 22 Ω series resistors are omitted on `USBD_P`/`USBD_N` (the integrated HS PHY is internally matched to 90 Ω differential, and `TS3USB221` adds ~6 Ω in series).
- **ESD protection:** TI `TPD2EUSB30DRTR` (`D2`, `D3`, LCSC `C97502`, 0.4 pF typical rail-less 2-channel TVS) on both `J4` and `J9` data pairs—meets Espressif's ≤ 1 pF High-Speed capacitance limit and avoids steering-diode VBUS back-feeding when a port is powered off. `SMF5.0A` (`D4`, `D5`, LCSC `C364279`) protects `VBUS_DRIVE` and `VBUS_PRINTER`.

### VBUS power switching and clean disconnect/reconnect

Two independent power rails can feed `VBUS_DRIVE` (J4 pin 1), never simultaneously:

1. **MCU host rail (`+5V` → `VBUS_MCU_LIM` → `VBUS_DRIVE`):**
   - `U12` (`SY6280AAC`, LCSC `C55136`) runs always-enabled (`EN = +5V`) as a **0.68 A current-limited eFuse** (`R46 = 10 kΩ`, `ILIM = 6800 / 10000 = 0.68 A`), fed by a local `100 µF` 1206 ceramic reservoir (`C33`, LCSC `C883598`). A shorted flash drive cannot brown out the MCU or trip the AC board's 1.45 A switched `+5V` rail.
   - `U9` (`TPS22917DBVR`, LCSC `C2681320`, `QOD` left open) switches `VBUS_MCU_LIM` onto `VBUS_DRIVE` under `EN_VBUS_MCU` (GPIO7, 100 kΩ pull-down). `SY6280AAC` is intentionally kept upstream rather than tied directly to `VBUS_DRIVE` because its shutdown auto-discharge would fight `U10` when the printer owns the drive.
2. **Printer host rail (`VBUS_PRINTER` → `VBUS_DRIVE`):**
   - `U10` (`TPS22917DBVR`, LCSC `C2681320`, `QOD` left open) switches `VBUS_PRINTER` onto `VBUS_DRIVE` under `EN_VBUS_PR` (GPIO8, 100 kΩ pull-down). Both `U9` and `U10` provide true reverse-current blocking (`≤ 1 µA`) in both directions even when either host is unpowered (`0 V`).
   - `C41` on `VBUS_PRINTER` is `10 µF` (within the USB 2.0 upstream device capacitance limit).
   - Both `U9` and `U10` use `1 nF` soft-start timing capacitors (`C39`, `C40`, LCSC `C1523`) on `CT` (~2.3 mV/µs slew rate, ~4 ms turn-on, ~50.6 mA inrush into the `22 µF` `VBUS_DRIVE` cap `C36`).
3. **Active discharge and VBUS sense:**
   - `Q2` (`AO3400A`, LCSC `C20917`) with `R49 = 220 Ω` 0805 1/8 W (`C17557`, continuous fault-safe at `5² / 220 = 113.6 mW < 125 mW`) actively discharges `VBUS_DRIVE` under `VBUS_DISCH` (GPIO26, 100 kΩ pull-down). Time constant `τ = 220 Ω × 22 µF = 4.84 ms` (< 50 mV in 25 ms), ensuring a clean flash-drive power-on reset on every handover. `R52 = 10 kΩ` provides passive bleed.
   - `R53`/`R54` (`10 kΩ`/`10 kΩ`) + `C44` (`100 nF`) divide `VBUS_PRINTER` (5.0 V → 2.50 V nominal, 2.75 V max at 5.5 V) into `PR_VBUS_DET` (GPIO24) so firmware detects whether the printer is powered on.

### Required handover sequence

1. **Detach:** Set `USB_MUX_OE_N = HIGH` (immediate Hi-Z detach on `D+`/`D-`) → set `EN_VBUS_PR = LOW` and `EN_VBUS_MCU = LOW` → pulse `VBUS_DISCH = HIGH` for ≥ 50 ms → set `VBUS_DISCH = LOW`.
2. **Switch:** Set `USB_MUX_SEL` (`LOW` = Printer Port 1, `HIGH` = MCU Port 2).
3. **Attach:** Enable **only** the selected VBUS switch (`EN_VBUS_PR = HIGH` or `EN_VBUS_MCU = HIGH`, never both) → wait ≥ 10 ms for soft-start VBUS settle → set `USB_MUX_OE_N = LOW`.

## Pin map changes vs. SD MCU board

All shared peripherals (buttons, status LEDs, WS2812B, fan, servo, aux, AC-board link, Ethernet RMII group 2, eMMC, camera CSI, UART0) remain on the exact same GPIOs as `hardware/v3/mcu-board/`. Changes for the USB path:

| Function | SD MCU GPIO (Pin) | USB MCU GPIO (Pin) | Notes |
|---|---|---|---|
| Shared USB data | GPIO26/27 (56/39) to GL823K | `USBD_N`/`USBD_P` (35/36) | Native 480 Mbps USB 2.0 HS OTG Host to `TS3USB221` Port 2 |
| Mux select (`S`) | GPIO6 (8) | GPIO6 (8) | 100 kΩ PD; LOW = Printer, HIGH = MCU |
| MCU VBUS enable | GPIO7 (9) `EN_READER` | GPIO7 (9) `EN_VBUS_MCU` | 100 kΩ PD; HIGH = `U9` ON |
| Printer VBUS enable | GPIO8 (10) `EN_PRINTER` | GPIO8 (10) `EN_VBUS_PR` | 100 kΩ PD; HIGH = `U10` ON |
| Mux output enable (`OE#`) | — | GPIO27 (39) `USB_MUX_OE_N` | 100 kΩ PU; HIGH = Hi-Z disconnect |
| VBUS active discharge | — | GPIO26 (56) `VBUS_DISCH` | 100 kΩ PD; HIGH = `Q2` bleed through 220 Ω |
| Printer VBUS sense | — | GPIO24 (37) `PR_VBUS_DET` | 10 kΩ / 10 kΩ divider + 100 nF filter |

## Schematic sheets

1. `mcu-usb.kicad_sch` — Top hierarchy and system notes
2. `power_link.kicad_sch` — Molex `44428-1005` AC interconnect (`J1`) and `TLV62569DBVR` 3.3 V buck (`U2`)
3. `usb_share.kicad_sch` — Dual-host USB 2.0 HS flash drive mux, VBUS switches, discharge, ESD, and `J4`/`J9`
4. `mcu_io.kicad_sch` — Waveshare `ESP32-P4-Core` (`U1`), camera CSI (`J3`), buttons, LEDs, WS2812B, fan, servo, aux, UART0
5. `eth_emmc.kicad_sch` — `IP101GRI` Ethernet PHY + `HR911105A` RJ45 and Kioxia 8 GB eMMC cache (`U6`)

See [RESULT.md](RESULT.md) for ERC verification, BOM summary, non-LCSC flags, open risks, and render file paths, and [bom.csv](bom.csv) for the full part list.
