"""V28 fit tests: the new sloped seat, point-down, and level control.

The level control uses the same additional 0.5 mm width as the sloped
seat, so the size correction can be tested independently of the tilt.
"""
from dataclasses import replace
from parameters import Dimensions, REVISION
from fit_test import ROOT, OUT, export_holders
from fit_package import package
from verify_fit_test import verify

def build():
    p=Dimensions()
    for q,only in ((p,True),(replace(p,d4_orientation="point-down"),True),(p,False)):
        holders=export_holders(q,output=OUT,only_d4=only)
        package(OUT,holders=holders,p=q)
        verify(q,only)
    q=replace(p,d4_flat_tilt=False)
    output=OUT.parent/"fit-level"
    destination=ROOT/f"projects/DiceBox_V{REVISION}_LevelBase_D4Only.3mf"
    holders=export_holders(q,output=output,only_d4=True)
    src=output/f"V{REVISION}_FlatBase_D4Only_STEP.zip"
    src.rename(output/f"V{REVISION}_LevelBase_D4Only_STEP.zip")
    package(output,holders=holders,p=q,destination=destination)
    verify(q,True,output=output,destination=destination)
if __name__=="__main__":build()
