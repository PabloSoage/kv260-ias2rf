#!/usr/bin/env python3
"""
Rev09 G3 clean-up: track ends that meet another track end of the same net and layer only by overlap.

KiCad and the fab join two track ends that overlap, but a field solver's import (and some DRC-free exports)
does not: in the G3 models 74 nets were open at such joins until edb_joins.py closed them. Here each such pair
of ends gets a short straight segment from one end point to the other, so every join is a shared point. Nothing
existing moves. An end is left alone when it already shares its point with
another end, sits on a via centre, or lies inside a pad of its net on its layer (those join by the pad).
The join takes the narrower track's width, so its net class minimum holds; the join can reach slightly past the
two caps' overlap, and DRC is the check on its clearance (0 errors on the Rev09 board after the clean-up).

Also reported, and removed with --dups: segments drawn twice (the same two end points, net, layer and width).

    python _work/rev09_pcb_joins.py report <in.kicad_pcb>
    python _work/rev09_pcb_joins.py fix <in.kicad_pcb> <out.kicad_pcb> [--dups]
    python _work/rev09_pcb_joins.py merge <file.kicad_pcb> <net>      (in place)
"""
import collections, math, re, sys

EPS = 1e-4      # mm: two coordinates closer than this are the same point
G = 1.0         # grid cell, mm

def F(v):
    """A coordinate as KiCad writes it: up to 6 decimals, no trailing zeros (':g' would round to 6 digits)."""
    return ("%.6f" % v).rstrip("0").rstrip(".")


SEG = re.compile(r'\t\(segment\n\t\t\(start ([-\d.]+) ([-\d.]+)\)\n\t\t\(end ([-\d.]+) ([-\d.]+)\)\n'
                 r'\t\t\(width ([\d.]+)\)\n\t\t\(layer "([^"]+)"\)\n\t\t\(net "([^"]*)"\)\n\t\t\(uuid "([^"]+)"\)\n\t\)\n')
VIA = re.compile(r'\t\(via\n\t\t\(at ([-\d.]+) ([-\d.]+)\)\n(?:[^\n]*\n)*?\t\t\(net "([^"]*)"\)')


def footprints(t):
    for m in re.finditer(r'\n\t\(footprint "', t):
        s = m.start() + 1
        d, i = 0, s
        while True:
            c = t[i]
            if c == '(':
                d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    break
            elif c == '"':
                i = t.index('"', i + 1)
            i += 1
        yield t[s:i + 1]


def pads(t):
    """(net, layer) -> list of (x, y, r): pad centre and the radius of its inscribed circle."""
    out = collections.defaultdict(list)
    for f in footprints(t):
        m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', f)
        X, Y, A = float(m[1]), float(m[2]), float(m[3] or 0)
        bottom = '\n\t\t(layer "B.Cu")' in f[:400]
        a = math.radians(A)
        for p in re.finditer(r'\(pad "[^"]*" (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([\d.]+) ([\d.]+)\)'
                             r'(.*?)\(uuid', f, re.S):
            body = p[6]
            n = re.search(r'\(net (?:\d+ )?"([^"]*)"\)', body)
            if not n:
                continue
            px, py = float(p[2]), float(p[3])
            x = X + px * math.cos(a) + py * math.sin(a)
            y = Y - px * math.sin(a) + py * math.cos(a)
            r = min(float(p[4]), float(p[5])) / 2
            if p[1] in ("thru_hole", "np_thru_hole"):
                layers = ["*"]
            else:
                layers = re.findall(r'"([FB])\.Cu"', body) or (["B"] if bottom else ["F"])
                layers = [f"{l}.Cu" for l in layers]
            for l in layers:
                out[(n[1], l)].append((x, y, r))
    return out


def load(t):
    segs = [dict(x1=float(m[1]), y1=float(m[2]), x2=float(m[3]), y2=float(m[4]), w=float(m[5]), layer=m[6],
                 net=m[7], uuid=m[8], span=m.span()) for m in SEG.finditer(t)]
    vias = collections.defaultdict(list)
    for m in VIA.finditer(t):
        vias[m[3]].append((float(m[1]), float(m[2])))
    return segs, vias


