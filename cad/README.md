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
# Optional, with Blender installed:
blender -b --python cad/render.py
```

[Download the native STEP solids](exports/Lorean_V16_CAD_STEP.tar.xz) (compressed archive). The build writes STEP and STL outputs to `cad/exports/`; the packaging step
writes the three Bambu Studio projects to `projects/`. The native STEP archive includes both magnet sizes, both fit gauges and an assembled 4 mm version. A fresh build also creates a standard ZIP for local use. The original 3MF is
used only as a Bambu printer/settings and package-format template; its mesh
payloads are replaced completely. No original mesh is needed to build STEP or
STL outputs. Default parameters are for the A1 mini and the two existing magnet
sizes. The verification step compares the outputs against the legacy V16
reference, so it is intentionally a regression test of the **default** values.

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
