"""Five user-approved repeating relief lattices; full CAD envelopes and seam tools.

Lengths are in mm. A-D use natural corner mirror axes. E is a monotonic
periodic wrap; the flat lid has one uniform x/y scale, independent at the
short-end edge. Exterior tools are intersected with the native V33 blanks.
"""

import heapq
import json
import math
from itertools import product
from math import ceil, cos, floor, pi, sin, sqrt

import numpy as np
from parameters import Dimensions
from scipy.spatial import cKDTree
from selected_wireframe_mesh import OUT, mesh_check, volume, write_tris

G = 0.48
DEPTH = 0.40


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def area(p):
    return sum(cross(p[i], p[(i + 1) % len(p)]) for i in range(len(p))) / 2


def ccw(p):
    return p if area(p) > 0 else p[::-1]


def clipline(poly, a, b, inside=True):
    if not poly:
        return []
    e = sub(b, a)

    def side(p):
        return cross(e, sub(p, a)) * (1 if inside else -1)

    result = []
    for s, t in zip(poly, poly[1:] + poly[:1]):
        u, v = side(s), side(t)
        if u >= -1e-7:
            result.append(s)
        if (u > 1e-7 and v < -1e-7) or (u < -1e-7 and v > 1e-7):
            f = u / (u - v)
            result.append((s[0] + f * (t[0] - s[0]), s[1] + f * (t[1] - s[1])))
    return result


def clip(poly, mask):
    for a, b in zip(mask, mask[1:] + mask[:1]):
        poly = clipline(poly, a, b)
        if len(poly) < 3:
            return []
    return poly


def subtract(poly, mask):
    if not mask:
        return [poly]
    res = []
    for a, b in zip(mask, mask[1:] + mask[:1]):
        p = clipline(poly, a, b, False)
        if len(p) >= 3 and abs(area(p)) > 1e-7:
            res.append(p)
        poly = clipline(poly, a, b, True)
        if len(poly) < 3:
            break
    return res


def inset(p, d):
    n = len(p)
    lines = []
    for a, b in zip(p, p[1:] + p[:1]):
        e = sub(b, a)
        l = math.hypot(*e)
        v = (-e[1] / l * d, e[0] / l * d)
        lines.append(((a[0] + v[0], a[1] + v[1]), e))
    out = []
    for i in range(n):
        a, e = lines[i - 1]
        b, f = lines[i]
        t = cross(sub(b, a), f) / cross(e, f)
        out.append((a[0] + t * e[0], a[1] + t * e[1]))
    return out


def tiles(kind, box):
    x0, y0, x1, y1 = box
    if kind == "A":
        s = 6.4
        h = s * sqrt(3) / 2
        for j in range(floor(y0 / h) - 2, ceil(y1 / h) + 2):
            for i in range(floor(x0 / s - j * 0.5) - 2, ceil(x1 / s - j * 0.5) + 2):
                x = s * (i + j * 0.5)
                y = h * j
                a = (x, y)
                b = (x + s, y)
                c = (x + s / 2, y + h)
                d = (x + 1.5 * s, y + h)
                yield [a, b, c]
                yield [b, d, c]
    elif kind == "B":
        r = 4.25
        a = sqrt(3) * r
        h = 1.5 * r
        for j in range(floor(y0 / h) - 2, ceil(y1 / h) + 2):
            for i in range(floor(x0 / a) - 2, ceil(x1 / a) + 2):
                x = a * (i + (j % 2) * 0.5)
                y = h * j
                v = [
                    (x + r * cos(pi / 6 + k * pi / 3), y + r * sin(pi / 6 + k * pi / 3))
                    for k in range(6)
                ]
                for k in [0, 2, 4]:
                    yield [(x, y), v[k], v[(k + 1) % 6], v[(k + 2) % 6]]
    elif kind == "C":
        p = 7.0
        c = p / (2 + sqrt(2))
        m = p / 2
        for j in range(floor(y0 / p) - 2, ceil(y1 / p) + 2):
            for i in range(floor(x0 / p) - 2, ceil(x1 / p) + 2):
                x = i * p
                y = j * p
                a = [
                    (-m, -m + c),
                    (-m + c, -m),
                    (m - c, -m),
                    (m, -m + c),
                    (m, m - c),
                    (m - c, m),
                    (-m + c, m),
                    (-m, m - c),
                ]
                yield [(x + u, y + v) for u, v in a]
                x += m
                y += m
                yield [(x, y - c), (x + c, y), (x, y + c), (x - c, y)]
    elif kind == "D":
        w = 7.6
        h = 3.8
        for j in range(floor(y0 / h) - 1, ceil(y1 / h) + 1):
            for i in range(floor(x0 / w) - 2, ceil(x1 / w) + 2):
                x = w * (i + 0.5 * (j % 2))
                y = j * h
                yield [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    else:
        w = 3.9
        a = pi / 4

        def rot(p):
            return (p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a))

        def inv(p):
            return (p[0] * cos(a) + p[1] * sin(a), -p[0] * sin(a) + p[1] * cos(a))

        uv = [inv((x, y)) for x in (x0, x1) for y in (y0, y1)]
        for j in range(
            floor(min(p[1] for p in uv) / w) - 2, ceil(max(p[1] for p in uv) / w) + 2
        ):
            for i in range(
                floor(min(p[0] for p in uv) / w) - 2,
                ceil(max(p[0] for p in uv) / w) + 2,
            ):
                mod = (i + j) % 4
                if mod not in (0, 2):
                    continue
                x = i * w
                y = j * w
                dx = w * (2 if mod == 0 else 1)
                dy = w * (1 if mod == 0 else 2)
                yield [
                    rot(p) for p in [(x, y), (x + dx, y), (x + dx, y + dy), (x, y + dy)]
                ]


