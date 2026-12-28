"""Matched-scale views of the original and refined larger honeycomb."""
from pathlib import Path
import math
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V33-"'))
sc.cycles.samples=20
col=(.10,.26,.28)
for label in ("LargeHex","RegularHex"):
    folder="v33/grip-study/KarlMedieval_"+label
    base=imp(folder+"/Base4",col,w=0)
    lid=imp(folder+"/Lid4",col,w=0)
    lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
    if label=="RegularHex":
        save(label+"-Overview",(.13,-.34,.22),.199,640,(0,0,.015))
        save(label+"-Corner",(.25,-.27,.22),.058,700,(.082,-.005,.014),width=800)
    # True orthographic views looking squarely at the unengraved back and
    # end. Both use the same 0.18 mm/pixel nominal horizontal scale.
    save(label+"-Side",(0,.35,.0148),.198,250,(0,0,.0148),width=1100)
    save(label+"-End",(.35,0,.0148),.045,250,(0,0,.0148),width=250)
    for obj in (base,lid):bpy.data.objects.remove(obj,do_unlink=True)
