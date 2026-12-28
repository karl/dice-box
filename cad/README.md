# Current parametric dice box

The current model (V24) has exactly three design choices, defined at the
top of `parameters.py`. The dimensions and pocket adjustments are shared.

| Option | Values | Default |
| --- | --- | --- |
| D4 orientation | `point-down`, `flat-base` | `point-down` |
| Outside pattern | `none`, `hexagons` | `hexagons` |
| Top | `none`, `hexagons`, `lorean` | `lorean` |

Both rectangular magnet widths (3 mm and 4 mm) are generated automatically.
They are print hardware presets, not additional design choices.

## Build

Python 3.12 recommended. From the root of the repository:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r cad/requirements.txt
python cad/build.py
python cad/build.py --d4 flat-base --outside hexagons --top hexagons
python cad/build.py --d4 point-down --outside none --top none
```

Build writes STL parts in `cad/exports/v24/` and two 3MF projects in
`projects/`, with unique filenames for the chosen options. The mechanical
solids are generated using build123d; for fast print exports the faceted
recessed texture is applied to the tessellated solids using manifold3d.
The native B-rep functions remain available for CAD editing and preview.
No previous version geometry is required by the build script. All smooth
variants were regenerated from current source, including the native Lorean
engraving. The initial eight textured projects were built using matching V22
smooth mechanical meshes where geometry was unchanged. All 12 design
combinations are now prebuilt for both magnet widths (24 projects). No new
full-box STEP archive is provided; the D4 fit test includes native STEP.

## Fit test

```sh
python cad/fit_test.py --d4 flat-base --only-d4
python cad/verify_fit_test.py --d4 flat-base --only-d4
```

Omit `--only-d4` to generate the six independent holders, or select
`--d4 point-down` to generate the original D4 orientation.
The flat-base D4 uses a flat floor and a triangular withdrawal pocket,
with 0.4 mm nominal XY clearance. Its nominal top is 22.0 mm above the
test bed and 0.6 mm below the assembled lid roof. It does not inherit
the point-down D4's measured 1.9 mm seating correction. Real dice differ
from the mathematical reference, so test before printing the complete box.

## Live preview

Install VS Code's OCP CAD Viewer extension and start it, then:

```sh
python -m pip install -r cad/requirements-preview.txt
python cad/preview.py --part open --dice --watch
python cad/preview.py --part d4-fit --d4 flat-base --dice --watch
python cad/preview.py --part lid --outside none --top none --watch
```

All three design options work in the viewer. Use the smooth options when
editing the mechanical dimensions for faster refreshes; native texture
booleans can take several minutes. Viewing options such as part, dice and
watch do not change the exported design.

## Checks and previews

```sh
python cad/verify.py
python cad/verify.py --d4 flat-base --top hexagons
python cad/verify_matrix.py  # all 24 prebuilt projects
blender -b --python cad/render_v24.py
blender -b --python cad/render_v24_smooth.py
```

The verifier compares protected regions to archived V22 and print settings
to V23. These are digital tests, not a physical print or sliced-toolpath
test. Inspect the 0.2 mm layers in Bambu Studio, especially magnet pauses
at 15.8 mm (base) and 13.0 mm (lid).

Older revisions and their original source can be retrieved by checking out
their respective Git commits. The active generator has no legacy switches.
