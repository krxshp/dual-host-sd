# Dual-Host SD: every revision and how Krish reviewed it

These notes record earlier board revisions chronologically. [Current AC placement and direct-mate pinout](AC_NO_MCU.md).

Compiled 12 Dec 2026 (America/Toronto). Covers Dual-Host SD hardware v1, v2, v2.1 and every v3 revision through the single-sided run, plus the enclosures and the LCSC stock check.

## Sources and limits (read first)

- **Repo krxshp/dual-host-sd-v3 (private):** README files, RESULT.md, RESULT_R3B.md, RESULT_USB.md, RESULT_USBMUX.md, RESULT_ONESIDE.md, hardware/v3/ac-board/WORK-NOTES.md and RESULT.md, hardware/v3/mcu-board/README.md, hardware/v3/mcu-usb/, INTERCONNECT.md, the commit history of branches v3-ac-compact, v3-mcu-compact, usb-mcu and cursor/ac-passive-placement-0546, and PR #1. Read only; nothing in the repo was changed.
- **Memory and knowledge base:** the dual-host-sd-v3 and apiary-dual-host-sd workstream notes, /workspace/knowledge/projects/dual-host-sd-v3*.md, dhsd-v3-mcu-brief.md, dual-host-sd-v2-enclosure.md, and knowledge.db.
- **Older chat record on the box:** Krish's messages up to 14 Sep 2026 (used for the v2 review in section 2).
- **Latest chat (10 to 12 Dec):** taken from the parent conversation summary and Krish's own messages quoted there.
- **Limit:** the transcript search tools were not available to this run, so Krish's exact December wording is only quoted where a source preserved it. Where a review point comes from a saved note rather than his exact words, it is paraphrased. Revision labels r1 and r2 are not written in the repo; they are matched to commits by date and content, and that match is marked as inferred.

---

## 1. v1: single Dual-Host SD board (Jul to Aug 2026)

**What it was.** Krish's own design in EasyEDA. Repo folder v1/. A custom dual-host SD board built around a Waveshare ESP32-P4-ETH: a GL823K USB card reader plus a PI3A27518 mux so one printer SD card can be handed between the printer and the MCU. AC power cycling through a relay so the printer can be powered off while the card is written. The README in v1/ still says RP2040-ETH, which is stale.

**Flex SD.** v1/README: "The PCB must be ordered as a flex PCB with a finished thickness of 0.1 mm. The stiffener near the SD-card contact pads must be 0.8 mm."

**Krish's review / notes.**
- 10 to 11 Sep 2026, while working on F01 (SD power backfeed) on the current board: "but that worked for module v1 no?" He asked for the module v1 files to be compared with the current AC-to-DC / Dual-Host SD board.
- Comparison result (11 to 12 Sep): v1 and the current board use the same single AO3401 P-FET topology, so F01 was still open. v1 was not the fix.

## 2. v2: AC-to-DC Dual-Host SD board (Sep to Oct 2026)

**What it was.** One PCB with two halves: wall power (C14 inlet, fuse, IRM-20-12 12 V supply, HLK-2M05, bucks, relay, HLW8032 meter, printer outlet) and the MCU / SD side. EasyEDA. Repo folder v2/ (BOM, layout PNG, gerbers, PCB_AC-to-DC-Board.json).

**Engineering review of 10 Sep 2026 (HOLD).** Krish sent the review on 10 Sep 2026, 4:26 PM: "read this for the pcb changes i need to do. remember them." Required changes:
- F01: reverse-block SD card power (back-to-back MOSFETs or a reverse-blocking switch).
- F02: Kelvin sense for the 1 mOhm shunt.
- F03: change gge27981 from a solid shape to a board cutout.
- F04: enlarge the F1 fuse-holder slots.
- F05: add an MOV for the HLK module and specify the fuse cartridge.
- F06: fix 3.3 V / WS2812 margin versus the XL1509.
- F07: U9 pin 33 (GND) restored or omitted.
- F08: delete the duplicate LEDS via.
- Move critical vias out of SMD pads, especially the shunt.
- Also: VDD_REAL bypass, fan open-drain PWM, inverted meter UART at 4800 baud, P4 USB.

