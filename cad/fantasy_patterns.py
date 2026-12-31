"""Engrave four D&D motifs into the current smooth masters.

The pattern is developed in physical millimetres over the faceted shell.
Long faces and roof share a mirror-symmetric field and an intrinsic bevel
distance; short faces unfold directly from the roof field, and diagonal
corners are intentionally smooth. Adjacent engraved faces share a mitered
offset and an uninterrupted field across their horizontal folds.
"""
import argparse
from math import ceil, floor, pi, cos, sin

import manifold3d as mf
import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
from shapely.geometry.polygon import orient

from archive import read_stl
from selected_wireframe_mesh import ROOT, mesh_check, write_tris
from tile_unwarped import R, V, YTOP, MH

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


def face_fields(kind):
    """Use the same unbroken roof field on the four unfolded straight faces."""
    s, phase = setup(kind)
    vtop = phase + V[-1]/s
    topUV = R[-1,:,:2]/s
    extent = V[-1]/s
    xmin, ymin = topUV.min(axis=0)
    xmax, ymax = topUV.max(axis=0)
    roof = field(kind, (xmin-extent-2,ymin-extent-2,xmax+extent+2,ymax+extent+2))
    if kind == "WoodlandWeave":
        # A half-repeat preserves reflection symmetry while moving the
        # natural gap between leaves away from the upper wall fold.
        roof = affinity.translate(roof, yoff=PERIODS[kind][1]/2)
    # affine_transform maps the original roof field into local (u,w)
    # coordinates, with w increasing toward the roof. In particular the
    # opposite long wall is reflected, even for non-mirror-symmetric motifs.
    patterns = {
        1: roof,
        8: affinity.affine_transform(roof, [1,0,0,-1,0,0]),
        4: affinity.affine_transform(roof, [0,1,-1,0,0,vtop+xmax]),
        11: affinity.affine_transform(roof, [0,1,1,0,0,vtop-xmin]),
    }
    return s, phase, roof, patterns


def face_mask(k, i, s, phase):
    """Crop only beside the unpatterned diagonal corners and at the bed.

    There is deliberately no clearance at a wall/bevel or bevel/roof fold.
    """
    j=(i+1)%14 if i in (1,8) else i+2
    axis=0 if i in (1,8) else 1
    u0,u1=R[k,[i,j],axis]/s
    u2,u3=R[k+1,[i,j],axis]/s
    w0,w1=phase+V[[k,k+1]]/s
    margin=.22/s
    sign=1 if u1>u0 else -1
    mask=Polygon([(u0+sign*margin,w0),(u1-sign*margin,w0),
                  (u3-sign*margin,w1),(u2+sign*margin,w1)])
    if k==0:
        mask=mask.intersection(box(-1000,phase+.65/s,1000,1000))
    return mask


def roof_miter(pt):
    """Affine roof offset: exact normal depth and straight-edge miters.

    The tangential component is distributed across the roof so the mapped
    triangles cannot invert near a fold. The adjoining bevel uses exactly
    this same offset on its roof edge.
    """
    return np.array([pt[0]/R[-1,:,0].max()*MH[3,4,0],
                     pt[1]/R[-1,:,1].max()*MH[3,8,1], 1.])


def cutter(kind):
    s,phase,roof,patterns=face_fields(kind)
    tools=[]
    for k in range(3):
        for i in (1,8,4,11):
            j=(i+1)%14 if i in (1,8) else i+2
            axis=0 if i in (1,8) else 1
            a0,b0=R[k,i],R[k,j]
            a1,b1=R[k+1,i],R[k+1,j]
            u0,u1=a0[axis]/s,b0[axis]/s
            u2,u3=a1[axis]/s,b1[axis]/s
            def map_side(u,w,d):
                t=((w-phase)*s-V[k])/(V[k+1]-V[k])
                start=(1-t)*u0+t*u2
                end=(1-t)*u1+t*u3
                f=(u-start)/(end-start)
                p0=(1-f)*a0+f*b0
                p1=(1-f)*a1+f*b1
                # One depth on both facets at every horizontal fold. An
                # affine interpolation keeps the cutter floor planar and
                # the common fold edge identical for adjoining tools.
                m0=MH[k,i]
                m1=roof_miter(p1) if k==2 else MH[k+1,i]
                return (1-t)*(p0+d*m0)+t*(p1+d*m1)
            tool=solid_from_field(patterns[i].intersection(face_mask(k,i,s,phase)),map_side,u1<u0)
            if tool is not None:
                tools.append(tool)
    roofmask=Polygon(R[-1,:,:2]/s)
    def map_roof(u,w,d):
        pt=np.array([u*s,w*s,29.6])
        return pt+d*roof_miter(pt)
    tools.append(solid_from_field(roof.intersection(roofmask),map_roof))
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
