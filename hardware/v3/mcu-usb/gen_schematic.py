#!/usr/bin/env python3
"""Generate the DHSD v3 USB MCU board KiCad 10 schematic project (schematics only).

Usage:
    python gen_schematic.py

Generates:
    - mcu-usb.kicad_pro
    - sym-lib-table
    - symbols/dhsd_usb.kicad_sym
    - mcu-usb.kicad_sch          (Root hierarchy & system overview)
    - power_link.kicad_sch       (Sheet 2: Molex 44428-1005 AC link & 3.3 V buck)
    - usb_share.kicad_sch        (Sheet 3: Dual-host USB 2.0 HS flash drive sharing)
    - mcu_io.kicad_sch           (Sheet 4: ESP32-P4-Core, camera CSI, user I/O & peripherals)
    - eth_emmc.kicad_sch         (Sheet 5: IP101GRI Ethernet & 8 GB eMMC cache)
    - bom.csv                    (Full BOM with LCSC part numbers and non-LCSC flags)
"""

from __future__ import annotations

import csv
import json
import uuid
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SYM_DIR = ROOT / "symbols"
PROJ_NAME = "mcu-usb"

# Deterministic namespace UUIDs so re-running produces clean diffs
NS = uuid.UUID("a3f72b10-5c4d-4e89-9b12-8d0e3c7a1f40")

SHEET_UUIDS = {
    "root": "11110000-4a1b-4c2d-8e3f-000000000001",
    "power_link": "11110000-4a1b-4c2d-8e3f-000000000002",
    "usb_share": "11110000-4a1b-4c2d-8e3f-000000000003",
    "mcu_io": "11110000-4a1b-4c2d-8e3f-000000000004",
    "eth_emmc": "11110000-4a1b-4c2d-8e3f-000000000005",
}

SHEET_INST_UUIDS = {
    "power_link": "22220000-4a1b-4c2d-8e3f-000000000002",
    "usb_share": "22220000-4a1b-4c2d-8e3f-000000000003",
    "mcu_io": "22220000-4a1b-4c2d-8e3f-000000000004",
    "eth_emmc": "22220000-4a1b-4c2d-8e3f-000000000005",
}

POWER_NETS = {"GND", "+3V3", "+5V", "+12V"}


def duid(key: str) -> str:
    return str(uuid.uuid5(NS, key))


def r4(n: float) -> str:
    val = round(n, 4)
    if abs(val) < 1e-9:
        return "0"
    return f"{val:.4f}".rstrip("0").rstrip(".")


def snap(n: float, grid: float = 2.54) -> float:
    return round(n / grid) * grid


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


# ---------------------------------------------------------------------------
# eMMC ball map (Kioxia THGBMJG6C1LBAIL, 153-ball FBGA)
# ---------------------------------------------------------------------------

def emmc_balls():
    rows = {
        14: "NC NC NC NC NC NC NC NC NC NC NC NC NC NC",
        13: "NC NC NC NC NC NC NC NC NC NC NC NC NC NC",
        12: "NC NC NC NC NC NC NC NC NC NC NC NC NC NC",
        11: "NC NC NC - - - - - - - - NC NC NC",
        10: "NC NC NC - VSF VSF RFU VSS VCC RFU - NC NC RFU",
        9: "NC NC NC - VSF - - - - VCC - NC NC NC",
        8: "NC NC NC - RFU - - - - VSS - NC NC NC",
        7: "RFU NC NC - VSS - - - - RFU - NC NC RFU",
        6: "VSS DAT7 VCCQ - VCC - - - - RFU - CLK NC VSSQ",
        5: "DAT2 DAT6 NC - RFU VCC VSS DS VSS RST_n - CMD VSSQ VCCQ",
        4: "DAT1 DAT5 VSSQ NC - - - - - - - VCCQ VCCQ VSSQ",
        3: "DAT0 DAT4 NC NC NC NC RFU NC NC NC NC NC NC VCCQ",
        2: "NC DAT3 VDDi NC NC NC NC NC NC NC NC NC VSSQ NC",
        1: "NC NC NC NC NC NC NC NC NC NC NC NC NC NC",
    }
    cols = list("ABCDEFGHJKLMNP")
    balls = []
    for row, text in rows.items():
        names = text.split()
        for col, name in zip(cols, names):
            if name != "-":
                balls.append((f"{col}{row}", name))
    assert len(balls) == 153
    return balls


# ---------------------------------------------------------------------------
# Component catalog (all parts with verified MPN, LCSC, package, footprint)
# ---------------------------------------------------------------------------

# Verified LCSC passives lookup
R_PARTS = {
    "22":    ("0402WGF220JTCE",  "C25092",  "0402", "Resistor_SMD:R_0402_1005Metric", "22 ohm 1% 0402 resistor"),
    "33":    ("0402WGF330JTCE",  "C25105",  "0402", "Resistor_SMD:R_0402_1005Metric", "33 ohm 1% 0402 resistor"),
    "100":   ("0402WGF1000TCE",  "C25076",  "0402", "Resistor_SMD:R_0402_1005Metric", "100 ohm 1% 0402 resistor"),
    "220_0805": ("0805W8F2200T5E", "C17557", "0805", "Resistor_SMD:R_0805_2012Metric", "220 ohm 1% 1/8W 0805 discharge resistor"),
    "1k":    ("0402WGF1001TCE",  "C11702",  "0402", "Resistor_SMD:R_0402_1005Metric", "1 kohm 1% 0402 resistor"),
    "4.7k":  ("0402WGF4701TCE",  "C25900",  "0402", "Resistor_SMD:R_0402_1005Metric", "4.7 kohm 1% 0402 resistor"),
    "5.1k":  ("0402WGF5101TCE",  "C25905",  "0402", "Resistor_SMD:R_0402_1005Metric", "5.1 kohm 1% 0402 USB-C Rd resistor"),
    "6.19k": ("0402WGF6191TCE",  "C25914",  "0402", "Resistor_SMD:R_0402_1005Metric", "6.19 kohm 1% 0402 PHY ISET resistor"),
    "10k":   ("0402WGF1002TCE",  "C25744",  "0402", "Resistor_SMD:R_0402_1005Metric", "10 kohm 1% 0402 resistor"),
    "100k":  ("0402WGF1003TCE",  "C25741",  "0402", "Resistor_SMD:R_0402_1005Metric", "100 kohm 1% 0402 resistor"),
    "120k":  ("0402WGF1203TCE",  "C25750",  "0402", "Resistor_SMD:R_0402_1005Metric", "120 kohm 1% 0402 buck feedback resistor"),
    "330k":  ("0402WGF3303TCE",  "C25778",  "0402", "Resistor_SMD:R_0402_1005Metric", "330 kohm 1% 0402 buck feedback resistor"),
}

C_PARTS = {
    ("22pF", "0402"):  ("0402CG220J500NT",     "C1555",   "0402", "Capacitor_SMD:C_0402_1005Metric", "22 pF 50V C0G 0402 crystal load cap"),
    ("1nF", "0402"):   ("0402B102K500NT",      "C1523",   "0402", "Capacitor_SMD:C_0402_1005Metric", "1 nF 50V X7R 0402 soft-start CT cap"),
    ("100nF", "0402"): ("CL05B104KB54PNC",     "C307331", "0402", "Capacitor_SMD:C_0402_1005Metric", "100 nF 16V X7R 0402 decoupling cap"),
    ("1uF", "0402"):   ("CL05A105KA5NQNC",     "C52923",  "0402", "Capacitor_SMD:C_0402_1005Metric", "1 uF 10V X5R 0402 capacitor"),
    ("4.7uF", "0402"): ("CL05A475MP5NRNC",     "C23733",  "0402", "Capacitor_SMD:C_0402_1005Metric", "4.7 uF 10V X5R 0402 capacitor"),
    ("10uF", "0603"):  ("CL10A106MA8NRNC",     "C96446",  "0603", "Capacitor_SMD:C_0603_1608Metric", "10 uF 25V X5R 0603 capacitor"),
    ("22uF", "0805"):  ("CGA0805X5R226M250MT", "C6119899","0805", "Capacitor_SMD:C_0805_2012Metric", "22 uF 25V X5R 0805 bulk capacitor"),
    ("100uF", "1206"): ("GRM31CR61A107MEA8L",  "C883598", "1206", "Capacitor_SMD:C_1206_3216Metric", "100 uF 10V X5R 1206 USB host VBUS bulk cap"),
}

COMPS: list[dict] = []


def pin(num, name, etype, side, net):
    return (str(num), name, etype, side, net)


def add_comp(
    sheet: str,
    ref: str,
    value: str,
    kind: str,
    footprint: str,
    pins: list,
    mpn: str,
    lcsc: str,
    pkg: str,
    descr: str,
    x: float,
    y: float,
    lcsc_flag: str = "",
    block: str = "",
    orient: str = "H",
):
    COMPS.append(
        {
            "sheet": sheet,
            "ref": ref,
            "value": value,
            "kind": kind,  # "R", "C", "L", "D", "LED", "SW", "NMOS", "IC"
            "footprint": footprint,
            "pins": pins,
            "mpn": mpn,
            "lcsc": lcsc,
            "pkg": pkg,
            "descr": descr,
            "x": snap(x, 2.54),
            "y": snap(y, 2.54),
            "lcsc_flag": lcsc_flag,
            "block": block,
            "orient": orient,
        }
    )


def add_R(sheet, ref, val_key, a, b, x, y, block="", label_val=None):
    mpn, lcsc, pkg, fp, descr = R_PARTS[val_key]
    val = label_val or val_key.replace("_0805", "")
    add_comp(
        sheet, ref, val, "R", fp,
        [pin(1, "1", "passive", "left", a), pin(2, "2", "passive", "right", b)],
        mpn, lcsc, pkg, descr, x, y, block=block,
    )


def add_C(sheet, ref, val, a, b, x, y, size="0402", block=""):
    mpn, lcsc, pkg, fp, descr = C_PARTS[(val, size)]
    add_comp(
        sheet, ref, val, "C", fp,
        [pin(1, "1", "passive", "left", a), pin(2, "2", "passive", "right", b)],
        mpn, lcsc, pkg, descr, x, y, block=block,
    )


