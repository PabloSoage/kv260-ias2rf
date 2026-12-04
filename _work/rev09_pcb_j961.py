#!/usr/bin/env python3
"""
Rev09 G3, board step 6: J961 (the VHF/UHF antenna input) becomes the Rosenberger HFM single (AMS24A-40MZ5, PCB
layout MB_827) on the west edge, and the VU input chain and the fan header make room for it.

J961 sits at y = 123.2, its front shield row 2.3 mm in from the edge (x = 91.3), mating face west. Its housing
covers x 88.75 to 101.05 and y 116.95 to 129.45 on the top: the LED column (D1509 / R1519) bounds it from the
north, R1003 from the south (R1003 moves 0.15 mm south). No part fits beside the signal pin on the top, so the
chain starts on the bottom, on the pin's line (y = 123.2), between the shield holes:

  pin -> D1301 (ESD, ground via in its pad) -> FB1302 (bias feed) -> C1301 (DC block) -> via -> U1302 pin 5 (top)

The line is one width (0.183 mm, L8 over the L7 ground, the same build-up as L1 over L2) with ground via rows;
the via to the top has its return vias round it. The bias tee goes on the bottom south of the line (L1301, C1361,
U1314 with R1362 and C1360, then the bias source jumper JP1301), clear of the shield holes. The +2V8_RF LDO group
(U1315, FB1301) moves 1.6 mm north, off the rear shield hole, and C1380 beside it.

The fan header J1002 had the edge where J961 goes. It moves to the free top area by the west edge at y 192 (next to
the KV power path, far from the RF inputs) with its fuse F1002, C1092 and the new C1096 / C1097 (rev09_fan.py).

Every signal piece in the way goes and its net is routed again afterwards; the RF leg, its fence and the
bias-tee links are drawn here.

Usage:  python _work/rev09_pcb_j961.py <in.kicad_pcb> <out.kicad_pcb>
"""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
from rev09_pcb_vdd1p0 import seg, via, pads              # noqa: E402
from rev09_pcb_rflegs import fence, dseg, clear_drills, drill_ok                 # noqa: E402

SINGLE = "kv260-ias2rf:HFM_Rosenberger_AMS24A_Single_RA"
JX, JY = 91.3, 123.2
W = 0.183
C0402, R0402, L0402 = ("Capacitor_SMD:C_0402_1005Metric", "Resistor_SMD:R_0402_1005Metric",
                       "Inductor_SMD:L_0402_1005Metric")
# ref: (lib, x, y, angle, bottom); the angle is chosen afterwards so pad 1 faces the way the ORIENT table asks
PLACE = {
    "J961": (SINGLE, JX, JY, 90, False),
    "D1301": ("Diode_SMD:D_SOD-882", 95.0, JY - 0.35, 90, True),
    "FB1302": (L0402, 97.3, JY + 0.48, 90, True),
    "C1301": (C0402, 100.0, JY, 0, True),
    "L1301": ("Inductor_SMD:L_0805_2012Metric", 98.9, 125.6, 90, True),
    "C1361": (C0402, 96.8, 127.7, 0, True),
    "U1314": ("Package_TO_SOT_SMD:SOT-23-6", 99.2, 130.0, 180, True),
    "R1362": (R0402, 96.4, 130.1, 90, True),
    "C1360": (C0402, 101.8, 130.0, 90, True),
    "JP1301": ("Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm", 99.2, 133.9, 0, True),
    "C1380": (C0402, 93.8, 117.3, 90, True),
    # its through-hole pins stay south of the KVPWR parts on the bottom (C1094, Q1010, to y 189)
    "J1002": ("Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", 92.5, 192.5, 0, False),
    "C1096": (C0402, 92.6, 189.6, 0, False),
    "C1097": (C0402, 94.6, 189.6, 0, False),
    "C1092": ("Capacitor_SMD:C_0805_2012Metric", 93.3, 197.0, 0, False),
    "F1002": ("Fuse:Fuse_1206_3216Metric", 95.4, 199.4, 0, False),
}
# pad 1 wants: (dx, dy) sign from the part's centre (None: either)
ORIENT = {"D1301": (0, 1), "FB1302": (0, -1), "C1301": (-1, 0), "L1301": (0, -1), "C1361": (1, 0)}
# same side, small shifts: footprint and the track / via ends on its pads move together
NUDGE = {"R1003": (0, 0.15), "U1315": (0, -1.6), "FB1301": (0, -1.6)}
# nets drawn again in full (local to the moved parts)
LOCAL = {"/RX_VU/VU_ANT", "/RX_VU/VU_LNA_SW_IN", "/RX_VU/VU_BIAS_MID", "/RX_VU/VU_BIAS_OUT", "/RX_VU/VU_BIAS_IN",
         "/RX_VU/VU_ILIM", "/POWER/FAN_5V", "/RX_VU/VU_LDO_IN"}
