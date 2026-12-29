"""Verify the V33 base changes are entirely inside the two raised pockets."""
from itertools import product
import manifold3d as m
from build import OUT,load

def verify():
    old=OUT.parent/"v32"
    # Pocket zones exclude the exterior and magnet positions.
    mask=(m.Manifold.cube((23,29,16.5)).translate((-82,-14.5,0))
          +m.Manifold.cube((28,29,16.5)).translate((53,-14.5,0)))
    for ori,outside,w in product(("FlatBase","PointDown"),("Hexagons","None"),(3,4)):
        name=f"Base_{ori}_{outside}{w}.stl"
        a,b=load(old/name),load(OUT/name)
        delta=(a-b)+(b-a)
        assert delta.volume()>1.
        assert (delta-mask).volume()<.01
        print(name,"changed inside pocket zones only",round(delta.volume(),3),"mm³")
    # This is an archived check of the original standard-size V33 revision.
    # Larger-pattern lids were developed later and intentionally differ.
    lids=list(old.glob("Lid_*.stl"))
    assert lids
    for p in lids:
        assert p.read_bytes()==(OUT/p.name).read_bytes()
    print("All original standard-size lid meshes byte-identical.")

if __name__=="__main__":verify()

