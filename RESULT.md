# Dual-Host SD v3 R3 MCU placement

This handoff records the original compact placement. [Current AC placement and direct-mate pinout](docs/AC_NO_MCU.md).

The MCU PCB is **70.00 × 88.00 mm** with four layers. Its 88.00 mm left edge mates flush with the AC board at **0.00 mm nominal offset**. The assembled outline is **203.00 × 88.00 mm**. [Interconnect and mating dimensions](hardware/v3/INTERCONNECT.md)

## MCU changes

- Added right-edge **J9**, a HRO TYPE-C-31-M-12 USB-C receptacle. The mouth faces right and projects **0.65 mm** past the PCB edge. USB D− and D+ go to ESP32-P4-Core module pads **37 and 38** (GPIO24 and GPIO25), the default full-speed USB Serial/JTAG port for programming, debug and serial data. The internal GL823K SD-reader bus stays on GPIO26 and GPIO27. [Waveshare module pinout](https://docs.waveshare.com/ESP32-P4-Core) · [Espressif USB guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32p4/schematic-checklist-esp32p4.html#usb)
- Added the ST USBLC6-2SC6 at the connector, separate 5.1 kΩ CC pull-downs and 22 Ω data series resistors on the back directly beneath U1 pads 37 and 38. Pad-center distance is **2.29–2.35 mm** from CC contacts to pull-downs, **2.86–2.96 mm** from USB contacts to the ESD inputs, and **0.11–0.41 mm** in X/Y from U1 lands to the data resistors across the PCB.
- Added a TPS2121 power mux with AC 5 V priority, reverse-current blocking, overvoltage cutoff, current limiting and soft start. Local input, output and soft-start passives are **1.30–2.10 mm** from the mux pads they serve. USB-C is a 5 V sink. USB-only power covers the 5 V and downstream 3.3 V rails with a source sized for the load. The AC connector remains the source of 12 V for the blower. USB-only load, startup draw and switchover remain to be measured on hardware. [TI TPS2121 datasheet](https://www.ti.com/lit/ds/symlink/tps2121.pdf)
- Removed seven resistors for the obsolete AC UART, fault and power-good circuits. The separate UART0 programming header remains in service. GPIO9 still drives OUTLET_REQ through R6.

## LCSC

All 19 new placements carry codes in the [MCU BOM](hardware/v3/mcu-board/BOM.csv). The primary parts are J9 **C165948**, U12 **C7519**, and U13 **C485916**. The retained **Molex 44428-1005** at J1 and exact **Waveshare ESP32-P4-Core** at U1 have unconfirmed LCSC codes. The Kioxia eMMC U6 **C524518** is cataloged with fluctuating availability. [USB-C](https://www.lcsc.com/product-detail/C165948.html) · [ESD](https://www.lcsc.com/product-detail/C7519.html) · [Power mux](https://www.lcsc.com/product-detail/C485916.html)

## Verification

| KiCad 10.0.4 check | AC | MCU |
|---|---:|---:|
| Schematic references / placed footprints | 33 / 33 | 128 / 128 |
| Missing or extra placements | 0 | 0 |
| ERC errors / warnings | 0 / 0 | 0 / 0 |
| DRC errors / warnings, excluding unrouted items | 0 / 0 | 0 / 0 |
| Schematic-to-PCB parity issues | 0 | 0 |
| Unrouted items | 60 | 388 |
| Tracks / routing vias / copper zones | 0 / 0 / 0 | 0 / 0 / 0 |

The unrouted items are expected. Routing starts after placement approval.

## Placement renders

The five verified 1920 × 1080 files are in `C:\Users\Krish\botxfer\dhsd-v3-r3`.

| View | File |
|---|---|
| AC top | ac-top.png |
| AC bottom | ac-bottom.png |
| MCU top | mcu-top.png |
| MCU bottom | mcu-bottom.png |
| Mated pair | mated-pair.png |

The pair render draws a visual seam at the shared X = 133.00 mm datum. The mating dimensions are measured from the source PCBs. Some components use simplified 3D housings.
