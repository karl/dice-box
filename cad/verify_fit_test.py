"""Regression checks for the default unconnected fit-test build plate."""
import json
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile
import numpy as np
import manifold3d as m
from build123d import import_step, Pos
from verify import mesh
from fit_test import make_holders, layout, OUT
from fit_package import PROJECT, TEMPLATE
from model import make_seats, make_fit_group
from geometry import volume
from parameters import Dimensions

def verify():
    p=Dimensions()
    dice,tools=make_seats(p)
    h=make_holders(p,dice,tools)
    placed=layout(h)
    assert len(h)==7
    assert [x.key for x in h]==["D4_Relief","D4_Plain","D6","D8","D10","D12","D20"]
    assert abs(volume(dice[3].cut(Pos(p.dice_centres[3]-p.dice_centres[4],0,0)*dice[4])))<1e-5
    ref=sum(make_fit_group(p,tools,i).volume for i in range(2))
    assert sum(x.shape.volume for x in h)<ref
    print("Volume reduction", round(100*(1-sum(x.shape.volume for x in h)/ref),2),"%")
    parts=[]
    with ZipFile(PROJECT) as z, ZipFile(TEMPLATE) as original:
        assert z.testzip() is None
        assert z.read("Metadata/project_settings.config")==original.read("Metadata/project_settings.config")
        assert not any("custom_gcode" in n or n.endswith(".gcode") for n in z.namelist())
        r=ET.fromstring(z.read("3D/3dmodel.model"))
        objects=r.findall(".//{*}resources/{*}object")
        build=r.findall(".//{*}build/{*}item")
        config=ET.fromstring(z.read("Metadata/model_settings.config"))
        assert len(objects)==len(build)==len(config.findall("object"))==7
        assert len(config.findall("plate"))==1
        assert len(config.findall("plate/model_instance"))==7
        assert len({i.get("objectid") for i in build})==7
        for item,obj,holder,laid in zip(build,objects,h,placed):
            assert item.get("objectid")==obj.get("id")
            comp=obj.find(".//{*}component")
            path=next(v for k,v in comp.attrib.items() if k.endswith("}path"))
            model=ET.fromstring(z.read(path.lstrip("/")))
            mesh_obj=model.find(".//{*}object")
            assert mesh_obj.get("id")==comp.get("objectid")
            vertices=np.array([[float(v.get(a)) for a in ("x","y","z")] for v in mesh_obj.findall(".//{*}vertex")],dtype=np.float32)
            tris=np.array([[int(t.get(a)) for a in ("v1","v2","v3")] for t in mesh_obj.findall(".//{*}triangle")],dtype=np.uint32)
            part=m.Manifold(m.Mesh(vertices,tris))
            assert part.status()==m.Error.NoError and len(part.decompose())==1,holder.key
            stl=mesh(OUT/(holder.key+".stl"))
            assert len(stl.decompose())==1
            assert abs(stl.volume()-part.volume())<.02
            assert abs(holder.shape.volume-stl.volume())<.25
            trans=np.array(list(map(float,item.get("transform").split())))
            assert np.allclose(trans[:9],np.eye(3).ravel())
            bb=part.translate(trans[-3:]).bounding_box()
            target=laid.shape.bounding_box()
            assert np.allclose(bb,[target.min.X+90,target.min.Y+90,0,target.max.X+90,target.max.Y+90,target.max.Z],atol=.01)
            assert bb[0]>0 and bb[1]>0 and bb[3]<180 and bb[4]<180
            parts.append(bb)
            prev=stl.slice(.001)
            worst=0
            for height in np.arange(.2,bb[5],.2):
                curr=stl.slice(height)
                worst=max(worst,(curr-prev.offset(.215,quality=32)).area())
                prev=curr
            assert worst<.08,(holder.key,worst)
            print(holder.key,"closed mesh, plate bounds, overhang OK",round(worst,6),flush=True)
        for a,b in combinations(parts,2):
            assert max(b[0]-a[3],a[0]-b[3],b[1]-a[4],a[1]-b[4])>=6.99
    with TemporaryDirectory() as tmp, ZipFile(OUT/"Lorean_V16_Fit_Separate_STEP.zip") as z:
        assert z.testzip() is None
        for holder in h:
            path=Path(tmp)/(holder.key+".step")
            path.write_bytes(z.read(path.name))
            shape=import_step(path)
            assert shape.is_valid and len(shape.solids())==1
            assert abs(shape.volume-holder.shape.volume)<.001
    print("All seven independent fit holders verified.")

if __name__=="__main__":
    verify()
