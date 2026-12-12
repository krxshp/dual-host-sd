# DHSD v3 AC board

KiCad 10 project for the Dual-Host SD v3 AC / mains board. 120 V North America only.

## Outlet and interconnect

- The MOC3063 and BTA16 triac switch the outlet in series with the normally-open K1 backup relay. The hardware current latch gates both drivers. The outlet starts off and turns on with an isolated enable edge from the MCU.
- The BL0942 uses the CA-IS3742CLW for UART and CF1. The existing HLK-2M05 and 3.3 V LDO power the mains-referenced circuitry.
- The fused HCTL DB-14-F1 C14 inlet and HCTL DB-F-M NEMA 5-15R outlet mount in the enclosure and connect to the J1/J2 PCB terminations. [Sourcing, verification and firmware handoff](../../../docs/AC_NO_MCU.md)
- [Current AC board BOM](BOM.csv) · [AC-to-MCU harness](../docs/9-pin-link.md)

## Board physical & safety specs

- **Stackup:** 2-layer, 2 oz (0.070 mm) copper, 1.6 mm FR4.
- **Final board outline:** **145 x 90 mm** (grown from the 100 x 65 mm starting outline to fit the C14 inlet, NEMA 5-15R outlet, IRM-20-12 brick, HLK-2M05 module, series backup relay, a 32 x 18 mm edge heatsink zone for the continuous-load triac, >=2.5 mm mains creepage, and a >=6.0 mm reinforced Mains-to-SELV barrier).
- **Ground domains:**
  - `GND_MAINS` (HLK-2M05 / BL0942 / trip logic) is single-point Kelvin-bonded to `AC_N` at the 1 mOhm shunt (`NT1`) and sits at **hazardous live mains potential**.
  - `GND_SELV` (IRM-20-12 secondary, 5 V and 3.3 V bucks, SY6280 switches, 9-pin XH, USB-C 5 V out) is separated by a reinforced isolation barrier (>=6.0 mm clearance/creepage plus routed 2.0 mm PCB isolation slots). Never bond `GND_SELV` to `GND_MAINS`, `AC_N`, or `PE`.
- **DRC rules (`ac-board.kicad_dru`):** Enforces >=2.5 mm clearance between `Mains_L`, `Mains_N`, and `Mains_PE`, >=1.5 mm mains copper-to-edge clearance, and >=6.0 mm reinforced clearance between all mains-domain nets and all SELV-domain nets.

## Files in this folder

- `ac-board.kicad_sch` — Complete v3 AC board schematic (0 ERC errors, 0 warnings).
- `ac-board.kicad_pcb` — 145 x 90 mm 2-layer 2 oz board with top-side placement. See the verification results in the AC-no-MCU handoff.
- `ac-board.kicad_pro` & `ac-board.kicad_dru` — Project settings, net classes, and 120 VAC PD2 / reinforced isolation DRC rules.
- `lib/dhsd_v3_ac.kicad_sym` & `lib/dhsd_v3_ac.pretty/` — Local symbol and footprint libraries (registered via `sym-lib-table` and `fp-lib-table`).
- `renders/` — Exported schematic PDF/SVG, front/back PCB SVG/PDF plots, and top/bottom 3D PNG renders.
- `WORK-NOTES.md` — Original AC board placement and bring-up notes.
