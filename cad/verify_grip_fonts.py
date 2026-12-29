"""Verify full V33 Karl grip projects against their source meshes."""
import argparse
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
from grip_engraving import FONTS, P, engrave
from parameters import DEFAULT_GRIP_FONT, DEFAULT_HEX_SIZE, HEX_SIZE_CHOICES, dimensions_for_hex_size, hex_size_suffix, lid_interior_suffix, LID_INTERIOR_KEYS
from build import ROOT, OUT, load
from verify import project_mesh
import packagev16 as common

def verify(p=P,fonts=(DEFAULT_GRIP_FONT,)):
    common.base_design,common.design="Base","Lid"
    for font in fonts:
        key="Karl"+("" if font=="Serif" else font)+hex_size_suffix(p)+lid_interior_suffix(p)
        folder=OUT/"grip-study"/key
        for w in (3,4):
            expected=engrave("Karl",w,font,p)
            filename=f"DiceBox_V33_Grip{key}_10x{w}x2.3mf"
            template=ROOT/"projects"/f"DiceBox_V33_FlatBase_Hexagons_Hexagons{hex_size_suffix(p)}{lid_interior_suffix(p)}_10x{w}x2.3mf"
            with ZipFile(ROOT/"projects"/filename) as z, ZipFile(template) as ref:
                assert z.testzip() is None
                for k in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
                    assert z.read(k)==ref.read(k)
                root=ET.fromstring(z.read("3D/3dmodel.model"))
                items=root.findall(".//{*}build/{*}item")
                assert len(items)==2
                for i,name in enumerate(("Base","Lid")):
                    stl=load(folder/f"{name}{w}.stl")
                    assert stl.status().name=="NoError" and len(stl.decompose())==1
                    a,b=expected[i],stl
                    assert (a-b).volume()+(b-a).volume()<.005
                    v,part=project_mesh(z,i)
                    ev,ef,half=common.geom_for(name,w,False,mesh_dir=folder)
                    # Verify exact source connectivity and serialized
                    # coordinates before the float32 manifold rotation.
                    assert np.allclose(v,ev,atol=1e-7,rtol=0)
                    obj=ET.fromstring(z.read(f"3D/Objects/object_{i+2}.model"))
                    f=np.array([[int(t.get(k)) for k in ("v1","v2","v3")]
                                for t in obj.findall(".//{*}triangle")])
                    np.testing.assert_array_equal(f,ef)
                    assert part.status().name=="NoError"
                    # Rotating float32 vertices and recomputing manifold
                    # volume may add a few hundredths of a cubic mm.
                    assert abs(part.volume()-stl.volume())<.02
                    tr=np.array([float(x) for x in items[i].get("transform").split()])
                    placed=v@tr[:9].reshape(3,3)+tr[9:]
                    placed[:,0]-=216*i
                    assert placed[:,:2].min()>0 and placed[:,:2].max()<180
                    assert abs(placed[:,2].min())<1e-5
            print(filename,"geometry, archive, plate, original magnet pause checks passed",flush=True)
    print(f"All {2*len(fonts)} selected full grip projects verified.",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hex-size",choices=HEX_SIZE_CHOICES,default=DEFAULT_HEX_SIZE)
    parser.add_argument("--lid-interior",choices=LID_INTERIOR_KEYS,default=None)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument("--font",choices=tuple(FONTS),default=DEFAULT_GRIP_FONT)
    modes.add_argument("--all-fonts",action="store_true",help="verify all five previously generated fonts")
    args=parser.parse_args()
    verify(dimensions_for_hex_size(args.hex_size,**({} if args.lid_interior is None else {"lid_interior":args.lid_interior})),tuple(FONTS) if args.all_fonts else (args.font,))

