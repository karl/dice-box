"""Draw woven mail as an uninterrupted periodic field in developed mm."""
from math import ceil, sqrt

import numpy as np
from shapely import affinity, get_parts
from shapely.geometry import LineString, box
from shapely.ops import unary_union

PITCH = 14 * sqrt(2)
REPEATS = {"ChainmailRaised": (10.9, 10.9), "ChainmailDiagonal": (PITCH, PITCH)}


def loop(x, y, a, b):
    t = np.linspace(0, 2*np.pi, 33)
    points = np.column_stack((x+a*np.cos(t), y+b*np.sin(t)))
    points[-1] = points[0]
    return LineString(points)


def strand(ring, neighbours, radius, gap):
    """Leave the upper strand intact, alternating at the two intersections."""
    holes = []
    for dx, dy, a, b in neighbours:
        for p in get_parts(ring.intersection(loop(dx, dy, a, b))):
            if not p.is_empty and (dx*p.y > dy*p.x) != (dx != 0):
                holes.append(p.buffer(gap))
    return ring.difference(unary_union(holes)).buffer(radius, quad_segs=2)


def mail_field(kind, bounds, width):
    raised = kind == "ChainmailRaised"
    pitch = REPEATS[kind][0]
    if raised:
        peers = [(x, y, 6.95, 6.95) for x, y in
                 [(pitch, 0), (-pitch, 0), (0, pitch), (0, -pitch)]]
        cell = strand(loop(0, 0, 6.95, 6.95), peers, .76, 2.04)
    else:
        # A square of round links has two connecting ovals per link.
        # Rotate the entire weave, including its underpasses, by 45°.
        peers = [(7, 0, 4.35, 2.05), (-7, 0, 4.35, 2.05),
                 (0, 7, 2.05, 4.35), (0, -7, 2.05, 4.35)]
        pieces = [strand(loop(0, 0, 5.15, 5.15), peers, width/2, 1.28)]
        for x, y, a, b in peers[::2]:
            ends = [(x, y, 5.15, 5.15), (-x, -y, 5.15, 5.15)]
            oval = strand(loop(0, 0, a, b), ends, width/2, 1.28)
            pieces.append(affinity.translate(oval, x, y))
        unit = affinity.rotate(unary_union(pieces), 45, origin=(0, 0))
        cell = unary_union([unit, affinity.translate(unit, pitch/2, pitch/2)])
    x0, y0, x1, y1 = bounds
    links = unary_union([
        affinity.translate(cell, i*pitch, j*pitch)
        for i in range(int(x0//pitch)-1, ceil(x1/pitch)+2)
        for j in range(int(y0//pitch)-1, ceil(y1/pitch)+2)
    ])
    # B removes the background. Its link tops stay at the original envelope.
    return box(*bounds).difference(links) if raised else links
