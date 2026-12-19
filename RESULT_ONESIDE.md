# Dual-Host SD v3 single-sided placement

This handoff records the earlier single-sided revision. [Current AC placement and direct-mate pinout](docs/AC_NO_MCU.md).

All 158 MCU footprints and all 122 AC footprints are on the component side. The MCU board remains 70 × 88 mm. The checked-in AC board remains 145 × 90 mm and uses its original 9-pin XH link. The archived R3b Micro-Fit AC layout is the mating reference from the USB mux handoff. This revision preserves the checked-in outlines, board mounting holes and interconnect locations. It retains the existing AC routing and the MCU remains unrouted.

## MCU board

- The 44 footprints moved to the top are C3, C4, C19, C27–C32, C43, C45, C48, C49, C52, C53, C57, C58, Q2, R6, R24–R26, R37–R44, R49, R50, R59, R60, R62, R63, R65, R67, R68, U17, U18, U20, U22 and U25.
- The 18 footprints repositioned on the top are C2, C6, C37, C42, C44, C46, C47, J10, L1, R33, R55, R56, R58, R64, U14, U15, U16 and U19. J11 stays at the edge in its previous position. The USB data, owner-selection and VBUS nets retain their original pin assignments.
- J10 is a **XUNPU USB-246-BRW**, **C720532**. The USB stick inserts straight down beside J2 Ethernet. On December 11, 2026, LCSC's Chinese catalog reported 2,470 warehouse units and JLCPCB listed 2,474 assembly units. JLCPCB lists wave soldering for Economic and Standard assembly. [LCSC](https://item.szlcsc.com/763539.html) · [JLCPCB part](https://jlcpcb.com/partdetail/XUNPU-USB_246BRW/C720532) · [JLCPCB stock](https://jlcpcb.com/parts/2nd/Connectors/USB_Connectors_2945?Manufacturer=XUNPU)
- The J10 footprint mirrors the XUNPU copper-side mounting drawing into component-side view. It has four Ø0.92 mm contact drills, 7.00 mm and 2.00 mm outer and inner contact spans, and two 0.60 × 2.10 mm plated shell slots on 12.90 mm centers. The render uses the nominal 13.10 × 7.40 × 10.00 mm envelope. [XUNPU drawing](https://datasheet.lcsc.com/datasheet/pdf/21ff7923d2addf2ace516482da74d4cf.pdf?productCode=C720532)
- The J10-to-U14 data pads are 3.24 mm apart on each line. J11-to-U17 is 2.41 mm on each line. U16 sits 7.94–8.81 mm from the MCU HS USB pads, with C44 1.38 mm from U16 VCC. The J10 placement gives a 54–55 mm pad-center span from U14 to U16. The measured spans describe placement geometry. The prior USB mux handoff gives the unchanged firmware behavior. [USB mux handoff](RESULT_USBMUX.md#firmware-handoff)
- J9 uses the Hroparts component-side drawing for the signal lands and rear shell slots. Its footprint origin and locating-hole centers are preserved. [Hroparts drawing, page 2](https://www.hestore.hu/prod_getfile.php?id=21618#page=2)

## AC board

- All footprint positions carry over. J4 keeps the specified SHOU HAN C2765186. The local footprint uses its component-side land pattern and 1.40 mm rear shell slots. The signal lands have 0.10 mm relief at the mating end to maintain clearance to the existing copper and locating holes. The render uses the equivalent nominal Hroparts USB-C body envelope. J4 faces out and its mouth sits about 1.1 mm behind the existing right edge. [SHOU HAN drawing](https://atta.szlcsc.com/upload/public/pdf/source/20250421/4251387FDD0B70FDBB4F5FD36EE975AA.pdf)
- J2 retains its original line and neutral holes. Its Ø4.00 mm earth drill moves 4.60 mm toward their row to match the manufacturer's 7.30 mm terminal spacing. The offset earth land reaches its existing copper. [Qualtek drawing](https://www.qualtekusa.com/images/AC_Receptacles/pdfs/739wx232.pdf)
- The specified Legion J1 is a fused panel inlet with tabs. The PCB now identifies the three original holes as the top-side L/PE/N harness terminations at 7.00 mm pitch. The enclosure carries the inlet and its harness. [Legion drawing](https://datasheet.lcsc.com/datasheet/pdf/c3a9c47df3f31f75aae51aea6eb8abea.pdf?productCode=C18221890)

## KiCad 10.0.4 verification

| Board | ERC errors / warnings | DRC errors other than unrouted | Unrouted | DRC warnings | Schematic-to-PCB issues |
| --- | ---: | ---: | ---: | ---: | ---: |
| MCU | 0 / 0 | 0 | 426 | 149 | 0 |
| AC | 0 / 0 | 0 | 0 | 0 | 0 |

The 149 MCU warnings are the existing footprint-library comparison warnings. Both assemblies have zero bottom-side footprints. Through-hole lands and the existing AC back copper are visible in the bottom renders.

The eight 1920 × 1080 PNGs are in `C:\farm\jobs\n1\dhsd-oneside-renders`. Each board has top, bottom and isometric views. The MCU close-up shows J10 and J2 Ethernet. The AC close-up shows its USB-C and SELV link connectors.
