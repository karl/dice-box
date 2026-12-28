"""Test equal-size lid bevel and the naturally developed sloping panel."""
import unittest
from math import sqrt
import numpy as np
from bevel_study import STUDIES as OLD
from narrow_bevel import STUDIES
from texture import sections,surface_metric,anchored_sections
from bevel_layout import seam_stations
from parameters import Dimensions, REVISION

class NarrowBevelTest(unittest.TestCase):
    def test_equal_bevel_and_actual_developed_length(self):
        for p in STUDIES.values():
            z,r=sections(p,True)
            a,b=abs(r[0]).max(0)
            self.assertAlmostEqual(p.length/2-a,p.corner)
            self.assertAlmostEqual(p.width/2-b,p.corner)
            self.assertAlmostEqual(z[1],p.corner)
            self.assertAlmostEqual(surface_metric(p,True,z)[1],sqrt(2)*p.corner)
            # All intermediate wall profiles are vertical above the bevel.
            np.testing.assert_allclose(r[1:],np.broadcast_to(r[1],r[1:].shape))
            self.assertAlmostEqual(p.roof_row,p.roof_pitch*sqrt(3)/2)

    def test_same_base_and_seam_layout(self):
        for old,new in [('AlignedStandard','StandardEqual'),('AlignedFine','FineEqual')]:
            a,b=OLD[old],STUDIES[new]
            self.assertEqual(a.roof_row_index,b.roof_row_index)
            za,ra=anchored_sections(a,False)
            zb,rb=anchored_sections(b,False)
            np.testing.assert_array_equal(ra,rb)
            np.testing.assert_array_equal(za,zb)
            np.testing.assert_array_equal(surface_metric(a,False,za),surface_metric(b,False,zb))
            np.testing.assert_array_equal(seam_stations(a,ra[-1]),seam_stations(b,rb[-1]))
        p=Dimensions()
        self.assertEqual((REVISION,p.corner,p.d4_orientation,p.d4_flat_tilt),(28,2.5,"flat-base",True))

if __name__=="__main__":unittest.main()
