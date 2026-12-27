"""Make lightweight V16 fit gauges without the tall ruler stops.

Preserve the seating surfaces and vertical datum of both original test trays.
"""
from pathlib import Path
import numpy as np
import manifold3d as m
from shapely.geometry import MultiPoint

M = m.Manifold
ROOT = Path("fit-lite")
ROOT.mkdir(exist_ok=True)

def read(path):
    a = np.fromfile(path, dtype="3f4,(3,3)f4,u2", offset=84)["f1"].reshape(-1,3)
    v, inv = np.unique(a,axis=0,return_inverse=True)
    return M(m.Mesh(v,inv.reshape(-1,3).astype("uint32")))

def save(o,path):
    mesh=o.to_mesh()
    t=mesh.vert_properties[mesh.tri_verts,:3]
    a=np.zeros(len(t),dtype=[("n","<f4",3),("v","<f4",(3,3)),("attr","<u2")])
    a["v"]=t
    n=np.cross(t[:,1]-t[:,0], t[:,2]-t[:,0])
    a["n"]=n/np.maximum(1e-25,np.linalg.norm(n,axis=1)[:,None])
    with path.open("wb") as f:
        f.write(bytes(80)+len(a).to_bytes(4,"little")+a.tobytes())

def box(x,y,h,xc=0,yc=0,z=0):
    return M.cube((x,y,h),True).translate((xc,yc,z+h/2))

if __name__ == "__main__":
    total_old=total_new=0
    for name, height, count, shift in [
        ("BaseTest",9.4,3,(52.25,0,-8.2)),
        ("LoreanTest",11.2,4,(-36.75,0,-6.4)),
    ]:
        old=read(Path("v16")/(name+".stl"))
        flat=old.trim_by_plane((0,0,-1),-height)
        lo,_,_,hi,_,_=flat.bounding_box()
        # Find the exact existing cavities (including the D4 point relief).
        void=box(hi-lo,30.6,height,(hi+lo)/2)-flat
        cavities=sorted([c for c in void.decompose() if c.volume()>1],key=lambda c:c.bounding_box()[0])
        assert len(cavities)==count
        masks=[]
        for c in cavities:
            points=c.to_mesh().vert_properties[:,:2]
            # The footprint encloses the complete cavity, not just its mouth.
            outline=MultiPoint(points).convex_hull.buffer(1.6,quad_segs=6)
            ring=np.array(outline.exterior.coords[:-1])
            if not outline.exterior.is_ccw:ring=ring[::-1]
            masks.append(m.CrossSection([ring]).extrude(height+0.01))
        # Keep a 1.2 mm floor-level bridge for easy identification and handling.
        # There is no bridge across the open mouths.
        centers=[(c.bounding_box()[0]+c.bounding_box()[3])/2 for c in cavities]
        masks.append(box(centers[-1]-centers[0],5,1.2,(centers[0]+centers[-1])/2))
        mask=M.batch_boolean(masks,m.OpType.Add)
        lite=(flat^mask).simplify(0.00001)
        assert lite.status()==m.Error.NoError and len(lite.decompose())==1
        assert abs(lite.bounding_box()[5]-height)<1e-5
        # Actual old pocket surface is untouched within the complete cavity projection.
        # Check that all representative dice fit and retain their original height datum.
        names=["D4","D6","D8"] if count==3 else ["D10","Percentile","D12","D20"]
        for c, n in zip(cavities,names):
            d=read(Path("v16")/(n+".stl")).translate(shift)
            assert abs((d^lite).volume())<1e-4
            assert abs(d.bounding_box()[5]+.6-(28.4+shift[2]))<1e-5
        # No new solid material anywhere in the original tray.
        assert abs((lite-old).volume())<1e-3
        print(f"{name}: {old.volume():.0f} -> {lite.volume():.0f} mm³; height {old.bounding_box()[5]:.1f} -> {height:.1f} mm")
        save(lite,ROOT/(name+".stl"))
        total_old+=old.volume()
        total_new+=lite.volume()
    print(f"Solid geometry volume reduction: {100*(1-total_new/total_old):.1f}%")
