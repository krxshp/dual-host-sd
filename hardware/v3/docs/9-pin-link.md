# 9-pin AC-to-MCU link (B9B-XH-A, 2.5 mm)

Starting assignment for schematic work. Not a locked Krish sign-off; keep this table updated if the pins move.

The CA-IS3742CLW (4 channels, 2 each way) sits on the AC board and is the safety barrier between the mains-side supervisor and this connector. Pins below are on the SELV / MCU side of that isolator. Power on this connector comes from the IRM-20-12 reinforced-isolated 12 V brick and the 5 V buck, not from the mains-referenced HLK-2M05 rail.

| Pin | Name | Direction | Notes |
|---:|---|---|---|
| 1 | GND | power | SELV ground, MCU board |
| 2 | +12V | AC to MCU | Fused 12 V for the MCU board and blower |
| 3 | +5V | AC to MCU | Switched 5 V (SY6280 host power-cycle) |
| 4 | UART_AC_TX | AC to MCU | Isolated UART, MCU RX |
| 5 | UART_AC_RX | MCU to AC | Isolated UART, MCU TX |
| 6 | OUTLET_REQ | MCU to AC | Isolated, request outlet on, active high |
| 7 | FAULT_N | AC to MCU | Isolated, fault, active low (CA-IS3742CLW default low = fail-safe fault on mains loss) |
| 8 | PGOOD | AC to MCU | SELV sense into MCU GPIO11, 10 kΩ pull-up. Not an isolator channel. The AC board leaves the pin open for now. |
| 9 | GND | power | Second SELV ground |

All four CA-IS3742CLW channels (2 each way) are pins 4-7: `UART_AC_TX` and `FAULT_N` (AC to MCU), `UART_AC_RX` and `OUTLET_REQ` (MCU to AC). Pin 8 is not a fifth isolator channel. The MCU board has a SELV power-good input there (GPIO11, 10 kΩ pull-up). The AC board schematic does not drive it yet.
