"""Measure corner phase and all four straight roof edges."""
import numpy as np
import trimesh
from texture import anchored_sections,surface_mesh,top_cutter_mesh,phase
from bevel_layout import seam_stations,corner_indices

def verify_layout(p):
    r=anchored_sections(p,False)[1][-1]
    u=seam_stations(p,r)
    corners=u[corner_indices(p,r)]/p.virtual_pitch
    n,m=p.long_columns,p.end_columns
    np.testing.assert_allclose(corners,[m/2,m/2+n,m/2+n+m,m/2+2*n+m],atol=1e-9)
    offset=abs((phase(p)%0.5)*p.virtual_pitch)
    assert offset<.02
    print("Corner centring:",corners,"phase offset",offset,"mm",flush=True)
    from parameters import LargeHexDimensions,RegularHexDimensions
    # Large cells require six end columns rather than five to keep the
    # four-edge roof phase. End-face compression is independent of the
    # regular planar roof and long-wall scale.
    assert abs(p.long_pitch/p.end_pitch-1)<(.13 if type(p) is LargeHexDimensions else .03)
    if p.study_style=="framed":return
    v,_,_=surface_mesh(p,True)
    vt,ft=top_cutter_mesh(p)
    cutter=trimesh.Trimesh(vt,ft,process=False)
    c=getattr(p,"roof_corner",p.corner)
    if getattr(p,"corner_cap",False):
        # Only check grooves outside the intentionally smooth relief.
        c=max(c,p.cap_run+p.cap_fade+.5)
    for axis,edge,span,q in ((0,p.roof_a,p.roof_b-c,p.roof_row),(1,p.roof_b,p.roof_a-c,p.roof_pitch)):
        transverse=1-axis
        # An odd number of long columns changes the roof lattice by half
        # a pitch in X. End-edge peaks retain their original phase.
        peak_phase=0. if axis==1 and p.long_columns%2 else .5
        peaks=np.array([(k+peak_phase)*q for k in range(-100,100) if abs((k+peak_phase)*q)<span-.15])
        for sign in (-1,1):
            vv=v[(abs(v[:,2])<1e-7)&(abs(v[:,axis]-sign*edge)<.7)]
            vv=vv[np.argsort(vv[:,transverse])]
            normal=np.zeros(3);normal[axis]=1
            pts=trimesh.intersections.mesh_plane(cutter,normal,normal*sign*edge).reshape(-1,3)
            pts=np.unique(pts[pts[:,2]>-.03].round(7),axis=0)
            pts=pts[np.argsort(pts[:,transverse])]
            errors=[]
            for target in peaks:
                sample=np.linspace(target-.55,target+.55,221)
                side=np.interp(sample,vv[:,transverse],edge-sign*vv[:,axis])
                roof=np.interp(sample,pts[:,transverse],pts[:,2])
                sp=sample[np.argmax(side)];rp=sample[np.argmax(roof)]
                errors.append((target,sp-target,rp-target,sp-rp))
            err=np.asarray(errors)
            print(f"Roof {'end' if axis==0 else 'long side'} {sign:+}: {len(peaks)} peaks; "
                  f"max wall/roof shift {abs(err[:,3]).max():.3f} mm",flush=True)
            # The last groove close to a three-face miter may be influenced
            # by the diagonal corner normal; keep the straight central
            # edges under the original strict limit.
            limit=np.full(len(err),.06)
            if getattr(p,"narrow_bevel",False):
                limit[span-abs(peaks)<(1.2 if getattr(p,"free_roof_corner",False) else .8)]=.15
            assert np.all(abs(err[:,3])<limit),err
