"""Rev09 G4: the sealed metal enclosure, concept model (docs/ENCLOSURE_G4.md).

    blender -b _work/mech/cache/assembly.blend --python _work/mech/build_case_g4.py -- [--stl mech]

Needs assembly.blend from build_mount.py with the Rev09 board (board.glb exported from the Rev09 board).
Writes _work/mech/cache/case_g4.blend (for check_case_g4.py and the renders) and, with --stl DIR,
case_g4_tray.stl, case_g4_lid.stl and case_panel_*.stl. Frame and units as build_mount.py: mm, Z = 0 on the
KV260 carrier's top face, KiCad (x, y) -> (107.247 - y, 198.004 - x).

Construction (ECU style, aluminium):
  * a deep machined or cast tray that carries both boards on posts, its walls up to the joint at Z_J;
  * a flat lid with outside fins, inside pedestals onto the adapter's hot parts (gap pads) and bosses for a
    future K26 cooling bracket; a cure-in-place silicone gasket on its rim, M4 screws in bosses outside;
  * the board-edge connectors (three HFM quads, the HFM single J961, the H-MTD J1201) seal with their flanges
    on removable connector panels with closed windows, fitted from outside after the boards are in;
  * everything else passes the wall through sealed parts: a cable gland for the 12 V pigtail, two sealed
    USB 3.0 feed-throughs, a DisplayPort feed-through, an M12 17-pin receptacle for the ADAR link, a sealed
    6-way flange receptacle for the GPS and vehicle CAN harness from J1503, a membrane vent.
Dimensions marked [E] are estimates to confirm against the makers' drawings before machining.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
D = os.path.join(ROOT, "_work", "mech", "cache")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MM = 0.001
sc = bpy.context.scene

# ---- heights ------------------------------------------------------------------------------------------
Z_BOT, Z_FLOOR = -11.0, -8.0       # 3 mm floor
CARRIER_BOT, ADAPTER_BOT, ADAPTER_TOP = -1.59, 0.8, 2.4
Z_J = 21.5                         # the joint: above every board-edge housing (HFM 20.2, H-MTD 18.7)
Z_TOP_IN = 32.75                   # 4 mm over the KV260's fan (28.75)
Z_TOP = 36.25                      # 3.5 mm lid plate
FIN_H, FIN_T, FIN_P = 10.0, 2.0, 8.0     # outside fins [E] (F5 sizes them)
WALL = 4.0                         # also the joint face, under the lid's cure-in-place gasket [E]

# ---- the cavity, an orthogonal outline (CCW) --------------------------------------------------------------
# West: the HFM quads' sealing flanges, 11.5 to 13.1 mm behind the mating face, which is 21.8 ahead of the front
# pins (AMS24D-40MZ5-Y page 1): X -126.3 in the assembly -> inner face X -114.8.  East: 1 mm past the KV260 (130).  Front: 1 mm past the
# KV260's front parts (-11.57).  Nose: the H-MTD J1201, its panel flange (dia 20, Y -31.2 to -33.15) on the
# inside of the nose wall.  Back: the rear harness space, Y 111.5 (the KV260's rear I/O face) to 140, for right-angle
# USB 3.0 plugs on the KV260, the sealed USB feed-throughs' inner plugs, a right-angle barrel plug on J12,
# J1001's MX150 receptacle, J1004's Micro-Fit receptacle and the cable bends [E].  J961, the HFM single on the
# adapter's back edge, has its flange 9.0 to 10.2 mm behind the mating face (AMS24A-40MZ5-Y page 1), the mating
# face at Y 125.5 -> flange face Y 116.5: the back wall dips to it in a notch 22 mm wide, open to the outside,
# where its cable plug goes.
X0, X1, Y0, YB = -114.8, 131.0, -12.5, 140.0
NX0, NX1, NY0 = -34.0, -4.0, -33.15
YM, WX1, EX0 = 116.5, -32.5, -1.5          # notch: seal face, west and east inner faces of its side walls
P = [(X0, Y0), (NX0, Y0), (NX0, NY0), (NX1, NY0), (NX1, Y0), (X1, Y0), (X1, YB), (EX0, YB), (EX0, YM),
     (WX1, YM), (WX1, YB), (X0, YB)]
NOTCH_EDGES = (7, 8, 9)
X_HFM_SEAL = X0


def k2m(x, y):
    return (107.247 - y, 198.004 - x)


# ---- clean the open mount out of the assembly, keep the boards ----------------------------------------
KEEP = ("ADAPTER", "KV260_STARTERKIT_ASM_2_ASM_3_ASM")
for o in [o for o in bpy.data.objects if o.parent is None and o.name not in KEEP]:
    st = [o]
    while st:
        c = st.pop()
        st += list(c.children)
        bpy.data.objects.remove(c, do_unlink=True)


def mat(name, rgb, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


ALU = mat("aluminium, bead blasted", (0.62, 0.63, 0.65), 0.45, 1.0)
DARK = mat("connector housings", (0.10, 0.10, 0.11), 0.6)
PAD = mat("gap pads", (0.55, 0.22, 0.06), 0.7)
STEEL = mat("stainless", (0.75, 0.75, 0.77), 0.28, 1.0)
ENV = mat("envelopes", (0.15, 0.30, 0.55), 0.6)


# ---- geometry helpers -------------------------------------------------------------------------------------
def _obj(name, bm, m):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def box(name, x0, x1, y0, y1, z0, z1, m=ALU):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0),
                       (z0 + z1) / 2 + v.co.z * (z1 - z0))) * MM
    return _obj(name, bm, m)


def cyl(name, c, axis, r, a0, a1, m=ALU, n=48):
    """Cylinder of radius r along axis 'x', 'y' or 'z' from a0 to a1, centred on c (the other two coordinates)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r * MM, radius2=r * MM, depth=(a1 - a0) * MM)
    mid = (a0 + a1) / 2
    for v in bm.verts:
        p = v.co / MM
        if axis == "z":
            v.co = Vector((c[0] + p.x, c[1] + p.y, mid + p.z)) * MM
        elif axis == "y":
            v.co = Vector((c[0] + p.x, mid - p.z, c[1] + p.y)) * MM
        else:
            v.co = Vector((mid + p.z, c[0] + p.x, c[1] + p.y)) * MM
    return _obj(name, bm, m)


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    return o


