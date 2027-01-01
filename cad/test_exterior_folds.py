"""Regression: real printable engraving floors cross the horizontal folds."""
import unittest

import manifold3d as mf
import numpy as np
from shapely.geometry import Point, LineString
from archive import read_stl
from wraps import WRAPS
from build import PATTERNS as ALL_PATTERNS
from fantasy_patterns import DEPTH, PATTERNS, face_fields, roof_miter
from selected_wireframe_mesh import ROOT
from surface_folds import miter, pair_miter
from tile_unwarped import R, V, MH


class FoldTests(unittest.TestCase):
    def test_shared_miter(self):
        a, b = np.array([0., 1., 0.]), np.array([0., 1., 1.])/np.sqrt(2)
        q = pair_miter(a, b)
        np.testing.assert_allclose(miter([a,b]), q, atol=1e-12)
        np.testing.assert_allclose([q@a,q@b], [1.,1.], atol=1e-12)

    def test_existing_patterns_cross_every_horizontal_fold(self):
        # Existing V-groove and tile profiles have sloped floors. Check
        # for actual depth on each fold, not the fantasy flat-floor depth.
        for kind in ALL_PATTERNS.values():
            if kind in PATTERNS.values() or kind == "Smooth":
                continue
            for part, rings in (("Base", (1,)), ("Lid", (2,3))):
                v,f = read_stl(ROOT / "cad/models" / kind / f"{part}4.stl")
                body = mf.Manifold(mf.Mesh64(v,f.astype(np.uint64)))
                if part == "Lid":
                    body = body.rotate((180,0,0)).translate((0,0,29.6))
                for k in rings:
                    for i in (1,8,4,11):
                        j = i+1 if i in (1,8) else i+2
                        a,b = R[k,[i,j]]
                        depths = []
                        for t in np.linspace(.08,.92,151):
                            p = (1-t)*a+t*b
                            m = roof_miter(p) if k==3 else MH[k,i]
                            # Full-depth relief can reach 0.9 mm at a fold.
                            ray = body.ray_cast(p+.5*m,p-1.05*m)
                            if ray:
                                depths.append(np.dot(p-np.asarray(ray[0].position),m)/np.dot(m,m))
                        self.assertGreater(max(depths),.25,(kind,part,k,i))

    def test_fantasy_real_mesh_folds(self):
        for kind in PATTERNS.values():
            s, phase, _, patterns = face_fields(kind)
            boundaries = {i: geom.boundary for i,geom in patterns.items()}
            for width in (3,4):
                for part, rings in (("Base", (1,)), ("Lid", (2,3))):
                    v,f = read_stl(ROOT / "cad/models" / kind / f"{part}{width}.stl")
                    body = mf.Manifold(mf.Mesh64(v, f.astype(np.uint64)))
                    if part == "Lid":
                        body = body.rotate((180,0,0)).translate((0,0,29.6))
                    self.assertEqual(body.status(), mf.Error.NoError)
                    for k in rings:
                        for i in (1,8,4,11):
                            j = i+1 if i in (1,8) else i+2
                            axis = 0 if i in (1,8) else 1
                            a,b = R[k,[i,j]]
                            # End frames can run parallel to a fold with only
                            # 0.10 mm of artwork beyond it. Sample inside that
                            # strip along the miter, away from either rim.
                            clearance = .06 if i in (4, 11) and kind in WRAPS.values() else .12
                            hits = 0
                            for t in np.linspace(.05,.95,151):
                                p = (1-t)*a+t*b
                                uv = Point(p[axis]/s, phase+V[k]/s)
                                if (not patterns[i].contains(uv) or
                                        boundaries[i].distance(uv)<clearance/s):
                                    continue
                                m = roof_miter(p) if k==3 else MH[k,i]
                                ray = body.ray_cast(p+.5*m,p-.8*m)
                                with self.subTest(kind=kind,width=width,part=part,fold=k,face=i,t=t):
                                    self.assertTrue(ray, "No surface at fold")
                                    depth = np.dot(p-np.asarray(ray[0].position),m)/np.dot(m,m)
                                    self.assertAlmostEqual(depth,DEPTH,delta=.025)
                                hits += 1
                            if kind in WRAPS.values() and not hits and (i in (4, 11) or k == 1):
                                # Standalone end panels and the bottom margin may
                                # finish before the fold. Check all actual hits.
                                self.assertTrue(patterns[i].intersection(
                                    LineString([(a[axis], phase+V[k]), (b[axis], phase+V[k])])
                                ).is_empty)
                                continue
                            self.assertGreater(hits,0,(kind,part,k,i,"no groove sampled"))


if __name__ == "__main__":
    unittest.main()
