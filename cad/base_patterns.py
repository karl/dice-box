"""Three optional, recessed V33 base patterns for the 0.4 mm nozzle.

Generate only on the inner top lands between the dice pockets.
The magnet roofs and the complete alignment interface are excluded.
The blank base and lid remain the default.
"""
import argparse
from functools import lru_cache
from io import BytesIO
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET
import math
import numpy as np
import manifold3d as mf
from shapely import affinity, maximum_inscribed_circle
from shapely.geometry import Polygon, LineString, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from PIL import Image
from build import ROOT, OUT, load, save
from interior_patterns import P, SOURCE, source_3mf, common, stroke, line
from verify import project_mesh

KEYS=("BaseTopography","BaseCeltic","BaseRunes")
DEPTH=.4
STROKE=.85
POCKET_MARGIN=.8
BACKING=1.4
Z=P.mouth_z
# Inside the lid's 161 x 25 mm free cavity, keeping a separate mating
# perimeter and the grip lip. Widest magnet starts at |x|=81.8 mm.
ENVELOPE=box(-79.5,-11.8,79.5,11.8)
FOLDER=OUT/"base-interior-study"

def area_polys(section):
    pos=[]; neg=[]
    for q in section.to_polygons():
        a=.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))
        (pos if a>0 else neg).append(Polygon(q))
    holes=unary_union(neg)
    return unary_union(pos)-holes,holes

@lru_cache(maxsize=2)
def safe_region(w=4):
    part=load(SOURCE/f"Base{w}.stl")
    top,pockets=area_polys(part.slice(Z-.001))
    safe=top.intersection(ENVELOPE).difference(pockets.buffer(POCKET_MARGIN))
    # Require solid backing below each proposed cut and keep clearance from
    # cavity walls through the full guarded depth, not merely at the top.
    for z in np.linspace(Z-DEPTH-BACKING,Z-.001,12):
        safe=safe.intersection(area_polys(part.slice(float(z)))[0].buffer(-.65))
    return safe.buffer(-.005),pockets

def lines_of(g):
    if g.geom_type=="LineString":
        if g.length>1e-8:yield g
    else:
        for child in getattr(g,"geoms",()):yield from lines_of(child)

def polys_of(g):
    if g.geom_type=="Polygon":
        if not g.is_empty:yield g
    else:
        for child in getattr(g,"geoms",()):yield from polys_of(child)

def topographic(safe,pockets):
    centre=safe.buffer(-STROKE/2-.02)
    paths=[]
    # Parallel contours of the actual pocket outlines. Merged offsets
    # form saddle regions, and each line stops cleanly at the safe lands.
    for offset in np.arange(1.4,9.0,1.8):
        rings=pockets.buffer(float(offset),quad_segs=10).boundary
        paths.extend(q.simplify(.015) for q in lines_of(rings.intersection(centre)) if q.length>=2.5)
    return stroke(paths,STROKE)

# Regions around larger triangular lands; leave the thin D4/D6 web alone.
ZONES=((-79.5,-60.5),(-43,-26),(-22,-6),(-3,15),(20,34),(43,62),(75,79.5))

def zone_shapes(safe):
    for i,(a,b) in enumerate(ZONES):
        for side in (1,-1):
            region=safe.intersection(box(a,0 if side>0 else -11.8,b,11.8 if side>0 else 0))
            if region.area>4.:
                yield i,side,region

def longest_axis(region,amp):
    """Longest capsule axis on the safe land, avoiding any thin fragments."""
    eroded=region.buffer(-(amp+STROKE/2+.04))
    best=None
    if eroded.is_empty:return None
    for angle in range(-90,90,10):
        q=affinity.rotate(eroded,-angle,origin=(0,0))
        a,b,c,d=q.bounds
        for y in np.linspace(b,d,max(2,int((d-b)/.25)+1)):
            for seg in lines_of(q.intersection(LineString([(a-1,y),(c+1,y)]))):
                if best is None or seg.length>best[0]:
                    coords=np.asarray(seg.coords)
                    middle=(coords[0]+coords[-1])/2
                    t=math.radians(angle)
                    center=(middle[0]*math.cos(t)-middle[1]*math.sin(t),middle[0]*math.sin(t)+middle[1]*math.cos(t))
                    best=(seg.length,angle,center)
    return best

def braid(length,amp,crossings):
    """Closed fine-line Celtic braid; alternate overpasses with real gaps."""
    a=length/2
    x=np.linspace(-a,a,161)
    y=amp*np.cos(crossings*np.pi*(x+a)/(2*a))
    curves=[line(np.c_[x,y]),line(np.c_[x,-y])]
    # Close the left and right bends with tangent semicircles.
    t=np.linspace(np.pi/2,3*np.pi/2,33)
    l=line(np.c_[-a+amp*np.cos(t),amp*np.sin(t)])
    t=np.linspace(-np.pi/2,np.pi/2,33)
    r=line(np.c_[a+amp*np.cos(t),amp*np.sin(t)])
    visible=list(curves)
    for j in range(crossings):
        xc=-a+2*a*(j+.5)/crossings
        over=j%2
        mask=curves[over].buffer(STROKE+.55,quad_segs=8)&box(xc-2,-4,xc+2,4)
        visible[1-over]=visible[1-over]-mask
    parts=[q for g in visible for q in lines_of(g) if q.length>=.6]+[l,r]
    return stroke(parts,STROKE).simplify(.012,preserve_topology=True)

