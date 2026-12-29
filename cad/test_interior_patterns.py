"""Regression checks for the three optional, nozzle-scale pattern sections."""
import unittest
from shapely.geometry import box
from interior_patterns import DESIGNS,KEYS,P,SAFE,DEPTH,STROKE,section_for,source_3mf,project_path

class InteriorPatternsTest(unittest.TestCase):
    def test_pattern_bounds_and_volume(self):
        self.assertEqual(DEPTH,.4)
        self.assertGreaterEqual(STROKE,.8)
        for key in KEYS:
            with self.subTest(key=key):
                shape=DESIGNS[key]()
                self.assertTrue(shape.is_valid)
                self.assertTrue(SAFE.covers(shape))
                self.assertGreater(shape.area,400.)
                self.assertLess(shape.area,1000.)
                self.assertAlmostEqual(section_for(key).area(),shape.area,places=2)

    def test_motif_centres(self):
        shape=DESIGNS["DiceMotifs"]()
        self.assertEqual(len(P.dice_centres),7)
        for x in P.dice_centres:
            self.assertGreater((shape&box(x-7,-4,x+7,10)).area,18.)
            self.assertGreater((shape&box(x-7,-10,x+7,-4)).area,13.)

    def test_optional_projects_do_not_replace_default(self):
        for w in (3,4):
            paths={str(project_path(k,w)) for k in KEYS}
            self.assertEqual(len(paths),3)
            self.assertNotIn(str(source_3mf(w)),paths)

if __name__=="__main__":unittest.main()
