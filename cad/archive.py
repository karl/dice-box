import io
import pathlib
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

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
            dict(x=format(x, ".17g"), y=format(y, ".17g"), z=format(z, ".17g")),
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


def template(name):
    root = pathlib.Path(__file__).parent / "templates" / name
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file()
    }
