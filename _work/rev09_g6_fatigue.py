#!/usr/bin/env python3
"""
Rev09 G6 solder-joint fatigue fixes (LV 124 / ZVEI 15-year cold-start collective, SAC305).

Main board:
  F1001  PTC mSMD200-24V in 1812 (14.4 years at 1 % failure) -> Bel 0685T3000-01, 1206 time-lag fuse,
         3 A, 63 V. Same place and rotation; the two tracks at its pads are shortened to the new pads.
PSU board:
  R1     2 mOhm 2512 (12.0 years) -> RLPL12FEGMR002, 1225 wide terminal, 2 mOhm, 3 W. The SW1 zone is
         extended over the new pad 1 and the two SW1 sense tracks are taken to its inner edge; the LX sense
         via moves out of the new pad 2 to the gap between the pads, with a short tap to pad 2's inner edge.
  R2     3 mOhm 2512 (12.0 years) -> two Vishay WSLP12066L000FEA, 1206, 6 mOhm, 1 W, in parallel (R2 and the
         new R30) between L2 and C18 (C18 moves 0.6 mm right to make room); the B2 zone follows the new B2 pads and the B2 sense via
         moves to the point between the two B2 pads (equal distance to both).

Library footprints come from the KiCad installation (Fuse_1206_3216Metric, R_1225_3264Metric,
R_1206_3216Metric). Idempotent: each change is skipped if the footprint is already the new one.
Usage: py _work/rev09_g6_fatigue.py
"""
import os
import re
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN_PCB = os.path.join(ROOT, "KV260-IAS2RF.kicad_pcb")
MAIN_SCH = os.path.join(ROOT, "sheets", "POWER.kicad_sch")
PSU_PCB = os.path.join(ROOT, "psu", "psu.kicad_pcb")
PSU_SCH = os.path.join(ROOT, "psu", "psu.kicad_sch")
KILIB = os.environ.get("KICAD10_FOOTPRINT_DIR") or os.path.join(
    os.environ.get("LOCALAPPDATA", ""), "Programs", "KiCad", "10.0", "share", "kicad", "footprints")

F_VAL, F_FP = "3A T 63V", "Fuse:Fuse_1206_3216Metric"
R1_FP = "Resistor_SMD:R_1225_3264Metric"
R2_VAL, R2_FP = "6m", "Resistor_SMD:R_1206_3216Metric"
R2_NEW = "R30"
R2_POS = {"R2": (191.85, 110.0), R2_NEW: (194.15, 110.0)}


def u():
    return str(uuid.uuid4())


def block_at(s, start):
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


def fp_span(s, ref):
    i = s.index(f'(property "Reference" "{ref}"')
    a = s.rindex("\n\t(footprint", 0, i) + 1
    return a, a + len(block_at(s, a))


def lib_body(lib, name, ang):
    """Graphics, texts, pads and model of a library footprint, indented for the board, angles rotated."""
    t = open(os.path.join(KILIB, f"{lib}.pretty", f"{name}.kicad_mod"), encoding="utf-8").read()
    t = t.replace("\r\n", "\n")
    descr = re.search(r'\(descr "([^"]*)"\)', t).group(1)
    tags = re.search(r'\(tags "([^"]*)"\)', t).group(1)
    start = t.index("\n\t(fp_")
    end = t.rindex("\n)")
    body = t[start + 1:end]
    a = f" {fmt(ang)}" if ang else ""

    def pad_at(m):
        return f"{m.group(1)}(at {m.group(2)}{a})"
    body = re.sub(r'(\(pad "\w+" [^\n]*\n\t\t)\(at ([\d\.\-]+ [\d\.\-]+)\)', pad_at, body)
    body = re.sub(r'(\(fp_text [^\n]*\n\t\t)\(at ([\d\.\-]+ [\d\.\-]+)(?: [\d\.\-]+)?\)', pad_at, body)
    body = "\n".join("\t" + ln if ln else ln for ln in body.split("\n"))
    return descr, tags, body


def add_uuids_and_nets(body, nets):
    out, i = [], 0
    for m in re.finditer(r'\t\t\((fp_\w+|pad "(\w+)")', body):
        blk = block_at(body, m.start() + 2)
        out.append(body[i:m.start() + 2])
        inner = blk[:-1].rstrip()
        indent = "\n\t\t\t"
        if m.group(2):
            inner += f'{indent}(net "{nets[m.group(2)]}")'
        inner += f'{indent}(uuid "{u()}")\n\t\t)'
        out.append(inner)
        i = m.start() + 2 + len(blk)
    out.append(body[i:])
    return "".join(out)


