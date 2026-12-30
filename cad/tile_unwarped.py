"""A full, intrinsic-distance tile skin for the V33 box.

Long wall, upper bevel, roof, opposite bevel and opposite wall use a single
isotropic lattice metric. The upper short-end transition is independent.
Nominal tiles are unfolded onto the actual planar facets; grooves are displaced
normal to each facet, meeting on their 3D mitered fold lines.
"""

import argparse
import json
import shutil
from math import sqrt

import numpy as np
from tile_patterns import (
    DEPTH,
    NAMES,
    OUT,
    PARAMS,
    TOOLS,
    YTOP,
    G,
    Mesh,
    P,
    R,
    S,
    V,
    ccw,
    lerp,
    seam_path,
    seam_tools,
    setup,
    tile_surface,
    tiles,
)

NEW = OUT / "tile-unwarped"
# Nominal facet normals, including the midpoints of the corner bevels.
N = np.zeros((3, 14, 3))
for k in range(3):
    for i in range(14):
        j = (i + 1) % 14
        n = np.cross(R[k, j] - R[k, i], R[k + 1, i] - R[k, i])
        N[k, i] = n / np.linalg.norm(n)
UP = np.array([0.0, 0.0, 1.0])


def miter(normals, bed=False):
    aa = np.array(normals)
    bb = np.ones(len(aa))
    if bed:
        aa = np.vstack([aa, UP])
        bb = np.r_[bb, 0.0]
    return np.linalg.lstsq(aa, bb, rcond=None)[0]


MV = np.zeros((4, 14, 3))
for k in range(4):
    for i in range(14):
        ns = [N[b, j] for b in [k - 1, k] if 0 <= b < 3 for j in [(i - 1) % 14, i]]
        if k == 3:
            ns.append(UP)
        MV[k, i] = miter(ns, bed=k == 0)
MH = np.zeros((4, 14, 3))
ML = np.zeros((3, 14, 3))
for k in range(4):
    for i in range(14):
        ns = [N[b, i] for b in [k - 1, k] if 0 <= b < 3]
        if k == 3:
            ns.append(UP)
        MH[k, i] = miter(ns, bed=k == 0)
for k in range(3):
    for i in range(14):
        ML[k, i] = miter([N[k, i - 1], N[k, i]])


def setup_exact(kind):
    h, n, nh, vp, v0 = PARAMS[kind]
    # Whole-number corner symmetry repeats; modest overall size adjustment
    # on A and D brings their horizontal rows close to the fixed mating line.
    if kind == "A":
        n = 51
    if kind == "D":
        n = 44
    extent = 2 * R[1, 3, 0]  # projected length to centre of the corner bevels
    if kind == "E":
        p = 3.9 * sqrt(2)
        per = round(2 * (extent + S) / p) * p
        scale = 2 * (extent + S) / per
        B = extent / scale
        H = (per - 2 * B) / 4
        ref = B + H
        cx = p / 4 + round((ref - p / 4) / (p / 2)) * (p / 2)
        ox = cx - ref
        front = ox + B / 2
        rear = 2 * cx - front
        vp = p
        v0 = 3 * p / 4
    else:
        B = n * h
        H = nh * h
        scale = extent / B
        per = cx = 0.0
        front = rear = B / 2
    rows = []
    for k in range(4):
        x = R[k, 2, 0] / scale
        if kind == "E":
            # The short ends absorb the small difference needed to close the
            # periodic circuit. All long-face x coordinates stay affine in x.
            d = np.linalg.norm(R[k, 1] - R[k, 0]) / scale
            rows.append(
                [
                    ox,
                    front - x,
                    front + x,
                    ox + B,
                    ox + B + d,
                    ox + B + H,
                    ox + B + 2 * H - d,
                    ox + B + 2 * H,
                    rear - x,
                    rear + x,
                    ox + 2 * B + 2 * H,
                    ox + 2 * B + 2 * H + d,
                    ox + 2 * B + 3 * H,
                    ox + per - d,
                    ox + per,
                ]
            )
        else:
            d = np.linalg.norm(R[k, 1] - R[k, 0]) / scale
            rows.append(
                [
                    0,
                    front - x,
                    front + x,
                    B,
                    B - d,
                    B - H,
                    B - d,
                    B,
                    rear + x,
                    rear - x,
                    0,
                    d,
                    H,
                    d,
                    0,
                ]
            )
    vcenter0 = (V[-1] + YTOP) / scale
    cy = v0 + round((vcenter0 - v0) / vp) * vp
    phase = cy - vcenter0
    return np.array(rows), scale, phase, front, cx, cy


