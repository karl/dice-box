import bpy, math, os
from mathutils import Vector
b=bpy.ops;b.object.select_all(action='SELECT');b.object.delete(use_global=False)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.resolution_x=1560;sc.render.resolution_y=1100;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
sc.world.color=(.32,.34,.4);sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
def mat(name,col):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=.42
 return m
def aim(o,target=(0,0,.008)):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for n,y,col in [('Base',-.027,(.043,.115,.155)),('Lid',.027,(.075,.32,.34))]:
 b.wm.stl_import(filepath=os.path.abspath('v5/'+n+'3.stl'),global_scale=.001);o=bpy.context.object;o.name=n;o.location.y=y;o.data.materials.append(mat(n,col))
 be=o.modifiers.new('Catch light','BEVEL');be.width=.000065;be.segments=3;be.use_clamp_overlap=False;be.angle_limit=1.15
 if n=='Lid':lid=o;be.width=.000065
b.mesh.primitive_plane_add(size=8,location=(0,0,-.00005));bpy.context.object.data.materials.append(mat('paper',(.76,.72,.65)))
for pos,size,power in [((-.14,-.15,.28),.19,1.5),((.19,.05,.2),.16,.68),((0,.16,.1),.14,.45)]:
 b.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o)
b.object.camera_add(location=(.17,-.38,.44));cam=bpy.context.object;sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.266;cam.data.clip_start=.001;aim(cam)
base=bpy.data.objects['Base']
for mode in ["Closed","Corner","Open"]:
 closed=mode!='Open'
 base.location.y=0 if closed else -.027
 lid.location.y=0 if closed else .027
 lid.rotation_euler.x=math.pi if closed else 0;lid.location.z=.0328 if closed else 0
 cam.location=(.19,-.38,.182) if closed else (.147,-.37,.48)
 cam.data.ortho_scale=.246 if closed else .267
 if mode=="Corner":cam.location=(.31,-.33,.18);cam.data.ortho_scale=.088
 aim(cam,(.084 if mode=="Corner" else 0,0,.0164 if closed else .009))
 sc.render.filepath=os.path.abspath('renders/V5-'+mode+'.png');b.render.render(write_still=True)
