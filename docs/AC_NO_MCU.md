# Dual-Host SD v3 AC board without a mains MCU

This revision is for 120 V, 60 Hz North American service. The 133 × 88 mm AC board mates flush to the 70 × 88 mm MCU board along their 88 mm edges. The right-angle 10-pin Molex Micro-Fit BMI 44764-1003 female receptacle at right-edge AC J3 directly mates with the 44428-1005 male header at left-edge MCU J1. Pins 1–9 are active, with SELV returns on 1, 8 and 9, and pin 10 is reserved and open. AC USB-C J4 faces outward along the bottom edge. Both boards have zero bottom-side components.

## Metering and host interface

The existing U7 CA-IS3742CLW provides two channels in each direction and defaults its outputs low on input-side loss. The wide SOIC is rated 5 kV RMS for one minute. The PCB enforces 6.0 mm mains-to-SELV clearance and creepage and retains both 2.0 mm isolation slots. PS2 HLK-2M05 and U1 ME6211 supply the existing mains-referenced 5 V and 3.3 V rails. PS1 supplies the separate SELV rails. [Isolator datasheet](https://www.lcsc.com/datasheet/C41784140.pdf)

The link carries SELV only. Pin 2 carries fused 12 V. Pin 3 carries current-limited 5 V. The isolated signals are assigned below.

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

## Sourcing and assembly

Source the Qualtek 745W-15/08 C20 inlet, the low-profile TO-220 heatsink for Q1, and both Molex connectors off-LCSC. Source the HCTL DB-F-M NEMA 5-15R outlet separately as hand-wired panel hardware. C2885804 is its LCSC catalog reference. See the AC BOM for the other hand-soldered parts and mounting hardware.

The stocks below are the LCSC and JLCPCB catalog counts recorded on December 12, 2026. All listed ICs and passives have an SMT assembly listing. J1 and J2 use enclosure-mounted terminals with a hand-wired harness to the PCB lands. The connector catalogs do not establish automated assembly for that harness.

| Board / references | Previous part / LCSC | Replacement / LCSC | LCSC / JLCPCB stock | Fit and assembly |
| --- | --- | --- | ---: | --- |
| AC J1 | HCTL DB-14-F1 / C3012023 | Qualtek 745W-15/08 / no LCSC code | Off-LCSC | 20 A, 250 V C20 panel inlet. Existing L/PE/N PCB terminations over a 14 AWG harness. Use a 14 AWG C19 power cord. The fused 10 A C14 class is too small for the H2D/H2C load. |
| AC J2 | Qualtek 739W-X2/32 | HCTL DB-F-M / [C2885804](https://www.lcsc.com/product-detail/C2885804.html) | Off-LCSC assembly procurement | 15 A, 125 V NEMA 5-15R panel outlet with hand-wired L/N/PE terminations. |
| AC L2 | DMBJ CXP0530-2R2M-AG / C7461347 | Sumida 0530CDMCCDS-2R2MC / [C596466](https://www.lcsc.com/product-detail/C596466.html) | 1,584 / 1,772 | Extended SMT. 2.2 µH ±20%, 29 mΩ maximum, 5.8 A temperature-rise rating and 9 A typical saturation. Land pattern follows the Sumida drawing. |
| MCU U6 | Kioxia THGBMJG6C1LBAIL / C524518 | Samsung KLM8G1GETF-B041 / [C499918](https://www.lcsc.com/product-detail/C499918.html) | 479 / 592 | Extended SMT. 8 GB eMMC 5.1, 153-ball FBGA, 0.50 mm pitch and matching connected power and data balls. |
| MCU J3 | Amphenol SFW15R-2STE1LF / C3167933 | TE 1-84953-5 / [C5164008](https://www.lcsc.com/product-detail/C5164008.html) | 45 / 45 | Extended SMT. 15-position, 1.00 mm pitch, 0.30 mm FFC and top contacts. 1 A per contact. The housing is wider and rated −40 to +85 °C. |
| MCU R58 | FH RC-02K4642FT / C48971910 | UNI-ROYAL CQ03WAF4642T5E / [C50670247](https://www.lcsc.com/product-detail/C50670247.html) | 4,000 / 4,018 | Extended SMT. Single 46.4 kΩ, 1% resistor. Uses a 0603 land pattern. R59 remains the stocked 0.1% part. |
| AC U12 and MCU U12 | ST USBLC6-2SC6 / C7519 | UMW USBLC6-2SC6 / [C2687116](https://www.lcsc.com/product-detail/C2687116.html) | 137,300 / 137,600 | Extended SMT. Pin-compatible SOT-23-6 rail-steering array, 6 V breakdown and lower capacitance. UMW characterizes leakage at 5.0 V. |

The MCU camera socket retains bottom-edge cable entry and top contacts. Its placement shifts 1.05 mm right and 1.30 mm toward the board edge for the new body and solder tabs. J11 shifts 1.95 mm right along the same edge to clear the wider J3. The 0603 R58 shifts 0.50 mm for courtyard clearance. The AC J1/J2 panel hardware sits outside the PCB assembly shown in the renders. [Inlet drawing](https://datasheet.lcsc.com/datasheet/pdf/a6149325af62ad8a4727fdf1938c7a2b.pdf) · [Outlet drawing](https://datasheet.lcsc.com/datasheet/pdf/734fbe1355080c34870dc6d2430a43d6.pdf) · [Sumida drawing](https://products.sumida.com/products/pdf/0530CDMCCDS.pdf) · [Camera drawing and ratings](https://www.te.com/en/product-1-84953-5.html)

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
| AC J3 / MCU J1 | Molex 44764-1003 / 44428-1005 | Off-LCSC | | Source separately and hand-solder through-hole |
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
- Q1 BTA24-600BWRG, 25 A, insulated tab, dissipates an estimated 13.6 W at 13.75 A. The earlier 2.6 K/W sizing used the vertical Boyd/Aavid 530002B02500G. This placement restores the compact reference’s 32 × 18 mm low-profile envelope and formed TO-220 model, with the tab down. Production heatsink selection, enclosure fit and thermal performance remain open.
- J1 C20 20 A inlet with 14 AWG harness and cord. J2 outlet stays 15 A NEMA 5-15R.
- The 120 V AC board is at placement review. After approval, route the fuse, relay, triac and outlet load path, including high-current line and neutral, at 5.0 mm on 2 oz copper, 25% wider than 4.0 mm. Retain the ≥6 mm mains-to-SELV isolation barrier and slots.
- Loads between about 15 and 17 A RMS are left to the house breaker and the 20 A fuse. Bench testing of inrush and trip timing is still outstanding.

## Direct-mate coordinate check

The AC right edge and MCU left edge share assembly X = 133.00 mm. Both PCB origins are at their top-left corners. Use the AC coordinates as drawn and translate MCU coordinates by (+133.00, 0.00) mm with both boards component-side up. J3 is at (127.41, 72.00) mm and +90°. J1 is at (15.19, 72.00) mm and −90°. Both land patterns have two rows spaced 3.00 mm in X and five stations spaced 3.00 mm in Y. The two rows mirror across the seam and connect by contact number.

The fully mated rear-housing datums are at assembly X = 120.96 and 145.36 mm, 24.40 mm apart. The connector centerlines are both Y = 66.00 mm. The 88.00 mm PCB edges, pad stations and connector centerlines have a nominal Y offset of 0.00 mm. [Molex receptacle drawing](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/447/44764/447640602_sd.pdf) · [Molex header product page](https://www.molex.com/en-us/products/part-detail/444281005) · [Molex mated drawing, section 8.2](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/443/44300/PS-44300-001-001.pdf#page=22)

| Contact | AC J3 PCB (X, Y) mm | MCU J1 PCB (X, Y) mm | MCU assembly X mm | ΔY mm | AC net | MCU net |
| ---: | --- | --- | ---: | ---: | --- | --- |
| 1 | (127.41, 72.00) | (15.19, 72.00) | 148.19 | 0.00 | `/GND_SELV` | `GND` |
| 2 | (127.41, 69.00) | (15.19, 69.00) | 148.19 | 0.00 | `/+12V_FUSED` | `+12V` |
| 3 | (127.41, 66.00) | (15.19, 66.00) | 148.19 | 0.00 | `/+5V_MCU` | `AC_5V_IN` |
| 4 | (127.41, 63.00) | (15.19, 63.00) | 148.19 | 0.00 | `/UART_AC_TX` | `/AC_UART_RX` |
| 5 | (127.41, 60.00) | (15.19, 60.00) | 148.19 | 0.00 | `/UART_AC_RX` | `/AC_UART_TX` |
| 6 | (124.41, 72.00) | (18.19, 72.00) | 151.19 | 0.00 | `/OUTLET_REQ` | `LINK_REQ_J` |
| 7 | (124.41, 69.00) | (18.19, 69.00) | 151.19 | 0.00 | `/AC_CF1` | `/AC_CF1` |
| 8 | (124.41, 66.00) | (18.19, 66.00) | 151.19 | 0.00 | `/GND_SELV` | `GND` |
| 9 | (124.41, 63.00) | (18.19, 63.00) | 151.19 | 0.00 | `/GND_SELV` | `GND` |
| 10 | (124.41, 60.00) | (18.19, 60.00) | 151.19 | 0.00 | NC (reserved) | NC (reserved) |

Pin 8 is now a third SELV return on both schematics and PCBs. It requires a connection in each board’s routing pass. Pin 10 is physically present and electrically open in both schematics.

## Placement verification

KiCad 10.0.4 reported AC ERC **0 errors and 0 warnings**. AC DRC reported **248 total errors**, all unconnected items, and **0 warnings**. The placement, courtyard, clearance, creepage, board-edge, silkscreen and footprint checks reported zero violations. Schematic parity reported zero issues. The AC PCB contains zero tracks, vias or zones. The AC and MCU PCBs have zero bottom-side footprints.

H1–H4 are at (5.00, 5.00), (128.00, 5.00), (5.00, 83.00) and (128.00, 83.00) mm. Their Ø3.2 mm bores have 3.40 mm of nominal clearance to the nearest board edges. The two isolation slots span X = 90.50–92.50 mm at Y = 36.00–50.00 and 66.00–82.00 mm. Bottom-edge J4 and its CC, ESD and bypass cluster clear H4 and its courtyard. U7 pin 10 at (96.15, 61.175) mm is 1.92 mm center-to-center from C36 pad 1 at (98.07, 61.175) mm.

The bypass placement audit covered the LDO (C2/C3/C14), BL0942 (C9/C10), INA181 and trip logic (C7/C11?C13/C16?C18), both isolator domains (C30/C31/C36), the buck stages (C20?C26/C32/C33/C35), the load switches (C24/C27/C28/C34/C37) and the USB ESD array (C38). The buck output capacitors sit on the output side of their inductors. The 3D views use the compact reference models for J3 and Q1/HS1 and show land patterns where component models are unavailable.
