# DHSD v3 AC Board Work Notes

## Summary

- **Schematic:** Captured in `ac-board.kicad_sch` (A2 sheet, 126 schematic symbols including power flags, 71 named nets + 8 explicit no-connect pins, 6 labeled blocks with a reinforced isolation barrier and 120 VAC PD2 safety rules documented on the sheet).
- **PCB outline & stackup:** Grown from the 100 x 65 mm starter outline to **145 x 90 mm**, 2-layer, **2 oz (0.070 mm)** copper, 1.6 mm FR4. Growth was required to maintain courtyard clearances, >=2.5 mm mains spacing, a >=6.0 mm reinforced isolation barrier (actual minimum copper-to-copper gap 7.25 mm across X = 87.875..95.125 mm, with two 2.0 mm routed isolation slots along X = 91.5 mm), and a 32 x 18 mm top-edge heatsink keepout for the continuous-load triac.
- **Placement:** All 122 physical footprints placed with zero courtyard overlaps, zero clearance violations, and zero silkscreen-over-pad warnings:
  - **Left edge (Mains I/O):** `J1` C14 inlet (top-left, mating face at X = 0), `J2` NEMA 5-15R outlet (bottom-left), `F1` 2410 input fuse, `RV1` 07D241K varistor, `C1` X2 0.1 uF cap, `R1` 1 mOhm 2512 shunt + `NT1` Kelvin star-ground tie.
  - **Top edge (Mains Switch & Thermal):** `HS1` 32 x 18 mm triac heatsink keepout at top edge, `Q1` `BTA16-600BRG` TO-220 backed against `HS1`, `TH1` 10 kOhm NTC placed beside `Q1`, `K1` `SRD-05VDC-SL-C` series backup relay, `U3` `MOC3063SR2M` opto-triac driver, `Q2` relay driver + `D1` flyback, `Q3` hardware inhibit.
  - **Lower-left / center-left (Mains-Side Brain — LIVE):** `PS2` `HLK-2M05`, `U1` `ME6211C33M5G-N` 3.3 V LDO, `U4` `BL0942` energy meter + 4 x 470 kOhm voltage divider (`R2..R5`) + RC shunt filters, `U5` `LMV321IDBVR` (gain 48) + `D2`/`D3` + `U6` `LMV331IDBVR` fast-trip overcurrent breaker, `U2` `STM32G031F6P6` supervisor MCU + `Y1` 32.768 kHz crystal, `SW1` reset button, `D4`/`D5` red/green status LEDs, `J5` DNP 4-pin SWD header (marked live mains).
  - **Isolation barrier (X = 88.5..94.5 mm copper keepout + routed slots):** Only `PS1` `IRM-20-12` (42 mm pin-to-pin across barrier) and `U7` `CA-IS3742CLW` SOIC-16W (7.5 mm pad-to-pad across barrier) cross the barrier.
  - **Right half (SELV Zone, X >= 95.5 mm):** `F2` 12 V 0.75 A PTC, `U8` `AP63205WU-7` 5 V buck (`L1` 4.7 uH), `U9` `TLV62569DBVR` 3.3 V buck (`L2` 2.2 uH, exact 330k + 120k / 100k = 3.300 V divider), `U10` & `U11` `SY6280AAC` current-limited 5 V switches, `J3` 9-pin XH link (bottom-right SELV edge), `J4` USB-C 5 V out receptacle (right SELV edge) + 2 x 22 kOhm CC pull-ups (1.5 A DFP) + `U12` `USBLC6-2SC6`.
  - **Corners:** 4 x M3 non-plated mounting holes (`H1..H4`).
