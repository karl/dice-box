"""Render the revised D20 pocket from directly above and in perspective."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

studio=Path(__file__).resolve().parent/"render.py"
exec(studio.read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=18
sc.render.resolution_x=1400
keys=["D4_Plain","D6","D8","D10","D12","D20"]
def save(name,pos,span,ht,target,top=False):
    cam.location=pos
    cam.data.ortho_scale=span
    if top:
        cam.rotation_euler=(0,0,0)
    else:
        aim(cam,target)
    sc.render.resolution_y=ht
    sc.render.filepath=os.path.abspath("renders/V19-CAD-"+name+".png")
    b.render.render(write_still=True)

if not os.environ.get("DICE_RENDER_FIT_ONLY"):
    base=imp("v19/Base4",(.032,.125,.139),w=.035)
    save("Top",(0,0,.38),.23,400,(0,0,0),top=True)
    sc.render.resolution_x=800
    save("D20",(0.076,0,.30),.046,650,(.076,0,0),top=True)
    sc.render.resolution_x=1400
    lid=imp("v19/Lorean4",(.56,.187,.069),y=.054,w=.025)
    save("Case",(.074,-.32,.57),.242,700,(0,.026,.009))
    base.hide_render=True
    lid.hide_render=True
if os.environ.get("DICE_RENDER_CASE_ONLY"):
    raise SystemExit
with ZipFile("projects/Lorean_V19_CAD_Fit.3mf") as z:
    root=ET.fromstring(z.read("3D/3dmodel.model"))
    items=root.findall(".//{*}build/{*}item")
for key,item in zip(keys,items):
    x,y,_=map(float,item.get("transform").split()[-3:])
    imp("v19/fit-separate/"+key,(.033,.14,.15),x=(x-90)/1000,y=(y-90)/1000,w=.025)
save("Fit",(0,-.14,.32),.119,850,(0,0,.006))
