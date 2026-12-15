#!/usr/bin/env python3
"""
Rev09 G6-01: ESD clamp and series resistor on the 14 J1103 lines that leave the G4 housing.

Lines: J1103 pins 1, 5, 9, 13, 17, 21, 25, 29 (ADAR1_CS to ADAR8_CS), 33 (ADAR_SCLK), 35 (ADAR_SDIO),
37 (ADAR_SDO), 2 (ADAR1_TX_LOAD), 3 (ADAR1_RX_LOAD), 4 (ADAR1_TR). The other 21 signal pins stay
inside the housing (ENCLOSURE_G4 section 3).

Order on each line: J1103 pin, PESD3V3L1UL to ground (SOD-882, B.Cu, a ground via next to its pad 2),
33 ohm 0402 (B.Cu), then the original route to U1101. The connector side becomes net <name>_J.

Board: the first track at each J1103 pad is removed; the resistor's far pad reconnects to the original
route with the tracks and vias listed in PLAN (planned off line with a clearance-aware grid search;
the plan, _work/rev09_g6_j1103_plan.json, is fixed so the edit is reproducible). Where the new route
joins an original track part way along, the unused piece of the line is removed and that track trimmed.
A clamp's ground pad goes to an existing GND via where one is within 1 mm, else to a new one.
Schematic (CONTROL): the J1103 labels become <name>_J; each line gets a D_TVS (pin 1 <name>_J, pin 2
GND) and an R (pin 1 <name>_J, pin 2 <name>) in the free area right of J1103.

Idempotent: does nothing if the first diode is already there.
Usage: py _work/rev09_g6_j1103_esd.py
"""
import os
import re
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCH = os.path.join(ROOT, "sheets", "CONTROL.kicad_sch")
SCH_LIB_SRC = os.path.join(ROOT, "sheets", "STATUS.kicad_sch")
PCB = os.path.join(ROOT, "KV260-IAS2RF.kicad_pcb")
SHEET_PATH = "/56c49378-41a8-4cbc-b1f4-3d0ea65d2366/bc106418-3615-506a-a32b-ff6e1a94f8d2"
DVAL, RVAL = "PESD3V3L1UL", "33"
DDESC = "ESD clamp at J1103, AEC-Q101, 3.3 V stand-off (G6-01)"
RDESC = "Series resistor after the J1103 ESD clamp (G6-01)"
# pin: (net, diode ref, resistor ref)
LINES = {
    1: ("ADAR1_CS", "D1111", "R1141"), 5: ("ADAR2_CS", "D1112", "R1142"), 9: ("ADAR3_CS", "D1113", "R1143"),
    13: ("ADAR4_CS", "D1114", "R1144"), 17: ("ADAR5_CS", "D1115", "R1145"), 21: ("ADAR6_CS", "D1116", "R1146"),
    25: ("ADAR7_CS", "D1117", "R1147"), 29: ("ADAR8_CS", "D1118", "R1148"), 33: ("ADAR_SCLK", "D1119", "R1149"),
    35: ("ADAR_SDIO", "D1120", "R1150"), 37: ("ADAR_SDO", "D1121", "R1151"), 2: ("ADAR1_TX_LOAD", "D1122", "R1152"),
    3: ("ADAR1_RX_LOAD", "D1123", "R1153"), 4: ("ADAR1_TR", "D1124", "R1154"),
}
SX0, SY0 = 734.06, 60.96         # schematic block origin, right of J1103

PLAN = None                     # read from rev09_g6_j1103_plan.json


def u():
    return str(uuid.uuid4())


def block(s, start):
    d = 0
    for j in range(start, len(s)):
        if s[j] == "(":
            d += 1
        elif s[j] == ")":
            d -= 1
            if d == 0:
                return s[start:j + 1]
    raise ValueError("unbalanced")


