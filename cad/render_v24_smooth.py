"""Render the V24 smooth-sides and blank-top options from actual STL parts."""
from pathlib import Path
import math, os
studio=Path(__file__).resolve().parent/"render.py"
exec(studio.read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=16
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=90
sc.render.resolution_x=1350
sc.render.resolution_y=660
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights:light.energy*=1.45
cam.location=(.08,-.34,.24)
cam.data.ortho_scale=.199
aim(cam,(0,0,.014))
def show(name,base_name,lid_name):
    base=imp("v24/"+base_name,(.045,.165,.175),w=0)
    lid=imp("v24/"+lid_name,(.56,.22,.105),w=0)
    lid.rotation_euler.x=math.pi
    lid.location=(0,0,.0296)
    sc.render.filepath=os.path.abspath("renders/V24-"+name+".jpg")
    b.render.render(write_still=True)
    base.hide_render=lid.hide_render=True
show("Smooth","Base_PointDown_None4","Lid_None_None4")
show("Smooth-Hexagons","Base_PointDown_None4","Lid_Hexagons_None4")
show("Smooth-Lorean","Base_PointDown_None4","Lid_Lorean_None4")
show("Hexagon-Sides","Base_PointDown_Hexagons4","Lid_None_Hexagons4")
