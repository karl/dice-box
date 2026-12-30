"""Sub-print-resolution tessellation cleanup and digital validation."""

import json

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from selected_wireframe_mesh import OUT, mesh_check, read_tris, volume, write_tris

DIR = OUT / "tile-unwarped"


def cleanup(t):
    v, iv = np.unique(t.reshape(-1, 3), axis=0, return_inverse=True)
    f = iv.reshape(-1, 3)
    pairs = cKDTree(v).query_pairs(0.00025, output_type="ndarray")
    par = np.arange(len(v))

    def root(i):
        while par[i] != i:
            i = par[i]
        return i

    for a, b in pairs:
        a, b = root(a), root(b)
        if a != b:
            par[b] = a
    f = np.array([root(i) for i in f.ravel()]).reshape(-1, 3)
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 0] != f[:, 2]) & (f[:, 1] != f[:, 2])]
    f = f[np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).any(1)]

    def dedup(f):
        keys = np.sort(f, axis=1)
        _, rev, counts = np.unique(
            keys, axis=0, return_inverse=True, return_counts=True
        )
        keep = np.ones(len(f), dtype=bool)
        for n in np.flatnonzero(counts > 1):
            ids = np.flatnonzero(rev == n)
            signs = []
            for i in ids:
                a, b, c = f[i]
                signs.append(1 if int(a < b) + int(b < c) + int(c < a) == 2 else -1)
            keep[ids] = False
            if sum(signs):
                keep[ids[np.argmax(signs) if sum(signs) > 0 else np.argmin(signs)]] = (
                    True
                )
        return f[keep]

    f = dedup(f)
    for attempt in range(20):
        edges = np.sort(
            np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1
        )
        e, c = np.unique(edges, axis=0, return_counts=True)
        if np.all(c == 2):
            break
        # Exact coplanar boolean triangulation can leave an extra triangular
        # face on an already closed skin (three incident faces on all edges).
        # Remove only the face whose three edges are surplus, then revalidate.
        extra = {tuple(x) for x in e[c == 3]}
        removed = False
        if extra:
            bal = {p: 0 for p in extra}
            for face in f:
                for a, b in zip(face, np.roll(face, -1)):
                    key = tuple(sorted((int(a), int(b))))
                    if key in bal:
                        bal[key] += 1 if a < b else -1
            for idx, face in enumerate(f):
                pairs = [
                    (tuple(sorted((int(a), int(b)))), 1 if a < b else -1)
                    for a, b in zip(face, np.roll(face, -1))
                ]
                if all(
                    key in extra and bal[key] == direction for key, direction in pairs
                ):
                    f = np.delete(f, idx, axis=0)
                    removed = True
                    break
        if removed:
            continue
        # Close only tiny triangular tessellation holes, not a design gap.
        # The maximum accepted hole diameter is 0.025 mm (well below
        # the nozzle diameter); the missing face must have consistent winding.
        one = {tuple(x) for x in e[c == 1]}
        if one:
            directed = {}
            for face in f:
                for a, b in zip(face, np.roll(face, -1)):
                    if tuple(sorted((int(a), int(b)))) in one:
                        directed.setdefault(int(a), []).append(int(b))
            added = []
            used = set()
            for a, ends in directed.items():
                if len(ends) != 1:
                    continue
                b = ends[0]
                if len(directed.get(b, [])) != 1:
                    continue
                cc = directed[b][0]
                if directed.get(cc) != [a]:
                    continue
                key = tuple(sorted((a, b, cc)))
                if key in used:
                    continue
                tv = v[[a, b, cc]]
                if (
                    np.max(np.linalg.norm(np.roll(tv, -1, axis=0) - tv, axis=1)) < 0.025
                    and np.cross(tv[1] - tv[0], tv[2] - tv[0]).any()
                ):
                    added.append((a, cc, b))
                    used.add(key)
            if added:
                f = np.vstack([f, np.array(added)])
                continue
        boundary = e[c != 2]
        nodes = np.unique(boundary)
        tree = cKDTree(v[nodes])
        splits = {}
        for a, b in boundary:
            d = v[b].astype(float) - v[a]
            l = np.linalg.norm(d)
            if l < 1e-8:
                continue
            candidates = nodes[
                tree.query_ball_point((v[a].astype(float) + v[b]) / 2, l / 2 + 0.0001)
            ]
            p = v[candidates].astype(float) - v[a]
            t = p @ d / l**2
            good = (
                (t > 1e-5)
                & (t < 1 - 1e-5)
                & (np.linalg.norm(p - t[:, None] * d, axis=1) < 0.00007)
            )
            if np.any(good):
                splits[(a, b)] = list(candidates[good][np.argsort(t[good])])
        if not splits:
            # A micrometre-scale sliver at an intersection may survive
            # welding. Collapse only its shortest offending edge, not
            # nearby legitimate patterned edges or internal details.
            lengths = np.linalg.norm(v[boundary[:, 1]] - v[boundary[:, 0]], axis=1)
            a, b = boundary[np.argmin(lengths)]
            if min(lengths) > 0.006:
                break
            f[f == b] = a
            f = f[(f[:, 0] != f[:, 1]) & (f[:, 0] != f[:, 2]) & (f[:, 1] != f[:, 2])]
            f = dedup(f)
            continue
        faces = []
        for tri in f:
            queue = [tuple(tri)]
            while queue:
                tri = queue.pop()
                done = False
                for a, b, c in [tri, tri[1:] + tri[:1], tri[2:] + tri[:2]]:
                    key = tuple(sorted((a, b)))
                    if key in splits:
                        mids = splits[key] if a < b else splits[key][::-1]
                        seq = [a] + mids + [b]
                        queue.extend(
                            (x, y, c) for x, y in zip(seq, seq[1:]) if c not in (x, y)
                        )
                        done = True
                        break
                if not done:
                    faces.append(tri)
        f = dedup(np.asarray(faces))
    # Do not conceal a real hole or intersection: require exactly two
    # oppositely wound faces per edge before the mesh is accepted.
    try:
        assert mesh_check(v[f]) == 5
    except AssertionError as ex:
        print("mesh check", ex, flush=True)
        e, c = np.unique(
            np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1),
            axis=0,
            return_counts=True,
        )
        print(
            "edge issues",
            np.unique(c, return_counts=True),
            v[e[c != 2]][:15],
            flush=True,
        )
        raise
    # Fix only single-precision collinearity while preserving the bed.
    # Check every adjacent face before accepting a displacement.
    neighbors = {}
    for idx, face in enumerate(f):
        for j in face:
            neighbors.setdefault(j, []).append(idx)
    rot = np.array([[1, 1], [-1, 1]]) / np.sqrt(2)

    def transform(x):
        q = x.astype(float)
        q[:, :2] = q[:, :2] @ rot
        return q

    vr = transform(v)
    center = (vr.min(0) + vr.max(0)) / 2

    def counts(x, faces):
        raw = x[faces]
        rr = (
            (transform(raw.reshape(-1, 3)) - center)
            .reshape(-1, 3, 3)
            .astype(np.float32)
        )
        return np.cross(raw[:, 1] - raw[:, 0], raw[:, 2] - raw[:, 0]).any(1) & np.cross(
            rr[:, 1] - rr[:, 0], rr[:, 2] - rr[:, 0]
        ).any(1)

    for attempt in range(20):
        bad = np.flatnonzero(~counts(v, f))
        if not len(bad):
            break
        for i in bad:
            if counts(v, f[i : i + 1])[0]:
                continue
            solved = False
            for j in f[i]:
                old = v[j].copy()
                adj = f[neighbors[j]]
                nbad = np.sum(~counts(v, adj))
                for delta in [
                    0.000035,
                    -0.000035,
                    0.00008,
                    -0.00008,
                    0.00015,
                    -0.00015,
                ]:
                    for axis in [2, 0, 1]:
                        if axis == 2 and (
                            old[2] < 0.001 or old[2] > v[:, 2].max() - 0.001
                        ):
                            continue
                        v[j] = old
                        v[j, axis] += delta
                        if (
                            counts(v, f[i : i + 1])[0]
                            and np.sum(~counts(v, adj)) < nbad
                        ):
                            solved = True
                            break
                    if solved:
                        break
                if solved:
                    break
                v[j] = old
    assert counts(v, f).all(), "could not stabilise tessellation"
    assert mesh_check(v[f]) == 5
    return v[f]


