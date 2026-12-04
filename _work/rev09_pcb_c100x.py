#!/usr/bin/env python3
"""
Rev09 G2: C1006 to C1009 (+5V0 output of U1001, 22u 10 V) become 1206 X7R (CL31B226KPHNNNE) (4 Dec 2026).

No X7R or X6S 22u 0805 at 10 V is made by the makers whose DC-bias curves we read; the 1206 X7R keeps 68.6 % at
5 V, so +5V0 has 81 uF effective (63 before, REV09 notes 5.1). U1001's hot loop (C1001/C1002, the switch node,
the inductor) is not touched. By hand:

  * North of L1001 the gap between J961's courtyard and L1001's was 4.50 mm, under a turned 1206's 4.56: L1001
    moves 0.1 mm south (its tracks still end inside its 2.95 x 3.5 mm pads; the switch node and the hot loop do
    not change). C1007 stands turned 90 degrees, long axis parallel to the west edge (flex cracking), its body
    1.2 mm from it, at (91.0, 131.75); its +5V0 pad on the 1 mm bus at y 134.2, extended west, its ground pad
    on the edge's stitching via at (89.8, 130.55); the ground via at (90.1, 133.57) under its +5V0 pad goes.
    C1008 lies across beside it at (94.5, 131.75), 3.3 mm from the edge, its +5V0 pad dropping onto the bus,
    its ground pad on a new via (the old one at 94.7, 131.05 would sit between its pads).
  * C1006 and C1009, south of L1001, stay lying across, moved down and apart: (93.6, 143.0) on the 1 mm +5V0
    trunk at x 93.0, and (98.25, 143.2) on its feed, 0.2 mm clear of the switch node's track. The existing
    ground tracks to U1001's ground still end inside their ground pads; each ground pad also takes a via.
  The old 0805 pads' stubs on +5V0 and ground that the new pads no longer cover go.

Usage:  python _work/rev09_pcb_c100x.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
from rev09_pcb_vdd1p0 import seg, via                    # noqa: E402

LIB = "Capacitor_SMD:C_1206_3216Metric"
PLACE = {"C1007": (91.0, 131.75, 90), "C1008": (94.5, 131.75, 0), "C1006": (93.6, 143.0, 0), "C1009": (98.25, 143.2, 0)}
DROP_SEG = {"+5V0": [((92.40, 134.20), (92.08, 133.88)), ((92.08, 133.88), (91.75, 133.55)), ((91.75, 133.55), (91.42, 133.22)),
                     ((91.42, 133.22), (91.10, 132.90)), ((91.10, 132.90), (91.10, 132.40)), ((91.10, 132.40), (90.40, 132.40)),
                     ((90.40, 132.40), (90.45, 132.45)), ((95.40, 133.40), (94.60, 132.60)), ((94.60, 132.60), (94.60, 132.20))],
            "GND": [((93.70, 131.10), (92.35, 132.45)), ((95.00, 131.10), (93.70, 131.10)), ((95.80, 131.90), (95.00, 131.10)),
                    ((96.40, 131.90), (95.80, 131.90)), ((96.40, 131.90), (96.40, 132.10)), ((96.40, 132.10), (96.50, 132.20)),
                    ((96.50, 131.50), (96.50, 131.80)), ((96.50, 131.80), (96.40, 131.90)),
                    # the thin link from C1006's ground to C1009's ran under C1009's new +5V0 pad: it goes, and a
                    # 0.5 mm one joins their ground vias below the pads
                    ((95.60, 143.90), (95.70, 143.90)), ((95.70, 143.90), (95.80, 144.00)), ((95.80, 144.00), (97.90, 144.00)),
                    ((97.90, 144.00), (98.00, 143.90)), ((98.00, 143.90), (98.10, 143.90)), ((98.10, 143.90), (99.00, 143.00)),
                    ((99.50, 143.00), (99.00, 143.00)), ((95.60, 143.90), (94.60, 142.90)), ((94.60, 142.90), (94.60, 142.80)),
                    ((94.60, 142.80), (94.80, 142.60)), ((94.80, 142.60), (94.85, 142.65)), ((94.70, 131.10), (94.70, 131.05))]}
DROP_VIA = {"GND": [(94.70, 131.05), (90.10, 133.5696)]}
ADD = [seg((92.40, 134.20), (91.00, 134.20), 1.0, "F.Cu", "+5V0"),          # the bus, west under C1007's pad
       seg((93.025, 131.75), (93.025, 134.2), 1.0, "F.Cu", "+5V0"),         # C1008 down to the bus
       seg((95.975, 131.75), (95.3, 130.0), 0.5, "F.Cu", "GND"), via((95.3, 130.0), "GND"),   # clear of R1362 (bottom)
       seg((91.0, 130.275), (89.8, 130.55), 0.5, "F.Cu", "GND"),            # C1007 to the edge's ground via
       seg((95.075, 144.55), (99.725, 144.75), 0.5, "F.Cu", "GND"),
       seg((95.075, 143.0), (95.075, 144.55), 0.5, "F.Cu", "GND"), via((95.075, 144.55), "GND"),
       seg((99.725, 143.2), (99.725, 144.75), 0.5, "F.Cu", "GND"), via((99.725, 144.75), "GND")]


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert '(at 91 131.75 90)' not in t, "already applied"
    comps, pins = P.netlist()
    for s, e, ref in reversed(P.footprints(t)):
        if ref == "L1001":                       # 0.1 mm south: the north gap becomes 4.60 mm, a turned 1206's 4.56
            f = t[s:e].replace("\n\t\t(at 95.5 137.5 180)", "\n\t\t(at 95.5 137.6 180)", 1)
            assert f != t[s:e]
            t = t[:s] + f + t[e:]
            continue
        if ref in PLACE:
            blk = P.place(P.lib_text(LIB), LIB, ref, comps[ref], pins[ref], *PLACE[ref], False)
            t = t[:t.rfind("\n", 0, s)] + "\n" + blk.rstrip("\n") + t[e:]
    near = lambda p, q: abs(p[0] - q[0]) < 0.006 and abs(p[1] - q[1]) < 0.006
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', t, re.S):
        b = m.group(2)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)', b)]
        drop = False
        if m.group(1) == "segment" and '"F.Cu"' in b:
            drop = any((near(pts[0], a) and near(pts[1], c)) or (near(pts[0], c) and near(pts[1], a)) for a, c in DROP_SEG.get(net, []))
        if m.group(1) == "via":
            drop = any(near(pts[0], v) for v in DROP_VIA.get(net, []))
        if drop:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    t = "".join(out)
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(ADD) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"C1006 to C1009 -> 1206; {n} pieces out")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
