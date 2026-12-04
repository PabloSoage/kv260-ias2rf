#!/usr/bin/env python3
"""
Rev09 G3, board step 1 finish: what the routers left in the Ethernet block, by hand (text edit).

  1. The temporary via keep-out round the PHY (TMP_PHY_NOVIA, rev09_pcb_eth.py) goes.
  2. Tracks the router ended on a pad's rounded corner reach the pad centre (the crystal's pads 1 and 3).
  3. The PHY's ground pins 28 to 31 (unused RGMII inputs) are joined on L1 (pins 29 to 31 already reach ground).
  4. The H-MTD jack's four shield legs are joined on L8 (0.5 mm), as one shield for R1218 / C1223.
  5. "clean", run last: ground track pieces of the old layout that touch no pad and no via, and supply vias that
     reach only the plane, both in the Ethernet region.

Usage:  py _work/rev09_pcb_fin.py <in.kicad_pcb> <out.kicad_pcb>
        py _work/rev09_pcb_fin.py clean <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys, uuid
U = lambda: str(uuid.uuid4())
REGION = (185.0, 110.0, 232.0, 140.0)
STUBS = [(207.2, 119.75), (197.22, 131.25), (206.6, 132.72), (203.75, 125.86)]
SEG_RE = re.compile(r'\n\t\((segment|via)\n(.*?)\n\t\)', re.S)
PT_RE = re.compile(r'\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)')


def seg(a, b, w, layer, net):
    return (f'\t(segment\n\t\t(start {a[0]:g} {a[1]:g})\n\t\t(end {b[0]:g} {b[1]:g})\n\t\t(width {w:g})\n'
            f'\t\t(layer "{layer}")\n\t\t(net "{net}")\n\t\t(uuid "{U()}")\n\t)\n')


ADD = [
    seg((198.74, 131.525), (199.4, 132.1), 0.1, "F.Cu", "/CONTROL/ETH_XI"),
    seg((202.275, 130.975), (201.6, 130.4), 0.1, "F.Cu", "/CONTROL/ETH_XO"),
    seg((196.06, 123.5), (196.06, 125.0), 0.2, "F.Cu", "GND"),
    seg((219.7, 122.75), (219.7, 129.75), 0.5, "B.Cu", "/CONTROL/ETH_SHIELD"),
    seg((219.7, 129.75), (227.2, 129.75), 0.5, "B.Cu", "/CONTROL/ETH_SHIELD"),
    seg((227.2, 129.75), (227.2, 122.75), 0.5, "B.Cu", "/CONTROL/ETH_SHIELD"),
]


def clean(t):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import rev08_pcb as P
    boxes = {"F.Cu": [], "B.Cu": []}
    for s0, e0, ref in P.footprints(t):
        fb = P.fp_boxes(t[s0:e0])
        boxes["F.Cu"] += fb["F"]
        boxes["B.Cu"] += fb["B"]

    def inr(x, y):
        return REGION[0] <= x <= REGION[2] and REGION[1] <= y <= REGION[3]

    def near(p, q):
        return abs(p[0] - q[0]) < 0.02 and abs(p[1] - q[1]) < 0.02

    def on_pad(p, lay):
        return any(b[0] + 0.1 <= p[0] <= b[2] - 0.1 and b[1] + 0.1 <= p[1] <= b[3] - 0.1 for b in boxes.get(lay, []))

    items = []
    for m in SEG_RE.finditer(t):
        b = m.group(2)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        if net not in ("GND", "+3V3_D"):
            continue
        pts = [tuple(map(float, q)) for q in PT_RE.findall(b)]
        lay = re.search(r'\(layers? "([^"]+)"', b).group(1)
        items.append((m.start(), m.end(), m.group(1), net, pts, lay))
    vias = [(it[4][0], it[3]) for it in items if it[2] == "via"]
    segs = [it for it in items if it[2] == "segment" and it[3] == "GND" and all(inr(*p) for p in it[4])]
    groups, seen = [], set()
    for k in range(len(segs)):
        if k in seen:
            continue
        stack, g = [k], []
        while stack:
            a = stack.pop()
            if a in seen:
                continue
            seen.add(a)
            g.append(a)
            for b2, jt in enumerate(segs):
                if b2 not in seen and jt[5] == segs[a][5] and any(near(p, q) for p in segs[a][4] for q in jt[4]):
                    stack.append(b2)
        groups.append(g)
    drop = []
    for g in groups:
        lay = segs[g[0]][5]
        pts = [p for a in g for p in segs[a][4]]
        if not any(on_pad(p, lay) or any(near(p, v) and n == "GND" for v, n in vias) for p in pts):
            drop += [segs[a] for a in g]
    # the four ground stubs KiCad's DRC flags as dangling here (checked one by one: each ended on a pad of the old
    # PHY block); the segment whose free end is exactly that point goes
    for x, y in STUBS:
        for s in segs:
            if any(abs(p[0] - x) < 0.03 and abs(p[1] - y) < 0.03 for p in s[4]) and s not in drop:
                drop.append(s)
                break
    for it in items:
        if it[2] != "via" or it[3] != "+3V3_D" or not inr(*it[4][0]):
            continue
        p = it[4][0]
        touched = any(jt[2] == "segment" and jt[3] == "+3V3_D" and any(near(p, q) for q in jt[4]) for jt in items)
        if not touched and not on_pad(p, "F.Cu") and not on_pad(p, "B.Cu"):
            drop.append(it)
    for s0, e0, *_ in sorted(drop, key=lambda d: -d[0]):
        t = t[:s0] + t[e0:]
    print(f"clean: {sum(1 for d in drop if d[2] == 'segment')} ground fragments, "
          f"{sum(1 for d in drop if d[2] == 'via')} supply vias removed")
    return t


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    m = re.search(r'\n\t\(zone\n(?:(?!\n\t\)).)*?\(name "TMP_PHY_NOVIA"\).*?\n\t\)', t, re.S)
    if m:
        t = t[:m.start()] + t[m.end():]
        print("temporary keep-out removed")
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(ADD) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"{len(ADD)} segments added -> {dst}")


if __name__ == "__main__":
    if sys.argv[1] == "clean":
        out = clean(open(sys.argv[2], encoding="utf-8").read())
        open(sys.argv[3], "w", encoding="utf-8", newline="\n").write(out)
    else:
        main(sys.argv[1], sys.argv[2])
