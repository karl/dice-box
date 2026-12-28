"""Optional V32 split-name engraving prototype, on the recessed opening grip.

Draw the word once in closed-assembly coordinates, then subtract the same
0.4 mm deep cutter from the actual base and assembled lid. Keep the V32
production defaults, dice geometry, corner texture and magnets unmodified.
"""
import argparse
from pathlib import Path
import re
import sys
from zipfile import ZipFile
import xml.etree.ElementTree as ET

import manifold3d as mf
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import affinity
from shapely.geometry import GeometryCollection, Polygon
from shapely.geometry.polygon import orient

from parameters import Dimensions, REVISION
from build import ROOT, OUT, load, save

sys.path.insert(0,str(ROOT))
import packagev16 as common

P=Dimensions()
FACE_Y=-P.width/2+P.grip_depth
DEPTH=.4
MIN_BACKING=1.
TARGET_HEIGHT=9.4
MAX_WIDTH=38.
CENTRE_Z=15.35


def lettering(text):
    outline=GeometryCollection()
    for loop in TextPath((0,0),text,size=10,
                         prop=FontProperties(family="DejaVu Serif",weight="bold")).to_polygons():
        shape=Polygon(loop).buffer(0)
        if shape.area>1e-8:
            outline=outline.symmetric_difference(shape)
    if outline.is_empty:
        raise ValueError("Text produced no visible outline")
    x0,z0,x1,z1=outline.bounds
    scale=min(TARGET_HEIGHT/(z1-z0),MAX_WIDTH/(x1-x0))
    outline=affinity.translate(affinity.scale(outline,scale,scale,origin=(0,0)),
                               -(x0+x1)*scale/2,CENTRE_Z-(z0+z1)*scale/2)
    loops=[]
    for poly in getattr(outline,"geoms",[outline]):
        p=orient(poly)
        loops.append(np.asarray(p.exterior.coords[:-1]))
        loops.extend(np.asarray(h.coords[:-1]) for h in p.interiors)
    section=mf.CrossSection(loops)
    assert abs(section.area()-outline.area)<1e-6
    assert outline.bounds[1]>P.grip_ramp_end and outline.bounds[3]<2*P.half_height-P.grip_ramp_end
    return section,outline.bounds


def engrave(text,w):
    section,bounds=lettering(text)
    cutter=section.extrude(2).rotate((90,0,0)).translate((0,FACE_Y+DEPTH,0))
    b=load(OUT/f"Base_FlatBase_Hexagons{w}.stl")
    l=load(OUT/f"Lid_Hexagons_Hexagons{w}.stl")
    old=(b,l.rotate((180,0,0)).translate((0,0,2*P.half_height)))
    result=[]
    coverage=[]
    for part in old:
        # Use slices normal to the recessed face to prove the cutter enters
        # only solid backing and retains at least 1 mm behind every stroke.
        aligned=part.rotate((-90,0,0))
        exposed=aligned.slice(-FACE_Y-.05)^section
        assert exposed.area()>section.area()*.2,"word must span both halves"
        for depth in np.linspace(.05,DEPTH+MIN_BACKING,15):
            support=aligned.slice(-FACE_Y-float(depth))^section
            assert (exposed-support).area()<.001,"insufficient material behind lettering"
        cut=part-cutter
        assert cut.status()==mf.Error.NoError and len(cut.decompose())==1
        assert abs(part.volume()-cut.volume()-exposed.area()*DEPTH)<.005
        assert (cut-part).volume()<.001
        result.append(cut)
        coverage.append(exposed)
    assert abs((coverage[0]+coverage[1]).area()-section.area())<.005
    b,cap=result
    assert (b^cap).volume()<.001
    for dz in (.2,.5,1.,2.,4.,8.):
        assert (b^cap.translate((0,0,dz))).volume()<.005
    for dx,dy in ((.23,0),(0,.23)):
        assert (b^cap.translate((dx,dy,0))).volume()<.005
    print(f"{text}: width {bounds[2]-bounds[0]:.3f} mm, height {bounds[3]-bounds[1]:.3f} mm, 0.4 mm deep; "
          f"{coverage[0].area():.2f}/{coverage[1].area():.2f} mm² of lettering, backing >=1 mm confirmed")
    return b,cap.translate((0,0,-2*P.half_height)).rotate((180,0,0))


def generate(text):
    if not text.strip() or len(text)>30:
        raise ValueError("Use a nonempty name of at most 30 characters")
    key=re.sub(r"[^a-zA-Z0-9]+","",text)
    if not key:
        raise ValueError("Name must include a letter or number for the file name")
    folder=OUT/"grip-study"/key
    ends=(P.mouth_z-P.base_magnet_roof,P.half_height-P.lid_stop_depth-P.lid_magnet_roof)
    cavity=tuple((z-P.magnet_thickness-P.magnet_clearance,z) for z in ends)
    pause=tuple(round(z+.2,1) for z in ends)
    common.base_design,common.design="Base","Lid"
    for w in (3,4):
        b,l=engrave(text,w)
        for name,mesh in (("Base",b),("Lid",l)):
            path=folder/f"{name}{w}.stl"
            save(mesh,path)
            check=load(path)
            assert abs(check.volume()-mesh.volume())<.01
        filename=f"DiceBox_V{REVISION}_Grip{key}_10x{w}x2.3mf"
        common.create(filename,[w,w],mesh_dir=folder,cavity_bounds=cavity,
                      pause_heights=pause,cad_version=f"V{REVISION} split grip engraving: {text}")
        # Full-case pause and slicer settings must be identical to V32.
        with ZipFile(ROOT/"projects"/filename) as z, ZipFile(ROOT/"projects"/f"DiceBox_V{REVISION}_FlatBase_Hexagons_Hexagons_10x{w}x2.3mf") as ref:
            for name in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
                assert z.read(name)==ref.read(name)
        print(f"{filename}: exact V32 magnet settings and pauses preserved")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text",default="Karl")
    args=parser.parse_args()
    generate(args.text)
