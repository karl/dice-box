"""Independent fit-test holders with the same pocket tools as the full case.

V17 uses six holders and a common bed datum. V16 remains reproducible.
"""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from build123d import Pos, export_step, export_stl
from parameters import Dimensions, REVISION, slug
from dice import make_seats
from geometry import box, solid, volume
from model import fit_mask

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / f"cad/exports/v{REVISION}/fit-separate"

@dataclass
class Holder:
    key: str
    name: str
    shape: object
    die: object


def make_holders(p, dice=None, tools=None, only_d4=False, selected=None):
    if dice is None or tools is None:
        dice, tools = make_seats(p)
    d4_name=("D4 - sloped flat face" if p.d4_flat_tilt else "D4 - level flat face") if p.d4_orientation=="flat-base" else "D4 - point down"
    specs=[(0,"D4_"+slug(p.d4_orientation),d4_name),
           (1,"D6","D6"),(2,"D8","D8"),(3,"D10","D10 / percentile"),
           (5,"D12","D12"),(6,"D20","D20")]
    out=[]
    for i,key,name in specs[:1] if only_d4 else specs:
        if selected is not None and i not in selected:continue
        z=p.fit_floor
        blank=box(60,60,z,p.mouth_z,p.dice_centres[i])
        mask,_=fit_mask(p,tools[i],blank,z)
        shape=solid(blank.intersect(mask).cut(tools[i]),name)
        bb=shape.bounding_box()
        transform=Pos(-(bb.min.X+bb.max.X)/2,-(bb.min.Y+bb.max.Y)/2,-z)
        shape=transform*shape
        die=transform*dice[i]
        assert shape.is_valid and abs(shape.bounding_box().min.Z)<1e-6
        assert volume(shape.intersect(die))<1e-5,name
        assert abs(shape.bounding_box().max.Z-(p.mouth_z-z))<1e-5
        shape.label=name
        out.append(Holder(key,name,shape,die))
    return out

def layout(holders,gap=7):
    """Centred two-row layout, with a 7 mm bounding-box gap."""
    out=[]
    split=(len(holders)+1)//2
    rows=[r for r in (holders[:split],holders[split:]) if r]
    heights=[max(h.shape.bounding_box().size.Y for h in row) for row in rows]
    total_y=sum(heights)+gap*(len(rows)-1)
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


def export_holders(p=Dimensions(),output=OUT,dice=None,tools=None,only_d4=False,selected=None,suffix=None):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    holders=make_holders(p,dice,tools,only_d4,selected)
    with TemporaryDirectory() as tmp:
        with ZipFile(output/(f"V{REVISION}_{slug(p.d4_orientation)}_{suffix or ('D4Only' if only_d4 else 'Fit')}_STEP.zip"),"w",ZIP_DEFLATED,compresslevel=6) as z:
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
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--d4",choices=["point-down","flat-base"],default=Dimensions().d4_orientation)
    parser.add_argument("--only-d4",action="store_true",help="print one D4 holder only")
    args=parser.parse_args()
    p=Dimensions(d4_orientation=args.d4)
    holders=export_holders(p,only_d4=args.only_d4)
    from fit_package import package
    package(OUT,holders=holders,p=p)
