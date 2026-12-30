"""Engrave four D&D motifs into the unchanged V34 smooth masters.

The pattern is developed in physical millimetres over the faceted shell.
Long faces and roof share a mirror-symmetric field and an intrinsic bevel
distance; short faces use independently centred repeats, and diagonal
corners and narrow fold borders are intentionally smooth.
"""
import argparse
from math import ceil, floor, pi, cos, sin

import manifold3d as mf
import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from shapely.geometry.polygon import orient

from archive import read_stl
from selected_wireframe_mesh import ROOT, mesh_check, write_tris
from tile_unwarped import R, V, YTOP, N

DEPTH = .40
WIDTH = .84
PATTERNS = {
    "draconic-armour": "DraconicArmour",
    "arcane-lattice": "ArcaneLattice",
    "chainmail": "Chainmail",
    "woodland-weave": "WoodlandWeave",
}
PERIODS = {
    "DraconicArmour": (10, 28),
    "ArcaneLattice": (12, 12),
    "Chainmail": (14, 16),
    "WoodlandWeave": (12, 12),
}


def ellipse(rx, ry, angle=0, n=16):
    c, s = cos(angle), sin(angle)
    return [(rx*cos(a)*c-ry*sin(a)*s, rx*cos(a)*s+ry*sin(a)*c)
            for a in np.arange(n+1)*2*pi/n]


def motif(kind):
    """Original paths, in a repeat cell with x/y reflection symmetry."""
    if kind == "DraconicArmour":
        # Rounded-shoulder pointed armour plates, staggered on alternating rows.
        paths = []
        for y, x, sign in [(3.5, 0, 1), (-3.5, 0, -1), (10.5, 5, -1), (-10.5, 5, 1)]:
            # use periodic rows: pointed shoulders and a short, clipped tip
            for dx in (-10, 0, 10):
                pts = [(-4.1, -2.4), (-2.8, -3.05), (2.8,-3.05),
                       (4.1,-2.4),(4.1,0.0),(.55,3.0),(-.55,3.0),(-4.1,0.0),(-4.1,-2.4)]
                paths.append([(u+x+dx,y+sign*v) for u,v in pts])
        return paths
    if kind == "ArcaneLattice":
        # Four-point compass star, an enclosing arcane circle and corner diamonds.
        pts = [(0,2.85),(.68,.68),(2.85,0),(.68,-.68),(0,-2.85),
               (-.68,-.68),(-2.85,0),(-.68,.68),(0,2.85)]
        return [ellipse(4.65,4.65,n=16),pts,
                [(6,4.55),(7.45,6),(6,7.45),(4.55,6),(6,4.55)]]
    # Paired elongated leaves with a broad simple midrib, alternating on a vine.
    paths = [[(-6,0),(-3,0),(0,0),(3,0),(6,0)]]
    leaf = [(0,0),(.4,2.1),(2.2,4.25),(4.85,5.0),(4.4,2.55),(2.6,.65),(0,0)]
    for xsign in (-1,1):
        for ysign in (-1,1):
            paths.append([(xsign*x,ysign*y) for x,y in leaf])
    return paths


def field(kind, bounds):
    px, py = PERIODS[kind]
    x0,y0,x1,y1 = bounds
    paths = []
    if kind == "Chainmail":
        # Alternating horizontal and vertical links. The under-link has
        # a small gap at each crossing to suggest actual woven chainmail.
        top, under = [], []
        for j in range(floor(y0/8)-2,ceil(y1/8)+2):
            for i in range(floor(x0/px)-2,ceil(x1/px)+2):
                x = i*px+(j%2)*px/2
                y = j*8
                for offset,angle,target in [(0,0,top),(7,pi/2,under)]:
                    shape=ellipse(5.1,2.6,angle,12)
                    target.append(LineString([(u+x+offset,v+y) for u,v in shape]).buffer(WIDTH/2,quad_segs=1))
        over=unary_union(top)
        return unary_union([over, unary_union(under).difference(over.buffer(.28,quad_segs=1))])
    for j in range(floor(y0/py)-2,ceil(y1/py)+2):
        for i in range(floor(x0/px)-2,ceil(x1/px)+2):
            for path in motif(kind):
                paths.append(LineString([(u+i*px,v+j*py) for u,v in path]))
    return unary_union(paths).buffer(WIDTH/2, quad_segs=1, join_style=1)


def setup(kind):
    px, py = PERIODS[kind]
    extent = 2*R[1,3,0]
    B = round(extent/px)*px
    scale = extent/B
    return scale,-(V[-1]+YTOP)/scale


def polygons(geom):
    if geom.is_empty:
        return
    if geom.geom_type == "Polygon":
        if geom.area > 1e-7:
            yield orient(geom, sign=1)
    elif hasattr(geom,"geoms"):
        for p in geom.geoms:
            yield from polygons(p)