**How Krish reviewed it (10 to 11 Sep 2026).**
- "lets start with f02 what is actual issue"
- "so no via underneath the shunt?" and "sense shud only be thin traces? so the two resistors connected to either side of the shunt right". Agreed fix: dedicated thin sense traces (about 0.254 mm) taken only from the shunt pads, with sense-only via hops off the pads.
- "why is vias on pads bad?", "are they bad even on the mcu side?", "what about untented vias". Then: "i think im comfortable with vias under pads since my boss said hes never had problems with it before". Saved rule: do not keep pushing via-in-pad removal for assembly risk unless he asks; Kelvin sense stays a separate issue.
- "no need to rework it urself just tell me if the fix i provided in the file is ok". He wants his own proposed fix checked, not silently redone.
- "i need via hop to go underneath the other tho. is that bad?" and "0.254 mm traces to both?"
- F02 closed 11 Sep: thin Kelvin legs at 0.254 mm, no shared vias.
- F01 later fixed with U11/U13 TPS22917DBVR reverse-blocking load switches (in the 20 Sep 2026 JSON).

**Other v2 facts.**
- Board I/O (firmware 3.7, Nov 2026): relay on GPIO17, active high, printer on the NC contact so LOW (boot default) means printer on. Servo GPIO20 (keep sweeps 1000 to 2000 us). Fan PWM GPIO21, tach GPIO22.
- v2 enclosure (Oct 2026): white product-style case in flame-retardant ASA/PC, exact port cutouts, light pipes, button plungers. Handed to William on 16 Oct 2026.

## 3. v2.1: plug and button update, 110 mm flex (Nov 2026)

**What it was.** v2.1 only changes the plug and the buttons versus v2. EasyEDA JSON in v2.1/easyeda-json/. Flex in v2.1/flex-sd-110mm/.

**Parts Krish settled.** Qualtek 739W-X2/32 NEMA outlet (DigiKey Q1210-ND); buttons LCSC C455282 (XUNPU TS-1089S); T5A slow-blow 5x20 mm fuse; 4-pin GDSTIME blower. Flex SD: 0.11 mm, 2 layer, ENIG, 0.225 mm PI stiffener at the FPC end, 0.8 mm FR4 stiffener at the SD end.

**Review points and findings.**
- 120 V North American only (law of 7 Nov 2026: never check or mention 230/250 V cases; do clearance and creepage at 120 V only).
- Clearance fails found: N_ORIGINAL via 0.21 mm from the EARTH track, and EARTH via 0.56 mm from the N_ORIGINAL track. FUSED_L to K1 gap about 1.81 mm.
- 6 Nov 2026: hold the v2.1 layout until Krish picks the AC outlet footprint.
- Not for the Bambu H2D, which needs a different PCB / system; the 10 A relay and 5 A fuse are fine for P1S / X1C / A1 Mini.
- 12 Nov 2026: Krish ordered v2.1; the order waited on the SRED audit.

## 4. v3 plan and first build (7 Dec 2026)

**Plan (Krish, 7 Dec).** Split v2.1 into kits of two boards: one AC-to-DC board plus either an SD MCU board or a USB MCU board (sold as SD+AC or USB+AC). The AC board is also sold alone as a single-outlet smart relay. Locked decisions:
- Outlet switched by a triac plus a series backup relay (Krish: "sure do whats best" on the backup relay).
- Outlet normally open: off at power-up, on only when asked.
- BL0942 meter, STM32G031 supervisor, isolated UART, link connector to the MCU board.
- C14 inlet in, North American 3-prong outlet out.
- Smaller ESP32-P4-Core module on the MCU board; printer keeps the muxed farm SD card; the MCU cache card becomes 8 GB onboard eMMC.
- No module pin cutting (the v2.1 U9 pin 33 problem).

**Build.**
- Repo folders hardware/v3/ac-board and hardware/v3/mcu-board created (commit 1f0d36e, 7 Dec, 4:35 AM ET). Started overnight with Antigravity on the AC board and a Cursor agent on the MCU board.
- AC: schematic and 119 footprints placed (48b5e44), then fully routed, ERC 0, DRC 0, 0 unconnected, 7.25 mm mains-to-SELV gap (ab2146f). Audit fixes at 3f4952b (7 Dec, 5:34 AM ET): safety netclasses made active, BL0942 footprint pitch fixed to 1.00 mm, NEMA outlet line/neutral polarity fixed, opto-triac LED drive strengthened, K1 normally-open contact verified.
- AC baseline: 145 x 90 mm, 2 layer, 2 oz copper, 122 footprints.
- MCU: schematic and placement (8b356d3), packed to 80.0 x 65.5 mm (dfc3949), routed (69426e7). 4 layer, parts on both sides.

