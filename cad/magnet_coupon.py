"""Open pockets to test real-magnet XY fit without a full box or pause."""
from pathlib import Path
import manifold3d as mf
import trimesh

ROOT = Path(__file__).resolve().parent.parent
CLEARANCES = (0.10, 0.15, 0.20, 0.25, 0.30)


def make_coupon(width):
    # A notch at the left marks the 0.10 mm end. All pockets have the
    # same depth and orientation as their corresponding printed box.
    body = mf.Manifold.cube((44, 16, 4))
    body -= mf.Manifold.cube((2, 3, 5)).translate((-.5, -.5, -.5))
    for i, c in enumerate(CLEARANCES):
        tool = mf.Manifold.cube((width + c, 10 + c, 2.5)).translate(
            (6 + 8 * i - (width + c) / 2, 8 - (10 + c) / 2, 1.8)
        )
        body -= tool
    assert body.status() == mf.Error.NoError
    m = body.to_mesh()
    mesh = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts, process=False)
    assert mesh.is_watertight and mesh.is_winding_consistent
    path = ROOT / 'projects' / f'MagnetFit-10x{width}x2.stl'
    mesh.export(path)
    return path


if __name__ == '__main__':
    for width in (3, 4):
        print(make_coupon(width))
