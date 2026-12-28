"""Regression checks of the independent regular-lid exterior study."""
import unittest
import numpy as np
from math import sqrt
from bevel_study import STUDIES
from bevel_layout import corner_indices,seam_stations,roof_stations
from texture import anchored_sections,sections,phase
from parameters import Dimensions,REVISION

class BevelLayoutTest(unittest.TestCase):
    def test_current_default_unchanged(self):
        p=Dimensions()
        self.assertEqual((REVISION,p.corner,p.d4_orientation,p.d4_flat_tilt),(28,2.5,"flat-base",True))

    def test_corner_centres(self):
        for key,p in STUDIES.items():
            with self.subTest(key=key):
                ring=anchored_sections(p,False)[1][-1]
                u=seam_stations(p,ring)/p.virtual_pitch
                n,m=p.long_columns,p.end_columns
                np.testing.assert_allclose(u[corner_indices(p,ring)],[m/2,m/2+n,m/2+n+m,m/2+2*n+m])
                self.assertLess((phase(p)%0.5)*p.virtual_pitch,.02)
                self.assertLess(abs(p.long_pitch/p.end_pitch-1),.03)

    def test_regular_roof_dimensions(self):
        for key,p in STUDIES.items():
            if p.study_style!="aligned":continue
            with self.subTest(key=key):
                r=sections(p,True)[1][0]
                a,b=np.abs(r).max(0)
                self.assertAlmostEqual(a/p.roof_pitch,p.long_columns/2+.25)
                self.assertAlmostEqual(b/p.roof_row,p.end_columns/2)
                self.assertAlmostEqual(p.roof_row/p.roof_pitch,sqrt(3)/2)
                u=roof_stations(p,anchored_sections(p,True)[1][0])
                self.assertTrue((np.diff(u)>0).all())

if __name__=="__main__":unittest.main()
