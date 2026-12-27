"""Verify orientation-only revision: shapes, symmetry, spacing, and print projects."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
from scipy.spatial.distance import cdist,pdist
from scipy.spatial import ConvexHull
from shapely import Polygon
from shapely.affinity import scale
from build123d import import_step
from parameters import Dimensions, V17
from dice import make_dice
from verify import mesh
from geometry import volume
from model import make_seats, make_base, magnet_tools

ROOT=Path(__file__).resolve().parent.parent
EX=ROOT/"cad/exports/v18"
p=Dimensions()

def signed_area(vertices):
    x,y=vertices.T
    return np.sum(x*np.roll(y,-1)-y*np.roll(x,-1))/2

def verify_mouths(base):
    # Actual printed geometry just below the rim and its flare. Ignore the
    # asymmetric outer perimeter/ thumb opening; the seven pocket loops
    # must each mirror about the case's y=0 longitudinal centreline.
    for z in (p.mouth_z-.15,p.mouth_z-.9):
        loops=base.slice(z).to_polygons()
        holes=sorted([Polygon(x) for x in loops if signed_area(x)<0 and abs(Polygon(x).centroid.x)<p.cavity_length/2],
                     key=lambda a:a.centroid.x)
        assert len(holes)==7,(z,len(holes))
        for name,poly in zip(p.dice_names,holes):
            assert poly.is_valid
            mirror=scale(poly,xfact=1,yfact=-1,origin=(0,0))
            error=poly.hausdorff_distance(mirror)
            assert error<.015,(name,z,error)
            if name!="D6":
                # A point (rounded only by the mouth flare) faces left.
                pts=np.asarray(poly.exterior.coords)
                tip=pts[pts[:,0]<pts[:,0].min()+.025]
                assert np.max(abs(tip[:,1]))<.35,(name,z,tip)
            print(name,"mouth at",round(z,2),"symmetry error",round(error,5),"mm",flush=True)
        smallest=min(a.distance(b) for a,b in zip(holes,holes[1:]))
        assert smallest>1.,(z,smallest)
        print("Smallest separating web at",round(z,2),round(smallest,3),"mm",flush=True)

def verify():
    old,new=make_dice(V17),make_dice(p)
    for n,a,b,drop in zip(p.dice_names,old,new,p.seat_drops):
        # A rigid XY transform leaves all 3D vertex-pair distances and all
        # individual vertex heights unchanged, unlike span-based measures.
        assert np.allclose(np.sort(pdist(a)),np.sort(pdist(b)),atol=1e-6)
        assert np.allclose(a[:,2],b[:,2],atol=1e-8)
        assert abs(b[:,2].max()-(p.die_top-drop))<1e-5,n
        assert np.min(cdist(b,b*[1,-1,1]),axis=1).max()<.0001,n
        print(n,"unchanged dimensions/depth, mirrored about Y=0",flush=True)
    dice,tools=make_seats(p)
    from itertools import combinations
    # No two seat tools intersect within the base. Their swept upper
    # geometry may meet above the part but the actual cavities cannot.
    from geometry import box
    clip=box(p.length,p.width,0,p.mouth_z)
    seat_parts=[tool.intersect(clip) for tool in tools]
    for (i,a),(j,b) in combinations(enumerate(seat_parts),2):
        assert volume(a.intersect(b))<1e-5,(p.dice_names[i],p.dice_names[j])
    with ZipFile(EX/"Lorean_V18_CAD_STEP.zip") as steps, TemporaryDirectory() as tmp:
        assert steps.testzip() is None
        for w in (3,4):
            base=make_base(p,tools,w)
            oldbase=mesh(ROOT/"cad/exports/v17"/f"Base{w}.stl")
            b=mesh(EX/f"Base{w}.stl")
            assert len(b.decompose())==1
            assert abs(base.volume-b.volume())<.5
            assert b.bounding_box()==oldbase.bounding_box()
            verify_mouths(b)
            lid_path=f"Lorean{w}.stl"
            assert (EX/lid_path).read_bytes()==(ROOT/"cad/exports/v17"/lid_path).read_bytes()
            l=mesh(EX/lid_path).rotate((180,0,0)).translate((0,0,2*p.half_height))
            assert (b^l).volume()<1e-3
            for i,(n,d,drop) in enumerate(zip(p.dice_names,dice,p.seat_drops)):
                assert volume(base.intersect(d))<1e-4,n
                dm=mesh(EX/(n+".stl"))
                assert (b^dm).volume()+(l^dm).volume()<1e-3
                if drop:
                    assert (l^dm.translate((0,0,drop))).volume()<1e-3
                for m in magnet_tools(p,w,False):
                    assert volume(seat_parts[i].intersect(m))<1e-6,n
            for tool in magnet_tools(p,w,False):
                assert volume(base.intersect(tool))<1e-6
            path=Path(tmp)/(f"Base{w}.step")
            path.write_bytes(steps.read(path.name))
            native=import_step(path)
            assert native.is_valid and len(native.solids())==1
            assert abs(native.volume-base.volume)<.001
            with ZipFile(ROOT/"projects"/f"Lorean_V18_CAD_10x{w}x2.3mf") as z, \
                 ZipFile(ROOT/"projects"/f"Lorean_V17_CAD_10x{w}x2.3mf") as prev:
                assert z.testzip() is None
                for filename in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml","3D/Objects/object_3.model"):
                    assert z.read(filename)==prev.read(filename),filename
                pauses=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
                assert [x.get("top_z") for x in pauses.findall("plate/layer")]==["17.4","14.6"]
                assert z.read("3D/Objects/object_2.model")!=prev.read("3D/Objects/object_2.model")
            print(f"Verified {w} mm magnet version",flush=True)
    print("V18 geometry, symmetry, fit and pause checks passed.",flush=True)

if __name__=="__main__":
    verify()
