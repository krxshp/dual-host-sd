# Flex SD — ordering notes (v2.1)

Use these settings when ordering the flex SD board (any middle length: 100 mm or 110 mm). Matches the gerber stiffener layers.

- **Board:** Flex, 2 layer, 0.11 mm, 25 µm dielectric
- **PI stiffener:** 0.225 mm polyimide, bottom, at the FPC connector end (8 pads, 1.0 mm pitch)
  - 0.225 PI + 0.11 board ≈ 0.335 mm, fits FPC1 C262714 (JUSHUO AFA07-S08FCA-00), which takes 0.3 mm FPC
- **FR4 stiffener:** 0.8 mm, bottom, at the SD card end (≈0.91 mm total)
- **Surface finish:** ENIG gold
- Run DRC in EasyEDA before ordering

Updated 2026-11-07 (checked against gerber + C262714 datasheet).
