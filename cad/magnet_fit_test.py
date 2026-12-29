"""Historical small magnet fit/hold tests, extracted from the standard-size mating geometry.

Each hardware preset has one base and one lid corner on the same plate.
Trim only below the pockets and outside a window surrounding one magnet;
shift both cavity roofs to z=3.8 so they share one insertion pause at 4.0.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json
import sys
import xml.etree.ElementTree as ET

import manifold3d as mf
import numpy as np
import trimesh
from PIL import Image, ImageDraw

from build import ROOT, OUT, load, save, manifold
from parameters import StandardHexDimensions as Dimensions, REVISION

sys.path.insert(0,str(ROOT))
import packagev16 as common

P = Dimensions()
FOLDER = OUT/"magnet-test"
TOP = 3.8
PAUSE = 4.0
FLOORS = (round(P.mouth_z-P.base_magnet_roof-TOP,5),
          round(P.half_height-P.lid_stop_depth-P.lid_magnet_roof-TOP,5))
ASSEMBLY_Z = 2*P.half_height-sum(FLOORS)
NAMES = ("Base", "Lid")
PLACEMENTS = ((78,90),(102,90))


def path(w, name):
    return FOLDER/f"{name}_10x{w}x2.stl"


def project(w):
    return ROOT/"projects"/f"DiceBox_V{REVISION}_MagnetTest_10x{w}x2.3mf"


def template(w):
    return ROOT/"projects"/f"DiceBox_V{REVISION}_FlatBase_Hexagons_Hexagons_10x{w}x2.3mf"


def coupons(w):
    result=[]
    # The selected base magnet is at (+x,+y); the matching printed lid
    # magnet is at (+x,-y) because the lid flips about X on assembly.
    for i, (src, floor, sign) in enumerate(zip(
             (f"Base_FlatBase_Hexagons{w}.stl",f"Lid_Hexagons_Hexagons{w}.stl"),
             FLOORS,(1,-1))):
        m=load(OUT/src)
        clip=mf.Manifold.cube((12,17,10)).translate((79,0 if sign==1 else -17,floor))
        c=(m^clip).translate((-P.magnet_x,-sign*P.magnet_y,-floor))
        result.append(c)
    return result


def metadata_value(node,key,value):
    node.find(f"metadata[@key='{key}']").set("value",str(value))


def model_xml(root):
    root.set("xmlns:BambuStudio","http://schemas.bambulab.com/package/2021")
    return common.xml(root)


def package(w):
    with ZipFile(template(w)) as source:
        data={n:source.read(n) for n in source.namelist()}
    root=ET.fromstring(data["3D/3dmodel.model"])
    title=f"V{REVISION} magnet test — 10 x {w} x 2 mm"
    description=("One actual base corner and matching lid corner. "
                 "Insert two oppositely oriented magnets at the shared 4.0 mm pause. "
                 "Check the sliced preview before printing. Original design credits in README.")
    for key,val in (("Title",title),("Description",description),
                    ("ProfileTitle","A1 mini 0.20 mm – single plate magnet test"),
                    ("ProfileDescription",description)):
        common.source_meta(root,key,val)
    conf=ET.fromstring(data["Metadata/model_settings.config"])
    plates=conf.findall("plate")
    plates[0].append(plates[1].find("model_instance"))
    conf.remove(plates[1])
    metadata_value(plates[0],"plater_name",f"Magnet test 10x{w}x2")
    vs=[];fs=[];offset=0
    for i, (name,xy,item,obj) in enumerate(zip(NAMES,PLACEMENTS,root.findall(".//"+common.tag("item")),conf.findall("object"))):
        v,f=common.read_stl(path(w,name))
        v,half=common.centre(v)
        target=f"3D/Objects/object_{i+2}.model"
        data[target]=common.mesh_xml(data[target],v,f)
        cx,cy=xy
        item.set("transform",f"1 0 0 0 1 0 0 0 1 {cx} {cy} {half[2]:.10g}")
        label=f"{name} — 10 x {w} x 2 mm ({'0.4' if i==0 else '0.6'} mm cover)"
        metadata_value(obj,"name",label)
        metadata_value(obj.find("part"),"name",label)
        vs.append(v+[cx-90,cy-90,half[2]])
        fs.append(f+offset);offset+=len(v)
    data["3D/3dmodel.model"]=model_xml(root)
    data["Metadata/model_settings.config"]=common.xml(conf)
    ps=ET.fromstring(data["Metadata/custom_gcode_per_layer.xml"])
    p1,p2=ps.findall("plate")
    ps.remove(p2)
    p1.find("layer").set("top_z",f"{PAUSE:.1f}")
    data["Metadata/custom_gcode_per_layer.xml"]=common.xml(ps)
    pic=common.plate_render(np.vstack(vs),np.vstack(fs))
    for key in ("plate","plate_no_light","top"):
        data[f"Metadata/{key}_1.png"]=common.png(pic)
        del data[f"Metadata/{key}_2.png"]
    # A zoomed cover clearly identifies each part while the plate thumbnails
    # retain their real bed scale.
    cover=Image.new("RGB",(510,680),(244,246,246))
    zoom=pic.crop((195,218,317,294)).resize((450,280))
    cover.paste(zoom,(30,130),zoom)
    d=ImageDraw.Draw(cover)
    d.text((25,25),f"V{REVISION} magnet test: 10 x {w} x 2 mm",fill=(35,40,43))
    d.text((60,425),"BASE",fill=(35,40,43));d.text((330,425),"LID",fill=(35,40,43))
    d.text((25,500),"One shared pause: 4.0 mm / layer 20",fill=(35,40,43))
    d.text((25,540),"Two magnets; opposing poles face out of the pockets.",fill=(35,40,43))
    for key,sz in (("thumbnail_3mf",(180,240)),("thumbnail_middle",(510,680)),("thumbnail_small",(141,188))):
        data[f"Auxiliaries/.thumbnails/{key}.png"]=common.png(cover.resize(sz))
    with ZipFile(project(w),"w",ZIP_DEFLATED,compresslevel=6) as z:
        for n,b in data.items():z.writestr(n,b)


def verify(w, expected):
    actual=[load(path(w,n)) for n in NAMES]
    cavity_size=(w+P.magnet_clearance,P.magnet_length+P.magnet_clearance,P.magnet_thickness+P.magnet_clearance)
    centre=(0,0,TOP-cavity_size[2]/2)
    cavity=mf.Manifold.cube(cavity_size,True).translate(centre)
    shell=mf.Manifold.cube(tuple(v+.1 for v in cavity_size),True).translate(centre)-cavity
    for i,(name,c,e) in enumerate(zip(NAMES,actual,expected)):
        assert abs(c.volume()-e.volume())<.005 and (c-e).volume()+(e-c).volume()<.005
        assert abs(c.bounding_box()[2])<1e-6
        assert c.status()==mf.Error.NoError and len(c.decompose())==1
        assert (c^cavity).volume()<.001
        assert (shell-c).volume()<.001
        stl=trimesh.load_mesh(path(w,name))
        assert stl.is_watertight
        parts=stl.split(only_watertight=False)
        negative=[part for part in parts if part.volume<0]
        positive=[part for part in parts if part.volume>0]
        assert len(positive)==len(negative)==1
        assert np.allclose(negative[0].bounds,[[-cavity_size[0]/2,-cavity_size[1]/2,TOP-cavity_size[2]],
            [cavity_size[0]/2,cavity_size[1]/2,TOP]],atol=.0001)
        # Verify exact full roof thickness over the centre of the pocket.
        cover=P.lid_magnet_roof if i else P.base_magnet_roof
        probe=mf.Manifold.cube((.5,.5,cover+.5)).translate((-.25,-.25,TOP))
        assert abs((c^probe).bounding_box()[-1]-TOP-cover)<.0001
        print(w,name,"bounds",np.round(c.bounding_box(),3),"volume",round(c.volume(),1),
              "enclosed magnet pocket",np.round(negative[0].bounds,3).tolist())
    b,l=actual
    cap=l.rotate((180,0,0)).translate((0,0,ASSEMBLY_Z))
    assert (b^cap).volume()<.001
    assert abs(ASSEMBLY_Z-2*TOP-1.2)<1e-5
    for dz in (.2,.5,1.,2.,4.):
        assert (b^cap.translate((0,0,dz))).volume()<.001
    with ZipFile(project(w)) as z, ZipFile(template(w)) as src:
        assert z.testzip() is None
        for n in z.namelist():
            if n.endswith((".xml",".rels",".model")):ET.fromstring(z.read(n))
        assert z.read("Metadata/project_settings.config")==src.read("Metadata/project_settings.config")
        settings=json.loads(z.read("Metadata/project_settings.config"))
        assert settings["layer_height"]==settings["initial_layer_print_height"]=="0.2"
        assert settings["print_sequence"]=="by layer" and settings["enable_support"]=="0"
        root=ET.fromstring(z.read("3D/3dmodel.model"))
        conf=ET.fromstring(z.read("Metadata/model_settings.config"))
        plates=conf.findall("plate")
        assert len(plates)==1
        assert len(plates[0].findall("model_instance"))==2
        items=root.findall(".//"+common.tag("item"))
        assert len(items)==2
        ids=[m.find("metadata[@key='object_id']").get("value") for m in plates[0].findall("model_instance")]
        assert ids==[i.get("objectid") for i in items]
        bounds=[]
        for i,item in enumerate(items):
            m=ET.fromstring(z.read(f"3D/Objects/object_{i+2}.model"))
            v=np.array([[float(t.get(k)) for k in "xyz"] for t in m.findall(".//"+common.tag("vertex"))])
            f=np.array([[int(t.get(k)) for k in ("v1","v2","v3")] for t in m.findall(".//"+common.tag("triangle"))])
            ev,ef=common.read_stl(path(w,NAMES[i]))
            ev,half=common.centre(ev)
            assert np.allclose(v,ev,atol=1e-7) and np.array_equal(f,ef)
            assert abs(manifold(v,f).volume()-actual[i].volume())<.005
            tr=np.array([float(a) for a in item.get("transform").split()])
            placed=v@tr[:9].reshape(3,3)+tr[9:]
            assert placed[:,:2].min()>0 and placed[:,:2].max()<180 and abs(placed[:,2].min())<1e-6
            bounds.append((placed.min(0),placed.max(0)))
        assert bounds[1][0][0]-bounds[0][1][0]>5
        ps=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
        assert [x.get("id") for x in ps.findall(".//plate_info")]==["1"]
        layers=ps.findall(".//layer")
        assert len(layers)==1 and layers[0].get("top_z")=="4.0"
        assert layers[0].get("gcode")==settings["machine_pause_gcode"] and layers[0].get("type")=="1"
        print(project(w).name,"verified one plate, two pockets, one pause; no assembly collision")


def main():
    verify_only="--verify-only" in sys.argv
    for w in (3,4):
        parts=coupons(w)
        if not verify_only:
            for n,c in zip(NAMES,parts):save(c,path(w,n))
            package(w)
        verify(w,parts)

if __name__=="__main__":
    main()

