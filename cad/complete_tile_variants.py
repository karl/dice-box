"""Derive magnet widths from the same verified exterior, replacing only sealed cavities."""

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from selected_wireframe_mesh import OUT, mesh_check, read_tris, volume, write_tris
from verify_tile_options import verify

DIR = OUT / "tile-unwarped"


def shells(t):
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
    return [t[lab[f[:, 0]] == i] for i in np.unique(lab)]


def swap(folder, part):
    source = read_tris(folder / f"{part}4.stl")
    dst = read_tris(OUT / "tile-patterns" / "blanks" / folder.name / f"{part}3.stl")
    ext = [x for x in shells(source) if volume(x) > 0]
    cav = [x for x in shells(dst) if volume(x) < 0]
    assert len(ext) == 1 and len(cav) == 4
    new = np.concatenate(ext + cav)
    assert mesh_check(new) == 5
    p = folder / f"{part}3.stl"
    write_tris(p, new)
    verify(p)
