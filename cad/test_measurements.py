import unittest
from pathlib import Path

import numpy as np

from build import configuration, DICE
from dice import make_dice
from parameters import Dimensions
from recut import validate


class Measurements(unittest.TestCase):
    def test_page_defaults(self):
        root = Path(__file__).resolve().parents[1]
        js = (root / "site/measurements.js").read_text()
        self.assertEqual(js, (root / "docs/measurements.js").read_text())
        for key, size in zip(DICE, Dimensions.dice_heights):
            self.assertIn(f"{key}: {size:.2f}", js)

    def test_link_and_override(self):
        result = configuration("https://karl.github.io/dice-box/?pattern=Smooth&text=A%2BB+C"
                               "&font=Uncial&d100=15.40&d10=15.81&magnet_width=3", d10=15.7)
        self.assertEqual(result["dice_heights"], (16.94, 14.82, 14.7, 15.7, 15.4, 18.52, 19.92))
        self.assertEqual(result["text"], "A+B C")
        self.assertEqual(result["pattern"], "smooth")
        self.assertEqual(result["magnet_width"], 3)
        self.assertEqual(result["font"], "Uncial")

    def test_invalid(self):
        for query in ("d6=nan", "d10=-1", "d8=", "d20=inf", "d100=1&d100=2", "pattern=xxx"):
            with self.assertRaises(ValueError):
                configuration("https://example.org/?" + query)
        with self.assertRaisesRegex(ValueError, "D20"):
            validate(Dimensions(dice_heights=configuration(d20=24)["dice_heights"]))

    def test_actual_geometry(self):
        p = Dimensions()
        validate(p)
        for i, v in enumerate(make_dice(p)):
            # Sloping the tetrahedron puts the opposite face normal along X.
            self.assertAlmostEqual(np.ptp(v[:, 0 if i == 0 else 2]), p.dice_heights[i], places=4)
            self.assertAlmostEqual(p.lid_plane - v[:, 2].max(), p.headroom)
