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
| 7 | FAULT_N | AC to MCU | Isolated, fault, active low |
| 8 | AUX | spare | Spare isolated GPIO |
| 9 | GND | power | Second SELV ground |

Signals 4-8 use the four isolator channels (AUX is spare only if a channel remains; if not, leave pin 8 unconnected or tie it as a detect pin and drop AUX). Prefer TX, RX, OUTLET_REQ, and FAULT_N if only four channels are available, and keep pin 8 as a no-connect or a power-good sense on the SELV side without a fifth isolator channel.
