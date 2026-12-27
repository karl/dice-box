"""Regression checks for the native exports against the preserved V16 reference."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import tarfile
import numpy as np
import manifold3d as m
from build123d import import_step
ROOT=Path(__file__).resolve().parent.parent
EX=ROOT/"cad/exports"

def mesh(path):
    a=np.fromfile(path,dtype="3f4,(3,3)f4,u2",offset=84)["f1"].reshape(-1,3)
    v,i=np.unique(a,axis=0,return_inverse=True)
    o=m.Manifold(m.Mesh(v,i.reshape(-1,3).astype("uint32")))
    assert o.status()==m.Error.NoError,path
    return o

def compare():
    for n in ("BaseTest","LoreanTest","Base3","Base4","Lorean3","Lorean4"):
        old=mesh(ROOT/("fit-ultra" if n.endswith("Test") else "v16")/(n+".stl"))
        new=mesh(EX/(n+".stl"))
        assert len(new.decompose())==1
        print(n,"old",round(old.volume(),3),"new",round(new.volume(),3),
              "symmetric difference",round((old-new).volume()+(new-old).volume(),4),flush=True)
        if n.endswith("Test"):
            assert abs(new.volume()-old.volume())<4
            # Test the physical seat rather than the total outer-trim volume.
            assert (new-old).volume()<.01
            prev=new.slice(.001)
            worst=0
            for z in np.arange(.2,new.bounding_box()[5],.2):
                curr=new.slice(z)
                worst=max(worst,(curr-prev.offset(.215,quality=32)).area())
                prev=curr
            assert worst<.08,(n,worst)
        elif n.startswith("Base"):
            assert abs(new.volume()-old.volume())/old.volume()<.001
        else:
            assert abs(new.volume()-old.volume())/old.volume()<.02
    for w in (3,4):
        b=mesh(EX/f"Base{w}.stl")
        l=mesh(EX/f"Lorean{w}.stl").rotate((180,0,0)).translate((0,0,32.8))
        assert (b^l).volume()<1e-3
        for n in ("D4","D6","D8","D10","Percentile","D12","D20"):
            d=mesh(EX/(n+".stl"))
            assert (b^d).volume()+(l^d).volume()<1e-3
    # Import the generated STEP archive again; ensure it's native solid geometry.
    path=EX/"Lorean_V16_CAD_STEP.zip"
    with TemporaryDirectory() as tmp:
        # The repo keeps the smaller tar.xz archive; each fresh build also
        # produces a normal ZIP for convenient extraction on other devices.
        if path.exists():
            with ZipFile(path) as z:
                assert z.testzip() is None
                for name in z.namelist():
                    (Path(tmp)/Path(name).name).write_bytes(z.read(name))
        else:
            with tarfile.open(EX/"Lorean_V16_CAD_STEP.tar.xz","r:xz") as t:
                for member in t.getmembers():
                    (Path(tmp)/Path(member.name).name).write_bytes(t.extractfile(member).read())
        for f in sorted(Path(tmp).glob("*.step")):
            name=f.name
            part=import_step(f)
            assert part.is_valid and len(part.solids())==(2 if name=="Assembly4.step" else 1),name
            if name!="Assembly4.step":
                stl=mesh(EX/(f.stem+".stl"))
                assert abs(part.volume-stl.volume())<.5,(name,part.volume,stl.volume())
            print("STEP valid",name,flush=True)
    print("Verified all CAD exports.",flush=True)

if __name__=="__main__":
    compare()
