"""Actual V32 magnet test meshes, on the plate and assembled."""
from pathlib import Path
import math
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V32-"'))

base=imp("v32/magnet-test/Base_10x4x2",teal,x=-.010,w=0)
lid=imp("v32/magnet-test/Lid_10x4x2",copper,x=.010,w=0)
save("MagnetTest-Print",(.027,-.045,.040),.037,780,(0,0,.003),width=1100)
base.location=(0,0,0)
lid.rotation_euler.x=math.pi
lid.location=(0,0,.0088)
save("MagnetTest-Assembled",(.04,.03,.035),.024,780,(0,.001,.004),width=950)
