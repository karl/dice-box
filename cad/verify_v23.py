"""V23: digitally verify the actual texture, preserved protected geometry and 3MFs.

Run after building and packaging. Requires the tracked V22 comparison meshes.
"""
from pathlib import Path
from zipfile import ZipFile
from dataclasses import replace
import xml.etree.ElementTree as ET
import tarfile
import manifold3d as m
import numpy as np
import trimesh
from shapely.geometry import Polygon
from parameters import Dimensions, V22
from texture import surface_mesh
from model import magnet_tools
from dice import make_dice

ROOT=Path(__file__).resolve().parent.parent
EX=ROOT/'cad/exports/v23'
PREV=ROOT/'cad/exports/v22'
p=Dimensions()

def mesh(path):
    t=trimesh.load_mesh(path)
    assert t.is_watertight and t.is_winding_consistent,path
    shape=m.Manifold(m.Mesh(t.vertices.astype(np.float32),t.faces.astype(np.uint32)))
    assert shape.status()==m.Error.NoError,path
    return shape

def qpoly(q):return Polygon(q)
def area(q):
    q=np.asarray(q)
    return .5*float(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)))
def loops(s,z):return sorted([qpoly(q) for q in s.slice(z).to_polygons() if area(q)<0],key=lambda g:(round(g.centroid.x,3),round(g.centroid.y,3)))
def contours(s,z):
    qs=s.slice(z).to_polygons()
    ext=[qpoly(q) for q in qs if area(q)>0]
    holes=[qpoly(q) for q in qs if area(q)<0]
    return ext,holes

def project_mesh(zf,i):
    x=ET.fromstring(zf.read(f'3D/Objects/object_{i+2}.model'))
    ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
    v=np.array([[float(a.get(k)) for k in 'xyz'] for a in x.findall('.//m:vertex',ns)])
    f=np.array([[int(a.get(k)) for k in ('v1','v2','v3')] for a in x.findall('.//m:triangle',ns)])
    return v,f, m.Manifold(m.Mesh(v.astype(np.float32),f.astype(np.uint32)))

def verify():
    assert replace(p,revision=22,honeycomb=False)==V22
    assert all(np.array_equal(a,b) for a,b in zip(make_dice(p),make_dice(V22)))
    for lid in (False,True):
        vs,fs,pitch=surface_mesh(p,lid)
        e=m.Manifold(m.Mesh(vs.astype(np.float32),fs.astype(np.uint32)))
        assert e.status()==m.Error.NoError
        assert abs(pitch-5.5)<.05
    for w in (3,4):
        for lid in (False,True):
            name=('Lorean' if lid else 'Base')+str(w)
            old,new=mesh(PREV/(name+'.stl')),mesh(EX/(name+'.stl'))
            assert len(new.decompose())==1
            assert np.allclose(old.bounding_box(),new.bounding_box(),atol=.015)
            delta=old-new
            assert delta.volume()>50
            # The actual mesh must only remove material (small triangulation
            # error is allowed at the slightly nonplanar bevels).
            assert (new-old).volume()<1.0
            # Exact internal cavity cross-sections through every height band.
            for z in np.arange(.2,p.half_height+.1,.2):
                before,after=loops(old,z),loops(new,z)
                assert len(before)==len(after),(name,z,len(before),len(after))
                for a,b in zip(before,after):
                    assert a.hausdorff_distance(b)<.025,(name,z,a.hausdorff_distance(b))
            # Magnet protect zone: lower/upper roof stays as designed, while
            # the side and end wall must not be reached by the groove cuts.
            for mt in magnet_tools(p,w,lid):
                bb=mt.bounding_box()
                lo=np.array(tuple(bb.min));hi=np.array(tuple(bb.max))
                buffer=.85
                region=m.Manifold.cube(tuple(hi-lo+2*buffer)).translate(tuple(lo-buffer))
                assert (delta^region).volume()<.001,(name,'magnet wall')
            # Unchanged bottom/top face and hidden lip.
            for z0,z1 in ((-.01,.025),(p.half_height-.015,p.mouth_z+.05)):
                zone=m.Manifold.cube((200,60,z1-z0)).translate((-100,-30,z0))
                assert (delta^zone).volume()<.1,(name,'bed or seam')
            print(name, 'removed',round(delta.volume(),2),'mm³; all pocket sections and magnet shields preserved',flush=True)
            # Record actual thinnest in-plane exterior/inner rim separation.
            if lid:
                wall=[]
                for z in np.arange(p.half_height-1.3,p.half_height,.05):
                    ext,holes=contours(new,z)
                    for h in holes:
                        wall.extend(a.exterior.distance(h.exterior) for a in ext if a.contains(h.representative_point()))
                assert wall and min(wall)>.75, min(wall)
                print('  sampled minimum mating rim',round(min(wall),3),'mm',flush=True)
        b=mesh(EX/f'Base{w}.stl');l=mesh(EX/f'Lorean{w}.stl').rotate((180,0,0)).translate((0,0,2*p.half_height))
        assert (b^l).volume()<.005
        for n in p.dice_names:
            die=mesh(EX/(n+'.stl'))
            assert (die^b).volume()+(die^l).volume()<.005,n
        for x,y in ((.23,0),(0,.23),(-.23,0),(0,-.23)):
            assert (b^l.translate((x,y,0))).volume()<.005
        fname=f'Lorean_V23_CAD_10x{w}x2.3mf'
        with ZipFile(ROOT/'projects'/fname) as now, ZipFile(ROOT/'projects'/fname.replace('V23','V22')) as prev:
            assert now.testzip() is None
            for key in ('Metadata/project_settings.config','Metadata/custom_gcode_per_layer.xml'):
                assert now.read(key)==prev.read(key),key
            root=ET.fromstring(now.read('3D/3dmodel.model'))
            ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
            for i,part in enumerate((b,mesh(EX/f'Lorean{w}.stl'))):
                v,f,s=project_mesh(now,i)
                assert s.status()==m.Error.NoError
                assert abs(s.volume()-part.volume())<.15
                item=root.findall('.//m:item',ns)[i]
                tr=np.array([float(a) for a in item.get('transform').split()])
                placed=v@tr[:9].reshape(3,3)+tr[9:]
                placed[:,0]-=216*i
                assert placed[:,:2].min()>0 and placed[:,:2].max()<180
                assert abs(placed[:,2].min())<1e-5
            ps=ET.fromstring(now.read('Metadata/custom_gcode_per_layer.xml'))
            assert np.allclose([float(a.get('top_z')) for a in ps.findall('.//layer')],[15.8,13.0])
    with tarfile.open(EX/'Lorean_V23_CAD_STEP.tar.xz','r:xz') as z:
        assert set(z.getnames())=={'Base3.step','Base4.step','Lorean3.step','Lorean4.step'}
        for member in z.getmembers():
            assert z.extractfile(member).read().endswith(b'END-ISO-10303-21;\n')
    print('V23 digital geometry, two print projects, protected features and pauses passed.',flush=True)
if __name__=='__main__':verify()
