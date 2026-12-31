"""Regression checks for the physical print feedback revision."""
import unittest
from dataclasses import replace
from math import sqrt

import numpy as np

from bevel_layout import station_series, seam_stations
from dice import make_dice
from parameters import Dimensions, outer_profile_specs
from seam import seam_geometry
from selected_wireframe_mesh import DEPTH
from texture import anchored_sections


class PrintFeedbackTests(unittest.TestCase):
    def test_uniform_exterior_chamfers(self):
        from tile_patterns import R
        p = Dimensions()
        base = outer_profile_specs(p, False)
        lid = outer_profile_specs(p, True)
        self.assertEqual(base, lid)
        c = p.corner
        self.assertEqual(c, 1.75)
        self.assertEqual(base[0][:3], (0, c, c))
        self.assertEqual(base[1], (c, 0, 0, c, c))
        # The diagonal corner face retreats by c along its own normal.
        self.assertAlmostEqual((2 * c + base[0][3] - c) / sqrt(2), c)
        np.testing.assert_allclose(R[0, :, :2], R[-1, :, :2])
        self.assertAlmostEqual(R[1, 0, 2], c)
        self.assertAlmostEqual(R[-1, 0, 2] - R[-2, 0, 2], c)

    def test_lower_seats_preserve_calibrated_shape(self):
        p = Dimensions()
        old = make_dice(replace(p, seat_lowering=0))
        new = make_dice(p)
        for a, b in zip(old, new):
            np.testing.assert_allclose(b - a, np.tile([0, 0, -1], (len(a), 1)), atol=1e-7)
        self.assertEqual(p.fit_floor, replace(p, seat_lowering=0).fit_floor)

    def test_flattened_seam_tips(self):
        p = Dimensions()
        xy, _, z, _ = seam_geometry(p)
        amplitude = p.virtual_pitch / (4 * sqrt(3))
        self.assertAlmostEqual(z.max(), p.half_height + amplitude - p.seam_tip_flat)
        self.assertAlmostEqual(z.min(), p.half_height - amplitude + p.seam_tip_flat)
        # At least one actual flat crest is 1 mm wide, not an isolated vertex.
        spans = np.linalg.norm(np.diff(xy, axis=0), axis=1)
        self.assertTrue(np.any((abs(np.diff(z)) < 1e-8) & (spans >= 0.50-1e-5)))

    def test_lower_main_panels_keep_pitch(self):
        p = Dimensions()
        z, rings = anchored_sections(p, False)
        stations = station_series(p, rings, z, False)
        self.assertTrue(np.all(np.diff(stations, axis=1) > 0))
        seam = seam_stations(p, rings[-1])
        for i, j in ((0, 2), (4, 7), (9, 12), (14, 17), (19, 21)):
            metric = np.linalg.norm(rings[:, j] - rings[:, i], axis=1)
            scale = (stations[:, j] - stations[:, i]) / metric
            np.testing.assert_allclose(scale, (seam[j] - seam[i]) / metric[-1], atol=1e-8)

    def test_engraving_depth(self):
        self.assertEqual(DEPTH, 0.8)


if __name__ == "__main__":
    unittest.main()
