from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import trimesh
from bed_bevel_prototype import envelope, grip_cut
from build123d import export_stl
from dice import make_seats
from lid_interior import shapes
from model import make_base, make_lid
from parameters import Dimensions
from regular_roof import cutter_mesh
from seam import manifold, pair
from selected_wireframe_mesh import OUT, build_lid, combine
from texture import surface_mesh


def load(path):
    m = trimesh.load_mesh(path)
    return manifold(m.vertices, m.faces)


def native(shape):
    with TemporaryDirectory() as d:
        path = Path(d) / "part.stl"
        assert export_stl(shape, path, tolerance=0.005, angular_tolerance=0.1)
        return load(path)


def save(m, path):
    assert not m.is_empty() and m.status() == mf.Error.NoError
    t = m.to_mesh()
    mesh = trimesh.Trimesh(t.vert_properties[:, :3], t.tri_verts, process=False)
    assert mesh.is_watertight
    path.parent.mkdir(parents=True, exist_ok=True)
    mesh.export(path)
    print(path.name, round(m.volume(), 2), "mm³", flush=True)


if __name__ == "__main__":
    p = Dimensions()
    tools = make_seats(p)[1]
    folder = OUT / "hex"
    motifs = combine(shapes()[0])
    base_skin, lid_skin = [manifold(*surface_mesh(p, lid)[:2]) for lid in (False, True)]
    roof = manifold(*cutter_mesh(p))
    for w in (3, 4):
        base, lid = pair(p, native(make_base(p, tools, w)), native(make_lid(p, w)))
        save(base ^ base_skin, folder / f"Base{w}.stl")
        save((lid ^ lid_skin) - roof, folder / f"Blank{w}.stl")
        build_lid(folder / f"Blank{w}.stl", folder / f"Lid{w}.stl", motifs)
    envelope()
    grip_cut()
