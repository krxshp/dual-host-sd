#!/usr/bin/env python3
"""Generate the DHSD v3 SD MCU schematic, footprints, and placement.

Re-run from this directory: python3 gen_board.py
KiCad 9. Routing is a second step: python3 route_board.py
"""

from __future__ import annotations

import json
import uuid
from collections import defaultdict
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent
PRETTY = ROOT / "footprints" / "dhsd.pretty"
SCH = ROOT / "mcu-board.kicad_sch"
PCB = ROOT / "mcu-board.kicad_pcb"
V21_PCB = ROOT.parents[2] / "v2.1" / "easyeda-json" / "PCB_dualhostsd_v2.1_2026-11-08.json"
SHEET = "0e71e50d-ec65-4f45-9571-da8a271215be"
KICAD_FP = Path("/usr/share/kicad/footprints")

# EasyEDA board units are 10 mil.
EE = 0.254


def uid() -> str:
    return str(uuid.uuid4())


def r4(n: float) -> str:
    return f"{round(n, 4):.4f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------------------
# Custom footprints
# ---------------------------------------------------------------------------

def fp_header(name: str, descr: str) -> list[str]:
    return [
        f'(footprint "{name}"',
        "\t(version 20241229)",
        '\t(generator "gen_board")',
        '\t(layer "F.Cu")',
        f'\t(descr "{descr}")',
        "\t(attr smd)",
        f'\t(fp_text reference "REF**" (at 0 0 0) (layer "F.SilkS")',
        "\t\t(effects (font (size 0.8 0.8) (thickness 0.12)))",
        "\t)",
        f'\t(fp_text value "{name}" (at 0 0 0) (layer "F.Fab")',
        "\t\t(effects (font (size 0.8 0.8) (thickness 0.12)))",
        "\t)",
    ]


def fp_rect(x0, y0, x1, y1, layer, width) -> str:
    return (
        f"\t(fp_rect (start {r4(x0)} {r4(y0)}) (end {r4(x1)} {r4(y1)}) "
        f"(stroke (width {width}) (type default)) (fill no) (layer \"{layer}\"))"
    )


def fp_line(x0, y0, x1, y1, layer, width) -> str:
    return (
        f"\t(fp_line (start {r4(x0)} {r4(y0)}) (end {r4(x1)} {r4(y1)}) "
        f"(stroke (width {width}) (type solid)) (layer \"{layer}\"))"
    )


def fp_pad(num, x, y, w, h, layers='"F.Cu" "F.Paste" "F.Mask"') -> str:
    return (
        f'\t(pad "{num}" smd rect (at {r4(x)} {r4(y)}) (size {r4(w)} {r4(h)}) '
        f"(layers {layers}))"
    )


def save_fp(name: str, body: list[str]) -> None:
    PRETTY.mkdir(parents=True, exist_ok=True)
    text = "\n".join(body + [")", ""])
    (PRETTY / f"{name}.kicad_mod").write_text(text)


def ee_pads(marker: str):
    data = json.loads(V21_PCB.read_text())
    for shape in data["shape"]:
        if isinstance(shape, str) and shape.startswith("LIB~") and marker in shape:
            head, *chunks = shape.split("#@$")
            # rotation sits just after the symbol name, before the gge id
            rot = 0.0
            tail = head.split("`")[-1]
            bits = tail.split("~")
            if len(bits) > 1 and bits[1] not in ("",):
                try:
                    rot = float(bits[1])
                except ValueError:
                    rot = 0.0
            origin = head.split("~")
            ox, oy = float(origin[1]), float(origin[2])
            pads = []
            for chunk in chunks:
                if not chunk.startswith("PAD~"):
                    continue
                b = chunk.split("~")
                # PAD RECT x y w h layer net number
                num = b[8]
                if num == "":
                    continue
                pads.append(
                    {
                        "num": num,
                        "x": float(b[2]),
                        "y": float(b[3]),
                        "w": float(b[4]),
                        "h": float(b[5]),
                    }
                )
            return ox, oy, rot, pads
    raise SystemExit(f"footprint marker not found: {marker}")


def ee_local(ox, oy, rot, pad):
    dx = (pad["x"] - ox) * EE
    dy = (pad["y"] - oy) * EE
    if abs(rot - 180) < 1:
        dx, dy = -dx, -dy
    elif abs(rot) > 1:
        raise SystemExit(f"unsupported easyeda rotation {rot}")
    # EasyEDA Y grows down. KiCad footprint Y grows up.
    return dx, -dy, pad["w"] * EE, pad["h"] * EE


def write_from_easyeda(name, marker, descr):
    ox, oy, rot, pads = ee_pads(marker)
    lines = fp_header(name, descr)
    xs, ys = [], []
    for p in pads:
        x, y, w, h = ee_local(ox, oy, rot, p)
        xs += [x - w / 2, x + w / 2]
        ys += [y - h / 2, y + h / 2]
        lines.append(fp_pad(p["num"], x, y, w, h))
    m = 0.4
    lines.append(fp_rect(min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m, "F.CrtYd", 0.05))
    lines.append(fp_rect(min(xs), min(ys), max(xs), max(ys), "F.Fab", 0.1))
    save_fp(name, lines)


def write_fpc15():
    """15-pin 1.00 mm right-angle, same pad geometry as the v2.1 8-pin AFA07."""
    ox, oy, rot, pads = ee_pads("AFA07-S08FCA-00")
    sig = []
    for p in pads:
        if p["num"].isdigit() and int(p["num"]) <= 8:
            x, y, w, h = ee_local(ox, oy, rot, p)
            sig.append((int(p["num"]), x, y, w, h))
    sig.sort()
    pitch = sig[1][1] - sig[0][1]
    # pin 1 is the low-x end in the native (unrotated) footprint
    x1, y, w, h = sig[0][1], sig[0][2], sig[0][3], sig[0][4]
    lines = fp_header(
        "AFA07-S15FCA-00",
        "15-pin 1.00 mm FPC, pad copied from v2.1 AFA07-S08FCA-00. Shell pads 16 and 17.",
    )
    for i in range(15):
        lines.append(fp_pad(str(i + 1), x1 + i * pitch, y, w, h))
    # anchors sit 2.35 mm outside the 8-pin end pads; keep that offset
    anchor = [p for p in pads if p["num"] in ("9", "10")]
    ax = []
    for p in anchor:
        x, yy, aw, ah = ee_local(ox, oy, rot, p)
        ax.append((x, yy, aw, ah))
    # place anchors outside the 15-pin row, same y and size as the 8-pin shells
    ay, aw, ah = ax[0][1], ax[0][2], ax[0][3]
    end = x1 + 14 * pitch
    nearest = min(abs(a[0] - s[1]) for a in ax for s in (sig[0], sig[-1]))
    lines.append(fp_pad("16", x1 - nearest, ay, aw, ah))
    lines.append(fp_pad("17", end + nearest, ay, aw, ah))
    x0 = x1 - nearest - aw / 2 - 0.4
    x2 = end + nearest + aw / 2 + 0.4
    y0 = min(y - h / 2, ay - ah / 2) - 0.4
    y1 = max(y + h / 2, ay + ah / 2) + 0.4
    lines.append(fp_rect(x0, y0, x2, y1, "F.CrtYd", 0.05))
    lines.append(fp_rect(x1 - w, y - h, end + w, y + h, "F.Fab", 0.1))
    save_fp("AFA07-S15FCA-00", lines)


def write_module():
    """Waveshare ESP32-P4-Core, 24 x 20 mm, 1 mm stamp, 76 pins.

    Pin 1 is ESP_EN at the top of the left (20 mm) edge. Numbering continues
    counter-clockwise: down the left side, across the bottom, up the right
    side, and right-to-left across the top. Corner inset is 2 mm, from the
    17 / 21 pin counts on the published schematic.
    """
    lines = fp_header(
        "ESP32-P4-Core",
        "Waveshare ESP32-P4-Core 24x20 mm 1 mm stamp. Pin 1 ESP_EN, top of the short side. Do not cut any pin.",
    )
    # body 24 (x) by 20 (y). KiCad Y is up.
    # left edge x=-12, pins 1..17 top to bottom
    def add(num, x, y, horiz):
        if horiz:
            lines.append(fp_pad(str(num), x, y, 0.65, 1.6))
        else:
            lines.append(fp_pad(str(num), x, y, 1.6, 0.65))

    for i in range(17):
        add(1 + i, -12, 8 - i, False)
    for i in range(21):
        add(18 + i, -10 + i, -10, True)
    for i in range(17):
        add(39 + i, 12, -8 + i, False)
    for i in range(21):
        add(56 + i, 10 - i, 10, True)
    lines.append(fp_rect(-12, -10, 12, 10, "F.Fab", 0.1))
    # pin-1 mark inside the body, clear of the stamp pads (they reach 0.8 mm in from the edge)
    lines.append(fp_line(-10.4, 8.4, -9.2, 8.4, "F.SilkS", 0.12))
    lines.append(fp_line(-10.4, 8.4, -10.4, 7.2, "F.SilkS", 0.12))
    lines.append(fp_rect(-13.15, -11.15, 13.15, 11.15, "F.CrtYd", 0.05))
    save_fp("ESP32-P4-Core", lines)


