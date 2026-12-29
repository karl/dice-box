"""Promote the refined dice wireframe as the RegularHex default.

Reuse the checked smooth-interior STL/3MF pairs; preserve their base mesh,
exterior, grip, plate transforms and pause data byte-for-byte.
A full parametric build with the same setting is also available.
"""
from dataclasses import replace
from shutil import copyfile
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
from parameters import Dimensions, slug, hex_size_suffix, lid_interior_suffix
from build import ROOT, OUT, names, load, save
import interior_patterns as ip
from dice_motif_study import study, REFINED_KEY
from lid_interior import apply, restored_blank
from verify import project_mesh

P=Dimensions()
BLANK=replace(P,lid_interior="none")
KEY=REFINED_KEY

def project(p,w):
    return ROOT/"projects"/f"DiceBox_V33_{slug(p.d4_orientation)}_{slug(p.outside_pattern)}_{slug(p.top)}{hex_size_suffix(p)}{lid_interior_suffix(p)}_10x{w}x2.3mf"

def check_plain(w):
    bn,ln=names(P)
    _,old_ln=names(BLANK)
    old=load(OUT/f"{old_ln}{w}.stl")
    expected=apply(old,P)
    lid=load(OUT/f"{ln}{w}.stl")
    base=load(OUT/f"{bn}{w}.stl")
    assert (expected-lid).volume()+(lid-expected).volume()<.006
    check=restored_blank(lid,P)
    assert (old-check).volume()+(check-old).volume()<.006
    cap=lid.rotate((180,0,0)).translate((0,0,2*P.half_height))
    assert (base^cap).volume()<.005
    for lift in (.2,.5,1,2,4,8):assert (base^cap.translate((0,0,lift))).volume()<.005
    for dx,dy in ((.23,0),(0,.23),(-.23,0),(0,-.23)):
        assert (base^cap.translate((dx,dy,0))).volume()<.005
    with ZipFile(project(P,w)) as z,ZipFile(project(BLANK,w)) as src:
        assert z.testzip() is None
        for k in ("3D/Objects/object_2.model","Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
            assert z.read(k)==src.read(k),k
        roots=[ET.fromstring(t.read("3D/3dmodel.model")) for t in (z,src)]
        old_items,items=(r.findall(".//{*}build/{*}item") for r in roots[::-1])
        assert [e.attrib for e in items]==[e.attrib for e in old_items]
        for i,part in enumerate((base,lid)):
            v,m=project_mesh(z,i)
            assert m.status().name=="NoError" and abs(m.volume()-part.volume())<.06
            tr=np.array([float(x) for x in items[i].get("transform").split()])
            placed=v@tr[:9].reshape(3,3)+tr[9:]
            placed[:,0]-=216*i
            assert placed[:,:2].min()>0 and placed[:,:2].max()<180
            assert abs(placed[:,2].min())<1e-5
        ip.common.design=ln
        ev,ef,_=ip.common.geom_for("Lid",w,False,mesh_dir=OUT)
        np.testing.assert_allclose(v,ev,atol=1e-7,rtol=0)
        obj=ET.fromstring(z.read("3D/Objects/object_3.model"))
        f=np.array([[int(t.get(k)) for k in ("v1","v2","v3")] for t in obj.findall(".//{*}triangle")])
        np.testing.assert_array_equal(f,ef)
    print(project(P,w).name,"plain base byte-identical; lid and project checks passed",flush=True)

def generate():
    assert P.lid_interior=="wireframe"
    with study():
        for w in (3,4):
            bn,ln=names(P)
            _,old_ln=names(BLANK)
            save(apply(load(OUT/f"{old_ln}{w}.stl"),P),OUT/f"{ln}{w}.stl")
            ip.package(KEY,w,source=project(BLANK,w),target=project(P,w),mesh_dir=OUT,lid_name=ln,personalised=False)
            check_plain(w)
            dst=ip.lid_path(KEY,w)
            save(ip.engrave(KEY,w),dst)
            ip.package(KEY,w)
            ip.verify(KEY,w)
            # Make the default grip workflow and its verification find the
            # same checked pair, without changing the original base STL.
            folder=OUT/"grip-study"/("KarlMedieval"+hex_size_suffix(P)+lid_interior_suffix(P))
            folder.mkdir(parents=True,exist_ok=True)
            copyfile(ip.SOURCE/f"Base{w}.stl",folder/f"Base{w}.stl")
            copyfile(dst,folder/f"Lid{w}.stl")

if __name__=="__main__":generate()