def solid_from_field(geom, mapper, reverse=False):
    contours=[]
    for p in polygons(geom):
        contours.append(np.asarray(p.exterior.coords[:-1]))
        contours += [np.asarray(a.coords[:-1]) for a in p.interiors]
    if not contours:
        return None
    cs=mf.CrossSection(contours)
    prism=cs.extrude(1.0).to_mesh64()
    v=prism.vert_properties[:,:3].copy()
    f=prism.tri_verts.copy()
    v=np.array([mapper(u,w,-DEPTH+d) for u,w,d in v])
    if reverse:
        f=f[:,::-1].copy()
    tool=mf.Manifold(mf.Mesh64(v,f))
    assert tool.status()==mf.Error.NoError, tool.status()
    return tool


def cutter(kind):
    s,phase=setup(kind)
    vtop=phase+V[-1]/s
    topUV=np.c_[R[-1,:,0]/s,R[-1,:,1]/s]
    bounds=(-92/s,phase-2,92/s,YTOP/s+2)
    pattern=field(kind,bounds)
    tools=[]
    # The long panels use the same X and developed V metric as the roof.
    # Keep a tiny clean edge at folds instead of clipping sharp groove tips
    # into the bed or introducing coincident CSG faces.
    for k in range(3):
        for i in (1,8,4,11):
            j=(i+1)%14 if i in (1,8) else i+2
            is_long=i in (1,8)
            axis=0 if is_long else 1
            # Whole short face, not two half-faces. A small smooth diagonal
            # corner acts as a frame separating the end-face repeat.
            vv=[phase+V[k]/s,phase+V[k+1]/s]
            a0,b0=R[k,i],R[k,j]
            a1,b1=R[k+1,i],R[k+1,j]
            u0,u1=a0[axis]/s,b0[axis]/s
            u2,u3=a1[axis]/s,b1[axis]/s
            mask=Polygon([(u0,vv[0]),(u1,vv[0]),(u3,vv[1]),(u2,vv[1])]).buffer(-.22/s,join_style=2)
            if k==0:
                mask=mask.intersection(box(-1000,phase+.65/s,1000,1000))
            def map_side(u,w,d):
                t=((w-phase)*s-V[k])/(V[k+1]-V[k])
                start=(1-t)*u0+t*u2
                end=(1-t)*u1+t*u3
                f=(u-start)/(end-start)
                pt=(1-t)*((1-f)*a0+f*b0)+t*((1-f)*a1+f*b1)
                return pt+d*N[k,i]
            tool=solid_from_field(pattern.intersection(mask),map_side,u1<u0)
            if tool is not None:
                tools.append(tool)
    roofmask=Polygon(topUV).buffer(-.22/s,join_style=2)
    def map_roof(u,w,d):
        return np.array([u*s,w*s,29.6+d])
    tools.append(solid_from_field(pattern.intersection(roofmask),map_roof))
    return tools


def generate(kind):
    dest=ROOT/"cad/models"/kind
    dest.mkdir(exist_ok=True)
    tools=cutter(kind)
    tool=mf.Manifold.batch_boolean(tools,mf.OpType.Add)
    print(kind,"cutter",tool.status(),tool.num_tri(),flush=True)
    assert tool.status()==mf.Error.NoError
    for width in (3,4):
        for part in ("Base","Lid"):
            v,f=read_stl(ROOT/"cad/models/Smooth"/f"{part}{width}.stl")
            body=mf.Manifold(mf.Mesh64(v,f.astype(np.uint64)))
            if part=="Lid":
                body=body.rotate((180,0,0)).translate((0,0,29.6))
            cut=body-tool
            if part=="Lid":
                cut=cut.translate((0,0,-29.6)).rotate((180,0,0))
            assert cut.status()==mf.Error.NoError and 0<body.volume()-cut.volume()<2000, (kind,part,cut.status())
            mesh=cut.simplify(0.0001).to_mesh64()
            tris=mesh.vert_properties[mesh.tri_verts].astype(np.float32)
            # Drop exact float32 slivers using the established CAD repair path,
            # if necessary; always recheck connectivity and magnet shells.
            path=dest/f"{part}{width}.stl"
            try:
                assert mesh_check(tris)==5
            except AssertionError:
                from verify_tile_options import cleanup
                tris=cleanup(tris)
                assert mesh_check(tris)==5
            write_tris(path,tris)
            print(path.name,len(tris),round(body.volume()-cut.volume(),2),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pattern",choices=PATTERNS.values())
    a=p.parse_args()
    for kind in [a.pattern] if a.pattern else PATTERNS.values():
        generate(kind)
