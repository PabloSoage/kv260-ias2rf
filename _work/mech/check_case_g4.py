"""Rev09 G4: interference and clearance check of the sealed enclosure (docs/ENCLOSURE_G4.md).

    blender -b _work/mech/cache/case_g4.blend --python _work/mech/check_case_g4.py

1. The tray and the lid (with its tongues and pedestals) against every mesh of the KV260 and the adapter:
   overlaps are listed with the part and where. Contacts that are intended (the posts under the boards, the
   gap pads) are labelled.
2. Envelopes of what the boards do not model (mated plugs, the internal harness, the wall parts' inner
   bodies, the cable plugs outside): each against the case and against the board meshes, with the
   clearance. Envelope sizes are from the makers' drawings where cited, otherwise [E].
Frame as build_mount.py (mm, Z = 0 on the carrier's top face).
"""
import json
import os

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import intersect_ray_tri
from mathutils.bvhtree import BVHTree

MM = 0.001
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
G = json.load(open(os.path.join(ROOT, "_work", "mech", "cache", "case_g4.json")))
Z_BOT, Z_FLOOR, Z_J, Z_TOP_IN, Z_TOP = G["Z"]
dg = bpy.context.evaluated_depsgraph_get()
ADAPTER_TOP = 2.4


def k2m(x, y):
    return (107.247 - y, 198.004 - x)


def tree(o):
    m = o.evaluated_get(dg).to_mesh()
    vs = [o.matrix_world @ v.co for v in m.vertices]
    ps = [tuple(p.vertices) for p in m.polygons]
    o.evaluated_get(dg).to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps), vs


def box_tree(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0),
                       (z0 + z1) / 2 + v.co.z * (z1 - z0))) * MM
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    vs = [v.co.copy() for v in bm.verts]
    ps = [tuple(v.index for v in f.verts) for f in bm.faces]
    samples = vs + [f.calc_center_median() for f in bm.faces]
    bm.free()
    return BVHTree.FromPolygons(vs, ps), samples


def clearance(a, b):
    """(overlapping triangle pairs, min distance mm) between two (tree, sample points)."""
    (ta, pa), (tb, pb) = a, b
    ov = len(ta.overlap(tb))
    if ov:
        return ov, 0.0
    d = min(min((tb.find_nearest(p)[3] for p in pa), default=1e9), min((ta.find_nearest(p)[3] for p in pb), default=1e9))
    return 0, d / MM


def top_group(o):
    """The part a mesh belongs to: the adapter's component group or the KV260's named child."""
    stops = {bpy.data.objects["ADAPTER"].children[0].name, "ADAPTER", "KV260_STARTERKIT_ASM_2_ASM_3_ASM"}
    c = o
    while c.parent and c.parent.name not in stops:
        if c.name.split(".")[0] in KV_PARTS:
            break
        c = c.parent
    return c.name


KV_PARTS = {"J10", "J5", "J6", "J12", "U44", "U46", "J4", "J11", "J2", "J3", "J7", "J8", "J9", "J13", "J18", "J21", "COVER"}


case = {o.name: tree(o) for o in bpy.data.objects if o.name in ("g4_tray", "g4_lid") or o.name.startswith("g4_panel_")}
board_meshes = []
for root in ("ADAPTER", "KV260_STARTERKIT_ASM_2_ASM_3_ASM"):
    for o in bpy.data.objects[root].children_recursive:
        if o.type == "MESH" and not o.hide_render and len(o.data.polygons):
            board_meshes.append(o)
print("board meshes", len(board_meshes))

# ---- 1. the case against the boards --------------------------------------------------------------------------
SEAL = {"J1201": "the H-MTD flange on the nose panel's inside face (the seal)",
        "J961": "the HFM single's flange on the J961 panel's inside face (the seal)",
        "J901": "the quad's flange on the west panel's inside face (the seal)",
        "J902": "the quad's flange on the west panel's inside face (the seal)",
        "J903": "the quad's flange on the west panel's inside face (the seal)"}
