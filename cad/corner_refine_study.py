"""V31: balanced diagonal mapping and pitch-locked local relief."""
import argparse,sys
from corner_refine import STUDIES
from bevel_study import build
from build import ROOT
from verify import verify

OUT=ROOT/"cad/exports/corner-refine"
if __name__=="__main__":
    sys.path.insert(0,str(ROOT))
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--variant",choices=STUDIES)
    ap.add_argument("--verify-only",action="store_true")
    args=ap.parse_args()
    for key,p in STUDIES.items():
        if args.variant and key!=args.variant:continue
        print(key,p.roof_pitch,p.roof_corner,flush=True)
        if not args.verify_only:build(key,p,out=OUT,revision="31")
        verify(p,mesh_dir=OUT/key,project_prefix=f"DiceBox_V31_{key}")
