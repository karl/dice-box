# Current parametric dice box

The current model (V33, approved tapered profile plus raised D4/D20 seats, default RegularHex larger cells) has five design choices, defined at the
top of `parameters.py`. The dimensions and pocket adjustments are shared.

| Option | Values | Default |
| --- | --- | --- |
| D4 orientation | `point-down`, `flat-base` (sloped flat face) | `flat-base` |
| Outside pattern | `none`, `hexagons` | `hexagons` |
| Top | `none`, `hexagons`, `lorean` | `hexagons` |
| Hexagon size | `standard` (4 mm), `large` (6 mm), `regular` (5.4 mm refined) | `regular` |
| Lid interior | `none`, `wireframe`, `wireframe-original`, `heritage`, `face-numbers`, `carved`, `hex-seals`, `dice-motifs`, `celtic`, `topography` | `wireframe` for RegularHex, `none` for historical sizes |

Both rectangular magnet widths (3 mm and 4 mm) are generated automatically.
They are print hardware presets, not additional design choices.

## V33 refined larger honeycomb (RegularHex, default)

`RegularHexDimensions` keeps the 1.2 mm groove and six end columns but
changes the long wall to 33 columns. The 5.423 mm pitch is about one
third larger than the standard size, and 9% smaller than LargeHex.
The base uses the natural developed metric and allows the outer row
to crop at the underside. The lid distributes the remaining 0.213 mm
phase correction over its straight wall, retaining the natural bevel and
seam metric. A half-pitch change in the regular roof lattice handles the
odd long column count. The diagonal roof bevel is recalculated using the
original tapered-developed-height equation. Across the side/end profile
segments, vertical scale deviation is less than 4% (formerly up to 79.3%
stretch). Some horizontal compression and corner miter distortion are
still inherent in the varying circumference on the bevel.

```sh
python cad/build.py                   # RegularHex + refined wireframe by default
python cad/verify.py                  # check the two default plain-grip projects
python cad/grip_engraving.py           # RegularHex + refined wireframe + MedievalSharp
python cad/verify_grip_fonts.py        # check the two default personalised projects
blender -b -t 6 -P cad/render_regular_hex.py
python cad/regular_hex_comparison.py
```

`DEFAULT_HEX_SIZE = "regular"` selects `RegularHexDimensions` for
explicit `Dimensions()` calls, default CLI builds/previews and packaging.
The suffix `_RegularHex` preserves all previous projects. As before,
`--all-fonts` can generate the other font styles; the tested ready-to-print
variants are the standard sloped flat-base D4 hex/hex box, plain or
MedievalSharp engraving for both magnet widths. The other original
combinations remain available in the standard-size matrix.

```sh
python cad/build_matrix.py                   # generate historical blank-interior RegularHex matrix
python cad/verify_matrix.py                  # verify blank-interior matrix
python cad/verify_matrix.py --hex-size standard  # verify historical prebuilt matrix
python cad/grip_engraving.py --all-fonts      # generate all five default-size fonts
python cad/verify_grip_fonts.py --all-fonts  # verify those generated projects
```

## Selected interior: B — refined wireframe

The default is now the large unlabelled wireframe from the dice motif
study, with only the D12 angle updated. The new orthographic view has
one face-on pentagon and five equally projected neighbouring faces.
The previous smallest visible face had 1.47% of its true projected
area; the minimum is now 44.72%. The six other icons, the 0.4 mm
engraving depth and the unpatterned base remain unchanged.

```sh
python cad/default_wireframe.py       # build selected projects from checked blank STL/3MFs
python cad/build.py --lid-interior none
python cad/build.py --lid-interior wireframe-original
python cad/build.py --lid-interior heritage
blender -b -t 8 -P cad/render_refined_wireframe.py
python cad/refined_wireframe_comparison.py
```

The `_DiceWireframeRefined` suffix distinguishes the new projects
and lids from the originals. The historical study generators require
the matching blank-interior personalised meshes and 3MFs. Use
`--lid-interior none` for those when rebuilding them. For a complete
patterned matrix, supply the same explicit `--lid-interior wireframe`
to both matrix commands. The new 3MFs are unsliced and digitally
checked for roof backing, clearances, plate placement and the original
magnet pauses; physical print quality is not yet verified.

