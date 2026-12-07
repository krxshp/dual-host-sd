# DHSD v3 SD MCU board

KiCad 9 project for the Dual-Host SD v3 MCU board. No mains on this board. The schematic, the footprints, and the routed board are in this folder.

`gen_board.py` rebuilds the schematic, the project footprints, and the placement. `route_board.py` routes the board on top of that. Footprints that came from the v2.1 board (the 8-pin flex connector, the push-push microSD, and the WS2812B-2020 land) are copied from `v2.1/easyeda-json/` so the 110 mm flex still mates.

## Board

4-layer, 80.0 x 65.5 mm. Parts sit on both sides. The RJ45 opens off the top edge.

The outline is set by three things stacked in Y and three in X. In Y, the RJ45 body is about 22 mm deep with its plug face on the board edge, the module sits under it, and the right-angle headers along the bottom are about 11 mm deep. In X, the 9-pin XH is on the left edge, the module is in the middle, and the microSD socket is on the right. Passives are on the back and do not grow the outline.

Inner 1 is a solid ground plane. Inner 2 is a solid 3.3 V plane. Signals are on the outer layers. Clearance is 0.15 mm so the 0.5 mm-pitch mux can use its normal land pattern. Vias on the 0.5 mm eMMC balls are 0.35 mm with a 0.15 mm drill. Other vias are 0.42 mm with a 0.20 mm drill.

Nothing on the module is cut. USB D− is module pin 56 and USB D+ is pin 39, at opposite corners of the stamp. The controlled pair is the run from the 22 Ω resistors to the GL823K: 0.20 mm traces, 0.15 mm gap, over the ground plane. Full-speed USB does not need the length match of high-speed USB. The eMMC CLK/CMD/DAT runs are 15.6 to 23.0 mm. The ratsnest is closed. Board check: 0 errors, 0 warnings, 0 unconnected. Schematic ERC is 0.

## Power

The 9-pin connector brings switched 5 V and always-on 12 V from the AC board. A TLV62569 on this board makes one 3.3 V rail from that 5 V (330 kΩ + 120 kΩ over 100 kΩ, so 0.6 V × 5.5 = 3.3 V). The ESP32-P4-Core is a 3.3 V module, and its VBAT pin is tied to the same rail. v2.1 kept a separate board 3.3 V and a separate module 3.3 V that shared only ground. v3 does not.

Cycling the switched 5 V resets the MCU. The 12 V blower supply stays up.

## Parts chosen at schematic time

- Module: Waveshare ESP32-P4-Core, 24 × 20 mm, 1 mm stamp, 16 MB flash, 32 MB PSRAM. A 100-piece quote is still open. The footprint follows the module schematic: pin 1 is ESP_EN at the top of the short side, then counter-clockwise.
- eMMC: Kioxia THGBMJG6C1LBAIL, LCSC C524518, 8 GB, 153-ball, 11.5 × 13 mm. VCC and VCCQ are both 3.3 V. There is no 1.8 V switch. It is a cache, not the boot device. Boot is the module's own SPI flash.
- Camera connector: AFA07-S15FCA-00 with the Raspberry Pi 15-pin CSI pinout (below).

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
| Mux select | 14 | 6 | 8 |
| Reader card power | 15 | 7 | 9 |
| Printer card power | 16 | 8 | 10 |
| Outlet request | 17 (relay) | 9 | 11 |
| UART TX to the AC board | 23 (single inverted UART) | 23 | 19 |
| UART RX from the AC board | — | 28 | 40 |
| Fault in | — | 10 | 12 |
| Power-good in (9-pin pin 8) | — | 11 | 13 |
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

Fan, same as v2.1: pin 1 GND, pin 2 12 V, pin 3 tach, pin 4 PWM. PWM is open-drain through the AO3400A, with 10 kΩ to 5 V. Tach has 10 kΩ to 3.3 V. The SS34 sits across 12 V.

Servo: pin 1 signal (GPIO20), pin 2 5 V, pin 3 GND.

Aux: pin 1 5 V, pin 2 GND, pin 3 GPIO12, pin 4 GPIO13.

Program header: pin 1 GND, pin 2 GPIO37 TX, pin 3 GPIO38 RX, pin 4 3.3 V, with 1 kΩ in series on TX and RX. Download is the GPIO35 button to ground.

The WS2812B-2020 chain runs from 5 V. GPIO33 goes through a 74AHCT1G125, powered from 5 V, then 100 Ω into the first LED.
