"""Zigzag exterior joint, preserving the planar internal register."""
import numpy as np
from math import sqrt
from texture import anchored_sections, inset_ring, PHASE, lattice_pitch
import manifold3d as mf

def seam_geometry(p):
    _,rings=anchored_sections(p,False)
    ring=rings[-1]
    us=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(ring,axis=0),axis=1))]
    pitch=lattice_pitch(p,us[-1])
    s=sorted(set([*us,*np.arange(PHASE*pitch,us[-1],pitch/2)]))
    s=[x for i,x in enumerate(s) if i==0 or x-s[i-1]>1e-7]
    s=np.asarray(s[:-1])
    # At the mid-row boundary hexagon vertices alternate high/low.
    z=p.half_height+pitch/(4*sqrt(3))*(1-4*np.minimum(((s/pitch)-PHASE)%1,1-((s/pitch)-PHASE)%1))
    indices=np.clip(np.searchsorted(us,s,side="right")-1,0,len(us)-2)
    frac=(s-us[indices])/(us[indices+1]-us[indices])
    xy=(1-frac[:,None])*ring[indices]+frac[:,None]*ring[indices+1]
    normal=inset_ring(ring)
    normals=(1-frac[:,None])*normal[indices]+frac[:,None]*normal[indices+1]
    return xy,normals,z,ring

def corner_relief(p, xy):
    """Taper any extra fit clearance in over the final 10 mm of each end."""
    return p.seam_corner_relief*np.clip((np.abs(np.asarray(xy)[...,0])-(p.length/2-10))/6,0,1)

def seam_volume(p,shift):
    xy,n,z,_=seam_geometry(p)
    count=len(xy)
    # Top zigzag is radially aligned across the external band.
    outer=xy-.15*n
    inner=xy+(p.seam_band_remove+.35)*n
    z=z+shift+np.sign(shift)*corner_relief(p,xy)/2
    low=p.half_height-2
    vertices=np.vstack([np.c_[outer,z],np.c_[inner,z],np.c_[outer,np.full(count,low)],[[0,0,p.half_height+shift],[0,0,low]]])
    faces=[]
    for i in range(count):
        j=(i+1)%count
        a,b=i,j;c,d=count+i,count+j;e,f=2*count+i,2*count+j
        faces.extend([(a,b,d),(a,d,c),(c,d,3*count),(e,f,b),(e,b,a),(3*count+1,f,e)])
    from build import manifold
    return manifold(vertices,faces)

def band(p,depth):
    _,_,_,ring=seam_geometry(p)
    cross=mf.CrossSection([ring[:-1]]); inner=cross.offset(-depth,mf.JoinType.Miter)
    return mf.Manifold.extrude(cross.offset(.15,mf.JoinType.Miter)-inner,2*p.seam_extension+.14).translate((0,0,p.half_height-p.seam_extension-.07))

def pair(p,b,l):
    """Transfer a narrow peripheral strip; leave clearance behind each tooth."""
    if p.outside_pattern!="hexagons":return b,l
    cap=l.rotate((180,0,0)).translate((0,0,2*p.half_height))
    low=seam_volume(p,-p.seam_gap/2)
    high=seam_volume(p,p.seam_gap/2)
    remove=band(p,p.seam_band_remove);add=band(p,p.seam_band_add)
    bb=(b-(remove-low))+(cap^add^low)
    ll=(cap-(remove^high))+((b^add)-high)
    return bb,ll.translate((0,0,-2*p.half_height)).rotate((180,0,0))
