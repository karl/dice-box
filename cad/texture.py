"""Continuous, periodic recessed honeycomb on the current exterior.

One common (circumferential distance, assembled Z) lattice is mapped over
the actual ruled octagon sections. The pattern bends continuously at the
eight panel boundaries and across both halves; the groove is a 1.1 mm V,
not raised material. It fades at the bed and the mechanically thin seam.
"""
from math import ceil, floor, sqrt, pi
from functools import lru_cache
import numpy as np
from shapely.geometry import Polygon, box, Point
from build123d import Face, Shell, Solid
from geometry import wire, solid
from OCP.BRepBuilderAPI import BRepBuilderAPI_Sewing
from OCP.TopoDS import TopoDS
from OCP.TopAbs import TopAbs_SHELL

def sections(p,lid):
    x,y=p.length/2,p.width/2
    start=(0,2.8625,2.717,5.51,5.23) if lid else (0,2.275,2.156,6.69,6.34)
    specs=[start,(.55,2.282,2.171,6.09,5.77),(2.71,0,0,8.37,7.94),
           (6.82,0,0,p.corner,p.corner),(p.half_height,0,0,p.corner,p.corner)]
    rings=[]
    for z,dx,dy,cx,cy in specs:
        a,b=x-dx,y-dy
        # Start at the middle of the +X end; the wrap is exactly periodic.
        rings.append(np.array([(a,0),(a,b-cy),(a-cx,b),(-a+cx,b),(-a,b-cy),
                     (-a,-b+cy),(-a+cx,-b),(a-cx,-b),(a,-b+cy),(a,0)]))
    return np.array([s[0] for s in specs]),np.array(rings)

def anchored_sections(p,lid):
    """Keep long central panels at fixed X; absorb distortion near each corner."""
    zs, raw=sections(p,lid)
    ax=raw[-1,2,0]-p.texture_corner_cells*p.texture_cell
    ay=min(raw[:,1,1].min()-.5,max(.5,raw[-1,1,1]-p.texture_cell))
    rings=[]
    for r in raw:
        ring=[]
        for j,(a,b) in enumerate(zip(r[:-1],r[1:])):
            ring.append(a)
            if j in (2,6):
                xs=(ax,-ax) if j==2 else (-ax,ax)
                ring.extend([(x,a[1]) for x in xs])
            elif j in (0,4,8):
                ys=sorted([y for y in (-ay,ay) if min(a[1],b[1])<y<max(a[1],b[1])],reverse=b[1]<a[1])
                ring.extend([(a[0],y) for y in ys])
        ring.append(r[-1])
        rings.append(ring)
    return zs,np.asarray(rings)

def surface_metric(p,lid,zs):
    # Actual developed height over the bevel avoids squashing the upper rows.
    _,raw=sections(p,lid)
    return np.r_[0.,np.cumsum(np.hypot(np.diff(zs),np.diff(raw[:,2,1])))]

def inset_ring(r):
    """Inward miter vector per vertex, yielding 1 mm depth on each face."""
    edges=np.diff(r,axis=0)
    e=edges/np.linalg.norm(edges,axis=1)[:,None]
    n=np.c_[-e[:,1],e[:,0]]
    a=np.roll(n,1,axis=0)
    v=(a+n)/(1+(a*n).sum(axis=1))[:,None]
    return np.vstack([v,v[0]])

