# DHSD v3 AC board

KiCad 10 project for the Dual-Host SD v3 AC / mains board. 120 V North America only.

Locked decisions:

- Outlet switch is a triac with a backup relay in series. The relay is a safety backup if the triac fails stuck on, not a bypass around the triac. The triac carries the load while the outlet is on and needs a real heatsink.
- Everyday on: close the relay, then fire the triac. Everyday off: turn the triac off, then open the relay with no current.
- Outlet is normally open, off at power-up, and only on when the MCU or a host command turns it on. Do not auto-start, and do not cancel a job by cutting power if the MCU goes silent mid-job (the supervisor holds the outlet).
- Energy meter is the BL0942. Supervisor is the STM32G031F6P6. Isolated UART to the MCU board. 9-pin XH link, see `../docs/9-pin-link.md`.
- Power in is a C14 inlet (standard 3-prong PC cord). Power out is a North American 3-prong outlet. Spacing and creepage at 120 V only.
- Parts and notes are in `../docs/dual-host-sd-v3-bom.csv`. v2.1 background is in `../docs/v21-study.md`. The v2.1 EasyEDA sources are in `../../../v2.1/easyeda-json/`.

Board stack: 2-layer, 2 oz copper, starting outline 100 x 65 mm. Keep mains and SELV domains clearly labeled. Do not put wall power on the MCU board.

This folder starts as an empty schematic and an outline. Schematic capture and footprint placement are the next step.
