from pathlib import Path
import math,os
exec(Path("cad/render.py").read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=20
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=92
sc.render.resolution_x=1400
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights:light.energy*=1.45
base=imp("v25/Base_PointDown_Hexagons4",(.17,.15,.12),w=0)
lid=imp("v25/Lid_Hexagons_Hexagons4",(.22,.18,.13),w=0)
lid.rotation_euler.x=math.pi
lid.location=(0,0,.0296)
def save(name,pos,span,height,target):
    cam.location=pos;cam.data.ortho_scale=span;aim(cam,target)
    sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath("renders/V25-"+name+".jpg")
    b.render.render(write_still=True)
save("Continuous",(.08,-.34,.24),.199,660,(0,0,.014))
save("Seam-detail",(0,-.27,.12),.047,920,(.052,-.016,.015))
lid.location.z+=.008
save("Seam-open",(.07,-.26,.16),.092,760,(.045,0,.019))

lid.location.z-=.008
base.data.materials.clear();base.data.materials.append(mat("Teal",(.045,.165,.175)))
lid.data.materials.clear();lid.data.materials.append(mat("Copper",(.56,.22,.105)))
save("Two-tone",(.08,-.34,.24),.199,660,(0,0,.014))
