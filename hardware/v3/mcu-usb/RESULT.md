# v3 USB MCU board — schematics result

## What changed

Created a standalone KiCad 10 hierarchical schematic project (schematics only, no PCB layout) in `hardware/v3/mcu-usb/` for the USB flash drive version of the Dual-Host SD v3 MCU board:

- **Schematic project (5 A3 sheets):**
  - `hardware/v3/mcu-usb/mcu-usb.kicad_pro`
  - `hardware/v3/mcu-usb/mcu-usb.kicad_sch` (Sheet 1: top hierarchy and architecture summary)
  - `hardware/v3/mcu-usb/power_link.kicad_sch` (Sheet 2: Molex `44428-1005` 10-pin AC interconnect and `TLV62569DBVR` 3.3 V buck)
  - `hardware/v3/mcu-usb/usb_share.kicad_sch` (Sheet 3: dual-host USB 2.0 High-Speed flash drive sharing, VBUS switching, active discharge, VBUS sense, ESD, and USB connectors)
  - `hardware/v3/mcu-usb/mcu_io.kicad_sch` (Sheet 4: Waveshare `ESP32-P4-Core`, 15-pin MIPI-CSI camera, buttons, status LEDs, 5 V WS2812B-2020 chain, 12 V blower, servo, aux, UART0)
  - `hardware/v3/mcu-usb/eth_emmc.kicad_sch` (Sheet 5: `IP101GRI` 10/100 RMII Ethernet PHY + `HR911105A` RJ45 and Kioxia `THGBMJG6C1LBAIL` 8 GB eMMC cache)
- **Libraries, generator, and BOM:**
  - `hardware/v3/mcu-usb/symbols/dhsd_usb.kicad_sym`
  - `hardware/v3/mcu-usb/sym-lib-table` and `hardware/v3/mcu-usb/fp-lib-table`
  - `hardware/v3/mcu-usb/gen_schematic.py`
  - `hardware/v3/mcu-usb/bom.csv`
  - `hardware/v3/mcu-usb/README.md`

### Key design decisions

- **MCU kept (`Waveshare ESP32-P4-Core`):** The ESP32-P4 natively supports USB 2.0 High-Speed (480 Mbps) OTG Host on dedicated pins 35 (`USBD_N`) and 36 (`USBD_P`) via its integrated UTMI PHY, removing the GL823K card reader entirely while preserving full hardware and firmware compatibility with the SD MCU board (RMII Ethernet, 15-pin CSI camera, 8 GB eMMC cache, 12 V blower, servo, aux, buttons, WS2812B, UART0, and AC-board link).
- **USB 2.0 HS mux (`TS3USB221DRCR`, LCSC `C324071`):** 900 MHz 2:1 switch routing the shared USB-A flash drive (`J4`, `USB-231-ARY`, LCSC `C720525`) between the 3D printer USB-C UFP port (`J9`, `TYPE-C 16PIN 2MD(073)`, LCSC `C2765186` with 5.1 kΩ `Rd` pull-downs) on Port 1 (`S = LOW`) and the ESP32-P4 HS OTG Host on Port 2 (`S = HIGH`), with `OE#` pulled high (100 kΩ) for a clean Hi-Z detach at reset and handover.
- **VBUS power switching & clean disconnect/reconnect:**
  - `U12` (`SY6280AAC`, LCSC `C55136`) always-on 0.68 A current-limiting eFuse (`R46 = 10 kΩ`) on `+5V` (with `100 µF` 1206 input reservoir `C33`, LCSC `C883598`) feeds `U9` (`TPS22917DBVR`, LCSC `C2681320`).
  - `U10` (`TPS22917DBVR`, LCSC `C2681320`) switches `VBUS_PRINTER` onto `VBUS_DRIVE`. Both `U9` and `U10` leave `QOD` unconnected so an off switch never fights the on switch, provide true reverse-current blocking (`≤ 1 µA`) in both directions, and use `1 nF` `CT` capacitors (`C39`/`C40`, LCSC `C1523`) for 2.3 mV/µs soft-start (~50.6 mA peak inrush into `22 µF`).
  - `Q2` (`AO3400A`, LCSC `C20917`) + `R49` (`220 Ω` 0805 1/8 W, LCSC `C17557`) actively discharges `VBUS_DRIVE` (`τ = 4.84 ms`, < 50 mV in 25 ms, continuous fault-safe at 113.6 mW < 125 mW) for reliable flash-drive POR on every handover.
  - `R53`/`R54` (`10 kΩ`/`10 kΩ`) + `C44` (`100 nF`) sense `VBUS_PRINTER` (2.50 V nominal at 5.0 V, 2.75 V max at 5.5 V) on `GPIO24` (`PR_VBUS_DET`).
