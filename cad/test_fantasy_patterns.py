"""Guard the secondary detail and spacing of the fantasy repeats."""
import unittest

from shapely import affinity
from shapely.geometry import box

from fantasy_patterns import PERIODS, field


class FantasyTests(unittest.TestCase):
    def test_repeat_and_detail(self):
        for kind, (w, h) in PERIODS.items():
            with self.subTest(pattern=kind):
                bounds = (-w/2, -h/2, w/2, h/2)
                pattern = field(kind, (-2*w, -2*h, 2*w, 2*h))
                cell = box(*bounds)
                cut = pattern.intersection(cell)
                for dx, dy in [(w, 0), (0, h)]:
                    adjacent = affinity.translate(pattern, dx, dy).intersection(cell)
                    self.assertLess(cut.symmetric_difference(adjacent).area, 1e-6)
                # Keep enough uncut surface between the secondary ornaments.
                self.assertGreater(cut.area/cell.area, .23)
                fraction = cut.area/cell.area
                if kind == "ChainmailRaised":
                    self.assertAlmostEqual(fraction, .559, delta=.01)
                else:
                    self.assertLess(fraction, .40)
