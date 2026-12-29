"""Five additional original / attributed V33 interior-lid dice motif styles.

Only the lid cavity-facing roof is engraved; the existing base stays
plain. Both magnet hardware widths use identical XY ornaments.
"""
import argparse
from contextlib import contextmanager
from functools import lru_cache
import math
import numpy as np
import trimesh
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from shapely import affinity
from shapely.geometry import Polygon, MultiPoint, box
from shapely.ops import unary_union
from build import ROOT, OUT, manifold, save
from dice import canonical_vertices
import interior_patterns as ip
from interior_patterns import P, SAFE, line, stroke, label_paths

KEYS=("DiceHeritage","DiceWireframe","DiceFaceNumbers","DiceCarved","DiceHexSeals")
REFINED_KEY="DiceWireframeRefined"
SELECTED_KEY="DiceWireframeSelected"
FOLDER=OUT/"dice-motif-study"
LABELS=("4","6","8","10","00","12","20")
STROKE=.9

def parts(g):
    if g.geom_type=="Polygon":
        if not g.is_empty:yield g
    else:
        for p in getattr(g,"geoms",()):yield from parts(p)

def clean(shape, min_hole=.32, min_part=.08):
    """Suppress nearly unprintable residual islands and isolated cuts."""
    return unary_union([Polygon(g.exterior, [h.coords for h in g.interiors
                         if Polygon(h).area>=min_hole])
                         for g in parts(shape) if g.area>=min_part]).buffer(0)

def centred(g):
    a,b,c,d=g.bounds
    return affinity.translate(g,-(a+c)/2,-(b+d)/2)

def scaled(g,width,height):
    a,b,c,d=g.bounds
    factor=min(width/(c-a),height/(d-b))
    return affinity.scale(centred(g),factor,factor,origin=(0,0))

def place(shapes):
    result=unary_union([affinity.translate(s,xoff=x)
                        for s,x in zip(shapes,P.dice_centres)])
    assert result.is_valid and SAFE.covers(result)
    return result

@lru_cache(maxsize=1)
def heritage_icons():
    """Extract the seven actual recessed motifs from the tracked upstream STL.

    Polyhedral dice icons: Lonnie Tapscott, The Noun Project (CC BY 3.0).
    Source model: Nollva's Cool D&D Dice-Set Container (CC BY 4.0).
    The 3.8 mm section crosses the 1.2 mm original inside-lid recess.
    Preserve signed nested rings (including digits inside enclosed facets).
    """
    source=trimesh.load_mesh(ROOT/"input"/"Hingeless Dice Box.stl")
    lid=max(source.split(),key=lambda p:len(p.faces))
    lid.apply_translation(-lid.bounds.mean(0)*[1,1,0])
    section=manifold(lid.vertices,lid.faces).slice(3.8)
    solid=Polygon()
    for q in sorted(section.to_polygons(),key=lambda q:Polygon(q).area,reverse=True):
        sign=.5*np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1))
        p=Polygon(q)
        solid=solid.union(p) if sign>0 else solid.difference(p)
    recess=box(-91,-13,91,13)-solid
    # Centres of the original seven symbols on the 209 mm source.
    old_centres=(-78.35,-52.3,-26.45,-.45,25.65,51.4,76.9)
    icons=[]
    for x in old_centres:
        icon=recess.intersection(box(x-12,-13,x+12,13))
        # Original inner facet lines were as fine as a fraction of a
        # millimetre. Thicken after uniform scaling to the new lid.
        icon=scaled(icon,13.45 if not icons else 15.9,16.4)
        # Widen the attached outer/facet network but preserve the
        # originally bolder numeral strokes and their counters.
        pieces=list(parts(icon))
        main=max(pieces,key=lambda p:p.area)
        framework=main.buffer(.29,quad_segs=5)
        numerals=unary_union([p.buffer(.075,quad_segs=5)
                              for p in pieces if p is not main])
        icon=clean(unary_union([framework,numerals]).simplify(.018),min_hole=.25)
        assert icon.area>35
        icons.append(icon)
    return tuple(icons)

def heritage():
    return place(heritage_icons())

def true_projection(vertices,angles,width,height):
    """Orthographic visible polyhedral edges, no triangulation diagonals."""
    v=Rotation.from_euler("xyz",angles,degrees=True).apply(vertices)
    hull=ConvexHull(v)
    edges={}
    for tri,n in zip(hull.simplices,hull.equations[:,:3]):
        for i,j in ((0,1),(1,2),(2,0)):
            edges.setdefault(tuple(sorted((tri[i],tri[j]))),[]).append(n)
    ix,iy=np.ptp(v[:,:2],axis=0)
    pp=(v[:,:2]-(v[:,:2].max(0)+v[:,:2].min(0))/2)*min(width/ix,height/iy)
    paths=[]
    for (i,j),ns in edges.items():
        if len(ns)!=2 or np.dot(ns[0],ns[1])>1-1e-6:continue
        if max(n[2] for n in ns)>1e-6:
            paths.append(line([pp[i],pp[j]]))
    silhouette=MultiPoint(pp).convex_hull
    return silhouette,paths

# The D10 and percentile are deliberately viewed from different angles
# in the unlabelled wireframe and carved treatments.
ANGLES=((20,12,192),(25,-29,20),(26,16,15),(18,62,-13),
        (32,69,18),(22,14,8),(21,12,10))
# A face-on view of one D12 pentagon makes its five neighbours equal.
# The old projection had a face normal almost perpendicular to the view
# (dot product .0147), producing the flattened lower facet.
D12_REFINED_ANGLE=(0.,math.degrees(math.atan(2/(1+math.sqrt(5)))),-18.)
REFINED_ANGLES=(*ANGLES[:5],D12_REFINED_ANGLE,*ANGLES[6:])

