# Dual-Host SD v3 · R3b layout review

The AC PCB retains all 122 schematic placements from the restored `23de80d` design, including the switched 5 V USB-C output, the STM32 supervisor, the relay, the triac and HS1. The MCU PCB retains all 128 placements from R3 `dd8e692`. The boards measure 133.00 × 88.00 mm and 70.00 × 88.00 mm. Their Micro-Fit mating datums and 88.00 mm edges align at 0.00 mm nominal offset for a 203.00 × 88.00 mm PCB assembly. The AC board's UART and fault contacts are open at the MCU end. [Interconnect](hardware/v3/INTERCONNECT.md)

## Schematic-to-PCB parity

| KiCad 10.0.4 check | AC | MCU |
|---|---:|---:|
| Schematic refs | 122 | 128 |
| PCB refs | 122 | 128 |
| Matched resistors | 42 | 50 |
| Missing refs | 0 | 0 |
| Orphan or duplicate refs | 0 | 0 |
| Value or footprint assignment mismatches | 0 | 0 |
| Schematic parity violations | 0 | 0 |
| ERC errors / warnings | 0 / 0 | 0 / 0 |
| DRC errors | 0 | 0 |
| DRC silkscreen or courtyard violations | 0 | 0 |
| DRC library comparison warnings | 117 | 123 |
| Unconnected items | 0 | 372 |
| Existing traces / routing vias / zones | 1,240 / 183 / 4 | 0 / 0 / 0 |

The reference audit compares schematic XML netlist values and footprint IDs with the PCB. DRC uses `--schematic-parity --severity-all`. Library comparison warnings are expected from local silkscreen and model changes. The AC traces, vias, fills, board outlines and isolation slots match the restored baseline. The MCU Gerbers and drills reflect the unrouted placement and are for review.

## Placement and silkscreen

- Removed the footprint body outlines from both silkscreen layers. Repositioned horizontal references, redrew pin-1 dots and cathode bars, and retained connector labels and the AC isolation text. AC line, neutral and PE labels are on the underside beside their terminals.
- MCU USB-C J9 stays at **(67.00, 11.40) mm, 90°**, facing outward from the right edge at X = 70.00 mm. Its mouth projects 0.65 mm. U12 is at (59.00, 11.10) mm. The D± pin-center distances to U12 are 2.86–2.96 mm, and the CC contacts are 2.29–2.35 mm from R47 and R48. The ESP32-P4 native USB Serial/JTAG wiring and dual-source power circuit carry over from R3.
- MCU fan, servo, GPIO and UART headers J5–J8 now stand vertically in a row 3.40 mm from the upper edge. J5 retains a keyed fan housing. The existing printer flex J4 is at (31.70, 85.00) mm and exits toward +Y at the same bottom edge as the RJ45. Camera J3 also exits toward +Y at (10.95, 82.35) mm. The restored AC USB-C J4 faces the bottom edge from its routed position (117.00, 84.00) mm, with the mouth 0.35 mm inside the outline.
- AC Q1 remains an ST **BTA16-600BRG** (LCSC **C9100**) with a **2.5 kV RMS insulated tab**. The horizontal tab-down footprint keeps all three routed pad positions. Q1's mounting axis and HS1's blind M3 thread coincide at **(52.54, 8.34) mm**. HS1 uses a 32 × 18 mm envelope on insulated standoffs at its two existing PCB holes. The center saddle and the triac stack vertically. The PCB copper clearances, including the 6 mm mains-to-SELV rule, pass DRC. Hardware fit, exposed-conductor spacing and heatsink thermal performance still require physical qualification. [ST BTA16 datasheet](https://www.st.com/resource/en/datasheet/bta16.pdf)

## Camera J3

Amphenol **SFW15R-2STE1LF**, LCSC **C3167933**, is a 15-position, 1.00 mm-pitch, top-contact, side-entry ZIF connector. Insert a 0.30 mm ribbon with exposed contacts facing away from the MCU PCB and cable pin 1 at the marked end. The two CSI lanes and differential clock use the dedicated ESP32-P4 CSI pads. R44 and R43 pull the camera SCL and SDA lines to 3.3 V. The J3 land pattern follows Amphenol drawing JSA95856. A physical cable fit and camera bring-up are pending. [Raspberry Pi connector specification](https://www.raspberrypi.com/documentation/accessories/camera.html#camera-connector-pinout-15-pin) · [Amphenol connector](https://www.amphenol-cs.com/product/sfw15r2ste1lf.html) · [LCSC C3167933](https://www.lcsc.com/product-detail/C3167933.html) · [Waveshare module pinout](https://docs.waveshare.com/ESP32-P4-Core)

| J3 pin | Raspberry Pi function | Schematic net | ESP32-P4-Core U1 |
|---:|---|---|---|
| 1 | GND | GND | Ground |
| 2 | CAM_D0_N | CSI_D0_N | Pad 28 |
| 3 | CAM_D0_P | CSI_D0_P | Pad 29 |
| 4 | GND | GND | Ground |
| 5 | CAM_D1_N | CSI_D1_N | Pad 32 |
| 6 | CAM_D1_P | CSI_D1_P | Pad 33 |
| 7 | GND | GND | Ground |
| 8 | CAM_CK_N | CSI_CLK_N | Pad 31 |
| 9 | CAM_CK_P | CSI_CLK_P | Pad 30 |
| 10 | GND | GND | Ground |
| 11 | CAM_IO0 | CAM_IO0 | Pad 43, GPIO31 |
| 12 | CAM_IO1 | CAM_IO1 | Pad 46, GPIO34 |
| 13 | CAM_SCL | CAM_SCL | Pad 42, GPIO30 |
| 14 | CAM_SDA | CAM_SDA | Pad 41, GPIO29 |
| 15 | 3V3 | +3V3 | 3.3 V rail |

## Handoff

Exports are in `C:\Users\Krish\botxfer\dhsd-v3-r3b`.

| File | Contents |
|---|---|
| `ac-top.png`, `ac-bottom.png`, `ac-iso.png` | AC PCB at 1920 × 1080 |
| `mcu-top.png`, `mcu-bottom.png`, `mcu-iso.png` | MCU PCB at 1920 × 1080 |
| `ac-board.step`, `mcu-board.step` | Separate modeled PCB assemblies |
| `mated-pair.step` | Two PCB assemblies at the shared mating datum |
| `ac-gerbers-drill.zip`, `mcu-gerbers-drill.zip` | Copper, mask, paste, silkscreen, outline, and Excellon drills |
| `ac-kicad-project.zip`, `mcu-kicad-project.zip` | KiCad 10 sources, BOM, local libraries, STEP models, ERC and DRC reports |

The STEP assemblies include all 117 physical AC models and all 128 MCU models, including the DNP AC header for mechanical review. AC H1–H4 and NT1 are bare PCB features. The P4-Core uses the Waveshare vendor model. Custom connector shells, the heatsink, and several small packages use simplified geometry. Use the supplier drawings for tooling and enclosure design.