POSTS = [((-5, -5), -1.59), ((-5, 104), -1.59), ((125, -5), -1.59), ((125, 104), -1.59),
         (k2m(93.0, 209.75), 0.8), (k2m(148.5, 192.5), 0.8), (k2m(204.0, 209.75), 0.8)]
WALLS = {"J1201": (1, min(p[1] for p in G["P"])), "J961": (1, G["YM"]), "J901": (0, min(p[0] for p in G["P"])),
         "J902": (0, min(p[0] for p in G["P"])), "J903": (0, min(p[0] for p in G["P"]))}      # (axis, inside face)


def crossings(a, b, pairs):
    """The points (mm) where the edges of two meshes' overlapping polygons cross each other."""
    out = []
    for (ta, va, pa), (tb, vb, pb), k in ((a, b, 0), (b, a, 1)):
        for pr in pairs:
            s, t = [va[i] for i in pa[pr[k]]], [vb[i] for i in pb[pr[1 - k]]]
            for i in range(len(s)):
                d = s[(i + 1) % len(s)] - s[i]
                if d.length < 1e-9:
                    continue
                for j in range(1, len(t) - 1):
                    h = intersect_ray_tri(t[0], t[j], t[j + 1], d, s[i], True)
                    if h and (h - s[i]).dot(d) >= 0 and (h - s[i]).length <= d.length:
                        out.append(h / MM)
    return out


def polys(o):
    return [tuple(p.vertices) for p in o.evaluated_get(dg).data.polygons]


case_polys = {n: polys(bpy.data.objects[n]) for n in case}
hits = []
btrees = {}
for o in board_meshes:
    t, vs = tree(o)
    btrees[o.name] = (t, vs)
    for n, (ct, cvs) in case.items():
        pairs = ct.overlap(t)
        if pairs:
            pts = [cvs[0] * 0 + o.matrix_world @ o.data.vertices[o.data.polygons[b].vertices[0]].co for a, b in pairs[:100]]
            c = sum(pts, Vector()) / len(pts) / MM
            g = top_group(o)
            kind, why = "CHECK", ""
            gr = g.split(".")[0]
            x = crossings((ct, cvs, case_polys[n]), (t, vs, polys(o)), pairs)
            if gr in SEAL:                                         # a seal only touches: nothing goes into the wall
                ax, face = WALLS[gr]
                deep = max((abs(p[ax] - face) for p in x), default=0.0)
                kind, why = ("seal", SEAL[gr]) if deep < 0.1 else ("CHECK", f"goes {deep:.2f} mm into the panel")
            elif x and all(any(abs(p.z - zt) < 0.3 and (Vector(p.xy) - Vector(q)).length < 5.0 for q, zt in POSTS) for p in x):
                kind, why = "post", "a post under a board's mounting hole"
            hits.append((kind, n, g, o.name, len(pairs), c, why))
for kind, n, g, name, np_, c, why in sorted(hits, key=lambda h: (h[0], h[1], h[2])):
    print(f"{kind:6s} {n:8s} x {g[:16]:16s} [{name[:24]:24s}] {np_:5d} tri pairs near ({c.x:7.1f}, {c.y:7.1f}, {c.z:6.2f}) {why}")
print("case x boards:", {k: sum(1 for h in hits if h[0] == k) for k in ("CHECK", "seal", "post")})

# ---- 2. envelopes ----------------------------------------------------------------------------------------------------
def part_bb(ref):
    for o in bpy.data.objects["ADAPTER"].children[0].children:
        if o.name.split(".")[0] == ref:
            vs = [c.matrix_world @ Vector(b) / MM for c in [o] + list(o.children_recursive) if c.type == "MESH"
                  for b in c.bound_box]
            return [min(v[i] for v in vs) for i in range(3)] + [max(v[i] for v in vs) for i in range(3)]


