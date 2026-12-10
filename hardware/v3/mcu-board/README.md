# DHSD v3 USB MCU board

KiCad 10 project for the Dual-Host SD v3 MCU board. The board runs from the AC board’s SELV 5 V rail or USB-C VBUS. The schematic, footprints, placement-only PCB and [component BOM](BOM.csv) are in this folder.

Use the checked-in KiCad files for placement review. `gen_board.py` and `route_board.py` describe an earlier revision and are useful in scratch copies. The 8-pin flex connector, push-push microSD, and WS2812B-2020 lands come from `v2.1/easyeda-json/`. The 110 mm printer flex still mates.

## Board

The four-layer PCB has a 70.00 × 88.00 mm rectangular outline. Components occupy both sides. The servo, GPIO, fan and UART headers stand vertically along the top edge. The upright USB-A host, microSD socket and USB-C programming receptacle face right. The RJ45, camera and printer flex face outward along the bottom edge. [USB variant placement and sourcing](../../../RESULT_USB.md)

J1 mates off the left edge to J3 on the AC board. The two mating edges are 88.00 mm long. See the [interconnect pinout](../INTERCONNECT.md) and [R3b placement measurements](../../../RESULT_R3B.md). The PCB contains zero traces, routing vias and copper zones. Routing starts after placement approval.

## Power

J1 brings current-limited 5 V and fused 12 V from the AC board. The TPS2121 selects between J1’s 5 V and USB-C VBUS with priority for the AC source. A TLV62569 makes one 3.3 V rail from 5 V (330 kΩ + 120 kΩ over 100 kΩ, so 0.6 V × 5.5 = 3.3 V). The ESP32-P4-Core and its VBAT pin use that rail.

The 12 V blower supply is available with the AC board. J9 exposes native USB Serial/JTAG for programming, debug and serial data. J10 uses the AC board's 5 V rail through a TPS2553DBVR current-limited switch. A 150 µF capacitor buffers VBUS at the host port. The MCU can run and be programmed from USB-C alone. USB-A storage power requires the AC board.

## Parts chosen at schematic time

- Module: Waveshare ESP32-P4-Core, 24 × 20 mm, 1 mm stamp, 16 MB flash, 32 MB PSRAM. A 100-piece quote is still open. The footprint follows the module schematic: pin 1 is ESP_EN at the top of the short side, then counter-clockwise.
- eMMC: Kioxia THGBMJG6C1LBAIL, LCSC C524518, 8 GB, 153-ball, 11.5 × 13 mm. VCC and VCCQ are both 3.3 V. There is no 1.8 V switch. It is a cache, not the boot device. Boot is the module's own SPI flash.
- Camera connector: Amphenol SFW15R-2STE1LF, LCSC C3167933, with side entry and 15 top-side contacts at 1.0 mm pitch. Insert the ribbon with the exposed contacts facing away from the board.

## Pin map

GPIO14 through GPIO19 are not brought out of the P4-Core, so the mux, the two card-power enables, the outlet request, and the aux header moved. Everything else the firmware already uses stays on the same GPIO.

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
| Mux select | 14 | 6 | 8 |
| Reader card power | 15 | 7 | 9 |
| Printer card power | 16 | 8 | 10 |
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

## Farm card

Same path as v2.1. Low on the mux (and the 100 kΩ pull-down) connects the card to the printer. High connects it to the GL823K. The reader switch (GPIO7) takes power from the GL823K PMOS pin. The printer switch (GPIO8) takes power from FPC pin 5. Both switches feed VDD_REAL. Never turn both on. Order: both off, set the mux, then turn one side on. High means on. The quick-discharge pins are open because the two outputs are tied together. A discharge on the off switch would fight the switch that is on.

FPC pinout, unchanged, so the existing 110 mm flex still works:

| Pin | Signal |
|---:|---|
| 1 | DAT1 |
| 2 | DAT0 |
| 3 | GND |
| 4 | CLK |
| 5 | VDD from the printer |
| 6 | CMD |
| 7 | DAT3 |
| 8 | DAT2 |

USB D+ and D− each have 22 Ω in series and share a USBLC6-2SC6.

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
