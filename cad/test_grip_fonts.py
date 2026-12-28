"""Centre every optional typeface within the original flat grip face."""
import unittest
try:
    from grip_engraving import FONTS, lettering, P
except ImportError:
    FONTS=None

@unittest.skipIf(FONTS is None,"optional Matplotlib/lettering dependency unavailable")
class GripFontTest(unittest.TestCase):
    def test_equal_margins(self):
        for font in FONTS:
            section,(x0,z0,x1,z1)=lettering("Karl",font)
            self.assertAlmostEqual(z0-P.grip_ramp_end,2*P.half_height-P.grip_ramp_end-z1,places=6)
            self.assertAlmostEqual(z1-z0,9.4,places=6)
            self.assertAlmostEqual(x0,-x1,places=6)
            self.assertGreater(section.area(),50.)
if __name__=="__main__":unittest.main()
