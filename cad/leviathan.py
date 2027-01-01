"""Eldritch Leviathan. One hand-routed relief in developed millimetres.

Across is box X. Down runs from the back wall across the roof to the grip.
Each path lists its root radius, twist phase and spline control points in
drawing order. Later arms pass over earlier ones.
"""
from functools import lru_cache
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

NAME = 'EldritchLeviathan'
ARMS = [
    (3.6, 2.3, [(-8,9),(-18,17),(-27,32),(-21,41),(-14,42),(-9,40)]),
    (4.3, .9, [(7,-6),(22,-22),(22,-35),(17,-41),(13,-37),(16,-34)]),
    (5.6, 2, [(0,-6),(12,-24),(8,-38),(-8,-41),(-22,-32),(-38,-35),
              (-50,-44),(-68,-39),(-76,-30),(-71,-23),(-65,-25),(-66,-22)]),
    (5, 4, [(-8,-2),(-24,-9),(-43,-5),(-57,-18),(-71,-21),(-81,-11),
            (-79,5),(-68,12),(-61,9),(-60,3),(-65,1),(-67,5)]),
    (5.8, 1.2, [(3,-2),(25,-5),(35,-18),(32,-32),(46,-42),(65,-39),
                 (78,-28),(82,-10),(75,-5),(70,-11),(73,-15)]),
    (4.8, 2.7, [(3,4),(14,15),(35,16),(56,4),(69,12),(79,29),(75,40),
                (65,40),(62,34),(67,30),(70,33)]),
    (6.3, 3.8, [(-6,7),(-24,17),(-32,31),(-45,42),(-60,38),(-62,26),
                (-50,16),(-39,19),(-40,26),(-47,28),(-50,24),(-46,22)]),
    (4.4, 1, [(-3,5),(-17,11),(-38,9),(-57,5),(-71,17),(-80,31),
              (-75,42),(-65,43),(-62,39)]),
    (5.4, .4, [(2,-5),(21,-15),(40,-9),(58,-12),(65,-25),(56,-33),
               (46,-30),(44,-22),(51,-18),(56,-23),(52,-26),(50,-23)]),
    (5, 2.4, [(-4,-8),(-17,-20),(-34,-26),(-51,-28),(-67,-38),
              (-80,-37),(-84,-27),(-79,-23)]),
    (6.8, .8, [(-5,-3),(-21,-5),(-33,-15),(-46,-14),(-52,-2),(-59,4),
               (-71,0),(-70,-9),(-63,-12),(-59,-8),(-62,-5)]),
    (5.5, 4.9, [(0,4),(13,6),(28,1),(43,4),(50,15),(46,31),(34,42),
                (20,42),(14,39),(7,42),(-7,42),(-12,39)]),
    (4.6, 3.1, [(6,4),(22,14),(32,27),(46,35),(60,28),(60,17),
                (52,14),(47,21),(51,25),(55,22)]),
    (4.2, 5.6, [(-8,-6),(-15,-18),(-13,-30),(-2,-34),(4,-26),
                (-1,-20),(-7,-23),(-5,-27)]),
    (4.4, .2, [(-7,4),(-20,6),(-35,0),(-44,4),(-43,12),(-36,13),(-33,8),(-38,7)]),
    (4.1, 1.7, [(8,0),(24,-6),(38,-4),(54,1),(72,-1),(82,6),
                (81,15),(75,17),(73,12),(77,10)]),
]
ENDS = [
    [(3.4,1,[(-14,11),(-5,7),(4,8),(10,2),(8,-6),(1,-9),(-6,-6),
             (-7,0),(-2,3),(3,0),(1,-3),(-1,-2)]),
     (2.3,4,[(13,-13),(6,-12),(-3,-14),(-11,-10),(-11,-5)])],
    [(3.1,3,[(12,14),(7,6),(0,4),(-7,7),(-9,12),(-4,14),(-1,10),(-4,9)]),
     (3.6,.4,[(-14,3),(-6,0),(-7,-7),(-1,-12),(8,-10),(10,-4),(6,0),(1,-2),(2,-6),(5,-5)])],
]


