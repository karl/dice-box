"""Verify and package V33's matched grip and continuous bottom bevel prototype."""
import sys
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from io import BytesIO
import xml.etree.ElementTree as ET
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image
from selected_wireframe_mesh import ROOT,OUT,read_tris,write_tris,mesh_check,volume
from bed_bevel_prototype import CUT,P,GRIP_SLOPE,GRIP_ANGLE

def source_mesh(grip,w):
    return (OUT/"grip-study/KarlMedieval_RegularHex_DiceWireframeNamesBelow"/f"Base{w}.stl"
            if grip=="KarlMedieval" else OUT/f"Base_FlatBase_Hexagons_RegularHex{w}.stl")

def cleanup(path):
    # Boolean triangulation creates a few vertices separated by less than
    # 0.05 microns at the coincident start of the groove. Weld only in the
    # affected bed band, then discard collapsed faces.
    t=read_tris(path)
    v,iv=np.unique(t.reshape(-1,3),axis=0,return_inverse=True);f=iv.reshape(-1,3)
    pairs=cKDTree(v).query_pairs(.00005,output_type="ndarray")
    pairs=pairs[(v[pairs,2]<1.2).all(1)]
    par=np.arange(len(v))
    def root(i):
        while par[i]!=i:i=par[i]
        return i
    for a,b in pairs:
        a,b=root(a),root(b)
        if a!=b:par[b]=a
    f=np.array([root(i) for i in f.ravel()]).reshape(-1,3)
    f=f[(f[:,0]!=f[:,1])&(f[:,0]!=f[:,2])&(f[:,1]!=f[:,2])]
    # The Bambu 3MF rotates the box 45° and recentres it. A few almost
    # collinear Boolean triangles become exactly collinear after float32
    # rotation/translation. Stabilise just their lower-bevel vertices by
    # 0.05 micron, far below print resolution; never alter the bed plane.
    for attempt in range(8):
        vrot=v.astype(float).copy()
        vrot[:,:2]=vrot[:,:2]@np.array([[1,1],[-1,1]])/np.sqrt(2)
        vrot-=(vrot.min(0)+vrot.max(0))/2
        r=vrot[f].astype(np.float32)
        n=np.cross(r[:,1]-r[:,0],r[:,2]-r[:,0])
        bad=np.flatnonzero(~n.any(1))
        if not len(bad):break
        for i in bad:
            idx=f[i];z=v[idx,2]
            permitted=idx[(z>.001)&(z<1.15)]
            assert len(permitted),("unexpected degenerate outside bed band",i)
            v[permitted[0],2]+=.00005
    else:raise ValueError("could not stabilise rotated tessellation")
    tri=v[f]
    assert mesh_check(tri)==5
    write_tris(path,tri)

def canonical(t):return tuple(sorted(map(tuple,t)))
def verify_mesh(grip,w):
    src=source_mesh(grip,w);dst=CUT/grip/f"Base{w}.stl"
    a,b=read_tris(src),read_tris(dst)
    assert mesh_check(a)==mesh_check(b)==5
    assert np.array_equal(a.min((0,1)),b.min((0,1)))
    assert np.array_equal(a.max((0,1)),b.max((0,1)))
    removed=volume(a)-volume(b); assert 0<removed<150,removed
    def protected(t):
        lo=t.min(1);hi=t.max(1)
        # Only lower bevel and the two front central lip ends can change.
        # Restrict the grip bounds to the actual notch and a small tessellation
        # boundary margin, at or above the mating datum.
        left=(lo[:,0]<-26.9)&(hi[:,0]>-32)
        right=(lo[:,0]<32)&(hi[:,0]>26.9)
        grip=(left|right)&(lo[:,1]<-12.033)&(hi[:,2]>=14.8-1e-4)
        return (lo[:,2]>=1.2)&~grip
    aset={canonical(t) for t in a[protected(a)]}
    bset={canonical(t) for t in b[protected(b)]}
    print(grip,w,"protected original triangles",len(aset),"not exactly present",len(aset-bset),flush=True)
    assert not aset-bset
    # The outside bed rim now includes actual cropped grooves rather
    # than an eight-vertex plain octagon. Both sides have the exact
    # matching angle from the grip's existing XY side bevel.
    vb=np.unique(b.reshape(-1,3),axis=0)
    bed=vb[np.abs(vb[:,2])<1e-6]
    assert len(bed)>100
    x0=P.grip_break_width/2;y0=-P.width/2+1.466+3
    for s in [-1,1]:
        diag=vb[(abs(s*vb[:,0]-(x0+GRIP_SLOPE*(y0-vb[:,1])))<2e-4)&(vb[:,2]>14.8+1e-4)&(vb[:,1]<y0-1e-3)&(vb[:,1]>-15.1)]
        assert len(diag)>=2,diag
        print(" lip side",s,diag.tolist(),flush=True)
    print(f"{grip} {w}: removed {removed:.4f} mm³; {len(bed)} bed vertices; matched side {GRIP_ANGLE:.2f}°; unchanged external bounds",flush=True)

