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
from fit_test import make_holders, layout, OUT, LEGACY_OUT, V17_OUT, V18_OUT, V19_OUT, V20_OUT, V21_OUT, V22_OUT
from fit_package import PROJECT, TEMPLATE, LEGACY_PROJECT, V17_PROJECT, V18_PROJECT, V19_PROJECT, V20_PROJECT, V21_PROJECT, V22_PROJECT
from model import make_seats, make_fit_group
from geometry import volume
from parameters import Dimensions, V16, V17, V18, V19, V20, V21, V22

def verify(p=Dimensions()):
    output=OUT if p.revision==23 else V22_OUT if p.revision==22 else V21_OUT if p.revision==21 else V20_OUT if p.revision==20 else V19_OUT if p.revision==19 else V18_OUT if p.revision==18 else V17_OUT if p.revision==17 else LEGACY_OUT
    project=PROJECT if p.revision==23 else V22_PROJECT if p.revision==22 else V21_PROJECT if p.revision==21 else V20_PROJECT if p.revision==20 else V19_PROJECT if p.revision==19 else V18_PROJECT if p.revision==18 else V17_PROJECT if p.revision==17 else LEGACY_PROJECT
    dice,tools=make_seats(p)
    h=make_holders(p,dice,tools)
    placed=layout(h)
    keys=["D4_Plain","D6","D8","D10","D12","D20"]
    if not p.plain_d4:
        keys.insert(0,"D4_Relief")
    assert [x.key for x in h]==keys
    count=len(h)
    if p.plain_d4:
        assert all(abs(x.shape.bounding_box().max.Z-(p.mouth_z-p.fit_floor))<1e-5 for x in h)
        # Check the observed D4/D20 top heights from the previous print,
        # converted to the new common reference and corrected seat depth.
        # D20 is provisional because the width change can affect seating.
        assert abs(21.5 + 8.2 - (V20.fit_floor if p.revision>=21 else p.fit_floor) - p.seat_drops[0] - p.fit_target_height)<1e-5
        assert abs(22.5 + 6.4 - (V20.fit_floor if p.revision>=21 else p.fit_floor) - p.seat_drops[6] - p.fit_target_height - (1.0 if p.revision>=20 else 0.0))<1e-5
        for holder,i in zip(h,[0,1,2,3,5,6]):
            assert abs(holder.die.bounding_box().max.Z+p.seat_drops[i]-p.fit_target_height)<1e-5
    assert abs(volume(dice[3].cut(Pos(p.dice_centres[3]-p.dice_centres[4],0,0)*dice[4])))<1e-5
    print("Solid volume", round(sum(x.shape.volume for x in h),2),"mm³",flush=True)
    parts=[]
    with ZipFile(project) as z, ZipFile(TEMPLATE) as original:
        assert z.testzip() is None
        assert z.read("Metadata/project_settings.config")==original.read("Metadata/project_settings.config")
        assert not any("custom_gcode" in n or n.endswith(".gcode") for n in z.namelist())
        r=ET.fromstring(z.read("3D/3dmodel.model"))
        objects=r.findall(".//{*}resources/{*}object")
        build=r.findall(".//{*}build/{*}item")
        config=ET.fromstring(z.read("Metadata/model_settings.config"))
        assert len(objects)==len(build)==len(config.findall("object"))==count
        assert len(config.findall("plate"))==1
        assert len(config.findall("plate/model_instance"))==count
        assert len({i.get("objectid") for i in build})==count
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
            stl=mesh(output/(holder.key+".stl"))
            assert len(stl.decompose())==1
            if p.revision>=18:
                # The independently rotated pockets must have a continuous
                # top rim, not an opening clipped by the old group bounds.
                from shapely import Polygon
                from shapely.affinity import scale
                loops=stl.slice(holder.shape.bounding_box().max.Z-.15).to_polygons()
                assert len(loops)==2,(holder.key,len(loops))
                a,b=sorted([Polygon(x) for x in loops],key=lambda poly:poly.area,reverse=True)
                assert a.exterior.distance(b.exterior)>.8,holder.key
                assert b.hausdorff_distance(scale(b,xfact=1,yfact=-1,origin=(0,0)))<.015,holder.key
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
    with TemporaryDirectory() as tmp, ZipFile(output/(f"Lorean_V{p.revision}_Fit_STEP.zip" if p.revision>=17 else "Lorean_V16_Fit_Separate_STEP.zip")) as z:
        assert z.testzip() is None
        for holder in h:
            path=Path(tmp)/(holder.key+".step")
            path.write_bytes(z.read(path.name))
            shape=import_step(path)
            assert shape.is_valid and len(shape.solids())==1
            assert abs(shape.volume-holder.shape.volume)<.001
    print(f"All {count} independent fit holders verified.")

if __name__=="__main__":
    import sys
    verify(V16 if "--legacy-v16" in sys.argv else V17 if "--legacy-v17" in sys.argv else V18 if "--legacy-v18" in sys.argv else V19 if "--legacy-v19" in sys.argv else V20 if "--legacy-v20" in sys.argv else V21 if "--legacy-v21" in sys.argv else V22 if "--legacy-v22" in sys.argv else Dimensions())