def swap_fp(s, ref, lib, name, val=None, at=None, new_ref=None, path=None):
    """Replace ref's footprint with a library one, keeping its header (properties, path, attributes)."""
    a, b = fp_span(s, ref)
    old = s[a:b]
    ang = float((re.search(r"\n\t\t\(at [\d\.\-]+ [\d\.\-]+ ?([\d\.\-]*)\)", old).group(1)) or 0)
    nets = dict(re.findall(r'\(pad "(\w+)".*?\(net "([^"]*)"\)', old, re.S))
    descr, tags, body = lib_body(lib, name, ang)
    head = old[:old.index("\n\t\t(fp_")]
    head = re.sub(r'^\t\(footprint "[^"]*"', f'\t(footprint "{lib}:{name}"', head)
    head = re.sub(r'\(descr "[^"]*"\)', f'(descr "{descr}")', head, count=1)
    head = re.sub(r'\(tags "[^"]*"\)', f'(tags "{tags}")', head, count=1)
    if val:
        head = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{val}"', head, count=1)
    if at:
        head = re.sub(r"\n\t\t\(at [\d\.\-]+ [\d\.\-]+", f"\n\t\t(at {fmt(at[0])} {fmt(at[1])}", head, count=1)
    if new_ref:
        head = re.sub(r'\(property "Reference" "[^"]*"', f'(property "Reference" "{new_ref}"', head, count=1)
        head = re.sub(r'\(uuid "[0-9a-f\-]+"\)', lambda _: f'(uuid "{u()}")', head)
    if path:
        head = re.sub(r'\(path "[^"]*"\)', f'(path "{path}")', head, count=1)
    new = head + "\n" + add_uuids_and_nets(body, nets) + "\n\t)"
    return new, a, b


def seg(a, b, w, layer, net):
    return (f'\t(segment\n\t\t(start {fmt(a[0])} {fmt(a[1])})\n\t\t(end {fmt(b[0])} {fmt(b[1])})\n'
            f'\t\t(width {w})\n\t\t(layer "{layer}")\n\t\t(net "{net}")\n\t\t(uuid "{u()}")\n\t)\n')