**Open at that point.** Outlet part, eMMC part, camera connector pinout, P4 module quote, heatsink size, latching versus non-latching backup relay, standalone AC price, USB MCU board job.

## 5. v3 compact revisions, "r1" (9 to 10 Dec 2026)

**Ask (Krish, 8 Dec, 6:33 AM ET).** Continue on Andrew's Codex, a separate job per board, make each board better and more compact; each board should be easily linkable with a dedicated connector.

**Repo rule (Krish, 9 Dec).** v3 hardware lives only in the private repo krxshp/dual-host-sd-v3 (branches v3-ac-compact and v3-mcu-compact). Never in the public krxshp/dual-host-sd repo. Push to remote v3, never origin.

**Built (about 7:20 PM ET, 9 Dec).**
- AC compact (848c31d, 400ffdf): 145 x 90 mm down to 133 x 88 mm (10.3% smaller). Molex Micro-Fit BMI link: AC J3 44764-1003 right-angle receptacle, MCU J1 44428-1005 header. USB-C 5 V output J4 faces the bottom edge.
- MCU compact (ef0c3e9, fbd438d): mating header routed to the link.
- Interconnect defined (8da553c): 10-position Micro-Fit, SELV only.

**USB version queued (Krish, 9 Dec).** The v3 MCU board is the SD card version; he queued a USB version of the MCU board that plugs into a printer's USB port, keeping the same connector to the AC board.

## 6. v3 MCU placement rework, "r2" (10 Dec 2026, about 3:00 to 3:37 UTC)

**Krish's review of the compact MCU board (10 Dec, 03:00 UTC = 9 Dec, 10:00 PM ET).**
- "The v3 AC board looks amazing and stays as is." The smaller MCU board's placement was bad.
- Placement only.
- Passives right at the pins they serve.
- Camera connector 90 degrees upright.
- GPIO / servo headers and the SD slot hang off the board edge, facing outward.
- All parts from LCSC; flag any that cannot be.
- The Molex connectors on the MCU and AC sides aligned at the board edges so the mated boards form one big flush rectangle.

**Built.** MCU placement rework cc94765, merged at 31643e8 (10 Dec, 3:37 UTC). AC mains connectors matched to their footprints at a002106.

**Global PCB rule (Krish, 9 Dec).** Perfect the placement first and do no trace routing until he approves the layout. Connectors hang off the board edge facing outward; decoupling caps and passives go right at the pins they serve.

## 7. v3 USB MCU schematic (10 Dec 2026, 3:27 UTC)

**Built.** hardware/v3/mcu-usb/ (09579f5, 26395b9): schematics only, 5 sheets, 139 components, ERC 0. A real USB flash drive shared between the printer and the ESP32-P4 high-speed USB host through a TS3USB221 mux. Flagged non-LCSC: the Waveshare ESP32-P4-Core and the Molex 44428-1005.

**Krish.** On 10 Dec he asked whether to dummy the USB or use a real USB stick behind a mux, and did not decide then.

## 8. v3 R3: USB-C programming port, and the AC board wrongly stripped (10 Dec 2026)

**Krish's layout requirements (10 Dec).**
- Add a programming USB-C on the MCU board's right edge, wired to the ESP32-P4's native USB.
- Make sure every resistor and part is on both the AC and MCU boards.
- Remove the part outlines and the component names from the silkscreen on the AC board and both MCU boards. (Pin-1 marks, polarity marks and connector labels were kept.)
- Lay the triac / MOSFET TO-220 flat on its heatsink region.
- Make the servo and GPIO headers straight vertical instead of bent.

**What went wrong.** Krish called the AC side "dumb just controllable", meaning only that it does not need a USB-C. The R3 rebuild (6ed8489, 10 Dec, 4:39 AM ET) wrongly cut the AC board from 122 parts to 33: it removed J4 USB-C, its switch and ESD, the STM32 supervisor, SWD header, UART isolator, metering and trip circuits, and replaced the triac plus relay with one Omron relay. RESULT.md on the repo root still describes that 33-part AC board.

