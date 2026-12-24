# Final electrical review · 24 December 2026

**Hold fabrication and mains use.** All three routed designs pass the configured electrical, connectivity and schematic parity checks. The highest printer load has **not** been demonstrated safe. No hardware was energized or tested. This is a design review for 120 V, 60 Hz North American service only. Do not connect the AC assembly to 220–240 V.

| Assembly | Verdict | Release blockers |
|---|---|---|
| AC | Hold for safety review | Qualify the external fuse and harness, Q1 lead form and thermal solution, protective earth, surge and fault response, insulation and actual printer inrush. Keep J4 out of service pending source control review. |
| SD MCU | Routed review candidate | Confirm filled and capped vias, stackup and signal integrity, printer flex orientation and exclusive card power. Bench test from isolated low voltage. |
| USB MCU | Routed review candidate | Same fabrication and signal integrity checks. Verify host handoff in both directions, current limiting, VBUS discharge and absence of backfeed. |

Use the [AC project](hardware/v3/ac-board/ac-board.kicad_pro) with **one** of the [SD](hardware/v3/mcu-sd/mcu-board.kicad_pro) or [USB](hardware/v3/mcu-board/mcu-board.kicad_pro) projects. The historical placement renders, earlier results and generator scripts predate this routing pass. Do not regenerate over these files.

## Inventory and repeatable checks

The checkout's original remote referred to the earlier repository. The source for this branch is [dual-host-sd-v3](https://github.com/krxshp/dual-host-sd-v3), fetched as `v3-repo`. Base `ac-no-mcu` at `7def62f` supplies the controller-free AC design and the newer USB board. The USB branch copy lacked the complete isolated link and used the previous memory choice. The SD project from `sd-mcu-dumb-ac` at `1bb46b4` now lives in `mcu-sd` so the two identically named projects can coexist. Inspected `usb-mcu` at `0797cc8`. The two other branch tips were left unchanged.

Paths below are relative to `hardware/v3/`. Each paired stem means both `.kicad_sch` and `.kicad_pcb`. Counts are errors / warnings. Every baseline DRC error was an unconnected item. Parity was zero on every PCB. The other AC snapshots are historical alternatives, excluded from the active assembly.

| Before changes | Source stem | ERC | DRC | Opens |
|---|---|---:|---:|---:|
| ac-no-mcu · AC | ac-board/ac-board | 0 / 0 | 248 / 0 | 248 |
| ac-no-mcu · USB | mcu-board/mcu-board | 0 / 0 | 431 / 146 | 431 |
| sd-mcu-dumb-ac · SD | mcu-board/mcu-board | 0 / 0 | 376 / 121 | 376 |
| sd-mcu-dumb-ac · alternate AC | ac-board/ac-board | 0 / 0 | 0 / 0 | 0 |
| usb-mcu · USB | mcu-board/mcu-board | 0 / 0 | 426 / 149 | 426 |
| usb-mcu · alternate AC | ac-board/ac-board | 0 / 0 | 0 / 0 | 0 |
| usb-mcu · schematic study | mcu-usb/mcu-usb.kicad_sch | 0 / 0 | no PCB | — |

The last ERC included the four hierarchical sheets `mcu-usb/eth_emmc.kicad_sch`, `mcu_io.kicad_sch`, `power_link.kicad_sch` and `usb_share.kicad_sch`. The JSON report lists the root and all four child paths.

| Final stem | ERC | DRC | Opens | Parity | Front / back footprints | Visible ref/value fields on silk |
|---|---:|---:|---:|---:|---:|---:|
| ac-board/ac-board | 0 / 0 | 0 / 0 | 0 | 0 | 112 / 0 | 0 |
| mcu-sd/mcu-board | 0 / 0 | 0 / 125 | 0 | 0 | 132 / 0 | 0 |
| mcu-board/mcu-board | 0 / 0 | 0 / 148 | 0 | 0 | 162 / 0 | 0 |

