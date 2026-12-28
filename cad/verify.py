"""Digital checks of a current generated pair and its unsliced print projects."""
from pathlib import Path
from zipfile import ZipFile
from dataclasses import replace
import argparse
import xml.etree.ElementTree as ET
import manifold3d as m
import numpy as np
import trimesh
from shapely.geometry import Polygon
from parameters import Dimensions, REVISION, design_arguments, from_arguments, slug
from build import OUT, ROOT, names, load
from model import magnet_tools

def mesh(path):
    t=trimesh.load_mesh(path)
    assert t.is_watertight and t.is_winding_consistent,path
    return load(path)

def project_mesh(zf,i):
    x=ET.fromstring(zf.read(f"3D/Objects/object_{i+2}.model"))
    ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
    v=np.array([[float(a.get(k)) for k in 'xyz'] for a in x.findall('.//m:vertex',ns)])
    f=np.array([[int(a.get(k)) for k in ('v1','v2','v3')] for a in x.findall('.//m:triangle',ns)])
    return v,m.Manifold(m.Mesh(v.astype(np.float32),f.astype(np.uint32)))

def loops(s,z):
    def area(q):return .5*float(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)))
    return sorted([Polygon(q) for q in s.slice(z).to_polygons() if area(q)<0],key=lambda g:(round(g.centroid.x,3),round(g.centroid.y,3)))

def verify(p=Dimensions()):
    base,lid=names(p)
    for w in (3,4):
        b=mesh(OUT/(base+str(w)+".stl"))
        l=mesh(OUT/(lid+str(w)+".stl"))
        assert len(b.decompose())==len(l.decompose())==1
        cap=l.rotate((180,0,0)).translate((0,0,2*p.half_height))
        assert (b^cap).volume()<.005,(p,w,"assembly")
        for dx,dy in ((.23,0),(0,.23),(-.23,0),(0,-.23)):
            assert (b^cap.translate((dx,dy,0))).volume()<.005,(p,w,"lip")
        for name in p.dice_names:
            die=mesh(OUT/((("D4_"+slug(p.d4_orientation)) if name=="D4" else name)+".stl"))
            assert (die^b).volume()+(die^cap).volume()<.005,(p,w,name,(die^b).volume(),(die^cap).volume())
            for dz in (1,3,6,12):
                assert (die.translate((0,0,dz))^b).volume()<.005,(name,dz,"insertion")
        for part,is_lid,oldname in ((b,False,"Base"),(l,True,"Lorean")):
            old=mesh(ROOT/f"cad/exports/v22/{oldname}{w}.stl")
            for mt in magnet_tools(p,w,is_lid):
                bb=mt.bounding_box()
                lo=np.asarray(tuple(bb.min));hi=np.asarray(tuple(bb.max))
                zone=m.Manifold.cube(tuple(hi-lo+1.7)).translate(tuple(lo-.85))
                assert abs((part^zone).volume()-(old^zone).volume())<.02,(p,w,oldname,"magnet safeguard")
            for z in np.arange(.8,p.half_height-.1,.2):
                before,after=loops(old,z),loops(part,z)
                if not is_lid and p.d4_orientation=="flat-base":
                    before=[g for g in before if g.centroid.x>-60]
                    after=[g for g in after if g.centroid.x>-60]
                assert len(before)==len(after),(w,oldname,z,len(before),len(after))
                for a,c in zip(before,after):
                    assert a.hausdorff_distance(c)<.025,(w,oldname,z,a.hausdorff_distance(c))
        filename=f"DiceBox_V{REVISION}_{slug(p.d4_orientation)}_{slug(p.outside_pattern)}_{slug(p.top)}_10x{w}x2.3mf"
        with ZipFile(ROOT/"projects"/filename) as z, ZipFile(ROOT/f"projects/Lorean_V23_CAD_10x{w}x2.3mf") as prev:
            assert z.testzip() is None
            for key in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
                assert z.read(key)==prev.read(key)
            root=ET.fromstring(z.read("3D/3dmodel.model"))
            for i,part in enumerate((b,l)):
                v,s=project_mesh(z,i)
                assert s.status()==m.Error.NoError
                assert abs(s.volume()-part.volume())<.15
                item=root.findall(".//{*}item")[i]
                tr=np.array([float(a) for a in item.get("transform").split()])
                placed=v@tr[:9].reshape(3,3)+tr[9:]
                placed[:,0]-=216*i
                assert placed[:,:2].min()>0 and placed[:,:2].max()<180
                assert abs(placed[:,2].min())<1e-5
            ps=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
            assert np.allclose([float(a.get("top_z")) for a in ps.findall(".//layer")],[15.8,13.0])
        print(filename,"passed assembly, dice insertion, magnets, pockets and project checks",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    design_arguments(parser)
    verify(from_arguments(parser.parse_args()))