def emmc_balls():
    """Kioxia THGBMJG6C1LBAIL top view. '-' is an empty grid site."""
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
        if len(names) != 14:
            raise SystemExit(f"row {row} has {len(names)} tokens")
        for col, name in zip(cols, names):
            if name != "-":
                balls.append((f"{col}{row}", name, cols.index(col), row))
    if len(balls) != 153:
        raise SystemExit(f"eMMC ball count {len(balls)}")
    return balls


def write_emmc():
    lines = fp_header(
        "THGBMJG6C1LBAIL",
        "Kioxia 8 GB eMMC, 153-ball 11.5 x 13 mm, 0.5 mm. A1 is the bottom-left index in the top view.",
    )
    for num, _name, ci, row in emmc_balls():
        x = -3.25 + ci * 0.5
        y = -3.25 + (row - 1) * 0.5
        lines.append(fp_pad(num, x, y, 0.25, 0.25))
    # body 13.0 (x, columns) by 11.5 (y, rows)
    lines.append(fp_rect(-6.5, -5.75, 6.5, 5.75, "F.Fab", 0.1))
    lines.append(fp_line(-6.5, -4.6, -5.4, -5.75, "F.Fab", 0.1))
    lines.append(fp_rect(-6.9, -6.15, 6.9, 6.15, "F.CrtYd", 0.05))
    # pin-1 dot on silk, outside the A1 ball
    lines.append(fp_line(-6.2, -4.6, -5.6, -5.2, "F.SilkS", 0.12))
    save_fp("THGBMJG6C1LBAIL", lines)


def write_simple():
    # 5.7 x 5.2 mm inductor, pads on the short ends
    lines = fp_header("L_5.7x5.2", "Inductor 5.7 x 5.2 mm, CXP0530 class")
    lines.append(fp_pad("1", -1.9, 0, 2.0, 4.4))
    lines.append(fp_pad("2", 1.9, 0, 2.0, 4.4))
    lines.append(fp_rect(-2.85, -2.6, 2.85, 2.6, "F.Fab", 0.1))
    lines.append(fp_rect(-3.3, -3.05, 3.3, 3.05, "F.CrtYd", 0.05))
    save_fp("L_5.7x5.2", lines)

    # 3.0 x 2.0 mm tactile, two pads. Confirm against C256107 before fab.
    lines = fp_header("SW_3x2", "Tactile 3.0 x 2.0 mm, 1TS015 class, two pads")
    lines.append(fp_pad("1", -1.45, 0, 1.0, 1.4))
    lines.append(fp_pad("2", 1.45, 0, 1.0, 1.4))
    lines.append(fp_rect(-1.5, -1.0, 1.5, 1.0, "F.Fab", 0.1))
    lines.append(fp_rect(-2.3, -1.3, 2.3, 1.3, "F.CrtYd", 0.05))
    save_fp("SW_3x2", lines)


def write_footprints():
    write_module()
    write_emmc()
    write_simple()
    write_from_easyeda(
        "AFA07-S08FCA-00",
        "AFA07-S08FCA-00",
        "8-pin 1.00 mm FPC copied from the v2.1 board so the 110 mm flex still mates",
    )
    write_from_easyeda(
        "JBL-102010052",
        "JBL-102010052",
        "JBL push-push microSD, land copied from the v2.1 board",
    )
    write_from_easyeda(
        "WS2812B-2020-V6",
        "WS2812B-2020-V6",
        "WS2812B-2020-V6 land copied from the v2.1 board. Pin 1 DO, 2 GND, 3 DI, 4 VDD",
    )
    write_fpc15()


# ---------------------------------------------------------------------------
# Parts
# ---------------------------------------------------------------------------

COMPS: list[dict] = []


def add(ref, value, footprint, pins, group, x, y, rot=0, mpn="", lcsc=""):
    COMPS.append(
        {
            "ref": ref,
            "value": value,
            "footprint": footprint,
            "pins": pins,  # (number, name, etype, side, net or None)
            "group": group,
            "x": x,
            "y": y,
            "rot": rot,
            "mpn": mpn,
            "lcsc": lcsc,
        }
    )


def pin(num, name, etype, side, net):
    return (str(num), name, etype, side, net)


def R(ref, val, a, b, x, y, group, rot=0):
    add(
        ref,
        val,
        "Resistor_SMD:R_0402_1005Metric",
        [pin(1, "1", "passive", "left", a), pin(2, "2", "passive", "right", b)],
        group,
        x,
        y,
        rot,
    )


def C(ref, val, a, b, x, y, group, size="0402", rot=0):
    fp = {
        "0402": "Capacitor_SMD:C_0402_1005Metric",
        "0603": "Capacitor_SMD:C_0603_1608Metric",
        "0805": "Capacitor_SMD:C_0805_2012Metric",
    }[size]
    add(
        ref,
        val,
        fp,
        [pin(1, "1", "passive", "left", a), pin(2, "2", "passive", "right", b)],
        group,
        x,
        y,
        rot,
    )


