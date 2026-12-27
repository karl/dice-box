"""Render the actual packaged meshes in their build-plate positions."""
import os
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import bpy

# Reuse the lighting/material/camera setup from the CAD edition.
studio = Path(__file__).resolve().parent / "render.py"
exec(studio.read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples = 18
sc.cycles.use_denoising = False
sc.render.resolution_x = 1200
keys = ["D4_Relief","D4_Plain","D6","D8","D10","D12","D20"]
with ZipFile("projects/Lorean_V16_CAD_Fit_Separate.3mf") as z:
    root = ET.fromstring(z.read("3D/3dmodel.model"))
    items = root.findall(".//{*}build/{*}item")
objs=[]
for key,item in zip(keys,items):
    x,y,_=map(float,item.get("transform").split()[-3:])
    obj=imp("fit-separate/"+key,(.033,.14,.15),x=(x-90)/1000,y=(y-90)/1000,w=.025)
    objs.append(obj)
render("Fit-Separate", (0,-.14,.32), .141, 850, (0,0,.005))
for obj in objs[2:]:obj.hide_render=True
x = (objs[0].location.x+objs[1].location.x)/2
y = objs[0].location.y
render("Fit-D4-Comparison", (x,y-.035,.105), .071, 650, (x,y,.006))
