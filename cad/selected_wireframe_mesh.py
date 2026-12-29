"""Rebuild the selected V33 RegularHex lid directly from verified blank lid STLs.

The blank cavity-facing roof is exactly two upward-facing triangles. GEOS
buffers the same canonical visible edges as the standard CAD pipeline;
constrained Delaunay triangulation replaces just that roof with the
recessed floor, flat surround, and vertical engraving walls. All other
triangles are retained byte-for-byte in their original coordinates.

Requires GEOS 3.10+ (C API), NumPy, SciPy, Pillow. No mesh remeshing.
"""
import ctypes as C
from ctypes.util import find_library
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET
from io import BytesIO
import sys
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from wireframe_orientation_study import (SELECTED,selection_angles,canonical_vertices,project_edges,
                                          CENTRES,STROKE,DEPTH)
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"cad/exports/v33"
KEY="DiceWireframeSelected"
PERSONALISED=OUT/"grip-study/KarlMedieval_RegularHex"
STUDY=OUT/"dice-motif-study"/KEY
ROOF=np.float32(2.8)
FLOOR=np.float32(2.8-DEPTH)
DT=np.dtype([("n","<f4",3),("v","<f4",(3,3)),("attr","<u2")])

# Small GEOS C API binding, with explicit primitive types. Owned geometries
# live for this short-running generation process, borrowed pointers are not freed.
G=C.CDLL(find_library("geos_c"))
P=C.c_void_p; I=C.c_int; D=C.c_double; U=C.c_uint
def bind(name,args,ret):
    f=getattr(G,name);f.argtypes=args;f.restype=ret;return f
bind("initGEOS",[P,P],None)(None,None)
reader=bind("GEOSWKTReader_create",[],P)()
read=bind("GEOSWKTReader_read",[P,C.c_char_p],P)
buf=bind("GEOSBuffer",[P,D,I],P)
difference=bind("GEOSDifference",[P,P],P)
intersection=bind("GEOSIntersection",[P,P],P)
union=bind("GEOSUnion",[P,P],P)
triangulate=bind("GEOSConstrainedDelaunayTriangulation",[P],P)
typ=bind("GEOSGeomTypeId",[P],I)
count=bind("GEOSGetNumGeometries",[P],I)
geom=bind("GEOSGetGeometryN",[P,I],P)
ext=bind("GEOSGetExteriorRing",[P],P)
nholes=bind("GEOSGetNumInteriorRings",[P],I)
hole=bind("GEOSGetInteriorRingN",[P,I],P)
seq=bind("GEOSGeom_getCoordSeq",[P],P)
seq_size=bind("GEOSCoordSeq_getSize",[P,C.POINTER(U)],I)
seq_x=bind("GEOSCoordSeq_getX",[P,U,C.POINTER(D)],I)
seq_y=bind("GEOSCoordSeq_getY",[P,U,C.POINTER(D)],I)
area_fn=bind("GEOSArea",[P,C.POINTER(D)],I)
valid=bind("GEOSisValid",[P],C.c_byte)
covers=bind("GEOSCovers",[P,P],C.c_byte)
def wkt(text):
    g=read(reader,text.encode());assert g,text[:100];return g
def area(g):
    a=D();assert g and area_fn(g,C.byref(a));return a.value
def polys(g):
    assert g
    if typ(g)==3:yield g
    elif typ(g) in (6,7):
        for i in range(count(g)):yield from polys(geom(g,i))
def xy(ring):
    s=seq(ring);n=U();assert seq_size(s,C.byref(n))
    a=np.zeros((n.value,2))
    for i in range(n.value):
        x,y=D(),D();assert seq_x(s,i,C.byref(x)) and seq_y(s,i,C.byref(y))
        a[i]=x.value,y.value
    return a[:-1]
def rings(poly):
    return [xy(ext(poly))]+[xy(hole(poly,i)) for i in range(nholes(poly))]
def signed(r):
    return (r[:,0]*np.roll(r[:,1],-1)-r[:,1]*np.roll(r[:,0],-1)).sum()/2
def orient_ring(r,ccw):
    return r if (signed(r)>0)==ccw else r[::-1]
def coords(r):
    return ",".join(f"{x:.17g} {y:.17g}" for x,y in r)
def polygon(rr):
    return wkt("POLYGON("+",".join("("+coords(np.vstack([r,r[0]]))+")" for r in rr)+")")
def rect(a,b,c,d):
    return polygon([np.array([[a,b],[c,b],[c,d],[a,d]],float)])
def combine(gs):
    gs=iter(gs);g=next(gs)
    for h in gs:g=union(g,h);assert g
    return g

