#!/usr/bin/env python3
"""
Rev09 G3, board step 9: the keep-outs inside the quad HFM footprints (J901 to J903), the Pico-Clasp J1503 and the
U.FL J401 / J402 went onto the board in footprint coordinates (rev08_pcb.place did not move a footprint's zones),
so they sat round the board origin, off the board, and KiCad reported the footprints as different from the
library. The outlines move to board coordinates; place() now does the same for any new footprint.

Usage:  python _work/rev09_pcb_fpzones.py <in.kicad_pcb> <out.kicad_pcb> [REF ...]
        (default J401 J402 J901 J902 J903 J1503; with --list, prints every footprint whose zones look unplaced)
"""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402

REFS = {"J401", "J402", "J901", "J902", "J903", "J1503"}


def unplaced(f):
    """True when the footprint has zones and all their points lie within its own size of the board origin."""
    pts = [(float(a), float(b)) for z in re.findall(r'\(zone\b.*?\(polygon(.*?)\)\s*\)', f, re.S)
           for a, b in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', z)]
    return bool(pts) and all(math.hypot(*p) < 30 for p in pts)


def main(src, dst, refs, list_only=False):
    t = open(src, encoding="utf-8").read()
    n = 0
    for s, e, ref in reversed(P.footprints(t)):
        f = t[s:e]
        if not unplaced(f):
            continue
        if list_only:
            print("unplaced zones:", ref)
            continue
        if ref not in refs:
            continue
        m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+) ?([-\d.]*)\)', f)
        x, y, a = float(m[1]), float(m[2]), float(m[3] or 0)
        f = P.map_blocks(f, r'\(zone\b', lambda z: P.zone_to_board(z, x, y, a))
        t = t[:s] + f + t[e:]
        n += 1
    if not list_only:
        open(dst, "w", encoding="utf-8", newline="\n").write(t)
        print(f"zones placed in {n} footprints")


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--list"]
    main(args[0], args[1] if len(args) > 1 else None, set(args[2:]) or REFS, "--list" in sys.argv)
