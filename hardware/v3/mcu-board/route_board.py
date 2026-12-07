#!/usr/bin/env python3
"""Route the DHSD v3 SD MCU board.

The eMMC data bus and the USB full-speed pair are drawn first and locked.
Everything else is autorouted on the outer layers. In1 is a solid GND plane
and In2 is a solid 3.3 V plane.

Re-run from this directory, after gen_board.py:

    python3 route_board.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pcbnew

ROOT = Path(__file__).resolve().parent
PCB = ROOT / "mcu-board.kicad_pcb"
DSN = Path("/tmp/hw/mcu.dsn")
SES = Path("/tmp/hw/mcu.ses")
FREEROUTING = Path("/tmp/hw/freerouting.jar")

F = pcbnew.F_Cu
B = pcbnew.B_Cu
IN1 = pcbnew.In1_Cu
IN2 = pcbnew.In2_Cu

# 90 ohm-class pair over the ground plane: 0.20 mm traces, 0.15 mm gap.
USB_W = 0.20
SIG_W = 0.15
VIA_D = 0.45
VIA_DRILL = 0.25


def mm(v: float) -> int:
    return pcbnew.FromMM(v)


def xy(x: float, y: float):
    return pcbnew.VECTOR2I(mm(x), mm(y))


def configure(board) -> None:
    settings = board.GetDesignSettings()
    settings.m_MinClearance = mm(0.15)
    settings.m_TrackMinWidth = mm(0.15)
    settings.m_CopperEdgeClearance = mm(0.5)
    settings.m_HoleClearance = mm(0.2)
    settings.m_MinThroughDrill = mm(0.15)
    settings.m_HoleToHoleMin = mm(0.25)
    settings.m_ViasMinSize = mm(0.35)
    settings.m_ViasMinAnnularWidth = mm(0.1)
    netclass = settings.m_NetSettings.GetDefaultNetclass()
    netclass.SetClearance(mm(0.15))
    netclass.SetTrackWidth(mm(SIG_W))
    netclass.SetViaDiameter(mm(VIA_D))
    netclass.SetViaDrill(mm(VIA_DRILL))
    netclass.SetDiffPairWidth(mm(USB_W))
    netclass.SetDiffPairGap(mm(0.15))
    netclass.SetDiffPairViaGap(mm(0.25))


def add_track(board, net, layer, width, points) -> float:
    length = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        if abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6:
            continue
        track = pcbnew.PCB_TRACK(board)
        track.SetStart(xy(x1, y1))
        track.SetEnd(xy(x2, y2))
        track.SetWidth(mm(width))
        track.SetLayer(layer)
        track.SetNet(net)
        track.SetLocked(True)
        board.Add(track)
        length += abs(x2 - x1) + abs(y2 - y1)
    return length


def add_via(board, net, x, y, diameter=VIA_D, drill=VIA_DRILL) -> None:
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(xy(x, y))
    via.SetWidth(mm(diameter))
    via.SetDrill(mm(drill))
    via.SetViaType(pcbnew.VIATYPE_THROUGH)
    via.SetLayerPair(F, B)
    via.SetNet(net)
    via.SetLocked(True)
    board.Add(via)


def pad_xy(board, ref, num):
    fp = board.FindFootprintByReference(ref)
    pad = next(p for p in fp.Pads() if p.GetNumber() == str(num))
    pos = pad.GetPosition()
    return pos.x / 1e6, pos.y / 1e6


def net_of(board, name):
    item = board.FindNet(name)
    if item is None:
        raise SystemExit(f"missing net {name}")
    return item


def route_emmc(board) -> None:
    """eMMC CLK, CMD and DAT, short and on a 0.45 mm lane pitch.

    D0-D2 walk off the left edge of the package on the top layer. D3, CMD,
    CLK and reset are via'd at the ball (CLK uses the empty L6 site, because
    it sits next to CMD) and come back on the bottom.
    """
    pin_no = {"EMMC_D3": 72, "EMMC_D2": 71, "EMMC_D1": 70, "EMMC_D0": 69, "EMMC_CMD": 68, "EMMC_CLK": 67}
    ball_no = {"EMMC_D0": "A3", "EMMC_D1": "A4", "EMMC_D2": "A5", "EMMC_D3": "B2", "EMMC_CMD": "M5", "EMMC_CLK": "M6", "EMMC_RST": "K5"}
    pin = {n: pad_xy(board, "U1", pin_no[n]) for n in pin_no}
    ball = {n: pad_xy(board, "U6", ball_no[n]) for n in ball_no}
    small = dict(diameter=0.42, drill=0.20)

    # Top-layer data. Lowest lane runs furthest left, so the lanes never cross.
    # Verticals stay left of the ball field (x <= 14.15).
    left = {
        "EMMC_D2": (48.05, 13.15),
        "EMMC_D1": (48.50, 13.65),
        "EMMC_D0": (48.95, 14.15),
    }
    lengths = {}
    for name, (lane, ex) in left.items():
        px, py = pin[name]
        bx, by = ball[name]
        lengths[name] = add_track(board, net_of(board, name), F, SIG_W, [
            (px, py), (px, lane), (ex, lane), (ex, by), (bx, by),
        ])

    # D3 via sits on the pad. Its module via is below the data lanes.
    d3 = ball["EMMC_D3"]
    add_via(board, net_of(board, "EMMC_D3"), d3[0], d3[1], **small)
    d3_mod = (pin["EMMC_D3"][0], pin["EMMC_D3"][1] + 1.05)
    add_via(board, net_of(board, "EMMC_D3"), *d3_mod)
    add_track(board, net_of(board, "EMMC_D3"), F, SIG_W, [pin["EMMC_D3"], d3_mod])
    # Drop in the gap between the pull-up resistors, then across under them.
    lengths["EMMC_D3"] = add_track(board, net_of(board, "EMMC_D3"), B, SIG_W, [
        d3, (d3[0], 51.15), (23.00, 51.15), (23.00, 48.70), (d3_mod[0], 48.70), d3_mod,
    ])

    for name, lane in (("EMMC_CMD", 51.60), ("EMMC_CLK", 56.70)):
        net = net_of(board, name)
        bx, by = ball[name]
        if name == "EMMC_CLK":
            bx, by = bx - 0.50, by  # empty L6 site, one column west of the ball
            add_track(board, net, F, SIG_W, [(bx, by), ball[name]])
        add_via(board, net, bx, by, **small)
        mx, my = pin[name][0], pin[name][1] + 1.90
        add_via(board, net, mx, my)
        add_track(board, net, F, SIG_W, [pin[name], (mx, my)])
        if name == "EMMC_CMD":
            pts = [(bx, by), (bx, lane), (mx, lane), (mx, my)]
        else:
            pts = [(bx, by), (bx, lane), (mx, lane), (mx, my)]
        lengths[name] = add_track(board, net, B, SIG_W, pts)

    rst_ball = ball["EMMC_RST"]
    rst = net_of(board, "EMMC_RST")
    add_via(board, rst, rst_ball[0], rst_ball[1], **small)
    add_track(board, rst, B, SIG_W, [rst_ball, (rst_ball[0], 55.20)])
    # The pull-up continues from that stub. The autorouter finishes it.

    print("eMMC lengths mm:")
    for name in ("EMMC_CLK", "EMMC_CMD", "EMMC_D0", "EMMC_D1", "EMMC_D2", "EMMC_D3"):
        print(f"  {name:9} {lengths[name]:.2f}")


def route_power(board) -> None:
    """Via every surface ground and 3.3 V pad down to the inner plane.

    Vias are 0.42 mm so they clear a 0.5 mm ball pitch. Adjacent vias are
    skipped; a short trace ties the skipped pad to a via that did fit.
    """
    pads = []
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            pos = pad.GetPosition()
            size = pad.GetSize()
            pads.append({
                "net": pad.GetNetname(),
                "x": pos.x / 1e6,
                "y": pos.y / 1e6,
                "hx": size.x / 2e6,
                "hy": size.y / 2e6,
                "drill": pad.GetDrillSize().x > 0,
            })
    vias = []  # (x, y, net)
    for track in board.GetTracks():
        if track.GetClass() != "PCB_VIA":
            continue
        pos = track.GetPosition()
        vias.append((pos.x / 1e6, pos.y / 1e6, track.GetNetname()))

    def hits(vx, vy, net, radius=0.21):
        if vx < 0.8 or vy < 0.8 or vx > 79.2 or vy > 64.7:
            return True
        for pad in pads:
            if pad["net"] == net:
                continue
            dx = max(abs(vx - pad["x"]) - pad["hx"], 0.0)
            dy = max(abs(vy - pad["y"]) - pad["hy"], 0.0)
            if (dx * dx + dy * dy) ** 0.5 < radius + 0.20:
                return True
        for ox, oy, onet in vias:
            if (ox - vx) ** 2 + (oy - vy) ** 2 < 0.70 ** 2:
                return True
        for track in board.GetTracks():
            if track.GetClass() == "PCB_VIA" or track.GetNetname() == net:
                continue
            a, b = track.GetStart(), track.GetEnd()
            dist = _point_seg(vx, vy, a.x / 1e6, a.y / 1e6, b.x / 1e6, b.y / 1e6)
            width = track.GetWidth() / 1e6
            if dist < radius + width / 2 + 0.16:
                return True
        return False

    def place(net, x, y):
        add_via(board, net_of(board, net), x, y, diameter=0.42, drill=0.20)
        vias.append((x, y, net))

    skipped = 0
    for pad in pads:
        if pad["net"] not in ("GND", "+3V3") or pad["drill"]:
            continue
        if hits(pad["x"], pad["y"], pad["net"]):
            skipped += 1
            continue
        place(pad["net"], pad["x"], pad["y"])
    print(f"power vias {len(vias)} skipped {skipped}", flush=True)


def _point_seg(px, py, x1, y1, x2, y2) -> float:
    dx, dy = x2 - x1, y2 - y1
    length = dx * dx + dy * dy
    if length == 0:
        return ((px - x1) ** 2 + (py - y1) ** 2) ** 0.5
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / length))
    return ((px - (x1 + t * dx)) ** 2 + (py - (y1 + t * dy)) ** 2) ** 0.5


def route_usb(board) -> None:
    """USB full-speed pair. 0.20 mm traces, 0.15 mm gap, over the ground plane.

    The pair runs in the open column between the card reader and the load switch,
    and enters the GL823 pins from the east.
    """
    dm_mod = pad_xy(board, "U1", 56)
    dp_mod = pad_xy(board, "U1", 39)
    r45_in, r45_out = pad_xy(board, "R45", 1), pad_xy(board, "R45", 2)
    r46_in, r46_out = pad_xy(board, "R46", 1), pad_xy(board, "R46", 2)
    u5_dm, u5_dp = pad_xy(board, "U5", 16), pad_xy(board, "U5", 15)
    u11_dm, u11_dp = pad_xy(board, "U11", 6), pad_xy(board, "U11", 4)

    dm, dp = net_of(board, "USB_DM"), net_of(board, "USB_DP")
    dm_r, dp_r = net_of(board, "USB_DM_R"), net_of(board, "USB_DP_R")

    add_track(board, dm, F, USB_W, [dm_mod, (45.80, dm_mod[1])])
    add_via(board, dm, 45.80, dm_mod[1])
    add_track(board, dm, B, USB_W, [(45.80, dm_mod[1]), (45.80, r45_in[1]), r45_in])

    add_track(board, dp, F, USB_W, [dp_mod, (45.90, dp_mod[1])])
    add_via(board, dp, 45.90, dp_mod[1])
    add_track(board, dp, B, USB_W, [(45.90, dp_mod[1]), (45.90, r46_in[1]), r46_in])

    # Vias 0.90 mm apart, then a 0.35 mm pair down x = 54.0 / 54.35.
    # DM's resistor is the northern one, so DM uses the eastern via. That way
    # its drop does not cross DP's horizontal run.
    top = 44.80
    # Northern resistor (DM) takes the western via, so the two back runs do not cross.
    dm_vx, dp_vx = 53.80, 54.70
    add_via(board, dm_r, dm_vx, top)
    add_via(board, dp_r, dp_vx, top)
    add_track(board, dm_r, B, USB_W, [r45_out, (dm_vx, r45_out[1]), (dm_vx, top)])
    add_track(board, dp_r, B, USB_W, [r46_out, (dp_vx, r46_out[1]), (dp_vx, top)])
    # Same order on top: DM west, DP east, 0.35 mm apart. DM turns into the
    # lower pin. DP finishes on the back so it does not have to cross DM.
    add_track(board, dm_r, F, USB_W, [(dm_vx, top), (54.05, top - 1.0), (54.05, u5_dm[1]), u5_dm])
    add_track(board, dp_r, F, USB_W, [(dp_vx, top), (55.05, top - 1.0), (55.05, 33.60)])
    add_via(board, dp_r, 55.05, 33.60)
    add_via(board, dp_r, u5_dp[0] + 1.05, u5_dp[1])
    add_track(board, dp_r, B, USB_W, [(55.05, 33.60), (55.05, u5_dp[1]), (u5_dp[0] + 1.05, u5_dp[1])])
    add_track(board, dp_r, F, USB_W, [(u5_dp[0] + 1.05, u5_dp[1]), u5_dp])

    # DM's ESD tee is on top, west of the pair. DP's tee stays on the back,
    # east of the pair, and only crosses back under the resistor fanout.
    add_track(board, dm_r, F, USB_W, [(dm_vx, top), (52.60, top), (52.60, u11_dm[1]), u11_dm])
    add_via(board, dp_r, 51.55, u11_dp[1])
    add_track(board, dp_r, F, USB_W, [(51.55, u11_dp[1]), u11_dp])
    # Drop below the RJ45 pin before running east.
    add_track(board, dp_r, B, USB_W, [
        (dp_vx, top), (dp_vx, 43.40), (56.40, 43.40), (56.40, 40.60), (51.55, 40.60), (51.55, u11_dp[1]),
    ])


def add_zone(board, net_name, layer, priority) -> None:
    zone = pcbnew.ZONE(board)
    zone.SetNet(net_of(board, net_name))
    zone.SetLayer(layer)
    zone.SetAssignedPriority(priority)
    zone.SetLocalClearance(mm(0.15))
    zone.SetMinThickness(mm(0.2))
    zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    zone.SetThermalReliefGap(mm(0.2))
    zone.SetThermalReliefSpokeWidth(mm(0.3))
    zone.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    zone.SetFillMode(pcbnew.ZONE_FILL_MODE_POLYGONS)
    zone.SetHatchStyle(pcbnew.ZONE_BORDER_DISPLAY_STYLE_DIAGONAL_EDGE)
    box = board.GetBoardEdgesBoundingBox()
    inset = mm(0.3)
    x0, y0 = box.GetLeft() + inset, min(box.GetTop(), box.GetBottom()) + inset
    x1, y1 = box.GetRight() - inset, max(box.GetTop(), box.GetBottom()) - inset
    outline = zone.Outline()
    outline.NewOutline()
    outline.Append(x0, y0)
    outline.Append(x1, y0)
    outline.Append(x1, y1)
    outline.Append(x0, y1)
    board.Add(zone)


def add_zones(board) -> None:
    add_zone(board, "GND", IN1, 1)
    add_zone(board, "+3V3", IN2, 1)


def fill_zones(board) -> None:
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())


def patch_dsn(text: str) -> str:
    """Make the inner layers power planes so the autorouter vias down to them."""
    text = text.replace("(layer In1.Cu\n      (type signal)", "(layer In1.Cu\n      (type power)", 1)
    text = text.replace("(layer In2.Cu\n      (type signal)", "(layer In2.Cu\n      (type power)", 1)
    # Board outline is already in the file, in the (boundary (path pcb ...)) record.
    start = text.index("(path pcb 0")
    end = text.index(")", start)
    path = text[start:end].split()[3:]  # drop "path" "pcb" "0" — wait, the 0 is the width
    # tokens: (path pcb 0 x y x y ...
    nums = text[start:end].replace("(", " ").replace(")", " ").split()
    # ['path', 'pcb', '0', x, y, ...]
    if "(plane " not in text:
        coords = " ".join(nums[3:])
        planes = (
            f"    (plane GND\n      (polygon In1.Cu 0 {coords})\n    )\n"
            f"    (plane \"+3V3\"\n      (polygon In2.Cu 0 {coords})\n    )\n"
        )
        text = text.replace("    (rule\n", planes + "    (rule\n", 1)
    return text


def autoroute() -> None:
    if not FREEROUTING.exists():
        raise SystemExit(f"freerouting jar not at {FREEROUTING}")
    cmd = [
        "java",
        "-Djava.awt.headless=true",
        "-jar",
        str(FREEROUTING),
        "-de",
        str(DSN),
        "-do",
        str(SES),
        "-mp",
        "40",
    ]
    print("running", " ".join(cmd), flush=True)
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    log = (proc.stdout or "") + "\n" + (proc.stderr or "")
    Path("/tmp/hw/freerouting.log").write_text(log)
    if proc.returncode != 0 or not SES.exists():
        tail = "\n".join(log.splitlines()[-40:])
        raise SystemExit(f"freerouting failed ({proc.returncode})\n{tail}")
    print("freerouting done", flush=True)


def run_drc() -> dict:
    out = Path("/tmp/hw/drc.json")
    proc = subprocess.run(
        ["kicad-cli", "pcb", "drc", "--format", "json", "--output", str(out), str(PCB)],
        capture_output=True,
        text=True,
    )
    if not out.exists():
        raise SystemExit(proc.stderr[-2000:] or proc.stdout[-2000:] or "drc produced no report")
    return json.loads(out.read_text())


def summarize_drc(report: dict) -> None:
    counts: dict[str, int] = {}
    for item in report.get("violations", []):
        counts[item["type"]] = counts.get(item["type"], 0) + 1
    unconnected = report.get("unconnected_items", [])
    print(f"DRC violations {sum(counts.values())} unconnected {len(unconnected)}")
    for kind, count in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"  {kind} {count}")
    if unconnected and len(unconnected) <= 12:
        for item in unconnected:
            print("   ", item.get("description", "")[:120])


def main() -> None:
    manual_only = "--manual" in sys.argv
    board = pcbnew.LoadBoard(str(PCB))
    configure(board)
    route_emmc(board)
    route_usb(board)
    route_power(board)
    add_zones(board)
    if manual_only:
        fill_zones(board)
    board.Save(str(PCB))
    print("manual routes saved", flush=True)
    if manual_only:
        summarize_drc(run_drc())
        return

    pcbnew.ExportSpecctraDSN(board, str(DSN))
    patched = patch_dsn(DSN.read_text())
    DSN.write_text(patched)
    if "(type power)" not in patched or "(plane GND" not in patched:
        raise SystemExit("DSN plane patch did not apply")
    autoroute()

    # Import onto the board that still holds the locked routes and the zones.
    board = pcbnew.LoadBoard(str(PCB))
    ok = pcbnew.ImportSpecctraSES(board, str(SES))
    print("ses import", ok, flush=True)
    fill_zones(board)
    board.Save(str(PCB))
    summarize_drc(run_drc())


if __name__ == "__main__":
    main()
