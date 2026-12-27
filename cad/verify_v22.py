"""V22: shift only the D4 1 mm towards the left end of the compact case."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
import manifold3d as m
from shapely import Polygon
from shapely.affinity import translate
from build123d import import_step
from parameters import Dimensions, V21
from dice import make_dice
from verify import mesh
from verify_v18 import signed_area
from verify_v19 import diff, object_mesh

ROOT=Path(__file__).resolve().parent.parent
PREV=ROOT/"cad/exports/v21"
EX=ROOT/"cad/exports/v22"
p=Dimensions()

def verify():
    prior,current=make_dice(V21),make_dice(p)
    for i,(a,b) in enumerate(zip(prior,current)):
        assert np.allclose(a+([-1,0,0] if i==0 else [0,0,0]),b,atol=1e-7)
    gap=current[1][:,0].min()-current[0][:,0].max()
    end=p.length/2+current[0][:,0].min()
    inside=p.cavity_length/2+current[0][:,0].min()
    assert abs(gap-(prior[1][:,0].min()-prior[0][:,0].max())-1)<1e-6
    assert inside>.55
    print("D4/D6 gap",round(gap,3),"end clearance",round(end,3),"inner lid end clearance",round(inside,3),flush=True)
    region=m.Manifold.cube((19.5,24,16.1)).translate((-81,-12,0))
    with TemporaryDirectory() as tmp, ZipFile(EX/"Lorean_V22_CAD_STEP.zip") as steps:
        assert steps.testzip() is None
        for w in (3,4):
            name=f"Base{w}"
            old,b=mesh(PREV/(name+".stl")),mesh(EX/(name+".stl"))
            assert b.bounding_box()==old.bounding_box()
            assert len(b.decompose())==1
            assert diff(b-region,old-region)<.025
            # Actual shell sections: only the D4 hole translates.
            for z in (8.,12.,15.1,15.85):
                def holes(shape):
                    return sorted([Polygon(q) for q in shape.slice(z).to_polygons()
                        if signed_area(q)<0 and abs(Polygon(q).centroid.x)<80.5],key=lambda a:a.centroid.x)
                a,c=holes(old),holes(b)
                assert len(a)==len(c)
                for i,(before,after) in enumerate(zip(a,c)):
                    assert translate(before,xoff=-1 if i==0 else 0).hausdorff_distance(after)<.015
            lidname=f"Lorean{w}.stl"
            assert (EX/lidname).read_bytes()==(PREV/lidname).read_bytes()
            lid=mesh(EX/lidname).rotate((180,0,0)).translate((0,0,2*p.half_height))
            assert (b^lid).volume()<.001
            for i,name in enumerate(p.dice_names):
                d=mesh(EX/(name+".stl"))
                oldd=mesh(PREV/(name+".stl"))
                assert diff(d,oldd.translate((-1,0,0)) if i==0 else oldd)<.002
                assert (b^d).volume()+(lid^d).volume()<.001
                # Verify lateral play of the lid and D4 throughout lift-off.
                if i==0:
                    for dx in (-.23,0,.23):
                        for dz in (0,3,6,9,12,15,18):
                            assert (d^lid.translate((dx,0,dz))).volume()<.001,(dx,dz)
            path=Path(tmp)/f"Base{w}.step"
            path.write_bytes(steps.read(path.name))
            native=import_step(path)
            assert native.is_valid and len(native.solids())==1 and abs(native.volume-b.volume())<.5
            with ZipFile(ROOT/"projects"/f"Lorean_V22_CAD_10x{w}x2.3mf") as now, ZipFile(ROOT/"projects"/f"Lorean_V21_CAD_10x{w}x2.3mf") as prev:
                assert now.testzip() is None
                for key in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml","3D/Objects/object_3.model"):
                    assert now.read(key)==prev.read(key),key
                assert abs(object_mesh(now,"3D/Objects/object_2.model").volume()-b.volume())<.1
            print(w,"mm magnet variant: unchanged lid, pauses, base outside D4 region, and D4 lift checked",flush=True)
    for name in ("D4_Plain","D6","D8","D10","D12","D20"):
        a,b=(mesh(d/"fit-separate"/(name+".stl")) for d in (PREV,EX))
        assert diff(a,b)<.025,name
    print("All six independent fit holders unchanged; V22 checks passed.",flush=True)
if __name__=="__main__":verify()