def boolean(t, tool, op, solver="MANIFOLD"):
    md = t.modifiers.new("b", "BOOLEAN")
    md.operation = op
    md.solver = solver                     # Blender 4.5+: robust on these coplanar unions (EXACT lost faces)
    md.object = tool
    md.use_self = True
    bpy.context.view_layer.objects.active = t
    bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.data.objects.remove(tool, do_unlink=True)
    if os.environ.get("G4_DEBUG"):
        bm = bmesh.new()
        bm.from_mesh(t.data)
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        bm.free()
        print(f"  {t.name} {op} -> {volume(t):.1f} cm3, non-manifold edges {nm}")


def volume(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    v = bm.calc_volume() / MM ** 3 / 1000.0
    bm.free()
    return v


def cut(t, tools, solver="MANIFOLD"):
    if tools:
        boolean(t, join(tools, "cutters") if len(tools) > 1 else tools[0], "DIFFERENCE", solver)


def union(t, tools):
    if tools:
        boolean(t, join(tools, "adds") if len(tools) > 1 else tools[0], "UNION")


def offset(pts, d):
    """Offset an orthogonal CCW polygon outwards by d (inwards for d < 0)."""
    n, out = len(pts), []
    nrm = []
    for i in range(n):
        e = (Vector(pts[(i + 1) % n]) - Vector(pts[i])).normalized()
        nrm.append(Vector((e.y, -e.x)))
    for i in range(n):
        v = Vector(pts[i]) + (nrm[i - 1] + nrm[i]) * d
        out.append((v.x, v.y))
    return out


def prism(name, pts, z0, z1, m=ALU):
    bm = bmesh.new()
    lo = [bm.verts.new((x * MM, y * MM, z0 * MM)) for x, y in pts]
    hi = [bm.verts.new((x * MM, y * MM, z1 * MM)) for x, y in pts]
    n = len(pts)
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="EAR_CLIP")
    return _obj(name, bm, m)


def plan(d, z0, z1, name):
    return prism(name, offset(P, d), z0, z1)