## Optional V33 lid interior study

The three named interior patterns operate on the already generated
Karl / MedievalSharp RegularHex lids. The original blank interior and
the base meshes are retained. Both magnetic hardware sizes are packaged
as separate projects for each pattern, with the same plate orientation
and insertion pauses. The historical study is a separate explicit build step; these three
patterns are also available through the shared lid-interior option.

```sh
python cad/interior_patterns.py
python cad/interior_patterns.py --verify-only
python cad/interior_patterns.py --pattern CelticKnotwork
blender -b -t 6 -P cad/render_interior_patterns.py
python cad/interior_comparison.py
python -m unittest discover -s cad -p 'test_*.py'
```

Requires the existing blank-interior personalised projects and their matching
STLs plus Shapely, contourpy, Pillow, and the usual CAD dependencies.
The generator verifies safe engraving extent, solid backing, unchanged
base and print settings, manifold lid volume, assembled/lifted clearance,
plate placement, archive integrity and both magnet pause heights.
The 0.4 mm engraving is entirely subtractive; there is no reduction in
the dice cavity clearance. Physical print quality is not yet verified.
Outputs: `cad/exports/v33/interior-study/<Pattern>/Lid{3,4}.stl`,
matching `projects/DiceBox_V33_GripKarlMedieval_RegularHex_<Pattern>_10x*x2.3mf`.

## Select individual wireframe die orientations

The lightweight orientation study plots the same canonical vertices and
visible-edge projections used by the V33 lid engravings, with all-current A
and alternatives B/C. The per-die selection is a seven-letter code in
D4/D6/D8/D10/D100/D12/D20 order. Recommended: `BBCBBAB`.
`combined_wireframe(selection)` converts a choice to the existing
CAD stroke, clean-up and safe-area pipeline when full CAD dependencies
are available. No default or print project is changed by generating this
study. Render and test with NumPy, SciPy and Matplotlib:

~~~sh
python cad/wireframe_orientation_study.py
python -m unittest discover -s cad -p 'test_wireframe_orientation_study.py'
~~~

## Five additional V33 dice-motif lid styles

The independent study reuses the checked interior-lid engraving and
3MF packaging pipeline. The original blank base/lid pair and all
previous options remain untouched. Source for the Heritage style is the
tracked original Hingeless Dice Box STL, including the attributed
Lonnie Tapscott / Noun Project dice icons, CC BY 3.0; the original box
is attributed to Nollva, CC BY 4.0 (see root README Credits). The
inherited artwork is sliced at Z=3.8 mm in the original lid, signed
nested outlines are preserved, and the selected icons are individually
rescaled, thickened and repositioned. Other styles are new parametric
geometry.

```sh
python cad/dice_motif_study.py
python cad/dice_motif_study.py --verify-only
python cad/dice_motif_study.py --pattern DiceHeritage
blender -b -t 8 -P cad/render_dice_motif_study.py
python cad/dice_motif_comparison.py
python cad/dice_motif_diagram.py
python -m unittest discover -s cad -p 'test_*.py'
```

The output directory is `cad/exports/v33/dice-motif-study/<Pattern>/Lid{3,4}.stl`
with matching projects
`projects/DiceBox_V33_GripKarlMedieval_RegularHex_<Pattern>_10x*x2.3mf`.
The same subtractive, solid-backing, manifold, collision, plate and
pause checks as the initial lid-interior study apply. The refined B
variant above is selected by default; the base remains plain.

## Optional V33 base interior study

Three separately generated base patterns use the previously verified
Karl / MedievalSharp RegularHex base and lid meshes for both magnet
sizes. They do not change the default geometry or exterior options.

```sh
python cad/base_patterns.py
python cad/base_patterns.py --verify-only
python cad/base_patterns.py --pattern BaseCeltic
blender -b -t 8 -P cad/render_base_patterns.py
python cad/base_pattern_comparison.py
python -m unittest discover -s cad -p 'test_*.py'
```

