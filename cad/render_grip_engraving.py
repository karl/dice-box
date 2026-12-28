"""Actual V33 grip-font comparison at a fixed scale and centred height."""
from pathlib import Path
import math
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V33-"'))

col=(.10,.26,.28)
sc.cycles.use_denoising=False
sc.cycles.samples=24
for font in ("Serif","Almendra","Uncial","Medieval","Pirata"):
    folder="v33/grip-study/Karl"+("" if font=="Serif" else font)
    base=imp(folder+"/BasePreview",col,w=0)
    lid=imp(folder+"/LidPreview",col,w=0)
    lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
    # True front orthographic view: equal tall-letter margins can be judged.
    save("Grip"+font,(0,-.35,.0148),.060,560,(0,-.014,.0148),width=1100)
    for obj in (base,lid):bpy.data.objects.remove(obj,do_unlink=True)
base=imp("v33/grip-study/Karl/Base4",col,w=0)
lid=imp("v33/grip-study/Karl/Lid4",col,w=0)
lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
save("GripKarl-Overview",(.13,-.34,.22),.199,640,(0,0,.015))
lid.location.z+=.003
save("GripKarl-Open",(.014,-.35,.065),.070,680,(0,-.014,.0168),width=1150)
