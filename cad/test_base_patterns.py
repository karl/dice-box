"""Regression checks for optional V33 base-interior engraving."""
import unittest
from shapely.geometry import box
from base_patterns import (KEYS,P,DEPTH,STROKE,BACKING,ENVELOPE,POCKET_MARGIN,
    safe_region,shape_for,section_for,source_3mf,project_path,polys_of)

class BasePatternsTest(unittest.TestCase):
    def test_geometry_and_keepouts(self):
        self.assertEqual(DEPTH,.4)
        self.assertGreaterEqual(STROKE,.8)
        self.assertGreaterEqual(BACKING,1.4)
        for key in KEYS:
            with self.subTest(key=key):
                shape=shape_for(key)
                self.assertTrue(shape.is_valid)
                self.assertGreater(shape.area,100)
                self.assertTrue(ENVELOPE.covers(shape))
                for w in (3,4):
                    safe,pockets=safe_region(w)
                    self.assertTrue(safe.covers(shape))
                    self.assertGreaterEqual(shape.distance(pockets),POCKET_MARGIN-.001)
                    x=P.magnet_x-(w+P.magnet_clearance)/2
                    self.assertGreaterEqual(shape.distance(box(x,-12,90,12)),1.5)
                    self.assertGreaterEqual(shape.distance(box(-90,-12,-x,12)),1.5)
                self.assertAlmostEqual(section_for(key).area(),shape.area,places=2)

    def test_discrete_symbols_in_spacious_lands(self):
        self.assertEqual(len(list(polys_of(shape_for("BaseRunes")))),12)
        # More cuts, but same physical safe land, for flowing contours.
        self.assertGreater(shape_for("BaseTopography").area,shape_for("BaseCeltic").area)
        self.assertGreater(shape_for("BaseCeltic").area,shape_for("BaseRunes").area)

    def test_optional_projects_do_not_replace_default(self):
        for w in (3,4):
            paths={str(project_path(k,w)) for k in KEYS}
            self.assertEqual(len(paths),3)
            self.assertNotIn(str(source_3mf(w)),paths)

if __name__=="__main__":unittest.main()
