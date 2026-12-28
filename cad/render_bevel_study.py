"""Matched camera comparisons of the actual V29 prototype meshes."""
from pathlib import Path
import math,os
exec((Path(__file__).resolve().parent/"render.py").read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=20
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=91
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights:light.energy*=1.45
teal=(.045,.165,.175);copper=(.56,.22,.105)

def save(name,pos,span,height,target,width=1100):
    cam.location=pos;cam.data.ortho_scale=span
    if pos[0]==pos[1]==0:cam.rotation_euler=(0,0,0)
    else:aim(cam,target)
    sc.render.resolution_x=width;sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath("renders/V29-"+name+".jpg")
    b.render.render(write_still=True)

def case(folder):
    base=imp(folder+"/Base_FlatBase_Hexagons4",teal,w=0)
    lid=imp(folder+"/Lid_Hexagons_Hexagons4",copper,w=0)
    lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
    return base,lid

for key in ("AlignedStandard","AlignedFine","Framed"):
    base,lid=case("bevel-study/"+key)
    save(key+"-Corner",(.25,-.27,.22),.058,950,(.082,-.005,.014))
    save(key+"-Roof",(0,0,.4),.188,300,(0,0,.014))
    save(key+"-Overview",(.13,-.34,.27),.199,570,(0,0,.014))
    if key=="AlignedStandard":
        save(key+"-End",(.38,-.025,.25),.052,900,(.086,0,.014))
    for obj in (base,lid):bpy.data.objects.remove(obj,do_unlink=True)
