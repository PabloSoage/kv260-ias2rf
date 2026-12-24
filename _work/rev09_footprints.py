#!/usr/bin/env python3
"""
Rev09 G3 footprints (4 Dec 2026), written to footprints/kv260-ias2rf.pretty. All in the same frame: the
connector's front row of shield holes on y = 0, the board edge towards -y, the mating face beyond it.

  HFM_Rosenberger_AMS24D_Quad_RA     Rosenberger HFM (High-speed FAKRA Mini) right-angle quad plug, waterproof,
                                     AMS24D-40MZ5-x. PCB layout MB_885 rev 300 (2023): shield holes 1.75 mm on
                                     9.65 x 8.1 mm, signal holes 0.7 mm on 4.5 mm in two rows 2.51 and 6.51 mm
                                     behind the front shield row, three solder areas, four keep-outs, board edge
                                     3.0 mm (-0.2) in front of the front row. Annular pads 2.15 / 1.2 mm as MB_827.
                                     Port to pin: rear row ports 1 and 4, front row 2 and 3, port 1 on the left seen
                                     from the mating side (data sheet face view) [E, to confirm on a sample].
  HFM_Rosenberger_AMS24A_Single_RA   the single version AMS24A-40MZ5-x, PCB layout MB_827: shield holes 1.75 mm on
                                     5.15 x 5.5 mm, signal 0.7 mm 2.51 mm behind, edge 2.3 mm in front.
  HMTD_Rosenberger_E6S24A_RA         H-MTD right-angle single plug, waterproof, E6S24A-40MT5-x, from the data sheet
                                     drawing: shield legs 1.44 mm on 7 x 7.5 mm, signal pins 0.4 mm on 2 mm, 1.87 mm
                                     behind the front legs. Its PCB layout MB_780 is not published; holes 1.75 / 0.7 mm
                                     and pads as MB_885 for the same pin diameters [E]. Board edge 1.8 mm in front of
                                     the front legs, inside the 20 mm round flange [E].
  Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical
                                     Molex Pico-Clasp 1.0 mm wire-to-board header, vertical SMT, 6 ways (inner
                                     positive lock from 6 ways up), drawing 5013310000-SD rev A sheet 3: terminal pads
                                     0.6 x 1.55 on 1.0 mm, fitting nails 1.2 x 1.8 with their inner edge 0.7 mm from
                                     the outer terminal pad, body 8.0 x 4.2 mm. The drawing's no-pattern area under
                                     the body (sheet 3's restricted area: outline 8.0 wide less the nail-pad boxes) is
                                     an F.Cu rule area, no tracks, vias, pads or pour [E]. Terminal pads on +y,
                                     pin 1 at -x (the drawing turned 180 degrees). Kept in the library; no longer
                                     on the board (J1503 is the Gecko since 4 Dec: the gold Pico-Clasp is rated 85 C).
  Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical
                                     Harwin Gecko latched male, vertical SMT, 6 ways (3 + 3), drawing G125-MS1XX05L3P
                                     issue 9 sheet 4: contact pads 0.70 x 2.50 on 1.25 mm, the two rows 1.20 mm apart
                                     inside (6.20 outside), latch pads 1.50 x 1.85 with 5.00 mm between their inner
                                     edges (DIM E), body 7.70 over the latches x 6.3 mm, 6.9 mm high. Contact numbering
                                     from C125XX appendix 1: 1 to 3 in the row on the contact-1 ident (polarisation)
                                     side, 4 to 6 facing them, 1 opposite 4. The drawing shows no restricted area
                                     under the body. Latch pads "MP" (tin, to ground).
  Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal
                                     Molex MX150 right-angle unshrouded header, 2 ways, matte tin (75900-0421),
                                     drawing SD-75900-002 rev G: tails on 3.5 mm, holes 1.35 +-0.05 (pads 2.4 mm),
                                     the row 2.3 mm from the housing's rear edge, housing 7.0 x 4.2 mm, blades
                                     12.15 mm past its front face. Blades towards -y. The courtyard covers the housing
                                     and the blades; the mated receptacle (harness to the wall's sealed bulkhead) is
                                     longer [E].
  L_CMC_Murata_DLW32MH_3225          Murata DLW32MH (3.2 x 2.5 mm) land pattern, spec JEFL243C_9125E-01 section 11.1:
                                     a 2.0, b 4.1, c 0.4, d 1.6 mm; pins 1 and 2 top, 4 and 3 bottom.

Usage:  py _work/rev09_footprints.py [NAME ...]      (only those footprints; all when none)
"""
import os, sys, uuid
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "footprints", "kv260-ias2rf.pretty")
U = lambda: str(uuid.uuid4())


