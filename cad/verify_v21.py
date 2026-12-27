"""V21 compact design: rigid calibrated seats, enclosure, magnet walls, and print projects."""
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import combinations
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import numpy as np
from shapely import Polygon
from shapely.affinity import scale
from build123d import import_step, Pos
from parameters import Dimensions, V20
from dice import make_dice, make_seats
from geometry import box, volume
from model import check_pair, magnet_tools
from verify import mesh
from verify_v18 import signed_area
from verify_v19 import object_mesh

ROOT=Path(__file__).resolve().parent.parent
EX=ROOT/"cad/exports/v21"
p=Dimensions()

def verify():
    prior,current=make_dice(V20),make_dice(p)
    old_dice,old_tools=make_seats(V20)
    dice,tools=make_seats(p)
    dz=p.die_top-V20.die_top
    assert abs(dz+1.6)<1e-7
    assert abs(p.mouth_z-V20.mouth_z-dz)<1e-7
    assert abs(p.fit_floor-V20.fit_floor-dz)<1e-7
    min_floor=min(a[:,2].min() for a in current)
    assert min_floor>=6.4
    # Preserve every facet, seat, and flare by a rigid translation.
    for i,(old,new,a,b) in enumerate(zip(prior,current,old_tools,tools)):
        dx=p.dice_centres[i]-V20.dice_centres[i]
        move=Pos(dx,0,dz)
        assert np.allclose(old+[dx,0,dz],new,atol=1e-7)
        assert abs(a.volume-b.volume)<1e-5
        assert volume((move*a).cut(b))+volume(b.cut(move*a))<1e-4
        print(p.dice_names[i],"unchanged contact geometry, lid clearance",round(p.lid_plane-new[:,2].max(),2),flush=True)
    row_left=current[0][:,0].min()
    row_right=current[-1][:,0].max()
    left_gap=p.length/2+row_left;right_gap=p.length/2-row_right
    assert min(left_gap,right_gap)>11 and abs(left_gap-right_gap)<.05
    print("End-to-die projected clearances",round(left_gap,2),round(right_gap,2),"mm",flush=True)
    for a,b in zip(current,current[1:]):
        assert b[:,0].min()-a[:,0].max()>1.5
    # The full projected dice must fit within the lid cavity, including
    # while moving through it during closing/opening.
    all_vertices=np.vstack(current)
    assert np.abs(all_vertices[:,0]).max()<p.cavity_length/2-1.
    assert np.abs(all_vertices[:,1]).max()<p.cavity_width/2-1.
    clipped=[t.intersect(box(p.length,p.width,0,p.mouth_z)) for t in tools]
    for a,b in combinations(clipped,2):
        assert volume(a.intersect(b))<1e-6
    with TemporaryDirectory() as tmp, ZipFile(EX/"Lorean_V21_CAD_STEP.zip") as z:
        assert z.testzip() is None
        for w in (3,4):
            parts=[]
            for name in (f"Base{w}",f"Lorean{w}"):
                path=Path(tmp)/(name+".step");path.write_bytes(z.read(path.name))
                part=import_step(path)
                assert part.is_valid and len(part.solids())==1
                stl=mesh(EX/(name+".stl"))
                assert stl.volume()>0 and len(stl.decompose())==1
                assert abs(stl.volume()-part.volume)<.6
                bb=part.bounding_box()
                assert np.allclose([bb.size.X,bb.size.Y,bb.min.Z,bb.max.Z],
                    [p.length,p.width,0,p.mouth_z if name.startswith("Base") else p.half_height],atol=1e-4)
                parts.append((part,stl))
            (base,b),(lid,l)=parts
            cap=check_pair(p,base,lid,dice)
            assert (b^l.rotate((180,0,0)).translate((0,0,2*p.half_height))).volume()<.001
            # Actual printed mouth loops: seven individually closed,
            # symmetric pockets, separated by at least 2.4 mm.
            for h in (p.mouth_z-.15,p.mouth_z-.9):
                loops=b.slice(h).to_polygons()
                holes=sorted([Polygon(a) for a in loops if signed_area(a)<0 and abs(Polygon(a).centroid.x)<p.cavity_length/2],key=lambda a:a.centroid.x)
                assert len(holes)==7,(h,len(holes))
                for poly in holes:
                    assert poly.is_valid and poly.hausdorff_distance(scale(poly,1,-1,origin=(0,0)))<.015
                web=min(a.distance(c) for a,c in zip(holes,holes[1:]))
                assert web>=2.4,(h,web)
                print(f"{w} mm magnets: rim web at Z={h:.2f}: {web:.3f} mm",flush=True)
            # Each magnet must be enclosed; ensure the entire 1 mm
            # side-wall shell and 0.4 mm floor / nearly full cap are solid.
            # Guard checks use the native final geometry, not just bounds.
            for part,is_lid in [(base,False),(lid,True)]:
                for m in magnet_tools(p,w,is_lid):
                    bb=m.bounding_box()
                    guard=box(bb.size.X+2,bb.size.Y+2,bb.min.Z-.4,
                              bb.max.Z+(.55 if is_lid else .35),
                              (bb.min.X+bb.max.X)/2,(bb.min.Y+bb.max.Y)/2)
                    wall=guard.cut(m)
                    missing=volume(wall.cut(part))
                    assert missing<.002,(w,is_lid,missing)
                    assert volume(part.intersect(m))<1e-6
            for name,d in zip(p.dice_names,dice):
                dd=mesh(EX/(name+".stl"))
                assert (b^dd).volume()+(l.rotate((180,0,0)).translate((0,0,2*p.half_height))^dd).volume()<.001
                # Full path of die upward through the lid cavity and
                # vertical insertion through its swept pocket.
                for m in magnet_tools(p,w,False):
                    assert volume(d.intersect(m))<1e-6
            with ZipFile(ROOT/"projects"/f"Lorean_V21_CAD_10x{w}x2.3mf") as mf:
                assert mf.testzip() is None
                items=ET.fromstring(mf.read("3D/3dmodel.model")).findall(".//{*}build/{*}item")
                assert len(items)==2
                for i,item in enumerate(items):
                    o=object_mesh(mf,f"3D/Objects/object_{i+2}.model")
                    assert len(o.decompose())==1
                    assert abs(o.volume()-parts[i][1].volume())<.1
                    t=np.array(list(map(float,item.get("transform").split())))
                    assert np.allclose(t[:9],np.eye(3).ravel())
                    bb=o.translate(tuple(t[-3:])).bounding_box()
                    assert bb[0]>216*i and bb[3]<180+216*i and bb[1]>0 and bb[4]<180 and abs(bb[2])<.001
                pauses=ET.fromstring(mf.read("Metadata/custom_gcode_per_layer.xml"))
                assert [n.get("top_z") for n in pauses.findall("plate/layer")]==["15.8","13.0"]
            print(w,"mm magnet variant: native and print geometry, enclosure, 1 mm magnet side walls, pauses & plate verified",flush=True)
    print("V21 compact geometry checks passed.",flush=True)
if __name__=="__main__":verify()
