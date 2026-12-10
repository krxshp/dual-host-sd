# v3 MCU compact board

The four-layer MCU PCB went from **80.00 × 65.50 mm** at `3f4952b` to **77.70 × 62.95 mm**. The stepped outline covers **4,713.54 mm²**, down from 5,240.00 mm², a **10.05%** reduction.

J1 is a **Molex 44428-1005** 10-contact, 3.00 mm pitch, polarized right-angle header. It mates directly with the AC board's **44764-1003** receptacle at J3, with both boards component-side up. The MCU left edge is 14.37 mm from the row containing pin 1. The link carries SELV only, with a 0.75 A nominal 12 V PTC hold current and a 1.45 A nominal switched 5 V limit. The 120 V mains circuitry stays on the AC board. [Molex product specification](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/443/44300/PS-44300-001-001.pdf)

## J1 pinout

| Pin | Function | Direction |
|---:|---|---|
| 1 | SELV ground | Common |
| 2 | Fused +12 V | AC to MCU |
| 3 | Switched +5 V | AC to MCU |
| 4 | UART_AC_TX, MCU RX | AC to MCU |
| 5 | UART_AC_RX, MCU TX | MCU to AC |
| 6 | OUTLET_REQ | MCU to AC |
| 7 | FAULT_N | AC to MCU |
| 8 | PGOOD, AC open and MCU pulled up | AC to MCU |
| 9 | SELV ground | Common |
| 10 | Reserved, open | — |

The [shared interconnect](../INTERCONNECT.md) gives the AC mating orientation and rail limits.

L1 is a 4.4 × 4.1 mm TDK SPM4012T-2R2M-LR. Moving it beside U2 shortened the switch-node route from about 49 mm to **2.21 mm**. The input and output capacitors and feedback divider sit beside the buck. The new 5 V and 12 V feeds use 0.85 mm and 0.70 mm traces, respectively. Inner 1 is ground and Inner 2 is 3.3 V. [TDK inductor data](https://product.tdk.com/en/search/inductor/inductor/smd/info?part_no=SPM4012T-2R2M-LR)

D1 is the smaller 40 V PMEG4030ER in SOD123W. The cathode is wired to 12 V and the anode to ground. The Ethernet crystal load capacitors sit beside the crystal circuit. [Nexperia diode data](https://assets.nexperia.com/documents/data-sheet/PMEG4030ER.pdf)

## Verification

| KiCad 10.0.4 check | Errors | Warnings |
|---|---:|---:|
| Schematic ERC | 0 | 0 |
| PCB DRC with zone refill and schematic parity | 0 | 0 |

Unconnected items and schematic parity mismatches are both zero. Verification covers the design files. Physical fit and electrical operation await an assembled board.

The renders use a simplified J1 body. The ESP32 module, RJ45, and several custom packages appear as exposed footprints.

[Top PNG](renders/mcu-board-top.png) · [Bottom PNG](renders/mcu-board-bottom.png)
