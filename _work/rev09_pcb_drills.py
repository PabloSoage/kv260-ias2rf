#!/usr/bin/env python3
"""
Rev09 G3, board step 8: drill-to-drill spacing. Some ground fence vias of the RF legs (rev09_pcb_rflegs.py) and
of the J961 leg (rev09_pcb_j961.py) were drilled onto the quad connectors' 1.75 mm shield holes or onto another
ground via. The fab wants 0.5 mm of wall between drills (0.25 mm between vias of one net, the project's
min_hole_to_hole). The shield hole is ground at that point already, so such a via goes; the generators now skip
those spots (H2H_PTH / H2H_VIA below).

Removes only ground vias with no track on them:
  - drill wall under H2H_PTH to a plated pad hole;
  - drill wall under H2H_VIA to another via (of the pair, the later one in the file goes).
Also drops two leftovers of the Rev08 VDD1P0 / FB1201 copper: the ground stub that ran east from R1211's pad 2 to
(205.45, 119.40), and the +3V3_D via at (207.99, 131.78) with its zero-length track.

Usage:  python _work/rev09_pcb_drills.py <in.kicad_pcb> <out.kicad_pcb>
"""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402

H2H_PTH = 0.5
H2H_VIA = 0.25
# the ground stub east of R1211 pad 2 (203.45 to 205.45, y 119.3) and the +3V3_D via with its zero-length track
LEFTOVER = {"b516c448-4c3b-42ed-9e4c-4da78bd2459a", "db9f763e-339c-4a75-8581-f35fce69082d",
            "c34f5fa5-df57-4351-94ff-6069bbf9f094", "40963653-952e-42fa-8769-657400498ad7",
            "bf9aa9ce-0afc-4fcd-9098-c35ae27644fd", "031a43d6-afeb-4a5a-8129-b41beb683394",
            "7f940041-23e4-4474-bde4-0e779354b14a", "f830b3dd-848f-470c-98d7-1e48cede4e26",
            "465936be-da60-461f-b682-0dc8ab267cd3",
            "1707d10d-bfb3-4296-a485-8ffeb9f794a4", "afd6f5f2-2e02-43ec-8b87-17ea5f5e5419"}
ITEM = r'\n\t\((segment|via|arc)\n(.*?)\n\t\)'


def pth(t):
    """(x, y, drill radius) of every plated pad hole."""
    out = []
    for s, e, ref in P.footprints(t):
        f = t[s:e]
        m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+) ?([-\d.]*)\)', f)
        X, Y, a = float(m[1]), float(m[2]), math.radians(float(m[3] or 0))
        starts = [p.start() for p in re.finditer(r'\(pad "', f)] + [len(f)]
        for i, j in zip(starts, starts[1:]):
            b = f[i:j]
            if " thru_hole " not in b[:60]:
                continue
            at = re.search(r'\(at ([-\d.]+) ([-\d.]+)', b)
            d = re.search(r'\(drill (?:oval )?([\d.]+)', b)
            px, py = float(at[1]), float(at[2])
            out.append((X + px * math.cos(a) + py * math.sin(a), Y - px * math.sin(a) + py * math.cos(a),
                        float(d[1]) / 2))
    return out


def drop_set(t):
    """uuids of the ground vias to remove."""
    vias, ends = [], set()
    for m in re.finditer(ITEM, t, re.S):
        b = m[2]
        if m[1] == "via":
            at = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', b)
            vias.append((float(at[1]), float(at[2]), float(re.search(r'\(drill ([\d.]+)', b)[1]) / 2,
                         re.search(r'\(net "([^"]*)"\)', b)[1], re.search(r'\(uuid "([^"]+)"', b)[1]))
        else:
            for q in re.findall(r'\((?:start|end) ([-\d.]+) ([-\d.]+)\)', b):
                ends.add((round(float(q[0]), 3), round(float(q[1]), 3)))
    free = [v for v in vias if v[3] == "GND" and (round(v[0], 3), round(v[1], 3)) not in ends]
    holes = pth(t)
    out = set()
    for v in free:
        if any(math.dist(v[:2], h[:2]) - v[2] - h[2] < H2H_PTH for h in holes):
            out.add(v[4])
    order = {v[4]: i for i, v in enumerate(vias)}
    for v in free:
        if v[4] in out:
            continue
        for w in vias:
            if w[4] == v[4] or w[4] in out:
                continue
            if math.dist(v[:2], w[:2]) - v[2] - w[2] < H2H_VIA and order[v[4]] > order[w[4]]:
                out.add(v[4])
                break
    return out


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    gone = drop_set(t) | LEFTOVER
    out, pos, n = [], 0, 0
    for m in re.finditer(ITEM, t, re.S):
        if re.search(r'\(uuid "([^"]+)"', m[2])[1] in gone:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    open(dst, "w", encoding="utf-8", newline="\n").write("".join(out))
    print(f"{n} items removed")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
