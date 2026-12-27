"""Generate native STEP, STL and optional 3MF projects from the editable design."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import TemporaryDirectory
import tarfile

import numpy as np
from build123d import export_step, export_stl, Compound
from model import (Dimensions, make_seats, make_base, make_lid, make_fit_group,
                   engraving_tools, check_pair, assembled_lid)
from geometry import volume, box

ROOT = Path(__file__).resolve().parent.parent

def export_shape(shape,name,stl_dir,step_dir):
    shape.label=name
    assert shape.is_valid and len(shape.solids())==1
    assert export_step(shape,step_dir/(name+".step"))
    assert export_stl(shape,stl_dir/(name+".stl"),tolerance=.005,angular_tolerance=.1)
    print(name, f"{shape.volume:.2f} mm³", shape.bounding_box(),flush=True)

def build(p=Dimensions(),output=ROOT/"cad/exports",engrave=True):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    dice,tools=make_seats(p)
    print("Generated seven dice and cavity solids",flush=True)
    art=engraving_tools(p) if engrave else None
    with TemporaryDirectory() as tmp:
        step_dir=Path(tmp)
        for i,n in enumerate(("BaseTest","LoreanTest")):
            g=make_fit_group(p,tools,i)
            left,right,z=p.test_ranges[i]
            from build123d import Pos
            # Seat checks in the local test coordinate system.
            for d in (dice[:3] if i==0 else dice[3:]):
                assert volume(g.intersect(Pos(-(left+right)/2,0,-z)*d))<1e-4
            export_shape(g,n,output,step_dir)
        for w in (3,4):
            b=make_base(p,tools,w)
            l=make_lid(p,w,engrave,art)
            assembled=check_pair(p,b,l,dice)
            # Each cavity is fully inside the finished part, rather than
            # intersecting the side or the pocket. The magnet roof is preserved.
            from model import magnet_tools
            for part,is_lid in [(b,False),(l,True)]:
                for m in magnet_tools(p,w,is_lid):
                    assert volume(part.intersect(m))<1e-6
            export_shape(b,"Base"+str(w),output,step_dir)
            export_shape(l,"Lorean"+str(w),output,step_dir)
            if w==4:
                b.label="Base, 10x4x2"
                assembled.label="Lid, assembled"
                assert export_step(Compound(children=[b,assembled]),step_dir/"Assembly4.step")
        for d,n in zip(dice,p.dice_names):
            d.label=n
            assert export_stl(d,output/(n+".stl"),tolerance=.005)
        with ZipFile(output/"Lorean_V16_CAD_STEP.zip","w",ZIP_DEFLATED,compresslevel=6) as z:
            for f in sorted(step_dir.glob("*.step")):
                z.write(f,f.name)
        # Smaller archive for repository sync; ZIP remains convenient for download.
        with tarfile.open(output/"Lorean_V16_CAD_STEP.tar.xz","w:xz",preset=6) as archive:
            for name in ("Base3", "Base4", "BaseTest", "LoreanTest", "Lorean3", "Lorean4", "Assembly4"):
                archive.add(step_dir/(name+".step"),arcname=name+".step")
    from fit_test import export_holders
    export_holders(p, output/"fit-separate", dice, tools)
    print("Export complete",flush=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path,default=ROOT/"cad/exports")
    ap.add_argument("--plain-lid",action="store_true",help="skip the Copper Crown engravings")
    args=ap.parse_args()
    build(output=args.output,engrave=not args.plain_lid)