def fmt(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- schematic
def font(extra=""):
    return f"(effects (font (size 1.27 1.27)){extra})"


def label(name, x, y, ang=0):
    return (f'\t(label "{name}"\n\t\t(at {x:.2f} {y:.2f} {ang})\n\t\t{font(" (justify left bottom)")}\n'
            f'\t\t(uuid "{u()}")\n\t)\n')


def inst(ref):
    return (f'\t\t(instances\n\t\t\t(project "KV260-IAS2RF"\n\t\t\t\t(path "{SHEET_PATH}"\n'
            f'\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n')


def prop(k, v, x, y, hide=False, ang=0):
    return (f'\t\t(property "{k}" "{v}"\n\t\t\t(at {x:.2f} {y:.2f} {ang})\n'
            + ("\t\t\t(hide yes)\n" if hide else "")
            + f'\t\t\t{font(" (justify left)")}\n\t\t)\n')


def symbol(lib, ref, val, fp, desc, x, y, ang, pins, bom=True):
    return (f'\t(symbol\n\t\t(lib_id "{lib}")\n\t\t(at {x:.2f} {y:.2f} {ang})\n\t\t(unit 1)\n'
            f'\t\t(body_style 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom {"yes" if bom else "no"})\n'
            f'\t\t(on_board {"yes" if bom else "no"})\n\t\t(in_pos_files {"yes" if bom else "no"})\n'
            f'\t\t(dnp no)\n\t\t(uuid "{u()}")\n'
            + prop("Reference", ref, x + 2.54, y - 1.27, not bom)
            + prop("Value", val, x + 2.54, y + 1.27)
            + prop("Footprint", fp, x, y, True)
            + prop("Datasheet", "", x, y, True)
            + prop("Description", desc, x, y, True)
            + "".join(f'\t\t(pin "{p}"\n\t\t\t(uuid "{u()}")\n\t\t)\n' for p in pins)
            + inst(ref) + "\t)\n")


def schematic():
    s = open(SCH, encoding="utf-8").read()
    first = LINES[1][1]
    if f'"{first}"' in s:
        print("schematic: already there")
        return
    if '(symbol "Device:D_TVS"' not in s:
        src = open(SCH_LIB_SRC, encoding="utf-8").read()
        lib = block(src, src.index('(symbol "Device:D_TVS"'))
        i = s.index("(lib_symbols") + len("(lib_symbols")
        s = s[:i] + "\n\t\t" + lib + s[i:]
    # J1103 pin labels: odd pins at x 695.96, even at 718.82
    for pin, (n, _, _) in LINES.items():
        pat = re.compile(r'\(label "' + n + r'"(\s*\(at (695\.96|718\.82) [\d\.]+ \d+\))')
        s, k = pat.subn(lambda m: f'(label "{n}_J"' + m.group(1), s)
        assert k == 1, (n, k)
    pwr = max(int(v) for v in re.findall(r'"#PWR(\d+)"', "".join(
        open(os.path.join(ROOT, "sheets", f), encoding="utf-8").read()
        for f in os.listdir(os.path.join(ROOT, "sheets")) if f.endswith(".kicad_sch")))) + 1
    add = ""
    for k, (pin, (n, dref, rref)) in enumerate(LINES.items()):
        bx, by = SX0 + (k % 2) * 50.8, SY0 + (k // 2) * 25.4
        # D_TVS at 270: pin 1 at (x, y - 3.81), pin 2 at (x, y + 3.81); R at 0: pin 1 top, pin 2 bottom
        add += symbol("Device:D_TVS", dref, DVAL, "Diode_SMD:D_SOD-882", DDESC, bx, by + 3.81, 270, ("1", "2"))
        add += symbol("Device:R", rref, RVAL, "Resistor_SMD:R_0402_1005Metric", RDESC, bx + 15.24, by + 3.81, 0, ("1", "2"))
        gy = by + 7.62
        add += symbol("power:GND", f"#PWR{pwr}", "GND", "", "", bx, gy, 0, ("1",), bom=False)
        pwr += 1
        add += label(f"{n}_J", bx, by) + label(f"{n}_J", bx + 15.24, by) + label(n, bx + 15.24, by + 7.62)
    i = s.rindex("\n\t(sheet_instances") if "\n\t(sheet_instances" in s else s.rindex("\n)")
    s = s[:i + 1] + add + s[i + 1:]
    open(SCH, "w", encoding="utf-8", newline="").write(s)
    print(f"schematic: {len(LINES)} diodes, {len(LINES)} resistors, J1103 labels renamed")


# ---------------------------------------------------------------- board
def template(s, ref):
    i = s.index(f'(property "Reference" "{ref}"')
    fs = s.rindex("\n\t(footprint", 0, i) + 2
    return block(s, fs)


def place(fp, ref, val, desc, x, y, ang, nets, sym_uuid):
    """Re-place a B.Cu template footprint: new origin and rotation, nets per pad number."""
    a = f" {fmt(ang)}" if ang else ""
    head, rest = fp.split("\n", 1)
    rest = re.sub(r"\(at [\d\.\-]+ [\d\.\-]+(?: [\d\.\-]+)?\)", f"(at {fmt(x)} {fmt(y)}{a})", rest, count=1)
    # every other (at ...) inside properties, texts and pads carries the footprint angle in KiCad's format

    def fix_at(m):
        xy = m.group(1)
        return f"(at {xy}{a})"
    body_start = rest.index("(descr")
    body = rest[body_start:]
    body = re.sub(r"\(at ([\d\.\-]+ [\d\.\-]+)(?: [\d\.\-]+)?\)", fix_at, body)
    rest = rest[:body_start] + body
    fp = head + "\n" + rest
    fp = re.sub(r'\(property "Reference" "[^"]*"', f'(property "Reference" "{ref}"', fp, count=1)
    fp = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{val}"', fp, count=1)
    fp = re.sub(r'(\(property "Description" )"[^"]*"', lambda m: m.group(1) + f'"{desc}"', fp, count=1)
    fp = re.sub(r'\(path "[^"]*"\)', f'(path "/{SHEET_PATH.split("/")[-1]}/{sym_uuid}")', fp, count=1)
    fp = fp.replace('(sheetname "/STATUS/")', '(sheetname "/CONTROL/")').replace(
        '(sheetfile "sheets/STATUS.kicad_sch")', '(sheetfile "sheets/CONTROL.kicad_sch")')

    def renet(m):
        pb = m.group(0)
        num = re.match(r'\(pad "(\d+)"', pb).group(1)
        return re.sub(r'\(net "[^"]*"\)', f'(net "{nets[num]}")', pb)
    fp = re.sub(r'\(pad "\d+" smd roundrect.*?\n\t\t\)', renet, fp, flags=re.S)
    fp = re.sub(r'\(uuid "[0-9a-f\-]+"\)', lambda _: f'(uuid "{u()}")', fp)
    return fp


def seg(a, b, w, layer, net):
    return (f'\t(segment\n\t\t(start {fmt(a[0])} {fmt(a[1])})\n\t\t(end {fmt(b[0])} {fmt(b[1])})\n'
            f'\t\t(width {w})\n\t\t(layer "{layer}")\n\t\t(net "{net}")\n\t\t(uuid "{u()}")\n\t)\n')


def via(p, net):
    return (f'\t(via\n\t\t(at {fmt(p[0])} {fmt(p[1])})\n\t\t(size 0.45)\n\t\t(drill 0.2)\n'
            f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{u()}")\n\t)\n')


def seg_re(a, b, layer, net):
    """Regex for one existing segment, either direction."""
    def one(p, q):
        return (r'\t\(segment\s*\(start ' + re.escape(fmt(p[0])) + " " + re.escape(fmt(p[1])) + r'\)\s*\(end '
                + re.escape(fmt(q[0])) + " " + re.escape(fmt(q[1])) + r'\)\s*\(width ([\d\.]+)\)\s*\(layer "'
                + re.escape(layer) + r'"\)\s*\(net "' + re.escape(net) + r'"\)\s*\(uuid "[^"]+"\)\s*\)\n')
    return re.compile(one(a, b) + "|" + one(b, a))


def pcb():
    s = open(PCB, encoding="utf-8").read()
    if f'(property "Reference" "{LINES[1][1]}"' in s:
        print("board: already there")
        return
    sch = open(SCH, encoding="utf-8").read()

    def sym_uuid(ref):
        i = sch.index(f'(property "Reference" "{ref}"')
        st = sch.rindex("\n\t(symbol", 0, i)
        return re.search(r'\(uuid "([^"]+)"\)', sch[st:i]).group(1)
    dtpl, rtpl = template(s, "D1530"), template(s, "R1540")
    fps, tracks = "", ""
    for pin, (n, dref, rref) in LINES.items():
        p = PLAN[str(pin)]
        net, jnet = f"/CONTROL/{n}", f"/CONTROL/{n}_J"
        # J1103 pad net
        j = s.index('(property "Reference" "J1103"')
        js = s.rindex("\n\t(footprint", 0, j) + 2
        jfp = block(s, js)
        jfp2, k = re.subn(r'(\(pad "' + str(pin) + r'" thru_hole .*?\(net )"' + re.escape(net) + r'"',
                          lambda m: m.group(1) + f'"{jnet}"', jfp, count=1, flags=re.S)
        assert k == 1, pin
        s = s[:js] + jfp2 + s[js + len(jfp):]
        # remove the first track(s) at the pad, trim the joined track
        for a, b, layer in p["remove"]:
            s, k = seg_re(a, b, layer, net).subn("", s, count=1)
            assert k == 1, (pin, a, b)
        for a, b, layer, na, nb in p["trim"]:
            r = seg_re(a, b, layer, net)
            m = r.search(s)
            assert m, (pin, a, b)
            w = float(m.group(1) or m.group(2))
            s = s[:m.start()] + seg(na, nb, w, layer, net) + s[m.end():]
        d = p["d"]
        fps += "\t" + place(dtpl, dref, DVAL, DDESC, d["at"][0], d["at"][1], d["ang"],
                            {"1": jnet, "2": "GND"}, sym_uuid(dref)) + "\n"
        fps += "\t" + place(rtpl, rref, RVAL, RDESC, p["r_at"][0], p["r_at"][1], p["r_ang"],
                            {"1": jnet, "2": net}, sym_uuid(rref)) + "\n"
        tracks += seg(p["pin"], d["p1"], 0.15, "B.Cu", jnet)
        tracks += seg(d["p1"], p["r1"], 0.1, "B.Cu", jnet)
        tracks += seg(d["p2"], d["via"], 0.2, "B.Cu", "GND")
        if d["new_via"]:
            tracks += via(d["via"], "GND")
        for layer, a, b in p["tracks"]:
            tracks += seg(a, b, 0.1, layer, net)
        for v in p["vias"]:
            tracks += via(v, net)
    i = s.index('(property "Reference" "D1530"')
    fs = s.rindex("\n\t(footprint", 0, i) + 1
    s = s[:fs] + fps + s[fs:]
    k = s.index("\n\t(segment") + 1
    s = s[:k] + tracks + s[k:]
    open(PCB, "w", encoding="utf-8", newline="").write(s)
    print(f"board: {len(LINES)} diodes and resistors placed, J1103 lines rerouted")


if __name__ == "__main__":
    import json
    PLAN = json.loads(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rev09_g6_j1103_plan.json")).read())
    schematic()
    pcb()
