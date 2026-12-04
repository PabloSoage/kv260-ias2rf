#!/usr/bin/env python3
"""
Rev09, board side of J1503 -> Harwin Gecko G125-MS10605L3P (schematic: rev09_j1503_gecko.py, 4 Dec 2026).

The Gecko is 6.3 mm deep (y) against the Pico-Clasp's 3.3: its contact pads reach 3.1 mm each side of the centre.
To the north, J1502's escape vias sit at y = 109.4 to 109.5; to the south, ETH_RSTN runs on the top at y = 116.3.
The centre goes 0.15 mm south, to (194.75, 112.985): 0.16 mm from the vias' rings, 0.17 mm from ETH_RSTN. In x
the latch pads span 190.75 to 198.75, clear of LINK_RX_D1_N (x = 189.65) and H2's pad.

  1. The Pico-Clasp and the copper of CAN_L, CAN_H, GPS_PPS_IN and GPS_3V3 round it go; so do the old nails'
     ground via on the west (now under the latch pad) and J9_CAN_TX10's top run, which crossed contact 6.
     Those nets (and the west latch pad's ground) are routed again afterwards.
  2. TP15 (MDIO test pad) moves 0.42 mm south and 0.2 mm west (clear of the +3V3_D via at 197.87, 118.137), so
     its courtyard clears the Gecko's, with a short link from the
     MDIO track to the pad's new centre.
  3. The Gecko is placed with its contact-1 row to the south. The drawing shows no restricted area under the body.
     Contacts 2 and 5 (ground) are joined across the 1.2 mm gap between the rows; contact 2 has no other way out.
     The west latch pad gets a ground via just north of it. The routing that follows keeps vias off the contact
     and latch pads (no via in pad).

Usage:  python _work/rev09_pcb_j1503g.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
from rev09_pcb_vdd1p0 import seg, via                    # noqa: E402

LIB = "kv260-ias2rf:Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical"
X, Y = 194.75, 112.985
BOX = (189.95, 109.6, 199.6, 116.2)
NETS = {"/STATUS/CAN_L", "/STATUS/CAN_H", "/STATUS/GPS_PPS_IN", "/STATUS/GPS_3V3"}
TX = "/STATUS/J9_CAN_TX10"
TX_BOX = (195.35, 107.9, 199.65, 110.95)                # its run from J1502's pad to the bend at (199.6, 110.9)
GND_GONE = [((190.6, 112.075), (191.5, 112.075)), ((192.25, 114.6), (191.9, 115.8)), ((195.25, 114.6), (194.9, 115.8)),
            ((194.8, 114.2452), (194.8, 115.1452)), ((194.8, 115.1452), (194.85, 115.1952)),
            ((194.85, 115.1952), (194.85, 115.5952))]              # the bottom stub to the old via in pad 2
GND_VIAS = [(191.5, 112.075), (194.9, 115.8)]
TP15_OLD, TP15_NEW = (197.5, 117.0), (197.3, 117.42)
MDIO_END = (197.025, 117.15)
WEST_VIA = (191.6, 111.7)                                # ground for the west latch pad, north of it (it takes the
                                                         # old via's place for R1541 and D1530 on the bottom)


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "Harwin_Gecko" not in t, "already applied"
    comps, pins = P.netlist()
    for s, e, ref in reversed(P.footprints(t)):
        if ref == "J1503":
            t = t[:t.rfind("\n", 0, s)] + t[e:]
    near = lambda p, q: abs(p[0] - q[0]) < 0.003 and abs(p[1] - q[1]) < 0.003
    inb = lambda p, b: b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3]
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
        b = m.group(2)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|mid|end|at) ([-\d.]+) ([-\d.]+)\)', b)]
        drop = net in NETS and any(inb(p, BOX) for p in pts)
        if net == TX and '"F.Cu"' in b:
            drop = all(inb(p, TX_BOX) for p in pts)
        if net == "GND" and m.group(1) == "segment":
            drop = any((near(pts[0], a) and near(pts[1], c)) or (near(pts[0], c) and near(pts[1], a)) for a, c in GND_GONE)
        if net == "GND" and m.group(1) == "via":
            drop = any(near(pts[0], v) for v in GND_VIAS)
        if drop:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    t = "".join(out)
    # TP15 south
    for s, e, ref in P.footprints(t):
        if ref == "TP15":
            f = t[s:e].replace(f"\n\t\t(at {TP15_OLD[0]:g} {TP15_OLD[1]:g})", f"\n\t\t(at {TP15_NEW[0]:g} {TP15_NEW[1]:g})", 1)
            assert f != t[s:e]
            t = t[:s] + f + t[e:]
            break
    blk = P.place(P.lib_text(LIB), LIB, "J1503", comps["J1503"], pins["J1503"], X, Y, 0, False)
    sch = open(os.path.join(P.ROOT, "sheets", "STATUS.kicad_sch"), encoding="utf-8").read()
    desc = re.search(r'\(property "Description" "([^"]*)"', sch[sch.find('(property "Reference" "J1503"'):]).group(1)
    m = re.search(r'\n\t\t\(property "Value" [^\n]*', blk)          # the schematic's Description, for parity
    blk = (blk[:m.end()] + f'\n\t\t(property "Description" "{desc}" (at 0 0 0) (layer "F.Fab") (hide yes) '
           f'(uuid "{P.U()}") (effects (font (size 1.27 1.27) (thickness 0.15))))' + blk[m.end():])
    add = blk + seg(MDIO_END, TP15_NEW, 0.1, "F.Cu", "/CONTROL/ETH_MDIO")
    add += seg((X, Y - 0.6), (X, Y + 0.6), 0.25, "F.Cu", "GND")        # contacts 2 and 5, across the rows' gap
    add += via(WEST_VIA, "GND") + seg(WEST_VIA, (WEST_VIA[0], Y - 0.6), 0.25, "F.Cu", "GND")   # the west latch pad
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + add + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"J1503 -> Gecko at ({X}, {Y}); {n} old pieces out; TP15 to {TP15_NEW}; "
          f"route again: {' '.join(sorted(NETS | {TX}))} and the west latch pad's GND")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