The safe planar mask is generated from the actual base mesh at its
16 mm upper surface, with a 0.8 mm pocket margin and the intersection
of protected lower slices back to 14.2 mm. Its rectangular envelope
stays 1 mm inside the long dimension and 0.7 mm inside the narrow
dimension of the lid's central free cavity. It excludes the mating
perimeter, grip lip, and the entire magnet-cover end zones. The
engraving floor is 15.6 mm, leaving at least 1.4 mm backing throughout
the selected regions. Geometry verification confirms unchanged end
regions, subtractive-only volume, assembled and lifted clearance,
manifold meshes, plate placement, identical lid and print settings,
and identical magnet pause data. Both magnet widths use the same XY
design. Outputs are `cad/exports/v33/base-interior-study/<Pattern>/Base{3,4}.stl`,
with corresponding `projects/DiceBox_V33_GripKarlMedieval_RegularHex_<Pattern>_10x*x2.3mf`.
No physical print result is claimed.

## V33 large-cell option

`LargeHexDimensions` extends the current V33 configuration (no new
mechanical revision). It uses 30 long and six end columns instead of
44 and eight, a 1.2 mm groove instead of 0.8 mm, and a tapered 0.47085 mm
roof diagonal corner. The 1.75 mm vertical edge bevel and internal geometry
are retained. The even column counts preserve the four-fold phase and
corner centring; nominal scale is 1.5×, actual long-side / roof pitch scale
44/30 and end pitch scale 8/6. Files have a `_LargeHex` suffix, so previously
generated standard-size files are not replaced.

```sh
python cad/build.py --hex-size large
python cad/verify.py --hex-size large
python cad/grip_engraving.py --hex-size large    # default MedievalSharp
python cad/verify_grip_fonts.py --hex-size large --font Medieval
# To generate every personalised font at the larger size:
python cad/grip_engraving.py --hex-size large --all-fonts
python cad/verify_grip_fonts.py --hex-size large --all-fonts
# Matched-scale CAD previews:
blender -b -t 6 -P cad/render_large_hex.py
python cad/large_hex_comparison.py
```

The four ready-to-print LargeHex projects use the sloped flat-base D4,
hexagons on the lid and walls, and either the default Karl engraving or
no engraving. The general build/verify CLI also accepts the other existing
D4, outside-pattern and top choices with the larger size. This variant's
four projects were checked using both magnet presets; actual print
definition and dice headroom remain to be checked on hardware.

## V33 physical seat-height feedback

The original `StandardHexDimensions` extends `V32Dimensions`, overriding only the
D4 flat-base drop and the D4/D20 signed seat drops by −1 mm. The point-down
D4 and level control share the height change; all previous profiles remain
available. The inclined D4 contact plane is translated vertically, not
flattened or rescaled. Exact +1 mm translation and unchanged XY and other
dice are unit tested.

```sh
python cad/build_v33.py
python cad/verify_matrix.py --hex-size standard
python cad/verify_v33_feedback.py
python cad/d4_fit_revision.py
python -m unittest discover -s cad -p 'test_*.py'
```

The archived faster V33 build reconstructs all original 4 mm bases from
the native CAD and copies the unchanged V32 lid meshes;
`build_matrix.py --hex-size standard` remains a complete CAD rebuild of
that historical matrix.
All 24 print projects have unchanged magnet profiles and pause heights.
The current die-fit script also emits the two-holder D4/D20 3MF and STEP
archive. The top-height feedback is deliberately separated from nominal
pocket-sizing geometry: V33 digitally checks full nominal solids against
base and insertion clearance, and conservative 1 mm top-truncated envelopes
against the lid based on the measured low seating. The uncorrected nominal
flat D4 and D20 intersect the lid; only real-dice measurements/printing can
confirm headroom.

## V33 centred grip — MedievalSharp default and all five options

```sh
python cad/grip_engraving.py --text Karl  # MedievalSharp default
python cad/grip_engraving.py --all-fonts   # full projects, both magnet widths
python cad/verify_grip_fonts.py --all-fonts
python cad/grip_engraving.py --all-font-previews
blender -b -t 6 -P cad/render_grip_engraving.py
python cad/grip_font_comparison.py
```