- **AC-board interconnect:** Identical `J1` Molex `44428-1005` 10-pin right-angle header and SELV pinout as `hardware/v3/mcu-board/` and `hardware/v3/INTERCONNECT.md`. All 120 V mains circuitry stays on the AC board.

### Non-LCSC parts flagged

Out of 139 component instances (82 BOM lines), **137 instances (80 BOM lines) carry verified LCSC C-numbers**. Two project-mandated components are **not on LCSC** and are flagged in the schematic `Sourcing_Flag` property and `bom.csv`:

| Ref | Part | Reason | Sourcing |
|---|---|---|---|
| `U1` | Waveshare ESP32-P4-Core | Same MCU module as v3 SD MCU board | Direct from Waveshare (100-pc quote open) |
| `J1` | Molex `44428-1005` | Locked mating header for AC board `J3` (`44764-1003`) | DigiKey / Mouser / TTI |

## Checks with numbers

| Check | Tool / Method | Result |
|---|---|---:|
| Schematic ERC (`--severity-all --exit-code-violations`, including `single_global_label: error` and footprint-link checks) | KiCad 10.0.4 (`kicad-cli sch erc`) | **0 errors, 0 warnings, 0 exclusions** (exit code 0 across all 5 sheets) |
| Component instances | `gen_schematic.py` & KiCad netlist export | **139** components |
| Unique BOM lines | `bom.csv` | **82** lines (**80** LCSC, **2** flagged non-LCSC) |
| Schematic nets (signal + power) | `gen_schematic.py` connectivity check | **112** named nets (**0** single-ended, **0** duplicate refs) |
| Exported KiCad netlist nets | `kicad-cli sch export netlist` | **143** netlist entries (112 connected + 31 explicit NC pads) |
| 3.3 V buck output voltage | `0.6 V × (1 + (330 kΩ + 120 kΩ) / 100 kΩ)` | **3.30 V** nominal |
| MCU USB host current limit (`U12`) | `6800 / 10,000 Ω` (`R46`) | **0.68 A** nominal (supports 500 mA USB 2.0 load within 1.45 A AC-board `+5V` budget) |
| VBUS soft-start inrush (`U9`, `U10`) | `CT = 1 nF` (2.3 mV/µs) into `22 µF` (`C36`) | **50.6 mA** peak inrush (~4 ms turn-on) |
| VBUS active discharge (`Q2`, `R49`) | `220 Ω × 22 µF` | **τ = 4.84 ms** (< 50 mV in 25 ms; 113.6 mW max < 125 mW 0805 rating) |
| Printer VBUS sense divider (`R53`/`R54`) | `VBUS_PRINTER × 10 kΩ / 20 kΩ` | **2.50 V** at 5.0 V (**2.75 V** at 5.5 V, safe for 3.3 V GPIO24) |
| USB HS ESD capacitance (`D2`, `D3`) | TI `TPD2EUSB30DRTR` (`C97502`) | **0.4 pF** typical, **0.6 pF** max (meets Espressif ≤ 1 pF HS guideline) |
| Printer upstream VBUS cap (`C41`) | `10 µF` 0603 | **10 µF** (meets USB 2.0 ≤ 10 µF upstream port limit) |
| Visual PDF inspection | Rendered 5-page A3 PDF inspected page by page | **5/5 pages** verified clean (no clipped title blocks, no colliding labels or power symbols) |