def build_parts():
    # ---- power ----
    add(
        "U2",
        "TLV62569DBVR",
        "Package_TO_SOT_SMD:SOT-23-5",
        [
            pin(1, "EN", "passive", "left", "+5V"),
            pin(2, "GND", "power_in", "left", "GND"),
            pin(4, "VIN", "power_in", "left", "+5V"),
            pin(3, "SW", "passive", "right", "SW_3V3"),
            pin(5, "FB", "input", "right", "FB_3V3"),
        ],
        "pwr",
        28,
        58,
        mpn="TLV62569DBVR",
        lcsc="C141836",
    )
    add(
        "L1",
        "2.2uH",
        "dhsd:L_5.7x5.2",
        [pin(1, "1", "passive", "left", "SW_3V3"), pin(2, "2", "passive", "right", "+3V3")],
        "pwr",
        36,
        58,
        mpn="CXP0530-2R2M-AG",
        lcsc="C7461347",
    )
    R("R1", "330k", "+3V3", "FB_A", 28, 52, "pwr")
    R("R2", "120k", "FB_A", "FB_3V3", 32, 52, "pwr")
    R("R3", "100k", "FB_3V3", "GND", 36, 52, "pwr")
    C("C1", "10uF", "+5V", "GND", 22, 52, "pwr", "0603")
    C("C2", "22uF", "+3V3", "GND", 40, 52, "pwr", "0805")
    C("C3", "10uF", "+12V", "GND", 18, 36, "pwr", "0603")
    C("C4", "10uF", "+5V", "GND", 22, 36, "pwr", "0603")
    C("C5", "100nF", "+5V", "GND", 26, 36, "pwr")
    C("C6", "100nF", "+3V3", "GND", 30, 36, "pwr")

    add(
        "J1",
        "B9B-XH-A",
        "Connector_JST:JST_XH_B9B-XH-A_1x09_P2.50mm_Vertical",
        [
            pin(1, "GND", "passive", "left", "GND"),
            pin(2, "+12V", "passive", "left", "+12V"),
            pin(3, "+5V", "passive", "left", "+5V"),
            pin(4, "AC_TX", "passive", "right", "LINK_RX_J"),
            pin(5, "AC_RX", "passive", "right", "LINK_TX_J"),
            pin(6, "REQ", "passive", "right", "LINK_REQ_J"),
            pin(7, "FAULT", "passive", "right", "LINK_FAULT_J"),
            pin(8, "PGOOD", "passive", "right", "LINK_PG_J"),
            pin(9, "GND", "passive", "left", "GND"),
        ],
        "pwr",
        14,
        44,
        mpn="B9B-XH-A(LF)(SN)",
        lcsc="C157966",
    )
    R("R4", "1k", "LINK_RX_J", "UART_RX", 22, 46, "io")
    R("R5", "1k", "UART_TX", "LINK_TX_J", 22, 42, "io")
    R("R6", "1k", "OUTLET_REQ", "LINK_REQ_J", 22, 38, "io")
    R("R7", "1k", "LINK_FAULT_J", "FAULT_N", 26, 46, "io")
    R("R8", "1k", "LINK_PG_J", "PGOOD", 26, 42, "io")
    R("R9", "10k", "UART_RX", "+3V3", 26, 38, "io")
    R("R10", "10k", "FAULT_N", "+3V3", 30, 46, "io")
    R("R11", "10k", "PGOOD", "+3V3", 30, 42, "io")

    # ---- module ----
    mod_nets = {
        1: "ESP_EN",
        4: "BTN1",
        5: "BTN2",
        6: "LED_R",
        7: "LED_G",
        8: "MUX",
        9: "EN_READER",
        10: "EN_PRINTER",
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
        39: "USB_DP",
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
        56: "USB_DM",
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
        1: "ESP_EN",
        2: "GPIO0",
        3: "GPIO1",
        4: "GPIO2",
        5: "GPIO3",
        6: "GPIO4",
        7: "GPIO5",
        8: "GPIO6",
        9: "GPIO7",
        10: "GPIO8",
        11: "GPIO9",
        12: "GPIO10",
        13: "GPIO11",
        14: "GPIO12",
        15: "GPIO13",
        16: "GPIO20",
        17: "GPIO21",
        18: "GPIO22",
        19: "GPIO23",
        20: "GND",
        21: "DSI_D1_P",
        22: "DSI_D1_N",
        23: "DSI_CLK_N",
        24: "DSI_CLK_P",
        25: "DSI_D0_P",
        26: "DSI_D0_N",
        27: "GND",
        28: "CSI_D0_N",
        29: "CSI_D0_P",
        30: "CSI_CLK_P",
        31: "CSI_CLK_N",
        32: "CSI_D1_N",
        33: "CSI_D1_P",
        34: "GND",
        35: "USBD_N",
        36: "USBD_P",
        37: "USB_FS_N",
        38: "USB_FS_P",
        39: "GPIO27",
        40: "GPIO28",
        41: "GPIO29",
        42: "GPIO30",
        43: "GPIO31",
        44: "GPIO32",
        45: "GPIO33",
        46: "GPIO34",
        47: "GPIO35",
        48: "GPIO36",
        49: "GPIO37",
        50: "GPIO38",
        51: "LDO_VO1",
        52: "LDO_VO2",
        53: "LDO_VO3",
        54: "LDO_VO4",
        55: "GND",
        56: "GPIO26",
        57: "GPIO39",
        58: "GPIO40",
        59: "GPIO41",
        60: "GPIO42",
        61: "GPIO43",
        62: "GPIO44",
        63: "GPIO45",
        64: "GPIO46",
        65: "GPIO47",
        66: "GPIO48",
        67: "GPIO49",
        68: "GPIO50",
        69: "GPIO51",
        70: "GPIO52",
        71: "GPIO53",
        72: "GPIO54",
        73: "GND",
        74: "VBAT",
        75: "3V3",
        76: "3V3",
    }
    pins = []
    for n in range(1, 77):
        net = mod_nets.get(n)
        if net == "GND":
            et = "power_in"
        elif net == "+3V3":
            et = "power_in"
        elif net and net.startswith("LDO"):
            et = "power_out"
        elif net is None:
            et = "no_connect"
        else:
            et = "bidirectional"
        side = "left" if n <= 38 else "right"
        pins.append(pin(n, mod_names[n], et, side, net))
    add(
        "U1",
        "ESP32-P4-Core",
        "dhsd:ESP32-P4-Core",
        pins,
        "mod",
        58,
        46,
        mpn="ESP32-P4-Core",
        lcsc="",
    )
    C("C7", "10uF", "+3V3", "GND", 44, 62, "mod", "0603")
    C("C8", "100nF", "+3V3", "GND", 48, 62, "mod")
    C("C9", "1uF", "+3V3", "GND", 52, 62, "mod")
    for i, net in enumerate(("LDO_VO1", "LDO_VO2", "LDO_VO3", "LDO_VO4")):
        C(f"C{10+i}", "1uF", net, "GND", 44 + i * 4, 66, "mod")
    R("R12", "10k", "ESP_EN", "+3V3", 40, 58, "mod")
    C("C14", "1uF", "ESP_EN", "GND", 40, 54, "mod")
    R("R13", "10k", "BOOT", "+3V3", 44, 58, "mod")
    R("R14", "100k", "MUX", "GND", 48, 58, "mod")

    def sw(ref, net, x, y):
        add(
            ref,
            "SW",
            "dhsd:SW_3x2",
            [pin(1, "1", "passive", "left", net), pin(2, "2", "passive", "right", "GND")],
            "io",
            x,
            y,
            mpn="1TS015A-2400-0600-CT",
            lcsc="C256107",
        )

    sw("SW1", "BTN1", 40, 28)
    sw("SW2", "BTN2", 46, 28)
    sw("SW3", "BTN3", 52, 28)
    sw("SW4", "BOOT", 58, 28)
    sw("SW5", "ESP_EN", 64, 28)
    R("R15", "10k", "BTN1", "+3V3", 40, 24, "io")
    R("R16", "10k", "BTN2", "+3V3", 44, 24, "io")
    R("R17", "10k", "BTN3", "+3V3", 48, 24, "io")

    def led(ref, val, net, x, y, mpn, lcsc):
        add(
            ref,
            val,
            "LED_SMD:LED_0603_1608Metric",
            [pin(1, "K", "passive", "left", "GND"), pin(2, "A", "passive", "right", net)],
            "io",
            x,
            y,
            mpn=mpn,
            lcsc=lcsc,
        )

    led("LED1", "RED", "LED_R_A", 70, 28, "KT-0603R", "C2286")
    led("LED2", "GREEN", "LED_G_A", 76, 28, "KT-0603G", "C12624")
    R("R18", "1k", "LED_R", "LED_R_A", 70, 24, "io")
    R("R19", "1k", "LED_G", "LED_G_A", 76, 24, "io")

    add(
        "U8",
        "74AHCT1G125",
        "Package_TO_SOT_SMD:SOT-23-5",
        [
            pin(1, "OE", "passive", "left", "GND"),
            pin(2, "A", "input", "left", "LED_DIN"),
            pin(3, "GND", "power_in", "left", "GND"),
            pin(5, "VCC", "power_in", "right", "+5V"),
            pin(4, "Y", "output", "right", "LED_Y"),
        ],
        "io",
        86,
        74,
        mpn="SN74AHCT1G125DBVR",
        lcsc="",
    )
    R("R20", "100", "LED_Y", "LED_DATA", 92, 74, "io")
    chain = ["LED_DATA", "LED_D34", "LED_D45", "LED_D56"]
    for i, ref in enumerate(("LED3", "LED4", "LED5", "LED6")):
        nxt = None if i == 3 else chain[i + 1]
        et = "no_connect" if nxt is None else "passive"
        add(
            ref,
            "WS2812B-2020",
            "dhsd:WS2812B-2020-V6",
            [
                pin(1, "DO", et, "right", nxt),
                pin(2, "GND", "power_in", "left", "GND"),
                pin(3, "DI", "passive", "left", chain[i]),
                pin(4, "VDD", "power_in", "right", "+5V"),
            ],
            "io",
            70 + i * 6,
            74,
            mpn="WS2812B-2020-V6",
            lcsc="C52917434",
        )
        C(f"C{15+i}", "100nF", "+5V", "GND", 70 + i * 4, 70, "io")
    C("C19", "10uF", "+5V", "GND", 86, 70, "io", "0603")

    add(
        "J5",
        "FAN",
        "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal",
        [
            pin(1, "GND", "passive", "left", "GND"),
            pin(2, "+12V", "passive", "left", "+12V"),
            pin(3, "TACH", "passive", "right", "TACH"),
            pin(4, "PWM", "passive", "right", "FAN_PWM_PIN"),
        ],
        "io",
        16,
        16,
        rot=270,
        mpn="KF2510-4AGW-GW",
        lcsc="C722747",
    )
    add(
        "Q1",
        "AO3400A",
        "Package_TO_SOT_SMD:SOT-23",
        [
            pin(1, "G", "passive", "left", "FAN_GATE"),
            pin(2, "S", "passive", "right", "GND"),
            pin(3, "D", "passive", "right", "FAN_PWM_PIN"),
        ],
        "io",
        28,
        16,
        mpn="AO3400A",
        lcsc="C20917",
    )
    R("R21", "100", "FAN_PWM", "FAN_GATE", 24, 20, "io")
    R("R22", "100k", "FAN_GATE", "GND", 28, 20, "io")
    R("R23", "10k", "FAN_PWM_PIN", "+5V", 32, 20, "io")
    R("R24", "10k", "TACH", "+3V3", 36, 20, "io")
    add(
        "D1",
        "SS34",
        "Diode_SMD:D_SMA",
        [pin(1, "A", "passive", "left", "GND"), pin(2, "K", "passive", "right", "+12V")],
        "io",
        42,
        16,
        mpn="SS34",
        lcsc="C8678",
    )
    add(
        "J6",
        "SERVO",
        "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Horizontal",
        [
            pin(1, "SIG", "passive", "left", "SERVO"),
            pin(2, "+5V", "passive", "left", "+5V"),
            pin(3, "GND", "passive", "right", "GND"),
        ],
        "io",
        16,
        8,
        rot=270,
        mpn="PZ254R-11-03P",
        lcsc="C492411",
    )
    add(
        "J7",
        "AUX",
        "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal",
        [
            pin(1, "+5V", "passive", "left", "+5V"),
            pin(2, "GND", "passive", "left", "GND"),
            pin(3, "IO1", "passive", "right", "AUX1"),
            pin(4, "IO2", "passive", "right", "AUX2"),
        ],
        "io",
        28,
        8,
        rot=270,
        mpn="PZ254R-11-04P",
        lcsc="C492412",
    )
    add(
        "J8",
        "UART0",
        "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal",
        [
            pin(1, "GND", "passive", "left", "GND"),
            pin(2, "TX", "passive", "right", "UART0_TX"),
            pin(3, "RX", "passive", "right", "UART0_RX"),
            pin(4, "+3V3", "passive", "left", "+3V3"),
        ],
        "io",
        100,
        16,
        rot=0,
    )
    R("R25", "1k", "UART0_TX_M", "UART0_TX", 96, 20, "io")
    R("R26", "1k", "UART0_RX_M", "UART0_RX", 100, 20, "io")

    # ---- ethernet ----
    phy = []
    phy_map = {
        1: ("TXER", "passive", "GND"),
        2: ("X1", "passive", "XTAL_IN"),
        3: ("X2", "passive", "XTAL_OUT"),
        4: ("COL/RMII", "passive", "RMII_STRAP"),
        5: ("TXEN", "passive", "TXEN"),
        6: ("TXD3", "passive", "GND"),
        7: ("TXD2", "passive", "GND"),
        8: ("TXD1", "passive", "TXD1"),
        9: ("TXD0", "passive", "TXD0"),
        10: ("CLKI", "passive", "CLK50"),
        11: ("LED0", "passive", "PHY_LED0"),
        12: ("LED3", "passive", "PHY_LED3"),
        13: ("VDDIO", "power_in", "+3V3"),
        14: ("CLKO", "passive", "CLK50"),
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
    for n in range(1, 34):
        name, et, net = phy_map[n]
        side = "left" if n <= 16 else "right"
        phy.append(pin(n, name, et, side, net))
    add(
        "U7",
        "IP101GRI",
        "Package_DFN_QFN:QFN-32-1EP_4x4mm_P0.4mm_EP2.65x2.65mm",
        phy,
        "eth",
        92,
        58,
        mpn="IP101GRI",
        lcsc="C910373",
    )
    add(
        "Y1",
        "25MHz",
        "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm",
        [
            pin(1, "X1", "passive", "left", "XTAL_IN"),
            pin(2, "GND", "passive", "left", "GND"),
            pin(3, "X2", "passive", "right", "XTAL_OUT"),
            pin(4, "GND", "passive", "right", "GND"),
        ],
        "eth",
        104,
        58,
        mpn="X322525MOB4SI",
        lcsc="C9006",
    )
    C("C20", "22pF", "XTAL_IN", "GND", 100, 54, "eth")
    C("C21", "22pF", "XTAL_OUT", "GND", 104, 54, "eth")
    R("R27", "33", "RXD0_P", "RXD0", 84, 54, "eth")
    R("R28", "33", "RXD1_P", "RXD1", 88, 54, "eth")
    R("R29", "33", "CRS_P", "CRS_DV", 92, 54, "eth")
    R("R30", "33", "CLK50", "REFCLK", 96, 54, "eth")
    R("R31", "4.7k", "RMII_STRAP", "+3V3", 84, 50, "eth")
    R("R32", "4.7k", "PHY_LED0", "GND", 88, 50, "eth")
    R("R33", "4.7k", "PHY_LED3", "GND", 92, 50, "eth")
    R("R34", "4.7k", "MDIO", "+3V3", 96, 50, "eth")
    R("R35", "6.19k", "ISET", "GND", 100, 50, "eth")
    R("R36", "10k", "PHY_RST", "+3V3", 104, 50, "eth")
    C("C22", "1uF", "PHY_RST", "GND", 108, 50, "eth")
    C("C23", "100nF", "+3V3", "GND", 84, 46, "eth")
    C("C24", "100nF", "+3V3", "GND", 88, 46, "eth")
    C("C25", "10uF", "REGOUT", "GND", 92, 46, "eth", "0603")
    C("C26", "100nF", "REGOUT", "GND", 96, 46, "eth")
    add(
        "J2",
        "HR911105A",
        "Connector_RJ:RJ45_Hanrun_HR911105A_Horizontal",
        [
            pin(1, "TD+", "passive", "left", "TD_P"),
            pin(2, "TD-", "passive", "left", "TD_N"),
            pin(3, "RD+", "passive", "left", "RD_P"),
            pin(4, "TCT", "passive", "left", "+3V3"),
            pin(5, "RCT", "passive", "right", "+3V3"),
            pin(6, "RD-", "passive", "right", "RD_N"),
            pin(7, "NC", "no_connect", "right", None),
            pin(8, "LED", "no_connect", "right", None),
            pin(9, "L1", "no_connect", "right", None),
            pin(10, "L2", "no_connect", "right", None),
            pin(11, "L3", "no_connect", "right", None),
            pin(12, "L4", "no_connect", "right", None),
            pin("SH", "SH", "passive", "left", "GND"),
        ],
        "eth",
        92,
        78,
        mpn="HR911105A",
        lcsc="C12074",
    )
    C("C27", "100nF", "+3V3", "GND", 104, 70, "eth")

    # ---- eMMC ----
    balls = emmc_balls()
    signal = {
        "DAT0": "EMMC_D0",
        "DAT1": "EMMC_D1",
        "DAT2": "EMMC_D2",
        "DAT3": "EMMC_D3",
        "DAT4": None,
        "DAT5": None,
        "DAT6": None,
        "DAT7": None,
        "CLK": "EMMC_CLK",
        "CMD": "EMMC_CMD",
        "DS": None,
        "RST_n": "EMMC_RST",
        "VDDi": "EMMC_VDDI",
        "VCC": "+3V3",
        "VCCQ": "+3V3",
        "VSS": "GND",
        "VSSQ": "GND",
    }
    epins = []
    for num, name, _ci, _row in balls:
        if name not in signal:
            continue  # NC, RFU, VSF stay off the netlist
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
            et, side = "passive", "left"
        else:
            et, side = "bidirectional", "left"
        epins.append(pin(num, f"{name}_{num}" if net in ("GND", "+3V3") else name, et, side, net))
    # stable order: signals on the left, power on the right, by ball name
    epins.sort(key=lambda p: (0 if p[3] == "left" else 1, p[0]))
    add(
        "U6",
        "THGBMJG6C1LBAIL",
        "dhsd:THGBMJG6C1LBAIL",
        epins,
        "emmc",
        28,
        82,
        mpn="THGBMJG6C1LBAIL",
        lcsc="C524518",
    )
    for net, ref, x in (
        ("EMMC_CMD", "R37", 14),
        ("EMMC_D0", "R38", 18),
        ("EMMC_D1", "R39", 22),
        ("EMMC_D2", "R40", 26),
        ("EMMC_D3", "R41", 30),
        ("EMMC_RST", "R42", 34),
    ):
        R(ref, "10k", net, "+3V3", x, 90, "emmc")
    C("C28", "4.7uF", "+3V3", "GND", 14, 86, "emmc")
    C("C29", "100nF", "+3V3", "GND", 18, 86, "emmc")
    C("C30", "4.7uF", "+3V3", "GND", 22, 86, "emmc")
    C("C31", "100nF", "+3V3", "GND", 26, 86, "emmc")
    C("C32", "1uF", "EMMC_VDDI", "GND", 30, 86, "emmc")
    R("R43", "10k", "CAM_SDA", "+3V3", 14, 94, "cam")
    R("R44", "10k", "CAM_SCL", "+3V3", 18, 94, "cam")

    # ---- camera, Raspberry Pi 15-pin CSI ----
    cam_nets = {
        1: "GND",
        2: "CSI_D0_N",
        3: "CSI_D0_P",
        4: "GND",
        5: "CSI_D1_N",
        6: "CSI_D1_P",
        7: "GND",
        8: "CSI_CLK_N",
        9: "CSI_CLK_P",
        10: "GND",
        11: "CAM_EN",
        12: "CAM_IO1",
        13: "CAM_SCL",
        14: "CAM_SDA",
        15: "+3V3",
        16: "GND",
        17: "GND",
    }
    add(
        "J3",
        "CAM",
        "dhsd:AFA07-S15FCA-00",
        [
            pin(n, f"P{n}", "passive" if cam_nets[n] not in ("GND", "+3V3") else "power_in", "left" if n <= 9 else "right", cam_nets[n])
            for n in range(1, 18)
        ],
        "cam",
        58,
        18,
        rot=180,
        mpn="AFA07-S15FCA-00",
        lcsc="C262721",
    )

    # ---- SD path, copied from the v2.1 nets ----
    add(
        "U3",
        "JBL-102010052",
        "dhsd:JBL-102010052",
        [
            pin(1, "DAT2", "passive", "left", "SD_DAT2"),
            pin(2, "DAT3", "passive", "left", "SD_DAT3"),
            pin(3, "CMD", "passive", "left", "SD_CMD"),
            pin(4, "VDD", "passive", "left", "VDD_REAL"),
            pin(5, "CLK", "passive", "right", "SD_CLK"),
            pin(6, "VSS", "power_in", "right", "GND"),
            pin(7, "DAT0", "passive", "right", "SD_DAT0"),
            pin(8, "DAT1", "passive", "right", "SD_DAT1"),
            pin(9, "GND", "power_in", "left", "GND"),
            pin(10, "GND", "power_in", "left", "GND"),
            pin(11, "GND", "power_in", "left", "GND"),
            pin(12, "GND", "power_in", "left", "GND"),
            pin("CD", "CD", "no_connect", "right", None),
        ],
        "sd",
        108,
        40,
        rot=90,
        mpn="JBL-102010052",
        lcsc="C49441431",
    )
    # COM to the card, NO to the reader (mux high), NC to the printer (mux low)
    mux = [
        pin(1, "COM1", "passive", "left", "SD_DAT2"),
        pin(2, "GND", "power_in", "left", "GND"),
        pin(3, "COM2", "passive", "left", "SD_DAT3"),
        pin(4, "COM3", "passive", "left", "SD_CMD"),
        pin(5, "VDD", "power_in", "left", "+3V3"),
        pin(6, "COM4", "passive", "left", "SD_CLK"),
        pin(7, "COM5", "passive", "left", "SD_DAT0"),
        pin(8, "NO1", "passive", "left", "RD_DAT2"),
        pin(9, "COM6", "passive", "left", "SD_DAT1"),
        pin(10, "NO2", "passive", "left", "RD_DAT3"),
        pin(11, "IN2", "passive", "right", "MUX"),
        pin(12, "NO3", "passive", "right", "RD_CMD"),
        pin(13, "NO6", "passive", "right", "RD_DAT1"),
        pin(14, "NO4", "passive", "right", "RD_CLK"),
        pin(15, "NO5", "passive", "right", "RD_DAT0"),
        pin(16, "NC5", "passive", "right", "PR_DAT0"),
        pin(17, "EN#", "passive", "right", "GND"),
        pin(18, "NC4", "passive", "right", "PR_CLK"),
        pin(19, "NC6", "passive", "right", "PR_DAT1"),
        pin(20, "NC3", "passive", "right", "PR_CMD"),
        pin(21, "IN1", "passive", "right", "MUX"),
        pin(22, "NC2", "passive", "right", "PR_DAT3"),
        pin(23, "NC1", "passive", "right", "PR_DAT2"),
        pin(24, "NC", "no_connect", "right", None),
        pin(25, "EP", "power_in", "left", "GND"),
    ]
    add(
        "U4",
        "PI3A27518",
        "Package_DFN_QFN:TQFN-24-1EP_4x4mm_P0.5mm_EP2.6x2.6mm",
        mux,
        "sd",
        92,
        32,
        mpn="PI3A27518ZDEX",
        lcsc="C3001682",
    )
    gl = [
        pin(1, "VSS", "power_in", "left", "GND"),
        pin(2, "D1", "passive", "left", "RD_DAT1"),
        pin(3, "D0", "passive", "left", "RD_DAT0"),
        pin(4, "CLK", "passive", "left", "RD_CLK"),
        pin(5, "CMD", "passive", "left", "RD_CMD"),
        pin(6, "D3", "passive", "left", "RD_DAT3"),
        pin(7, "D2", "passive", "left", "RD_DAT2"),
        pin(8, "PMOS", "passive", "left", "PMOS"),
        pin(9, "VDD", "passive", "right", "GL_VDD"),
        pin(10, "5V", "power_in", "right", "+5V"),
        pin(11, "GPIO", "no_connect", "right", None),
        pin(12, "LED", "no_connect", "right", None),
        pin(13, "VDDA", "passive", "right", "GL_VDD"),
        pin(14, "VSS", "power_in", "right", "GND"),
        pin(15, "DP", "passive", "right", "USB_DP_R"),
        pin(16, "DM", "passive", "right", "USB_DM_R"),
    ]
    add(
        "U5",
        "GL823K",
        "Package_SO:SSOP-16_3.9x4.9mm_P0.635mm",
        gl,
        "sd",
        78,
        40,
        mpn="GL823K-HCY04",
        lcsc="C284879",
    )
    R("R45", "22", "USB_DM", "USB_DM_R", 70, 44, "sd")
    R("R46", "22", "USB_DP", "USB_DP_R", 74, 44, "sd")
    add(
        "U11",
        "USBLC6-2SC6",
        "Package_TO_SOT_SMD:SOT-23-6",
        [
            pin(1, "IO1", "bidirectional", "left", "USB_DM_R"),
            pin(6, "IO1", "bidirectional", "left", "USB_DM_R"),
            pin(3, "IO2", "bidirectional", "right", "USB_DP_R"),
            pin(4, "IO2", "bidirectional", "right", "USB_DP_R"),
            pin(2, "GND", "power_in", "left", "GND"),
            pin(5, "VBUS", "power_in", "right", "+5V"),
        ],
        "sd",
        70,
        36,
        mpn="USBLC6-2SC6",
        lcsc="C7519",
    )
    C("C33", "100nF", "+5V", "GND", 78, 36, "sd")
    C("C34", "100nF", "GL_VDD", "GND", 82, 36, "sd")
    C("C35", "100nF", "+3V3", "GND", 86, 36, "sd")
    C("C36", "100nF", "VDD_REAL", "GND", 90, 36, "sd")

    def load(ref, vin, en, x, y):
        add(
            ref,
            "TPS22917",
            "Package_TO_SOT_SMD:SOT-23-6",
            [
                pin(1, "VIN", "passive", "left", vin),
                pin(2, "GND", "power_in", "left", "GND"),
                pin(3, "ON", "input", "left", en),
                pin(4, "CT", "no_connect", "right", None),
                pin(5, "QOD", "no_connect", "right", None),
                pin(6, "VOUT", "passive", "right", "VDD_REAL"),
            ],
            "sd",
            x,
            y,
            mpn="TPS22917DBVR",
            lcsc="C2681320",
        )

    load("U9", "PMOS", "EN_READER", 78, 24)
    load("U10", "HEADER_VDD", "EN_PRINTER", 90, 24)
    add(
        "J4",
        "FPC",
        "dhsd:AFA07-S08FCA-00",
        [
            pin(1, "DAT1", "passive", "left", "PR_DAT1"),
            pin(2, "DAT0", "passive", "left", "PR_DAT0"),
            pin(3, "GND", "power_in", "left", "GND"),
            pin(4, "CLK", "passive", "left", "PR_CLK"),
            pin(5, "VDD", "passive", "right", "HEADER_VDD"),
            pin(6, "CMD", "passive", "right", "PR_CMD"),
            pin(7, "DAT3", "passive", "right", "PR_DAT3"),
            pin(8, "DAT2", "passive", "right", "PR_DAT2"),
            pin(9, "SH", "passive", "right", "GND"),
            pin(10, "SH", "passive", "left", "GND"),
        ],
        "sd",
        108,
        22,
        rot=0,
        mpn="AFA07-S08FCA-00",
        lcsc="C262714",
    )


# ---------------------------------------------------------------------------
# Schematic
# ---------------------------------------------------------------------------

def sexp_pin(num, name, etype, x, y, angle):
    return f"""\t\t\t(pin {etype} line
\t\t\t\t(at {r4(x)} {r4(y)} {angle})
\t\t\t\t(length 2.54)
\t\t\t\t(name "{name}" (effects (font (size 1.27 1.27))))
\t\t\t\t(number "{num}" (effects (font (size 1.27 1.27))))
\t\t\t)"""


def symbol_geometry(comp):
    left = [p for p in comp["pins"] if p[3] == "left"]
    right = [p for p in comp["pins"] if p[3] == "right"]
    n = max(len(left), len(right), 1)
    height = (n - 1) * 2.54 + 5.08
    # Widths are multiples of 1.27 mm so pin tips land on the schematic grid.
    width = 48.26 if n > 12 else 30.48
    return left, right, width, height


def emit_lib_symbol(comp) -> str:
    left, right, width, height = symbol_geometry(comp)
    name = comp["ref"] + "_" + comp["value"]
    # unique lib id per ref so two resistors can share a shape but we embed each
    lib = f"dhsd:{comp['ref']}"
    comp["lib"] = lib
    body = []
    # left pin tips
    def ys(k):
        if k == 0:
            return []
        top = (k - 1) * 2.54 / 2
        return [top - i * 2.54 for i in range(k)]

    pin_at = {}
    for p, y in zip(left, ys(len(left))):
        pin_at[p[0]] = (-width / 2 - 2.54, y, 180)
    for p, y in zip(right, ys(len(right))):
        pin_at[p[0]] = (width / 2 + 2.54, y, 0)
    comp["pin_at"] = pin_at
    comp["box"] = (width, height)
    lines = [
        f'\t\t(symbol "{lib}"',
        "\t\t\t(exclude_from_sim no)",
        "\t\t\t(in_bom yes)",
        "\t\t\t(on_board yes)",
        f'\t\t\t(property "Reference" "{comp["ref"][0]}" (at 0 {r4(height/2 + 1.5)} 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)))",
        "\t\t\t)",
        f'\t\t\t(property "Value" "{comp["value"]}" (at 0 {r4(-height/2 - 1.5)} 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)))",
        "\t\t\t)",
        f'\t\t\t(property "Footprint" "{comp["footprint"]}" (at 0 0 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))",
        "\t\t\t)",
        '\t\t\t(property "Datasheet" "" (at 0 0 0)',
        "\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))",
        "\t\t\t)",
        f'\t\t\t(symbol "{comp["ref"]}_0_1"',
        f'\t\t\t\t(rectangle (start {r4(-width/2)} {r4(height/2)}) (end {r4(width/2)} {r4(-height/2)})',
        "\t\t\t\t\t(stroke (width 0.254) (type default))",
        "\t\t\t\t\t(fill (type background))",
        "\t\t\t\t)",
        "\t\t\t)",
        f'\t\t\t(symbol "{comp["ref"]}_1_1"',
    ]
    for p in comp["pins"]:
        x, y, ang = pin_at[p[0]]
        lines.append(sexp_pin(p[0], p[1], p[2], x, y, ang))
    lines.append("\t\t\t)")
    lines.append("\t\t)")
    return "\n".join(lines)


def emit_power_symbols() -> str:
    out = []
    for name in ("GND", "+3V3", "+5V", "+12V"):
        out.append(
            f'''\t\t(symbol "dhsd:{name}"
\t\t\t(power)
\t\t\t(pin_names (offset 0) (hide yes))
\t\t\t(exclude_from_sim no)
\t\t\t(in_bom no)
\t\t\t(on_board no)
\t\t\t(property "Reference" "#PWR" (at 0 -3.81 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(property "Value" "{name}" (at 0 3.5 0)
\t\t\t\t(effects (font (size 1.27 1.27)))
\t\t\t)
\t\t\t(property "Footprint" "" (at 0 0 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(property "Datasheet" "" (at 0 0 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(symbol "{name}_0_1"
\t\t\t\t(polyline (pts (xy 0 0) (xy 0 2.54))
\t\t\t\t\t(stroke (width 0) (type default)) (fill (type none)))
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
        '''\t\t(symbol "dhsd:PWR_FLAG"
\t\t\t(power)
\t\t\t(pin_names (offset 0) (hide yes))
\t\t\t(exclude_from_sim no)
\t\t\t(in_bom no)
\t\t\t(on_board no)
\t\t\t(property "Reference" "#FLG" (at 0 1.905 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(property "Value" "PWR_FLAG" (at 0 3.81 0)
\t\t\t\t(effects (font (size 1.27 1.27)))
\t\t\t)
\t\t\t(property "Footprint" "" (at 0 0 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(property "Datasheet" "" (at 0 0 0)
\t\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t\t)
\t\t\t(symbol "PWR_FLAG_0_1"
\t\t\t\t(polyline (pts (xy 0 0) (xy 0 2.54))
\t\t\t\t\t(stroke (width 0) (type default)) (fill (type none)))
\t\t\t)
\t\t\t(symbol "PWR_FLAG_1_1"
\t\t\t\t(pin power_out line (at 0 0 90) (length 0)
\t\t\t\t\t(name "pwr" (effects (font (size 1.27 1.27))))
\t\t\t\t\t(number "1" (effects (font (size 1.27 1.27))))
\t\t\t\t)
\t\t\t)
\t\t)'''
    )
    return "\n".join(out)


def layout_schematic():
    order = ["pwr", "mod", "io", "eth", "emmc", "cam", "sd"]
    x = 76.2
    for group in order:
        members = [c for c in COMPS if c["group"] == group]
        y = 508.0
        col_w = 0.0
        for c in members:
            _l, _r, w, h = symbol_geometry(c)
            if y - h < 25:
                x += col_w + 76.2
                y = 508.0
                col_w = 0.0
            c["sch"] = (x + w / 2, y - h / 2)
            y -= h + 15.24
            col_w = max(col_w, w)
        x += col_w + 76.2


def write_schematic():
    layout_schematic()
    libs = [emit_lib_symbol(c) for c in COMPS]
    libs.append(emit_power_symbols())
    chunks = []
    pwr_i = 1
    flag_done = set()
    for c in COMPS:
        sx, sy = c["sch"]
        chunks.append(
            f'''\t(symbol
\t\t(lib_id "{c["lib"]}")
\t\t(at {r4(sx)} {r4(sy)} 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom yes)
\t\t(on_board yes)
\t\t(dnp no)
\t\t(uuid "{uid()}")
\t\t(property "Reference" "{c["ref"]}" (at {r4(sx)} {r4(sy + c["box"][1]/2 + 2.5)} 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Value" "{c["value"]}" (at {r4(sx)} {r4(sy - c["box"][1]/2 - 2.5)} 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Footprint" "{c["footprint"]}" (at {r4(sx)} {r4(sy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(property "Datasheet" "" (at {r4(sx)} {r4(sy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(property "MPN" "{c["mpn"]}" (at {r4(sx)} {r4(sy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(property "LCSC" "{c["lcsc"]}" (at {r4(sx)} {r4(sy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)'''
        )
        for p in c["pins"]:
            chunks.append(f'\t\t(pin "{p[0]}" (uuid "{uid()}"))')
        chunks.append(
            f'''\t\t(instances
\t\t\t(project "mcu-board"
\t\t\t\t(path "/{SHEET}"
\t\t\t\t\t(reference "{c["ref"]}")
\t\t\t\t\t(unit 1)
\t\t\t\t)
\t\t\t)
\t\t)
\t)'''
        )
        for p in c["pins"]:
            net = p[4]
            if net is None or p[2] == "no_connect":
                continue
            px, py, ang = c["pin_at"][p[0]]
            # KiCad places a symbol pin at (at.x + pin.x, at.y - pin.y).
            wx, wy = sx + px, sy - py
            if net in ("GND", "+3V3", "+5V", "+12V"):
                # power symbol sits on the pin
                chunks.append(
                    f'''\t(symbol
\t\t(lib_id "dhsd:{net}")
\t\t(at {r4(wx)} {r4(wy)} 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom no)
\t\t(on_board no)
\t\t(dnp no)
\t\t(uuid "{uid()}")
\t\t(property "Reference" "#PWR{pwr_i:03d}" (at {r4(wx)} {r4(wy - 2)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(property "Value" "{net}" (at {r4(wx)} {r4(wy + 3.5)} 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Footprint" "" (at {r4(wx)} {r4(wy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(property "Datasheet" "" (at {r4(wx)} {r4(wy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(pin "1" (uuid "{uid()}"))
\t\t(instances (project "mcu-board" (path "/{SHEET}" (reference "#PWR{pwr_i:03d}") (unit 1))))
\t)'''
                )
                pwr_i += 1
                if net not in flag_done:
                    flag_done.add(net)
                    # Keep the flag stub horizontal so it does not cross the next pin.
                    out = -1 if ang == 180 else 1
                    fx, fy = wx + out * 7.62, wy
                    chunks.append(
                        f'''\t(wire (pts (xy {r4(wx)} {r4(wy)}) (xy {r4(fx)} {r4(fy)}))
\t\t(stroke (width 0) (type default)) (uuid "{uid()}"))'''
                    )
                    chunks.append(
                        f'''\t(symbol
\t\t(lib_id "dhsd:PWR_FLAG")
\t\t(at {r4(fx)} {r4(fy)} 0)
\t\t(unit 1)
\t\t(exclude_from_sim no)
\t\t(in_bom no)
\t\t(on_board no)
\t\t(dnp no)
\t\t(uuid "{uid()}")
\t\t(property "Reference" "#FLG{pwr_i:03d}" (at {r4(fx + 5)} {r4(fy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(property "Value" "PWR_FLAG" (at {r4(fx)} {r4(fy + 3.5)} 0)
\t\t\t(effects (font (size 1.27 1.27)))
\t\t)
\t\t(property "Footprint" "" (at {r4(fx)} {r4(fy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(property "Datasheet" "" (at {r4(fx)} {r4(fy)} 0)
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t\t(pin "1" (uuid "{uid()}"))
\t\t(instances (project "mcu-board" (path "/{SHEET}" (reference "#FLG{pwr_i:03d}") (unit 1))))
\t)'''
                    )
                    pwr_i += 1
            else:
                # stub then a global label
                if ang == 180:
                    ex, ey, la = wx - 2.54, wy, 180
                    justify = "right"
                else:
                    ex, ey, la = wx + 2.54, wy, 0
                    justify = "left"
                chunks.append(
                    f'''\t(wire (pts (xy {r4(wx)} {r4(wy)}) (xy {r4(ex)} {r4(ey)}))
\t\t(stroke (width 0) (type default)) (uuid "{uid()}"))'''
                )
                chunks.append(
                    f'''\t(global_label "{net}"
\t\t(shape bidirectional)
\t\t(at {r4(ex)} {r4(ey)} {la})
\t\t(effects (font (size 1.27 1.27)) (justify {justify}))
\t\t(uuid "{uid()}")
\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {r4(ex)} {r4(ey)} {la})
\t\t\t(effects (font (size 1.27 1.27)) (hide yes))
\t\t)
\t)'''
                )
    notes = (
        "DHSD v3 SD MCU. One 3.3 V rail from the switched 5 V powers the P4-Core and the board. "
        "GPIO14-19 are not on this module: mux GPIO6, reader power GPIO7, printer power GPIO8, aux GPIO12/13. "
        "Card power never both on. Mux low (100k pulldown) keeps the card with the printer. "
        "eMMC is Kioxia THGBMJG6C1LBAIL, 8 GB, 4-bit, 3.3 V VCC and VCCQ. "
        "WS2812 chain runs from 5 V through a 74AHCT1G125. USB D+/D- have 22 ohm and USBLC6. No module pin is cut."
    )
    text = f'''(kicad_sch
\t(version 20250114)
\t(generator "eeschema")
\t(generator_version "9.0")
\t(uuid "{SHEET}")
\t(paper "A0")
\t(title_block
\t\t(title "DHSD v3 SD MCU board")
\t\t(date "2026-12-07")
\t\t(rev "0.2")
\t\t(company "Krish Patel")
\t\t(comment 1 "ESP32-P4-Core. Ethernet, camera, eMMC, and the muxed farm card are on this board.")
\t\t(comment 2 "No pin cutting. One shared 3.3 V rail. WS2812 from 5 V.")
\t)
\t(lib_symbols
{chr(10).join(libs)}
\t)
{chr(10).join(chunks)}
\t(text "{notes}"
\t\t(at 25 20 0)
\t\t(effects (font (size 1.27 1.27)))
\t\t(uuid "{uid()}")
\t)
\t(sheet_instances
\t\t(path "/" (page "1"))
\t)
\t(embedded_fonts no)
)
'''
    SCH.write_text(text)
    sym_dir = ROOT / "symbols"
    sym_dir.mkdir(exist_ok=True)
    body = "\n".join(libs).replace('(symbol "dhsd:', '(symbol "')
    (sym_dir / "dhsd.kicad_sym").write_text(
        "(kicad_symbol_lib\n\t(version 20241209)\n\t(generator \"gen_board\")\n"
        + body
        + "\n)\n"
    )
    (ROOT / "sym-lib-table").write_text(
        """(sym_lib_table
  (version 7)
  (lib (name "dhsd")(type "KiCad")(uri "${KIPRJMOD}/symbols/dhsd.kicad_sym")(options "")(descr "DHSD v3 SD MCU symbols"))
)
"""
    )
    xs = [c["sch"][0] + c["box"][0] for c in COMPS]
    ys = [c["sch"][1] + c["box"][1] / 2 for c in COMPS]
    print(f"schematic extent x {max(xs):.0f} y {max(ys):.0f}")


# ---------------------------------------------------------------------------
# PCB
# ---------------------------------------------------------------------------

LIB_DIRS = {
    "dhsd": str(PRETTY),
}


def lib_dir(nick: str) -> str:
    if nick == "dhsd":
        return str(PRETTY)
    return str(KICAD_FP / f"{nick}.pretty")


def place_board():
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    settings = board.GetDesignSettings()
    settings.m_MinClearance = pcbnew.FromMM(0.15)
    settings.m_TrackMinWidth = pcbnew.FromMM(0.15)
    settings.m_NetSettings.GetDefaultNetclass().SetClearance(pcbnew.FromMM(0.15))
    settings.m_CopperEdgeClearance = pcbnew.FromMM(0.5)
    settings.m_HoleClearance = pcbnew.FromMM(0.2)
    settings.m_MinThroughDrill = pcbnew.FromMM(0.2)
    settings.m_ViasMinSize = pcbnew.FromMM(0.4)
    settings.m_ViasMinAnnularWidth = pcbnew.FromMM(0.1)
    settings.m_HoleToHoleMin = pcbnew.FromMM(0.25)
    tb = board.GetTitleBlock()
    tb.SetTitle("DHSD v3 SD MCU board")
    tb.SetDate("2026-12-07")
    tb.SetRevision("0.2")
    tb.SetCompany("Krish Patel")

    nets = {}

    def net_of(name: str):
        if name not in nets:
            item = pcbnew.NETINFO_ITEM(board, name)
            board.Add(item)
            nets[name] = item
        return nets[name]

    def load_fp(c):
        nick, fpname = c["footprint"].split(":", 1)
        libpath = lib_dir(nick)
        fp = pcbnew.FootprintLoad(libpath, fpname)
        if fp is None:
            raise SystemExit(f"missing footprint {c['footprint']} for {c['ref']}")
        fp.SetReference(c["ref"])
        fp.SetValue(c["value"])
        return fp

    def assign_nets(fp, c):
        by_num = {}
        for pad in fp.Pads():
            by_num.setdefault(pad.GetNumber(), []).append(pad)
        for p in c["pins"]:
            num, _name, etype, _side, net = p
            if net is None or etype == "no_connect":
                continue
            pads = by_num.get(num)
            if not pads:
                raise SystemExit(f"{c['ref']} missing pad {num}")
            for pad in pads:
                pad.SetNet(net_of(net))

    def put(fp, c, x, y, rot, back):
        fp.SetPosition(pcbnew.VECTOR2I_MM(x, y))
        fp.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
        board.Add(fp)
        if back:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
        ref = fp.Reference()
        ref.SetLayer(pcbnew.F_Fab if not back else pcbnew.B_Fab)
        ref.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
        ref.SetTextThickness(pcbnew.FromMM(0.12))
        assign_nets(fp, c)
        c["x"], c["y"], c["rot"] = x, y, rot

    for c in COMPS:
        if c.get("back"):
            continue
        put(load_fp(c), c, c["x"], c["y"], c["rot"], False)

    # Pack the back side under the module, clear of through-hole drills.
    holes = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            drill = pad.GetDrillSize()
            if drill.x > 0:
                holes.append((pad.GetPosition().x, pad.GetPosition().y, drill.x / 2 + pcbnew.FromMM(1.2)))

    def hits_hole(cx, cy, hw, hh):
        for hx, hy, hr in holes:
            if abs(cx - hx) < hw + hr and abs(cy - hy) < hh + hr:
                return True
        return False

    def extent(fp, layer):
        court = fp.GetCourtyard(layer)
        box = court.BBox() if court.OutlineCount() else fp.GetBoundingBox()
        x0, x1 = box.GetLeft(), box.GetRight()
        y0, y1 = min(box.GetTop(), box.GetBottom()), max(box.GetTop(), box.GetBottom())
        return x0, y0, x1, y1

    pinned_boxes = []
    for c in COMPS:
        if c["ref"] not in PINNED_BACK:
            continue
        x, y, rot = PINNED_BACK[c["ref"]]
        fp = load_fp(c)
        put(fp, c, x, y, rot, True)
        x0b, y0b, x1b, y1b = extent(fp, pcbnew.B_CrtYd)
        pinned_boxes.append((x0b, y0b, x1b, y1b))

    def hits_pinned(cx, cy, hw, hh):
        for x0b, y0b, x1b, y1b in pinned_boxes:
            if cx + hw > x0b and cx - hw < x1b and cy + hh > y0b and cy - hh < y1b:
                return True
        return False

    back = [c for c in COMPS if c.get("back") and c["ref"] not in PINNED_BACK]
    loaded = []
    for c in back:
        fp = load_fp(c)
        fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        x0b, y0b, x1b, y1b = extent(fp, pcbnew.F_CrtYd)
        loaded.append((c, fp, x1b - x0b, y1b - y0b))
    loaded.sort(key=lambda t: -(t[2] * t[3]))
    fx0, fy0, fx1, fy1 = None, None, None, None
    for fp in board.GetFootprints():
        if fp.IsFlipped():
            continue
        x0b, y0b, x1b, y1b = extent(fp, pcbnew.F_CrtYd)
        fx0 = x0b if fx0 is None else min(fx0, x0b)
        fy0 = y0b if fy0 is None else min(fy0, y0b)
        fx1 = x1b if fx1 is None else max(fx1, x1b)
        fy1 = y1b if fy1 is None else max(fy1, y1b)
    x0 = fx0 + pcbnew.FromMM(1.5)
    y_lo = fy0 + pcbnew.FromMM(2)
    x_hi = fx1 - pcbnew.FromMM(1.5)
    cx = x0
    cy = y_lo
    row_h = 0
    gap = pcbnew.FromMM(0.4)
    for c, fp, w, h in loaded:
        if cx + w > x_hi:
            cx = x0
            cy += row_h + gap
            row_h = 0
        guard = 0
        while (hits_hole(cx + w / 2, cy + h / 2, w / 2, h / 2) or hits_pinned(cx + w / 2, cy + h / 2, w / 2, h / 2)) and guard < 800:
            cx += pcbnew.FromMM(1.0)
            if cx + w > x_hi:
                cx = x0
                cy += row_h + gap
                row_h = 0
            guard += 1
        put(fp, c, (cx + w / 2) / 1e6, (cy + h / 2) / 1e6, 0, True)
        cx += w + gap
        row_h = max(row_h, h)

    # Outline from the front courtyards. Top edge stays on the RJ45 face.
    left = right = bottom = top = None
    for fp in board.GetFootprints():
        if fp.IsFlipped():
            continue
        x0b, y0b, x1b, y1b = extent(fp, pcbnew.F_CrtYd)
        left = x0b if left is None else min(left, x0b)
        right = x1b if right is None else max(right, x1b)
        bottom = y0b if bottom is None else min(bottom, y0b)
        top = y1b if top is None else max(top, y1b)
    margin = pcbnew.FromMM(1.0)
    left -= margin
    right += margin
    bottom -= margin
    # Shift so the lower-left margin lands on the origin.
    dx, dy = -left, -bottom
    for fp in board.GetFootprints():
        pos = fp.GetPosition()
        fp.SetPosition(pcbnew.VECTOR2I(pos.x + dx, pos.y + dy))
    right += dx
    top += dy
    # Snap outward to 0.5 mm.
    def snap_up(v):
        step = pcbnew.FromMM(0.5)
        return ((v + step - 1) // step) * step
    right, top = snap_up(right), snap_up(top)
    rect = pcbnew.PCB_SHAPE(board)
    rect.SetShape(pcbnew.SHAPE_T_RECT)
    rect.SetStart(pcbnew.VECTOR2I(0, 0))
    rect.SetEnd(pcbnew.VECTOR2I(right, top))
    rect.SetLayer(pcbnew.Edge_Cuts)
    rect.SetWidth(pcbnew.FromMM(0.1))
    board.Add(rect)
    print(f"outline {right/1e6:.1f} x {top/1e6:.1f} mm")

    title = pcbnew.PCB_TEXT(board)
    title.SetText("DHSD v3 SD MCU")
    title.SetPosition(pcbnew.VECTOR2I_MM(8, 4))
    title.SetLayer(pcbnew.F_SilkS)
    title.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.2), pcbnew.FromMM(1.2)))
    title.SetTextThickness(pcbnew.FromMM(0.15))
    board.Add(title)

    note = pcbnew.PCB_TEXT(board)
    note.SetText("4-layer. In1 solid GND, In2 solid 3.3 V. Do not cut module pins.")
    note.SetPosition(pcbnew.VECTOR2I_MM(40, 4))
    note.SetLayer(pcbnew.Cmts_User)
    note.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
    note.SetTextThickness(pcbnew.FromMM(0.15))
    board.Add(note)

    board.Save(str(PCB))
    report_overlaps(board)


def report_overlaps(board):
    items = []
    for fp in board.GetFootprints():
        layer = pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd
        court = fp.GetCourtyard(layer)
        box = court.BBox() if court.OutlineCount() else fp.GetBoundingBox()
        items.append((fp.GetReference(), fp.IsFlipped(), box))
    hits = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i][1] != items[j][1]:
                continue
            if items[i][2].Intersects(items[j][2]):
                hits.append((items[i][0], items[j][0]))
    print(f"courtyard overlaps: {len(hits)}")
    for a, b in hits[:30]:
        print(f"  {a} {b}")


def write_lib_table():
    (ROOT / "fp-lib-table").write_text(
        """(fp_lib_table
  (version 7)
  (lib (name "dhsd")(type "KiCad")(uri "${KIPRJMOD}/footprints/dhsd.pretty")(options "")(descr "DHSD v3 SD MCU footprints"))
)
"""
    )


def is_back(ref: str) -> bool:
    """Passives and the small power parts sit on the back so the outline can shrink."""
    return ref[0] in ("R", "C") or ref in {"U2", "L1", "U8", "Q1", "D1"}


# Pre-shift coordinates. These stay next to the parts they serve instead of the shelf.
PINNED_BACK = {
    # 22 ohm series resistors, under the gap between the module and the card reader.
    "R45": (54.5, 39.0, 90),
    "R46": (54.5, 36.5, 90),
    # eMMC pull-ups and decoupling, on the back of the eMMC.
    "R37": (22.1, 45.8, 0),
    "R38": (24.6, 45.8, 0),
    "R39": (27.1, 45.8, 0),
    "R40": (29.6, 45.8, 0),
    "R41": (32.1, 45.8, 0),
    "R42": (34.6, 45.8, 0),
    "C28": (20.0, 54.0, 0),
    "C29": (23.2, 54.0, 0),
    "C30": (26.4, 54.0, 0),
    "C31": (29.6, 54.0, 0),
    "C32": (32.6, 54.0, 0),
}


def relayout():
    """Top side holds the module, jack, eMMC, SD path, and the connectors.

    The RJ45 opens off the top edge. Passives are packed later, on the back.
    """
    top = {
        # Module. CSI edge faces down. eMMC and the RJ45 sit above it. SD path is to the right.
        "U1": (40, 32, 0),
        "J1": (12, 36, 90),
        "U6": (26, 51, 0),
        "U7": (42, 51, 0),
        "Y1": (50, 51, 90),
        "J2": (64, 43, 0),
        "J3": (40, 14, 0),
        "U5": (58, 28, 0),
        "U4": (58, 20, 0),
        "U11": (58, 36, 0),
        "U9": (66, 28, 0),
        "U10": (66, 20, 0),
        "U3": (78, 30, 0),
        "J4": (78, 18, 0),
        "SW1": (23, 22, 0),
        "SW2": (23, 26, 0),
        "SW3": (23, 30, 0),
        "SW4": (23, 34, 0),
        "SW5": (23, 18, 0),
        "LED1": (20, 14, 0),
        "LED2": (26, 14, 0),
        "LED3": (11, 47, 0),
        "LED4": (11, 51, 0),
        "LED5": (11, 55, 0),
        "LED6": (16, 55, 0),
        "J5": (58, 6, 180),
        "J6": (72, 6, 180),
        "J7": (84.5, 6, 180),
        "J8": (44, 6, 180),
    }
    for c in COMPS:
        if c["ref"] in top:
            c["x"], c["y"], c["rot"] = top[c["ref"]]
            c["back"] = False
        elif is_back(c["ref"]):
            c["x"], c["y"], c["rot"] = (0.0, 0.0, 0)
            c["back"] = True
        else:
            raise SystemExit(f"no placement for {c['ref']}")


def main():
    write_footprints()
    build_parts()
    # unique refs
    refs = [c["ref"] for c in COMPS]
    dup = {r for r in refs if refs.count(r) > 1}
    if dup:
        raise SystemExit(f"duplicate refs {dup}")
    relayout()
    write_schematic()
    write_lib_table()
    place_board()
    print(f"parts {len(COMPS)}")
    print(f"wrote {SCH.name} and {PCB.name}")


if __name__ == "__main__":
    main()