def build_all_components():
    # =========================================================================
    # SHEET 2: power_link.kicad_sch (AC-Board Molex 44428-1005 & 3.3V Buck)
    # =========================================================================
    s = "power_link"

    # Molex 44428-1005 right-angle 10-pin header (exact match to SD board & INTERCONNECT.md)
    add_comp(
        s, "J1", "44428-1005", "IC",
        "dhsd:Molex_MicroFit_BMI_44428-1005_2x05",
        [
            pin(1, "GND_1", "passive", "left", "GND"),
            pin(2, "+12V", "passive", "left", "+12V"),
            pin(3, "+5V", "passive", "left", "+5V"),
            pin(9, "GND_9", "passive", "left", "GND"),
            pin(4, "UART_AC_TX", "passive", "right", "LINK_RX_J"),
            pin(5, "UART_AC_RX", "passive", "right", "LINK_TX_J"),
            pin(6, "OUTLET_REQ", "passive", "right", "LINK_REQ_J"),
            pin(7, "FAULT_N", "passive", "right", "LINK_FAULT_J"),
            pin(8, "PGOOD", "passive", "right", "LINK_PG_J"),
            pin(10, "RESERVED", "no_connect", "right", None),
        ],
        mpn="44428-1005",
        lcsc="NOT_ON_LCSC",
        pkg="THT 2x5 3.00mm RA",
        descr="Molex Micro-Fit BMI 10-pin RA male header (mates AC board J3 44764-1003)",
        x=66.04, y=86.36,
        lcsc_flag="NON-LCSC: source via DigiKey/Mouser/TTI (locked AC board interconnect)",
        block="AC Interconnect",
    )

    # Link series protection resistors (1k) and pull-ups (10k)
    add_R(s, "R4", "1k", "LINK_RX_J", "UART_RX", 129.54, 68.58, block="AC Interconnect")
    add_R(s, "R5", "1k", "UART_TX", "LINK_TX_J", 129.54, 81.28, block="AC Interconnect")
    add_R(s, "R6", "1k", "OUTLET_REQ", "LINK_REQ_J", 129.54, 93.98, block="AC Interconnect")
    add_R(s, "R7", "1k", "LINK_FAULT_J", "FAULT_N", 129.54, 106.68, block="AC Interconnect")
    add_R(s, "R8", "1k", "LINK_PG_J", "PGOOD", 129.54, 119.38, block="AC Interconnect")

    add_R(s, "R9", "10k", "UART_RX", "+3V3", 177.80, 68.58, block="AC Interconnect")
    add_R(s, "R10", "10k", "FAULT_N", "+3V3", 177.80, 106.68, block="AC Interconnect")
    add_R(s, "R11", "10k", "PGOOD", "+3V3", 177.80, 119.38, block="AC Interconnect")

    # Input rail decoupling near J1
    add_C(s, "C3", "10uF", "+12V", "GND", 53.34, 144.78, "0603", block="Power Rails")
    add_C(s, "C4", "10uF", "+5V", "GND", 93.98, 144.78, "0603", block="Power Rails")
    add_C(s, "C5", "100nF", "+5V", "GND", 134.62, 144.78, "0402", block="Power Rails")
    add_C(s, "C6", "100nF", "+3V3", "GND", 175.26, 144.78, "0402", block="Power Rails")

    # 3.3 V Buck Regulator (TLV62569DBVR + 2.2 uH + 330k/120k/100k feedback -> 3.30 V)
    add_comp(
        s, "U2", "TLV62569DBVR", "IC",
        "Package_TO_SOT_SMD:SOT-23-5",
        [
            pin(4, "VIN", "power_in", "left", "+5V"),
            pin(1, "EN", "input", "left", "+5V"),
            pin(2, "GND", "power_in", "left", "GND"),
            pin(3, "SW", "passive", "right", "SW_3V3"),
            pin(5, "FB", "input", "right", "FB_3V3"),
        ],
        mpn="TLV62569DBVR",
        lcsc="C141836",
        pkg="SOT-23-5",
        descr="TI 2A synchronous step-down buck converter (+5V -> +3.3V)",
        x=259.08, y=83.82,
        block="3.3V Buck",
    )
    add_comp(
        s, "L1", "2.2uH", "L",
        "dhsd_v3_ac:Inductor_SMD_5.7x5.2mm_CXP05xx",
        [pin(1, "1", "passive", "left", "SW_3V3"), pin(2, "2", "passive", "right", "+3V3")],
        mpn="CXP0530-2R2M-AG(2.2uh)",
        lcsc="C7461347",
        pkg="SMD 5.7x5.2mm",
        descr="2.2 uH shielded SMD power inductor (3.3V buck)",
        x=312.42, y=76.20,
        block="3.3V Buck",
    )
    add_R(s, "R1", "330k", "+3V3", "FB_A", 259.08, 121.92, block="3.3V Buck")
    add_R(s, "R2", "120k", "FB_A", "FB_3V3", 304.80, 121.92, block="3.3V Buck")
    add_R(s, "R3", "100k", "FB_3V3", "GND", 350.52, 121.92, block="3.3V Buck")
    add_C(s, "C1", "10uF", "+5V", "GND", 259.08, 144.78, "0603", block="3.3V Buck")
    add_C(s, "C2", "22uF", "+3V3", "GND", 312.42, 144.78, "0805", block="3.3V Buck")

    # =========================================================================
    # SHEET 3: usb_share.kicad_sch (Dual-Host USB 2.0 HS Flash Drive Sharing)
    # =========================================================================
    s = "usb_share"

    # Printer USB-C Host-Facing Port (UFP with 5.1k Rd on CC1/CC2)
    add_comp(
        s, "J9", "TYPE-C-16P", "IC",
        "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
        [
            pin("A4", "VBUS_A4", "passive", "left", "VBUS_PRINTER"),
            pin("B9", "VBUS_B9", "passive", "left", "VBUS_PRINTER"),
            pin("B4", "VBUS_B4", "passive", "left", "VBUS_PRINTER"),
            pin("A9", "VBUS_A9", "passive", "left", "VBUS_PRINTER"),
            pin("A1", "GND_A1", "passive", "left", "GND"),
            pin("B12", "GND_B12", "passive", "left", "GND"),
            pin("B1", "GND_B1", "passive", "left", "GND"),
            pin("A12", "GND_A12", "passive", "left", "GND"),
            pin("S1", "SHIELD", "passive", "left", "GND"),
            pin("A6", "DP1", "bidirectional", "right", "PR_USB_DP"),
            pin("B6", "DP2", "bidirectional", "right", "PR_USB_DP"),
            pin("A7", "DN1", "bidirectional", "right", "PR_USB_DM"),
            pin("B7", "DN2", "bidirectional", "right", "PR_USB_DM"),
            pin("A5", "CC1", "passive", "right", "PR_CC1"),
            pin("B5", "CC2", "passive", "right", "PR_CC2"),
            pin("A8", "SBU1", "no_connect", "right", None),
            pin("B8", "SBU2", "no_connect", "right", None),
        ],
        mpn="TYPE-C 16PIN 2MD(073)",
        lcsc="C2765186",
        pkg="USB-C 16P SMD RA",
        descr="SHOU HAN USB 2.0 16-pin Type-C receptacle (to 3D printer USB host port)",
        x=60.96, y=73.66,
        block="Printer USB Port",
    )
    add_R(s, "R55", "5.1k", "PR_CC1", "GND", 114.30, 68.58, block="Printer USB Port")
    add_R(s, "R56", "5.1k", "PR_CC2", "GND", 114.30, 81.28, block="Printer USB Port")

    # Printer USB ESD protection (0.4 pF rail-less data ESD + 5V VBUS TVS)
    add_comp(
        s, "D3", "TPD2EUSB30DRTR", "IC",
        "Package_TO_SOT_SMD:Texas_DRT-3",
        [
            pin(1, "IO1", "passive", "left", "PR_USB_DM"),
            pin(2, "IO2", "passive", "left", "PR_USB_DP"),
            pin(3, "GND", "power_in", "right", "GND"),
        ],
        mpn="TPD2EUSB30DRTR",
        lcsc="C97502",
        pkg="SOT-9X3 (DRT)",
        descr="TI 2-ch 0.4pF ultra-low-cap USB HS ESD protection (printer port)",
        x=114.30, y=50.80,
        block="Printer USB Port",
    )
    add_comp(
        s, "D5", "SMF5.0A", "D",
        "Diode_SMD:D_SOD-123F",
        [pin(1, "K", "passive", "left", "VBUS_PRINTER"), pin(2, "A", "passive", "right", "GND")],
        mpn="SMF5.0A",
        lcsc="C364279",
        pkg="SOD-123FL",
        descr="5.0V unidirectional TVS diode (printer VBUS ESD/surge)",
        x=114.30, y=99.06,
        block="Printer USB Port",
    )

    # USB 2.0 High-Speed 2:1 Switch (TS3USB221DRCR, 900 MHz)
    add_comp(
        s, "U4", "TS3USB221DRCR", "IC",
        "Package_SON:VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm",
        [
            pin(1, "1D+", "bidirectional", "left", "PR_USB_DP"),
            pin(2, "1D-", "bidirectional", "left", "PR_USB_DM"),
            pin(3, "2D+", "bidirectional", "left", "MCU_USB_DP"),
            pin(4, "2D-", "bidirectional", "left", "MCU_USB_DM"),
            pin(9, "S", "input", "left", "USB_MUX_SEL"),
            pin(6, "OE#", "input", "left", "USB_MUX_OE_N"),
            pin(8, "D+", "bidirectional", "right", "DRV_USB_DP"),
            pin(7, "D-", "bidirectional", "right", "DRV_USB_DM"),
            pin(10, "VCC", "power_in", "right", "+3V3"),
            pin(5, "GND", "power_in", "right", "GND"),
            pin(11, "EP", "power_in", "right", "GND"),
        ],
        mpn="TS3USB221DRCR",
        lcsc="C324071",
        pkg="VSON-10 (3x3mm)",
        descr="TI 2:1 USB 2.0 High-Speed (900MHz) switch; S=L Printer, S=H MCU, OE#=H Hi-Z",
        x=213.36, y=68.58,
        block="USB HS Mux",
    )
    add_C(s, "C35", "100nF", "+3V3", "GND", 231.14, 106.68, "0402", block="USB HS Mux")
    add_R(s, "R14", "100k", "USB_MUX_SEL", "GND", 185.42, 99.06, block="USB HS Mux")
    add_R(s, "R45", "100k", "USB_MUX_OE_N", "+3V3", 185.42, 111.76, block="USB HS Mux")

    # Flash Drive USB Type-A Female Receptacle (real USB flash drive plugs here)
    add_comp(
        s, "J4", "USB-231-ARY", "IC",
        "Connector_USB:USB_A_Wuerth_614004134726_Horizontal",
        [
            pin(1, "VBUS", "passive", "left", "VBUS_DRIVE"),
            pin(2, "D-", "bidirectional", "left", "DRV_USB_DM"),
            pin(3, "D+", "bidirectional", "left", "DRV_USB_DP"),
            pin(4, "GND", "passive", "left", "GND"),
            pin("SH", "SH", "passive", "right", "GND"),
        ],
        mpn="USB-231-ARY",
        lcsc="C720525",
        pkg="USB-A Female RA THT",
        descr="XUNPU USB 2.0 Type-A female right-angle receptacle (shared flash drive)",
        x=353.06, y=68.58,
        block="Flash Drive Port",
    )
    add_comp(
        s, "D2", "TPD2EUSB30DRTR", "IC",
        "Package_TO_SOT_SMD:Texas_DRT-3",
        [
            pin(1, "IO1", "passive", "left", "DRV_USB_DM"),
            pin(2, "IO2", "passive", "left", "DRV_USB_DP"),
            pin(3, "GND", "power_in", "right", "GND"),
        ],
        mpn="TPD2EUSB30DRTR",
        lcsc="C97502",
        pkg="SOT-9X3 (DRT)",
        descr="TI 2-ch 0.4pF ultra-low-cap USB HS ESD protection (flash drive port)",
        x=302.26, y=55.88,
        block="Flash Drive Port",
    )
    add_comp(
        s, "D4", "SMF5.0A", "D",
        "Diode_SMD:D_SOD-123F",
        [pin(1, "K", "passive", "left", "VBUS_DRIVE"), pin(2, "A", "passive", "right", "GND")],
        mpn="SMF5.0A",
        lcsc="C364279",
        pkg="SOD-123FL",
        descr="5.0V unidirectional TVS diode (flash drive VBUS ESD/surge)",
        x=302.26, y=88.90,
        block="Flash Drive Port",
    )

    # ---- VBUS Power Switching, Current Limiting, Sense & Active Discharge ----
    # MCU Host 0.68 A Current Limiter (SY6280AAC always enabled -> feeds U9 TPS22917)
    add_comp(
        s, "U12", "SY6280AAC", "IC",
        "Package_TO_SOT_SMD:SOT-23-5",
        [
            pin(5, "IN", "power_in", "left", "+5V"),
            pin(4, "EN", "input", "left", "+5V"),
            pin(2, "GND", "power_in", "left", "GND"),
            pin(1, "OUT", "passive", "right", "VBUS_MCU_LIM"),
            pin(3, "ISET", "passive", "right", "VBUS_ISET"),
        ],
        mpn="SY6280AAC",
        lcsc="C55136",
        pkg="SOT-23-5",
        descr="Silergy 0.68A current-limited USB host eFuse (R46=10k -> 6800/10k=0.68A)",
        x=60.96, y=170.18,
        block="VBUS Power Mux",
    )
    add_R(s, "R46", "10k", "VBUS_ISET", "GND", 111.76, 177.80, block="VBUS Power Mux")
    add_C(s, "C33", "100uF", "+5V", "GND", 48.26, 200.66, "1206", block="VBUS Power Mux")
    add_C(s, "C34", "100nF", "+5V", "GND", 86.36, 200.66, "0402", block="VBUS Power Mux")
    add_C(s, "C37", "10uF", "VBUS_MCU_LIM", "GND", 124.46, 200.66, "0603", block="VBUS Power Mux")
    add_C(s, "C38", "100nF", "VBUS_MCU_LIM", "GND", 160.02, 200.66, "0402", block="VBUS Power Mux")

    # U9: MCU-side reverse-blocking load switch (TPS22917DBVR, QOD open, CT=1nF soft-start)
    add_comp(
        s, "U9", "TPS22917DBVR", "IC",
        "Package_TO_SOT_SMD:SOT-23-6",
        [
            pin(1, "VIN", "passive", "left", "VBUS_MCU_LIM"),
            pin(3, "ON", "input", "left", "EN_VBUS_MCU"),
            pin(2, "GND", "power_in", "left", "GND"),
            pin(6, "VOUT", "passive", "right", "VBUS_DRIVE"),
            pin(4, "CT", "passive", "right", "CT_MCU"),
            pin(5, "QOD", "no_connect", "right", None),
        ],
        mpn="TPS22917DBVR",
        lcsc="C2681320",
        pkg="SOT-23-6",
        descr="TI 2A true reverse-blocking load switch (MCU host -> VBUS_DRIVE, QOD open)",
        x=213.36, y=154.94,
        block="VBUS Power Mux",
    )
    add_R(s, "R47", "100k", "EN_VBUS_MCU", "GND", 160.02, 157.48, block="VBUS Power Mux")
    add_C(s, "C39", "1nF", "CT_MCU", "GND", 264.16, 157.48, "0402", block="VBUS Power Mux")

    # U10: Printer-side reverse-blocking load switch (TPS22917DBVR, QOD open, CT=1nF soft-start)
    add_comp(
        s, "U10", "TPS22917DBVR", "IC",
        "Package_TO_SOT_SMD:SOT-23-6",
        [
            pin(1, "VIN", "passive", "left", "VBUS_PRINTER"),
            pin(3, "ON", "input", "left", "EN_VBUS_PR"),
            pin(2, "GND", "power_in", "left", "GND"),
            pin(6, "VOUT", "passive", "right", "VBUS_DRIVE"),
            pin(4, "CT", "passive", "right", "CT_PR"),
            pin(5, "QOD", "no_connect", "right", None),
        ],
        mpn="TPS22917DBVR",
        lcsc="C2681320",
        pkg="SOT-23-6",
        descr="TI 2A true reverse-blocking load switch (Printer -> VBUS_DRIVE, QOD open)",
        x=213.36, y=195.58,
        block="VBUS Power Mux",
    )
    add_R(s, "R48", "100k", "EN_VBUS_PR", "GND", 160.02, 182.88, block="VBUS Power Mux")
    add_C(s, "C40", "1nF", "CT_PR", "GND", 264.16, 198.12, "0402", block="VBUS Power Mux")

    # Printer VBUS decoupling (<= 10uF upstream spec) & VBUS_DRIVE decoupling
    add_C(s, "C41", "10uF", "VBUS_PRINTER", "GND", 48.26, 231.14, "0603", block="VBUS Power Mux")
    add_C(s, "C42", "100nF", "VBUS_PRINTER", "GND", 86.36, 231.14, "0402", block="VBUS Power Mux")
    add_C(s, "C36", "22uF", "VBUS_DRIVE", "GND", 314.96, 152.40, "0805", block="VBUS Power Mux")
    add_C(s, "C43", "100nF", "VBUS_DRIVE", "GND", 360.68, 152.40, "0402", block="VBUS Power Mux")

    # Active + Passive VBUS Discharge (guarantees clean flash drive POR on handover)
    add_comp(
        s, "Q2", "AO3400A", "NMOS",
        "Package_TO_SOT_SMD:SOT-23",
        [
            pin(1, "G", "input", "left", "VBUS_DISCH_G"),
            pin(3, "D", "passive", "right", "VBUS_DISCH_D"),
            pin(2, "S", "passive", "right", "GND"),
        ],
        mpn="AO3400A",
        lcsc="C20917",
        pkg="SOT-23",
        descr="N-channel MOSFET for active VBUS_DRIVE discharge at handover",
        x=360.68, y=198.12,
        block="VBUS Discharge",
    )
    add_R(s, "R49", "220_0805", "VBUS_DRIVE", "VBUS_DISCH_D", 322.58, 172.72, block="VBUS Discharge", label_val="220")
    add_R(s, "R50", "100", "VBUS_DISCH", "VBUS_DISCH_G", 314.96, 198.12, block="VBUS Discharge")
    add_R(s, "R51", "100k", "VBUS_DISCH_G", "GND", 314.96, 215.90, block="VBUS Discharge")
    add_R(s, "R52", "10k", "VBUS_DRIVE", "GND", 360.68, 223.52, block="VBUS Discharge")

    # Printer VBUS Presence Sense (5V -> 2.5V nominal divider into ESP32-P4 GPIO24)
    add_R(s, "R53", "10k", "VBUS_PRINTER", "PR_VBUS_DET", 137.16, 231.14, block="VBUS Sense")
    add_R(s, "R54", "10k", "PR_VBUS_DET", "GND", 180.34, 231.14, block="VBUS Sense")
    add_C(s, "C44", "100nF", "PR_VBUS_DET", "GND", 223.52, 231.14, "0402", block="VBUS Sense")

    # =========================================================================
    # SHEET 4: mcu_io.kicad_sch (ESP32-P4-Core, Camera CSI, User I/O, Headers)
    # =========================================================================
    s = "mcu_io"

    mod_nets = {
        1: "ESP_EN",
        4: "BTN1",
        5: "BTN2",
        6: "LED_R",
        7: "LED_G",
        8: "USB_MUX_SEL",
        9: "EN_VBUS_MCU",
        10: "EN_VBUS_PR",
        11: "OUTLET_REQ",
        12: "FAULT_N",
        13: "PGOOD",
        14: "AUX1",
        15: "AUX2",
        16: "SERVO",
        17: "FAN_PWM",
        18: "TACH",
        19: "UART_TX",
        20: "GND",
        27: "GND",
        28: "CSI_D0_N",
        29: "CSI_D0_P",
        30: "CSI_CLK_P",
        31: "CSI_CLK_N",
        32: "CSI_D1_N",
        33: "CSI_D1_P",
        34: "GND",
        35: "MCU_USB_DM",
        36: "MCU_USB_DP",
        37: "PR_VBUS_DET",
        39: "USB_MUX_OE_N",
        40: "UART_RX",
        41: "CAM_SDA",
        42: "CAM_SCL",
        43: "CAM_EN",
        44: "BTN3",
        45: "LED_DIN",
        46: "CAM_IO1",
        47: "BOOT",
        49: "UART0_TX_M",
        50: "UART0_RX_M",
        51: "LDO_VO1",
        52: "LDO_VO2",
        53: "LDO_VO3",
        54: "LDO_VO4",
        55: "GND",
        56: "VBUS_DISCH",
        57: "MDIO",
        58: "TXEN",
        59: "TXD0",
        60: "TXD1",
        61: "PHY_RST",
        62: "REFCLK",
        63: "CRS_DV",
        64: "RXD0",
        65: "RXD1",
        66: "MDC",
        67: "EMMC_CLK",
        68: "EMMC_CMD",
        69: "EMMC_D0",
        70: "EMMC_D1",
        71: "EMMC_D2",
        72: "EMMC_D3",
        73: "GND",
        74: "+3V3",
        75: "+3V3",
        76: "+3V3",
    }
    mod_names = {
        1: "ESP_EN", 2: "GPIO0", 3: "GPIO1", 4: "GPIO2", 5: "GPIO3", 6: "GPIO4", 7: "GPIO5",
        8: "GPIO6", 9: "GPIO7", 10: "GPIO8", 11: "GPIO9", 12: "GPIO10", 13: "GPIO11",
        14: "GPIO12", 15: "GPIO13", 16: "GPIO20", 17: "GPIO21", 18: "GPIO22", 19: "GPIO23",
        20: "GND", 21: "DSI_D1_P", 22: "DSI_D1_N", 23: "DSI_CLK_N", 24: "DSI_CLK_P",
        25: "DSI_D0_P", 26: "DSI_D0_N", 27: "GND", 28: "CSI_D0_N", 29: "CSI_D0_P",
        30: "CSI_CLK_P", 31: "CSI_CLK_N", 32: "CSI_D1_N", 33: "CSI_D1_P", 34: "GND",
        35: "USBD_N", 36: "USBD_P", 37: "USB_FS_N/IO24", 38: "USB_FS_P/IO25", 39: "GPIO27",
        40: "GPIO28", 41: "GPIO29", 42: "GPIO30", 43: "GPIO31", 44: "GPIO32", 45: "GPIO33",
        46: "GPIO34", 47: "GPIO35", 48: "GPIO36", 49: "GPIO37", 50: "GPIO38",
        51: "LDO_VO1", 52: "LDO_VO2", 53: "LDO_VO3", 54: "LDO_VO4", 55: "GND",
        56: "GPIO26", 57: "GPIO39", 58: "GPIO40", 59: "GPIO41", 60: "GPIO42", 61: "GPIO43",
        62: "GPIO44", 63: "GPIO45", 64: "GPIO46", 65: "GPIO47", 66: "GPIO48", 67: "GPIO49",
        68: "GPIO50", 69: "GPIO51", 70: "GPIO52", 71: "GPIO53", 72: "GPIO54", 73: "GND",
        74: "VBAT", 75: "3V3", 76: "3V3",
    }
    u1_pins = []
    for n in range(1, 77):
        net = mod_nets.get(n)
        if net in ("GND", "+3V3"):
            et = "power_in"
        elif net and net.startswith("LDO"):
            et = "power_out"
        elif net is None:
            et = "no_connect"
        else:
            et = "bidirectional"
        side = "left" if n <= 38 else "right"
        u1_pins.append(pin(n, mod_names[n], et, side, net))

    add_comp(
        s, "U1", "ESP32-P4-Core", "IC",
        "dhsd:ESP32-P4-Core",
        u1_pins,
        mpn="Waveshare ESP32-P4-Core",
        lcsc="NOT_ON_LCSC",
        pkg="Module 24x20mm 76P",
        descr="Waveshare ESP32-P4-Core (16MB flash, 32MB PSRAM, native USB 2.0 HS OTG Host)",
        x=78.74, y=111.76,
        lcsc_flag="NON-LCSC: source direct from Waveshare (100-pc quote open)",
        block="MCU Module",
    )

    # Module decoupling, LDO caps, reset/boot
    add_C(s, "C7", "10uF", "+3V3", "GND", 43.18, 193.04, "0603", block="MCU Module")
    add_C(s, "C8", "100nF", "+3V3", "GND", 78.74, 193.04, "0402", block="MCU Module")
    add_C(s, "C9", "1uF", "+3V3", "GND", 114.30, 193.04, "0402", block="MCU Module")
    for i, net in enumerate(("LDO_VO1", "LDO_VO2", "LDO_VO3", "LDO_VO4")):
        add_C(s, f"C{10+i}", "1uF", net, "GND", 43.18 + i * 33.02, 210.82, "0402", block="MCU Module")
    add_R(s, "R12", "10k", "ESP_EN", "+3V3", 43.18, 228.60, block="MCU Module")
    add_C(s, "C14", "1uF", "ESP_EN", "GND", 86.36, 228.60, "0402", block="MCU Module")
    add_R(s, "R13", "10k", "BOOT", "+3V3", 129.54, 228.60, block="MCU Module")

    # Tactile switches & pull-ups
    for i, (ref, net) in enumerate((("SW1", "BTN1"), ("SW2", "BTN2"), ("SW3", "BTN3"), ("SW4", "BOOT"), ("SW5", "ESP_EN"))):
        add_comp(
            s, ref, "SW", "SW",
            "dhsd:SW_3x2",
            [pin(1, "1", "passive", "left", net), pin(2, "2", "passive", "right", "GND")],
            mpn="1TS015A-2400-0600-CT",
            lcsc="C256107",
            pkg="SMD 3x2mm",
            descr="Tactile switch 3x2mm SMD",
            x=185.42 + i * 38.10, y=43.18,
            block="Buttons & LEDs",
        )
    add_R(s, "R15", "10k", "BTN1", "+3V3", 185.42, 58.42, block="Buttons & LEDs")
    add_R(s, "R16", "10k", "BTN2", "+3V3", 223.52, 58.42, block="Buttons & LEDs")
    add_R(s, "R17", "10k", "BTN3", "+3V3", 261.62, 58.42, block="Buttons & LEDs")

    # Status LEDs (Red/Green)
    add_R(s, "R18", "1k", "LED_R", "LED_R_A", 304.80, 58.42, block="Buttons & LEDs")
    add_comp(
        s, "LED1", "RED", "LED",
        "LED_SMD:LED_0603_1608Metric",
        [pin(2, "A", "passive", "left", "LED_R_A"), pin(1, "K", "passive", "right", "GND")],
        mpn="KT-0603R", lcsc="C2286", pkg="0603", descr="Red status LED 0603",
        x=347.98, y=58.42, block="Buttons & LEDs",
    )
    add_R(s, "R19", "1k", "LED_G", "LED_G_A", 304.80, 71.12, block="Buttons & LEDs")
    add_comp(
        s, "LED2", "GREEN", "LED",
        "LED_SMD:LED_0603_1608Metric",
        [pin(2, "A", "passive", "left", "LED_G_A"), pin(1, "K", "passive", "right", "GND")],
        mpn="KT-0603G", lcsc="C12624", pkg="0603", descr="Green status LED 0603",
        x=347.98, y=71.12, block="Buttons & LEDs",
    )

    # WS2812B-2020 5V LED chain + 74AHCT1G125 level shifter
    add_comp(
        s, "U8", "SN74AHCT1G125", "IC",
        "Package_TO_SOT_SMD:SOT-23-5",
        [
            pin(1, "OE#", "input", "left", "GND"),
            pin(2, "A", "input", "left", "LED_DIN"),
            pin(3, "GND", "power_in", "left", "GND"),
            pin(5, "VCC", "power_in", "right", "+5V"),
            pin(4, "Y", "output", "right", "LED_Y"),
        ],
        mpn="SN74AHCT1G125DBVR",
        lcsc="C7484",
        pkg="SOT-23-5",
        descr="TI 3.3V-to-5V TTL-input buffer for WS2812B data",
        x=187.96, y=104.14,
        block="WS2812B Chain",
    )
    add_C(s, "C45", "100nF", "+5V", "GND", 187.96, 124.46, "0402", block="WS2812B Chain")
    add_R(s, "R20", "100", "LED_Y", "LED_DATA", 226.06, 104.14, block="WS2812B Chain")
    chain = ["LED_DATA", "LED_D34", "LED_D45", "LED_D56"]
    for i, ref in enumerate(("LED3", "LED4", "LED5", "LED6")):
        nxt = None if i == 3 else chain[i + 1]
        et = "no_connect" if nxt is None else "output"
        add_comp(
            s, ref, "WS2812B-2020", "IC",
            "dhsd:WS2812B-2020-V6",
            [
                pin(3, "DI", "input", "left", chain[i]),
                pin(2, "GND", "power_in", "left", "GND"),
                pin(4, "VDD", "power_in", "right", "+5V"),
                pin(1, "DO", et, "right", nxt),
            ],
            mpn="WS2812B-2020-V6",
            lcsc="C52917434",
            pkg="SMD2020-4P",
            descr="Addressable RGB LED (5V powered)",
            x=264.16 + i * 38.10, y=104.14,
            block="WS2812B Chain",
        )
        add_C(s, f"C{15+i}", "100nF", "+5V", "GND", 264.16 + i * 38.10, 124.46, "0402", block="WS2812B Chain")
    add_C(s, "C19", "10uF", "+5V", "GND", 226.06, 124.46, "0603", block="WS2812B Chain")

    # 12 V Blower Fan Driver (J5, Q1, D1)
    add_comp(
        s, "J5", "FAN_12V", "IC",
        "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal",
        [
            pin(1, "GND", "passive", "left", "GND"),
            pin(2, "+12V", "passive", "left", "+12V"),
            pin(3, "TACH", "passive", "right", "TACH"),
            pin(4, "PWM", "passive", "right", "FAN_PWM_PIN"),
        ],
        mpn="KF2510-4AGW-GW",
        lcsc="C722747",
        pkg="1x4 2.54mm RA THT",
        descr="4-pin 12V PWM blower header",
        x=185.42, y=160.02,
        block="Fan / Servo / Aux",
    )
    add_comp(
        s, "Q1", "AO3400A", "NMOS",
        "Package_TO_SOT_SMD:SOT-23",
        [
            pin(1, "G", "input", "left", "FAN_GATE"),
            pin(3, "D", "passive", "right", "FAN_PWM_PIN"),
            pin(2, "S", "passive", "right", "GND"),
        ],
        mpn="AO3400A", lcsc="C20917", pkg="SOT-23", descr="N-MOSFET open-drain fan PWM driver",
        x=236.22, y=160.02, block="Fan / Servo / Aux",
    )
    add_R(s, "R21", "100", "FAN_PWM", "FAN_GATE", 236.22, 177.80, block="Fan / Servo / Aux")
    add_R(s, "R22", "100k", "FAN_GATE", "GND", 274.32, 177.80, block="Fan / Servo / Aux")
    add_R(s, "R23", "10k", "FAN_PWM_PIN", "+5V", 185.42, 177.80, block="Fan / Servo / Aux")
    add_R(s, "R24", "10k", "TACH", "+3V3", 185.42, 190.50, block="Fan / Servo / Aux")
    add_comp(
        s, "D1", "PMEG4030ER", "D",
        "Diode_SMD:Nexperia_CFP3_SOD-123W",
        [pin(1, "K", "passive", "left", "+12V"), pin(2, "A", "passive", "right", "GND")],
        mpn="PMEG4030ER/8X", lcsc="C458147", pkg="SOD-123W", descr="40V 3A Schottky flyback/clamp diode on +12V",
        x=274.32, y=160.02, block="Fan / Servo / Aux",
    )

    # Servo, Aux, UART0 Program Headers
    add_comp(
        s, "J6", "SERVO", "IC",
        "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Horizontal",
        [
            pin(1, "SIG", "passive", "left", "SERVO"),
            pin(2, "+5V", "passive", "left", "+5V"),
            pin(3, "GND", "passive", "right", "GND"),
        ],
        mpn="PZ254R-11-03P", lcsc="C492411", pkg="1x3 2.54mm RA THT", descr="3-pin servo header",
        x=193.04, y=218.44, block="Fan / Servo / Aux",
    )
    add_comp(
        s, "J7", "AUX", "IC",
        "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal",
        [
            pin(1, "+5V", "passive", "left", "+5V"),
            pin(2, "GND", "passive", "left", "GND"),
            pin(3, "IO1", "passive", "right", "AUX1"),
            pin(4, "IO2", "passive", "right", "AUX2"),
        ],
        mpn="PZ254R-11-04P", lcsc="C492412", pkg="1x4 2.54mm RA THT", descr="4-pin auxiliary GPIO header",
        x=241.30, y=218.44, block="Fan / Servo / Aux",
    )
    add_comp(
        s, "J8", "UART0_PROG", "IC",
        "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal",
        [
            pin(1, "GND", "passive", "left", "GND"),
            pin(4, "+3V3", "passive", "left", "+3V3"),
            pin(2, "TX", "passive", "right", "UART0_TX"),
            pin(3, "RX", "passive", "right", "UART0_RX"),
        ],
        mpn="PZ254R-11-04P", lcsc="C492412", pkg="1x4 2.54mm RA THT", descr="4-pin UART0 programming header",
        x=289.56, y=218.44, block="Fan / Servo / Aux",
    )
    add_R(s, "R25", "1k", "UART0_TX_M", "UART0_TX", 236.22, 238.76, block="Fan / Servo / Aux")
    add_R(s, "R26", "1k", "UART0_RX_M", "UART0_RX", 289.56, 238.76, block="Fan / Servo / Aux")

    # Camera 15-pin Raspberry Pi CSI Connector (grouped cleanly: CSI signals on left, control + grouped power on right)
    cam_left = [
        pin(2, "CSI_D0_N", "passive", "left", "CSI_D0_N"),
        pin(3, "CSI_D0_P", "passive", "left", "CSI_D0_P"),
        pin(5, "CSI_D1_N", "passive", "left", "CSI_D1_N"),
        pin(6, "CSI_D1_P", "passive", "left", "CSI_D1_P"),
        pin(8, "CSI_CLK_N", "passive", "left", "CSI_CLK_N"),
        pin(9, "CSI_CLK_P", "passive", "left", "CSI_CLK_P"),
        pin(11, "CAM_EN", "passive", "left", "CAM_EN"),
        pin(12, "CAM_IO1", "passive", "left", "CAM_IO1"),
        pin(13, "CAM_SCL", "passive", "left", "CAM_SCL"),
        pin(14, "CAM_SDA", "passive", "left", "CAM_SDA"),
    ]
    cam_right = [
        pin(15, "3V3", "power_in", "right", "+3V3"),
        pin(1, "GND_1", "power_in", "right", "GND"),
        pin(4, "GND_4", "power_in", "right", "GND"),
        pin(7, "GND_7", "power_in", "right", "GND"),
        pin(10, "GND_10", "power_in", "right", "GND"),
        pin(16, "SH1", "power_in", "right", "GND"),
        pin(17, "SH2", "power_in", "right", "GND"),
    ]
    add_comp(
        s, "J3", "CAM_CSI_15P", "IC",
        "dhsd:AFA07-S15FCA-00",
        cam_left + cam_right,
        mpn="AFA07-S15FCA-00",
        lcsc="C262721",
        pkg="15P 1.0mm FPC RA",
        descr="15-pin 1.0mm MIPI-CSI camera FPC (Raspberry Pi pinout)",
        x=360.68, y=180.34,
        block="Camera CSI",
    )
    add_R(s, "R43", "10k", "CAM_SDA", "+3V3", 342.90, 223.52, block="Camera CSI")
    add_R(s, "R44", "10k", "CAM_SCL", "+3V3", 375.92, 223.52, block="Camera CSI")

    # =========================================================================
    # SHEET 5: eth_emmc.kicad_sch (IP101GRI Ethernet PHY & 8 GB eMMC Cache)
    # =========================================================================
    s = "eth_emmc"

    phy_map = {
        1: ("TXER", "passive", "GND"),
        2: ("X1", "passive", "XTAL_IN"),
        3: ("X2", "passive", "XTAL_OUT"),
        4: ("COL/RMII", "passive", "RMII_STRAP"),
        5: ("TXEN", "input", "TXEN"),
        6: ("TXD3", "passive", "GND"),
        7: ("TXD2", "passive", "GND"),
        8: ("TXD1", "input", "TXD1"),
        9: ("TXD0", "input", "TXD0"),
        10: ("CLKI", "input", "CLK50"),
        11: ("LED0", "passive", "PHY_LED0"),
        12: ("LED3", "passive", "PHY_LED3"),
        13: ("VDDIO", "power_in", "+3V3"),
        14: ("CLKO", "output", "CLK50"),
        15: ("RXD3", "no_connect", None),
        16: ("RXD2", "no_connect", None),
        17: ("RXD1", "output", "RXD1_P"),
        18: ("RXD0", "output", "RXD0_P"),
        19: ("CRS_DV", "output", "CRS_P"),
        20: ("CRS", "no_connect", None),
        21: ("RXER", "no_connect", None),
        22: ("MDC", "input", "MDC"),
        23: ("MDIO", "bidirectional", "MDIO"),
        24: ("TEST", "passive", "GND"),
        25: ("ISET", "passive", "ISET"),
        26: ("MDI_RN", "passive", "RD_N"),
        27: ("MDI_RP", "passive", "RD_P"),
        28: ("REGOUT", "power_out", "REGOUT"),
        29: ("MDI_TN", "passive", "TD_N"),
        30: ("MDI_TP", "passive", "TD_P"),
        31: ("AVDD", "power_in", "+3V3"),
        32: ("RESET_N", "input", "PHY_RST"),
        33: ("EP", "power_in", "GND"),
    }
    phy_pins = [
        pin(n, phy_map[n][0], phy_map[n][1], "left" if n <= 16 else "right", phy_map[n][2])
        for n in range(1, 34)
    ]
    add_comp(
        s, "U7", "IP101GRI", "IC",
        "Package_DFN_QFN:QFN-32-1EP_4x4mm_P0.4mm_EP2.65x2.65mm",
        phy_pins,
        mpn="IP101GRI",
        lcsc="C910373",
        pkg="QFN-32-EP (4x4mm)",
        descr="IC Plus 10/100 Ethernet RMII PHY",
        x=78.74, y=83.82,
        block="Ethernet PHY",
    )
    add_comp(
        s, "Y1", "25MHz", "IC",
        "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
        [
            pin(1, "X1", "passive", "left", "XTAL_IN"),
            pin(2, "GND1", "passive", "left", "GND"),
            pin(3, "X2", "passive", "right", "XTAL_OUT"),
            pin(4, "GND2", "passive", "right", "GND"),
        ],
        mpn="X322525MOB4SI", lcsc="C9006", pkg="SMD3225-4P", descr="25 MHz crystal for IP101GRI PHY",
        x=60.96, y=154.94, block="Ethernet PHY",
    )
    add_C(s, "C20", "22pF", "XTAL_IN", "GND", 43.18, 177.80, "0402", block="Ethernet PHY")
    add_C(s, "C21", "22pF", "XTAL_OUT", "GND", 81.28, 177.80, "0402", block="Ethernet PHY")

    # RMII series 33 ohm & strap/bias resistors
    add_R(s, "R27", "33", "RXD0_P", "RXD0", 142.24, 53.34, block="Ethernet PHY")
    add_R(s, "R28", "33", "RXD1_P", "RXD1", 142.24, 66.04, block="Ethernet PHY")
    add_R(s, "R29", "33", "CRS_P", "CRS_DV", 142.24, 78.74, block="Ethernet PHY")
    add_R(s, "R30", "33", "CLK50", "REFCLK", 142.24, 91.44, block="Ethernet PHY")

    add_R(s, "R31", "4.7k", "RMII_STRAP", "+3V3", 142.24, 109.22, block="Ethernet PHY")
    add_R(s, "R32", "4.7k", "PHY_LED0", "GND", 142.24, 121.92, block="Ethernet PHY")
    add_R(s, "R33", "4.7k", "PHY_LED3", "GND", 142.24, 134.62, block="Ethernet PHY")
    add_R(s, "R34", "4.7k", "MDIO", "+3V3", 142.24, 147.32, block="Ethernet PHY")
    add_R(s, "R35", "6.19k", "ISET", "GND", 142.24, 160.02, block="Ethernet PHY")
    add_R(s, "R36", "10k", "PHY_RST", "+3V3", 142.24, 172.72, block="Ethernet PHY")
    add_C(s, "C22", "1uF", "PHY_RST", "GND", 142.24, 185.42, "0402", block="Ethernet PHY")

    # PHY decoupling
    add_C(s, "C23", "100nF", "+3V3", "GND", 43.18, 200.66, "0402", block="Ethernet PHY")
    add_C(s, "C24", "100nF", "+3V3", "GND", 76.20, 200.66, "0402", block="Ethernet PHY")
    add_C(s, "C25", "10uF", "REGOUT", "GND", 109.22, 200.66, "0603", block="Ethernet PHY")
    add_C(s, "C26", "100nF", "REGOUT", "GND", 142.24, 200.66, "0402", block="Ethernet PHY")
    add_C(s, "C27", "100nF", "+3V3", "GND", 175.26, 200.66, "0402", block="Ethernet PHY")

    # RJ45 with magnetics
    add_comp(
        s, "J2", "HR911105A", "IC",
        "Connector_RJ:RJ45_Hanrun_HR911105A_Horizontal",
        [
            pin(1, "TD+", "passive", "left", "TD_P"),
            pin(2, "TD-", "passive", "left", "TD_N"),
            pin(3, "RD+", "passive", "left", "RD_P"),
            pin(4, "TCT", "passive", "left", "+3V3"),
            pin("SH", "SH", "passive", "left", "GND"),
            pin(5, "RCT", "passive", "right", "+3V3"),
            pin(6, "RD-", "passive", "right", "RD_N"),
            pin(7, "NC", "no_connect", "right", None),
            pin(8, "LED", "no_connect", "right", None),
            pin(9, "L1", "no_connect", "right", None),
            pin(10, "L2", "no_connect", "right", None),
            pin(11, "L3", "no_connect", "right", None),
            pin(12, "L4", "no_connect", "right", None),
        ],
        mpn="HR911105A", lcsc="C12074", pkg="RJ45 THT", descr="Hanrun RJ45 jack with integrated magnetics",
        x=198.12, y=73.66, block="Ethernet PHY",
    )

    # 8 GB eMMC cache (Kioxia THGBMJG6C1LBAIL, 3.3 V VCC & VCCQ)
    signal = {
        "DAT0": "EMMC_D0", "DAT1": "EMMC_D1", "DAT2": "EMMC_D2", "DAT3": "EMMC_D3",
        "DAT4": None, "DAT5": None, "DAT6": None, "DAT7": None,
        "CLK": "EMMC_CLK", "CMD": "EMMC_CMD", "DS": None, "RST_n": "EMMC_RST",
        "VDDi": "EMMC_VDDI", "VCC": "+3V3", "VCCQ": "+3V3", "VSS": "GND", "VSSQ": "GND",
    }
    epins = []
    for num, name in emmc_balls():
        if name not in signal:
            continue
        net = signal[name]
        if net is None:
            et, side = "no_connect", "right"
        elif net in ("GND", "+3V3"):
            et, side = "power_in", "right"
        elif name == "VDDi":
            et, side = "passive", "right"
        elif name == "CLK":
            et, side = "input", "left"
        elif name == "RST_n":
            et, side = "input", "left"
        else:
            et, side = "bidirectional", "left"
        epins.append(pin(num, f"{name}_{num}" if net in ("GND", "+3V3") else name, et, side, net))
    # Group right-side pins cleanly by net (NC, VDDi, +3V3 bus, GND bus) so power busses never collide
    def epin_sort_key(p):
        if p[3] == "left":
            return (0, 0, p[0])
        net = p[4]
        if net is None:
            grp = 0
        elif net == "EMMC_VDDI":
            grp = 1
        elif net == "+3V3":
            grp = 2
        else:
            grp = 3
        return (1, grp, p[0])

    epins.sort(key=epin_sort_key)

    add_comp(
        s, "U6", "THGBMJG6C1LBAIL", "IC",
        "dhsd:THGBMJG6C1LBAIL",
        epins,
        mpn="THGBMJG6C1LBAIL",
        lcsc="C524518",
        pkg="FBGA-153 (11.5x13mm)",
        descr="Kioxia 8GB eMMC 5.1 cache (3.3V VCC & VCCQ, 4-bit)",
        x=312.42, y=96.52,
        block="8GB eMMC Cache",
    )
    for i, (net, ref) in enumerate((
        ("EMMC_CMD", "R37"), ("EMMC_D0", "R38"), ("EMMC_D1", "R39"),
        ("EMMC_D2", "R40"), ("EMMC_D3", "R41"), ("EMMC_RST", "R42"),
    )):
        add_R(s, ref, "10k", net, "+3V3", 266.70 + (i % 3) * 48.26, 175.26 + (i // 3) * 15.24, block="8GB eMMC Cache")

    add_C(s, "C28", "4.7uF", "+3V3", "GND", 254.00, 210.82, "0402", block="8GB eMMC Cache")
    add_C(s, "C29", "100nF", "+3V3", "GND", 287.02, 210.82, "0402", block="8GB eMMC Cache")
    add_C(s, "C30", "4.7uF", "+3V3", "GND", 320.04, 210.82, "0402", block="8GB eMMC Cache")
    add_C(s, "C31", "100nF", "+3V3", "GND", 353.06, 210.82, "0402", block="8GB eMMC Cache")
    add_C(s, "C32", "1uF", "EMMC_VDDI", "GND", 254.00, 226.06, "0402", block="8GB eMMC Cache")


# ---------------------------------------------------------------------------
# Clean KiCad 10 Symbol Graphics (Proper Passive/Active Shapes + IC Boxes)
# ---------------------------------------------------------------------------

def sexp_pin(num, name, etype, x, y, angle, length=2.54, hide_name=False):
    name_block = f'(name "{esc(name)}" (effects (font (size 1.016 1.016))' + (" (hide yes)" if hide_name else "") + "))"
    return (
        f'\t\t\t(pin {etype} line\n'
        f'\t\t\t\t(at {r4(x)} {r4(y)} {angle})\n'
        f'\t\t\t\t(length {r4(length)})\n'
        f'\t\t\t\t{name_block}\n'
        f'\t\t\t\t(number "{esc(num)}" (effects (font (size 1.016 1.016))))\n'
        f'\t\t\t)'
    )


def compute_ic_geometry(comp):
    left = [p for p in comp["pins"] if p[3] == "left"]
    right = [p for p in comp["pins"] if p[3] == "right"]
    n = max(len(left), len(right), 1)
    height = (n - 1) * 2.54 + 5.08
    # Choose compact grid-aligned half-width based on longest pin names
    max_l = max((len(p[1]) for p in left), default=0)
    max_r = max((len(p[1]) for p in right), default=0)
    min_w = (max_l + max_r) * 1.15 + 5.08
    width = max(15.24, snap(min_w, 5.08))
    if n > 20:
        width = max(width, 35.56)
    return left, right, width, height


def emit_lib_symbol(comp) -> str:
    kind = comp["kind"]
    sym_name = comp["ref"]
    lib = f"dhsd_usb:{sym_name}"
    comp["lib"] = lib
    pin_at = {}
    graphics = []
    pins_sexp = []

    if kind == "R":
        # Compact IEC resistor rectangle, pins at (-5.08, 0) and (+5.08, 0)
        w, h = 5.08, 2.032
        comp["box"] = (w, h)
        comp["ref_off"] = (0, 2.54)
        comp["val_off"] = (0, -2.54)
        pin_at["1"] = (-5.08, 0, 0)     # tip at -5.08, points right (0 deg) into body at -2.54
        pin_at["2"] = (5.08, 0, 180)    # tip at +5.08, points left (180 deg) into body at +2.54
        graphics.append(
            f'\t\t\t\t(rectangle (start -2.54 1.016) (end 2.54 -1.016)\n'
            f'\t\t\t\t\t(stroke (width 0.254) (type default)) (fill (type background))\n'
            f'\t\t\t\t)'
        )
        for p in comp["pins"]:
            px, py, ang = pin_at[p[0]]
            pins_sexp.append(sexp_pin(p[0], p[1], p[2], px, py, ang, length=2.54, hide_name=True))

    elif kind == "C":
        # Parallel-plate capacitor, pins at (-5.08, 0) and (+5.08, 0)
        w, h = 5.08, 3.81
        comp["box"] = (w, h)
        comp["ref_off"] = (0, 3.048)
        comp["val_off"] = (0, -3.048)
        pin_at["1"] = (-5.08, 0, 0)
        pin_at["2"] = (5.08, 0, 180)
        graphics.append(
            '\t\t\t\t(polyline (pts (xy -2.54 0) (xy -0.635 0)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '\t\t\t\t(polyline (pts (xy 0.635 0) (xy 2.54 0)) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '\t\t\t\t(polyline (pts (xy -0.635 1.905) (xy -0.635 -1.905)) (stroke (width 0.381) (type default)) (fill (type none)))\n'
            '\t\t\t\t(polyline (pts (xy 0.635 1.905) (xy 0.635 -1.905)) (stroke (width 0.381) (type default)) (fill (type none)))'
        )
        for p in comp["pins"]:
            px, py, ang = pin_at[p[0]]
            pins_sexp.append(sexp_pin(p[0], p[1], p[2], px, py, ang, length=2.54, hide_name=True))

    elif kind == "L":
        # Inductor arcs, pins at (-7.62, 0) and (+7.62, 0)
        w, h = 10.16, 3.81
        comp["box"] = (w, h)
        comp["ref_off"] = (0, 3.048)
        comp["val_off"] = (0, -2.54)
        pin_at["1"] = (-7.62, 0, 0)
        pin_at["2"] = (7.62, 0, 180)
        for ax in (-5.08, -2.54, 0.0, 2.54):
            graphics.append(
                f'\t\t\t\t(arc (start {r4(ax)} 0) (mid {r4(ax+1.27)} 1.27) (end {r4(ax+2.54)} 0)\n'
                f'\t\t\t\t\t(stroke (width 0.254) (type default)) (fill (type none))\n'
                f'\t\t\t\t)'
            )
        for p in comp["pins"]:
            px, py, ang = pin_at[p[0]]
            pins_sexp.append(sexp_pin(p[0], p[1], p[2], px, py, ang, length=2.54, hide_name=True))

    elif kind in ("D", "LED"):
        # Diode / LED horizontal, left pin (-5.08, 0), right pin (+5.08, 0)
        w, h = 5.08, 3.81
        comp["box"] = (w, h)
        comp["ref_off"] = (0, 3.048)
        comp["val_off"] = (0, -3.048)
        p_left = [p for p in comp["pins"] if p[3] == "left"][0]
        p_right = [p for p in comp["pins"] if p[3] == "right"][0]
        pin_at[p_left[0]] = (-5.08, 0, 0)
        pin_at[p_right[0]] = (5.08, 0, 180)
        # If left is K (cathode), bar on left, triangle pointing left; else bar on right
        if p_left[1] == "K":
            graphics.append(
                '\t\t\t\t(polyline (pts (xy -1.27 1.27) (xy -1.27 -1.27)) (stroke (width 0.305) (type default)) (fill (type none)))\n'
                '\t\t\t\t(polyline (pts (xy 1.27 1.27) (xy -1.27 0) (xy 1.27 -1.27) (xy 1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type background)))\n'
                '\t\t\t\t(polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0.254) (type default)) (fill (type none)))'
            )
        else:
            graphics.append(
                '\t\t\t\t(polyline (pts (xy 1.27 1.27) (xy 1.27 -1.27)) (stroke (width 0.305) (type default)) (fill (type none)))\n'
                '\t\t\t\t(polyline (pts (xy -1.27 1.27) (xy 1.27 0) (xy -1.27 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type background)))\n'
                '\t\t\t\t(polyline (pts (xy -2.54 0) (xy 2.54 0)) (stroke (width 0.254) (type default)) (fill (type none)))'
            )
        if kind == "LED":
            graphics.append(
                '\t\t\t\t(polyline (pts (xy -0.5 1.7) (xy 0.7 2.9)) (stroke (width 0.2) (type default)) (fill (type none)))\n'
                '\t\t\t\t(polyline (pts (xy 0.8 1.5) (xy 2.0 2.7)) (stroke (width 0.2) (type default)) (fill (type none)))'
            )
        for p in comp["pins"]:
            px, py, ang = pin_at[p[0]]
            pins_sexp.append(sexp_pin(p[0], p[1], p[2], px, py, ang, length=2.54, hide_name=True))

    elif kind == "SW":
        w, h = 5.08, 3.81
        comp["box"] = (w, h)
        comp["ref_off"] = (0, 3.048)
        comp["val_off"] = (0, -2.54)
        pin_at["1"] = (-5.08, 0, 0)
        pin_at["2"] = (5.08, 0, 180)
        graphics.append(
            '\t\t\t\t(circle (center -2.032 0) (radius 0.508) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '\t\t\t\t(circle (center 2.032 0) (radius 0.508) (stroke (width 0.254) (type default)) (fill (type none)))\n'
            '\t\t\t\t(polyline (pts (xy -1.524 0.254) (xy 1.778 1.524)) (stroke (width 0.254) (type default)) (fill (type none)))'
        )
        for p in comp["pins"]:
            px, py, ang = pin_at[p[0]]
            pins_sexp.append(sexp_pin(p[0], p[1], p[2], px, py, ang, length=2.54, hide_name=True))

    elif kind == "NMOS":
        w, h = 10.16, 7.62
        comp["box"] = (w, h)
        comp["ref_off"] = (0, 5.08)
        comp["val_off"] = (0, -5.08)
        pin_at["1"] = (-7.62, 0, 0)        # G
        pin_at["3"] = (7.62, 2.54, 180)    # D
        pin_at["2"] = (7.62, -2.54, 180)   # S
        graphics.append(
            '\t\t\t\t(rectangle (start -5.08 3.81) (end 5.08 -3.81) (stroke (width 0.254) (type default)) (fill (type background)))'
        )
        for p in comp["pins"]:
            px, py, ang = pin_at[p[0]]
            pins_sexp.append(sexp_pin(p[0], p[1], p[2], px, py, ang, length=2.54, hide_name=False))

    else:
        # Clean IC / Connector block
        left, right, width, height = compute_ic_geometry(comp)
        comp["box"] = (width, height)
        comp["ref_off"] = (0, height / 2 + 1.524)
        comp["val_off"] = (0, -height / 2 - 1.524)

        def ys(k):
            if k == 0:
                return []
            # Keep every pin y strictly on 2.54 mm grid!
            top = snap((k - 1) * 2.54 / 2, 2.54)
            return [round(top - i * 2.54, 4) for i in range(k)]

        # Recompute box top/bottom to snugly frame snapped pins
        ly = ys(len(left))
        ry = ys(len(right))
        all_y = ly + ry
        y_top = max(all_y) + 2.54 if all_y else 2.54
        y_bot = min(all_y) - 2.54 if all_y else -2.54
        comp["box"] = (width, y_top - y_bot)
        comp["ref_off"] = (0, y_top + 1.524)
        comp["val_off"] = (0, y_bot - 1.524)

        for p, py in zip(left, ly):
            pin_at[p[0]] = (-width / 2 - 2.54, py, 0)
        for p, py in zip(right, ry):
            pin_at[p[0]] = (width / 2 + 2.54, py, 180)

        graphics.append(
            f'\t\t\t\t(rectangle (start {r4(-width/2)} {r4(y_top)}) (end {r4(width/2)} {r4(y_bot)})\n'
            f'\t\t\t\t\t(stroke (width 0.254) (type default))\n'
            f'\t\t\t\t\t(fill (type background))\n'
            f'\t\t\t\t)'
        )
        for p in comp["pins"]:
            px, py, ang = pin_at[p[0]]
            pins_sexp.append(sexp_pin(p[0], p[1], p[2], px, py, ang, length=2.54, hide_name=False))

    comp["pin_at"] = pin_at
    ref_prefix = "".join(ch for ch in comp["ref"] if ch.isalpha())
    rx, ry_off = comp["ref_off"]
    vx, vy_off = comp["val_off"]

    lines = [
        f'\t\t(symbol "{lib}"',
        "\t\t\t(pin_names (offset 1.016))",
        "\t\t\t(exclude_from_sim no)",
        "\t\t\t(in_bom yes)",
        "\t\t\t(on_board yes)",
        f'\t\t\t(property "Reference" "{ref_prefix}" (at {r4(rx)} {r4(ry_off)} 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)))",
        "\t\t\t)",
        f'\t\t\t(property "Value" "{esc(comp["value"])}" (at {r4(vx)} {r4(vy_off)} 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)))",
        "\t\t\t)",
        f'\t\t\t(property "Footprint" "{esc(comp["footprint"])}" (at 0 0 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))",
        "\t\t\t)",
        '\t\t\t(property "Datasheet" "" (at 0 0 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))",
        "\t\t\t)",
        f'\t\t\t(property "Description" "{esc(comp["descr"])}" (at 0 0 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))",
        "\t\t\t)",
        f'\t\t\t(symbol "{sym_name}_0_1"',
        *graphics,
        "\t\t\t)",
        f'\t\t\t(symbol "{sym_name}_1_1"',
        *pins_sexp,
        "\t\t\t)",
        "\t\t)",
    ]
    return "\n".join(lines)


def emit_power_symbols() -> str:
    out = []
    # GND symbol (downward triangle)
    out.append(
        '''\t\t(symbol "dhsd_usb:GND"
\t\t\t(power)
\t\t\t(pin_names (offset 0) (hide yes))
\t\t\t(exclude_from_sim no)
\t\t\t(in_bom no)
\t\t\t(on_board no)
\t\t\t(property "Reference" "#PWR" (at 0 -5.08 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(property "Value" "GND" (at 0 -3.556 0)
\t\t\t\t(effects (font (size 1.016 1.016)))
\t\t\t)
\t\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t\t(symbol "GND_0_1"
\t\t\t\t(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) (xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27))
\t\t\t\t\t(stroke (width 0.254) (type default)) (fill (type none)))
\t\t\t)
\t\t\t(symbol "GND_1_1"
\t\t\t\t(pin power_in line (at 0 0 270) (length 0) (hide yes)
\t\t\t\t\t(name "GND" (effects (font (size 1.27 1.27))))
\t\t\t\t\t(number "1" (effects (font (size 1.27 1.27))))
\t\t\t\t)
\t\t\t)
\t\t)'''
    )
    for name in ("+3V3", "+5V", "+12V"):
        out.append(
            f'''\t\t(symbol "dhsd_usb:{name}"
\t\t\t(power)
\t\t\t(pin_names (offset 0) (hide yes))
\t\t\t(exclude_from_sim no)
\t\t\t(in_bom no)
\t\t\t(on_board no)
\t\t\t(property "Reference" "#PWR" (at 0 5.08 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(property "Value" "{name}" (at 0 3.048 0)
\t\t\t\t(effects (font (size 1.016 1.016)))
\t\t\t)
\t\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t\t(symbol "{name}_0_1"
\t\t\t\t(polyline (pts (xy 0 0) (xy 0 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
\t\t\t\t(polyline (pts (xy -1.016 1.27) (xy 1.016 1.27)) (stroke (width 0.305) (type default)) (fill (type none)))
\t\t\t)
\t\t\t(symbol "{name}_1_1"
\t\t\t\t(pin power_in line (at 0 0 90) (length 0) (hide yes)
\t\t\t\t\t(name "{name}" (effects (font (size 1.27 1.27))))
\t\t\t\t\t(number "1" (effects (font (size 1.27 1.27))))
\t\t\t\t)
\t\t\t)
\t\t)'''
        )
    out.append(
        '''\t\t(symbol "dhsd_usb:PWR_FLAG"
\t\t\t(power)
\t\t\t(pin_names (offset 0) (hide yes))
\t\t\t(exclude_from_sim no)
\t\t\t(in_bom no)
\t\t\t(on_board no)
\t\t\t(property "Reference" "#FLG" (at 0 3.81 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(property "Value" "PWR_FLAG" (at 0 3.556 0)
\t\t\t\t(effects (font (size 1.016 1.016)))
\t\t\t)
\t\t\t(property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t\t(symbol "PWR_FLAG_0_1"
\t\t\t\t(polyline (pts (xy 0 0) (xy 0 1.27) (xy -0.762 2.032) (xy 0 2.794) (xy 0.762 2.032) (xy 0 1.27))
\t\t\t\t\t(stroke (width 0.254) (type default)) (fill (type none)))
\t\t\t)
\t\t\t(symbol "PWR_FLAG_1_1"
\t\t\t\t(pin power_out line (at 0 0 90) (length 0) (hide yes)
\t\t\t\t\t(name "pwr" (effects (font (size 1.27 1.27))))
\t\t\t\t\t(number "1" (effects (font (size 1.27 1.27))))
\t\t\t\t)
\t\t\t)
\t\t)'''
    )
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Sub-sheet rendering helpers
# ---------------------------------------------------------------------------

def draw_box(x0, y0, x1, y1, title: str, key: str) -> str:
    return (
        f'\t(rectangle (start {r4(x0)} {r4(y0)}) (end {r4(x1)} {r4(y1)})\n'
        f'\t\t(stroke (width 0.254) (type dash) (color 80 100 130 1))\n'
        f'\t\t(fill (type none))\n'
        f'\t\t(uuid "{duid(key + "_rect")}")\n'
        f'\t)\n'
        f'\t(text "{esc(title)}" (at {r4(x0 + 2.54)} {r4(y0 + 3.81)} 0)\n'
        f'\t\t(effects (font (size 2.032 2.032) (bold yes)) (justify left))\n'
        f'\t\t(uuid "{duid(key + "_title")}")\n'
        f'\t)'
    )


def draw_note(x, y, text: str, key: str, size=1.27) -> str:
    return (
        f'\t(text "{esc(text)}" (at {r4(x)} {r4(y)} 0)\n'
        f'\t\t(effects (font (size {r4(size)} {r4(size)})) (justify left))\n'
        f'\t\t(uuid "{duid(key)}")\n'
        f'\t)'
    )


def write_subsheet(
    sheet_key: str,
    filename: str,
    title: str,
    comment1: str,
    comment2: str,
    boxes: list[tuple],
    notes: list[tuple],
    net_sheets: dict[str, set[str]],
    all_lib_syms: dict[str, str],
    pwr_counter: list[int],
    add_pwr_flags: bool = False,
):
    sheet_comps = [c for c in COMPS if c["sheet"] == sheet_key]
    sheet_uuid = SHEET_UUIDS[sheet_key]
    inst_path = f"/{SHEET_UUIDS['root']}/{SHEET_INST_UUIDS[sheet_key]}"

    # Embed only symbols used on this sheet + power symbols
    used_libs = [all_lib_syms[c["ref"]] for c in sheet_comps]
    used_libs.append(emit_power_symbols())

    chunks = []
    for idx, (x0, y0, x1, y1, btitle) in enumerate(boxes):
        chunks.append(draw_box(x0, y0, x1, y1, btitle, f"{sheet_key}_box_{idx}"))
    for idx, (nx, ny, ntext) in enumerate(notes):
        chunks.append(draw_note(nx, ny, ntext, f"{sheet_key}_note_{idx}"))

    for c in sheet_comps:
        sx, sy = c["x"], c["y"]
        rx, ry_off = c["ref_off"]
        vx, vy_off = c["val_off"]
        # KiCad schematic Y grows DOWN; symbol local Y grows UP, so schematic y = sy - local_y
        ref_y = sy - ry_off
        val_y = sy - vy_off
        sym_lines = [
            "\t(symbol",
            f'\t\t(lib_id "{c["lib"]}")',
            f"\t\t(at {r4(sx)} {r4(sy)} 0)",
            "\t\t(unit 1)",
            "\t\t(exclude_from_sim no)",
            "\t\t(in_bom yes)",
            "\t\t(on_board yes)",
            "\t\t(dnp no)",
            f'\t\t(uuid "{duid(sheet_key + "_sym_" + c["ref"])}")',
            f'\t\t(property "Reference" "{c["ref"]}" (at {r4(sx + rx)} {r4(ref_y)} 0) (effects (font (size 1.27 1.27))))',
            f'\t\t(property "Value" "{esc(c["value"])}" (at {r4(sx + vx)} {r4(val_y)} 0) (effects (font (size 1.143 1.143))))',
            f'\t\t(property "Footprint" "{esc(c["footprint"])}" (at {r4(sx)} {r4(sy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))',
            f'\t\t(property "Datasheet" "" (at {r4(sx)} {r4(sy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))',
            f'\t\t(property "MPN" "{esc(c["mpn"])}" (at {r4(sx)} {r4(sy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))',
            f'\t\t(property "LCSC" "{esc(c["lcsc"])}" (at {r4(sx)} {r4(sy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))',
        ]
        if c["lcsc_flag"]:
            sym_lines.append(
                f'\t\t(property "Sourcing_Flag" "{esc(c["lcsc_flag"])}" (at {r4(sx)} {r4(sy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))'
            )
        for p in c["pins"]:
            sym_lines.append(f'\t\t(pin "{esc(p[0])}" (uuid "{duid(sheet_key + "_pin_" + c["ref"] + "_" + p[0])}"))')
        sym_lines.append(
            f'\t\t(instances (project "{PROJ_NAME}" (path "{inst_path}" (reference "{c["ref"]}") (unit 1))))'
        )
        sym_lines.append("\t)")
        chunks.append("\n".join(sym_lines))

        # Attach power symbols or labels to every connected pin.
        # For IC blocks, bus contiguous same-net power pins into a single vertical bus
        # and stagger adjacent differing power nets so power symbols never collide.
        def emit_pwr(ex, ey, net, uid_suffix):
            pwr_ref = f"#PWR{pwr_counter[0]:03d}"
            pwr_counter[0] += 1
            val_dy = 3.556 if net == "GND" else -3.048
            chunks.append(
                f'''\t(symbol
\t\t(lib_id "dhsd_usb:{net}")
\t\t(at {r4(ex)} {r4(ey)} 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom no)
\t\t(on_board no)
\t\t(dnp no)
\t\t(uuid "{duid(sheet_key + "_psym_" + c["ref"] + "_" + uid_suffix)}")
\t\t(property "Reference" "{pwr_ref}" (at {r4(ex)} {r4(ey)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Value" "{net}" (at {r4(ex)} {r4(ey + val_dy)} 0) (effects (font (size 1.016 1.016))))
\t\t(property "Footprint" "" (at {r4(ex)} {r4(ey)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" "" (at {r4(ex)} {r4(ey)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(pin "1" (uuid "{duid(sheet_key + "_ppin_" + c["ref"] + "_" + uid_suffix)}"))
\t\t(instances (project "{PROJ_NAME}" (path "{inst_path}" (reference "{pwr_ref}") (unit 1))))
\t)'''
            )

        # Process left and right sides separately so contiguous same-net power runs can be bussed cleanly
        for side_name in ("left", "right"):
            side_pins = [p for p in c["pins"] if p[3] == side_name]
            # Sort top-to-bottom by schematic Y
            side_pins.sort(key=lambda p: round(sy - c["pin_at"][p[0]][1], 4))
            idx = 0
            last_pwr_y = None
            last_pwr_stub = 2.54
            while idx < len(side_pins):
                p = side_pins[idx]
                net = p[4]
                if net is None or p[2] == "no_connect":
                    idx += 1
                    continue
                px, py, ang = c["pin_at"][p[0]]
                wx, wy = round(sx + px, 4), round(sy - py, 4)
                out_dir = -1 if ang == 0 else 1

                if net in POWER_NETS:
                    # Collect contiguous run of pins on this side sharing the exact same power net
                    run = [p]
                    j = idx + 1
                    while j < len(side_pins):
                        pj = side_pins[j]
                        if pj[4] == net and pj[2] != "no_connect":
                            run.append(pj)
                            j += 1
                        else:
                            break

                    # Compute stagger if this power symbol is vertically close to the previous power symbol
                    ys_run = [round(sy - c["pin_at"][rp[0]][1], 4) for rp in run]
                    anchor_y = ys_run[-1] if net == "GND" else ys_run[0]
                    stub_len = 2.54
                    if c["kind"] == "IC" and last_pwr_y is not None and abs(anchor_y - last_pwr_y) < 7.62:
                        stub_len = 10.16 if last_pwr_stub < 7.62 else 17.78
                    elif c["kind"] == "IC" and len(run) > 1:
                        stub_len = 5.08

                    ex = round(wx + out_dir * stub_len, 4)
                    for rp in run:
                        rpx, rpy, _ = c["pin_at"][rp[0]]
                        rwx, rwy = round(sx + rpx, 4), round(sy - rpy, 4)
                        chunks.append(
                            f'\t(wire (pts (xy {r4(rwx)} {r4(rwy)}) (xy {r4(ex)} {r4(rwy)})) '
                            f'(stroke (width 0) (type default)) (uuid "{duid(sheet_key + "_pw_" + c["ref"] + "_" + rp[0])}"))'
                        )
                    if len(run) > 1:
                        chunks.append(
                            f'\t(wire (pts (xy {r4(ex)} {r4(ys_run[0])}) (xy {r4(ex)} {r4(ys_run[-1])})) '
                            f'(stroke (width 0) (type default)) (uuid "{duid(sheet_key + "_pbus_" + c["ref"] + "_" + run[0][0])}"))'
                        )
                        # Add explicit junctions on intermediate bus taps
                        for mid_y in ys_run[1:-1]:
                            chunks.append(
                                f'\t(junction (at {r4(ex)} {r4(mid_y)}) (diameter 0) (color 0 0 0 0) '
                                f'(uuid "{duid(sheet_key + "_pj_" + c["ref"] + "_" + r4(mid_y))}"))'
                            )
                    emit_pwr(ex, anchor_y, net, run[0][0])
                    last_pwr_y = anchor_y
                    last_pwr_stub = stub_len
                    idx = j
                else:
                    stub_len = 2.54
                    ex = round(wx + out_dir * stub_len, 4)
                    ey = wy
                    chunks.append(
                        f'\t(wire (pts (xy {r4(wx)} {r4(wy)}) (xy {r4(ex)} {r4(ey)})) '
                        f'(stroke (width 0) (type default)) (uuid "{duid(sheet_key + "_w_" + c["ref"] + "_" + p[0])}"))'
                    )
                    is_global = len(net_sheets[net]) > 1
                    la = 180 if out_dir < 0 else 0
                    justify = "right" if out_dir < 0 else "left"
                    if is_global:
                        chunks.append(
                            f'''\t(global_label "{esc(net)}"
\t\t(shape bidirectional)
\t\t(at {r4(ex)} {r4(ey)} {la})
\t\t(effects (font (size 1.016 1.016)) (justify {justify}))
\t\t(uuid "{duid(sheet_key + "_gl_" + c["ref"] + "_" + p[0])}")
\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {r4(ex)} {r4(ey)} {la}) (effects (font (size 1.016 1.016)) (hide yes)))
\t)'''
                        )
                    else:
                        chunks.append(
                            f'\t(label "{esc(net)}" (at {r4(ex)} {r4(ey)} {la}) '
                            f'(effects (font (size 1.016 1.016)) (justify {justify} bottom)) '
                            f'(uuid "{duid(sheet_key + "_ll_" + c["ref"] + "_" + p[0])}"))'
                        )
                    idx += 1

    # Dedicated clean PWR_FLAG strip on the power sheet (one per power rail)
    if add_pwr_flags:
        for i, pnet in enumerate(("GND", "+3V3", "+5V", "+12V")):
            fx = round(50.80 + i * 35.56, 4)
            fy = 182.88
            fx2 = round(fx + 7.62, 4)
            chunks.append(
                f'\t(wire (pts (xy {r4(fx)} {r4(fy)}) (xy {r4(fx2)} {r4(fy)})) '
                f'(stroke (width 0) (type default)) (uuid "{duid("pfw_" + pnet)}"))'
            )
            pref = f"#PWR{pwr_counter[0]:03d}"
            pwr_counter[0] += 1
            fref = f"#FLG{pwr_counter[0]:03d}"
            pwr_counter[0] += 1
            val_dy = 3.556 if pnet == "GND" else -3.048
            chunks.append(
                f'''\t(symbol
\t\t(lib_id "dhsd_usb:{pnet}")
\t\t(at {r4(fx)} {r4(fy)} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no)
\t\t(uuid "{duid("pfp_" + pnet)}")
\t\t(property "Reference" "{pref}" (at {r4(fx)} {r4(fy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Value" "{pnet}" (at {r4(fx)} {r4(fy + val_dy)} 0) (effects (font (size 1.016 1.016))))
\t\t(property "Footprint" "" (at {r4(fx)} {r4(fy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" "" (at {r4(fx)} {r4(fy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(pin "1" (uuid "{duid("pfpp_" + pnet)}"))
\t\t(instances (project "{PROJ_NAME}" (path "{inst_path}" (reference "{pref}") (unit 1))))
\t)
\t(symbol
\t\t(lib_id "dhsd_usb:PWR_FLAG")
\t\t(at {r4(fx2)} {r4(fy)} 0) (unit 1) (exclude_from_sim no) (in_bom no) (on_board no) (dnp no)
\t\t(uuid "{duid("pff_" + pnet)}")
\t\t(property "Reference" "{fref}" (at {r4(fx2)} {r4(fy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Value" "PWR_FLAG" (at {r4(fx2)} {r4(fy - 3.556)} 0) (effects (font (size 1.016 1.016))))
\t\t(property "Footprint" "" (at {r4(fx2)} {r4(fy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(property "Datasheet" "" (at {r4(fx2)} {r4(fy)} 0) (effects (font (size 1.27 1.27)) (hide yes)))
\t\t(pin "1" (uuid "{duid("pffp_" + pnet)}"))
\t\t(instances (project "{PROJ_NAME}" (path "{inst_path}" (reference "{fref}") (unit 1))))
\t)'''
            )

    text = f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "10.0")
\t(uuid "{sheet_uuid}")
\t(paper "A3")
\t(title_block
\t\t(title "{esc(title)}")
\t\t(date "2026-12-09")
\t\t(rev "0.1")
\t\t(company "Krish Patel")
\t\t(comment 1 "{esc(comment1)}")
\t\t(comment 2 "{esc(comment2)}")
\t)
\t(lib_symbols
{chr(10).join(used_libs)}
\t)
{chr(10).join(chunks)}
\t(embedded_fonts no)
)
'''
    (ROOT / filename).write_text(text, encoding="utf-8")


def write_root_sheet():
    sheets_meta = [
        ("power_link", "Power & AC Interconnect", "power_link.kicad_sch", 35.56, 48.26, 147.32, 55.88,
         "Molex 44428-1005 10-pin AC board interconnect\n(+12V, +5V, UART, OUTLET_REQ, FAULT_N, PGOOD)\nTLV62569DBVR 2A buck (+5V -> +3.3V)"),
        ("usb_share", "Dual-Host USB 2.0 HS Flash Drive Sharing", "usb_share.kicad_sch", 213.36, 48.26, 162.56, 55.88,
         "TS3USB221DRCR 900MHz 2:1 USB 2.0 HS switch\nSY6280AAC 0.68A MCU eFuse + dual TPS22917DBVR RCB\nActive AO3400A VBUS discharge + USB-A & USB-C ports"),
        ("mcu_io", "MCU, Camera CSI & Peripherals", "mcu_io.kicad_sch", 35.56, 129.54, 147.32, 55.88,
         "Waveshare ESP32-P4-Core (USB 2.0 HS OTG Host)\n15-pin RPi MIPI-CSI camera, 12V blower, servo, aux\nButtons, status LEDs, 5V WS2812B-2020 chain, UART0"),
        ("eth_emmc", "Ethernet PHY & 8 GB eMMC Cache", "eth_emmc.kicad_sch", 213.36, 129.54, 162.56, 55.88,
         "IP101GRI 10/100 RMII PHY + 25 MHz XTAL + HR911105A\nKioxia THGBMJG6C1LBAIL 8 GB eMMC 5.1 (3.3V 4-bit)"),
    ]

    sheet_blocks = []
    for skey, sname, sfile, sx, sy, sw, sh, desc in sheets_meta:
        sheet_blocks.append(
            f'''\t(sheet
\t\t(at {r4(sx)} {r4(sy)})
\t\t(size {r4(sw)} {r4(sh)})
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(stroke (width 0.254) (type solid) (color 40 70 120 1))
\t\t(fill (color 245 248 252 1))
\t\t(uuid "{SHEET_INST_UUIDS[skey]}")
\t\t(property "Sheetname" "{esc(sname)}" (at {r4(sx)} {r4(sy - 2.032)} 0)
\t\t\t(effects (font (size 1.778 1.778) (bold yes)) (justify left bottom))
\t\t)
\t\t(property "Sheetfile" "{sfile}" (at {r4(sx)} {r4(sy + sh + 1.524)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (justify left top))
\t\t)
\t\t(instances
\t\t\t(project "{PROJ_NAME}"
\t\t\t\t(path "/{SHEET_UUIDS['root']}"
\t\t\t\t\t(page "{list(SHEET_UUIDS.keys()).index(skey) + 1}")
\t\t\t\t)
\t\t\t)
\t\t)
\t)'''
        )
        sheet_blocks.append(draw_note(sx + 5.08, sy + 15.24, desc, f"root_desc_{skey}", size=1.397))

    arch_notes = (
        "DUAL-HOST SD v3 MCU BOARD — USB FLASH DRIVE EDITION (SCHEMATICS ONLY, REV 0.1)\n\n"
        "1. ARCHITECTURE: A real USB flash drive (J4 USB-A female) is shared between the 3D printer USB host port\n"
        "   (J9 USB-C UFP with 5.1k Rd) and the ESP32-P4 native USB 2.0 High-Speed (480 Mbps) OTG Host (USBD_P/N).\n"
        "2. MCU CHOICE: Keep Waveshare ESP32-P4-Core (native 480 Mbps USB 2.0 HS OTG Host, MIPI-CSI, RMII Ethernet,\n"
        "   eMMC, 100% firmware & AC-board commonality with the v3 SD MCU board). Flagged as non-LCSC.\n"
        "3. CLEAN HANDOVER SEQUENCE:\n"
        "   Detach: OE#=HIGH (Hi-Z D+/D-) -> EN_VBUS_PR=LOW & EN_VBUS_MCU=LOW -> VBUS_DISCH=HIGH 50ms -> LOW.\n"
        "   Switch: Set USB_MUX_SEL (LOW=Printer Port 1, HIGH=MCU Port 2).\n"
        "   Attach: Enable matching VBUS switch ONLY (never both!) -> wait 10ms soft-start -> OE#=LOW.\n"
        "4. AC BOARD LINK: J1 Molex 44428-1005, identical 10-pin pinout to SD MCU board (SELV only; 120V stays on AC board).\n"
        "5. NON-LCSC FLAGS: U1 (Waveshare ESP32-P4-Core) and J1 (Molex 44428-1005). All other parts have LCSC C-numbers."
    )

    text = f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "10.0")
\t(uuid "{SHEET_UUIDS['root']}")
\t(paper "A3")
\t(title_block
\t\t(title "DHSD v3 USB MCU Board — Top Hierarchy")
\t\t(date "2026-12-09")
\t\t(rev "0.1")
\t\t(company "Krish Patel")
\t\t(comment 1 "Shared USB 2.0 HS flash drive: Printer + ESP32-P4 HS Host.")
\t\t(comment 2 "Molex 44428-1005 SELV link to 120V AC board. Schematics only.")
\t)
\t(lib_symbols
\t)
{draw_note(35.56, 25.40, "DHSD v3 MCU BOARD — USB VERSION (SCHEMATIC HIERARCHY)", "root_banner", size=2.54)}
{chr(10).join(sheet_blocks)}
{draw_note(35.56, 208.28, arch_notes, "root_arch_notes", size=1.27)}
\t(sheet_instances
\t\t(path "/" (page "1"))
\t)
\t(embedded_fonts no)
)
'''
    (ROOT / f"{PROJ_NAME}.kicad_sch").write_text(text, encoding="utf-8")


def write_project_and_libs(all_lib_syms: dict[str, str]):
    # Symbol library
    SYM_DIR.mkdir(exist_ok=True)
    lib_body = "\n".join(list(all_lib_syms.values()) + [emit_power_symbols()])
    lib_body = lib_body.replace('(symbol "dhsd_usb:', '(symbol "')
    (SYM_DIR / "dhsd_usb.kicad_sym").write_text(
        '(kicad_symbol_lib\n\t(version 20241209)\n\t(generator "gen_schematic")\n'
        + lib_body
        + "\n)\n",
        encoding="utf-8",
    )

    # sym-lib-table
    (ROOT / "sym-lib-table").write_text(
        '(sym_lib_table\n'
        '  (version 7)\n'
        '  (lib (name "dhsd_usb")(type "KiCad")(uri "${KIPRJMOD}/symbols/dhsd_usb.kicad_sym")(options "")(descr "DHSD v3 USB MCU schematic symbols"))\n'
        ')\n',
        encoding="utf-8",
    )

    # fp-lib-table (references shared v3 footprint libraries for ERC footprint link verification)
    (ROOT / "fp-lib-table").write_text(
        '(fp_lib_table\n'
        '  (version 7)\n'
        '  (lib (name "dhsd")(type "KiCad")(uri "${KIPRJMOD}/../mcu-board/footprints/dhsd.pretty")(options "")(descr "Shared DHSD v3 MCU footprints"))\n'
        '  (lib (name "dhsd_v3_ac")(type "KiCad")(uri "${KIPRJMOD}/../ac-board/lib/dhsd_v3_ac.pretty")(options "")(descr "Shared DHSD v3 AC footprints"))\n'
        ')\n',
        encoding="utf-8",
    )

    # Minimal clean KiCad 10 project file (no PCB layout)
    pro = {
        "meta": {"filename": f"{PROJ_NAME}.kicad_pro", "version": 3},
        "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": ["dhsd_usb"]},
        "schematic": {
            "legacy_lib_dir": "",
            "legacy_lib_list": [],
            "drawing": {
                "default_line_thickness": 6.0,
                "default_text_size": 50.0,
                "field_names": [],
                "intersheets_ref_own_page": False,
                "intersheets_ref_prefix": "",
                "intersheets_ref_short": False,
                "intersheets_ref_show": False,
                "intersheets_ref_suffix": "",
                "junction_size_choice": 3,
                "label_size_ratio": 0.375,
                "pin_symbol_size": 25.0,
                "text_offset_ratio": 0.15,
            },
        },
        "erc": {
            "erc_exclusions": [],
            "meta": {"version": 0},
            "rule_severities": {
                "single_global_label": "error",
                "bus_definition_conflict": "error",
                "bus_entry_needed": "error",
                "bus_to_bus_conflict": "error",
                "bus_to_net_conflict": "error",
                "conflicting_netclasses": "error",
                "different_unit_footprint": "error",
                "different_unit_net": "error",
                "duplicate_reference": "error",
                "duplicate_sheet_names": "error",
                "endpoint_off_grid": "warning",
                "extra_units": "error",
                "global_label_dangling": "warning",
                "hier_label_mismatch": "error",
                "label_dangling": "error",
                "lib_symbol_issues": "warning",
                "lib_symbol_mismatch": "warning",
                "missing_bidi_pin": "warning",
                "missing_input_pin": "warning",
                "missing_power_pin": "error",
                "missing_unit": "warning",
                "multiple_net_names": "warning",
                "net_not_bus_member": "warning",
                "no_connect_connected": "warning",
                "no_connect_dangling": "warning",
                "pin_not_connected": "error",
                "pin_not_driven": "error",
                "pin_to_pin": "warning",
                "power_pin_not_driven": "error",
                "similar_labels": "warning",
                "unannotated": "error",
                "unit_value_mismatch": "warning",
                "unresolved_variable": "error",
                "wire_dangling": "error",
            },
        },
        "sheets": [
            [SHEET_UUIDS["root"], ""],
            [SHEET_UUIDS["power_link"], "Power & AC Interconnect"],
            [SHEET_UUIDS["usb_share"], "Dual-Host USB 2.0 HS Flash Drive Sharing"],
            [SHEET_UUIDS["mcu_io"], "MCU, Camera CSI & Peripherals"],
            [SHEET_UUIDS["eth_emmc"], "Ethernet PHY & 8 GB eMMC Cache"],
        ],
        "text_variables": {},
    }
    (ROOT / f"{PROJ_NAME}.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n", encoding="utf-8")


def write_bom():
    grouped = defaultdict(list)
    for c in COMPS:
        key = (c["block"], c["value"], c["mpn"], c["lcsc"], c["pkg"], c["footprint"], c["descr"], c["lcsc_flag"])
        grouped[key].append(c["ref"])

    bom_path = ROOT / "bom.csv"
    with bom_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["designators", "qty", "block", "value", "mpn", "lcsc_part", "package", "footprint", "description", "sourcing_flag"])
        for (block, val, mpn, lcsc, pkg, fp, descr, flag), refs in sorted(grouped.items(), key=lambda item: (item[0][0], item[1][0])):
            w.writerow([", ".join(refs), len(refs), block, val, mpn, lcsc, pkg, fp, descr, flag])

    # Sanity check: print summary stats
    total_parts = len(COMPS)
    unique_lines = len(grouped)
    non_lcsc = [c["ref"] for c in COMPS if c["lcsc"] == "NOT_ON_LCSC" or not c["lcsc"].startswith("C")]
    print(f"Generated {total_parts} component instances across {unique_lines} BOM lines.")
    print(f"Non-LCSC flagged components ({len(non_lcsc)}): {', '.join(non_lcsc)}")