j1001 = part_bb("J1001")
x1001 = (j1001[0] + j1001[3]) / 2
gx, gz = G["GLAND"]
jx, jy = k2m(194.75, 112.985)                      # J1503, the Gecko
yb = max(p[1] for p in G["P"])
ENV = [
    # J1004, Micro-Fit 3.0 43650-0200 (SD-43650-001), mating off the back edge (KiCad pins x 102.8, y 190.6 and
    # 193.6, 90 degrees): 9.65 x 9.90, 5.57 over the latch ramp
    ("J1004 header", (-89.18, -79.53, 94.22, 104.12, ADAPTER_TOP, ADAPTER_TOP + 5.57), ("J1004",)),
    # mated 43645-0200 (436450000-SD): 8.28 wide, 17.56 from the header's rear, about 5.3 thick [E]
    ("J1004 receptacle, mated", (-88.99, -80.71, 104.12, 111.78, ADAPTER_TOP + 1.7, ADAPTER_TOP + 7.0), ("J1004",)),
    # the lead to the KV260's J12: up behind the receptacle, over J961 under the lid, down to the J12 plug [E]
    ("J1004 lead, rising", (-86.9, -82.8, 111.8, 116.0, ADAPTER_TOP + 2.6, 24.0), ("J1004",)),
    ("J1004 lead, over J961", (-86.9, 3.0, 111.8, 116.0, 20.0, 24.0), ()),
    ("J1004 lead, down to J12", (3.0, 9.0, 112.0, 121.0, 12.0, 24.0), ()),
    # J1001 MX150: sealed 2-way receptacle over the blades and its wire seals [E: 12 x 10 x 23]
    ("J1001 MX150 receptacle [E]", (x1001 - 6.0, x1001 + 6.0, 97.0, 120.0, ADAPTER_TOP + 2.5, ADAPTER_TOP + 12.5), ("J1001",)),
    ("J1001 lead to the gland", (gx - 3.5, gx + 3.5, 120.0, yb - 0.5, gz - 3.5, gz + 3.5), ("J1001",)),
    # J1503, Harwin Gecko latched female G125-2040696L0 mated (8.05 max mated height) [E: 8.0 x 6.6 plan]
    ("J1503 Gecko female, mated", (jx - 4.0, jx + 4.0, jy - 3.3, jy + 3.3, ADAPTER_TOP + 4.9, ADAPTER_TOP + 8.05), ("J1503",)),
    ("J1503 lead, rising", (jx - 2.5, jx + 2.5, jy - 2.0, jy + 2.0, ADAPTER_TOP + 8.05, 20.0), ("J1503",)),
    # the tie-down: a cable-tie mount under the M3 head at the KV260 / adapter corner (-5, -5) [E]
    ("J1503 tie mount at (-5, -5)", (-9.0, -1.0, -9.0, -1.0, ADAPTER_TOP + 2.0, ADAPTER_TOP + 5.0), ("J1503",)),
    # KV260 J12: right-angle 5.5 x 2.5 barrel plug [E: 12 wide, 14 deep from the jack's face, 12 high]
    ("KV260 J12 right-angle plug [E]", (0.5, 12.5, 107.5, 121.5, 0.2, 12.0), ("J12",)),
    # KV260 USB: right-angle USB 3.0 A plugs in the upper ports of U46 and U44 [E: 16 x 14 x 9]
    ("KV260 U46 right-angle USB plug [E]", (58.3, 74.2, 110.9, 124.9, 6.0, 15.5), ("U46",)),
    ("KV260 U44 right-angle USB plug [E]", (77.6, 93.5, 110.9, 124.9, 6.0, 15.5), ("U44",)),
]
# sealed feed-throughs' rear sockets with a right-angle plug in them [E: 22 wide, 16 deep from the wall]
x, z = G["USB_BH"]
ENV.append(("USB feed-through 1, inside [E]", (x - 10.0, x + 10.0, yb - 16.0, yb - 0.5, z - 9.0, z + 9.0), ()))
y, z = G["USB_EAST"]
xe = max(p[0] for p in G["P"])
ENV.append(("USB feed-through 2, inside [E]", (xe - 16.0, xe - 0.5, y - 10.0, y + 10.0, z - 9.0, z + 9.0), ()))
dx, dz = G["DP_BH"]
ENV.append(("KV260 J6 right-angle DP plug [E]", (15.3, 33.1, 109.9, 124.0, 0.5, 9.5), ("J6",)))
ENV.append(("DP feed-through, inside [E]", (dx - 10.0, dx + 10.0, yb - 16.0, yb - 0.5, dz - 9.0, dz + 9.0), ()))
ax, az = G["ADAR_BH"]
ENV.append(("ADAR M12 17-pin receptacle, inside [E]", (ax - 8.0, ax + 8.0, yb - 22.0, yb - 0.5, az - 7.0, az + 7.0), ()))
# J1103 to it: the ribbon's IDC plug on the header (11.4 + 9 high [E]), the ribbon over the board under the lid,
# down behind the board edge to the receptacle's rear
j = part_bb("J1103")
ENV.append(("J1103 ribbon plug [E]", (j[0], j[3], j[1], j[4], j[5], j[5] + 9.0), ("J1103",)))
ENV.append(("J1103 ribbon to the wall [E]", (j[0], j[3], j[4] - 5.0, yb - 22.0, 23.0, 25.0), ()))
ENV.append(("J1103 ribbon, down to the M12 [E]", (ax - 8.0, ax + 8.0, yb - 26.0, yb - 22.0, az + 7.0, 25.0), ()))
cx, cz = G["CAN_BH"]
ENV.append(("6-way CAN/GPS receptacle, inside [E]", (cx - 10.0, cx + 10.0, yb - 22.0, yb - 0.5, cz - 8.0, cz + 8.0), ()))
vy, vz = G["VENT"]
xe = max(p[0] for p in G["P"])
ENV.append(("vent, inside nut [E]", (xe - 6.0, xe - 0.5, vy - 9.0, vy + 9.0, vz - 9.0, vz + 9.0), ()))
# outside: the cable plugs and their bend room (30 mm past the head) [E]
for ref in ("J901", "J902", "J903"):
    b = part_bb(ref)
    yc = (b[1] + b[4]) / 2
    ENV.append((f"{ref} cable plug, outside [E]", (b[0] - 30.0, b[0] - 0.5, yc - 11.0, yc + 11.0, ADAPTER_TOP - 3.2, ADAPTER_TOP + 16.0), (ref,)))
