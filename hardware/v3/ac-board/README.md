# DHSD v3 AC board

KiCad 10 project for the Dual-Host SD v3 AC / mains board. 120 V North America only.

## Outlet and interconnect

- The MOC3063 and BTA24 triac switch the outlet in series with the normally-open K1 backup relay. The hardware current latch gates both drivers. The outlet starts off and turns on with an isolated enable edge from the MCU.
- The BL0942 uses the CA-IS3742CLW for UART and CF1. The existing HLK-2M05 and 3.3 V LDO power the mains-referenced circuitry.
- The Qualtek 745W-15/08 20 A C20 inlet and HCTL DB-F-M NEMA 5-15R outlet mount in the enclosure and connect to the J1/J2 PCB terminations. [Sourcing, verification and firmware handoff](../../../docs/AC_NO_MCU.md)
- The 133 × 88 mm AC board mates flush to the 70 × 88 mm MCU board along their 88 mm edges. The right-angle 10-pin Molex Micro-Fit BMI 44764-1003 female receptacle at right-edge AC J3 directly mates with the 44428-1005 male header at left-edge MCU J1. Pins 1–9 are active, with SELV returns on 1, 8 and 9, and pin 10 is reserved and open. AC USB-C J4 faces outward along the bottom edge. Both boards have zero bottom-side components.
- Source the Qualtek 745W-15/08 C20 inlet, the low-profile TO-220 heatsink for Q1, and both Molex connectors off-LCSC. Source the HCTL DB-F-M NEMA 5-15R outlet separately as hand-wired panel hardware. C2885804 is its LCSC catalog reference. See the AC BOM for the other hand-soldered parts and mounting hardware.
- [Current AC board BOM](BOM.csv) · [Direct AC-to-MCU interconnect](../INTERCONNECT.md)

## Board physical & safety specs

- **Stackup:** 2-layer, 2 oz (0.070 mm) copper, 1.6 mm FR4.
- The 120 V AC board is at placement review. After approval, route the fuse, relay, triac and outlet load path, including high-current line and neutral, at 5.0 mm on 2 oz copper, 25% wider than 4.0 mm. Retain the ≥6 mm mains-to-SELV isolation barrier and slots.
- **Ground domains:**
  - `GND_MAINS` (HLK-2M05 / BL0942 / trip logic) is single-point Kelvin-bonded to `AC_N` at the 1 mOhm shunt (`NT1`) and sits at **hazardous live mains potential**.
  - `GND_SELV` (IRM-20-12 secondary, 5 V and 3.3 V bucks, SY6280 switches, J3 Micro-Fit BMI, USB-C 5 V out) is separated by a reinforced isolation barrier (>=6.0 mm clearance/creepage plus routed 2.0 mm PCB isolation slots). Never bond `GND_SELV` to `GND_MAINS`, `AC_N`, or `PE`.
- **DRC rules (`ac-board.kicad_dru`):** Enforces >=2.5 mm clearance between `Mains_L`, `Mains_N`, and `Mains_PE`, >=1.5 mm mains copper-to-edge clearance, and >=6.0 mm reinforced clearance and creepage between mains-domain and SELV-domain nets.

## Files in this folder

- `ac-board.kicad_sch` — Complete v3 AC board schematic (0 ERC errors, 0 warnings).
- `ac-board.kicad_pcb` — 133 × 88 mm two-layer 2 oz placement review PCB with top-side assembly.
- `ac-board.kicad_pro` & `ac-board.kicad_dru` — Project settings, net classes, and 120 VAC PD2 / reinforced isolation DRC rules.
- `lib/dhsd_v3_ac.kicad_sym` & `lib/dhsd_v3_ac.pretty/` — Local symbol and footprint libraries (registered via `sym-lib-table` and `fp-lib-table`).
- `renders/` — Exported schematic PDF/SVG, front/back PCB SVG/PDF plots, and top/bottom 3D PNG renders.

## Load and protection ratings (Bambu Lab H2D / H2C)

- Design load: H2D rated 1320 W at 110 V (https://bambulab.com/en-us/h2d/tech-specs), H2C rated 1250 W at 110 V (https://bambulab.com/en-us/h2c/specs). Scaled resistively that is about 13.1 A at 120 V and 13.75 A at 126 V.
- F1 Bel 0679L9200-05 20 A 125 V fast (50 A AC interrupting rating). K1 Hongfa HF115F/005-1HS3 16 A. Q1 BTA24-600BWRG 25 A insulated tab flat, tab-down on the 32 × 18 mm HS1 placement envelope. The production heatsink part and thermal fit remain open. J1 C20 20 A inlet with 14 AWG harness. J2 outlet stays NEMA 5-15R 15 A.
- Trip: 24.0 A peak window with a 1 kOhm / 100 nF sense filter and a 10 kOhm / 2.2 uF trip delay through U17 74LVC1G17. Trip math in [docs/AC_NO_MCU.md](../../../docs/AC_NO_MCU.md).