The default optional engraving is centred at the middle of the recessed
flat face, not optically shifted as it was in V32. Each typeface is normalized
to a maximum 9.4 mm height and 38 mm width. The four fantasy fonts are included in `cad/fonts` with their original OFL
licenses. The default is `Medieval` (MedievalSharp), set by
`DEFAULT_GRIP_FONT` in `parameters.py`. `--font Serif|Almendra|Uncial|Medieval|Pirata`
generates both printable projects for the selected typeface at the
default RegularHex size. All five styles have prebuilt standard-size
projects; use `--all-fonts` to generate the other RegularHex fonts. The unlettered mechanical CAD options
remain independent of the optional engraver. `--preview-only` generates cropped actual-model
preview meshes instead. Alternative font outlines use a slight stroke
expansion, with full backing checks and the same depth and fit tests.
The V32 centred-grip predecessor and the V33 Serif projects are preserved
in their original files. The render script defaults to the chosen font for
full-box views; use `GRIP_FONT=Serif` or another font option to select a
different full box, and `GRIP_OVERVIEW_ONLY=1` to omit the comparison renders.
For the older standard-size font renders, use `GRIP_HEX_SIZE=standard`
with both the render and comparison scripts. The default render suffix is
`_RegularHex`, so the old previews are not overwritten.

## Optional V32 split-grip engraving study

After generating the default V32 meshes, install the optional lettering
dependency Matplotlib and run:

```sh
python cad/grip_engraving.py --text Karl
blender -b -t 6 -P cad/render_grip_engraving.py
```

The historical V32 generator used DejaVu Serif Bold (included with Matplotlib), made a
single filled text outline in the X/Z plane, scales it to at most 38 × 9.4 mm,
then cuts the closed assembly from the recessed front face to a depth of
0.4 mm. It rotates the lid back to print orientation and writes both magnet
presets to `cad/exports/v32/grip-study/Karl/` and `projects/`. No change
to the default CAD options or previously generated prints is required.

The common 3MF packager checks each part is watertight, has exactly four
enclosed magnet cavities, fits on the A1 mini plate and retains the original
pause schedule. The engraving script verifies both halves contain the word,
the exposed text remains backed by at least 1.0 mm of the original walls,
removed volume is consistent with the engraving depth, and the closed and
opening assemblies remain collision-free. The render script is for the
Karl study only; other names can be generated by changing `--text`.

## V32 quick magnet test

After generating the default V32 3MFs and meshes, run:

```sh
python cad/magnet_fit_test.py
python cad/magnet_fit_test.py --verify-only
blender -b -t 6 -P cad/render_magnet_fit_test.py
```

The fixture intersects one real magnet corner from each default V32 half,
trimming away unnecessary height and the other three magnet positions.
Both cavity ceilings are positioned at 3.8 mm in print coordinates, so a
single 4.0 mm pause serves both pieces on a single A1 mini plate. The specimen
retains the exact 0.4/0.6 mm covers, magnet clearance, register and external
seam from the full box. Geometry and packaging checks verify the one closed
pocket per specimen, local mating clearance, 1.2 mm nominal ceiling-to-ceiling
gap, profile parity, placement and pause marker, for each magnet width.
The two print projects and four STLs are additional files; the default full
case and its fit projects are unchanged.

## Experimental corner distortion study (V31)

Reproduce three V31 fine-pattern prototypes based on V30 B:

```sh
python cad/corner_refine_study.py
python cad/corner_refine_study.py --variant TaperedFine
python cad/corner_refine_study.py --verify-only
blender -b -t 6 -P cad/render_corner_refine.py
python cad/corner_refine_comparison.py
python -m unittest discover -s cad -p 'test_*.py'
```

`CornerRefine` inherits the V30 parameters. BalancedFine releases
the roof diagonal midpoint (not the vertical corner station) and
makes the roof chamfer 2.0 mm. TaperedFine and LockedFine set roof
pitch exactly equal to the physical long-wall pitch and use the
mirrored quarter-pitch crossing at the end of the regular roof.
TaperedFine reduces the top diagonal chamfer to 0.946 mm so
the diagonal bevel and long bevel have the same developed height.
LockedFine uses a small four-corner tapering texture-depth mask
on the roof and lid side envelope (not an added solid), leaving
continuous, watertight outer material with no hidden voids.
The base, internal register, sloped D4, seam, and magnets are
unchanged. `verify_bevel.py` checks the straight edges outside
the intentional cap; it reports and checks the near-miter grooves
on the two continuous prototypes. V32 uses the TaperedFine profile
as its production default.

