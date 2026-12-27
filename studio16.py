import bpy, math, os
from mathutils import Vector

b = bpy.ops
b.object.select_all(action="SELECT")
b.object.delete(use_global=False)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 12
sc.cycles.use_denoising = False
sc.render.resolution_x = 1560
sc.render.resolution_y = 1100
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.world.color = (0.32, 0.34, 0.4)
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"


def mat(name, col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Roughness"].default_value = 0.42
    if name in ["Lorean"]:
        bs.inputs["Metallic"].default_value = 0.30
    return m


def aim(o, target=(0, 0, 0.008)):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


b.mesh.primitive_plane_add(size=8, location=(0, 0, -0.00005))
bpy.context.object.data.materials.append(mat("paper", (0.115, 0.126, 0.135)))
for pos, size, power in [
    ((-0.14, -0.15, 0.28), 0.19, 1.5),
    ((0.19, 0.05, 0.2), 0.16, 0.68),
    ((0, 0.16, 0.1), 0.14, 0.45),
]:
    b.object.light_add(type="AREA", location=pos)
    o = bpy.context.object
    o.data.energy = power
    o.data.shape = "DISK"
    o.data.size = size
    aim(o)
b.object.camera_add(location=(0.17, -0.38, 0.44))
cam = bpy.context.object
sc.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = 0.266
cam.data.clip_start = 0.001
aim(cam)
sc.cycles.samples = 8
sc.render.resolution_x = 1800
sc.render.resolution_y = 1710
sc.world.color = (0.16, 0.18, 0.22)
for light in bpy.data.lights:
    light.energy *= 0.46
b.object.light_add(type="AREA", location=(-0.22, -0.12, 0.117))
o = bpy.context.object
o.data.energy = 0.62
o.data.size = 0.115
aim(o)


def imp(n, col, y=0, x=0, z=0, w=0.1):
    b.wm.stl_import(filepath=os.path.abspath("v16/" + n + ".stl"), global_scale=0.001)
    o = bpy.context.object
    o.name = n
    o.location = (x, y, z)
    o.data.materials.append(mat(n, col))
    be = o.modifiers.new("Edge", "BEVEL")
    be.width = w * 0.001
    be.segments = 4
    be.use_clamp_overlap = False
    be.angle_limit = 0.55
    return o


def render(n, pos, span, ht, target):
    cam.location = pos
    cam.data.ortho_scale = span
    aim(cam, target)
    sc.render.resolution_y = ht
    sc.render.filepath = os.path.abspath("renders/V16-" + n + ".png")
    b.render.render(write_still=True)


sc.cycles.samples = 8
sc.render.resolution_x = 1580
col = (0.032, 0.125, 0.139)
base = imp("Base3", col, w=0.052)
lid = imp("Lorean3", (0.56, 0.187, 0.069), 0.054, w=0.038)
render("Fitted", (0.074, -0.32, 0.57), 0.242, 960, (0, 0.026, 0.009))
lid.hide_render = True
render("Detail", (0.02, -0.115, 0.24), 0.234, 635, (0, 0, 0.01))
lid.hide_render = True
dice = ["D4", "D6", "D8", "D10", "Percentile", "D12", "D20"]
ds = [imp(n, (0.14, 0.055, 0.38), w=0.58) for n in dice]
render("Seated", (0.045, -0.4, 0.23), 0.236, 605, (0, 0, 0.013))
base.hide_render = True
for i, o in enumerate(ds):
    o.location = (
        0.05225 if i < 3 else -0.03675,
        0.024 if i < 3 else -0.024,
        -0.0082 if i < 3 else -0.0064,
    )
imp("BaseTest", col, 0.024)
imp("LoreanTest", col, -0.024)
render("Gauges", (0.107, -0.37, 0.49), 0.143, 1120, (0, 0, 0.009))
