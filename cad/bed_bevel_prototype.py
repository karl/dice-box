"""V33 edge refinement: continuous bed bevel and diagonal lip transitions.

Generate exact lower honeycomb envelope from the existing developed lattice
and cut the two grip-lip corners. All cuts are subtractive. Only the base is
changed; matching lid and pause settings are retained.
"""

from math import atan, ceil, degrees, floor, pi, sqrt

import numpy as np
from bevel_layout import seam_stations, study_rings
from parameters import Dimensions
from selected_wireframe_mesh import (
    OUT,
    area,
    intersection,
    mesh_check,
    polygon,
    polys,
    rect,
    signed,
    write_tris,
)
from selected_wireframe_mesh import rings as grings

P = Dimensions()
CUT = OUT / "edge-refinement"
CUT.mkdir(exist_ok=True, parents=True)
Z = 0.7
BEVEL_TOP = P.corner
SLOPE = np.ones(2)
GRIP_SLOPE = P.grip_side_run / P.grip_depth
GRIP_ANGLE = degrees(atan(1 / GRIP_SLOPE))


def raw_ring(a, b, c=P.corner):
    return np.array(
        [
            (a, 0),
            (a, b - c),
            (a - c, b),
            (-a + c, b),
            (-a, b - c),
            (-a, -b + c),
            (-a + c, -b),
            (a - c, -b),
            (a, -b + c),
            (a, 0),
        ]
    )


def ring(z):
    return study_rings(
        P,
        np.array(
            [
                raw_ring(
                    *(np.array([P.length / 2, P.width / 2]) - SLOPE * (BEVEL_TOP - z)),
                    P.roof_corner + (P.corner - P.roof_corner) * z / BEVEL_TOP,
                ),
                raw_ring(P.length / 2, P.width / 2),
            ]
        ),
    )[0]


def miter(r):
    a = np.diff(r, axis=0)
    e = a / np.linalg.norm(a, axis=1)[:, None]
    n = np.c_[-e[:, 1], e[:, 0]]
    v = (np.roll(n, 1, axis=0) + n) / (1 + (np.roll(n, 1, axis=0) * n).sum(1))[:, None]
    return np.vstack([v, v[0]])


