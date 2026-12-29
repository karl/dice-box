"""Digital checks of a current generated pair and its unsliced print projects."""
from pathlib import Path
from zipfile import ZipFile
from dataclasses import replace
from functools import lru_cache
import argparse
import xml.etree.ElementTree as ET
import manifold3d as m
import numpy as np
import trimesh
from shapely.geometry import Polygon
from parameters import Dimensions, REVISION, design_arguments, from_arguments, slug, hex_size_suffix, lid_interior_suffix
from build import OUT, ROOT, names, load, seats, native
from model import magnet_tools
from texture import sections, surface_mesh, top_cutter_mesh, lattice_pitch, phase
from math import sqrt

def mesh(path):
    t=trimesh.load_mesh(path)
    assert t.is_watertight and t.is_winding_consistent,path
    return load(path)

def project_mesh(zf,i):
    x=ET.fromstring(zf.read(f"3D/Objects/object_{i+2}.model"))
    ns={'m':'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
    v=np.array([[float(a.get(k)) for k in 'xyz'] for a in x.findall('.//m:vertex',ns)])
    f=np.array([[int(a.get(k)) for k in ('v1','v2','v3')] for a in x.findall('.//m:triangle',ns)])
    return v,m.Manifold(m.Mesh(v.astype(np.float32),f.astype(np.uint32)))

def loops(s,z):
    def area(q):return .5*float(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)))
    return sorted([Polygon(q) for q in s.slice(z).to_polygons() if area(q)<0],key=lambda g:(round(g.centroid.x,3),round(g.centroid.y,3)))

@lru_cache(maxsize=1)
def verify_roof_alignment(p):
    """Check both central long-edge groove profiles, before the shell boolean.

    Sample the side envelope's bed edge and the top cutter at the same roof
    edge. Compare the phase (rather than equal depth: the roof fade changes
    groove depth). The chamfer/short-end transitions are intentionally excluded.
    """
    if getattr(p,"study_style",None):
        from verify_bevel import verify_layout
        return verify_layout(p)
    if p.corner==0:
        from verify_square import roof_alignment
        return roof_alignment(p)
    from scipy.signal import correlate, correlation_lags
    v, _, pitch = surface_mesh(p, True)
    vt, ft = top_cutter_mesh(p)
    cutter = trimesh.Trimesh(vt, ft, process=False)
    edge = sections(p, True)[1][0,:,1].max()
    x = np.linspace(-50, 50, 5001)
    for sign in (-1, 1):
        side = v[(abs(v[:,2]) < 1e-7) &
                 (abs(sign*v[:,1]-edge) < .7) & (abs(v[:,0]) < 65)]
        side = side[side[:,0].argsort()]
        side_profile = np.interp(x, side[:,0], edge-sign*side[:,1])
        seg = trimesh.intersections.mesh_plane(cutter, [0,1,0], [0,sign*edge,0])
        pts = seg.reshape(-1,3)
        pts = pts[(pts[:,2] > -.03) & (abs(pts[:,0]) < 65)]
        pts = np.unique(np.round(pts,7), axis=0)
        pts = pts[pts[:,0].argsort()]
        roof_profile = np.interp(x, pts[:,0], pts[:,2])
        def normalized(a): return (a-a.mean())/a.std()
        corr = correlate(normalized(side_profile), normalized(roof_profile),
                         mode="full")/len(x)
        mm = correlation_lags(len(x),len(x))*(x[1]-x[0])
        # Allow only a neighbouring groove, never a full cell displacement.
        nearby = abs(mm)<pitch/2
        best = np.argmax(corr[nearby])
        shift = mm[nearby][best]
        assert corr[nearby][best] > .90 and abs(shift) <= .25, (
            sign, "roof/side groove alignment", shift, corr[nearby][best])
        print(f"Roof edge {sign:+d}: groove profile shift {shift:+.2f} mm",flush=True)


def verify_corner_seam(p,b,cap):
    """Check the tapered clearance and groove centre around both short ends."""
    from seam import seam_geometry, corner_relief
    xy,n,z,_=seam_geometry(p)
    points=(xy+np.roll(xy,-1,axis=0))/2
    normals=(n+np.roll(n,-1,axis=0))/2
    centres=(z+np.roll(z,-1))/2
    active=np.abs(points[:,0])>p.length/2-10
    gap_errors=[]; centre_errors=[]
    for point,normal,target in zip(points[active],normals[active],centres[active]):
        x,y=point+.55*normal
        probe=m.Manifold.cube((.005,.005,2*p.seam_extension)).translate(
            (x-.0025,y-.0025,p.half_height-p.seam_extension))
        bz=(b^probe).bounding_box()[-1]
        lz=(cap^probe).bounding_box()[2]
        gap_errors.append(abs(lz-bz-p.seam_gap-corner_relief(p,point)))
        centre_errors.append(abs((bz+lz)/2-target))
    assert max(gap_errors)<.04,(p,"end/corner seam gap",max(gap_errors))
    assert max(centre_errors)<.25,(p,"end/corner groove centre",max(centre_errors))
    print(f"{len(gap_errors)} end/corner samples: max gap error "
          f"{max(gap_errors):.3f} mm; max centre error {max(centre_errors):.3f} mm",flush=True)


