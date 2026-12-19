# AC-to-MCU direct interconnect

The 133 × 88 mm AC board mates flush to the 70 × 88 mm MCU board along their 88 mm edges. The right-angle 10-pin Molex Micro-Fit BMI 44764-1003 female receptacle at right-edge AC J3 directly mates with the 44428-1005 male header at left-edge MCU J1. Pins 1–9 are active, with SELV returns on 1, 8 and 9, and pin 10 is reserved and open. AC USB-C J4 faces outward along the bottom edge. Both boards have zero bottom-side components.

The 120 V AC board is at placement review. After approval, route the fuse, relay, triac and outlet load path, including high-current line and neutral, at 5.0 mm on 2 oz copper, 25% wider than 4.0 mm. Retain the ≥6 mm mains-to-SELV isolation barrier and slots.

Source the Qualtek 745W-15/08 C20 inlet, the low-profile TO-220 heatsink for Q1, and both Molex connectors off-LCSC. Source the HCTL DB-F-M NEMA 5-15R outlet separately as hand-wired panel hardware. C2885804 is its LCSC catalog reference. See the AC BOM for the other hand-soldered parts and mounting hardware.

[Contact map and mating datums](../INTERCONNECT.md) · [Pin-by-pin placement verification and hardware trip](../../../docs/AC_NO_MCU.md)
