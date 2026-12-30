"""One Bambu build plate of individually selectable fit-test models."""

import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZIP_DEFLATED, ZipFile

import archive as common
import numpy as np
from fit_test import ROOT, layout
from PIL import Image, ImageDraw

NS, P = common.NS, common.P
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
IDENTITY = "1 0 0 0 1 0 0 0 1 0 0 0"


def uuid(key):
    return str(uuid5(NAMESPACE_URL, "dice-box-fit/" + key))


def metadata_value(element, key, value):
    element.find(f"metadata[@key='{key}']").set("value", str(value))


def model_xml(root):
    root.set("xmlns:BambuStudio", "http://schemas.bambulab.com/package/2021")
    return common.xml(root)


def package(output, holders, destination=None):
    destination = destination or ROOT / "projects/Fit.3mf"
    d4_detail = "sloped flat face"
    positioned = layout(holders)
    data = common.template("fit")
    r = ET.fromstring(data["3D/3dmodel.model"])
    for key, value in [
        ("Title", "Dice box - separate dice fit test"),
        (
            "Description",
            f"{len(holders)} independent seats; {d4_detail} D4. No magnet pauses. Attribution in README.",
        ),
        ("ProfileTitle", "A1 mini 0.20 mm - dice fit test"),
    ]:
        common.source_meta(r, key, value)
    resources = r.find(common.tag("resources"))
    build = r.find(common.tag("build"))
    model_conf = ET.fromstring(data["Metadata/model_settings.config"])
    plate = model_conf.find("plate")
    proto = model_conf.find("object")
    instance = plate.find("model_instance")
    mesh_proto = data["3D/Objects/object_2.model"]
    for item in list(resources):
        resources.remove(item)
    for item in list(build):
        build.remove(item)
    build.set("{" + P + "}UUID", uuid("build"))
    for obj in model_conf.findall("object"):
        model_conf.remove(obj)
    for obj in plate.findall("model_instance"):
        plate.remove(obj)
    metadata_value(plate, "plater_name", f"{len(holders)} separate fit holders")
    for n in list(data):
        if n.startswith("3D/Objects/"):
            del data[n]
    rels = ET.Element("{" + REL + "}Relationships")
    cuts = ET.Element("objects")
    allv = []
    allf = []
    offset = 0
    for i, (h, laid) in enumerate(zip(holders, positioned), start=1):
        local_id = 2 * i - 1
        object_id = 2 * i
        name = h.name
        v, f = common.read_stl(Path(output) / (h.key + ".stl"))
        assert v.shape[1] == 3 and f.shape[1] == 3
        centered, half = common.centre(v)
        b = laid.shape.bounding_box()
        xy = np.array([(b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2])
        center = np.r_[xy, half[2]]
        target = f"3D/Objects/object_{i}.model"
        root = ET.fromstring(common.mesh_xml(mesh_proto, centered, f))
        obj = root.find(".//" + common.tag("object"))
        obj.set("id", str(local_id))
        obj.set("{" + P + "}UUID", uuid(h.key + "/mesh"))
        data[target] = model_xml(root)
        ET.SubElement(
            rels,
            "{" + REL + "}Relationship",
            Target="/" + target,
            Id=f"rel-{i}",
            Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel",
        )
        obj = ET.SubElement(
            resources,
            common.tag("object"),
            id=str(object_id),
            type="model",
            attrib={"{" + P + "}UUID": uuid(h.key + "/object")},
        )
        ET.SubElement(
            ET.SubElement(obj, common.tag("components")),
            common.tag("component"),
            objectid=str(local_id),
            transform=IDENTITY,
            attrib={
                "{" + P + "}path": "/" + target,
                "{" + P + "}UUID": uuid(h.key + "/component"),
            },
        )
        tx, ty = xy + 90
        ET.SubElement(
            build,
            common.tag("item"),
            objectid=str(object_id),
            printable="1",
            transform=f"1 0 0 0 1 0 0 0 1 {tx:.10g} {ty:.10g} {half[2]:.10g}",
            attrib={"{" + P + "}UUID": uuid(h.key + "/build")},
        )
        c = deepcopy(proto)
        c.set("id", str(object_id))
        metadata_value(c, "name", name)
        part = c.find("part")
        part.set("id", str(local_id))
        metadata_value(part, "name", name)
        model_conf.insert(i - 1, c)
        ins = deepcopy(instance)
        metadata_value(ins, "object_id", object_id)
        metadata_value(ins, "identify_id", 100 + i)
        plate.append(ins)
        co = ET.SubElement(cuts, "object", id=str(i))
        ET.SubElement(co, "cut_id", id="0", check_sum="1", connectors_cnt="0")
        allv.append(centered + center)
        allf.append(f + offset)
        offset += len(v)
    data["3D/3dmodel.model"] = model_xml(r)
    ET.register_namespace("", REL)
    data["3D/_rels/3dmodel.model.rels"] = common.xml(rels)
    ET.register_namespace("", NS)
    data["Metadata/model_settings.config"] = common.xml(model_conf)
    data["Metadata/cut_information.xml"] = common.xml(cuts)
    plate_img = common.plate_render(np.vstack(allv), np.vstack(allf))
    for k in ["plate", "plate_no_light", "top"]:
        data[f"Metadata/{k}_1.png"] = common.png(plate_img)
    im = Image.new("RGB", (510, 680), (244, 246, 246))
    pic = plate_img.resize((480, 480))
    im.paste(pic, (15, 70), pic)
    d = ImageDraw.Draw(im)
    d.text((24, 24), "Dice box - separate fit holders", fill=(35, 40, 43))
    d.text((24, 575), f"D4: {d4_detail}", fill=(35, 40, 43))
    if len(holders) > 1:
        d.text((24, 600), " / ".join(h.key for h in holders[1:]), fill=(35, 40, 43))
    for name, sz in [
        ("thumbnail_3mf", (180, 240)),
        ("thumbnail_middle", (510, 680)),
        ("thumbnail_small", (141, 188)),
    ]:
        data[f"Auxiliaries/.thumbnails/{name}.png"] = common.png(im.resize(sz))
    with ZipFile(destination, "w", ZIP_DEFLATED, compresslevel=6) as z:
        for n, b in data.items():
            z.writestr(n, b)
    print("OK", destination, flush=True)
    return destination
