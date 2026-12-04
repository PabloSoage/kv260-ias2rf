#!/usr/bin/env python3
"""
Rev09 G3, board step 4: J1503 (CAN board header) becomes the Molex Pico-Clasp 501331-0607 (6 ways, inner positive
lock; schematic rev09_latch.py). Its terminal pads (0.6 x 1.55 on 1.0 mm) take the row of the SH's pads (centre
y = 114.6), so the header's centre is x = 194.75: the nails' copper spans 190.35 to 199.15, 0.61 mm clear of
LINK_RX_D1_N's track on the top (x = 189.65) and 0.65 mm clear of H2's pad.

  1. The SH and the copper of CAN_L, CAN_H, GPS_PPS_IN and GPS_3V3 round it go; those four nets are routed again
     afterwards (mini_route.py) around the footprint's keep-out under the body.
  2. Pins 1 and 4 (ground) join the ground vias of the old escapes; the nails sit on the old nails' ground copper.
  3. J9_CAN_TX10's top track reached its via under the body: that via and its In5 diagonal go, and the net is
     routed again with the other four.
  4. F1501's +3V3_D via moves 0.06 mm north, off pin 5's pad.

Usage:  python _work/rev09_pcb_j1503.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
from rev09_pcb_vdd1p0 import seg, via, pads              # noqa: E402

LIB = "kv260-ias2rf:Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical"
X, Y = 194.75, 112.835
BOX = (189.95, 109.95, 199.6, 116.15)
NETS = {"/STATUS/CAN_L", "/STATUS/CAN_H", "/STATUS/GPS_PPS_IN", "/STATUS/GPS_3V3"}
GND_OLD = [((191.9, 114.6), (191.9, 115.8)), ((194.9, 114.6), (194.9, 115.8))]
TX = "/STATUS/J9_CAN_TX10"
TX_OLD = [((195.9, 110.3), (197.2, 111.6)), ((197.2, 111.6), (202.2, 116.6))]
V3_OLD = ((196.6, 114.338), (196.414, 113.457))


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "PicoClasp" not in t, "already applied"
    comps, pins = P.netlist()
    for s, e, ref in reversed(P.footprints(t)):
        if ref == "J1503":
            t = t[:t.rfind("\n", 0, s)] + t[e:]
    near = lambda p, q: abs(p[0] - q[0]) < 0.003 and abs(p[1] - q[1]) < 0.003
    inbox = lambda p: BOX[0] <= p[0] <= BOX[2] and BOX[1] <= p[1] <= BOX[3]
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', t, re.S):
        b = m.group(2)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)', b)]
        drop = net in NETS and any(inbox(p) for p in pts)
        if m.group(1) == "segment" and net == "+3V3_D":
            drop = (near(pts[0], V3_OLD[0]) and near(pts[1], V3_OLD[1])) or (near(pts[1], V3_OLD[0]) and near(pts[0], V3_OLD[1]))
        if m.group(1) == "via" and net == "+3V3_D" and near(pts[0], V3_OLD[1]):
            drop = True
        if m.group(1) == "segment" and net in ("GND", TX):
            drop = any((near(pts[0], a) and near(pts[1], c)) or (near(pts[0], c) and near(pts[1], a))
                       for a, c in (GND_OLD if net == "GND" else TX_OLD))
        if m.group(1) == "via" and net == TX and near(pts[0], (197.2, 111.6)):
            drop = True
        if drop:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    t = "".join(out)
    blk = P.place(P.lib_text(LIB), LIB, "J1503", comps["J1503"], pins["J1503"], X, Y, 0, False)
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + blk + ")\n"
    pd = pads(t, "J1503")
    add = [seg(pd["1"], (191.9, 115.8), 0.25, "F.Cu", "GND"), seg(pd["4"], (194.9, 115.8), 0.25, "F.Cu", "GND"),
           via((196.414, 113.4), "+3V3_D"), seg(V3_OLD[0], (196.414, 113.4), 0.3, "B.Cu", "+3V3_D")]
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(add) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"J1503 -> Pico-Clasp at ({X}, {Y}); {n} old pieces out; route again: {' '.join(sorted(NETS | {TX}))}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