def analyse(t):
    segs, vias = load(t)
    pd = pads(t)
    ends = collections.defaultdict(list)       # (net, layer, gx, gy) -> [(x, y, seg index, end 1/2)]
    for i, s in enumerate(segs):
        for k in (1, 2):
            x, y = s[f"x{k}"], s[f"y{k}"]
            ends[(s["net"], s["layer"], int(x // G), int(y // G))].append((x, y, i, k))

    def near(net, layer, x, y):
        gx, gy = int(x // G), int(y // G)
        return [e for dx in (-1, 0, 1) for dy in (-1, 0, 1) for e in ends.get((net, layer, gx + dx, gy + dy), [])]

    joins, seen = [], set()
    for i, s in enumerate(segs):
        for k in (1, 2):
            x, y = s[f"x{k}"], s[f"y{k}"]
            nb = near(s["net"], s["layer"], x, y)
            if sum(1 for e in nb if math.hypot(e[0] - x, e[1] - y) < EPS) > 1:
                continue
            if any(math.hypot(vx - x, vy - y) < EPS for vx, vy in vias.get(s["net"], [])):
                continue
            pl = pd.get((s["net"], s["layer"]), []) + pd.get((s["net"], "*"), [])
            if any(math.hypot(px - x, py - y) <= r for px, py, r in pl):
                continue
            ox, oy = s[f"x{3 - k}"], s[f"y{3 - k}"]       # the segment's own other end: never a target
            cand = [(math.hypot(e[0] - x, e[1] - y), e) for e in nb if e[2] != i
                    and math.hypot(e[0] - ox, e[1] - oy) >= EPS
                    and EPS <= math.hypot(e[0] - x, e[1] - y) < (s["w"] + segs[e[2]]["w"]) / 2]
            if not cand:
                continue
            d, e = min(cand)
            key = frozenset(((i, k), (e[2], e[3])))
            if key in seen:
                continue
            seen.add(key)
            joins.append(dict(net=s["net"], layer=s["layer"], seg=i, end=k, to=(e[0], e[1]), d=d))

    # segments drawn twice: same end points, net, layer and width
    dups = []
    by = collections.defaultdict(list)
    for i, s in enumerate(segs):
        by[(s["net"], s["layer"], s["w"])].append(i)
    for key, idx in by.items():
        for i in idx:
            a = segs[i]
            for j in idx:
                if i == j:
                    continue
                b = segs[j]
                bx, by_ = b["x2"] - b["x1"], b["y2"] - b["y1"]
                L = math.hypot(bx, by_)
                if L < EPS:
                    continue
                ok = True
                for px, py in ((a["x1"], a["y1"]), (a["x2"], a["y2"])):
                    cr = abs((px - b["x1"]) * by_ - (py - b["y1"]) * bx) / L
                    tt = ((px - b["x1"]) * bx + (py - b["y1"]) * by_) / L
                    if cr > EPS or tt < -EPS or tt > L + EPS:
                        ok = False
                        break
                same = (math.hypot(a["x1"] - b["x1"], a["y1"] - b["y1"]) < EPS and math.hypot(a["x2"] - b["x2"], a["y2"] - b["y2"]) < EPS) or                        (math.hypot(a["x1"] - b["x2"], a["y1"] - b["y2"]) < EPS and math.hypot(a["x2"] - b["x1"], a["y2"] - b["y1"]) < EPS)
                if ok and same and i > j:    # the later of two identical ones (one strictly inside another may close
                    #                          the other's end at a via or pad: removing it leaves a dangling stub)
                    dups.append((i, j))
                    break
    return segs, joins, dups


def report(src):
    t = open(src, encoding="utf-8").read()
    segs, joins, dups = analyse(t)
    nets = collections.Counter(j["net"] for j in joins)
    print(f"segments {len(segs)}; overlap-only joins {len(joins)} on {len(nets)} nets; "
          f"duplicate segments {len(dups)} on {len({segs[i]['net'] for i, _ in dups})} nets")
    print("joins, largest gap first:")
    for j in sorted(joins, key=lambda j: -j["d"])[:15]:
        s = segs[j["seg"]]
        print(f"   {j['net']:32s} {j['layer']:7s} gap {j['d']:.4f} mm  end at "
              f"{s['x%d' % j['end']]:.4f},{s['y%d' % j['end']]:.4f}")
    print("nets with most joins:", nets.most_common(12))
    print("duplicates by net:", collections.Counter(segs[i]["net"] for i, _ in dups).most_common(10))
    return segs, joins, dups


def fix(src, dst, drop_dups):
    """One pass adds a join per pair; a chain of three overlapping ends needs another pass."""
    fix1(src, dst, drop_dups)
    for _ in range(10):
        segs, joins, dups = analyse(open(dst, encoding="utf-8").read())
        if not joins:
            break
        fix1(dst, dst, False)


def fix1(src, dst, drop_dups):
    import uuid
    t = open(src, encoding="utf-8").read()
    segs, joins, dups = analyse(t)
    drop = {i for i, _ in dups} if drop_dups else set()
    add = []
    for j in joins:
        s = segs[j["seg"]]
        x, y = s[f"x{j['end']}"], s[f"y{j['end']}"]
        other = min((o for o in segs if o["net"] == j["net"] and o["layer"] == j["layer"]
                     and any(math.hypot(o[f"x{k}"] - j["to"][0], o[f"y{k}"] - j["to"][1]) < EPS for k in (1, 2))),
                    key=lambda o: o["w"])
        w = min(s["w"], other["w"])            # the narrower track's width: its net class minimum holds
        add.append(f'\t(segment\n\t\t(start {F(x)} {F(y)})\n\t\t(end {F(j["to"][0])} {F(j["to"][1])})\n'
                   f'\t\t(width {w:g})\n\t\t(layer "{j["layer"]}")\n\t\t(net "{j["net"]}")\n'
                   f'\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
    out, pos = [], 0
    for i, s in enumerate(segs):
        a, b = s["span"]
        out.append(t[pos:a])
        pos = b
        if i not in drop:
            out.append(t[a:b])
        if i == len(segs) - 1:
            out.extend(add)
    out.append(t[pos:])
    open(dst, "w", encoding="utf-8", newline="\n").write("".join(out))
    print(f"added {len(add)} joining segments, removed {len(drop)} duplicate segments -> {dst}")


def merge(path, net):
    """Join consecutive collinear segments of one net (same layer and width) whose shared point has no other
    end, via or pad: the router's short pieces (IF_VU had 30 under 0.05 mm). In place."""
    t = open(path, encoding="utf-8").read()
    segs, vias = load(t)
    pd = pads(t)
    idx = [i for i, s in enumerate(segs) if s["net"] == net]
    pts = collections.defaultdict(list)
    for i in idx:
        s = segs[i]
        for k in (1, 2):
            pts[(round(s[f"x{k}"], 4), round(s[f"y{k}"], 4), s["layer"])].append((i, k))
    alive = {i: [segs[i]["x1"], segs[i]["y1"], segs[i]["x2"], segs[i]["y2"]] for i in idx}
    owner = {i: i for i in idx}

    def root(i):
        while owner[i] != i:
            i = owner[i]
        return i
    merged = 0
    for (x, y, layer), lst in pts.items():
        if len(lst) != 2:
            continue
        if any(math.hypot(vx - x, vy - y) < EPS for vx, vy in vias.get(net, [])):
            continue
        if any(math.hypot(px - x, py - y) <= r for px, py, r in pd.get((net, layer), []) + pd.get((net, "*"), [])):
            continue
        (i, _), (j, _) = lst
        a, b = root(i), root(j)
        if a == b or segs[a]["w"] != segs[b]["w"]:
            continue
        A, B = alive[a], alive[b]
        # the far ends of each
        fa = (A[0], A[1]) if math.hypot(A[2] - x, A[3] - y) < EPS else (A[2], A[3])
        fb = (B[0], B[1]) if math.hypot(B[2] - x, B[3] - y) < EPS else (B[2], B[3])
        if math.hypot(fa[0] - x, fa[1] - y) < EPS and math.hypot(fb[0] - x, fb[1] - y) < EPS:
            continue
        cr = (x - fa[0]) * (fb[1] - fa[1]) - (y - fa[1]) * (fb[0] - fa[0])
        L = math.hypot(fb[0] - fa[0], fb[1] - fa[1])
        if L < EPS or abs(cr) / L > 2e-4:
            continue
        alive[a] = [fa[0], fa[1], fb[0], fb[1]]
        owner[b] = a
        del alive[b]
        merged += 1
    out, pos = [], 0
    for i, s in enumerate(segs):
        a, b = s["span"]
        out.append(t[pos:a])
        pos = b
        if s["net"] != net:
            out.append(t[a:b])
            continue
        if i not in alive:
            continue
        x1, y1, x2, y2 = alive[i]
        out.append(f'\t(segment\n\t\t(start {F(x1)} {F(y1)})\n\t\t(end {F(x2)} {F(y2)})\n\t\t(width {s["w"]:g})\n'
                   f'\t\t(layer "{s["layer"]}")\n\t\t(net "{net}")\n\t\t(uuid "{s["uuid"]}")\n\t)\n')
    out.append(t[pos:])
    open(path, "w", encoding="utf-8", newline="\n").write("".join(out))
    print(f"{net}: {len(idx)} segments, {merged} collinear joins merged -> {len(idx) - merged}")


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report(sys.argv[2])
    elif sys.argv[1] == "merge":
        merge(sys.argv[2], sys.argv[3])
    else:
        fix(sys.argv[2], sys.argv[3], "--dups" in sys.argv)