- **Routing completed (100% routed, 0 unconnected items):**
  - All high-current 2 oz AC mains paths (`PE` 3.0 mm continuous on B.Cu with zero vias, `AC_L_IN`, `AC_L_FUSED` including `PS2.1`/`R2.1` taps, `AC_L_RELAY`, `OUTLET_L`, `AC_N`, `OUTLET_N`) plus `OPTO_MT2`, `TRIAC_GATE` (`U3.4` to `R14.1`), and `Q1` gate bleed.
  - Isolated `GND_MAINS` B.Cu copper pour (strictly confined to X <= 87.5 mm, >=2.5 mm pullback around all `Mains_L` copper) and isolated `GND_SELV` B.Cu copper pour (strictly confined to X >= 95.5 mm), separated by a 7.25 mm copper-to-copper barrier with routed isolation slots.
  - Complete mains-side supervisor/meter/fast-trip routing (`PS2` secondary, `U1` 3.3 V LDO, `U2` STM32G031 + `Y1` 32.768 kHz crystal + `J5` SWD, `U4` BL0942 + `R2..R5` voltage divider + Kelvin shunt sense + `R41`/`R42` UART pull-ups, `U5`/`U6` fast-trip overcurrent breaker, `Q2` relay driver, `Q3` hardware triac inhibit, `R11`/`R40` opto LED drive, `TH1` NTC, `SW1`, `D4`/`D5`, and mains side of `U7`).
  - Complete SELV routing: power rails (`+12V_RAW`, `+12V_FUSED`, `+5V_SELV`, `+3V3_SELV`, `+5V_MCU`, `VBUS_USBC`, `BUCK5_SW`, `BUCK5_BST`, `BUCK33_SW`, `BUCK33_FB`), all 4 isolated SELV signals (`UART_AC_TX`, `UART_AC_RX`, `OUTLET_REQ`, `FAULT_N`) from `U7` to `J3`, and USB-C `J4` (`VBUS_USBC`, `USBC_CC1`, `USBC_CC2`, `USBC_DP`, `USBC_DN`, `U12` ESD, and ground/shield return).

## Audit Findings Fixed

1. **Active DRC netclasses in `ac-board.kicad_pro`:** `ac-board.kicad_pro` previously only contained the `Default` netclass with empty `netclass_patterns`, so none of the custom rules in `ac-board.kicad_dru` were matching. Added all 6 safety netclasses (`Mains_L`, `Mains_N`, `Mains_PE`, `Mains_Logic`, `SELV_Power`, `SELV_Signal`) and explicit patterns covering all 79 PCB nets so every clearance and isolation rule fires during DRC and zone fill.
2. **`BL0942` (`U4`) footprint pitch:** Replaced the incorrect 0.635 mm custom footprint (`SSOP-10_3.9x4.9mm_P0.635mm_BL0942.kicad_mod`, deleted) with KiCad standard `Package_SO:SSOP-10_3.9x4.9mm_P1.00mm` matching the Shanghai Belling `BL0942` SSOP10L (1.00 mm pitch) package drawing.
3. **NEMA 5-15R (`J2`) Line/Neutral polarity:** Corrected `Outlet_NEMA_5-15R_Qualtek_739W-X2-32.kicad_mod` so when viewing the top (mating) face with `PE` at the bottom, Neutral (`N`, pad 2) is on the left (`-X`) and Hot/Line (`L`, pad 1) is on the right (`+X`), matching NEMA WD-6. Rerouted `OUTLET_L` and `OUTLET_N` accordingly.
4. **`MOC3063SR2M` (`U3`) LED drive and `Q3` inhibit saturation:** Added `R40` (330 Ohm 0402, LCSC C25104) in parallel with `R11` (~165 Ohm effective, ~10.5 mA typical / ~7.9 mA worst-case LED forward current, safely above the 5 mA max `I_FT` trigger current) and reduced `R22` from 10 kOhm to 1 kOhm (LCSC C11702) so `Q3` receives ~1.3 mA base drive for solid saturation during fast overcurrent trip.
5. **`BL0942` (`U4`) UART pull-ups:** Added `R41` and `R42` (10 kOhm 0402, LCSC C25744) pulling `BL0942_TX` (pin 10) and `BL0942_RX` (pin 9) to `+3V3_MAINS` per the BL0942 UART application note.
6. **Verified `K1` normally-open orientation:** Cross-checked `Relay_SPDT_SANYOU_SRD_Series_Form_C` against both the KiCad silkscreen blade graphics and v2.1 Songle `SRD-03VDC-SL-C` footprint; confirmed pad 3 (`AC_L_RELAY`) is the Normally Open (NO) contact and pad 4 (unconnected) is NC.

## Part Substitutions & Additions vs BOM

