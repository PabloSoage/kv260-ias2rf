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
Z_J = 25.0                         # the joint: above every board-edge housing (HFM 20.2, H-MTD 18.7) and the quads' sealant slots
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
# the four over the connector panel (WEST_SCREWS) go through the lid and the panel into the tray's sill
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
# The HFM single and the H-MTD seal with their own flanges on a flat face round a closed cut-out. A U-slot open to
# the joint cannot give that: the HFM flange narrows above mid-height (AMS24D front view), so the slot's sides
# there would be outside the flange's seal. So the tray has an opening open to the joint at each place, the
# boards drop in, and a panel slides on from outside over the heads until its inside face meets the flanges.
# Each panel fills its opening (wall thickness), has a 2 mm lip outside on a die-cut gasket against the
# tray's outer face [E], and its top in the joint plane under the lid's gasket; one M3 from the lid into a short boss
# outside the wall, over the cable plug, holds it. Windows: the head + 0.3 mm round [E].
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


# west: the three HFM quads. Their flange is a trapezoid, wider at its base: made to be taken by a tapered slot from
# above, in sealant, not to be pressed on a gasket from the front (there it stands 0.3 mm proud of the head over the latch
# ramp and not at all at the foot). So this panel comes down from above, before the lid:
#   * the tray has a sill with a ledge behind the flanges; the boards go in and the flanges' bases stand in front of it;
#   * the panel's three slots close over the flanges' sides and top, and its ends are wedges (they come down without
#     scraping the bead). Slot, sill and ends make one closed groove for a dispensed silicone (RTV) bead, SEAL_GAP thick
#     round the flange, with a lip behind the flange all the way round;
#   * four M3 screws outside the seal go through the lid and the panel into the tray, short of the mating faces so
#     that they stay clear of the cable plugs (J901 and J902 are 29.4 mm apart).
quads = []
for ref in ("J903", "J902", "J901"):
    b = part(ref)
    quads.append((ref, (b[1] + b[4]) / 2))
SEAL_GAP = 0.7                                                 # sealant round the flange [E]
FL_F, FL_R = X0, X0 + 1.6                                      # the flange's front and rear faces
GR0, GR1 = FL_F - SEAL_GAP, FL_R + SEAL_GAP                    # the slot
XO, XI = X0 - WALL, X0 + 4.8                                   # the panel's outer and inner faces (board edge at X0 + 7.3)
Z_SILL = ADAPTER_TOP - 3.0 - SEAL_GAP                          # under the flanges' base
Z_LEDGE = ADAPTER_TOP - 0.3                                    # under the collars behind the flanges
Y_END = (quads[0][1] - 18.6, quads[-1][1] + 18.6)              # the panel's ends at the sill
DRAFT = math.tan(math.radians(5.0))
FIT = 0.1                                                      # between the panel and the tray [E]


