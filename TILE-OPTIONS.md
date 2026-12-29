# V33 — unwarped exterior tile choices (corrected revision)

The original RegularHex remains the default. The five additional selectable
patterns are triangles, isometric rhombi, octagon/diamond, staggered masonry
and herringbone. Select the Karl or plain grip and the matching magnet width
(10×3×2 or 10×4×2 mm).

## Corrected upper bevel mapping

This revision supersedes the previous exterior tile option files. The long
wall, upper bevel, flat roof, opposite upper bevel and opposite long wall use
one unfolded lattice with the exact same physical horizontal and vertical
scale. The cross-section uses true facet arclength, not projected width.
The roof and wall relief are now generated as one closed skin with shared
mitered fold vertices, not separately intersected envelopes. The tiles fold
naturally along the two edges of each bevel; their nominal unfolded size and
shape do not change. The long-face roof fold relief mismatch is below 0.00001 mm.

Triangle and masonry global scales were adjusted slightly so the straight
mechanical join remains near a horizontal tile edge. The short-end upper
bevel is independently patterned, with a roughly 0.64 mm transition at its
roof edge so the lid stays regular; the long-face upper bevels have no such
transition. A–D retain the natural mirror axes on the vertical corner bevels;
E preserves its continuous unreflected wrap. Corner and end fitting remain
separate from the isotropic long span.

All approved interior decisions (named wireframe motifs, D4 flat base, fitted
dice seats, grip, bottom bevel and magnet cavities) are retained. As before,
B, C and E have a straight mechanical mating seam; no failed stepped joins
are included.

## Build — independent pattern, name and magnets

Run from the repository root with the normal CAD dependencies and Blender:

    python cad/build_tile_options.py --pattern herringbone --text "Imogen" --magnet-width 4
    python cad/build_tile_options.py --pattern regular-hex --text "Karl"
    python cad/build_tile_options.py --pattern rhombi --text "" --magnet-width 3

The pattern choices are `regular-hex` (default), `triangles`, `rhombi`,
`octagon-diamond`, `masonry`, and `herringbone`. Use `--pattern all`
to select every pattern with the same name and magnet size. The name defaults
to Karl; `--name` is an alias for `--text`. Use an empty string for a blank
grip. The magnet width defaults to 4 mm; choose 3 for 10×3×2 magnets.

Custom names use the approved MedievalSharp font, with a centred 0.4 mm deep
engraving that spans the base/lid seam. The proportional fit uses both the
available 38 mm width and 9.4 mm height without stretching the lettering.
Examples from the automated sizing test: I (1.76×9.40 mm), Karl
(21.49×9.40 mm), Alexandria (38×6.37 mm), and A long character name
(38×3.62 mm). Long names may become too fine for a 0.4 mm nozzle; review the
slicer preview. Names are limited to 30 characters.

For speed, the builder selects the existing plain or Karl project when that
is requested, or cuts a name into the checked plain STL pair and packages it
with the corresponding print profile and magnet pauses. The pattern, seats,
lid engravings, mating seam and magnets are not regenerated. A custom project
is saved under `projects/V33-Custom-...` without replacing released projects.
The equivalent direct name-only entry point is `cad/personalize_grip.py`.

To regenerate an alternative pattern's geometry from source, add
`--rebuild`; optionally add `--reuse-blanks` if the native blanks have been
generated. `--rebuild --pattern all` regenerates the five alternative
release matrices; RegularHex uses the standard CAD/edge-refinement pipeline.
Use `cad/test_unwarped_tiles.py` for intrinsic metric and envelope checks;
`cad/test_grip_autosize.py` checks name dimensions and selection.

## Validation

Each 3MF was checked for closed meshes, intact magnet cavities, original A1
mini print profile, 15.8 mm base and 13.0 mm lid magnet pause markers and
placement within the 180×180 mm print bed. Digital fit and raised-lid clearance
tests were performed for each Karl 10×4 variant. For the triangle and
herringbone bases the lowest 0.003 mm of coplanar Boolean tessellation was
replaced with a planar bed cap, followed by complete manifold and cavity
checks. Minute Boolean slivers elsewhere were also corrected and revalidated.

The projects are unsliced and have not been physically test printed. Review the
sliced layer preview and magnet pauses before printing. The profile is the
bed-bevel project profile, not a newly sliced or experimentally certified print.
