# Lorean V23 – compact honeycomb parametric build123d edition


## Continuous outer texture (V23)

The default V23 design follows the V22 mechanical dimensions exactly.
`texture.py` creates a periodic hex lattice in developed perimeter and
assembled Z coordinates. It maps the sloping groove facets onto the ruled
octagon profiles, mirrors the lid into print orientation, sews a solid
texture envelope, and intersects it with the base and lid B-rep solids.
The true grooves extend over the long walls, ends and chamfers, without
touching the top engraving or mating interfaces. The thin rim has a 0.9 mm
depth fade, the bed edges 0.7 mm. Hexagons are 5.481 mm across flats at the
seam with 1.1 mm wide, 0.45 mm maximum-depth slopes.
Use `honeycomb=False` for faster previews while adjusting mechanics.
Build full V23 using `python cad/build.py` (do not reuse the V21 lid);
then `python cad/package.py` and `python cad/verify_v23.py`.
The native STEP archive uses XZ compression because the facets are numerous.
The 0.20 mm layer pauses and fit geometry remain unchanged. Both magnet
sizes passed digital checks; physical print and slice preview remain to do.

V22 shifts the D4 pocket 1 mm toward the left end, increasing the D4/D6
gap to 2.98 mm while keeping the existing compact boundaries and lid.
All other geometry is unchanged.

V21 reduces the exterior to 180 × 33 × 29.6 mm (34.1% smaller closed
bounding volume than V20). The calibrated seats are rigidly translated
along X and down 1.6 mm, preserving their shape and depth relative to the
rim. Both end dice have 11.1 mm projected clearance. The alignment lip,
centred seam and four magnets per half remain; magnet centres move inward.
The lid roof is 2.8 mm and the 0.6 mm engraving is scaled to 80%.
The updated pause markers are 15.8 mm base and 13.0 mm lid.
The compact parts still need physical validation.

The fit calibration incorporates the first and second physical test feedback.
V18 aligns each pointed pocket towards the D4 end, with its symmetry axis
on the long centreline. The D6 is kept square. The V17 dimensions and Z
seat corrections are unchanged; only XY rotations and recentring are applied.
V19 flips the D20 180 degrees around its vertical axis; V20 retains that
orientation and raises the D10/percentile 0.5 mm and the D20 1.0 mm based on
the second physical test. The signed `seat_drops` are relative to the die-top
reference; negative values raise a seat. Set `flip_d20=False` to restore
the V18 direction.
The model constructs native OpenCascade solids; the previous V16, V17, V18 and V19 settings,
sources and print projects remain available.

## Install and rebuild