def celtic(safe,pockets):
    shapes=[]
    for i,side,region in zone_shapes(safe):
        # Compact, narrow interlaces rather than forcing a band across a
        # thin divider. Preserve round ends and over/under crossing gaps.
        candidates=[]
        for amp in (1.4,1.25,1.1):
            axis=longest_axis(region,amp)
            if axis and axis[0]>=3.7:
                length,angle,center=axis
                n=2 if length>=8.0 else 1
                g=braid(length,amp,n)
                g=affinity.translate(affinity.rotate(g,angle,origin=(0,0)),*center)
                if region.covers(g):candidates.append((g.area,g))
        if candidates:shapes.append(max(candidates,key=lambda x:x[0])[1])
    return unary_union(shapes)

# Original monoline fantasy sigils rather than an existing alphabet.
# Open geometry and restrained intersections at nozzle-scale.
GLYPHS=(
    [[(-1,-.7),(0,1),(1,-.7)],[(-.63,-.1),(.63,-.1)],[(0,-.1),(0,-1)]],
    [[(0,-1),(0,1),(.85,.35),(0,-.15),(-.85,.35)]],
    [[(-1,.1),(0,1),(1,.1),(0,-1),(-1,.1)],[(0,1),(0,-1)]],
    [[(-1,-.75),(0,.1),(1,-.75)], [(-.8,.15),(0,.95),(.8,.15)],[(0,.95),(0,-1)]],
    [[(-.85,.85),(.85,.85),(0,-.05),(.8,-.85)],[(0,-.05),(-.8,-.85)]],
    [[(-1,.65),(0,-.1),(1,.65)],[(0,-1),(0,1)], [(-.55,-.6),(0,-1),(.55,-.6)]],
    [[(-.9,-.85),(-.9,.85),(0,.15),(.9,.85),(.9,-.85)]],
)
def runes(safe,pockets):
    shapes=[]
    for i,side,region in zone_shapes(safe):
        # Max-radius location makes a compact, readable sigil in each
        # spacious land; tiny edge fragments deliberately remain blank.
        c=maximum_inscribed_circle(region,tolerance=.02)
        pts=list(c.coords)
        if len(pts)<2:continue
        x,y=pts[0]; radius=c.length
        scale=min(2.8,(radius-STROKE/2-.10)/1.415)
        if scale<1.45:continue
        g=stroke([line([(x+scale*a,y+scale*b) for a,b in path]) for path in GLYPHS[i]],STROKE)
        if region.covers(g):shapes.append(g)
    return unary_union(shapes)

DESIGNS=dict(zip(KEYS,(topographic,celtic,runes)))

@lru_cache(maxsize=3)
def shape_for(key):
    # Use the intersection of both hardware variants, so decoration is
    # precisely identical in X/Y. Magnet voids are outside ENVELOPE.
    s4,pockets=safe_region(4)
    s3,_=safe_region(3)
    safe=s4.intersection(s3)
    result=DESIGNS[key](safe,pockets)
    assert result.is_valid and not result.is_empty and safe.covers(result)
    assert all(q.area>.15 for q in polys_of(result))
    return result

def section_for(key):
    shape=shape_for(key)
    rings=[]
    for g in polys_of(shape):
        g=orient(g,sign=1.)
        rings.append(np.asarray(g.exterior.coords[:-1]))
        rings.extend(np.asarray(r.coords[:-1]) for r in g.interiors)
    section=mf.CrossSection(rings)
    assert abs(section.area()-shape.area)<.02
    return section

def project_path(key,w):
    return ROOT/"projects"/f"DiceBox_V33_GripKarlMedieval_RegularHex_{key}_10x{w}x2.3mf"

def base_path(key,w):
    return FOLDER/key/f"Base{w}.stl"