def head(name, desc, smd=False):
    return [f'(footprint "{name}"', '\t(version 20241229)', '\t(generator "pcbnew")', '\t(generator_version "9.0")',
            '\t(layer "F.Cu")', f'\t(descr "{desc}")', f'\t(attr {"smd" if smd else "through_hole"})',
            f'\t(property "Reference" "REF**" (at 0 -4 0) (layer "F.SilkS") (uuid "{U()}") (effects (font (size 1 1) (thickness 0.15))))',
            f'\t(property "Value" "{name}" (at 0 12 0) (layer "F.Fab") (uuid "{U()}") (effects (font (size 1 1) (thickness 0.15))))']


def tht(num, x, y, drill, dia):
    return (f'\t(pad "{num}" thru_hole circle (at {x:.3f} {y:.3f}) (size {dia} {dia}) (drill {drill}) '
            f'(layers "*.Cu" "*.Mask") (remove_unused_layers no) (uuid "{U()}"))')


def smd(num, x0, y0, x1, y1, paste=True):
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0), abs(y1 - y0)
    lay = '"F.Cu" "F.Mask" "F.Paste"' if paste else '"F.Cu" "F.Mask"'
    return f'\t(pad "{num}" smd rect (at {cx:.3f} {cy:.3f}) (size {w:.3f} {h:.3f}) (layers {lay}) (uuid "{U()}"))'


def rect(layer, x0, y0, x1, y1, w=0.1):
    return (f'\t(fp_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {w}) (type solid)) '
            f'(fill no) (layer "{layer}") (uuid "{U()}"))')


def line(layer, x0, y0, x1, y1, w=0.12):
    return (f'\t(fp_line (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) (stroke (width {w}) (type dash)) '
            f'(layer "{layer}") (uuid "{U()}"))')


def keepout(x0, y0, x1, y1):
    return (f'\t(zone (net 0) (net_name "") (layers "F.Cu") (uuid "{U()}") (hatch edge 0.5) (connect_pads (clearance 0))'
            f' (min_thickness 0.25) (filled_areas_thickness no) (keepout (tracks not_allowed) (vias not_allowed)'
            f' (pads allowed) (copperpour not_allowed) (footprints allowed)) (placement (enabled no) (sheetname ""))'
            f' (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts (xy {x0} {y0}) (xy {x1} {y0})'
            f' (xy {x1} {y1}) (xy {x0} {y1}))))')


# 3-D models from _work/mech/rev09_models.py (drawn from the makers' drawings)
MODELS = {"HFM_Rosenberger_AMS24D_Quad_RA", "HFM_Rosenberger_AMS24A_Single_RA", "HMTD_Rosenberger_E6S24A_RA",
          "Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal", "Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical",
          "L_CMC_Murata_DLW32MH_3225", "Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical"}


def model(name):
    name += "_F" if "AMS24D" in name else ""         # the quads have one model per coding colour; J902 and J903 set theirs
    return (f'\t(model "${{KIPRJMOD}}/mech/models3d/{name}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) '
            f'(rotate (xyz 0 0 0)))')


ONLY = sys.argv[1:]          # names to write; all when empty (each write renews the uuids)


def write(name, lines):
    if ONLY and name not in ONLY:
        return
    if name in MODELS:
        lines = lines + [model(name)]
    open(os.path.join(LIB, name + ".kicad_mod"), "w", encoding="utf-8", newline="\n").write("\n".join(lines + [")"]) + "\n")
    print("written", name)


# ---- HFM quad, MB_885 (mirrored in y from the drawing: edge to -y)
SH, SG = (1.75, 2.15), (0.7, 1.2)
L = head("HFM_Rosenberger_AMS24D_Quad_RA",
         "Rosenberger HFM right-angle quad plug, waterproof, AMS24D-40MZ5-x; PCB layout MB_885 rev 300")
# shield pads numbered per port (S1 to S4) so each unit of the symbol has its own shield pin; all go to GND
for num, x, y in (("S1", 4.825, 8.1), ("S2", 4.825, 0), ("S3", -4.825, 0), ("S4", -4.825, 8.1)):
    L.append(tht(num, x, y, *SH))
for num, x, y in (("1", 2.25, 6.51), ("4", -2.25, 6.51), ("2", 2.25, 2.51), ("3", -2.25, 2.51)):
    L.append(tht(num, x, y, *SG))
for s in (-1, 1):                                    # the two crosses
    L.append(smd("S2" if s > 0 else "S3", s * 3.78, 1.89, s * 5.22, 6.18))
    L.append(smd("S2" if s > 0 else "S3", s * 2.55, 4.04, s * 6.60, 5.16))
