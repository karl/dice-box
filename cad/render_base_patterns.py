"""Matched top views of actual patterned V33 base meshes."""
from pathlib import Path
exec((Path(__file__).resolve().parent/"render_bevel_study.py").read_text().split('for key in ("AlignedStandard"')[0].replace('"renders/V29-"','"renders/V33-Interior-"'))
sc.cycles.samples=48
sc.cycles.use_denoising=False
b.object.light_add(type="AREA",location=(-.02,-.115,.105))
o=bpy.context.object
o.data.energy=1.1
o.data.shape="RECTANGLE"
o.data.size=.17
o.data.size_y=.045
aim(o,(0,0,.016))
for key in ("BaseTopography","BaseCeltic","BaseRunes"):
    part=imp("v33/base-interior-study/"+key+"/Base4",(.10,.26,.28),w=0)
    save(key,(0,0,.4),.192,350,(0,0,.016),width=1500)
    bpy.data.objects.remove(part,do_unlink=True)
