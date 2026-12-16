# Dual-Host SD v3 hardware

Two boards, split from the single v2.1 EasyEDA PCB:

- `ac-board/` — mains, C20 20 A inlet, North American 3-prong outlet, triac plus series backup relay, BL0942, hardware overcurrent trip latch (no programmable MCU), isolated UART and enable link, 9-pin link. 120 V only.
- `mcu-board/` — smaller ESP32-P4 module, our Ethernet, camera connector, shared USB flash drive between printer and MCU, 8 GB eMMC. The SD-card version of this board is on branch `sd-mcu-dumb-ac`. No pin cutting. No wall power.

Planning files are in `docs/`. v2.1 EasyEDA sources stay in `/v2.1/easyeda-json/` at the repo root. This tree is hardware only. Firmware stays in its private repo and must not be added here.
