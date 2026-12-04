#!/usr/bin/env python3
"""
Rev09: J1503 (CAN and GPS to the CAN board) becomes the Harwin Gecko G125-MS10605L3P, schematic side (4 Dec 2026).

The gold Pico-Clasp 504449-0607 is rated -40 to +85 C ambient including the terminal rise (Molex PS-504449-001),
below the sealed enclosure's internal air. The Gecko is -65 to +150 C, gold 0.20 to 0.30 um, latched, 2 x 3 on
1.25 mm. Harwin numbers 1 to 3 in one row and 4 to 6 facing them (1 opposite 4), so the pinout changes:

    pins 1 / 4   CAN_H / CAN_L    one facing pair, so the twisted pair lands together
    pins 2 / 5   GND / GND
    pins 3 / 6   GPS_PPS_IN / GPS_3V3   (PPS next to pin 2's ground)

The harness to the CAN board and the GPS changes with it. The symbol stays Conn_01x06_MountingPin; the latch
pads are its MP pin, to ground.

Usage:  py _work/rev09_j1503_gecko.py
"""
import os, re, uuid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "sheets", "STATUS.kicad_sch")
FP = "kv260-ias2rf:Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical"
VAL = "G125-MS10605L3P"
DESC = "CAN board header, latched 2 x 3 (Harwin Gecko, gold, -65 to +150 C); mates with the Gecko latched female"
X_PIN, X_LBL, X_BUS = 631.19, 628.65, 626.11
ROW = {n: 53.34 + 2.54 * (n - 1) for n in range(1, 7)}

t = open(P, encoding="utf-8").read()
assert VAL not in t, "already applied"

# value, footprint and description of the symbol
i = t.find('(property "Reference" "J1503"'); s = t.rfind("\n\t(symbol", 0, i); e = t.find("\n\t)\n", i)
b = t[s:e]
for k, v in (("Value", VAL), ("Footprint", FP), ("Description", DESC)):
    b = re.sub(r'(\(property "' + k + r'" ")[^"]*(")', lambda m: m.group(1) + v + m.group(2), b, count=1)
t = t[:s] + b + t[e:]


def blocks(kind):
    return list(re.finditer(r'\n\t\(' + kind + r'\b.*?\n\t\)', t, re.S))


def pts(b):
    return [(float(x), float(y)) for x, y in re.findall(r'\((?:xy|at) ([-\d.]+) ([-\d.]+)', b)]


near = lambda p, q: abs(p[0] - q[0]) < 0.01 and abs(p[1] - q[1]) < 0.01

# the old ground wiring (pins 1 and 4 to the bus at x = 626.11) and the pins' stubs go
drop = []
for m in blocks("wire"):
    a, c = pts(m.group(0))[:2]
    if all(X_BUS - 0.01 <= p[0] <= X_PIN + 0.01 and ROW[1] - 0.01 <= p[1] <= ROW[5] + 0.01 for p in (a, c)):
        drop.append(m.span())
for m in blocks("junction"):
    if near(pts(m.group(0))[0], (X_BUS, ROW[4])):
        drop.append(m.span())
for a, c in sorted(drop, reverse=True):
    t = t[:a] + t[c:]

# the labels move to their new pins
for name, n in (("CAN_H", 1), ("GPS_PPS_IN", 3), ("CAN_L", 4)):
    m = [m for m in blocks("label") if f'(label "{name}"' in m.group(0)
         and any(near(p, (X_LBL, y)) for p in pts(m.group(0)) for y in ROW.values())]
    assert len(m) == 1, name
    a, c = m[0].span()
    t = t[:a] + re.sub(r'\(at [-\d.]+ [-\d.]+ 180\)', f'(at {X_LBL} {ROW[n]} 180)', t[a:c], count=1) + t[c:]

# the ground symbol #PWR2449 goes to pin 5, a copy to pin 2, both pointing left
m = [m for m in blocks("symbol") if '"#PWR2449"' in m.group(0)][0]
gnd = m.group(0)
t = t[:m.start()] + t[m.end():]
top = max(int(x) for f in os.listdir(os.path.dirname(P)) if f.endswith(".kicad_sch")
          for x in re.findall(r'"#PWR(\d+)"', open(os.path.join(os.path.dirname(P), f), encoding="utf-8").read()))


def ground(ref, y, keep):
    g = gnd.replace("#PWR2449", ref)
    g = re.sub(r'\(at 626\.11 63\.5 0\)', f'(at {X_LBL} {y} 270)', g)
    g = re.sub(r'\(at 626\.11 67\.31 0\)', f'(at {X_LBL - 3.81} {y} 0)', g)
    if not keep:
        g = re.sub(r'\(uuid "[^"]+"\)', lambda _: f'(uuid "{uuid.uuid4()}")', g)
    return g


def wire(y0, y1=None):
    return (f'\n\t(wire\n\t\t(pts\n\t\t\t(xy {X_PIN} {y0}) (xy {X_LBL} {y0})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)'
            f'\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)')


new = ground("#PWR2449", ROW[5], True) + ground(f"#PWR{top + 1}", ROW[2], False)
new += "".join(wire(ROW[n]) for n in range(1, 6))
k = t.rfind("\n\t(sheet_instances")
k = k if k > 0 else t.rstrip().rfind(")")
t = t[:k] + new + t[k:]
open(P, "w", encoding="utf-8", newline="\n").write(t)
print(f"J1503 -> {VAL}; pins 1 CAN_H, 2 GND, 3 GPS_PPS_IN, 4 CAN_L, 5 GND, 6 GPS_3V3; new ground #PWR{top + 1}")
