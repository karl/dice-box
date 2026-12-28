"""Continuous, periodic recessed honeycomb on the current exterior.

One common (circumferential distance, assembled Z) lattice is mapped over
the actual ruled octagonal or rectangular sections. The pattern bends
continuously at panel boundaries and across both halves; the groove is a 1.1 mm V,
not raised material. The joint follows the groove between rows.
"""
from math import ceil, floor, sqrt, pi
from functools import lru_cache
import numpy as np
from shapely.geometry import Polygon, box, Point
from parameters import outer_profile_specs, RegularHexDimensions

# V26's small numerical phase offset avoids a periodic mesh degeneracy.
# The square study uses exact integer-column corner stations.
PHASE = .002

def phase(p):
    if getattr(p,"study_style",None):
        return (p.roof_row_index%2)*.5+PHASE
    return 0. if p.corner==0 else PHASE

def sections(p,lid):
    x,y=p.length/2,p.width/2
    specs=outer_profile_specs(p,lid)
    rings=[]
    for z,dx,dy,cx,cy in specs:
        a,b=x-dx,y-dy
        # Start at the middle of the +X end; the wrap is exactly periodic.
        if cx==cy==0:
            rings.append(np.array([(a,0),(a,b),(-a,b),(-a,-b),(a,-b),(a,0)]))
            continue
        rings.append(np.array([(a,0),(a,b-cy),(a-cx,b),(-a+cx,b),(-a,b-cy),
                     (-a,-b+cy),(-a+cx,-b),(a-cx,-b),(a,-b+cy),(a,0)]))
    return np.array([s[0] for s in specs]),np.array(rings)

def anchored_sections(p,lid):
    """Keep long central panels at fixed X; absorb distortion near each corner."""
    zs, raw=sections(p,lid)
    if getattr(p,"study_style",None):
        from bevel_layout import study_rings
        return zs,study_rings(p,raw)
    if p.corner==0:
        # Localize the inward groove miter to the corner cell only. All
        # interior face samples retain a normal perpendicular to that face.
        rings=[]
        counts=(3,33,6,33,3)
        for r in raw:
            rr=[]
            for j,(a,b) in enumerate(zip(r[:-1],r[1:])):
                rr.append(a)
                ts=([.4/counts[j]] if j!=0 else [])+([1-.4/counts[j]] if j!=4 else [])
                rr.extend((1-t)*a+t*b for t in ts)
            rr.append(r[-1])
            rings.append(rr)
        return zs,np.asarray(rings)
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
    metric=np.r_[0.,np.cumsum(np.hypot(np.diff(zs),np.diff(raw[:,2,1])))]
    if isinstance(p,RegularHexDimensions):
        # The underside does not need to match a roof lattice. Use the
        # true developed length right down to the crop at the bed.
        if not lid:return metric
        # Match the roof phase with only a tiny distributed correction
        # along the straight wall, never stretching the bevel or seam.
        target=(p.roof_row_index-.5)*sqrt(3)/2*p.virtual_pitch-p.rim_offset*p.virtual_pitch/p.roof_pitch
        ramp=np.clip((zs-p.upper_bevel_height)/(10.8-p.upper_bevel_height),0,1)
        return metric+(target-metric[-1])*ramp
    if getattr(p,"study_style",None):
        target=(p.roof_row_index-.5)*sqrt(3)/2*p.virtual_pitch
        if lid and getattr(p,"narrow_bevel",False):
            # Keep the sloping panel at its true developed length. Match the
            # phase at the fold by distributing the small residual over
            # the upper vertical wall, well before the shaped mating seam.
            target-=p.rim_offset*p.virtual_pitch/p.roof_pitch
            ramp=np.clip((zs-p.upper_bevel_height)/(10.8-p.upper_bevel_height),0,1)
            metric=metric+(target-metric[-1])*ramp
        else:
            metric=metric+(target-metric[-1])*np.minimum(zs/6.82,1.)
    elif p.corner==0:
        # Position the roof rim on the even fourth cell-centre row.
        # Preserve the original metric derivative near the mating seam.
        pitch=surface_stations(p,raw[-1])[-1]/78
        target=3.5*sqrt(3)/2*pitch
        metric=metric+(target-metric[-1])*np.minimum(zs/6.82,1.)
    return metric

