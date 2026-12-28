"""Regression tests for the versioned default choices and corner profile."""
import argparse
import unittest
from dataclasses import replace
import numpy as np

from parameters import Dimensions, REVISION, design_arguments, from_arguments, outer_profile_specs
from texture import sections, lattice_pitch
from dice import make_dice

class DefaultDesignTest(unittest.TestCase):
    def test_default_and_cli(self):
        p=Dimensions()
        self.assertEqual(REVISION,26)
        self.assertEqual((p.d4_orientation,p.outside_pattern,p.top),
                         ("flat-base","hexagons","lorean"))
        self.assertEqual((p.corner,p.register_corner,p.seam_gap,p.seam_corner_relief),
                         (2.5,4.03,.18,.06))
        self.assertTrue(p.compact_corners)
        parser=argparse.ArgumentParser()
        design_arguments(parser)
        self.assertEqual(from_arguments(parser.parse_args([])),p)
        alt=from_arguments(parser.parse_args(
            ["--d4","point-down","--outside","none","--top","hexagons"]))
        self.assertEqual((alt.d4_orientation,alt.outside_pattern,alt.top),
                         ("point-down","none","hexagons"))
        self.assertEqual(alt.corner,p.corner)
        self.assertEqual({action.dest for action in parser._actions},
                         {"help","d4","outside","top"})

    def test_same_narrow_profile_on_both_halves(self):
        p=Dimensions()
        for lid in (False,True):
            for _,_,_,cx,cy in outer_profile_specs(p,lid):
                self.assertEqual((cx,cy),(2.5,2.5))
            ring=sections(p,lid)[1][-1]
            perimeter=np.linalg.norm(np.diff(ring,axis=0),axis=1).sum()
            self.assertAlmostEqual(perimeter/lattice_pitch(p,perimeter),76)

    def test_default_D4_has_flat_bottom(self):
        p=Dimensions()
        for orientation,count in (("flat-base",3),("point-down",1)):
            d4=make_dice(replace(p,d4_orientation=orientation))[0]
            self.assertEqual(np.count_nonzero(np.isclose(d4[:,2],d4[:,2].min())),count)

if __name__=="__main__":
    unittest.main()
