# Lorean V16 – parametric build123d edition

This is a separate, editable CAD implementation of the V16 dice box and
ultralight fit test. It constructs OpenCascade boundary-representation solids
from polygons, lofts and Boolean operations. **No existing STL is imported to
construct the parts.** The existing tested-in-CAD V16 files are preserved.

## Install and rebuild

Python 3.12 recommended. From the root of this repository:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r cad/requirements.txt
python cad/build.py
python cad/package.py
python cad/verify.py
python cad/verify_fit_test.py
# Optional, with Blender installed:
blender -b --python cad/render.py
blender -b --python cad/render_fit_test.py
```

[Download the native STEP solids](exports/Lorean_V16_CAD_STEP.tar.xz) (compressed archive). The build writes STEP and STL outputs to `cad/exports/`; the packaging step
writes the four Bambu Studio projects to `projects/`. The native STEP archive includes both magnet sizes, both fit gauges and an assembled 4 mm version. A fresh build also creates a standard ZIP for local use. The original 3MF is
used only as a Bambu printer/settings and package-format template; its mesh
payloads are replaced completely. No original mesh is needed to build STEP or
STL outputs. Default parameters are for the A1 mini and the two existing magnet
sizes. The verification step compares the outputs against the legacy V16
reference, so it is intentionally a regression test of the **default** values.

## Latest separate fit test

[Print project](../projects/Lorean_V16_CAD_Fit_Separate.3mf) •
[Individual STEP files](exports/fit-separate/Lorean_V16_Fit_Separate_STEP.zip)

This plate has seven independent solids: two point-down D4 variants (with and
without the point/ridge relief), D6, D8, one shared D10/percentile, D12 and D20.
Each retains the tapered exterior mask and nominal seating height; the plain
D4 keeps the same mouth flare and supporting faces. No bridges, no magnet pauses.
The full case and earlier connected gauges are preserved.

To regenerate the fit test only:

```sh
python cad/fit_test.py
python cad/verify_fit_test.py
python cad/preview.py --part fit --watch
```

The profile is unchanged; the new geometry has 12.9% less solid volume than
the prior CAD ultralight test. Actual filament usage and duration depend on
slicing. The plain D4 may be less forgiving of sharp points or dimensional
variation. Print and test both before applying a change to the case.

## Live preview in VS Code

Use Python 3.12 and the **OCP CAD Viewer** extension along with Microsoft's
Python extension. For an Intel Mac, use the x86-64/universal Python installer
from [python.org](https://www.python.org/downloads/macos/) or an existing
Homebrew Python 3.12. From the repository root:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r cad/requirements-preview.txt
```