def inset_ring(r):
    """Inward miter vector per vertex, yielding 1 mm depth on each face."""
    edges=np.diff(r,axis=0)
    e=edges/np.linalg.norm(edges,axis=1)[:,None]
    n=np.c_[-e[:,1],e[:,0]]
    a=np.roll(n,1,axis=0)
    v=(a+n)/(1+(a*n).sum(axis=1))[:,None]
    return np.vstack([v,v[0]])

def surface_stations(p,ring):
    """Virtual developed coordinates: square faces use 33 and 6 columns."""
    if getattr(p,"study_style",None):
        from bevel_layout import seam_stations
        return seam_stations(p,ring)
    if p.corner==0:
        pitch=2*(p.length+p.width)/78
        segments=np.abs(np.diff(ring,axis=0))
        return np.r_[0.,np.cumsum(segments[:,0]*(33*pitch/p.length)+segments[:,1]*(6*pitch/p.width))]
    return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(ring,axis=0),axis=1))]

def lattice_pitch(p,perimeter):
    """Use a whole multiple of four columns to align both long roof edges."""
    if getattr(p,"study_style",None):return p.virtual_pitch
    if p.corner==0:return perimeter/78
    n=4*round(perimeter/(4*p.texture_cell)) if p.compact_corners else round(perimeter/p.texture_cell)
    return perimeter/n


