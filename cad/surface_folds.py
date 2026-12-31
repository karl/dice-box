"""Shared fold offsets for patterned exterior surfaces.

At a fold, displace along a miter to keep the same nominal relief depth
on both adjoining faces, instead of stopping either engraving short.
Normals may be 2D (a contour) or 3D (a faceted surface).
"""
import numpy as np


def pair_miter(a, b):
    """Vectorised two-face miter; dot(result, either unit normal) == 1."""
    return (a + b) / (1 + (a * b).sum(axis=-1))[..., None]


def miter(normals, bed=False):
    """Solve for a common unit-depth offset, optionally fixed to the bed."""
    aa = np.asarray(normals)
    bb = np.ones(len(aa))
    if bed:
        aa = np.vstack([aa, [0., 0., 1.]])
        bb = np.r_[bb, 0.0]
    return np.linalg.lstsq(aa, bb, rcond=None)[0]
