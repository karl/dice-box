"""Independent fit-test holders with the same pocket tools as the full case.

V17 uses six holders and a common bed datum. V16 remains reproducible.
"""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from build123d import Pos, export_step, export_stl
from parameters import Dimensions, V16, V17, V18, V19, V20, V21, V22
from dice import make_seats, flare_seat
from geometry import box, solid, volume
from model import fit_mask

ROOT = Path(__file__).resolve().parent.parent
LEGACY_OUT = ROOT / "cad/exports/fit-separate"
OUT = ROOT / "cad/exports/v23/fit-separate"
V22_OUT = ROOT / "cad/exports/v22/fit-separate"
V21_OUT = ROOT / "cad/exports/v21/fit-separate"
V20_OUT = ROOT / "cad/exports/v20/fit-separate"
V19_OUT = ROOT / "cad/exports/v19/fit-separate"
V18_OUT = ROOT / "cad/exports/v18/fit-separate"
V17_OUT = ROOT / "cad/exports/v17/fit-separate"

@dataclass
class Holder:
    key: str
    name: str
    shape: object
    die: object


def make_holders(p, dice=None, tools=None):
    if dice is None or tools is None:
        dice, tools = make_seats(p)
    specs = [
        (0, "D4_Relief", "D4 - point and edge relief", False),
        (0, "D4_Plain", "D4 - no point or edge relief", True),
        (1, "D6", "D6", False),
        (2, "D8", "D8", False),
        (3, "D10", "D10 / percentile", False),
        (5, "D12", "D12", False),
        (6, "D20", "D20", False),
    ]
    if p.revision>=17:
        specs=[specs[1] if p.plain_d4 else specs[0]]+specs[2:]
    out = []
    for i,key,name,plain in specs:
        left,right,z=p.test_ranges[0 if i<3 else 1]
        if p.fit_floor is not None:
            z=p.fit_floor
        # Independent holders no longer need the archived group boundaries.
        # With rotated points, those could clip the D20 test holder at the end.
        blank=(box(60,60,z,p.mouth_z,p.dice_centres[i]) if p.revision>=18
               else box(right-left,30.6,z,p.mouth_z,(left+right)/2))
        mask,_=fit_mask(p,tools[i],blank,z)
        tool=flare_seat(p,dice[i],"D4 plain") if plain and not p.plain_d4 else tools[i]
        shape=solid(blank.intersect(mask).cut(tool),name)
        bb=shape.bounding_box()
        transform=Pos(-(bb.min.X+bb.max.X)/2,-(bb.min.Y+bb.max.Y)/2,-z)
        shape=transform*shape
        die=transform*dice[i]
        assert shape.is_valid and abs(shape.bounding_box().min.Z)<1e-6
        assert volume(shape.intersect(die))<1e-5,name
        assert abs(shape.bounding_box().max.Z-(p.mouth_z-z))<1e-5
        shape.label=name
        out.append(Holder(key,name,shape,die))
    # If the two comparison pockets differ, it should be only by material
    # restored inside the relief cut-outs, not by alterations to the outside.
    if p.revision==16:
        relief,plain=out[:2]
        delta=volume(relief.shape.cut(plain.shape))
        assert delta<1e-4,delta
        assert plain.shape.volume>relief.shape.volume
    return out


def layout(holders,gap=7):
    """Centred two-row layout, with a 7 mm bounding-box gap."""
    out=[]
    split=(len(holders)+1)//2
    rows=(holders[:split],holders[split:])
    heights=[max(h.shape.bounding_box().size.Y for h in row) for row in rows]
    total_y=sum(heights)+gap
    y=total_y/2
    for row,height in zip(rows,heights):
        widths=[h.shape.bounding_box().size.X for h in row]
        x=-(sum(widths)+gap*(len(row)-1))/2
        for h,w in zip(row,widths):
            transform=Pos(x+w/2,y-height/2,0)
            out.append(Holder(h.key,h.name,transform*h.shape,transform*h.die))
            x+=w+gap
        y-=height+gap
    return out


def export_holders(p=Dimensions(),output=OUT,dice=None,tools=None):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    holders=make_holders(p,dice,tools)
    with TemporaryDirectory() as tmp:
        with ZipFile(output/(f"Lorean_V{p.revision}_Fit_STEP.zip" if p.revision>=17 else "Lorean_V16_Fit_Separate_STEP.zip"),"w",ZIP_DEFLATED,compresslevel=6) as z:
            for h in holders:
                path=output/(h.key+".stl")
                assert export_stl(h.shape,path,tolerance=.005,angular_tolerance=.1)
                step=Path(tmp)/(h.key+".step")
                assert export_step(h.shape,step)
                z.write(step,step.name)
                print(h.key,f"{h.shape.volume:.2f} mm³",flush=True)
    return holders


if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("--legacy-v16",action="store_true")
    ap.add_argument("--legacy-v17",action="store_true")
    ap.add_argument("--legacy-v18",action="store_true")
    ap.add_argument("--legacy-v19",action="store_true")
    ap.add_argument("--legacy-v20",action="store_true")
    ap.add_argument("--legacy-v21",action="store_true")
    ap.add_argument("--legacy-v22",action="store_true")
    args=ap.parse_args()
    p=V16 if args.legacy_v16 else V17 if args.legacy_v17 else V18 if args.legacy_v18 else V19 if args.legacy_v19 else V20 if args.legacy_v20 else V21 if args.legacy_v21 else V22 if args.legacy_v22 else Dimensions()
    output=LEGACY_OUT if args.legacy_v16 else V17_OUT if args.legacy_v17 else V18_OUT if args.legacy_v18 else V19_OUT if args.legacy_v19 else V20_OUT if args.legacy_v20 else V21_OUT if args.legacy_v21 else V22_OUT if args.legacy_v22 else OUT
    holders=export_holders(p,output)
    from fit_package import package
    package(output,holders=holders,p=p)