def yz(name, pts, x0, x1):
    """A prism along X from its outline in (y, z)."""
    bm = bmesh.new()
    va, vb = ([bm.verts.new((x * MM, y * MM, z * MM)) for y, z in pts] for x in (x0, x1))
    bm.faces.new(va)
    bm.faces.new(list(reversed(vb)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((va[j], va[i], vb[i], vb[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return _obj(name, bm, ALU)


def arch(name, yc, half, x0, x1, zlo=-6.0):
    """A notch open downwards: half = [(half width, z over the board)] from the bottom up, never widening."""
    assert all(a[0] >= b[0] for a, b in zip(half, half[1:])), name
    right = [(half[0][0], zlo)] + half
    pts = [(yc + w, ADAPTER_TOP + z) for w, z in right] + [(yc - w, ADAPTER_TOP + z) for w, z in reversed(right)]
    return yz(name, pts, x0, x1)


def wedge(name, x0, x1, z0, z1, d=0.0):
    """The panel's outline between the tray's jambs, d smaller at both ends."""
    a, b = (z0 - Z_SILL) * DRAFT, (z1 - Z_SILL) * DRAFT
    return yz(name, [(Y_END[0] - a + d, z0), (Y_END[1] + a - d, z0), (Y_END[1] + b - d, z1), (Y_END[0] - b + d, z1)], x0, x1)


def west_panel():
    # the tray's side: sill, ledge and jambs, 8.8 mm deep, then the opening above them
    for b in ((Y_END[0] - 3.0, Y_END[1] + 6.0, Z_LEDGE), (Y0 - 0.5, Y_END[0] + 1.0, Z_J), (Y_END[1] - 1.0, Y_END[1] + 6.0, Z_J)):
        union(tray, [box("sill", X0 - 0.5, XI, b[0], b[1], Z_FLOOR - 0.5, b[2])])           # one by one, they overlap
    cut(tray, [wedge("op0", XO - 1, GR1, Z_SILL, Z_J + 1)], "EXACT")
    cut(tray, [wedge("op1", GR1 - 0.5, XI + 1, Z_LEDGE, Z_J + 1, 0.05)], "EXACT")     # 0.05: not coplanar with the first
    o = wedge("g4_panel_west", XO, XI, Z_SILL, Z_J, FIT)
    cutters = [box("ledge", GR1 - FIT, XI + 1, Y_END[0] - 9, Y_END[1] + 9, Z_SILL - 1, Z_LEDGE + FIT),
               box("groove", GR0, GR1 + 0.5, Y_END[0] - 9, Y_END[1] + 9, Z_SILL - 1, Z_SILL + SEAL_GAP)]
    for s, ye in ((-1, Y_END[0]), (1, Y_END[1])):              # the ends' grooves, wider at the top, under the lid's bead
        g = [(ye, Z_SILL - 0.1), (ye + s * (Z_J + 1 - Z_SILL) * DRAFT, Z_J + 1)]
        ring = [g[0], g[1], (g[1][0] - s * (SEAL_GAP + FIT), g[1][1]), (g[0][0] - s * (SEAL_GAP + FIT), g[0][1])]
        cutters.append(yz("endgroove", [(y + (s * 1.0 if k < 2 else 0.0), z) for k, (y, z) in enumerate(ring)], GR0, GR1))
        yt = ye + s * (Z_J - Z_SILL) * DRAFT
        cutters.append(box("corner", XO + 0.8, GR1, *sorted((yt + s * 1.0, yt - s * 2.0)), Z_J - 1.5, Z_J + 1))
    fw = lambda z: 14.42 - (z + 3.0) * 7.22 / 20.75            # the flange's half width
    side = SEAL_GAP * math.hypot(1, 7.22 / 20.75)
    for ref, yc in quads:
        cutters += [arch(f"flange_{ref}", yc, [(fw(-3.0) + side, -3.0), (fw(15.6) + side, 15.6), (fw(17.75) - 1.3, 17.75 + SEAL_GAP)], GR0, GR1),
                    arch(f"collar_{ref}", yc, [(12.05, 0.05), (6.65, 14.96), (5.1, 16.05)], GR1 - 0.5, XI + 1),
                    # the head: side ribs, corner ribs, shell, latch guides and ramp, 0.4 round
                    arch(f"head_{ref}", yc, [(10.2, 9.2), (9.65, 12.4), (8.9, 14.1), (4.5, 16.4), (4.5, 17.55)], XO - 1, GR0 + 0.5),
                    # room for the cable plug's latch: the lip in front of the flange is 1.4 thick here
                    box(f"latch_{ref}", XO - 1, GR0 - 1.4, yc - 13.0, yc + 13.0, Z_SILL - 1, ADAPTER_TOP + 20.4)]
    for c in cutters:
        v = volume(o)
        cut(o, [c])
        assert volume(o) < v - 1e-4, "a cutter of the west panel cut nothing"
    for k, (x, y) in enumerate(WEST_SCREWS):                   # bosses outside, off the wall, on a web
        union(o, [cyl("b", (x, y), "z", 3.5, Z_SILL, Z_J)])
        union(o, [box("w", x, XO + 0.5, y - 1.8, y + 1.8, Z_SILL, Z_J)])
        cut(o, [cyl("h", (x, y), "z", 1.7, Z_SILL - 1, Z_J + 1)])
        union(tray, [cyl("b", (x, y), "z", 3.5, Z_BOT, Z_SILL)])
        union(tray, [box("w", x, XO + 0.5, y - 1.8, y + 1.8, Z_BOT, Z_SILL)])
        cut(tray, [cyl("h", (x, y), "z", 1.25, Z_SILL - 8.0, Z_SILL + 1)])
    o.name = "g4_panel_west"
    PANELS.append(o)


ym = [yc for _, yc in quads]
WEST_SCREWS = [(X0 - WALL - 3.7, y) for y in (ym[0] - 16.5, (ym[0] + ym[1]) / 2, (ym[1] + ym[2]) / 2, ym[2] + 16.5)]
west_panel()
print("west panel Y", [round(y, 1) for y in Y_END], "quads at", [round(y, 1) for y in ym], "screws at", [round(y, 1) for _, y in WEST_SCREWS])

# J961 on the notch's front wall (head 10.6 wide, 13.7 high from 0.5 below the board top). The opening takes
# the whole flange (26 at the base); the notch outside (21 wide) leaves no room for a lip, so this panel seals
# on its edges, a cord in a groove round them pressed into the opening's sides [E], screwed from the lid
b = part("J961")
xc961 = (b[0] + b[3]) / 2
w = arch("w_J961", 0.0, [(5.6, 9.5), (4.95, 11.0), (3.6, 12.75), (1.9, 13.55)], -(YM + WALL + 3), -(YM - 1), -0.8)
for v in w.data.vertices:                                      # the same outline, turned to look along Y; its corners follow the
    v.co = Vector((xc961 * MM + v.co.y, -v.co.x, v.co.z))      # head's, so the flange has the panel in front of it all the way round
win = [w]
panel("g4_panel_j961", "y", YM, 1, xc961 - 13.5, xc961 + 13.5, ADAPTER_TOP - 2.5 - 3.0, win, lip=0)
LID_PANEL_SCREWS.append((xc961, YM + WALL + 3.7, YM + WALL - 0.5))

# J1201 on the nose: head dia 17 (its rim) on an axis 6.3 over the board, flange dia 20 inside (E6S24A-40MT5-Y page 1:
# the flange's top 16.3 over the board; 8.2 is the metal body's height)
b = part("J1201")
xc1201 = (b[0] + b[3]) / 2
zax = ADAPTER_TOP + 6.3
win = [cyl("w_J1201", (xc1201, zax), "y", 8.8, NY0 - WALL - 3, NY0 + 1)]
panel("g4_panel_nose", "y", NY0, -1, xc1201 - 10.5, xc1201 + 10.5, zax - 8.8 - 2.5, win, lip=3.0)
LID_PANEL_SCREWS.append((xc1201, NY0 - WALL - 3.7, NY0 - WALL + 0.5))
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
for x, y in WEST_SCREWS:
    union(lid, [cyl("b", (x, y), "z", 3.5, Z_J, Z_J + 8.0)])
    union(lid, [box("w", x, XO + 0.5, y - 1.8, y + 1.8, Z_J, Z_J + 8.0)])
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
      + [cyl(f"lw{i}", p, "z", 1.7, Z_J - 1, Z_J + 9) for i, p in enumerate(WEST_SCREWS)]
)
for (x, y, yw), pnl in zip(LID_PANEL_SCREWS, PANELS[1:]):      # J961's and the nose's: a boss on the panel and one on the lid
    for o, z0, z1, r in ((pnl, Z_J - 4.0, Z_J, 1.25), (lid, Z_J, Z_J + 8.0, 1.7)):
        union(o, [cyl("b", (x, y), "z", 3.5, z0, z1)])
        union(o, [box("w", x - 1.8, x + 1.8, *sorted((y, yw)), z0, z1)])
        cut(o, [cyl("h", (x, y), "z", r, z0 - 1, z1 + 1)])
# fins along X over the cavity, clear of the notch [E: F5 sizes them]
fins = []
for k in range(int((YB - Y0 - FIN_T) // FIN_P) + 1):
    y = Y0 + k * FIN_P
    spans = [(X0, X1)] if y + FIN_T < YM else [(X0, WX1), (EX0, X1)]
    fins += [box(f"fin{k}_{j}", a, c, y, y + FIN_T, Z_TOP - 0.01, Z_TOP + FIN_H) for j, (a, c) in enumerate(spans)]
union(lid, [join(fins, "fins")])
# a stiffening rib along the west wall, over the connector panel
union(lid, [box("rib_west", X0 - WALL, X0 + 10.0, Y0, YB, Z_TOP - 0.01, Z_TOP + FIN_H)])

# ---- outputs --------------------------------------------------------------------------------------------------------
for o in [tray, lid] + PANELS:
    o.data.materials.clear()
    o.data.materials.append(ALU)
op = offset(P, WALL)
print(f"outside: X {min(p[0] for p in op):.1f} to {max(p[0] for p in op):.1f}, "
      f"Y {min(p[1] for p in op):.1f} to {max(p[1] for p in op):.1f}, Z {Z_BOT} to {Z_TOP + FIN_H} (ears and bosses apart)")
for o in [tray, lid] + PANELS:                    # every large face of this housing is square to the axes
    tilted = [p for p in o.data.polygons if max(abs(c) for c in p.normal) < 0.9995 and p.area * 1e6 > 60
              and not (o in (tray, PANELS[0]) and abs(p.normal.x) < 1e-3 and p.center.x < (XI + 1) * MM)]      # its wedges and slots
    for f in tilted:
        print("tilted:", [round(c, 4) for c in f.normal], [round(c / MM, 1) for c in f.center], round(f.area * 1e6))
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
           "USB_BH": USB_BH, "USB_EAST": USB_EAST, "CAN_BH": CAN_BH, "VENT": VENT, "SCREWS": SCREWS + WEST_SCREWS, "WEST": [GR0, GR1, FL_F, FL_R, Z_SILL, Z_LEDGE], "QUADS": quads, "XC961": xc961, "XC1201": xc1201},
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