**Correction.** Restored to all 122 parts, with the 5 V USB-C output, at 23de80d and then a002106 (10 Dec). Krish: the AC board keeps its 5 V USB-C output ("usbc 5v output would be sick"). Rule: never delete parts from either board unless he says so.

**MCU in R3 (dd8e692).** Right-edge J9 USB-C (HRO TYPE-C-31-M-12) on the P4 native USB Serial/JTAG (GPIO24/25), TPS2121 power mux with AC 5 V priority. MCU 70.00 x 88.00 mm, mated with the AC board into a 203.00 x 88.00 mm rectangle at 0.00 mm offset. Placement only, unrouted, routing waits for placement approval.

## 9. v3 R3b: placement and silkscreen review (10 Dec 2026)

**Built.** 9648ef7 / 7354df3 (10 Dec, 5:05 AM ET). RESULT_R3B.md.
- AC keeps all 122 placements, including the switched 5 V USB-C output, STM32 supervisor, relay, triac and HS1. MCU keeps all 128 R3b placements.
- Footprint body outlines removed from both silkscreen layers; pin-1 dots, cathode bars, connector labels and AC isolation text kept.
- MCU USB-C J9 at the right edge facing outward. Fan, servo, GPIO and UART headers J5 to J8 stand vertically in a row near the top edge. Camera J3 changed to Amphenol SFW15R-2STE1LF (LCSC C3167933), side entry, exiting toward the bottom edge.
- AC triac Q1 BTA16-600BRG laid tab-down horizontally on HS1.
- Checks: ERC 0, DRC 0, parity 0. MCU unrouted (372 unconnected), routing waits for approval.

**Silkscreen cleanup commits (10 Dec, 1:49 PM ET).** 82e94f1 "Clean up AC board silkscreen", bd1030e "Clean up SD MCU board silkscreen", f8314e8 "Clean up USB-A MCU board silkscreen". On v3-ac-compact and v3-mcu-compact today, no component reference is visible on the silkscreen.

## 10. v3 USB-A host port (10 Dec 2026)

**Built.** 86829c9 (10 Dec, 5:22 AM ET), RESULT_USB.md. Upright (vertical, side-entry) USB-A host receptacle J10, XUNPU USB-226-BRW (LCSC C720524), on the MCU right edge, mouth facing outward. TPS2553 current-limited 5 V switch fed from the AC board 5 V. Kept the microSD socket and its mux. 134 refs, ERC 0, DRC 0, unrouted.

## 11. v3 AC board passive placement, PR #1 (11 Dec 2026)

**Ask (Krish, 11 Dec).** A Cursor agent moved the AC board caps and passives right up to the pins they serve.

**Built.** PR #1 "Move AC board bypass parts closer to their pins", branch cursor/ac-passive-placement-0546 into v3-ac-compact, commit 4598fdb (10 Dec, 11:55 PM ET). 14 bypass parts and passives moved closer, for example C32 from 4.80 to 1.32 mm, C36 from 8.17 to 1.82 mm, R32 from 12.04 to 1.79 mm. Parts that could not move without hurting mains creepage stayed (X2 cap, MOV, shunt, R2 to R5 divider, NTC). Mains-to-SELV clearance stays 6.0 mm. ERC 0, DRC 0.

**Status.** Open, waiting for Krish's review.

## 12. v3 USB mux MCU board (11 Dec 2026)

**Krish's decision (11 Dec).** Some printers such as the Bambu H2D only have a USB port, so the USB version muxes a normal USB stick through the board. Use a real USB stick behind a USB mux that switches the stick between the ESP32-P4 and the printer. Remove all SD card parts from the USB MCU board. The MCU keeps its own 8 GB eMMC. The printer connection is a USB-A male plug on the board edge, facing away from the stick port.

**Built.** c936182 and eed698f (11 Dec, 1:29 AM ET), RESULT_USBMUX.md. Mux U16 TS3USB221RSER (LCSC C130085). Printer plug J11 SHOU HAN AM90 USB-A male (LCSC C404965) on the bottom edge. 14 SD refs removed, 38 parts added, 158 total. ERC 0, DRC 0, placement only. Run tracker: "Done, superseded by single-sided job".

