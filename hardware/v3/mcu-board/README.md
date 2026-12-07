# DHSD v3 SD MCU board

KiCad 10 project for the Dual-Host SD v3 MCU board. No mains on this board.

Locked decisions:

- Keep the v2.1 architecture with a smarter layout and no module pin cutting.
- Smaller ESP32-P4 module (P4-Core class), with Ethernet, the camera connector, and SD routing on this board. The Waveshare P4-ETH is for prototyping only. No chip-down in v3. No ESP32-C6.
- Printer keeps its muxed SD card (socket + PI3A27518 + GL823K + 8-pin 1 mm FPC and 110 mm flex).
- 8 GB onboard eMMC replaces the module TF / cache card. The only removable card is the printer's farm card.
- Two TPS22917 card-power switches, HIGH = on, never both on, mux default pulled low so the card stays with the printer at reset.
- Buttons, status LEDs, WS2812 chain, blower header, servo header, aux header.
- 9-pin XH link to the AC board, see `../docs/9-pin-link.md`.
- Parts and notes are in `../docs/dual-host-sd-v3-bom.csv`. v2.1 background is in `../docs/v21-study.md`.

Board stack: 4-layer, starting outline 60 x 55 mm. Route USB D+ / D- to the GL823K with series resistors and ESD parts, and around the module so no pin has to be cut.

This folder starts as an empty schematic and an outline. Schematic capture and layout come next.
