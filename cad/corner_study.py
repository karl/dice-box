"""Compare V25's original corners against two compact outer-only profiles.

This is a study, not a replacement for the default design. All generated
outputs are namespaced by the proposed corner chamfer and D4 orientation.
Run from repository root: python cad/corner_study.py
"""
from dataclasses import replace
from pathlib import Path
import argparse
import shutil
import os
import sys
import numpy as np

from parameters import LegacyDimensions as Dimensions, slug
from build import ROOT, names, mesh_pair, save, load
from verify import verify, verify_roof_alignment, mesh
from texture import sections, anchored_sections, lattice_pitch
from seam import seam_geometry, corner_relief
import manifold3d as mf

STUDY = ROOT / "cad/exports/corner-study"
V25_OUT = ROOT / "cad/exports/v25"

def study_parameters(c, d4="point-down"):
    return replace(Dimensions(d4_orientation=d4, top="hexagons"),
                   corner=c, compact_corners=True, texture_corner_cells=1.4,
                   d4_flat_clearance=.4, d4_flat_tilt=False,
                   seam_corner_relief=.06 if c==2.5 else .18)

def prefix(c):
    return f"DiceBox_V25_Corner{str(c).replace('.', 'p')}"

def output(c):
    return STUDY / str(c)

def build_projects(p):
    # Reuse the exactly unchanged calibration meshes and printer template.
    sys.path.insert(0,str(ROOT))
    import packagev16 as common
    folder = output(p.corner)
    folder.mkdir(parents=True, exist_ok=True)
    base, lid = names(p)
    for w in (3,4):
        b,l = mesh_pair(p,w)
        save(b, folder/(base+str(w)+".stl"))
        save(l, folder/(lid+str(w)+".stl"))
    # Verify against the actual V25 sizing references (no new seats).
    for name in p.dice_names:
        fn = ("D4_"+slug(p.d4_orientation) if name=="D4" else name)+".stl"
        shutil.copyfile(V25_OUT/fn,folder/fn)
    old = common.base_design, common.design
    try:
        common.base_design,common.design=base,lid
        os.chdir(ROOT)
        for w in (3,4):
            fn=f"{prefix(p.corner)}_{slug(p.d4_orientation)}_Hexagons_Hexagons_10x{w}x2.3mf"
            common.create(fn,[w,w],mesh_dir=folder,
                          cavity_bounds=((13.4,15.6),(10.6,12.8)),
                          pause_heights=(15.8,13.0),
                          cad_version=f"V25 corner study {p.corner} mm / {p.d4_orientation} / hexagons")
    finally:
        common.base_design,common.design=old

def check_corner_seam(p):
    """Sample both chamfers and short ends, in addition to the long-side tests."""
    xy,n,z,ring=seam_geometry(p)
    # Midpoints between seam stations, where the contour has constant slope.
    # Away from the central thumb grip, the surrounding shell is uninterrupted.
    nxt=np.roll(xy,-1,axis=0)
    xn=(xy+nxt)/2
    nn=(n+np.roll(n,-1,axis=0))/2
    zz=(z+np.roll(z,-1))/2
    good=np.abs(xn[:,0])>80
    base,lid=names(p)
    for w in (3,4):
        b=mesh(output(p.corner)/(base+str(w)+".stl"))
        cap=mesh(output(p.corner)/(lid+str(w)+".stl")).rotate((180,0,0)).translate((0,0,2*p.half_height))
        gaps=[]; centres=[]
        for point,normal,target in zip(xn[good],nn[good],zz[good]):
            x,y=point+.55*normal
            zone=mf.Manifold.cube((.005,.005,2*p.seam_extension)).translate(
                (x-.0025,y-.0025,p.half_height-p.seam_extension))
            bz=(b^zone).bounding_box()[-1]
            lz=(cap^zone).bounding_box()[2]
            # The mitered peripheral band is triangulated; the groove centre
            # at 0.55 mm inward can deviate slightly at a corner station.
            # Keep that deviation below half a 0.5 mm facet, with the gap
            # tested separately to 0.04 mm.
            centres.append(abs((bz+lz)/2-target))
            assert centres[-1]<.25,(p.corner,w,point,"corner seam",bz,lz,target)
            assert abs(lz-bz-p.seam_gap-corner_relief(p,point))<.04,(p.corner,w,point,"corner gap",lz-bz)
            gaps.append(lz-bz)
        print(f"{p.corner} mm / {w} mm magnets: {len(gaps)} end/corner seam samples, "
              f"gap {min(gaps):.3f}–{max(gaps):.3f} mm, "
              f"max groove centre error {max(centres):.3f} mm",flush=True)

def metrics(p):
    """Measure geometric panel warping, not measured printed distortion."""
    orig=sections(p,True)[1]
    _, rings=anchored_sections(p,True)
    widths=np.linalg.norm(np.diff(rings,axis=1),axis=2)
    # All four corner chamfers, before/after the bevel.
    diagonal=np.linalg.norm(np.diff(orig,axis=1),axis=2)[:,[1,3,5,7]]
    scale=diagonal/diagonal[-1]
    pitch=lattice_pitch(p,widths[-1].sum())
    print(f"{p.corner:.2f} mm: pitch {pitch:.3f}, max chamfer width "
          f"{diagonal.max():.3f} mm, horizontal chamfer scale "
          f"{scale.min():.3f}–{scale.max():.3f}, long-panel transition "
          f"{p.texture_corner_cells*p.texture_cell:.2f} mm",flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-only",action="store_true")
    parser.add_argument("--point-down-only",action="store_true")
    args=parser.parse_args()
    metrics(replace(Dimensions(d4_orientation="point-down",top="hexagons"),
                    corner=4.03,compact_corners=False,texture_corner_cells=1.8,seam_corner_relief=0.0))
    for c in (2.5,1.5):
        metrics(study_parameters(c))
        for d4 in ("point-down",) if args.point_down_only else ("point-down","flat-base"):
            p=study_parameters(c,d4)
            if not args.verify_only: build_projects(p)
            verify(p,mesh_dir=output(c),project_prefix=prefix(c))
            check_corner_seam(p)
    print("Corner study passed.",flush=True)

if __name__=="__main__":
    main()
