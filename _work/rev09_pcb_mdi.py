#!/usr/bin/env python3
"""
Rev09 G3 layout pass 1, after the server batch (g3_batch.md, E1):

1. ETH_MDI_P/N, from the DC blocks (C1226 / C1227) to the H-MTD J1201, drawn again. As routed, each leg used
   its common-mode resistor's pad as a stepping stone (P through R1203 pad 1, N through R1204 pad 1, entering
   and leaving at the pad edge) and ended on J1201's pin 0.597 mm from the centre of a 0.6 mm pad: joins that the
   fab makes by a few um of overlap. E1 found that section the weakest of the T1 path (Scd21 -30 dB at 500 MHz,
   +19 ps of skew). Now each leg runs from its DC block's pad centre to its resistor's pad centre and on to its
   jack pin's centre, the two corridors 1.3 mm apart. The parts sit symmetric about y = 126.25 (C1226/C1227,
   R1203/R1204, J1201 pins 1/2), so N is P mirrored and the two legs are the same length.

2. ETH_SGRX_PHY_P gets two 1.0 mm trombone bumps on In5 (+4.0 mm, about 27 ps of stripline) in its straight run
   at x = 200.475. E1 measured the PHY-side SGRX section's skew at -27 ps (P early).

    python _work/rev09_pcb_mdi.py <in.kicad_pcb> <out.kicad_pcb>
"""
import re, sys, uuid

W = 0.2                     # the MDI legs' width as routed
J1, J2 = (225.33, 127.25), (225.33, 125.25)          # J1201 pins 1 (P) and 2 (N)
P_LEG = [(210.68, 126.75),       # C1226 pad 2 centre
         (211.5375, 127.6075),   # 45 degrees down to R1203's pad column
         (211.5375, 129.5),      # R1203 pad 1 centre
         (214.1375, 126.9),      # 45 degrees back up to the corridor
         (224.98, 126.9),        # corridor 0.65 mm off the axis: N's mirror then clears the GND vias at
         J1]                     # (216.45, 125.025) and (216.107, 124.1) that the old N jogged round
N_LEG = [(x, round(252.5 - y, 4)) for x, y in P_LEG]  # mirror about y = 126.25

SGRX_P = "/CONTROL/ETH_SGRX_PHY_P"
RUN = ((200.475, 125.7), (200.475, 121.5))            # the straight In5 run, north end first
BUMP = [(200.475, 125.7), (200.475, 125.0), (201.475, 125.0), (201.475, 124.4), (200.475, 124.4),
        (200.475, 123.8), (201.475, 123.8), (201.475, 123.2), (200.475, 123.2), (200.475, 121.5)]


def F(v):
    return ("%.6f" % v).rstrip("0").rstrip(".")


def seg(a, b, w, layer, net):
    T, N = chr(9), chr(10)
    return (f'{T}(segment{N}{T}{T}(start {F(a[0])} {F(a[1])}){N}{T}{T}(end {F(b[0])} {F(b[1])}){N}'
            f'{T}{T}(width {w:g}){N}{T}{T}(layer "{layer}"){N}{T}{T}(net "{net}"){N}'
            f'{T}{T}(uuid "{uuid.uuid4()}"){N}{T}){N}')


SEG = re.compile(r'\t\(segment\n\t\t\(start ([-\d.]+) ([-\d.]+)\)\n\t\t\(end ([-\d.]+) ([-\d.]+)\)\n'
                 r'\t\t\(width ([\d.]+)\)\n\t\t\(layer "([^"]+)"\)\n\t\t\(net "([^"]*)"\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n')


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "(start 201.475 125)" not in t, "already applied"
    drop, run = 0, None
    out, pos = [], 0
    for m in SEG.finditer(t):
        net = m[7]
        a, b = (float(m[1]), float(m[2])), (float(m[3]), float(m[4]))
        kill = net in ("/CONTROL/ETH_MDI_P", "/CONTROL/ETH_MDI_N")
        if net == SGRX_P and m[6] == "In5.Cu" and {a, b} == set(RUN):
            kill, run = True, float(m[5])
        if kill:
            out.append(t[pos:m.start()])
            pos = m.end()
            drop += 1
    out.append(t[pos:])
    t = "".join(out)
    assert run is not None, "SGRX_PHY_P run not found"
    new = []
    for leg, net in ((P_LEG, "/CONTROL/ETH_MDI_P"), (N_LEG, "/CONTROL/ETH_MDI_N")):
        new += [seg(leg[i], leg[i + 1], W, "F.Cu", net) for i in range(len(leg) - 1)]
    new += [seg(BUMP[i], BUMP[i + 1], run, "In5.Cu", SGRX_P) for i in range(len(BUMP) - 1)]
    i = t.rindex("\t(segment\n")
    i = t.index("\n\t)\n", i) + 4
    t = t[:i] + "".join(new) + t[i:]
    open(dst, "w", encoding="utf-8", newline=chr(10)).write(t)
    L = lambda pts: sum(((pts[k + 1][0] - pts[k][0]) ** 2 + (pts[k + 1][1] - pts[k][1]) ** 2) ** 0.5
                        for k in range(len(pts) - 1))
    print(f"removed {drop} segments; MDI legs {L(P_LEG):.3f} / {L(N_LEG):.3f} mm; SGRX_PHY_P +{L(BUMP) - 4.2:.2f} mm")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
