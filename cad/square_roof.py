"""Square-corner study roof: boundary-seeded Voronoi honeycomb.

Rows on the four roof edges have exactly the same centre positions as the
unfolded wall lattice. The two end transitions absorb the 30-degree lattice
orientation mismatch; the central roof remains an ordinary hex lattice.
"""
import numpy as np
from shapely import voronoi_polygons
from shapely.geometry import MultiPoint, box
from shapely.geometry.polygon import orient

def roof_seeds(p):
    from texture import sections
    ring=sections(p,True)[1][0]
    a,b=ring[:,0].max(), ring[:,1].max()
    dx,dy=2*a/33,2*b/6
    seeds=[]
    for k in range(7):
        y=-b+k*dy
        if k%2==0:
            xs=np.linspace(-a,a,34)
        else:
            # Centre odd rows on the end edges too. Spread the half-cell
            # phase correction over four columns at each end.
            x=np.arange(33)*dx+.5*dx-a
            x=x-.5*dx*np.maximum(0,1-np.arange(33)/4)+.5*dx*np.maximum(0,1-(32-np.arange(33))/4)
            xs=x
        seeds.extend((x,y) for x in xs)
    return np.asarray(seeds),a,b,dx,dy

def clip(poly,n,c):
    """Clip convex polygon by n·x + c >= 0."""
    if len(poly)<3:return np.empty((0,2))
    result=[]
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        da,db=np.dot(a,n)+c,np.dot(b,n)+c
        ia,ib=da>=-1e-10,db>=-1e-10
        if ia: result.append(a)
        if ia!=ib:result.append(a+(b-a)*da/(da-db))
    if not result:return np.empty((0,2))
    pts=[]
    for q in result:
        if not pts or np.linalg.norm(q-pts[-1])>1e-8:pts.append(q)
    if len(pts)>1 and np.linalg.norm(pts[0]-pts[-1])<1e-8:pts.pop()
    return np.asarray(pts).reshape(-1,2)

def cutter_mesh(p):
    seeds,a,b,dx,dy=roof_seeds(p)
    pitch=2*(p.length+p.width)/78
    pad=.7
    xlim,ylim=a+pad,b+pad
    cells=voronoi_polygons(MultiPoint(seeds),extend_to=box(-a-10,-b-10,a+10,b+10),ordered=True)
    verts=[]; faces=[]; lookup={}; rim=set()
    def add(x,y,z):
        k=tuple(np.round([x,y,z],7))
        if k not in lookup:lookup[k]=len(verts);verts.append(k)
        return lookup[k]
    def emit(poly,normal,offset,width):
        if len(poly)<3:return
        ids=[]
        for x,y in poly:
            dist=min(xlim-abs(x),ylim-abs(y))
            d=0 if normal is None else np.clip(1-(np.dot(normal,[x,y])+offset)/width,0,1)
            z=-.02+(p.top_texture_depth+.02)*d*min(1,max(0,dist)/p.top_texture_edge_fade)
            i=add(x,y,z)
            if dist<1e-6:rim.add(i)
            if not ids or ids[-1]!=i:ids.append(i)
        if len(ids)>2 and ids[0]==ids[-1]:ids.pop()
        for j in range(1,len(ids)-1):
            t=(ids[0],ids[j],ids[j+1])
            q,r,s=np.array([verts[i] for i in t])
            if np.linalg.norm(np.cross(r-q,s-q))>1e-10:faces.append(t)
    def tile(poly,normal=None,offset=0,width=1):
        # Split at the physical roof rim, not just the cutter outline.
        # This forces full groove depth on the actual fold edge instead
        # of interpolating the fade from an arbitrary distant vertex.
        for xl,xh in zip((-xlim,-a,a),(-a,a,xlim)):
            for yl,yh in zip((-ylim,-b,b),(-b,b,ylim)):
                q=poly
                for n,c in (([1,0],-xl),([-1,0],xh),([0,1],-yl),([0,-1],yh)):
                    q=clip(q,np.asarray(n),c)
                emit(q,normal,offset,width)
    for cell in cells.geoms:
        poly=np.asarray(orient(cell,sign=1).exterior.coords[:-1])
        edges=np.roll(poly,-1,axis=0)-poly
        norms=np.c_[-edges[:,1],edges[:,0]]/np.linalg.norm(edges,axis=1)[:,None]
        offsets=-np.sum(norms*poly,axis=1)
        widths=(p.texture_width/2)*np.linalg.norm(norms*np.array([dx/pitch,dy/pitch]),axis=1)
        # Divide each convex cell into its flat centre and nearest-edge
        # facets. Normalized distance gives matching depth at boundaries.
        center=poly.copy()
        for n,c,w in zip(norms,offsets,widths):center=clip(center,n,c-w)
        tile(center)
        for i,(n,c,w) in enumerate(zip(norms,offsets,widths)):
            facet=clip(poly,-n,w-c)
            for j,(other,oc,ow) in enumerate(zip(norms,offsets,widths)):
                if j!=i:facet=clip(facet,other/ow-n/w,oc/ow-c/w)
            tile(facet,n,c,w)
    ids=sorted(rim,key=lambda i:np.arctan2(verts[i][1],verts[i][0]))
    low=[add(*verts[i][:2],-.15) for i in ids]
    center=add(0,0,-.15)
    for i in range(len(ids)):
        j=(i+1)%len(ids)
        faces.extend([(low[i],low[j],ids[j]),(low[i],ids[j],ids[i]),(center,low[j],low[i])])
    return np.asarray(verts),np.asarray(faces)
