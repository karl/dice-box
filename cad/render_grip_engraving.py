"""Actual V32 engraved grip: close and opened enough to see the split."""
from pathlib import Path
import math
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V32-"'))

# Use one filament colour so the alignment is visible without a colour change.
col=(.10,.26,.28)
base=imp("v32/grip-study/Karl/Base4",col,w=0)
lid=imp("v32/grip-study/Karl/Lid4",col,w=0)
lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
save("GripKarl-Close",(.014,-.35,.065),.070,680,(0,-.014,.01535),width=1150)
save("GripKarl-Overview",(.13,-.34,.22),.199,640,(0,0,.015))
lid.location.z+=.003
save("GripKarl-Open",(.014,-.35,.065),.070,680,(0,-.014,.0168),width=1150)
