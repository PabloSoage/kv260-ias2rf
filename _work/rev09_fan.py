#!/usr/bin/env python3
"""
Rev09 G3: the fan header J1002 moves on the board (J961's HFM single takes its place on the west edge), so it gets
its own local decoupling against the motor's commutation: C1096 100 nF and C1097 1 uF from FAN_5V to ground at the
header. On the POWER sheet the fan block (F1002, C1092, J1002) also moves right, off the sheet notes it overlapped.

Usage:  python _work/rev09_fan.py
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import add_ethernet as AE                                # noqa: E402
from add_esd import label                                # noqa: E402
from rev06_eth import highest                            # noqa: E402

AE.SHEET = os.path.join(ROOT, "sheets", "POWER.kicad_sch")
DX = 127.0
BOX = (55.0, 320.0, 95.0, 338.0)       # the fan block (the notes start at x 38.1 and are left out by type)
C0402 = "Capacitor_SMD:C_0402_1005Metric"


def main():
    s = AE.Sheet()
    assert '"Reference" "C1096"' not in s.t, "already applied"
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((symbol|wire|label|junction|no_connect)\b(.*?)\n\t\)', s.t, re.S):
        b = m.group(2)
        first = re.search(r'\((?:at|xy) ([-\d.]+) ([-\d.]+)', b)
        if not first:
            continue
        x, y = float(first[1]), float(first[2])
        if not (BOX[0] <= x <= BOX[2] and BOX[1] <= y <= BOX[3]):
            continue
        b2 = re.sub(r'\((at|xy) ([-\d.]+) ([-\d.]+)', lambda q: f'({q[1]} {float(q[2]) + DX:.2f} {q[3]}', b)
        out += [s.t[pos:m.start()], f"\n\t({m.group(1)}{b2}\n\t)"]; pos = m.end(); n += 1
    out.append(s.t[pos:])
    s.t = "".join(out)
    print(f"moved {n} items of the fan block by {DX} mm")
    AE.PWR[0] = highest("#PWR")
    for ref, val, x in (("C1096", "100n", 228.6), ("C1097", "1u", 238.76)):
        p = s.inst("Device:C", ref, val, C0402, x, 330.2)
        s.new[-1] = s.new[-1].replace('(property "Description" ""',
                                      '(property "Description" "fan header decoupling (motor commutation), at J1002"', 1)
        s.new.append(label("FAN_5V", p["1"][0], p["1"][1], 0))
        s.connect(p["2"], "GND")
    s.save()
    print("C1096, C1097 added")


if __name__ == "__main__":
    main()
