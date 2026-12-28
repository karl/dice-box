"""Three V29 experimental exterior comparisons. V28 stays the default."""
import argparse,sys,os,shutil
from bevel_layout import BevelStudy
from parameters import slug
from build import ROOT,names,mesh_pair,save
from verify import verify

OUT=ROOT/"cad/exports/bevel-study"
STUDIES={
    "AlignedStandard":BevelStudy(),
    "AlignedFine":BevelStudy(long_columns=44,end_columns=8,corner=1.75,texture_width=.8,texture_cell=4.),
    "Framed":BevelStudy(study_style="framed"),
}

def build(key,p,out=OUT,revision="29"):
    import packagev16 as common
    folder=out/key;folder.mkdir(parents=True,exist_ok=True)
    base,lid=names(p)
    for w in (3,4):
        b,l=mesh_pair(p,w)
        save(b,folder/(base+str(w)+".stl"))
        save(l,folder/(lid+str(w)+".stl"))
    for n in p.dice_names:
        fn=("D4_"+slug(p.d4_orientation) if n=="D4" else n)+".stl"
        shutil.copyfile(ROOT/"cad/exports/v28"/fn,folder/fn)
    old=common.base_design,common.design
    try:
        common.base_design,common.design=base,lid
        os.chdir(ROOT)
        for w in (3,4):
            fn=f"DiceBox_V{revision}_{key}_FlatBase_Hexagons_Hexagons_10x{w}x2.3mf"
            common.create(fn,[w,w],mesh_dir=folder,cavity_bounds=((13.4,15.6),(10.6,12.8)),
                          pause_heights=(15.8,13.0),cad_version=f"V{revision} study {key} / sloped D4")
    finally:common.base_design,common.design=old

if __name__=="__main__":
    sys.path.insert(0,str(ROOT))
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant",choices=STUDIES)
    ap.add_argument("--verify-only",action="store_true")
    args=ap.parse_args()
    for key,p in STUDIES.items():
        if args.variant and args.variant!=key:continue
        print(key,p.corner,p.long_pitch,p.end_pitch,flush=True)
        if not args.verify_only:build(key,p)
        verify(p,mesh_dir=OUT/key,project_prefix=f"DiceBox_V29_{key}")