COURT = (88.75, 116.95, 101.05, 129.45)
BOT_BOX = (92.0, 115.8, 101.6, 134.5)
HOLES = [(JX, JY - 2.575), (JX, JY + 2.575), (JX + 5.5, JY - 2.575), (JX + 5.5, JY + 2.575)]
PIN = (JX + 2.51, JY)
# VU_LNA_SW_IN: U1302 is inside the shield can SH1 (west wall x 103.65 to 104.75): the line stays on the bottom
# under the wall and rises inside the can, where the Rev08 route rose, to pin 5
BOT_PATH = [(101.25, 122.43), (101.25, 120.7), (104.45, 120.7), (105.05, 120.1)]
TOP_PATH = [(105.05, 120.1), (105.1, 120.15), (105.1, 121.05), (105.35, 121.3), (105.76, 121.3)]


def samples(path, step=0.1):
    out = []
    for a, c in zip(path, path[1:]):
        n = max(1, int(math.dist(a, c) / step))
        out += [(a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n) for k in range(n + 1)]
    return out


BOT_SAMPLES = samples([(100.48, JY)] + BOT_PATH)


def inbox(p, b):
    return b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3]


def seg_hits_box(a, c, b):
    return any(inbox((a[0] + (c[0] - a[0]) * k / 20, a[1] + (c[1] - a[1]) * k / 20), b) for k in range(21))


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "AMS24A_Single" not in t.split("(footprint", 1)[1] or '"J961"' not in t or True
    comps, pins = P.netlist()
    ripped = set(LOCAL)
    # 0. the Rev08 SMA launch keep-outs (L2 to L6 clear under each edge SMA's signal pad, 13 of them) went with the
    #    SMAs: left in, they cut the ground under the quads' fronts and beside the legs, and under J961
    t, nz = re.subn(r'\n\t\(zone\n(?:(?!\n\t\)).)*?\(name "J\d+ launch: L2-L6 clear under the signal pad"\).*?\n\t\)',
                    "", t, flags=re.S)
    print(f"{nz} old launch keep-outs out")
    # 1. the parts that move: their old pad boxes (for the shared nets' tracks), then out
    old_pads = []
    for s, e, ref in reversed(P.footprints(t)):
        if ref in PLACE:
            b = P.fp_boxes(t[s:e])
            old_pads += [q for q in b["F"] + b["B"] if q[2] - q[0] < 3 and q[3] - q[1] < 3]
            t = t[:t.rfind("\n", 0, s)] + t[e:]
    # 2. nudges
    for s, e, ref in reversed(P.footprints(t)):
        if ref not in NUDGE:
            continue
        dx, dy = NUDGE[ref]
        f = t[s:e]
        b = P.fp_boxes(f)
        boxes = [q for q in b["F"] + b["B"] if q[2] - q[0] < 3 and q[3] - q[1] < 3]
        at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)((?: [-\d.]+)?)\)', f)
        f = f[:at.start()] + f'\n\t\t(at {float(at[1]) + dx:g} {float(at[2]) + dy:g}{at[3]})' + f[at.end():]
        t = t[:s] + f + t[e:]
        def mv(m):
            x, y = float(m[2]), float(m[3])
            if any(q[0] - 0.01 <= x <= q[2] + 0.01 and q[1] - 0.01 <= y <= q[3] + 0.01 for q in boxes):
                return f"({m[1]} {round(x + dx, 4):g} {round(y + dy, 4):g})"
            return m[0]
        out, pos = [], 0
        for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', t, re.S):
            nb = re.sub(r'\((start|end|at) ([-\d.]+) ([-\d.]+)\)', mv, m[2])
            if nb != m[2]:
                out += [t[pos:m.start()], f"\n\t({m[1]}\n{nb}\n\t)"]; pos = m.end()
        out.append(t[pos:]); t = "".join(out)
    # 3. copper out: local nets whole; shared nets' tracks on the moved pads; signal copper where J961 and the
    #    bottom chain go
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
        b = m[2]
        net = re.search(r'\(net "([^"]*)"\)', b)[1]
        lay = re.search(r'\(layer "([^"]*)"\)', b)
        lay = lay[1] if lay else "via"
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at|mid) ([-\d.]+) ([-\d.]+)\)', b)]
        drop = net in LOCAL
        if not drop and net != "GND":
            if m[1] == "segment" and any(q[0] <= x <= q[2] and q[1] <= y <= q[3] for x, y in pts for q in old_pads):
                drop = True
            if lay == "F.Cu" and len(pts) == 2 and seg_hits_box(pts[0], pts[1], COURT):
                drop = True
            if lay == "B.Cu" and len(pts) == 2 and seg_hits_box(pts[0], pts[1], BOT_BOX):
                drop = True
            if lay == "via" and (inbox(pts[0], (COURT[0], COURT[1], BOT_BOX[2], BOT_BOX[3]))):
                drop = True
            if len(pts) == 2 and any(dseg(h, pts[0], pts[1]) < 1.6 for h in HOLES + [PIN]):
                drop = True
            if lay == "via" and any(math.dist(h, pts[0]) < 1.6 for h in HOLES + [PIN]):
                drop = True
            if lay in ("B.Cu", "via") and min(dseg(q, pts[0], pts[-1]) for q in BOT_SAMPLES) < 0.6:
                drop = True
            if lay in ("F.Cu", "via") and len(pts) >= 1 and any(
                    dseg(p, a, c) < 0.6 for p in (pts if lay == "via" else []) for a, c in zip(TOP_PATH, TOP_PATH[1:])):
                drop = True
            if lay == "F.Cu" and len(pts) == 2 and any(
                    min(dseg(a, pts[0], pts[1]), dseg(c, pts[0], pts[1]), dseg(pts[0], a, c), dseg(pts[1], a, c)) < 0.5
                    for a, c in zip(TOP_PATH, TOP_PATH[1:])):
                drop = True
        if net == "GND" and lay == "B.Cu" and len(pts) == 2 and any(
                min(dseg(a, pts[0], pts[1]), dseg(c, pts[0], pts[1]), dseg(pts[0], a, c), dseg(pts[1], a, c)) < 0.5
                for a, c in zip(BOT_PATH, BOT_PATH[1:])):
            drop = True
        if net == "GND" and len(pts) == 2 and ((lay == "F.Cu" and seg_hits_box(pts[0], pts[1], COURT)) or
                                                (lay == "B.Cu" and seg_hits_box(pts[0], pts[1], BOT_BOX))):
            drop = True
        if net == "GND" and lay == "via" and (any(math.dist(h, pts[0]) < 1.7 for h in HOLES)
                                             or math.dist(PIN, pts[0]) < 1.2):
            drop = True
        if drop:
            if net not in ("GND",):
                ripped.add(net)
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:]); t = "".join(out)
    print(f"{n} copper pieces out")
    # 4. place, each part turned so its pad 1 faces the way ORIENT asks
    blocks = []
    for ref, (lib, x, y, a, bot) in PLACE.items():
        lib = comps[ref]["footprint"] or lib            # the schematic's footprint where it names one
        blk = P.place(P.lib_text(lib), lib, ref, comps[ref], pins[ref], x, y, a, bot)
        if ref in ORIENT:
            probe = t[:t.rstrip().rfind(")")] + "\n" + blk + ")\n"
            p1 = pads(probe, ref)["1"]
            want = ORIENT[ref]
            got = (p1[0] - x, p1[1] - y)
            if (want[0] and got[0] * want[0] < 0) or (want[1] and got[1] * want[1] < 0):
                blk = P.place(P.lib_text(lib), lib, ref, comps[ref], pins[ref], x, y, (a + 180) % 360, bot)
        blocks.append(blk)
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(blocks) + ")\n"
    # 5. the leg and the links drawn by hand
    d1, fb, c1, l1 = (pads(t, r) for r in ("D1301", "FB1302", "C1301", "L1301"))
    leg = [PIN, d1["1"], fb["1"], c1["1"]]
    add = [seg(a, c, W, "B.Cu", "/RX_VU/VU_ANT") for a, c in zip(leg, leg[1:])]
    add += [via(d1["2"], "GND")]
    bp = [c1["2"]] + BOT_PATH
    add += [seg(a, c, W, "B.Cu", "/RX_VU/VU_LNA_SW_IN") for a, c in zip(bp, bp[1:])]
    add += [via(TOP_PATH[0], "/RX_VU/VU_LNA_SW_IN")]
    add += [seg(a, c, 0.2, "F.Cu", "/RX_VU/VU_LNA_SW_IN") for a, c in zip(TOP_PATH, TOP_PATH[1:])]
    add += [seg(fb["2"], l1["1"], 0.25, "B.Cu", "/RX_VU/VU_BIAS_MID")]
    # the bias source: JP1301's common pad north, then a 45 degree step to U1314's pin 1 (clear of its pin 2)
    jp, u4 = pads(t, "JP1301"), pads(t, "U1314")
    dx = u4["1"][0] - jp["2"][0]
    bi = [jp["2"], (jp["2"][0], jp["2"][1] - 0.6), (u4["1"][0], jp["2"][1] - 0.6 - abs(dx)), u4["1"]]
    add += [seg(a, c, 0.25, "B.Cu", "/RX_VU/VU_BIAS_IN") for a, c in zip(bi, bi[1:])]
    # its +3V3_D pad: the In3 plane under the cluster is +5V0 south of y 129.55, so the via goes north of that
    v3 = [jp["3"], (102.6, jp["3"][1]), (102.6, 128.75)]
    add += [seg(a, c, 0.3, "B.Cu", "+3V3_D") for a, c in zip(v3, v3[1:])] + [via(v3[-1], "+3V3_D")]
    # the rear solder areas do not touch the shield pads and there is no top pour: a short link to each rear hole
    add += [seg((JX + 5.5, JY + s * 2.575), (JX + 7.7, JY + s * 3.65), 0.5, "F.Cu", "GND") for s in (-1, 1)]
    # fence both sides of the bottom leg, away from the pads and the shield holes
    vs = []
    path = leg + bp[1:]
    holes = clear_drills(t)
    for v in fence(path):
        if min(dseg(v, a, c) for a, c in zip(path, path[1:])) < 0.59:
            continue
        if not drill_ok(v, holes):
            continue
        if any(math.dist(v, h) < 1.075 + 0.225 + 0.25 for h in HOLES) or math.dist(v, PIN) < 1.1:
            continue
        if any(math.dist(v, q) < 0.75 for q in vs):
            continue
        vs.append(v)
    add += [via(v, "GND") for v in vs]
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(add) + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    ripped -= {"/RX_VU/VU_ANT", "/RX_VU/VU_LNA_SW_IN", "/RX_VU/VU_BIAS_MID"}
    with open(os.path.splitext(dst)[0] + ".ripped", "w") as fh:
        fh.write("".join(x + "\n" for x in sorted(ripped)))
    print(f"leg {sum(math.dist(a, c) for a, c in zip(leg, leg[1:])):.2f} mm on L8, {len(vs)} fence vias;"
          f" route again: {' '.join(sorted(ripped))}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
