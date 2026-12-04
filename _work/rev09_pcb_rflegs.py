#!/usr/bin/env python3
"""
Rev09 G3, board step 5b: the twelve RF legs to the HFM quads laid by hand (replacing the router's), after
rev09_pcb_rf.py and its routing pass.

Each leg is one width, 0.183 mm (the board's 50 ohm microstrip on L1 over the L2 ground, LAYOUT.md RF50), in
straight runs and 45 degree bends, on L1 only, from the blocking capacitor / ESD diode node to the quad's pin:

  - rear-row pins (y = 205.24) are reached sideways along y = 205.24, through the 0.85 mm corridor between the
    rear shield hole and the solder area's side bar, or from the north between the shield hole and the centre bar;
  - front-row pins (y = 209.24) along y = 210.27, through the corridor between the side bar's end and the front
    shield hole, then a 45 degree step into the pocket;
  - a leg leaves its capacitor sideways where the switch output arrives from the north (no crossing).

Port assignment is unchanged: each output already goes to the nearest pin of its side, and swapping the two west
legs of J901 would cross U903's RFOUT2. C927 (the IF_VU option on SW2's second throw) keeps its place; D964 rises
between it and J903's solder bar.

Ground vias (0.45 / 0.2 mm) are dropped along both sides of every leg, 0.6 mm from its centre line every 1.0 mm;
the ones that collide with anything are removed afterwards from the DRC report (prune mode).

Usage:  python _work/rev09_pcb_rflegs.py <in.kicad_pcb> <out.kicad_pcb>
        python _work/rev09_pcb_rflegs.py prune <in.kicad_pcb> <drc.json> <out.kicad_pcb>
        python _work/rev09_pcb_rflegs.py returns <in.kicad_pcb> <out.kicad_pcb> NET [NET ...]
                (ground vias 0.75 mm round every via of the listed RF nets, before a prune pass)
"""
import json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rev09_pcb_vdd1p0 import seg, via                    # noqa: E402

W = 0.183
YR, YF = 205.24, 210.27          # rear-row line, front corridor line
LEGS = {
    # J901 (x 114.4): block A west output to the front-west pin, east output to the rear-west pin;
    # block B west output to the rear-east pin, east output to the front-east pin
    "Net-(D965-A1)": [(98.0, 208.9), (98.0, 209.64), (98.63, YF), (111.12, YF), (112.15, 209.24)],
    "Net-(D966-A1)": [(106.5, 207.48), (107.31, 207.48), (107.31, 205.86), (107.93, YR), (112.15, YR)],
    "Net-(D967-A1)": [(122.9, 207.48), (122.09, 207.48), (122.09, 205.86), (121.47, YR), (116.65, YR)],
    "Net-(D968-A1)": [(131.4, 208.9), (131.4, 209.64), (130.77, YF), (117.68, YF), (116.65, 209.24)],
    # J902 (x 143.8): D970 from the west to the front-west pin, D969 from the north to the rear-west pin,
    # block C west output to the rear-east pin, east output to the front-east pin
    "Net-(D970-A1)": [(135.0, 208.9), (135.0, 209.64), (135.63, YF), (140.52, YF), (141.55, 209.24)],
    "Net-(D969-A1)": [(138.95, 199.4), (138.95, 200.4), (141.55, 203.0), (141.55, YR)],
    "Net-(D961-A1)": [(152.5, 207.48), (152.0, 207.48), (149.76, YR), (146.05, YR)],
    "Net-(D962-A1)": [(161.0, 208.9), (161.0, 209.64), (160.37, YF), (147.08, YF), (146.05, 209.24)],
    # J903 (x 187.4): block D west output to the front-west pin, east output to the rear-west pin
    "Net-(D963-A1)": [(169.0, 208.9), (169.0, 209.64), (169.63, YF), (184.12, YF), (185.15, 209.24)],
    "Net-(D964-A1)": [(177.5, 207.48), (180.3, 207.48), (180.3, 205.86), (180.92, YR), (185.15, YR)],
}
# the capacitor-to-diode link of each node (same column)
LINKS = {n: ((p[0][0], 207.48), (p[0][0], 208.9)) for n, p in LEGS.items() if n != "Net-(D969-A1)"}
LINKS["Net-(D969-A1)"] = ((137.98, 198.9), (138.95, 199.4))
FENCE = 0.6
STEP = 1.0


def fence(pts):
    """Ground vias both sides of a polyline, skipping the first and last 0.9 mm (pads)."""
    out = []
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    s = 0.9
    while s < L - 0.9:
        # point and direction at arc length s
        acc = 0.0
        for a, b in zip(pts, pts[1:]):
            d = math.dist(a, b)
            if acc + d >= s:
                u = (s - acc) / d
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
                out += [(round(x + nx * FENCE, 3), round(y + ny * FENCE, 3)),
                        (round(x - nx * FENCE, 3), round(y - ny * FENCE, 3))]
                break
            acc += d
        s += STEP
    return out


