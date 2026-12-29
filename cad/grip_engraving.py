"""Optional centred split-name engraving study, on the recessed opening grip.

Draw the word once in closed-assembly coordinates, then subtract the same
0.4 mm deep cutter from the actual base and assembled lid. Keep production dice geometry, corner texture and magnets unmodified.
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

from parameters import Dimensions, REVISION, DEFAULT_GRIP_FONT, DEFAULT_HEX_SIZE, HEX_SIZE_CHOICES, dimensions_for_hex_size, hex_size_suffix, lid_interior_suffix, LID_INTERIOR_KEYS
from build import ROOT, OUT, load, save, names

sys.path.insert(0,str(ROOT))
import packagev16 as common

P=Dimensions()
FACE_Y=-P.width/2+P.grip_depth
DEPTH=.4
MIN_BACKING=1.
TARGET_HEIGHT=9.4
MAX_WIDTH=38.
CENTRE_Z=P.half_height
FONT_DIR=Path(__file__).resolve().parent/"fonts"
# Optional positive outline offsets improve fine script strokes for extrusion;
# normalized after offset so tall-letter top/bottom margins stay exact.
FONTS={
    "Serif":(None,0.),
    "Almendra":("almendra/Almendra-BoldItalic.ttf",.10),
    "Uncial":("uncialantiqua/UncialAntiqua-Regular.ttf",.08),
    "Medieval":("medievalsharp/MedievalSharp.ttf",.12),
    "Pirata":("pirataone/PirataOne-Regular.ttf",.08),
}


def lettering(text,font=DEFAULT_GRIP_FONT):
    filepath,embolden=FONTS[font]
    prop=FontProperties(fname=str(FONT_DIR/filepath)) if filepath else FontProperties(family="DejaVu Serif",weight="bold")
    rings=[np.asarray(q[:-1]) for q in TextPath((0,0),text,size=10,prop=prop).to_polygons() if len(q)>3]
    def signed_area(q):
        return .5*float(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)))
    rings=[q for q in rings if abs(signed_area(q))>1e-8]
    if not rings:raise ValueError("Text produced no visible outline")
    # TTF contours may run clockwise. Normalize the largest outside contour
    # to positive winding, and union overlaps instead of XORing script joins.
    if signed_area(max(rings,key=lambda q:abs(signed_area(q))))<0:
        rings=[q[::-1] for q in rings]
    section=mf.CrossSection(rings)
    if section.is_empty():raise ValueError("Text produced no visible outline")
    def normalize(sec):
        x0,z0,x1,z1=sec.bounds()
        scale=min(TARGET_HEIGHT/(z1-z0),MAX_WIDTH/(x1-x0))
        return sec.translate((-(x0+x1)/2,-(z0+z1)/2)).scale((scale,scale))
    section=normalize(section)
    if embolden:section=normalize(section.offset(embolden,mf.JoinType.Round))
    section=section.translate((0,CENTRE_Z))
    bounds=section.bounds()
    assert bounds[1]>P.grip_ramp_end and bounds[3]<2*P.half_height-P.grip_ramp_end
    assert abs(bounds[1]+bounds[3]-2*CENTRE_Z)<1e-6
    return section,bounds


def engrave(text,w,font=DEFAULT_GRIP_FONT,p=P):
    section,bounds=lettering(text,font)
    cutter=section.extrude(2).rotate((90,0,0)).translate((0,FACE_Y+DEPTH,0))
    bn,ln=names(p)
    b=load(OUT/f"{bn}{w}.stl")
    l=load(OUT/f"{ln}{w}.stl")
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
    print(f"{text} ({font}): width {bounds[2]-bounds[0]:.3f} mm, height {bounds[3]-bounds[1]:.3f} mm, 0.4 mm deep; "
          f"{coverage[0].area():.2f}/{coverage[1].area():.2f} mm² of lettering, backing >=1 mm confirmed")
    return b,cap.translate((0,0,-2*P.half_height)).rotate((180,0,0))


def generate(text,font=DEFAULT_GRIP_FONT,preview_only=False,p=P):
    if not text.strip() or len(text)>30:
        raise ValueError("Use a nonempty name of at most 30 characters")
    key=re.sub(r"[^a-zA-Z0-9]+","",text)
    if not key:
        raise ValueError("Name must include a letter or number for the file name")
    suffix=("" if font=="Serif" else font)+hex_size_suffix(p)+lid_interior_suffix(p)
    folder=OUT/"grip-study"/(key+suffix)
    if preview_only:
        b,l=engrave(text,4,font,p)
        # Keep the real geometry around the entire thumb grip, but trim the
        # long box ends; full print projects are generated on font selection.
        cut=mf.Manifold.cube((68,35,30)).translate((-34,-17.5,0))
        for name,mesh in (("Base",b),("Lid",l)):
            save(mesh^cut,folder/f"{name}Preview.stl")
        return
    ends=(P.mouth_z-P.base_magnet_roof,P.half_height-P.lid_stop_depth-P.lid_magnet_roof)
    cavity=tuple((z-P.magnet_thickness-P.magnet_clearance,z) for z in ends)
    pause=tuple(round(z+.2,1) for z in ends)
    common.base_design,common.design="Base","Lid"
    for w in (3,4):
        b,l=engrave(text,w,font,p)
        for name,mesh in (("Base",b),("Lid",l)):
            path=folder/f"{name}{w}.stl"
            save(mesh,path)
            check=load(path)
            assert abs(check.volume()-mesh.volume())<.01
        filename=f"DiceBox_V{REVISION}_Grip{key}{suffix}_10x{w}x2.3mf"
        common.create(filename,[w,w],mesh_dir=folder,cavity_bounds=cavity,
                      pause_heights=pause,cad_version=f"V{REVISION} split grip engraving: {text} ({font})")
        # Full-case pause and slicer settings must be identical to V32.
        with ZipFile(ROOT/"projects"/filename) as z, ZipFile(ROOT/"projects"/f"DiceBox_V{REVISION}_FlatBase_Hexagons_Hexagons{hex_size_suffix(p)}{lid_interior_suffix(p)}_10x{w}x2.3mf") as ref:
            for name in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
                assert z.read(name)==ref.read(name)
        print(f"{filename}: exact V32 magnet settings and pauses preserved")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text",default="Karl")
    parser.add_argument("--font",choices=tuple(FONTS),default=DEFAULT_GRIP_FONT)
    parser.add_argument("--hex-size",choices=HEX_SIZE_CHOICES,default=DEFAULT_HEX_SIZE)
    parser.add_argument("--lid-interior",choices=LID_INTERIOR_KEYS,default=None)
    parser.add_argument("--preview-only",action="store_true")
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument("--all-font-previews",action="store_true")
    modes.add_argument("--all-fonts",action="store_true",help="build print projects for all five fonts")
    args=parser.parse_args()
    p=dimensions_for_hex_size(args.hex_size,**({} if args.lid_interior is None else {"lid_interior":args.lid_interior}))
    if args.all_fonts or args.all_font_previews:
        for font in FONTS:generate(args.text,font,preview_only=args.all_font_previews or args.preview_only,p=p)
    else:generate(args.text,args.font,args.preview_only,p)