KiCad CLI 10.0.4 ran `sch erc --format json --severity-all` and `pcb drc --format json --severity-all --refill-zones --schematic-parity` with each root and a separate output file. Saved filled zones with `--save-board` and repeated checks without saving. No new DRC exclusions or severity downgrades. All **273** remaining warnings are `lib_footprint_mismatch`. An independent comparison to installed KiCad 10 and project libraries found matching pad numbers, local positions to 1 µm, sizes, drills, shapes and rotations modulo 180°. Library graphics, paste, mask, 3D and other attributes still warrant review. Avoid a bulk footprint refresh that restores unwanted silk.

Run `python hardware/v3/check_boards.py` with KiCad 10's Python bindings and CLI available. It checks the three active pairs, BOM references, values and footprint IDs, sides, silk fields, connector coordinates and pin nets, load-track widths, MCU USB pins and transformer connections. The script prints the library warnings and fails on other findings. The stock and surface-distance checks below are separate.

## Electrical change log

File keys use the project stems above. **S** means the schematic, **P** the PCB and **B** the adjacent BOM.csv. The [combined BOM](hardware/v3/docs/dual-host-sd-v3-bom.csv) includes a board column because the same reference can have different functions.

| Board and files | References and nets | Change and reason |
|---|---|---|
| AC P, local outlet footprint | J1, J2, PE, AC_N, OUTLET_N, AC_L_IN, OUTLET_L | Repositioned inlet lands and offset J2.3 for PE spacing. Routed dedicated unfused, unswitched PE. Finished line and neutral load tracks with 5 mm copper and local pad transitions. |
| AC S/P/B, Fuse_Class_CC_Harness_P8mm | F1, AC_L_IN → AC_L_FUSED | Replaced the 20 A 2410 fuse rated for only 50 A AC interruption. F1 now represents two Ø2.2 mm top-entry wire holes 8 mm apart to a separately mounted rejection holder and 15 A Class CC fuse. This changes enclosure wiring. Never bridge these pads. |
| AC P | RV1, C1, PS1, PS2, AC_L_FUSED and AC_N | Moved the MOV and X2 capacitor into the fused input routing. Both supplies take fused line before the outlet switch. |
| AC S/P, local symbol, relay footprint and project | K1.1/.3, AC_L_FUSED → AC_L_RELAY | Replaced the Form C symbol and removed the nonexistent NC hole, marker and net class entry. Used the six-hole 16 A Form A pattern with doubled contact lands, Ø2.4 mm on Ø1.3 mm holes. |
| AC S/P/B, local TO-220 footprint | Q1, HS1, U3, R9/R10/R14, OUTLET_L, TRIAC_GATE, OPTO_MT2 | Shifted Q1/HS1 and staggered A2 by 4.50 mm for open-switch separation. Updated courtyard and lead graphics and removed the inaccurate inline model. Corrected the supplier to ST C83957. Routed gate return to MT1. |
| AC S/P/B, ac-board.kicad_dru | R2–R6, AC_L_FUSED to BL_VP | Changed R2 from 1206 to 2512 470 kΩ C2758872 and removed the local spacing exception. Moved the divider chain. Added creepage and clearance checks across the switched phases and between PE and live logic. |
| AC P | R1, NT1, R7/R8, R16/R18, U4/U5, BL_IP/IN, OC_SHUNT_P/N | Moved meter input resistors to the shunt end, routed independent sense branches and retained the single AC_N to GND_MAINS tie. Added separate live and SELV ground pours. |
| AC P | K1, Q2, D1, RELAY_COIL_LO, U14–U17 | Routed the latch, reset, coil and optocoupler controls. Moved D1 near the switch. Corrected S/P voltage, link and switching annotations. Hid remaining silk fields. |
| AC S/P/B | U10/U11, R30/R31, ISET_MCU, ISET_USBC, R28/R29, J4 CC1/2 | Replaced two 4.7 kΩ limits with 5.1 kΩ and 12 kΩ. Changed both 22 kΩ source pulls to 56 kΩ to remove the 1.5 A advertisement. Moved them to the matching CC pads. |
| Both MCU P | U1, U2, U6, U7, U13, J1–J3, J9 and peripherals | Routed remaining nets with inner GND and +3V3 planes. Ran CSI pairs together with equal via counts. Set via filling and capping. Rotated U7 toward J2 and moved Y1, C20–C27 and R27–R36 around the PHY. |
| Both MCU S/P/B and symbols/dhsd.kicad_sym | U7, J2.4/.5/.8, C61/C62, ETH_TCT, ETH_RCT, GND | Removed 3.3 V from both primary center taps, gave each its own 100 nF return and corrected the mislabeled chassis-return pin 8 to GND. Selected IC Plus C703537 in place of the WIZnet catalog entry. |
| SD S/P, symbols/dhsd.kicad_sym | J1.8, U1.35/.36, U5, USB_DM/DP | Grounded the former spare return. Moved the GL823K path from module pads 56/39 to the dedicated HS PHY, freeing GPIO26/27. Repositioned R45/R46, U11 and C35 for a short flow-through ESD path. |
| SD S/P/B | U9/U10, R58/R59, EN_READER, EN_PRINTER | Added 100 kΩ pulldowns to hold both card supplies off while the MCU pins float. |
| USB S/P/B | U14, J10, USB_STICK_DM/DP | Replaced zero-stock C97502 with C94934, the same TI DRT-3 protection device used at U17. Routed printer and stick differential runs together through the ESD pads. |
| USB B | C59/C60, USB_AC_5V_LIMITED and USB_PRINTER_5V_LIMITED | Restored missing 1 µF C15849 output bypass entries for U15/U18. |