## Experimental equal lid bevel study (V30)

Run `python cad/narrow_study.py` to create both A and B prototypes,
or specify `--variant StandardEqual` or `--variant FineEqual`.
`--verify-only` checks the saved projects and STLs. To regenerate
the matched render comparisons:

```sh
blender -b -t 6 -P cad/render_narrow_study.py
python cad/narrow_comparison.py
python -m unittest discover -s cad -p 'test_*.py'
```

`NarrowBevelStudy` retains the V29 wall lattice and V28 sloped D4.
Only the lid outer profile and its local texture mapping change:
a continuous planar 45-degree bevel with X inset, Y inset and Z rise
equal to the vertical corner bevel. The regular roof grid's row
offset from the new boundary is compensated in the wall lattice's
developed height; that compensation is distributed between the
bevel shoulder and Z=10.8, with the seam-side metric unchanged.
The bevel itself uses its true developed length. The long-edge
groove alignment limit stays 0.06 mm, with a 0.15 mm allowance
only for crossings within 0.8 mm of the three-face corner miter.
The base geometry is unchanged from the corresponding V29 study.
These were isolated from the V28 standard CLI defaults at the time.

## Experimental bevel-centred study (V29)

The confirmed default D4 is the sloped flat-face seat from V28. The
V29 study changes the exterior only, and is isolated behind
`BevelStudy` in `bevel_layout.py`. This was isolated from the production V28 build at the time. Reproduce the alternatives from the repository
root, using the same Python dependencies as the regular build:

```sh
python cad/bevel_study.py
python cad/bevel_study.py --variant AlignedStandard  # one alternative
python cad/bevel_study.py --verify-only
python -m unittest discover -s cad -p 'test_*.py'
blender -b -t 6 -P cad/render_bevel_study.py
python cad/bevel_comparison.py
```

The study exports STL parts under `cad/exports/bevel-study/` and two
3MFs per alternative under `projects/`. The virtual wall lattice assigns
integer column stations to the midpoint of each diagonal corner bevel
and keeps natural developed distance between them. AlignedStandard and
AlignedFine use regular roof lattices with pitch derived from the length,
and select the roof width inset from the resulting regular row spacing.
The wall-to-roof coordinate remapping is confined to the upper bevel.
The Framed alternative deliberately terminates the wall texture before
the smooth upper bevel and uses a separately clipped regular roof grid.
The original mating seam is preserved with study-specific 0.12 mm extra
end clearance. `verify_bevel.py` checks corner centring and the groove
alignment on the four straight roof edges. `verify.py` checks the
finished assembly, fit and 3MF metadata for both magnet presets.

## Experimental square-corner study (V27)

V28 retained the 2.5 mm chamfers. Run `python cad/square_study.py` to reproduce the
isolated square-corner full-hexagonal prototype, or add `--verify-only` to
validate its prebuilt 3MFs and STLs. Run
`blender -b -t 6 -P cad/render_square_study.py` for the study previews.

The 78-column wall lattice allocates 33 columns to each long face and six
to each end, without any diagonal chamfer face. Exact corner phase and the
roof's boundary-seeded Voronoi lattice are isolated behind `corner == 0`;
the then-current default and CLI were unchanged. The roof transition has
non-regular cells near the ends; the bevel remains. All 78 roof edge
crossings are checked by `verify_square.py`, and `verify.py` checks the
finished assembly, inserts, magnets, seam and print project. Additional
clearance at the sharp corners is tapered while the straight end centre
keeps the nominal clearance. The study uses the existing calibrated
level flat-base D4 from V26 and both magnet hardware presets.

## Build

