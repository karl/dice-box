"""Validate the calibrated native case, print archives and unchanged lid."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
from build123d import import_step, Pos
from parameters import Dimensions, V16
from dice import make_dice
from verify import mesh
from geometry import volume
from model import make_seats, make_base, magnet_tools

ROOT=Path(__file__).resolve().parent.parent
EX=ROOT/"cad/exports/v17"
p=Dimensions()

def verify():
    old,new=make_dice(V16),make_dice(p)
    for n,a,b,reduce,drop in zip(p.dice_names,old,new,p.width_reductions,p.seat_drops):
        span=lambda pts: max(np.ptp(pts[:,0]),np.ptp(pts[:,1]))
        assert abs(span(a)-span(b)-reduce)<1e-5,n
        assert abs(b[:,2].max()-(p.die_top-drop))<1e-5,n
        assert b[:,2].min()-p.fit_floor>=1.,n
        print(n,"width reduction",round(span(a)-span(b),3),"seat drop",drop,flush=True)
    # Reconstruct the actual CAD tools once, check magnet cavities and base
    # validity directly. The original assembly lid remains byte-for-byte unchanged.
    dice,tools=make_seats(p)
    with ZipFile(EX/"Lorean_V17_CAD_STEP.zip") as steps, TemporaryDirectory() as tmp:
        assert steps.testzip() is None
        for w in (3,4):
            base=make_base(p,tools,w)
            oldbase=mesh(ROOT/"cad/exports"/f"Base{w}.stl")
            b=mesh(EX/f"Base{w}.stl")
            assert len(b.decompose())==1 and (b-oldbase).volume()>0.
            assert abs(base.volume-b.volume())<.5
            assert (b.bounding_box()==oldbase.bounding_box())
            lid_path=f"Lorean{w}.stl"
            assert (EX/lid_path).read_bytes()==(ROOT/"cad/exports"/lid_path).read_bytes()
            l=mesh(EX/lid_path).rotate((180,0,0)).translate((0,0,2*p.half_height))
            assert (b^l).volume()<1e-3
            for n,d,drop in zip(p.dice_names,dice,p.seat_drops):
                assert volume(base.intersect(d))<1e-4,n
                dm=mesh(EX/(n+".stl"))
                assert (b^dm).volume()+(l^dm).volume()<1e-3
                if drop:
                    # Corrected depth accommodates the previously observed
                    # height error without putting the representative die in the lid.
                    assert (l^dm.translate((0,0,drop))).volume()<1e-3
            for tool in magnet_tools(p,w,False):
                assert volume(base.intersect(tool))<1e-6
            path=Path(tmp)/(f"Base{w}.step")
            path.write_bytes(steps.read(path.name))
            native=import_step(path)
            assert native.is_valid and len(native.solids())==1
            assert abs(native.volume-base.volume)<.001
            with ZipFile(ROOT/"projects"/f"Lorean_V17_CAD_10x{w}x2.3mf") as z, \
                 ZipFile(ROOT/"projects"/f"Lorean_V16_CAD_10x{w}x2.3mf") as prev:
                assert z.testzip() is None
                for filename in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml","3D/Objects/object_3.model"):
                    assert z.read(filename)==prev.read(filename),filename
                pauses=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
                assert [x.get("top_z") for x in pauses.findall("plate/layer")]==["17.4","14.6"]
                assert z.read("3D/Objects/object_2.model")!=prev.read("3D/Objects/object_2.model")
            print(f"Verified {w} mm magnet version",flush=True)
    print("V17 geometry and pause checks passed.",flush=True)

if __name__=="__main__":
    verify()