def surface_mesh(p,lid):
    zs,rings=anchored_sections(p,lid)
    metric=surface_metric(p,lid,zs)
    extent=metric[-1]
    lengths=np.linalg.norm(np.diff(rings[-1],axis=0),axis=1)
    us=np.r_[0.,np.cumsum(lengths)]
    perimeter=us[-1]
    pitch=perimeter/round(perimeter/p.texture_cell)
    radius=pitch/sqrt(3)
    row=1.5*radius
    # Inset 0.55 mm from each hex edge for the central untouched facet.
    inner_scale=1-p.texture_width/pitch
    uv=np.c_[np.cos(np.arange(6)*pi/3+pi/6),np.sin(np.arange(6)*pi/3+pi/6)]*radius
    # A common Z lattice in assembly coordinates. Lid mirror is applied
    # after mapping, which keeps hexagon vertices aligned across the seam.
    zmin,zmax=(p.half_height,p.half_height+extent) if lid else (p.half_height-extent,p.half_height)
    local_breaks=sorted(set([*zs,p.texture_bed_fade,p.half_height-p.texture_seam_fade]))
    developed=np.interp(local_breaks,zs,metric)
    breaks=np.array(sorted(p.half_height+extent-developed if lid else p.half_height-extent+developed))
    vertices=[];faces=[];lookup={}; rim={0:set(),1:set()}
    def point(u,z,depth):
        distance=p.half_height+extent-z if lid else z-p.half_height+extent
        local=float(np.interp(distance,metric,zs))
        j=max(0,min(len(zs)-2,np.searchsorted(zs,local,side='right')-1))
        alpha=(local-zs[j])/(zs[j+1]-zs[j])
        ring=(1-alpha)*rings[j]+alpha*rings[j+1]
        m=inset_ring(ring)
        i=max(0,min(len(us)-2,np.searchsorted(us,u,side='right')-1))
        t=(u-us[i])/(us[i+1]-us[i])
        fade=min(1,max(0,local/p.texture_bed_fade),max(0,(p.half_height-local)/p.texture_seam_fade))
        # 0.02 outward numerical overlap: full-depth groove is 0.45 mm.
        off=-.02+(p.texture_depth+.02)*max(0,min(1,depth))*fade
        xy=(1-t)*(ring[i]+off*m[i])+t*(ring[i+1]+off*m[i+1])
        if lid: xy[1]*=-1
        return (*xy,local)
    def add_vertex(xyz):
        key=tuple(np.round(xyz,7))
        if key not in lookup:
            lookup[key]=len(vertices);vertices.append(key)
        return lookup[key]
    def add_poly(coords, depths):
        ids=[]
        for (u,z),d in zip(coords,depths):
            i=add_vertex(point(u,z,d))
            if not ids or ids[-1]!=i:ids.append(i)
            local=vertices[i][2]
            if abs(local)<1e-6:rim[0].add(i)
            if abs(local-p.half_height)<1e-6:rim[1].add(i)
        if ids[0]==ids[-1]:ids.pop()
        if len(ids)<3:return
        for j in range(1,len(ids)-1):
            tri=(ids[0],ids[j],ids[j+1])
            a,b,c=np.array([vertices[i] for i in tri])
            if np.linalg.norm(np.cross(b-a,c-a))>1e-10:
                faces.append(tri)
    # Each cell consists of a flat centre and six sloped facets. Clip them
    # at every ruled-panel boundary, including the two depth-fade breakpoints.
    for k in range(floor((zmin-p.half_height-radius)/row)-1,ceil((zmax-p.half_height+radius)/row)+2):
        zc=p.half_height+k*row
        for col in range(-1,round(perimeter/pitch)+2):
            uc=(col+(k%2)*.5+.37)*pitch
            outer=uv+[uc,zc];inner=uv*inner_scale+[uc,zc]
            if outer[:,0].max()<-1e-8 or outer[:,0].min()>perimeter+1e-8:continue
            if outer[:,1].max()<zmin or outer[:,1].min()>zmax:continue
            pieces=[(inner,np.zeros(6))]
            for j in range(6):
                j1=(j+1)%6
                pieces.append((np.array([outer[j],outer[j1],inner[j1],inner[j]]),np.array([1,1,0,0])))
            for coords,depth in pieces:
                poly=Polygon(coords)
                a,b,c,d=poly.bounds
                coeff=np.linalg.lstsq(np.c_[coords,np.ones(len(coords))],depth,rcond=None)[0]
                iu=max(0,np.searchsorted(us,a,side='right')-1); ju=min(len(us)-2,np.searchsorted(us,c,side='left'))
                iz=max(0,np.searchsorted(breaks,b,side='right')-1); jz=min(len(breaks)-2,np.searchsorted(breaks,d,side='left'))
                for i in range(iu,ju+1):
                    for j in range(iz,jz+1):
                        q=poly.intersection(box(us[i],breaks[j],us[i+1],breaks[j+1]))
                        if q.is_empty or q.geom_type!='Polygon' or q.area<1e-10:continue
                        from shapely.geometry.polygon import orient
                        pts=np.array(orient(q,sign=1).exterior.coords[:-1])
                        add_poly(pts,np.c_[pts,np.ones(len(pts))]@coeff)
    # Cap with little outward extensions, so the bed, seam, and hidden
    # alignment lip fall strictly inside the envelope (never get cut).
    for end in (0,1):
        ids=sorted(rim[end],key=lambda j:np.arctan2(vertices[j][1],vertices[j][0]))
        z=-.05 if end==0 else p.mouth_z+.15
        new=[add_vertex((*vertices[i][:2],z)) for i in ids]
        center=add_vertex((0,0,z))
        for i in range(len(ids)):
            j=(i+1)%len(ids)
            # Side face winding is CCW in assembled UV; mirroring both Y
            # and Z preserves outward winding. Both ring lists are CCW.
            if end==0:
                faces.extend([(new[i],new[j],ids[j]),(new[i],ids[j],ids[i]),(center,new[j],new[i])])
            else:
                faces.extend([(ids[i],ids[j],new[j]),(ids[i],new[j],new[i]),(center,new[i],new[j])])
    return np.asarray(vertices),np.asarray(faces),pitch