P = Dimensions()
DIR = OUT / "tile-patterns"
TOOLS = DIR / "tools"
NAMES = {
    "A": "Triangles",
    "B": "Rhombi",
    "C": "OctagonDiamond",
    "D": "Masonry",
    "E": "Herringbone",
}
OPTIONS = {
    "triangles": "A",
    "rhombi": "B",
    "octagon-diamond": "C",
    "masonry": "D",
    "herringbone": "E",
}


def ring(z, dx, dy, c):
    a = 90 - dx
    b = 16.5 - dy
    p = np.array(
        [
            (-a + c, -b, z),
            (a - c, -b, z),
            (a, -b + c, z),
            (a, b - c, z),
            (a - c, b, z),
            (-a + c, b, z),
            (-a, b - c, z),
            (-a, -b + c, z),
        ]
    )
    mid = lambda i, j: (p[i] + p[j]) / 2
    return np.array(
        [
            mid(7, 0),
            p[0],
            p[1],
            mid(1, 2),
            p[2],
            mid(2, 3),
            p[3],
            mid(3, 4),
            p[4],
            p[5],
            mid(5, 6),
            p[6],
            mid(6, 7),
            p[7],
        ]
    )


R = np.array(
    [
        ring(0, 2.282 / 2.16 * 2.71, 2.171 / 2.16 * 2.71, P.corner),
        ring(2.71, 0, 0, P.corner),
        ring(2 * P.half_height - P.corner, 0, 0, P.corner),
        ring(
            2 * P.half_height,
            P.length / 2 - P.roof_a,
            P.width / 2 - P.roof_b,
            P.roof_corner,
        ),
    ]
)
NSEG = 14
YTOP = P.roof_b
V = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(R[:, 1, 1:], axis=0), axis=1))]
L = sum(np.linalg.norm(R[1][(i + 1) % 14] - R[1][i]) for i in range(3))
S = sum(np.linalg.norm(R[1][(i + 1) % 14] - R[1][i]) for i in range(3, 7))
PARAMS = {
    "A": (3.2, 56, 5, 6.4 * sqrt(3) / 2, 0),
    "B": (sqrt(3) * 4.25 / 2, 45, 4, 1.5 * 4.25, 2.125),
    "C": (3.5, 56, 5, 3.5, 0),
    "D": (3.8, 45, 4, 3.8, 1.9),
    "E": (3.9 * sqrt(2), 32, 3, 2 * 3.9 * sqrt(2), 0),
}


def lerp(a, b, t):
    return a + (b - a) * t


def xy_miters(r):
    vec = np.roll(r[:, :2], -1, axis=0) - r[:, :2]
    e = vec / np.linalg.norm(vec, axis=1)[:, None]
    n = np.c_[e[:, 1], -e[:, 0]]  # outward
    a = np.roll(n, 1, axis=0)
    return (a + n) / (1 + np.einsum("ij,ij->i", a, n))[:, None]