b = part_bb("J961")
xc = (b[0] + b[3]) / 2
ENV.append(("J961 cable plug, in the notch [E]", (xc - 7.0, xc + 7.0, b[4] + 0.5, b[4] + 30.0, ADAPTER_TOP - 0.8, ADAPTER_TOP + 14.0), ("J961",)))
b = part_bb("J1201")
xc = (b[0] + b[3]) / 2
ENV.append(("J1201 H-MTD cable plug, outside [E]", (xc - 8.0, xc + 8.0, b[1] - 30.0, b[1] - 0.5, ADAPTER_TOP + 1.0, ADAPTER_TOP + 17.0), ("J1201",)))

board_samples = {}
for name, (t, vs) in btrees.items():
    board_samples[name] = (t, vs)
case_samples = {n: (t, vs) for n, (t, vs) in case.items()}
groups = {o.name: top_group(o) for o in board_meshes}
print()
for label, (x0, x1, y0, y1, z0, z1), own in ENV:
    e = box_tree(x0, x1, y0, y1, z0, z1)
    res = [f"{n}: " + ("OVERLAP" if c[0] else f"{c[1]:.2f} mm") for n, c in ((n, clearance(e, s)) for n, s in case_samples.items())]
    worst = []
    for name, s in board_samples.items():
        g = groups[name]
        if any(g.split(".")[0].startswith(r) or name.startswith(r) for r in own):
            continue
        ov = len(e[0].overlap(s[0]))
        if ov:
            worst.append((g, name, ov))
    parts = sorted({g.split(".")[0] for g, _, _ in worst})
    print(f"{label:40s} {' | '.join(res)} | boards: " + (("OVERLAP " + ", ".join(parts[:8])) if worst else "clear"))
