# Dual-Host SD v3 USB mux placement

This handoff records the earlier USB mux placement. [Current AC placement and direct-mate pinout](docs/AC_NO_MCU.md).

The MCU board starts at `f8314e8`. J10 shares one USB flash drive between the ESP32-P4 and the printer. J11 is the only printer interface. The printer owns the drive at reset and can use it with the MCU unpowered. This revision is placement only.

## Storage and placement changes

At the USB mux baseline U6 was a soldered 8 GB Kioxia THGBMJG6C1LBAIL eMMC, LCSC C524518. It uses 3.3 V VCC and VCCQ and four-bit SDMMC on GPIO49–54, module pads 67–72. U6, C28–C32, R37–R42 and their nets carry over. The MCU boots from its module flash. [ESP32-P4 schematic guide](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32p4/schematic-checklist-esp32p4.html)

| Removed refs | Function |
|---|---|
| U3 | Push-push microSD socket |
| J4 | Eight-pin printer flex |
| U4, R14, C35 | SD signal mux, select pull-down and bypass |
| U5, C33, C34 | GL823K reader and bypass |
| U11, R45, R46 | Reader-side USB ESD array and 22 Ω series resistors |
| U9, U10, C36 | Two SD power switches and card bypass |

The 14 refs and their BOM rows are gone. The card, reader and printer SD nets are gone. The baseline had zero SD test points and zero dedicated reader crystals. Y1 is the Ethernet PHY’s 25 MHz crystal. GPIO26 and GPIO27 are open.

There are 38 added footprints and 158 total. **Moved footprints: 0.** The 120 surviving footprints retain their X/Y, rotation and board side, including J1, J9, J10, U6, U14 and U15. SD-specific footprint and model files were removed from the active MCU library.

The MCU outline is 70.00 × 88.00 mm. The mated reference is the 133.00 × 88.00 mm AC PCB from the R3b handoff archive. The AC and MCU board edges meet at X = 133.00 mm. J3 and J1 pin 1 are at Y = 72.00 mm in their respective frames. The connector centerlines and 88 mm edges have 0.00 mm nominal offset. The mated PCB rectangle is 203.00 × 88.00 mm. The AC PCB checked into the baseline repository is a separate 145.00 × 90.00 mm layout. The mated exports use the R3b archive to match the documented Micro-Fit geometry. The PNG uses a 0.035 mm seam for the renderer. The STEP uses the 133.00 mm datum. [Interconnect](hardware/v3/INTERCONNECT.md) · [R3b handoff](RESULT_R3B.md)

## Sourcing

LCSC stock and USD unit prices were checked on December 11, 2026. Prices are for the listed small-order tiers. JLCPCB links identify assembly catalog entries.

