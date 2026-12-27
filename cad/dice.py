"""V16 polyhedral dice geometry and insertion pockets as build123d solids."""
from itertools import product
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from geometry import polyhedron, box, solid

def canonical_vertices():
    g=(1+np.sqrt(5))/2
    pairs=list(product([-1.,1.],repeat=2))
    cube=np.array(list(product([-1.,1.],repeat=3)))
    ico=np.array([np.roll([0,a,g*b],i) for a,b in pairs for i in range(3)])
    # Preserve V16 ordering for deterministic contact-face orientation.
    dod=np.vstack((cube,[np.roll([0,a/g,g*b],i) for a,b in pairs for i in range(3)]))
    tet=cube[cube.prod(1)>0]
    octa=np.vstack((np.eye(3),-np.eye(3)))
    p=11.5
    z=p*np.tan(np.pi/10)**2
    rad=(p-z)*8.2/np.sqrt(p*p-8.2**2)
    ten=np.array([[0,0,p],[0,0,-p]]+[[rad*np.cos(i*np.pi/5),rad*np.sin(i*np.pi/5),z*(-1)**i] for i in range(10)])
    return [tet,cube,octa,ten,ten,dod,ico]

def orient(v,h):
    normal=ConvexHull(v).equations[0,:3]
    r=Rotation.align_vectors([[0,0,-1]],[normal])[0].apply(v)
    r[:,2]-=r[:,2].min()
    r*=h/r[:,2].max()
    def spin(a):
        return Rotation.from_euler("z",a,degrees=True).apply(r)
    r=min((spin(a) for a in np.linspace(0,180,1801)),key=lambda v:round(np.ptp(v[:,0]),5)+.0001*np.ptp(v[:,1]))
    r[:,:2]-=(r[:,:2].min(0)+r[:,:2].max(0))/2
    return r.round(5)

def disk(r,n=24):
    t=np.arange(n)*2*np.pi/n
    return np.c_[np.cos(t)*r,np.sin(t)*r,np.zeros(n)]

def make_dice(p):
    verts=[orient(v,h) for v,h in zip(canonical_vertices(),p.dice_heights)]
    verts[0]=verts[0][:,[1,0,2]]
    verts[0][:,2]=p.dice_heights[0]-verts[0][:,2]
    verts[1][:,0]*=-1
    result=[]
    for v,x,drop,reduce in zip(verts,p.dice_centres,p.seat_drops,p.width_reductions):
        span=max(np.ptp(v[:,0]),np.ptp(v[:,1]))
        if not 0 <= reduce < span:
            raise ValueError("Invalid die width reduction")
        if reduce:
            v=v*(1-reduce/span)
        # Keep the intended top fixed while scaling the whole die. Explicit
        # seating-depth corrections are applied only where measured.
        result.append(v+[x,0,p.die_top-drop-v[:,2].max()])
    return result

def make_seats(p):
    dice=[]; tools=[]
    for n,v,h in zip(p.dice_names,make_dice(p),p.dice_heights):
        die=polyhedron(v)
        dice.append(die)
        points=(np.vstack([v,v+[0,0,21]])[:,None,:]+disk(p.seat_clearance)).reshape(-1,3)
        tool=polyhedron(points)
        if n=="D4" and p.plain_d4:
            tool=die
        elif n=="D4":
            # Upright point-down pocket: supporting facets, point relief and ridge relief.
            tip=v[v[:,2].argmin()]
            foot=tip.copy();foot[2]-=1.0
            r=disk(1.85,48)+foot
            cylinder=polyhedron(np.vstack([r,r+[0,0,12]]))
            tool=die.fuse(cylinder)
            for corner in v[v[:,2]>p.die_top-.8]:
                ridge=polyhedron(np.vstack([disk(.65)+tip,disk(.65)+corner,disk(.65)+tip+[0,0,h]]))
                tool=tool.fuse(ridge)
            tool=solid(tool,"D4 seat")
        tool=flare_seat(p,tool,n)
        tools.append(tool)
    return dice,tools


def flare_seat(p, tool, name):
    """Flare only the last 0.8 mm of the mouth, keeping its lower seat."""
    upper=tool.intersect(box(p.length,p.width,p.mouth_z-p.flare_height,p.mouth_z))
    pts=np.array([tuple(v) for v in upper.vertices()])
    edge=pts[pts[:,2]>p.mouth_z-1e-5]
    flare=polyhedron(np.vstack([pts,(edge[:,None,:]+disk(p.mouth_flare)).reshape(-1,3)]))
    return solid(tool.fuse(flare),name+" seat")
