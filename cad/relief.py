"""Sample sculpted textures on the developed box, then cut the smooth masters."""
import argparse
import manifold3d as mf
import matplotlib.tri as tri
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.spatial import cKDTree, Delaunay

from leviathan import NAME as LEVIATHAN, leviathan
from textures import TEXTURES, support_crests, texture
from archive import read_stl
from selected_wireframe_mesh import ROOT, mesh_check, write_tris

DEPTH = {"RaisedWyrmhide": .6, "AncientDragon": .8, **TEXTURES}
ROOF = 14.75
WALL = ROOF + 1.75*np.sqrt(2)
JOIN = WALL + 13.05
FOOT = WALL + 26.1
BOTTOM = FOOT + 1.75*np.sqrt(2)


def sat(x):
    return np.clip(x, 0, 1)


def relief(kind, x, y):
    if kind in TEXTURES:
        return .96*texture(kind,x,y)
    if kind == "RaisedWyrmhide":
        # Staggered 10.8 mm scales with the closer 4.45 mm courses.
        z = np.zeros_like(x)
        for j in range(14, -15, -1):
            u = abs((x-5.4*j+5.4) % 10.8-5.4)/5.4
            d = j*4.45+2.85-y-7.5*(.4*u+.6*u*u)
            slope = np.hypot(1, 7.5*(.4+1.2*u)/5.4)
            lip = np.minimum(sat(d/(.63*slope)), sat(1.54-.132*d-.5*u*u))
            z = np.where(d >= 0, lip, z)
        return gaussian_filter(z, .72)
    # Preserve the coupon's seed and generation order, including the
    # larger dorsal plates along the middle of the roof.
    rng = np.random.default_rng(94)
    pts = []
    for j in range(-6, 7):
        w = 12 if j == 0 else 8 if abs(j) == 1 else 6
        for n in range(-14, 15):
            pts.append([w*(n+.5*(j%2)), j*7.7]+rng.uniform(-2.4, 2.4, 2))
    distances, ind = cKDTree(pts).query(np.stack([x,y], axis=-1), k=2)
    a, b = distances[...,0], distances[...,1]
    z = sat(1.18*np.sqrt(sat((b-a-.42)/3))-.012*a*a+.09*np.sin(ind[...,0]*7.6))
    return gaussian_filter(z, .62)


def thumbnail(kind):
    x, y = np.meshgrid(np.linspace(-20,20,241), np.linspace(-10,10,121))
    z = DEPTH[kind]*sat(relief(kind,x,y)/.96)
    dy, dx = np.gradient(z, 1/6)
    light = (.65+.55*dx+.55*dy)/np.sqrt(1+dx*dx+dy*dy)
    value = sat(.31+.66*light+.21*z)
    folder = ROOT/"cad/relief"
    folder.mkdir(exist_ok=True)
    Image.fromarray((value[:,:,None]*[170,209,202]).astype('uint8')).save(folder/f"{kind}.png")


def triangulate(depth, folds):
    # Refine only where linear facets miss the sampled height field.
    # Complete rows at every fold prevent triangles cutting across a bevel.
    y, x = np.indices(depth.shape)
    keep = (x%8 == 0) & (y%8 == 0)
    keep[folds,:] = True
    keep[:,[0,-1]] = True
    for step in (4,2,1,0):
        rows, cols = np.nonzero(keep)
        faces = Delaunay(np.c_[cols,rows]).simplices
        if not step:
            break
        surface = tri.Triangulation(cols, rows, faces)
        interp = tri.LinearTriInterpolator(surface, depth[keep])
        samples = np.s_[::step,::step]
        error = abs(interp(x[samples],y[samples]).data-depth[samples])
        keep[samples] |= (error > .037) & ((error == maximum_filter(error,3)) | (error > .085))
    for fold in folds:
        assert not np.any((rows[faces].min(1)<fold) & (rows[faces].max(1)>fold))
    ids = np.full(depth.shape,-1)
    ids[keep] = np.arange(len(rows))
    rim = np.r_[ids[0,:],ids[1:,-1],ids[-1,-2::-1],ids[-2:0:-1,0]]
    return keep, faces, rim


