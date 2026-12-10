# Dual-Host SD v3 MCU placement review

Project `hardware/v3/mcu-board` on `v3-mcu-compact`. Baseline SD board `fbd438d`. The paired AC worktree is `C:\farm\dhsd-v3-ac`, branch `v3-ac-compact`, with inlet and outlet corrections in commit `a002106`.

## Placement and verification

- The four-layer SD board now has a **70.00 × 88.00 mm** rectangular outline, measured at the Edge.Cuts centerlines. All 116 footprints changed position, rotation or side. The previous stepped outline spanned 77.70 × 62.95 mm.
- Removed **1,902 traces, 444 routing vias and 2 copper zones**. The MCU PCB contains **0 traces, 0 routing vias and 0 zones**. The microSD footprint has two 1.00 mm non-plated locating holes. Existing through-hole component lands remain.
- The U2 switch pad to L1 input is **2.10 mm** center to center. The U1 supply caps are **1.72–2.46 mm** away on the same side. The 46 resistors were placed near the pins they serve. The longest measured placement distance is **3.78 mm**, R33 pad 1 to U7 pin 12.
- J3 is a TE **1-1734248-5** vertical ZIF connector with **15 contacts at 1.00 mm pitch**, for **0.30 mm** FFC/FPC. The ribbon inserts **90° to the PCB**. The connector height is **5.50 mm**. CSI pins 1–15 retain their schematic assignment. The two grounded shell tabs from the previous connector were removed from the symbol. Check the ribbon contact side and pin 1 with the intended camera cable. [TE drawing and product data](https://www.te.com/en/product-1-1734248-5.html), [LCSC C2922285](https://www.lcsc.com/product-detail/C2922285.html)
- The servo J6 and GPIO J7 are right-angle headers with their mating pins facing the top edge. Their pad rows are **3.25 mm** inboard. The modeled pin tips extend **6.79 mm** past the edge. The UART J8 also faces out of the top edge. The JBL microSD socket U3 faces out of the right edge and its mouth projects **0.45 mm** past it. Its insert and eject corridor is clear in the PCB outline. [XFCN right-angle header drawing](https://datasheet.lcsc.com/datasheet/pdf/418fb7dbe1bfff0e78d149a4b979b328.pdf?productCode=C492412), [JBL mechanical drawing](https://atta.szlcsc.com/upload/public/pdf/source/20250725/97DC06E3A079DB482AEC3E72A2BC04C7.pdf)

| KiCad 10.0.4 check | Errors | Warnings | Unconnected | Schematic parity issues |
|---|---:|---:|---:|---:|
| MCU ERC, all severities | 0 | 0 | — | — |
| MCU placement DRC | 0 | 0 | 351 | 0 |
| AC ERC, all severities | 0 | 0 | — | — |
| AC DRC, refilled and saved zones | 0 | 0 | 0 | 0 |

The 351 MCU unrouted connections are expected for placement review. Approve placement before routing.

## Capacitor distances

Distances are Euclidean X/Y measurements from capacitor pad 1 to the named pin or ball, in millimetres. The back-side eMMC capacitors sit directly under the selected balls. Their eventual power and return paths include layer transitions through the 1.60 mm PCB. The previous and revised values use the same target pin. C20 is 0.09 mm farther from its crystal land in the new layout. The other 35 distances decreased.

| Capacitor | Target | Net | Side | Previous mm | Revised mm |
|---|---|---|---|---:|---:|
| C1 | U2.1 | +5V | Front | 4.53 | 1.77 |
| C2 | L1.2 | +3V3 | Front | 3.87 | 2.54 |
| C3 | J1.2 | +12V | Back | 8.17 | 1.79 |
| C4 | J1.3 | +5V | Back | 28.67 | 1.80 |
| C5 | U8.5 | +5V | Front | 21.18 | 1.66 |
| C6 | L1.2 | +3V3 | Front | 9.99 | 1.67 |
| C7 | U1.74 | +3V3 | Front | 38.29 | 2.46 |
| C8 | U1.75 | +3V3 | Front | 32.41 | 1.80 |
| C9 | U1.76 | +3V3 | Front | 21.52 | 1.72 |
| C10 | U1.51 | LDO_VO1 | Front | 17.51 | 1.83 |
| C11 | U1.52 | LDO_VO2 | Front | 20.48 | 2.23 |
| C12 | U1.53 | LDO_VO3 | Front | 23.66 | 2.94 |
| C13 | U1.54 | LDO_VO4 | Front | 26.97 | 2.80 |
| C14 | U1.1 | ESP_EN | Front | 51.54 | 1.80 |
| C15 | LED3.4 | +5V | Front | 43.08 | 1.45 |
| C16 | LED4.4 | +5V | Front | 48.90 | 1.34 |
| C17 | LED5.4 | +5V | Front | 54.91 | 1.34 |
| C18 | LED6.4 | +5V | Front | 57.13 | 1.34 |
| C19 | J6.2 | +5V | Back | 14.46 | 1.65 |
| C20 | Y1.1 | XTAL_IN | Front | 1.46 | 1.55 |
| C21 | Y1.3 | XTAL_OUT | Front | 2.15 | 1.47 |
| C22 | U7.32 | PHY_RST | Front | 47.78 | 2.20 |
| C23 | U7.13 | +3V3 | Front | 49.52 | 1.25 |
| C24 | U7.31 | +3V3 | Front | 53.94 | 1.82 |
| C25 | U7.28 | REGOUT | Front | 43.12 | 1.90 |
| C26 | U7.28 | REGOUT | Front | 47.31 | 1.26 |
| C27 | J2.4 | +3V3 | Back | 57.42 | 1.28 |
| C28 | U6.P3 | +3V3 | Back | 11.06 | 0.06 |
| C29 | U6.P5 | +3V3 | Back | 7.79 | 0.09 |
| C30 | U6.C6 | +3V3 | Back | 4.33 | 0.15 |
| C31 | U6.J10 | +3V3 | Back | 2.95 | 0.06 |
| C32 | U6.C2 | EMMC_VDDI | Back | 10.15 | 0.09 |
| C33 | U5.10 | +5V | Front | 3.83 | 1.43 |
| C34 | U5.9 | GL_VDD | Front | 36.94 | 1.18 |
| C35 | U4.5 | +3V3 | Front | 24.15 | 1.52 |
| C36 | U3.4 | VDD_REAL | Front | 44.52 | 1.92 |

## Mating geometry

Source boards `C:\farm\dhsd-v3-ac\hardware\v3\ac-board\ac-board.kicad_pcb` and `C:\farm\dhsd-v3-mcu\hardware\v3\mcu-board\mcu-board.kicad_pcb`. Coordinates below are nominal millimetres. The assembly places MCU origin at **(133.00, 0.00)** in the AC board frame with both boards component-side up.

| Datum | AC | MCU in assembly coordinates | Residual |
|---|---:|---:|---:|
| Mating edge X | 133.00 | 133.00 | 0.00 mm |
| Mating edge length | 88.00 | 88.00 | 0.00 mm |
| Top and bottom Y | 0.00, 88.00 | 0.00, 88.00 | 0.00 mm each |
| BMI contact-axis Y | 66.00 | 66.00 | 0.00 mm |
| Y at contacts 1–5 and 6–10 | 72.00, 69.00, 66.00, 63.00, 60.00 | Same | 0.00 mm per contact |

The projected PCB outline is **203.00 × 88.00 mm**. AC J3 pin 1 is at (127.41, 72.00). MCU J1 pin 1 is at (148.19, 72.00) in the assembly. The solder tails are **20.78 mm** apart along X for pins 1–5 and **26.78 mm** for pins 6–10. These separations are the two mirrored tail rows. The body datums at **X = 120.96 mm** and **X = 145.36 mm** span Molex's **24.40 mm** fully mated dimension, so the nominal X mating-depth error is **0.00 mm**. The resulting MCU setback is **15.19 mm** from edge to pin 1, **0.82 mm** more than the original footprint edge marker. Check full seating and the board edges with physical connectors before committing to enclosure dimensions. [Molex mated drawing, section 8.2](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/443/44300/PS-44300-001-001.pdf#page=22)

## AC connector checks

- **J2 printer outlet.** v2.1 schematic and PCB exports at commit `9d2a8ce` identify P1 as `PC1 FOOTPRINT`. Its line-to-neutral centers are **12.70 mm** apart, the PE row offset is **7.30 mm**, and the three plated drills are **4.00 mm** with **6.00 mm** copper lands. The outlines are **24.50 × 24.50 mm** and **27.00 × 27.00 mm**. The v2.1 supplier field C146243 points to a straight 2.54 mm signal header, so the original installed outlet's exact ordering number still needs a physical sample. The earlier v2 `DB-F-M` C2885804 was a slotted footprint with **8.50 mm** blade spacing and **7.95 mm** PE row offset. The Qualtek **739W-X2/32** NEMA 5-15R candidate matches the v2.1 drill pattern and envelope. Corrected v3 J2 from an **11.90 mm** PE offset to **7.30 mm**, used **6.00 mm** round lands and adjusted the existing PE connection. J2 remains **15 A, 125 VAC**. [Qualtek drawing](https://www.qualtekusa.com/images/AC_Receptacles/pdfs/739wx232.pdf), [EasyEDA pad format](https://docs.easyeda.com/en/DocumentFormat/3-EasyEDA-PCB-File-Format/), [v2.1 placeholder listing](https://www.lcsc.com/product-detail/C146243.html)
- **J1 mains inlet.** The previous RT-C14B-A00-13-R is cataloged as a panel-mount C14 with a fuse holder, while the PCB footprint was patterned on a different right-angle part. J1 now calls out the v2.1 **Legion RT-C14-B20B-JJ (C19190834)**, a standard IEC 60320 C14 right-angle PCB inlet for a C13 cord. It has **7.00 mm** inline pitch, three **2.00 mm** electrical drills and two **3.20 mm** locating holes at **15.00 mm** spacing. J1 is rated **15 A UL/cUL** and **10 A VDE** per the manufacturer. The board remains a **120 VAC** design. [LCSC right-angle C14 listing](https://www.lcsc.com/product-detail/C19190834.html), [Legion drawing](https://atta.szlcsc.com/upload/public/pdf/source/20231110/74D7F96B63247F0701E9233320C7B445.pdf)

## Sourcing

The [reference-level MCU BOM](hardware/v3/mcu-board/BOM.csv) lists all 116 fitted items. **114 references** have LCSC codes across **39 unique catalog entries**. The exceptions and stock risks are below.

| Item | LCSC finding | Closest catalog option |
|---|---|---|
| MCU J1 Molex 44428-1005 | Exact LCSC listing unconfirmed. This part is required by the approved AC mating connector. | [43045-1001, C277588](https://www.lcsc.com/product-detail/C277588.html), a 10-contact 3 mm right-angle Micro-Fit cable header. A change to this header requires a redesigned mate and new mechanical review. |
| MCU U1 Waveshare ESP32-P4-Core | Exact castellated module listing unconfirmed. | [ESP32-P4NRW32X, C54540373](https://www.lcsc.com/product-detail/C54540373.html), the underlying SoC in QFN-104. It requires a module-level redesign including flash and passives. |
| MCU U6 Kioxia THGBMJG6C1LBAIL, C524518 | Exact LCSC code exists. Availability differs between catalog views. | [Kioxia THGBMUG6C1LBAIL, C7509349](https://www.lcsc.com/product-detail/C7509349.html), 8 GB eMMC 5.1 in the same BGA-153 size. Confirm the detailed ball map before substitution. |
| AC J2 Qualtek 739W-X2/32, C17510166 | LCSC showed zero stock. | [TE 213598-1, C17659363](https://datasheet.lcsc.com/lcsc/2504101957_TE-Connectivity-213598-1_C17659363.pdf), a 15 A board-mounted outlet with a larger 31.12 mm body. It requires a new mechanical review. |
| AC J3 Molex 44764-1003 | LCSC's comparison listed zero stock for the exact gold-plated receptacle. | [44764-1002, C19794226](https://www.lcsc.com/product-detail/C19794226.html), same BMI family with different gold thickness. The approved AC connector remains specified. |
| Separate 110 mm printer flex PCB | Custom PCB built from the v2.1 fabrication files. | A stock FFC is a different assembly and cannot replace the printer-end SD-card contact shape. |

## 3D renders

| View | File |
|---|---|
| MCU top | `C:\Users\Krish\botxfer\dhsd-mcu-v2\mcu-top.png` |
| MCU bottom | `C:\Users\Krish\botxfer\dhsd-mcu-v2\mcu-bottom.png` |
| AC top | `C:\Users\Krish\botxfer\dhsd-mcu-v2\ac-top.png` |
| AC bottom | `C:\Users\Krish\botxfer\dhsd-mcu-v2\ac-bottom.png` |
| Mated pair, AC left and MCU right | `C:\Users\Krish\botxfer\dhsd-mcu-v2\mated-pair.png` |

The mated render uses a 0.10 mm visual seam so both boards remain distinct in KiCad's render. The reported mating offsets come from the source PCB coordinates. The preview uses simplified housings for parts without full 3D models, including the BMI pair, the mains connectors, the RJ45 and the controller module. Physical checks remain for the actual v2.1 outlet, the new C14 locating bosses, the camera ribbon orientation, the microSD eject stroke, the enclosure and full BMI engagement. The AC board's earlier thermal and printer-inrush tests remain open.