def via(p, net, size=0.5, drill=0.25):
    return (f'\t(via\n\t\t(at {fmt(p[0])} {fmt(p[1])})\n\t\t(size {size})\n\t\t(drill {drill})\n'
            f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{u()}")\n\t)\n')


def item_re(kind, pts, net):
    """Regex for one board-level segment or via through the given points (segment: either direction)."""
    if kind == "via":
        p = pts[0]
        return re.compile(r'\t\(via\n\t\t\(at ' + re.escape(f"{fmt(p[0])} {fmt(p[1])}") + r'\)\n(?:\t\t[^\n]*\n)*?'
                          r'\t\t\(net "' + re.escape(net) + r'"\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n')
    a, b = pts

    def one(p, q):
        return (r'\t\(segment\n\t\t\(start ' + re.escape(f"{fmt(p[0])} {fmt(p[1])}") + r'\)\n\t\t\(end '
                + re.escape(f"{fmt(q[0])} {fmt(q[1])}") + r'\)\n\t\t\(width [\d\.]+\)\n\t\t\(layer "[^"]+"\)\n'
                r'\t\t\(net "' + re.escape(net) + r'"\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n')
    return re.compile(one(a, b) + "|" + one(b, a))


def drop(s, kind, pts, net):
    s, k = item_re(kind, pts, net).subn("", s)
    assert k == 1, (kind, pts, net, k)
    return s


def move_end(s, old, new, net):
    """Move every segment end of net at point old to point new."""
    pat = re.compile(r'(\t\(segment\n\t\t\((?:start|end) )' + re.escape(f"{fmt(old[0])} {fmt(old[1])}")
                     + r'(\)(?:\n\t\t[^\n]*){2,3}\n\t\t\(net "' + re.escape(net) + r'"\))')
    s2, k = pat.subn(lambda m: m.group(1) + f"{fmt(new[0])} {fmt(new[1])}" + m.group(2), s)
    if k == 0:   # point is the segment's end, not its start
        pat = re.compile(r'(\t\(segment\n\t\t\(start [^\)]+\)\n\t\t\(end )' + re.escape(f"{fmt(old[0])} {fmt(old[1])}")
                         + r'(\)\n\t\t\(width [\d\.]+\)\n\t\t\(layer "[^"]+"\)\n\t\t\(net "' + re.escape(net) + r'"\))')
        s2, k = pat.subn(lambda m: m.group(1) + f"{fmt(new[0])} {fmt(new[1])}" + m.group(2), s)
    assert k >= 1, (old, net)
    return s2


def zone_outline(s, net, layer, old_pts, new_pts):
    pat = re.compile(r'\t\(zone\n\t\t\(net "' + re.escape(net) + r'"\)\n\t\t\(layer "' + re.escape(layer)
                     + r'"\).*?\n\t\)\n', re.S)
    m = pat.search(s)
    assert m, (net, layer)
    z = m.group(0)
    head, _, fill = z.partition("(filled_polygon")
    for (ox, oy), (nx, ny) in zip(old_pts, new_pts):
        o = f"(xy {fmt(ox)} {fmt(oy)})"
        assert o in head, (net, o)
        head = head.replace(o, f"(xy {fmt(nx)} {fmt(ny)})", 1)
    z2 = head + ("(filled_polygon" + fill if fill else "")
    if fill:   # drop the stale fill; DRC and fab refill the zones
        z2 = re.sub(r"\t\t\(filled_polygon.*?\n\t\t\)\n", "", z2, flags=re.S)
    return s[:m.start()] + z2 + s[m.end():]


def set_sym(s, ref, **props):
    i = s.index(f'(property "Reference" "{ref}"')
    a = s.rindex("\n\t(symbol\n", 0, i) + 1
    blk = block_at(s, a)
    new = blk
    for k, v in props.items():
        new, n = re.subn(r'\(property "' + k + r'" "[^"]*"', f'(property "{k}" "{v}"', new, count=1)
        assert n == 1, (ref, k)
    return s[:a] + new + s[a + len(blk):]


# ---------------------------------------------------------------- main board
def main_board():
    s = open(MAIN_PCB, encoding="utf-8").read()
    a, b = fp_span(s, "F1001")
    if F_FP in s[a:b]:
        print("main: F1001 already 1206")
        return
    new, a, b = swap_fp(s, "F1001", "Fuse", "Fuse_1206_3216Metric", val=F_VAL)
    s = s[:a] + new + s[b:]
    # F1001 at (107.5, 149.5), 90 deg: 1812 pads at y 151.6375 / 147.3625, 1206 pads at y 150.9 / 148.1
    s = move_end(s, (107.5, 151.637), (107.5, 150.9), "/KVPWR/VIN_J")
    s = move_end(s, (107.5, 147.4), (107.5, 148.1), "/POWER/VIN_F")
    open(MAIN_PCB, "w", encoding="utf-8", newline="").write(s)
    sch = open(MAIN_SCH, encoding="utf-8").read()
    sch = set_sym(sch, "F1001", Value=F_VAL, Footprint=F_FP)
    open(MAIN_SCH, "w", encoding="utf-8", newline="").write(sch)
    print("main: F1001 -> 1206 time-lag fuse")


# ---------------------------------------------------------------- PSU board
def psu_board():
    s = open(PSU_PCB, encoding="utf-8").read()
    if f'"Reference" "{R2_NEW}"' in s:
        print("psu: already done")
        return
    sch = open(PSU_SCH, encoding="utf-8").read()

    # R1: 1225 wide terminal at (191.5, 151.5), 270 deg: pads at y 150.175 (SW1) and 152.825 (LX), 6.45 wide
    new, a, b = swap_fp(s, "R1", "Resistor_SMD", "R_1225_3264Metric")
    s = s[:a] + new + s[b:]
    s = zone_outline(s, "/SW1", "F.Cu", [(189.8, 140.2), (189.8, 149.6), (202.4, 149.6)],
                     [(188.1, 140.2), (188.1, 150.9), (202.4, 150.9)])
    s = zone_outline(s, "/LX", "F.Cu", [(193.6, 151.8), (193.6, 166.2)], [(194.9, 151.8), (194.9, 166.2)])
    # SW1 sense tracks: from their old pad-1 ends to pad 1's inner edge
    add = seg((190.3, 148.0), (190.3, 150.6), 0.3, "F.Cu", "/SW1") + seg((190.5, 148.2), (190.5, 150.6), 0.25,
                                                                            "F.Cu", "/SW1")
    # LX sense: the via leaves the new pad 2 for a spot just left of it (LO1 runs in the pad gap at y 151.3),
    # with a short tap to pad 2's inner corner
    s = drop(s, "seg", [(190.1, 153.3), (190.5, 153.7)], "/LX")
    s = drop(s, "seg", [(190.5, 153.7), (190.5, 154.1)], "/LX")
    s = drop(s, "via", [(190.1, 153.3)], "/LX")
    s = move_end(s, (190.1, 153.3), (187.6, 152.6), "/LX")
    add += via((187.6, 152.6), "/LX") + seg((187.6, 152.6), (188.5, 152.4), 0.25, "F.Cu", "/LX")

    # R2 -> R2 + R30, 1206 6 mOhm in parallel at x 191.85 and 194.15, 90 deg: B2 pads at y 111.4625, VIN at 108.5375
    # the pair sits between L2 pad 2 (B2, to x 190.6) and C18, whose courtyard starts at x 194.75: C18 moves 0.6 mm right
    a, b = fp_span(s, "C18")
    c18 = s[a:b].replace("\n\t\t(at 201.5 109)", "\n\t\t(at 202.1 109)", 1)
    assert c18 != s[a:b]
    s = s[:a] + c18 + s[b:]
    sym_uuid = u()
    new2, a, b = swap_fp(s, "R2", "Resistor_SMD", "R_1206_3216Metric", val=R2_VAL, at=R2_POS["R2"])
    s = s[:a] + new2 + s[b:]
    new3, _, _ = swap_fp(s, "R2", "Resistor_SMD", "R_1206_3216Metric", val=R2_VAL, at=R2_POS[R2_NEW],
                         new_ref=R2_NEW, path=f"/{sym_uuid}")
    a, b = fp_span(s, "R2")
    s = s[:b] + "\n" + new3 + s[b:]
    s = zone_outline(s, "/B2", "F.Cu", [(190.9, 111.2), (194.4, 111.2), (194.4, 115.3)],
                     [(190.9, 110.6), (195.1, 110.6), (195.1, 115.3)])
    # B2 sense: via between the two B2 pads, just past their outer edge, so both see the same path
    s = drop(s, "via", [(187.9, 114.8)], "/B2")
    add += seg((187.9, 114.8), (193.0, 112.7), 0.2, "B.Cu", "/B2") + via((193.0, 112.7), "/B2")
    i = s.rindex("\n\t(zone\n") if "\n\t(zone\n" in s else s.rindex("\n)")
    s = s[:i + 1] + add + s[i + 1:]
    open(PSU_PCB, "w", encoding="utf-8", newline="").write(s)

    # schematic: R1 footprint, R2 value/footprint, R30 next to R2 with its own B2 / VIN labels
    sch = set_sym(sch, "R1", Footprint=R1_FP)
    sch = set_sym(sch, "R2", Value=R2_VAL, Footprint=R2_FP)
    i = sch.index('(property "Reference" "R2"')
    a = sch.rindex("\n\t(symbol\n", 0, i) + 1
    r2 = block_at(sch, a)
    dx = 7.62
    r30 = re.sub(r'\(uuid "[0-9a-f\-]+"\)', lambda _: f'(uuid "{u()}")', r2)
    r30 = re.sub(r'\n\t\t\(uuid "[^"]+"\)', f'\n\t\t(uuid "{sym_uuid}")', r30, count=1)
    r30 = re.sub(r"\(at ([\d\.\-]+) ([\d\.\-]+)", lambda m: f"(at {float(m.group(1)) + dx:.2f} {m.group(2)}", r30)
    r30 = r30.replace('"Reference" "R2"', f'"Reference" "{R2_NEW}"').replace('(reference "R2")',
                                                                            f'(reference "{R2_NEW}")')
    x0, y0 = 450.85 + dx, 114.3
    wires = ""
    for (ya, yb, name) in ((110.49, 107.95, "B2"), (118.11, 120.65, "VIN")):
        wires += (f'\t(wire\n\t\t(pts\n\t\t\t(xy {x0:.2f} {ya:.2f}) (xy {x0:.2f} {yb:.2f})\n\t\t)\n'
                  f'\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{u()}")\n\t)\n'
                  f'\t(wire\n\t\t(pts\n\t\t\t(xy {x0:.2f} {yb:.2f}) (xy {x0 + 2.54:.2f} {yb:.2f})\n\t\t)\n'
                  f'\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{u()}")\n\t)\n'
                  f'\t(label "{name}"\n\t\t(at {x0 + 2.54:.2f} {yb:.2f} 0)\n\t\t(effects\n\t\t\t(font\n'
                  f'\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "{u()}")\n\t)\n')
    end = a + len(r2)
    sch = sch[:end] + "\n" + r30 + "\n" + wires.rstrip("\n") + sch[end:]
    open(PSU_SCH, "w", encoding="utf-8", newline="").write(sch)
    print("psu: R1 -> 1225, R2 -> 2 x 1206 (R2, R30)")


if __name__ == "__main__":
    main_board()
    psu_board()