def strip(kind, end=False):
    width = 13.6 if end else 87
    knots = [13.7, ROOF, WALL, JOIN, FOOT, BOTTOM-.25]
    if not end:
        knots = [-u for u in knots[:0:-1]] + knots[1:]
    lengths = np.rint(np.diff(knots)*6).astype(int)
    lines = np.concatenate([np.linspace(a,b,n,endpoint=False)
                            for a,b,n in zip(knots,knots[1:],lengths)]+[[knots[-1]]])
    x, u = np.meshgrid(np.linspace(-width,width,round(12*width)+1), lines)
    h = abs(u)
    dist = abs(h-JOIN)
    if end and kind == LEVIATHAN:
        amount = 1-leviathan(x,u-JOIN,int(end))
    elif end and kind == "MoonGrove":
        # Reserve the lunar seal for the lid. Use a leafy branch on the ends.
        amount = 1-texture(kind,x+43,u-JOIN)
    elif end and kind == "PhoenixFeathers":
        # Run the quills down the end panels to cross both top folds.
        amount = 1-texture(kind,u-JOIN,x)
    else:
        amount = 1-sat(relief(kind,x,u-JOIN if end else u)/.96)
    # Reduce relief over the thin registration lip. Leave the grip, corners
    # and bottom edge smooth. Negative tool depth clears the original skin.
    depth = amount*(.42+(DEPTH[kind]-.42)*sat((dist-1.6)/2))
    margin = np.minimum(width-abs(x), BOTTOM-h-.25)
    if end:
        margin = np.minimum(margin,h-13.7)
    else:
        grip = np.maximum(abs(u-JOIN)-7.42,abs(x)+.61*abs(u-JOIN)-25.55)
        margin = np.minimum(margin,grip)
    depth = (depth+.04)*sat(margin/1.05)-.04
    if kind == "AncientDragon" and not end:
        # Five plates in seed 94 crest just beyond the roof fold. Extend
        # those tips onto the bed so no separate islands start in mid-air.
        for cx, cy in [(-29.6,-14.5), (-23.8,14.5), (11.4,14.5),
                       (61.5,14.5), (41.8,-14.5)]:
            depth *= sat((np.hypot(x-cx,u-cy)-.68)/.85)
    # Limit steep steps on upright walls in either print direction.
    for order in (range(1,len(lines)), range(len(lines)-2,-1,-1)):
        for i in order:
            if abs(lines[i]) >= WALL:
                depth[i] = np.minimum(depth[i],depth[i-order.step]+.15)
            elif (kind == "RaisedWyrmhide" or kind in TEXTURES) and ROOF < abs(lines[i]) < WALL:
                # The overlapping lips can otherwise turn back below the
                # roof bevel, leaving sub-nozzle islands on layer four.
                depth[i] = np.minimum(depth[i],depth[i-order.step]+.085)
    keep, faces, rim = triangulate(depth, np.r_[0,np.cumsum(lengths)])
    x, u, h = x[keep], u[keep], h[keep]
    bends = [0, ROOF, WALL, FOOT, BOTTOM]
    m = np.tan(np.pi/8)

    def points(d):
        radial = np.interp(h,bends,[0,ROOF,16.5,16.5,ROOF])-d*np.interp(h,bends,[0,m,1,1,np.sqrt(2)])
        z = np.interp(h,bends,[29.6,29.6,27.85,1.75,0])-d*np.interp(h,bends,[1,1,m,-m,0])
        if end:
            return np.c_[73.5+radial,x,z]
        return np.c_[x,-np.sign(u)*radial,z]

    inner = points(depth[keep])
    if kind in TEXTURES:
        support_crests(inner,faces)
    v = np.vstack([inner,points(-1)])
    q = rim+len(x)
    r = np.roll(rim,-1)
    f = np.r_[faces,faces[:,::-1]+len(x),np.c_[r,rim,q],np.c_[r,q,np.roll(q,-1)]]
    tool = mf.Manifold(mf.Mesh64(v,f.astype(np.uint64)))
    assert tool.status() == mf.Error.NoError and tool.volume() > 0
    return tool


def bed_contact(tris):
    """Level sub-layer variations on narrow crests for face-down printing."""
    z = tris[:,:,2]
    flat = tris[z.max(axis=1)<1e-5].astype(float)
    areas = np.linalg.norm(np.cross(flat[:,1]-flat[:,0],flat[:,2]-flat[:,0]), axis=1)/2
    if areas.sum() < .20*174*29.5:
        z[z < .035] = 0


def generate(kind):
    thumbnail(kind)
    dest = ROOT/"cad/models"/kind
    dest.mkdir(exist_ok=True)
    sides = strip(kind)
    end = strip(kind,True)
    opposite = strip(kind,2) if kind == LEVIATHAN else end
    tool = sides + end + opposite.rotate((0,0,180))
    print(kind,tool.num_tri(),flush=True)
    for width in (3,4):
        for part in ("Base","Lid"):
            v,f = read_stl(ROOT/"cad/models/Smooth"/f"{part}{width}.stl")
            body = mf.Manifold(mf.Mesh64(v,f.astype(np.uint64)))
            if part == "Lid":
                body = body.rotate((180,0,0)).translate((0,0,29.6))
            cut = body-tool
            if part == "Lid":
                cut = cut.translate((0,0,-29.6)).rotate((180,0,0))
            assert cut.status() == mf.Error.NoError and 0 < body.volume()-cut.volume() < 7000
            mesh = cut.simplify(.0001).to_mesh64()
            tris = mesh.vert_properties[mesh.tri_verts].astype(np.float32)
            if kind in TEXTURES and part == "Lid":
                bed_contact(tris)
            try:
                assert mesh_check(tris) == 5
            except AssertionError:
                from verify_tile_options import cleanup
                tris = cleanup(tris)
                assert mesh_check(tris) == 5
            write_tris(dest/f"{part}{width}.stl",tris)
            print(part,width,len(tris),body.volume()-cut.volume(),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern",choices=DEPTH)
    args = parser.parse_args()
    for kind in [args.pattern] if args.pattern else DEPTH:
        generate(kind)