def engrave(key,w):
    section=section_for(key)
    old=load(SOURCE/f"Base{w}.stl")
    lid=load(SOURCE/f"Lid{w}.stl")
    cutter=section.extrude(DEPTH+.05).translate((0,0,Z-DEPTH))
    # Full protected solid backing. No change to pocket surface nor
    # to magnet cover, corner, external pattern, or alignment interface.
    for z in np.linspace(Z-DEPTH-BACKING,Z-.001,32):
        assert (section-old.slice(float(z))).area()<.002,(key,z)
    assert (section^old.slice(Z+.005)).area()<.002
    magnet_inset=P.magnet_x-(w+P.magnet_clearance)/2
    assert max(abs(x) for x in shape_for(key).bounds[::2])<magnet_inset-1.5
    new=old-cutter
    assert new.status()==mf.Error.NoError and len(new.decompose())==1
    assert (new-old).volume()<.002
    assert abs(old.volume()-new.volume()-section.area()*DEPTH)<.03
    assert (old-new-cutter).volume()<.002
    intact=old-new
    # Check the full magnet cover region on both ends, including the
    # material over/alongside all four voids, unchanged.
    for sign in (-1,1):
        end=mf.Manifold.cube((11,36,17)).translate((79.9 if sign>0 else -90.9,-18,0))
        assert (intact^end).volume()<.002
    cap=lid.rotate((180,0,0)).translate((0,0,2*P.half_height))
    assert (new^cap).volume()<.005
    for dz in (.2,.5,1.,2.,4.,8.):
        assert (new^cap.translate((0,0,dz))).volume()<.005
    for dx,dy in ((.23,0),(0,.23),(-.23,0),(0,-.23)):
        assert (new^cap.translate((dx,dy,0))).volume()<.005
    print(key,w,"cut",round(section.area()*DEPTH,2),"mm³; backing >=1.4 mm; magnets unchanged",flush=True)
    return new

def package(key,w):
    with ZipFile(source_3mf(w)) as z:data={name:z.read(name) for name in z.namelist()}
    common.base_design="Base"
    v,f,half=common.geom_for("Base",w,False,mesh_dir=base_path(key,w).parent)
    data["3D/Objects/object_2.model"]=common.mesh_xml(data["3D/Objects/object_2.model"],v,f)
    r=ET.fromstring(data["3D/3dmodel.model"])
    r.set("xmlns:BambuStudio","http://schemas.bambulab.com/package/2021")
    common.source_meta(r,"Title",f"V33 RegularHex — Karl / {key}, 10x{w}x2 magnets")
    common.source_meta(r,"Description",f"V33 RegularHex with optional 0.4 mm recessed {key} on the base interior. Existing lid and magnet pauses retained. Check unsliced print preview.")
    common.source_meta(r,"ProfileDescription",f"Original V33 A1 mini profile; {key} engraving prototype.")
    items=r.findall(".//"+common.tag("item"))
    tr=np.array([float(x) for x in items[0].get("transform").split()])
    assert abs(tr[-1]-half[2])<1e-5
    data["3D/3dmodel.model"]=common.xml(r)
    conf=ET.fromstring(data["Metadata/model_settings.config"])
    label=f"{key} - 10 x {w} x 2 mm"
    for md in conf.findall("object")[0].findall(".//metadata"):
        if md.get("key")=="name":md.set("value",label)
    for md in conf.findall("plate")[0].findall("metadata"):
        if md.get("key")=="plater_name":md.set("value",label)
    data["Metadata/model_settings.config"]=common.xml(conf)
    pic=common.plate_render(v,f)
    for k in ("plate","plate_no_light","top"):data[f"Metadata/{k}_1.png"]=common.png(pic)
    lid_image=Image.open(BytesIO(data["Metadata/plate_2.png"])).convert("RGBA")
    cover=common.cover([pic,lid_image],[label,f"Lid - 10 x {w} x 2 mm"])
    for n,sz in (("thumbnail_3mf",(180,240)),("thumbnail_middle",(510,680)),("thumbnail_small",(141,188))):
        data[f"Auxiliaries/.thumbnails/{n}.png"]=common.png(cover.resize(sz))
    with ZipFile(project_path(key,w),"w",ZIP_DEFLATED,compresslevel=6) as z:
        for k,b in data.items():z.writestr(k,b)

def verify(key,w):
    expected=engrave(key,w)
    base=load(base_path(key,w))
    assert (expected-base).volume()+(base-expected).volume()<.006
    with ZipFile(project_path(key,w)) as z,ZipFile(source_3mf(w)) as src:
        assert z.testzip() is None
        for k in ("3D/Objects/object_3.model","Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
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
            if i==0:
                common.base_design="Base"
                ev,ef,_=common.geom_for("Base",w,False,mesh_dir=base_path(key,w).parent)
                np.testing.assert_allclose(v,ev,atol=1e-7,rtol=0)
                obj=ET.fromstring(z.read("3D/Objects/object_2.model"))
                f=np.array([[int(t.get(k)) for k in ("v1","v2","v3")] for t in obj.findall(".//{*}triangle")])
                np.testing.assert_array_equal(f,ef)
                assert abs(m.volume()-base.volume())<.06
        ps=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
        assert np.allclose([float(t.get("top_z")) for t in ps.findall(".//layer")],[15.8,13.0])
    print(project_path(key,w).name,"assembly, geometry, backing, archive, plate and pause checks passed",flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern",choices=KEYS)
    parser.add_argument("--verify-only",action="store_true")
    args=parser.parse_args()
    for key in (args.pattern,) if args.pattern else KEYS:
        for w in (3,4):
            if not args.verify_only:
                save(engrave(key,w),base_path(key,w))
                package(key,w)
            verify(key,w)

if __name__=="__main__":main()