## 13. v3 LCSC stock check (11 Dec 2026)

**Result (Run tracker).** 7 parts to change before a JLC order:
- AC inlet J1 and outlet J2: 0 stock.
- AC 2.2 uH inductor L2: not assemblable by JLC.
- 8 GB eMMC U6: 0 stock, end of life.
- Camera FFC J3: 18 left.
- 46.4k resistor.
- USBLC6 ESD: 565 left.

**Status.** Needs fixes. Related rule: all parts from LCSC, flag any that cannot be.

## 14. v3 single-sided MCU and AC boards (11 Dec 2026)

**Krish (11 Dec, t4335u).** "mcu boards and ac board shud be one sided pcbs only. theres MORE than enough space. also for the female usba port can you get one that stands fully vertically like i plug the usb stick from the top? otherwise move the current one to the right of the ethernet pointing outward same direction as ethernet"

**Built.** Started 3:05 AM ET 11 Dec on Andrew's Codex. Commit 513cae7 on branch usb-mcu (11 Dec, 3:19 AM ET), RESULT_ONESIDE.md.
- All 158 MCU footprints and all 122 AC footprints on the top side; zero bottom-side footprints.
- Stick USB-A J10 changed to XUNPU USB-246-BRW (LCSC C720532), a vertical top-entry receptacle; "The USB stick inserts straight down beside J2 Ethernet."
- MCU 70 x 88 mm; the checked-in AC board is 145 x 90 mm with the original 9-pin XH link.
- ERC 0 / 0 on both; MCU unrouted (426), AC routed.

**Review finding from this file check (12 Dec).** The silkscreen cleanup did not carry into this branch:
- AC board on usb-mcu: 117 of 122 component references are visible on F.SilkS, and the old domain labels are back (for example "SELV DOMAIN (12V/5V/3.3V)", "ISOLATION BARRIER (>=6mm)"). On v3-ac-compact and PR #1 none are visible.
- MCU board on usb-mcu: 10 references are visible on the silkscreen: C50, C51, C55, C56, R61, R66, U21, U23, U24, D2. On v3-mcu-compact none are visible.
- This matches Krish's 12 Dec message (t4344u): "i said to remove component names beside caps and resistors and whatever else."

**Status.** Run tracker: "Result unknown, KRISH-NODE offline". Needs Krish's review, and the silkscreen references need removing again.

**Silkscreen fix (12 Dec).** Hid 117 AC references and 10 MCU references. Both silkscreens are clear of component references and values. Removed the three old AC domain and isolation labels. Kept the J5 live-mains warning, board labels, connector markings, pin-1 indicators and polarity marks.

## 15. v3 enclosures (queued 10 Dec 2026)

- Three cases queued: AC board alone; AC board plus SD MCU board; AC board plus USB MCU board if the USB side is done.
- Follow the design theory and finishing of the V14 surgical CAD.
- Remove the AC cord strain-relief clamp; the AC port alone is enough.
- Every side cutout sits close to its port (about 0.5 to 1 mm clearance) so any connector or card fits, including the SD slot.

---

## Question: the pads beside "CAUTION: J5 LIVE MAINS!"

- The text "CAUTION: J5 LIVE MAINS!" is on F.SilkS at (25.5, 79.2) mm on the AC board of branches usb-mcu and v3-mcu-compact. On v3-ac-compact and PR #1 the same text (same uuid) reads "CAUTION: LIVE MAINS!" at (25.0, 79.6) mm.
- The pads beside it are **J5**, a 1x4 vertical 2.54 mm pin header (Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical), marked **DNP** (not fitted by default), value "SWD_MAINS (DNP)". It sits at (22.0, 83.5) mm along the bottom edge, about 5 mm from the text. No other footprint is within 14 mm except mounting hole H3.
- Pads: pin 1 (square) **/+3V3_MAINS**, pin 2 **/SWDIO**, pin 3 **/SWCLK**, pin 4 **/GND_MAINS**. Each pad is 1.7 mm with a 1.0 mm drill.
- Purpose: the bench SWD programming header for the STM32G031 supervisor on the mains side of the isolation barrier. Its ground is the mains-referenced GND_MAINS, so the header is at live mains potential while the board is plugged in. That is why the warning is printed next to it. Use an isolated programmer, or program it only with mains unplugged.