def verify_connectivity():
    net_pins = defaultdict(list)
    net_sheets = defaultdict(set)
    for c in COMPS:
        for p in c["pins"]:
            net = p[4]
            if net is None or p[2] == "no_connect":
                continue
            net_pins[net].append((c["sheet"], c["ref"], p[0], p[1]))
            net_sheets[net].add(c["sheet"])

    single_nets = [n for n, lst in net_pins.items() if len(lst) < 2 and n not in POWER_NETS]
    if single_nets:
        raise SystemExit(f"ERROR: single-ended nets found: {single_nets}")

    refs = [c["ref"] for c in COMPS]
    dups = {r for r in refs if refs.count(r) > 1}
    if dups:
        raise SystemExit(f"ERROR: duplicate references: {dups}")

    print(f"Verified {len(net_pins)} nets (0 single-ended, 0 duplicate refs).")
    return net_sheets


def main():
    build_all_components()
    net_sheets = verify_connectivity()

    # Build library symbol definitions
    all_lib_syms = {}
    for c in COMPS:
        all_lib_syms[c["ref"]] = emit_lib_symbol(c)

    write_project_and_libs(all_lib_syms)
    write_root_sheet()

    pwr_counter = [1]

    write_subsheet(
        sheet_key="power_link",
        filename="power_link.kicad_sch",
        title="DHSD v3 USB MCU — Power & AC-Board Interconnect",
        comment1="J1 Molex 44428-1005 mates AC J3 (44764-1003). SELV only.",
        comment2="TLV62569DBVR buck: +5V -> +3.30V (330k+120k over 100k).",
        boxes=[
            (25.40, 38.10, 210.82, 162.56, "AC-BOARD 10-PIN INTERCONNECT (MOLEX 44428-1005)"),
            (226.06, 38.10, 391.16, 162.56, "3.3 V BUCK REGULATOR (TLV62569DBVR, 2 A)"),
            (25.40, 170.18, 210.82, 200.66, "POWER RAIL FLAGS (ERC)"),
        ],
        notes=[
            (226.06, 177.80,
             "J1 PINOUT (IDENTICAL TO SD MCU BOARD, INTERCONNECT.md):\n"
             "  1: GND (SELV)    2: +12V (0.75A PTC)   3: +5V (1.45A SW)\n"
             "  4: UART_AC_TX    5: UART_AC_RX         6: OUTLET_REQ\n"
             "  7: FAULT_N       8: PGOOD (MCU PU)     9: GND (SELV)\n"
             " 10: RESERVED (NC)\n\n"
             "NON-LCSC FLAG: J1 (Molex 44428-1005) sourced via DigiKey/Mouser/TTI."),
        ],
        net_sheets=net_sheets,
        all_lib_syms=all_lib_syms,
        pwr_counter=pwr_counter,
        add_pwr_flags=True,
    )

    write_subsheet(
        sheet_key="usb_share",
        filename="usb_share.kicad_sch",
        title="DHSD v3 USB MCU — Dual-Host USB 2.0 HS Sharing",
        comment1="TS3USB221DRCR 2:1 HS mux: Flash drive (J4) <-> Printer/MCU.",
        comment2="SY6280AAC 0.68A + dual TPS22917DBVR RCB + AO3400A discharge.",
        boxes=[
            (20.32, 33.02, 144.78, 121.92, "3D PRINTER USB HOST PORT (USB-C UFP, 5.1k Rd)"),
            (152.40, 33.02, 261.62, 121.92, "USB 2.0 HS 2:1 SWITCH (TS3USB221DRCR)"),
            (269.24, 33.02, 396.24, 121.92, "SHARED USB FLASH DRIVE (USB-A FEMALE)"),
            (20.32, 132.08, 279.40, 246.38, "VBUS POWER MUX (0.68A MCU EFUSE + DUAL RCB LOAD SWITCHES + SENSE)"),
            (284.48, 132.08, 396.24, 246.38, "VBUS DECOUPLING & ACTIVE DISCHARGE"),
        ],
        notes=[
            (25.40, 254.00,
             "USB HANDOVER TRUTH TABLE & RULES:\n"
             "  USB_MUX_OE_N = HIGH (100k PU): D+/D- Hi-Z detached (safe reset state).  USB_MUX_SEL = LOW (100k PD): Printer Port 1; HIGH: MCU Port 2.\n"
             "  EN_VBUS_MCU & EN_VBUS_PR both have 100k PD (OFF at reset). NEVER enable both simultaneously. QOD pins stay NC on U9/U10.\n"
             "  CT = 1nF on U9 & U10 -> 2.3 mV/us soft-start (~50 mA inrush into 22 uF). R49 = 220R 0805 -> tau=4.84 ms (<50 mV in 25 ms).\n"
             "  Layout note: Route MCU_USB_DP/DM, PR_USB_DP/DM, DRV_USB_DP/DM as 90 ohm diff pairs; place TPD2EUSB30DRTR (0.4 pF) at J4/J9."),
        ],
        net_sheets=net_sheets,
        all_lib_syms=all_lib_syms,
        pwr_counter=pwr_counter,
        add_pwr_flags=False,
    )

    write_subsheet(
        sheet_key="mcu_io",
        filename="mcu_io.kicad_sch",
        title="DHSD v3 USB MCU — ESP32-P4-Core & Peripherals",
        comment1="ESP32-P4-Core pins 35/36 drive 480Mbps USB 2.0 HS OTG Host.",
        comment2="GPIO26=VBUS_DISCH, GPIO27=USB_MUX_OE_N, GPIO24=PR_VBUS_DET.",
        boxes=[
            (20.32, 22.86, 154.94, 246.38, "WAVESHARE ESP32-P4-CORE (NON-LCSC FLAGGED)"),
            (162.56, 22.86, 396.24, 83.82, "BUTTONS & STATUS LEDS"),
            (162.56, 86.36, 396.24, 137.16, "5 V WS2812B-2020 CHAIN (74AHCT1G125 LEVEL SHIFTER)"),
            (162.56, 139.70, 317.50, 248.92, "12 V BLOWER, SERVO, AUX & UART0 PROGRAMMING"),
            (322.58, 139.70, 396.24, 248.92, "CAMERA 15-PIN CSI"),
        ],
        notes=[
            (20.32, 254.00,
             "MCU JUSTIFICATION: Kept Waveshare ESP32-P4-Core because ESP32-P4 includes native USB 2.0 High-Speed (480 Mbps) OTG Host on pins 35/36\n"
             "(USBD_N/USBD_P) alongside RMII Ethernet, 2-lane MIPI-CSI, and 4-bit eMMC. GPIO0/1 (32k XTAL) and GPIO36 (boot PU) stay open; GPIO34 has no pull."),
        ],
        net_sheets=net_sheets,
        all_lib_syms=all_lib_syms,
        pwr_counter=pwr_counter,
        add_pwr_flags=False,
    )

    write_subsheet(
        sheet_key="eth_emmc",
        filename="eth_emmc.kicad_sch",
        title="DHSD v3 USB MCU — Ethernet PHY & 8 GB eMMC",
        comment1="IP101GRI RMII Group 2 PHY + 25MHz XTAL + HR911105A RJ45.",
        comment2="Kioxia THGBMJG6C1LBAIL 8GB eMMC 5.1 (3.3V 4-bit cache).",
        boxes=[
            (20.32, 27.94, 228.60, 226.06, "10/100 ETHERNET PHY (IP101GRI) & RJ45 (HR911105A)"),
            (236.22, 27.94, 396.24, 241.30, "8 GB eMMC 5.1 CACHE (THGBMJG6C1LBAIL, 3.3 V)"),
        ],
        notes=[
            (20.32, 236.22,
             "IP101GRI straps: COL/RMII=PU (RMII mode), LED0/LED3=PD (PHY addr 1), ISET=6.19k 1% to GND.\n"
             "eMMC is local firmware cache only (not boot device; boot is module SPI flash). All parts on LCSC."),
        ],
        net_sheets=net_sheets,
        all_lib_syms=all_lib_syms,
        pwr_counter=pwr_counter,
        add_pwr_flags=False,
    )

    write_bom()


if __name__ == "__main__":
    main()
