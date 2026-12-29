"""Native, mechanically unchanged V33 smooth parts for alternative tile skins.

Retain the approved D4/D20 seats, interior wireframes, magnets and later
base bed bevel + grip angle. A separate parametric wrapping tool adds
the alternate relief and matching seams to these blanks.
"""
from pathlib import Path
from dataclasses import replace
import numpy as np
from build123d import export_stl, Face, Solid
from parameters import Dimensions, outer_profile_specs
import model
from geometry import polyhedron, wire, solid
from dice import make_seats
from selected_wireframe_mesh import OUT,read_tris,mesh_check,volume,polygon,combine,difference,buf,rings,polys,signed,area
from named_wireframe_study import KEYS,shapes
from selected_wireframe_mesh import build_lid
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
P=replace(Dimensions(),outside_pattern='none',top='none',lid_interior='none')
DIR=OUT/'tile-patterns'/'blanks'

def profile(p,lid):
    if lid:return outer_profile_specs(p,lid)
    # Same planar bevel extended to bed, as in the approved local refinement.
    return [(0,2.282/2.16*2.71,2.171/2.16*2.71,p.corner,p.corner),
            (2.71,0,0,p.corner,p.corner),(6.82,0,0,p.corner,p.corner),
            (p.half_height,0,0,p.corner,p.corner)]

def letters(text="Karl"):
    if not text.strip() or len(text)>30:
        raise ValueError("Supply a non-empty name of up to 30 characters.")
    f=Path(__file__).parent/'fonts/medievalsharp/MedievalSharp.ttf'
    r=[np.array(q[:-1]) for q in TextPath((0,0),text,size=10,prop=FontProperties(fname=str(f))).to_polygons() if len(q)>3]
    r=[q for q in r if abs(signed(q))>1e-8]
    if not r:raise ValueError("The supplied text has no printable outlines.")
    s=np.sign(signed(max(r,key=lambda q:abs(signed(q)))))
    outer=combine(polygon([q]) for q in r if np.sign(signed(q))==s)
    for q in r:
        if np.sign(signed(q))!=s:outer=difference(outer,polygon([q]))
    def normalize(g,shift):
        rs=[rr for p in polys(g) for rr in rings(p)]
        vs=np.vstack(rs);lo=vs.min(0);hi=vs.max(0);sc=min(9.4/(hi[1]-lo[1]),38/(hi[0]-lo[0]))
        return combine(polygon([(q-(lo+hi)*.5)*sc+[0,shift] for q in rings(p)]) for p in polys(g))
    g=normalize(buf(normalize(outer,0),.12,8),P.half_height)
    return g

def name_tools(g,lid):
    rs=[];face_y=-P.width/2+P.grip_depth
    for p in polys(g):
        rr=rings(p)
        def xyz(q):
            # In print orientation the lid is reflected about assembly X.
            if lid:return [(x,-(face_y+.4),2*P.half_height-z) for x,z in q]
            return [(x,face_y+.4,z) for x,z in q]
        face=Face(wire(xyz(rr[0])),[wire(xyz(q)) for q in rr[1:]])
        rs.append(Solid.extrude(face,(0,2 if lid else -2,0)))
    return rs

def grip_cuts():
    y0=-P.width/2+1.466+3;x0=P.grip_break_width/2;y1=-19
    slope=P.grip_side_run/P.grip_depth
    for s in [-1,1]:
        xy=[(s*(x0-.2),y0),(s*x0,y0),(s*(x0+slope*(y0-y1)),y1),(s*(x0-.2),y1)]
        yield polyhedron([(x,y,z) for x,y in xy for z in [P.half_height,P.mouth_z+.2]])

def save(s,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    assert export_stl(s,path,tolerance=.005,angular_tolerance=.1)
    t=read_tris(path)
    print(path, 'shells',mesh_check(t),'volume',volume(t),'bounds',t.min((0,1)),t.max((0,1)),flush=True)

if __name__=='__main__':
    model.outer_profile_specs=profile
    dice,tools=make_seats(P)
    label=letters(); motifs=combine(shapes(KEYS[0])[0])
    for w in [3,4]:
        b=solid(model.make_base(P,tools,w).cut(*grip_cuts()),'smooth refined base')
        l=model.make_lid(P,w)
        for key in ['Plain','KarlMedieval']:
            bb,ll=(b,l) if key=='Plain' else (solid(b.cut(*name_tools(label,False)),'grip base'),solid(l.cut(*name_tools(label,True)),'grip lid'))
            folder=DIR/key
            save(bb,folder/f'Base{w}.stl')
            save(ll,folder/f'BlankLid{w}.stl')
            build_lid(folder/f'BlankLid{w}.stl',folder/f'Lid{w}.stl',motifs)
