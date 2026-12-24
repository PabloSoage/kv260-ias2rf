#!/usr/bin/env python3
"""Parametric 3-D STEP models of the footprints Rev09 added that KiCad's library has no model for (G3, G6), for the renders and the case check.

Drawn from the makers' drawings and product photographs: the housings with their mating openings, flanges and
ribs, the metal bodies, the shields and the contacts. Moulded text, draft angles and contact springs are left out,
and the coding ribs of the HFM quads are drawn alike for the three codings. Each model sits on its footprint's
origin, KiCad's 3-D convention: STEP X = footprint x, STEP Y = -footprint y (the board edge, at footprint -y, is at
STEP +y), Z up from the board's top face.

  HFM_Rosenberger_AMS24D_Quad_RA_{F,C,D}
                                     AMS24D-40MZ5-Y rev 500: 32.1 long, mating face 21.8 ahead of the front pins;
                                     sealing flange 28.84 x 20.75 (trapezoid), 11.5 to 13.1 behind the mating face,
                                     3.0 below the board top. One file for each coding colour: F brown (J901),
                                     C blue (J902), D claret violet (J903)
  HFM_Rosenberger_AMS24A_Single_RA   AMS24A-40MZ5-Y: 28 long, mating face 18.8 ahead of the front pins; sealing
                                     flange 26 x 17.55 (trapezoid), 7.8 to 9.0 behind the mating face, 2.5 below
                                     the board top. Coding E, green
  HMTD_Rosenberger_E6S24A_RA         E6S24A-40MT5-Y: 23.5 long, mating face 13.9 ahead of the front pins; flange
                                     dia 20 centred 6.3 above the board, contacts 4.9 above it, metal body 8.2
                                     high. Drawn in water blue, coding Z: the coding is still to be chosen
  Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal
                                     SD-75900-002: wafer 7.0 x 3.6 x 4.5, blades 1.5 x 0.75 on an axis 7.5 above
                                     the board, 13.95 ahead of the tails. The part has no shroud
  Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical
                                     5013310000-SD sheet 1: 8.0 x 3.32 outline, 5.41 high, open top
  L_CMC_Murata_DLW32MH_3225          DLW32MH: 3.2 x 2.5, 2.3 high [E: height]
  Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical
                                     G125-MS1XX05L3P issue 9: shroud 6.30 x 5.8, 4.90 high, latches to 6.9 at
                                     7.70 across, open top with the two rows of pins
  Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal
                                     43650-0200 (SD-43650-001): 9.65 x 9.90, 4.37 high, 5.57 over the latch ramp
  R_1225_3264Metric                  Ralec RLPL12 1225: 3.2 x 6.4, terminals on the long sides [E: 0.65 high]

Colours follow the render rules: the HFM and H-MTD housings in their coding colour, the others dark, satin tin
metal, gold contacts, never white.

Usage (WSL CadQuery/OCP environment):
    <CadQuery python> _work/mech/rev09_models.py [function ...]     (e.g. gecko; all when none)
"""
import os

import cadquery as cq

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "mech", "models3d")

HOUSING = cq.Color(0.10, 0.10, 0.11)      # HTN / PA, dark
METAL = cq.Color(0.62, 0.63, 0.65)        # tin over nickel, satin
FERRITE = cq.Color(0.16, 0.16, 0.17)
ZINC = cq.Color(0.56, 0.57, 0.58)         # die-cast body, tinned
GOLD = cq.Color(0.80, 0.60, 0.22)
LCP = cq.Color(0.66, 0.62, 0.52)          # natural LCP, toned
# housing colours, near the RAL numbers of the data sheets' coding tables
BROWN = cq.Color(0.32, 0.19, 0.12)        # F, RAL 8011
BLUE = cq.Color(0.10, 0.36, 0.62)         # C, RAL 5012
VIOLET = cq.Color(0.40, 0.10, 0.20)       # D, RAL 4004
GREEN = cq.Color(0.20, 0.46, 0.16)        # E, RAL 6017
WATER = cq.Color(0.08, 0.38, 0.42)        # Z, RAL 5021


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def pin(x, y, d, z0, z1):
    return cq.Workplane("XY").circle(d / 2).extrude(z1 - z0).translate((x, y, z0))


