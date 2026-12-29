"""Regression tests for the five optional additional lid motifs."""
import unittest
import hashlib
from shapely.geometry import box
from dice_motif_study import KEYS,DESIGNS,FOLDER,P,SAFE,heritage_icons,study
import interior_patterns as ip
from build import ROOT

class DiceMotifsTest(unittest.TestCase):
    def test_attributed_original_and_no_default_change(self):
        b=(ROOT/"input"/"Hingeless Dice Box.stl").read_bytes()
        sha=hashlib.sha1(f"blob {len(b)}".encode()+bytes([0])+b).hexdigest()
        self.assertEqual(sha,"97e611c5ae82449425d0781d593cab89b9099e3a")
        self.assertEqual(len(heritage_icons()),7)
        old=ip.DESIGNS.copy()
        old_folder=ip.FOLDER
        with study():
            self.assertEqual(ip.FOLDER,FOLDER)
            self.assertTrue(set(KEYS).issubset(ip.DESIGNS.keys()))
        self.assertEqual(ip.DESIGNS,old)
        self.assertEqual(ip.FOLDER,old_folder)

    def test_all_sections_fit_and_match_seven_pocket_centres(self):
        with study():
            for key in KEYS:
                with self.subTest(key=key):
                    shape=DESIGNS[key]()
                    self.assertTrue(shape.is_valid)
                    self.assertTrue(SAFE.covers(shape))
                    self.assertGreater(shape.area,350.)
                    self.assertLess(shape.area,1000.)
                    self.assertAlmostEqual(ip.section_for(key).area(),shape.area,places=2)
                    for x in P.dice_centres:
                        self.assertGreater((shape&box(x-8,-10,x+8,10)).area,30.)
    def test_five_distinct_optional_projects(self):
        self.assertEqual(len(KEYS),5)
        for w in (3,4):
            paths={str(ip.project_path(k,w)) for k in KEYS}
            self.assertEqual(len(paths),5)
            self.assertNotIn(str(ip.source_3mf(w)),paths)
            self.assertNotIn(str(ip.project_path("DiceMotifs",w)),paths)

if __name__=="__main__":unittest.main()
