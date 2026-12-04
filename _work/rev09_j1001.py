#!/usr/bin/env python3
"""
Rev09 G3: the 12 V input J1001, a barrel jack on the wall in Rev08, becomes an internal Molex MX150 right-angle
header (75900-0421, 2 ways, 3.5 mm, matte tin). The sealed entry is a separate bulkhead connector in the enclosure
wall with a short harness to this header (16 AWG for the 5 A input; G4). The instance changes symbol in place:
the project symbol MX150_1x02_RA has its pins where Barrel_Jack has them, pin 1 VIN_JACK and pin 2 GND_IN as
before.

Usage:  py _work/rev09_j1001.py
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import add_ethernet as AE                                # noqa: E402

AE.SHEET = os.path.join(ROOT, "sheets", "POWER.kicad_sch")
LIB_ID = "kv260-ias2rf:MX150_1x02_RA"
FIELDS = (("Value", "75900-0421"), ("Footprint", "kv260-ias2rf:Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal"),
          ("Description", "12 V input header (Molex MX150, 2-way, right angle); harness from the wall's sealed "
                          "bulkhead, 16 AWG"))


def main():
    s = AE.Sheet()
    assert LIB_ID not in s.t.split("(lib_symbols", 1)[1].split("\n\t)\n", 1)[1], "already applied"
    s.need(LIB_ID)
    i = s.t.find('(property "Reference" "J1001"'); st = s.t.rfind("\n\t(symbol", 0, i); en = s.t.find("\n\t)\n", i)
    b = s.t[st:en]
    b = b.replace('(lib_id "Connector:Barrel_Jack")', f'(lib_id "{LIB_ID}")', 1)
    for k, v in FIELDS:
        b = re.sub(r'(\(property "' + k + r'" ")[^"]*(")', lambda m: m.group(1) + v + m.group(2), b, count=1)
    s.t = s.t[:st] + b + s.t[en:]
    s.save()
    print("J1001 -> MX150 75900-0421")


if __name__ == "__main__":
    main()
