"""Measure the phase on all four roof edges, including every interior groove."""
import numpy as np
import trimesh
from texture import sections, surface_mesh, top_cutter_mesh, surface_stations, lattice_pitch
from square_roof import roof_seeds

def roof_alignment(p):
    seeds,a,b,dx,dy=roof_seeds(p)
    v,f,pitch=surface_mesh(p,True)
    vt,ft=top_cutter_mesh(p)
    cutter=trimesh.Trimesh(vt,ft,process=False)
    # At z=0 the horizontal rim groove peaks must coincide with every
    # mid-point of adjacent roof edge cells. Exclude only the actual 3-D
    # corner vertices (the groove peaks nearest corners ARE included).
    for axis,edge,count,span in ((0,a,6,b),(1,b,33,a)):
        transverse=1-axis
        ideal=np.linspace(-span,span,count+1)
        peaks=(ideal[:-1]+ideal[1:])/2
        for sign in (-1,1):
            vv=v[(abs(v[:,2])<1e-7)&(abs(v[:,axis]-sign*edge)<.7)]
            vv=vv[np.argsort(vv[:,transverse])]
            normal=np.zeros(3);normal[axis]=1
            origin=normal*sign*edge
            pts=trimesh.intersections.mesh_plane(cutter,normal,origin).reshape(-1,3)
            pts=np.unique(pts[pts[:,2]>-.03].round(7),axis=0)
            pts=pts[np.argsort(pts[:,transverse])]
            max_side,max_roof,max_relative=0.,0.,0.
            for target in peaks:
                sample=np.linspace(target-.6,target+.6,241)
                dside=edge-sign*vv[:,axis]
                side=np.interp(sample,vv[:,transverse],dside)
                roof=np.interp(sample,pts[:,transverse],pts[:,2])
                # Groove plateau centre, robust to triangulation vertices.
                sp=sample[np.argmax(side)];rp=sample[np.argmax(roof)]
                max_side=max(max_side,abs(sp-target))
                max_roof=max(max_roof,abs(rp-target))
                max_relative=max(max_relative,abs(sp-rp))
            print(f"Roof {'end' if axis==0 else 'long side'} {sign:+}: {count} grooves; "
                  f"wall {max_side:.3f} mm, roof {max_roof:.3f} mm, relative {max_relative:.3f} mm",flush=True)
            assert max_relative<.18 and max_side<.18 and max_roof<.18
    ring=sections(p,False)[1][-1]
    u=surface_stations(p,ring)
    ph=u[1:5]/pitch
    assert np.allclose(ph,[3,36,42,75])
    print("All four vertical corners are cell centres on even rows and cell boundaries on odd rows.",flush=True)
