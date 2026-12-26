import manifold3d as m,numpy as np
from pathlib import Path
M=m.Manifold
def box(x,y,a,b):return M.cube((x,y,b-a),True).translate((0,0,(a+b)/2))
def octa(d,z):
 x=104.4946-d;y=19.466-d;c=4.03-.585786*d
 return [(a,b,z) for a,b in [(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c),(-x+c,-y),(x-c,-y),(x,-y+c)]]
def shape(*pairs):return M.hull_points(np.array(sum([octa(d,z) for d,z in pairs],[])))
def write(o,path):
 mesh=o.to_mesh();t=mesh.vert_properties[mesh.tri_verts,:3]
 a=np.zeros(len(t),dtype=[('n','<f4',3),('v','<f4',(3,3)),('attr','<u2')]);a['v']=t;n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);a['n']=n/np.maximum(1e-25,np.linalg.norm(n,axis=1)[:,None])
 with open('v5/'+path+'.stl','wb') as file:file.write(bytes(80)+len(a).to_bytes(4,'little')+a.tobytes())
 print(path,o.status(),o.bounding_box(),o.volume())
def relief(s):
 # Original matching trapezoids, extended up to the new centre line.
 points=[]
 for z,y,w in [(8.979,19.466,21.031),(10.547,17.898,20.076),(16.4,17.898,23.643),(16.4,19.466,25.553)]:
  for sign in [-1,1]:
   points.append((sign*w,s*y,z))
   points.append((sign*w,s*23,z))
 return M.hull_points(np.array(points))
parts=[]
for i,name in enumerate(['Base','Lid']):
 a=np.fromfile('v2/'+name+'3.stl',dtype=[('n','<f4',3),('v','<f4',(3,3)),('attr','<u2')],offset=84)
 v,inv=np.unique(a['v'].reshape(-1,3),axis=0,return_inverse=True)
 o=M(m.Mesh(v,inv.reshape(-1,3).astype('I'))).trim_by_plane((0,0,-1),-12.51)
 # replace the original shallow finger relief, growing outwards at 45 degrees
 s=1 if i else -1
 shoulder=box(54,2.7,8.95,12.64).translate((0,s*18.116,0))
 inner=box(179.22,32.86,11,20)
 if i:
  cap=shape((0,12.5),(0,16.4))-(shape((1.25,15),(1.25,16.1))+shape((1.25,16.09),(.84,16.5)))
 else:
  cap=shape((0,12.5),(0,16.4))+shape((1.55,16.1),(1.55,17.3))+shape((1.55,17.29),(1.85,17.6))
 o=o+((cap+shoulder)-inner)
 # Leave a solid landing across the paired grip; stop the locating rib locally.
 if i:o=o+box(54,2.7,14.8,16.4).translate((0,s*17.78,0))
 else:o=o-box(54.8,6,16.4,19).translate((0,s*18,0))
 o=o-relief(s)
 # Plane across each original protruding triangular corner.
 for sx in [-1,1]:
  for sy in [-1,1]:
   o=o.trim_by_plane((-sx*.948,-sy,1),-107.87/(.948**2+2)**.5)
 o=o.simplify(.0001)
 parts.append(o)
 for w in [3,4]:
  ob=o
  for x in [-97.4395,97.4395]:
   for y in [-10,10]:
    z=12.2 if i else 15.0
    ob=ob-box(w+.2,10.2,z,z+2.2).translate((x,y,0))
  write(ob,name+str(w))
 test=((o^box(72,46,8.5,20))-box(76,32.66,8.4,19))+box(72,38.93,7.4,8.6)
 write(test.simplify(.0001),name+'Test')
for x,y in [(0,0),(.24,0),(0,.24),(.4,0),(0,.4)]:
 b=parts[1].rotate((180,0,0)).translate((x,y,32.8));print('overlap',x,y,(parts[0]^b).volume())
