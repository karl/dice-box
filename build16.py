import manifold3d as m, numpy as np
from pathlib import Path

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


def mesh(f):
    a = np.fromfile(f + ".stl", dtype="3f4,(3,3)f4,u2", offset=84)["f1"].reshape(-1, 3)
    v, inv = np.unique(a, axis=0, return_inverse=True)
    return m.Manifold(m.Mesh(v, inv.reshape(-1, 3).astype("I")))


from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
import itertools

g = (1 + np.sqrt(5)) / 2
pairs = list(itertools.product([-1, 1], repeat=2))
cube = np.array(list(itertools.product([-1.0, 1.0], repeat=3)))
ico = np.array([np.roll([0, a, g * b], i) for i in range(3) for a, b in pairs])
dod = np.vstack(
    (cube, [np.roll([0, a / g, b * g], i) for i in range(3) for a, b in pairs])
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
sizes = [17.2, 16, 15.2, 16.4, 16.4, 18.4, 20]


def orient(v, h):
    n = ConvexHull(v).equations[0, :3]
    r = Rotation.align_vectors([[0, 0, -1]], [n])[0].apply(v)
    r[:, 2] -= r[:, 2].min()
    r *= h / r[:, 2].max()

    def spin(a):
        return Rotation.from_euler("z", a, degrees=True).apply(r)

    v = min(
        (spin(a) for a in np.linspace(0, 180, 1801)),
        key=lambda v: round(np.ptp(v[:, 0]), 5) + 0.0001 * np.ptp(v[:, 1]),
    )
    v[:, :2] -= (v[:, :2].min(0) + v[:, :2].max(0)) / 2
    return v.round(5)


V = [orient(v, h) for v, h in zip([tet, cube, octa, ten, ten, dod, ico], sizes)]
for v in V:
    print(np.ptp(v, 0), v[v[:, 2] < 0.01].round(2))
X = [-77, -53, -28, -3, 22.5, 48.5, 76]
V[0] = V[0][:, [1, 0, 2]]
V[0][:, 2] = sizes[0] - V[0][:, 2]
V[1][:, 0] *= -1
names = ["D4", "D6", "D8", "D10", "Percentile", "D12", "D20"]


def disk(r):
    t = np.arange(24) * np.pi / 12
    return np.array([np.cos(t) * r, np.sin(t) * r, np.zeros_like(t)]).T


# Swept removal volume, laterally offset; final 0.8 mm of the mouth flares out
tools = []
dice = []
for x, v, h, n in zip(X, V, sizes, names):
    f = round(27.8 - h, 2)
    v = v + [x, 0, f]
    die = M.hull_points(v)
    dice.append(die)
    write(die, n)
    tool = M.hull_points(
        np.vstack([v, v + [0, 0, 21]])[:, None, :].__add__(disk(0.55)).reshape(-1, 3)
    )
    if n == "D4":
        # A gravity seat on three matching faces. Clear the tip and relieve all ridges.
        tip = v[v[:, 2].argmin()]
        tool = die + M.cylinder(12, 1.85, 1.85, 48).translate((tip[0], tip[1], 9.6))
        for corner in v[v[:, 2] > 27]:
            tool += M.hull_points(
                np.vstack(
                    [
                        disk(0.65) + tip,
                        disk(0.65) + corner,
                        disk(0.65) + tip + [0, 0, 17.2],
                    ]
                )
            )
    upper = tool.trim_by_plane((0, 0, 1), 16.8).trim_by_plane((0, 0, -1), -17.6)
    pts = upper.to_mesh().vert_properties[:, :3].astype(float)
    pts2 = pts[pts[:, 2] > 17.59]
    flare = M.hull_points(
        np.vstack([pts, (pts2[:, None, :] + disk(0.8)).reshape(-1, 3)])
    )
    tool = tool + flare
    tools.append(tool)
# cut from a common solid, retaining V5 below the floor and at the rim
tool = M.batch_boolean(tools, m.OpType.Add)
blank = box(179.8, 33.55, 1.9, 17.6) - box(54.8, 6, 16.4, 19).translate((0, -18, 0))
allDice = M.batch_boolean(dice, m.OpType.Add)
for w in "34":
    base = ((mesh("v5/Base" + w) + blank) - tool).simplify(0.0001)
    lid = mesh("v16/Lorean" + w).rotate((180, 0, 0)).translate((0, 0, 32.8))
    write(base, "Base" + w)
    for a, b in [(base, lid), (base, allDice), (lid, allDice)]:
        print("overlap", (a ^ b).volume())
        assert abs((a ^ b).volume()) < 0.0001
    for d in dice:
        assert abs((base ^ d.translate((0, 0, 3))).volume()) < 0.0001
    for x, y in [(0, 0.23), (0.23, 0)]:
        assert abs((base ^ lid.translate((x, y, 0))).volume()) < 0.0001
# Height gauge end stops locate a ruler at the inner lid plane
for left, right, z, n in [
    (-89, -15.5, 8.2, "BaseTest"),
    (-15.5, 89, 6.4, "LoreanTest"),
]:
    t = box(right - left, 30.6, z, 17.6).translate(((left + right) / 2, 0, 0)) - (
        M.batch_boolean(tools[:3] if n == "BaseTest" else tools[3:7], m.OpType.Add)
    )
    for sign, xx in [(-1, left), (1, right)]:
        t += box(3.4, 30.6, z, 28.4).translate((xx + sign * 1.68, 0, 0))
    t = t.translate((-(left + right) / 2, 0, -z)).simplify(0.0001)
    write(t, n)
