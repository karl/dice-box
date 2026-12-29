"""Reproduce the original standard-size V33 matrix using byte-identical V32 lids.

The tapered exterior, magnet hardware, lid artwork and all other settings
are unchanged. Use build_matrix.py for a complete from-CAD rebuild instead.
"""
from dataclasses import replace
from itertools import product
from shutil import copyfile
from parameters import StandardHexDimensions as Dimensions, slug
from build import OUT, ROOT, mesh_pair, save, native, seats, names
from package import package

def build():
    prior=ROOT/"cad/exports/v32"
    OUT.mkdir(parents=True,exist_ok=True)
    generated=set()
    for d4,outside in product(("flat-base","point-down"),("hexagons","none")):
        p=Dimensions(d4_orientation=d4,outside_pattern=outside)
        bn,_=names(p)
        for w in (3,4):
            b,_=mesh_pair(p,w)
            save(b,OUT/f"{bn}{w}.stl")
        bp=replace(p,outside_pattern="none",top="none")
        for die,name in zip(seats(bp)[0],p.dice_names):
            dest=OUT/(("D4_"+slug(d4) if name=="D4" else name)+".stl")
            if dest not in generated:
                save(native(die),dest)
                generated.add(dest)
    for outside,top,w in product(("hexagons","none"),("hexagons","lorean","none"),(3,4)):
        _,ln=names(Dimensions(outside_pattern=outside,top=top))
        copyfile(prior/f"{ln}{w}.stl", OUT/f"{ln}{w}.stl")
    for d4,outside,top in product(("flat-base","point-down"),("hexagons","none"),("hexagons","lorean","none")):
        package(Dimensions(d4_orientation=d4,outside_pattern=outside,top=top),OUT)
    print("All 24 V33 projects built.",flush=True)
if __name__=="__main__":build()