def generate(kind):
    folder = NEW / "tools" / NAMES[kind]
    folder.mkdir(parents=True, exist_ok=True)
    U, s, phase, front, cx, cy = setup_exact(kind)
    vtop = phase + V[-1] / s
    print(kind, "uniform scale", s, "roof centre", cy, "roof edge", vtop, flush=True)
    # Validate the nominal metric exactly, independent of tessellation.
    for k in range(4):
        for i in [1, 8]:
            assert (
                abs(
                    abs(U[k, i + 1] - U[k, i]) * s
                    - np.linalg.norm(R[k, i + 1] - R[k, i])
                )
                < 1e-10
            )
    assert abs((vtop + YTOP / s) - cy) < 1e-10

    def uv(k, i, q, t):
        return (
            lerp(
                lerp(U[k, i], U[k, i + 1], q), lerp(U[k + 1, i], U[k + 1, i + 1], q), t
            ),
            phase + lerp(V[k], V[k + 1], t) / s,
        )

    def roofuv(xy):
        return np.array([front + xy[0] / s, cy + xy[1] / s])

    def roofxyz(uv):
        return np.array([(uv[0] - front) * s, (uv[1] - cy) * s, 2 * P.half_height])

    topUV = np.array([roofuv(p[:2]) for p in R[-1]])
    roofmask = [tuple(v) for v in topUV]
    # Gather exactly clipped polygon patches. Keep UV and relief separate
    # until both sides of the roof-edge boundaries have been tessellated.
    side = []
    roof = []
    identity = lambda p, d: np.array([*p, d], float)
    for k in range(3):
        for i in range(14):
            # Small dedicated end-transition band only at the roof perimeter.
            # Splitting the long bevel as well changes no nominal geometry.
            spans = [(0.0, 0.74), (0.74, 1.0)] if k == 2 else [(0.0, 1.0)]
            for a, b in spans:
                mask = [uv(k, i, 0, a), uv(k, i, 1, a), uv(k, i, 1, b), uv(k, i, 0, b)]
                tile_surface(
                    kind,
                    mask,
                    identity,
                    lambda points, rev, k=k, i=i: side.append(
                        (k, i, np.array(points), rev)
                    ),
                    U[k, i + 1] < U[k, i],
                )
    tile_surface(
        kind,
        roofmask,
        identity,
        lambda points, rev: roof.append((np.array(points), rev)),
    )
    rim = [set([0.0, 1.0]) for i in range(14)]

    def edgeparam(p, i):
        a = topUV[i]
        d = topUV[(i + 1) % 14] - a
        t = np.dot(p - a, d) / np.dot(d, d)
        if -0.000001 <= t <= 1.000001 and np.linalg.norm(p - (a + t * d)) < 1e-6:
            return max(0.0, min(1.0, t))
        return None

    for k, i, ps, rev in side:
        if k != 2:
            continue
        for q in ps:
            if abs(q[1] - vtop) < 1e-7:
                t = (q[0] - U[3, i]) / (U[3, i + 1] - U[3, i])
                rim[i].add(round(max(0.0, min(1.0, t)), 10))
    for ps, rev in roof:
        for q in ps:
            for i in range(14):
                t = edgeparam(q[:2], i)
                if t is not None:
                    rim[i].add(round(t, 10))
    # Exact roof field evaluation, including cropped tile edges.
    alltiles = [
        np.asarray(ccw(p))
        for p in tiles(
            kind,
            (
                topUV[:, 0].min() - 1,
                topUV[:, 1].min() - 1,
                topUV[:, 0].max() + 1,
                topUV[:, 1].max() + 1,
            ),
        )
    ]
    # same signed distance to each tile edge used by tile_surface
    mins = np.array([q.min(0) for q in alltiles])
    maxs = np.array([q.max(0) for q in alltiles])

    def roofdepth(p):
        ids = np.flatnonzero(
            np.all(p >= mins - 1e-7, axis=1) & np.all(p <= maxs + 1e-7, axis=1)
        )
        best = -1e8
        for idx in ids:
            a = alltiles[idx]
            d = np.roll(a, -1, axis=0) - a
            v = p - a
            ds = (d[:, 0] * v[:, 1] - d[:, 1] * v[:, 0]) / np.linalg.norm(d, axis=1)
            best = max(best, float(ds.min()))
        assert best >= -1e-5, (kind, p, best)
        return max(-DEPTH, min(0.02, -DEPTH + (0.02 + DEPTH) * best / G))

    # Check that front and rear edge depths agree, not merely phase endpoints.
    errors = []
    for k, i, ps, rev in side:
        if k != 2 or i not in (1, 8):
            continue
        for q in ps:
            if abs(q[1] - vtop) < 1e-7:
                t = (q[0] - U[3, i]) / (U[3, i + 1] - U[3, i])
                p = lerp(topUV[i], topUV[(i + 1) % 14], t)
                errors.append(abs(q[2] - roofdepth(p)))
    assert max(errors) < 1e-5, (kind, "roof and long side must agree", max(errors))
    print(kind, "max relief discrepancy along both roof folds", max(errors), flush=True)
    # Master rim samples: both adjacent surfaces are split at these identical
    # points. At short ends, roof depth is authoritative at the ridge; the
    # end-only 0.64 mm strip blends to that edge without distorting the roof.
    master = []
    for i in range(14):
        pp = []
        for t in sorted(rim[i]):
            p = lerp(topUV[i], topUV[(i + 1) % 14], t)
            m = (
                MV[3, i]
                if t < 1e-8
                else MV[3, (i + 1) % 14]
                if t > 1 - 1e-8
                else MH[3, i]
            )
            pp.append((t, p, roofdepth(p), roofxyz(p) + roofdepth(p) * m))
        master.append(pp)
    mesh = Mesh()
    bottom = {}

    def edge3(i, t):
        p = lerp(topUV[i], topUV[(i + 1) % 14], t)
        m = MV[3, i] if t < 1e-8 else MV[3, (i + 1) % 14] if t > 1 - 1e-8 else MH[3, i]
        return roofxyz(p) + roofdepth(p) * m

    def map_side(k, i, q):
        j = (i + 1) % 14
        t = ((q[1] - phase) * s - V[k]) / (V[k + 1] - V[k])
        t = max(0.0, min(1.0, t))
        start = lerp(U[k, i], U[k + 1, i], t)
        end = lerp(U[k, i + 1], U[k + 1, i + 1], t)
        f = max(0.0, min(1.0, (q[0] - start) / (end - start)))
        if k == 2 and t > 1 - 1e-7:
            return edge3(i, f)
        pt = lerp(lerp(R[k, i], R[k, j], f), lerp(R[k + 1, i], R[k + 1, j], f), t)
        ki = k if t < 1e-7 else k + 1 if t > 1 - 1e-7 else None
        ii = i if f < 1e-7 else j if f > 1 - 1e-7 else None
        m = (
            MV[ki, ii]
            if ki is not None and ii is not None
            else MH[ki, i]
            if ki is not None
            else ML[k, ii]
            if ii is not None
            else N[k, i]
        )
        pt += q[2] * m
        if k == 0 and t < 1e-7:
            pt[2] = -0.002 if kind == "A" else 0.0
            bottom[mesh.vertex(pt)] = i + f
        return pt

    def map_roof(q):
        for i in range(14):
            t = edgeparam(q[:2], i)
            if t is not None:
                return edge3(i, t)
        return roofxyz(q[:2]) + q[2] * UP

    def emit(ps, mapping, reverse, candidates):
        pts = []
        for a, b in zip(ps, np.roll(ps, -1, axis=0)):
            pts.append(a)
            d = b[:2] - a[:2]
            den = np.dot(d, d)
            if den < 1e-14:
                continue
            vals = []
            for p in candidates:
                t = np.dot(p[:2] - a[:2], d) / den
                if (
                    1e-7 < t < 1 - 1e-7
                    and np.linalg.norm(p[:2] - (a[:2] + t * d)) < 1e-7
                ):
                    vals.append((float(t), p))
            last = -1
            for t, p in sorted(vals, key=lambda x: x[0]):
                if t - last < 1e-8:
                    continue
                pts.append(np.array([*p[:2], lerp(a[2], b[2], t)]))
                last = t
        # A centroid fan retains collinear boundary subdivisions.
        if len(pts) == len(ps):
            mesh.poly([mapping(q) for q in pts], reverse)
        else:
            c = np.mean(ps, axis=0)
            for a, b in zip(pts, pts[1:] + pts[:1]):
                mesh.poly([mapping(c), mapping(a), mapping(b)], reverse)

    side_cand = [
        [
            np.array([lerp(U[3, i], U[3, i + 1], t), vtop, d])
            for t, p, d, pt in master[i]
        ]
        for i in range(14)
    ]
    roof_cand = [np.array([*p, d]) for rr in master for t, p, d, pt in rr]
    for k, i, ps, rev in side:
        emit(
            ps,
            lambda q, k=k, i=i: map_side(k, i, q),
            rev,
            side_cand[i] if k == 2 and np.any(abs(ps[:, 1] - vtop) < 1e-7) else [],
        )
    for ps, rev in roof:
        emit(ps, map_roof, rev, roof_cand)
    ids = sorted(bottom, key=lambda i: bottom[i] % 14)
    pts = [np.array(mesh.vertices[i]) for i in ids]
    ext = [np.array([p[0], p[1], -0.1]) for p in pts]
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        mesh.poly([pts[i], pts[j], ext[j], ext[i]], True)
        mesh.poly([(0, 0, -0.1), ext[i], ext[j]], True)
    mesh.save(folder / "UnifiedEnvelope.stl")
    # Reuse the established 0.18 mm mechanical seam. No stepped seam.
    previous = TOOLS / "Triangles"
    if all((previous / f"{name}.stl").exists() for name in ["BaseRemove", "LidRemove"]):
        for name in ["BaseRemove", "LidRemove"]:
            shutil.copy2(previous / f"{name}.stl", folder / f"{name}.stl")
    else:
        # Re-create the released straight mating band from its original
        # repeat nodes if this source is installed in a clean repo.
        old = setup("A")
        path, _ = seam_path("A", old)
        seam_tools("A", old, path, np.full(len(path), P.half_height), folder)
    info = {
        "pattern": kind,
        "isotropic_scale_mm_per_unit": s,
        "horizontal_scale": s,
        "vertical_scale": s,
        "roof_scale": s,
        "long_fold_depth_error_mm": max(errors),
        "unfolded_long_span_mm": 2 * V[-1] + 2 * YTOP,
        "short_end_transition_mm": (1 - 0.74) * (V[-1] - V[-2]),
        "seam_min": 14.8,
        "seam_max": 14.8,
    }
    (folder / "seam.json").write_text(json.dumps(info, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pattern", choices=list(NAMES))
    a = p.parse_args()
    for k in [a.pattern] if a.pattern else NAMES:
        generate(k)
