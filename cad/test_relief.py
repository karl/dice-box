"""Check the exported relief in print orientation, including the roof folds."""
import unittest

import manifold3d as mf
import numpy as np
from shapely import MultiLineString, build_area, get_parts

from relief import DEPTH, ROOT, read_stl, relief, sat


class ReliefTests(unittest.TestCase):
    def test_lids(self):
        for kind, limit in DEPTH.items():
            with self.subTest(kind=kind):
                v, f = read_stl(ROOT/"cad/models"/kind/"Lid4.stl")
                body = mf.Manifold(mf.Mesh64(v, f.astype(np.uint64)))
                self.assertEqual(body.status(), mf.Error.NoError)
                t = v[f]
                flat = t[(abs(t[:,:,2]) < 1e-5).all(axis=1)]
                areas = np.linalg.norm(np.cross(flat[:,1]-flat[:,0], flat[:,2]-flat[:,0]), axis=1)/2
                self.assertGreater(areas.sum(), .20*174*29.5)
                # Check the central field against the approved swatch profile.
                x, y = np.meshgrid(np.linspace(-30,30,361), np.linspace(-14.75,14.75,178))
                sample = np.s_[20:-20:8,20:-20:8]
                target = limit*(1-sat(relief(kind,x,y)/.96))
                measured = np.array([body.ray_cast((a,b,-1),(a,b,1))[0].position[2]
                                     for a,b in zip(x[sample].flat,y[sample].flat)])
                self.assertAlmostEqual(measured.max(), target[sample].max(), delta=.04)
                self.assertLess(abs(measured-target[sample].ravel()).mean(), .04)
                # Each positive perimeter must reach the preceding layer.
                for h in (.1,.3,.5,.7,.9):
                    # Preserve nested islands, e.g. the iris inside the eyelids.
                    # Removing every hole from the union erases those contacts.
                    section = build_area(MultiLineString([
                        np.vstack([loop, loop[0]]) for loop in body.slice(h).to_polygons()
                    ]))
                    self.assertFalse(section.is_empty)
                    if h > .1:
                        for part in get_parts(section):
                            self.assertTrue(previous.intersects(part), (h,part.bounds))
                    previous = section


if __name__ == "__main__":
    unittest.main()
