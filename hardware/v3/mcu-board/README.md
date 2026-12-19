# DHSD v3 USB MCU board

KiCad 10 project for the Dual-Host SD v3 MCU board. The board runs from the AC board’s SELV 5 V rail or USB-C VBUS. The schematic, footprints, PCB and [component BOM](BOM.csv) are in this folder.

Use the checked-in KiCad files for placement review. `gen_board.py` and `route_board.py` describe an earlier revision and are useful in scratch copies. The WS2812B-2020 lands come from `v2.1/easyeda-json/`.

## Board

The four-layer PCB has a 70.00 × 88.00 mm rectangular outline. Components occupy the top side. The servo, GPIO, fan and UART headers stand vertically along the top edge. The upright USB-A storage receptacle and USB-C programming receptacle face right. The RJ45, camera and USB-A male printer plug face outward along the bottom edge. [Placement and sourcing](../../../RESULT_USBMUX.md)

The 133 × 88 mm AC board mates flush to the 70 × 88 mm MCU board along their 88 mm edges. The right-angle 10-pin Molex Micro-Fit BMI 44764-1003 female receptacle at right-edge AC J3 directly mates with the 44428-1005 male header at left-edge MCU J1. Pins 1–9 are active, with SELV returns on 1, 8 and 9, and pin 10 is reserved and open. AC USB-C J4 faces outward along the bottom edge. Both boards have zero bottom-side components. The MCU PCB routes the three isolated AC signals.

The 120 V AC board is at placement review. After approval, route the fuse, relay, triac and outlet load path, including high-current line and neutral, at 5.0 mm on 2 oz copper, 25% wider than 4.0 mm. Retain the ≥6 mm mains-to-SELV isolation barrier and slots.

Source the Qualtek 745W-15/08 C20 inlet, the low-profile TO-220 heatsink for Q1, and both Molex connectors off-LCSC. Source the HCTL DB-F-M NEMA 5-15R outlet separately as hand-wired panel hardware. C2885804 is its LCSC catalog reference. See the AC BOM for the other hand-soldered parts and mounting hardware. [Current interconnect](../INTERCONNECT.md)

## AC board UART and outlet control

Mate AC J3 directly to MCU J1 component-side up and match the numbered contacts.

| Link pin | Signal at the MCU | ESP32-P4 GPIO / module pad | U7 pins | Direction |
| --- | --- | --- | --- | --- |
| 4 | `AC_UART_RX` | 10 / 12 | 3 → 14 | BL0942 TX to MCU RX |
| 5 | `AC_UART_TX` | 11 / 13 | 12 → 5 | MCU TX to BL0942 RX |
| 6 | `OUTLET_REQ` | 9 / 11 | 11 → 6 | Active-high outlet enable |
| 7 | `AC_CF1` | 23 / 19 | 4 → 13 | BL0942 CF1 to MCU |

Use 4800 baud, 8N1 and the native BL0942 protocol. Program 60 Hz mode and select voltage zero-cross on CF1 with `OT_FUNX[1:0] = 0b10` after meter power-up. CF1 starts in energy-pulse mode. Hold GPIO9 low through initialization. A fresh low-to-high edge enables the outlet or re-arms it after a hardware trip. Keep the request low after a suspected trip until the host explicitly requests a restart. The trip latch has no dedicated status output. AC J5 SWD and the STM32 firmware dependency are removed. [AC hardware and firmware details](../../../docs/AC_NO_MCU.md)

## Power

J1 brings current-limited 5 V and fused 12 V from the AC board. The TPS2121 selects between J1’s 5 V and USB-C VBUS with priority for the AC source. A TLV62569 makes one 3.3 V rail from 5 V (330 kΩ + 120 kΩ over 100 kΩ, so 0.6 V × 5.5 = 3.3 V). The ESP32-P4-Core and its VBAT pin use that rail.

The 12 V blower supply is available with the AC board. J9 exposes native USB Serial/JTAG for programming, debug and serial data. J10 uses the AC board's 5 V rail through a TPS2553DBVR current-limited switch. A 150 µF capacitor buffers VBUS at the host port. The MCU can run and be programmed from USB-C alone. USB-A storage power requires the AC board.

## Parts chosen at schematic time

- Module: Waveshare ESP32-P4-Core, 24 × 20 mm, 1 mm stamp, 16 MB flash, 32 MB PSRAM. A 100-piece quote is still open. The footprint follows the module schematic: pin 1 is ESP_EN at the top of the short side, then counter-clockwise.
- eMMC: Samsung KLM8G1GETF-B041, LCSC C499918, 8 GB, 153-ball, 11.5 × 13 mm. VCC and VCCQ are both 3.3 V. There is no 1.8 V switch. It is a cache, not the boot device. Boot is the module's own SPI flash.
- Camera connector: TE Connectivity 1-84953-5, LCSC C5164008, with side entry and 15 top-side contacts at 1.0 mm pitch. Insert the ribbon with the exposed contacts facing away from the board.

