import unittest

import numpy as np
from archive import centre, read_stl
from build import PATTERNS, ROOT, build
from grip import FONTS, engrave, outline
from package import stable
from selected_wireframe_mesh import mesh_check


class BoxTests(unittest.TestCase):
    def test_projects(self):
        expected = {f"{k}-10x{w}x2.3mf" for k in PATTERNS.values() for w in (3, 4)}
        self.assertEqual(
            expected | {"Fit.3mf"}, {p.name for p in (ROOT / "projects").glob("*.3mf")}
        )
        self.assertEqual(len(expected), 22)
        with self.assertRaises(ValueError):
            build(magnet_width=5)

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
                            a[:, :2] = (
                                a[:, :2] @ np.array([[1, 1], [-1, 1]]) / np.sqrt(2)
                            )
                            a = stable(centre(a)[0], b)
                            self.assertEqual(mesh_check(a[b].astype("float32")), 5)


if __name__ == "__main__":
    unittest.main()

