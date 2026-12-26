import bpy, math, struct, os
from mathutils import Vector
# import original mesh
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
bpy.ops.wm.stl_import(filepath=os.path.abspath('input/Hingeless Dice Box.stl'))
obj=bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=0.00001); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
parts=sorted(list(bpy.context.scene.objects),key=lambda o:min(v.co.y for v in o.data.vertices))
def boolean(obj, tool, op):
 bpy.context.view_layer.objects.active=obj
 mod=obj.modifiers.new('Boolean work','BOOLEAN'); mod.operation=op; mod.solver='EXACT'; mod.object=tool
 bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(tool,do_unlink=True)
def box_at(loc,size):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object; o.dimensions=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); return o
def export(obj,path):
 bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); bpy.context.view_layer.objects.active=obj
 bpy.ops.wm.stl_export(filepath=os.path.abspath(path),export_selected_objects=True)
def diagnose(obj):
 import bmesh
 bm=bmesh.new();bm.from_mesh(obj.data)
 print(obj.name,len(bm.verts),len(bm.faces),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'vol',bm.calc_volume(signed=True)); bm.free()
os.makedirs('out',exist_ok=True)
for i,part in enumerate(parts):
 part.name=['Base','Lid'][i]; print('BEFORE');diagnose(part)
 # Fill the original recesses to just below/at adjacent mating surface.
 yc=(min(v.co.y for v in part.data.vertices)+max(v.co.y for v in part.data.vertices))/2
 for x in [11.736,206.615]:
  for y in [yc-12.5015,yc+12.5015]:
   bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=3.45,depth=3.37,location=(x,y,(13.0+16.37)/2))
   boolean(part,bpy.context.object,'UNION')
 diagnose(part)
 for width in [3,4]:
  ob=part.copy(); ob.data=part.data.copy();bpy.context.collection.objects.link(ob);ob.name=f'{part.name}_{width}mm'
  for x in [11.736,206.615]:
   for y in [yc-10,yc+10]:
    # sample actual solid using ray from candidate points upwards; nearest face must be exterior at top.
    for xx in [x-(width+.2)/2,x+(width+.2)/2]:
     for yy in [y-5.1,y+5.1]:
      hit,loc,normal,idx=ob.ray_cast(Vector((xx,yy,14.7)),Vector((0,0,1)))
      print('corner',width,xx,yy,hit,tuple(loc),tuple(normal))
    cut=box_at((x,y,14.7),(width+.2,10.2,2.2))
    boolean(ob,cut,'DIFFERENCE')
  diagnose(ob)
  # transform mesh into diagonal centered about origin and then move min XY to zero, Z unchanged
  from mathutils import Matrix
  ob.data.transform(Matrix.Rotation(math.pi/4,4,'Z'))
  mins=[min(v.co[k] for v in ob.data.vertices) for k in range(3)]
  maxs=[max(v.co[k] for v in ob.data.vertices) for k in range(3)]
  print('EXTENT',ob.name,[maxs[k]-mins[k] for k in range(3)])
  ob.data.transform(Matrix.Translation(Vector((-mins[0],-mins[1],-mins[2]))))
  export(ob,f'out/{part.name}_{10}x{width}x2_embedded.stl')
# test coupon, top face at z=4.4; cavity top z=3.8, floor 1.6, same roof ~0.6.
for width in [3,4]:
 ob=box_at((0,0,2.2),(17,12,4.4));ob.name=f'Test_{width}'; cut=box_at((0,0,2.7),(10.2,width+.2,2.2));boolean(ob,cut,'DIFFERENCE');diagnose(ob)
 export(ob,f'out/Magnet_test_10x{width}x2_print_twice.stl')
