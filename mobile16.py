from pxr import Usd, UsdGeom, UsdShade, UsdUtils, Gf, Sdf, Vt
import numpy as np, zipfile, os

for name in ["Lorean"]:
    f = "V16-" + name
    stage = Usd.Stage.CreateNew(f + ".usdc")
    root = UsdGeom.Xform.Define(stage, "/DiceBox")
    stage.SetDefaultPrim(root.GetPrim())
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    UsdGeom.SetStageMetersPerUnit(stage, 0.01)
    for n, color in [("Base", (0.019, 0.063, 0.067)), ("Lid", (0.56, 0.187, 0.069))]:
        a = np.fromfile(
            "v16/" + (name if n == "Lid" else n) + "3.stl",
            dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")]),
            offset=84,
        )
        v, inv = np.unique(a["v"].reshape(-1, 3), axis=0, return_inverse=True)
        if n == "Lid":
            v[:, 1] += 27
        else:
            v[:, 1] -= 27
        if name == "Pair":
            v[:, 1] += 27 if n == "Lid" else -27
        v = v[:, [0, 2, 1]].copy() / 10
        v[:, 2] *= -1
        mesh = UsdGeom.Mesh.Define(stage, "/DiceBox/" + n)
        mesh.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(v))
        mesh.CreateFaceVertexCountsAttr(
            Vt.IntArray.FromNumpy(np.full(len(a), 3, np.int32))
        )
        mesh.CreateFaceVertexIndicesAttr(
            Vt.IntArray.FromNumpy(inv.flatten().astype(np.int32))
        )
        mesh.CreateSubdivisionSchemeAttr("none")
        mesh.CreateExtentAttr(
            [Gf.Vec3f(*v.min(0).tolist()), Gf.Vec3f(*v.max(0).tolist())]
        )
        mesh.CreateDisplayColorAttr([color])
        mat = UsdShade.Material.Define(stage, "/DiceBox/" + n + "Material")
        shader = UsdShade.Shader.Define(stage, mat.GetPath().AppendChild("Surface"))
        shader.CreateIdAttr("UsdPreviewSurface")
        shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(color)
        shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(0.42)
        mat.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
        UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat)
    stage.GetRootLayer().Save()
    path = "renders/" + f + ".usdz"
    assert UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(f + ".usdc"), path)
    s = Usd.Stage.Open(path)
    print(
        path,
        [
            (str(p.GetPath()), len(UsdGeom.Mesh(p).GetFaceVertexCountsAttr().Get()))
            for p in s.Traverse()
            if p.IsA(UsdGeom.Mesh)
        ],
    )
    assert zipfile.ZipFile(path).testzip() is None
