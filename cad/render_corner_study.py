"""Identically framed, mesh-derived comparisons for the V25 corner study.

Run from repo root: blender -b --python cad/render_corner_study.py
Then run python cad/corner_comparison.py to make the labelled contact sheet.
"""
from pathlib import Path
import math,os
exec(Path("cad/render.py").read_text().split("sc.cycles.samples = 10")[0])
sc.cycles.samples=32
sc.cycles.use_denoising=False
sc.render.image_settings.file_format="JPEG"
sc.render.image_settings.quality=94
sc.world.color=(.25,.28,.32)
for light in bpy.data.lights: light.energy*=1.45
sc.render.resolution_x=900
sc.render.resolution_y=750
for label,folder in (("4p03","v25"),("2p5","corner-study/2.5"),("1p5","corner-study/1.5")):
    base=imp(f"{folder}/Base_PointDown_Hexagons4",(.045,.165,.175),w=0)
    lid=imp(f"{folder}/Lid_Hexagons_Hexagons4",(.56,.22,.105),w=0)
    lid.rotation_euler.x=math.pi
    lid.location=(0,0,.0296)
    cam.location=(.25,-.27,.22); cam.data.ortho_scale=.056
    aim(cam,(.082,-.005,.014))
    sc.render.filepath=os.path.abspath(f"renders/CornerStudy-{label}-Detail.jpg")
    b.render.render(write_still=True)
    sc.render.resolution_y=425
    cam.location=(.08,-.34,.24); cam.data.ortho_scale=.199
    aim(cam,(0,0,.014))
    sc.render.filepath=os.path.abspath(f"renders/CornerStudy-{label}-Full.jpg")
    b.render.render(write_still=True)
    sc.render.resolution_y=750
    bpy.data.objects.remove(base,do_unlink=True)
    bpy.data.objects.remove(lid,do_unlink=True)
