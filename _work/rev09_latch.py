#!/usr/bin/env python3
"""
Rev09 G3: internal connectors that latch (vibration, F14), owner's decision 4 Dec 2026.

  J1004  +12V_KV to the KV260 barrel: JST VH (friction lock) -> Molex Micro-Fit 3.0 43650-0200, 1 x 2 ways,
         right angle, positive latch, 5 A per contact class; the harness to the KV260 changes with it.
  J1503  CAN and GPS PPS to the CAN board: JST SH BM06B-SRSS-TB -> Molex Pico-Clasp 501331-0607, 6 ways,
         1.0 mm, vertical, inner positive lock (6 ways and up; 2 to 5 ways lock by friction only); mates with
         the 501330 series, so the CAN board's harness changes with it. A JST GH was the first choice, but its
         nails are 10.95 mm across and the place has 9.76 mm of copper between LINK_RX_D1_N (top, x = 189.65)
         and H2's pad; the Pico-Clasp takes 8.8 mm. Fitted as the gold variant 504449-0607 (0.1 um gold, same
         footprint, drawing sheet 3): 203556-0607 (0.38 um) is preferred when in stock; tin was not kept (F14).
  J1002  the fan stays as it is until the thermal run of the sealed enclosure (F5) says whether a fan
         is kept.

Footprint and value only: the pin numbers are the same. Text edit of the sheets.

Usage:  py _work/rev09_latch.py
"""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = {"J1004": ("KVPWR", "Micro-Fit 43650-0200", "Connector_Molex:Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal",
                "+12V_KV to the KV260, latched 2-way (Micro-Fit 3.0)"),
      "J1503": ("STATUS", "504449-0607", "kv260-ias2rf:Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical",
                "CAN board header, latched 6-way (Molex Pico-Clasp, inner positive lock, gold); mates with 501330, gold crimps")}
for ref, (sheet, val, fp, desc) in CH.items():
    p = os.path.join(ROOT, "sheets", sheet + ".kicad_sch")
    t = open(p, encoding="utf-8").read()
    i = t.find(f'(property "Reference" "{ref}"'); s = t.rfind("\n\t(symbol", 0, i); e = t.find("\n\t)\n", i)
    b = t[s:e]
    for k, v in (("Value", val), ("Footprint", fp), ("Description", desc)):
        b = re.sub(r'(\(property "' + k + r'" ")[^"]*(")', lambda m: m.group(1) + v + m.group(2), b, count=1)
    t = t[:s] + b + t[e:]
    open(p, "w", encoding="utf-8", newline="\n").write(t)
    print(ref, "->", val)
