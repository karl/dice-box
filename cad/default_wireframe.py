"""Build the approved V33 RegularHex default (names below).
 
Both plain and Karl MedievalSharp grips, both magnet widths. Reuse the
verified blank meshes and preserve their base, exterior, plate transforms
and magnet pauses. The full CAD build remains available via build.py.
"""
from parameters import Dimensions, lid_interior_suffix
from named_wireframe_study import KEYS, make_default

def generate():
    assert lid_interior_suffix(Dimensions())=="_"+KEYS[0]
    make_default()

if __name__=="__main__":generate()
