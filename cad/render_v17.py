"""Render the six calibrated holders and the V17 base with its unchanged lid."""
from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

studio=Path(__file__).resolve().parent/"render.py"
exec(studio.read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=18
sc.render.resolution_x=1200
keys=["D4_Plain","D6","D8","D10","D12","D20"]
with ZipFile("projects/Lorean_V17_CAD_Fit.3mf") as z:
    root=ET.fromstring(z.read("3D/3dmodel.model"))
    items=root.findall(".//{*}build/{*}item")
holders=[]
for key,item in zip(keys,items):
    x,y,_=map(float,item.get("transform").split()[-3:])
    holders.append(imp("v17/fit-separate/"+key,(.033,.14,.15),x=(x-90)/1000,y=(y-90)/1000,w=.025))
def save(name,pos,span,ht,target):
    cam.location=pos
    cam.data.ortho_scale=span
    aim(cam,target)
    sc.render.resolution_y=ht
    sc.render.filepath=os.path.abspath("renders/V17-CAD-"+name+".png")
    b.render.render(write_still=True)
if not os.environ.get("DICE_RENDER_CASE_ONLY"):
    save("Fit",(0,-.14,.32),.119,850,(0,0,.006))
# Second view demonstrates the revised full-case seats.
for x in holders:x.hide_render=True
if Path("cad/exports/v17/Base4.stl").exists():
    imp("v17/Base4",(.032,.125,.139),w=.035)
    imp("v17/Lorean4",(.56,.187,.069),y=.054,w=.025)
    save("Case",(.074,-.32,.57),.242,690,(0,.026,.009))