def revised_d4(p):
    return p.d4_orientation=="flat-base" and (p.d4_flat_tilt or abs(p.d4_flat_clearance-.4)>1e-9)

def is_d4_pocket(poly):
    # The D4/D6 web separates the D4 opening from every other cavity, and
    # the two end magnet pockets have centres beyond this interval.
    return -82.5 < poly.centroid.x < -60.4

@lru_cache(maxsize=8)
def seat_tool_mesh(p,index=0):
    bp=replace(p,outside_pattern="none",top="none")
    return native(seats(bp)[1][index])

def is_d20_pocket(poly):
    return 52.5 < poly.centroid.x < 80.0

def verify_seat_slice(p,part,z,index,predicate):
    expected=[Polygon(q) for q in seat_tool_mesh(p,index).slice(z).to_polygons()]
    actual=[q for q in loops(part,z) if predicate(q)]
    assert len(actual)==len(expected),(z,p.dice_names[index],"pocket count",len(actual),len(expected))
    for a,c in zip(actual,expected):
        assert a.hausdorff_distance(c)<.025,(z,p.dice_names[index],"pocket shape",a.hausdorff_distance(c))

def verify_d4_slice(p,part,z):
    verify_seat_slice(p,part,z,0,is_d4_pocket)

def feedback_envelope(die,raise_mm):
    """A top-truncated conservative clearance envelope, based on observed
    low seating height, not an invented change to the pocket-sizing die."""
    if not raise_mm:return die
    x0,y0,z0,x1,y1,z1=die.bounding_box()
    clip=m.Manifold.cube((x1-x0+2,y1-y0+2,z1-z0+1-raise_mm)).translate((x0-1,y0-1,z0-1))
    return die^clip

