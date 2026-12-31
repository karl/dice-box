"""Three-row A/B/C test plate with the lid's 2.8 mm roof and 0.8 mm cuts."""
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import archive as common
from lid_interior import ANGLES, ORIGINAL_ANGLES, STROKE, NARROW_STROKE, shapes, stroke, snap
from selected_wireframe_mesh import (
    ROOT, ROOF, combine, polygon, polys, rings, rect, face_triangles, mesh_check, write_tris,
    covers,
)
from update_lid_motifs import roof_patch
from package import LID_QUALITY

VARIANTS = (("A", ORIGINAL_ANGLES, STROKE), ("B", ANGLES, STROKE), ("C", ANGLES, NARROW_STROKE))
LETTERS = {
    "A": [[(-1.5,-2),(0,2),(1.5,-2)],[(-.8,0),(.8,0)]],
    "B": [[(-1.4,-2),(-1.4,2),(.7,2),(1.4,1),(.7,0),(-1.4,0)],[(.7,0),(1.4,-1),(.7,-2),(-1.4,-2)]],
    "C": [[(1.4,1.5),(.5,2),(-.7,2),(-1.4,1),(-1.4,-1),(-.7,-2),(.5,-2),(1.4,-1.5)]],
}

def shifted(g, y):
    return combine(polygon([r+[0,y] for r in rings(p)]) for p in polys(g))

def geometry():
    cuts = []
    for (label, angles, width), y in zip(VARIANTS,(24,0,-24)):
        groups,_ = shapes(angles=angles, stroke_width=width)
        cuts.extend(shifted(g,y) for g in groups)
        cuts.append(stroke([np.asarray(a)+[-83,y] for a in LETTERS[label]], .9))
    cut = snap(combine(cuts))
    boundary = rect(-87.5,-37.5,87.5,37.5)
    assert covers(boundary,cut)
    r = rings(next(polys(boundary)))[0]
    slabs = roof_patch(cut,boundary)
    bottom = face_triangles(boundary,0)[:,::-1,:]
    sides=[]
    for a,b in zip(r,np.roll(r,-1,axis=0)):
        sides.extend((((*a,0),(*b,0),(*b,ROOF)),((*a,0),(*b,ROOF),(*a,ROOF))))
    t=np.concatenate((slabs,bottom,np.asarray(sides,dtype=np.float32)))
    assert mesh_check(t)==1
    return t,cut

def package(t,path):
    data=common.template("fit")
    # Use production-lid profile (not the low-infill dice-fit profile).
    profile=json.loads(common.template("box")["Metadata/project_settings.config"])
    profile.update(LID_QUALITY)
    profile["brim_type"]="no_brim"
    data["Metadata/project_settings.config"]=json.dumps(profile,indent=2).encode()
    name="Lid engraving test — A original / B angles / C narrow"
    model=ET.fromstring(data["3D/3dmodel.model"])
    model.set("xmlns:BambuStudio","http://schemas.bambulab.com/package/2021")
    common.source_meta(model,"Title",name)
    common.source_meta(model,"Description","Three rows, 0.8 mm cuts, 2.8 mm roof. No magnets.")
    common.source_meta(model,"ProfileTitle","A1 mini 0.20 mm – fine engraving test")
    common.source_meta(model,"ProfileDescription","Production lid profile with slower engraving speeds.")
    for tag in ("resources","build"):
        node=model.find(common.tag(tag))
        node.remove(node[1])
    model.find(".//"+common.tag("item")).set("transform","1 0 0 0 1 0 0 0 1 90 90 1.4")
    data["3D/3dmodel.model"]=common.xml(model)
    v,inv=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    f=inv.reshape(-1,3)
    v,half=common.centre(v.astype(float))
    assert np.allclose(half,[87.5,37.5,1.4])
    data["3D/Objects/object_2.model"]=common.mesh_xml(data["3D/Objects/object_2.model"],v,f)
    del data["3D/Objects/object_3.model"]
    rel="3D/_rels/3dmodel.model.rels"
    r=ET.fromstring(data[rel]);r.remove(r[1]);data[rel]=common.xml(r)
    conf=ET.fromstring(data["Metadata/model_settings.config"])
    conf.remove(conf.findall("object")[1])
    plate=conf.find("plate");plate.remove(plate.findall("model_instance")[1])
    for element in conf.findall(".//metadata"):
        if element.get("key") in ("name","plater_name"):
            element.set("value",name)
    data["Metadata/model_settings.config"]=common.xml(conf)
    k="Metadata/cut_information.xml";r=ET.fromstring(data[k]);r.remove(r[1]);data[k]=common.xml(r)
    pic=common.plate_render(v,f)
    for k in ("plate","plate_no_light","top"):
        data[f"Metadata/{k}_1.png"]=common.png(pic)
    cover=common.cover([pic],["A original / B angles / C narrow"])
    for k,size in (("thumbnail_3mf",(180,240)),("thumbnail_middle",(510,680)),("thumbnail_small",(141,188))):
        data[f"Auxiliaries/.thumbnails/{k}.png"]=common.png(cover.resize(size))
    with ZipFile(path,"w",ZIP_DEFLATED) as z:
        for k,b in data.items():z.writestr(k,b)
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert "Metadata/custom_gcode_per_layer.xml" not in z.namelist()

def preview(cut,path):
    scale=8
    im=Image.new("RGB",(175*scale,75*scale),"#e7e0cf")
    d=ImageDraw.Draw(im)
    def pts(r):return [((a+87.5)*scale,(37.5-b)*scale) for a,b in r]
    for p in polys(cut):
        r=rings(p)
        d.polygon(pts(r[0]),fill="#495758")
        for h in r[1:]:d.polygon(pts(h),fill="#e7e0cf")
    im.save(path)

if __name__=="__main__":
    t,cut=geometry()
    out=ROOT/"projects"
    write_tris(out/"LidEngravingTest.stl",t)
    package(t,out/"LidEngravingTest.3mf")
    preview(cut,ROOT/"renders/lid-engraving-test.png")
    print("Test plate verified; 175 × 75 × 2.8 mm; no magnet pauses.")
