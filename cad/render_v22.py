"""Physical-size orthographic previews from the exported compact CAD meshes."""
from pathlib import Path
studio=Path(__file__).resolve().parent/"render.py"
exec(studio.read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=24
sc.cycles.use_denoising=False
sc.render.resolution_x=1600
sc.world.color=(.32,.34,.38)
for light in bpy.data.lights:
    light.energy*=1.7

def save(name,pos,span,height,target,top=False):
    cam.location=pos
    cam.data.ortho_scale=span
    if top:cam.rotation_euler=(0,0,0)
    else:aim(cam,target)
    sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath("renders/V22-CAD-"+name+".png")
    b.render.render(write_still=True)

base=imp("v22/Base4",(.045,.165,.175),w=.025)
for n in ("D4","D6","D8","D10","Percentile","D12","D20"):
    imp("v22/"+n,(.21,.09,.48),w=.10)
save("Top",(0,0,.33),.195,485,(0,0,0),top=True)
save("Angle",(.060,-.25,.31),.198,640,(0,0,.011))
for obj in bpy.data.objects:
    if obj.name.startswith("v22/") and obj!=base:obj.hide_render=True
save("Empty-Top",(0,0,.33),.195,485,(0,0,0),top=True)
