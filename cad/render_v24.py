"""Blender renders of the actual printed geometry, not a shader texture."""
from pathlib import Path
import math, os
studio=Path(__file__).resolve().parent/"render.py"
exec(studio.read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=10
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=90
sc.render.resolution_x=1350
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights:light.energy*=1.45
base=imp("v24/Base_PointDown_Hexagons4",(.045,.165,.175),w=0)
lid=imp("v24/Lid_Lorean_Hexagons4",(.56,.22,.105),w=0)
lid.rotation_euler.x=math.pi
lid.location=(0,0,.0296)
def save(name,pos,span,height,target):
    cam.location=pos
    cam.data.ortho_scale=span
    aim(cam,target)
    sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath("renders/V24-"+name+".jpg")
    b.render.render(write_still=True)
save("Lorean",(.08,-.34,.24),.199,660,(0,0,.014))
save("Side-detail",(0,-.36,.19),.13,570,(0,0,.014))
lid.hide_render=True
hexlid=imp("v24/Lid_Hexagons_Hexagons4",(.56,.22,.105),w=0)
hexlid.rotation_euler.x=math.pi
hexlid.location=(0,0,.0296)
save("Hexagons",(.08,-.34,.24),.199,660,(0,0,.014))
base.hide_render=hexlid.hide_render=True
flat=imp("v24/Base_FlatBase_Hexagons4",(.045,.165,.175),w=0)
for name in ("D4_FlatBase","D6","D8","D10","Percentile","D12","D20"):
    imp("v24/"+name,(.14,.055,.38),w=.15)
save("Flat-base",(.07,-.35,.55),.205,660,(0,0,.01))