## Pin map

GPIO6, GPIO7 and GPIO8 control USB ownership, disconnect and printer VBUS detection. The pin map includes the dedicated USB 2.0 high-speed PHY.

| Function | v2.1 GPIO | v3 GPIO | Module pin |
|---|---:|---:|---:|
| Button 1 | 2 | 2 | 4 |
| Button 2 | 3 | 3 | 5 |
| Button 3 | 32 | 32 | 44 |
| Red LED | 4 | 4 | 6 |
| Green LED | 5 | 5 | 7 |
| WS2812 data | 33 | 33 | 45 |
| Blower PWM | 21 | 21 | 17 |
| Blower tach | 22 | 22 | 18 |
| Servo | 20 | 20 | 16 |
| USB D− to GL823K | 26 | 26 | 56 |
| USB D+ to GL823K | 27 | 27 | 39 |
| USB-C Serial/JTAG D− | — | 24 | 37 |
| USB-C Serial/JTAG D+ | — | 25 | 38 |
| USB-A High-Speed host D− | — | Dedicated DM | 35 |
| USB-A High-Speed host D+ | — | Dedicated DP | 36 |
| USB owner command | ? | 6 | 8 |
| USB disconnect command | ? | 7 | 9 |
| Printer VBUS present | ? | 8 | 10 |
| Outlet request | 17 (relay) | 9 | 11 |
| Aux 1 | 18 | 12 | 14 |
| Aux 2 | 19 | 13 | 15 |
| PHY reset | — | 43 | 61 |
| Camera SDA | — | 29 | 41 |
| Camera SCL | — | 30 | 42 |
| Camera enable | — | 31 | 43 |
| Camera GPIO (connector pin 12) | — | 34 | 46 |
| Ethernet MDC | — | 48 | 66 |
| Ethernet MDIO | — | 39 | 57 |
| eMMC CLK / CMD / D0–D3 | — | 49–54 | 67–72 |
| Download button | — | 35 | 47 |
| UART0 TX / RX (program header) | — | 37 / 38 | 49 / 50 |

GPIO0 and GPIO1 stay open. They are the module's 32.768 kHz crystal. GPIO36 stays open. The module already pulls it up for the boot mode. GPIO34 is a JTAG-source strap and must be high-impedance at reset. The camera pin on it has no pull.

Ethernet is RMII group 2, so the buttons on GPIO32 and the LED on GPIO33 stay put, and the boot straps GPIO35–38 are not used as the MAC. Group 2 is GPIO40 TXEN, GPIO41 TXD0, GPIO42 TXD1, GPIO44 REFCLK, GPIO45 CRS_DV, GPIO46 RXD0, GPIO47 RXD1. The PHY's 25 MHz crystal makes the 50 MHz clock. That clock feeds the PHY's own clock input and, through 33 Ω, the MAC. The eMMC uses SDMMC slot 1 through the GPIO matrix because slot 0 is the same pins as RMII group 2.

## Shared USB storage

J10 takes a normal USB flash drive. Connect J11 to the printer?s USB-A host through a USB-A female-to-male extension. J11 takes VBUS in and switches the drive?s D+/D? pair through U16. The printer is the default owner. See the [firmware timing and pin-level net table](../../../RESULT_USBMUX.md#firmware-handoff).

## Camera connector

Raspberry Pi 15-pin CSI, for an OV5647-class camera. The module already has the CSI reference resistor.

| Pin | Signal |
|---:|---|
| 1 | GND |
| 2 | CSI D0 N |
| 3 | CSI D0 P |
| 4 | GND |
| 5 | CSI D1 N |
| 6 | CSI D1 P |
| 7 | GND |
| 8 | CSI CLK N |
| 9 | CSI CLK P |
| 10 | GND |
| 11 | GPIO31, camera enable |
| 12 | GPIO34 |
| 13 | SCL, GPIO30 |
| 14 | SDA, GPIO29 |
| 15 | 3.3 V |

## Other connectors

Fan, same as v2.1: pin 1 GND, pin 2 12 V, pin 3 tach, pin 4 PWM. PWM is open-drain through the AO3400A, with 10 kΩ to 5 V. Tach has 10 kΩ to 3.3 V. D1 is a PMEG4030ER with its cathode on 12 V and anode on ground.

Servo: pin 1 signal (GPIO20), pin 2 5 V, pin 3 GND.

Aux: pin 1 5 V, pin 2 GND, pin 3 GPIO12, pin 4 GPIO13.

Program header: pin 1 GND, pin 2 GPIO37 TX, pin 3 GPIO38 RX, pin 4 3.3 V, with 1 kΩ in series on TX and RX. Download is the GPIO35 button to ground.

The WS2812B-2020 chain runs from 5 V. GPIO33 goes through a 74AHCT1G125, powered from 5 V, then 100 Ω into the first LED.
