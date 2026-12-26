exec(open('modify.py').read().split('# import original')[0])
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
for variant in ['3','4','Test']:
 def load(name):
  bpy.ops.wm.stl_import(filepath=os.path.abspath(f'v2/{name}{variant}.stl'))
  return bpy.context.object
 a=load('Base');b=load('Lid')
 def tree(o,trans):
  return BVHTree.FromPolygons([trans@v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],all_triangles=True)
 ta=tree(a,Matrix.Identity(4))
 for dx,dy in [(0,0),(0,.25),(.25,0),(0,.4),(.4,0)]:
  tb=tree(b,Matrix.Translation((dx,dy,32.75))@Matrix.Rotation(math.pi,4,'X'))
  print(variant,dx,dy,len(ta.overlap(tb)))
