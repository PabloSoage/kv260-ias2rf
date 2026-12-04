#!/usr/bin/env python3
"""
Rev09 G3: the clock reference input and output leave the board edge (owner's decision, 4 Dec 2026).

  J401  reference in, ADCLK948 CLK0: an internal U.FL (Hirose U.FL-R-SMT-1) for the bench, through R415
        (0 ohm, fitted) to the node of D401 and C412 (now labelled CLK_REF_IN).
  J403  the same input on a port of a mini-FAKRA header at the board edge, for an external reference in the
        vehicle, through R416 (0 ohm, DNP). Fit one of R415 / R416. The unused branch is a stub of a few mm,
        far below a quarter wave at the highest reference (500 MHz, about 75 mm on the laminate).
        Footprint: the quad header's, still to draw from the maker's drawing.
  J402  clock out (Q3): an internal U.FL, same wiring.

Text edit of sheets/CLOCK.kicad_sch with add_ethernet.py's helpers. Refuses to run twice.

Usage:  py _work/rev09_ref.py
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "_work"))
import add_ethernet as AE                                          # noqa: E402
AE.SHEET = os.path.join(ROOT, "sheets", "CLOCK.kicad_sch")
from add_esd import label                                          # noqa: E402
from rev06_eth import highest, sym_block                           # noqa: E402
from rev09_t1 import drop_at                                       # noqa: E402

UFL = "Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical"


def main():
    s = AE.Sheet()
    if '"Reference" "J403"' in s.t: sys.exit("already applied")
    AE.PWR[0] = highest("#PWR")
    st, en = sym_block(s.t, "J401")
    b = s.t[st:en]
    x, y = map(float, re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+) 0\)", b).groups())
    assert "(mirror y)" in b
    p1, p2 = (round(x + 5.08, 2), y), (x, round(y + 5.08, 2))      # mirrored: the centre pin is on the right
    n = drop_at(s, [p2])                                           # the shield's ground symbol only
    s.t = s.t[:st] + s.t[en + len("\n\t)"):]
    s.new.append(label("CLK_REF_IN", p1[0], p1[1], 0))
    X, Y = 30.48, 76.2
    p = s.inst("Connector:Conn_Coaxial", "J401", "U.FL", UFL, X, Y)
    s.connect(p["1"], "CLKREF_UFL"); s.connect(p["2"], "GND")
    p = s.inst("Connector:Conn_Coaxial", "J403", "mini-FAKRA port", "kv260-ias2rf:MiniFAKRA_quad_RA", X, Y + 20.32)
    s.connect(p["1"], "CLKREF_EXT"); s.connect(p["2"], "GND")
    AE.DNP = {"R416"}
    p = s.inst("Device:R", "R415", "0R", AE.R0402, X + 25.4, Y)
    s.connect(p["1"], "CLKREF_UFL"); s.connect(p["2"], "CLK_REF_IN")
    p = s.inst("Device:R", "R416", "0R", AE.R0402, X + 25.4, Y + 20.32)
    s.connect(p["1"], "CLKREF_EXT"); s.connect(p["2"], "CLK_REF_IN")
    s.save()
    t = open(AE.SHEET, encoding="utf-8").read()
    desc = {"J401": "Reference in (CLK0), internal U.FL for the bench; through R415",
            "J403": "Reference in (CLK0) on a mini-FAKRA port at the edge; through R416 (DNP). Footprint to draw",
            "R415": "Reference in from J401 (U.FL); fit this or R416",
            "R416": "DNP. Reference in from J403 (mini-FAKRA); fit this or R415",
            "J402": "Clock out (Q3), internal U.FL for the bench"}
    st, en = sym_block(t, "J402")
    b = re.sub(r'(\(property "Footprint" ")[^"]*(")', lambda m: m.group(1) + UFL + m.group(2), t[st:en], count=1)
    b = re.sub(r'(\(property "Value" ")[^"]*(")', lambda m: m.group(1) + "U.FL" + m.group(2), b, count=1)
    t = t[:st] + b + t[en:]
    for ref, d in desc.items():
        st, en = sym_block(t, ref)
        b = re.sub(r'(\(property "Description" ")[^"]*(")', lambda m: m.group(1) + d + m.group(2), t[st:en], count=1)
        t = t[:st] + b + t[en:]
    open(AE.SHEET, "w", encoding="utf-8", newline="\n").write(t)
    print(f"J401 moved to U.FL with R415, J403 and R416 added, J402 to U.FL; {n} item dropped")


if __name__ == "__main__":
    main()
