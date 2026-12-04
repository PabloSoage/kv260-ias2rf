#!/usr/bin/env python3
"""
Rev09 G3, board step 7: the 12 V input J1001 becomes the Molex MX150 right-angle header 75900-0421 (schematic
rev09_j1001.py) where the barrel jack was, blades west towards the edge (the harness runs from the header to the
wall's sealed bulkhead). The blades end at the edge line; the housing's rear edge stays west of F1001.

Pin 1 (VIN_JACK) takes the south hole, the nearer to the input choke L1004 (bottom side), pin 2 (GND_IN) the
north one; both reach the choke on the bottom with 2.0 mm copper as the jack's tracks did (the GND_IN pour on
B.Cu under the choke takes pin 2's track).

Usage:  python _work/rev09_pcb_j1001.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
from rev09_pcb_vdd1p0 import seg, pads                   # noqa: E402

LIB = "kv260-ias2rf:Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal"
X, Y, A = 103.0, 153.5, 90


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "MX150_75900" not in t, "already applied"
    comps, pins = P.netlist()
    for s, e, ref in reversed(P.footprints(t)):
        if ref == "J1001":
            t = t[:t.rfind("\n", 0, s)] + t[e:]
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
        if '(net "/KVPWR/VIN_JACK")' in m[2]:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:]); t = "".join(out)
    blk = P.place(P.lib_text(LIB), LIB, "J1001", comps["J1001"], pins["J1001"], X, Y, A, False)
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + blk + ")\n"
    j, l4 = pads(t, "J1001"), pads(t, "L1004")
    vin = [j["1"], (j["1"][0], l4["3"][1] - 1.0), l4["3"]]
    gnd = [j["2"], (99.0, j["2"][1])]
    add = [seg(a, c, 2.0, "B.Cu", "/KVPWR/VIN_JACK") for a, c in zip(vin, vin[1:])]
    add += [seg(a, c, 2.0, "B.Cu", "/KVPWR/GND_IN") for a, c in zip(gnd, gnd[1:])]
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(add) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"J1001 -> MX150 at ({X}, {Y}, {A}); pads {j}; {n} jack tracks out")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
