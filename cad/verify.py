"""Check the released project files against the CAD meshes and print settings."""

import json
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import manifold3d as mf
import numpy as np
from archive import centre, read_stl
from build import PATTERNS, ROOT
from parameters import Dimensions
from selected_wireframe_mesh import mesh_check
from verify_tile_options import cavities


def check(path, kind=None, width=None):
    p = Dimensions()
    with ZipFile(path) as z:
        assert z.testzip() is None
        conf = ET.fromstring(z.read("Metadata/model_settings.config"))
        items = ET.fromstring(z.read("3D/3dmodel.model")).findall(".//{*}item")
        assert len(conf.findall("plate")) == (2 if kind else 1)
        assert len(items) == (2 if kind else 6)
        for i, item in enumerate(items):
            obj = ET.fromstring(
                z.read(f"3D/Objects/object_{i + (2 if kind else 1)}.model")
            )
            v = np.array(
                [
                    [float(a.get(k)) for k in ("x", "y", "z")]
                    for a in obj.findall(".//{*}vertex")
                ]
            )
            f = np.array(
                [
                    [int(a.get(k)) for k in ("v1", "v2", "v3")]
                    for a in obj.findall(".//{*}triangle")
                ]
            )
            assert mesh_check(v[f].astype(np.float32)) == (5 if kind else 1)
            tr = np.fromstring(item.get("transform"), sep=" ")
            placed = v @ tr[:9].reshape(3, 3) + tr[9:]
            if kind:
                placed[:, 0] -= 216 * i
            assert (
                placed[:, :2].min() > 0
                and placed[:, :2].max() < 180
                and abs(placed[:, 2].min()) < 1e-5
            )
            if not kind:
                continue
            part = ("Base", "Lid")[i]
            src, faces = read_stl(ROOT / "cad/models" / kind / f"{part}{width}.stl")
            rotated = src.copy()
            rotated[:, :2] = src[:, :2] @ np.array([[1, 1], [-1, 1]]) / np.sqrt(2)
            assert np.allclose(centre(rotated)[0], v, atol=0.0002) and np.array_equal(
                f, faces
            )
            body = mf.Manifold(mf.Mesh64(src, faces.astype(np.uint64)))
            assert body.status() == mf.Error.NoError
            holes = cavities(src[faces])
            assert len(holes) == 4
            for hole in holes:
                bounds = hole[:6].reshape(2, 3)
                assert np.allclose(
                    np.diff(bounds, axis=0), [width + (p.lid_magnet_xy_clearance if i else p.base_magnet_xy_clearance), 10 + (p.lid_magnet_xy_clearance if i else p.base_magnet_xy_clearance), 2.2], atol=0.001
                )
                assert np.allclose(
                    abs(bounds.mean(0)[:2]), [p.magnet_x, p.magnet_y], atol=0.001
                )
                assert abs(bounds[1, 2] - (12.8 if i else 15.6)) < 0.001
            if not i:
                base = body
            else:
                lid = body.rotate((180, 0, 0)).translate((0, 0, 2 * p.half_height))
                for lift in (0, 0.5, 2):
                    overlap = (base ^ lid.translate((0, 0, lift))).volume()
                    assert abs(overlap) < 0.001, (kind, lift, overlap)
        pauses = "Metadata/custom_gcode_per_layer.xml"
        if kind:
            profile = json.loads(z.read("Metadata/project_settings.config"))
            assert (
                profile["initial_layer_speed"],
                profile["initial_layer_infill_speed"],
            ) == ("25", "40")
            assert profile["outer_wall_speed"] == "60"
            assert profile["outer_wall_acceleration"] == "1500"
            assert profile["wall_generator"] == "arachne"
            from package import LID_QUALITY
            conf = ET.fromstring(z.read("Metadata/model_settings.config"))
            base_settings, lid_settings = [
                {m.get("key"):m.get("value") for m in o.findall("metadata")}
                for o in conf.findall("object")
            ]
            assert all(lid_settings[k] == v for k,v in LID_QUALITY.items())
            assert not any(k in base_settings for k in LID_QUALITY)
            plates = ET.fromstring(z.read(pauses)).findall("plate")
            assert [
                (
                    a.find("plate_info").get("id"),
                    a.find("layer").get("top_z"),
                    a.find("layer").get("gcode"),
                )
                for a in plates
            ] == [("1", "15.8", "M400 U1"), ("2", "13.0", "M400 U1")]
        else:
            assert pauses not in z.namelist()
    print(path.name, "OK", flush=True)


if __name__ == "__main__":
    projects = ROOT / "projects"
    check(projects / "Fit.3mf")
    for kind in PATTERNS.values():
        for width in (3, 4):
            check(projects / f"{kind}-10x{width}x2.3mf", kind, width)