M = np.array([xy_miters(r) for r in R])


def setup(kind):
    h, n, nh, vp, v0 = PARAMS[kind]
    rows = []
    if kind == "E":
        p = 3.9 * sqrt(2)
        periods = round(2 * (L + S) / p)
        per = periods * p
        scale = 2 * (L + S) / per
        B = L / scale
        H = S / (2 * scale)
        ref = B + H
        cx = p / 4 + round((ref - p / 4) / (p / 2)) * (p / 2)
        ox = cx - ref
        for k in range(4):
            d = np.linalg.norm(R[k][1] - R[k][0]) / scale
            rows.append(
                [
                    ox,
                    ox + d,
                    ox + B - d,
                    ox + B,
                    ox + B + d,
                    ox + B + H,
                    ox + B + 2 * H - d,
                    ox + B + 2 * H,
                    ox + B + 2 * H + d,
                    ox + 2 * B + 2 * H - d,
                    ox + 2 * B + 2 * H,
                    ox + 2 * B + 2 * H + d,
                    ox + 2 * B + 3 * H,
                    ox + per - d,
                    ox + per,
                ]
            )
        vp = p
        v0 = 3 * p / 4
    else:
        per = 0.0
        cx = 0.0
        B = h * n
        H = h * nh
        scale = L / B
        for k in range(4):
            d = np.linalg.norm(R[k][1] - R[k][0]) * (B / L + 2 * H / S) / 2
            rows.append(
                [0, d, B - d, B, B - d, B - H, B - d, B, B - d, d, 0, d, H, d, 0]
            )
    U = np.array(rows)
    roofscale = (R[-1][2, 0] - R[-1][1, 0]) / (U[-1, 2] - U[-1, 1])
    vmid = V[-1] / scale + YTOP / roofscale
    cy = v0 + round((vmid - v0) / vp) * vp
    phase = cy - vmid
    return U, B, H, phase, scale, roofscale, per, cx, cy


def seam_path(kind, st):
    U, B, H, phase, scale, roofscale, per, cx, cy = st
    target = phase + (V[1] + P.half_height - R[1, 0, 2]) / scale
    left, right = (U[1, 0], U[1, -1]) if kind == "E" else (0, B)
    # Use exact lattice edges and monotone paths (no undercut or vertical segment).
    adj = {}
    nodes = set()
    for poly in tiles(kind, (left - 10, target - 10, right + 10, target + 10)):
        for a, b in zip(poly, poly[1:] + poly[:1]):
            if a[0] > b[0]:
                a, b = b, a
            if b[0] - a[0] < 1e-8 or b[0] < left - 1e-8 or a[0] > right + 1e-8:
                continue
            x0 = max(a[0], left)
            x1 = min(b[0], right)
            if x1 - x0 < 1e-8:
                continue
            q = (round(x0, 8), round(lerp(a[1], b[1], (x0 - a[0]) / (b[0] - a[0])), 8))
            r = (round(x1, 8), round(lerp(a[1], b[1], (x1 - a[0]) / (b[0] - a[0])), 8))
            if max(abs(q[1] - target), abs(r[1] - target)) * scale > 5.1:
                continue
            nodes.update([q, r])
            adj.setdefault(q, set()).add(r)
    starts = [q for q in nodes if abs(q[0] - left) < 1e-7]
    best = None
    for start in starts:
        dist = {start: 0.0}
        prev = {}
        heap = [(0.0, start)]
        while heap:
            c, q = heapq.heappop(heap)
            if c != dist[q]:
                continue
            if abs(q[0] - right) < 1e-7 and (
                kind != "E" or abs(q[1] - start[1]) < 1e-7
            ):
                path = [q]
                while path[-1] != start:
                    path.append(prev[path[-1]])
                path.reverse()
                # Penalize maximum excursions as well as average deviation.
                excursion = max(abs(q[1] - target) * scale for q in path)
                score = c + excursion**2 * 50
                if best is None or score < best[0]:
                    best = (score, path, excursion)
                break
            for r in adj.get(q, ()):
                peak = max(abs(q[1] - target), abs(r[1] - target)) * scale
                length = r[0] - q[0]
                cost = c + length * (1 + 4 * peak**2)
                if cost < dist.get(r, float("inf")):
                    dist[r] = cost
                    prev[r] = q
                    heapq.heappush(heap, (cost, r))
    if best is None:
        raise ValueError(f"{kind}: no monotone seam path, target {target}")
    path = np.array(best[1])
    z = (path[:, 1] - phase) * scale - V[1] + R[1, 0, 2]
    print(
        kind,
        "seam path",
        len(path),
        "Z range",
        z.min(),
        z.max(),
        "target",
        target,
        "excursion",
        best[2],
        flush=True,
    )
    return path, z


