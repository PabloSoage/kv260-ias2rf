#!/usr/bin/env python3
"""
Rev09 G3, board step 2: J1004 (+12V_KV to the KV260) becomes the latched Molex Micro-Fit 3.0 43650-0200.

The JST VH sat with pin 1 at (103.9, 189) on the B.Cu +12V_KV pour and pin 2 on the ground pour, opening west.
The single-row Micro-Fit keeps pin 1 at (103.9, 189) and the same pin axis, turned 270 degrees: pin 2 (ground)
lands 3.0 mm south at (103.9, 192), inside the ground pour and below the +12V_KV one (which ends at y = 190.6),
and the plug enters from the east, where the top side is free. Both pours connect the through-hole pins.

Usage:  py _work/rev09_pcb_misc.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402

LIB = "Connector_Molex:Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal"


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "Micro-Fit_3.0_43650-0200" not in t, "already applied"
    comps, pins = P.netlist()
    for s, e, ref in reversed(P.footprints(t)):
        if ref == "J1004":
            t = t[:t.rfind("\n", 0, s)] + t[e:]
    blk = P.place(P.lib_text(LIB), LIB, "J1004", comps["J1004"], pins["J1004"], 103.9, 189.0, 270, False)
    # the Micro-Fit's peg (3 mm, at 108.22 / 190.5) clears D1004's courtyard with the TVS 1 mm north: its +12V_KV
    # pad stays on the +12V_KV pour and its ground pad on the ground pour
    for s, e, ref in P.footprints(t):
        if ref == "D1004":
            f = t[s:e].replace("\n\t\t(at 111 186.5 90)", "\n\t\t(at 111 185.5 90)", 1)
            assert f != t[s:e], "D1004 not where expected"
            t = t[:s] + f + t[e:]
            break
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + blk + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print("J1004 -> Micro-Fit 43650-0200 at (103.9, 189), 270 degrees")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
