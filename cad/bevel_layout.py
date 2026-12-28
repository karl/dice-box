"""Study-only corner-centred wall and unwarped roof geometry.

Integer virtual column stations at the four diagonal-face midpoints keep
the wall lattice symmetric. On aligned study lids, change only the upper
bevel's mapping to meet a perfectly regular planar roof lattice.
"""
from dataclasses import dataclass
from math import sqrt, hypot
import numpy as np
from parameters import Dimensions

@dataclass(frozen=True)
class BevelStudy(Dimensions):
    study_style: str = "aligned"
    long_columns: int = 34
    end_columns: int = 6
    corner: float = 2.5
    top: str = "hexagons"
    seam_corner_relief: float = .12

    @property
    def columns(self):return 2*(self.long_columns+self.end_columns)
    @property
    def virtual_pitch(self):
        return (2*(self.length+self.width)-8*self.corner+4*sqrt(2)*self.corner)/self.columns
    @property
    def roof_a(self):return self.length/2-2.8625
    @property
    def roof_pitch(self):return self.roof_a/(self.long_columns/2+.25)
    @property
    def roof_row(self):return sqrt(3)*self.roof_pitch/2
    @property
    def roof_b(self):return self.end_columns/2*self.roof_row
    @property
    def roof_row_index(self):
        # Match a full cell-centre row at the roof while preserving the
        # unchanged z metric next to the mating seam.
        dz=2.71
        inset=self.width/2-self.roof_b if self.study_style=="aligned" else 2.717
        actual=self.half_height-dz+hypot(dz,inset)
        return round(actual/(sqrt(3)*self.virtual_pitch/2)+.5)
    @property
    def long_pitch(self):return (self.length-(2-sqrt(2))*self.corner)/self.long_columns
    @property
    def end_pitch(self):return (self.width-(2-sqrt(2))*self.corner)/self.end_columns

def is_study(p):return isinstance(p,BevelStudy)

def study_rings(p,raw):
    """Add bevel centre stations and close miter anchors on each main face."""
    lengths=np.linalg.norm(np.diff(raw[-1],axis=0),axis=1)
    rings=[]
    for r in raw:
        rr=[]
        for j,(a,b) in enumerate(zip(r[:-1],r[1:])):
            rr.append(a)
            if j in (1,3,5,7):ts=[.5]
            else:
                t=min(.16,1.35/lengths[j])
                ts=([t] if j!=0 else [])+([1-t] if j!=8 else [])
            rr.extend((1-t)*a+t*b for t in ts)
        rr.append(r[-1]);rings.append(rr)
    return np.asarray(rings)

def corner_indices(p,r):
    a,b=np.abs(r).max(0)
    ids=np.flatnonzero(np.isclose(abs(r[:,0]),a-p.corner/2,atol=1e-7)&np.isclose(abs(r[:,1]),b-p.corner/2,atol=1e-7))
    assert len(ids)==4,ids
    return ids

def seam_stations(p,r):
    """Map natural developed distances separately corner-to-corner."""
    ids=corner_indices(p,r)
    u=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(r,axis=0),axis=1))]
    n,m=p.long_columns,p.end_columns
    ii=np.r_[0,ids,len(r)-1]
    values=np.array([0,m/2,m/2+n,m/2+n+m,m/2+2*n+m,2*(n+m)])*p.virtual_pitch
    return np.interp(u,u[ii],values)

def roof_stations(p,r):
    """Match all four straight roof edges to the regular planar lattice."""
    a,b=np.abs(r).max(0)
    n,m=p.long_columns,p.end_columns
    q,t=p.roof_pitch,p.roof_row
    u=np.full(len(r),np.nan)
    for i,(x,y) in enumerate(r):
        if np.isclose(x,a):u[i]=y/t if y>=0 else 2*(n+m)+y/t
        elif np.isclose(y,b):u[i]=m/2+n/2-x/q
        elif np.isclose(x,-a):u[i]=m+n-y/t
        elif np.isclose(y,-b):u[i]=1.5*(n+m)+x/q
    # Periodic closing point repeats the start in physical space.
    u[-1]=2*(n+m)
    if getattr(p,"free_roof_corner",False):
        # Let the top (not the vertical corner) midpoint float between the
        # adjacent face stations. The diagonal's whole width is uniform.
        ids=np.flatnonzero(~np.isfinite(u))
        assert len(ids)==4,ids
        u[ids]=(u[ids-1]+u[ids+1])/2
    else:
        u[corner_indices(p,r)]=[m/2,m/2+n,m/2+n+m,m/2+2*n+m]
    assert np.isfinite(u).all() and np.all(np.diff(u)>0),u
    return u*p.virtual_pitch

def station_series(p,rings,zs,lid):
    seam=seam_stations(p,rings[-1])
    if lid and p.study_style=="aligned":
        roof=roof_stations(p,rings[0])
        # Spread the phase adjustment over the short upper transition; the
        # vertical main wall and contoured seam keep natural pitch.
        weight=np.maximum(0,1-zs/getattr(p,"upper_bevel_height",2.71))
        return (1-weight[:,None])*seam+weight[:,None]*roof
    return np.broadcast_to(seam,(len(zs),len(seam))).copy()

def wall_u(p,xy):
    """Virtual u at physical XY on the seam (used by verification)."""
    from texture import anchored_sections
    r=anchored_sections(p,False)[1][-1];u=seam_stations(p,r)
    v=r[1:]-r[:-1]
    f=np.clip(np.sum((np.asarray(xy)-r[:-1])*v,axis=1)/np.sum(v*v,axis=1),0,1)
    i=np.argmin(np.linalg.norm(r[:-1]+f[:,None]*v-xy,axis=1))
    return (1-f[i])*u[i]+f[i]*u[i+1]
