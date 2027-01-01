"""Check front/back orientation and both independent end panels against the SVGs."""
import unittest

import manifold3d as mf
import numpy as np
from shapely import Point, Polygon

from archive import read_stl
from wraps import ADVENTURES, DRAGONS, RUNES, TILINGS, WRAPS, artwork
from fantasy_patterns import DEPTH, ROOT, V, YTOP, roof_miter


class WrapTests(unittest.TestCase):
    def test_artwork_and_grip(self):
        seam = YTOP + V[-1]/2
        grip = Polygon([(-25.553, seam), (-21.03, seam-7.421),
                        (21.03, seam-7.421), (25.553, seam),
                        (21.03, seam+7.421), (-21.03, seam+7.421)])
        for kind in WRAPS.values():
            with self.subTest(kind=kind):
                self.assertGreater(artwork(kind, "wrap").distance(grip), 1)
                left, right = artwork(kind, "left"), artwork(kind, "right")
                if kind == "Wyrmhide" or (kind in TILINGS.values() and kind not in (
                    "TruchetRibbons", "FracturedBasalt", "ShiftingShards"
                )):
                    self.assertTrue(left.equals(right))
                else:
                    self.assertFalse(left.equals(right))

    def test_assembled_faces(self):
        for kind in WRAPS.values():
            for w in (3, 4):
                for half in ("Base", "Lid"):
                    v, f = read_stl(ROOT / "cad/models" / kind / f"{half}{w}.stl")
                    body = mf.Manifold(mf.Mesh64(v, f.astype(np.uint64)))
                    if half == "Lid":
                        body = body.rotate((180, 0, 0)).translate((0, 0, 29.6))
                    for panel, sign in (("left", -1), ("right", 1), ("wrap", -1), ("wrap", 1)):
                        art = artwork(kind, panel)
                        edges = art.boundary
                        counts = [0, 0]
                        for u in np.linspace(-12, 12, 19):
                            for height in np.linspace(2.5, 13.9, 11):
                                z = height if half == "Base" else 29.6-height
                                if panel == "wrap":
                                    # Sample beyond the central grip recess.
                                    p = [u+49, sign*16.5, z]
                                    n = np.array([0., sign, 0.])
                                    uv = Point(p[0], -sign*(YTOP+V[-1]/2+14.8-z))
                                else:
                                    p = [sign*90., sign*u, z]
                                    n = np.array([sign, 0., 0.])
                                    uv = Point(u, 14.8-z)
                                if edges.distance(uv) < .13:
                                    continue
                                carved = art.contains(uv)
                                # Follow the cutter's bevel miter. A normal ray near
                                # the bevel may hit a slanted groove wall first.
                                m = n.copy()
                                m[2] = (np.sqrt(2)-1)*(z-14.8)/13.05
                                ray = body.ray_cast(p+.5*m, p-.8*m)
                                self.assertTrue(ray)
                                depth = np.dot(p-np.asarray(ray[0].position), n)
                                self.assertAlmostEqual(depth, DEPTH if carved else 0, delta=.025,
                                                       msg=str((kind, half, panel, sign, uv)))
                                counts[carved] += 1
                        self.assertGreater(min(counts), 5, (kind, half, panel, sign))

    def test_engraved_lid_depth(self):
        # The print orientation puts the SVG directly on the XY plane.
        from shapely import contains_xy, points, dwithin
        x, y = np.meshgrid(np.arange(-85.5, 86), np.arange(-14., 15))
        for kind in (*RUNES.values(), *ADVENTURES.values(), *TILINGS.values(), *DRAGONS.values()):
            art = artwork(kind, "wrap")
            inside = contains_xy(art, x, y)
            clear = ~dwithin(art.boundary, points(x, y), .15)
            for width in (3, 4):
                v, f = read_stl(ROOT / "cad/models" / kind / f"Lid{width}.stl")
                body = mf.Manifold(mf.Mesh64(v, f.astype(np.uint64)))
                for u, w, carved in zip(x[clear], y[clear], inside[clear]):
                    p = np.array([u, w, 0.])
                    m = roof_miter(p)
                    m[2] = -1
                    ray = body.ray_cast(p+.1*m, p-.65*m)
                    self.assertTrue(ray)
                    self.assertAlmostEqual(ray[0].position[2], DEPTH if carved else 0,
                                           delta=.025, msg=str((kind, width, u, w)))

    def test_minotaur_route(self):
        """Trace the assembled maze on a 0.5 mm grid across the long folds."""
        from scipy.ndimage import binary_erosion, label

        for width in (3, 4):
            parts = {}
            for part in ("Base", "Lid"):
                path = ROOT / "cad/models/TheMinotaursMaze" / f"{part}{width}.stl"
                v, f = read_stl(path)
                body = mf.Manifold(mf.Mesh64(v, f.astype(np.uint64)))
                if part == "Lid":
                    body = body.rotate((180, 0, 0)).translate((0, 0, 29.6))
                parts[part] = body

            # Stay inside the outer walls, so there's no shortcut around the box.
            xs = np.arange(-84, 84.5, .5)
            us = np.arange(-40.5, 41, .5)
            free = np.zeros((len(us), len(xs)), dtype=bool)
            for j, u in enumerate(us):
                t, sign = abs(u) - YTOP, -np.sign(u)
                if t <= 0:
                    y, z, ny, nz = -u, 29.6, 0, 1
                elif t < V[1]:
                    d = t / np.sqrt(2)
                    y, z = sign * (YTOP + d), 29.6 - d
                    ny, nz = sign / np.sqrt(2), 1 / np.sqrt(2)
                else:
                    y, z, ny, nz = sign * 16.5, 27.85 - t + V[1], sign, 0
                body = parts["Lid" if z > 14.8 else "Base"]
                for i, x in enumerate(xs):
                    hits = body.ray_cast([x, y+.5*ny, z+.5*nz], [x, y-.7*ny, z-.7*nz])
                    if hits:
                        _, hy, hz = hits[0].position
                        free[j, i] = (y-hy)*ny + (z-hz)*nz < DEPTH / 2

            def connected():
                # Require a millimetre of space around the path.
                regions, _ = label(binary_erosion(free, iterations=2))
                row = regions[len(us)//2]
                return row[3] != 0 and row[3] == row[-4]

            self.assertTrue(connected(), width)
            free[np.ix_(abs(us) <= 13, abs(xs) <= 12)] = False
            self.assertFalse(connected(), width)
