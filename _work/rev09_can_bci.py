#!/usr/bin/env python3
"""
Rev09: vehicle CAN port against bulk current injection (100 mA, ISO 11452-4 level II) [E].

D1531 becomes PESD2CANFD36UT-Q (36 V stand-off, 3.9 pF, AEC-Q101; same SOT-23 pin order) and moves into the path
between J1503 and U1506. C1551 and C1552, 22 pF 1 % C0G 100 V 0603, go from each line to ground next to it. Not
fitted: R1558 and R1559, 2.2k 1206, from each line to CAN_SPLIT, and C1553, 4.7 nF from CAN_SPLIT to ground.

The two lines must be equal: a difference of 0.3 pF uses up the margin at 100 mA. Both run 0.15 mm wide on the
outer layers with one via each, and a jog in CAN_H makes up the shorter connector side. balance() prints the
capacitance of each line's copper (parallel plate to the next plane plus fringe, the same formula for both).

ETH_RSTN's via moves 2.75 mm along its own track to make room. The old CAN tracks and two GND vias go.
Schematic (STATUS): the new parts go right of D1531, joined by labels.

Idempotent: does nothing if C1551 is already there.
Usage: py _work/rev09_can_bci.py [board.kicad_pcb STATUS.kicad_sch]
"""
import os
import re
import sys
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = sys.argv[1] if len(sys.argv) > 2 else os.path.join(ROOT, "KV260-IAS2RF.kicad_pcb")
SCH = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "sheets", "STATUS.kicad_sch")
SHEET_PATH = "/56c49378-41a8-4cbc-b1f4-3d0ea65d2366/b9a2f118-1044-5470-8ad4-47f9640e7c61"
H, L, N, RST = "/STATUS/CAN_H", "/STATUS/CAN_L", "/STATUS/CAN_SPLIT", "/CONTROL/ETH_RSTN"
W = 0.15
JOG = 191.55                    # x of the jog in CAN_H that equalises the two lines
DVAL, DDESC = "PESD2CANFD36UT-Q", "ESD on CANH and CANL, 36 V stand-off, 3.9 pF, AEC-Q101"
CFP, RFP, NFP = "Capacitor_SMD:C_0603_1608Metric", "Resistor_SMD:R_1206_3216Metric", "Capacitor_SMD:C_0402_1005Metric"
# ref: (lib, value, footprint, description, template, x, y, angle, nets, not fitted)
PARTS = {
    "C1551": ("Device:C", "22p 1% 100V", CFP, "CANH to ground for BCI, 1 % C0G: the pair must match", "C1091",
              193.8, 118.732, 270, (H, "GND"), False),
    "C1552": ("Device:C", "22p 1% 100V", CFP, "CANL to ground for BCI, 1 % C0G: the pair must match", "C1091",
              188.8, 117.182, 90, (L, "GND"), False),
    "R1558": ("Device:R", "2.2k", RFP, "BCI option, not fitted: CANH to CAN_SPLIT, 1206 for 250 mW", "R1203",
              193.9, 121.7, 0, (H, N), True),
    "R1559": ("Device:R", "2.2k", RFP, "BCI option, not fitted: CANL to CAN_SPLIT, 1206 for 250 mW", "R1203",
              186.9, 116.6, 90, (L, N), True),
    "C1553": ("Device:C", "4.7n", NFP, "BCI option, not fitted: CAN_SPLIT to ground", "C1542",
              195.12, 119.5, 90, (N, "GND"), True),
}
VH, VL = (192.45, 115.85), (190.15, 115.9)
TRACKS = [                      # net, layer, width, points
    (L, "F.Cu", W, [(193.5, 112.2), (192.46, 113.24), (192.46, 113.985), (190.545, 115.9), VL]),
    (L, "B.Cu", W, [VL, (190.15, 117.0), (190.35, 117.2), (190.35, 117.9575), (188.8, 117.957), (186.9, 118.0625)]),
    (L, "B.Cu", W, [(190.35, 117.9575), (190.35, 118.6), (189.525, 119.4), (189.525, 119.8625)]),
    (H, "F.Cu", W, [(193.5, 115.7), (193.2, 115.7), VH]),
    (H, "B.Cu", W, [VH, (192.45, 117.0), (192.25, 117.2), (192.25, 117.9575), (193.8, 117.957)]),
    (H, "B.Cu", W, [(192.25, 117.9575), (192.25, 118.957), (190.45, 118.957), (190.175, 119.232), (190.175, 119.8625)]),
    (H, "B.Cu", W, [(192.25, 118.957), (192.25, 119.4), (JOG, 119.4), (JOG, 120.1), (192.4375, 120.1), (192.4375, 121.7)]),
    (N, "B.Cu", W, [(195.12, 119.98), (195.3625, 120.6), (195.3625, 121.7)]),
    (N, "B.Cu", W, [(195.12, 119.98), (194.86, 119.98), (194.53, 119.65), (194.53, 114.9), (187.1, 114.9), (186.9, 115.1375)]),
    ("GND", "B.Cu", 0.4, [(188.8, 116.407), (188.8, 115.35)]),
    ("GND", "B.Cu", 0.4, [(193.8, 119.507), (193.95, 120.825)]),
    (RST, "F.Cu", 0.1, [(197.75, 116.3), (192.9, 116.3)]),
    (RST, "In2.Cu", 0.1, [(192.9, 116.3), (190.15, 116.3)]),
]
VIAS = [(VL, L), (VH, H), ((188.8, 115.35), "GND"), ((191.3, 115.75), "GND"), ((192.9, 116.3), RST)]
DROP_VIAS = [((190.15, 116.3), RST), ((191.87, 115.78), "GND"), ((188.02, 116.08), "GND")]