def save(name, parts):
    a = cq.Assembly(name=name)
    for i, (shape, colour) in enumerate(parts):
        a.add(shape, name=f"{name}_{i}", color=colour)
    path = os.path.join(OUT, name + ".step")
    a.save(path, exportType="STEP")
    print("written", path)


def metal_pins(spec):
    """[(x, fp_y, dia, depth below the board)] -> one solid."""
    s = None
    for x, fy, d, depth in spec:
        p = pin(x, -fy, d, -depth, 1.0)
        s = p if s is None else s.union(p)
    return s


def fwd(wp, y0, y1):
    """Extrude a sketch drawn as (x, z) from STEP y0 to y1."""
    return wp.extrude(-(y1 - y0)).translate((0, y0, 0))


def xz():
    return cq.Workplane("XZ")


def poly(pts, y0, y1):
    return fwd(xz().polyline(pts).close(), y0, y1)


def mirrored(half):
    """Closed outline from its right half, listed from the top centre line to the bottom one."""
    return half + [(-x, z) for x, z in reversed(half)]


def rrect(w, z0, z1, r, y0, y1, x=0.0):
    s = fwd(xz().center(x, (z0 + z1) / 2).rect(w, z1 - z0), y0, y1)
    return s.edges("|Y").fillet(r) if r else s


def rod(x, z, r, y0, y1):
    return fwd(xz().center(x, z).circle(r), y0, y1)


def trapezoid(w0, w1, z0, z1, r, y0, y1):
    s = poly([(-w0, z0), (w0, z0), (w1, z1), (-w1, z1)], y0, y1)
    return s.edges("|Y").edges(">Z").fillet(r).edges("|Y").edges("<Z").fillet(0.3)


def hfm_quad():
    # Lengths from the mating face, m = 21.8 ahead of the front pins; heights from the board's top face.
    m, zc = 21.8, 6.85
    shell = rrect(17.7, -1.95, 15.65, 6.5, m - 12.3, m)
    for x0, x1, z0, z1 in ((3.05, 4.05, 14.0, 16.85), (-0.7, 0.7, -3.0, -1.0), (8.0, 9.8, 7.35, 8.75),
                           (8.0, 9.8, 4.95, 6.35)):
        for s in ((1, -1) if x0 > 0 else (1,)):                  # latch guides, the foot and the side ribs
            shell = shell.union(box(min(s * x0, s * x1), max(s * x0, s * x1), m - 12.3, m, z0, z1))
    for s in (1, -1):                                            # the four corner ribs
        shell = shell.union(poly([(s * 7.0, 13.65), (s * 8.3, 13.65), (s * 9.2, 12.05), (s * 7.6, 12.05)], m - 12.3, m))
        shell = shell.union(poly([(s * 7.0, 0.05), (s * 8.3, 0.05), (s * 9.2, 1.65), (s * 7.6, 1.65)], m - 12.3, m))
    ramp = cq.Workplane("YZ").polyline([(m - 9.5, 15.0), (m - 9.5, 17.15), (m - 6.8, 17.15), (m - 3.8, 15.6), (m - 3.8, 15.0)]).close().extrude(2.0).translate((-1.0, 0, 0))
    shell = shell.union(ramp).cut(rrect(16.0, -1.15, 14.85, 5.7, m - 11.6, m + 1))
    flange = trapezoid(14.42, 7.2, -3.0, 17.75, 4.0, m - 13.1, m - 11.5)
    collar = trapezoid(11.65, 6.0, 0.05, 15.65, 3.0, m - 18.3, m - 13.1)
    socket = rrect(9.0, 2.35, 11.35, 2.5, m - 11.6, m - 9.9)       # the raised seat of the four shields
    house = shell.union(flange).union(collar).union(socket)
    body = box(-6.5, 6.5, m - 32.1, m - 18.3, 0.25, 13.05).edges("|Y and >Z").fillet(1.0).edges("|Z and <Y").fillet(0.8)
    shields = gold = lcp = None
    for x in (-2.25, 2.25):
        for z in (4.6, 9.1):
            tube = rod(x, z, 1.75, m - 10.5, m - 4.7).cut(rod(x, z, 1.5, m - 9.6, m))
            shields = tube if shields is None else shields.union(tube)
            pn = rod(x, z, 0.3, m - 9.7, m - 5.8)
            gold = pn if gold is None else gold.union(pn)
            di = rod(x, z, 1.5, m - 9.8, m - 9.2)
            lcp = di if lcp is None else lcp.union(di)
    legs = metal_pins([(sx * 4.825, fy, 1.44, 2.3) for sx in (-1, 1) for fy in (0.0, 8.1)]
                      + [(sx * 2.25, fy, 0.4, 2.2) for sx in (-1, 1) for fy in (2.51, 6.51)])
    for code, colour in (("F", BROWN), ("C", BLUE), ("D", VIOLET)):
        save(f"HFM_Rosenberger_AMS24D_Quad_RA_{code}",
             [(house, colour), (body.union(legs), ZINC), (shields, METAL), (lcp, LCP), (gold, GOLD)])


