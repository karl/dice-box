import zipfile, pathlib, xml.etree.ElementTree as ET, io, json, numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = pathlib.Path.cwd()
SRC = ROOT / "upload/Hingeless+Dice+Box.3mf"
OUT = ROOT / "projects"
OUT.mkdir(exist_ok=True)
NS = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
P = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
ET.register_namespace("", NS)
ET.register_namespace("p", P)


def tag(x):
    return "{" + NS + "}" + x


def xml(r):
    return ET.tostring(r, encoding="utf-8", xml_declaration=True)


def read_stl(path):
    a = np.fromfile(
        path,
        dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")]),
        offset=84,
    )
    v, inv = np.unique(a["v"].reshape(-1, 3), axis=0, return_inverse=True)
    return v.astype(float), inv.reshape(-1, 3)


def centre(v):
    lo = v.min(0)
    hi = v.max(0)
    return v - (lo + hi) / 2, (hi - lo) / 2


def geom_for(name, width, test, lite=False, ultra=False, mesh_dir=None):
    v, f = read_stl(
        ROOT
        / (
            ((str(mesh_dir).rstrip("/") + "/") if mesh_dir is not None else "fit-ultra/" if ultra else "fit-lite/" if lite else "v16/")
            + (design if name == "Lid" else base_design)
            + ("Test" if test else str(width))
            + ".stl"
        )
    )
    if not test:
        v[:, :2] = v[:, :2] @ np.array([[1, 1], [-1, 1]]) / np.sqrt(2)
    v, half = centre(v)
    return v, f, half


# Reuse the precise Bambu production-extension package structure.
def mesh_xml(src, v, f):
    r = ET.fromstring(src)
    r.set("xmlns:BambuStudio", "http://schemas.bambulab.com/package/2021")
    mesh = r.find(".//" + tag("mesh"))
    oldv = mesh.find(tag("vertices"))
    oldf = mesh.find(tag("triangles"))
    oldv.clear()
    oldf.clear()
    for x, y, z in v:
        ET.SubElement(
            oldv,
            tag("vertex"),
            dict(x=format(x, ".10g"), y=format(y, ".10g"), z=format(z, ".10g")),
        )
    for a, b, c in f:
        ET.SubElement(oldf, tag("triangle"), dict(v1=str(a), v2=str(b), v3=str(c)))
    return xml(r)


def source_meta(r, key, value):
    m = next((x for x in r.findall(tag("metadata")) if x.get("name") == key), None)
    if m is None:
        m = ET.Element(tag("metadata"), {"name": key})
        r.insert(0, m)
    m.text = value


def png(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def plate_render(v, f):
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle(
        (12, 12, 500, 500),
        radius=15,
        fill=(61, 67, 73, 255),
        outline=(95, 103, 111, 255),
        width=2,
    )
    for n in range(1, 18):
        x = 12 + n * 488 / 18
        draw.line((x, 12, x, 500), fill=(76, 82, 88, 255))
        draw.line((12, x, 500, x), fill=(76, 82, 88, 255))
    t = v[f]
    nz = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2]
    inds = np.where(nz > 1e-6)[0]
    inds = inds[np.argsort(t[inds, :, 2].mean(1))]
    for i in inds:
        tri = t[i]
        shade = round(
            0.72 + 0.28 * (tri[:, 2].mean() + v[:, 2].max()) / (2 * v[:, 2].max()), 3
        )
        color = tuple(int(x * shade) for x in (166, 218, 73)) + (255,)
        points = [(256 + x * 488 / 180, 256 - y * 488 / 180) for x, y, z in tri]
        draw.polygon(points, fill=color)
    return im


def cover(ims, labels):
    im = Image.new("RGB", (510, 680), (244, 246, 246))
    d = ImageDraw.Draw(im)
    for i, (pic, label) in enumerate(zip(ims, labels)):
        p = pic.resize((290, 290))
        im.paste(p, (110, 24 + 330 * i), p)
        d.text((110, 318 + 330 * i), label, fill=(35, 40, 43))
    return im