| Ref | Part Used | BOM Entry | Reason |
|---|---|---|---|
| `J2` | **Qualtek `739W-X2/32`** (NEMA 5-15R, UL/cUL, 15 A 125 VAC, PCB THT) | `DB-F-M` (C2885804, candidate, low stock 214) | Proper UL/cUL-recognized NEMA 5-15R PCB-mount receptacle with >6.9 mm L-N and >7.6 mm L/N-PE pad clearance (v2 `DB-F-M` had ~1.95 mm pad clearance between PE and L/N slots). |
| `F2` | **`SMD1206B075TF/16`** (LCSC C269118; Littelfuse `1206L075/16` equivalent) | `SMD1206 PTC 16 V 0.75 A (not chosen)` | Filled BOM placeholder with stocked 16 V 0.75 A 1206 PTC. |
| `R30`, `R31` | **`4.7 kohm 0402`** (`0402WGF4701TCE`, LCSC C25900) | Not listed on AC board (used on MCU board BOM) | Required `SY6280AAC` `ISET` resistors (`6800 / 4700 = 1.45 A` current limit for host 5 V and 1.5 A USB-C port). |
| `R40` | **`330 ohm 0402`** (LCSC C25104, existing BOM part) | Added in parallel with `R11` | Doubles `MOC3063SR2M` LED drive from ~3.9 mA worst-case to ~7.9–10.5 mA (above 5 mA max `I_FT`). |
| `R22` | **`1 kohm 0402`** (LCSC C11702, existing BOM part) | Changed from 10 kOhm (C25744) | Provides ~1.3 mA base drive into `Q3` (`SS8050`) when `U6` releases `OC_TRIP` high. |
| `R41`, `R42` | **`10 kohm 0402`** (LCSC C25744, existing BOM part) | Added on `BL0942_TX` / `BL0942_RX` | External UART pull-ups to `+3V3_MAINS` per Belling `BL0942` datasheet. |
| `NT1` | `NetTie_2` (`NetTie-2_SMD_Pad0.5mm`, non-BOM) | — | Enforces single-point Kelvin star-ground bond between `AC_N` and `GND_MAINS` at `R1` supply pad. |
| `J5` | `PinHeader_1x04_P2.54mm_Vertical` (DNP) | — | Bench SWD programming header for `STM32G031F6P6` (unpopulated by default; marked live mains). |
| `H1..H4` | `MountingHole_3.2mm_M3_ISO14580` (NPTH, non-BOM) | — | Corner mechanical mounting holes without exposed copper near mains. |

## Local Libraries (`hardware/v3/ac-board/lib/`)

Registered via project-local `sym-lib-table` and `fp-lib-table`:

- `lib/dhsd_v3_ac.kicad_sym`: `RT-C14B-A00-13-R` (LCSC C18221890), `NEMA_5-15R_739W` (Qualtek 739W-X2/32), `HLK-2M05` (LCSC C209909), `TLV62569DBVR` (TI datasheet SLVSB78 / C141836), `SY6280AAC` (Silergy datasheet / C55136), `BL0942` (Shanghai Belling datasheet / C2837510), `CA-IS3742CLW` (Chipanalog datasheet / C41784140).
- `lib/dhsd_v3_ac.pretty/`:
  - `C14_Inlet_RT-C14B-A00-13-R.kicad_mod` — Pin pitch (7.0 mm inline, 2.0 mm drill, 3.6 mm pad) and 31.0 x 22.8 mm envelope matched to v2.1 `RT-C14-B20B-JJ`.
  - `Outlet_NEMA_5-15R_Qualtek_739W-X2-32.kicad_mod` — Qualtek 739W-X2/32 24.5 x 24.5 mm body, 4.0 mm drill / 5.8 mm pad, standard NEMA WD-6 spacing (12.7 mm L-N, 11.9 mm PE offset, Neutral on left / Line on right viewed from top mating face with PE at bottom).
  - `Fuse_2410_Littelfuse_0451.kicad_mod` — Littelfuse 451 Series Nano2 2410 recommended land pattern (1.96 x 3.15 mm pads, 2.95 mm gap).
  - `Inductor_SMD_5.7x5.2mm_CXP05xx.kicad_mod` — 5.7 x 5.2 mm molded power inductor (`CXP0520-4R7M-AG` / `CXP0530-2R2M-AG`).
  - `SW_Tact_SMD_3x2mm_1TS015A.kicad_mod` — 3.0 x 2.0 mm 2-pin SMD tactile switch (`1TS015A-2400-0600-CT`, C256107).
  - `Heatsink_TO220_32x18mm_Keepout.kicad_mod` — 32 x 18 mm top-edge thermal/mechanical keepout zone with two 3.2 mm NPTH mounting holes for a continuous-load TO-220 heatsink.

## 9-Pin XH Link Table Used (`J3`, `B9B-XH-A`)

