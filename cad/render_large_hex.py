"""Same-scale views of both complete V33 MedievalSharp hex sizes."""
from pathlib import Path
import math
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V33-"'))
sc.cycles.samples=16
col=(.10,.26,.28)
for label,suffix in (("StandardHex",""),("LargeHex","_LargeHex")):
    folder="v33/grip-study/KarlMedieval"+suffix
    base=imp(folder+"/Base4",col,w=0)
    lid=imp(folder+"/Lid4",col,w=0)
    lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
    save(label+"-Overview",(.13,-.34,.22),.199,640,(0,0,.015))
    save(label+"-Corner",(.25,-.27,.22),.058,700,(.082,-.005,.014),width=800)
    for obj in (base,lid):bpy.data.objects.remove(obj,do_unlink=True)
