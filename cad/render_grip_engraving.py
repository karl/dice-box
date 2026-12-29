"""Actual V33 grip-font comparison at a fixed scale and centred height."""
from pathlib import Path
import math, os, sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from parameters import DEFAULT_GRIP_FONT, DEFAULT_HEX_SIZE, dimensions_for_hex_size, hex_size_suffix
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V33-"'))

suffix=hex_size_suffix(dimensions_for_hex_size(os.environ.get("GRIP_HEX_SIZE",DEFAULT_HEX_SIZE)))
col=(.10,.26,.28)
sc.cycles.use_denoising=False
sc.cycles.samples=24
if not os.environ.get("GRIP_OVERVIEW_ONLY"):
    for font in ("Serif","Almendra","Uncial","Medieval","Pirata"):
        folder="v33/grip-study/Karl"+("" if font=="Serif" else font)+suffix
        base=imp(folder+"/BasePreview",col,w=0)
        lid=imp(folder+"/LidPreview",col,w=0)
        lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
        # True front orthographic view: equal tall-letter margins can be judged.
        save("Grip"+font+suffix,(0,-.35,.0148),.060,560,(0,-.014,.0148),width=1100)
        for obj in (base,lid):bpy.data.objects.remove(obj,do_unlink=True)
font=os.environ.get("GRIP_FONT",DEFAULT_GRIP_FONT)
key="Karl"+("" if font=="Serif" else font)+suffix
base=imp("v33/grip-study/"+key+"/Base4",col,w=0)
lid=imp("v33/grip-study/"+key+"/Lid4",col,w=0)
lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
save("Grip"+key+"-Overview",(.13,-.34,.22),.199,640,(0,0,.015))
lid.location.z+=.003
save("Grip"+key+"-Open",(.014,-.35,.065),.070,680,(0,-.014,.0168),width=1150)