# Closed triangular analytic meshes. Vertex lookup uses exact float32
# values shared by neighbouring clipped panels; no voxel remesh.
class Mesh:
    def __init__(self):
        self.vertices = []
        self.lookup = {}
        self.faces = []

    def vertex(self, xyz):
        xyz = tuple(np.asarray(np.round(xyz, 7), dtype=np.float32))
        key = tuple(int(round(float(x) / 0.00002)) for x in xyz)
        for delta in product((-1, 0, 1), repeat=3):
            k = tuple(a + b for a, b in zip(key, delta))
            for i in self.lookup.get(k, ()):
                if (
                    max(abs(float(x) - float(y)) for x, y in zip(xyz, self.vertices[i]))
                    < 0.000013
                ):
                    return i
        i = len(self.vertices)
        self.vertices.append(xyz)
        self.lookup.setdefault(key, []).append(i)
        return i

    def poly(self, pts, reverse=False):
        ids = []
        for p in pts:
            i = self.vertex(p)
            if not ids or ids[-1] != i:
                ids.append(i)
        if len(ids) > 1 and ids[0] == ids[-1]:
            ids.pop()
        if reverse:
            ids.reverse()
        if len(ids) < 3:
            return
        for j in range(1, len(ids) - 1):
            tri = (ids[0], ids[j], ids[j + 1])
            a, b, c = np.array([self.vertices[i] for i in tri], np.float64)
            if np.linalg.norm(np.cross(b - a, c - a)) > 1e-10:
                self.faces.append(tri)

    def tris(self):
        return np.asarray(self.vertices, dtype=np.float32)[np.asarray(self.faces)]

    def save(self, path):
        # Resolve exact collinear T-junctions in layouts with staggered tiles.
        v = np.array(self.vertices, dtype=float)
        f = np.array(self.faces)
        for attempt in range(4):
            edges = np.sort(
                np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1
            )
            e, c = np.unique(edges, axis=0, return_counts=True)
            if np.all(c == 2):
                break
            boundary = e[c == 1]
            nodes = np.unique(boundary)
            tree = cKDTree(v[nodes])
            splits = {}
            for a, b in boundary:
                d = v[b] - v[a]
                l = np.linalg.norm(d)
                if l < 1e-8:
                    continue
                candidates = nodes[
                    tree.query_ball_point((v[a] + v[b]) / 2, l / 2 + 0.000025)
                ]
                p = v[candidates] - v[a]
                t = p @ d / l**2
                good = (
                    (t > 1e-6)
                    & (t < 1 - 1e-6)
                    & (np.linalg.norm(p - t[:, None] * d, axis=1) < 0.00002)
                )
                if np.any(good):
                    splits[(a, b)] = list(candidates[good][np.argsort(t[good])])
            if not splits:
                break
            faces = []
            for face in f:
                queue = [tuple(face)]
                while queue:
                    tri = queue.pop()
                    done = False
                    for a, b, c in [tri, tri[1:] + tri[:1], tri[2:] + tri[:2]]:
                        key = tuple(sorted((a, b)))
                        if key in splits:
                            mids = splits[key] if a < b else splits[key][::-1]
                            seq = [a] + mids + [b]
                            queue.extend((x, y, c) for x, y in zip(seq, seq[1:]))
                            done = True
                            break
                    if not done:
                        faces.append(tri)
            f = np.asarray(faces)
        t = np.asarray(v[f], dtype=np.float32)
        assert mesh_check(t) == 1, (path, "shell count")
        assert volume(t) > 0, (path, "negative volume")
        write_tris(path, t)
        print(path.name, len(t), "triangles", flush=True)


