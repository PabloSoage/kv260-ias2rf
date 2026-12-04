"""Rev09 G4: the sealed metal enclosure, concept model (docs/ENCLOSURE_G4.md).

    blender -b _work/mech/cache/assembly.blend --python _work/mech/build_case_g4.py -- [--stl mech]

Needs assembly.blend from build_mount.py with the Rev09 board (board.glb exported from the Rev09 board).
Writes _work/mech/cache/case_g4.blend (for check_case_g4.py and the renders) and, with --stl DIR,
case_g4_tray.stl and case_g4_lid.stl. Frame and units as build_mount.py: mm, Z = 0 on the KV260 carrier's
top face, KiCad (x, y) -> (107.247 - y, 198.004 - x).

Construction (ECU style, aluminium):
  * a deep machined or cast tray that carries both boards on posts, its walls up to the joint at Z_J;
  * a flat lid with outside fins and inside pedestals onto the adapter's hot parts (gap pads);
  * a dispensed or cord gasket in a groove on the tray's flange, M4 screws outside the groove;
  * the board-edge connectors (three HFM quads, the HFM single J961, the H-MTD J1201) drop into U-slots
    open at the top of the tray wall, their sealing flanges on the wall's inside face; a tongue of the lid
    closes each slot above the housing;
  * everything else passes the wall through sealed parts: a cable gland for the 12 V pigtail, two sealed
    USB 3.0 feed-throughs, a sealed 6-way flange receptacle for the GPS and vehicle CAN harness from J1503,
    a membrane vent.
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
Z_J = 21.5                         # the joint: above every board-edge housing (HFM 20.2, H-MTD 20.5)
Z_TOP_IN = 32.75                   # 4 mm over the KV260's fan (28.75)
Z_TOP = 36.25                      # 3.5 mm lid plate
FIN_H, FIN_T, FIN_P = 10.0, 2.0, 8.0     # outside fins [E] (F5 sizes them)
WALL = 4.0                         # also the joint face: a dispensed silicone bead (FIPG) on it [E]

# ---- the cavity, an orthogonal outline (CCW) --------------------------------------------------------------
# West: the HFM quads' sealing flanges, 9.33 mm behind the mating face (AMS24D-40MZ5-Y page 1), face at
# X -125.9 in the assembly -> inner face X -116.6.  East: 1 mm past the KV260 (130).  Front: 1 mm past the
# KV260's front parts (-11.57).  Nose: the H-MTD J1201, its panel flange (dia 20, Y -33.9 to -35.1) on the
# inside of the nose wall.  Back: the rear harness space, Y 111.5 (the KV260's rear I/O face) to 140, for right-angle
# USB 3.0 plugs on the KV260, the sealed USB feed-throughs' inner plugs, a right-angle barrel plug on J12,
# J1001's MX150 receptacle and the cable bends [E].  J961, the HFM single on the adapter's back edge, has its
# flange at Y 113.0 to 115.0 (AMS24A: 4 to 6 past the board edge): the back wall dips to it in a notch 22 mm wide, open to the outside, where its cable plug goes.
X0, X1, Y0, YB = -116.6, 131.0, -12.5, 140.0
NX0, NX1, NY0 = -34.0, -4.0, -35.1
YM, WX1, EX0 = 115.0, -30.5, -1.5          # notch: seal face, west and east inner faces of its side walls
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


def boolean(t, tool, op):
    md = t.modifiers.new("b", "BOOLEAN")
    md.operation = op
    md.solver = "MANIFOLD"                 # Blender 4.5+: robust on these coplanar unions (EXACT lost faces)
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


def cut(t, tools):
    if tools:
        boolean(t, join(tools, "cutters") if len(tools) > 1 else tools[0], "DIFFERENCE")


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
# they go between the HFM quads (no boss in front of a quad's opening): the span over J901 and J902 is 88 mm
SCREWS = [p for p in perimeter_points(WALL + 4.0) if not (p[0] < X0 and -20.0 < p[1] < 140.0)]
SCREWS += [(X0 - WALL - 4.0, y) for y in (32.4, 120.0)]
# vehicle mounting: four ears on the long sides at the floor, M6 through elastomer isolators [E]
EARS = [(-90.0, Y0 - WALL, -1), (110.0, Y0 - WALL, -1), (-90.0, YB + WALL, 1), (110.0, YB + WALL, 1)]
tray = plan(WALL, Z_BOT, Z_J, "g4_tray")
union(tray, [cyl(f"boss{i}", p, "z", 5.0, Z_J - 14.0, Z_J) for i, p in enumerate(SCREWS)]
      + [box(f"ear{i}", x - 12, x + 12, *sorted((y - s, y + s * 22)), Z_BOT, Z_BOT + 6) for i, (x, y, s) in enumerate(EARS)])
cut(tray, [plan(0.0, Z_FLOOR, Z_J + 1, "cavity")])
# the joint: the walls' 4 mm top face carries a dispensed and cured silicone bead (FIPG, about 2 mm wide,
# compressed to 1.0 mm) [E]; the lid's rim lands on it. No groove: a cord groove would need a wider flange,
# and an inward band would run into the HFM and H-MTD flanges on the walls' inside faces
cut(tray, [cyl(f"thr{i}", p, "z", 1.65, Z_J - 10.0, Z_J + 1) for i, p in enumerate(SCREWS)]
      + [cyl(f"earh{i}", (x, y + s * 14.0), "z", 3.3, Z_BOT - 1, Z_BOT + 7) for i, (x, y, s) in enumerate(EARS)])
print("screws", len(SCREWS))

# posts: the carrier's four corners and the adapter's H3-H5, M3 into the tray [E: threaded or inserts]
CARRIER_HOLES = [(-5, -5), (-5, 104), (125, -5), (125, 104)]
ADAPTER_SUP = [k2m(93.0, 209.75), k2m(148.5, 192.5), k2m(204.0, 209.75)]
posts = [cyl(f"pc{i}", p, "z", 4.5, Z_FLOOR - 0.5, CARRIER_BOT) for i, p in enumerate(CARRIER_HOLES)]
posts += [cyl(f"pa{i}", p, "z", 4.0, Z_FLOOR - 0.5, ADAPTER_BOT) for i, p in enumerate(ADAPTER_SUP)]
union(tray, posts)
cut(tray, [cyl(f"ph{i}", p, "z", 1.25, Z_FLOOR, 5) for i, p in enumerate(CARRIER_HOLES + ADAPTER_SUP)])

# ---- the board-edge connectors: U-slots from the joint down to the housing ------------------------------------
OUT = 12.0                                    # cutters reach this far past the wall
SLOTS, TONGUES = [], []
for ref in ("J901", "J902", "J903"):
    b = part(ref)
    yc = (b[1] + b[4]) / 2
    # mating head 24 wide (AMS24D: 28.84 over the flange ears, inside), 17.85 high from 0.3 over the board
    y0, y1, zt = yc - 12.3, yc + 12.3, ADAPTER_TOP + 0.3 + 17.85 + 0.3
    SLOTS.append(box(f"slot_{ref}", X0 - OUT, X0 + 0.01, y0, y1, ADAPTER_TOP, Z_J + 1))
    TONGUES.append(box(f"tng_{ref}", X0 - WALL, X0, y0 + 0.1, y1 - 0.1, zt, Z_J + 0.01))
    print(f"{ref}: slot Y {y0:.1f} to {y1:.1f}, housing on z {ADAPTER_TOP:.2f}, lid tongue from z {zt:.2f}")

# J961, the HFM single on the back edge: its flange (AMS24A: 4 to 6 past the board edge, Y 113.0 to 115.0) on
# the notch's front wall at Y 115.0; its head (12 wide) goes through an 18 mm U for the cable plug's latch arm [E]
b = part("J961")
xc961 = (b[0] + b[3]) / 2
print(f"J961: flange on Y {YM}, U X {xc961 - 9:.1f} to {xc961 + 9:.1f}")
SLOTS.append(box("slot_J961", xc961 - 9.0, xc961 + 9.0, YM - 0.01, YM + WALL + OUT, ADAPTER_TOP, Z_J + 1))
TONGUES.append(box("tng_J961", xc961 - 8.9, xc961 + 8.9, YM, YM + WALL, ADAPTER_TOP + 0.3 + 15.1 + 0.3, Z_J + 0.01))

# J1201, the H-MTD on the nose: barrel dia 14 on an axis 8.2 over the board, through a U from the joint
b = part("J1201")
xc1201 = (b[0] + b[3]) / 2
zax = ADAPTER_TOP + 8.2
SLOTS += [cyl("u1201", (xc1201, zax), "y", 7.3, NY0 - WALL - OUT, NY0 + 0.01),
          box("slot_J1201", xc1201 - 7.3, xc1201 + 7.3, NY0 - WALL - OUT, NY0 + 0.01, zax, Z_J + 1)]
t = box("tng_J1201", xc1201 - 7.2, xc1201 + 7.2, NY0 - WALL, NY0, zax, Z_J + 0.01)
cut(t, [cyl("tcut", (xc1201, zax), "y", 7.3, NY0 - WALL - 2, NY0 + 1)])
TONGUES.append(t)
print(f"J1201: U at X {xc1201:.1f}, axis z {zax:.2f}")
cut(tray, SLOTS)

# ---- sealed wall parts, all in the tray below the joint band ----------------------------------------------------------
# 12 V: a metal cable gland (M16 x 1.5, cable 4.5 to 10 mm) in the back wall on J1001's axis; outside, a
# jacketed 2 x 1.5 mm2 (16 AWG) pigtail to a sealed 2-way plug; inside, the MX150 receptacle [E]
b = part("J1001")
x1001 = (b[0] + b[3]) / 2
z1001 = ADAPTER_TOP + 4.5
GLAND = (x1001, z1001)
HOLES = [cyl("gland12v", GLAND, "y", 8.1, YB - 1, YB + WALL + 1)]
# two sealed USB 3.0 type A feed-throughs (IP68 mated, capped when unmated) in the back wall east of the KV260's
# USB stacks; inside, right-angle plugs on short USB 3.0 A-A cables from the KV260 [E: 22 mm cut-out]
USB_BH = [(91.0, 4.5), (117.0, 4.5)]                         # (X, z)
HOLES += [cyl(f"usb{i}", p, "y", 11.0, YB - 1, YB + WALL + 1) for i, p in enumerate(USB_BH)]
# GPS and vehicle CAN (J1503): a sealed 6-way flange receptacle in the back wall [E: 22 mm cut-out]
CAN_BH = (40.0, 4.5)
HOLES.append(cyl("can6", CAN_BH, "y", 11.0, YB - 1, YB + WALL + 1))
# membrane vent, M12 x 1.5, sideways in the east wall near the front (no water pools on it)
VENT = (20.0, 12.0)                                         # (Y, z)
HOLES.append(cyl("vent", VENT, "x", 6.0, X1 - 1, X1 + WALL + 1))
cut(tray, HOLES)

# ---- the lid --------------------------------------------------------------------------------------------------------
lid = plan(WALL, Z_J, Z_TOP, "g4_lid")
cut(lid, [plan(0.0, Z_J - 1, Z_TOP_IN, "lid_cav")])
union(lid, TONGUES + [cyl(f"lboss{i}", p, "z", 5.0, Z_J, Z_J + 8.0) for i, p in enumerate(SCREWS)])
# pedestals onto the adapter's hot parts (A9 heat list), each through a 1.0 mm gap pad [E: F5 confirms]
HOT = ["U1101", "U501", "U401", "Y401", "U601", "U1006", "U1001", "U1005", "U1002"]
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
gap_pads = join(pads, "g4_gap_pads") if pads else None
cut(lid, [cyl(f"lh{i}", p, "z", 2.2, Z_J - 1, Z_J + 9) for i, p in enumerate(SCREWS)])
# fins along X over the cavity, clear of the notch [E: F5 sizes them]
fins = []
for k in range(int((YB - Y0 - FIN_T) // FIN_P) + 1):
    y = Y0 + k * FIN_P
    spans = [(X0, X1)] if y + FIN_T < YM else [(X0, WX1), (EX0, X1)]
    fins += [box(f"fin{k}_{j}", a, c, y, y + FIN_T, Z_TOP - 0.01, Z_TOP + FIN_H) for j, (a, c) in enumerate(spans)]
union(lid, [join(fins, "fins")])

# ---- outputs --------------------------------------------------------------------------------------------------------
for o in (tray, lid):
    o.data.materials.clear()
    o.data.materials.append(ALU)
op = offset(P, WALL)
print(f"outside: X {min(p[0] for p in op):.1f} to {max(p[0] for p in op):.1f}, "
      f"Y {min(p[1] for p in op):.1f} to {max(p[1] for p in op):.1f}, Z {Z_BOT} to {Z_TOP + FIN_H} (ears and bosses apart)")
vol = {}
for o in (tray, lid):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    vol[o.name] = bm.calc_volume() / MM ** 3 / 1000.0
    bm.free()
print("volumes cm3", {k: round(v, 1) for k, v in vol.items()},
      "mass at 2.70 g/cm3 kg", round(sum(vol.values()) * 2.70 / 1000, 2))
import json
json.dump({"P": P, "WALL": WALL, "Z": [Z_BOT, Z_FLOOR, Z_J, Z_TOP_IN, Z_TOP], "GLAND": GLAND,
           "USB_BH": USB_BH, "CAN_BH": CAN_BH, "VENT": VENT, "SCREWS": SCREWS},
          open(os.path.join(D, "case_g4.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "case_g4.blend"))
print("saved", os.path.join(D, "case_g4.blend"))
if "--stl" in argv:
    out = os.path.join(ROOT, argv[argv.index("--stl") + 1])
    for o, fn in ((tray, "case_g4_tray.stl"), (lid, "case_g4_lid.stl")):
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.ops.wm.stl_export(filepath=os.path.join(out, fn), export_selected_objects=True, global_scale=1000.0)
        print("written", fn)
