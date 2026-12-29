"""Centre every optional typeface within the original flat grip face."""
import unittest
try:
    from grip_engraving import FONTS, lettering, P, DEFAULT_GRIP_FONT
except ImportError:
    FONTS=None

@unittest.skipIf(FONTS is None,"optional Matplotlib/lettering dependency unavailable")
class GripFontTest(unittest.TestCase):
    def test_angular_fantasy_is_default(self):
        self.assertEqual(DEFAULT_GRIP_FONT,"Medieval")
        self.assertEqual(tuple(FONTS),("Serif","Almendra","Uncial","Medieval","Pirata"))
        self.assertAlmostEqual(lettering("Karl")[0].area(),lettering("Karl","Medieval")[0].area(),places=6)
        self.assertEqual(lettering("Karl")[1],lettering("Karl","Medieval")[1])

    def test_default_geometry_for_personalisation(self):
        from inspect import signature
        from parameters import Dimensions, RegularHexDimensions
        from grip_engraving import generate, engrave
        self.assertEqual(P,RegularHexDimensions())
        self.assertEqual(P,Dimensions())
        for fn in (generate,engrave):
            self.assertEqual(signature(fn).parameters["p"].default,P)

    def test_equal_margins(self):
        for font in FONTS:
            section,(x0,z0,x1,z1)=lettering("Karl",font)
            self.assertAlmostEqual(z0-P.grip_ramp_end,2*P.half_height-P.grip_ramp_end-z1,places=6)
            self.assertAlmostEqual(z1-z0,9.4,places=6)
            self.assertAlmostEqual(x0,-x1,places=6)
            self.assertGreater(section.area(),50.)
if __name__=="__main__":unittest.main()

