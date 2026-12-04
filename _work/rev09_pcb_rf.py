#!/usr/bin/env python3
"""
Rev09 G3, board step 3: the RF edge. The eleven edge SMAs (and J401/J402) give way to three Rosenberger HFM quad
plugs (AMS24D-40MZ5, PCB layout MB_885) on the south edge, the reference input becomes port 4 of J903, and J401
/ J402 become internal U.FL receptacles.

Geometry (MB_885, the plug turned 180 degrees, mating face south): front shield row at y = 211.75 (3.0 mm from
the edge at 214.75), rear row at 203.65, signal pins in a rear row at 205.24 and a front row at 209.24, 4.5 mm
apart. On L1 the rear pins are reached from the north through the 0.84 mm corridor between the rear shield pad
and the solder cross; the front pins are boxed in by the solder areas on L1 and are reached on L8.

Placement. A quad's housing is 28.84 mm wide past the edge, so the centres are at least that far apart, and its
courtyard on the board is 14.5 mm wide. Each switch block moves as a rigid group together with its output legs
(blocking capacitor and ESD diode), so that the legs land just outside the quads' courtyards: J901 at 114.4 with
block A (U903) -3.0 and block B (U904) +4.9; J902 at 143.8 with block C (U901) +0.5; J903 at 187.4 east of block
D (U902), which stays (its RFOUT2 leg loops outside the block). C951 / D969 (J951's leg) move north of J902's
courtyard. Tracks that cross a block's edge go and their nets are routed again (the .ripped file), as are the legs
to the quads' pins.

East of J903, before H5: J401 and J402 become U.FL receptacles; C412 / D401 (CLK_REF_IN), R415 (from J401) and
R416 (DNP, from J903 port 4) sit north of J903; C420 / D402 (the clock output to J402) north of the U.FLs.

Usage:  py _work/rev09_pcb_rf.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402

QUAD = "kv260-ias2rf:HFM_Rosenberger_AMS24D_Quad_RA"
SINGLE = "kv260-ias2rf:HFM_Rosenberger_AMS24A_Single_RA"
UFL = "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical"
Y_FRONT = 211.75
QUADS = {"J901": 114.4, "J902": 143.8, "J903": 187.4}
# block: (box x0, y0, x1, y1), dx
BLOCKS = {"A": ((97.9, 199.0, 110.3, 210.6), -3.0), "B": ((117.2, 199.0, 127.3, 210.6), 4.9),
          "C": ((151.2, 199.0, 161.3, 210.6), 0.5)}
RIPPED = set()
GONE = ["J911", "J912", "J921", "J922", "J931", "J932", "J941", "J942", "J951", "J952", "J401", "J402"]


def shift_xy(b, dx, inside, which=("start", "end", "at", "mid", "center")):
    def f(m):
        x, y = float(m.group(2)), float(m.group(3))
        if inside(x, y):
            x += dx
        return f"({m.group(1)} {x:g} {y:g})"
    return re.sub(r'\((' + "|".join(which) + r') ([-\d.]+) ([-\d.]+)\)', f, b)


def move_blocks(t):
    fps = P.footprints(t)
    moved = []
    for name, ((x0, y0, x1, y1), dx) in BLOCKS.items():
        inside = lambda x, y, x0=x0, y0=y0, x1=x1, y1=y1: x0 <= x <= x1 and y0 <= y <= y1
        # footprints whose origin is in the box
        for s, e, ref in reversed(P.footprints(t)):
            f = t[s:e]
            at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)((?: [-\d.]+)?)\)', f)
            X, Y = float(at.group(1)), float(at.group(2))
            if ref in GONE or not inside(X, Y):
                continue
            f = f[:at.start()] + f'\n\t\t(at {X + dx:g} {Y:g}{at.group(3)})' + f[at.end():]
            t = t[:s] + f + t[e:]
            moved.append(ref)
        # tracks and vias wholly inside the box move with it; a track that crosses the box's edge goes, and its
        # net is routed again afterwards (RIPPED)
        out, pos = [], 0
        for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
            b = m.group(2)
            pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at|mid) ([-\d.]+) ([-\d.]+)\)', b)]
            ins = [inside(x, y) for x, y in pts]
            if all(ins):
                out += [t[pos:m.start()], f"\n\t({m.group(1)}\n{shift_xy(b, dx, inside)}\n\t)"]
                pos = m.end()
            elif any(ins):
                RIPPED.add(re.search(r'\(net "([^"]*)"\)', b).group(1))
                out.append(t[pos:m.start()])
                pos = m.end()
        out.append(t[pos:])
        t = "".join(out)
    print(f"moved {len(moved)} footprints: {' '.join(sorted(moved))}")
    return t


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "HFM_Rosenberger_AMS24D" not in t, "already applied"
    comps, pins = P.netlist()
    # the SMAs and their launch copper (the connector-side nets' tracks south of the blocking capacitors)
    for s, e, ref in reversed(P.footprints(t)):
        if ref in GONE:
            t = t[:t.rfind("\n", 0, s)] + t[e:]
    t = move_blocks(t)
    # the connector-side nets lose all their copper (old launches), routed again to the quads' pins
    conn_nets = {pins[r][p] for r in QUADS for p in pins[r] if not p.startswith("S")} | {
        pins["J401"]["1"], pins["J402"]["1"], pins["R415"]["2"], "Net-(U401-CLK0)", "Net-(U401-Q3)"}
    conn_nets.discard(None)
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
        net = re.search(r'\(net "([^"]*)"\)', m.group(2)).group(1)
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)', m.group(2))]
        drop = net in conn_nets and all(y > 196 for x, y in pts) and (net[:9] != "Net-(U401" or all(y > 199.5 for x, y in pts))
        # ground vias of the old SMA launches where the quads go
        if net == "GND" and m.group(1) == "via":
            x, y = pts[0]
            drop = any(abs(x - xc) < 7.4 and 200.6 < y < 214.8 for xc in QUADS.values())
        if drop:
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    t = "".join(out)
    print(f"removed {n} launch tracks and vias")
    t = move_parts(t, MOVES, pins)
    blocks = []
    for ref, xc in QUADS.items():
        blocks.append(P.place(P.lib_text(QUAD), QUAD, ref, comps[ref], pins[ref], xc, Y_FRONT, 180, False))
    for ref, (lib, x, y, a) in NEW.items():
        blocks.append(P.place(P.lib_text(lib), lib, ref, comps[ref], pins[ref], x, y, a, False))
    blocks = [b.replace("(attr smd)", "(attr smd allow_soldermask_bridges)") if "U.FL" in b else b for b in blocks]
    t = clear_quads(t)
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(blocks) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print("placed", ", ".join(list(QUADS) + list(NEW)), "->", dst)
    with open(os.path.splitext(dst)[0] + ".ripped", "w") as fh:
        fh.write("".join(n + "\n" for n in sorted(RIPPED)))
    print("nets to route again:", " ".join(sorted(RIPPED)))


# parts that leave the quads' courtyards: ref -> (x, y, angle); the tracks ending on their pads follow
MOVES = {"C951": (137.5, 198.9, 0), "D969": (139.3, 199.4, 0),
         "C412": (190.0, 198.4, 0), "D401": (190.0, 199.6, 0),
         "C420": (195.6, 200.2, 90), "D402": (196.9, 200.2, 90)}
NEW = {"J401": (UFL, 198.2, 203.6, 0), "J402": (UFL, 198.2, 209.0, 0),
       "R415": ("Resistor_SMD:R_0402_1005Metric", 192.0, 198.4, 0),
       "R416": ("Resistor_SMD:R_0402_1005Metric", 188.0, 198.4, 0)}


def move_parts(t, moves, pins):
    """Moved parts take the netlist's pad nets; the tracks that ended on their old pads go (routed again)."""
    for s, e, ref in reversed(P.footprints(t)):
        if ref not in moves:
            continue
        f = t[s:e]
        at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)((?: [-\d.]+)?)\)', f)
        nx, ny, na = moves[ref]
        boxes = P.fp_boxes(f)
        pads = [b for b in boxes["F"] + boxes["B"] if b[2] - b[0] < 3]
        old_a = float(at.group(3) or 0)
        f = f[:at.start()] + f'\n\t\t(at {nx:g} {ny:g} {na:g})' + f[at.end():]
        da = na - old_a
        if da:
            f = re.sub(r'(\(pad "[^"]*" \w+ \w+\s*\(at [-\d.]+ [-\d.]+)(?: ([-\d.]+))?\)',
                       lambda m: f'{m.group(1)} {(float(m.group(2) or 0) + da) % 360:g})', f)
        def renet(m):
            num = m.group(1)
            body = m.group(0)
            net = pins[ref].get(num)
            return re.sub(r'\(net "[^"]*"\)', f'(net "{net}")', body, count=1) if net else body
        f = re.sub(r'\(pad "([^"]*)" .*?\n\t\t\)', renet, f, flags=re.S)
        t = t[:s] + f + t[e:]
        out, pos = [], 0
        for m in re.finditer(r'\n\t\((segment)\n(.*?)\n\t\)', t, re.S):
            pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end) ([-\d.]+) ([-\d.]+)\)', m.group(2))]
            if any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for x, y in pts for b in pads):
                RIPPED.add(re.search(r'\(net "([^"]*)"\)', m.group(2)).group(1))
                out.append(t[pos:m.start()]); pos = m.end()
        out.append(t[pos:])
        t = "".join(out)
    print("moved", ", ".join(moves))
    return t


def clear_quads(t):
    """Signal copper under a quad's courtyard (or a new part's) goes; its net is routed again."""
    areas = [(xc - 7.4, 200.3, xc + 7.4, 215.0) for xc in QUADS.values()] + [(195.0, 198.5, 201.5, 214.8)]
    def hit(pts):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] or pts):
            for k in range(21):
                x, y = x0 + (x1 - x0) * k / 20, y0 + (y1 - y0) * k / 20
                if any(a[0] <= x <= a[2] and a[1] <= y <= a[3] for a in areas):
                    return True
        return False
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
        b = m.group(2)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        if net == "GND":
            continue
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at) ([-\d.]+) ([-\d.]+)\)', b)]
        if hit(pts):
            RIPPED.add(net); out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    print(f"cleared {n} signal pieces under the quads and the U.FLs")
    return "".join(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
