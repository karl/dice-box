"""Render the real grooved print geometry, with no shader texture."""
from pathlib import Path
import math, os
studio=Path(__file__).resolve().parent/"render.py"
exec(studio.read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=24
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=92
sc.render.resolution_x=1600
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights:light.energy*=1.45
base=imp("v23/Base4",(.045,.165,.175),w=0)
lid=imp("v23/Lorean4",(.56,.22,.105),w=0)
lid.rotation_euler.x=math.pi
lid.location=(0,0,.0296)

def save(name,pos,span,height,target):
    cam.location=pos
    cam.data.ortho_scale=span
    aim(cam,target)
    sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath("renders/V23-Honeycomb-"+name+".jpg")
    b.render.render(write_still=True)

save("Front",(.11,-.31,.21),.201,620,(0,0,.014))
save("Back",(-.19,.27,.18),.195,680,(0,0,.014))
save("Corner",(.19,-.16,.10),.078,980,(.071,0,.014))
save("End",(.24,.09,.12),.10,900,(.075,0,.014))
