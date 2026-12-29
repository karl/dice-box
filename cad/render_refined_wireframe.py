"""Actual CAD render of the selected B lid and matched close-ups of the D12."""
from pathlib import Path
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V33-"'))
sc.cycles.samples=40
sc.cycles.use_denoising=False
b.object.light_add(type="AREA",location=(-.02,-.115,.105))
o=bpy.context.object
o.data.energy=1.1
o.data.shape="RECTANGLE"
o.data.size=.17
o.data.size_y=.045
aim(o,(0,0,.003))
for key in ("DiceWireframe","DiceWireframeRefined"):
    lid=imp("v33/dice-motif-study/"+key+"/Lid4",(.10,.26,.28),w=0)
    save("D12-"+key,(.040,0,.4),.026,600,(.040,0,.003),width=600)
    if key=="DiceWireframeRefined":
        save("Interior-"+key,(0,0,.4),.192,350,(0,0,.003),width=1500)
    bpy.data.objects.remove(lid,do_unlink=True)
