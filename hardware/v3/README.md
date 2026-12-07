# Dual-Host SD v3 hardware

Two boards, split from the single v2.1 EasyEDA PCB:

- `ac-board/` — mains, C14 inlet, North American 3-prong outlet, triac plus series backup relay, BL0942, STM32G031 supervisor, isolated UART, 9-pin link. 120 V only.
- `mcu-board/` — smaller ESP32-P4 module, our Ethernet, camera connector and SD routing, muxed printer SD, 8 GB eMMC. No pin cutting. No wall power.

Planning files are in `docs/`. v2.1 EasyEDA sources stay in `/v2.1/easyeda-json/` at the repo root. This tree is hardware only. Firmware stays in its private repo and must not be added here.