def sat(v):
    return np.clip(v,0,1)


def ridge(v,w):
    return np.exp(-(v/w)**2)


def arm(z,x,y,radius,phase,path):
    p = np.array(path)
    length = np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    curve = CubicSpline(length,p,bc_type='natural')
    t = np.linspace(0,length[-1],int(length[-1]*24))
    route = curve(t)
    s = np.r_[0,np.linalg.norm(np.diff(route,axis=0),axis=1).cumsum()]
    width = .58+(radius-.58)*(1-s/s[-1])**.78
    # Rotate the underside into view, spacing cups by arc length and
    # reducing their diameter as the arm curls to a fine tip.
    turns = np.sin(.088*s+phase+.55*np.sin(.14*s))
    pitch = np.clip(width*1.14,2,5.1)
    cycles = np.cumsum(np.diff(s,prepend=0)/pitch)
    dist,idx = cKDTree(route).query(np.stack([x,y],-1),distance_upper_bound=radius+.6)
    mask = dist < radius+.55
    i = idx[mask]
    dx,dy = (np.stack([x[mask],y[mask]],-1)-route[i]).T
    tangent = curve(t[i],1)
    side = np.sign(tangent[:,0]*dy-tangent[:,1]*dx)
    w = width[i]
    v = dist[mask]*side/w
    turn = turns[i]
    skin = .31+.55*np.sqrt(sat(1-v*v))-.19*ridge(abs(v)-.81,.085)
    skin += .075*ridge(v+.63*turn,.14)
    skin -= .10*ridge(abs(v)-.62,.06)*sat(abs(turn)*2)
    for row in (-1,1):
        spacing = sat((w-2.6)/1.35)
        show = sat((w-1.12)/.82)
        if row < 0:
            show *= spacing
        offset = .43*turn+row*.31*spacing
        along = ((cycles[i]+.23*row*spacing+.5)%1-.5)*pitch[i]
        size = np.minimum(.44*pitch[i],w*(.49-.19*spacing))
        r = np.hypot(along/size,(v-offset)*w/(size*.85))
        skin += show*(.23*ridge(r-.85,.27)-.67*ridge(r,.58)-.14*ridge(r-1.28,.16))
    # An incised outline separates crossing limbs.
    old = z[mask]
    z[mask] = old*sat((dist[mask]-w)/.49)+skin*sat((w-dist[mask])/.48)


def eye(z,x,y):
    # Raised almond-shaped lids, ribbed iris, inset vertical pupil.
    u = x+3
    v = y+.09*u
    opening = 8.6*(1-(u/15)**2)-abs(v)
    r = np.hypot(u,v)
    a = np.arctan2(v,u)
    iris = .68+.14*np.cos(30*a+.48*r)*ridge(r-6,1.8)+.23*ridge(r-7.65,.4)
    iris -= .46*ridge(r-8.53,.45)
    slit = abs(u)+.069*v*v-2.14
    inside = .08+.76*sat((r-8.7)/3)+iris*sat((9.3-r)/1.2)*sat(slit/.69)
    inside += .21*ridge(slit-.78,.35)
    brow = .18+.84*ridge(opening+1.72,1.04)+.55*ridge(opening+4,.78)
    a = sat((opening+5.7)/1.45)
    return (1-a)*z+a*np.where(opening>0,inside*sat(opening/.84),brow)


@lru_cache(maxsize=3)
def field(panel=0):
    span = 88 if not panel else 15
    height = 47 if not panel else 18
    x,y = np.meshgrid(np.arange(-6*span,6*span+1)/6,np.arange(-6*height,6*height+1)/6)
    z = np.zeros_like(x)
    for args in (ENDS[panel-1] if panel else ARMS):
        arm(z,x,y,*args)
    if not panel:
        z = eye(z,x,y)
    z = gaussian_filter(z,.83)
    crest = .80 if panel else .71+.21*sat((abs(y)-14.75)/3)
    return sat(z/crest)


def leviathan(x,y,panel=0):
    z = field(panel)
    return map_coordinates(z,[y*6+z.shape[0]//2,x*6+z.shape[1]//2],order=1)
