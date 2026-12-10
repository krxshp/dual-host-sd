# v3 AC-to-MCU interconnect

Use one direct, polarized, coplanar Molex Micro-Fit BMI connection per board. The AC board uses the right-angle female receptacle **44764-1003** at J3. The MCU board uses the right-angle male header **44428-1005**. Both are 10-position, dual-row, 3.00 mm pitch through-hole parts with gold mating surfaces. Mate pin numbers directly, with both boards component-side up and the AC right edge facing the MCU left edge. Support both PCBs independently in the enclosure and mate with power off.

Use the manufacturer’s **component-side** PCB drawings when assigning pad numbers. Use physical contact numbers, even where the footprints are mirrored between the two boards. [AC receptacle](https://www.molex.com/en-us/products/part-detail/0447641003) · [MCU header](https://www.molex.com/en-us/products/part-detail/444281005) · [Molex product specification, including mated drawings](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/443/44300/PS-44300-001-001.pdf)

| Contact | Function | Direction | Notes |
|---:|---|---|---|
| 1 | SELV ground | Common | Ground return |
| 2 | Fused +12 V | AC to MCU | 0.75 A nominal PTC hold current |
| 3 | Switched +5 V | AC to MCU | Approximately 1.45 A nominal current limit |
| 4 | UART_AC_TX | AC to MCU | MCU UART RX, 3.3 V logic |
| 5 | UART_AC_RX | MCU to AC | MCU UART TX, 3.3 V logic |
| 6 | OUTLET_REQ | MCU to AC | Active high, AC-side SELV pull-down, 3.3 V logic |
| 7 | FAULT_N | AC to MCU | Active low, 3.3 V logic |
| 8 | PGOOD | AC to MCU | Reserved for SELV power-good. AC leaves open, MCU has a local pull-up to 3.3 V. |
| 9 | SELV ground | Common | Second ground return |
| 10 | Reserved | — | Leave open on both boards |

The interface carries SELV power, returns and four isolated logic signals. Line, neutral, protective earth and mains-referenced logic stay on the 120 V AC board. Budget up to 2.20 A combined nominal return current at the two rail limits. Molex rates the receptacle at up to 8.0 A per contact and gives board-to-board derating curves in the product specification. The rail limits are lower than the 12-circuit reference of 3.7 A per contact through about 74 °C. Both rail loads share the AC board supply budget.