def verify(p=Dimensions(), mesh_dir=OUT, project_prefix=None):
    mesh_dir=Path(mesh_dir)
    project_prefix=project_prefix or f"DiceBox_V{REVISION}"
    base,lid=names(p)
    if p.outside_pattern=="hexagons" and p.top=="hexagons":
        verify_roof_alignment(replace(p,d4_orientation="point-down"))
    for w in (3,4):
        b=mesh(mesh_dir/(base+str(w)+".stl"))
        l=mesh(mesh_dir/(lid+str(w)+".stl"))
        assert len(b.decompose())==len(l.decompose())==1
        cap=l.rotate((180,0,0)).translate((0,0,2*p.half_height))
        assert (b^cap).volume()<.005,(p,w,"assembly")
        for dx,dy in ((.23,0),(0,.23),(-.23,0),(0,-.23)):
            assert (b^cap.translate((dx,dy,0))).volume()<.005,(p,w,"lip")
        if p.outside_pattern=="hexagons":
            ring=sections(p,False)[1][-1]
            perimeter=np.linalg.norm(np.diff(ring,axis=0),axis=1).sum()
            pitch=lattice_pitch(p,perimeter)
            for sign in (-1,1):
                # +Y is continuous; -Y contains the thumb opening.
                xs=(-60,-40,-20,0,20,40,60) if sign==1 else (-60,-40,40,60)
                for x in xs:
                    if getattr(p,"study_style",None):
                        from bevel_layout import wall_u
                        u=wall_u(p,(x,sign*p.width/2))
                    elif p.corner==0:
                        u=(3+(p.length/2-x)*33/p.length)*pitch if sign==1 else (42+(p.length/2+x)*33/p.length)*pitch
                    else:
                        u=perimeter/4-x if sign==1 else 3*perimeter/4+x
                    ph=(u/pitch-phase(p))%1
                    target=p.half_height+pitch/(4*sqrt(3))*(1-4*min(ph,1-ph))
                    zone=m.Manifold.cube((.005,.005,2*p.seam_extension)).translate(
                        (x-.0025,sign*(p.width/2-.5)-.0025,p.half_height-p.seam_extension))
                    bz=(b^zone).bounding_box()[-1];lz=(cap^zone).bounding_box()[2]
                    assert abs((bz+lz)/2-target)<.02,(p,w,sign,x,"seam tracks groove")
                    assert abs(lz-bz-p.seam_gap)<.02,(p,w,sign,x,"seam gap")
            verify_corner_seam(p,b,cap)
        for lift in (.2,.5,1,2,4,8):
            assert (b^cap.translate((0,0,lift))).volume()<.005,(p,w,"lift",lift)
        for i,name in enumerate(p.dice_names):
            die=mesh(mesh_dir/((("D4_"+slug(p.d4_orientation)) if name=="D4" else name)+".stl"))
            assert (die^b).volume()<.005,(p,w,name,"seat collision",(die^b).volume())
            feedback=getattr(p,"measured_seat_raise",(0.,)*7)[i]
            envelope=feedback_envelope(die,feedback)
            assert (envelope^cap).volume()<.005,(p,w,name,"feedback-based lid clearance",(envelope^cap).volume())
            if feedback and (die^cap).volume()>.005:
                print(f"{name}: uncorrected nominal-height die intersects lid; observed-height envelope clears (physical confirmation required)",flush=True)
            for dz in (1,3,6,12):
                assert (die.translate((0,0,dz))^b).volume()<.005,(name,dz,"insertion")
        from lid_interior import restored_blank
        reference_lid=restored_blank(l,p) if p.lid_interior!="none" else l
        for part,is_lid,oldname in ((b,False,"Base"),(reference_lid,True,"Lorean")):
            old=mesh(ROOT/f"cad/exports/v22/{oldname}{w}.stl")
            for mt in magnet_tools(p,w,is_lid):
                bb=mt.bounding_box()
                lo=np.asarray(tuple(bb.min));hi=np.asarray(tuple(bb.max))
                zone=m.Manifold.cube(tuple(hi-lo+1.7)).translate(tuple(lo-.85))
                assert abs((part^zone).volume()-(old^zone).volume())<.02,(p,w,oldname,"magnet safeguard")
            # Preserve the complete calibrated flat-base D4 cavity too.
            reference=mesh(ROOT/f"cad/exports/v25/Base_FlatBase_None{w}.stl") if not is_lid and p.d4_orientation=="flat-base" else old
            for z in np.arange(.8,p.half_height-(p.seam_extension+.1 if p.outside_pattern=="hexagons" else .1),.2):
                before,after=loops(reference,z),loops(part,z)
                if not is_lid and (revised_d4(p) or getattr(p,"measured_seat_raise",(0.,)*7)[0]):
                    verify_d4_slice(p,part,z)
                    before=[q for q in before if not is_d4_pocket(q)]
                    after=[q for q in after if not is_d4_pocket(q)]
                if not is_lid and getattr(p,"measured_seat_raise",(0.,)*7)[6]:
                    verify_seat_slice(p,part,z,6,is_d20_pocket)
                    before=[q for q in before if not is_d20_pocket(q)]
                    after=[q for q in after if not is_d20_pocket(q)]
                assert len(before)==len(after),(w,oldname,z,len(before),len(after))
                for a,c in zip(before,after):
                    assert a.hausdorff_distance(c)<.025,(w,oldname,z,a.hausdorff_distance(c))
        filename=f"{project_prefix}_{slug(p.d4_orientation)}_{slug(p.outside_pattern)}_{slug(p.top)}{hex_size_suffix(p)}{lid_interior_suffix(p)}_10x{w}x2.3mf"
        with ZipFile(ROOT/"projects"/filename) as z, ZipFile(ROOT/f"projects/Lorean_V23_CAD_10x{w}x2.3mf") as prev:
            assert z.testzip() is None
            for key in ("Metadata/project_settings.config","Metadata/custom_gcode_per_layer.xml"):
                assert z.read(key)==prev.read(key)
            root=ET.fromstring(z.read("3D/3dmodel.model"))
            for i,part in enumerate((b,l)):
                v,s=project_mesh(z,i)
                assert s.status()==m.Error.NoError
                assert abs(s.volume()-part.volume())<.15
                item=root.findall(".//{*}item")[i]
                tr=np.array([float(a) for a in item.get("transform").split()])
                placed=v@tr[:9].reshape(3,3)+tr[9:]
                placed[:,0]-=216*i
                assert placed[:,:2].min()>0 and placed[:,:2].max()<180
                assert abs(placed[:,2].min())<1e-5
            ps=ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
            assert np.allclose([float(a.get("top_z")) for a in ps.findall(".//layer")],[15.8,13.0])
        print(filename,"passed assembly, dice insertion, magnets, pockets and project checks",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    design_arguments(parser)
    verify(from_arguments(parser.parse_args()))

