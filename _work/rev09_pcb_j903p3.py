#!/usr/bin/env python3
"""
Rev09 G3, board: R925 (49.9 ohm, schematic rev09_j903p3.py) terminates J903's spare port 3. The quad's signal pins
are through-hole and its solder areas are all on the top, so the resistor sits on the bottom next to pin 3, with a
1 mm stub to its pad 1 and a ground via in front of pad 2.

Usage:  python _work/rev09_pcb_j903p3.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
from rev09_pcb_vdd1p0 import seg, via, pads              # noqa: E402

LIB = "Resistor_SMD:R_0402_1005Metric"
RX, RY = 191.2, 209.24


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert '"R925"' not in t, "already applied"
    comps, pins = P.netlist()
    net3 = pins["J903"]["3"]
    # J903 pad 3 takes its net
    for s, e, ref in P.footprints(t):
        if ref == "J903":
            f = t[s:e]
            m = re.search(r'\(pad "3" thru_hole.*?\n\t\t\)', f, re.S)
            b = m.group(0)
            b = re.sub(r'\(net "[^"]*"\)', f'(net "{net3}")', b) if "(net " in b else \
                b.replace("\n\t\t\t(uuid", f'\n\t\t\t(net "{net3}")\n\t\t\t(uuid', 1)
            t = t[:s] + f[:m.start()] + b + f[m.end():] + t[e:]
            break
    angle = 0
    blk = P.place(P.lib_text(LIB), LIB, "R925", comps["R925"], pins["R925"], RX, RY, angle, True)
    k = t.rstrip().rfind(")")
    t2 = t[:k].rstrip("\n") + "\n" + blk + ")\n"
    pr = pads(t2, "R925")
    if pr["1"][0] > pr["2"][0]:              # pad 1 must face the pin (west)
        angle = 180
        blk = P.place(P.lib_text(LIB), LIB, "R925", comps["R925"], pins["R925"], RX, RY, angle, True)
        t2 = t[:k].rstrip("\n") + "\n" + blk + ")\n"
        pr = pads(t2, "R925")
    p3 = pads(t2, "J903")["3"]
    g = (round(pr["2"][0] + 0.75, 3), RY)
    add = [seg(p3, pr["1"], 0.25, "B.Cu", net3), seg(pr["2"], g, 0.3, "B.Cu", "GND"), via(g, "GND")]
    k = t2.rstrip().rfind(")")
    t2 = t2[:k].rstrip("\n") + "\n" + "".join(add) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t2)
    print(f"R925 on the bottom at ({RX}, {RY}, {angle}); net {net3}; pads {pr}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
