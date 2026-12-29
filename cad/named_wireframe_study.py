"""Three named-lid engraving designs. A (names below, ACMAACA) is the default.

Use exact canonical projections and buffered monoline letters. Generate from
the checked blank RegularHex lid as a purely subtractive 0.4 mm recess.
"""
import argparse
from shutil import copyfile
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
import ctypes as C
from selected_wireframe_mesh import (
    G, P, D, bind, ROOT, OUT, PERSONALISED, buf, wkt, coords, polygon, rect, combine,
    polys, rings, signed, area, covers, valid, difference, intersection, build_lid, package,
)
from wireframe_orientation_study import (
    SELECTED, CENTRES, NAMES, STROKE, selection_angles, canonical_vertices, project_edges,
)

KEYS=("DiceWireframeNamesBelow","DiceWireframeNamesInset","DiceWireframeNamesSide")
TITLES=("A — Names below (default)","B — Names inside","C — Names alongside")
STYLES=("names below","names inside","names alongside")
FOLDER=OUT/"named-wireframe-study"
LABEL_STROKE=.8
GLYPHS={
    "D":[[(0,0),(0,4),(1.25,4),(2.25,3.15),(2.25,.85),(1.25,0),(0,0)]],
    "0":[[(.65,0),(1.6,0),(2.25,.65),(2.25,3.35),(1.6,4),(.65,4),(0,3.35),(0,.65),(.65,0)]],
    "1":[[(.2,3.25),(1.15,4),(1.15,0)],[(.2,0),(2.1,0)]],
    "2":[[(0,3.2),(.65,4),(1.65,4),(2.25,3.4),(2.25,2.7),(0,.6),(0,0),(2.25,0)]],
    "4":[[(1.7,0),(1.7,4),(0,1.4),(2.25,1.4)]],
    "6":[[(2.1,3.6),(1.45,4),(.65,3.8),(0,2.6),(0,.65),(.6,0),(1.65,0),(2.25,.65),(2.25,1.65),(1.65,2.25),(0,2.25)]],
    "8":[[(.6,2),(0,2.65),(0,3.4),(.65,4),(1.6,4),(2.25,3.4),(2.25,2.65),(1.65,2),(.6,2),(0,1.35),(0,.6),(.65,0),(1.65,0),(2.25,.6),(2.25,1.35),(1.65,2)]],
}
distance_fn=bind("GEOSDistance",[P,P,C.POINTER(D)],C.c_int)
precision=bind("GEOSGeom_setPrecision",[P,D,C.c_int],P)
def snap(g):
    # Micron grid removes numerical near-duplicates arising when an
    # outline is restored over clipped engraving edges. Far below nozzle
    # resolution; ensures a stable float32 STL tessellation.
    g=precision(g,.001,0)
    assert g and valid(g)
    return g
def distance(g,h):
    d=D();assert distance_fn(g,h,C.byref(d));return d.value

def bounds(g):
    a=np.vstack([r for p in polys(g) for r in rings(p)])
    return a.min(0),a.max(0)

def stroke(paths,width):
    return combine(buf(wkt("LINESTRING("+coords(p)+")"),width/2,6) for p in paths)

def clean(g,min_hole=.5,min_part=.08):
    return buf(combine(polygon([r[0]]+[h for h in r[1:] if abs(signed(h))>=min_hole])
                       for p in polys(g) if area(p)>=min_part for r in [rings(p)]),0.,6)

def icon(i,width,height,x=0,y=0):
    v=canonical_vertices()[i];a=selection_angles(SELECTED)[i]
    p,seg,_=project_edges(v,a,width,height)
    shift=np.array([x,y]);p+=shift;seg=[s+shift for s in seg]
    outline=p[ConvexHull(p).vertices]
    return clean(stroke(seg,STROKE)),polygon([outline]),stroke([np.vstack((outline,outline[0]))],STROKE)

def glyph_paths(name,height,x,y,rotate=False):
    # Consistent 0.8 mm cut width and >0.4 mm nominal interglyph gap even
    # for the smallest letters, using geometric monoline capitals/digits.
    scale=height/4
    spacing=3.9
    paths=[]
    for i,c in enumerate(name):
        for line in GLYPHS[c]:
            paths.append(np.asarray(line,float)+[i*spacing,0])
    points=np.vstack(paths)
    center=(points.min(0)+points.max(0))/2
    paths=[(p-center)*scale for p in paths]
    if rotate: paths=[p@np.array([[0,1],[-1,0]]) for p in paths]
    return [p+[x,y] for p in paths]

def name_shape(name,height,x,y,rotate=False):
    return stroke(glyph_paths(name,height,x,y,rotate),LABEL_STROKE)

def below(i,x,name):
    g,_,_=icon(i,11.2 if i==0 else 16.1,11.4,x,3.4)
    n=name_shape(name,4.0,x,-6.9)
    assert distance(g,n)>=.8,(name,distance(g,n))
    return combine([g,n]),n

