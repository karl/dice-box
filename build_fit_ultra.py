"""Build a smaller V16 fit test, preserving the original dice contact faces.

The 3 mm high, slightly steeper than 45-degree external foot taper removes solid volume without creating
an enclosed roof or adding internal perimeters. Keep the original floor datum.
"""
from pathlib import Path

import manifold3d as m
import numpy as np
from shapely.geometry import MultiPoint

# Load the shared mesh helpers without producing the older fit gauge.
from build_fit_lite import read, save, box

M = m.Manifold
OUT = Path("fit-ultra")
OUT.mkdir(exist_ok=True)
MARGIN = 1.0
TAPER = 3.0
BRIDGE_HEIGHT = 0.8
BRIDGE_WIDTH = 4.0

total_old = total_lite = total_ultra = 0
for name, height, names, shift in [
    ("BaseTest", 9.4, ["D4", "D6", "D8"], (52.25, 0, -8.2)),
    ("LoreanTest", 11.2, ["D10", "Percentile", "D12", "D20"], (-36.75, 0, -6.4)),
]:
    original = read(Path("v16") / (name + ".stl"))
    lite = read(Path("fit-lite") / (name + ".stl"))
    flat = original.trim_by_plane((0, 0, -1), -height)
    lo, _, _, hi, _, _ = flat.bounding_box()
    cavities = sorted(
        [c for c in (box(hi-lo, 30.6, height, (lo+hi)/2)-flat).decompose()
         if c.volume() > 1],
        key=lambda c: c.bounding_box()[0],
    )
    assert len(cavities) == len(names)
    masks = []
    protected = []
    for cavity in cavities:
        p = cavity.to_mesh().vert_properties[:, :2]
        outline = MultiPoint(p).convex_hull.buffer(MARGIN, quad_segs=6)
        full = np.asarray(outline.exterior.coords[:-1])
        foot = np.asarray(outline.buffer(-TAPER * 0.88).exterior.coords[:-1])
        mask = M.hull_points(np.vstack([
            np.c_[foot, np.zeros(len(foot))],
            np.c_[full, np.full(len(full), TAPER)],
            np.c_[full, np.full(len(full), height + 0.01)],
        ]))
        # The taper must not touch the cavity or its nearly 1 mm horizontal
        # protection band. A short cylinder avoids a degenerate 2D Minkowski sum.
        protection = cavity.minkowski_sum(
            M.cylinder(0.002, 0.97, 0.97, 32).translate((0, 0, -0.001))
        )
        assert (protection - mask).volume() < 1e-5
        masks.append(mask)
        protected.append(protection)
    centers = [(c.bounding_box()[0]+c.bounding_box()[3])/2 for c in cavities]
    masks.append(box(centers[-1]-centers[0], BRIDGE_WIDTH, BRIDGE_HEIGHT,
                     (centers[0]+centers[-1])/2))
    ultra = (flat ^ M.batch_boolean(masks, m.OpType.Add)).simplify(0.00001)
    assert ultra.status() == m.Error.NoError and len(ultra.decompose()) == 1
    assert abs(ultra.bounding_box()[2]) < 1e-6
    assert abs(ultra.bounding_box()[5]-height) < 1e-5
    assert (ultra-lite).volume() < 1e-3
    # No part of the protected material in the original cavity seats was removed.
    for c, p, n in zip(cavities, protected, names):
        assert ((flat ^ p) - ultra).volume() < 1e-4
        die = read(Path("v16") / (n + ".stl")).translate(shift)
        assert (die ^ ultra).volume() < 1e-4
        assert abs(die.bounding_box()[5] + .6 - (28.4 + shift[2])) < 1e-5
    # Verify material on each successive print layer can be reached from the
    # layer below within a 45-degree offset, apart from numerical boundary noise.
    prev = ultra.slice(0.001)
    worst = 0.0
    for z in np.arange(0.2, height, 0.2):
        curr = ultra.slice(z)
        worst = max(worst, (curr - prev.offset(.215, quality=32)).area())
        prev = curr
    assert worst < 0.08, (name, worst)
    print(name, f"original {original.volume():.1f}; lite {lite.volume():.1f}; "
          f"ultra {ultra.volume():.1f} mm³; height {height:.1f} mm; "
          f"max unsupported slice area {worst:.4f} mm²")
    save(ultra, OUT / (name + ".stl"))
    total_old += original.volume()
    total_lite += lite.volume()
    total_ultra += ultra.volume()
print(f"Solid volume savings: {100*(1-total_ultra/total_lite):.1f}% vs lite; "
      f"{100*(1-total_ultra/total_old):.1f}% vs original")
