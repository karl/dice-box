"""V16 polyhedral dice geometry and insertion pockets as build123d solids."""

from itertools import product

import numpy as np
from build123d import Face, Solid
from geometry import box, polyhedron, solid, wire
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


def orient(v, h):
    normal = ConvexHull(v).equations[0, :3]
    r = Rotation.align_vectors([[0, 0, -1]], [normal])[0].apply(v)
    r[:, 2] -= r[:, 2].min()
    r *= h / r[:, 2].max()

    def spin(a):
        return Rotation.from_euler("z", a, degrees=True).apply(r)

    r = min(
        (spin(a) for a in np.linspace(0, 180, 1801)),
        key=lambda v: round(np.ptp(v[:, 0]), 5) + 0.0001 * np.ptp(v[:, 1]),
    )
    r[:, :2] -= (r[:, :2].min(0) + r[:, :2].max(0)) / 2
    return r.round(5)


def disk(r, n=24):
    t = np.arange(n) * 2 * np.pi / n
    return np.c_[np.cos(t) * r, np.sin(t) * r, np.zeros(n)]


def align_point_left(v, name):
    """Align the symmetry axis of the seated face with the case's X axis.

    Pointed
    dice use the down-facing triangle, pentagon, or kite. For the D10
    align the sharp tip of the kite, not its broad opposite corner.
    D6 stays square with its sides parallel to the case.
    This is an XY rotation and translation, never a rescale or Z change.
    """
    if name == "D6":
        return v
    z = v[:, 2].min()
    face = v[abs(v[:, 2] - z) < 1e-4, :2]
    face = face[ConvexHull(face).vertices]
    centre = face.mean(0)
    if name in ("D10", "Percentile"):

        def corner_angle(i):
            u = face[i - 1] - face[i]
            w = face[(i + 1) % len(face)] - face[i]
            return np.arccos(
                np.clip(np.dot(u, w) / np.linalg.norm(u) / np.linalg.norm(w), -1, 1)
            )

        point = face[min(range(len(face)), key=corner_angle)]
    else:
        # Equivalent corners on a regular contact face; use the closest
        # leftward one for a small, deterministic rotation.
        point = face[np.argmin(face[:, 0])]
    direction = point - centre
    theta = np.pi - np.arctan2(direction[1], direction[0])
    rotated = Rotation.from_rotvec([0.0, 0.0, theta]).apply(v)
    # Keep the full footprint centred on its existing nominal XY location.
    rotated[:, :2] -= (rotated[:, :2].min(0) + rotated[:, :2].max(0)) / 2
    return rotated


def tilt_flat_d4(v):
    """Rotate the D6-facing triangular face until its normal is +X."""
    normals = ConvexHull(v).equations[:, :3]
    normal = normals[np.argmax(normals[:, 0])]
    r = Rotation.align_vectors([[1.0, 0.0, 0.0]], [normal])[0].apply(v)
    r[:, :2] -= (r[:, :2].min(0) + r[:, :2].max(0)) / 2
    return r


def make_dice(p):
    verts = [orient(v, h) for v, h in zip(canonical_vertices(), p.dice_heights)]
    verts[0] = verts[0][:, [1, 0, 2]]
    verts[1][:, 0] *= -1
    result = []
    for name, v, x, drop, reduce in zip(
        p.dice_names, verts, p.dice_centres, p.effective_seat_drops, p.width_reductions
    ):
        span = max(np.ptp(v[:, 0]), np.ptp(v[:, 1]))
        if not 0 <= reduce < span:
            raise ValueError("Invalid die width reduction")
        if reduce:
            v = v * (1 - reduce / span)
        v = align_point_left(v, name)
        if name == "D4":
            v = tilt_flat_d4(v)
        if name == "D20":
            v = v.copy()
            v[:, :2] *= -1  # exact half-turn about the centred local Z axis
        # Keep the intended top fixed while scaling the whole die. Explicit
        # seating-depth corrections are applied only where measured.
        result.append(v + [x, 0, p.die_top - drop - v[:, 2].max()])
    return result


def sloped_d4_tool(v, clearance):
    """Enlarge the triangular footprint in XY, retaining the exact base plane.

    A horizontal Minkowski offset of a tilted solid moves its floor down.
    Instead project the enlarged base outline onto the original contact
    plane, then sweep vertically for unobstructed insertion/removal.
    """
    hull = ConvexHull(v)
    eq = hull.equations[np.argmin(hull.equations[:, 2])]
    face = v[hull.simplices[np.argmin(hull.equations[:, 2])]]
    floor = (face[:, None, :] + disk(clearance)).reshape(-1, 3)
    floor = floor[ConvexHull(floor[:, :2]).vertices]
    floor[:, 2] = -(floor[:, :2] @ eq[:2] + eq[3]) / eq[2]
    return solid(Solid.extrude(Face(wire(floor)), (0, 0, 21)), "sloped D4 tool")


def make_seats(p):
    dice = []
    tools = []
    for n, v, h in zip(p.dice_names, make_dice(p), p.dice_heights):
        die = polyhedron(v)
        dice.append(die)
        if n == "D4":
            tool = sloped_d4_tool(v, p.d4_flat_clearance)
        else:
            clearance = p.seat_clearance
            points = (
                np.vstack([v, v + [0, 0, 21]])[:, None, :] + disk(clearance)
            ).reshape(-1, 3)
            tool = polyhedron(points)
        tool = flare_seat(p, tool, n)
        tools.append(tool)
    return dice, tools


def flare_seat(p, tool, name):
    """Flare only the last 0.8 mm of the mouth, keeping its lower seat."""
    upper = tool.intersect(
        box(p.length, p.width, p.mouth_z - p.flare_height, p.mouth_z)
    )
    pts = np.array([tuple(v) for v in upper.vertices()])
    edge = pts[pts[:, 2] > p.mouth_z - 1e-5]
    flare = polyhedron(
        np.vstack([pts, (edge[:, None, :] + disk(p.mouth_flare)).reshape(-1, 3)])
    )
    return solid(tool.fuse(flare), name + " seat")
