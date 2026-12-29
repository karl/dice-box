"""Regression checks for optional 6 mm nominal honeycomb."""
import argparse
import unittest
from dataclasses import asdict
from math import sqrt
from parameters import Dimensions, StandardHexDimensions, LargeHexDimensions, RegularHexDimensions, design_arguments, from_arguments, hex_size_suffix
from build import names
from texture import anchored_sections, phase, sections, surface_metric
from bevel_layout import seam_stations, corner_indices
import numpy as np

class LargeHexTest(unittest.TestCase):
    def test_size_option_preserves_default_and_mechanics(self):
        parser=argparse.ArgumentParser()
        design_arguments(parser)
        standard=from_arguments(parser.parse_args(["--hex-size","standard"]))
        large=from_arguments(parser.parse_args(["--hex-size","large"]))
        self.assertEqual(standard,StandardHexDimensions())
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

class RegularHexTest(unittest.TestCase):
    def test_cli_preserves_other_patterns(self):
        parser=argparse.ArgumentParser()
        design_arguments(parser)
        p=from_arguments(parser.parse_args(["--hex-size","regular"]))
        self.assertEqual(p,RegularHexDimensions())
        self.assertEqual(from_arguments(parser.parse_args([])),p)
        self.assertEqual(Dimensions(),p)
        self.assertEqual(from_arguments(parser.parse_args(["--hex-size","large"])),LargeHexDimensions())
        self.assertEqual(hex_size_suffix(p),"_RegularHex")
        a,b=asdict(LargeHexDimensions()),asdict(p)
        self.assertEqual({k for k in a if a[k]!=b[k]},{"long_columns","texture_cell","roof_corner","lid_interior"})
        self.assertGreater(p.roof_pitch/StandardHexDimensions().roof_pitch,1.3)
        self.assertLess(abs(p.long_pitch/p.end_pitch-1),.02)

    def test_four_corner_phase_and_taper(self):
        p=RegularHexDimensions()
        r=anchored_sections(p,False)[1][-1]
        np.testing.assert_allclose(seam_stations(p,r)[corner_indices(p,r)]/p.virtual_pitch,[3,36,42,75])
        self.assertLess((phase(p)%0.5)*p.virtual_pitch,.02)
        dx=p.length/2-p.roof_a;dy=p.width/2-p.roof_b
        self.assertAlmostEqual((dx+dy+p.roof_corner-p.corner)/sqrt(2),p.corner)

    def test_developed_height_does_not_stretch(self):
        p=RegularHexDimensions()
        for lid in (False,True):
            z,r=sections(p,lid)
            m=surface_metric(p,lid,z)
            long_travel=np.hypot(np.diff(z),np.diff(r[:,2,1]))
            end_travel=np.hypot(np.diff(z),np.diff(r[:,0,0]))
            for travel in (long_travel,end_travel):
                self.assertLess(np.max(np.abs(travel/np.diff(m)-1)),.04)
            if not lid:
                np.testing.assert_allclose(np.diff(m),long_travel)
            else:
                target=(p.roof_row_index-.5)*sqrt(3)/2*p.virtual_pitch-p.rim_offset*p.virtual_pitch/p.roof_pitch
                self.assertAlmostEqual(m[-1],target)
                self.assertAlmostEqual(np.diff(m)[-1],z[-1]-z[-2])

if __name__=="__main__":unittest.main()

