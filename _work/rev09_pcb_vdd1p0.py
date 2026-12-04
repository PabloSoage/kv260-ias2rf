#!/usr/bin/env python3
"""
Rev09 G3, board step 1b: the PHY's own 1.0 V buck (U1202 TPS628501-Q1, schematic rev09_vdd1p0.py) replaces the
56 mm +1V0 feed and its bead FB1202.

  1. FB1202 goes, with the +1V0 branch that fed it (In5 0.8 mm from the FPGA core area, x > 161) and its vias.
  2. The buck sits in the free strip at the root of the Ethernet tab, between the tab's north edge (y = 117.5)
     and R1204: U1202, the input capacitors and the inductor on top (C1229 straddles VIN and GND as in the
     datasheet's layout example, section 9.5.2), the output, feedback and frequency parts on the bottom under it.
     VIN comes from the +3V3_D plane (In3), which ends at x = 208: the input vias sit west of that.
  3. The buck's output joins ETH_1V0 where FB1202's output pad was (the B.Cu track to the PHY's decoupling
     stays), with a 0.6 mm B.Cu track.

Usage:  python _work/rev09_pcb_vdd1p0.py <in.kicad_pcb> <out.kicad_pcb>
        python _work/rev09_pcb_vdd1p0.py pads <in.kicad_pcb> REF [REF ...]
"""
import math, os, re, sys, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
U = lambda: str(uuid.uuid4())

C0402, C0603, R0402 = ("Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric",
                       "Resistor_SMD:R_0402_1005Metric")
PARTS = {   # ref: (lib_id, x, y, angle, bottom)
    "U1202": ("Package_TO_SOT_SMD:SOT-583-8", 211.6, 120.47, 0, False),
    "C1229": (C0603, 211.6, 118.3, 0, False),
    "C1230": (C0603, 211.4, 118.3, 0, True),
    "L1202": ("Inductor_SMD:L_Murata_DFE201610P", 214.4, 120.22, 0, False),
    "C1231": (C0603, 216.45, 119.9, 90, False),
    "C1232": (C0603, 214.4, 118.4, 180, True),
    "R1207": (R0402, 211.34, 122.26, 270, True),
    "R1206": (R0402, 212.34, 122.26, 90, True),
}
# a ground stitching via of the old layout sits where L1202's switch pad goes
OLD_VIAS = [(213.645, 120.152)]
FEED_VIAS = [(205.5, 118.85), (171.6, 133.6), (168.1, 134.3), (163.05, 136.8)]


def pads(t, ref):
    """pad name -> absolute centre."""
    for s, e, r in P.footprints(t):
        if r != ref:
            continue
        f = t[s:e]
        X, Y, A = (list(map(float, re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)((?: [-\d.]+)?)\)', f).groups()[:2]))
                   + [float(re.search(r'\n\t\t\(at [-\d.]+ [-\d.]+ ?([-\d.]*)\)', f).group(1) or 0)])
        a = math.radians(A)
        out = {}
        for m in re.finditer(r'\(pad "([^"]*)" \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+)', f):
            px, py = float(m.group(2)), float(m.group(3))
            out[m.group(1)] = (round(X + px * math.cos(a) + py * math.sin(a), 3),
                               round(Y - px * math.sin(a) + py * math.cos(a), 3))
        return out
    raise KeyError(ref)


def seg(a, b, w, layer, net):
    return (f'\t(segment\n\t\t(start {a[0]:g} {a[1]:g})\n\t\t(end {b[0]:g} {b[1]:g})\n\t\t(width {w:g})\n'
            f'\t\t(layer "{layer}")\n\t\t(net "{net}")\n\t\t(uuid "{U()}")\n\t)\n')


