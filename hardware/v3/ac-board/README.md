# DHSD v3 AC board

KiCad 10 project for the Dual-Host SD v3 AC / mains board. 120 V North America only.

## Locked decisions

- Outlet switch is a triac (`BTA16-600BRG`) with a backup relay (`SRD-05VDC-SL-C`) in series. The relay is a safety backup if the triac fails stuck on, not a bypass around the triac. The triac carries the load while the outlet is on and needs a real heatsink (`HS1` reserves a 32 x 18 mm top-edge keepout zone).
- Everyday on: close the relay, then fire the triac. Everyday off: turn the triac off, then open the relay with no current.
- Outlet is normally open, off at power-up, and only on when the MCU or a host command turns it on. Do not auto-start, and do not cancel a job by cutting power if the MCU goes silent mid-job (the supervisor holds the outlet).
- Energy meter is the `BL0942`. Supervisor is the `STM32G031F6P6`. Isolated UART and control lines cross the `CA-IS3742CLW` digital isolator to the 9-pin XH link (`B9B-XH-A`, see `../docs/9-pin-link.md`).
- Power in is a C14 inlet (`RT-C14B-A00-13-R`). Power out is a UL/cUL North American NEMA 5-15R 3-prong outlet (`Qualtek 739W-X2/32`). Spacing and creepage are sized for 120 VAC Pollution Degree 2 only.
- Parts and notes are in `../docs/dual-host-sd-v3-bom.csv`. v2.1 background is in `../docs/v21-study.md`. The v2.1 EasyEDA sources are in `../../../v2.1/easyeda-json/`.

## Board physical & safety specs

- **Stackup:** 2-layer, 2 oz (0.070 mm) copper, 1.6 mm FR4.
- **Final board outline:** **145 x 90 mm** (grown from the 100 x 65 mm starting outline to fit the C14 inlet, NEMA 5-15R outlet, IRM-20-12 brick, HLK-2M05 module, series backup relay, a 32 x 18 mm edge heatsink zone for the continuous-load triac, >=2.5 mm mains creepage, and a >=6.0 mm reinforced Mains-to-SELV barrier).
- **Ground domains:**
  - `GND_MAINS` (mains-side brain / HLK-2M05 / BL0942 / STM32G031) is single-point Kelvin-bonded to `AC_N` at the 1 mOhm shunt (`NT1`) and sits at **hazardous live mains potential**.
  - `GND_SELV` (IRM-20-12 secondary, 5 V and 3.3 V bucks, SY6280 switches, 9-pin XH, USB-C 5 V out) is separated by a reinforced isolation barrier (>=6.0 mm clearance/creepage plus routed 2.0 mm PCB isolation slots). Never bond `GND_SELV` to `GND_MAINS`, `AC_N`, or `PE`.
- **DRC rules (`ac-board.kicad_dru`):** Enforces >=2.5 mm clearance between `Mains_L`, `Mains_N`, and `Mains_PE`, >=1.5 mm mains copper-to-edge clearance, and >=6.0 mm reinforced clearance between all mains-domain nets and all SELV-domain nets.

## Files in this folder

- `ac-board.kicad_sch` — Complete v3 AC board schematic (0 ERC errors, 0 warnings).
- `ac-board.kicad_pcb` — 145 x 90 mm 2-layer 2 oz board with all 119 footprints placed, priority high-current AC mains tracks, SELV ground plane, SELV power rails, and isolated SELV signals routed (0 DRC violations; mains-side logic/meter/fast-trip signals remain for final routing).
- `ac-board.kicad_pro` & `ac-board.kicad_dru` — Project settings, net classes, and 120 VAC PD2 / reinforced isolation DRC rules.
- `lib/dhsd_v3_ac.kicad_sym` & `lib/dhsd_v3_ac.pretty/` — Local symbol and footprint libraries (registered via `sym-lib-table` and `fp-lib-table`).
- `renders/` — Exported schematic PDF/SVG, front/back PCB SVG/PDF plots, and top/bottom 3D PNG renders.
- `WORK-NOTES.md` — Placement summary, part substitutions, 9-pin link table, ERC/DRC results, and open items.
