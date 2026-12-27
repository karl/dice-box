import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from pathlib import Path

for p in sorted(Path("v16").glob("*.stl")):
    a = np.fromfile(
        p,
        dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")]),
        offset=84,
    )
    v, inv = np.unique(a["v"].reshape(-1, 3), axis=0, return_inverse=True)
    f = inv.reshape(-1, 3)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    e0, c = np.unique(np.sort(e, axis=1), axis=0, return_counts=True)
    _, lab = connected_components(
        coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(v), len(v))),
        directed=False,
    )
    vol = []
    z = []
    for i in np.unique(lab):
        tt = v[f[lab[f[:, 0]] == i]].astype(float)
        vol.append(
            np.einsum("ij,ij->i", tt[:, 0], np.cross(tt[:, 1], tt[:, 2])).sum() / 6
        )
        z.append((float(tt[:, :, 2].min()), float(tt[:, :, 2].max())))
    assert np.all(c == 2), p
    print(
        p.name,
        "bad edges",
        sum(c != 2),
        "bounds",
        np.ptp(v, axis=0),
        "shells",
        len(vol),
        "vol",
        np.round(vol, 3),
        "z",
        z,
    )
