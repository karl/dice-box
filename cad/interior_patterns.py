"""Optional original, recessed V33 interior-lid pattern prototypes.

All dimensions are mm, in the lid's established print orientation.
The default blank lid and its matched base remain unmodified. The three
studies cut only the cavity-facing surface; no material is added.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from io import BytesIO
import argparse
import sys
import math
import xml.etree.ElementTree as ET
import numpy as np
import manifold3d as mf
from shapely import affinity
from shapely.geometry import LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from PIL import Image
import contourpy
from parameters import Dimensions
from build import ROOT, OUT, load, save
from verify import project_mesh
sys.path.insert(0,str(ROOT))
import packagev16 as common

P=Dimensions()
DEPTH=.4
STROKE=.95
SAFE=box(-78,-10,78,10)
SOURCE=OUT/"grip-study/KarlMedieval_RegularHex"
FOLDER=OUT/"interior-study"
KEYS=("DiceMotifs","CelticKnotwork","Topography")

def line(points,closed=False):
    pts=list(points)
    return LineString(pts+[pts[0]] if closed else pts)

def stroke(lines,width=STROKE):
    return unary_union([path.buffer(width/2,quad_segs=6) for path in lines])

def label_paths(label):
    """Hand-authored simple monoline lettering; no tiny font details."""
    glyphs={
      "D":[[(0,0),(0,4),(1.2,4),(2.25,3.1),(2.25,.9),(1.2,0),(0,0)]],
      "0":[[(.65,0),(1.6,0),(2.25,.65),(2.25,3.35),(1.6,4),(.65,4),(0,3.35),(0,.65),(.65,0)]],
      "1":[[(.25,3.2),(1.15,4),(1.15,0)],[(.2,0),(2.1,0)]],
      "2":[[(0,3.2),(.65,4),(1.65,4),(2.25,3.4),(2.25,2.7),(0,.6),(0,0),(2.25,0)]],
      "4":[[(1.7,0),(1.7,4),(0,1.4),(2.25,1.4)]],
      "6":[[(2.1,3.6),(1.45,4),(.65,3.8),(0,2.6),(0,.65),(.6,0),(1.65,0),(2.25,.65),(2.25,1.65),(1.65,2.25),(0,2.25)]],
      "8":[[(.6,2),(0,2.65),(0,3.4),(.65,4),(1.6,4),(2.25,3.4),(2.25,2.65),(1.65,2),(.6,2),(0,1.35),(0,.6),(.65,0),(1.6,0),(2.25,.6),(2.25,1.35),(1.65,2)]],
    }
    spacing=3.55
    shift=(spacing*(len(label)-1)+2.25)/2
    return [affinity.translate(line(path),xoff=i*spacing-shift,yoff=-9.0)
            for i,c in enumerate(label) for path in glyphs[c]]

def dice_motifs():
    # Clean, recognisable original geometric icons, tied to the real die
    # centres in the box (X does not change when the lid is flipped).
    tri=[(0,6),(-6,-5),(6,-5)]
    cube=[(0,6),(5.8,3),(5.8,-3),(0,-6),(-5.8,-3),(-5.8,3)]
    octa=[(0,6),(5.7,0),(0,-6),(-5.7,0)]
    kite=[(0,6),(5.6,1.5),(4.5,-2.3),(0,-6),(-4.5,-2.3),(-5.6,1.5)]
    dec=[(6.2*math.cos(math.pi/2+i*math.pi/5),6.2*math.sin(math.pi/2+i*math.pi/5)) for i in range(10)]
    pent=[(3.25*math.cos(math.pi/2+i*2*math.pi/5),3.25*math.sin(math.pi/2+i*2*math.pi/5)) for i in range(5)]
    ico=cube
    paths=[
        [line(tri,True),*[line([v,(0,-1.2)]) for v in tri]],
        [line(cube,True),*[line([(0,0),cube[i]]) for i in (1,3,5)]],
        [line(octa,True),line([octa[1],(0,-.65),octa[3]]),line([octa[0],(0,-.65),octa[2]])],
        [line(kite,True),line([kite[0],(0,-.6),kite[3]]),line([kite[5],(0,-.6),kite[1]])],
        [line(kite,True),line([kite[0],(0,-.6),kite[3]]),line([kite[5],(0,-.6),kite[1]])],
        [line(dec,True),line(pent,True),*[line([pent[i],dec[2*i]]) for i in range(5)]],
        [line(ico,True),line([ico[i] for i in (0,2,4)],True),line([ico[i] for i in (1,3,5)],True)],
    ]
    # The two overlapping triangles in the D20 motif are simplified to
    # three inner facet lines to avoid a dense, tiny centre.
    paths[-1]=[line(ico,True),line([ico[i] for i in (0,2,4)],True),
               line([(0,1.0),ico[0]]),line([(0,1.0),ico[2]]),line([(0,1.0),ico[4]])]
    labels=("D4","D6","D8","D10","D100","D12","D20")
    all_paths=[]
    for x,icon,label in zip(P.dice_centres,paths,labels):
        all_paths += [affinity.translate(path,xoff=x,yoff=2.6) for path in icon]
        all_paths += [affinity.translate(path,xoff=x) for path in label_paths(label)]
    return stroke(all_paths,.9)

def celtic_knotwork():
    """Closed two-strand interlace with a real alternating over/under weave.

    Each ribbon has two recessed border lines. Cut only the underpass
    out at each crossing, leaving the upper ribbon uninterrupted.
    """
    a=68.5; amp=6.0; crossings=8
    x=np.linspace(-a,a,1051)
    y=amp*np.cos(crossings*np.pi*(x+a)/(2*a))
    # Smooth return bends on the two ends; split the closed ribbon paths at
    # the midpoint of the bends, where they meet with the same tangent.
    # A starts leftmost -> top-left -> top wave -> top-right -> rightmost.
    t=np.linspace(np.pi,np.pi/2,49)
    left_top=np.c_[-a+amp*np.cos(t),amp*np.sin(t)]
    t=np.linspace(np.pi/2,0,49)
    right_top=np.c_[a+amp*np.cos(t),amp*np.sin(t)]
    t=np.linspace(np.pi,1.5*np.pi,49)
    left_bottom=np.c_[-a+amp*np.cos(t),amp*np.sin(t)]
    t=np.linspace(-np.pi/2,0,49)
    right_bottom=np.c_[a+amp*np.cos(t),amp*np.sin(t)]
    curves=(line(np.vstack([left_top,np.c_[x[1:-1],y[1:-1]],right_top])),
            line(np.vstack([left_bottom,np.c_[x[1:-1],-y[1:-1]],right_bottom])))
    # 3.6 mm ribbon, 0.95 mm-wide paired recessed outlines. Clear
    # underpass gap of 0.65 mm beyond the overpass's outer edge.
    outer=1.8; inner=outer-STROKE
    ribbons=[path.buffer(outer,cap_style="flat",quad_segs=8)
             -path.buffer(inner,cap_style="flat",quad_segs=8) for path in curves]
    for j in range(crossings):
        xc=-a+2*a*(j+.5)/crossings
        above=j%2; below=1-above
        cut=curves[above].buffer(outer+.65,cap_style="flat",quad_segs=8)&box(xc-6,-10,xc+6,10)
        ribbons[below]=ribbons[below]-cut
    return unary_union(ribbons).buffer(0).simplify(.015,preserve_topology=True)

def topography():
    """Original softly joined mountain contour field, evenly spaced in XY."""
    xs=np.linspace(-78,78,625)
    ys=np.linspace(-10,10,101)
    xx,yy=np.meshgrid(xs,ys)
    # Mild coordinate warping adds organic curves without tight turns.
    u=xx+1.8*np.sin(yy/4.0+xx/17.0)
    v=yy+1.0*np.sin(xx/10.0)+.35*np.cos(xx/7.0+yy/5.0)
    distances=np.array([np.hypot((u-cx)/1.6,v-cy)
                         for cx,cy in ((-54,-3),(0,3),(54,-2))])
    # Soft minimum gives smooth saddle junctions, like a contour map.
    field=-np.log(np.exp(-.52*distances).sum(0))/.52
    contours=contourpy.contour_generator(x=xs,y=ys,z=field)
    # Keep ends round and clear of the surrounding vertical cavity walls.
    inner=box(-77.2,-9.2,77.2,9.2)
    paths=[]
    for level in np.arange(2.5,24,2.5):
        for arr in contours.lines(float(level)):
            q=line(arr).intersection(inner)
            for g in getattr(q,"geoms",(q,)):
                if g.geom_type=="LineString" and g.length>=3.5:
                    paths.append(g.simplify(.035))
    return stroke(paths,.95)

DESIGNS={"DiceMotifs":dice_motifs,"CelticKnotwork":celtic_knotwork,"Topography":topography}

def section_for(key):
    shape=DESIGNS[key]()
    assert shape.is_valid and not shape.is_empty
    assert SAFE.covers(shape),("outside engraving area",key,shape.bounds)
    rings=[]
    for g in getattr(shape,"geoms",(shape,)):
        g=orient(g,sign=1.)
        assert g.area>.025,(key,"tiny isolated cut",g.area)
        rings.append(np.asarray(g.exterior.coords[:-1]))
        rings.extend(np.asarray(r.coords[:-1]) for r in g.interiors)
    section=mf.CrossSection(rings)
    assert abs(section.area()-shape.area)<.02
    return section

def source_3mf(w):
    return ROOT/"projects"/f"DiceBox_V33_GripKarlMedieval_RegularHex_10x{w}x2.3mf"

def project_path(key,w):
    return ROOT/"projects"/f"DiceBox_V33_GripKarlMedieval_RegularHex_{key}_10x{w}x2.3mf"

def lid_path(key,w):
    return FOLDER/key/f"Lid{w}.stl"

def cut_lid(old,section,p=P):
    """Apply an interior pattern to an otherwise complete lid."""
    floor=p.lid_roof-DEPTH
    # Hex/blank roof leaves at least 1.9 mm of backing. The deeper
    # Lorean exterior engraving needs a slightly more conservative datum.
    backing_z=max(.50,p.engraving_depth+.05) if p.top=="lorean" else .50
    for z in np.linspace(backing_z,p.lid_roof-.001,24):
        assert (section-old.slice(float(z))).area()<.002,("insufficient backing",z)
    assert (section^old.slice(p.lid_roof+.005)).area()<.002
    cutter=section.extrude(DEPTH+.05).translate((0,0,floor))
    new=old-cutter
    assert new.status()==mf.Error.NoError and len(new.decompose())==1
    assert (new-old).volume()<.002
    assert abs(old.volume()-new.volume()-section.area()*DEPTH)<.03
    assert (old-new-cutter).volume()<.002
    return new

def engrave(key,w):
    section=section_for(key)
    base=load(SOURCE/f"Base{w}.stl")
    old=load(SOURCE/f"Lid{w}.stl")
    new=cut_lid(old,section)
    # Outside and every other part of the lid are identical. Since material
    # is removed only beneath the die-facing plane, clearance cannot shrink.
    print(key,w,"cut",round(section.area()*DEPTH,2),"mm³; backing >=1.9 mm",flush=True)
    cap=new.rotate((180,0,0)).translate((0,0,2*P.half_height))
    assert (base^cap).volume()<.005
    for dz in (.2,.5,1.,2.,4.,8.):
        assert (base^cap.translate((0,0,dz))).volume()<.005
    for dx,dy in ((.23,0),(0,.23),(-.23,0),(0,-.23)):
        assert (base^cap.translate((dx,dy,0))).volume()<.005
    return new

def package(key,w,source=None,target=None,mesh_dir=None,lid_name="Lid",personalised=True):
    """Use a checked blank-interior 3MF, replacing only its lid and previews."""
    source=source or source_3mf(w)
    target=target or project_path(key,w)
    mesh_dir=mesh_dir or lid_path(key,w).parent
    with ZipFile(source) as src:
        data={name:src.read(name) for name in src.namelist()}
    common.design=lid_name
    v,f,half=common.geom_for("Lid",w,False,mesh_dir=mesh_dir)
    name="3D/Objects/object_3.model"
    data[name]=common.mesh_xml(data[name],v,f)
    r=ET.fromstring(data["3D/3dmodel.model"])
    r.set("xmlns:BambuStudio","http://schemas.bambulab.com/package/2021")
    common.source_meta(r,"Title",f"V33 RegularHex — {'Karl / ' if personalised else ''}{key}, 10x{w}x2 magnets")
    common.source_meta(r,"Description",f"V33 RegularHex with optional {key} recessed 0.4 mm inside the lid. Existing geometry and magnet pauses retained. Check unsliced print preview.")
    common.source_meta(r,"ProfileDescription",f"Original V33 A1 mini profile; {key} lid engraving prototype.")
    items=r.findall(".//"+common.tag("item"))
    old_transform=np.array([float(x) for x in items[1].get("transform").split()])
    assert abs(old_transform[-1]-half[2])<1e-5
    data["3D/3dmodel.model"]=common.xml(r)
    conf=ET.fromstring(data["Metadata/model_settings.config"])
    label=f"Lid - {key} - 10 x {w} x 2 mm"
    for md in conf.findall("object")[1].findall(".//metadata"):
        if md.get("key")=="name":md.set("value",label)
    for md in conf.findall("plate")[1].findall("metadata"):
        if md.get("key")=="plater_name":md.set("value",label)
    data["Metadata/model_settings.config"]=common.xml(conf)
    pic=common.plate_render(v,f)
    for k in ("plate","plate_no_light","top"):
        data[f"Metadata/{k}_2.png"]=common.png(pic)
    base_image=Image.open(BytesIO(data["Metadata/plate_1.png"])).convert("RGBA")
    cover=common.cover([base_image,pic],[f"Base - 10 x {w} x 2 mm",label])
    for n,sz in (("thumbnail_3mf",(180,240)),("thumbnail_middle",(510,680)),("thumbnail_small",(141,188))):
        data[f"Auxiliaries/.thumbnails/{n}.png"]=common.png(cover.resize(sz))
    with ZipFile(target,"w",ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in data.items():z.writestr(k,b)

def verify(key,w):
    expected=engrave(key,w)
    lid=load(lid_path(key,w))
    assert (expected-lid).volume()+(lid-expected).volume()<.006
    with ZipFile(project_path(key,w)) as z,ZipFile(source_3mf(w)) as src:
        assert z.testzip() is None
        for k in ("3D/Objects/object_2.model","Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
            assert z.read(k)==src.read(k),(key,w,k)
        root=ET.fromstring(z.read("3D/3dmodel.model"))
        old=ET.fromstring(src.read("3D/3dmodel.model"))
        items=root.findall(".//{*}build/{*}item")
        assert [e.attrib for e in items]==[e.attrib for e in old.findall(".//{*}build/{*}item")]
        for i in range(2):
            v,m=project_mesh(z,i)
            assert m.status()==mf.Error.NoError
            tr=np.array([float(x) for x in items[i].get("transform").split()])
            placed=v@tr[:9].reshape(3,3)+tr[9:]
            placed[:,0]-=216*i
            assert placed[:,:2].min()>0 and placed[:,:2].max()<180
            assert abs(placed[:,2].min())<1e-5
            if i==1:
                common.design="Lid"
                ev,ef,_=common.geom_for("Lid",w,False,mesh_dir=lid_path(key,w).parent)
                np.testing.assert_allclose(v,ev,atol=1e-7,rtol=0)
                obj=ET.fromstring(z.read("3D/Objects/object_3.model"))
                f=np.array([[int(t.get(k)) for k in ("v1","v2","v3")] for t in obj.findall(".//{*}triangle")])
                np.testing.assert_array_equal(f,ef)
                assert abs(m.volume()-lid.volume())<.06
        ps=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
        assert np.allclose([float(t.get("top_z")) for t in ps.findall(".//layer")],[15.8,13.0])
    print(project_path(key,w).name,"assembly, geometry, backing, archive, plate and pause checks passed",flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern",choices=KEYS)
    parser.add_argument("--verify-only",action="store_true")
    args=parser.parse_args()
    for key in ((args.pattern,) if args.pattern else KEYS):
        for w in (3,4):
            if not args.verify_only:
                save(engrave(key,w),lid_path(key,w))
                package(key,w)
            verify(key,w)

if __name__=="__main__":main()
