#!/usr/bin/env python3
"""Parametric 3-D STEP models of the footprints Rev09 added that KiCad's library has no model for (G3, G6), for the renders and the case check.

Envelope models from the makers' drawings: the outline, the height, the pins and the parts that matter for
interference (housings over the board edge, flanges, blades). Fine detail (latches, coding ribs, contact
springs) is left out. Each model sits on its footprint's origin, KiCad's 3-D convention: STEP X = footprint
x, STEP Y = -footprint y (the board edge, at footprint -y, is at STEP +y), Z up from the board's top face.

  HFM_Rosenberger_AMS24D_Quad_RA     AMS24D-40MZ5-Y rev 500: 32.1 long; sealing flange 28.84 x 20.75 (trapezoid)
                                     11.6 to 13.0 behind the mating face, 3.0 below the board top
  HFM_Rosenberger_AMS24A_Single_RA   AMS24A-40MZ5-Y: 28 long; sealing flange 26 x 17.55 (trapezoid) 9.0 to
                                     10.2 behind the mating face, 2.5 below the board top
  HMTD_Rosenberger_E6S24A_RA         E6S24A-40MT5-Y: 23.5 long, axis 8.2 above the board, flange dia 20
  Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal
                                     SD-75900-002 / AS-75900-102: housing 7.0 x 4.2, blades at 4.5 above the
                                     board to 14.05 in front of the tails [E: housing height]
  Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical
                                     5013310000-SD sheet 1: 8.0 x 3.32 outline, 5.41 high, open top
  L_CMC_Murata_DLW32MH_3225          DLW32MH: 3.2 x 2.5, 2.3 high [E: height]
  Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical
                                     G125-MS1XX05L3P issue 9: shroud 6.30 x 5.8, 4.90 high, latches to 6.9 at
                                     7.70 across, open top with the two rows of pins
  Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal
                                     43650-0200: the footprint's fabrication outline, 9.65 x 9.90 [E: 6.2 high, as in
                                     check_case_g4.py]
  R_1225_3264Metric                  Ralec RLPL12 1225: 3.2 x 6.4, terminals on the long sides [E: 0.65 high]

Colours follow the render rules: dark housings (the HFM coding colour is chosen at ordering), satin tin metal,
never white.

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


def hfm_quad():
    # AMS24D-40MZ5-Y page 1, side and front views: mating face 32.1 ahead of the rear; the sealing flange, a
    # trapezoid 28.84 wide at the base and 20.75 high, 11.6 to 13.0 behind the mating face, its base 3.0 below
    # the board's top face; the mating head 11.6 long, 17.85 high, from 2.9 below the board top; a collar
    # (5.3 long) between the flange and the PCB body (12 long, 13.1 high). Widths of head, collar and body
    # and the flange's top width (14.7) are scaled from the views [E].
    mate = 21.4                                                    # STEP y of the mating face
    body = box(-7.0, 7.0, -11.0, mate - 18.3, 0.3, 13.1)           # over the board, the PCB part
    collar = box(-7.5, 7.5, mate - 18.3, mate - 13.0, 0.3, 15.8)
    flange = (cq.Workplane("XZ").polyline([(-14.42, -3.0), (14.42, -3.0), (7.35, 17.75), (-7.35, 17.75)]).close()
              .extrude(-1.4).translate((0, mate - 13.0, 0)))
    head = box(-9.6, 9.6, mate - 11.6, mate, -2.9, 14.95)
    for x in (-2.25, 2.25):
        for z in (4.5, 9.0):
            head = head.cut(cq.Workplane("XZ").center(x, z).circle(1.6).extrude(-8.0).translate((0, mate + 0.01, 0)))
    pins = metal_pins([(sx * 4.825, fy, 1.44, 2.4) for sx in (-1, 1) for fy in (0.0, 8.1)]
                      + [(sx * 2.25, fy, 0.4, 2.2) for sx in (-1, 1) for fy in (2.51, 6.51)])
    save("HFM_Rosenberger_AMS24D_Quad_RA", [(body.union(collar).union(flange).union(head), HOUSING), (pins, METAL)])


def hfm_single():
    # AMS24A-40MZ5-Y page 1: 28 long; the sealing flange, a trapezoid 26 wide at the base and 17.55 high, 9.0 to
    # 10.2 behind the mating face, its base 2.5 below the board's top face; the head 9.0 long and 13.6 high from
    # 0.5 below the board top; a collar (5.1 long) and the PCB body (11.5 long, 9.4 high). Widths and the
    # flange's top width (12) scaled from the views [E].
    mate = 21.0
    body = box(-4.5, 4.5, -7.0, mate - 16.5, 0.3, 9.7)
    collar = box(-6.0, 6.0, mate - 16.5, mate - 10.2, 0.3, 13.1)
    flange = (cq.Workplane("XZ").polyline([(-13.0, -2.5), (13.0, -2.5), (6.0, 15.05), (-6.0, 15.05)]).close()
              .extrude(-1.2).translate((0, mate - 10.2, 0)))
    head = box(-6.0, 6.0, mate - 9.0, mate, -0.5, 13.1)
    head = head.cut(cq.Workplane("XZ").center(0, 5.0).circle(2.0).extrude(-8.0).translate((0, mate + 0.01, 0)))
    pins = metal_pins([(sx * 2.575, fy, 1.44, 2.4) for sx in (-1, 1) for fy in (0.0, 5.5)]
                      + [(0.0, 2.51, 0.4, 2.2)])
    save("HFM_Rosenberger_AMS24A_Single_RA", [(body.union(collar).union(flange).union(head), HOUSING), (pins, METAL)])


def hmtd():
    edge, axis = 1.8, 8.2
    body = box(-4.6, 4.6, -8.5, edge, 0.3, 9.5)
    barrel = cq.Workplane("XZ").center(0, axis).circle(7.0).extrude(-(15.0 - edge)).translate((0, edge, 0))
    barrel = barrel.cut(cq.Workplane("XZ").center(0, axis).rect(5.0, 2.6).extrude(-8.0).translate((0, 15.01, 0)))
    flange = cq.Workplane("XZ").center(0, axis).circle(10.0).extrude(-1.2).translate((0, 4.7, 0))
    pins = metal_pins([(sx * 3.5, fy, 1.44, 2.4) for sx in (-1, 1) for fy in (0.0, 7.5)]
                      + [(sx * 1.0, 1.87, 0.4, 2.1) for sx in (-1, 1)])
    save("HMTD_Rosenberger_E6S24A_RA", [(body.union(barrel).union(flange), HOUSING), (pins, METAL)])


def mx150():
    body = box(-1.75, 5.25, -2.3, 1.9, 0.0, 6.5)
    blades = None
    for x in (0.0, 3.5):
        b = box(x - 0.32, x + 0.32, -0.32, 14.05, 4.18, 4.82)        # 0.64 square blade at 4.5 above the board
        t = pin(x, 0.0, 0.9, -3.0, 4.5)                               # tail into the hole
        b = b.union(t)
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
    body = box(-3.15, 3.15, -2.9, 2.9, 0.15, 4.9)
    body = body.cut(box(-2.45, 2.45, -1.6, 1.6, 1.2, 5.0))           # the mating cavity, open on top
    metal = None
    for n in range(3):
        x = -1.25 + 1.25 * n
        for sy in (-1, 1):
            tail = box(x - 0.2, x + 0.2, sy * 2.0, sy * 3.0, 0.0, 0.2) if sy > 0 else box(x - 0.2, x + 0.2, -3.0, -2.0, 0.0, 0.2)
            post = pin(x, sy * 0.625, 0.4, 1.2, 4.3)                   # contact posts in the cavity
            m = tail.union(post)
            metal = m if metal is None else metal.union(m)
    for sx in (-1, 1):                                                 # latches, tin
        x0, x1 = (3.15, 3.85) if sx > 0 else (-3.85, -3.15)
        metal = metal.union(box(x0, x1, -0.9, 0.9, 0.0, 6.9))
    save("Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical", [(body, HOUSING), (metal, METAL)])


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
    # Horizontal: the housing lies from 0.98 behind the pins to 8.92 ahead of them (STEP +y), over the 3.0 mm peg
    body = box(-3.325, 6.325, -0.98, 8.92, 0.0, 6.2)
    body = body.cut(box(-2.1, 5.1, 1.5, 9.0, 1.0, 5.2))               # the plug's cavity, open at the mating face
    body = body.union(box(-0.2, 3.2, 5.9, 8.6, 6.2, 6.7))             # latch ramp on the top face
    metal = metal_pins([(0.0, 0.0, 0.9, 3.0), (3.0, 0.0, 0.9, 3.0)])
    for x in (0.0, 3.0):
        metal = metal.union(box(x - 0.32, x + 0.32, 1.0, 7.6, 2.78, 3.42))     # contacts in the cavity
    peg = pin(1.5, 4.32, 2.7, -2.0, 0.5)
    save("Molex_Micro-Fit_3.0_43650-0200_1x02_P3.00mm_Horizontal", [(body.union(peg), HOUSING), (metal, METAL)])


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
