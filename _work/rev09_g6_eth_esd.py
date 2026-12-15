#!/usr/bin/env python3
"""
Rev09 G6-02: D1201 PESD2ETH1GT-Q (OPEN Alliance 1000BASE-T1 ESD, AEC-Q101, SOT-23) on ETH_MDI_P/N,
between J1201 and the common-mode termination (R1203/R1204), as in the data sheet's application diagram.

Schematic: a NUP2105L-style symbol (pins 1, 2 lines; 3 common) on CONTROL, labels ETH_MDI_N (pin 1) and
ETH_MDI_P (pin 2), GND on pin 3.
Board: the SOT-23 on F.Cu at (215.8, 126.25), next to J1201's body, rotation 0: pad 1 (x - 0.9375, y - 0.95) sits on the ETH_MDI_N
track (y 125.6), pad 2 (x - 0.9375, y + 0.95) on ETH_MDI_P (y 126.9); pad 3 between the two tracks takes a
0.45/0.2 via in pad to the GND planes (In1, In4, In6).

Idempotent: does nothing if D1201 is already there.
Usage: py _work/rev09_g6_eth_esd.py
"""
import os
import re
import sys
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCH = os.path.join(ROOT, "sheets", "CONTROL.kicad_sch")
SCH_LIB_SRC = os.path.join(ROOT, "sheets", "STATUS.kicad_sch")
PCB = os.path.join(ROOT, "KV260-IAS2RF.kicad_pcb")
REF, VALUE = "D1201", "PESD2ETH1GT-Q"
SHEET_PATH = "/56c49378-41a8-4cbc-b1f4-3d0ea65d2366/bc106418-3615-506a-a32b-ff6e1a94f8d2"
SX, SY = 749.3, 452.12          # symbol origin on CONTROL
BX, BY = 215.8, 126.25          # footprint origin: just west of J1201's courtyard (x 217.95)


def u():
    return str(uuid.uuid4())


def block(s, start):
    d = 0
    for j in range(start, len(s)):
        if s[j] == "(":
            d += 1
        elif s[j] == ")":
            d -= 1
            if d == 0:
                return s[start:j + 1]
    raise ValueError("unbalanced")


def font(extra=""):
    return f"(effects (font (size 1.27 1.27)){extra})"


def label(name, x, y, ang):
    return (f'\t(label "{name}"\n\t\t(at {x:.2f} {y:.2f} {ang})\n\t\t{font(" (justify left bottom)")}\n'
            f'\t\t(uuid "{u()}")\n\t)\n')


def schematic():
    s = open(SCH, encoding="utf-8").read()
    if f'"{REF}"' in s:
        print("schematic: already there")
        return
    if '(symbol "Power_Protection:NUP2105L"' not in s:
        src = open(SCH_LIB_SRC, encoding="utf-8").read()
        lib = block(src, src.index('(symbol "Power_Protection:NUP2105L"'))
        i = s.index("(lib_symbols") + len("(lib_symbols")
        s = s[:i] + "\n\t\t" + lib + s[i:]
    pwr = max(int(n) for n in re.findall(r'"#PWR(\d+)"', "".join(
        open(os.path.join(ROOT, "sheets", f), encoding="utf-8").read()
        for f in os.listdir(os.path.join(ROOT, "sheets")) if f.endswith(".kicad_sch")))) + 1
    inst = lambda ref: (f'\t\t(instances\n\t\t\t(project "KV260-IAS2RF"\n\t\t\t\t(path "{SHEET_PATH}"\n'
                        f'\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n')
    prop = lambda k, v, x, y, hide=False: (f'\t\t(property "{k}" "{v}"\n\t\t\t(at {x:.2f} {y:.2f} 0)\n'
                                           + ("\t\t\t(hide yes)\n" if hide else "")
                                           + f'\t\t\t{font(" (justify left)")}\n\t\t)\n')
    sym = (f'\t(symbol\n\t\t(lib_id "Power_Protection:NUP2105L")\n\t\t(at {SX:.2f} {SY:.2f} 0)\n\t\t(unit 1)\n'
           f'\t\t(body_style 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n'
           f'\t\t(in_pos_files yes)\n\t\t(dnp no)\n\t\t(uuid "{u()}")\n'
           + prop("Reference", REF, SX + 3.81, SY + 1.27)
           + prop("Value", VALUE, SX + 3.81, SY + 3.81)
           + prop("Footprint", "Package_TO_SOT_SMD:SOT-23", SX, SY, True)
           + prop("Datasheet", "", SX, SY, True)
           + prop("Description", "OPEN Alliance 1000BASE-T1 ESD at J1201, AEC-Q101 (G6-02)", SX, SY, True)
           + "".join(f'\t\t(pin "{p}"\n\t\t\t(uuid "{u()}")\n\t\t)\n' for p in ("1", "2", "3"))
           + inst(REF) + "\t)\n")
    gnd_y = SY + 5.08
    gnd = (f'\t(symbol\n\t\t(lib_id "power:GND")\n\t\t(at {SX:.2f} {gnd_y:.2f} 0)\n\t\t(unit 1)\n'
           f'\t\t(body_style 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom no)\n\t\t(on_board no)\n'
           f'\t\t(in_pos_files no)\n\t\t(dnp no)\n\t\t(uuid "{u()}")\n'
           + prop("Reference", f"#PWR{pwr}", SX, gnd_y + 3.81, True)
           + prop("Value", "GND", SX, gnd_y + 3.81)
           + prop("Footprint", "", SX, gnd_y, True)
           + prop("Datasheet", "", SX, gnd_y, True)
           + prop("Description", "", SX, gnd_y, True)
           + f'\t\t(pin "1"\n\t\t\t(uuid "{u()}")\n\t\t)\n' + inst(f"#PWR{pwr}") + "\t)\n")
    labels = label("ETH_MDI_N", SX - 2.54, SY - 5.08, 90) + label("ETH_MDI_P", SX + 2.54, SY - 5.08, 90)
    i = s.rindex("\n\t(sheet_instances") if "\n\t(sheet_instances" in s else s.rindex("\n)")
    s = s[:i + 1] + sym + gnd + labels + s[i + 1:]
    open(SCH, "w", encoding="utf-8", newline="").write(s)
    print(f"schematic: {REF} + #PWR{pwr} + 2 labels added")