## Direct-mate verification

Compared pad numbers, actual copper net names and positions on all three PCBs. Mating faces are [Molex 44764-1003](https://www.molex.com/en-us/products/part-detail/0447641003) at AC J3 and [44428-1005](https://www.molex.com/en-us/products/part-detail/444281005) at MCU J1. Boards sit component-side up. AC right edge X = 133 mm meets the MCU left edge. The two rows are at AC X = 127.41/124.41 and MCU local X = 15.19/18.19 mm. Both 88 mm edges share Y = 66 mm connector centerlines. Every pin has zero nominal Y offset. See the [drawing references and datums](docs/AC_NO_MCU.md#direct-mate-coordinate-check). Fit, keying and housing tolerance require physical samples.

| Pin | Y mm | AC J3 | SD J1 | USB J1 | Function |
|---:|---:|---|---|---|---|
| 1 | 72 | GND_SELV | GND | GND | Return |
| 2 | 69 | +12V_FUSED | +12V | +12V | F2 to J5 fan |
| 3 | 66 | +5V_MCU | AC_5V_IN | AC_5V_IN | U10 to U13 input 1 |
| 4 | 63 | UART_AC_TX | AC_UART_RX | AC_UART_RX | U7 3→14 to U1.12 GPIO10 |
| 5 | 60 | UART_AC_RX | AC_UART_TX | AC_UART_TX | U1.13 GPIO11 to U7 12→5 |
| 6 | 72 | OUTLET_REQ | LINK_REQ_J | LINK_REQ_J | U1.11 GPIO9 via R6 1 kΩ to U7 11→6, R37 10 kΩ down |
| 7 | 69 | AC_CF1 | AC_CF1 | AC_CF1 | U7 4→13 to U1.19 GPIO23 |
| 8 | 66 | GND_SELV | GND | GND | Return |
| 9 | 63 | GND_SELV | GND | GND | Return |
| 10 | 60 | NC | NC | NC | Contact present and electrically open |

No mains, neutral, PE or raw shunt signals cross the mate. J4 is the outward-facing AC power output at the lower edge, centered at X = 111 mm. MCU J9 faces right for programming. Mate only when de-energized.

## Printer load and AC protection

Published maximum real power comes from the electrical requirements tables in the [H2D manual, PDF page 35](https://cdn1.bambulab.com/documentation/h2d/en/H2D_Laser_Full_Combo_20250305.pdf#page=35) and [H2C manual, PDF page 41](https://csm.bblcdn.com/hub/eca403f48aee405393afc97adbbf6422.pdf#page=41). The 220 V figures are for comparison only. The manuals specify 100–120 V for the low-voltage version. The 126 V column is a stress calculation outside that stated range.

| Printer | Maximum at 110 V | P/V at 110 V | 120 V estimate | 126 V stress | Maximum at 220 V |
|---|---:|---:|---:|---:|---:|
| H2D | 1,320 W | 12.00 A | 13.09 A | 13.75 A | 2,200 W |
| H2C | 1,250 W | 11.36 A | 12.40 A | 13.02 A | 1,800 W |

The estimate assumes constant heater resistance, I = P₁₁₀ × V / 110². P/V assumes unity power factor. Neither calculation bounds rectifier surge, heater cold resistance, accessories, waveform crest factor or true RMS current. The inlet and fuse also feed PS1 and PS2. A **15 A outlet leaves only 1.25 A** above the H2D stress estimate. No measured inrush, allowable continuous-duty envelope or fault-current study was available. Do not claim a 15 A continuous product rating.

| Path | Assessment |
|---|---|
| J1.1 → F1 → K1 → Q1 → J2.1 | [Qualtek C20 745W-15/08](https://www.qualtekusa.com/images/AC_Receptacles/pdfs/745w1508.pdf) has a 20 A North American rating. [HCTL DB-F-M](https://www.lcsc.com/product-detail/C2885804.html) is a 15 A 125 V outlet. Both are panel parts. Use rated cord, terminations, strain relief and 14 AWG harness subject to assembly approval. Verify strip length, strand containment and conductor fit. |
| F1 and surge | [Eaton LP-CC-15](https://www.eaton.com/us/en-us/skuPage.LP-CC-15.html) is a time-delay 15 A 600 VAC Class CC fuse with 200 kA AC interrupt rating. Procure a compatible enclosed rejection holder separately. Check time-current curves and let-through against available fault current, conductors, MOV and triac. The fuse rating alone gives no assembly fault rating. RV1 07D241K 150 VAC and [C1 100 nF X2](https://www.lcsc.com/product-detail/C2901341.html) span fused L–N. No dedicated MOV thermal disconnect is fitted. Resolve slow overheating, abnormal overvoltage and end-of-life containment before release. |
| K1 and driver | [Hongfa HF115F data and 5 mm Form A drawing](https://datasheet.lcsc.com/datasheet/pdf/da3b83cba02ecf13dff7e1da91409df7.pdf#page=4) give 16 A resistive at 250 VAC and a 62 Ω nominal 5 V coil, about 81 mA. Q2 AO3400A sinks the coil through its drain. D1 cathode goes to +5V_MAINS, anode to RELAY_COIL_LO. Check clamped release delay, inrush make/break rating and welded-contact behavior. |
| Q1 and drive | [ST BTA24-600BWRG](https://www.st.com/resource/en/datasheet/btb24.pdf) is a 25 A, 600 V insulated-tab triac under specified case cooling. U3 MOC3063 drives through R9 ∥ R10 = 165 Ω. R14 returns gate to MT1. R11 ∥ R40 gives roughly 12 mA LED drive at 3.3 V and 1.3 V forward drop. Validate zero-cross triggering, resistor pulse stress, commutation and dv/dt. The relay and triac share one enable. |
| Thermal hold | The existing loss estimate is about 13.6 W at 13.75 A. Even at that estimate a 40 °C ambient and 125 °C junction ceiling permit only 6.25 K/W **total** junction-to-air before margin. Subtract junction-to-case, interface and design margin. HS1 is just a 32 × 18 mm envelope. Verify worst-case loss, lead bend radius and length, clamp, electrical insulation and temperature in the enclosure. |
| J1.3 → R1 → J2.2 | Unswitched neutral. The 1 mΩ 3 W shunt dissipates 0.189 W at 13.75 A and 0.225 W at 15 A. Confirm solder joints, pulse energy and consequences of an open shunt. |
| J1.2 → J2.3 | Dedicated 5 mm protective-earth path without fuse, relay, shunt or vias. Require protective bonding, fault-withstand and mechanical retention tests, including any accessible conductive enclosure. Do not use the SELV return as PE. |
| Load copper | Two external 70 µm layers in the stackup. Every track on the six load nets and PE measures 5.0 mm, no routing vias. A 0.35 mm² trace has about 4.9 mΩ per 100 mm at 20 °C, about 0.93 W at 13.75 A. Legacy external-trace screening with I = 0.048 × ΔT^0.44 × A_mil²^0.725 gives roughly 12 K rise at 13.75 A and 15 K at 15 A. Verify finished copper, pad necks, PTH barrels at layer transitions, relay contacts, harnesses and shunt by thermal test. |

### Clearance and creepage

For the existing 120 V PD2 design, the rules use the **2.50 mm lower end** of the requested mains range and 6.00 mm to SELV. Several gaps are below 3.20 mm. If the applicable construction requires 3.20 mm, revise the layout. The smallest measured line-to-live-logic gap is effectively at the CAD limit. Allow for copper and assembly tolerances.

| Domains or path | Minimum clearance / creepage rule, mm | Front gap, mm | Back gap, mm |
|---|---:|---:|---:|
| Live to neutral | 2.50 / 2.50 | 3.150 | 2.800 |
| Live to PE | 2.50 / 2.50 | 2.600 | 3.404 |
| Neutral to PE | 2.50 / 2.50 | 2.704 | 3.408 |
| Mains logic to PE | 2.50 / 2.50 | 6.696 | 5.127 |
| Live to neutral-referenced logic | 2.50 / 2.50 | 2.566 | 2.5005 |
| Across F1 | 2.50 / 2.50 | 3.000 | 4.004 |
| Across K1 | 2.50 / 2.50 | 2.550 | 2.647 |
| Across Q1 main terminals | 2.50 / 2.50 | 2.699 | 2.746 |
| Fused line to switched outlet | 2.50 / 2.50 | 2.520 | 3.744 |
| All mains classes to SELV | 6.00 / 6.00 | 6.850 | 6.800 |

Independent planar distances use filled polygons, pad outlines, tracks and vias by net class, with no credit for mask or slots. These are same-face copper gaps. KiCad checked creepage separately with no reported violations. The slots run at X = 90.5–92.5 mm, Y = 36–50 and 66–82 mm. Only PS1 and U7 bridge domains. Confirm assembled air and surface paths at the parts, formed leads, mounting metal, wiring and enclosure, along with material group, altitude and transient category. CAD clearance alone cannot establish reinforced insulation.

Functional low-voltage differences **within** a hazardous domain are treated separately. For example, MT1 to TRIAC_GATE measures 0.44 mm at R14. Gate and MT1 share the same reference. Neutral and live-side analog ground are intentionally tied through NT1. These small gaps are never relied upon for isolation.

### Meter, trip and supplies

* PS2 HLK-2M05 and U1 ME6211 generate mains-referenced 5 V and 3.3 V. Treat **all** of GND_MAINS as live. U4 [BL0942](https://www.belling.com.cn/media/file_object/bel_product/BL0942/datasheet/BL0942_V1.1_en.pdf) is a fixed-function meter. R2–R5 total 1.88 MΩ over R6 1 kΩ, about 67 mV RMS at 126 V. The [2+2 isolator U7](https://www.lcsc.com/product-detail/C41784140.html) carries UART, CF1 and request. There is no programmable controller on AC. Validate meter calibration, isolated-link power sequencing and lost-input default. The 53–77 mm shunt signal runs merit noise and offset measurements.
* U5 [INA181A2](https://www.ti.com/lit/ds/symlink/ina181.pdf) provides 50 mV/A about 1.65 V. U6/U13 [LMV331](https://www.ti.com/lit/ds/symlink/lmv331.pdf) compare the filtered signal against 0.448/2.852 V, about ±24 A peak. R32/C29 give 100 µs. R27/C19 discharge and R22/C19 recovery are nominally 22/220 ms before comparator and threshold effects. U16 holds reset, U17 shapes clear, U14 latches a rising request and U15 gates it. A 13.75 A sine peaks near 19.45 A. This delayed window cannot enforce the outlet RMS rating or replace the fuse. Test reset, overload, brownout, loss of either supply and deliberate re-arm. CF1 is telemetry, with no dedicated fault return.
* PS1 IRM-20-12 supplies about 20 W. F2 has 0.75 A nominal hold, subject to temperature. U8 AP63205 supplies 5 V at up to 2 A, U9 TLV62569 generates 3.3 V. The [SY6280](https://www.silergy.com/download/downloadFile?ftype=note&id=4369&type=product) nominal 6800/R limits are 1.33 A for J3 and 0.567 A for J4. Combined limits reach 1.90 A **before** U9 and tolerance. At 90% assumed buck efficiency and 0.75 A fan load this already requires roughly 19.6 W. Do not allocate both limits simultaneously. Measure servo stall, fan start, drive insertion, P4, camera, PHY and LEDs. Check the 5 V switching loop and ripple, including two SW vias.
* J4 has ESD protection and default-current Rp. R39 still enables U11 without checking attachment. This power-only output lacks source attach/detach control and guaranteed VBUS discharge. Keep it disconnected. A compliant source controller or equivalent redesign and a verified power allocation are required before exposing it to users.

## MCU engineering review

Both variants use the [Waveshare ESP32-P4-Core pinout](https://docs.waveshare.com/ESP32-P4-Core). U13 TPS2121 selects AC_5V_IN or J9 VBUS. Check both source orders, priority and reverse blocking. U2 TLV62569 with R1+R2 over R3 gives 0.6 × (1 + 450/100) = 3.30 V. U1.74–76 use this rail. C7–C9 provide local bulk and bypass, C10–C13 each bypass an LDO output. R12/C14 give nominal 10 ms enable timing, SW5 resets, and R13/SW4 set GPIO35 boot. Leave GPIO36 at its module default, keep camera GPIO34 and external UART GPIO37/38 from overriding reset straps, and leave GPIO0/1 for the module crystal. Scope startup with peripherals attached.

| Circuit | Check and remaining test |
|---|---|
| Ethernet | [IC Plus IP101GRI, §§2 and 6.2](https://datasheet.lcsc.com/datasheet/pdf/14f15850d1faf0804f05f4a04b553bc6.pdf) and [HanRun HR911105A, p. 1](https://datasheet.lcsc.com/datasheet/pdf/0ad5e0c00dfc47fb8e582f15f877f290.pdf) agree on U7.30/29 → J2.1/2 and U7.27/26 → J2.3/6. J2.4/5 now have independent capacitive returns. J2.7 open, J2.8 and shell grounded. R31 selects RMII, R32/R33 set address straps, R34 pulls MDIO high, R35 is 6.19 kΩ, C25/C26 bypass REGOUT. Y1 25 MHz with C20/C21 22 pF gives about 11 pF plus stray load. Verify crystal CL, startup before R36/C22 reset release, pin 14 to pin 10 clock and R30 33 Ω to GPIO44, PHY address and 100BASE-TX link. |
| eMMC | U6 Samsung 8 GB, 153 balls, 0.5 mm pitch. VCC and VCCQ are 3.3 V. C28–C31 bypass supply, C32 bypasses VDDI. CLK/CMD/D0–3 go to U1.67–72. R37–R42 pull CMD, data and reset up. Boot from module flash. Confirm the exact ball map, reset provisioning and 3.3 V speed mode before attempting higher clocks. |
| Camera and debug | J3 is a [TE top-contact 15-way 1 mm FFC](https://www.te.com/en/product-1-84953-5.html). Pins 2/3, 5/6, 8/9 are D0, D1, clock in −/+ order. Grounds 1/4/7/10, control 11/12, SCL/SDA 13/14, 3.3 V on 15. Check ribbon side and camera startup. J9 uses both 5.1 kΩ Rd, U12 and R49/R50 to FS pads 37/38. Test both plug orientations. Camera and exposed headers lack dedicated external ESD arrays. |
| SD only | [U4 PI3A27518](https://datasheet.lcsc.com/datasheet/pdf/38766c285bf5d442dc34a061816d91aa.pdf#page=3) switches all six card signals. EN low, selects 11/21 common, R14 defaults to printer. J4 pins 1–8 are DAT1, DAT0, GND, CLK, VDD, CMD, DAT3, DAT2. U9 takes reader PMOS, U10 printer VDD. Both feed U3 VDD_REAL with discharge disabled. Firmware must quiesce, turn both supplies off, wait for decay, change GPIO6, then enable exactly one of GPIO7/8. Test off-state leakage, I/O injection and stuck-high enables. No independent hardware cross-inhibit. U5 USB serial resistors R45/R46 are 22 Ω with U11 protection. |
| USB only | J11 AM90 male is printer input, J10 USB-246-BRW is the flash receptacle. No removable SD socket, printer SD flex, GL823K or SD signal mux remains. The eMMC bus is intentional. [U16](https://www.ti.com/lit/ds/symlink/ts3usb221.pdf) selects printer low or P4 high. [U19](https://www.ti.com/lit/ds/symlink/tps2116.pdf) selects matching VBUS via U18/U15 with 46.4 kΩ current programming. U20 gates VBUS. U23 triggers blanking on the falling command edge only. U24 disables data during cut and enables discharge via Q2/R65. Assert GPIO7 CUT before **either** ownership change, wait for discharge and U25 settling, then release. 220 Ω × 150 µF is 33 ms before drive capacitance. Verify VBUS decay, no simultaneous connection, printer-only power, unplug and MCU reset under load. |

**Routing measurements** are summed track lengths in mm excluding via barrels and package paths. Both CSI interfaces use two vias per conductor and have 0.38/0.38/0.45 mm nominal D0/D1/CLK skew. USB board D−/D+ totals are 10.48/9.93 host, 72.57/73.14 printer and 63.11/64.23 stick. SD reader totals are 29.79/29.34 including both sides of the resistors. Ethernet TD−/TD+ and RD−/RD+ are 5.88/8.12 and 10.23/11.14 on USB, 5.59/8.81 and 13.96/9.52 on SD. Prioritize SD RX pair tuning and review transitions. The eMMC clock copper is about 15.5 mm versus roughly 19.5–22.5 mm on data and command including pull-up branches. Check timing at the receiver.

The four-layer MCUs use 0.15 mm nominal signals and 0.35/0.15 mm through vias including vias in pads. Specify planarized filled and copper-capped vias, confirm [JLC process availability](https://jlcpcb.com/features/4-layer-pcb), via-to-pad registration and BGA X-ray. Obtain the actual dielectric stack and field-solve 90 Ω USB and 100 Ω CSI/MDI pairs. Check return continuity, especially transitions between GND and 3.3 V reference planes. Routing and DRC do not establish eye quality or EMC compliance.

## Sourcing and assembly flags

Selected public LCSC inventory snapshots read 24 December 2026. Quantities can change. These checks cover the named risks and substitutions. Live JLC assembly allocation, full BOM pricing, lot traceability and manufacturer PCN status remain open. Use the [AC](hardware/v3/ac-board/BOM.csv), [SD](hardware/v3/mcu-sd/BOM.csv) and [USB](hardware/v3/mcu-board/BOM.csv) BOMs separately when quoting.

| Item | Catalog and observed pieces | Action |
|---|---|---|
| AC J1/J2, F1, HS1 and mate | [J2 C2885804](https://www.lcsc.com/product-detail/C2885804.html) 209. J1, fuse/holder, HS1, Molex pair and mounting hardware require separate sourcing. | J1/J2/F1 lands take wires. Do not order them as direct-fit panel parts. Select a production heatsink and confirm all harness drawings. |
| AC Q1, K1 | [ST C83957](https://www.lcsc.com/product-detail/C83957.html) 49, [C81373](https://www.lcsc.com/product-detail/C81373.html) 423 | [C916866](https://www.lcsc.com/product-detail/C916866.html) is JSMSEMI. Do not substitute it on the strength of an identical MPN. Check formed leads and paired relay holes against samples. |
| AC control and power | U4 C2837510 13,535, U7 C41784140 1,397, U16 C2067896 90, U17 C6076 60, PS1 C5278499 3,407, PS2 C209909 950 | U16/U17 and Q1 cannot cover a 100-unit build at these quantities. Confirm manual assembly and safety approvals for both modules. |
| AC changed resistors | R2 C2758872 3,950, R28/R29 C23206 281,700, R30 C25905 5,287,100, R31 C25752 365,900 | Verify R2 working and surge voltage. Confirm current limits over tolerance. |
| 2.2 µH inductors | AC L2 [Sumida C596466](https://www.lcsc.com/product-detail/C596466.html) 1,489, both MCU L1 [TDK C695601](https://www.lcsc.com/product-detail/C695601.html) 755 | Different footprints. Check saturation at peak switch current and hot DCR. |
| Both U1, U6 | Waveshare module has no confirmed assembly code. [Samsung C499918](https://www.lcsc.com/product-detail/C499918.html) 514, [JLC listing](https://jlcpcb.com/partdetail/Samsung-KLM8G1GETFB041/C499918), [DigiKey marketplace](https://www.digikey.com/en/products/detail/arcotek/KLM8G1GETF-B041/29711417) lists Active. | Manufacturer non-EOL status remains unconfirmed. Get Samsung or authorized-channel lifecycle confirmation. The old Kioxia STEP is only a body proxy. Verify package and module revision. |
| Both U7, J2, J3 | [IC Plus C703537](https://www.lcsc.com/product-detail/C703537.html) 11,289, [HanRun C12074](https://www.lcsc.com/product-detail/C12074.html) 11,124, [TE C5164008](https://www.lcsc.com/product-detail/C5164008.html) **27** | Camera FFC is the tightest checked stock. Confirm 0.30 mm ribbon and top contacts before substitution. |
| SD U3/U4/U5/J4 | C49441431 8,430, C3001682 1,185, C284879 101,660, C262714 32,730 | Verify push-push overhang, keyed flex orientation and SSOP pin 1. |
| USB J10/J11, R58/R59 | C720532 1,725, C404965 90,720. [C50670247](https://www.lcsc.com/product-detail/C50670247.html) 3,900, [C861420](https://www.lcsc.com/product-detail/C861420.html) 14,780 | Use the actual 246 receptacle drawing for fit. Both 46.4 kΩ parts are 0603 with different tolerances. SD R58/R59 serve unrelated functions. |
| USB U14/U17 | [C97502](https://www.lcsc.com/product-detail/C97502.html) **0**, replaced at U14 by [C94934](https://www.lcsc.com/product-detail/C94934.html) 10,426 | Check [TI DRT-3](https://www.ti.com/lit/ds/symlink/tpd2eusb30a.pdf) orientation. Pads 1/2 protect data, 3 is GND. |
| USBLC6-2SC6 | SD U11/U12 [ST C7519](https://www.lcsc.com/product-detail/C7519.html) 34,655. AC and USB U12 [UMW C2687116](https://www.lcsc.com/product-detail/C2687116.html) 139,010 | Keep manufacturer-specific codes. Verify SOT-23-6 orientation, array capacitance and rail steering during unpowered insertion. |

## Krish’s next KiCad review

1. Open each active project separately. Refill zones, run the regression script and inspect the library differences, especially mask and paste at U6/U7. Confirm front-only placement and no legends over passives.
2. Highlight J3/J1 pins 1–10 and verify mating on a 1:1 print. Check J4, both USB-A connectors, FFC latch access, the outlet harness and the formed Q1/HS1 stack.
3. Inspect the AC creepage report and solder-side gaps around F1, K1, Q1, R2, PS1, U7 and the slot ends. Review actual lead and wire clearances and the PE bond with a qualified mains reviewer.
4. Obtain fab stackup, capped-via and assembly approval. Resolve the flagged parts, current budget, high-speed tuning and J4 source behavior before ordering.
5. Begin MCU bring-up on current-limited isolated low voltage. Verify reset, boot, PHY, eMMC, camera, ownership and backfeed. Keep mains disconnected until a qualified lab has an approved plan for bonding, dielectric, leakage, surge, short-circuit, inrush and enclosed temperature tests.
