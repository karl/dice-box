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
        self.assertEqual(REVISION,28)
        self.assertTrue(p.d4_flat_tilt)
        self.assertAlmostEqual(p.d4_flat_clearance,.65)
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

    def test_level_and_point_down_D4(self):
        p=Dimensions()
        for orientation,count in (("flat-base",3),("point-down",1)):
            d4=make_dice(replace(p,d4_orientation=orientation,d4_flat_tilt=False))[0]
            self.assertEqual(np.count_nonzero(np.isclose(d4[:,2],d4[:,2].min())),count)

    def test_default_D4_has_vertical_D6_face(self):
        from scipy.spatial import ConvexHull
        p=Dimensions()
        d4,d6,*_=make_dice(p)
        hull=ConvexHull(d4)
        face=hull.equations[np.argmax(hull.equations[:,0]),:3]
        floor=hull.equations[np.argmin(hull.equations[:,2]),:3]
        np.testing.assert_allclose(face,[1,0,0],atol=1e-7)
        self.assertAlmostEqual(np.degrees(np.arccos(-floor[2])),19.471,places=3)
        self.assertAlmostEqual(d4[:,2].max(),p.die_top)
        self.assertGreater(d6[:,0].min()-d4[:,0].max(),3.49)

if __name__=="__main__":
    unittest.main()
