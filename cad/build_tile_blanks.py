"""Native, mechanically unchanged V33 smooth parts for alternative tile skins.

Retain the approved D4/D20 seats, interior wireframes, magnets and later
base bed bevel + grip angle. A separate parametric wrapping tool adds
the alternate relief and matching seams to these blanks.
"""

import model
from build123d import export_stl
from dice import make_seats
from geometry import polyhedron, solid
from lid_interior import shapes
from parameters import Dimensions, outer_profile_specs
from selected_wireframe_mesh import (
    OUT,
    build_lid,
    combine,
    mesh_check,
    read_tris,
    volume,
)

P = Dimensions()
DIR = OUT / "tile-patterns" / "blanks"


def profile(p, lid):
    if lid:
        return outer_profile_specs(p, lid)
    # Same planar bevel extended to bed, as in the approved local refinement.
    return [
        (0, 2.282 / 2.16 * 2.71, 2.171 / 2.16 * 2.71, p.corner, p.corner),
        (2.71, 0, 0, p.corner, p.corner),
        (6.82, 0, 0, p.corner, p.corner),
        (p.half_height, 0, 0, p.corner, p.corner),
    ]


def grip_cuts():
    y0 = -P.width / 2 + 1.466 + 3
    x0 = P.grip_break_width / 2
    y1 = -19
    slope = P.grip_side_run / P.grip_depth
    for s in [-1, 1]:
        xy = [
            (s * (x0 - 0.2), y0),
            (s * x0, y0),
            (s * (x0 + slope * (y0 - y1)), y1),
            (s * (x0 - 0.2), y1),
        ]
        yield polyhedron(
            [(x, y, z) for x, y in xy for z in [P.half_height, P.mouth_z + 0.2]]
        )


def save(s, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    assert export_stl(s, path, tolerance=0.005, angular_tolerance=0.1)
    t = read_tris(path)
    print(
        path,
        "shells",
        mesh_check(t),
        "volume",
        volume(t),
        "bounds",
        t.min((0, 1)),
        t.max((0, 1)),
        flush=True,
    )


if __name__ == "__main__":
    model.outer_profile_specs = profile
    dice, tools = make_seats(P)
    motifs = combine(shapes()[0])
    for w in [3, 4]:
        base = solid(
            model.make_base(P, tools, w).cut(*grip_cuts()), "smooth refined base"
        )
        lid = model.make_lid(P, w)
        folder = DIR / "Plain"
        save(base, folder / f"Base{w}.stl")
        save(lid, folder / f"BlankLid{w}.stl")
        build_lid(folder / f"BlankLid{w}.stl", folder / f"Lid{w}.stl", motifs)