def hfm_single():
    m, za = 18.8, 4.65                                             # the contact's axis 4.65 above the board
    out = mirrored([(1.6, 13.2), (3.3, 12.3), (4.6, 10.7), (5.3, 9.3), (5.3, 2.4), (4.6, 1.0), (3.0, -0.5)])
    head = poly(out, m - 9.0, m)
    # corner recesses behind the rim and the latch window on top
    for s in (-1, 1):
        for z0, z1 in ((8.35, 13.5), (-0.6, 1.15)):
            head = head.cut(box(min(s * 3.75, s * 6), max(s * 3.75, s * 6), m - 8.8, m - 1.3, z0, z1))
    head = head.cut(box(-1.9, 1.9, m - 7.5, m - 1.5, 10.5, 14.0))
    hole = mirrored([(0.9, 11.5), (0.9, 11.2), (1.9, 11.2), (1.9, 10.85), (2.95, 10.85), (2.95, 9.4), (1.9, 9.4),
                     (1.9, 8.15), (3.0, 7.25), (4.5, 7.25), (4.5, 5.0), (3.95, 5.0), (3.95, 4.3), (4.5, 4.3), (4.5, 2.02),
                     (2.62, 2.02), (2.62, 0.15), (0.35, 0.15), (0.35, 0.7)])
    head = head.cut(poly(hole, m - 8.3, m + 1))
    flange = trapezoid(12.9, 6.0, -2.5, 15.05, 4.0, m - 10.2, m - 9.0)
    collar = trapezoid(10.0, 4.8, -0.5, 13.05, 3.0, m - 15.4, m - 10.2)
    boss = rod(0, za, 2.45, m - 8.4, m - 4.2)
    house = head.union(flange).union(collar).union(boss)
    body = box(-4.25, 4.25, m - 28.0, m - 16.4, 0.3, 9.45).edges("|Y and >Z").fillet(1.6)
    neck = box(-3.4, 3.4, m - 16.4, m - 15.4, 1.2, 8.4)
    shield = rod(0, za, 1.75, m - 6.0, m - 1.8)
    bore = rod(0, za, 1.5, m - 6.0, m + 1)
    house, shield = house.cut(bore), shield.cut(bore)
    legs = metal_pins([(sx * 2.575, fy, 1.44, 2.3) for sx in (-1, 1) for fy in (0.0, 5.5)] + [(0.0, 2.51, 0.4, 2.2)])
    save("HFM_Rosenberger_AMS24A_Single_RA",
         [(house, GREEN), (body.union(neck).union(legs), ZINC), (shield, METAL), (rod(0, za, 1.5, m - 6.0, m - 5.4), LCP),
          (rod(0, za, 0.3, m - 5.6, m - 2.8), GOLD)])


def stadium(z, r, y0, y1):
    """Two contacts 2.0 apart: the shroud's outline."""
    return rod(-1, z, r, y0, y1).union(rod(1, z, r, y0, y1)).union(box(-1, 1, y0, y1, z - r, z + r))