def u():
    return str(uuid.uuid4())


def block(s, start):
    d = 0
    for j in range(start, len(s)):
        d += (s[j] == "(") - (s[j] == ")")
        if d == 0:
            return s[start:j + 1]
    raise ValueError("unbalanced")


def fmt(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- schematic
def font(extra=""):
    return f"(effects (font (size 1.27 1.27)){extra})"


def label(name, x, y):
    return (f'\t(label "{name}"\n\t\t(at {x:.2f} {y:.2f} 0)\n\t\t{font(" (justify left bottom)")}\n'
            f'\t\t(uuid "{u()}")\n\t)\n')


def prop(k, v, x, y, hide=False):
    return (f'\t\t(property "{k}" "{v}"\n\t\t\t(at {x:.2f} {y:.2f} 0)\n' + ("\t\t\t(hide yes)\n" if hide else "")
            + f'\t\t\t{font(" (justify left)")}\n\t\t)\n')


def symbol(lib, ref, val, fp, desc, x, y, pins, dnp=False, power=False):
    yn = "no" if power else "yes"
    return (f'\t(symbol\n\t\t(lib_id "{lib}")\n\t\t(at {x:.2f} {y:.2f} 0)\n\t\t(unit 1)\n\t\t(body_style 1)\n'
            f'\t\t(exclude_from_sim no)\n\t\t(in_bom {yn})\n\t\t(on_board {yn})\n\t\t(in_pos_files {yn})\n'
            f'\t\t(dnp {"yes" if dnp else "no"})\n\t\t(uuid "{u()}")\n'
            + prop("Reference", ref, x + 2.54, y - 1.27, power) + prop("Value", val, x + 2.54, y + 1.27)
            + prop("Footprint", fp, x, y, True) + prop("Datasheet", "", x, y, True)
            + prop("Description", desc, x, y, True)
            + "".join(f'\t\t(pin "{p}"\n\t\t\t(uuid "{u()}")\n\t\t)\n' for p in pins)
            + f'\t\t(instances\n\t\t\t(project "KV260-IAS2RF"\n\t\t\t\t(path "{SHEET_PATH}"\n'
              f'\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n')


def schematic():
    s = open(SCH, encoding="utf-8").read()
    if '"C1551"' in s:
        print("schematic: already there")
        return
    sheets = os.path.join(ROOT, "sheets")
    pwr = max(int(v) for f in os.listdir(sheets) if f.endswith(".kicad_sch")
              for v in re.findall(r'"#PWR(\d+)"', open(os.path.join(sheets, f), encoding="utf-8").read())) + 1
    i = s.index('(property "Reference" "D1531"')
    st = s.rindex("\n\t(symbol", 0, i) + 2
    d = block(s, st)
    d2 = d.replace('"PESD1CAN"', f'"{DVAL}"').replace('(property "Description" ""', f'(property "Description" "{DDESC}"')
    assert d2 != d
    s = s[:st] + d2 + s[st + len(d):]
    for a, b in ((" -> D1531 -> U1506 TCAN330.", " -> D1531, C1551/C1552 (22 pF 1 %, matched pair) -> U1506 TCAN3403."),):
        assert s.count(a) == 1
        s = s.replace(a, b)
    add = ""
    short = lambda n: n.split("/")[-1]
    for k, (ref, (lib, val, fp, desc, _, _, _, _, nets, dnp)) in enumerate(PARTS.items()):
        x, y = 264.16 + k * 22.86, 255.27
        add += symbol(lib, ref, val, fp, desc, x, y, ("1", "2"), dnp) + label(short(nets[0]), x, y - 3.81)
        if nets[1] == "GND":
            add += symbol("power:GND", f"#PWR{pwr}", "GND", "", "", x, y + 3.81, ("1",), power=True)
            pwr += 1
        else:
            add += label(short(nets[1]), x, y + 3.81)
    i = s.rindex(")")                                                   # the file's own closing bracket
    s = s[:i].rstrip("\n") + "\n" + add + s[i:]
    open(SCH, "w", encoding="utf-8", newline="").write(s)
    print("schematic: D1531 changed, five parts added")


# ---------------------------------------------------------------- board
def find_fp(s, ref):
    i = s.index(f'(property "Reference" "{ref}"')
    st = s.rindex("\n\t(footprint", 0, i) + 2
    return st, block(s, st)


def place(fp, ref, val, desc, x, y, ang, nets, sym_uuid, dnp):
    if '(layer "F.Cu")' in fp[:200]:                                   # these parts are symmetric about their long axis
        fp = re.sub(r'"F\.(Cu|SilkS|Fab|CrtYd|Paste|Mask)"', r'"B.\1"', fp)
        fp = re.sub(r'(\(property [^\n]*\n\s*\(at [\d.\-]+ )([\d.\-]+)', lambda m: m[1] + fmt(-float(m[2])), fp)
        fp = re.sub(r'(\(fp_text user [^\n]*\n\s*\(at [\d.\-]+ )([\d.\-]+)', lambda m: m[1] + fmt(-float(m[2])), fp)
        fp = re.sub(r'(\n(\s*)\(font\n.*?\n\2\))', lambda m: m[1] + "\n" + m[2] + "(justify mirror)", fp, flags=re.S)
    a = f" {fmt(ang)}" if ang else ""
    model = fp.index("\n\t\t(model") if "\n\t\t(model" in fp else len(fp)
    fp, tail = fp[:model], fp[model:]
    fp = re.sub(r"\(at ([\d.\-]+ [\d.\-]+)(?: [\d.\-]+)?\)", lambda m: f"(at {m[1]}{a})", fp)
    fp = re.sub(r"\(at [^)]*\)", f"(at {fmt(x)} {fmt(y)}{a})", fp, count=1)
    fp += tail
    for k, v in (("Reference", ref), ("Value", val)):
        fp = re.sub(rf'\(property "{k}" "[^"]*"', f'(property "{k}" "{v}"', fp, count=1)
    fp = re.sub(r'(\(property "Description" )"[^"]*"', lambda m: m[1] + f'"{desc}"', fp, count=1)
    fp = re.sub(r'\(path "[^"]*"\)', f'(path "/{SHEET_PATH.split("/")[-1]}/{sym_uuid}")', fp, count=1)
    fp = re.sub(r'\(sheetname "[^"]*"\)', '(sheetname "/STATUS/")', fp)
    fp = re.sub(r'\(sheetfile "[^"]*"\)', '(sheetfile "sheets/STATUS.kicad_sch")', fp)
    fp = re.sub(r"\(attr smd[^)]*\)", "(attr smd dnp)" if dnp else "(attr smd)", fp)
    for n, net in zip("12", nets):
        i = fp.index(f'(pad "{n}"')
        p = block(fp, i)
        fp = fp[:i] + re.sub(r'\(net "[^"]*"\)', f'(net "{net}")', p) + fp[i + len(p):]
    return re.sub(r'\(uuid "[0-9a-f\-]+"\)', lambda _: f'(uuid "{u()}")', fp)


def pcb():
    s = open(PCB, encoding="utf-8").read()
    if '(property "Reference" "C1551"' in s:
        print("board: already there")
        return
    sch = open(SCH, encoding="utf-8").read()

    def sym_uuid(ref):
        i = sch.index(f'(property "Reference" "{ref}"')
        return re.search(r'\(uuid "([^"]+)"\)', sch[sch.rindex("\n\t(symbol", 0, i):i])[1]
    fps = "".join("\t" + place(find_fp(s, tpl)[1], ref, val, desc, x, y, ang, nets, sym_uuid(ref), dnp) + "\n"
                  for ref, (_, val, _, desc, tpl, x, y, ang, nets, dnp) in PARTS.items())
    st, fp = find_fp(s, "D1531")
    fp2 = fp.replace("(at 188.02 117.02 90)", "(at 191.3 117.02 90)", 1).replace('"PESD1CAN"', f'"{DVAL}"', 1)
    d = find_fp(s, "C1091")[1]
    d = re.sub(r'(\(property "Description" )"[^"]*"', lambda m: m[1] + f'"{DDESC}"',
               block(d, d.index('(property "Description"')), count=1)
    assert '"Description"' not in fp2
    d = re.sub(r'\(uuid "[^"]+"\)', f'(uuid "{u()}")', re.sub(r"\(at [^)]*\)", "(at 0 0 90)", d, count=1))
    fp2 = fp2.replace("\n\t\t(path ", "\n\t\t" + d + "\n\t\t(path ", 1)
    assert fp2 != fp
    s = s[:st] + fp2 + s[st + len(fp):]
    drops = [0, 0]

    def keep(m):
        b = m[0]
        net = re.search(r'\(net "([^"]*)"\)', b)[1]
        pts = [tuple(map(float, q)) for q in re.findall(r"\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)", b)]
        if net in (H, L):
            drops[0] += 1
            return ""
        near = lambda p, q: abs(p[0] - q[0]) < 0.06 and abs(p[1] - q[1]) < 0.06
        if m[1] == "via" and any(net == n and near(pts[0], p) for p, n in DROP_VIAS):
            drops[1] += 1
            return ""
        if m[1] == "segment" and net == "GND" and all(near(p, (188.02, 116.08)) for p in pts):
            drops[1] += 1                                               # stub at D1531's old ground via
            return ""
        if m[1] == "segment" and net == RST and '"F.Cu"' in b and any(near(p, (190.15, 116.3)) for p in pts):
            drops[1] += 1
            return ""
        return b
    s = re.sub(r"\n\t\((segment|via|arc)\n.*?\n\t\)(?=\n)", keep, s, flags=re.S)
    assert drops[1] == 5, drops
    tr = ""
    for net, layer, w, pts in TRACKS:
        for a, b in zip(pts, pts[1:]):
            tr += (f'\t(segment\n\t\t(start {fmt(a[0])} {fmt(a[1])})\n\t\t(end {fmt(b[0])} {fmt(b[1])})\n'
                   f'\t\t(width {w})\n\t\t(layer "{layer}")\n\t\t(net "{net}")\n\t\t(uuid "{u()}")\n\t)\n')
    for p, net in VIAS:
        tr += (f'\t(via\n\t\t(at {fmt(p[0])} {fmt(p[1])})\n\t\t(size 0.45)\n\t\t(drill 0.2)\n'
               f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{u()}")\n\t)\n')
    st = find_fp(s, "D1531")[0] - 1
    s = s[:st] + fps + s[st:]
    k = s.index("\n\t(segment") + 1
    s = s[:k] + tr + s[k:]
    open(PCB, "w", encoding="utf-8", newline="").write(s)
    print(f"board: {drops[0]} old CAN items removed, five parts placed")


def balance():
    """Copper of each line on the outer layers, 0.1194 mm (er 4.29) from the next plane."""
    from shapely.geometry import LineString, Point, box
    from shapely.ops import unary_union
    pads = {H: [box(193.15, 113.585, 193.85, 116.085)], L: [box(193.15, 109.885, 193.85, 112.385)]}
    back = {H: [], L: []}
    b = lambda x, y, w, h: box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    back[H] += [b(192.25, 117.9575, .6, 1.475), b(190.175, 119.8625, .5, 1.325), b(193.8, 117.957, .95, .8),
                b(192.4375, 121.7, 1.125, 1.75)]
    back[L] += [b(190.35, 117.9575, .6, 1.475), b(189.525, 119.8625, .5, 1.325), b(188.8, 117.957, .95, .8),
                b(186.9, 118.0625, 1.75, 1.125)]
    res = {}
    for n in (H, L):
        c = length = 0
        for layer, base in (("F.Cu", pads), ("B.Cu", back)):
            tr = [LineString(p) for m, la, _, p in TRACKS if m == n and la == layer]
            length += sum(t.length for t in tr)
            g = unary_union(base[n] + [t.buffer(W / 2) for t in tr] + [Point(p).buffer(.225) for p, m in VIAS if m == n])
            c += 8.854e-3 * 4.29 * g.area / 0.1194 + 0.033 * g.length      # pF, fringe 0.033 pF/mm of edge
        res[n] = c
        print(f"{n}: {length:.2f} mm of track on centre lines, {c:.3f} pF of copper")
    print(f"difference CANH - CANL {res[H] - res[L]:+.3f} pF")


if __name__ == "__main__":
    schematic()
    pcb()
    try:
        balance()
    except ImportError:
        print("shapely is missing: balance not computed")
