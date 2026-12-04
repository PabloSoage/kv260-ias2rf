#!/usr/bin/env python3
"""
Rev09 G2, schematic side: the parts the 85 C sweep moved (4 Dec 2026; board: rev09_pcb_g2parts.py).

X5R stops at 85 C. Most former X5R lines keep their value and case and only change part (lcsc_select.py
names the X7R/X7S/X6S parts). These need the schematic:

  * C1006 to C1009 (+5V0 output, 22u 10 V): no X7R or X6S 22u 0805 at 10 V is made by the makers whose DC-bias
    curves we read, so they go to 1206 (CL31B226KPHNNNE, X7R 10 V; 68.6 % left at 5 V); the layout is
    rev09_pcb_c100x.py. With the 10u parts
    now X7R, +5V0 has 81 uF effective at 5 V (63 before; SNVSAN3F asks 52).
  * the other 22u 10 V (C1013, C1014, C1023, C1024, C1033, C1034, C1043, C1053, C1063: rails of 3.3 V and
    below) become 22u 6.3 V, 0805 X6S (CL21X226MQQNNNE).
  * C1001 (+12V input bulk, 47u 25 V 1210): no 47u 25 V part of X7R/X7S/X6S exists. It becomes 22u 25 V
    X7R (CL32B226KAJNNNE, 1210) and C1002 beside it goes from 10u to 22u 25 V X6S (CL31X226KAHN3NE, 1206):
    16.5 uF effective at 12 V for the pair.
  * SW1101 (PROG): the TL3342 is rated -20 to +70 C (E-Switch): not fitted in the vehicle build, like U1502;
    PROGRAM_B stays pulled up through R1124 and driven by U1103.
  * U1502 (CH340X, -20 to +70 C, WCH data sheet 6.1): fitted for the bench, not fitted in the vehicle build;
    a "Vehicle build" field says so.
  * U1105 (board-ID EEPROM): M24C02-FMN6TP (-40 to +85 C) becomes M24C02-DRMN3TP/K, ST's M24C02-A125 (AEC-Q100
    grade 1, -40 to +125 C, 1.7 to 5.5 V), same SO-8 and pin-out, still at 0x50; VOL 0.3 V at 1 mA from 1.7 V, so
    the 1.8 V housekeeping bus keeps its margin. Its identification page answers at 0x58, free on that bus.
  * Y1201 (the PHY's 25 MHz crystal) becomes the Abracon ABM8AIG-25.000MHZ-12-2Z-T3 (AEC-Q200, -40 to +125 C,
    CL 12 pF, +-20 ppm at 25 C, +-50 ppm over temperature); the value "25MHz" stays, lcsc_select.py names the part.
    Its load capacitors C1201 and C1202 go from 27p to 22p: (22 + 1 pF pin + about 2 pF track) / 2 = 12.5 pF,
    where 27p gave about 15 pF and pulled the 12 pF crystal by some 25 ppm. Budget against the PHY's +-100 ppm:
    20 + 50 + about 10 for the load's spread + aging.

Usage:  py _work/rev09_g2_parts.py
"""
import os, re, uuid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHEETS = os.path.join(ROOT, "sheets")

FOOT = {r: "Capacitor_SMD:C_1206_3216Metric" for r in ("C1006", "C1007", "C1008", "C1009")}   # board: rev09_pcb_c100x.py
VALUE = {**{r: "22u 6.3V" for r in ("C1013", "C1014", "C1023", "C1024", "C1033", "C1034", "C1043", "C1053", "C1063")},
         "C1001": "22u 25V", "C1002": "22u 25V", "U1105": "M24C02-DRMN3TP/K", "C1201": "22p", "C1202": "22p"}
FIELD = {"U1502": ("Vehicle build", "DNP: bench console only (CH340X rated -20 to +70 C)"),
         "SW1101": ("Vehicle build", "DNP: bench button only (TL3342 rated -20 to +70 C); PROGRAM_B stays pulled up by R1124")}


def symbol_span(t, ref):
    i = t.find(f'(property "Reference" "{ref}"')
    if i < 0:
        return None
    return t.rfind("\n\t(symbol", 0, i), t.find("\n\t)\n", i)


done = set()
for f in sorted(os.listdir(SHEETS)):
    if not f.endswith(".kicad_sch"):
        continue
    p = os.path.join(SHEETS, f)
    t = open(p, encoding="utf-8").read()
    t0 = t
    for ref in set(FOOT) | set(VALUE) | set(FIELD):
        span = symbol_span(t, ref)
        if not span:
            continue
        s, e = span
        b = t[s:e]
        if ref in FOOT:
            b = re.sub(r'(\(property "Footprint" ")[^"]*(")', lambda m: m.group(1) + FOOT[ref] + m.group(2), b, count=1)
        if ref in VALUE:
            b = re.sub(r'(\(property "Value" ")[^"]*(")', lambda m: m.group(1) + VALUE[ref] + m.group(2), b, count=1)
        if ref in FIELD and f'(property "{FIELD[ref][0]}"' not in b:
            name, val = FIELD[ref]
            at = re.search(r'\(property "Reference" "[^"]*"\s*\n\t\t\t\(at ([^)]*)\)', b).group(1)
            k = b.find("\n\t\t(pin ")
            b = (b[:k] + f'\n\t\t(property "{name}" "{val}"\n\t\t\t(at {at})\n\t\t\t(hide yes)\n\t\t\t(effects\n'
                 f'\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t)\n\t\t)' + b[k:])
        t = t[:s] + b + t[e:]
        done.add(ref)
    if t != t0:
        open(p, "w", encoding="utf-8", newline="\n").write(t)
        print("updated", f)
missing = (set(FOOT) | set(VALUE) | set(FIELD)) - done
assert not missing, missing
print("done:", ", ".join(sorted(done)))
