"""Replace the interior of a decorated master, preserving its rim and magnets."""

import manifold3d as mf
import numpy as np
from shapely import MultiPoint
from shapely.geometry import box

from dice import make_dice, make_seats


def validate(p):
    previous = None
    for name, v in zip(p.dice_names, make_dice(p)):
        lo, hi = v.min(0), v.max(0)
        if (max(abs(v[:, 0])) >= p.cavity_length / 2
                or max(abs(v[:, 1])) >= p.cavity_width / 2):
            raise ValueError(f"{name} exceeds the closed lid cavity")
        if previous is not None and lo[0] <= previous:
            raise ValueError(f"{name} overlaps the previous die's insertion space")
        if lo[2] >= p.mouth_z - p.flare_height or lo[2] <= p.lid_roof:
            raise ValueError(f"{name} cannot seat within the available base depth")
        previous = hi[0]


def recut(v, f, p):
    validate(p)
    body = mf.Manifold(mf.Mesh64(v, f.astype(np.uint64)))
    # All stocked masters have the same interior. Stay inside the magnet
    # walls and grip break, starting below the deepest stock seat.
    wall = 0.4
    x = p.magnet_x - (4 + p.base_magnet_xy_clearance) / 2
    y = p.width / 2 - 1.466 - 3  # inner edge of make_base's grip break
    floor = p.lid_roof
    fill = mf.Manifold.cube((2 * (x - wall), 2 * y, p.mouth_z - floor)).translate((-x + wall, -y, floor))
    blank = body + fill
    _, tools = make_seats(p)
    previous = None
    # Keep one extrusion of material between flared openings and magnets.
    rim = p.width / 2 - p.lip_inset - p.lip_tip_bevel
    grip = box(-p.grip_break_width / 2, -p.width, p.grip_break_width / 2, -y)
    for name, tool in zip(p.dice_names, tools):
        pts, faces = tool.tessellate(0.001)
        xyz = np.array([tuple(pt) for pt in pts])
        edge = MultiPoint(xyz[abs(xyz[:, 2] - p.mouth_z) < 1e-5, :2]).convex_hull
        if (not box(-x + wall, -rim + wall, x - wall, rim - wall).contains(edge)
                or edge.distance(grip) < wall or xyz[:, 2].min() < floor):
            raise ValueError(f"{name} pocket too close to the grip, rim, magnets or floor")
        if previous is not None and previous.distance(edge) < wall:
            raise ValueError(f"{name} pocket too close to its neighbour")
        previous = edge
        # OCC tessellates adjacent faces separately. Weld shared vertices.
        xyz, inv = np.unique(xyz.round(6), axis=0, return_inverse=True)
        cutter = mf.Manifold(mf.Mesh64(xyz, inv[faces].astype(np.uint64)))
        blank = blank - cutter
    mesh = blank.to_mesh64()
    return mesh.vert_properties[:, :3].copy(), mesh.tri_verts