L.append(smd("S1", -0.72, -0.54, 0.72, 10.45))       # the centre T
L.append(smd("S1", -1.95, 4.04, 1.95, 5.16))
L.append(smd("S1", -2.925, -0.54, 2.925, 0.90))
for s in (-1, 1):                                    # keep-outs: no solder, no routing
    L.append(keepout(s * 5.15, 9.30, s * 6.65, 10.45))
    L.append(keepout(s * 3.78, -2.35, s * 6.65, -1.20))
# courtyard: the part on the board (the 28.84 mm coding housing is past the edge, drawn on Dwgs.User only)
L += [line("Dwgs.User", -14.42, -3.0, 14.42, -3.0), rect("Dwgs.User", -14.42, -12.0, 14.42, -3.0),
      rect("F.Fab", -7.0, -3.0, 7.0, 11.0), rect("F.CrtYd", -7.25, -3.25, 7.25, 11.25, 0.05),
      rect("F.SilkS", -7.0, -0.9, 7.0, 11.0, 0.12)]
write("HFM_Rosenberger_AMS24D_Quad_RA", L)

# ---- HFM single, MB_827 (already edge to -y)
L = head("HFM_Rosenberger_AMS24A_Single_RA",
         "Rosenberger HFM right-angle single plug, waterproof, AMS24A-40MZ5-x; PCB layout MB_827")
for x in (-2.575, 2.575):                           # shield = pin 2, as the Conn_Coaxial symbol
    for y in (0, 5.5):
        L.append(tht("2", x, y, *SH))
L.append(tht("1", 0, 2.51, *SG))
L.append(smd("2", -1.775, -2.1, 1.775, 0.8))            # MB_827 runs it to the edge: 0.2 mm back (local edge rule in KV260-IAS2RF.kicad_dru) [E]
for s in (-1, 1):
    L.append(smd("2", s * 1.5, 0, s * 2.92, 5.5))
    L.append(smd("2", s * 2.95, 6.75, s * 4.35, 9.3))
L += [line("Dwgs.User", -6.0, -2.3, 6.0, -2.3), rect("F.Fab", -6.0, -2.3, 6.0, 9.5),
      rect("F.CrtYd", -6.25, -2.55, 6.25, 9.75, 0.05)]
write("HFM_Rosenberger_AMS24A_Single_RA", L)

# ---- H-MTD single, data sheet drawing
L = head("HMTD_Rosenberger_E6S24A_RA",
         "Rosenberger H-MTD right-angle single plug, waterproof, E6S24A-40MT5-x; holes as MB_885 for the same pins [E]")
for x in (-3.5, 3.5):
    for y in (0, 7.5):
        L.append(tht("SH", x, y, *SH))
L.append(tht("1", 1.0, 1.87, *SG))
L.append(tht("2", -1.0, 1.87, *SG))
L += [line("Dwgs.User", -10.0, -1.8, 10.0, -1.8), rect("F.Fab", -10.0, -1.8, 10.0, 9.0),
      rect("F.CrtYd", -10.25, -2.05, 10.25, 9.25, 0.05)]
write("HMTD_Rosenberger_E6S24A_RA", L)

# ---- Murata DLW32MH
L = head("L_CMC_Murata_DLW32MH_3225", "Murata DLW32MH common-mode choke 3.2 x 2.5 mm, land per JEFL243C_9125E-01 11.1", smd=True)
for num, x, y in (("1", -1.525, -0.5), ("2", 1.525, -0.5), ("4", -1.525, 0.5), ("3", 1.525, 0.5)):
    L.append(smd(num, x - 0.525, y - 0.3, x + 0.525, y + 0.3))
L += [rect("F.Fab", -1.6, -1.25, 1.6, 1.25), rect("F.CrtYd", -2.3, -1.5, 2.3, 1.5, 0.05)]
write("L_CMC_Murata_DLW32MH_3225", L)


# ---- Molex MX150 75900-0421 (SD-75900-002 rev G): 2 ways on 3.5 mm, blades towards -y
L = head("Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal",
         "Molex MX150 right-angle unshrouded header, 2 ways, 3.5 mm, 75900-0421; drawing SD-75900-002 rev G")
L += [tht("1", 0, 0, 1.35, 2.4).replace("circle", "rect"), tht("2", 3.5, 0, 1.35, 2.4)]
L += [rect("F.Fab", -1.75, -1.9, 5.25, 2.3)]
L += [rect("F.Fab", x - 0.375, -14.05, x + 0.375, -1.9) for x in (0, 3.5)]
L += [rect("F.CrtYd", -2.0, -14.3, 5.5, 2.55, 0.05), rect("F.SilkS", -1.87, -2.02, 5.37, 2.42, 0.12)]
write("Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal", L)