def motif_shapes(selection=SELECTED):
    shapes=[]
    for i,(v,ang,x) in enumerate(zip(canonical_vertices(),selection_angles(selection),CENTRES)):
        _,segments,_=project_edges(v,ang,13.4 if i==0 else 16.6,17.1)
        # Match Shapely's standard CAD stroke: individual round-capped
        # 6-segment quadrant buffers, union, small-hole/part cleanup.
        buffered=combine(buf(wkt("LINESTRING("+coords(s+[x,0])+")"),STROKE/2,6)
                         for s in segments)
        cleaned=[]
        for p in polys(buffered):
            if area(p)<.08:continue
            rr=rings(p)
            cleaned.append(polygon([rr[0]]+[r for r in rr[1:] if abs(signed(r))>=.5]))
        g=buf(combine(cleaned),0.,6)
        assert valid(g) and covers(rect(-78,-10,78,10),g)
        shapes.append(g)
    return shapes

def face_triangles(g,z):
    ts=[]
    for p in polys(g):
        tri=triangulate(p);assert tri
        for q in polys(tri):
            r=orient_ring(xy(ext(q)),True)
            assert len(r)==3
            ts.append(np.c_[r,np.repeat(z,3)])
    result=np.array(ts,dtype=np.float32)
    assert abs(np.cross(result[:,1]-result[:,0],result[:,2]-result[:,0])[:,2].sum()/2-area(g))<.015
    return result

def walls(g):
    ts=[]
    for p in polys(g):
        for j,r in enumerate(rings(p)):
            r=orient_ring(r,j==0)
            for a,b in zip(r,np.roll(r,-1,axis=0)):
                at=(*a,ROOF);bt=(*b,ROOF);ab=(*a,FLOOR);bb=(*b,FLOOR)
                ts.extend(((at,bt,bb),(at,bb,ab)))
    return np.array(ts,dtype=np.float32)

def read_tris(path):
    a=np.fromfile(path,dtype=DT,offset=84)
    assert path.stat().st_size==84+50*len(a)
    return a["v"].copy()
def write_tris(path,t):
    path.parent.mkdir(parents=True,exist_ok=True)
    a=np.zeros(len(t),dtype=DT);a["v"]=t
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    a["n"]=n/np.linalg.norm(n,axis=1)[:,None]
    with path.open("wb") as f:
        f.write(b"V33 selected lid, exact flat-roof replacement".ljust(80,b" "))
        f.write(np.uint32(len(t)).tobytes());a.tofile(f)
def volume(t):
    v=t.astype(float)
    return np.einsum("ij,ij->i",v[:,0],np.cross(v[:,1],v[:,2])).sum()/6
def mesh_check(t):
    v,iv=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
    f=iv.reshape(-1,3)
    assert np.all(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]).any(axis=1))
    d=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    e=np.sort(d,axis=1)
    unique,rev,counts=np.unique(e,axis=0,return_inverse=True,return_counts=True)
    assert (counts==2).all(),("non-manifold edges",np.unique(counts,return_counts=True))
    assert np.all(np.bincount(rev,weights=np.where(d[:,0]<d[:,1],1,-1))==0),"winding"
    graph=coo_matrix((np.ones(len(unique)),(unique[:,0],unique[:,1])),shape=(len(v),len(v)))
    n,labels=connected_components(graph,directed=False)
    # A closed lid may contain enclosed magnet-cavity shells. Compare count.
    return n

def build_lid(source,dst,cut):
    old=read_tris(source)
    norm=np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0])
    roof=np.all(abs(old[:,:,2]-ROOF)<1e-6,axis=1)&(norm[:,2]>0)
    assert roof.sum()==2 and abs(norm[roof,2].sum()/2-4025)<.01
    assert np.allclose(old[roof,:,:2].min((0,1)),[-80.5,-12.5])
    assert np.allclose(old[roof,:,:2].max((0,1)),[80.5,12.5])
    # Flat safe-area material is solid throughout 0.50..2.80 mm:
    # no non-roof triangle even has a bounding box crossing this slab.
    lo=old.min(1);hi=old.max(1)
    crossing=(hi[:,2]>.50)&(lo[:,2]<ROOF-1e-5)&(lo[:,0]<78)&(hi[:,0]>-78)&(lo[:,1]<10)&(hi[:,1]>-10)
    assert not crossing.any(),"unexpected surface in backing slab"
    surround=difference(rect(-80.5,-12.5,80.5,12.5),cut)
    assert abs(area(surround)+area(cut)-4025)<1e-6
    revised=np.concatenate((old[~roof],face_triangles(surround,ROOF),face_triangles(cut,FLOOR),walls(cut)))
    assert mesh_check(old)==mesh_check(revised)
    assert (old.min((0,1))==revised.min((0,1))).all()
    assert (old.max((0,1))==revised.max((0,1))).all()
    assert abs(volume(old)-volume(revised)-area(cut)*DEPTH)<.01
    write_tris(dst,revised)
    reread=read_tris(dst)
    assert np.array_equal(revised,reread)
    assert np.array_equal(reread[:len(old)-2],old[~roof])
    print(dst.name,len(revised),"triangles;",round(area(cut)*DEPTH,3),"mm³ removed; mesh, winding, backing, unchanged exterior verified",flush=True)