Open the repository folder in VS Code and select `.venv/bin/python` via
**Python: Select Interpreter**. In the OCP CAD Viewer sidebar, use its Library
Manager to install the matching `ocp_vscode` Python package into this environment.
Avoid the build123d Quickstart upgrade because the project targets 0.10.0.
Open the CAD Viewer from Viewer Manager; keep it open. See the
[official installation instructions](https://bernhard-42.github.io/ocp_viewer_docs/viewers/ocp_vscode/installation/).

Then, in the VS Code integrated terminal (with the virtual environment active):

```sh
python cad/preview.py --part base --watch
```

The model appears in the viewer next to the code. Save any Python file in
`cad/` to refresh it. Each update builds the real CAD solids in a fresh process,
so edits to imported modules are picked up; no STEP, STL or 3MF files are written.
Errors appear in the terminal and the watcher keeps running. Ctrl+C stops it.
Reconstruction takes time, especially the detailed engraving; use a plain lid or
a single part while working on mechanical dimensions.

Other useful views (add `--watch` to any command):

```sh
python cad/preview.py --part fit --dice
python cad/preview.py --part base --dice
python cad/preview.py --part lid
python cad/preview.py --part open --plain
python cad/preview.py --part closed
python cad/preview.py --part base --magnets 3
```

When more than one viewer is running, add `--port PORT` with the port shown
in the VS Code OCP status bar. The preview does not replace the build and
validation steps when you're ready to export print files. See the setup above
for the full requirements.

## Modify the design

Edit [parameters.py](parameters.py) and rerun the build. All units are mm.

| Change | Parameters |
|---|---|
| Exterior size | `length`, `width`, `half_height`, `corner` |
| Dice sizes and spacing | `dice_heights`, `dice_centres` |
| Pocket lateral clearance / lid headroom | `seat_clearance`, `headroom` |
| Mouth chamfer | `mouth_flare`, `flare_height` |
| Alignment lip | `lip_height`, `lip_inset`, `alignment_clearance`, `lip_tip_bevel` |
| Thumb access | `grip_depth`, `grip_half_width`, `grip_break_width` |
| Magnet cavity | `magnet_length`, `magnet_thickness`, `magnet_clearance`, `magnet_x`, `magnet_y` |
| Lid art | `engraving_depth`, `engraving_scale` and [artwork.py](artwork.py) |
| Fit gauge | `test_margin`, `test_taper_height`, `test_bridge_height`, `test_bridge_width`, `test_ranges` |

The listed dice measurements are the height of each die in its chosen resting
orientation, not necessarily the maximum point-to-point measurement. The seven
pockets and both gauges derive from the **same** die solids, so changes to a die
height or headroom automatically change both the box and test. For larger
changes to overall size, adjust the cavity length/width, magnet centres, dice
centres and test ranges together. The original external bevel profile is
defined by several symmetric ruled sections in [model.py](model.py).

You can also use the code directly from the repo root:
```sh
PYTHONPATH=cad python - <<'PY'
from dataclasses import replace
from parameters import Dimensions
from build import build
from pathlib import Path
p = replace(Dimensions(), headroom=0.8, seat_clearance=0.6)
build(p, output=Path("cad/custom"))
PY
```
For that example use a separate output directory to avoid overwriting the
reference exports. Run the default regression test on the default dimensions,
not on the modified model. For custom dimensions run the native checks in
`build()` and check the slicer preview. The provided Bambu package labels
assume 10 x 3/4 x 2 mm magnets; the pause heights are recalculated from the
cavity ceiling and must align to 0.2 mm layers.

## Model architecture

- `geometry.py`: convex polyhedra as merged planar CAD faces, and ruled lofts.
- `dice.py`: D4, D6, D8, D10/percentile, D12 and D20 solids; swept seats,
  point/ridge relief for the inverted D4, and an 0.8 mm mouth flare.
- `model.py`: outer shell, male locator boss and female outer lip, grip,
  concealed magnet seats, engraving and ultralight gauge.
- `artwork.py`: procedural Copper Crown contours from the prior V16 artwork.
  Cut into the lid by 0.6 mm by default.
- `fit_test.py`: generates individual fit-test solids, D4 comparison and plate layout.
- `fit_package.py`: packs seven independent models into the A1 mini project.
- `build.py`: exports the separate solids and assembled 4 mm magnet version.

## Differences from the earlier mesh model

The case is rebuilt from symmetric, measured section profiles, replacing the
small asymmetries and surface triangulation of the original outer mesh. The
interior lid roof is now a flat CAD plane at the original 4.4 mm print-height
datum; the inherited shallow interior dice motifs are omitted. The visible
engraved Copper Crown is retained from its original procedural contours.
These are not bit-for-bit copies of the old STL surfaces, and the CAD edition
has not yet been physically printed.

The two new ultralight gauges have 17.658 cm³ combined solid volume versus
17.661 cm³ in the earlier version. The location and clearance of the nominal
dice and the 0.6 mm headroom target remain the same. Native solid validity,
intersection, side-travel clearance, magnet cavity and print-plate checks
passed. Use the fit gauge before printing the full box.

The original model is Nollva's Cool D&D Dice-Set Container (Beginner Friendly),
[MakerWorld 980387](https://makerworld.com/en/models/980387), CC BY 4.0.
The earlier edition's dice icons were by Lonnie Tapscott, CC BY 3.0.
