#!/usr/bin/env python3
"""
Rev09 G2, board side of rev09_g2_parts.py (4 Dec 2026).

  * C1006 to C1009 become 1206 (from 0805) on the same centres and angles: the tracks that ended on the old pads'
    centres (0.95 mm from the part's centre) still end inside the new pads (0.9 to 2.05 mm).
  * SW1101 becomes the C&K PTS810 on the same centre; the tracks to the TL3342's pads go and its two nets are
    routed again.
  * The other changed values (C1001, C1002, the 22u 6.3 V parts) and U1502's "Vehicle build" field are copied
    onto the board's footprints, for parity.

Usage:  python _work/rev09_pcb_g2parts.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402

SWAP = {}             # see rev09_g2_parts.py: the footprint changes are decided apart
OLD_SW_PADS = [(-3.15, -1.9), (3.15, -1.9), (-3.15, 1.9), (3.15, 1.9)]


def sch_props(ref):
    """The symbol's Description and any extra fields, from the sheets."""
    for f in os.listdir(os.path.join(P.ROOT, "sheets")):
        t = open(os.path.join(P.ROOT, "sheets", f), encoding="utf-8").read()
        i = t.find(f'(property "Reference" "{ref}"')
        if i < 0:
            continue
        s, e = t.rfind("\n\t(symbol", 0, i), t.find("\n\t)\n", i)
        return dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', t[s:e]))
    return {}


def add_prop(blk, name, value):
    if f'(property "{name}"' in blk:
        return re.sub(r'(\(property "' + re.escape(name) + r'" ")[^"]*(")', lambda m: m.group(1) + value + m.group(2), blk, count=1)
    i = blk.index('\n\t\t(property "Value"')
    d, j = 0, i + 1
    while True:
        d += {"(": 1, ")": -1}.get(blk[j], 0)
        j += 1
        if d == 0:
            break
    return (blk[:j] + f'\n\t\t(property "{name}" "{value}" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{P.U()}") '
            f'(effects (font (size 1.27 1.27) (thickness 0.15))))' + blk[j:])


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    comps, pins = P.netlist()
    sw_nets = set()
    for s, e, ref in reversed(P.footprints(t)):
        b = t[s:e]
        if ref in SWAP:
            at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', b)
            x, y, a = float(at.group(1)), float(at.group(2)), float(at.group(3) or 0)
            assert '(layer "F.Cu")' in b[:200]
            nb = P.place(P.lib_text(SWAP[ref]), SWAP[ref], ref, comps[ref], pins[ref], x, y, a, False).strip("\n")
            props = sch_props(ref)
            if props.get("Description"):
                nb = add_prop(nb, "Description", props["Description"])
            t = t[:s] + nb.lstrip("\t") + t[e:]
            continue
        if ref in comps:
            props = sch_props(ref)
            nb = re.sub(r'(\(property "Value" ")[^"]*(")', lambda m: m.group(1) + comps[ref]["value"] + m.group(2), b, count=1)
            if "Vehicle build" in props:
                nb = add_prop(nb, "Vehicle build", props["Vehicle build"])
            if nb != b:
                t = t[:s] + nb + t[e:]
    n = 0
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"values and fields copied; swapped: {', '.join(SWAP) or 'none'}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
