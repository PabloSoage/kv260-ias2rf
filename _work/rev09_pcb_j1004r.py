#!/usr/bin/env python3
"""
Rev09 G4, board side: J1004 turns to mate off the west edge; J1002 and its capacitors move to J1004's old place
(schematic: rev09_j1004_pins.py, 4 Dec 2026).

The enclosure check found J1004's mated receptacle (Molex 43645-0200: 8.28 wide, 17.56 from the header's rear,
436450000-SD) running east over J1103's shroud. Turned to 90 degrees it mates west, as the VH did, and the
receptacle and the lead to the KV260's J12 sit in the enclosure's rear harness space. SD-43650-001 note 6:
the peg no more than 10.16 mm from the board edge, or the receptacle meets the board. So the header moves:

  * pins at x 102.8: the peg at (98.48, 192.1), 9.48 mm from the edge (x 89.0);
  * pin 1 at y 193.6, pin 2 at y 190.6: the housing's courtyard (y 186.77 to 197.43) clears C1072's (1206).
  Pin 2 (+12V_KV, after the schematic swap) is on the B.Cu +12V_KV pour's lobe, pin 1 (GND) on the ground
  pour and the inner ground planes. The pours do not change.

The receptacle overhangs x 86.4 to 94.1 at y 188.0 to 196.2, so nothing tall may stand there:
  * J1002 (fan, JST PH vertical) goes east of J1004, turned 90 degrees, pin 1 at (106.6, 191.2): clear of J1103
    (x 115.8 on), its pins 4.6 mm from IF_TX_A's diagonal (the DAC output), its ground board GND (pin 2 through
    the inner planes). C1097 and C1096 stand in a column below it at x 105.0, their FAN_5V pads on the side
    away from the diagonal and their ground on vias to the inner planes: FAN_5V copper (the fan's commutation noise) keeps at least 1.5 mm from IF_TX_A, and
    FAN_5V is routed with a temporary keep-out band 1.6 mm each side of that diagonal (keepband.py).
  * C1092 (fan bulk) out of the housing's courtyard, turned, at (91.5, 198.2).
  * FID5 (bottom fiducial) away from the peg hole, to (101.0, 197.5).
  * -3V3's track at x 98.4 ran through the peg hole: it goes, and is routed again; so is FAN_5V, all of it.

Usage:  python _work/rev09_pcb_j1004r.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
from rev09_pcb_vdd1p0 import seg, via                    # noqa: E402

LIB = "Connector_Molex:Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal"
J1004 = (102.8, 193.6, 90)
MOVE = {"J1002": ((92.5, 192.5, None), (106.6, 191.2, 90)),
        "C1096": ((92.6, 189.6, None), (105.0, 196.5, 270)),
        "C1097": ((94.6, 189.6, None), (105.0, 194.6, 90)),
        "C1092": ((93.3, 197.0, None), (91.5, 198.2, 90)),
        "FID5": ((100.0, 190.0, None), (101.0, 197.5, None))}
GND_GONE = [((92.85, 189.89), (92.85, 190.04)), ((94.85, 189.34), (94.85, 189.29)), ((93.80, 196.32), (93.80, 196.28))]
GND_VIAS_GONE = [(92.85, 190.04), (94.85, 189.29), (93.80, 196.28)]
M3V3_BOX = (98.2, 185.3, 98.5, 200.7)                     # the x 98.4 / 98.3 run of -3V3
GND_NEW = [((105.0, 194.12), (104.2, 194.12)), ((105.0, 196.98), (105.0, 197.75)), ((91.5, 197.25), (91.5, 196.35))]


def at(x, y, a):
    return f"(at {x:g} {y:g})" if a is None else f"(at {x:g} {y:g} {a:g})"


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert f"(at {J1004[0]:g} {J1004[1]:g} 90)" not in t, "already applied"
    comps, pins = P.netlist()
    for s, e, ref in reversed(P.footprints(t)):
        if ref == "J1004":
            t = t[:t.rfind("\n", 0, s)] + t[e:]
    # moves: the footprint's own (at) line; pads keep their footprint-relative places and turn with it
    for ref, (old, new) in MOVE.items():
        for s, e, r in P.footprints(t):
            if r == ref:
                f = t[s:e]
                g = f.replace(f"\n\t\t{at(*old)}", f"\n\t\t{at(*new)}", 1)
                assert g != f, ref
                if new[2] is not None:            # pads and texts carry the footprint angle in their (at)
                    g = re.sub(r'(\n\t\t\t\(at [-\d.]+ [-\d.]+)( [-\d.]+)?\)', lambda m: f"{m.group(1)} {new[2]:g})", g)
                t = t[:s] + g + t[e:]
                break
        else:
            raise SystemExit(f"{ref} not found")
    near = lambda p, q: abs(p[0] - q[0]) < 0.006 and abs(p[1] - q[1]) < 0.006
    inb = lambda p, b: b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3]
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
        b = m.group(2)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|mid|end|at) ([-\d.]+) ([-\d.]+)\)', b)]
        drop = net == "/POWER/FAN_5V"
        if net == "-3V3" and m.group(1) == "segment":
            drop = all(inb(p, M3V3_BOX) for p in pts)
        if net == "GND" and m.group(1) == "segment":
            drop = any((near(pts[0], a) and near(pts[1], c)) or (near(pts[0], c) and near(pts[1], a)) for a, c in GND_GONE)
        if net == "GND" and m.group(1) == "via":
            drop = any(near(pts[0], v) for v in GND_VIAS_GONE)
        if drop:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    t = "".join(out)
    blk = P.place(P.lib_text(LIB), LIB, "J1004", comps["J1004"], pins["J1004"], *J1004, False)
    sch = open(os.path.join(P.ROOT, "sheets", "KVPWR.kicad_sch"), encoding="utf-8").read()
    desc = re.search(r'\(property "Description" "([^"]*)"', sch[sch.find('(property "Reference" "J1004"'):]).group(1)
    i = blk.index('\n\t\t(property "Value"')                    # the schematic's Description, for parity
    d, j = 0, i + 1
    while True:                                                 # the end of the (multi-line) Value property
        d += {"(": 1, ")": -1}.get(blk[j], 0)
        j += 1
        if d == 0:
            break
    blk = (blk[:j] + f'\n\t\t(property "Description" "{desc}" (at 0 0 0) (layer "F.Fab") (hide yes) '
           f'(uuid "{P.U()}") (effects (font (size 1.27 1.27) (thickness 0.15))))' + blk[j:])
    add = blk
    for a, b in GND_NEW:
        add += seg(a, b, 0.3, "F.Cu", "GND") + via(b, "GND")
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + add + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"J1004 at {J1004}; {', '.join(MOVE)} moved; {n} pieces out; route again: /POWER/FAN_5V -3V3")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
