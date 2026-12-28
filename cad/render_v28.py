"""V28 D4 seat previews using the generated meshes. Exterior unchanged."""
from pathlib import Path
import math,os
exec((Path(__file__).resolve().parent/"render.py").read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=24
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=92
sc.render.resolution_x=1200
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights:light.energy*=1.45
teal=(.045,.165,.175);purple=(.19,.08,.38)

def save(name,pos,span,height,target):
    cam.location=pos
    cam.data.ortho_scale=span
    aim(cam,target)
    sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath("renders/V28-"+name+".jpg")
    b.render.render(write_still=True)

base=imp("v28/Base_FlatBase_Hexagons4",teal,w=0)
dice=[imp("v28/"+k,purple,w=0) for k in
      ("D4_FlatBase","D6","D8","D10","Percentile","D12","D20")]
save("Open",(.07,-.35,.55),.205,590,(0,0,.01))
save("D4-Detail",(-.138,-.20,.16),.069,850,(-.063,0,.013))
save("D4-Side",(-.064,-.30,.018),.063,720,(-.064,0,.014))
for obj in (base,*dice):bpy.data.objects.remove(obj,do_unlink=True)
for key,folder in (("Sloped","fit-separate"),("Level","fit-level")):
    h=imp("v28/"+folder+"/D4_FlatBase",teal,w=0)
    save("D4-Fit-"+key,(.05,-.065,.083),.04,1000,(0,0,.005))
    bpy.data.objects.remove(h,do_unlink=True)