def cavities(t):
    v, iv = np.unique(t.reshape(-1, 3), axis=0, return_inverse=True)
    f = iv.reshape(-1, 3)
    e = np.unique(
        np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1),
        axis=0,
    )
    _, lab = connected_components(
        coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v), len(v))),
        directed=False,
    )
    vals = []
    for i in np.unique(lab):
        shell = t[lab[f[:, 0]] == i]
        vv = volume(shell)
        if vv < 0:
            vals.append([*shell.min((0, 1)), *shell.max((0, 1)), vv])
    return np.array(sorted(vals, key=lambda v: v[0]))


def verify(p):
    old = read_tris(p)
    new = cleanup(old)
    src = read_tris(OUT / "tile-patterns" / "blanks" / p.parent.name / p.name)
    assert np.allclose(src.min((0, 1)), new.min((0, 1)), atol=0.001) and np.allclose(
        src.max((0, 1)), new.max((0, 1)), atol=0.001
    )
    a, b = cavities(src), cavities(new)
    assert a.shape == b.shape == (4, 7) and np.allclose(a, b, atol=0.004), (a, b)
    assert abs(volume(new) - volume(old)) < 0.01
    write_tris(p, new)
    result = {
        "triangles": len(new),
        "shell_count": 5,
        "volume_mm3": volume(new),
        "cavity_bounds_and_volumes": b.tolist(),
        "size_mm": (new.max((0, 1)) - new.min((0, 1))).tolist(),
    }
    print(
        p.relative_to(DIR),
        result["triangles"],
        "closed triangles; all four magnet cavities unchanged",
        flush=True,
    )
    p.with_suffix(".json").write_text(json.dumps(result, indent=2))
