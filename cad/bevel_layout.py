"""RegularHex corner-centred wall and unwarped roof geometry.

Integer virtual column stations at the four diagonal-face midpoints keep
the wall lattice symmetric. On aligned study lids, change only the upper
bevel's mapping to meet a perfectly regular planar roof lattice.
"""

import numpy as np


def study_rings(p, raw):
    """Add bevel centre stations and close miter anchors on each main face."""
    lengths = np.linalg.norm(np.diff(raw[-1], axis=0), axis=1)
    rings = []
    for r in raw:
        rr = []
        for j, (a, b) in enumerate(zip(r[:-1], r[1:])):
            rr.append(a)
            if j in (1, 3, 5, 7):
                ts = [0.5]
            else:
                t = min(0.16, 1.35 / lengths[j])
                ts = ([t] if j != 0 else []) + ([1 - t] if j != 8 else [])
            rr.extend((1 - t) * a + t * b for t in ts)
        rr.append(r[-1])
        rings.append(rr)
    return np.asarray(rings)


def corner_indices(p, r):
    a, b = np.abs(r).max(0)
    ids = np.flatnonzero(
        np.isclose(abs(r[:, 0]), a - p.corner / 2, atol=1e-7)
        & np.isclose(abs(r[:, 1]), b - p.corner / 2, atol=1e-7)
    )
    assert len(ids) == 4, ids
    return ids


def seam_stations(p, r):
    """Map natural developed distances separately corner-to-corner."""
    ids = corner_indices(p, r)
    u = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))]
    n, m = p.long_columns, p.end_columns
    ii = np.r_[0, ids, len(r) - 1]
    values = (
        np.array([0, m / 2, m / 2 + n, m / 2 + n + m, m / 2 + 2 * n + m, 2 * (n + m)])
        * p.virtual_pitch
    )
    return np.interp(u, u[ii], values)


def roof_stations(p, r):
    """Match all four straight roof edges to the regular planar lattice."""
    a, b = np.abs(r).max(0)
    n, m = p.long_columns, p.end_columns
    q, t = p.roof_pitch, p.roof_row
    u = np.full(len(r), np.nan)
    for i, (x, y) in enumerate(r):
        if np.isclose(x, a):
            u[i] = y / t if y >= 0 else 2 * (n + m) + y / t
        elif np.isclose(y, b):
            u[i] = m / 2 + n / 2 - x / q
        elif np.isclose(x, -a):
            u[i] = m + n - y / t
        elif np.isclose(y, -b):
            u[i] = 1.5 * (n + m) + x / q
    # Periodic closing point repeats the start in physical space.
    u[-1] = 2 * (n + m)
    if getattr(p, "free_roof_corner", False):
        # Let the top (not the vertical corner) midpoint float between the
        # adjacent face stations. The diagonal's whole width is uniform.
        ids = np.flatnonzero(~np.isfinite(u))
        assert len(ids) == 4, ids
        u[ids] = (u[ids - 1] + u[ids + 1]) / 2
    else:
        u[corner_indices(p, r)] = [m / 2, m / 2 + n, m / 2 + n + m, m / 2 + 2 * n + m]
    assert np.isfinite(u).all() and np.all(np.diff(u) > 0), u
    return u * p.virtual_pitch


def station_series(p, rings, zs, lid):
    seam = seam_stations(p, rings[-1])
    if lid:
        roof = roof_stations(p, rings[0])
        # Spread the phase adjustment over the short upper transition; the
        # vertical main wall and contoured seam keep natural pitch.
        weight = np.maximum(0, 1 - zs / getattr(p, "upper_bevel_height", 2.71))
        return (1 - weight[:, None]) * seam + weight[:, None] * roof
    series = np.broadcast_to(seam, (len(zs), len(seam))).copy()
    # Keep the pattern on each long face at the same horizontal pitch as
    # the straight wall. Crop rather than squeeze the outer columns.
    # Preserve the same pitch on short ends too. The small diagonal corner
    # transitions absorb the unavoidable perimeter mismatch.
    ref = rings[-1]
    for k, ring in enumerate(rings):
        for sign in (-1, 1):
            ids = np.flatnonzero(np.isclose(ring[:, 1], sign * np.abs(ring[:, 1]).max()))
            if len(ids) < 2:
                continue
            # Straight long-face station slope, fitted using the unchanged seam.
            i, j = ids[0], ids[-1]
            a = (seam[j] - seam[i]) / (ref[j, 0] - ref[i, 0])
            b = seam[i] - a * ref[i, 0]
            series[k, ids] = a * ring[ids, 0] + b
        # The +X end crosses the periodic origin; the -X end is centred
        # half way around the loop. Match each straight end in physical Y.
        for ids in (np.array([0, 1, 2]), np.array([9, 10, 11, 12]), np.array([19, 20, 21])):
            i, j = ids[0], ids[-1]
            a = (seam[j] - seam[i]) / (ref[j, 1] - ref[i, 1])
            b = seam[i] - a * ref[i, 1]
            series[k, ids] = a * ring[ids, 1] + b
        if not np.all(np.diff(series[k]) > 0):
            # Degenerate short-end mapping is not allowed.
            series[k] = seam
    return series


def wall_u(p, xy):
    """Virtual u at physical XY on the seam (used by verification)."""
    from texture import anchored_sections

    r = anchored_sections(p, False)[1][-1]
    u = seam_stations(p, r)
    v = r[1:] - r[:-1]
    f = np.clip(
        np.sum((np.asarray(xy) - r[:-1]) * v, axis=1) / np.sum(v * v, axis=1), 0, 1
    )
    i = np.argmin(np.linalg.norm(r[:-1] + f[:, None] * v - xy, axis=1))
    return (1 - f[i]) * u[i] + f[i] * u[i + 1]

