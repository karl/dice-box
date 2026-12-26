exec(open('modify.py').read().split("os.makedirs")[0])
from mathutils import Matrix
import bmesh
def ring():
 # half dimensions of each rectangular loop, ordered around the profile
 loops=[(90.05,16.78,14.21),(90.05,16.78,16.25),(89.29,16.01,16.25),(89.29,16.01,17.4),(88.89,15.61,17.8),(88.09,14.81,17.8),(88.09,14.81,16.04),(89.85,16.57,14.21)]
 verts=[];faces=[]
 for x,y,z in loops:verts.extend([(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)])
 for j in range(len(loops)):
  for k in range(4):
   a=j*4;b=((j+1)%len(loops))*4;l=(k+1)%4;faces.append((a+k,a+l,b+l,b+k))
 mesh=bpy.data.meshes.new('rim');mesh.from_pydata(verts,[],faces);mesh.update()
 o=bpy.data.objects.new('rim',mesh);bpy.context.collection.objects.link(o);return o
def scoop():
 # open U cut with a broad curved floor; cylinder along Y
 bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=1,depth=9,rotation=(math.pi/2,0,0),location=(0,-18,16.55))
 o=bpy.context.object;o.scale=(15,4.35,1);bpy.ops.object.transform_apply(location=False,rotation=True,scale=True);return o
def check(o):
 bm=bmesh.new();bm.from_mesh(o.data); print('CHECK',o.name,len(bm.faces),sum(not e.is_manifold for e in bm.edges),bm.calc_volume(signed=True));bm.free()
for i,part in enumerate(parts):
 name=['Base','Lid'][i]
 center=Vector([(min(v.co[k] for v in part.data.vertices)+max(v.co[k] for v in part.data.vertices))/2 for k in range(2)]+[0])
 part.data.transform(Matrix.Translation(-center))
 for x in [-97.4395,97.4395]:
  for y in [-12.5015,12.5015]:
   bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=3.45,depth=3.37,location=(x,y,14.685))
   boolean(part,bpy.context.object,'UNION')
 if i: boolean(part,ring(),'UNION')
 else:boolean(part,scoop(),'DIFFERENCE')
 check(part)
 for width in [3,4]:
  ob=part.copy();ob.data=part.data.copy();bpy.context.collection.objects.link(ob)
  for x in [-97.4395,97.4395]:
   for y in [-10,10]:boolean(ob,box_at((x,y,14.7),(width+.2,10.2,2.2)),'DIFFERENCE')
  check(ob);export(ob,f'v2/{name}{width}.stl')
 # extract centre section above 12.15; connect rails via shallow floor
 ob=part.copy();ob.data=part.data.copy();bpy.context.collection.objects.link(ob)
 boolean(ob,box_at((0,0,16.16),(56,48,8)),'INTERSECT')
 boolean(ob,box_at((0,0,11.7),(56,38.92,1.2)),'UNION')
 check(ob);export(ob,f'v2/{name}Test.stl')