## Open risks

1. **USB 2.0 High-Speed signal integrity awaits PCB layout and eye-diagram testing:** The `TS3USB221DRCR` (`~6 Ω`, `6 pF` on-capacitance) plus two connectors (`J4`, `J9`) and two `TPD2EUSB30DRTR` devices (`0.4 pF`) are well within USB 2.0 HS loss budgets on paper, but 480 Mbps compliance depends on strict 90 Ω (±10%) differential routing, minimal stub lengths at `D2`/`D3`, and solid reference-plane continuity when the PCB is laid out.
2. **USB host downstream VBUS bulk capacitance trade-off:** USB 2.0 §7.2.4.1 recommends `≥ 120 µF` on a host downstream port, whereas a printer-facing port must limit inrush (`≤ 10 µF` on `VBUS_PRINTER`). Placing `100 µF` (`C33`) upstream of `U12`/`U9` and `22 µF` (`C36`) on `VBUS_DRIVE` keeps printer handover inrush gentle (~50.6 mA) and discharge fast (25 ms), but hot-plugging a very high-inrush flash drive while the MCU is host should be bench-verified for `+5V` droop.
3. **MCU reset during active printer print:** Because ESP32-P4 GPIOs are strictly 3.3 V (not 5 V tolerant) and `EN_VBUS_PR` / `USB_MUX_OE_N` default to safe-detached at reset, an unexpected MCU reset while the printer is actively reading from the flash drive will momentarily disconnect the drive. If mid-print MCU reset ride-through is required in a future rev, add a latched or default-printer-on hardware state machine with level-shifted `VBUS_PRINTER` gating.
4. **`GPIO24` (`PR_VBUS_DET`) shares ESP32-P4 USB-Serial-JTAG D-:** Firmware must configure `GPIO24` as a standard digital input (programming uses the `J8` UART0 header, not USB-Serial-JTAG). `GPIO24` is D- (no internal 1.5 kΩ pull-up) and the 10 kΩ divider is passive and boot-safe.
5. **Non-LCSC lead times and pricing:** `U1` (Waveshare ESP32-P4-Core, 100-piece quote open) and `J1` (Molex `44428-1005`) require separate distributor procurement; `U7` (`IP101GRI`, LCSC `C910373`) had low stock (257 pcs) in the Dec 2026 v3 BOM snapshot and should be re-checked before ordering.
6. **Mechanical footprint verification before PCB layout:** `J4` (`USB-231-ARY`, LCSC `C720525`) uses KiCad's standard `USB_A_Wuerth_614004134726_Horizontal` placeholder footprint for schematic ERC; confirm exact shield-stake drill coordinates against the XUNPU `USB-231-ARY` mechanical drawing before starting PCB layout.

## Render file paths

- `hardware/v3/mcu-usb/renders/mcu-usb-schematic.pdf` (5-page A3 combined schematic)
- `hardware/v3/mcu-usb/renders/mcu-usb.svg` (Page 1: Top hierarchy)
- `hardware/v3/mcu-usb/renders/mcu-usb-Power & AC Interconnect.svg` (Page 2: Power & AC interconnect)
- `hardware/v3/mcu-usb/renders/mcu-usb-Dual-Host USB 2.0 HS Flash Drive Sharing.svg` (Page 3: Dual-host USB 2.0 HS flash drive sharing)
- `hardware/v3/mcu-usb/renders/mcu-usb-MCU, Camera CSI & Peripherals.svg` (Page 4: ESP32-P4-Core, camera CSI & peripherals)
- `hardware/v3/mcu-usb/renders/mcu-usb-Ethernet PHY & 8 GB eMMC Cache.svg` (Page 5: Ethernet PHY & 8 GB eMMC cache)