def hmtd():
    m, zf, za = 13.9, 6.3, 4.9
    rim = rod(0, zf, 8.5, m - 0.8, m)
    trunk = poly(mirrored([(2.7, 14.4), (3.8, 14.1), (3.8, 10.6), (4.7, 10.6), (6.2, 9.2), (6.2, 7.85), (8.1, 7.85), (8.1, 5.9),
                           (7.35, 5.7), (7.35, 2.2), (6.2, 1.9), (6.2, 0.7), (4.7, -0.8), (2.3, -0.8), (2.0, -1.75)]),
                 m - 10.0, m - 0.8)
    flange = rod(0, zf, 10.0, m - 11.9, m - 9.95)
    hole = poly(mirrored([(0.9, 13.0), (0.9, 12.7), (1.9, 12.7), (1.9, 12.4), (2.9, 12.4), (2.9, 10.95), (1.9, 10.95), (1.9, 9.75),
                          (4.6, 9.75), (5.35, 9.0), (5.35, 7.35), (6.05, 4.7), (6.5, 4.6), (6.5, 2.9), (5.35, 2.8), (5.35, 0.8),
                          (4.6, 0.0), (0.9, -0.15), (0.9, -0.8)]), m - 9.6, m + 1)
    house = rim.union(trunk).union(flange).cut(hole).cut(box(-1.9, 1.9, m - 8.5, m - 2.5, 11.0, 15.0))
    house = house.union(stadium(za, 3.1, m - 9.7, m - 6.5))
    shroud = stadium(za, 2.42, m - 9.7, m - 3.75).cut(stadium(za, 1.7, m - 8.0, m))
    house = house.cut(stadium(za, 2.42, m - 9.6, m))
    lcp = stadium(za, 0.95, m - 9.6, m - 6.6)
    gold = rod(-1, za, 0.3, m - 7.0, m - 5.2).union(rod(1, za, 0.3, m - 7.0, m - 5.2))
    body = box(-4.25, 4.25, m - 23.5, m - 11.9, 0.25, 8.2).edges("|Y and >Z").fillet(0.7)
    hood = box(-3.7, 3.7, m - 14.5, m - 11.9, 6.65, 9.35)
    legs = metal_pins([(sx * 3.5, fy, 1.44, 2.3) for sx in (-1, 1) for fy in (0.0, 7.5)]
                      + [(sx * 1.0, 1.87, 0.4, 2.1) for sx in (-1, 1)])
    save("HMTD_Rosenberger_E6S24A_RA",
         [(house.union(hood), WATER), (body.union(legs), ZINC), (shroud, METAL), (lcp, LCP), (gold, GOLD)])


def mx150():
    body = None
    for x in (0.0, 3.5):
        w = box(x - 1.75, x + 1.75, -1.8, 1.8, 0.0, 4.5).edges("|Y").chamfer(0.6).edges("|Z").chamfer(0.35)
        w = w.union(box(x - 1.76, x + 1.76, -1.2, 1.2, 0.8, 3.7))
        body = w if body is None else body.union(w)
    blades = None
    for x in (0.0, 3.5):
        b = (cq.Workplane("YZ").polyline([(-0.375, 4.4), (0.375, 4.4), (0.375, 6.3), (1.2, 7.125), (13.0, 7.125), (13.95, 7.3),
                                          (13.95, 7.7), (13.0, 7.875), (0.6, 7.875), (-0.375, 6.9)]).close()
             .extrude(1.5).translate((x - 0.75, 0, 0)))
        b = b.union(box(x - 0.5, x + 0.5, -0.375, 0.375, -3.0, 4.5))
        blades = b if blades is None else blades.union(b)
    save("Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal", [(body, HOUSING), (blades, METAL)])


def pico_clasp():
    body = box(-4.0, 4.0, -1.66, 1.66, 0.05, 5.41)
    body = body.cut(box(-3.4, 3.4, -1.1, 1.1, 1.2, 5.5))             # the plug's cavity, open on top
    metal = None
    for n in range(6):
        x = -2.5 + n
        t = box(x - 0.15, x + 0.15, -2.4, -1.3, 0.0, 0.2)            # tail on the pad (+fp y = -STEP y)
        metal = t if metal is None else metal.union(t)
    for sx in (-1, 1):
        metal = metal.union(box(sx * 3.8 - 0.5, sx * 3.8 + 0.5, -0.1, 1.5, 0.0, 1.8))   # fitting nails
    save("Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical", [(body, HOUSING), (metal, METAL)])


