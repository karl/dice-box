"""Second physical fit feedback: verify exactly three upward seat moves."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import combinations
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
import manifold3d as m
from shapely import Polygon
from build123d import import_step
from parameters import Dimensions, V19
from dice import make_dice
from verify import mesh
from verify_v18 import signed_area, verify_mouths
from verify_v19 import object_mesh, diff

ROOT=Path(__file__).resolve().parent.parent
PREV=ROOT/"cad/exports/v19"
EX=ROOT/"cad/exports/v20"
p=Dimensions()
raises=(0.,0.,0.,.5,.5,0.,1.)

def hole_at(part,z,x):
    polys=[Polygon(a) for a in part.slice(z).to_polygons() if signed_area(a)<0]
    nearest=min(polys,key=lambda a:abs(a.centroid.x-x))
    assert abs(nearest.centroid.x-x)<5.
    return nearest

def verify():
    old,new=make_dice(V19),make_dice(p)
    for name,a,b,dz in zip(p.dice_names,old,new,raises):
        assert np.allclose(a[:,:2],b[:,:2],atol=1e-8),name
        assert np.allclose(a[:,2]+dz,b[:,2],atol=1e-8),name
        assert b[:,2].max()<p.lid_plane,name
        print(name,"seat rise",dz,"nominal lid clearance",round(p.lid_plane-b[:,2].max(),3),flush=True)
    # Regions enclosing only D10, percentile, and D20 cavities.
    regions=[m.Manifold.cube((24,28,17.6)).translate((x-12,-14,0))
             for x in p.dice_centres[3:5]]
    regions.append(m.Manifold.cube((27.6,28,17.6)).translate((p.dice_centres[-1]-13.8,-14,0)))
    clip=regions[0]+regions[1]+regions[2]
    with ZipFile(EX/"Lorean_V20_CAD_STEP.zip") as steps, TemporaryDirectory() as tmp:
        assert steps.testzip() is None
        for w in (3,4):
            oldbase=mesh(PREV/f"Base{w}.stl")
            base=mesh(EX/f"Base{w}.stl")
            assert base.bounding_box()==oldbase.bounding_box()
            assert len(base.decompose())==1
            assert diff(base-clip,oldbase-clip)<.025
            # Raising a swept pocket fills material into its floor,
            # not into a neighboring pocket. Verify local contact sections.
            for i,dz in enumerate(raises):
                if not dz: continue
                for offset in (.25,1.0,2.0):
                    z=old[i][:,2].min()+offset
                    if z+dz>=p.mouth_z-p.flare_height-.02:continue
                    a=hole_at(oldbase,z,p.dice_centres[i])
                    b=hole_at(base,z+dz,p.dice_centres[i])
                    assert a.hausdorff_distance(b)<.015,(p.dice_names[i],z)
            verify_mouths(base)
            lid_name=f"Lorean{w}.stl"
            assert (EX/lid_name).read_bytes()==(ROOT/"cad/exports/v18"/lid_name).read_bytes()
            lid=mesh(EX/lid_name).rotate((180,0,0)).translate((0,0,2*p.half_height))
            assert (base^lid).volume()<.001
            for n in p.dice_names:
                d=mesh(EX/(n+".stl"))
                assert (base^d).volume()+(lid^d).volume()<.001,n
            path=Path(tmp)/f"Base{w}.step"
            path.write_bytes(steps.read(path.name))
            native=import_step(path)
            assert native.is_valid and len(native.solids())==1 and abs(native.volume-base.volume())<.5
            with ZipFile(ROOT/"projects"/f"Lorean_V20_CAD_10x{w}x2.3mf") as z, ZipFile(ROOT/"projects"/f"Lorean_V19_CAD_10x{w}x2.3mf") as prev:
                assert z.testzip() is None
                for filename in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml","3D/Objects/object_3.model"):
                    assert z.read(filename)==prev.read(filename),filename
                assert abs(object_mesh(z,"3D/Objects/object_2.model").volume()-base.volume())<.05
                pauses=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
                assert [n.get("top_z") for n in pauses.findall("plate/layer")]==["17.4","14.6"]
            print(f"{w} mm base: calibrated contact surfaces, unchanged other geometry, lid & pauses verified",flush=True)
    keys=["D4_Plain","D6","D8","D10","D12","D20"]
    with ZipFile(ROOT/"projects/Lorean_V20_CAD_Fit.3mf") as z, ZipFile(ROOT/"projects/Lorean_V19_CAD_Fit.3mf") as prev:
        assert z.testzip() is None
        assert z.read("Metadata/project_settings.config")==prev.read("Metadata/project_settings.config")
        assert not any("custom_gcode" in n or n.endswith(".gcode") for n in z.namelist())
        root=ET.fromstring(z.read("3D/3dmodel.model"))
        items=root.findall(".//{*}build/{*}item")
        assert len(items)==6
        bounds=[]
        for i,(key,item) in enumerate(zip(keys,items),start=1):
            target=mesh(EX/"fit-separate"/(key+".stl"))
            assert len(target.decompose())==1
            part=object_mesh(z,f"3D/Objects/object_{i}.model")
            if key not in ("D10","D20"):
                assert diff(part,object_mesh(prev,f"3D/Objects/object_{i}.model"))<.025
            bb=target.bounding_box()
            centre=(np.asarray(bb[:3])+np.asarray(bb[3:]))/2
            assert diff(part,target.translate(-centre))<.025
            assert len(target.slice(bb[5]-.15).to_polygons())==2
            placed=part.translate(tuple(map(float,item.get("transform").split()[-3:])))
            pos=placed.bounding_box()
            assert pos[0]>=0 and pos[1]>=0 and pos[3]<=180 and pos[4]<=180 and abs(pos[2])<.001
            bounds.append(pos)
            print(key,"fit holder verified",flush=True)
        for a,b in combinations(bounds,2):
            assert max(b[0]-a[3],a[0]-b[3],b[1]-a[4],a[1]-b[4])>=6.99
    print("V20 seat heights, geometry, plate and pauses verified.",flush=True)

if __name__=="__main__":
    verify()
