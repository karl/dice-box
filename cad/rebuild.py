"""Regenerate the plain CAD masters for one exterior, then both projects."""

import argparse
import shutil
import subprocess
import sys

from build import PATTERNS, build
from selected_wireframe_mesh import OUT, ROOT, mesh_check, read_tris


def run(script, *args, blender=False):
    command = (
        ["blender", "-b", "--python-exit-code", "1", "-P", f"cad/{script}.py", "--"]
        if blender
        else [sys.executable, f"cad/{script}.py"]
    )
    subprocess.run(command + list(args), check=True, cwd=ROOT)


def rebuild(pattern):
    kind = PATTERNS[pattern]
    from fantasy_patterns import PATTERNS as FANTASY
    if pattern in FANTASY:
        # Fantasy cutters must use fresh smooth CAD, not checked-in meshes
        # from an earlier bevel revision.
        rebuild("smooth")
        run("fantasy_patterns", "--pattern", kind)
        for width in (3, 4):
            build(pattern, width)
        return
    if pattern == "regular-hex":
        run("build_hex")
        run("apply_edge_refinement", blender=True)
        folder = OUT / "edge-refinement/Plain"
        from selected_wireframe_mesh import write_tris
        from verify_tile_options import cleanup

        for path in folder.glob("Base*.stl"):
            write_tris(path, cleanup(read_tris(path)))
    else:
        run("build_tile_blanks")
        folder = OUT / "tile-patterns/blanks/Plain"
        if pattern != "smooth":
            from complete_tile_variants import swap
            from tile_patterns import OPTIONS
            from verify_tile_options import verify

            folder = OUT / "tile-unwarped/models" / kind / "Plain"
            run("tile_unwarped", "--pattern", OPTIONS[pattern])
            run("apply_unwarped_tiles", kind, blender=True)
            for part in ["Base", "Lid"]:
                src = folder / f"{part}4.stl"
                src.with_suffix(".json").unlink(missing_ok=True)
                try:
                    verify(src)
                except AssertionError:
                    if part != "Base":
                        raise
                    run("repair_unwarped_bed", kind, blender=True)
                    verify(src)
                swap(folder, part)
    for width in (3, 4):
        for part in ("Base", "Lid"):
            src = folder / f"{part}{width}.stl"
            assert mesh_check(read_tris(src)) == 5
            shutil.copyfile(src, ROOT / "cad/models" / kind / src.name)
        build(pattern, width)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern", choices=PATTERNS, default="regular-hex")
    rebuild(parser.parse_args().pattern)

