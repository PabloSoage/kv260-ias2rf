#!/usr/bin/env python3
"""
Rev09 G12 layout pass: IF_TX_C (C952 to T802 pin 3, the HF transmit line) off F.Cu round C951.

The G12 re-run found J902's HF receive (port 1) to HF transmit at -68 dB at 100 MHz whichever pin carried the
transmit signal: the coupling is on the board, not at the connector. As routed, IF_TX_C runs on F.Cu up x 136.49,
about 0.2 mm from C951's pad 1 (the receive DC block), and east at y 198.22, 0.68 mm from the receive leg at
D969. Here every F.Cu segment of IF_TX_C is replaced by:
  F.Cu from C952 pad 2 (135.0, 206.52) to a via at (134.2, 206.0), west of C952 (its GND vias sit east);
  B.Cu north along x 134.2 to y 196.3, 45 degrees to (135.0, 195.5), east along y 195.5 under T802's pad row
    (0.8 mm north of the GND via at (137.3, 196.3)) to x 141.69, 45 degrees to (142.39, 196.2), south to a via
    at (142.39, 197.45) on the lower edge of T802 pad 3 (pad 142.39, 196.34; 1.65 x 2.54 mm on the board).
    Below the pad the receive line IF_RX_C_AAF runs on In5 along y 198.79 and SW_CTRL3 crosses on In2 under
    the pad's middle, so the via sits 1.34 mm from the first and 1.0 mm from the second.
The B.Cu run keeps 3 mm or more from the receive barrels (the IF_RX_C_AAF via at (137.19, 198.79), J902-1)
and from IF_RX_C_AAF on In5, and the six inner planes lie between it and the receive leg and C951. Ground vias:
  return vias by each of the two F-B vias (with the GND via at (141.9, 198.05) already 0.77 mm from the second);
  a fence on the receive side of the B.Cu run, 0.6 mm off the line, about 2 mm pitch.
Candidates that clash are left out by geometry here and then by DRC (prune in rev09_pcb_rflegs.py):

    python _work/rev09_pcb_iftx.py <in.kicad_pcb> <out.kicad_pcb>
    kicad-cli pcb drc ... -o drc.json out; python _work/rev09_pcb_rflegs.py prune out drc.json out2
"""
import math, os, re, sys, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rev09_pcb_rflegs import clear_drills, drill_ok, dseg      # noqa: E402

NET, W = "/IF_TX_C", 0.183
PAD_C952 = (135.0, 206.52)
VA, VB = (134.2, 206.0), (142.39, 197.45)
BCU = [VA, (134.2, 196.3), (135.0, 195.5), (141.69, 195.5), (142.39, 196.2), VB]
RETURNS = [(133.45, 206.0), (133.67, 206.53), (143.0, 198.2)]
FENCE = [(134.8, y) for y in (203.5, 201.5, 199.5, 197.5)] + [(x, 196.1) for x in (136.2, 138.6, 140.85)]
T, N = chr(9), chr(10)


def F(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def seg(a, b, layer, net=NET, w=W):
    return (f'{T}(segment{N}{T}{T}(start {F(a[0])} {F(a[1])}){N}{T}{T}(end {F(b[0])} {F(b[1])}){N}'
            f'{T}{T}(width {w:g}){N}{T}{T}(layer "{layer}"){N}{T}{T}(net "{net}"){N}'
            f'{T}{T}(uuid "{uuid.uuid4()}"){N}{T}){N}')


def via(p, net=NET):
    return (f'{T}(via{N}{T}{T}(at {F(p[0])} {F(p[1])}){N}{T}{T}(size 0.45){N}{T}{T}(drill 0.2){N}'
            f'{T}{T}(layers "F.Cu" "B.Cu"){N}{T}{T}(net "{net}"){N}{T}{T}(uuid "{uuid.uuid4()}"){N}{T}){N}')


SEG = re.compile(r'\t\(segment\n\t\t\(start ([-\d.]+) ([-\d.]+)\)\n\t\t\(end ([-\d.]+) ([-\d.]+)\)\n'
                 r'\t\t\(width ([\d.]+)\)\n\t\t\(layer "([^"]+)"\)\n\t\t\(net "([^"]*)"\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n')


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert f"(at {F(VB[0])} {F(VB[1])})" not in t, "already applied"
    out, pos, n = [], 0, 0
    for m in SEG.finditer(t):
        if m[7] == NET and m[6] == "F.Cu":
            out.append(t[pos:m.start()])
            pos = m.end()
            n += 1
    out.append(t[pos:])
    t = "".join(out)
    holes = clear_drills(t)
    route = list(zip(BCU, BCU[1:])) + [(PAD_C952, VA)]
    keep = []
    for v in RETURNS + FENCE:
        if min(dseg(v, a, b) for a, b in route) < 0.55 or not drill_ok(v, holes):
            continue
        keep.append(v)
    new = [via(VA), via(VB), seg(PAD_C952, VA, "F.Cu")]
    new += [seg(BCU[i], BCU[i + 1], "B.Cu") for i in range(len(BCU) - 1)]
    new += [via(v, "GND") for v in keep]
    i = t.rindex("\t(segment\n")
    i = t.index("\n\t)\n", i) + 4
    t = t[:i] + "".join(new) + t[i:]
    open(dst, "w", encoding="utf-8", newline=N).write(t)
    print(f"IF_TX_C: {n} F.Cu segments replaced; 2 signal vias, {len(BCU) - 1} B.Cu segments, 1 F.Cu; "
          f"{len(keep)} of {len(RETURNS) + len(FENCE)} ground vias proposed")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
