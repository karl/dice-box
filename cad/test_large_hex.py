"""Regression checks for optional 6 mm nominal honeycomb."""
import argparse
import unittest
from dataclasses import asdict
from math import sqrt
from parameters import Dimensions, LargeHexDimensions, design_arguments, from_arguments, hex_size_suffix
from build import names
from texture import anchored_sections, phase
from bevel_layout import seam_stations, corner_indices
import numpy as np

class LargeHexTest(unittest.TestCase):
    def test_size_option_preserves_default_and_mechanics(self):
        parser=argparse.ArgumentParser()
        design_arguments(parser)
        standard=from_arguments(parser.parse_args([]))
        large=from_arguments(parser.parse_args(["--hex-size","large"]))
        self.assertEqual(standard,Dimensions())
        self.assertIsInstance(large,LargeHexDimensions)
        self.assertEqual(hex_size_suffix(standard),"")
        self.assertEqual(hex_size_suffix(large),"_LargeHex")
        self.assertNotEqual(names(standard),names(large))
        a,b=asdict(standard),asdict(large)
        self.assertEqual({k for k in a if a[k]!=b[k]},
                         {"long_columns","end_columns","texture_cell","texture_width","roof_corner"})
        self.assertEqual(large.texture_cell/standard.texture_cell,1.5)
        self.assertAlmostEqual(large.texture_width/standard.texture_width,1.5)
        self.assertAlmostEqual(large.roof_pitch/standard.roof_pitch,44/30)
        self.assertAlmostEqual(large.end_pitch/standard.end_pitch,8/6)
        self.assertEqual(large.roof_pitch,large.long_pitch)

    def test_corner_phase_and_taper(self):
        p=LargeHexDimensions()
        r=anchored_sections(p,False)[1][-1]
        np.testing.assert_allclose(seam_stations(p,r)[corner_indices(p,r)]/p.virtual_pitch,[3,33,39,69])
        self.assertLess((phase(p)%0.5)*p.virtual_pitch,.02)
        dx=p.length/2-p.roof_a;dy=p.width/2-p.roof_b
        self.assertAlmostEqual((dx+dy+p.roof_corner-p.corner)/sqrt(2),p.corner)
        self.assertLess(p.virtual_pitch/(4*sqrt(3))+p.seam_gap/2+p.seam_corner_relief/2,p.seam_extension)

if __name__=="__main__":unittest.main()
