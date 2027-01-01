"""Sculpted ornament on the developed shell. Coordinates and depths in mm."""
import numpy as np
from numpy import abs, cos, hypot, pi, sin
from scipy.ndimage import gaussian_filter

FANTASY = {"Silverleaf": .7, "Deepforge": .65, "AstralWard": .75, "SerpentKnot": .7}


def repeat(t, pitch):
    return (t + pitch/2) % pitch - pitch/2


def ridge(distance, radius):
    return np.sqrt(np.clip(1-(distance/radius)**2, 0, 1))


def ornament(kind, x, y):
    if kind == "Silverleaf":
        # Paired lanceolate leaves, angled away from a winding stem.
        v = repeat(y, 14) - .85*sin(pi*x/9)
        z = ridge(v, .95)
        for side in (-1, 1):
            u = repeat(x-2.5*side, 9)
            a, b = .8*u+.6*side*v, .8*side*v-.6*u
            t = (a+.25)/7.5
            w = 1.95*sin(pi*np.clip(t, 0, 1))
            blade = np.clip((w-abs(b))/.68, 0, 1)
            z = np.maximum(z, blade*(.84+.12*t-.48*ridge(b,.49)*np.clip((t-.12)*6,0,1)))
    elif kind == "Deepforge":
        # Stepped octagonal settings, pyramid studs and riveted joins.
        u, v = abs(repeat(x, 14)), abs(repeat(y, 14))
        d = np.maximum(np.maximum(u,v), (u+v)/1.41)
        z = np.maximum(ridge(d-5.22, 1.02), np.clip(1.3-.32*d, 0, 1))
        z = np.maximum(z, .93*ridge(hypot(7-u,7-v), 1.88))
        z = np.maximum(z, .7*ridge(np.minimum(u,v), .85))
    elif kind == "AstralWard":
        # Eight-point stars in circular seals, with smaller stars between.
        u, v = abs(repeat(x, 18)), abs(repeat(y, 18))
        r = hypot(u,v)
        rays = np.minimum(np.maximum(u,v)/6.6+np.minimum(u,v)/1.7,
                          (u+v)/6.9+abs(u-v)/1.8)
        z = np.maximum(np.clip((1.35-rays)*2,0,1), ridge(r-7.66,.86))
        z = np.maximum(z, .94*ridge((18-u-v)/4.1,1))
        z = np.maximum(z, .84*ridge(hypot(u-5.15,v-5.15),1.34))
    elif kind == "SerpentKnot":
        # Two fluted strands exchange height at successive crossings.
        v = repeat(y, 12)
        p = pi*x/12
        z = np.zeros_like(x)
        for sign in (-1, 1):
            d = abs(v-sign*3.55*sin(p))/hypot(1,.93*cos(p))
            band = ridge(d, 1.94)*(.52+.53*ridge(d-.85,.64))
            z = np.maximum(z, band*(1-.67*np.maximum(0,sign*cos(p))**5))
        z = np.maximum(z, .98*ridge(hypot(repeat(x-6,12),v),1.32))
    else:
        raise ValueError(kind)
    # Flatten the high points on the face-down roof for first layer contact.
    return np.clip(gaussian_filter(z, 1.05)/(.72+.25*np.clip((abs(y)-14.75)/3,0,1)),0,1)
