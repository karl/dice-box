"""Engrave D&D motifs into the current smooth masters.

The pattern is developed in physical millimetres over the faceted shell.
Long faces and roof share a continuous field and an intrinsic bevel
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

from mail_links import REPEATS, mail_field
from archive import read_stl
from selected_wireframe_mesh import ROOT, mesh_check, write_tris
from tile_unwarped import R, V, YTOP, MH

DEPTH = .40
WIDTH = .84
PATTERNS = {
    "draconic-armour": "DraconicArmour",
    "arcane-lattice": "ArcaneLattice",
    "chainmail": "Chainmail",
    "chainmail-raised": "ChainmailRaised",
    "chainmail-diagonal": "ChainmailDiagonal",
    "woodland-weave": "WoodlandWeave",
}
PERIODS = {
    **REPEATS,
    "DraconicArmour": (16, 20),
    "ArcaneLattice": (20, 20),
    "Chainmail": (12, 12),
    "WoodlandWeave": (24, 20),
}


def radial(radii, count, angle=0):
    """Closed polygon with cycling radii, starting on the positive x axis."""
    points = [(radii[i % len(radii)] * cos(a), radii[i % len(radii)] * sin(a))
              for i, a in enumerate(angle + np.arange(count)*2*pi/count)]
    return points + points[:1]


def motif(kind):
    """Centre lines in mm. Each path belongs to just one repeat."""
    paths = []
    if kind == "DraconicArmour":
        # Staggered pauldrons with swept rims and a faceted central boss.
        for x, y in [(0, 0), (8, 10)]:
            for side in (-1, 1):
                for half in [[(0, 5), (4.9, 2.2), (7, -.2), (8, -5)],
                             [(0, 2.65), (3.9, .5), (5.1, -1.1)],
                             [(1.65, -1.4), (3.45, -2.45), (4.35, -4.55)]]:
                    paths.append([(x+side*u, y+v) for u, v in half])
            paths.append([(x+u, y+v) for u, v in
                          [(0, .45), (1.65, -1.4), (0, -3.25), (-1.65, -1.4), (0, .45)]])
    elif kind == "ArcaneLattice":
        # Compass rose, pierced hub, four axial links and shared junction seals.
        paths.extend([radial([1.55], 12), radial([6.45, 3.45, 5.1, 3.45], 16),
                      radial([8.35], 32)])
        for sign in (-1, 1):
            paths.extend([[(0, sign*8.35), (0, sign*10)],
                          [(sign*8.35, 0), (sign*10, 0)]])
            for other in (-1, 1):
                paths.append([(sign*5.9, other*5.9), (sign*8, other*8)])
        paths.append([(10+x, 10+y) for x, y in radial([4], 4)])
        paths.append([(10+x, 10+y) for x, y in radial([1.35], 4)])
    elif kind == "Chainmail":
        # Neighbours intersect at +/-31 degrees. Interrupt one strand
        # at each crossing so every ring goes over and under in turn.
        for quadrant in range(4):
            paths.append([(7*cos(a), 7*sin(a)) for a in
                          np.deg2rad(np.linspace(46, 106, 7) + 90*quadrant)])
        paths.extend([radial([3.2], 8, pi/8), radial([1.32], 4)])
    elif kind == "WoodlandWeave":
        # Two undulating stems frame each rosette. Paired lanceolate
        # leaves have an open-ended vein and a small berry at the tip.
        paths.append(radial([1.55], 12))
        for sx in (-1, 1):
            for sy in (-1, 1):
                for branch in [
                    [(0, 9), (4, 8.6), (7.5, 7.3), (10, 5), (11.5, 2), (12, 0)],
                    [(1.1, 1.1), (1.9, 4.1), (4.2, 5.9), (7.9, 5.45),
                     (6.7, 2.7), (4.2, 1.4), (1.1, 1.1)],
                    [(1.1, 1.1), (5.1, 3.85)],
                ]:
                    paths.append([(sx*x, sy*y) for x, y in branch])
            paths.append([(sx*8.7+x, y) for x, y in radial([1.25], 10)])
        # A four-point bud fills the space between adjacent stems.
        paths.append([(12+x, 10+y) for x, y in radial([4.6, 1.75], 8)])
    else:
        raise ValueError(kind)
    return paths


def field(kind, bounds):
    if kind in REPEATS:
        return mail_field(kind, bounds, WIDTH)
    px, py = PERIODS[kind]
    x0, y0, x1, y1 = bounds
    # Buffer once per repeat, then join adjacent cells across their borders.
    cell = unary_union([LineString(path).buffer(WIDTH/2, quad_segs=1)
                        for path in motif(kind)])
    return unary_union([
        affinity.translate(cell, i*px, j*py)
        for j in range(floor(y0/py)-1, ceil(y1/py)+2)
        for i in range(floor(x0/px)-1, ceil(x1/px)+2)
    ])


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
            limit = 2600 if kind == "ChainmailRaised" else 2000
            assert cut.status()==mf.Error.NoError and 0<body.volume()-cut.volume()<limit, (kind,part,cut.status())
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