Python 3.12 recommended. From the root of the repository:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r cad/requirements.txt
python cad/build.py
python cad/build.py --top lorean
python cad/build.py --d4 point-down --outside none --top none
python cad/build_matrix.py  # rebuild all 24 full-case projects for the default size
```

Build writes STL parts in `cad/exports/v32/` and two 3MF projects in
`projects/`, with unique filenames for the chosen options. The mechanical
solids are generated using build123d; for fast print exports the faceted
recessed texture is applied to the tessellated solids using manifold3d.
Mechanical geometry is created as native build123d solids. Both the print
exports and textured preview use the same manifold3d mesh pipeline, including
the exterior seam and top groove phase. The 1.75 mm vertical chamfer tapered to 0.946 mm at the roof,
regular hexagonal lid, and sloped flat-face D4 are the defaults. The internal register, all
other calibrated seats and point-down D4 remain unchanged. Current source regenerates the
geometry without loading old meshes. All 12 configurations
have 3MFs for both magnet widths. The D4 fit test continues to include native
STEP. No new full-box STEP archive is provided.

For hexagon sides, a zigzag seam transfers a narrow outer strip between the
base and lid. Its central 0.18 mm fit clearance opens to 0.30 mm at the ends
and is hidden within the grooves; the
internal lip, scoop, and magnets are untouched. Both halves use the same
perimeter lattice with the seam midway between rows. When top and sides
are both hexagonal, the roof pitch equals the actual long-wall pitch,
and the end bevel inset uses the mirrored quarter-pitch crossing. The
regular planar roof does not stretch; some distortion remains local to
the three-face junction. The smooth-wall/hex-roof option uses a 1.15 mm
outline inset so its regular lid pattern need not cross onto plain walls.

## Fit test

```sh
python cad/fit_test.py --only-d4
python cad/verify_fit_test.py --only-d4
python cad/d4_fit_revision.py  # all four fit projects, including enlarged level control
```

Omit `--only-d4` to generate the six independent holders, or select
`--d4 point-down` to generate the original D4 orientation.
The default flat-base D4 uses a 19.471° tilted planar floor, leaving the
D6-facing face exactly vertical. Its triangular withdrawal pocket now
uses 0.65 mm nominal XY clearance (+0.25 mm per side after the physical
fit feedback). Its nominal top is 22.0 mm above the test bed and 0.6 mm
below the assembled lid roof. It does not inherit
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
editing mechanical dimensions for faster refreshes. Textured previews use
the same triangulated geometry as print exports; native mechanical solids
remain editable through the model functions. Viewing options such as part, dice and
watch do not change the exported design.

## Checks and previews

```sh
python cad/verify.py
python cad/verify.py --d4 flat-base --top hexagons
python cad/verify_matrix.py --hex-size standard  # all 24 historical prebuilt projects
python -m unittest discover -s cad -p "test_*.py"
blender -b --python cad/render_v32.py
```

The verifier compares protected internal regions to archived V22 and print settings
to V23, including actual assembled clearance and vertical removal. It also
checks the groove-following seam on both long sides and both ends,
the revised flat-base D4 pocket against its generated seat tool (the
other cavities are protected against prior references) and the top/side groove
phase on all four straight roof edges (0.010 mm maximum measured shift
along the long sides and 0.005 mm along the ends in the default). These are digital tests, not a physical print or sliced-toolpath
test. Inspect the 0.2 mm layers in Bambu Studio, especially magnet pauses
at 15.8 mm (base) and 13.0 mm (lid).

Older revisions and their original source can be retrieved by checking out
their respective Git commits. The active generator has no legacy switches.


## Corner study

The V25 experimental chamfer comparison is retained for reference.
V26 adopts the 2.5 mm study geometry for all choices. It uses a shared shell/texture
profile specification, holds the internal register at 4.03 mm, and tries
constant 2.5 mm and 1.5 mm outer chamfers through the entire height. A
multiple-of-four circumference column count keeps the roof phase aligned.
End-only seam relief is 0.06 mm and 0.18 mm respectively; the original
0.18 mm gap is unchanged along the central long sides.

From the repository root (after installing the CAD requirements):

```sh
python cad/corner_study.py
python cad/corner_study.py --verify-only
blender -b --python cad/render_corner_study.py
python cad/corner_comparison.py
```

The eight fully hexagonal, unsliced comparison 3MFs and STL parts have
unique names in `projects/` and `cad/exports/corner-study/`. The original
V25 calibrated sizing references are copied into the comparison folders for
verification. The default generator now builds V32; the study keeps its V25 names and
uses the archived V25 reference meshes. All eight
comparison projects and all 24 original V25 projects passed digital checks;
physical and slicer testing remain open.

