"""Verify every current design combination, using both magnet hardware presets."""
from itertools import product
from parameters import Dimensions
from verify import verify

if __name__=="__main__":
    for d4,outside,top in product(("point-down","flat-base"),("none","hexagons"),("none","hexagons","lorean")):
        verify(Dimensions(d4_orientation=d4,outside_pattern=outside,top=top))
    print("All 24 print projects passed digital checks.",flush=True)