# ---- Molex Pico-Clasp 501331-0607 (5013310000-SD rev A, sheet 3), drawing turned 180 degrees: pads on +y
def rule_area(pts):
    """F.Cu rule area: no tracks, vias, pads or pour inside the outline pts."""
    xy = " ".join(f"(xy {x} {y})" for x, y in pts)
    return (f'	(zone (net 0) (net_name "") (layers "F.Cu") (uuid "{U()}") (hatch edge 0.5) (connect_pads (clearance 0))'
            f' (min_thickness 0.25) (filled_areas_thickness no) (keepout (tracks not_allowed) (vias not_allowed)'
            f' (pads not_allowed) (copperpour not_allowed) (footprints allowed)) (placement (enabled no) (sheetname ""))'
            f' (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) (polygon (pts {xy})))')


# sheet 3's restricted area ("layout or solder paste restricted area, no PCB components allowed"): the part outline
# (A = 8.0 wide, from the nails' outer ends to the terminal pads' inner ends) less the two nail-pad boxes; the terminal
# pads stand outside it [E, until the gold-plated part's drawing confirms it]
PICO_RA = [(-4.0, 0.95), (4.0, 0.95), (4.0, 0.335), (3.0, 0.335), (3.0, -1.665), (-3.0, -1.665), (-3.0, 0.335),
           (-4.0, 0.335)]


L = head("Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical",
         "Molex Pico-Clasp 501331-0607, 1.0 mm, 6 ways, vertical SMT, inner positive lock; drawing 5013310000-SD rev A",
         smd=True)
for n in range(1, 7):
    x = -2.5 + (n - 1)
    L.append(smd(str(n), x - 0.3, 1.765 - 0.775, x + 0.3, 1.765 + 0.775))
for sx in (-1, 1):
    L.append(smd("MP", sx * 3.8 - 0.6, -0.765 - 0.9, sx * 3.8 + 0.6, -0.765 + 0.9))
L += [rule_area(PICO_RA),
      rect("F.Fab", -4.0, -1.66, 4.0, 1.66), rect("F.Fab", -2.25, -2.93, 2.25, -1.66),
      rect("F.CrtYd", -4.65, -3.2, 4.65, 2.8, 0.05)]
write("Molex_PicoClasp_501331-0607_1x06_P1.00mm_Vertical", L)

# ---- Harwin Gecko G125-MS10605L3P (drawing G125-MS1XX05L3P issue 9): contact 1 row on +y, contact 1 at -x
L = head("Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical",
         "Harwin Gecko latched male, vertical SMT, 2 x 3, 1.25 mm, G125-MS10605L3P; drawing G125-MS1XX05L3P issue 9",
         smd=True)
for n in range(1, 4):
    x = -1.25 + 1.25 * (n - 1)
    L.append(smd(str(n), x - 0.35, 0.6, x + 0.35, 3.1))
    L.append(smd(str(n + 3), x - 0.35, -3.1, x + 0.35, -0.6))
for sx in (-1, 1):
    L.append(smd("MP", sx * 2.5, -0.925, sx * 4.0, 0.925))
L += [rect("F.Fab", -3.85, -3.15, 3.85, 3.15), line("F.Fab", -1.6, 3.15, -0.9, 2.6, 0.1),
      rect("F.CrtYd", -4.25, -3.4, 4.25, 3.4, 0.05)]
L += [line("F.SilkS", -3.3, sy * 3.27, 3.3, sy * 3.27).replace("dash", "solid") for sy in (-1, 1)]   # clear of the latch pads
L += [line("F.SilkS", sx * 3.3, sy * 1.2, sx * 3.3, sy * 3.27).replace("dash", "solid") for sx in (-1, 1) for sy in (-1, 1)]
write("Harwin_Gecko_G125-MS10605L3P_2x03_P1.25mm_Vertical", L)

# ---- Hirose U.FL-R-SMT-1: the stock footprint opens the mask between the centre pad and the ground pads (Hirose's
# layout), which KiCad flags as a bridge between nets; the project copy carries the footprint's permission for it
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toolpaths import stock_footprints                             # noqa: E402
UFL = "U.FL_Hirose_U.FL-R-SMT-1_Vertical"
t = open(os.path.join(stock_footprints(), "Connector_Coaxial.pretty", UFL + ".kicad_mod"), encoding="utf-8").read()
assert t.count("(attr smd)") == 1
if not ONLY or UFL in ONLY:
    open(os.path.join(LIB, UFL + ".kicad_mod"), "w", encoding="utf-8", newline="\n").write(
        t.replace("\r", "").replace("(attr smd)", "(attr smd allow_soldermask_bridges)"))
    print("written", UFL)
