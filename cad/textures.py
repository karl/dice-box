"""V49 relief fields in millimetres, centred on the roof spine."""
from functools import lru_cache
from heapq import heappush, heappop
import numpy as np
from numpy import cos, exp, hypot, sin, sqrt
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from scipy.spatial import cKDTree, Delaunay

from leviathan import NAME, leviathan
from fantasy import FANTASY, ornament
from grove import GROVE, grove

TEXTURES = {
    **FANTASY,
    **GROVE,
    NAME: .9,
    "BasiliskHide": .65, "EldritchTentacles": .9, "PhoenixFeathers": .75,
    "ForgedMithril": .55, "ObsidianShards": .85, "MoltenEarth": .85,
}


def sat(a):
    return np.clip(a, 0, 1)


def mod(a, period):
    return (a+period/2) % period-period/2


def bump(d, w):
    return exp(-(d/w)**2)


def cells(x,y,p):
    d,k = cKDTree(p).query(np.stack([x,y],-1),k=2)
    return d[:,:,0], d[:,:,1]-d[:,:,0], k[:,:,0]


@lru_cache(maxsize=1)
def field(kind):
    # Generate a single field so previews and mesh samples use identical
    # seeds, coordinates, noise and plateau heights regardless of crop.
    x,y = np.meshgrid(np.arange(-528,529)/6, np.arange(-282,283)/6)
    if kind in GROVE:
        return grove(kind, x, y)
    if kind in FANTASY:
        return ornament(kind, x, y)
    z = np.zeros_like(x)
    seed = {"BasiliskHide":46, "EldritchTentacles":47, "PhoenixFeathers":48,
            "ForgedMithril":49, "ObsidianShards":55, "MoltenEarth":56}[kind]
    rng = np.random.default_rng(seed)

    def noise(n,m):
        q = zoom(rng.normal(size=(n,m)),(len(y)/n,len(x[0])/m))
        return q/q.std()

    if kind == 'BasiliskHide':
        pts = []
        for j in range(-22,23):
            w = 4.6-2.5*min(abs(j)/4,1)
            for m in range(-45,46):
                pts.append([w*(m+j%2/2),np.sign(j)*(2*abs(j)+2.6*(1-exp(-abs(j))))])
        a,d,k = cells(x,y,pts+rng.uniform(-.46,.46,(len(pts),2)))
        z = sqrt(sat(d/(d+1.1*a+.05)))*(.82+.18*cos(k*7.36))
    elif kind == 'EldritchTentacles':
        for j in [0,3,1,2,-1,4,-2,5,-3,6,-4,7,-5,8]:
            t = (-1)**j*x
            mid = (j-1.5)*7+3.7*sin(.21*x+j*2.5)+1.15*cos(.39*x+j)
            w = 3.3-1.4*sin(.03*t)
            v = (y-mid)/w
            r = hypot(mod(t+.014*(mid-(j-1.5)*7)**2,3.4)/1.22,v/.37)
            arm = .55*sqrt(sat(1-v*v))+.17
            z = np.where(abs(v)<1,arm+.31*bump(r-.83,.26)-.62*bump(r,.61)+.055*cos(12*v),z)
    elif kind == 'PhoenixFeathers':
        for j in range(-8,9):
            rows = abs(y[:,0]-7.2*j)<10
            u = mod(x[rows]-9*(j%2)+.28*y[rows],18)/11
            v = y[rows]-7.2*j-2.6*u*u-1.4*u
            w = 5*sqrt(sat(1-u*u))*(1-.33*u)
            barb = mod(11*u-1.25*abs(v)+.09*v*v,1.75)
            z[rows] = np.where(abs(v)<w,.36+.3*sat(1-abs(v)/(w+.01))+.12*u+
                               .32*bump(v,.4)-.26*bump(barb,.27)*sat(abs(v)-.2),z[rows])
    elif kind == 'ForgedMithril':
        for s,weight in [(6,.74),(4.5,.26)]:
            pts = np.array([(a,b) for a in np.arange(-110,111,s) for b in np.arange(-60,61,s)])
            a,_,_ = cells(x+.3*y,y*1.12,pts+rng.uniform(-s*.39,s*.39,pts.shape))
            z += np.minimum(a*a/(.65*s*s),1)*weight
        z += .022*noise(125,276)
    elif kind == 'ObsidianShards':
        p = rng.uniform([-96,-52],[96,52],(700,2))
        tri = Delaunay(np.vstack([p,[[-96,-52],[-96,52],[96,52],[96,-52]]]))
        k = tri.find_simplex(np.stack([x,y],-1))
        t = tri.transform[k]
        uv = np.einsum('...ij,...j->...i',t[:,:,:2],np.stack([x,y],-1)-t[:,:,2])
        weights = np.dstack([uv,1-uv.sum(2)])
        z = (weights*rng.uniform(.06,1,(len(tri.simplices),3))[k]).sum(2)
        z *= .72+.28*sat(weights.min(2)*18)
    else:
        assert kind == 'MoltenEarth'
        p = rng.uniform([-94,-52],[94,52],(415,2))
        a,d,k = cells(x+.55*noise(30,60)+.16*noise(90,180),
                      y+.52*noise(30,60)+.14*noise(90,180),p)
        z = (.73+.13*cos(4*k)+.07*noise(48,84)+.04*noise(138,261))*sat((d-.44)/1.05)
        z += .17*bump(d-1.54,.55)
    z = gaussian_filter(z,.94)
    low, crest, high = np.percentile(z,[.4,63,98])
    # Broaden contact patches on the face-down roof, retain wall detail.
    return sat((z-low)/(crest-low+(high-crest)*sat((abs(y)-14.75)/3)))


def texture(kind,x,y):
    if kind == NAME:
        return leviathan(x,y)
    return map_coordinates(field(kind),[282+y*6,528+x*6],order=1)


def support_crests(points, faces):
    """Trim isolated tips to the first height connected to the bed.

    Flood the triangulation in print order. Every reachable vertex has
    a downhill path to a bed contact. Only adjust near the roof, where
    isolated patches could otherwise start printing above the bed.
    """
    heights = 29.6-points[:,2]
    near = heights < 2.2
    neighbors = [[] for _ in heights]
    for a,b,c in faces[near[faces].all(axis=1)]:
        neighbors[a].extend((b,c))
        neighbors[b].extend((a,c))
        neighbors[c].extend((a,b))
    seen = heights <= 1e-6
    queue = [(0,i) for i in np.flatnonzero(seen)]
    while queue:
        level,i = heappop(queue)
        for j in neighbors[i]:
            if not seen[j]:
                seen[j] = True
                height = max(level,heights[j])
                if height > heights[j]:
                    points[j,2] = 29.6-height
                heappush(queue,(height,j))
    assert seen[heights<.91].all()