---

## Standing design rules from Krish's reviews (checklist for future runs)

**Process**
- [ ] Placement first. No trace routing until Krish approves the layout.
- [ ] Fix known review findings (shorts, wrong footprints, datasheet issues) in the next design run without asking him first.
- [ ] Never delete parts from either board unless Krish says so. "Dumb just controllable" meant only no USB-C on the AC side.
- [ ] Check the fix Krish proposes; do not silently rework it.
- [ ] Do not re-ask settled decisions; check past reviews first.
- [ ] Explain in plain English, no part-number soup.

**Placement**
- [ ] MCU and AC boards are single-sided: all parts on top. There is more than enough space.
- [ ] Decoupling caps and passives go right at the pins they serve.
- [ ] Connectors (GPIO / servo headers, SD slot, USB, Ethernet, camera) sit at the board edge facing outward.
- [ ] Servo and GPIO headers are straight vertical, not right-angle.
- [ ] Camera connector upright (90 degrees).
- [ ] Molex link connectors aligned at the board edges so the mated pair is one flush rectangle.
- [ ] Triac / MOSFET TO-220 laid flat on its heatsink region.
- [ ] Stick USB-A female: vertical top-entry. If none is suitable, put the current one right of the Ethernet jack, facing outward the same direction as Ethernet.
- [ ] Programming USB-C on the MCU board's right edge, on the ESP32-P4 native USB.
- [ ] USB MCU board: real USB stick behind a USB mux; no SD parts; MCU keeps its 8 GB eMMC; printer side is a USB-A male plug on the edge facing away from the stick port.

**Silkscreen**
- [ ] Remove component reference names and values printed beside caps, resistors and other parts, on the AC board and both MCU boards.
- [ ] Remove part body outlines from the silkscreen.
- [ ] Keep pin-1 marks, polarity marks, connector labels and safety / caution text.
- [ ] Re-check this after every run: the single-sided run brought references back.

**Electrical and safety**
- [ ] 120 V North American only. Clearance and creepage at 120 V only; never check 230/250 V.
- [ ] Keep the mains-to-SELV isolation barrier (6.0 mm rule) and isolation slots.
- [ ] AC board keeps its full design: metering, supervisor, triac plus backup relay, 5 V USB-C output.
- [ ] Kelvin sense on current shunts: thin dedicated sense traces from the shunt pads only.
- [ ] Vias in SMD pads are acceptable to Krish unless he says otherwise.

**Parts**
- [ ] All parts from LCSC; flag any that cannot be, and check stock before a JLC order.

**Repo and output**
- [ ] v3 stays private in krxshp/dual-host-sd-v3. Push to remote v3, never origin. Never the public krxshp/dual-host-sd repo.
- [ ] Firmware stays private.
- [ ] Commits authored as Krish Patel, no AI traces.
- [ ] Results and renders go on the Run tracker Page, each render as its own image.

**Enclosures**
- [ ] Follow the V14 surgical CAD design theory and finishing; no AC cord strain-relief clamp; cutouts 0.5 to 1 mm around each port.

## Open items

- Krish's review of PR #1 (AC passive placement).
- Single-sided run result: review, and remove the silkscreen references that came back (AC 117 refs, MCU 10 refs).
- LCSC stock fixes: 7 parts.
- Routing on all MCU boards waits for placement approval.
- Enclosures queued.

## Revision: AC trip sized for the H2D / H2C load, 15 Dec 2026

- The STM32-era hardware/v3/mcu-usb design, ac-board/WORK-NOTES.md and RESULT_R3B.md are removed. The AC link generation in mcu-board/gen_board.py no longer has FAULT_N or PGOOD.
- AC trip raised to a 24.0 A peak window (R21 53.6k) with a 1 kOhm / 100 nF sense filter and a 10 kOhm / 2.2 uF delay into U17 74LVC1G17, so H2D/H2C heater-start inrush does not trip it.
- Ratings raised: F1 20 A 125 V, K1 16 A HF115F, Q1 BTA24 25 A on a 2.6 K/W heatsink, J1 C20 20 A inlet.
- AC board re-routed with the decoupling caps at their pins. USB MCU board gets output caps C59 and C60 at U15 and U18.
