"""Regression tests for the versioned default choices and corner profile."""
import argparse
import unittest
from dataclasses import replace, asdict
import numpy as np

from parameters import Dimensions, StandardHexDimensions, RegularHexDimensions, V32Dimensions, REVISION, DEFAULT_HEX_SIZE, design_arguments, from_arguments, outer_profile_specs, dimensions_for_hex_size, hex_size_suffix
from texture import sections, lattice_pitch
from dice import make_dice

class DefaultDesignTest(unittest.TestCase):
    def test_default_and_cli(self):
        p=Dimensions()
        self.assertEqual(REVISION,33)
        self.assertEqual(DEFAULT_HEX_SIZE,"regular")
        self.assertEqual(p,RegularHexDimensions())
        self.assertEqual(dimensions_for_hex_size(),p)
        self.assertEqual(hex_size_suffix(p),"_RegularHex")
        self.assertTrue(p.d4_flat_tilt)
        self.assertAlmostEqual(p.d4_flat_clearance,.65)
        self.assertEqual((p.d4_orientation,p.outside_pattern,p.top),
                         ("flat-base","hexagons","hexagons"))
        self.assertEqual((p.corner,p.register_corner,p.seam_gap,p.seam_corner_relief),
                         (1.75,4.03,.18,.12))
        self.assertTrue(p.compact_corners)
        parser=argparse.ArgumentParser()
        design_arguments(parser)
        self.assertEqual(from_arguments(parser.parse_args([])),p)
        alt=from_arguments(parser.parse_args(
            ["--d4","point-down","--outside","none","--top","hexagons"]))
        self.assertEqual((alt.d4_orientation,alt.outside_pattern,alt.top),
                         ("point-down","none","hexagons"))
        self.assertEqual(alt.corner,p.corner)
        self.assertIsInstance(alt,RegularHexDimensions)
        self.assertEqual(from_arguments(parser.parse_args(["--hex-size","standard"])),StandardHexDimensions())
        self.assertEqual({action.dest for action in parser._actions},
                         {"help","d4","outside","top","hex_size","lid_interior"})

    def test_default_build_and_package_entry_points(self):
        from inspect import signature
        from build import build, names
        from package import package
        from verify import verify
        p=Dimensions()
        self.assertEqual(names(p),("Base_FlatBase_Hexagons_RegularHex","Lid_Hexagons_Hexagons_RegularHex_DiceWireframeNamesBelow"))
        for fn in (build,package,verify):
            self.assertEqual(signature(fn).parameters["p"].default,p)
        self.assertEqual(names(StandardHexDimensions()),("Base_FlatBase_Hexagons","Lid_Hexagons_Hexagons"))

    def test_approved_tapered_profile_exact(self):
        from corner_refine import STUDIES
        p=StandardHexDimensions()
        self.assertEqual(asdict(V32Dimensions()),asdict(STUDIES["TaperedFine"]))
        self.assertEqual(asdict(replace(p,d4_flat_drop=0.,seat_drops=V32Dimensions().seat_drops)),asdict(V32Dimensions()))
        for lid in (False,True):
            specs=outer_profile_specs(p,lid)
            for _,_,_,cx,cy in specs[1:] if lid else specs:
                self.assertEqual((cx,cy),(1.75,1.75))
            if lid:
                self.assertEqual(specs[0][-2:],(.946,.946))
                self.assertAlmostEqual(specs[0][1],1.52946582459488)
            ring=sections(p,lid)[1][-1]
            perimeter=np.linalg.norm(np.diff(ring,axis=0),axis=1).sum()
            self.assertAlmostEqual(perimeter/lattice_pitch(p,perimeter),104)
        self.assertAlmostEqual(p.roof_pitch,p.long_pitch)
        self.assertEqual(replace(p,top="lorean").top,"lorean")

    def test_level_and_point_down_D4(self):
        p=Dimensions()
        for orientation,count in (("flat-base",3),("point-down",1)):
            d4=make_dice(replace(p,d4_orientation=orientation,d4_flat_tilt=False))[0]
            self.assertEqual(np.count_nonzero(np.isclose(d4[:,2],d4[:,2].min())),count)

    def test_feedback_raises_only_two_dice(self):
        for d4 in ("flat-base","point-down"):
            old=make_dice(V32Dimensions(d4_orientation=d4))
            new=make_dice(Dimensions(d4_orientation=d4))
            for i,(a,b) in enumerate(zip(old,new)):
                np.testing.assert_allclose(b-a,np.broadcast_to([0.,0.,1. if i in (0,6) else 0.],a.shape),atol=1e-7)

    def test_default_D4_has_vertical_D6_face(self):
        from scipy.spatial import ConvexHull
        p=Dimensions()
        d4,d6,*_=make_dice(p)
        hull=ConvexHull(d4)
        face=hull.equations[np.argmax(hull.equations[:,0]),:3]
        floor=hull.equations[np.argmin(hull.equations[:,2]),:3]
        np.testing.assert_allclose(face,[1,0,0],atol=1e-7)
        self.assertAlmostEqual(np.degrees(np.arccos(-floor[2])),19.471,places=3)
        self.assertAlmostEqual(d4[:,2].max(),p.die_top+1.)
        self.assertGreater(d6[:,0].min()-d4[:,0].max(),3.49)

if __name__=="__main__":
    unittest.main()

