"""Unconnected V16 fit-test holders: one D10, two point-down D4 variants.

The original case and grouped test remain available. This test uses exactly
the same six default seat tools; the alternate D4 removes point/ridge relief
only, preserving its mouth flare and the original exterior mask.
"""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

from build123d import Pos, export_step, export_stl
from parameters import Dimensions
from dice import make_seats, flare_seat
from geometry import box, solid, volume
from model import fit_mask

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "cad/exports/fit-separate"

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
    out = []
    for i,key,name,plain in specs:
        left,right,z=p.test_ranges[0 if i<3 else 1]
        blank=box(right-left,30.6,z,p.mouth_z,(left+right)/2)
        mask,_=fit_mask(p,tools[i],blank,z)
        tool=flare_seat(p,dice[i],"D4 plain") if plain else tools[i]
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
    relief,plain=out[:2]
    delta=volume(relief.shape.cut(plain.shape))
    assert delta<1e-4,delta
    assert plain.shape.volume>relief.shape.volume
    return out


def layout(holders,gap=7):
    """Centred two-row layout, with a 7 mm bounding-box gap."""
    out=[]
    rows=(holders[:4],holders[4:])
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
        with ZipFile(output/"Lorean_V16_Fit_Separate_STEP.zip","w",ZIP_DEFLATED,compresslevel=6) as z:
            for h in holders:
                path=output/(h.key+".stl")
                assert export_stl(h.shape,path,tolerance=.005,angular_tolerance=.1)
                step=Path(tmp)/(h.key+".step")
                assert export_step(h.shape,step)
                z.write(step,step.name)
                print(h.key,f"{h.shape.volume:.2f} mm³",flush=True)
    return holders


if __name__=="__main__":
    holders=export_holders()
    from fit_package import package
    package(holders=holders)
