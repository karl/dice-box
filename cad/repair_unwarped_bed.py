"""Replace only an exact-Boolean coplanar bed tessellation, retaining the bevel."""

import sys
from pathlib import Path

import bmesh
import bpy

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "cad/exports/v33/tile-unwarped/models"
b = bpy.ops
b.object.select_all(action="SELECT")
b.object.delete(use_global=False)
for kind in sys.argv[sys.argv.index("--") + 1 :]:
    for grip in ["Plain"]:
        p = DIR / kind / grip / "Base4.stl"
        if p.with_suffix(".json").exists():
            continue
        b.wm.stl_import(filepath=str(p))
        o = bpy.context.object
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000025)
        z = 0.003
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(
            bm,
            geom=geom,
            dist=0.0000001,
            plane_co=(0, 0, z),
            plane_no=(0, 0, 1),
            clear_inner=True,
        )
        bed = [v for v in bm.verts if abs(v.co.z - z) < 0.0001]
        bmesh.ops.remove_doubles(bm, verts=bed, dist=0.00006)
        edges = [
            e
            for e in bm.edges
            if e.is_boundary and all(abs(v.co.z - z) < 0.0001 for v in e.verts)
        ]
        print(kind, grip, "bed boundary", len(edges), flush=True)
        result = bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        faces = result["faces"]
        print(
            "new cap faces",
            len(faces),
            "remaining bed edges",
            sum(
                e.is_boundary and all(abs(v.co.z - z) < 0.0001 for v in e.verts)
                for e in bm.edges
            ),
            flush=True,
        )
        for f in faces:
            f.normal_update()
            if f.normal.z > 0:
                f.normal_flip()
        bmesh.ops.triangulate(bm, faces=faces)
        for v in bm.verts:
            if abs(v.co.z - z) < 0.0001:
                v.co.z = 0.0
        bm.to_mesh(o.data)
        bm.free()
        b.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        b.wm.stl_export(filepath=str(p), export_selected_objects=True)
        bpy.data.objects.remove(o, do_unlink=True)
