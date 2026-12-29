"""Verify all 24 generated projects for a chosen hexagon size."""
import argparse
from itertools import product
from parameters import DEFAULT_HEX_SIZE, HEX_SIZE_CHOICES, LID_INTERIOR_KEYS, dimensions_for_hex_size
from verify import verify

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hex-size",choices=HEX_SIZE_CHOICES,default=DEFAULT_HEX_SIZE)
    parser.add_argument("--lid-interior",choices=LID_INTERIOR_KEYS,default="none")
    args=parser.parse_args()
    for d4,outside,top in product(("flat-base","point-down"),("hexagons","none"),("lorean","hexagons","none")):
        verify(dimensions_for_hex_size(args.hex_size,d4_orientation=d4,outside_pattern=outside,top=top,lid_interior=args.lid_interior))
    print(f"All 24 {args.hex_size} print projects passed digital checks.",flush=True)
