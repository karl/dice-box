import manifold3d as m, numpy as np
from pathlib import Path

Path("v16").mkdir(exist_ok=True)
M = m.Manifold


def box(x, y, a, b):
    return M.cube((x, y, b - a), True).translate((0, 0, (a + b) / 2))


def octa(d, z):
    x = 104.4946 - d
    y = 19.466 - d
    c = 4.03 - 0.585786 * d
    return [
        (a, b, z)
        for a, b in [
            (x, y - c),
            (x - c, y),
            (-x + c, y),
            (-x, y - c),
            (-x, -y + c),
            (-x + c, -y),
            (x - c, -y),
            (x, -y + c),
        ]
    ]


def shape(*pairs):
    return M.hull_points(np.array(sum([octa(d, z) for d, z in pairs], [])))


def write(o, path):
    mesh = o.to_mesh()
    t = mesh.vert_properties[mesh.tri_verts, :3]
    a = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])
    a["v"] = t
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    a["n"] = n / np.maximum(1e-25, np.linalg.norm(n, axis=1)[:, None])
    with open("v16/" + path + ".stl", "wb") as file:
        file.write(bytes(80) + len(a).to_bytes(4, "little") + a.tobytes())
    print(path, o.status(), o.bounding_box(), o.volume())


from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
from shapely import affinity
from shapely.geometry.polygon import orient
from scipy.special import comb
from math import pi


def curve(*pts):
    t = np.linspace(0, 1, 25)[:, None]
    n = len(pts) - 1
    return np.sum(
        [
            comb(n, k) * t**k * (1 - t) ** (n - k) * np.array(p)
            for k, p in enumerate(pts)
        ],
        axis=0,
    )


def line(p, w=1.12):
    return LineString(p).buffer(w / 2, join_style=2, mitre_limit=2, quad_segs=3)


def arc(*p, w=1.12):
    return line(curve(*p), w)


def gem(x, y, l, h):
    return Polygon([(x - l, y), (x, y + h), (x + l, y), (x, y - h)])


def mirror(p):
    return p.union(affinity.scale(p, -1, 1, origin=(0, 0)))


def make(name, cuts):
    cuts = affinity.scale(cuts, 1, -1, origin=(0, 0)).simplify(0.025)
    rings = []
    for p in getattr(cuts, "geoms", [cuts]):
        p = orient(p)
        rings.append(np.array(p.exterior.coords[:-1]))
        rings.extend(
            np.array(h.coords[:-1]) for h in p.interiors if Polygon(h).area > 1.05
        )
    tool = m.CrossSection(rings).extrude(0.8).translate((0, 0, -0.2))
    for w in "34":
        a = np.fromfile("v5/Lid" + w + ".stl", dtype="3f4,(3,3)f4,u2", offset=84)[
            "f1"
        ].reshape(-1, 3)
        v, inv = np.unique(a, axis=0, return_inverse=True)
        o = M(m.Mesh(v, inv.reshape(-1, 3).astype("I")))

        def rim(h):
            return o.slice(h).simplify(0.02).to_polygons()[0]

        r = rim(1.35)
        s = rim(1.65)
        assert np.max(abs(s - r)) < 0.34
        top = M.hull_points(
            np.array(
                [
                    (x, y, h)
                    for h, rr in [(0, r - 4.5 * (s - r)), (1.35, r)]
                    for x, y in rr
                ]
            )
        )
        blank = o.trim_by_plane((0, 0, 1), 1.14) + top
        lid = (blank - tool).simplify(0.0001)
        assert (
            lid.status() == m.Error.NoError
            and abs(blank.volume() - lid.volume() - cuts.area * 0.6) < 3
        )
        write(lid, name + w)


def flip(p):
    return p.union(affinity.scale(p, 1, -1, origin=(0, 0)))


def shift(p, x, y=0):
    return affinity.translate(p, x, y)


def star(x, y, r):
    return Polygon(
        [
            (
                x + np.cos(a * pi / 4) * r * (0.31 if a % 2 else 0.82),
                y + np.sin(a * pi / 4) * r * (0.31 if a % 2 else 1),
            )
            for a in range(8)
        ]
    )


def L(*p, w=1.08):
    return line(p, w)


def A(*p, w=1.08):
    return arc(*p, w=w)


U = unary_union


def move(g, x, y, s=1, a=0):
    return shift(
        affinity.rotate(affinity.scale(g, s, s, origin=(0, 0)), a, origin=(0, 0)), x, y
    )


# Tapered strokes follow quadratic and cubic curves
def ink(*pts, w=1.65, end=0.48):
    p = curve(*pts)
    v = np.gradient(p, axis=0)
    n = np.stack([-v[:, 1], v[:, 0]], 1) / np.maximum(
        1e-6, np.linalg.norm(v, axis=1)[:, None]
    )
    n *= np.linspace(w, end, len(p))[:, None] / 2
    return Polygon(np.vstack((p + n, (p - n)[::-1]))).buffer(0)


