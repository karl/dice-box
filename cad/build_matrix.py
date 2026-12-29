"""Regenerate all 24 current full-case 3MFs and their shared STL meshes."""
from dataclasses import replace
from itertools import product
from parameters import DEFAULT_HEX_SIZE, HEX_SIZE_CHOICES, LID_INTERIOR_KEYS, dimensions_for_hex_size, slug
import argparse
from build import OUT, names, mesh_pair, save, native, seats
from package import package

def build_all(hex_size=DEFAULT_HEX_SIZE,lid_interior="none"):
    # The D4 changes only the base; the top design changes only the lid.
    # Reuse components generated during this invocation, never stale files.
    defaults=dimensions_for_hex_size(hex_size,lid_interior=lid_interior)
    generated=set()
    for d4,outside,top in product(
            (defaults.d4_orientation,*[x for x in ("flat-base","point-down") if x!=defaults.d4_orientation]),
            ("hexagons","none"),(defaults.top,*[x for x in ("lorean","hexagons","none") if x!=defaults.top])):
        p=replace(defaults,d4_orientation=d4,outside_pattern=outside,top=top)
        bn,ln=names(p)
        for w in (3,4):
            paths=(OUT/f"{bn}{w}.stl",OUT/f"{ln}{w}.stl")
            if not all(path in generated for path in paths):
                for mesh,path in zip(mesh_pair(p,w),paths):
                    if path not in generated:
                        save(mesh,path)
                        generated.add(path)
        bp=replace(p,outside_pattern="none",top="none")
        for die,name in zip(seats(bp)[0],p.dice_names):
            path=OUT/(("D4_"+slug(d4) if name=="D4" else name)+".stl")
            if path not in generated:
                save(native(die),path)
                generated.add(path)
        package(p,OUT)
    print(f"Built all 24 {hex_size} projects.",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hex-size",choices=HEX_SIZE_CHOICES,default=DEFAULT_HEX_SIZE)
    parser.add_argument("--lid-interior",choices=LID_INTERIOR_KEYS,default="none")
    args=parser.parse_args()
    build_all(args.hex_size,args.lid_interior)