def projections(width=16.6,height=17.1,angles=ANGLES):
    return [true_projection(v,a,13.4 if i==0 else width,height)
            for i,(v,a) in enumerate(zip(canonical_vertices(),angles))]

def wireframe():
    return place([clean(stroke(paths,STROKE),min_hole=.50)
                  for _,paths in projections()])

def refined_wireframe():
    return place([clean(stroke(paths,STROKE),min_hole=.50)
                  for _,paths in projections(angles=REFINED_ANGLES)])

def number_paths(label,height=5.5,max_width=12.0):
    raw=unary_union(label_paths(label))
    # label_paths has text at y=-9..-5; centre it on the emblem.
    raw=scaled(raw,max_width,height)
    return raw

def regular(n,r=1,phase=math.pi/2):
    return Polygon([(r*math.cos(phase+2*math.pi*i/n),
                     r*math.sin(phase+2*math.pi*i/n)) for i in range(n)])

def face_shapes():
    """Bold front-on, number-first emblems; silhouettes are deliberately
    simplified to read on a 0.4 mm nozzle rather than replicate a die."""
    tri=Polygon([(0,1),(-.9,-.75),(.9,-.75)])
    sq=box(-.9,-.9,.9,.9)
    octa=Polygon([(0,1),(.88,0),(0,-1),(-.88,0)])
    kite=Polygon([(0,1),(.9,.15),(.62,-.48),(0,-1),(-.62,-.48),(-.9,.15)])
    return (tri,sq,octa,kite,kite,regular(5),regular(6))

def face_numbers():
    items=[]
    for i,(poly,label) in enumerate(zip(face_shapes(),LABELS)):
        outline=scaled(poly,13.4 if i==0 else 16.8,16.4)
        outline=centred(outline)
        edge=stroke([line(outline.exterior.coords)],1.0)
        inside=outline.buffer(-1.35)
        # A triangular emblem needs its numeral a little lower.
        y=-2.3 if i==0 else 0.
        num=None
        for h in np.arange(6.3,2.7,-.2):
            n=affinity.translate(stroke([number_paths(label,h,11.7)],.95),yoff=y)
            if inside.covers(n):num=n;break
        assert num is not None,label
        items.append(clean(unary_union([edge,num])))
    return place(items)

def carved():
    # Wide recessed facet fields and flush dividing ridges produce an
    # inverse-relief look; there is no material projecting at the dice.
    items=[]
    for sil,paths in projections(width=16.8,height=17.2):
        fields=sil.buffer(-.10)-stroke(paths,1.05)
        # Omit small sliver facets that would not slice reliably.
        fields=unary_union([q for q in parts(fields) if q.area>1.0 and not q.buffer(-.38).is_empty])
        # The facets themselves form the outer silhouette.
        items.append(clean(fields,min_hole=.65))
    return place(items)

def hex_seals():
    # Hexagonal badges echo the outside honeycomb with a smaller wireframe
    # icon over a monoline number. All frames fit the same first-die width.
    frame=Polygon([(0,9.15),(6.65,5.3),(6.65,-5.3),(0,-9.15),(-6.65,-5.3),(-6.65,5.3)])
    border=stroke([line(frame.exterior.coords)],.85)
    items=[]
    for i,(_,paths) in enumerate(projections(width=8.0,height=6.5)):
        # Same badge size; smaller central illustration and a distinct
        # number (00 for the percentile die).
        # The first projection's 13.4 width clamp is reduced here too.
        if i==0:
            _,paths=true_projection(canonical_vertices()[0],ANGLES[0],8.0,6.5)
        icon=affinity.translate(stroke(paths,.8),yoff=2.3)
        num=affinity.translate(stroke([number_paths(LABELS[i],3.3,7.7)],.8),yoff=-4.15)
        inner=frame.buffer(-.95)
        assert inner.covers(icon) and inner.covers(num) and icon.distance(num)>.6,(i,inner.covers(icon),inner.covers(num),icon.distance(num))
        items.append(clean(unary_union([border,icon,num]),min_hole=.35))
    return place(items)

DESIGNS=dict(zip(KEYS,(heritage,wireframe,face_numbers,carved,hex_seals)))
DESIGNS[REFINED_KEY]=refined_wireframe

def selected_wireframe():
    from wireframe_orientation_study import combined_wireframe, SELECTED
    return combined_wireframe(SELECTED)

DESIGNS[SELECTED_KEY]=selected_wireframe

def named_wireframe(key):
    from named_wireframe_study import cad_shape
    return cad_shape(key)

for _key in ("DiceWireframeNamesBelow","DiceWireframeNamesInset","DiceWireframeNamesSide"):
    DESIGNS[_key]=(lambda key=_key: named_wireframe(key))

@contextmanager
def study():
    """Reuse the checked original lid workflow without changing its defaults."""
    old_designs,old_folder=ip.DESIGNS,ip.FOLDER
    ip.DESIGNS={**old_designs,**DESIGNS}
    ip.FOLDER=FOLDER
    try:yield
    finally:ip.DESIGNS,ip.FOLDER=old_designs,old_folder

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern",choices=(*KEYS,REFINED_KEY,SELECTED_KEY))
    parser.add_argument("--verify-only",action="store_true")
    args=parser.parse_args()
    with study():
        for key in ((args.pattern,) if args.pattern else KEYS):
            for w in (3,4):
                if not args.verify_only:
                    save(ip.engrave(key,w),ip.lid_path(key,w))
                    ip.package(key,w)
                ip.verify(key,w)

if __name__=="__main__":main()
