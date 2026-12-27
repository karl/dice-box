import manifold3d as m, numpy as np
from pathlib import Path

M = m.Manifold


def mesh(f):
    a = np.fromfile(f + ".stl", dtype="3f4,(3,3)f4,u2", offset=84)["f1"].reshape(-1, 3)
    v, inv = np.unique(a, axis=0, return_inverse=True)
    return m.Manifold(m.Mesh(v, inv.reshape(-1, 3).astype("I")))


import zipfile, xml.etree.ElementTree as et

for i, n in enumerate(["D4", "D6", "D8", "D10", "Percentile", "D12", "D20"]):
    t = mesh("v16/" + ("BaseTest" if i < 3 else "LoreanTest"))
    d = mesh("v16/" + n).translate((52.25, 0, -8.2) if i < 3 else (-36.75, 0, -6.4))
    print(n, (t ^ d).volume(), t.bounding_box()[5] - d.bounding_box()[5])
    assert (t ^ d).volume() < 0.001
    assert abs(t.bounding_box()[5] - d.bounding_box()[5] - 0.6) < 0.0001
for w in "34":
    z = zipfile.ZipFile("projects/Lorean_V16_10x" + w + "x2.3mf")
    assert [
        i.attrib["top_z"]
        for i in et.fromstring(z.read("Metadata/custom_gcode_per_layer.xml")).iter(
            "layer"
        )
    ] == ["17.4", "14.6"]
    assert z.testzip() is None
    b = mesh("v16/Base" + w)
    lid = mesh("v16/Lorean" + w).rotate((180, 0, 0)).translate((0, 0, 32.8))
    assert abs((b ^ lid).volume()) < 0.001
    assert len(b.slice(17.5).simplify(0.02).to_polygons()) == 8
    for n in ["D4", "D6", "D8", "D10", "Percentile", "D12", "D20"]:
        d = mesh("v16/" + n)
        assert abs((b ^ d).volume()) < 0.001 and abs((lid ^ d).volume()) < 0.001
with zipfile.ZipFile("projects/Lorean_V16_Fit_Test.3mf") as test:
    assert (
        test.testzip() is None
        and "Metadata/custom_gcode_per_layer.xml" not in test.namelist()
    )