def inset(i,x,name):
    g,sil,border=icon(i,13.4 if i==0 else 16.6,17.1,x,0)
    inner=buf(sil,-(STROKE/2+.55),6)
    if name=="D100":
        # Stacked D / 100 fits within the actual slanted silhouette
        # without condensing the zero counters below nozzle size.
        h=3.4;dx=.4;y=.8;sep=4.8
        n=combine([name_shape("D",h,x+dx,y+sep/2),
                   name_shape("100",h,x+dx,y-sep/2)])
        assert covers(inner,n)
    else:
        n=None
        for height in np.arange(4.0,3.19,-.1):
            for y in [0,-.3,.3,-.6,.6,-.9,.9,-1.2,1.2,-1.5,1.5,-1.8,1.8]:
                candidate=name_shape(name,float(height),x,y)
                if covers(inner,candidate):
                    n=candidate;break
            if n:break
        assert n,name
    # Remove interior facet strokes near the lettering, then restore
    # the original silhouette. Name and perimeter never touch.
    (a,b),(c,d)=bounds(n)
    band=rect(a-.65,b-.65,c+.65,d+.65)
    framework=clean(combine([difference(g,band),border]))
    assert distance(framework,n)>=.52,(name,distance(framework,n))
    return combine([framework,n]),n

def alongside(i,x,name):
    # Whole icon/label group centred over its existing die pocket.
    # Text is rotated 90 degrees to keep the icon vertically larger.
    g,_,_=icon(i,8.0 if i==0 else 12.0,15.8)
    n=name_shape(name,3.6,0,0,True)
    gl,gh=bounds(g);nl,nh=bounds(n)
    gw=gh[0]-gl[0];nw=nh[0]-nl[0];gap=.8
    width=gw+gap+nw
    xi=x-width/2+gw/2
    xn=x+width/2-nw/2
    g,_,_=icon(i,8.0 if i==0 else 12.0,15.8,xi,0)
    n=name_shape(name,3.6,xn,0,True)
    assert distance(g,n)>=.79
    return combine([g,n]),n

def shapes(key):
    fn=dict(zip(KEYS,(below,inset,alongside)))[key]
    groups=[];names=[]
    safe=rect(-78,-10,78,10)
    for i,(x,name) in enumerate(zip(CENTRES,NAMES)):
        g,n=fn(i,x,name)
        g,n=snap(g),snap(n)
        assert valid(g) and covers(safe,g),(key,name,bounds(g))
        assert area(difference(n,g))<.005
        if groups: assert distance(groups[-1],g)>1.0
        groups.append(g);names.append(n)
    return groups,names

def cad_shape(key):
    """Convert the same exact section to the standard full CAD pipeline."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    gs,_=shapes(key)
    return unary_union([Polygon(rr[0],rr[1:]) for g in gs for p in polys(g) for rr in [rings(p)]])

def make(key):
    groups,_=shapes(key);cut=combine(groups)
    for w in (3,4):
        src=PERSONALISED/f"Lid{w}.stl"
        dst=FOLDER/key/f"Lid{w}.stl"
        build_lid(src,dst,cut)
        prefix=ROOT/"projects"/"DiceBox_V33_GripKarlMedieval_RegularHex"
        package(Path(f"{prefix}_10x{w}x2.3mf"),Path(f"{prefix}_{key}_10x{w}x2.3mf"),
                dst,w,True,key=key,style=STYLES[KEYS.index(key)])

def make_default(rebuild_personalised=True):
    """Generate the selected names-below default in both grip styles."""
    key=KEYS[0]
    if rebuild_personalised: make(key)
    cut=combine(shapes(key)[0])
    for w in (3,4):
        src=OUT/f"Lid_Hexagons_Hexagons_RegularHex{w}.stl"
        dst=OUT/f"Lid_Hexagons_Hexagons_RegularHex_{key}{w}.stl"
        build_lid(src,dst,cut)
        prefix=ROOT/"projects"/"DiceBox_V33_FlatBase_Hexagons_Hexagons_RegularHex"
        package(Path(f"{prefix}_10x{w}x2.3mf"),Path(f"{prefix}_{key}_10x{w}x2.3mf"),
                dst,w,False,key=key,style=STYLES[0])
        folder=OUT/"grip-study"/f"KarlMedieval_RegularHex_{key}"
        folder.mkdir(parents=True,exist_ok=True)
        copyfile(FOLDER/key/f"Lid{w}.stl",folder/f"Lid{w}.stl")
        copyfile(PERSONALISED/f"Base{w}.stl",folder/f"Base{w}.stl")

def plan():
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.patches import Rectangle
    from selected_wireframe_plan import patch,BG,INK
    fig,axs=plt.subplots(4,1,figsize=(12,7.8),facecolor="#f7f8f8")
    fig.subplots_adjust(top=.865,bottom=.055,left=.045,right=.97,hspace=.62)
    fig.text(.045,.945,"V33 • labelled wireframe prototypes",fontsize=22,weight="bold",color=INK)
    fig.text(.045,.905,"Same selected orientations • dark areas are the actual 0.4 mm-deep engravings",fontsize=11,color=INK)
    from selected_wireframe_mesh import motif_shapes
    for ax,title,gs in zip(axs,("Unlabelled alternative",*TITLES),
                           [motif_shapes()]+[shapes(k)[0] for k in KEYS]):
        ax.set_title(title,loc="left",fontsize=14,weight="bold",color=INK,pad=5)
        ax.set(xlim=(-82,82),ylim=(-13.5,13.5),aspect="equal")
        ax.add_patch(Rectangle((-80.5,-12.5),161,25,facecolor=BG,edgecolor="#90aba5",lw=1.1))
        for g in gs:patch(ax,g)
        ax.axis("off")
    fig.savefig(ROOT/"renders/V33-NamedWireframeStudy-Plan.jpg",dpi=180)
    plt.close(fig)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pattern",choices=KEYS)
    p.add_argument("--plan-only",action="store_true")
    a=p.parse_args()
    if not a.plan_only:
        for k in ((a.pattern,) if a.pattern else KEYS):
            if k==KEYS[0]: make_default()
            else: make(k)
    plan()
