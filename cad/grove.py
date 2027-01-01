"""Three continuous botanical reliefs drawn on the unfolded box, in mm."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline

GROVE = {"Briarwood": .65, "MoonGrove": .65, "Oakfall": .7}


def crown(d):
    return np.sqrt(np.clip(1-d*d, 0, 1))


def grove(kind, x, y):
    rng = np.random.default_rng({"Briarwood": 106, "Oakfall": 230, "MoonGrove": 59}[kind])
    z = np.zeros_like(x)
    oak = kind == "Oakfall"
    moon = kind == "MoonGrove"

    def patch(cx, cy, radius):
        rows = abs(y[:,0]-cy) < radius
        i = np.flatnonzero(rows)
        j = np.flatnonzero(abs(x[0]-cx) < radius)
        if not len(i) or not len(j):
            return z[:0,:0], x[:0,:0], y[:0,:0]
        sl = np.s_[i[0]:i[-1]+1, j[0]:j[-1]+1]
        return z[sl], x[sl]-cx, y[sl]-cy

    def fruit(cx, cy, angle):
        a, u, v = patch(cx, cy, 6)
        p = u*np.cos(angle)+v*np.sin(angle)
        q = v*np.cos(angle)-u*np.sin(angle)
        if oak:
            nut = crown(np.hypot(p/4.4, q/2.65))
            cap = crown(np.hypot((p+2.1)/1.96, q/3.1))
            a[:] = np.maximum(a, np.where(p < -.55, cap, nut*.94)*(.97-.48*crown((p+.55)/.54)))
        else:
            for h,k in [(-1,-1.5),(-.6,1.65),(1.95,0)]:
                a[:] = np.maximum(a, crown(np.hypot(p-h,q-k)/1.51))

    def leaf(cx, cy, angle, length, width):
        a, u, v = patch(cx, cy, length+1)
        t = (u*np.cos(angle)+v*np.sin(angle))/length
        s = np.clip(t, 0, 1)
        b = np.abs(v*np.cos(angle)-u*np.sin(angle)-rng.uniform(-.32,.32)*width*np.sin(np.pi*s))
        w = width*np.sin(np.pi*s)**.8
        if oak:
            w *= (.89+.32*s)*(.87+.18*np.cos(8*np.pi*s))
        edge = np.clip((w-b)/.84,0,1)
        vein = crown(b/.52)
        if oak:
            vein = np.maximum(vein,.70*crown(((s*length-.66*b+2)%4-2)/.50))
        blade = edge*(.94-.14*b/width-.50*vein*np.clip((.91-t)*8,0,1))
        # Cut a slim outline where leaves overlap.
        rim = np.clip((w-b+1.05)/.72,0,1)*np.clip(np.minimum(t,1-t)*16,0,1)
        a[:] = np.maximum(a*(1-.75*rim), blade)

    def branch(nodes, step, size, radius):
        nodes = np.array(nodes)
        arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(nodes,axis=0),axis=1))]
        curve = CubicSpline(arc,nodes)
        samples = np.linspace(0,arc[-1],int(arc[-1]*10))
        pts = curve(samples)
        d, idx = cKDTree(pts).query(np.stack((x,y),-1),distance_upper_bound=3)
        z[:] = np.maximum(z,crown(d/(radius*(1-.52*idx/len(pts)))))
        pos, side = step*.35, 1
        while pos < arc[-1]-3:
            here = curve(pos)
            dx, dy = curve(pos,1)
            heading = np.arctan2(dy,dx)
            angle = heading+side*rng.uniform(.58,1.38)
            length = size*rng.uniform(.68,1.24)
            tip = here+length*np.array([np.cos(angle),np.sin(angle)])
            if not moon or np.linalg.norm(tip)>14:
                if rng.random()<.19 and not moon:
                    fruit(*(here+3.6*np.array([np.cos(angle),np.sin(angle)])),angle)
                else:
                    leaf(*here,angle,length,length*rng.uniform(.26,.37))
            side *= -1
            pos += step*rng.uniform(.69,1.29)

    if moon:
        for sign in (-1,1):
            branch([(sign*a,sign*b) for a,b in
                    [(89,8),(68,-2),(47,5),(28,-4),(15,-10),(3,-14),(-10,-12),(-17,-4)]],5.5,10,1.55)
        r = np.hypot(x,y)
        crescent = np.minimum(10-r,np.hypot(x-4.3,y+1.8)-8.45)
        z[:] = np.where(r < 12, np.clip(crescent/1.1,0,1), z)
        z[:] = np.maximum(z,crown((r-12.3)/.79))
        for cx,cy,w in [(4,0,4),(18,1,3.5),(-21,-4,3),(51,-8,3.8),
                        (-57,9,3.4),(76,-8,2.7),(-78,-9,3),(-38,-11,2.5)]:
            a,u,v = patch(cx,cy,w+1)
            a[:] = np.maximum(a,np.clip(2.6*(1-(np.abs(u)**.7+np.abs(v)**.7)/w**.7),0,1))
    elif oak:
        branch([(-90,-6),(-62,3),(-39,-5),(-13,4),(14,-3),(34,1),(58,6),(89,-3)],8,16,1.7)
    else:
        branch([(-89,8),(-66,-5),(-40,1),(-15,-8),(8,5),(35,-5),(54,3),(90,-6)],5,11,1.6)
        branch([(88,9),(63,5),(34,10),(14,3),(-11,8),(-40,-3),(-65,5),(-87,-8)],6,9,1.05)
    # Independent side boughs dip across the bevels and around the grip.
    for nodes in [
        [(-90,-32),(-69,-19),(-44,-27),(-14,-18),(12,-25),(38,-15),(68,-22),(90,-16)],
        [(90,-35),(58,-31),(21,-39),(-4,-33),(-37,-38),(-61,-30),(-89,-41)],
        [(90,26),(61,16),(40,24),(17,17),(-15,19),(-48,15),(-68,27),(-91,19)],
        [(-90,38),(-61,34),(-37,40),(2,35),(34,39),(61,30),(90,40)]]:
        branch(nodes,7 if oak else 5.6,14 if oak else 10.5,1.32)
    return np.clip(gaussian_filter(z,1.1)/(.71+.22*np.clip((abs(y)-14.75)/3,0,1)),0,1)
