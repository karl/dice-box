"""Preview the generated case in OCP CAD Viewer without exporting print files.

Run from the repository root with the viewer open:
    python cad/preview.py --part base --watch
"""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import time

CAD_DIR = Path(__file__).resolve().parent

def scene(part, width=4, p=None, with_dice=False):
    """Create a named scene from the same solids used by build.py."""
    from build123d import Pos
    from parameters import Dimensions
    from model import make_base, make_lid, assembled_lid
    from dice import make_seats

    p = p or Dimensions()
    objects, names, colors = [], [], []
    teal, copper, purple = "#266569", "#C27A4F", "#7655B4"

    def add(obj, name, color):
        objects.append(obj)
        names.append(name)
        colors.append(color)

    if part in ("base", "open", "closed", "fit", "d4-fit"):
        dice, tools = make_seats(p)
    if part in ("base", "lid", "open", "closed") and (p.outside_pattern=="hexagons" or p.top=="hexagons" or p.lid_interior!="none"):
        from tempfile import TemporaryDirectory
        from build123d import import_stl
        from build import mesh_pair,save
        with TemporaryDirectory() as d:
            b,l=mesh_pair(p,width)
            file_b,file_l=Path(d)/"base.stl",Path(d)/"lid.stl"
            save(b,file_b);save(l,file_l)
            base_ref,lid_ref=import_stl(file_b),import_stl(file_l)
    else:
        base_ref=lid_ref=None
    if part in ("base", "open", "closed"):
        add(base_ref if base_ref is not None else make_base(p,tools,width), "Base", teal)
        if with_dice:
            for die, name in zip(dice, p.dice_names):
                add(die, name, purple)
    if part in ("lid", "open", "closed"):
        lid = lid_ref if lid_ref is not None else make_lid(p, width)
        if part == "open":
            lid = Pos(0, p.width + 12, 0) * lid
        elif part == "closed":
            lid = assembled_lid(p, lid)
        add(lid, "Lid", copper)
    if part in ("fit", "d4-fit"):
        from fit_test import make_holders, layout
        for holder in layout(make_holders(p, dice, tools, only_d4=part=="d4-fit")):
            add(holder.shape, holder.name, teal)
            if with_dice:
                add(holder.die, holder.name + " (die)", purple)
    return objects, names, colors

def render(args):
    from ocp_vscode import Camera, show
    start = time.monotonic()
    from parameters import from_arguments
    objects, names, colors = scene(args.part, args.magnets, from_arguments(args), args.dice)
    options = dict(names=names, colors=colors, reset_camera=Camera.KEEP)
    if args.port is not None:
        options["port"] = args.port
    show(*objects, **options)
    print(f"Preview refreshed in {time.monotonic() - start:.1f}s", flush=True)

def snapshot():
    """Watch only Python source, not generated STL/STEP/3MF files."""
    files = {}
    for path in CAD_DIR.glob("*.py"):
        try:
            stat = path.stat()
            files[path.name] = (stat.st_mtime_ns, stat.st_size)
        except FileNotFoundError:
            pass
    return files

def watch(args):
    # Each update imports a fresh copy of every module, including parameters.
    # Complete the current CAD operation before starting another one.
    command = [sys.executable, "-u", str(Path(__file__).resolve()),
               *[arg for arg in sys.argv[1:] if arg != "--watch"]]
    print("Watching cad/*.py. Save a file to rebuild. Ctrl+C stops.", flush=True)
    previous = None
    try:
        while True:
            current = snapshot()
            if current != previous:
                # Brief debounce for editors that save via atomic replacement.
                time.sleep(.35)
                current = snapshot()
                previous = current
                print("\nBuilding preview…", flush=True)
                result = subprocess.run(command, check=False)
                if result.returncode:
                    print("Preview failed. Fix the error and save again.", flush=True)
            time.sleep(.4)
    except KeyboardInterrupt:
        print("\nPreview watcher stopped.", flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=["base", "lid", "open", "closed", "fit", "d4-fit"], default="base")
    parser.add_argument("--magnets", type=int, choices=[3, 4], default=4,
                        help="magnet width in mm; default 4")
    from parameters import design_arguments
    design_arguments(parser)
    parser.add_argument("--dice", action="store_true", help="show representative seated dice")
    parser.add_argument("--port", type=int, help="viewer port if more than one viewer is running")
    parser.add_argument("--watch", action="store_true", help="refresh on saved Python changes")
    args = parser.parse_args()
    if args.watch:
        watch(args)
    else:
        render(args)

if __name__ == "__main__":
    main()