def pcb():
    s = open(PCB, encoding="utf-8").read()
    if f'(property "Reference" "{REF}"' in s:
        print("board: already there")
        return
    # template: Q1101, a SOT-23 of the same library footprint on F.Cu (rotation 90), re-placed at 0 and re-netted
    i = s.index('(property "Reference" "Q1101"')
    fs = s.rindex("\n\t(footprint", 0, i) + 2
    fp = block(s, fs)
    assert fp.startswith('(footprint "Package_TO_SOT_SMD:SOT-23"') and '(layer "F.Cu")' in fp[:80]
    fp = re.sub(r"\(at 139\.3 164\.75 90\)", f"(at {BX} {BY})", fp, count=1)
    fp = re.sub(r"\(at ([\d\.\-]+) ([\d\.\-]+) 90\)", r"(at \1 \2)", fp)
    fp = fp.replace('(property "Reference" "Q1101"', f'(property "Reference" "{REF}"')
    fp = re.sub(r'(\(property "Reference" "' + REF + r'"\s*\(at [^\)]*\)\s*\(layer "F.SilkS"\))', lambda m: m.group(1) + "\n\t\t\t(hide yes)", fp, count=1)
    fp = re.sub(r'\(property "Value" "[^"]*"', f'(property "Value" "{VALUE}"', fp, count=1)
    sym_uuid = re.search(r'\(lib_id "Power_Protection:NUP2105L"\)\s*\(at 749\.30 452\.12 0\).*?\(uuid "([^"]+)"\)',
                         open(SCH, encoding="utf-8").read(), re.S).group(1)
    fp = re.sub(r'\(path "[^"]*"\)', f'(path "/{SHEET_PATH.split("/")[-1]}/{sym_uuid}")', fp, count=1)
    nets = {"1": "/CONTROL/ETH_MDI_N", "2": "/CONTROL/ETH_MDI_P", "3": "GND"}

    def renet(m):
        pb = m.group(0)
        num = re.match(r'\(pad "(\d+)"', pb).group(1)
        pb = re.sub(r'\(net "[^"]*"\)', f'(net "{nets[num]}")', pb)
        return re.sub(r'\s*\(pinfunction "[^"]*"\)|\s*\(pintype "[^"]*"\)', "", pb)
    fp = re.sub(r'\(pad "\d+" smd roundrect.*?\n\t\t\)', renet, fp, flags=re.S)
    fp = re.sub(r'(\(property "Description" )"[^"]*"', lambda m: m.group(1) + '"OPEN Alliance 1000BASE-T1 ESD at J1201, AEC-Q101 (G6-02)"', fp, count=1)
    fp = re.sub(r'\(uuid "[0-9a-f\-]+"\)', lambda _: f'(uuid "{u()}")', fp)
    via = (f'\t(via\n\t\t(at {BX + 0.9375:.4f} {BY})\n\t\t(size 0.45)\n\t\t(drill 0.2)\n'
           f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "{u()}")\n\t)\n')
    k = s.index("\n\t(segment") + 1
    s = s[:fs - 1] + "\t" + fp + "\n" + s[fs - 1:k] + via + s[k:]
    open(PCB, "w", encoding="utf-8", newline="").write(s)
    print(f"board: {REF} at ({BX}, {BY}) F.Cu + GND via in pad 3")


if __name__ == "__main__":
    schematic()
    pcb()
