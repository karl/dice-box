"""Small build123d primitives used by the mesh-independent CAD design."""

import numpy as np
from build123d import Align, Box, Face, Pos, Shell, Solid, Wire
from scipy.spatial import ConvexHull


def box(x, y, z0, z1, xc=0, yc=0):
    return Pos(xc, yc, z0) * Box(
        x, y, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


def wire(points):
    return Wire.make_polygon([tuple(float(x) for x in p) for p in points])


def polyhedron(points):
    """Convex hull as planar B-rep faces (not a triangulated mesh import)."""
    pts = np.unique(np.asarray(points, dtype=float).round(9), axis=0)
    hull = ConvexHull(pts)
    groups = {}
    for tri, eq in zip(hull.simplices, hull.equations):
        key = tuple(eq.round(7))
        groups.setdefault(key, set()).update(tri)
    faces = []
    for key, ids in groups.items():
        p = pts[sorted(ids)]
        normal = np.array(key[:3])
        n = normal / np.linalg.norm(normal)
        u = p[0] - p.mean(0)
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        c = np.c_[p @ u, p @ v]
        ordered = p[ConvexHull(c).vertices]
        faces.append(Face(wire(ordered)))
    s = Solid(Shell(faces)).fix()
    if s.volume < 0:
        raise ValueError("Negative hull volume")
    if not s.is_valid or abs(s.volume - hull.volume) > max(1e-5, hull.volume * 1e-6):
        raise ValueError(f"Invalid hull: {s.volume} vs {hull.volume}")
    return s


def loft(sections):
    # Each section is a naturally ordered polygon at a given Z.
    return Solid.make_loft([wire(p) for p in sections], ruled=True)


def solid(shape, name):
    """A modeling operation should leave exactly one valid solid."""
    ss = shape.solids()
    if len(ss) != 1 or not ss[0].is_valid:
        raise ValueError(f"{name}: expected one valid solid, got {len(ss)}")
    return ss[0]


def volume(shape):
    if shape is None:
        return 0.0
    if isinstance(shape, list):
        return sum(volume(s) for s in shape)
    return sum(s.volume for s in shape.solids())