def tile_surface(kind, mask, mapper, emit, reverse=False):
    mask = ccw(mask)
    x0 = min(p[0] for p in mask)
    y0 = min(p[1] for p in mask)
    x1 = max(p[0] for p in mask)
    y1 = max(p[1] for p in mask)
    for t in tiles(kind, (x0, y0, x1, y1)):
        t = ccw(t)
        if len(clip(t, mask)) < 3:
            continue
        inn = inset(t, G)
        pieces = [(inn, lambda p: 0.02)]
        for i, (a, b) in enumerate(zip(t, t[1:] + t[:1])):
            e = sub(b, a)
            l = math.hypot(*e)

            def dep(p, a=a, e=e, l=l):
                return max(
                    -DEPTH,
                    min(0.02, -DEPTH + (DEPTH + 0.02) * cross(e, sub(p, a)) / (l * G)),
                )

            edge = [a, b]
            if (kind == "E" and l > 5) or (kind == "D" and l > 5):
                edge = [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b]
            pieces.append((edge + [inn[(i + 1) % len(t)], inn[i]], dep))
        for patch, fn in pieces:
            r = clip(patch, mask)
            if len(r) >= 3 and abs(area(r)) > 1e-9:
                if kind in ("D", "E"):
                    c = (sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r))
                    for a, b in zip(r, r[1:] + r[:1]):
                        emit([mapper(q, fn(q)) for q in (c, a, b)], reverse)
                else:
                    emit([mapper(q, fn(q)) for q in r], reverse)


def seam_tools(kind, st, path, z, folder):
    U, B, H, phase, scale, roofscale, per, cx, cy = st
    centers = []
    norm = []
    zs = []
    for i in range(14):
        j = (i + 1) % 14
        a, b = U[1, i], U[1, i + 1]
        low, high = sorted([a, b])
        u = [a] + [x for x in path[:, 0] if low + 1e-7 < x < high - 1e-7]
        u = sorted(set(u), reverse=b < a)
        for x in u:
            t = (x - a) / (b - a)
            centers.append(lerp(R[1, i, :2], R[1, j, :2], t))
            norm.append(lerp(M[1, i], M[1, j], t))
            zs.append(float(np.interp(x, path[:, 0], z)))
    centers = np.array(centers)
    norm = np.array(norm)
    zs = np.array(zs)
    # A small clearance ramp at short ends reproduces V33's corner relief.
    corner = 0.06 * np.clip((np.abs(centers[:, 0]) - 80) / 6, 0, 1)
    lo = zs - (P.seam_gap + corner) / 2
    hi = zs + (P.seam_gap + corner) / 2

    def tool(name, depth, z0, z1):
        m = Mesh()
        out = centers + 0.15 * norm
        inn = centers - depth * norm
        z0 = np.broadcast_to(z0, (len(out),))
        z1 = np.broadcast_to(z1, (len(out),))
        outerlow = np.c_[out, z0]
        outerhigh = np.c_[out, z1]
        innerlow = np.c_[inn, z0]
        innerhigh = np.c_[inn, z1]
        for i in range(len(out)):
            j = (i + 1) % len(out)
            for quad in [
                [outerlow[i], outerlow[j], outerhigh[j], outerhigh[i]],
                [innerlow[i], innerhigh[i], innerhigh[j], innerlow[j]],
                [outerlow[i], innerlow[i], innerlow[j], outerlow[j]],
                [outerhigh[i], outerhigh[j], innerhigh[j], innerhigh[i]],
            ]:
                m.poly(quad)
        m.save(folder / f"{name}.stl")

    tool("BaseRemove", P.seam_band_remove, lo, 20.0)
    tool("LidRemove", P.seam_band_remove, 9.0, hi)
    tool("TransferBase", P.seam_band_add, 14.70, np.maximum(lo, 14.71))
    tool("TransferLid", P.seam_band_add, np.minimum(hi, 14.89), 14.90)
    # Separate tools limited to the original donor halves are intersected
    # with the actual blank in Blender, preserving its grip profile.
    (folder / "seam.json").write_text(
        json.dumps(
            {
                "pattern": kind,
                "seam_min": min(zs),
                "seam_max": max(zs),
                "groove_width": 2 * G,
                "groove_depth": DEPTH,
                "seam_nodes": len(zs),
                "long_scale": scale,
                "roof_scale": roofscale,
            },
            indent=2,
        )
    )