def envelope():
    us = seam_stations(P, ring(BEVEL_TOP))
    pitch = P.virtual_pitch
    radius = pitch / sqrt(3)
    row = 1.5 * radius
    origin = P.half_height - row / 2
    metric = sqrt(1 + SLOPE[1] ** 2)
    low = BEVEL_TOP - BEVEL_TOP * metric
    high = BEVEL_TOP - (BEVEL_TOP - Z) * metric
    uv = (
        np.c_[
            np.cos(np.arange(6) * pi / 3 + pi / 6),
            np.sin(np.arange(6) * pi / 3 + pi / 6),
        ]
        * radius
    )
    inner_scale = 1 - P.texture_width / pitch
    verts = []
    lookup = {}
    faces = []
    rim = [{}, {}]

    def vertex(x):
        x = tuple(np.round(x, 7))
        if x not in lookup:
            lookup[x] = len(verts)
            verts.append(x)
        return lookup[x]

    def xyz(u, v, d, i):
        z = BEVEL_TOP + (v - BEVEL_TOP) / metric
        if abs(z) < 1e-8:
            z = 0
        if abs(z - Z) < 1e-8:
            z = Z
        r = ring(z)
        m = miter(r)
        t = (u - us[i]) / (us[i + 1] - us[i])
        off = -0.02 + (P.texture_depth + 0.02) * np.clip(d, 0.0, 1.0)
        xy = (1 - t) * (r[i] + off * m[i]) + t * (r[i + 1] + off * m[i + 1])
        return (*xy, z)

    panels = [rect(us[i], low, us[i + 1], high) for i in range(len(us) - 1)]
    for k in range(
        floor((low - origin - radius) / row) - 1,
        ceil((high - origin + radius) / row) + 2,
    ):
        for col in range(-1, round(us[-1] / pitch) + 2):
            centre = np.array([(col + (k % 2) * 0.5 + 0.002) * pitch, origin + k * row])
            a = uv + centre
            b = uv * inner_scale + centre
            if (
                a[:, 0].max() < 0
                or a[:, 0].min() > us[-1]
                or a[:, 1].max() < low
                or a[:, 1].min() > high
            ):
                continue
            pieces = [(b, np.zeros(6))]
            for j in range(6):
                j1 = (j + 1) % 6
                pieces.append(
                    (np.array([a[j], a[j1], b[j1], b[j]]), np.array([1, 1, 0, 0]))
                )
            for coords, dep in pieces:
                coeff = np.linalg.lstsq(
                    np.c_[coords, np.ones(len(coords))], dep, rcond=None
                )[0]
                g = polygon([coords])
                for i in range(len(panels)):
                    if coords[:, 0].max() < us[i] or coords[:, 0].min() > us[i + 1]:
                        continue
                    q = intersection(g, panels[i])
                    for part in polys(q):
                        if area(part) < 1e-10:
                            continue
                        r = grings(part)[0]
                        if signed(r) < 0:
                            r = r[::-1]
                        ids = []
                        for u, v in r:
                            idx = vertex(xyz(u, v, np.array([u, v, 1]) @ coeff, i))
                            if not ids or idx != ids[-1]:
                                ids.append(idx)
                            for n, h in enumerate((0, Z)):
                                if abs(verts[idx][2] - h) < 1e-6:
                                    rim[n][idx] = min(u, rim[n].get(idx, u))
                        if ids[0] == ids[-1]:
                            ids.pop()
                        for j in range(1, len(ids) - 1):
                            tri = (ids[0], ids[j], ids[j + 1])
                            vtx = np.array([verts[a] for a in tri])
                            if (
                                np.linalg.norm(
                                    np.cross(vtx[1] - vtx[0], vtx[2] - vtx[0])
                                )
                                > 1e-10
                            ):
                                faces.append(tri)
    # Close the lower envelope below the bed. Above the cut band expand
    # outward rapidly and extend beyond the full base; no upper cut.
    lower = sorted(rim[0], key=rim[0].get)
    upper = sorted(rim[1], key=rim[1].get)

    def bridge(a, b):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            faces.extend([(a[i], a[j], b[j]), (a[i], b[j], b[i])])

    bot = [vertex((*verts[i][:2], -0.1)) for i in lower]
    far = [vertex((verts[i][0] * 1.055, verts[i][1] * 1.28, 1.15)) for i in upper]
    top = [vertex((*verts[i][:2], 16.3)) for i in far]
    bridge(bot, lower)
    bridge(upper, far)
    bridge(far, top)
    for ids, h, rev in [(bot, -0.1, True), (top, 16.3, False)]:
        cc = vertex((0, 0, h))
        for i in range(len(ids)):
            j = (i + 1) % len(ids)
            faces.append((cc, ids[j], ids[i]) if rev else (cc, ids[i], ids[j]))
    t = np.array(verts, dtype=np.float32)[np.array(faces)]
    print("Envelope", len(t), "triangles", len(lower), len(upper), flush=True)
    assert mesh_check(t) == 1
    write_tris(CUT / "LowerEnvelope.stl", t)


def grip_cut():
    # Cut outward from the existing step; the existing inner grip edge
    # stays at y=-12.034 and the angled edge matches the existing grip
    # side in the XY plane (39.38 degrees to the long axis).
    y0 = -P.width / 2 + 1.466 + 3
    x0 = P.grip_break_width / 2
    y1 = -19
    print(f"Grip transition: {GRIP_ANGLE:.3f} degrees to X; dx/dy={GRIP_SLOPE:.6f}")
    for s in [-1, 1]:
        xy = np.array(
            [
                (s * (x0 - 0.2), y0),
                (s * x0, y0),
                (s * (x0 + GRIP_SLOPE * (y0 - y1)), y1),
                (s * (x0 - 0.2), y1),
            ]
        )
        # Avoid coplanarity with the old notch. Keep inward boundary inside
        # the existing cut; the visible diagonal starts exactly at x0,y0.
        if signed(xy) < 0:
            xy = xy[::-1]
        z0 = P.half_height
        z1 = P.mouth_z + 0.2
        v = np.vstack((np.c_[xy, np.full(4, z0)], np.c_[xy, np.full(4, z1)]))
        f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
        for i in range(4):
            j = (i + 1) % 4
            f.extend([(i, j, j + 4), (i, j + 4, i + 4)])
        t = v[np.array(f)].astype(np.float32)
        assert mesh_check(t) == 1
        write_tris(CUT / f"GripCut{s}.stl", t)


if __name__ == "__main__":
    envelope()
    grip_cut()

