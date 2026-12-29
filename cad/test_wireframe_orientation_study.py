"""Geometry-level regression tests for the selection study.

These tests intentionally run with NumPy/SciPy alone. The full CAD
pipeline requires its usual additional dependencies.
"""
import ast
import unittest
from pathlib import Path
from itertools import product
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from wireframe_geometry import canonical_vertices
from wireframe_orientation_study import (
    ALPHABET, CENTRES, OPTIONS, RECOMMENDED, STROKE, min_inradius,
    projected, validate_selection,
)

def legacy_fn(file, name, env):
    """Extract pure V33 geometry functions without importing CAD libraries."""
    module=ast.parse(Path(__file__).with_name(file).read_text())
    fn=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name==name)
    module=ast.Module(body=[fn],type_ignores=[])
    exec(compile(module,file,"exec"),env)
    return env[name]

class OrientationStudyTest(unittest.TestCase):
    def test_current_geometry_matches_v33(self):
        old=legacy_fn("dice.py","canonical_vertices",dict(np=np,product=product))
        for a,b in zip(old(),canonical_vertices()):
            np.testing.assert_array_equal(a,b)
        old_proj=legacy_fn("dice_motif_study.py","true_projection",
                           dict(np=np,ConvexHull=ConvexHull,Rotation=Rotation,
                                line=np.array,MultiPoint=lambda p:type("Hull",(),{"convex_hull":None})()))
        for i, row in enumerate(OPTIONS):
            for j,a in enumerate(row):
                old_segments=old_proj(old()[i],a,13.4 if i==0 else 16.6,17.1)[1]
                np.testing.assert_array_equal(old_segments,projected(i,j)[1])

    def test_21_options_fit_and_are_distinct(self):
        left,right=[],[]
        for i,row in enumerate(OPTIONS):
            fingerprints=set()
            for j in range(len(row)):
                _,segments,faces=projected(i,j)
                p=np.vstack(segments)
                fingerprint=tuple(sorted(tuple(np.round(v,5)) for v in p))
                self.assertNotIn(fingerprint,fingerprints)
                fingerprints.add(fingerprint)
                self.assertLessEqual(abs(p[:,1]).max()+STROKE/2,10)
                self.assertLessEqual(abs(p[:,0]+CENTRES[i]).max()+STROKE/2,78)
                if j: self.assertGreaterEqual(min_inradius(faces),1.2)
            left.append(min(np.vstack(projected(i,j)[1])[:,0].min() for j in range(3))+CENTRES[i]-STROKE/2)
            right.append(max(np.vstack(projected(i,j)[1])[:,0].max() for j in range(3))+CENTRES[i]+STROKE/2)
        self.assertTrue(all(b-a>2 for a,b in zip(right,left[1:])))

    def test_recommended_selection(self):
        self.assertEqual(RECOMMENDED,validate_selection(RECOMMENDED))
        self.assertEqual(validate_selection("aaaaaaa"),"AAAAAAA")
        for bad in ("C","ABCDDAB","AAAAAAAA"):
            with self.assertRaises(ValueError):validate_selection(bad)
        for i,c in enumerate(RECOMMENDED):
            self.assertGreaterEqual(min_inradius(projected(i,ALPHABET.index(c))[2]),1.2)

if __name__=="__main__":unittest.main()
