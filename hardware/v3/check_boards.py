"""Regression checks for the three v3 assemblies. Run with KiCad 10 Python."""
import csv
import json
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import pcbnew as pcb

ROOT = Path(__file__).resolve().parent
AC = "GND_SELV +12V_FUSED +5V_MCU UART_AC_TX UART_AC_RX OUTLET_REQ AC_CF1 GND_SELV GND_SELV NC".split()
MCU = "GND +12V AC_5V_IN AC_UART_RX AC_UART_TX LINK_REQ_J AC_CF1 GND GND NC".split()


def require(test, detail):
    if not test:
        raise ValueError(detail)


def inspect_board(path, ac):
    board = pcb.LoadBoard(str(path))
    parts = {part.GetReference(): part for part in board.GetFootprints()}
    with (path.parent / "BOM.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len(parts) == len(board.GetFootprints()), "Duplicate or missing parts")
    require({row["Reference"] for row in rows} == set(parts), "BOM reference mismatch")
    for row in rows:
        ref = row["Reference"]
        part = parts[ref]
        require(part.GetLayer() == pcb.F_Cu, f"{ref} on back")
        require(part.GetValue() == row["Value"], f"{ref} value mismatch")
        require(part.GetFPIDAsString() == row["Footprint"], f"{ref} footprint mismatch")
        for field in (part.Reference(), part.Value()):
            require(not field.IsVisible() or field.GetLayer() not in (pcb.F_SilkS, pcb.B_SilkS),
                    f"{ref} visible field on silk")

    def pin(ref, number, expected):
        pad = parts[ref].FindPadByNumber(str(number))
        net = pad.GetNetname().lstrip("/")
        if net.startswith("unconnected-"):
            net = "NC"
        require(net == expected, f"{ref}.{number} expected {expected}, got {net}")
        return pcb.ToMM(pad.GetPosition())

    for index, expected in enumerate(AC if ac else MCU):
        row, station = divmod(index, 5)
        xy = pin("J3" if ac else "J1", index + 1, expected)
        x = 127.41 - 3 * row if ac else 15.19 + 3 * row
        require(xy == (round(x, 2), 72 - 3 * station), f"Link pin {index + 1} moved to {xy}")
    if ac:
        require(not any("STM32" in part.GetValue().upper() for part in parts.values()), "AC MCU")
        load = set("AC_L_IN AC_L_FUSED AC_L_RELAY OUTLET_L AC_N OUTLET_N PE".split())
        for item in board.GetTracks():
            if item.GetNetname().lstrip("/") in load:
                require(item.GetClass() == "PCB_TRACK" and item.GetWidth() >= pcb.FromMM(5),
                        f"Load via or narrow track on {item.GetNetname()}")
    else:
        for number, net in [(11, "OUTLET_REQ"), (12, "AC_UART_RX"), (13, "AC_UART_TX"), (19, "AC_CF1")]:
            pin("U1", number, net)
        pin("R6", 1, "OUTLET_REQ")
        pin("R6", 2, "LINK_REQ_J")
        for number, net in [(4, "ETH_TCT"), (5, "ETH_RCT")]:
            pin("J2", number, net)
            pin(f"C{57 + number}", 1, net)
            pin(f"C{57 + number}", 2, "GND")
        pin("J2", 8, "GND")
        prefix = "USB_" if path.parent.name == "mcu-sd" else "USB_HOST_"
        pin("U1", 35, prefix + "DM")
        pin("U1", 36, prefix + "DP")
    print(path.parent.name, len(parts), "front footprints, BOM and link OK")


def check(project, temp):
    for group, command, suffix in [("sch", "erc", ".kicad_sch"), ("pcb", "drc", ".kicad_pcb")]:
        args = ["kicad-cli", group, command, "--format", "json", "--severity-all"]
        if group == "pcb":
            args.extend(["--refill-zones", "--schematic-parity"])
        out = temp / f"{project.parent.name}-{command}.json"
        subprocess.run([*args, "-o", str(out), str(project.with_suffix(suffix))], check=True)
        data = json.loads(out.read_text(encoding="utf8"))
        issues = data.get("violations", [])
        for sheet in data.get("sheets", []):
            issues.extend(sheet["violations"])
        for category in ("unconnected_items", "schematic_parity"):
            require(not data.get(category), f"{category} in {project}")
        counts = Counter((item["severity"], item["type"]) for item in issues)
        print(command, counts)
        require(all(key == ("warning", "lib_footprint_mismatch") for key in counts),
                f"Unexpected {command} findings in {project}")
    inspect_board(project.with_suffix(".kicad_pcb"), project.parent.name == "ac-board")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        for stem in ("ac-board/ac-board", "mcu-sd/mcu-board", "mcu-board/mcu-board"):
            check(ROOT / stem, Path(directory))
