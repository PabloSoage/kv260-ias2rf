#!/usr/bin/env python3
"""
Rev09 G4, schematic side of J1004's turn (board: rev09_pcb_j1004r.py, 4 Dec 2026): pin 1 becomes GND and pin 2
+12V_KV.

J1004 (Micro-Fit 3.0 43650-0200) mated towards the board, so its receptacle ran over J1103's shroud. Turned to
mate west, off the board edge (SD-43650-001 note 6: peg within 10.16 mm of the edge), pin 2 lands north of
pin 1. North is the B.Cu +12V_KV pour and south the ground pour, so the pins swap functions instead of the
pours: the symbol is mirrored about its axis and moved one pin pitch down, which puts pin 1 on the GND wire
and pin 2 on the +12V_KV wire without touching the wiring. The lead to the KV260 follows: pin 2 +12 V.

Usage:  py _work/rev09_j1004_pins.py
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "sheets", "KVPWR.kicad_sch")
t = open(P, encoding="utf-8").read()
i = t.find('(property "Reference" "J1004"')
s = t.rfind("\n\t(symbol", 0, i)
e = t.find("\n\t)\n", i)
b = t[s:e]
assert "(mirror x)" not in b, "already applied"
b = b.replace("\n\t\t(at 118.11 144.78 0)\n", "\n\t\t(at 118.11 147.32 0)\n\t\t(mirror x)\n", 1)
b = re.sub(r'(\(property "Description" ")[^"]*(")',
           lambda m: m.group(1) + "+12V_KV to the KV260, latched 2-way (Micro-Fit 3.0): pin 1 GND, pin 2 +12V_KV"
           + m.group(2), b, count=1)
t = t[:s] + b + t[e:]
open(P, "w", encoding="utf-8", newline="\n").write(t)
print("J1004 mirrored: pin 1 GND, pin 2 +12V_KV")
