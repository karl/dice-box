"""Build the experimental V27 square-corner full-hexagon design.

V26 remains the current default. Reproduce this isolated study with
python cad/square_study.py (or --verify-only).
"""
from dataclasses import replace
from pathlib import Path
import argparse,sys,os,shutil
from parameters import LegacyDimensions as Dimensions,slug
from build import ROOT,names,mesh_pair,save
from verify import verify

OUT=ROOT/"cad/exports/square-study"
PREFIX="DiceBox_V27_SquareStudy"

def study_parameters(top="hexagons"):
    return replace(Dimensions(),corner=0.,top=top,compact_corners=True,seam_corner_relief=.26,
                   d4_flat_clearance=.4,d4_flat_tilt=False)

def build(p):
    sys.path.insert(0,str(ROOT))
    import packagev16 as common
    OUT.mkdir(parents=True,exist_ok=True)
    base,lid=names(p)
    for w in (3,4):
        b,l=mesh_pair(p,w)
        save(b,OUT/(base+str(w)+".stl"))
        save(l,OUT/(lid+str(w)+".stl"))
    for n in p.dice_names:
        fn=("D4_"+slug(p.d4_orientation) if n=="D4" else n)+".stl"
        shutil.copyfile(ROOT/"cad/exports/v26"/fn,OUT/fn)
    old=common.base_design,common.design
    try:
        common.base_design,common.design=base,lid
        os.chdir(ROOT)
        for w in (3,4):
            fn=f"{PREFIX}_{slug(p.d4_orientation)}_Hexagons_{slug(p.top)}_10x{w}x2.3mf"
            common.create(fn,[w,w],mesh_dir=OUT,
                          cavity_bounds=((13.4,15.6),(10.6,12.8)),
                          pause_heights=(15.8,13.0),
                          cad_version="V27 square-corner study / flat-base D4")
    finally:
        common.base_design,common.design=old

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify-only",action="store_true")
    args=ap.parse_args()
    p=study_parameters()
    if not args.verify_only:build(p)
    verify(p,mesh_dir=OUT,project_prefix=PREFIX)
