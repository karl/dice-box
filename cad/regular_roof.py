"""Perfectly regular roof hexagons with either a fitted rim or smooth frame."""
from math import sqrt, floor, ceil, pi
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from square_roof import clip

def cutter_mesh(p):
    from texture import sections
    roof=Polygon(sections(p,True)[1][0])
    aligned=p.study_style=="aligned" and p.outside_pattern=="hexagons"
    outline=roof.buffer(.7 if aligned else -1.15,join_style="mitre")
    pitch=p.roof_pitch if p.study_style=="aligned" else p.virtual_pitch
    radius=pitch/sqrt(3);row=1.5*radius
    mid=(p.end_columns//2+p.long_columns%2)%2 if aligned else 0
    scale=1-p.texture_width/pitch
    uv=np.c_[np.cos(np.arange(6)*pi/3+pi/6),np.sin(np.arange(6)*pi/3+pi/6)]*radius
    xmin,ymin,xmax,ymax=outline.bounds
    rr=np.asarray(orient(roof,sign=1).exterior.coords[:-1])
    edges=np.roll(rr,-1,axis=0)-rr
    nn=np.c_[-edges[:,1],edges[:,0]]/np.linalg.norm(edges,axis=1)[:,None]
    cc=-np.sum(nn*rr,axis=1)
    cuts=list(zip(nn,cc))
    if getattr(p,"corner_cap",False):
        threshold=p.roof_a+p.roof_b-p.cap_run
        for sx in (-1,1):
            for sy in (-1,1):
                for t in (threshold,threshold-p.cap_fade):
                    cuts.append((np.array([sx,sy]),-t))
    verts=[];faces=[];lookup={};rim=set()
    def add(x,y,z):
        key=tuple(np.round([x,y,z],7))
        if key not in lookup:lookup[key]=len(verts);verts.append(key)
        return lookup[key]
    def emit(poly,coeff):
        q=Polygon(poly).intersection(outline)
        if q.is_empty or q.geom_type!="Polygon" or q.area<1e-10:return
        ids=[]
        for x,y in orient(q,sign=1).exterior.coords[:-1]:
            dist=outline.exterior.distance(Point(x,y))
            d=np.clip(np.dot([x,y,1],coeff),0,1)
            fade=min(1,dist/p.top_texture_edge_fade)
            if getattr(p,"corner_cap",False):
                from corner_refine import cap_factor
                fade*=cap_factor(p,x,y,0.)
            z=-.02+(p.top_texture_depth+.02)*d*fade
            i=add(x,y,z)
            if dist<1e-6:rim.add(i)
            if not ids or ids[-1]!=i:ids.append(i)
        if len(ids)>2 and ids[0]==ids[-1]:ids.pop()
        for j in range(1,len(ids)-1):
            t=(ids[0],ids[j],ids[j+1])
            a,b,c=np.asarray([verts[i] for i in t])
            if np.linalg.norm(np.cross(b-a,c-a))>1e-10:faces.append(t)
    for k in range(floor(ymin/row)-2,ceil(ymax/row)+3):
        for col in range(floor(xmin/pitch)-2,ceil(xmax/pitch)+3):
            ctr=np.array([(col+((k+mid)%2)*.5)*pitch,k*row])
            outer=uv+ctr;inner=uv*scale+ctr
            if not Polygon(outer).intersects(outline):continue
            pieces=[(inner,np.zeros(6))]
            for j in range(6):
                j1=(j+1)%6
                pieces.append((np.array([outer[j],outer[j1],inner[j1],inner[j]]),np.array([1,1,0,0])))
            for coords,depth in pieces:
                coeff=np.linalg.lstsq(np.c_[coords,np.ones(len(coords))],depth,rcond=None)[0]
                polys=[coords]
                if aligned:
                    # Split at the actual folding edges, so the groove
                    # peaks have full depth where the two surfaces meet.
                    for n,c in cuts:
                        nxt=[]
                        for poly in polys:
                            d=poly@n+c
                            if d.min()<-1e-8 and d.max()>1e-8:
                                for sg in (1,-1):
                                    q=clip(poly,sg*n,sg*c)
                                    if len(q)>=3:nxt.append(q)
                            else:nxt.append(poly)
                        polys=nxt
                for poly in polys:emit(poly,coeff)
    ids=sorted(rim,key=lambda i:np.arctan2(verts[i][1],verts[i][0]))
    low=[add(*verts[i][:2],-.15) for i in ids];center=add(0,0,-.15)
    for i in range(len(ids)):
        j=(i+1)%len(ids)
        faces.extend([(low[i],low[j],ids[j]),(low[i],ids[j],ids[i]),(center,low[j],low[i])])
    return np.array(verts),np.array(faces)
