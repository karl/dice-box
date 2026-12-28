"""Matched V30/V31 corner detail, including the opposite locked corner."""
from pathlib import Path
import math,os
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V31-"'))
for key,folder in (
    ("V30","narrow-bevel/FineEqual"),
    ("Balanced","corner-refine/BalancedFine"),
    ("Tapered","corner-refine/TaperedFine"),
    ("Locked","corner-refine/LockedFine"),
):
    if os.environ.get("V31_KEYS") and key not in os.environ["V31_KEYS"].split(","):continue
    base,lid=case(folder)
    save(key+"-Corner",(.25,-.27,.22),.058,950,(.082,-.005,.014))
    save(key+"-LongEnd",(.083,-.28,.28),.040,700,(.078,-.012,.024),width=1100)
    if key!="V30":
        save(key+"-Roof",(0,0,.4),.188,300,(0,0,.014))
        save(key+"-Overview",(.13,-.34,.27),.199,570,(0,0,.014))
    if key=="Locked":
        save(key+"-OppositeCorner",(.25,.27,.22),.058,950,(.082,.005,.014))
    for obj in (base,lid):bpy.data.objects.remove(obj,do_unlink=True)
