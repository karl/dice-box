"""V26 previews from actual generated meshes. Run from repository root."""
from pathlib import Path
import math,os
exec((Path(__file__).resolve().parent/"render.py").read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=24
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=92
sc.render.resolution_x=1200
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights: light.energy*=1.45
teal=(.045,.165,.175)
copper=(.56,.22,.105)
purple=(.19,.08,.38)

def save(name,pos,span,height,target):
    cam.location=pos
    cam.data.ortho_scale=span
    aim(cam,target)
    sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath("renders/V26-"+name+".jpg")
    b.render.render(write_still=True)

def case_mesh(name,color):
    return imp("v26/"+name,color,w=0)

def closed(outside,top,name,detail=False):
    base=case_mesh("Base_FlatBase_"+outside+"4",teal)
    lid=case_mesh("Lid_"+top+"_"+outside+"4",copper)
    lid.rotation_euler.x=math.pi
    lid.location=(0,0,.0296)
    save(name,(.08,-.34,.24),.199,580,(0,0,.014))
    if detail:
        save("Corner-Detail",(.25,-.27,.22),.056,1000,(.082,-.005,.014))
    bpy.data.objects.remove(base,do_unlink=True)
    bpy.data.objects.remove(lid,do_unlink=True)

closed("Hexagons","Lorean","Default")
closed("Hexagons","Hexagons","Hexagons",detail=True)
closed("Hexagons","None","Hexagon-Sides")
closed("None","None","Smooth")
closed("None","Lorean","Smooth-Lorean")
closed("None","Hexagons","Smooth-Hexagons")

for orientation in ("FlatBase","PointDown"):
    base=case_mesh("Base_"+orientation+"_Hexagons4",teal)
    dice=[case_mesh(k,purple) for k in
          ("D4_"+orientation,"D6","D8","D10","Percentile","D12","D20")]
    save("D4-"+orientation,(.07,-.35,.55),.205,590,(0,0,.01))
    if orientation=="FlatBase":
        save("D4-FlatBase-Detail",(-.15,-.2,.22),.067,840,(-.067,0,.014))
    for obj in (base,*dice):
        bpy.data.objects.remove(obj,do_unlink=True)
