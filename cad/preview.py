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

def scene(part, width=4, plain=False, with_dice=False):
    """Create a named scene from the same solids used by build.py."""
    from build123d import Pos
    from parameters import Dimensions
    from model import make_base, make_lid, make_fit_group, assembled_lid
    from dice import make_seats

    p = Dimensions()
    objects, names, colors = [], [], []
    teal, copper, purple = "#266569", "#C27A4F", "#7655B4"

    def add(obj, name, color):
        objects.append(obj)
        names.append(name)
        colors.append(color)

    if part in ("base", "open", "closed", "fit"):
        dice, tools = make_seats(p)
    if part in ("base", "open", "closed"):
        add(make_base(p, tools, width), "Base", teal)
        if with_dice:
            for die, name in zip(dice, p.dice_names):
                add(die, name, purple)
    if part in ("lid", "open", "closed"):
        lid = make_lid(p, width, engrave=not plain)
        if part == "open":
            lid = Pos(0, p.width + 12, 0) * lid
        elif part == "closed":
            lid = assembled_lid(p, lid)
        add(lid, "Lid", copper)
    if part == "fit":
        for i, (left, right, z) in enumerate(p.test_ranges):
            y = 18 if i == 0 else -18
            add(Pos(0, y, 0) * make_fit_group(p, tools, i),
                "D4 / D6 / D8" if i == 0 else "D10 / percentile / D12 / D20", teal)
            if with_dice:
                indices = range(3) if i == 0 else range(3, 7)
                for j in indices:
                    add(Pos(-(left + right) / 2, y, -z) * dice[j],
                        p.dice_names[j], purple)
    return objects, names, colors

def render(args):
    from ocp_vscode import Camera, show
    start = time.monotonic()
    objects, names, colors = scene(args.part, args.magnets, args.plain, args.dice)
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
    parser.add_argument("--part", choices=["base", "lid", "open", "closed", "fit"], default="base")
    parser.add_argument("--magnets", type=int, choices=[3, 4], default=4,
                        help="magnet width in mm; default 4")
    parser.add_argument("--plain", action="store_true", help="skip slow lid engraving")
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
