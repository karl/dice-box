"""Reuse the tracked Bambu profile/template, replacing every geometry mesh."""
import argparse
import os
import sys
from pathlib import Path
from parameters import Dimensions, V16, V17, V18, V19, V20, V21, V22

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))

def package(p=Dimensions(),mesh_dir=None):
    mesh_dir=Path(mesh_dir or (ROOT/f"cad/exports/v{p.revision}" if p.revision>=17 else ROOT/"cad/exports"))
    version=f"V{p.revision}"
    os.chdir(ROOT)
    from packagev16 import create
    ends=(p.mouth_z-p.base_magnet_roof,p.half_height-p.lid_stop_depth-p.lid_magnet_roof)
    bounds=tuple((z-p.magnet_thickness-p.magnet_clearance,z) for z in ends)
    pauses=tuple(round(z+.2,1) for z in ends)
    if any(abs(z/0.2-round(z/0.2))>1e-6 for z in ends):
        raise ValueError("Magnet cavity ceilings must align to 0.2 mm layers for this profile")
    for w in (3,4):
        create(f"Lorean_{version}_CAD_10x{w}x2.3mf",[w,w],mesh_dir=mesh_dir,
               cavity_bounds=bounds,pause_heights=pauses,cad_version=version)
    if p.revision==16:
        create("Lorean_V16_CAD_Fit_Ultra.3mf",[3,4],test=True,lite=True,ultra=True,mesh_dir=mesh_dir)
    from fit_package import package as package_fit
    package_fit(mesh_dir/"fit-separate", p=p)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--mesh-dir",type=Path)
    ap.add_argument("--legacy-v16",action="store_true")
    ap.add_argument("--legacy-v17",action="store_true")
    ap.add_argument("--legacy-v18",action="store_true")
    ap.add_argument("--legacy-v19",action="store_true")
    ap.add_argument("--legacy-v20",action="store_true")
    ap.add_argument("--legacy-v21",action="store_true")
    ap.add_argument("--legacy-v22",action="store_true")
    args=ap.parse_args()
    package(V16 if args.legacy_v16 else V17 if args.legacy_v17 else V18 if args.legacy_v18 else V19 if args.legacy_v19 else V20 if args.legacy_v20 else V21 if args.legacy_v21 else V22 if args.legacy_v22 else Dimensions(),mesh_dir=args.mesh_dir.resolve() if args.mesh_dir else None)

