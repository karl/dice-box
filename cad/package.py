"""Create Bambu A1 mini two-plate projects from verified tile STL pairs."""

import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import archive as common
import numpy as np
from selected_wireframe_mesh import ROOT, mesh_check


# Object-level override on the lid only; the base keeps its V34 speeds.
# Global profile already uses Arachne. Slow gap fill as well as tiny walls.
LID_QUALITY = {
    "outer_wall_speed": "30",
    "inner_wall_speed": "60",
    "top_surface_speed": "25",
    "gap_infill_speed": "35",
    "small_perimeter_speed": "50%",
    "small_perimeter_threshold": "6",
}

def stable(v, f):
    # The plate rotation can introduce a float32-collinear sliver. Shift
    # only an affected vertex by at most 0.15 micrometres, maintaining z bed.
    def good(ff):
        t = v[ff].astype(np.float32)
        return np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).any(1)

    bad = np.flatnonzero(~good(f))
    if not len(bad):
        return v
    adj = {}
    for i, face in enumerate(f):
        for j in face:
            adj.setdefault(j, []).append(i)
    for _ in range(12):
        bad = np.flatnonzero(~good(f))
        if not len(bad):
            return v
        for i in bad:
            if good(f[i : i + 1])[0]:
                continue
            fixed = False
            for j in f[i]:
                old = v[j].copy()
                ff = f[adj[j]]
                previous = np.sum(~good(ff))
                for delta in [
                    0.000035,
                    -0.000035,
                    0.00008,
                    -0.00008,
                    0.00015,
                    -0.00015,
                ]:
                    for a in [2, 0, 1]:
                        if (
                            a == 2
                            and min(
                                abs(old[2] - v[:, 2].min()), abs(old[2] - v[:, 2].max())
                            )
                            < 0.001
                        ):
                            continue
                        v[j] = old
                        v[j, a] += delta
                        if good(f[i : i + 1])[0] and np.sum(~good(ff)) < previous:
                            fixed = True
                            break
                    if fixed:
                        break
                if fixed:
                    break
                v[j] = old
    assert good(f).all()
    return v


def package(kind, w, text, font, target, dimensions=None):
    from parameters import Dimensions
    dimensions = dimensions or Dimensions()
    folder = ROOT / "cad/models" / kind
    data = common.template("box")
    label = text or "Plain"
    r = ET.fromstring(data["3D/3dmodel.model"])
    r.set("xmlns:BambuStudio", "http://schemas.bambulab.com/package/2021")
    common.source_meta(r, "Title", f"V{36 if text else 35} {kind} – {label}, 10×{w}×2 magnets")
    common.source_meta(
        r,
        "Description",
        f"{kind} base and lid. 0.8 mm optimised wireframe engravings, slower lid settings. Dice in mm (D4/D6/D8/D10/D100/D12/D20) {dimensions.dice_heights}. Check magnet pauses before printing.",
    )
    items = r.findall(".//" + common.tag("item"))
    conf = ET.fromstring(data["Metadata/model_settings.config"])
    lid_conf = conf.findall("object")[1]
    for key, value in LID_QUALITY.items():
        ET.SubElement(lid_conf, "metadata", key=key, value=value)
    pics = []
    labels = []
    for i, part in enumerate(("Base", "Lid")):
        v, f = common.read_stl(folder / f"{part}{w}.stl")
        if part == "Base":
            from recut import recut
            v, f = recut(v, f, dimensions)
        if text:
            from grip import engrave
            v, f = engrave(v, f, text, font, part == "Lid")
        v[:, :2] = v[:, :2] @ np.array([[1, 1], [-1, 1]]) / np.sqrt(2)
        v, half = common.centre(v)
        v = stable(v, f)
        assert mesh_check(v[f].astype(np.float32)) == 5
        data[f"3D/Objects/object_{i + 2}.model"] = common.mesh_xml(
            data[f"3D/Objects/object_{i + 2}.model"], v, f
        )
        tr = items[i].get("transform").split()
        tr[-1] = str(half[2])
        items[i].set("transform", " ".join(tr))
        lab = f"{part} - {kind} - 10 x {w} x 2 mm"
        labels.append(lab)
        if text:
            lab += f" - {text} ({font})"
        for md in conf.findall("object")[i].findall(".//metadata"):
            if md.get("key") == "name":
                md.set("value", lab)
        for md in conf.findall("plate")[i].findall("metadata"):
            if md.get("key") == "plater_name":
                md.set("value", lab)
        pic = common.plate_render(v, f)
        pics.append(pic)
        for key in ("plate", "plate_no_light", "top"):
            data[f"Metadata/{key}_{i + 1}.png"] = common.png(pic)
        tr = np.array(list(map(float, tr)))
        placed = v @ tr[:9].reshape(3, 3) + tr[9:]
        placed[:, 0] -= 216 * i
        assert (
            placed[:, :2].min() > 0
            and placed[:, :2].max() < 180
            and abs(placed[:, 2].min()) < 1e-5
        )
    data["3D/3dmodel.model"] = common.xml(r)
    data["Metadata/model_settings.config"] = common.xml(conf)
    cover = common.cover(pics, labels)
    for n, sz in (
        ("thumbnail_3mf", (180, 240)),
        ("thumbnail_middle", (510, 680)),
        ("thumbnail_small", (141, 188)),
    ):
        data[f"Auxiliaries/.thumbnails/{n}.png"] = common.png(cover.resize(sz))
    with ZipFile(target, "w", ZIP_DEFLATED, compresslevel=6) as z:
        for k, b in data.items():
            z.writestr(k, b)
    with ZipFile(target) as z:
        assert z.testzip() is None
        for name in [
            "Metadata/project_settings.config",
            "Metadata/custom_gcode_per_layer.xml",
        ]:
            assert data[name] == z.read(name)
        ps = ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
        assert np.allclose(
            [float(t.get("top_z")) for t in ps.findall(".//layer")], [15.8, 13.0]
        )
        for i in (2, 3):
            obj = ET.fromstring(z.read(f"3D/Objects/object_{i}.model"))
            v = np.array(
                [
                    [float(a.get(k)) for k in ("x", "y", "z")]
                    for a in obj.findall(".//{*}vertex")
                ],
                dtype=np.float32,
            )
            f = np.array(
                [
                    [int(a.get(k)) for k in ("v1", "v2", "v3")]
                    for a in obj.findall(".//{*}triangle")
                ]
            )
            assert mesh_check(v[f]) == 5
    print(
        target.name,
        "two plates, closed meshes, profile and magnet pauses verified",
        flush=True,
    )
    return target

