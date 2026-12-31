"""Continuous, periodic recessed honeycomb on the current exterior.

One common (circumferential distance, assembled Z) lattice is mapped over
the actual ruled octagonal or rectangular sections. The pattern bends
continuously at panel boundaries and across both halves; the groove is a 1.2 mm V,
not raised material. The joint follows the groove between rows.
"""

from math import ceil, floor, pi, sqrt

import numpy as np
from parameters import outer_profile_specs
from shapely.geometry import Polygon
from surface_folds import pair_miter

# A small numerical phase offset avoids a periodic mesh degeneracy.
PHASE = 0.002


def phase(p):
    return (p.roof_row_index % 2) * 0.5 + PHASE


def sections(p, lid):
    x, y = p.length / 2, p.width / 2
    specs = outer_profile_specs(p, lid)
    rings = []
    for z, dx, dy, cx, cy in specs:
        a, b = x - dx, y - dy
        # Start at the middle of the +X end; the wrap is exactly periodic.
        if cx == cy == 0:
            rings.append(np.array([(a, 0), (a, b), (-a, b), (-a, -b), (a, -b), (a, 0)]))
            continue
        rings.append(
            np.array(
                [
                    (a, 0),
                    (a, b - cy),
                    (a - cx, b),
                    (-a + cx, b),
                    (-a, b - cy),
                    (-a, -b + cy),
                    (-a + cx, -b),
                    (a - cx, -b),
                    (a, -b + cy),
                    (a, 0),
                ]
            )
        )
    return np.array([s[0] for s in specs]), np.array(rings)


def anchored_sections(p, lid):
    """Keep long central panels at fixed X; absorb distortion near each corner."""
    zs, raw = sections(p, lid)
    from bevel_layout import study_rings

    return zs, study_rings(p, raw)


def surface_metric(p, lid, zs):
    # Actual developed height over the bevel avoids squashing the upper rows.
    _, raw = sections(p, lid)
    metric = np.r_[0.0, np.cumsum(np.hypot(np.diff(zs), np.diff(raw[:, 2, 1])))]
    # The underside does not need to match a roof lattice. Use the
    # true developed length right down to the crop at the bed.
    if not lid:
        return metric
    # Match the roof phase with only a tiny distributed correction
    # along the straight wall, never stretching the bevel or seam.
    target = (p.roof_row_index - 0.5) * sqrt(
        3
    ) / 2 * p.virtual_pitch - p.rim_offset * p.virtual_pitch / p.roof_pitch
    ramp = np.clip((zs - p.upper_bevel_height) / (10.8 - p.upper_bevel_height), 0, 1)
    return metric + (target - metric[-1]) * ramp


def inset_ring(r):
    """Inward miter vector per vertex, yielding 1 mm depth on each face."""
    edges = np.diff(r, axis=0)
    e = edges / np.linalg.norm(edges, axis=1)[:, None]
    n = np.c_[-e[:, 1], e[:, 0]]
    a = np.roll(n, 1, axis=0)
    v = pair_miter(a, n)
    return np.vstack([v, v[0]])


def surface_stations(p, ring):
    """Virtual developed coordinates: square faces use 33 and 6 columns."""
    from bevel_layout import seam_stations

    return seam_stations(p, ring)


def lattice_pitch(p, perimeter):
    """Use a whole multiple of four columns to align both long roof edges."""
    return p.virtual_pitch


