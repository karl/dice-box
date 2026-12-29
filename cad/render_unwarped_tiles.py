"""Comparison and close-up of the actual corrected print geometry."""
import bpy,math,sys
from pathlib import Path
from mathutils import Vector,Matrix
ROOT=Path(__file__).resolve().parent.parent
DIR=ROOT/'cad/exports/v33/tile-unwarped'
b=bpy.ops
b.object.select_all(action='SELECT');b.object.delete(use_global=False)
sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
sh=sc.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_shadows=True
sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.0;sh.curvature_valley_factor=1.2
sh.show_specular_highlight=True;sh.background_type='WORLD';sc.world.color=(.93,.94,.95)
sc.view_settings.view_transform='Standard'
b.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';sc.camera=cam;cam.data.clip_end=1000
def imp(path):
    b.wm.stl_import(filepath=str(path));o=bpy.context.object;o.color=(.45,.69,.70,1);return o
def view(out,tag,pos,target,scale,w,h):
    cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale;sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(out/f'{kind}-{tag}.png');b.render.render(write_still=True)
opts=['Triangles','Rhombi','OctagonDiamond','Masonry','Herringbone']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args:opts=[s for s in opts if s in args]
for kind in opts:
    folder=DIR/'models'/kind/'KarlMedieval'
    if not all((folder/f'{p}4.json').exists() for p in ['Base','Lid']):continue
    base=imp(folder/'Base4.stl');lid=imp(folder/'Lid4.stl')
    lid.data.transform(Matrix(((1,0,0,0),(0,-1,0,0),(0,0,-1,29.6),(0,0,0,1))))
    out=DIR/'renders';out.mkdir(exist_ok=True)
    view(out,'front',(75,-260,185),(0,0,14.8),220,1320,480)
    view(out,'rear',(-75,260,185),(0,0,14.8),220,1320,480)
    # Close-up centred on the long upper bevel away from grip and ends,
    # both roof and wall visible at comparable foreshortening.
    view(out,'fold',(-55,-110,112),(-55,-13,26),40,1000,620)
    for o in [base,lid]:bpy.data.objects.remove(o,do_unlink=True)