@lru_cache(maxsize=8)
def envelope(p,lid):
    """Native planar-faced texture clipping solid for the CAD/STEP model."""
    vertices,faces,pitch=surface_mesh(p,lid)
    print(f'{"Lid" if lid else "Base"} honeycomb: {len(faces)} facets, pitch {pitch:.3f} mm',flush=True)
    return native_mesh_solid(vertices,faces)

def native_mesh_solid(vertices,faces):
    # Check closed triangle topology before sewing a native B-rep.
    edges=np.sort(np.vstack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1)
    assert np.all(np.unique(edges,axis=0,return_counts=True)[1]==2),'texture envelope is not watertight'
    sew=BRepBuilderAPI_Sewing(1e-6)
    for t in faces:
        sew.Add(Face(wire(vertices[t])).wrapped)
    sew.Perform()
    sewn=sew.SewedShape()
    if sewn.ShapeType()!=TopAbs_SHELL:
        raise ValueError('Envelope sewing failed')
    shape=Solid(Shell(TopoDS.Shell_s(sewn))).fix()
    if shape.volume<0:shape.wrapped.Reverse()
    return solid(shape,'texture envelope')

def textured(body,p,lid):
    if p.outside_pattern=="none":return body
    return solid(body.intersect(envelope(p,lid)),'textured exterior')


@lru_cache(maxsize=8)
def top_cutter_mesh(p):
    """Continuous recessed hexagons on the print-bed-facing lid roof."""
    from shapely.geometry.polygon import orient
    outline=Polygon(sections(p,True)[1][0]).buffer(-p.top_texture_edge_inset,join_style="mitre")
    seam=sections(p,True)[1][-1]
    perimeter=np.linalg.norm(np.diff(seam,axis=0),axis=1).sum()
    pitch=perimeter/round(perimeter/p.texture_cell)
    radius=pitch/sqrt(3); row=1.5*radius
    uv=np.c_[np.cos(np.arange(6)*pi/3+pi/6),np.sin(np.arange(6)*pi/3+pi/6)]*radius
    scale=1-p.texture_width/pitch
    vertices=[];faces=[];lookup={};rim=set()
    def add(xyz):
        key=tuple(np.round(xyz,7))
        if key not in lookup:
            lookup[key]=len(vertices);vertices.append(key)
        return lookup[key]
    x0,y0,x1,y1=outline.bounds
    for k in range(floor(y0/row)-2,ceil(y1/row)+3):
        for c in range(floor(x0/pitch)-2,ceil(x1/pitch)+3):
            centre=np.array([(c+(k%2)*.5)*pitch,k*row])
            outer=uv+centre;inner=uv*scale+centre
            pieces=[(inner,np.zeros(6))]
            for j in range(6):
                j1=(j+1)%6
                pieces.append((np.array([outer[j],outer[j1],inner[j1],inner[j]]),np.array([1,1,0,0])))
            for coords,depth in pieces:
                q=Polygon(coords).intersection(outline)
                if q.is_empty or q.geom_type!="Polygon" or q.area<1e-10:continue
                coeff=np.linalg.lstsq(np.c_[coords,np.ones(len(coords))],depth,rcond=None)[0]
                ids=[]
                for x,y in orient(q,sign=1).exterior.coords[:-1]:
                    dist=outline.exterior.distance(Point(x,y))
                    d=np.clip(np.dot([x,y,1],coeff),0,1)
                    z=-.02+(p.top_texture_depth+.02)*d*min(1,dist/p.top_texture_edge_fade)
                    i=add((x,y,z))
                    if dist<1e-6:rim.add(i)
                    if not ids or ids[-1]!=i:ids.append(i)
                if len(ids)>2 and ids[0]==ids[-1]:ids.pop()
                for j in range(1,len(ids)-1):
                    t=(ids[0],ids[j],ids[j+1])
                    a,b,c=np.asarray([vertices[i] for i in t])
                    if np.linalg.norm(np.cross(b-a,c-a))>1e-10:faces.append(t)
    ids=sorted(rim,key=lambda i:np.arctan2(vertices[i][1],vertices[i][0]))
    low=[add((*vertices[i][:2],-.15)) for i in ids]
    center=add((0,0,-.15))
    for i in range(len(ids)):
        j=(i+1)%len(ids)
        faces.extend([(low[i],low[j],ids[j]),(low[i],ids[j],ids[i]),(center,low[j],low[i])])
    return np.asarray(vertices),np.asarray(faces)

def textured_top(body,p):
    return solid(body.cut(native_mesh_solid(*top_cutter_mesh(p))),"hexagon roof") if p.top=="hexagons" else body
