"""V19 regression: exactly one 180-degree pocket rotation, no other changes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import combinations
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
import manifold3d as m
from build123d import import_step
from parameters import Dimensions, V18
from dice import make_dice
from verify import mesh
from verify_v18 import verify_mouths

ROOT=Path(__file__).resolve().parent.parent
PREV=ROOT/"cad/exports/v18"
EX=ROOT/"cad/exports/v19"
p=Dimensions()
x=p.dice_centres[-1]

def diff(a,b):
    return (a-b).volume()+(b-a).volume()

def object_mesh(z,path):
    root=ET.fromstring(z.read(path))
    v=np.array([[float(n.get(k)) for k in ("x","y","z")] for n in root.findall(".//{*}vertex")],dtype=np.float32)
    f=np.array([[int(n.get(k)) for k in ("v1","v2","v3")] for n in root.findall(".//{*}triangle")],dtype=np.uint32)
    part=m.Manifold(m.Mesh(v,f))
    assert part.status()==m.Error.NoError
    return part

def verify():
    old,new=make_dice(V18),make_dice(p)
    for n,a,b in zip(p.dice_names,old,new):
        expected=a.copy()
        if n=="D20":
            expected[:,0]=2*x-expected[:,0]
            expected[:,1]*=-1
        assert np.allclose(expected,b,atol=1e-7),n
        assert np.allclose(a[:,2],b[:,2],atol=1e-8),n
    print("Exact D20 XY half-turn; other dice unchanged",flush=True)

    # A rectangular region around only the D20, fully inside the body.
    # A 180-degree rotation of the V18 material in this region must equal
    # V19, while every point elsewhere remains the same.
    clip=m.Manifold.cube((27.6,28,17.6)).translate((x-13.8,-14,0))
    with ZipFile(EX/"Lorean_V19_CAD_STEP.zip") as steps, TemporaryDirectory() as tmp:
        assert steps.testzip() is None
        for w in (3,4):
            oldbase=mesh(PREV/f"Base{w}.stl")
            base=mesh(EX/f"Base{w}.stl")
            assert base.bounding_box()==oldbase.bounding_box()
            assert len(base.decompose())==1
            assert diff(base-clip,oldbase-clip)<.015
            turned=(oldbase^clip).rotate((0,0,180)).translate((2*x,0,0))
            assert diff(base^clip,turned)<.025
            assert diff(base,oldbase)>1.
            verify_mouths(base)
            lid_name=f"Lorean{w}.stl"
            assert (EX/lid_name).read_bytes()==(PREV/lid_name).read_bytes()
            lid=mesh(EX/lid_name).rotate((180,0,0)).translate((0,0,2*p.half_height))
            assert (base^lid).volume()<.001
            for n in p.dice_names:
                d=mesh(EX/(n+".stl"))
                assert (base^d).volume()+(lid^d).volume()<.001,n
            path=Path(tmp)/f"Base{w}.step"
            path.write_bytes(steps.read(path.name))
            native=import_step(path)
            assert native.is_valid and len(native.solids())==1 and abs(native.volume-base.volume())<.5
            with ZipFile(ROOT/"projects"/f"Lorean_V19_CAD_10x{w}x2.3mf") as z, ZipFile(ROOT/"projects"/f"Lorean_V18_CAD_10x{w}x2.3mf") as prev:
                assert z.testzip() is None
                for filename in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml","3D/Objects/object_3.model"):
                    assert z.read(filename)==prev.read(filename),filename
                assert abs(object_mesh(z,"3D/Objects/object_2.model").volume()-base.volume())<.05
                pauses=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
                assert [n.get("top_z") for n in pauses.findall("plate/layer")]==["17.4","14.6"]
            print(f"{w} mm version verified; only D20 cavity changed",flush=True)

    keys=["D4_Plain","D6","D8","D10","D12","D20"]
    with ZipFile(ROOT/"projects/Lorean_V19_CAD_Fit.3mf") as z, ZipFile(ROOT/"projects/Lorean_V18_CAD_Fit.3mf") as prev:
        assert z.testzip() is None
        assert z.read("Metadata/project_settings.config")==prev.read("Metadata/project_settings.config")
        assert not any("custom_gcode" in n or n.endswith(".gcode") for n in z.namelist())
        root=ET.fromstring(z.read("3D/3dmodel.model"))
        items=root.findall(".//{*}build/{*}item")
        assert len(items)==6
        bounds=[]
        for i,(key,item) in enumerate(zip(keys,items),start=1):
            original=mesh(PREV/"fit-separate"/(key+".stl"))
            target=mesh(EX/"fit-separate"/(key+".stl"))
            if key=="D20":
                original=original.rotate((0,0,180))
            error=diff(target,original)
            assert error<.025,(key,error)
            assert len(target.decompose())==1
            part=object_mesh(z,f"3D/Objects/object_{i}.model")
            bb=target.bounding_box()
            centre=(np.asarray(bb[:3])+np.asarray(bb[3:]))/2
            assert diff(part,target.translate(-centre))<.025
            placed=part.translate(tuple(map(float,item.get("transform").split()[-3:])))
            pos=placed.bounding_box()
            assert pos[0]>=0 and pos[1]>=0 and pos[3]<=180 and pos[4]<=180 and abs(pos[2])<.001
            bounds.append(pos)
            print(key,"fit holder verified",flush=True)
        for a,b in combinations(bounds,2):
            assert max(b[0]-a[3],a[0]-b[3],b[1]-a[4],a[1]-b[4])>=6.99
    print("V19 rotation, unaffected geometry, plate and pauses verified.",flush=True)

if __name__=="__main__":
    verify()
