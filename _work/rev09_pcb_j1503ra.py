#!/usr/bin/env python3
"""
Rev09 G3, board step 10: J1503's restricted area. Molex drawing 5013310000-SD sheet 3 marks the part outline (less
the nail-pad boxes) as a layout restricted area: no pattern under the body. The footprint now carries it as an F.Cu
rule area (rev09_footprints.py); the board copy takes it, and every track or via in it goes:
  - J9_CAN_TX10, which crossed the body, is routed again round it;
  - the GPS_PPS_IN and GPS_3V3 escapes of pads 4 / 5 go out to vias clear of the body;
  - the nails and pins 1 / 4 reach ground outward, and the vias under the body (ground, +3V3_D) move out.

Usage:  python _work/rev09_pcb_j1503ra.py <in.kicad_pcb> <out.kicad_pcb>            (the rule area)
        python _work/rev09_pcb_j1503ra.py prune <in.kicad_pcb> <drc.json> <out.kicad_pcb>
                                          (drops the tracks and vias DRC reports in it; their nets are routed again)
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402

LIB = "kv260-ias2rf:Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical"
ITEM = r'\n\t\((segment|via|arc)\n(.*?)\n\t\)'


def area(src, dst):
    t = open(src, encoding="utf-8").read()
    z = re.search(r'\t\(zone .*?\)\)\)\)', P.lib_text(LIB)).group(0).strip()
    for s, e, ref in P.footprints(t):
        if ref != "J1503":
            continue
        f = t[s:e]
        m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+) ?([-\d.]*)\)', f)
        x, y, a = float(m[1]), float(m[2]), float(m[3] or 0)
        new = P.zone_to_board(z, x, y, a)
        assert f.count("(zone") == 1, "J1503 should carry one zone"
        f2 = P.map_blocks(f, r'\(zone\b', lambda _: new)
        t = t[:s] + f2 + t[e:]
        break
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print("J1503 rule area placed")


def prune(src, rep, dst):
    t = open(src, encoding="utf-8").read()
    d = json.load(open(rep, encoding="utf-8"))
    gone = {i["uuid"] for v in d["violations"] if v["type"] == "items_not_allowed" for i in v["items"]}
    out, pos, nets = [], 0, set()
    for m in re.finditer(ITEM, t, re.S):
        if re.search(r'\(uuid "([^"]+)"', m[2])[1] in gone:
            nets.add(re.search(r'\(net "([^"]*)"\)', m[2])[1])
            out.append(t[pos:m.start()]); pos = m.end()
    out.append(t[pos:])
    open(dst, "w", encoding="utf-8", newline="\n").write("".join(out))
    print(" ".join(sorted(nets)))


if __name__ == "__main__":
    if sys.argv[1] == "prune":
        prune(*sys.argv[2:5])
    else:
        area(sys.argv[1], sys.argv[2])