def surface_mesh(p, lid):
    zs, rings = anchored_sections(p, lid)
    metric = surface_metric(p, lid, zs)
    extent = metric[-1]
    zs = np.r_[zs, p.half_height + p.seam_extension]
    rings = np.concatenate((rings, rings[-1:]), axis=0)
    metric = np.r_[metric, extent + p.seam_extension]
    us = surface_stations(p, rings[-1])
    from bevel_layout import station_series

    # The row for the seam extension has the same physical station map.
    series = station_series(p, rings, zs, lid)
    perimeter = us[-1]
    pitch = lattice_pitch(p, perimeter)
    radius = pitch / sqrt(3)
    row = 1.5 * radius
    # Inset 0.55 mm from each hex edge for the central untouched facet.
    inner_scale = 1 - p.texture_width / pitch
    uv = (
        np.c_[
            np.cos(np.arange(6) * pi / 3 + pi / 6),
            np.sin(np.arange(6) * pi / 3 + pi / 6),
        ]
        * radius
    )
    # A common Z lattice in assembly coordinates. Lid mirror is applied
    # after mapping, which keeps hexagon vertices aligned across the seam.
    zmin, zmax = (
        (p.half_height - p.seam_extension, p.half_height + extent)
        if lid
        else (p.half_height - extent, p.half_height + p.seam_extension)
    )
    origin = p.half_height - row / 2
    local_breaks = sorted(set([*zs, p.texture_bed_fade]))
    developed = np.interp(local_breaks, zs, metric)
    breaks = np.array(
        sorted(
            p.half_height + extent - developed
            if lid
            else p.half_height - extent + developed
        )
    )

    def station_at(z):
        distance = p.half_height + extent - z if lid else z - p.half_height + extent
        local = np.interp(distance, metric, zs)
        return np.array([np.interp(local, zs, series[:, i]) for i in range(len(us))])

    station_breaks = np.array([station_at(z) for z in breaks])
    # Precompute convex UV panels with slanted boundaries through the
    # bevel; clipping exactly at these boundaries avoids warped bridges.
    panels = {
        (i, j): Polygon(
            [
                (station_breaks[j, i], breaks[j]),
                (station_breaks[j, i + 1], breaks[j]),
                (station_breaks[j + 1, i + 1], breaks[j + 1]),
                (station_breaks[j + 1, i], breaks[j + 1]),
            ]
        )
        for j in range(len(breaks) - 1)
        for i in range(len(us) - 1)
    }
    vertices = []
    faces = []
    lookup = {}
    rim = {0: {}, 1: {}}

    def point(u, z, depth):
        distance = p.half_height + extent - z if lid else z - p.half_height + extent
        local = float(np.interp(distance, metric, zs))
        j = max(0, min(len(zs) - 2, np.searchsorted(zs, local, side="right") - 1))
        alpha = (local - zs[j]) / (zs[j + 1] - zs[j])
        ring = (1 - alpha) * rings[j] + alpha * rings[j + 1]
        m = inset_ring(ring)
        stations = (1 - alpha) * series[j] + alpha * series[j + 1]
        i = max(0, min(len(us) - 2, np.searchsorted(stations, u, side="right") - 1))
        t = (u - stations[i]) / (stations[i + 1] - stations[i])
        fade = 1 if lid else min(1, max(0, local / p.texture_bed_fade))
        # 0.02 outward numerical overlap: full-depth groove is 0.45 mm.
        off = -0.02 + (p.texture_depth + 0.02) * max(0, min(1, depth)) * fade
        xy = (1 - t) * (ring[i] + off * m[i]) + t * (ring[i + 1] + off * m[i + 1])
        if lid:
            xy[1] *= -1
        return (*xy, local)

    def add_vertex(xyz):
        key = tuple(np.round(xyz, 7))
        if key not in lookup:
            lookup[key] = len(vertices)
            vertices.append(key)
        return lookup[key]

    def add_poly(coords, depths):
        ids = []
        for (u, z), d in zip(coords, depths):
            i = add_vertex(point(u, z, d))
            if not ids or ids[-1] != i:
                ids.append(i)
            local = vertices[i][2]
            if abs(local) < 1e-6:
                rim[0][i] = min(u, rim[0].get(i, u))
            if abs(local - p.half_height - p.seam_extension) < 1e-6:
                rim[1][i] = min(u, rim[1].get(i, u))
        if ids[0] == ids[-1]:
            ids.pop()
        if len(ids) < 3:
            return
        for j in range(1, len(ids) - 1):
            tri = (ids[0], ids[j], ids[j + 1])
            a, b, c = np.array([vertices[i] for i in tri])
            if np.linalg.norm(np.cross(b - a, c - a)) > 1e-10:
                faces.append(tri)

    # Each cell consists of a flat centre and six sloped facets. Clip them
    # at every ruled-panel boundary, including the two depth-fade breakpoints.
    for k in range(
        floor((zmin - origin - radius) / row) - 1,
        ceil((zmax - origin + radius) / row) + 2,
    ):
        zc = origin + k * row
        for col in range(-1, round(perimeter / pitch) + 2):
            uc = (col + (k % 2) * 0.5 + phase(p)) * pitch
            outer = uv + [uc, zc]
            inner = uv * inner_scale + [uc, zc]
            if outer[:, 0].max() < -1e-8 or outer[:, 0].min() > perimeter + 1e-8:
                continue
            if outer[:, 1].max() < zmin or outer[:, 1].min() > zmax:
                continue
            pieces = [(inner, np.zeros(6))]
            for j in range(6):
                j1 = (j + 1) % 6
                pieces.append(
                    (
                        np.array([outer[j], outer[j1], inner[j1], inner[j]]),
                        np.array([1, 1, 0, 0]),
                    )
                )
            for coords, depth in pieces:
                poly = Polygon(coords)
                a, b, c, d = poly.bounds
                coeff = np.linalg.lstsq(
                    np.c_[coords, np.ones(len(coords))], depth, rcond=None
                )[0]
                imin = station_breaks.min(0)
                imax = station_breaks.max(0)
                iu = max(0, np.searchsorted(imax, a, side="right") - 1)
                ju = min(len(us) - 2, np.searchsorted(imin, c, side="left"))
                iz = max(0, np.searchsorted(breaks, b, side="right") - 1)
                jz = min(len(breaks) - 2, np.searchsorted(breaks, d, side="left"))
                for i in range(iu, ju + 1):
                    for j in range(iz, jz + 1):
                        q = poly.intersection(panels[i, j])
                        if q.is_empty or q.geom_type != "Polygon" or q.area < 1e-10:
                            continue
                        from shapely.geometry.polygon import orient

                        pts = np.array(orient(q, sign=1).exterior.coords[:-1])
                        add_poly(pts, np.c_[pts, np.ones(len(pts))] @ coeff)
    # Cap with little outward extensions, so the bed, seam, and hidden
    # alignment lip fall strictly inside the envelope (never get cut).
    for end in (0, 1):
        ids = sorted(rim[end], key=rim[end].get, reverse=lid)
        z = -0.05 if end == 0 else p.half_height + p.seam_extension + 0.15
        new = [add_vertex((*vertices[i][:2], z)) for i in ids]
        from shapely import constrained_delaunay_triangles
        from shapely.geometry.polygon import orient

        poly = Polygon([vertices[i][:2] for i in new])
        assert poly.is_valid, "invalid rim"
        tris = constrained_delaunay_triangles(poly)
        for i in range(len(ids)):
            j = (i + 1) % len(ids)
            # Side face winding is CCW in assembled UV; mirroring both Y
            # and Z preserves outward winding. Both ring lists are CCW.
            if end == 0:
                faces.extend([(new[i], new[j], ids[j]), (new[i], ids[j], ids[i])])
            else:
                faces.extend([(ids[i], ids[j], new[j]), (ids[i], new[j], new[i])])
        for tri in tris.geoms:
            coords = orient(tri, sign=1 if end else -1).exterior.coords[:-1]
            faces.append(tuple(add_vertex((x, y, z)) for x, y in coords))
    return np.asarray(vertices), np.asarray(faces), pitch
