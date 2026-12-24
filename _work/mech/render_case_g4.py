"""Renders of the Rev09 sealed housing (docs/ENCLOSURE_G4.md), Cycles on the GPU.

    blender -b _work/mech/cache/case_g4.blend --python _work/mech/render_case_g4.py -- closed,back,open [--samples N] [--res WxH]
            [--out DIR]

Writes docs/img/case_g4_<view>.png, or DIR/case_g4_<view>.png.
"""
import bpy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_common as rc

argv = sys.argv[sys.argv.index("--") + 1:]
opt = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
views = argv[0].split(",")
OUT = os.path.abspath(opt("--out", os.path.join(HERE, "..", "..", "docs", "img")))
MM = 0.001
sc, tgt = rc.setup_studio(samples=int(opt("--samples", "192")), res=tuple(int(v) for v in opt("--res", "1920x1200").split("x")),
                          floor_z=-14.0 * MM, remove_rj45_openings=True)

alu = bpy.data.materials.new("bead-blasted aluminium")
alu.use_nodes = True
b = alu.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.42, 0.44, 0.46, 1)
b.inputs["Metallic"].default_value = 1.0
b.inputs["Roughness"].default_value = 0.42
housing = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("g4_") and o.name != "g4_gap_pads"]
print("housing:", [o.name for o in housing])
for o in housing:
    o.data.materials.clear()
    o.data.materials.append(alu)
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))        # flat walls: no blended normals
    if "custom_normal" in o.data.attributes:
        o.data.attributes.remove(o.data.attributes["custom_normal"])
    o.data.update()

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = 50
cam.data.clip_start = 0.005
c = cam.constraints.new("TRACK_TO")
c.target, c.track_axis, c.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
# view: camera, target (mm), lid lift (mm; None hides the lid)
VIEWS = {
    "closed": ((-330, -270, 210), (2, 48, 12), 0),
    "back": ((250, 460, 230), (5, 55, 12), 0),
    "open": ((-260, -270, 300), (0, 50, 5), None),
    "west": ((-330, -40, 90), (-90, 45, 12), 0),
    "seal": ((-300, -60, 190), (-108, 48, 10), "exploded"),        # the west panel lifted, the lid off
}
lid = bpy.data.objects["g4_lid"]
extra = [o for o in (bpy.data.objects.get("g4_gap_pads"),) if o]
z0 = lid.location.z
for v in views:
    pos, t, lift = VIEWS[v]
    cam.location = [k * MM for k in pos]
    tgt.location = [k * MM for k in t]
    for o in [lid] + extra:
        o.hide_render = lift in (None, "exploded")
    lid.location.z = z0 + (lift if isinstance(lift, int) else 0) * MM
    bpy.data.objects["g4_panel_west"].location.z = 38 * MM if lift == "exploded" else 0
    sc.render.filepath = os.path.join(OUT, f"case_g4_{v}.png")
    bpy.ops.render.render(write_still=True)
    print("written", sc.render.filepath)
