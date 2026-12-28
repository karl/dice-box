"""Matched orthographic roof/long-side views of V29 and V30 actual meshes."""
from pathlib import Path
import math,os
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V30-"'))
# Match the bevel face normal: a head-on view makes the developed
# hexagon regularity easy to assess, without perspective foreshortening.
for key,folder in (
    ("A-V29","bevel-study/AlignedStandard"),
    ("A-V30","narrow-bevel/StandardEqual"),
    ("B-V29","bevel-study/AlignedFine"),
    ("B-V30","narrow-bevel/FineEqual"),
):
    base,lid=case(folder)
    save(key+"-LongBevel",(0,-.26,.28),.050,660,(0,-.013,.024),width=1100)
    save(key+"-Corner",(.25,-.27,.22),.058,950,(.082,-.005,.014))
    if key.endswith("V30"):
        save(key+"-Roof",(0,0,.4),.188,300,(0,0,.014))
        save(key+"-Overview",(.13,-.34,.27),.199,570,(0,0,.014))
    for obj in (base,lid):bpy.data.objects.remove(obj,do_unlink=True)
