"""Reuse the tracked Bambu profile/template, replacing every geometry mesh."""
import argparse
import os
import sys
from pathlib import Path
from parameters import Dimensions

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))

def package(p=Dimensions(),mesh_dir=ROOT/"cad/exports"):
    os.chdir(ROOT)
    from packagev16 import create
    ends=(p.mouth_z-p.base_magnet_roof,p.half_height-p.lid_stop_depth-p.lid_magnet_roof)
    bounds=tuple((z-p.magnet_thickness-p.magnet_clearance,z) for z in ends)
    pauses=tuple(round(z+.2,1) for z in ends)
    if any(abs(z/0.2-round(z/0.2))>1e-6 for z in ends):
        raise ValueError("Magnet cavity ceilings must align to 0.2 mm layers for this profile")
    for w in (3,4):
        create(f"Lorean_V16_CAD_10x{w}x2.3mf",[w,w],mesh_dir=mesh_dir,
               cavity_bounds=bounds,pause_heights=pauses)
    create("Lorean_V16_CAD_Fit_Ultra.3mf",[3,4],test=True,lite=True,ultra=True,mesh_dir=mesh_dir)
    from fit_package import package as package_fit
    package_fit(mesh_dir/"fit-separate", p=p)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--mesh-dir",type=Path,default=ROOT/"cad/exports")
    args=ap.parse_args()
    package(mesh_dir=args.mesh_dir.resolve())
