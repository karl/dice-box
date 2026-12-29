"""Regression checks for the selected B motif and revised D12 projection."""
import argparse
import unittest
from dataclasses import replace
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from shapely.geometry import box
from parameters import Dimensions, design_arguments, from_arguments, lid_interior_suffix
from dice_motif_study import ANGLES, REFINED_ANGLES, canonical_vertices, wireframe, refined_wireframe, SAFE, P
from lid_interior import section

class RefinedWireframeTest(unittest.TestCase):
    def test_default_and_existing_choices(self):
        parser=argparse.ArgumentParser()
        design_arguments(parser)
        p=from_arguments(parser.parse_args([]))
        self.assertEqual(p,Dimensions())
        self.assertEqual(p.lid_interior,"wireframe")
        self.assertEqual(lid_interior_suffix(p),"_DiceWireframeRefined")
        self.assertAlmostEqual(section(p).area(),refined_wireframe().area,places=2)
        self.assertIsNone(section(replace(p,lid_interior="none")))
        self.assertEqual(lid_interior_suffix(replace(p,lid_interior="none")),"")
        self.assertAlmostEqual(section(replace(p,lid_interior="wireframe-original")).area(),wireframe().area,places=2)
        self.assertEqual(from_arguments(parser.parse_args(["--hex-size","standard"])).lid_interior,"none")

    def test_only_d12_changed(self):
        self.assertEqual(ANGLES[:5],REFINED_ANGLES[:5])
        self.assertEqual(ANGLES[6:],REFINED_ANGLES[6:])
        a,b=wireframe(),refined_wireframe()
        x=P.dice_centres[5]
        self.assertGreater(a.symmetric_difference(b).area,1)
        self.assertLess(a.symmetric_difference(b).difference(box(x-10,-10,x+10,10)).area,1e-7)
        self.assertTrue(b.is_valid and SAFE.covers(b))

    def test_all_visible_d12_faces_well_proportioned(self):
        v=canonical_vertices()[5]
        def visible(angles):
            normals=np.unique(np.round(ConvexHull(Rotation.from_euler("xyz",angles,degrees=True).apply(v)).equations[:,:3],8),axis=0)
            return np.sort(normals[normals[:,2]>1e-6,2])
        old,new=visible(ANGLES[5]),visible(REFINED_ANGLES[5])
        self.assertLess(old[0],.015)
        np.testing.assert_allclose(new,[1/np.sqrt(5)]*5+[1],atol=1e-7)

if __name__=="__main__":unittest.main()
