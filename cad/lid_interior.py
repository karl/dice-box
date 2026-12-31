"""Fixed wireframe engraving with die names below."""

import ctypes as C

import numpy as np
from parameters import Dimensions
from scipy.spatial import ConvexHull
from selected_wireframe_mesh import (
    D,
    P,
    area,
    bind,
    buf,
    combine,
    coords,
    covers,
    difference,
    polygon,
    polys,
    rect,
    rings,
    signed,
    valid,
    wkt,
)
from wireframe_geometry import canonical_vertices, project_edges

CENTRES = Dimensions.dice_centres
NAMES = ("D4", "D6", "D8", "D10", "D100", "D12", "D20")
STROKE = 0.9
ORIGINAL_ANGLES = (
    (20, 12, 192),
    (20, -38, 0),
    (37.31691650946649, 29.047676502585727, 23.624213892258204),
    (18, 62, -13),
    (32, 69, 18),
    (0, 20, 18),
    (21, 12, 10),
)
# Preserve the approved projection style and sizes; rotate only the dice
# with undersized faces. D20 retains seven printable face islands.
ANGLES = (
    (16, 12, 192),
    ORIGINAL_ANGLES[1],
    (45.31691650946649, 33.04767650258573, 23.624213892258204),
    (2, 74, -13),
    (0, 73, 18),
    (0, 32, 18),
    (24, -20, 10),
)
MIN_FACE_DIAMETER = 1.5
NARROW_STROKE = 0.8
LABEL_STROKE = 0.8
GLYPHS = {
    "D": [[(0, 0), (0, 4), (1.25, 4), (2.25, 3.15), (2.25, 0.85), (1.25, 0), (0, 0)]],
    "0": [
        [
            (0.65, 0),
            (1.6, 0),
            (2.25, 0.65),
            (2.25, 3.35),
            (1.6, 4),
            (0.65, 4),
            (0, 3.35),
            (0, 0.65),
            (0.65, 0),
        ]
    ],
    "1": [[(0.2, 3.25), (1.15, 4), (1.15, 0)], [(0.2, 0), (2.1, 0)]],
    "2": [
        [
            (0, 3.2),
            (0.65, 4),
            (1.65, 4),
            (2.25, 3.4),
            (2.25, 2.7),
            (0, 0.6),
            (0, 0),
            (2.25, 0),
        ]
    ],
    "4": [[(1.7, 0), (1.7, 4), (0, 1.4), (2.25, 1.4)]],
    "6": [
        [
            (2.1, 3.6),
            (1.45, 4),
            (0.65, 3.8),
            (0, 2.6),
            (0, 0.65),
            (0.6, 0),
            (1.65, 0),
            (2.25, 0.65),
            (2.25, 1.65),
            (1.65, 2.25),
            (0, 2.25),
        ]
    ],
    "8": [
        [
            (0.6, 2),
            (0, 2.65),
            (0, 3.4),
            (0.65, 4),
            (1.6, 4),
            (2.25, 3.4),
            (2.25, 2.65),
            (1.65, 2),
            (0.6, 2),
            (0, 1.35),
            (0, 0.6),
            (0.65, 0),
            (1.65, 0),
            (2.25, 0.6),
            (2.25, 1.35),
            (1.65, 2),
        ]
    ],
}
distance_fn = bind("GEOSDistance", [P, P, C.POINTER(D)], C.c_int)
precision = bind("GEOSGeom_setPrecision", [P, D, C.c_int], P)


def snap(g):
    # Micron grid removes numerical near-duplicates arising when an
    # outline is restored over clipped engraving edges. Far below nozzle
    # resolution; ensures a stable float32 STL tessellation.
    g = precision(g, 0.001, 0)
    assert g and valid(g)
    return g


def distance(g, h):
    d = D()
    assert distance_fn(g, h, C.byref(d))
    return d.value


def bounds(g):
    a = np.vstack([r for p in polys(g) for r in rings(p)])
    return a.min(0), a.max(0)


def stroke(paths, width):
    return combine(
        buf(wkt("LINESTRING(" + coords(p) + ")"), width / 2, 6) for p in paths
    )


def clean(g, min_hole=0.5, min_part=0.08):
    return buf(
        combine(
            polygon([r[0]] + [h for h in r[1:] if abs(signed(h)) >= min_hole])
            for p in polys(g)
            if area(p) >= min_part
            for r in [rings(p)]
        ),
        0.0,
        6,
    )


def icon(i, width, height, x=0, y=0, *, angles=ANGLES, stroke_width=STROKE):
    v = canonical_vertices()[i]
    a = angles[i]
    p, seg, _ = project_edges(v, a, width, height)
    shift = np.array([x, y])
    p += shift
    seg = [s + shift for s in seg]
    outline = p[ConvexHull(p).vertices]
    return (
        clean(stroke(seg, stroke_width)),
        polygon([outline]),
        stroke([np.vstack((outline, outline[0]))], stroke_width),
    )


def glyph_paths(name, height, x, y, rotate=False):
    # Consistent 0.8 mm cut width and >0.4 mm nominal interglyph gap even
    # for the smallest letters, using geometric monoline capitals/digits.
    scale = height / 4
    spacing = 3.9
    paths = []
    for i, c in enumerate(name):
        for line in GLYPHS[c]:
            paths.append(np.asarray(line, float) + [i * spacing, 0])
    points = np.vstack(paths)
    center = (points.min(0) + points.max(0)) / 2
    paths = [(p - center) * scale for p in paths]
    if rotate:
        paths = [p @ np.array([[0, 1], [-1, 0]]) for p in paths]
    return [p + [x, y] for p in paths]


def name_shape(name, height, x, y, rotate=False):
    return stroke(glyph_paths(name, height, x, y, rotate), LABEL_STROKE)


def face_diameters(g):
    """Diameter of largest inscribed circle in each raised face (mm)."""
    result = []
    for p in polys(g):
        for h in rings(p)[1:]:
            face = polygon([h])
            lo, hi = 0.0, 10.0
            for _ in range(18):
                mid = (lo + hi) / 2
                if area(buf(face, -mid, 6)) > 1e-9:
                    lo = mid
                else:
                    hi = mid
            result.append(2 * lo)
    return result


def below(i, x, name, *, angles=ANGLES, stroke_width=STROKE):
    g, _, _ = icon(i, 11.2 if i == 0 else 16.1, 11.4, x, 3.4, angles=angles, stroke_width=stroke_width)
    if angles is ANGLES:
        faces = face_diameters(snap(g))
        assert faces and min(faces) >= MIN_FACE_DIAMETER, (name, faces)
    n = name_shape(name, 4.0, x, -6.9)
    assert distance(g, n) >= 0.8, (name, distance(g, n))
    return combine([g, n]), n


def shapes(*, angles=ANGLES, stroke_width=STROKE):
    groups = []
    names = []
    safe = rect(-78, -10, 78, 10)
    for i, (x, name) in enumerate(zip(CENTRES, NAMES)):
        g, n = below(i, x, name, angles=angles, stroke_width=stroke_width)
        g, n = snap(g), snap(n)
        assert valid(g) and covers(safe, g), (name, bounds(g))
        assert area(difference(n, g)) < 0.005
        if groups:
            assert distance(groups[-1], g) > 1.0
        groups.append(g)
        names.append(n)
    return groups, names