def clear_drills(t):
    """Plated pad holes and vias already on the board: (x, y, drill radius, minimum wall to a new via)."""
    from rev09_pcb_drills import pth, H2H_PTH, H2H_VIA
    out = [h + (H2H_PTH,) for h in pth(t)]
    for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', t, re.S):
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', m[1])
        out.append((float(at[1]), float(at[2]), float(re.search(r'\(drill ([\d.]+)', m[1])[1]) / 2, H2H_VIA))
    return out


def drill_ok(v, holes, r=0.1):
    """A new 0.2 mm via at v keeps the fab's drill-to-drill wall to every hole."""
    return all(math.dist(v, h[:2]) - r - h[2] >= h[3] for h in holes)


def dseg(p, a, b):
    L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2
    u = 0 if L2 == 0 else max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L2))
    return math.hypot(p[0] - a[0] - u * (b[0] - a[0]), p[1] - a[1] - u * (b[1] - a[1]))


# ESD diodes' ground pads (pad 2, 0.7 mm west of pad 1): a via in the pad replaces their stubs to ground vias
DIODE_GND = [(p[0][0] - 0.7, 208.9) for n, p in LEGS.items() if n != "Net-(D969-A1)"] + [(139.65, 199.4)]
RIP = {"/ROUTING/IF_RX_C_AAF", "/IF_VU", "/SW_CTRL2"}  # routed again after the legs (south strip only)


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    legsegs = [(a, b) for pts in LEGS.values() for a, b in zip(pts, pts[1:])] + list(LINKS.values())
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
        b = m.group(2)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)', b)]
        drop = net in LEGS
        if net in RIP and any(y > 196 for x, y in pts):
            drop = True
        if net == "GND" and m.group(1) == "via" and min(dseg(pts[0], a, c) for a, c in legsegs) < 0.6:
            drop = True
        stubs = DIODE_GND + [(g[0], g[1] + 0.95) for g in DIODE_GND]       # pad, and the stub's bend below it
        if net == "GND" and m.group(1) == "segment" and any(math.dist(p, g) < 0.05 for p in pts for g in stubs):
            drop = True
        if drop:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    t = "".join(out)
    add = [via(g, "GND") for g in DIODE_GND]
    for net, pts in LEGS.items():
        add += [seg(a, b, W, "F.Cu", net) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 1e-6]
        add.append(seg(*LINKS[net], W, "F.Cu", net))
    vias = []
    for pts in LEGS.values():
        vias += fence(pts)
    # drop fence vias that land on another leg or too near any leg's centre line
    allsegs = [(a, b) for pts in LEGS.values() for a, b in zip(pts, pts[1:])] + list(LINKS.values())
    keep = []
    holes = clear_drills(t)
    for v in vias:
        if min(dseg(v, a, b) for a, b in allsegs) < FENCE - 0.01:
            continue
        if not drill_ok(v, holes):
            continue
        if any(math.dist(v, k) < 0.75 for k in keep):
            continue
        keep.append(v)
    add += [via(v, "GND") for v in keep]
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(add) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"{n} router pieces out; {len(LEGS)} legs and {len(keep)} fence vias in")


def prune(src, drc, dst):
    """Remove the ground vias that the DRC flags (clearance, hole clearance, shorts, keep-outs, dangling)."""
    t = open(src, encoding="utf-8").read(); d = json.load(open(drc))
    bad = set()
    for x in d["violations"]:
        if x["severity"] != "error" and x["type"] != "via_dangling":
            continue
        for i in x["items"]:
            if i["description"].startswith("V"):
                bad.add((round(i["pos"]["x"], 3), round(i["pos"]["y"], 3)))
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', t, re.S):
        b = m.group(1)
        if '(net "GND")' not in b:
            continue
        x, y = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', b).groups())
        if any(abs(x - p[0]) < 0.002 and abs(y - p[1]) < 0.002 for p in bad):
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    open(dst, "w", encoding="utf-8", newline="\n").write("".join(out))
    print(f"{len(bad)} flagged, {n} vias removed")


def returns(src, dst, nets):
    t = open(src, encoding="utf-8").read()
    add = []
    for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', t, re.S):
        b = m.group(1)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        if net not in nets:
            continue
        x, y = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', b).groups())
        add += [via((round(x + 0.75 * math.cos(k * math.pi / 4), 3), round(y + 0.75 * math.sin(k * math.pi / 4), 3)), "GND")
                for k in range(8)]
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(add) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"{len(add)} return vias proposed")


if __name__ == "__main__":
    if sys.argv[1] == "returns":
        returns(sys.argv[2], sys.argv[3], set(sys.argv[4:]))
    elif sys.argv[1] == "prune":
        prune(*sys.argv[2:5])
    else:
        main(sys.argv[1], sys.argv[2])
