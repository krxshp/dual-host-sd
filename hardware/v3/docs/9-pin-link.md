# AC-to-MCU harness

The AC board uses J3, a 9-position side-entry JST XH header. The MCU board uses J1, a 10-position Molex Micro-Fit BMI header. Use a polarized harness with contacts 1–9 wired one-to-one. Leave MCU J1 pin 10 open.

| AC J3 / MCU J1 | Signal | Direction | Function |
| --- | --- | --- | --- |
| 1 | GND | Common | SELV return |
| 2 | +12 V | AC to MCU | Fused SELV supply |
| 3 | +5 V | AC to MCU | Switched SELV supply |
| 4 | UART_AC_TX / AC_UART_RX | AC to MCU | BL0942 UART TX to ESP32-P4 GPIO10 |
| 5 | UART_AC_RX / AC_UART_TX | MCU to AC | ESP32-P4 GPIO11 to BL0942 UART RX |
| 6 | OUTLET_REQ | MCU to AC | Active-high outlet request, GPIO9 |
| 7 | AC_CF1 | AC to MCU | BL0942 CF1, GPIO23 |
| 8 | Reserved | — | Open |
| 9 | GND | Common | Second SELV return |

All four signal channels pass through U7 on the AC board. The relay trip latch is local to the mains-referenced domain. [Firmware and trip details](../../../docs/AC_NO_MCU.md)