def horns(i):
    # outer and inner contours of the curling ram horn
    d = [
        A((11, 7), (23, 19), (36, 14), (36, 2), w=1.34),
        A((36, 2), (36, -7), (27, -11), (22, -5), w=1.18),
        A((22, -5), (33, -6), (31, 11), (15, 4), w=1.23),
    ]
    for x, y, u, v in [
        (15, 10.3, 19.2, 5.55),
        (19.6, 12.55, 22.9, 5.75),
        (24.8, 13.5, 26, 5.1),
        (29.9, 12.5, 28.35, 3.5),
        (34, 9, 29.3, 1.3),
        (35.7, 4.4, 29, -1.4),
        (35.7, -0.4, 27.9, -3.3),
        (33.6, -4.3, 26, -4.7),
        (30, -6.9, 24.3, -5.2),
    ]:
        d.append(A((x, y), ((x + u) / 2 + 1.25, (y + v) / 2 + 1.45), (u, v), w=0.88))
    if i in [1, 3]:
        for x, y in [(18, 9), (22, 10.3), (26, 10.8), (30, 9.4), (33.3, 6.3)]:
            d.append(ink((x, y), (x + 1, y + 1), (x + 1.2, y + 2), w=0.86, end=0.28))
    if i == 2:
        return affinity.scale(U(d), 1.1, 0.91, origin=(0, 0))
    return U(d)


def portrait(i):
    d = [horns(i)]
    # Bent cheek spines
    for x, y, X, Y, xx, yy in [
        (10.4, 6.3, 20, 4, 13.4, 1.5),
        (12.5, 1.5, 21, -1, 13, -2.6),
        (11.4, -2.6, 19, -6.8, 11.3, -6.2),
        (10.6, -6, 15.8, -11, 7.8, -8.6),
    ]:
        d.extend(
            [
                ink((x, y), (X - 4, Y + 0.2), (X, Y)),
                A((X, Y), (X - 4, yy - 1), (xx, yy), w=0.95),
            ]
        )
    d.extend(
        [
            ink((7.6, 5.7), (11.5, 7), (14, 12.8)),
            A((14, 12.8), (8.5, 11), (5.2, 7.2)),
            ink((4.7, 7.4), (6, 10), (6.7, 12.8)),
            L((6.7, 12.8), (3.6, 10), (0, 14.5)),
            A((0, 14.5), (3, 8.5), (0, 5.1)),
            ink((2.1, 4), (4.4, 6.9), (6.1, 7.3), w=1.23),
        ]
    )
    if i == 1:
        d.extend(
            [
                ink((3, 1.2), (4.4, 6.8), (9, 6.5), (13.6, 3.2), w=1.9),
                A((4, 0.1), (6.1, 4.6), (10.8, 1.8)),
                A((4, 0.1), (8, -2.2), (10.8, 1.8), w=0.88),
                gem(7.1, 1.05, 1.02, 1.57),
            ]
        )
    elif i == 3:
        d.extend(
            [
                ink((2, 2.8), (5, 5.7), (10, 5), (14, 2.8), w=1.9),
                A((3.8, 0.9), (7, 4), (11, 0.9)),
                A((3.8, 0.9), (7, -1.9), (11, 0.9)),
                gem(7.4, 0.9, 1.02, 1.62),
            ]
        )
    else:
        d.extend(
            [
                ink((2, 1.45), (5.6, 6.6), (10, 3.9), (14, 6.1), w=1.83),
                A((3.25, -0.15), (7, -2.6), (11.9, 2.7), w=0.89),
                A((3.25, -0.15), (6.8, 3.5), (11.9, 2.7), w=0.96),
                move(gem(0, 0, 0.74, 1.52), 7.32, 0.83, 1, 10),
            ]
        )
    d.extend(
        [
            ink((4.6, -2.2), (9, -3.7), (13, 1.1), w=1.18),
            ink((8.5, -4.9), (11, -5), (13.6, -3.3), w=1.32),
            A((0, 2.8), (1.5, 1), (0, -0.8), w=0.91),
        ]
    )
    if i == 2:
        d.extend(
            [
                A((0, -2.5), (6, -1.3), (8, -5.1)),
                move(gem(4, -4, 1.5, 0.82), 0, 0),
                A((0, -6), (5, -6.6), (9, -5.3), w=1.45),
                L((3.6, -6.3), (5.5, -10), (7, -5.9)),
                A((9, -5.3), (9, -14), (0, -14.3), w=1.5),
                A((0, -10), (3, -9.9), (5.9, -12.8)),
                L((0, -6), (1.7, -8.1), (3.5, -6.2), w=0.86),
            ]
        )
    else:
        d.extend(
            [
                A((0, -3.5), (3.9, -2.1), (6, -3.6), (8, -6.4), w=1.17),
                move(gem(0, 0, 1.65, 1.05), 3.5, -5.85, 1, -26),
                A((0, -14.2), (7, -13.3), (8.8, -9.2), w=1.28),
            ]
        )
        if i == 1:
            d.extend(
                [
                    A((0, -9.7), (6.6, -10), (10, -6.4), w=1.4),
                    L((3.6, -9.5), (5, -11.55), (6.3, -8.8), w=0.95),
                    ink((0, -12), (1.8, -12.3), (3, -12), w=1.05),
                ]
            )
        elif i == 0:
            d.extend(
                [
                    L((0, -8.6), (5, -8.45), (9, -9.8), w=1.36),
                    L((0, -11.7), (3, -10.3), (5, -10.7), w=0.9),
                ]
            )
        else:
            d.extend(
                [
                    A((0, -9.5), (5, -9.2), (9, -7.7), w=1.28),
                    A((0, -11.9), (3, -12), (5.8, -10.6), w=0.95),
                ]
            )
    return mirror(U(d))


