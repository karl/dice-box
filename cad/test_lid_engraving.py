"""Regression checks for the V35 production geometry and test coupon."""
import unittest
from lid_interior import ANGLES, ORIGINAL_ANGLES, NAMES, STROKE, NARROW_STROKE, MIN_FACE_DIAMETER, icon, snap, face_diameters, shapes
from engraving_test import geometry
from selected_wireframe_mesh import mesh_check, DEPTH, ROOF
import numpy as np

class EngravingTests(unittest.TestCase):
    def test_face_sizes_and_counts(self):
        for i,name in enumerate(NAMES):
            def measured(angles,width):
                g,_,_=icon(i,11.2 if i==0 else 16.1,11.4,angles=angles,stroke_width=width)
                return face_diameters(snap(g))
            old=measured(ORIGINAL_ANGLES,STROKE)
            revised=measured(ANGLES,STROKE)
            narrow=measured(ANGLES,NARROW_STROKE)
            with self.subTest(die=name):
                self.assertEqual(len(old),len(revised))
                self.assertEqual(len(revised),len(narrow))
                self.assertGreaterEqual(min(revised),MIN_FACE_DIAMETER)
                self.assertGreater(min(narrow),min(revised))
        self.assertEqual(len(shapes()[0]),7)

    def test_coupon(self):
        t,_=geometry()
        self.assertEqual(mesh_check(t),1)
        np.testing.assert_allclose(t.max((0,1))-t.min((0,1)),[175,75,2.8])
        self.assertAlmostEqual(DEPTH,.8)
        self.assertAlmostEqual(float(ROOF),2.8,places=5)

if __name__=='__main__':
    unittest.main()