def via(p, net, size=0.45, drill=0.2):
    return (f'\t(via\n\t\t(at {p[0]:g} {p[1]:g})\n\t\t(size {size:g})\n\t\t(drill {drill:g})\n'
            f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{U()}")\n\t)\n')


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "SOT-583-8" not in t, "already applied"
    comps, pins = P.netlist()
    for s, e, ref in reversed(P.footprints(t)):
        if ref == "FB1202":
            t = t[:t.rfind("\n", 0, s)] + t[e:]
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', t, re.S):
        b = m.group(2)
        if m.group(1) == "via" and '(net "GND")' in b:
            x, y = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)', b).groups())
            if any(abs(x - a) < 0.01 and abs(y - c) < 0.01 for a, c in OLD_VIAS):
                out.append(t[pos:m.start()]); pos = m.end(); n += 1
            continue
        if '(net "+1V0")' not in b:
            continue
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)', b)]
        if m.group(1) == "via":
            drop = any(abs(pts[0][0] - x) < 0.01 and abs(pts[0][1] - y) < 0.01 for x, y in FEED_VIAS)
        else:
            drop = all(x >= 160.94 for x, y in pts) and all(y < 140 for x, y in pts)
        if drop:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    t = "".join(out)
    print(f"FB1202 and {n} pieces of its +1V0 feed removed")
    blocks = [P.place(P.lib_text(lib), lib, ref, comps[ref], pins[ref], x, y, a, bot)
              for ref, (lib, x, y, a, bot) in PARTS.items()]
    # the SOT583's reference sits on the silkscreen over C1229: to the assembly drawing, as the passives' are
    blocks = [re.sub(r'(\(property "Reference" "U1202"(?:(?!\(property).)*?\(layer )"F\.SilkS"\)',
                     r'\1"F.Fab")\n\t\t\t(hide yes)', b, count=1, flags=re.S) for b in blocks]
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(blocks) + ")\n"
    if not os.environ.get("NOROUTE"):
        t = t[:t.rstrip().rfind(")")].rstrip("\n") + "\n" + "".join(route(t)) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print("placed", " ".join(PARTS), "->", dst)


def route(t):
    u, c29, c30, l2, c31, c32, r06, r07 = (pads(t, r) for r in
                                           ("U1202", "C1229", "C1230", "L1202", "C1231", "C1232", "R1206", "R1207"))
    V3, G, SW, OUT, FB = "+3V3_D", "GND", "/CONTROL/ETH_BK_SW", "/CONTROL/ETH_1V0", "/CONTROL/ETH_BK_FB"
    S = []
    # input: +3V3_D from the In3 plane (its edge is x = 207) to C1229 across VIN / GND; EN and MODE tied to VIN;
    # C1230 under C1229 on the bottom, a via in both their VIN pads and one in C1232's ground pad
    vin, v3, gv = (206.85, 118.7), (210.72, 118.3), (c32["2"][0], c32["2"][1])
    S += [via(vin, V3, 0.6, 0.3), seg(vin, c29["1"], 0.4, "F.Cu", V3), seg(c29["1"], u["1"], 0.3, "F.Cu", V3),
          seg(u["1"], u["3"], 0.25, "F.Cu", V3), via(v3, V3)]
    S += [seg(c29["2"], u["8"], 0.3, "F.Cu", G), seg(c29["2"], gv, 0.4, "F.Cu", G), via(gv, G),
          seg(c30["2"], c32["2"], 0.4, "B.Cu", G)]
    # COMP/FSET to ground (setting 1, 2.25 MHz); the same via takes R1207's ground on the bottom
    cv = (210.3, 121.6)
    S += [seg(u["4"], cv, 0.25, "F.Cu", G), via(cv, G), seg(r07["2"], cv, 0.25, "B.Cu", G)]
    # switch node; output to C1231 (top) and C1232 (bottom, via in its pad); C1231's ground to the stitching via
    S += [seg(u["7"], l2["1"], 0.3, "F.Cu", SW)]
    S += [seg(l2["2"], c31["1"], 0.5, "F.Cu", OUT), seg(l2["2"], c32["1"], 0.5, "F.Cu", OUT), via(c32["1"], OUT),
          seg(c31["2"], (217.784, 118.361), 0.4, "F.Cu", G)]
    # feedback: FB down through a via in R1206's pad; R1207 to ground, R1206 from the output lane
    S += [seg(u["5"], r06["2"], 0.2, "F.Cu", FB), via(r06["2"], FB), seg(r07["1"], r06["2"], 0.2, "B.Cu", FB)]
    sense = [r06["1"], (212.95, r06["1"][1]), (212.95, 119.45)]
    S += [seg(a, b, 0.3, "B.Cu", OUT) for a, b in zip(sense, sense[1:])]
    # the output on the bottom: C1232 west along y = 119.45 to where FB1202's output pad was (ETH_1V0's track
    # to the PHY's decoupling starts at 204.97 / 116.39)
    lane = [c32["1"], (214.35, 119.45), (205.9, 119.45), (205.9, 117.0), (204.97, 116.39)]
    S += [seg(a, b, 0.5, "B.Cu", OUT) for a, b in zip(lane, lane[1:])]
    return S


if __name__ == "__main__":
    if sys.argv[1] == "pads":
        t = open(sys.argv[2], encoding="utf-8").read()
        for r in sys.argv[3:]:
            print(r, pads(t, r))
    else:
        main(sys.argv[1], sys.argv[2])