def create(filename, widths, test=False, lite=False, ultra=False, mesh_dir=None, cavity_bounds=None, pause_heights=None, cad_version="V16"):
    assert not ultra or (test and lite)
    cad = mesh_dir is not None
    cavity_bounds = cavity_bounds or ((15.0, 17.2), (12.2, 14.4))
    pause_heights = pause_heights or (17.4, 14.6)
    spacing = 36 if ultra else 50
    names = ["Base", "Lid"]
    labels = (
        ["D4 - D6 - D8", "D10 - Percentile - D12 - D20"]
        if test
        else [f"{name} - 10 x {w} x 2 mm" for name, w in zip(names, widths)]
    )
    with zipfile.ZipFile(SRC) as src:
        data = {
            n: src.read(n)
            for n in src.namelist()
            if not n.startswith("Auxiliaries/Model Pictures/")
            and not n.startswith("Auxiliaries/Profile Pictures/")
        }
    r = ET.fromstring(data["3D/3dmodel.model"])
    r.set("xmlns:BambuStudio", "http://schemas.bambulab.com/package/2021")
    title = (
        "CopperCrown dice fit and height test"
        if test
        else f"D&D dice box CopperCrown - {design} engraving, embedded 10x{widths[0]}x2 magnets"
    )
    source_meta(r, "Title", "Lorean ultralight dice fit test" if ultra else "Lorean lightweight dice fit test" if lite else title)
    source_meta(
        r,
        "Description",
        (
            ("Seven shaped wells with tapered underside, one mm nominal margins and fast 0.20 mm PLA settings. No ruler stops, magnets or pause." if ultra else "Seven shaped wells with shortened walls and floor bridges. No ruler stops, magnets or pause." if lite else "Seven shaped wells and ruler stops on a single plate. No magnets or pause.")
            if test
            else "Flush outer lip, 0.2 mm hidden clearance and external thumb grip; four enclosed magnet cavities per half; point-down D4 and fitted dice wells without scoops and Copper Crown lid."
        )
        + " Original: Nollva, Cool D&D Dice-Set Container (Beginner Friendly), https://makerworld.com/en/models/980387, CC BY 4.0. Dice icons: Lonnie Tapscott, CC BY 3.0. Pause markers must be confirmed in slice preview.",
    )
    source_meta(
        r,
        "ProfileTitle",
        (
            ("A1 mini 0.20mm - ultralight fit test" if ultra else "A1 mini 0.20mm - lightweight fit test" if lite else "A1 mini 0.20mm - dice and ruler test")
            if test
            else "A1 mini 0.20mm - embedded magnet pause"
        ),
    )
    source_meta(
        r,
        "ProfileDescription",
        ("Two walls, 5% rectilinear infill, three top and bottom layers. Unsliced fit test." if ultra else f"CopperCrown {design} engraving. Fitted dice pockets. Check pauses for full-size parts."),
    )
    source_meta(r, "ModificationDate", "2026-12-27" if ultra or cad else "2026-12-26")
    if cad:
        source_meta(r, "Title", f"Lorean {cad_version} - native build123d CAD " + ("ultralight fit test" if test else f"10x{widths[0]}x2 magnets"))
        source_meta(r, "Description", f"Mesh-independent CAD {cad_version}; test the fit before using these print projects. Original design credits in the repository README.")
    for m in list(r.findall(tag("metadata"))):
        if m.get("name") in [
            "DesignerCover",
            "ProfileCover",
            "DesignProfileId",
            "DesignModelId",
        ]:
            r.remove(m)
    items = r.findall(".//" + tag("item"))
    conf = ET.fromstring(data["Metadata/model_settings.config"])
    # Old assembly transforms referred to the previous coordinate frame.
    for a in conf.findall("assemble"):
        conf.remove(a)
    pics = []
    geometries = []
    for i, (name, w, it) in enumerate(zip(names, widths, items)):
        v, f, half = geom_for(name, w, test, lite, ultra, mesh_dir)
        geometries.append((v, f, half))
        # plate 2 has a global X offset of 216 mm in original Bambu project.
        tx = 90 if test else 90 + 216 * i
        ty = (90 + spacing * (i - 0.5) if ultra else 65 + 50 * i) if test else 90
        tz = half[2]
        it.set("transform", f"1 0 0 0 1 0 0 0 1 {tx} {ty} {tz:.10g}")
        model = f"3D/Objects/object_{i+2}.model"
        data[model] = mesh_xml(data[model], v, f)
        obj = conf.findall("object")[i]
        for md in obj.findall(".//metadata"):
            if md.get("key") == "name":
                md.set("value", labels[i])
        plate = conf.findall("plate")[i]
        for md in list(plate.findall("metadata")):
            if md.get("key") == "plater_name":
                md.set("value", labels[i])
            if md.get("key") == "pick_file":
                plate.remove(md)
        pic = plate_render(v, f)
        pics.append(pic)
        for k in ["plate", "plate_no_light", "top"]:
            data[f"Metadata/{k}_{i+1}.png"] = png(pic)
        data.pop(f"Metadata/pick_{i+1}.png", None)
    if test:
        p1, p2 = conf.findall("plate")
        p1.append(p2.find("model_instance"))
        conf.remove(p2)
        p1.find("metadata[@key='plater_name']").set("value", "Dice fit test")
        v0, f0, _ = geometries[0]
        v1, f1, _ = geometries[1]
        pic = plate_render(
            np.vstack([v0 - [0, spacing/2, 0], v1 + [0, spacing/2, 0]]), np.vstack([f0, f1 + len(v0)])
        )
        for k in ["plate", "plate_no_light", "top"]:
            data[f"Metadata/{k}_1.png"] = png(pic)
            data.pop(f"Metadata/{k}_2.png")
    data["3D/3dmodel.model"] = xml(r)
    data["Metadata/model_settings.config"] = xml(conf)
    # Only the disposable ultralight test uses the faster process settings.
    settings = json.loads(data["Metadata/project_settings.config"])
    assert (
        settings["print_sequence"] == "by layer" and settings["enable_support"] == "0"
    )
    assert (
        settings["layer_height"] == "0.2"
        and settings["initial_layer_print_height"] == "0.2"
    )
    if ultra:
        settings.update(
            wall_loops="2",
            sparse_infill_density="5%",
            sparse_infill_pattern="rectilinear",
            top_shell_layers="3",
            top_shell_thickness="0.6",
            bottom_shell_layers="3",
        )
        data["Metadata/project_settings.config"] = json.dumps(settings, indent=2).encode()
    pause = ET.Element("custom_gcodes_per_layer")
    for i in range(2):
        plate = ET.SubElement(pause, "plate")
        ET.SubElement(plate, "plate_info", id=str(i + 1))
        ET.SubElement(
            plate,
            "layer",
            top_z="4.0" if test else f"{pause_heights[i]:.1f}",
            type="1",
            extruder="1",
            color="",
            extra="",
            gcode=settings["machine_pause_gcode"],
        )
        ET.SubElement(plate, "mode", value="SingleExtruder")
    if not test:
        data["Metadata/custom_gcode_per_layer.xml"] = xml(pause)
    im = cover(pics, labels)
    for n, sz in [
        ("thumbnail_3mf", (180, 240)),
        ("thumbnail_middle", (510, 680)),
        ("thumbnail_small", (141, 188)),
    ]:
        data[f"Auxiliaries/.thumbnails/{n}.png"] = png(im.resize(sz))
    path = OUT / filename
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for n, b in data.items():
            z.writestr(n, b)
    # Verify the real archive's exact mesh topology and placement, pause schema.
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for n in z.namelist():
            if n.endswith((".xml", ".model", ".rels")):
                ET.fromstring(z.read(n))
        rr = ET.fromstring(z.read("3D/3dmodel.model"))
        for i, (v, f, half) in enumerate(geometries):
            mr = ET.fromstring(z.read(f"3D/Objects/object_{i+2}.model"))
            vv = np.array(
                [
                    [float(t.get(k)) for k in ["x", "y", "z"]]
                    for t in mr.findall(".//" + tag("vertex"))
                ]
            )
            ff = np.array(
                [
                    [int(t.get(k)) for k in ["v1", "v2", "v3"]]
                    for t in mr.findall(".//" + tag("triangle"))
                ]
            )
            assert np.allclose(vv, v, atol=1e-7) and np.array_equal(ff, f)
            t = vv[ff]
            ed = np.concatenate([ff[:, [0, 1]], ff[:, [1, 2]], ff[:, [2, 0]]])
            _, cnt = np.unique(np.sort(ed, axis=1), axis=0, return_counts=True)
            assert np.all(cnt == 2)
            _, lab = connected_components(
                coo_matrix(
                    (np.ones(len(ed)), (ed[:, 0], ed[:, 1])), shape=(len(vv), len(vv))
                ),
                directed=False,
            )
            volumes = []
            cavity_heights = []
            for j in np.unique(lab):
                a = t[lab[ff[:, 0]] == j]
                volume = (
                    np.einsum("ij,ij->i", a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() / 6
                )
                volumes.append(volume)
                if volume < 0:
                    cavity_heights.append(
                        [a[:, :, 2].min() + half[2], a[:, :, 2].max() + half[2]]
                    )
            assert sum(x > 0 for x in volumes) == 1 and sum(x < 0 for x in volumes) == (
                0 if test else 4
            )
            if not test:
                assert np.allclose(
                    cavity_heights,
                    cavity_bounds[i],
                    atol=1e-5,
                )
            item = rr.findall(".//" + tag("item"))[i]
            tr = np.array([float(s) for s in item.get("transform").split()])
            placed = vv @ tr[:9].reshape(3, 3) + tr[9:]
            placed[:, 0] -= 0 if test else 216 * i
            assert (
                placed[:, :2].min() > 0
                and placed[:, :2].max() < 180
                and abs(placed[:, 2].min()) < 1e-6
            )
            print(
                path.name,
                labels[i],
                "plate bounds",
                placed.min(0),
                placed.max(0),
                "shell volumes",
                np.round(volumes, 2),
                "pockets",
                cavity_heights,
            )
        if not test:
            ps = ET.fromstring(z.read("Metadata/custom_gcode_per_layer.xml"))
            assert [el.get("id") for el in ps.findall(".//plate_info")] == ["1", "2"]
            assert np.allclose([float(el.get("top_z")) for el in ps.findall(".//layer")], pause_heights)
            assert all(
                el.get("type") == "1" and el.get("gcode") == "M400 U1"
                for el in ps.findall(".//layer")
            )
        else:
            assert "Metadata/custom_gcode_per_layer.xml" not in z.namelist()
        if ultra:
            actual = json.loads(z.read("Metadata/project_settings.config"))
            assert actual == settings
            assert actual["layer_height"] == "0.2" and actual["wall_loops"] == "2"
            assert actual["sparse_infill_density"] == "5%"
            assert actual["sparse_infill_pattern"] == "rectilinear"
            assert actual["top_shell_layers"] == actual["bottom_shell_layers"] == "3"
            assert actual["enable_support"] == "0"
        else:
            assert z.read("Metadata/project_settings.config") == zipfile.ZipFile(SRC).read(
                "Metadata/project_settings.config"
            )
    print("OK", path)


base_design = "Base"
design = "Lorean"
if __name__ == "__main__":
    for design in ["Lorean"]:
        for w in (3, 4):
            create(f"Lorean_V16_10x{w}x2.3mf", [w, w])
        create("Lorean_V16_Fit_Test.3mf", [3, 4], True)

