# v3 AC-to-MCU interconnect

This file records the compact Micro-Fit layout. The AC-no-MCU branch uses the [9-pin harness interface](docs/9-pin-link.md) with the 145 × 90 mm AC PCB.

Use one direct, polarized, coplanar Molex Micro-Fit BMI connection per board. The AC board uses the right-angle female receptacle **44764-1003** at J3. The MCU board uses the right-angle male header **44428-1005**. Both are 10-position, dual-row, 3.00 mm pitch through-hole parts with gold mating surfaces. Mate pin numbers directly, with both boards component-side up and the AC right edge facing the MCU left edge. Support both PCBs independently in the enclosure and mate with power off.

Use the manufacturer’s **component-side** PCB drawings when assigning pad numbers. Use physical contact numbers, even where the footprints are mirrored between the two boards. [AC receptacle](https://www.molex.com/en-us/products/part-detail/0447641003) · [MCU header](https://www.molex.com/en-us/products/part-detail/444281005) · [Molex product specification, including mated drawings](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/443/44300/PS-44300-001-001.pdf)

| Contact | Function | Direction | Notes |
|---:|---|---|---|
| 1 | SELV ground | Common | Ground return |
| 2 | Fused +12 V | AC to MCU | 0.75 A nominal PTC hold current. Available only from the AC board. |
| 3 | Current-limited +5 V | AC to MCU | Approximately 1.45 A nominal current limit. Feeds the priority input of the MCU power mux. |
| 4 | UART_AC_TX | AC to MCU | BL0942 TX through isolator U7. MCU GPIO10 (AC_UART_RX). |
| 5 | UART_AC_RX | MCU to AC | MCU GPIO11 (AC_UART_TX) through U7 to BL0942 RX. |
| 6 | OUTLET_REQ | MCU to AC | Active high, 3.3 V logic, MCU GPIO9. 10 kΩ pull-down on the AC side. Clocks and gates the hardware trip latch; no supervisor MCU. |
| 7 | AC_CF1 | AC to MCU | BL0942 CF1 (energy pulse or zero-cross) through U7. MCU GPIO23. No fault line; the trip latch has no host status pin. |
| 8 | Reserved | — | Open on both boards |
| 9 | SELV ground | Common | Second ground return |
| 10 | Reserved | — | Open on both boards |

Line, neutral and protective earth stay on the 120 V AC board. The relay isolates the outlet contacts from its SELV coil. The two rail loads share the AC power supply budget. The MCU power mux blocks reverse current into the connector when the MCU runs from USB-C.

Both mating edges measure **88.00 mm**. The MCU left edge aligns with the AC right edge at X = **133.00 mm** in the assembly frame. Top and bottom edges and the 66.00 mm connector centerlines agree at **0.00 mm offset**. The assembled PCB outline is **203.00 × 88.00 mm**. The nominal J3/J1 pin 1 setbacks are 5.59 mm and 15.19 mm. The body datums span the Molex 24.40 mm fully mated dimension. [Molex mated drawing, section 8.2](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/443/44300/PS-44300-001-001.pdf#page=22)