def bbox(root_name, prefix=None):
    """World bounding box (mm) of an object tree, or of the first child group whose name starts with prefix."""
    root = bpy.data.objects[root_name]
    st = [root]
    if prefix:
        st = [c for c in root.children_recursive if c.name.split(".")[0] == prefix][:1]
        if not st:
            return None
    vs = []
    while st:
        c = st.pop()
        st += list(c.children)
        if c.type == "MESH" and not c.hide_render:
            vs += [c.matrix_world @ Vector(b) / MM for b in c.bound_box]
    if not vs:
        return None
    return [min(v[i] for v in vs) for i in range(3)] + [max(v[i] for v in vs) for i in range(3)]


def part(ref):
    """The adapter's part ref -> world bbox, from its component group."""
    ad = bpy.data.objects["ADAPTER"]
    for g in ad.children[0].children:
        if g.name.split(".")[0] == ref or g.name.split("_")[0] == ref:
            return bbox(g.name)
    return None


def kvpart(ref):
    return bbox("KV260_STARTERKIT_ASM_2_ASM_3_ASM", ref)


# ---- the tray ---------------------------------------------------------------------------------------------
def perimeter_points(d, pitch=60.0, skip=NOTCH_EDGES):
    poly = offset(P, d)
    pts = []
    for i in range(len(poly)):
        if i in skip:
            continue
        a, b = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)])
        n = max(1, math.ceil((b - a).length / pitch))
        pts += [a + (b - a) * k / n for k in range(n)]
    return [(p.x, p.y) for p in pts if not (WX1 - 12 < p.x < EX0 + 12 and p.y > YM)]


# screws: M4 in bosses on the outside of the wall, outside the gasket; blind threads [E]. On the west wall
# they stay clear of the connector panel (the lid's two M3 into the panel's top take its share)
SCREWS = [p for p in perimeter_points(WALL + 4.0) if not (p[0] < X0 and -20.0 < p[1] < 140.0)]
SCREWS += [(X0 - WALL - 4.0, 120.0)]
# the back wall east of the notch: between its feed-throughs, not in front of them
SCREWS = [p for p in SCREWS if not (p[1] > YB and EX0 < p[0] < X1)] + [(x, YB + WALL + 4.0) for x in (30.0, 70.0, 110.0)]
# vehicle mounting: four ears on the long sides at the floor, M6 through elastomer isolators [E]
# 14 mm bosses, except the one over the ADAR receptacle in the back wall: 7 mm, 6 mm of M4 thread [E]
BOSS = [7.0 if p[1] > YB and -80.0 < p[0] < -60.0 else 14.0 for p in SCREWS]
EARS = [(-90.0, Y0 - WALL, -1), (110.0, Y0 - WALL, -1), (-90.0, YB + WALL, 1), (110.0, YB + WALL, 1)]
tray = plan(WALL, Z_BOT, Z_J, "g4_tray")
union(tray, [cyl(f"boss{i}", p, "z", 5.0, Z_J - BOSS[i], Z_J) for i, p in enumerate(SCREWS)]
      + [box(f"ear{i}", x - 12, x + 12, *sorted((y - s, y + s * 22)), Z_BOT, Z_BOT + 6) for i, (x, y, s) in enumerate(EARS)])
cut(tray, [plan(0.0, Z_FLOOR, Z_J + 1, "cavity")], "EXACT")         # MANIFOLD tilts faces of these two hollows
# the joint: the lid's cure-in-place silicone gasket (CIPG, about 2.0 x 1.2 mm, 25 to 40 % compression, the
# screw bosses as compression limiters) [E] lands on the walls' 4 mm top face; no groove, so no wider flange

# posts: the carrier's four corners and the adapter's H3-H5, M3 into the tray [E: threaded or inserts]
CARRIER_HOLES = [(-5, -5), (-5, 104), (125, -5), (125, 104)]
ADAPTER_SUP = [k2m(93.0, 209.75), k2m(148.5, 192.5), k2m(204.0, 209.75)]
posts = [cyl(f"pc{i}", p, "z", 4.5, Z_FLOOR - 0.5, CARRIER_BOT) for i, p in enumerate(CARRIER_HOLES)]
posts += [cyl(f"pa{i}", p, "z", 4.0, Z_FLOOR - 0.5, ADAPTER_BOT) for i, p in enumerate(ADAPTER_SUP)]
union(tray, posts)
cut(tray, [cyl(f"ph{i}", p, "z", 1.25, Z_FLOOR, 5) for i, p in enumerate(CARRIER_HOLES + ADAPTER_SUP)])

