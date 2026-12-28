"""Verify the one-piece or six-piece current fit-test print project."""
from zipfile import ZipFile
from pathlib import Path
import argparse
import xml.etree.ElementTree as ET
import numpy as np
import manifold3d as m
from parameters import Dimensions, REVISION, slug
from fit_test import ROOT, OUT, make_holders, layout
from fit_package import TEMPLATE
from verify import mesh

def verify(p,only_d4=False,output=OUT,destination=None,selected=None):
    holders=make_holders(p,only_d4=only_d4,selected=selected)
    path=destination or ROOT/f"projects/DiceBox_V{REVISION}_{slug(p.d4_orientation)}_{'D4Only' if only_d4 else 'Fit'}.3mf"
    with ZipFile(path) as z, ZipFile(TEMPLATE) as template:
        assert z.testzip() is None
        assert z.read("Metadata/project_settings.config")==template.read("Metadata/project_settings.config")
        assert not any("custom_gcode" in n or n.endswith(".gcode") for n in z.namelist())
        root=ET.fromstring(z.read("3D/3dmodel.model"))
        objects=root.findall(".//{*}resources/{*}object")
        items=root.findall(".//{*}build/{*}item")
        assert len(objects)==len(items)==len(holders)
        for i,(obj,item,h) in enumerate(zip(objects,items,holders),1):
            x=ET.fromstring(z.read(f"3D/Objects/object_{i}.model"))
            v=np.array([[float(a.get(k)) for k in "xyz"] for a in x.findall(".//{*}vertex")],np.float32)
            f=np.array([[int(a.get(k)) for k in ("v1","v2","v3")] for a in x.findall(".//{*}triangle")],np.uint32)
            part=m.Manifold(m.Mesh(v,f))
            stl=mesh(Path(output)/(h.key+".stl"))
            assert part.status()==m.Error.NoError and len(part.decompose())==1
            assert abs(stl.volume()-part.volume())<.02
            tr=np.array([float(a) for a in item.get("transform").split()])
            placed=part.translate(tr[-3:])
            bb=placed.bounding_box()
            assert bb[0]>0 and bb[1]>0 and bb[3]<180 and bb[4]<180 and abs(bb[2])<1e-5
            if h.key=="D4_FlatBase":
                assert abs(h.die.bounding_box().max.Z-(p.fit_target_height-p.d4_flat_drop))<1e-5
            if h.key=="D20":
                assert abs(h.die.bounding_box().max.Z-(p.fit_target_height-p.effective_seat_drops[6]))<1e-5
            print(h.key,"watertight, on plate, calibrated seat verified",flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--d4",choices=["point-down","flat-base"],default=Dimensions().d4_orientation)
    parser.add_argument("--only-d4",action="store_true")
    args=parser.parse_args()
    verify(Dimensions(d4_orientation=args.d4),args.only_d4)
