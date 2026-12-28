"""Actual generated V27 prototype and V26 comparison renders."""
from pathlib import Path
import math,os
exec((Path(__file__).resolve().parent/"render.py").read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=24
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=91
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights:light.energy*=1.45
teal=(.045,.165,.175);copper=(.56,.22,.105)

def save(name,pos,span,height,target,width=1200):
    cam.location=pos
    cam.data.ortho_scale=span
    if pos[0]==pos[1]==0:cam.rotation_euler=(0,0,0)
    else:aim(cam,target)
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath("renders/"+name+".jpg")
    b.render.render(write_still=True)

def case(folder):
    base=imp(folder+"/Base_FlatBase_Hexagons4",teal,w=0)
    lid=imp(folder+"/Lid_Hexagons_Hexagons4",copper,w=0)
    lid.rotation_euler.x=math.pi
    lid.location=(0,0,.0296)
    return base,lid

base,lid=case("square-study")
save("V27-SquareStudy-Overview",(.13,-.34,.27),.199,620,(0,0,.014))
save("V27-SquareStudy-Corner",(.25,-.27,.22),.058,1000,(.082,-.005,.014))
save("V27-SquareStudy-End",(.38,-.025,.25),.052,1000,(.086,0,.014))
save("V27-SquareStudy-Roof",(0,0,.4),.188,320,(0,0,.014))
for obj in (base,lid):bpy.data.objects.remove(obj,do_unlink=True)
base,lid=case("v26")
save("V26-Chamfer-Comparison",(.25,-.27,.22),.058,1000,(.082,-.005,.014))
