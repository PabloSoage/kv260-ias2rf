#!/usr/bin/env python3
"""
Rev09 G3 layout pass 2: J902's ports 2 and 3 swap, so the HF receive and transmit ports sit on a diagonal.

The server batch (g3_batch.md, quad isolation) found J902's IF pair, receive on port 1 (rear, west) and transmit on
port 2 (front, west), sharing the west column: -68 dB at 100 MHz, 8 dB worse than the Rev08 SMAs. Port 3 (front,
east) is the diagonal of port 1. Now:
  port 2: AERIS_IF_A, U901 RFOUT2 (behind its DC block and D962), was port 3;
  port 3: SDR_TX_C, IF_TX_C from T802 (behind C952 and D970), was port 2.

Schematic (sheets/ROUTING.kicad_sch): J902's units 2 and 3 trade places. HFM_Quad's units have the same pin
positions, so each signal's wire stays where it is and lands on the other pin.

Board: the two front-row legs come from opposite sides along y 210.27 and would cross, and the connector's
centre solder bar (S1, x 143.08 to 144.52, y 201.3 to 212.3) closes F.Cu between the two pins. Both cross on B.Cu
(free there; the pour is refilled):
  IF_TX_C (HF, 30 MHz): F.Cu as before to x 140.55, a via, then B.Cu north between pin 2 and the GND fence via
    at (139.899, 209.67), east along the gap between the two pin rows (y 207.24), and on a diagonal to pin 3;
  RFOUT2 (the radar IF, 250 MHz or less): F.Cu as before from the east to x 149.6 (east of the
    S3 solder bar), a via, then B.Cu west along
    y 210.27 below pin 3 and on a diagonal to pin 2.
Both pins are through-hole, so a B.Cu track lands on them directly.

    python _work/rev09_pcb_j902.py <board in> <board out> <schematic in> <schematic out>
"""
import re, sys, uuid

TX, RF = "Net-(D970-A1)", "Net-(D962-A1)"
W = 0.183
T, N = chr(9), chr(10)


def F(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def seg(a, b, layer, net, w=W):
    return (f'{T}(segment{N}{T}{T}(start {F(a[0])} {F(a[1])}){N}{T}{T}(end {F(b[0])} {F(b[1])}){N}'
            f'{T}{T}(width {w:g}){N}{T}{T}(layer "{layer}"){N}{T}{T}(net "{net}"){N}'
            f'{T}{T}(uuid "{uuid.uuid4()}"){N}{T}){N}')


def via(p, net):
    return (f'{T}(via{N}{T}{T}(at {F(p[0])} {F(p[1])}){N}{T}{T}(size 0.45){N}{T}{T}(drill 0.2){N}'
            f'{T}{T}(layers "F.Cu" "B.Cu"){N}{T}{T}(net "{net}"){N}{T}{T}(uuid "{uuid.uuid4()}"){N}{T}){N}')


SEG = re.compile(r'\t\(segment\n\t\t\(start ([-\d.]+) ([-\d.]+)\)\n\t\t\(end ([-\d.]+) ([-\d.]+)\)\n'
                 r'\t\t\(width ([\d.]+)\)\n\t\t\(layer "([^"]+)"\)\n\t\t\(net "([^"]*)"\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n')

# segments that go: (net, start, end) as routed
DROP = {(TX, (135.63, 210.27), (140.52, 210.27)), (TX, (140.52, 210.27), (141.55, 209.24)),
        (RF, (160.37, 210.27), (147.08, 210.27)), (RF, (147.08, 210.27), (146.05, 209.24))}
VTX, VRF = (140.55, 210.27), (149.6, 210.27)    # VRF east of the S3 solder bar (x to 149.02)
NEW = [seg((135.63, 210.27), VTX, "F.Cu", TX), via(VTX, TX),
       seg(VTX, (140.55, 207.24), "B.Cu", TX), seg((140.55, 207.24), (144.05, 207.24), "B.Cu", TX),
       seg((144.05, 207.24), (146.05, 209.24), "B.Cu", TX),
       seg((160.37, 210.27), VRF, "F.Cu", RF), via(VRF, RF),
       seg(VRF, (142.58, 210.27), "B.Cu", RF), seg((142.58, 210.27), (141.55, 209.24), "B.Cu", RF)]


def board(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "(at 140.55 210.27)" not in t, "already applied"
    out, pos, n = [], 0, 0
    for m in SEG.finditer(t):
        k = (m[7], (float(m[1]), float(m[2])), (float(m[3]), float(m[4])))
        if k in DROP:
            out.append(t[pos:m.start()])
            pos = m.end()
            n += 1
    out.append(t[pos:])
    t = "".join(out)
    assert n == len(DROP), f"found {n} of {len(DROP)} segments"
    # J902 pads 2 and 3 trade nets
    i = t.index('(property "Reference" "J902"')
    s = t.rindex("\n\t(footprint ", 0, i)
    e = t.index("\n\t(footprint ", i)
    f = t[s:e]
    f2 = re.sub(r'(\(pad "2" thru_hole[^\n]*\n\t\t\t)\(net "' + re.escape(TX) + r'"\)', r'\1(net "@RF@")', f)
    f2 = re.sub(r'(\(pad "3" thru_hole[^\n]*\n\t\t\t)\(net "' + re.escape(RF) + r'"\)', r'\1(net "@TX@")', f2)
    assert f2.count("@RF@") == 1 and f2.count("@TX@") == 1, "J902 pad nets not found"
    f2 = f2.replace("@RF@", RF).replace("@TX@", TX)
    t = t[:s] + f2 + t[e:]
    i = t.rindex("\t(segment\n")
    i = t.index("\n\t)\n", i) + 4
    t = t[:i] + "".join(NEW) + t[i:]
    open(dst, "w", encoding="utf-8", newline=N).write(t)
    print(f"board: {n} segments replaced, J902 pads 2/3 swapped")


def schematic(src, dst):
    s = open(src, encoding="utf-8").read()
    blocks = []
    for m in re.finditer(r'\t\(symbol\n\t\t\(lib_id "kv260-ias2rf:HFM_Quad"\)\n\t\t\(at [^)]*\)\n\t\t\(unit (\d)\)', s):
        e = s.index("\n\t)\n", m.start()) + 4
        if '"Reference" "J902"' in s[m.start():e] and m[1] in "23":
            blocks.append((m.start(), e, m[1]))
    assert len(blocks) == 2
    for a, e, u in sorted(blocks, reverse=True):
        v = "3" if u == "2" else "2"
        b = s[a:e]
        b = b.replace(f"(unit {u})", f"(unit {v})").replace(f'(pin "{u}"', f'(pin "{v}"').replace(f'(pin "S{u}"', f'(pin "S{v}"')
        s = s[:a] + b + s[e:]
    open(dst, "w", encoding="utf-8", newline=N).write(s)
    print("schematic: J902 units 2 and 3 swapped")


if __name__ == "__main__":
    board(sys.argv[1], sys.argv[2])
    schematic(sys.argv[3], sys.argv[4])
