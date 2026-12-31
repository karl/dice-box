"""Replace only the cavity-facing roof on existing verified lid masters."""
import numpy as np
from lid_interior import ORIGINAL_ANGLES, shapes
from selected_wireframe_mesh import (
    ROOT, ROOF, FLOOR, DEPTH, area, combine, difference, face_triangles,
    mesh_check, read_tris, rect, volume, walls, write_tris,
)

def roof_patch(cut, boundary):
    surround = difference(boundary, cut)
    return np.concatenate((face_triangles(surround, ROOF),
                           face_triangles(cut, FLOOR), walls(cut)))

def upgrade(t, cut):
    lo, hi = t.min(1), t.max(1)
    # Boolean/Blender exports can shift some points by a few microns; the
    # rectangular cavity boundary is exact in XY and excluded from other faces.
    sel = ((lo[:, 0] >= -80.5001) & (hi[:, 0] <= 80.5001)
           & (lo[:, 1] >= -12.5001) & (hi[:, 1] <= 12.5001)
           & (lo[:, 2] >= FLOOR-0.0001) & (hi[:, 2] <= ROOF+0.0001))
    patch = t[sel]
    v, iv = np.unique(patch.reshape(-1, 3), axis=0, return_inverse=True)
    f = iv.reshape(-1, 3)
    edges, counts = np.unique(np.sort(f[:, [0,1,1,2,2,0]].reshape(-1,2),axis=1),
                              axis=0, return_counts=True)
    border = v[np.unique(edges[counts==1])]
    assert len(border) == 4 and (counts <= 2).all(), border
    assert np.allclose(np.abs(border[:, :2]), [80.5,12.5])
    assert np.allclose(border[:,2], ROOF)
    assert np.count_nonzero(counts==1) == 4
    new = roof_patch(cut, rect(-80.5,-12.5,80.5,12.5))
    for pt in border:
        at = (new[:,:,:2] == pt[:2]).all(2)
        new[at] = pt  # preserve exact perimeter matches with untouched triangles
    updated = np.concatenate((t[~sel], new))
    assert mesh_check(t) == mesh_check(updated) == 5
    assert np.array_equal(t.min((0,1)), updated.min((0,1)))
    assert np.array_equal(t.max((0,1)), updated.max((0,1)))
    # The only possible volume difference is the engraving cut. Compare old
    # projected recess area, including minute existing boolean perturbations.
    normal = np.cross(patch[:,1]-patch[:,0],patch[:,2]-patch[:,0])
    old_floor = (abs(patch[:,:,2]-FLOOR)<.0001).all(1) & (normal[:,2]>0)
    old_area = normal[old_floor,2].sum()/2
    assert abs(volume(updated)-volume(t) - (old_area-area(cut))*DEPTH)<.03
    assert np.array_equal(updated[:len(t)-len(patch)], t[~sel])
    return updated, old_area

def main():
    cut = combine(shapes()[0])
    for path in sorted((ROOT/'cad/models').glob('*/Lid*.stl')):
        old = read_tris(path)
        new, old_area = upgrade(old, cut)
        write_tris(path,new)
        assert np.array_equal(read_tris(path),new)
        print(path.relative_to(ROOT), round(old_area,3), '->', round(area(cut),3),
              'mm²; exterior, magnet shells and winding unchanged', flush=True)

if __name__ == '__main__':
    main()