# ---- the board-edge connectors: removable connector panels with closed windows ---------------------------------
# The HFM and H-MTD housings seal with their own flanges on a flat face round a closed cut-out. A U-slot open to
# the joint cannot give that: the HFM flange narrows above mid-height (AMS24D front view), so the slot's sides
# there would be outside the flange's seal. So the tray has an opening open to the joint at each place, the
# boards drop in, and a panel slides on from outside over the heads until its inside face meets the flanges.
# Each panel fills its opening (wall thickness), has a 2 mm lip outside on a die-cut gasket against the
# tray's outer face, M3 screws through the lip [E], and its top in the joint plane under the lid's gasket;
# two or one M3 from the lid into each panel's top. Windows: the head + 0.3 mm round [E].
PANELS, OPENINGS, LID_PANEL_SCREWS = [], [], []


def panel(name, axis, plane, sign, lo, hi, zlo, windows, lip=6.0):
    """A panel in the wall whose inside face is plane (X for 'x', Y for 'y'), outside towards sign: the plate
    fills [lo, hi] x [zlo, Z_J] in the wall, the lip (2 mm) lies on the wall's outside face, 'lip' wider."""
    if axis == "x":
        a0, a1 = sorted((plane, plane + sign * WALL))
        l0, l1 = sorted((plane + sign * WALL, plane + sign * (WALL + 2.0)))
        plate = box(name, a0, a1, lo, hi, zlo, Z_J)
        lipb = box(name + "_lip", l0, l1, lo - lip, hi + lip, zlo - lip, Z_J) if lip else None
        OPENINGS.append(box(name + "_op", min(a0, l0) - 1, max(a1, l1) + 0.01 if sign > 0 else a1 + 0.01, lo, hi, zlo, Z_J + 1))
    else:
        a0, a1 = sorted((plane, plane + sign * WALL))
        l0, l1 = sorted((plane + sign * WALL, plane + sign * (WALL + 2.0)))
        plate = box(name, lo, hi, a0, a1, zlo, Z_J)
        lipb = box(name + "_lip", lo - lip, hi + lip, l0, l1, zlo - lip, Z_J) if lip else None
        ext = 1.0 if lip else 0.01                    # an edge-sealed panel's opening is exactly the wall
        OPENINGS.append(box(name + "_op", lo, hi, a0 - 0.01 if sign > 0 else a0 - ext, a1 + ext if sign > 0 else a1 + 0.01, zlo, Z_J + 1))
    if lipb:
        union(plate, [lipb])
    for w in windows:                             # one by one: overlapping cutters joined in one tool cut nothing
        v = volume(plate)
        cut(plate, [w])
        assert volume(plate) < v - 1e-3, f"{name}: a window cut nothing"
    plate.name = name
    PANELS.append(plate)
    return plate


# west: the three HFM quads. The window follows the head: the shell 17.7 wide from 1.95 below to 15.65 over the
# board top, its side ribs to 19.6 wide, the latch guides and ramp to 17.15 and the foot to 3.0 below. The flange
# (3.0 below to 17.75) then overlaps the panel by 0.3 mm over the ramp and by nothing under the foot: its seal
# cannot be this face all the way round (docs/ENCLOSURE_G4.md, open items)
quads = []
for ref in ("J903", "J902", "J901"):
    b = part(ref)
    quads.append((ref, (b[1] + b[4]) / 2))
G = 0.3                                                        # clearance round each head [E]