def surface_mesh(p,lid):
    zs,rings=anchored_sections(p,lid)
    metric=surface_metric(p,lid,zs)
    extent=metric[-1]
    zs=np.r_[zs,p.half_height+p.seam_extension]
    rings=np.concatenate((rings,rings[-1:]),axis=0)
    metric=np.r_[metric,extent+p.seam_extension]
    us=surface_stations(p,rings[-1])
    dynamic=bool(getattr(p,"study_style",None))
    if dynamic:
        from bevel_layout import station_series
        # The row for the seam extension has the same physical station map.
        series=station_series(p,rings,zs,lid)
    perimeter=us[-1]
    pitch=lattice_pitch(p,perimeter)
    radius=pitch/sqrt(3)
    row=1.5*radius
    # Inset 0.55 mm from each hex edge for the central untouched facet.
    inner_scale=1-p.texture_width/pitch
    uv=np.c_[np.cos(np.arange(6)*pi/3+pi/6),np.sin(np.arange(6)*pi/3+pi/6)]*radius
    # A common Z lattice in assembly coordinates. Lid mirror is applied
    # after mapping, which keeps hexagon vertices aligned across the seam.
    zmin,zmax=(p.half_height-p.seam_extension,p.half_height+extent) if lid else (p.half_height-extent,p.half_height+p.seam_extension)
    origin=p.half_height-row/2
    extra=[2.71,3.51] if dynamic and p.study_style=="framed" else []
    local_breaks=sorted(set([*zs,p.texture_bed_fade,*extra]))
    developed=np.interp(local_breaks,zs,metric)
    breaks=np.array(sorted(p.half_height+extent-developed if lid else p.half_height-extent+developed))
    if dynamic:
        def station_at(z):
            distance=p.half_height+extent-z if lid else z-p.half_height+extent
            local=np.interp(distance,metric,zs)
            return np.array([np.interp(local,zs,series[:,i]) for i in range(len(us))])
        station_breaks=np.array([station_at(z) for z in breaks])
        # Precompute convex UV panels with slanted boundaries through the
        # bevel; clipping exactly at these boundaries avoids warped bridges.
        panels={(i,j):Polygon([(station_breaks[j,i],breaks[j]),(station_breaks[j,i+1],breaks[j]),
                              (station_breaks[j+1,i+1],breaks[j+1]),(station_breaks[j+1,i],breaks[j+1])])
                for j in range(len(breaks)-1) for i in range(len(us)-1)}
    vertices=[];faces=[];lookup={}; rim={0:{},1:{}}
    def point(u,z,depth):
        distance=p.half_height+extent-z if lid else z-p.half_height+extent
        local=float(np.interp(distance,metric,zs))
        j=max(0,min(len(zs)-2,np.searchsorted(zs,local,side='right')-1))
        alpha=(local-zs[j])/(zs[j+1]-zs[j])
        ring=(1-alpha)*rings[j]+alpha*rings[j+1]
        m=inset_ring(ring)
        stations=(1-alpha)*series[j]+alpha*series[j+1] if dynamic else us
        i=max(0,min(len(us)-2,np.searchsorted(stations,u,side='right')-1))
        t=(u-stations[i])/(stations[i+1]-stations[i])
        fade=1 if lid and p.top=="hexagons" else min(1,max(0,local/p.texture_bed_fade))
        if dynamic and p.study_style=="framed":
            fade=np.clip((local-2.71)/.8,0,1)
        if lid and getattr(p,"corner_cap",False):
            from corner_refine import cap_factor
            pos=(1-t)*ring[i]+t*ring[i+1]
            fade*=cap_factor(p,*pos,local)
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
            if abs(local)<1e-6:rim[0][i]=min(u,rim[0].get(i,u))
            if abs(local-p.half_height-p.seam_extension)<1e-6:rim[1][i]=min(u,rim[1].get(i,u))
        if ids[0]==ids[-1]:ids.pop()
        if len(ids)<3:return
        for j in range(1,len(ids)-1):
            tri=(ids[0],ids[j],ids[j+1])
            a,b,c=np.array([vertices[i] for i in tri])
            if np.linalg.norm(np.cross(b-a,c-a))>1e-10:
                faces.append(tri)
    # Each cell consists of a flat centre and six sloped facets. Clip them
    # at every ruled-panel boundary, including the two depth-fade breakpoints.
    for k in range(floor((zmin-origin-radius)/row)-1,ceil((zmax-origin+radius)/row)+2):
        zc=origin+k*row
        for col in range(-1,round(perimeter/pitch)+2):
            uc=(col+(k%2)*.5+phase(p))*pitch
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
                if dynamic:
                    imin=station_breaks.min(0);imax=station_breaks.max(0)
                    iu=max(0,np.searchsorted(imax,a,side='right')-1)
                    ju=min(len(us)-2,np.searchsorted(imin,c,side='left'))
                else:
                    iu=max(0,np.searchsorted(us,a,side='right')-1); ju=min(len(us)-2,np.searchsorted(us,c,side='left'))
                iz=max(0,np.searchsorted(breaks,b,side='right')-1); jz=min(len(breaks)-2,np.searchsorted(breaks,d,side='left'))
                for i in range(iu,ju+1):
                    for j in range(iz,jz+1):
                        q=poly.intersection(panels[i,j] if dynamic else box(us[i],breaks[j],us[i+1],breaks[j+1]))
                        if q.is_empty or q.geom_type!='Polygon' or q.area<1e-10:continue
                        from shapely.geometry.polygon import orient
                        pts=np.array(orient(q,sign=1).exterior.coords[:-1])
                        add_poly(pts,np.c_[pts,np.ones(len(pts))]@coeff)
    # Cap with little outward extensions, so the bed, seam, and hidden
    # alignment lip fall strictly inside the envelope (never get cut).
    for end in (0,1):
        ids=sorted(rim[end],key=rim[end].get,reverse=lid)
        z=-.05 if end==0 else p.half_height+p.seam_extension+.15
        new=[add_vertex((*vertices[i][:2],z)) for i in ids]
        from shapely import constrained_delaunay_triangles
        from shapely.geometry.polygon import orient
        poly=Polygon([vertices[i][:2] for i in new])
        assert poly.is_valid, "invalid rim"
        tris=constrained_delaunay_triangles(poly)
        for i in range(len(ids)):
            j=(i+1)%len(ids)
            # Side face winding is CCW in assembled UV; mirroring both Y
            # and Z preserves outward winding. Both ring lists are CCW.
            if end==0:
                faces.extend([(new[i],new[j],ids[j]),(new[i],ids[j],ids[i])])
            else:
                faces.extend([(ids[i],ids[j],new[j]),(ids[i],new[j],new[i])])
        for tri in tris.geoms:
            coords=orient(tri,sign=1 if end else -1).exterior.coords[:-1]
            faces.append(tuple(add_vertex((x,y,z)) for x,y in coords))
    return np.asarray(vertices),np.asarray(faces),pitch

