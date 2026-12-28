"""Regression tests of the physical-feedback correction and exact tilt."""
import unittest
from dataclasses import replace
import numpy as np
from scipy.spatial import ConvexHull
from parameters import Dimensions
from dice import make_seats, make_dice, sloped_d4_tool
from geometry import volume, box

class D4SeatTest(unittest.TestCase):
    def test_level_size_control(self):
        p=replace(Dimensions(),d4_flat_tilt=False)
        old=replace(p,d4_flat_clearance=.4)
        _,t=make_seats(p);_,prev=make_seats(old)
        z=p.mouth_z-p.flare_height-.02
        section=box(p.length,p.width,z-.001,z+.001)
        before=prev[0].intersect(section).bounding_box().size
        after=t[0].intersect(section).bounding_box().size
        self.assertAlmostEqual(after.X-before.X,.5,places=5)
        self.assertAlmostEqual(after.Y-before.Y,.5,places=5)
    def test_sloped_floor_and_neighbour(self):
        p=Dimensions()
        verts=make_dice(p)[0]
        eq=ConvexHull(verts).equations
        base=eq[np.argmin(eq[:,2])]
        norm=eq[np.argmax(eq[:,0])]
        np.testing.assert_allclose(norm[:3],[1,0,0],atol=1e-7)
        tool=sloped_d4_tool(verts,p.d4_flat_clearance)
        points=np.asarray([tuple(v) for v in tool.vertices()])
        distances=points@base[:3]+base[3]
        self.assertLess(distances.max(),1e-6)
        self.assertGreater(np.count_nonzero(np.isclose(distances,0,atol=1e-6)),3)
        self.assertAlmostEqual(np.degrees(np.arccos(-base[2])),19.471,places=3)
        d,t=make_seats(p)
        self.assertAlmostEqual(volume(d[0].intersect(t[0])),d[0].volume,places=4)
        self.assertLess(volume(t[0].intersect(t[1])),1e-6)
        self.assertGreater(t[1].bounding_box().min.X-t[0].bounding_box().max.X,.69)
        self.assertAlmostEqual(d[0].bounding_box().max.Z,p.die_top+1.)
    def test_other_dice_unchanged(self):
        p=Dimensions()
        old=replace(p,d4_flat_tilt=False,d4_flat_clearance=.4)
        for a,b in zip(make_dice(p)[1:],make_dice(old)[1:]):
            np.testing.assert_array_equal(a,b)

if __name__=="__main__":unittest.main()
