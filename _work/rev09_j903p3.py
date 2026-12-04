#!/usr/bin/env python3
"""
Rev09 G3: port 3 of J903 (the spare) is terminated instead of left open. An open centre pin on a wall connector is
an unterminated stub that outside ESD can reach; R925 (0402, 49.9 ohm, fitted) takes it to ground and leaves the
port matched for later use. The unit also moves out from under the C926 / C927 note it overlapped.

Usage:  python _work/rev09_j903p3.py
"""
import os, re, sys, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import add_ethernet as AE                                # noqa: E402
from rev06_eth import highest                            # noqa: E402

AE.SHEET = os.path.join(ROOT, "sheets", "ROUTING.kicad_sch")
U = lambda: str(uuid.uuid4())
X, Y = 275.59, 134.62          # unit 3, centre pin at X - 5.08
RX = 262.89                    # R925, vertical, pin 1 on the centre pin's line


def wire(a, b):
    return (f'\t(wire\n\t\t(pts\n\t\t\t(xy {a[0]:.2f} {a[1]:.2f}) (xy {b[0]:.2f} {b[1]:.2f})\n\t\t)\n'
            f'\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{U()}")\n\t)')


def main():
    s = AE.Sheet()
    assert '"Reference" "R925"' not in s.t, "already applied"
    i = s.t.find('(lib_id "kv260-ias2rf:HFM_Quad")\n\t\t(at 260.35 124.46 0)\n\t\t(unit 3)')
    st = s.t.rfind("\n\t(symbol", 0, i); en = s.t.find("\n\t)\n", i) + 3
    b = s.t[st:en]
    ox, oy = 260.35, 124.46
    b = re.sub(r'\(at ([-\d.]+) ([-\d.]+)( [-\d.]+)?\)',
               lambda m: f'(at {float(m[1]) + X - ox:.2f} {float(m[2]) + Y - oy:.2f}{m[3] or ""})', b)
    b = b.replace('(pin "2"\n', '(pin "3"\n').replace('(pin "S2"\n', '(pin "S3"\n')
    b = b.replace('"spare port, centre open"', '"spare port, centre to ground through R925"')
    s.t = s.t[:st] + b + s.t[en:]
    # its no-connect and ground symbol follow
    s.t = s.t.replace(f"(no_connect\n\t\t(at {ox - 5.08:.2f} {oy:.2f})", f"(no_connect\n\t\t(at 0 0)")
    s.t = re.sub(r'\n\t\(no_connect\n\t\t\(at 0 0\)\n\t\t\(uuid "[^"]+"\)\n\t\)', "", s.t)
    g = s.t.find(f'(lib_id "power:GND")\n\t\t(at {ox:.2f} {oy + 5.08:.2f} 0)')
    ge = s.t.find("\n\t)\n", g)
    s.t = s.t[:g] + re.sub(r'\(at ([-\d.]+) ([-\d.]+)( [-\d.]+)?\)',
                           lambda m: f'(at {float(m[1]) + X - ox:.2f} {float(m[2]) + Y - oy:.2f}{m[3] or ""})',
                           s.t[g:ge]) + s.t[ge:]
    p = s.inst("Device:R", "R925", "49.9", "Resistor_SMD:R_0402_1005Metric", RX, Y + 3.81)
    s.new[-1] = s.new[-1].replace('(property "Description" ""',
                                  '(property "Description" "J903 port 3 (spare) termination, fitted"', 1)
    AE.PWR[0] = highest("#PWR")
    s.connect(p["2"], "GND")
    s.new.append(wire(p["1"][:2], (X - 5.08, Y)))
    s.save()
    print("R925 on J903 port 3; pins", p)


if __name__ == "__main__":
    main()