| USB 2.0 HS mux | LCSC stock | Unit price | Typical −3 dB bandwidth | Sources |
|---|---:|---:|---:|---|
| 1. TI TS3USB221RSER | 3,165 | $0.3251 at 5+ | 1.00 GHz | [C130085](https://www.lcsc.com/product-detail/C130085.html) · [TI Rev. M](https://www.ti.com/lit/ds/symlink/ts3usb221.pdf) · [JLCPCB](https://jlcpcb.com/partdetail/TS3USB221RSER/C130085) |
| 2. TI TS3USB221ERSER | 5,601 | $0.4630 at 1+ | 1.00 GHz | [C129313](https://www.lcsc.com/product-detail/C129313.html) · [TI](https://www.ti.com/lit/ds/symlink/ts3usb221e.pdf) · [JLCPCB](https://jlcpcb.com/partdetail/TS3USB221ERSER/C129313) |
| 3. Diodes PI3USB221EQ1ZUAEX | 20 | $1.1306 at 1+ | 1.10 GHz in the overview, 1.60 GHz in the 50 Ω table | [C5157833](https://www.lcsc.com/product-detail/C5157833.html) · [Diodes](https://www.diodes.com/datasheet/download/PI3USB221EQ.pdf) · [JLCPCB](https://jlcpcb.com/partdetail/PI3USB221EQ1ZUAEX/C5157833) |

U16 uses TS3USB221RSER. TI lists 3 Ω typical on-resistance and 5 pF typical on-capacitance. Rev. M lists 6 Ω and 6 pF maximum and updates the older 1.10 GHz bandwidth to 1.00 GHz typical. The 1.50 × 2.00 mm TI RSE0010A land pattern fits beside J10. The data switch has active-low OE and both hosts have dedicated switch paths. [TI product data](https://www.ti.com/product/TS3USB221) · [TI Rev. M](https://www.ti.com/lit/ds/symlink/ts3usb221.pdf)

| Right-angle USB-A male plug | LCSC stock | Unit price | Shell retention and location features | Sources |
|---|---:|---:|---|---|
| 1. SHOU HAN AM90 | 66,690 | $0.0713 at 10+ | Two 0.86 × 2.20 mm plated slots on 11.70 mm centers. Two Ø1.00 mm locating holes. | [C404965](https://www.lcsc.com/product-detail/C404965.html) · [Drawing A/0](https://www.lcsc.com/datasheet/C404965.pdf) · [JLCPCB](https://jlcpcb.com/partdetail/AM90/C404965) |
| 2. SHOU HAN AM 90 CB | 3,540 | $0.0636 at 10+ | Two 1.00 × 2.50 mm plated slots on 11.40 mm centers. Two Ø1.10 mm locating holes. | [C6386906](https://www.lcsc.com/product-detail/C6386906.html) · [Drawing](https://www.lcsc.com/datasheet/C6386906.pdf) · [JLCPCB](https://jlcpcb.com/partdetail/AM90CB/C6386906) |
| 3. Jing 917-181A102ED60200 | 4,720 | $0.0923 at 5+ | Two stake openings about 1.10 × 2.25 mm on 11.70 mm centers. Two Ø1.20 mm locating holes. | [C9739](https://www.lcsc.com/product-detail/C9739.html) · [Drawing](https://www.lcsc.com/datasheet/C9739.pdf) · [JLCPCB](https://jlcpcb.com/partdetail/917-181A102ED60200/C9739) |

J11 uses AM90 for its deep LCSC stock, slotted shell stakes and board locating pegs. Its four contact holes are Ø1.00 mm. The outer contacts span 7.00 mm and the inner contacts span 2.00 mm. JLCPCB lists standard wave solder with a fixture for AM90. The board land pattern follows drawing A/0. The render model follows its nominal envelope. [Drawing](https://www.lcsc.com/datasheet/C404965.pdf) · [JLCPCB](https://jlcpcb.com/partdetail/AM90/C404965)

## USB path and power

J11 sits at (30.45, 82.90) mm, 0°, and faces +Y. Its rear 4.00 mm rests over the PCB. The 14.75 mm mating section projects beyond Y = 88.00 mm. J10 exits +X. The two plugs face perpendicular edges. Use a USB-A female-to-male extension to the printer host. J11 takes VBUS in. Its two shell stakes and pin 4 go to PCB GND, as on J10. J11 has four signal contacts and zero CC components.

U16 sits at (49.55, 16.75) mm, 0°. The port 1 pair goes to J11, the port 2 pair goes to U1 pads 35/36, and the common pair goes to J10. U14 remains at J10. U17 sits at (30.45, 80.75) mm, 180°, on the bottom. The corresponding J10-to-U14 pad centers are 4.82 mm apart. J11-to-U17 pad centers are 1.84 mm apart on both lines. Each ESD array is 0.7 pF typical per line. Route through the ESD lands as part of the pair. Leave zero branched data stubs. [TI ESD datasheet](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf)

| Planned 90 Ω differential segment | Straight pad-center D+ / D− | Planned length per line |
|---|---:|---:|
| J10 to U16 through U14 | 10.01 / 10.58 mm through the ESD lands | ≈12 mm |
| U16 to MCU HS PHY | 9.33 / 9.95 mm | ≈12 mm |
| U16 to J11 through U17 | 69.66 / 68.65 mm directly | ≈77 mm |

The target is 90 Ω ±10% with ≤0.50 mm intra-pair mismatch. The length targets include breakout and bend allowance. Board thickness, stackup and actual route lengths remain to be set during routing review. Use continuous ground reference and matched layer transitions with adjacent return vias where needed. [Espressif layout guide](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32p4/pcb-layout-design-esp32p4.html#usb)

U15 limits AC-derived VBUS. U18 limits printer VBUS. They each use 46.4 kΩ and target a 500 mA stick load. The TPS2553 nominal threshold is about 564 mA. The conservative range from TI’s curves and a 1% programming resistor is 506–629 mA. U19 selects the matching limited input in manual mode and blocks reverse current across the two source inputs. D2 diode-ORs the system 5 V and printer VBUS only for U21’s control rail. U21 keeps U16 and the control logic powered from the printer when the system is off. [TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) · [TPS2116](https://www.ti.com/lit/ds/symlink/tps2116.pdf) · [BAV70](https://assets.nexperia.com/documents/data-sheet/BAV70_SER.pdf)

U20 switches the selected supply to J10. Its 4.7 nF CT gives a typical 12.05 ms 10–90% rise at 5 V. Charging the 150 µF C43 takes about 50 mA during that ramp. C45 puts 1 µF directly on printer VBUS. On detach Q2 discharges C43 through R65, 220 Ω and 0.25 W. The nominal time constant is 33 ms. At 5.5 V, +20% C43 and +5% R65, C43 alone falls below 0.5 V in about 100 ms. The 350 ms firmware disconnect budget leaves about 250 ms below 0.5 V in that calculation. Actual USB device capacitance, VBUS timing, enumeration and HS eye quality require routed hardware measurements. [TPS22918](https://www.ti.com/lit/ds/symlink/tps22918.pdf)

## Firmware handoff

### AC board UART and outlet control

On the AC-no-MCU revision, cable AC J3 pins 1–9 to the same pin numbers on MCU J1. The connectors use different housings.

| Link pin | Signal at the MCU | ESP32-P4 GPIO / module pad | U7 pins | Direction |
| --- | --- | --- | --- | --- |
| 4 | `AC_UART_RX` | 10 / 12 | 3 → 14 | BL0942 TX to MCU RX |
| 5 | `AC_UART_TX` | 11 / 13 | 12 → 5 | MCU TX to BL0942 RX |
| 6 | `OUTLET_REQ` | 9 / 11 | 11 → 6 | Active-high outlet enable |
| 7 | `AC_CF1` | 23 / 19 | 4 → 13 | BL0942 CF1 to MCU |

Use 4800 baud, 8N1 and the native BL0942 protocol. Program 60 Hz mode and select voltage zero-cross on CF1 with `OT_FUNX[1:0] = 0b10` after meter power-up. CF1 starts in energy-pulse mode. Hold GPIO9 low through initialization. A fresh low-to-high edge enables the outlet or re-arms it after a hardware trip. Keep the request low after a suspected trip until the host explicitly requests a restart. The trip latch has no dedicated status output. AC J5 SWD and the STM32 firmware dependency are removed. [AC hardware and firmware details](docs/AC_NO_MCU.md)

| GPIO | Module pin | Net | Reset and active states |
|---:|---:|---|---|
| 6 | 8 | `USB_OWNER_CMD` | 10 kΩ pull-down. Low selects printer. High selects MCU. |
| 7 | 9 | `USB_CUT_CMD` | 10 kΩ pull-down. High requests both data and VBUS off. |
| 8 | 10 | `USB_PRINTER_PRESENT` | Input. High means printer VBUS is present. |

R62/R63 divide printer VBUS by 0.60. The sense node is 3.00 V at 5.00 V and 3.30 V at 5.50 V. C53 and the divider give a 0.60 ms nominal filter. U22 buffers the divider and supports power-off isolation. Debounce the GPIO8 reading for at least 10 ms.

1. Finish all file I/O. Flush and unmount the MCU filesystem before giving up MCU ownership. Require the printer job to finish or the drive to be ejected before taking ownership from the printer. VBUS presence alone gives no printer busy indication.
2. Drive GPIO7 high. U16 opens both data paths, U20 cuts VBUS and Q2 discharges J10. Wait 5 ms before changing GPIO6.
3. Drive GPIO6 to the next owner. Keep GPIO7 high until at least 350 ms have elapsed since step 2. Use the MCU owner only with the AC 5 V supply present. Use the printer owner when GPIO8 confirms printer VBUS.
4. Drive GPIO7 low. U20 soft-starts J10 and U16 reconnects data once the holdoff releases. Wait for fresh enumeration. GPIO6 falling can extend the printer reconnect through U23.

If the MCU resets while it owns the drive, the falling GPIO6 command triggers U23 before U25 propagates the owner change. R67/C57 give a 0.10 ms nominal filter from a driven output and about 1.10 ms with the GPIO high-impedance. The 180 kΩ / 4.7 µF timer sets an approximately 0.85 s nominal holdoff. Startup and reset timing over component tolerances still require bench validation. An abrupt reset during a write can still invalidate that write. [TI one-shot datasheet](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf)

## Pin-level net table

Numbers after a dot are symbol pins. Ground and existing rails list only the USB mux connections and their relevant source. The J9 programming nets remain in the board schematic.

| Net | Connected pins |
|---|---|
| `USB_STICK_DP` | J10.3, U14.1, U16.8 |
| `USB_STICK_DM` | J10.2, U14.2, U16.7 |
| `USB_HOST_DP` | U1.36, U16.3 |
| `USB_HOST_DM` | U1.35, U16.4 |
| `USB_PRINTER_DP` | J11.3, U16.1, U17.2 |
| `USB_PRINTER_DM` | J11.2, U16.2, U17.1 |
| `USB_PRINTER_VBUS` | J11.1, C45.1, D2.1, R62.1, U18.1, U18.3 |
| `AC_5V_IN` | J1.3, C42.1, U15.1, U15.3 and existing AC input circuit |
| `USB_AC_5V_LIMITED` | U15.6, C46.1, U19.3 |
| `USB_PRINTER_5V_LIMITED` | U18.6, C47.1, U19.6 |
| `Net-(U15-ILIM)` | U15.5, R58.1 |
| `USB_PRINTER_ILIM` | U18.5, R59.1 |
| `USB_VBUS_SELECTED` | U19.2, U19.7, C48.1, R64.1, U20.1 |
| `USB_HOST_VBUS` | U20.6, J10.1, C43.1, R65.1 |
| `USB_VBUS_SLEW` | U20.4, C49.1 |
| `USB_DISCHARGE_DRAIN` | Q2.3, R65.2 |
| `+5V` | U13.1, U13.8, D2.2 and existing loads |
| `USB_AUX_IN` | D2.3, C50.1, U21.1, U21.3 |
| `USB_AUX_3V3` | U21.5, U16.10, U19.5, U23.2/.3/.8, U24.8, U25.5, C44.1, C51.1, C54.1, C56.1, C58.1, R66.1 |
| `+3V3` | U22.5, C52.1 and existing 3.3 V circuit |
| `USB_OWNER_CMD` | U1.8, R60.1, R67.1, U23.1 |
| `USB_OWNER_RC` | R67.2, C57.1, U25.2 |
| `USB_OWNER` | U25.4, U16.9, U19.4 |
| `USB_CUT_CMD` | U1.9, R61.1, U24.1 |
| `USB_RESET_RC` | R66.2, C55.1, U23.7 |
| `USB_RESET_CEXT` | C55.2, U23.6 |
| `USB_RESET_BLANK` | U23.5, U24.2 |
| `USB_MUX_DISABLE` | U24.3, U16.6, Q2.1 |
| `USB_VBUS_ENABLE` | U24.5/.6/.7, U20.3, R68.1 |
| `USB_PRINTER_SENSE` | R62.2, R63.1, C53.1, U22.2 |
| `USB_PRINTER_PRESENT` | U22.4, U1.10 |
| `GND` | J10.4/SH, J11.4/SH, U14.3, U15.2, U16.5, U17.3, U18.2, U19.1, U20.2, U21.2, U22.3, U23.4, U24.4, U25.3, Q2.2, C42–C54.2, C56–C58.2, R58–R61.2, R63.2, R64.2, R68.2 |
| Open | U15.4, U18.4, U19.8, U20.5, U21.4, U22.1, U25.1 |

## Passives and checks

Distances are from pad center to the named pin in mm.

| Passive and pin served | mm | Passive and pin served | mm |
|---|---:|---|---:|
| C42.1 → U15.1 | 1.56 | R58.1 → U15.5 | 1.37 |
| C43.1 → J10.1 | 2.75 | R59.1 → U18.5 | 1.79 |
| C44.1 → U16.10 | 1.42 | R60.1 → R67.1 | 1.65 |
| C45.1 → U18.1 | 1.80 | R61.1 → U24.1 | 2.27 |
| C46.1 → U19.3 | 2.01 | R62.1 → J11.1 | 3.86 |
| C47.1 → U19.6 | 1.99 | R62.2 → R63.1 | 2.52 |
| C48.1 → U20.1 | 1.84 | R63.1 → U22.2 | 2.23 |
| C49.1 → U20.4 | 2.64 | R64.1 → U19.7 | 2.67 |
| C50.1 → U21.1 | 1.92 | R65.2 → Q2.3 | 3.11 |
| C51.1 → U21.5 | 2.15 | R65.1 → C43.1 | 4.98 |
| C52.1 → U22.5 | 1.18 | R66.2 → U23.7 | 4.76 |
| C53.1 → U22.2 | 1.49 | R67.2 → U25.2 | 1.73 |
| C54.1 → U23.8 | 1.76 | R68.1 → U20.3 | 1.87 |
| C55.1/.2 → U23.7/.6 | 2.12 / 2.22 | C56.1 → U24.8 | 1.63 |
| C57.1 → U25.2 | 1.80 | C58.1 → U25.5 | 1.44 |

| KiCad 10.0.4 check | Result |
|---|---:|
| Schematic / placement / BOM refs | 158 / 158 / 158 |
| New refs with LCSC codes | 38 / 38 |
| ERC errors / warnings | 0 / 0 |
| PCB-to-schematic parity issues | 0 |
| Other DRC errors | 0 |
| Courtyard and silkscreen violations | 0 |
| Footprint library comparison warnings | 149 |
| Expected unrouted connections | 427, up 35 from 392 |
| MCU tracks / routing vias / zones | 0 / 0 / 0 |

The library comparisons reflect local graphics and model changes, including the removal of body silkscreen. Routing awaits layout approval.

## Exports

The files are in `C:\Users\Krish\botxfer\dhsd-v3-usbmux`. Each PNG is one 1920 × 1080 render.

| File | View |
|---|---|
| `usbmux-top.png` | MCU top |
| `usbmux-bottom.png` | MCU bottom |
| `usbmux-iso.png` | MCU isometric |
| `usbmux-usb-close.png` | J10, U16 and power switching area |
| `usbmux-printer-close.png` | J11 and neighboring edges |
| `usbmux-mated.png` | Mated MCU and R3b AC PCBs |
| `usbmux-mcu.step` | MCU assembly |
| `usbmux-mated.step` | Nominal mated assembly |

AM90 and RSE0010A use simplified mechanical models. Their manufacturer drawings govern final fit.
