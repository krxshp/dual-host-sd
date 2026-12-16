# Dual-Host SD v3 AC board without a mains MCU

This revision is for 120 V, 60 Hz North American service. The AC PCB keeps its 145 × 90 mm outline, mounting holes, isolation slots and connector datums. The MCU PCB remains 70 × 88 mm. Assembly components sit on the top side of both boards.

## Metering and host interface

The existing U7 CA-IS3742CLW provides two channels in each direction and defaults its outputs low on input-side loss. The wide SOIC is rated 5 kV RMS for one minute. The PCB retains the 6 mm mains-to-SELV copper clearance rule. PS2 HLK-2M05 and U1 ME6211 supply the existing mains-referenced 5 V and 3.3 V rails. PS1 supplies the separate SELV rails. [Isolator datasheet](https://www.lcsc.com/datasheet/C41784140.pdf)

Use a harness from the AC J3 side-entry JST XH header to MCU J1 Micro-Fit, pin for pin through pin 9. Pins 1 and 9 are SELV return, pin 2 is fused 12 V, pin 3 is switched 5 V and pin 8 is reserved. MCU J1 pin 10 is reserved.

| Link pin | AC signal | U7 input → output | MCU GPIO / module pad | Function |
| --- | --- | --- | --- | --- |
| 4 | UART_AC_TX | 3 → 14 | 10 / 12 | BL0942 pin 10 TX to MCU RX, `AC_UART_RX` |
| 5 | UART_AC_RX | 12 → 5 | 11 / 13 | MCU TX, `AC_UART_TX`, to BL0942 pin 9 RX |
| 6 | OUTLET_REQ | 11 → 6 | 9 / 11 | Active-high enable, with the existing AC-side SELV pulldown |
| 7 | AC_CF1 | 4 → 13 | 23 / 19 | BL0942 pin 6 CF1 to MCU input |

The MCU uses the native BL0942 half-duplex UART protocol at 4800 baud, 8N1. SEL and SCLK_BPS are low. Set `MODE[5]` at register `0x19` for 60 Hz. Set `OT_FUNX[1:0]` at `0x18` to `0b10` for voltage zero-cross, preserving other bits. CF1 starts as the energy-pulse output and the voltage zero-cross output has approximately 570 µs of internal delay. The meter configuration must be restored after it resets. CF1 reports meter telemetry. The latched hardware trip has no dedicated host status pin. [Belling BL0942 datasheet](https://www.belling.com.cn/media/file_object/bel_product/BL0942/datasheet/BL0942_V1.1_en.pdf)

Hold GPIO9 low during MCU boot, AC-link loss and reinitialization. Wait for meter communication and the mains power-on reset interval before the first enable. A falling request de-energizes K1 and disables triac drive. A fresh rising edge after the fault clears re-arms the outlet. Firmware should leave the request low after a suspected trip until an explicit restart. The former J5 SWD connection, STM32 firmware, supervisor temperature telemetry and live-side LED indicators are removed. The live-mains marking is beside J1.

## Hardware current trip

At the 1 mΩ shunt, R16 and R18 feed the two sense inputs of U5 INA181A2. Its gain is 50 V/V and R17/R19 bias the output at 1.650 V nominal. R20/R21/R26 form a 10 kΩ / 53.6 kΩ / 10 kΩ ladder, so the two LMV331 comparators see window edges at 0.448 V and 2.852 V. The sense output reaches the comparators through R32 1 kΩ and C29 100 nF (OC_SENSE_F). The comparator outputs (OC_CMP_N) discharge C19 2.2 µF through R27 10 kΩ; R22 100 kΩ recharges C19 from +3V3_MAINS when the comparators release. U17 74LVC1G17 Schmitt buffer reads C19 (OC_DLY) and drives `OC_CLEAR_N`. [TI INA181](https://www.ti.com/lit/ds/symlink/ina181.pdf) · [TI LMV331](https://www.ti.com/lit/ds/symlink/lmv331.pdf)

U16 APX803L20-31SA-7 also holds `OC_DLY` low through its open-drain output below its nominal 3.1 V threshold and for a nominal 220 ms after the rail recovers. U14 asynchronously clears its Q output on either fault and sets Q only on a rising request with clear released. U15 ANDs Q with the live request. Its output switches Q2 and the existing MOC3063 input. K1 opens mechanically, and an already-conducting triac turns off at the next load-current zero. Both drivers share the enable gate. The trip threshold and behavior are calculated from the schematic. Bench testing for printer inrush, trip timing and brownout recovery remains outstanding. [Diodes APX803L](https://datasheet.lcsc.com/datasheet/pdf/dc4074d5d434bd67eb5ae6ff49b54b81.pdf) · [TI flip-flop](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) · [TI AND gate](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf)

## Seven sourcing changes

The stocks below are the LCSC and JLCPCB catalog counts recorded on December 12, 2026. All listed ICs and passives have an SMT assembly listing. J1 and J2 use enclosure-mounted terminals with a hand-wired harness to the PCB lands. The connector catalogs do not establish automated assembly for that harness.

| Board / references | Previous part / LCSC | Replacement / LCSC | LCSC / JLCPCB stock | Fit and assembly |
| --- | --- | --- | ---: | --- |
| AC J1 | HCTL DB-14-F1 / C3012023 | Qualtek 745W-15/08 / no LCSC code | Off-LCSC | 20 A, 250 V C20 panel inlet. Existing L/PE/N PCB terminations over a 14 AWG harness. Use a 14 AWG C19 power cord. The fused 10 A C14 class is too small for the H2D/H2C load. |
| AC J2 | Qualtek 739W-X2/32 / no LCSC code in baseline | HCTL DB-F-M / [C2885804](https://www.lcsc.com/product-detail/C2885804.html) | 209 / 245 | 15 A, 125 V NEMA 5-15R. Existing L/N/PE land centers. Panel mount with tabs and a wave-solder catalog entry. |
| AC L2 | DMBJ CXP0530-2R2M-AG / C7461347 | Sumida 0530CDMCCDS-2R2MC / [C596466](https://www.lcsc.com/product-detail/C596466.html) | 1,584 / 1,772 | Extended SMT. 2.2 µH ±20%, 29 mΩ maximum, 5.8 A temperature-rise rating and 9 A typical saturation. Land pattern follows the Sumida drawing. |
| MCU U6 | Kioxia THGBMJG6C1LBAIL / C524518 | Samsung KLM8G1GETF-B041 / [C499918](https://www.lcsc.com/product-detail/C499918.html) | 479 / 592 | Extended SMT. 8 GB eMMC 5.1, 153-ball FBGA, 0.50 mm pitch and matching connected power and data balls. |
| MCU J3 | Amphenol SFW15R-2STE1LF / C3167933 | TE 1-84953-5 / [C5164008](https://www.lcsc.com/product-detail/C5164008.html) | 45 / 45 | Extended SMT. 15-position, 1.00 mm pitch, 0.30 mm FFC and top contacts. 1 A per contact. The housing is wider and rated −40 to +85 °C. |
| MCU R58 | FH RC-02K4642FT / C48971910 | UNI-ROYAL CQ03WAF4642T5E / [C50670247](https://www.lcsc.com/product-detail/C50670247.html) | 4,000 / 4,018 | Extended SMT. Single 46.4 kΩ, 1% resistor. Uses a 0603 land pattern. R59 remains the stocked 0.1% part. |
| AC U12 and MCU U12 | ST USBLC6-2SC6 / C7519 | UMW USBLC6-2SC6 / [C2687116](https://www.lcsc.com/product-detail/C2687116.html) | 137,300 / 137,600 | Extended SMT. Pin-compatible SOT-23-6 rail-steering array, 6 V breakdown and lower capacitance. UMW characterizes leakage at 5.0 V. |

The MCU camera socket retains bottom-edge cable entry and top contacts. Its placement shifts 1.05 mm right and 1.30 mm toward the board edge for the new body and solder tabs. J11 shifts 1.95 mm right along the same edge to clear the wider J3. The 0603 R58 shifts 0.50 mm for courtyard clearance. AC J3 uses the same nine through-hole centers with a side-entry housing that faces out over the bottom edge. The AC J1/J2 panel hardware sits outside the PCB assembly shown in the renders. [Inlet drawing](https://datasheet.lcsc.com/datasheet/pdf/a6149325af62ad8a4727fdf1938c7a2b.pdf) · [Outlet drawing](https://datasheet.lcsc.com/datasheet/pdf/734fbe1355080c34870dc6d2430a43d6.pdf) · [Sumida drawing](https://products.sumida.com/products/pdf/0530CDMCCDS.pdf) · [Camera drawing and ratings](https://www.te.com/en/product-1-84953-5.html)

## Trip circuit BOM and link header

| References | Installed part | LCSC | LCSC / JLCPCB stock | JLCPCB library |
| --- | --- | --- | ---: | --- |
| U5 | TI INA181A2IDBVR | [C2058784](https://jlcpcb.com/partdetail/C2058784) | 41,315 / 41,563 | Extended |
| U6, U13 | TI LMV331IDBVR | [C34731](https://jlcpcb.com/partdetail/C34731) | 179,835 / 179,833 | Extended |
| U14 | TI SN74LVC1G74DCTR | [C840104](https://jlcpcb.com/partdetail/C840104) | 342 / 1,909 | Extended |
| U15 | TI SN74LVC1G08DBVR | [C7666](https://jlcpcb.com/partdetail/C7666) | 205,570 / 205,417 | Extended |
| U16 | Diodes APX803L20-31SA-7 | [C2067896](https://jlcpcb.com/partdetail/C2067896) | 95 / 99 | Extended |
| Q2 | AOS AO3400A | [C20917](https://jlcpcb.com/partdetail/C20917) | 854,100 / 1,423,233 | Basic |
| R16, R18 | UNI-ROYAL 0402WGF0000TCE | [C17168](https://jlcpcb.com/partdetail/C17168) | 6,840,500 / 14,908,036 | Basic |
| R17, R19 | UNI-ROYAL 0402WGF1000TCE | [C25076](https://jlcpcb.com/partdetail/C25076) | 2,486,200 / 7,331,331 | Basic |
| R20, R26 | UNI-ROYAL 0402WGF1002TCE | [C25744](https://jlcpcb.com/partdetail/C25744) | 12,482,800 / 34,533,320 | Basic |
| R22 | UNI-ROYAL 0402WGF1003TCE | [C25741](https://jlcpcb.com/partdetail/C25741) | | |
| R27 | UNI-ROYAL 0402WGF1002TCE | [C25744](https://jlcpcb.com/partdetail/C25744) | | |
| R32 | UNI-ROYAL 0402WGF1001TCE | [C11702](https://jlcpcb.com/partdetail/C11702) | | |
| C29 | Samsung CL05B104KB54PNC | [C307331](https://jlcpcb.com/partdetail/C307331) | | |
| C19 | Samsung CL05A225KP5NSNC, 2.2 µF 10 V X5R | [C107369](https://jlcpcb.com/partdetail/C107369) | | |
| C7 | Samsung CL05B104KB54PNC, U17 bypass | [C307331](https://jlcpcb.com/partdetail/C307331) | | |
| U17 | Nexperia 74LVC1G17GV,125 | [C6076](https://jlcpcb.com/partdetail/C6076) | | |
| R21 | UNI-ROYAL 0402WGF5362TCE | [C53398](https://jlcpcb.com/partdetail/C53398) | | |
| C12, C13, C16, C17, C18 | Samsung CL05B104KB54PNC | [C307331](https://jlcpcb.com/partdetail/C307331) | 3,120,000 / 21,808,359 | Basic |
| C11, C15 | Same 100 nF, for comparator bypass and bias filtering | [C307331](https://jlcpcb.com/partdetail/C307331) | 3,120,000 / 21,808,359 | Basic |
| J3 edge-facing link | JST S9B-XH-A(LF)(SN), replaces B9B-XH-A(LF)(SN) C157966 | [C157911](https://jlcpcb.com/partdetail/C157911) | 3,700 / 3,703 | Extended, wave solder |
| U7 retained | Chipanalog CA-IS3742CLW | [C41784140](https://jlcpcb.com/partdetail/C41784140) | 1,397 / 1,397 | Extended |

| Removed reference(s) | Previous part | LCSC |
| --- | --- | --- |
| U2 | STM32G031F6P6 | C529333 |
| J5 | DNP 1×4 SWD header | No code in baseline |
| Y1 | Q13FC13500004 | C32346 |
| SW1 | 1TS015A-2400-0600-CT | C256107 |
| TH1 | CMFA 103F3950 | C2889049 |
| C7, C8 | 0402CG120J500NT | C1547 |
| C19, C29 | CL05B104KB54PNC | C307331 |
| D2, D3 | 1N4148W | C917030 |
| D4, D5 | KT-0603R, KT-0603G | C2286, C12624 |
| Q3 and former Q2 | SS8050 | C916392 |
| U5 previous | LMV321IDBVR | C7972 |
| R16, R18, R22, R26, R35, R36 previous | 0402WGF1001TCE | C11702 |
| R17, R19 previous | 0402WGF4702TCE | C25792 |
| R21, R27, R32, R33, R34 previous | 0402WGF1002TCE | C25744 |
| C17 previous | CL05A105KA5NQNC | C52923 |

## Load rating and trip sizing for the Bambu Lab H2D and H2C

| Source | Number |
| --- | --- |
| [H2D tech specs](https://bambulab.com/en-us/h2d/tech-specs) | 1320 W at 110 V; heatbed preheat ≤ 3 min |
| [H2C specs](https://bambulab.com/en-us/h2c/specs) | 1250 W at 110 V; typical 200 W |
| [Bambu wiki, power consumption](https://wiki.bambulab.com/en/general/power-consumption) | H2 series 1250 W at 110 V; low-power mode peak about 860 W; average H2D 197 W (PLA) / 395 W (PC), H2C 200 W / 294 W |

Bambu publishes no inrush figure. Forum reports of 1400–1650 W at 120 V are unofficial and are covered by the margin below.

**Design current.** The H2D draws 1320 / 110 = 12.0 A. The heaters are resistive, so the current scales with line voltage: 1320 × 120/110² = 13.1 A at 120 V, and 1320 × 126/110² = 13.75 A at 126 V. Peak at 126 V is 13.75 × √2 = 19.4 A.

**Window.** Sense is 1 mΩ × 50 = 50 mV/A around the 1.650 V bias. The ladder 10 kΩ / 53.6 kΩ / 10 kΩ divides 3.3 V into edges at 3.3 × 10/73.6 = 0.448 V and 3.3 × 63.6/73.6 = 2.852 V, a window of ±1.202 V = **24.0 A peak** (about 22.5 A with component tolerance). That is above the 19.4 A design peak.

**Sense filter.** R32 1 kΩ and C29 100 nF give τ = 100 µs, fc ≈ 1.6 kHz. At 60 Hz the attenuation and phase shift are negligible (about 0.1 %), so the window sees the true peak; the filter only removes RF noise and short spikes.

**Trip delay.** R27 10 kΩ and C19 2.2 µF discharge with τ = 22 ms while a comparator pulls low; R22 100 kΩ recharges with τ = 220 ms between half-cycles. U17 switches near VT− ≈ 0.9–1.5 V.
- A hard fault (short, continuous overcurrent) trips in about 18–28 ms.
- Heater inrush lasting about 11 ms above 24 A leaves C19 near 2.0 V, above VT−, so inrush does not trip.
- A sustained sine trips at about 17.2–17.9 A RMS nominal (16–19 A with tolerance). Normal H2D/H2C operation (≤ 13.75 A) stays well below.
- The APX803 output is open-drain, so it shares OC_DLY without fighting U17.

**Ratings.**
- F1 20 A 125 V fast (Bel 0679L9200-05). Its AC interrupting rating is 50 A, so a larger fault relies on the branch breaker.
- K1 16 A HF115F/005-1HS3.
- Q1 BTA24-600BWRG, 25 A, insulated tab: about 13.6 W at 13.75 A. On the 2.6 K/W heatsink Tj is about 113 °C at 48 °C internal air.
- J1 C20 20 A inlet with 14 AWG harness and cord. J2 outlet stays 15 A NEMA 5-15R.
- Mains copper 3–4 mm at 2 oz; 4 mm carries about 14.8 A at a 20 °C rise.
- Loads between about 15 and 17 A RMS are left to the house breaker and the 20 A fuse. Bench testing of inrush and trip timing is still outstanding.
## Verification

KiCad 10.0.4 checks

| Board | ERC errors / warnings | DRC errors / warnings | Unrouted | Schematic parity issues |
| --- | ---: | ---: | ---: | ---: |
| AC | 0 / 0 | 0 / 0 | 0 | 0 |
| MCU (USB) | 0 / 0 | 0 / 146 | 430 | 0 |

The MCU's 146 warnings concern footprint-library comparison. Its baseline had 149 footprint warnings and 426 unrouted connections before C59 and C60 were added (now 430). The two UART signals and CF1 are routed. Both boards have zero bottom-side footprints. The AC board net classes and isolation rules remain active.

The six 1920 × 1080 PNGs are in `C:\farm\jobs\n1\dhsd-acnomcu-renders`. Each board has separate top, bottom and isometric views.