def package(grip,w):
    sys.path.insert(0,str(ROOT))
    import packagev16 as common
    common.base_design="Base"
    pref="DiceBox_V33_GripKarlMedieval" if grip=="KarlMedieval" else "DiceBox_V33_FlatBase_Hexagons_Hexagons"
    prefix=ROOT/"projects"/f"{pref}_RegularHex_DiceWireframeNamesBelow"
    src=Path(f"{prefix}_10x{w}x2.3mf");target=Path(f"{prefix}_BedBevelGripAngle_10x{w}x2.3mf")
    v,f,half=common.geom_for("Base",w,False,mesh_dir=CUT/grip)
    with ZipFile(src) as z:data={n:z.read(n) for n in z.namelist()}
    data["3D/Objects/object_2.model"]=common.mesh_xml(data["3D/Objects/object_2.model"],v,f)
    r=ET.fromstring(data["3D/3dmodel.model"]);r.set("xmlns:BambuStudio","http://schemas.bambulab.com/package/2021")
    common.source_meta(r,"Title",f"V33 RegularHex — continuous bed bevel & matched grip angle, {w} mm magnet")
    common.source_meta(r,"Description","V33 Option A default lid unchanged; prototype base refinement. Existing magnet pauses retained.")
    items=r.findall(".//"+common.tag("item"))
    assert abs(float(items[0].get("transform").split()[-1])-half[2])<1e-5
    data["3D/3dmodel.model"]=common.xml(r)
    conf=ET.fromstring(data["Metadata/model_settings.config"])
    label=f"Base - bed bevel & matched grip - 10 x {w} x 2 mm"
    for md in conf.findall("object")[0].findall(".//metadata"):
        if md.get("key")=="name":md.set("value",label)
    for md in conf.findall("plate")[0].findall("metadata"):
        if md.get("key")=="plater_name":md.set("value",label)
    data["Metadata/model_settings.config"]=common.xml(conf)
    pic=common.plate_render(v,f)
    for k in ("plate","plate_no_light","top"):data[f"Metadata/{k}_1.png"]=common.png(pic)
    lid=Image.open(BytesIO(data["Metadata/plate_2.png"])).convert("RGBA")
    cover=common.cover([pic,lid],[label,f"Lid - names below - 10 x {w} x 2 mm"])
    for n,sz in (("thumbnail_3mf",(180,240)),("thumbnail_middle",(510,680)),("thumbnail_small",(141,188))):
        data[f"Auxiliaries/.thumbnails/{n}.png"]=common.png(cover.resize(sz))
    with ZipFile(target,"w",ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in data.items():z.writestr(k,b)
    with ZipFile(src) as old,ZipFile(target) as new:
        assert new.testzip() is None
        for k in ("3D/Objects/object_3.model","Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
            assert old.read(k)==new.read(k)
        prev=ET.fromstring(old.read("3D/3dmodel.model"))
        assert [e.attrib for e in items]==[e.attrib for e in prev.findall(".//{*}build/{*}item")]
        for i,item in enumerate(items):
            obj=ET.fromstring(new.read(f"3D/Objects/object_{i+2}.model"))
            vv=np.array([[float(a.get(k)) for k in ("x","y","z")] for a in obj.findall(".//{*}vertex")])
            ff=np.array([[int(a.get(k)) for k in ("v1","v2","v3")] for a in obj.findall(".//{*}triangle")])
            tr=np.array([float(x) for x in item.get("transform").split()]);placed=vv@tr[:9].reshape(3,3)+tr[9:];placed[:,0]-=216*i
            assert placed[:,:2].min()>0 and placed[:,:2].max()<180
            assert abs(placed[:,2].min())<1e-5
            if i==0:
                assert np.allclose(vv,v,rtol=0,atol=1e-7) and np.array_equal(ff,f)
                assert mesh_check(vv[ff].astype(np.float32))==5
        ps=ET.fromstring(new.read("Metadata/custom_gcode_per_layer.xml"))
        assert np.allclose([float(t.get("top_z")) for t in ps.findall(".//layer")],[15.8,13.0])
    print(target.name,"archive, plate fit, unchanged lid and pause checks passed",flush=True)

if __name__=="__main__":
    for grip in ["KarlMedieval","Plain"]:
        for w in [3,4]:
            cleanup(CUT/grip/f"Base{w}.stl")
            verify_mesh(grip,w)
            package(grip,w)
