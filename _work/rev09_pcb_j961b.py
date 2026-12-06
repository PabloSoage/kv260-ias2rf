#!/usr/bin/env python3
"""
Rev09 G3 layout pass 3: J961 (the VHF/UHF antenna HFM) after the server batch (g3_batch.md, D1 and D1v).

J961 is the one port with a band to 3 GHz, and its launch misses the -14 dB criterion above about 1.1 GHz. Its leg
runs on B.Cu and climbs to U1302 on F.Cu through one via at (105.05, 120.1), so the signal makes two full-thickness
transitions (the HFM pin barrel and that via). Here:
  1. a 3.0 mm plane void on In1 to In6 under the signal pin (93.81, 123.2): a rule area with no copper pour,
     what D1v modelled (-23.3 dB at 1 GHz against -16.9 as built);
  2. ground return vias round the F-B via, 0.75 mm centre to centre, filling the free sides of the three there;
  3. a ground fence along the B.Cu leg, about 2 mm pitch, both sides, 0.6 mm off the line, where it fits.
Vias that clash are left out first by geometry (drill walls, the leg), then by DRC (prune in rev09_pcb_rflegs.py):

    python _work/rev09_pcb_j961b.py in out; kicad-cli pcb drc ... -o drc.json out
    python _work/rev09_pcb_rflegs.py prune out drc.json out2

    python _work/rev09_pcb_j961b.py <in.kicad_pcb> <out.kicad_pcb>
"""
import math, os, sys, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rev09_pcb_rflegs import clear_drills, drill_ok, dseg      # noqa: E402

PIN = (93.81, 123.2)
R_VOID = 1.5
VIA = (105.05, 120.1)
LEG = [(93.81, 123.2), (99.52, 123.2), (100.0, 123.2), (100.48, 123.2), (101.25, 122.43), (101.25, 120.7),
       (104.45, 120.7), (105.05, 120.1)]          # VU_ANT, C1301, VU_LNA_SW_IN on B.Cu
STEP, OFF = 2.0, 0.6
T, N = chr(9), chr(10)


def via(p, net="GND"):
    return (f'{T}(via{N}{T}{T}(at {p[0]:g} {p[1]:g}){N}{T}{T}(size 0.45){N}{T}{T}(drill 0.2){N}'
            f'{T}{T}(layers "F.Cu" "B.Cu"){N}{T}{T}(net "{net}"){N}{T}{T}(uuid "{uuid.uuid4()}"){N}{T}){N}')


def void():
    pts = " ".join(f"(xy {PIN[0] + R_VOID * math.cos(k * math.pi / 16):.4f} {PIN[1] + R_VOID * math.sin(k * math.pi / 16):.4f})"
                   for k in range(32))
    return (f'{T}(zone{N}{T}{T}(layers "In1.Cu" "In2.Cu" "In3.Cu" "In4.Cu" "In5.Cu" "In6.Cu"){N}'
            f'{T}{T}(uuid "{uuid.uuid4()}"){N}{T}{T}(name "J961 pin void 3.0 mm"){N}{T}{T}(hatch edge 0.5){N}'
            f'{T}{T}(connect_pads{N}{T}{T}{T}(clearance 0){N}{T}{T}){N}{T}{T}(min_thickness 0.25){N}'
            f'{T}{T}(keepout{N}{T}{T}{T}(tracks allowed){N}{T}{T}{T}(vias allowed){N}{T}{T}{T}(pads allowed){N}'
            f'{T}{T}{T}(copperpour not_allowed){N}{T}{T}{T}(footprints allowed){N}{T}{T}){N}'
            f'{T}{T}(placement{N}{T}{T}{T}(enabled no){N}{T}{T}{T}(sheetname ""){N}{T}{T}){N}'
            f'{T}{T}(fill{N}{T}{T}{T}(thermal_gap 0.5){N}{T}{T}{T}(thermal_bridge_width 0.5){N}'
            f'{T}{T}{T}(island_removal_mode 0){N}{T}{T}){N}'
            f'{T}{T}(polygon{N}{T}{T}{T}(pts{N}{T}{T}{T}{T}{pts}{N}{T}{T}{T}){N}{T}{T}){N}{T}){N}')


def fence(pts):
    out, L, s = [], sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), 1.0
    while s < L - 0.9:
        acc = 0.0
        for a, b in zip(pts, pts[1:]):
            d = math.dist(a, b)
            if d > 0 and acc + d >= s:
                u = (s - acc) / d
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
                out += [(round(x + nx * OFF, 3), round(y + ny * OFF, 3)), (round(x - nx * OFF, 3), round(y - ny * OFF, 3))]
                break
            acc += d
        s += STEP
    return out


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "J961 pin void 3.0 mm" not in t, "already applied"
    holes = clear_drills(t)
    cand = [(round(VIA[0] + 0.75 * math.cos(k * math.pi / 4), 3), round(VIA[1] + 0.75 * math.sin(k * math.pi / 4), 3))
            for k in range(8)] + fence(LEG)
    segs = list(zip(LEG, LEG[1:])) + [((105.05, 120.1), (105.1, 120.15)), ((105.1, 120.15), (105.1, 121.05)),
                                      ((105.1, 121.05), (105.35, 121.3)), ((105.35, 121.3), (105.76, 121.3))]
    keep = []
    for v in cand:
        if math.dist(v, PIN) < R_VOID + 0.3:
            continue
        if min(dseg(v, a, b) for a, b in segs) < 0.55:
            continue
        if not drill_ok(v, holes) or any(math.dist(v, k) < 0.7 for k in keep):
            continue
        keep.append(v)
    # ground vias inside the void keep F.Cu and B.Cu only: DRC flags the ones left dangling, and prune removes them
    add = void() + "".join(via(v) for v in keep)
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip(N) + N + add + ")" + N
    open(dst, "w", encoding="utf-8", newline=N).write(t)
    print(f"void at {PIN}, {len(keep)} ground vias proposed of {len(cand)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
