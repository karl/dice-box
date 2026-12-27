"""Generate native STEP, STL and optional 3MF projects from the editable design."""
import argparse
from dataclasses import replace
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from tempfile import TemporaryDirectory
import tarfile
import shutil
from parameters import V16, V17, V18, V19, V20, V21, V22

import numpy as np
from build123d import export_step, export_stl, import_step, Compound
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

def build(p=Dimensions(),output=None,engrave=True,skip_fit=False,reuse_v16_lid=False,reuse_v21_lid=False):
    output=Path(output or (ROOT/f"cad/exports/v{p.revision}" if p.revision>=17 else ROOT/"cad/exports"))
    if p.revision>=17:
        return build_calibrated(p,output,engrave,skip_fit,reuse_v16_lid,reuse_v21_lid)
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
    if not skip_fit:
        export_holders(p, output/"fit-separate", dice, tools)
    print("Export complete",flush=True)

def build_calibrated(p,output,engrave=True,skip_fit=False,reuse_v16_lid=False,reuse_v21_lid=False):
    """Export calibrated revision with fresh bases. Reuse the unchanged native default lid."""
    output.mkdir(parents=True,exist_ok=True)
    dice,tools=make_seats(p)
    print("Generated calibrated dice and seats",flush=True)
    # Explicit opt-in: use only if the lid dimensions and artwork are unchanged.
    if reuse_v16_lid and p.revision>=21:
        raise ValueError("The compact V21 needs a newly generated lid")
    if reuse_v21_lid and (not engrave or reuse_v16_lid or replace(p,revision=21,dice_centres=V21.dice_centres)!=V21):
        raise ValueError("V21 lid reuse requires identical dimensions and artwork")
    reuse=(reuse_v16_lid or reuse_v21_lid) and engrave
    art=engraving_tools(p) if engrave and not reuse else None
    with TemporaryDirectory() as tmp:
        step_dir=Path(tmp)
        for w in (3,4):
            b=make_base(p,tools,w)
            name="Lorean"+str(w)
            if reuse_v21_lid:
                with ZipFile(ROOT/"cad/exports/v21/Lorean_V21_CAD_STEP.zip") as ar:
                    path=step_dir/(name+".step")
                    path.write_bytes(ar.read(name+".step"))
                l=import_step(path)
                shutil.copyfile(ROOT/"cad/exports/v21"/(name+".stl"),output/(name+".stl"))
            elif reuse:
                with tarfile.open(ROOT/"cad/exports/Lorean_V16_CAD_STEP.tar.xz") as ar:
                    path=step_dir/(name+".step")
                    path.write_bytes(ar.extractfile(name+".step").read())
                l=import_step(path)
                shutil.copyfile(ROOT/"cad/exports"/(name+".stl"),output/(name+".stl"))
            else:
                l=make_lid(p,w,engrave,art)
                export_shape(l,name,output,step_dir)
            check_pair(p,b,l,dice)
            from model import magnet_tools
            for part,is_lid in [(b,False),(l,True)]:
                for m in magnet_tools(p,w,is_lid):
                    assert volume(part.intersect(m))<1e-6
            export_shape(b,"Base"+str(w),output,step_dir)
        # Updated bases in the archive; the default V16 lid STEP remains in
        # the V16 native archive. Include custom lids if generated anew.
        if p.revision>=23:
            # Textured B-reps contain thousands of small planar faces. XZ
            # compresses repetitive STEP entity tables far better than ZIP.
            with tarfile.open(output/f"Lorean_V{p.revision}_CAD_STEP.tar.xz","w:xz",preset=9) as archive:
                for f in sorted(step_dir.glob("*.step")):
                    archive.add(f,arcname=f.name)
        else:
            with ZipFile(output/f"Lorean_V{p.revision}_CAD_STEP.zip","w",ZIP_DEFLATED,compresslevel=6) as z:
                for f in sorted(step_dir.glob("*.step")):
                    if not reuse or f.stem.startswith("Base"):
                        z.write(f,f.name)
        for d,n in zip(dice,p.dice_names):
            assert export_stl(d,output/(n+".stl"),tolerance=.005)
    if not skip_fit:
        from fit_test import export_holders
        export_holders(p,output/"fit-separate",dice,tools)
    print(f"V{p.revision} calibrated exports complete",flush=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",type=Path)
    ap.add_argument("--legacy-v16",action="store_true")
    ap.add_argument("--legacy-v17",action="store_true")
    ap.add_argument("--legacy-v18",action="store_true")
    ap.add_argument("--legacy-v19",action="store_true")
    ap.add_argument("--legacy-v20",action="store_true")
    ap.add_argument("--legacy-v21",action="store_true")
    ap.add_argument("--legacy-v22",action="store_true")
    ap.add_argument("--reuse-v21-lid",action="store_true",help="reuse the identical compact V21 lid")
    ap.add_argument("--reuse-v16-lid",action="store_true",help="reuse archived lid ONLY if lid geometry/artwork are unchanged")
    ap.add_argument("--skip-fit",action="store_true",help="reuse an already exported fit test")
    ap.add_argument("--plain-lid",action="store_true",help="skip the Copper Crown engravings")
    args=ap.parse_args()
    build(V16 if args.legacy_v16 else V17 if args.legacy_v17 else V18 if args.legacy_v18 else V19 if args.legacy_v19 else V20 if args.legacy_v20 else V21 if args.legacy_v21 else V22 if args.legacy_v22 else Dimensions(),output=args.output,engrave=not args.plain_lid,skip_fit=args.skip_fit,reuse_v16_lid=args.reuse_v16_lid,reuse_v21_lid=args.reuse_v21_lid)

