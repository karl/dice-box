"""V32 production defaults, alternate lids and open box from actual meshes."""
from pathlib import Path
import math,os
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V32-"'))
purple=(.19,.08,.38)
base,lid=case("v32")
save("Default",(.13,-.34,.27),.199,570,(0,0,.014))
save("Corner",(.25,-.27,.22),.058,950,(.082,-.005,.014))
save("Roof",(0,0,.4),.188,300,(0,0,.014))
bpy.data.objects.remove(lid,do_unlink=True)
for top in ("Lorean","None"):
    lid=imp(f"v32/Lid_{top}_Hexagons4",copper,w=0)
    lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
    save("Lorean" if top=="Lorean" else "Plain",(.13,-.34,.27),.199,570,(0,0,.014))
    bpy.data.objects.remove(lid,do_unlink=True)
dice=[imp("v32/"+k,purple,w=0) for k in ("D4_FlatBase","D6","D8","D10","Percentile","D12","D20")]
save("Open",(.07,-.35,.55),.205,590,(0,0,.01))
for obj in (base,*dice):bpy.data.objects.remove(obj,do_unlink=True)
base=imp("v32/Base_FlatBase_None4",teal,w=0)
lid=imp("v32/Lid_Hexagons_None4",copper,w=0)
lid.rotation_euler.x=math.pi;lid.location=(0,0,.0296)
save("SmoothWallsHexLid",(.13,-.34,.27),.199,570,(0,0,.014))
