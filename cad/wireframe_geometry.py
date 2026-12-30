"""Dependency-light canonical dice and orthographic wireframe geometry.

The projection is the same visible-edge algorithm as the V33 CAD engraving.
"""

from itertools import product

import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation


def canonical_vertices():
    g = (1 + np.sqrt(5)) / 2
    pairs = list(product([-1.0, 1.0], repeat=2))
    cube = np.array(list(product([-1.0, 1.0], repeat=3)))
    ico = np.array([np.roll([0, a, g * b], i) for a, b in pairs for i in range(3)])
    # Preserve V16 ordering for deterministic contact-face orientation.
    dod = np.vstack(
        (cube, [np.roll([0, a / g, g * b], i) for a, b in pairs for i in range(3)])
    )
    tet = cube[cube.prod(1) > 0]
    octa = np.vstack((np.eye(3), -np.eye(3)))
    p = 11.5
    z = p * np.tan(np.pi / 10) ** 2
    rad = (p - z) * 8.2 / np.sqrt(p * p - 8.2**2)
    ten = np.array(
        [[0, 0, p], [0, 0, -p]]
        + [
            [rad * np.cos(i * np.pi / 5), rad * np.sin(i * np.pi / 5), z * (-1) ** i]
            for i in range(10)
        ]
    )
    return [tet, cube, octa, ten, ten, dod, ico]


def project_edges(vertices, angles, width, height):
    """Return projected points, visible real polyhedral edges and visible faces."""
    v = Rotation.from_euler("xyz", angles, degrees=True).apply(vertices)
    hull = ConvexHull(v)
    edges = {}
    faces = {}
    for tri, n in zip(hull.simplices, hull.equations[:, :3]):
        for i, j in ((0, 1), (1, 2), (2, 0)):
            edges.setdefault(tuple(sorted((tri[i], tri[j]))), []).append(n)
        if n[2] > 1e-6:
            faces.setdefault(tuple(n.round(7)), set()).update(tri)
    ix, iy = np.ptp(v[:, :2], axis=0)
    pp = (v[:, :2] - (v[:, :2].max(0) + v[:, :2].min(0)) / 2) * min(
        width / ix, height / iy
    )
    segments = []
    for (i, j), ns in edges.items():
        if len(ns) != 2 or np.dot(ns[0], ns[1]) > 1 - 1e-6:
            continue
        if max(n[2] for n in ns) > 1e-6:
            segments.append(pp[[i, j]])
    polygons = [
        pp[sorted(f)][ConvexHull(pp[sorted(f)]).vertices] for f in faces.values()
    ]
    return pp, segments, polygons