@lru_cache(maxsize=8)
def top_cutter_mesh(p):
    """Continuous recessed hexagons on the print-bed-facing lid roof."""
    from shapely.geometry.polygon import orient
    if getattr(p,"study_style",None):
        from regular_roof import cutter_mesh
        return cutter_mesh(p)
    if p.corner==0 and p.outside_pattern=="hexagons":
        from square_roof import cutter_mesh
        return cutter_mesh(p)
    roof=Polygon(sections(p,True)[1][0])
    aligned=p.outside_pattern=="hexagons"
    outline=roof.buffer(.7 if aligned else -p.top_texture_edge_inset,join_style="mitre")
    seam=sections(p,True)[1][-1]
    perimeter=np.linalg.norm(np.diff(seam,axis=0),axis=1).sum()
    pitch=lattice_pitch(p,perimeter)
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
    if aligned:
        edge=roof.bounds[-1]
        extent=surface_metric(p,True,sections(p,True)[0])[-1]
        t0=extent+row/2
        mid=round((t0+edge)/row)
        virtual_edge=mid*row-t0
        knee=edge-pitch
        # Keep the middle rows undistorted; compress only the two edge bands.
        stretch=(edge-knee)/(virtual_edge-knee)
        def forward(y):
            return np.sign(y)*(min(abs(y),knee)+max(0,abs(y)-knee)*stretch)
        def inverse(y):
            return np.sign(y)*(min(abs(y),knee)+max(0,abs(y)-knee)/stretch)
        ymin,ymax=inverse(y0),inverse(y1)
        cuts=(-1e4,-knee,knee,1e4)
    else:
        mid=0
        forward=inverse=lambda y:y
        ymin,ymax=y0,y1
        cuts=(-1e4,1e4)
    for k in range(floor(ymin/row)-2,ceil(ymax/row)+3):
        for c in range(floor(x0/pitch)-2,ceil(x1/pitch)+3):
            centre=np.array([(c+((k+mid)%2)*.5)*pitch,k*row])
            outer=uv+centre;inner=uv*scale+centre
            pieces=[(inner,np.zeros(6))]
            for j in range(6):
                j1=(j+1)%6
                pieces.append((np.array([outer[j],outer[j1],inner[j1],inner[j]]),np.array([1,1,0,0])))
            for coords,depth in pieces:
                coeff=np.linalg.lstsq(np.c_[coords,np.ones(len(coords))],depth,rcond=None)[0]
                for lo,hi in zip(cuts[:-1],cuts[1:]):
                    tile=Polygon(coords).intersection(box(-1e4,lo,1e4,hi))
                    if tile.is_empty or tile.geom_type!="Polygon" or tile.area<1e-10:continue
                    tile=Polygon([(x,forward(y)) for x,y in tile.exterior.coords])
                    q=tile.intersection(outline)
                    if q.is_empty or q.geom_type!="Polygon" or q.area<1e-10:continue
                    ids=[]
                    for x,y in orient(q,sign=1).exterior.coords[:-1]:
                        dist=outline.exterior.distance(Point(x,y))
                        d=np.clip(np.dot([x,inverse(y),1],coeff),0,1)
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