Updated in `../docs/9-pin-link.md`:

| Pin | Net | Direction | Notes |
|---:|---|---|---|
| 1 | `GND_SELV` | power | SELV ground |
| 2 | `+12V_FUSED` | AC to MCU | 0.75 A PTC-fused 12 V from IRM-20-12 |
| 3 | `+5V_MCU` | AC to MCU | Current-limited 5 V from `U10` (`SY6280AAC`, ~1.45 A) |
| 4 | `UART_AC_TX` | AC to MCU | Isolated via `CA-IS3742CLW` Ch 1 (`A1 -> B1`) |
| 5 | `UART_AC_RX` | MCU to AC | Isolated via `CA-IS3742CLW` Ch 3 (`B3 -> A3`) |
| 6 | `OUTLET_REQ` | MCU to AC | Isolated via `CA-IS3742CLW` Ch 4 (`B4 -> A4`), 10 kOhm SELV pull-down |
| 7 | `FAULT_N` | AC to MCU | Isolated via `CA-IS3742CLW` Ch 2 (`A2 -> B2`), active low (default low = fail-safe on mains loss) |
| 8 | `NC` | reserved | Unconnected (all 4 isolator channels used by pins 4-7) |
| 9 | `GND_SELV` | power | Second SELV ground |

## ERC & DRC Results

- **Schematic ERC:** **0 errors, 0 warnings** (all severity levels checked via `kicad-cli sch erc --severity-all`).
- **PCB DRC (fully routed, with all 79 nets assigned in `ac-board.kicad_pro` and `ac-board.kicad_dru` active):**
  - **0 DRC violations** (0 errors, 0 warnings across courtyards, >=2.5 mm `Mains_L` to `Mains_N` / `Mains_PE` / `Mains_Logic` clearance, >=6.0 mm reinforced Mains-to-SELV clearance [7.25 mm actual], >=1.5 mm mains copper-to-edge clearance, hole-to-hole spacing, solder mask bridges, track crossings, shorts, dangling tracks, silkscreen-over-pad, and silkscreen overlap).
  - **0 unconnected items** (100% routed; passes both with and without `--refill-zones`).
  - **0 schematic parity issues** (`kicad-cli pcb drc --severity-all --schematic-parity`).
- **Renders exported (`renders/`):** `ac-board-schematic.pdf`, `ac-board.svg`, `ac-board-front.svg`, `ac-board-back.svg`, `ac-board-front.pdf`, `ac-board-back.pdf`, `ac-board-top-3d.png`, `ac-board-bottom-3d.png`.

## Still Open Before Fab

1. **Triac heatsink sizing (`HS1`):** Continuous load runs through `BTA16-600BRG` (~1.2–1.5 W/A, ~12–15 W at 10 A). Run a bench thermal test to pick the final TO-220 heatsink part number, thermal pad/insulator (note `BTA16` has an insulated tab rated 2500 Vrms, unlike `BTB16`), and update `HS1` mounting hole spacing if needed.
2. **Exact outlet footprint verification (`J2`):** Confirm exact pin hole coordinates and flange cutout of **Qualtek `739W-X2/32`** against the latest manufacturer PDF drawing before ordering PCBs—or decide whether the production enclosure uses a panel-mount NEMA 5-15R (`738W-X2/03`) wired to a 3-position high-current PCB terminal block instead of PCB-mount.
3. **Backup relay: latching vs non-latching (`K1`):** Current capture uses the BOM non-latching `SRD-05VDC-SL-C` (5 V coil, 10 A). If a supervisor MCU brownout or reset must never drop an active job, evaluate a dual-coil latching relay (with power-up forced-off reset pulse if required by the normally-open safety rule).
4. **Input fuse & triac gate resistors (`F1`, `R9`, `R10`):** `0451010.MRL` is fast-acting—test against printer PSU inrush and swap to a slow-blow `0453` series 2410 fuse if nuisance trips occur. `R9`/`R10` (2 x 330 Ohm 0402) match the BOM, but 1206 pulse-rated resistors are recommended for surge margin on rev 0.2.
5. **C14 inlet mechanical drawing (`J1`):** Verify `RT-C14B-A00-13-R` (C18221890) rear pin pitch and body overhang against the exact LCSC vendor PDF (currently matched to v2.1 `RT-C14-B20B-JJ` 7 mm inline pitch; note C18221890 has low stock).