def flank(i):
    d = []
    if i == 0:
        for j in (-1, 0, 1):
            for k in range(4):
                x = 38 + k * 13 + (6 if j == 0 else 0)
                y = j * 8.5
                for sign in [1, -1]:
                    d.append(
                        A(
                            (x, y + 4.4 * sign),
                            (x + 6, y + 4.35 * sign),
                            (x + 12.3, y),
                            w=1.06,
                        )
                    )
                    d.append(
                        ink(
                            (x + 4, y + 1.9 * sign),
                            (x + 6, y + 1.4 * sign),
                            (x + 8, y),
                            w=1.15,
                        )
                    )
        d.extend(
            [
                L((17, -13), (27, -10), (36, -12)),
                gem(94, 8, 2, 1.25),
                gem(94, -8, 2, 1.25),
            ]
        )
    if i == 1:
        wing = mirror(
            U(
                [
                    A((0, 0), (14, 19), (14, 1), (6, -0.2)),
                    A((6, -0.2), (13, -5), (4, -13), (0, -2)),
                    L((0, 5), (0, -4)),
                    A((0, 3), (1, 7), (4, 8)),
                    ink((3, 1), (4, 4), (8, 4)),
                    ink((3, -2), (5, -3), (6, -5)),
                ]
            )
        )
        d.extend(
            [
                move(wing, 66, 1, 1.16, 16),
                A((17, -11), (40, -17), (45, 0), (51, 1)),
                A((42, -11), (57, -8), (64, -17), (83, -8)),
                ink((75, 11), (98, 9), (75, -9), (97, -2)),
                star(45, 7, 5),
                star(91, 5, 3.5),
                gem(52, 11, 1.55, 2.5),
                gem(50, -4, 1.3, 2.3),
                star(79, -4, 3.1),
            ]
        )
    if i == 2:
        d.extend(
            [
                L((42, 0), (94, 0), (97, 2), (94, 4), (42, 4), (40, 2), (42, 0)),
                L((79, 4), (77, 10), (85, 8), (85, 4)),
                A((78, 0), (78, -5), (66, -4)),
                A((66, -4), (70, -15), (87, -16), (93, -6), w=1.47),
                A((93, -6), (84, -6), (85, 0)),
                A((70, -4), (77, -13), (87, -10), (90, -5)),
                L((40, 9), (49, 12), (46, 8), (68, 12)),
                L((39, -9), (53, -5), (49, -10), (62, -7)),
                star(69, 7.9, 3.1),
                star(25, -11, 2.9),
            ]
        )
        for x in range(45, 63, 4):
            d.append(L((x, 0), (x + 3, 4), w=0.93))
    if i == 3:
        d.extend(
            [
                A((18, -12), (53, -13), (50, 10), (94, 9), w=1.28),
                A((37, -11), (65, 0), (70, -13), (97, 1)),
                ink((48, -12), (68, -8), (77, -15), (91, -7)),
                star(45, 6, 4.3),
                star(87, 2, 3.8),
            ]
        )
        for x, y, a in [
            (50, 0, 33),
            (62, 10, 16),
            (64, 0.3, 5),
            (77, 4, 7),
            (77, -9, 0),
            (94, 6, -9),
        ]:
            d.append(
                move(
                    U(
                        [
                            A((-6, 0), (0, 5), (6, 0), w=0.93),
                            A((-6, 0), (0, -5), (6, 0), w=0.93),
                            ink((-4, 0), (-1, 0.2), (2, 0), w=1.1),
                        ]
                    ),
                    x,
                    y,
                    1,
                    a,
                )
            )
    return mirror(U(d))


art = U([portrait(1), flank(0)]).buffer(0.075).buffer(-0.075)
make("Lorean", art)
