import unittest

import numpy as np
from archive import centre, read_stl
from build import PATTERNS, ROOT, build
from grip import FONTS, engrave, outline
from package import stable
from parameters import Dimensions
from selected_wireframe_mesh import mesh_check


class BoxTests(unittest.TestCase):
    def test_projects(self):
        expected = {f"{k}-10x{w}x2.3mf" for k in PATTERNS.values() for w in (3, 4)}
        self.assertEqual(
            expected | {"Fit.3mf", "LidEngravingTest.3mf"}, {p.name for p in (ROOT / "projects").glob("*.3mf")}
        )
        self.assertEqual(len(expected), 106)
        with self.assertRaises(ValueError):
            build(magnet_width=5)

    def test_engraving_test_project(self):
        from zipfile import ZipFile
        import json
        import xml.etree.ElementTree as ET
        with ZipFile(ROOT / "projects/LidEngravingTest.3mf") as z:
            self.assertIsNone(z.testzip())
            self.assertNotIn("Metadata/custom_gcode_per_layer.xml", z.namelist())
            model = ET.fromstring(z.read("3D/3dmodel.model"))
            items = model.findall(".//{*}item")
            self.assertEqual(len(items), 1)
            obj = ET.fromstring(z.read("3D/Objects/object_2.model"))
            v = np.array([[float(a.get(k)) for k in "xyz"] for a in obj.findall(".//{*}vertex")])
            f = np.array([[int(a.get(k)) for k in ("v1","v2","v3")] for a in obj.findall(".//{*}triangle")])
            self.assertEqual(mesh_check(v[f].astype("float32")), 1)
            src, faces = read_stl(ROOT / "projects/LidEngravingTest.stl")
            np.testing.assert_allclose(centre(src)[0], v, atol=1e-6)
            np.testing.assert_array_equal(f, faces)
            tr = np.fromstring(items[0].get("transform"), sep=" ")
            placed = v @ tr[:9].reshape(3,3) + tr[9:]
            self.assertTrue(np.all(placed[:,:2].min(0)>0))
            self.assertTrue(np.all(placed[:,:2].max(0)<180))
            self.assertAlmostEqual(placed[:,2].min(),0,places=6)
            profile = json.loads(z.read("Metadata/project_settings.config"))
            from package import LID_QUALITY
            self.assertTrue(all(profile[k]==v for k,v in LID_QUALITY.items()))
            self.assertEqual(profile["wall_generator"],"arachne")

    def test_text(self):
        for font in FONTS:
            for text in ("I", "A long character name", "D20"):
                x, y, r, t = outline(text, font).bounds()
                self.assertTrue(0 < r - x <= 38.00001 and 0 < t - y <= 9.40001)
                self.assertTrue(np.allclose([x, y], [-r, -t], atol=0.00001))
        for invalid in (" ", "x" * 31, "a\nb"):
            with self.assertRaises(ValueError):
                outline(invalid, "Serif")

    def test_all_engraved_meshes(self):
        for kind in PATTERNS.values():
            for w in (3, 4):
                for part in ("Base", "Lid"):
                    v, f = read_stl(ROOT / "cad/models" / kind / f"{part}{w}.stl")
                    for font in FONTS:
                        with self.subTest(pattern=kind, width=w, part=part, font=font):
                            a, b = engrave(v, f, "Karl", font, part == "Lid")
                            p = Dimensions()
                            floor = (p.width / 2 - p.grip_depth - p.grip_engraving_depth)
                            if part == "Base":
                                floor = -floor
                            t = a[b]
                            at_floor = (abs(t[:, :, 1] - floor) < 1e-5).all(1)
                            at_floor &= (abs(t[:, :, 0]) < 19.1).all(1)
                            at_floor &= (t[:, :, 2] > 10).all(1)
                            self.assertTrue(at_floor.any(), "Missing 0.8 mm engraving floor")
                            a[:, :2] = (
                                a[:, :2] @ np.array([[1, 1], [-1, 1]]) / np.sqrt(2)
                            )
                            a = stable(centre(a)[0], b)
                            self.assertEqual(mesh_check(a[b].astype("float32")), 5)


if __name__ == "__main__":
    unittest.main()

