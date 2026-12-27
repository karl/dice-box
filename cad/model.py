"""Parametric V16-style case; build123d/OpenCascade solids, no STL inputs."""
import numpy as np
from build123d import Pos, Rot, Face, Solid
from shapely.geometry import MultiPoint, Polygon
from shapely.geometry.polygon import orient
from shapely import affinity
from geometry import box, wire, loft, polyhedron, solid, volume
from parameters import Dimensions
from dice import make_seats

def octagon(x,y,cx,cy,z):
    return [(x,y-cy,z),(x-cx,y,z),(-x+cx,y,z),(-x,y-cy,z),
            (-x,-y+cy,z),(-x+cx,-y,z),(x-cx,-y,z),(x,-y+cy,z)]

def profile(p,inset,z):
    c=p.corner-.585786*inset
    return octagon(p.length/2-inset,p.width/2-inset,c,c,z)

def tapered_shell(p,lid=False):
    # V16's slightly irregular scanned bevel is replaced by symmetric ruled
    # profiles measured from the reference exterior, not imported mesh faces.
    x,y=p.length/2,p.width/2
    start = (0,2.8625,2.717,5.51,5.23) if lid else (0,2.275,2.156,6.69,6.34)
    sections=[start,(.55,2.282,2.171,6.09,5.77),
              (2.71,0,0,8.37,7.94),(6.82,0,0,p.corner,p.corner),
              (p.half_height,0,0,p.corner,p.corner)]
    return solid(loft([octagon(x-dx,y-dy,cx,cy,z) for z,dx,dy,cx,cy in sections]),"outer shell")

def thumb_grip(p,sign):
    y=p.width/2
    w=p.grip_half_width
    points=[]
    # Original V5/V16 shallow trapezoidal grip, with a 45 degree lower ramp.
    for z,yy,ww in [(p.grip_start,y,w-4.522),
                     (p.grip_ramp_end,y-p.grip_depth,w-5.477),
                     (p.half_height,y-p.grip_depth,w-1.910),
                     (p.half_height,y,w)]:
        points.extend((sx*ww,sign*dy,z) for sx in (-1,1) for dy in (yy,y+4))
    return polyhedron(points)

def magnet_tools(p,w,lid):
    if w<=0:raise ValueError("magnet width must be positive")
    top=(p.half_height-p.lid_stop_depth-p.lid_magnet_roof
         if lid else p.mouth_z-p.base_magnet_roof)
    bottom=top-p.magnet_thickness-p.magnet_clearance
    return [box(w+p.magnet_clearance,p.magnet_length+p.magnet_clearance,bottom,top,x,y)
            for x in (-p.magnet_x,p.magnet_x) for y in (-p.magnet_y,p.magnet_y)]

def make_base(p,tools,width):
    # Low alignment boss continues the internal solid base up past the visible seam.
    lip=loft([profile(p,p.lip_inset,p.half_height-.02),
              profile(p,p.lip_inset,p.mouth_z-.3),
              profile(p,p.lip_inset+p.lip_tip_bevel,p.mouth_z)])
    body=tapered_shell(p).fuse(lip)
    body=body.cut(thumb_grip(p,-1),
                  box(p.grip_break_width,6,p.half_height,p.mouth_z+.1,0,-p.width/2+1.466))
    body=solid(body.cut(*tools,*magnet_tools(p,width,False)),"base")
    from texture import textured
    return textured(body,p,False)

def engraving_tools(p):
    from artwork import art
    cuts=affinity.scale(art,p.engraving_scale,-p.engraving_scale,origin=(0,0)).simplify(.025)
    tools=[]
    for region in getattr(cuts,"geoms",[cuts]):
        region=orient(region)
        if region.area<.002:continue
        outer=wire([(x,y,-.2) for x,y in list(region.exterior.coords)[:-1]])
        holes=[wire([(x,y,-.2) for x,y in list(h.coords)[:-1]]) for h in region.interiors if Polygon(h).area>1.05]
        face=Face(outer,holes)
        assert face.is_valid
        tools.append(Solid.extrude(face,(0,0,p.engraving_depth+.2)))
    return tools

def make_lid(p,width,engrave=True,art_tools=None):
    # The inside roof is a clean flat plane at the existing V16 headroom datum;
    # original inherited interior icons are intentionally not re-created.
    body=tapered_shell(p,True)
    fit_inset=p.lip_inset-p.alignment_clearance
    z=p.half_height-p.lid_stop_depth
    recess=loft([profile(p,fit_inset,z),
                 profile(p,fit_inset,p.half_height-.31),
                 profile(p,fit_inset-p.lid_entry_bevel,p.half_height+.1)])
    core=box(p.cavity_length,p.cavity_width,p.lid_roof,p.half_height+.1)
    body=body.cut(core,recess)
    # Stop the rim recess behind the thumb grip, leaving a solid landing.
    body=body.fuse(box(54,2.7,p.half_height-1.6,p.half_height,0,p.width/2-1.686))
    body=solid(body.cut(thumb_grip(p,1),*magnet_tools(p,width,True)),"plain lid")
    if engrave:
        body=solid(body.cut(*(art_tools if art_tools is not None else engraving_tools(p))),"engraved lid")
    from texture import textured
    return textured(body,p,True)

def fit_mask(p, t, blank, z):
    """Exact existing tapered footprint for one seat, before adding bridges."""
    c=solid(t.intersect(blank),"clipped pocket")
    points=np.array([tuple(v)[:2] for v in c.vertices()])
    outline=MultiPoint(points).convex_hull.buffer(p.test_margin,quad_segs=6)
    foot=outline.buffer(-p.test_taper_height*p.test_taper_slope)
    hi=np.asarray(outline.exterior.coords[:-1])
    low=np.asarray(foot.exterior.coords[:-1])
    mask=polyhedron(np.vstack([np.c_[low,np.full(len(low),z)],
         np.c_[hi,np.full(len(hi),z+p.test_taper_height)],
         np.c_[hi,np.full(len(hi),p.mouth_z+.01)]]))
    x0,_,x1,_=outline.bounds
    return mask,(x0+x1)/2

def make_fit_group(p,tools,idx):
    left,right,z=p.test_ranges[idx]
    centre=(left+right)/2
    blank=box(right-left,30.6,z,p.mouth_z,centre)
    group=tools[:3] if idx==0 else tools[3:]
    masks=[]; centres=[]
    for t in group:
        mask,cx=fit_mask(p,t,blank,z)
        masks.append(mask)
        centres.append(cx)
    masks.append(box(centres[-1]-centres[0],p.test_bridge_width,z,z+p.test_bridge_height,(centres[0]+centres[-1])/2))
    shape=solid(blank.intersect(solid(masks[0].fuse(*masks[1:]),"test mask")).cut(*group),"fit test")
    return Pos(-centre,0,-z)*shape

def assembled_lid(p,lid):
    return Pos(0,0,2*p.half_height)*Rot(180,0,0)*lid

def check_pair(p,base,lid,dice):
    cap=assembled_lid(p,lid)
    assert volume(base.intersect(cap))<1e-4,"base/lid collision"
    for n,d,drop in zip(p.dice_names,dice,p.seat_drops):
        assert volume(base.intersect(d))<1e-4,n+" base collision"
        assert volume(cap.intersect(d))<1e-4,n+" lid collision"
        assert abs(d.bounding_box().max.Z-(p.die_top-drop))<1e-5
    for dx,dy in ((.23,0),(0,.23)):
        assert volume(base.intersect(Pos(dx,dy,0)*cap))<1e-4,"lip clearance"
    return cap