def package(source,target,lid_path,w,personalised,key=KEY,style="selected wireframe"):
    sys.path.insert(0,str(ROOT))
    import packagev16 as common
    common.design=lid_path.stem[:-1]
    v,f,half=common.geom_for("Lid",w,False,mesh_dir=lid_path.parent)
    with ZipFile(source) as src:
        data={n:src.read(n) for n in src.namelist()}
    data["3D/Objects/object_3.model"]=common.mesh_xml(data["3D/Objects/object_3.model"],v,f)
    r=ET.fromstring(data["3D/3dmodel.model"]);r.set("xmlns:BambuStudio","http://schemas.bambulab.com/package/2021")
    common.source_meta(r,"Title",f"V33 RegularHex — {'Karl / ' if personalised else ''}{key}, 10x{w}x2 magnets")
    common.source_meta(r,"Description",f"V33 RegularHex {style} {SELECTED}; 0.4 mm recess. Original base and pauses retained; check unsliced preview.")
    common.source_meta(r,"ProfileDescription","V33 A1 mini profile; custom wireframe lid.")
    items=r.findall(".//"+common.tag("item"))
    assert abs(float(items[1].get("transform").split()[-1])-half[2])<1e-5
    data["3D/3dmodel.model"]=common.xml(r)
    conf=ET.fromstring(data["Metadata/model_settings.config"])
    label=f"Lid - {style} - 10 x {w} x 2 mm"
    for md in conf.findall("object")[1].findall(".//metadata"):
        if md.get("key")=="name":md.set("value",label)
    for md in conf.findall("plate")[1].findall("metadata"):
        if md.get("key")=="plater_name":md.set("value",label)
    data["Metadata/model_settings.config"]=common.xml(conf)
    pic=common.plate_render(v,f)
    for k in ("plate","plate_no_light","top"):data[f"Metadata/{k}_2.png"]=common.png(pic)
    base_image=Image.open(BytesIO(data["Metadata/plate_1.png"])).convert("RGBA")
    cover=common.cover([base_image,pic],[f"Base - 10 x {w} x 2 mm",label])
    for n,sz in (("thumbnail_3mf",(180,240)),("thumbnail_middle",(510,680)),("thumbnail_small",(141,188))):
        data[f"Auxiliaries/.thumbnails/{n}.png"]=common.png(cover.resize(sz))
    with ZipFile(target,"w",ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in data.items():z.writestr(k,b)
    with ZipFile(target) as z,ZipFile(source) as src:
        assert z.testzip() is None
        for k in ("3D/Objects/object_2.model","Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
            assert z.read(k)==src.read(k)
        old=ET.fromstring(src.read("3D/3dmodel.model"))
        assert [e.attrib for e in items]==[e.attrib for e in old.findall(".//{*}build/{*}item")]
        for i,item in enumerate(items):
            obj=ET.fromstring(z.read(f"3D/Objects/object_{i+2}.model"))
            vv=np.array([[float(a.get(k)) for k in ("x","y","z")] for a in obj.findall(".//{*}vertex")])
            ff=np.array([[int(a.get(k)) for k in ("v1","v2","v3")] for a in obj.findall(".//{*}triangle")])
            tr=np.array([float(x) for x in item.get("transform").split()])
            placed=vv@tr[:9].reshape(3,3)+tr[9:];placed[:,0]-=216*i
            assert placed[:,:2].min()>0 and placed[:,:2].max()<180
            assert abs(placed[:,2].min())<1e-5
            if i==1:
                assert np.allclose(vv,v,rtol=0,atol=1e-7) and np.array_equal(ff,f)
                mesh_check(vv[ff].astype(np.float32))
        ps=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
        assert np.allclose([float(t.get("top_z")) for t in ps.findall(".//layer")],[15.8,13.0])
    print(target.name,"archive, plate fit, unchanged base, profile and pause checks passed",flush=True)

def main():
    from shutil import copyfile
    cut=combine(motif_shapes())
    for w in (3,4):
        # Each source is the original checked blank V33 lid, not a previous
        # engraving. The base and exterior aren't rebuilt.
        plain=OUT/f"Lid_Hexagons_Hexagons_RegularHex{w}.stl"
        dst=OUT/f"Lid_Hexagons_Hexagons_RegularHex_{KEY}{w}.stl"
        build_lid(plain,dst,cut)
        prefix=ROOT/"projects"/"DiceBox_V33_FlatBase_Hexagons_Hexagons_RegularHex"
        package(Path(f"{prefix}_10x{w}x2.3mf"),Path(f"{prefix}_{KEY}_10x{w}x2.3mf"),dst,w,False)
        dst=STUDY/f"Lid{w}.stl"
        build_lid(PERSONALISED/f"Lid{w}.stl",dst,cut)
        prefix=ROOT/"projects"/"DiceBox_V33_GripKarlMedieval_RegularHex"
        package(Path(f"{prefix}_10x{w}x2.3mf"),Path(f"{prefix}_{KEY}_10x{w}x2.3mf"),dst,w,True)
        folder=OUT/"grip-study"/f"KarlMedieval_RegularHex_{KEY}"
        folder.mkdir(parents=True,exist_ok=True)
        copyfile(dst,folder/f"Lid{w}.stl");copyfile(PERSONALISED/f"Base{w}.stl",folder/f"Base{w}.stl")

if __name__=="__main__":main()