def gecko():
    # G125-MS1XX05L3P sheet 4: shroud 6.30 x 4.90, 4.90 high, tails to 5.8, latches 7.70 across and 6.9 high
    body = box(-3.15, 3.15, -2.45, 2.45, 0.1, 4.9).edges("|Z").fillet(0.6)
    body = body.cut(box(-2.45, 2.45, -1.6, 1.6, 1.9, 5.0)).cut(box(-1.9, 1.9, -2.0, -1.5, 1.9, 5.0))
    metal = gold = None
    for n in range(3):
        x = -1.25 + 1.25 * n
        for sy in (-1, 1):
            tail = box(x - 0.2, x + 0.2, min(sy * 1.6, sy * 2.9), max(sy * 1.6, sy * 2.9), 0.0, 0.35)
            post = pin(x, sy * 0.625, 0.45, 1.5, 4.0)
            metal = tail if metal is None else metal.union(tail)
            gold = post if gold is None else gold.union(post)
    for s in (-1, 1):                                                  # the latches: a spring loop and its hook
        body = body.cut(box(min(s * 2.4, s * 3.2), max(s * 2.4, s * 3.2), -1.2, 1.2, 0.0, 5.0))
        loop = [(2.6, 0.0), (2.85, 0.0), (2.85, 3.2), (3.85, 4.1), (3.85, 4.75), (3.6, 4.95), (3.0, 5.05), (2.85, 5.3), (2.85, 6.9),
                (2.6, 6.9), (2.6, 4.8), (3.5, 4.7), (3.6, 4.6), (3.6, 4.2), (2.6, 3.3)]
        metal = metal.union(cq.Workplane("XZ").polyline([(s * x, z) for x, z in loop]).close().extrude(0.9, both=True))
    save("Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical", [(body, HOUSING), (metal, METAL), (gold, GOLD)])


def dlw32mh():
    core = box(-1.6, 1.6, -1.25, 1.25, 0.0, 2.3)
    caps = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = (1.15, 1.62) if sx > 0 else (-1.62, -1.15)
            c = box(x0, x1, sy * 0.5 - 0.3, sy * 0.5 + 0.3, 0.0, 0.6)
            caps = c if caps is None else caps.union(c)
    save("L_CMC_Murata_DLW32MH_3225", [(core, FERRITE), (caps, METAL)])


def micro_fit():
    # SD-43650-001: the housing from 0.98 behind the pins to 8.92 ahead of them, 4.37 high, the latch ramp 1.2 over it
    body = box(-3.325, 6.325, -0.98, 8.92, 0.5, 4.37).edges("|Z and >Y").chamfer(1.4).edges("|Y and >Z").fillet(0.35)
    body = body.union(box(-3.325, 6.325, 0.8, 7.3, 0.0, 0.6)).cut(box(-2.6, 5.6, -1.1, -0.5, 1.2, 3.7))
    metal = None
    for x in (0.0, 3.0):
        body = body.cut(box(x - 1.35, x + 1.35, 1.2, 9.0, 1.05, 3.85))   # one silo for each way
        c = box(x - 0.32, x + 0.32, 0.9, 7.4, 2.1, 2.74).union(box(x - 0.32, x + 0.32, -0.32, 0.32, -3.0, 2.7))
        metal = c if metal is None else metal.union(c)
    ramp = cq.Workplane("YZ").polyline([(5.3, 4.3), (6.0, 5.57), (6.75, 5.57), (8.4, 4.3)]).close().extrude(2.6).translate((0.2, 0, 0))
    peg = pin(1.5, 4.32, 2.6, -3.0, 0.5).faces("<Z").chamfer(0.8)
    save("Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal", [(body.union(ramp).union(peg), HOUSING), (metal, METAL)])


def r_1225():
    body = box(-1.1, 1.1, -3.2, 3.2, 0.05, 0.65)
    caps = box(-1.6, -1.1, -3.2, 3.2, 0.0, 0.62).union(box(1.1, 1.6, -3.2, 3.2, 0.0, 0.62))
    save("R_1225_3264Metric", [(body, FERRITE), (caps, METAL)])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    import sys
    for f in (hfm_quad, hfm_single, hmtd, mx150, pico_clasp, dlw32mh, gecko, micro_fit, r_1225):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
