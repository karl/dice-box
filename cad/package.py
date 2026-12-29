"""Package the selected current CAD meshes for both embedded magnet sizes."""
import os
import sys
from pathlib import Path
from parameters import Dimensions, REVISION, slug, hex_size_suffix, lid_interior_suffix
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))

def package(p=Dimensions(),mesh_dir=None):
    from build import names
    import packagev16 as common
    mesh_dir=Path(mesh_dir or ROOT/f"cad/exports/v{REVISION}").resolve()
    os.chdir(ROOT)
    ends=(p.mouth_z-p.base_magnet_roof,p.half_height-p.lid_stop_depth-p.lid_magnet_roof)
    bounds=tuple((z-p.magnet_thickness-p.magnet_clearance,z) for z in ends)
    pauses=tuple(round(z+.2,1) for z in ends)
    if any(abs(z/.2-round(z/.2))>1e-6 for z in ends):
        raise ValueError("Magnet ceilings must align with 0.2 mm layers")
    old_base,old_lid=common.base_design,common.design
    try:
        common.base_design,common.design=names(p)
        for w in (3,4):
            filename=f"DiceBox_V{REVISION}_{slug(p.d4_orientation)}_{slug(p.outside_pattern)}_{slug(p.top)}{hex_size_suffix(p)}{lid_interior_suffix(p)}_10x{w}x2.3mf"
            common.create(filename,[w,w],mesh_dir=mesh_dir,cavity_bounds=bounds,pause_heights=pauses,cad_version=f"V{REVISION} {p.d4_orientation} / {p.outside_pattern} / {p.top} / {p.lid_interior}")
    finally:
        common.base_design,common.design=old_base,old_lid

