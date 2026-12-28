"""V31 verification of corner metric and long-side phase lock."""
import unittest
from math import hypot,sqrt
import numpy as np
from narrow_bevel import STUDIES as V30
from corner_refine import STUDIES,cap_normal_offset,cap_factor
from texture import anchored_sections,surface_metric
from bevel_layout import roof_stations,seam_stations

class CornerRefineTest(unittest.TestCase):
    def test_balanced_diagonal_approximately_isotropic(self):
        p=STUDIES["BalancedFine"]
        _,r=anchored_sections(p,True)
        u=roof_stations(p,r[0])
        h=np.linalg.norm(np.diff(r[0,2:5],axis=0),axis=1)/np.diff(u[2:5])
        v=hypot(p.corner,sqrt(2)*p.corner+(p.roof_corner-p.corner)/sqrt(2))/(sqrt(2)*p.corner)
        np.testing.assert_allclose(h/v,1.,atol=.015)
    def test_long_pitch_lock(self):
        p=STUDIES["LockedFine"]
        _,r=anchored_sections(p,True)
        u=roof_stations(p,r[0]);s=seam_stations(p,r[-1])
        self.assertAlmostEqual(p.roof_pitch,p.long_pitch)
        # Central long face coordinates have identical affine derivative and
        # origin at lid rim and shoulder: zero accumulated phase drift.
        for row,stations in ((r[0],u),(r[-1],s)):
            for i in (4,5,6,14,15,16):
                x,y=row[i]
                expected=(p.end_columns/2+p.long_columns/2-x/p.long_pitch if y>0
                          else 1.5*(p.long_columns+p.end_columns)+x/p.long_pitch)
                self.assertAlmostEqual(stations[i]/p.virtual_pitch,expected)
        self.assertAlmostEqual(u[-1]-u[0],p.columns*p.virtual_pitch)
    def test_same_base_and_local_cap(self):
        old=V30["FineEqual"]
        for p in STUDIES.values():
            z,r=anchored_sections(p,False);oz,orr=anchored_sections(old,False)
            np.testing.assert_array_equal(r,orr)
            np.testing.assert_array_equal(surface_metric(p,False,z),surface_metric(old,False,oz))
        p=STUDIES["LockedFine"]
        # The cap cannot reach the mating seam, die cavity or magnet pockets.
        normal,offset=cap_normal_offset(p,1,1)
        self.assertLess((offset-normal[0]*90-normal[1]*16.5)/normal[2],4.5)
        self.assertGreater(p.cap_run,p.roof_corner)
        self.assertEqual(cap_factor(p,p.roof_a,p.roof_b-p.roof_corner,0),0.)
        self.assertEqual(cap_factor(p,0,p.roof_b,0),1.)
        self.assertEqual(cap_factor(p,90-p.corner/2,16.5-p.corner/2,4.5),1.)
    def test_tapered_face_developed_height(self):
        p=STUDIES["TaperedFine"]
        dx=p.length/2-p.roof_a
        dy=p.width/2-p.roof_b
        travel=(dx+dy+p.roof_corner-p.corner)/sqrt(2)
        self.assertAlmostEqual(travel,p.corner,places=3)
        self.assertAlmostEqual(p.roof_pitch,p.long_pitch)
        self.assertFalse(p.corner_cap)

if __name__=="__main__":unittest.main()
