# Dual-Host SD v3 USB MCU placement review

This handoff records the earlier USB variant. [Current AC placement and direct-mate pinout](docs/AC_NO_MCU.md).

The MCU variant starts from the final R3b board at `7354df3`. It adds an upright USB-A host receptacle at the right edge and retains the microSD socket, its printer/MCU mux, and the right-edge USB-C programming port. The MCU PCB remains 70.00 × 88.00 mm. All 128 R3b footprints retain their positions, rotations and board sides. The AC Micro-Fit mating datum and the two 88.00 mm edges align with 0.00 mm nominal offset, forming the 203.00 × 88.00 mm assembled rectangle. [R3b placement](RESULT_R3B.md) · [Interconnect](hardware/v3/INTERCONNECT.md)

## Upright USB-A sourcing

These are single-port, side-entry USB 2.0 Type-A receptacles with the long axis of the plug opening perpendicular to the PCB. All three are through-hole JLCPCB Extended parts. Stock and USD unit prices are the LCSC snapshot reviewed on December 10, 2026, at the five-piece tier. Height is the manufacturer drawing's nominal vertical shell dimension, excluding solder tails.

| Rank | Manufacturer part | LCSC code | LCSC stock | USD each, 5+ | Height | Sources |
|---:|---|---|---:|---:|---:|---|
| 1 | XUNPU USB-226-BRW | C720524 | 23,910 | $0.1543 | 13.80 mm | [LCSC](https://www.lcsc.com/product-detail/C720524.html) · [JLCPCB](https://jlcpcb.com/partdetail/XUNPU-USB_226BRW/C720524) · [Drawing](https://www.lcsc.com/datasheet/C720524.pdf) |
| 2 | XUNPU USB-226-BRY | C720523 | 17,220 | $0.1555 | 14.40 mm at rolled lip | [LCSC](https://www.lcsc.com/product-detail/C720523.html) · [JLCPCB](https://jlcpcb.com/partdetail/Xunpu-USB_226BRY/C720523) · [Drawing](https://www.lcsc.com/datasheet/C720523.pdf) |
| 3 | XUNPU USB-265-BRW | C720546 | 4,115 | $0.1489 | 13.10 mm | [LCSC](https://www.lcsc.com/product-detail/C720546.html) · [JLCPCB](https://jlcpcb.com/partdetail/XUNPU-USB_265BRW/C720546) · [Drawing](https://www.lcsc.com/datasheet/C720546.pdf) |

J10 uses **USB-226-BRW** for its deeper inventory, four through-hole shield stakes, and fully dimensioned mounting pattern. Its 19.40 mm depth fits between the programming and microSD ports with the shell supported inboard. The checked-in footprint follows XUNPU's Rev A PCB layout, with four Ø0.92 mm contact drills at 2.00 mm pitch and four Ø1.40 mm shield drills on a 5.80 × 7.00 mm rectangle. The BRY and 265 models have different mounting patterns. [XUNPU Rev A drawing](https://www.lcsc.com/datasheet/C720524.pdf)

## USB connections and power

| J10 contact | Signal | Connection |
|---|---|---|
| 1 | VBUS | U15 switched 5 V and C43 150 µF / 10 V bulk |
| 2 | D− | U1 pad 35 (USBD_N) and U14 pin 2 |
| 3 | D+ | U1 pad 36 (USBD_P) and U14 pin 1 |
| 4 and SH | Ground | PCB GND, including four shield stakes |

U1 uses the dedicated ESP32-P4 USB 2.0 High-Speed OTG PHY for J10. U14 is a TPD2EUSB30DRTR with 0.7 pF typical per data line. The internal GL823K microSD reader stays on the separate Full-Speed OTG pair at GPIO26/27. J9 uses native USB Serial/JTAG on GPIO24/25, with the R3b CC termination, ESD and input power mux. [Waveshare module pinout](https://docs.waveshare.com/ESP32-P4-Core) · [Espressif USB hardware guide](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32p4/schematic-checklist-esp32p4.html#usb) · [TI ESD array](https://www.ti.com/product/TPD2EUSB30/part-details/TPD2EUSB30DRTR)

U15 is a TPS2553DBVR. Its input and enable use `AC_5V_IN` so the host load draws from the AC board's 5 V rail. USB-C alone still powers the MCU for programming and debug. R58 is 46.4 kΩ ±1%, giving approximately 564 mA nominal and 506–629 mA using TI's current-limit equations and resistor tolerance. The design target is a 500 mA USB load. C42 bypasses U15's input and C43 sits on the underside next to J10's VBUS pad. The load switch's fault output is open. All six added components have LCSC codes in the [BOM](hardware/v3/mcu-board/BOM.csv). Board-level validation of the combined 5 V load and hot-plug behavior is pending. [TPS2553 datasheet](https://www.ti.com/lit/ds/symlink/tps2553.pdf)

## Placement and checks

- J10 sits at (55.55, 22.75) mm, 90°, with the upright plug opening facing +X and its mouth projecting 0.50 mm past the X = 70.00 mm board edge.
- J9 stays at (67.00, 11.40) mm, 90°, with its mouth projecting 0.65 mm past the same edge. The original microSD slot sits below J10.
- U14's data pads are 4.82 mm from the corresponding J10 pads. C42's supply pad is 1.56 mm from U15 IN, R58 is 1.37 mm from ILIM, and C43's positive pad is 2.75 mm from J10 VBUS. These are pad-center distances.
- The added footprints have reference designators and the C43 polarity mark. Part body outlines are off both silkscreen layers. KiCad reports zero silk and courtyard violations.

| KiCad 10.0.4 check | Result |
|---|---:|
| Schematic / PCB references | 134 / 134 |
| Matched resistors | 51 |
| Missing, extra or duplicate references | 0 |
| Schematic-to-PCB parity violations | 0 |
| ERC errors / warnings | 0 / 0 |
| DRC errors | 0 |
| Footprint-library comparison warnings | 128 |
| Expected unrouted connections | 392 |
| Tracks / routing vias / zones | 0 / 0 / 0 |

The library warnings come from local footprint edits, including the removal of body silkscreen. The netlist comparison confirms that the only net changes on inherited pins are the new connections to U1 pads 35 and 36. USB enumeration and physical plug fit await routed hardware.

## Handoff

The exports are in `C:\Users\Krish\botxfer\dhsd-v3-usb`.

| File | Contents |
|---|---|
| `usb-mcu-top.png` | Top, 1920 × 1080 |
| `usb-mcu-bottom.png` | Bottom, 1920 × 1080 |
| `usb-mcu-iso.png` | Isometric, 1920 × 1080 |
| `usb-mcu.step` | PCB and 134 component models |

The USB-A STEP model represents the manufacturer drawing's envelope, mounting geometry and plug opening. The drawing governs enclosure tooling and fit.