def rounded(name, yc, hw, z0, z1, r):
    """A rounded-rectangle cutter along X through the west panel; z over the board's top face."""
    pts = [(yc + sy * (hw - r) + r * math.cos(math.radians(a)), (z0 + z1) / 2 + sz * ((z1 - z0) / 2 - r) + r * math.sin(math.radians(a)))
           for sy, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in range(a0, a0 + 91, 10)]
    bm = bmesh.new()
    va, vb = ([bm.verts.new((x * MM, y * MM, (ADAPTER_TOP + z) * MM)) for y, z in pts] for x in (X0 - WALL - 3, X0 + 1))
    bm.faces.new(va)
    bm.faces.new(list(reversed(vb)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((va[j], va[i], vb[i], vb[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return _obj(name, bm, ALU)


win = []
for r, yc in quads:
    win.append(rounded(f"w_{r}", yc, 9.35 + G, -1.95 - G, 15.65 + G, 5.0))
    for k, (y0, y1, z0, z1) in enumerate(((-9.8, 9.8, 4.95, 8.75), (-4.05, 4.05, 10.0, 17.15), (-0.7, 0.7, -3.0, 0.0))):
        win.append(box(f"w_{r}_{k}", X0 - WALL - 3, X0 + 1, yc + y0 - G, yc + y1 + G, ADAPTER_TOP + z0 - G, ADAPTER_TOP + z1 + G))
wy0, wy1 = quads[0][1] - 14.42 - 2.0, quads[-1][1] + 14.42 + 2.0      # the flanges' base (28.84) inside it
panel("g4_panel_west", "x", X0, -1, wy0, wy1, ADAPTER_TOP - 3.3 - 4.0, win)
LID_PANEL_SCREWS += [(X0 - 3.0, (quads[i][1] + quads[i + 1][1]) / 2) for i in range(2)]
print("west panel Y", round(wy0, 1), "to", round(wy1, 1), "windows at", [round(yc, 1) for _, yc in quads])

# J961 on the notch's front wall (head 10.6 wide, 13.7 high from 0.5 below the board top). The opening takes
# the whole flange (26 at the base); the notch outside (21 wide) leaves no room for a lip, so this panel seals
# on its edges, a cord in a groove round them pressed into the opening's sides [E], screwed from the lid
b = part("J961")
xc961 = (b[0] + b[3]) / 2
win = [box("w_J961", xc961 - 5.6, xc961 + 5.6, YM - 1, YM + WALL + 3, ADAPTER_TOP - 0.8, ADAPTER_TOP + 13.5)]
panel("g4_panel_j961", "y", YM, 1, xc961 - 13.5, xc961 + 13.5, ADAPTER_TOP - 2.5 - 3.0, win, lip=0)
LID_PANEL_SCREWS.append((xc961, YM + 3.0))

# J1201 on the nose: head dia 17 (its rim) on an axis 6.3 over the board, flange dia 20 inside (E6S24A-40MT5-Y page 1:
# the flange's top 16.3 over the board; 8.2 is the metal body's height)
b = part("J1201")
xc1201 = (b[0] + b[3]) / 2
zax = ADAPTER_TOP + 6.3
win = [cyl("w_J1201", (xc1201, zax), "y", 8.8, NY0 - WALL - 3, NY0 + 1)]
panel("g4_panel_nose", "y", NY0, -1, xc1201 - 10.5, xc1201 + 10.5, zax - 8.8 - 2.5, win, lip=3.0)
LID_PANEL_SCREWS.append((xc1201, NY0 - 3.0))
print(f"J961 panel at X {xc961:.1f}, nose panel at X {xc1201:.1f}, axis z {zax:.2f}")
cut(tray, OPENINGS)

# ---- sealed wall parts, all in the tray below the joint band ----------------------------------------------------------
# 12 V: a metal cable gland (M16 x 1.5, cable 4.5 to 10 mm) in the back wall on J1001's axis; outside, a
# jacketed 2 x 1.5 mm2 (16 AWG) pigtail to a sealed 2-way plug; inside, the MX150 receptacle [E]
b = part("J1001")
x1001 = (b[0] + b[3]) / 2
z1001 = ADAPTER_TOP + 7.5                                        # the blades' axis (SD-75900-002)
GLAND = (x1001, z1001)
HOLES = [cyl("gland12v", GLAND, "y", 8.1, YB - 1, YB + WALL + 1)]
# two sealed USB 3.0 type A feed-throughs (IP68 mated, capped when unmated), one in the back wall behind the KV260's
# USB stacks and one round the corner in the east wall; inside, right-angle plugs on short USB 3.0 A-A cables from the KV260 [E: 22 mm cut-out]
USB_BH = (90.0, 4.5)                                         # (X, z)
USB_EAST = (126.0, 4.5)                                      # (Y, z)
HOLES += [cyl("usb0", USB_BH, "y", 11.0, YB - 1, YB + WALL + 1), cyl("usb1", USB_EAST, "x", 11.0, X1 - 1, X1 + WALL + 1)]
# GPS and vehicle CAN (J1503): a sealed 6-way flange receptacle in the back wall [E: 22 mm cut-out]
CAN_BH = (50.0, 4.5)
HOLES.append(cyl("can6", CAN_BH, "y", 11.0, YB - 1, YB + WALL + 1))
# DisplayPort to the HMI screen (owner, 4 Dec): an IP67 DisplayPort feed-through behind the KV260's J6, a short
# internal DP cable with a right-angle plug [E: 22 mm cut-out]
DP_BH = (10.0, 4.5)
HOLES.append(cyl("dp", DP_BH, "y", 11.0, YB - 1, YB + WALL + 1))
# J1103 to the ADAR boards in their own radome (owner, 4 Dec): the gateware drives TR, TX_LOAD and RX_LOAD to
# all eight ADAR1000 as one, so 14 signals (8 CS, SCLK, SDIO, SDO, TX_LOAD, RX_LOAD, TR) and 3 grounds: an
# M12 17-pin A-coded panel receptacle (M16 x 1.5 thread) with a shielded cable; the fan-out to the eight
# boards is in the radome [E]
ADAR_BH = (-65.0, 3.0)                                      # low, under the short boss at X -73.7
HOLES.append(cyl("adar", ADAR_BH, "y", 8.1, YB - 1, YB + WALL + 1))
# membrane vent, M12 x 1.5, sideways in the east wall near the front (no water pools on it)
VENT = (20.0, 12.0)                                         # (Y, z)
HOLES.append(cyl("vent", VENT, "x", 6.0, X1 - 1, X1 + WALL + 1))
cut(tray, HOLES)
# no screw boss (5 mm) in front of a wall part: its flange or nut, 3 mm round the hole [E], stays free
for nm, (c, z), r, wall in (("gland", GLAND, 8.1, "back"), ("ADAR", ADAR_BH, 8.1, "back"), ("DP", DP_BH, 11.0, "back"), ("CAN", CAN_BH, 11.0, "back"),
                            ("USB 1", USB_BH, 11.0, "back"), ("USB 2", USB_EAST, 11.0, "east"), ("vent", VENT, 6.0, "east")):
    gap = min(max(abs(c - (p[0] if wall == "back" else p[1])) - 5.0, Z_J - h - z) for p, h in zip(SCREWS, BOSS)
              if (p[1] > YB if wall == "back" else p[0] > X1)) - r
    print(f"{nm}: {gap:.1f} mm between the hole and the nearest screw boss")
    if gap < 3.0:
        print("TOO CLOSE", nm)

# ---- the lid --------------------------------------------------------------------------------------------------------
lid = plan(WALL, Z_J, Z_TOP, "g4_lid")
cut(lid, [plan(0.0, Z_J - 1, Z_TOP_IN, "lid_cav")], "EXACT")
union(lid, [cyl(f"lboss{i}", p, "z", 5.0, Z_J, Z_J + 8.0) for i, p in enumerate(SCREWS)])
# pedestals onto the adapter's hot parts (A9 heat list), each through a 1.0 mm gap pad [E: F5 confirms]
HOT = ["U1101", "U501", "U401", "Y401", "U601", "U1006", "U1001", "U1005", "U1002", "U1003", "U1201"]
peds, pads = [], []
for ref in HOT:
    b = part(ref)
    if not b:
        print("no part", ref)
        continue
    x0, y0, z0, x1, y1, z1 = b
    peds.append(box(f"ped_{ref}", x0 - 0.5, x1 + 0.5, y0 - 0.5, y1 + 0.5, z1 + 1.0, Z_TOP_IN + 0.5))
    pads.append(box(f"pad_{ref}", x0, x1, y0, y1, z1, z1 + 1.0, PAD))
    print(f"pedestal {ref}: top of part z {z1:.2f}, footprint {x1 - x0:.1f} x {y1 - y0:.1f}")
union(lid, peds)
# room for the KV260's cooling to change (owner, 4 Dec): four M3 bosses on the lid's inside over the corners of
# the K26's heatsink (52 to 120 x 18 to 76), for a bracket carrying a bigger heatsink, a second fan or a
# pedestal with a gap pad later; the stock fan-sink keeps 4 mm of air under the lid. Nothing touches the KV260
K26_BOSSES = [(55.0, 21.0), (117.0, 21.0), (55.0, 73.0), (117.0, 73.0)]
union(lid, [cyl(f"kb{i}", p, "z", 3.0, Z_TOP_IN - 2.0, Z_TOP_IN + 0.5) for i, p in enumerate(K26_BOSSES)])
cut(lid, [cyl(f"kbh{i}", p, "z", 1.25, Z_TOP_IN - 3.0, Z_TOP_IN + 2.0) for i, p in enumerate(K26_BOSSES)])
gap_pads = join(pads, "g4_gap_pads") if pads else None
cut(lid, [cyl(f"lh{i}", p, "z", 2.2, Z_J - 1, Z_J + 9) for i, p in enumerate(SCREWS)]
      + [cyl(f"lp{i}", p, "z", 1.7, Z_J - 1, Z_TOP + FIN_H + 1) for i, p in enumerate(LID_PANEL_SCREWS)])
for pnl in PANELS:
    cut(pnl, [cyl(f"pp{i}", p, "z", 1.25, Z_J - 6.0, Z_J + 1) for i, p in enumerate(LID_PANEL_SCREWS)])
# fins along X over the cavity, clear of the notch [E: F5 sizes them]
fins = []
for k in range(int((YB - Y0 - FIN_T) // FIN_P) + 1):
    y = Y0 + k * FIN_P
    spans = [(X0, X1)] if y + FIN_T < YM else [(X0, WX1), (EX0, X1)]
    fins += [box(f"fin{k}_{j}", a, c, y, y + FIN_T, Z_TOP - 0.01, Z_TOP + FIN_H) for j, (a, c) in enumerate(spans)]
union(lid, [join(fins, "fins")])
# a stiffening rib along the west wall, over the connector panel, where the lid's own screws are 140 mm apart
# (two M3 into the panel's top between them) [E: check the bead's compression there in the mock-up]
union(lid, [box("rib_west", X0 - WALL, X0 + 10.0, Y0, YB, Z_TOP - 0.01, Z_TOP + FIN_H)])

# ---- outputs --------------------------------------------------------------------------------------------------------
for o in [tray, lid] + PANELS:
    o.data.materials.clear()
    o.data.materials.append(ALU)
op = offset(P, WALL)
print(f"outside: X {min(p[0] for p in op):.1f} to {max(p[0] for p in op):.1f}, "
      f"Y {min(p[1] for p in op):.1f} to {max(p[1] for p in op):.1f}, Z {Z_BOT} to {Z_TOP + FIN_H} (ears and bosses apart)")
for o in [tray, lid] + PANELS:                    # every large face of this housing is square to the axes
    tilted = [p for p in o.data.polygons if max(abs(c) for c in p.normal) < 0.9995 and p.area * 1e6 > 60]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    print(f"{o.name}: {len(tilted)} tilted faces, {nm} open edges")
    assert not tilted and not nm, o.name
vol = {}
for o in [tray, lid] + PANELS:
    bm = bmesh.new()
    bm.from_mesh(o.data)
    vol[o.name] = bm.calc_volume() / MM ** 3 / 1000.0
    bm.free()
print("volumes cm3", {k: round(v, 1) for k, v in vol.items()},
      "mass at 2.70 g/cm3 kg", round(sum(vol.values()) * 2.70 / 1000, 2))
import json
json.dump({"P": P, "WALL": WALL, "YM": YM, "Z": [Z_BOT, Z_FLOOR, Z_J, Z_TOP_IN, Z_TOP], "GLAND": GLAND, "DP_BH": DP_BH,
           "ADAR_BH": ADAR_BH,
           "USB_BH": USB_BH, "USB_EAST": USB_EAST, "CAN_BH": CAN_BH, "VENT": VENT, "SCREWS": SCREWS},
          open(os.path.join(D, "case_g4.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "case_g4.blend"))
print("saved", os.path.join(D, "case_g4.blend"))
if "--stl" in argv:
    out = os.path.join(ROOT, argv[argv.index("--stl") + 1])
    for o, fn in [(tray, "case_g4_tray.stl"), (lid, "case_g4_lid.stl")] + [(p, f"case_{p.name[3:]}.stl") for p in PANELS]:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.ops.wm.stl_export(filepath=os.path.join(out, fn), export_selected_objects=True, global_scale=1000.0)
        print("written", fn)