Python 3.12 recommended. From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r cad/requirements.txt
python cad/build.py
python cad/package.py
python cad/verify_fit_test.py
python cad/verify_v23.py
# Optional, with Blender installed:
blender -b --python cad/render_v23.py
```

The V23 exports are in `cad/exports/v23/`; packaging writes two full-case
magnet variants and a six-holder fit test. The V22 archive contains updated
bases; use the unchanged V21 native STEP archive for the lids. Use
`--legacy-v22 --reuse-v21-lid` only for the unchanged compact lid, otherwise regenerate
it from source. Earlier versions remain available:
`--legacy-v16`, `--legacy-v17`, `--legacy-v18`, `--legacy-v19` and
`--legacy-v20`, `--legacy-v21` and `--legacy-v22` reproduce archived dimensions. For V17–V20 use
`--reuse-v16-lid` when building the unchanged full-size lid.
Run the matching historical regression script against the corresponding
archived files.

## Latest fit test (V23; identical V22 contact geometry)

[Print project](../projects/Lorean_V23_CAD_Fit.3mf) •
[Individual STEP files](exports/v23/fit-separate/Lorean_V23_Fit_STEP.zip)

Six independent solids, rotated to match the full case: plain point-down D4, D6, D8, shared D10/percentile,
D12 and D20. The width reductions are 0, 1.8, 1.5, 1.5, 1.5, 0.5 and
0.5 mm in the maximum nominal horizontal span, with proportional scaling
to preserve die facet angles. D4 is lowered 1.9 mm from the original nominal
height based on the first physical measurement. V20 raised D10 and its
matching percentile seat by 0.5 mm and D20 by 1.0 mm from V19 (the updated
D20 drop is 0.1 mm). These corrections apply to the full case and gauges.

The V21 gauges share a 4.2 mm case-coordinate floor datum (1.6 mm lower than V20), making the target
actual top height 22 mm and common holder rim height 11.8 mm. The virtual
reference D4/D20 sit lower by the corrections, since the modeled dice do
not account for all of the real-die deviations. The D10/percentile reference tops are now 22.5 mm on the test, though
the real-dice target remains 22.0 mm. Real-world seating still needs
confirmation; the reference D10/percentile now have nominal 0.1 mm clearance
under the lid.

```sh
python cad/fit_test.py
python cad/verify_fit_test.py
python cad/preview.py --part fit --watch
```

The orientation is controlled by `points_towards_d4` and `flip_d20` in parameters.py.
The test holders use independent bounds so the rotation cannot open the D20
side wall. The native and packaged base symmetry checks include the actual
mesh mouth loops, pocket separation, rigid die geometry, lid fit and pauses.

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
| Dice sizes and spacing | `dice_heights`, `dice_centres`, `width_reductions` |
| Pocket orientation | `points_towards_d4`, `flip_d20` |
| Measured seating calibration | `seat_drops`, `plain_d4` |
| Common test height | `fit_target_height` |
| Pocket lateral clearance / lid headroom | `seat_clearance`, `headroom` |
| Mouth chamfer | `mouth_flare`, `flare_height` |
| Alignment lip | `lip_height`, `lip_inset`, `alignment_clearance`, `lip_tip_bevel` |
| Thumb access | `grip_depth`, `grip_half_width`, `grip_break_width` |
| Magnet cavity | `magnet_length`, `magnet_thickness`, `magnet_clearance`, `magnet_x`, `magnet_y` |
| Lid art | `engraving_depth`, `engraving_scale` and [artwork.py](artwork.py) |
| Fit gauge | `test_margin`, `test_taper_height`, `test_bridge_height`, `test_bridge_width`, `test_ranges` |

The listed dice measurements are the height of each die in its chosen resting
orientation, not necessarily the maximum point-to-point measurement. The seven
pockets and separate gauges derive from the **same** die solids, so changes to a die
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
  optional legacy point/ridge relief for the inverted D4, and an 0.8 mm mouth flare.
- `model.py`: outer shell, male locator boss and female outer lip, grip,
  concealed magnet seats, engraving and ultralight gauge.
- `artwork.py`: procedural Copper Crown contours from the prior V16 artwork.
  Cut into the lid by 0.6 mm by default.
- `fit_test.py`: generates individual fit-test solids and plate layout, including the archived V16 D4 comparison.
- `fit_package.py`: packs independent models into the A1 mini project.
- `build.py`: exports the separate solids and assembled 4 mm magnet version.

## Differences from the earlier mesh model

The case is rebuilt from symmetric, measured section profiles, replacing the
small asymmetries and surface triangulation of the original outer mesh. The
interior lid roof is now a flat CAD plane at the original 4.4 mm print-height
datum; the inherited shallow interior dice motifs are omitted. The visible
engraved Copper Crown is retained from its original procedural contours.
These are not bit-for-bit copies of the old STL surfaces, and the CAD edition
has not yet been physically printed.

The two archived V16 ultralight gauges have 17.658 cm³ combined solid volume versus
17.661 cm³ in the earlier version. The location and clearance of the nominal
dice and the 0.6 mm headroom target remain the same. Native solid validity,
intersection, side-travel clearance, magnet cavity and print-plate checks
passed. Use the fit gauge before printing the full box.

The original model is Nollva's Cool D&D Dice-Set Container (Beginner Friendly),
[MakerWorld 980387](https://makerworld.com/en/models/980387), CC BY 4.0.
The earlier edition's dice icons were by Lonnie Tapscott, CC BY 3.0.

