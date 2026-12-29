# Dice box for the Bambu Lab A1 mini

## V33 unwarped tile options and configurable grip

The five alternative patterns now follow the actual unfolded long-wall / upper-bevel / roof / opposite-long-wall distance without stretching. The lid stays regular at the short ends; the side wrap remains continuous. All approved interior motifs, named die labels, grip shoulders, bed bevel and magnet layout are retained. RegularHex remains the default; the SlowStart projects below are unchanged.

[Corrected bevel and pattern previews](renders/V33-Unwarped-Bevel-Details.jpg) · [Full design notes and build instructions](TILE-OPTIONS.md)

| Pattern | Karl, 10×4×2 | Plain, 10×4×2 | Karl, 10×3×2 | Plain, 10×3×2 |
| --- | --- | --- | --- | --- |
| Triangles | [3MF](projects/V33-Unwarped-Triangles-Karl-10x4x2.3mf) | [3MF](projects/V33-Unwarped-Triangles-Plain-10x4x2.3mf) | [3MF](projects/V33-Unwarped-Triangles-Karl-10x3x2.3mf) | [3MF](projects/V33-Unwarped-Triangles-Plain-10x3x2.3mf) |
| Rhombi | [3MF](projects/V33-Unwarped-Rhombi-Karl-10x4x2.3mf) | [3MF](projects/V33-Unwarped-Rhombi-Plain-10x4x2.3mf) | [3MF](projects/V33-Unwarped-Rhombi-Karl-10x3x2.3mf) | [3MF](projects/V33-Unwarped-Rhombi-Plain-10x3x2.3mf) |
| OctagonDiamond | [3MF](projects/V33-Unwarped-OctagonDiamond-Karl-10x4x2.3mf) | [3MF](projects/V33-Unwarped-OctagonDiamond-Plain-10x4x2.3mf) | [3MF](projects/V33-Unwarped-OctagonDiamond-Karl-10x3x2.3mf) | [3MF](projects/V33-Unwarped-OctagonDiamond-Plain-10x3x2.3mf) |
| Masonry | [3MF](projects/V33-Unwarped-Masonry-Karl-10x4x2.3mf) | [3MF](projects/V33-Unwarped-Masonry-Plain-10x4x2.3mf) | [3MF](projects/V33-Unwarped-Masonry-Karl-10x3x2.3mf) | [3MF](projects/V33-Unwarped-Masonry-Plain-10x3x2.3mf) |
| Herringbone | [3MF](projects/V33-Unwarped-Herringbone-Karl-10x4x2.3mf) | [3MF](projects/V33-Unwarped-Herringbone-Plain-10x4x2.3mf) | [3MF](projects/V33-Unwarped-Herringbone-Karl-10x3x2.3mf) | [3MF](projects/V33-Unwarped-Herringbone-Plain-10x3x2.3mf) |

Select the pattern and name independently (with 4 mm wide magnets by default):

```sh
python cad/build_tile_options.py --pattern herringbone --text "Example Name" --magnet-width 4
python cad/build_tile_options.py --pattern regular-hex --text "Karl"
python cad/build_tile_options.py --pattern rhombi --text ""
```

Choices: `regular-hex`, `triangles`, `rhombi`, `octagon-diamond`, `masonry`, `herringbone`, or `all`. The grip defaults to Karl, accepts `--name` as an alias of `--text`, and uses an empty string for a blank grip. Custom text fits proportionally within 38 × 9.4 mm, engraved 0.4 mm deep across the seam. Personalisation reuses verified plain mesh pairs; existing pattern and magnet features are not rebuilt. Custom projects get unique filenames. Long names may require checking the 0.4 mm nozzle layer preview. The corrected alternatives have passed digital mesh, cavity, plate and pause checks; they have not been physically print tested.

## V33 SlowStart print projects

[Closed box preview](renders/V33-EdgeRefinement-After-Closed.jpg)

These projects use the continuous bed bevel, matched grip shoulders and labelled wireframe lid.
Open as a project in Bambu Studio for the A1 mini with a 0.4 mm nozzle, 0.20 mm layers, Bambu PLA Basic and textured PEI.

| Grip | Magnets | Complete box | Separate lid |
| --- | --- | --- | --- |
| Karl | 10 × 4 × 2 mm | [Both plates](projects/V33-Karl-10x4x2-SlowStart.3mf) | [Lid only](projects/V33-Karl-Lid-10x4x2-SlowStart.3mf) |
| Karl | 10 × 3 × 2 mm | [Both plates](projects/V33-Karl-10x3x2-SlowStart.3mf) | [Lid only](projects/V33-Karl-Lid-10x3x2-SlowStart.3mf) |
| Plain | 10 × 4 × 2 mm | [Both plates](projects/V33-Plain-10x4x2-SlowStart.3mf) | [Lid only](projects/V33-Plain-Lid-10x4x2-SlowStart.3mf) |
| Plain | 10 × 3 × 2 mm | [Both plates](projects/V33-Plain-10x3x2-SlowStart.3mf) | [Lid only](projects/V33-Plain-Lid-10x3x2-SlowStart.3mf) |

The first layer runs at 25 mm/s with 40 mm/s infill. The two-plate files apply these speeds to both parts.
To keep the base at 50/105 mm/s, print plate 1 of the corresponding BedBevelGripAngle project, then print the separate lid.
These files are unsliced. Check the preview for the magnet pause before the first covering layer at 15.8 mm for the base and 13.0 mm for the lid.
The standalone lid uses plate 1.

To regenerate all eight files from the repository root, install Pillow and run
`python cad/lid_speed.py projects/*BedBevelGripAngle*.3mf`.
The CAD defaults below describe the earlier geometry used by the original build pipeline.

## V33 — RegularHex larger hexagons and refined wireframe lid (CAD default)

**Current default:** refined 5.4 mm RegularHex pattern on the walls and
lid, sloped flat-base D4, raised D4/D20 seats, and MedievalSharp when
personalised grip lettering is requested. The interior base remains
flat. Option B (large wireframe dice) is now the default inner lid, with
a revised D12 projection: one face-on central pentagon surrounded by
five evenly proportioned facets instead of the previous near-edge-on face.
The other six motifs, 0.4 mm engraving depth and exterior are unchanged.

[Current default overview](renders/V33-RegularHex-Overview.jpg) ·
[Side/end comparison](renders/V33-RegularHex-Comparison.jpg) ·
[Revised inner lid](renders/V33-Interior-DiceWireframeRefined.jpg) ·
[D12 before/after](renders/V33-D12-WireframeComparison.jpg)

| Default print | 10 × 3 × 2 mm magnets | 10 × 4 × 2 mm magnets |
| --- | --- | --- |
| **Karl — angular fantasy** | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceWireframeRefined_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceWireframeRefined_10x4x2.3mf) |
| Plain grip | [3MF](projects/DiceBox_V33_FlatBase_Hexagons_Hexagons_RegularHex_DiceWireframeRefined_10x3x2.3mf) | [3MF](projects/DiceBox_V33_FlatBase_Hexagons_Hexagons_RegularHex_DiceWireframeRefined_10x4x2.3mf) |

A no-argument CAD build or preview selects RegularHex and the refined wireframe. Use
`--hex-size standard` for the original 4 mm cells or `--hex-size large`
for the 6 mm cells; all three sizes remain available. All five grip
typefaces remain selectable; the table above contains the prebuilt
RegularHex MedievalSharp and plain-grip projects. Other font/size
combinations can be generated using the [CAD instructions](cad/README.md).
Use `--lid-interior none` for a plain lid, or `--lid-interior wireframe-original`
for the former option B. The other patterns remain selectable. These new
3MFs are digitally checked for both magnet sizes, not physically print-tested.
Print only plate 2 if you already have the matching base.

### Mix-and-match wireframe orientation study

[**Compare 21 projected die orientations**](renders/V33-WireframeOrientationStudy.jpg).
Choose one of A/B/C for each die in D4, D6, D8, D10, D100, D12, D20 order.
A preserves the current V33 orientation; B and C offer fresh geometric
views. Recommended combination: **B B C B B A B**, with different D10
and D100 silhouettes, well-proportioned open facets, and the revised D12.
All use the existing nominal 0.9 mm recessed stroke, 0.4 mm depth and
the same pocket centres. This is a plan-view study only: the V33 default
and existing 3MF projects remain unchanged until the selection is made.

### Optional interior engraving prototypes

Three actual recessed CAD designs for the flat inner roof of the default
V33 RegularHex lid. All retain the same exterior, Karl MedievalSharp
grip, base, sloped D4 and raised seats, and magnet configuration. The
unpatterned interior remains available as an option.

[Matched-scale CAD comparison](renders/V33-InteriorComparison.jpg)

| Interior treatment | Preview | 10 × 3 × 2 mm magnets | 10 × 4 × 2 mm magnets |
| --- | --- | --- | --- |
| Seven dice silhouettes and labels, aligned to the pocket centres | [Render](renders/V33-Interior-DiceMotifs.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceMotifs_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceMotifs_10x4x2.3mf) |
| Celtic two-strand knotwork, alternating over/under | [Render](renders/V33-Interior-CelticKnotwork.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_CelticKnotwork_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_CelticKnotwork_10x4x2.3mf) |
| Original topographic contours | [Render](renders/V33-Interior-Topography.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_Topography_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_Topography_10x4x2.3mf) |

The 0.4 mm-deep recesses have nominal 0.9–0.95 mm strokes and a clear
margin from the walls. At 0.2 mm layer height they span two layers.
The supported inner engraving area leaves at least 1.9 mm of roof
material beneath the cut. Topography uses a 2.5 mm contour interval;
the knotwork has 0.65 mm nominal crossing gaps. All designs cut into the
lid rather than protruding towards the dice. These are unsliced 3MF
projects, digitally verified; physical appearance and narrow features
still need a 0.4 mm nozzle test. Preview the toolpaths in Bambu Studio.
Magnet insertion pause markers are unchanged (base 15.8 mm, lid 13.0 mm).
If the current base already fits, print only plate 2 for a new lid.

### Five additional dice-motif lid designs (plain base)

The base is left blank for now. Five new optional lid-only designs sit on
the V33 RegularHex default personalised case, with each icon centred over
the corresponding die. The previous labelled dice motifs, Celtic and
topographic lid studies remain available. B was selected as the default;
its refined D12 version is linked in the current default table above.

[**Compare the five new dice-motif CAD renders**](renders/V33-DiceMotifComparison.jpg) · [High-contrast engraving plan](renders/V33-DiceMotifPlan.jpg)

| Lid interior treatment | Preview | 10 × 3 × 2 mm magnets | 10 × 4 × 2 mm magnets |
| --- | --- | --- | --- |
| A — Heritage: original numbered, faceted illustrations | [Render](renders/V33-Interior-DiceHeritage.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceHeritage_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceHeritage_10x4x2.3mf) |
| B — Original large wireframe dice from true polyhedral projections, unlabelled | [Render](renders/V33-Interior-DiceWireframe.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceWireframe_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceWireframe_10x4x2.3mf) |
| C — Bold face-number emblems (00 for the percentile die) | [Render](renders/V33-Interior-DiceFaceNumbers.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceFaceNumbers_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceFaceNumbers_10x4x2.3mf) |
| D — Inverse-relief carved facet fields, flush dividing ridges | [Render](renders/V33-Interior-DiceCarved.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceCarved_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceCarved_10x4x2.3mf) |
| E — Hexagonal seals with smaller dice and numbers | [Render](renders/V33-Interior-DiceHexSeals.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceHexSeals_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_DiceHexSeals_10x4x2.3mf) |

Heritage is adapted directly from a section through the recessed inner
lid of the tracked original [STL](input/Hingeless%20Dice%20Box.stl).
The seven outlines are individually extracted, uniformly scaled and
positioned at the current pocket centres; small facet strokes are
thickened and tiny residual features simplified. It deliberately retains
the two '10' illustrations from the original for the D10 and percentile
positions. **Attribution:** polyhedral dice icons by Lonnie Tapscott,
The Noun Project, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/);
source model [Cool D&D Dice-Set Container (Beginner Friendly)](https://makerworld.com/en/models/980387)
by Nollva, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The adapted icon outlines are shared under their corresponding licence;
the original attribution is also retained in Credits below.

All variants use 0.4 mm-deep recesses; the newly drawn line styles use
nominal 0.8–1.0 mm strokes. The inverse-relief design instead removes
broad facet fields while leaving nominal 1.05 mm flush ridges. The
heritage artwork has a varying line weight; its numbers and small
details may be more challenging at 0.4 mm nozzle size. No material
projects into the dice cavity, and at least 1.9 mm of roof backing
remains beneath the cuts. All 10 projects retain the original base
mesh, shell, grip, exterior pattern and magnet pauses (15.8/13.0 mm).
Print only plate 2 to reuse an existing base of the same magnet size.
These are unsliced, digitally verified prototypes, not physically
print-tested.

### Optional base interior engraving prototypes

Three new studies engrave the flat lands surrounding the seven dice pockets
on the V33 RegularHex base. They pair with the existing unpatterned
interior lid; any V33 RegularHex lid pattern can be printed separately
with the same magnet size. The plain interior base remains the default.

[Compare all three actual CAD renders](renders/V33-BaseInteriorComparison.jpg)

| Base interior treatment | Preview | 10 × 3 × 2 mm magnets | 10 × 4 × 2 mm magnets |
| --- | --- | --- | --- |
| Contours offset from the actual pocket outlines | [Render](renders/V33-Interior-BaseTopography.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_BaseTopography_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_BaseTopography_10x4x2.3mf) |
| Compact over/under Celtic braids on the spacious lands | [Render](renders/V33-Interior-BaseCeltic.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_BaseCeltic_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_BaseCeltic_10x4x2.3mf) |
| Twelve original arcane sigils | [Render](renders/V33-Interior-BaseRunes.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_BaseRunes_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_BaseRunes_10x4x2.3mf) |

All cuts are 0.4 mm deep with nominal 0.85 mm stroke widths. The tool
paths are derived from the intersection of the safe regions for both
magnet sizes, at least 0.8 mm from the open dice pockets and with at
least 1.4 mm of solid backing beneath the engraving. The end keepout
preserves the full four magnet cavities AND their 0.4 mm plastic covers.
No geometry is removed from the alignment lip or the external shell,
and the dice seating surfaces are unchanged. The engraving lies inside
the lid's free cavity, not on its contact surfaces. Topographic contour
spacing is 1.8 mm. Short knotwork sections and spaced runes fit the wider
lands rather than spanning narrow dividers.

All six two-plate projects retain the original A1 mini profile and
magnet insertion pauses (base 15.8 mm, lid 13.0 mm).
If the current lid already fits, print only plate 1. Physical appearance
and slicer treatment of the fine detail are not yet print-tested;
inspect the sliced preview before printing.

### V33 physical seat-height feedback

Physical fit feedback: the D4 and D20 both sit approximately 1 mm too low
in V32. V33 raises each seating plane by exactly 1.0 mm, retaining the
sloped D4 orientation, horizontal clearances, D20 half-turn and all other
dice seats. The point-down D4 alternative and level-flat D4 control are
raised by the same amount. The original standard-size V33 revision kept the 180 × 33 × 29.6 mm shell,
V32 tapered profile, lid meshes, magnet pockets and pauses unchanged. The
later RegularHex exterior refinement retains the internal datums.

The nominal CAD die shapes were used unchanged to generate the raised
pockets. The nominal flat-face D4 top is now 0.4 mm above the lid plane,
and the nominal D20 0.3 mm above it; these are model-vs-physical height
differences implied by the fit feedback, not verified clearances. Digital
checking uses the reported approximately 1 mm lower physical height as
an explicitly labelled clearance envelope for these two dice only; insertion
checks still use the full nominal solids. Check the actual seated dice
with the following small test before printing the full box.

### Refined larger hexagons — regular-height default

The 6 mm LargeHex option fitted the outside height into a whole number of
rows, stretching the top/bottom rows on the walls. **RegularHex** uses a
33-column long wall and six-column end wall, fitting the natural developed
height much more closely. Instead of stretching the lower rows to meet
the bed, the pattern runs at its developed scale and is cropped at the
lower bevel. The lid needs only a small distributed adjustment to align
its four roof folds. The odd long-column count is handled by a half-pitch
roof phase shift.

| Pattern | Original 4 mm | Earlier 6 mm LargeHex | Refined RegularHex |
| --- | ---: | ---: | ---: |
| Actual long-wall / roof pitch | 4.068 mm | 5.966 mm | 5.423 mm |
| Actual end-wall pitch | 3.997 mm | 5.329 mm | 5.329 mm |
| Groove width | 0.8 mm | 1.2 mm | 1.2 mm |
| Maximum vertical stretch of developed side/end profile | — | 79.3% | 3.5% |

The metric is the physical developed length of each side/end profile
segment divided by its virtual pattern length (1.0 is no vertical
stretch). This measures the mapping rather than claiming perfect cells on
every diagonal or miter. Small local distortion remains on the bevels
and partial cells at the bottom are intentional. The refined long/roof
pitch is roughly 1.33× the original and 9% smaller than LargeHex. The end
pitch is unchanged from LargeHex. There is no change to case dimensions,
vertical-edge bevel, dice pockets, grip, magnets or pause heights. The
roof diagonal is retuned to 0.606 mm.

[**Compare original large vs refined side and end views**](renders/V33-RegularHex-Comparison.jpg) ·
[Refined overview](renders/V33-RegularHex-Overview.jpg) ·
[Corner detail](renders/V33-RegularHex-Corner.jpg)

| Refined larger cells | 10 × 3 × 2 mm magnets | 10 × 4 × 2 mm magnets |
| --- | --- | --- |
| **Karl — MedievalSharp** | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_RegularHex_10x4x2.3mf) |
| Unengraved | [3MF](projects/DiceBox_V33_FlatBase_Hexagons_Hexagons_RegularHex_10x3x2.3mf) | [3MF](projects/DiceBox_V33_FlatBase_Hexagons_Hexagons_RegularHex_10x4x2.3mf) |

The earlier 6 mm and 4 mm options are preserved. The refined pattern is
selected by default, or explicitly with `--hex-size regular`. Digital checks verify the four corner
centres, the roof edge groove alignment (maximum 0.090 mm at the corner
transition), continuous contoured seam, pockets, engraving and 3MF
placement/pause schedule. The actual print and real-dice headroom are
still to be tested.

### Optional larger hexagons — nominal 6 mm (1.5×)

Following physical print feedback, a nominal 6 mm **LargeHex** option
was added alongside the original 4 mm pattern. Both are retained;
RegularHex is now preferred. Both earlier options use
the same 180 × 33 × 29.6 mm case, 1.75 mm vertical edge bevel, 0.45 mm groove
depth, raised D4/D20 seats, sloped D4, grip and magnet cavities. The groove
width grows from 0.8 to 1.2 mm for better definition. The exterior seam still
follows the cells, and the roof diagonal bevel is retuned from 0.946 to
0.471 mm to preserve the tapered developed height.

| Pattern | Standard | Large |
| --- | ---: | ---: |
| Nominal cell across flats | 4 mm | 6 mm |
| Long side / roof pitch | 4.068 mm (44 columns) | 5.966 mm (30 columns) |
| End wall pitch | 3.997 mm (8 columns) | 5.329 mm (6 columns) |
| Groove width | 0.8 mm | 1.2 mm |

The integer column counts preserve centring on all four vertical bevels and
phase on all four lid folds. The long sides and roof are about 1.47× larger;
the end-wall horizontal pitch is 1.33× rather than exactly 1.5× to avoid
breaking the corner alignment. Some local corner distortion remains.

[**Same-scale comparison**](renders/V33-HexSizeComparison.jpg) ·
[Large box overview](renders/V33-LargeHex-Overview.jpg) ·
[Large corner detail](renders/V33-LargeHex-Corner.jpg) ·
[Standard corner detail](renders/V33-StandardHex-Corner.jpg)

| Large-cell version | 10 × 3 × 2 mm magnets | 10 × 4 × 2 mm magnets |
| --- | --- | --- |
| **Karl — MedievalSharp (default font)** | [3MF](projects/DiceBox_V33_GripKarlMedieval_LargeHex_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_LargeHex_10x4x2.3mf) |
| Unengraved | [3MF](projects/DiceBox_V33_FlatBase_Hexagons_Hexagons_LargeHex_10x3x2.3mf) | [3MF](projects/DiceBox_V33_FlatBase_Hexagons_Hexagons_LargeHex_10x4x2.3mf) |

Both hardware sizes passed digital fit, magnet, pocket, seam and plate
checks; the groove alignment discrepancy at the four roof folds was at
most 0.055 mm. The personalised files passed the 1 mm engraving-backing
and project checks. Both magnet pauses remain at 15.8 / 13.0 mm. These are
digital checks, not physical print results; the V33 real-dice headroom
qualification above still applies. Other font/pattern combinations can be
generated with `--hex-size large` (see [CAD instructions](cad/README.md)).
All five existing standard-size font variants remain available.

### Quick raised-seat fit test

[**D4 and D20 only — V33 test (.3mf)**](projects/DiceBox_V33_FlatBase_D4_D20_Fit.3mf) ·
[STLs and STEP](cad/exports/v33/fit-raised-pair/)

Print on one plate without magnets or pauses, seat both real dice, and measure
from the flat table to the top of each. Aim for about 22 mm (the V32 fit-test
reference; 22.6 mm is the lid-plane equivalent). Do not force the lid closed
if a die is too high. The six-holder and individual D4 tests are also updated:

| Test | Bambu Studio project |
| --- | --- |
| Sloped flat-face D4 | [3MF](projects/DiceBox_V33_FlatBase_D4Only.3mf) |
| Level flat-face D4 (control) | [3MF](projects/DiceBox_V33_LevelBase_D4Only.3mf) |
| Point-down D4 | [3MF](projects/DiceBox_V33_PointDown_D4Only.3mf) |
| Six separate holders | [3MF](projects/DiceBox_V33_FlatBase_Fit.3mf) |

### Centred split-name engraving and fantasy fonts

The optional "Karl" grip lettering is centred vertically on the 14.8 mm
seam. The 9.4 mm overall letter height leaves equal 1.153 mm gaps between
the tallest letter bounds and the upper/lower boundaries of the flat grip
face (8.947 and 20.653 mm). As with any font, smaller lowercase letters
have more space above them; individual ascender heights can vary naturally.
All variants use the same 0.4 mm engraving depth and retain at least 1 mm
backing behind the strokes.

[**Compare five typefaces at the same scale**](renders/V33-GripFontComparison.jpg)

**MedievalSharp (angular fantasy) is the default font for personalised
grip engraving.** All five styles are available as full-box print projects
for both magnet sizes with the original standard-size pattern. All five
can be generated with any hexagon size, including the new default. All retain the same raised seats, tapered
hexagonal shell, sloped D4, centred letter height and magnet pauses.

[Default RegularHex MedievalSharp preview](renders/V33-RegularHex-Overview.jpg) ·
[Opened grip (standard-size pattern)](renders/V33-GripKarlMedieval-Open.jpg) ·
[Compare all five styles](renders/V33-GripFontComparison.jpg)

| Typeface | Standard-size preview | 10 × 3 × 2 mm (standard) | 10 × 4 × 2 mm (standard) |
| --- | --- | --- | --- |
| **MedievalSharp (default)** | [Angular fantasy](renders/V33-GripMedieval.jpg) | [3MF](projects/DiceBox_V33_GripKarlMedieval_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlMedieval_10x4x2.3mf) |
| DejaVu Serif Bold | [Original serif](renders/V33-GripSerif.jpg) | [3MF](projects/DiceBox_V33_GripKarl_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarl_10x4x2.3mf) |
| Almendra Bold Italic | [Medieval calligraphy](renders/V33-GripAlmendra.jpg) | [3MF](projects/DiceBox_V33_GripKarlAlmendra_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlAlmendra_10x4x2.3mf) |
| Uncial Antiqua | [Celtic manuscript](renders/V33-GripUncial.jpg) | [3MF](projects/DiceBox_V33_GripKarlUncial_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlUncial_10x4x2.3mf) |
| Pirata One | [Gothic blackletter](renders/V33-GripPirata.jpg) | [3MF](projects/DiceBox_V33_GripKarlPirata_10x3x2.3mf) | [3MF](projects/DiceBox_V33_GripKarlPirata_10x4x2.3mf) |

The four fantasy fonts are freely licensed OFL fonts from
[Google Fonts](https://github.com/google/fonts/tree/main/ofl); the exact
unmodified TTFs and license files are in [cad/fonts](cad/fonts/). The CAD
outlines have small positive offsets for the fantasy fonts (0.08–0.12 mm)
to improve fine engraved strokes. The preferred personalised box is now
the MedievalSharp project; unengraved standard design options remain
available below. No new mechanical revision is needed because the V33
seat geometry and shell have not changed.

### Original standard-size print matrix (retained)

The complete original 4 mm print matrix is below. The new default
RegularHex sloped-D4 hex/hex projects are linked at the top. Use
`python cad/build_matrix.py` to generate the additional combinations
at the refined size, or add `--hex-size standard` for this archive.

| D4 | Outside | Top | 10 × 3 × 2 mm | 10 × 4 × 2 mm |
| --- | --- | --- | --- | --- |
| Sloped flat face | Hexagons | Hexagons | [3 mm](projects/DiceBox_V33_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| Sloped flat face | Hexagons | Lorean | [3 mm](projects/DiceBox_V33_FlatBase_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_FlatBase_Hexagons_Lorean_10x4x2.3mf) |
| Sloped flat face | Hexagons | Blank | [3 mm](projects/DiceBox_V33_FlatBase_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_FlatBase_Hexagons_None_10x4x2.3mf) |
| Sloped flat face | Smooth | Hexagons | [3 mm](projects/DiceBox_V33_FlatBase_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_FlatBase_None_Hexagons_10x4x2.3mf) |
| Sloped flat face | Smooth | Lorean | [3 mm](projects/DiceBox_V33_FlatBase_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_FlatBase_None_Lorean_10x4x2.3mf) |
| Sloped flat face | Smooth | Blank | [3 mm](projects/DiceBox_V33_FlatBase_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_FlatBase_None_None_10x4x2.3mf) |
| Point down | Hexagons | Hexagons | [3 mm](projects/DiceBox_V33_PointDown_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_PointDown_Hexagons_Hexagons_10x4x2.3mf) |
| Point down | Hexagons | Lorean | [3 mm](projects/DiceBox_V33_PointDown_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_PointDown_Hexagons_Lorean_10x4x2.3mf) |
| Point down | Hexagons | Blank | [3 mm](projects/DiceBox_V33_PointDown_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_PointDown_Hexagons_None_10x4x2.3mf) |
| Point down | Smooth | Hexagons | [3 mm](projects/DiceBox_V33_PointDown_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_PointDown_None_Hexagons_10x4x2.3mf) |
| Point down | Smooth | Lorean | [3 mm](projects/DiceBox_V33_PointDown_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_PointDown_None_Lorean_10x4x2.3mf) |
| Point down | Smooth | Blank | [3 mm](projects/DiceBox_V33_PointDown_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V33_PointDown_None_None_10x4x2.3mf) |

The [V32 magnet fit tests](#quick-magnet-fit-and-holding-force-test) are
still applicable; the enclosure and magnet geometry did not change.
All 24 original standard-size V33 box configurations, the five die-fit
projects, all ten original centred personalised grip projects and the
four default RegularHex projects have passed digital geometry and packaging checks.
Physical fit, actual clearance and engraving legibility remain to be tested.

[Current STL and fit STEP exports](cad/exports/v33/) ·
[CAD build instructions](cad/README.md).

## V32 — approved tapered exterior (archived)

V32 promotes the approved V31 TaperedFine prototype to the production
CAD generator, preview and print matrix. Its default is the **sloped
flat-face D4, hexagonal walls and a regular hexagonal lid**. The default
base and lid STL files for both magnet sizes are byte-for-byte identical
to the approved V31 tapered prototype. All other interior dimensions,
magnet locations and the groove-following mating seam are unchanged.

![V32 default dice box](renders/V32-Default.jpg)

[Corner close-up](renders/V32-Corner.jpg) ·
[Roof](renders/V32-Roof.jpg) ·
[Open box with dice](renders/V32-Open.jpg) ·
[Lorean lid](renders/V32-Lorean.jpg) ·
[Plain lid](renders/V32-Plain.jpg) ·
[Smooth walls with hexagonal lid](renders/V32-SmoothWallsHexLid.jpg)

The vertical corner bevel is 1.75 mm and tapers to 0.946 mm at the roof.
The roof pitch is locked to the physical long-wall pitch (4.0676 mm).
The upper end inset is 1.5295 mm to preserve the end groove alignment.
Some cells still bend at the three-face corner junction. The lid groove
alignment checks are within 0.010 mm on long edges and 0.005 mm on ends.
The smooth-wall/hex-lid option deliberately terminates the regular lid
pattern before the bevel, using a 1.15 mm outline inset.

### Current print projects

Choose the D4 orientation, outside pattern and top design, then the
embedded magnet width. The first row is the approved default; the Lorean
and blank lids and smooth walls are still supported.

| D4 | Outside | Top | 10 × 3 × 2 mm | 10 × 4 × 2 mm |
| --- | --- | --- | --- | --- |
| **Sloped flat face** | **Hexagons** | **Hexagons** | [3 mm](projects/DiceBox_V32_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| Sloped flat face | Hexagons | Lorean | [3 mm](projects/DiceBox_V32_FlatBase_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_FlatBase_Hexagons_Lorean_10x4x2.3mf) |
| Sloped flat face | Hexagons | Blank | [3 mm](projects/DiceBox_V32_FlatBase_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_FlatBase_Hexagons_None_10x4x2.3mf) |
| Sloped flat face | Smooth | Hexagons | [3 mm](projects/DiceBox_V32_FlatBase_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_FlatBase_None_Hexagons_10x4x2.3mf) |
| Sloped flat face | Smooth | Lorean | [3 mm](projects/DiceBox_V32_FlatBase_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_FlatBase_None_Lorean_10x4x2.3mf) |
| Sloped flat face | Smooth | Blank | [3 mm](projects/DiceBox_V32_FlatBase_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_FlatBase_None_None_10x4x2.3mf) |
| Point down | Hexagons | Hexagons | [3 mm](projects/DiceBox_V32_PointDown_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_PointDown_Hexagons_Hexagons_10x4x2.3mf) |
| Point down | Hexagons | Lorean | [3 mm](projects/DiceBox_V32_PointDown_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_PointDown_Hexagons_Lorean_10x4x2.3mf) |
| Point down | Hexagons | Blank | [3 mm](projects/DiceBox_V32_PointDown_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_PointDown_Hexagons_None_10x4x2.3mf) |
| Point down | Smooth | Hexagons | [3 mm](projects/DiceBox_V32_PointDown_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_PointDown_None_Hexagons_10x4x2.3mf) |
| Point down | Smooth | Lorean | [3 mm](projects/DiceBox_V32_PointDown_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_PointDown_None_Lorean_10x4x2.3mf) |
| Point down | Smooth | Blank | [3 mm](projects/DiceBox_V32_PointDown_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V32_PointDown_None_None_10x4x2.3mf) |


### Optional split-name grip engraving study

This V32 study engraves **Karl** as a single word across the recessed base and
lid thumb grip. The word is drawn in assembled coordinates and carved into
both halves, so the strokes line up when the box is closed. The plain-grip
V32 production default and all other design choices are unchanged.

[Closed grip close-up](renders/V32-GripKarl-Close.jpg) ·
[Closed box](renders/V32-GripKarl-Overview.jpg) ·
[Separated grip](renders/V32-GripKarl-Open.jpg)

The bold serif lettering is 28.56 mm wide, 9.4 mm high and 0.4 mm deep.
The word sits slightly above the seam centre so the lowercase letters appear
on both halves. Digital backing checks confirm at least 1.0 mm of material
remains behind every engraved stroke. The engraving is removed only from the
recessed grip; the dice holder, magnets, outer texture and join clearance
are unchanged.

| Magnet size | Optional personalised print project |
| --- | --- |
| 10 × 3 × 2 mm | [Karl grip, V32](projects/DiceBox_V32_GripKarl_10x3x2.3mf) |
| 10 × 4 × 2 mm | [Karl grip, V32](projects/DiceBox_V32_GripKarl_10x4x2.3mf) |

Both projects retain V32's profile and magnet pauses at 15.8 mm (base) and
13.0 mm (lid). Mesh, assembly, local backing, plate placement, cavity and pause
metadata checks passed for both magnet sizes. Letter clarity and the exact
appearance of the seam are untested on the physical printer.

### Quick magnet fit and holding-force test

Print the small matching V32 corner pair for the magnets you have:

| Magnet size | Bambu Studio project |
| --- | --- |
| 10 × 3 × 2 mm | [V32 magnet test](projects/DiceBox_V32_MagnetTest_10x3x2.3mf) |
| 10 × 4 × 2 mm | [V32 magnet test](projects/DiceBox_V32_MagnetTest_10x4x2.3mf) |

[Print orientation preview](renders/V32-MagnetTest-Print.jpg) ·
[Assembled preview](renders/V32-MagnetTest-Assembled.jpg) ·
[STL files](cad/exports/v32/magnet-test/)

Each project uses one plate with a base corner and the matching lid corner,
each approximately 11 × 16.5 mm; base height 4.2 mm, lid maximum height 6.3 mm.
The two parts are cropped from the actual V32 mesh, preserving the alignment
register, exterior seam and the 0.4 mm (base) and 0.6 mm (lid) magnet covers.
The nominal gap between the two cavity ceilings is 1.2 mm when assembled
(including 0.2 mm between mating surfaces). Actual magnet-to-magnet separation
depends on where the magnets sit in the 0.2 mm vertical-clearance pockets.

1. Open the chosen 3MF as a project, retain the A1 mini 0.20 mm PLA profile and
   print **by layer**. Slice it and check the single pause at 4.0 mm (layer 20),
   before the first layer that bridges the two pocket openings.
2. At the pause, insert one magnet in each piece, with opposite poles facing
   upward. Ensure both sit flat and securely below the nozzle path. Do not
   resume if a magnet lifts or protrudes; keep loose magnets away from children
   and pets.
3. After cooling, flip the lid over so the two matching textured corners and
   magnet centres line up. Test attraction,
   local opening/closing and holding force.

The paired models total about 1.25–1.30 cm³ of solid geometry (before infill,
purge or brim). The 3MFs are unsliced, so check time and material estimates in
Bambu Studio. Both sizes passed digital mesh, enclosed-cavity, roof thickness,
assembly, plate placement and pause metadata checks. Physical holding force
and sliced pause behaviour have not yet been verified. Each pair tests just
one of the four magnet pairs in the full box; it does not measure whole-box
holding force.

### Fit tests

The approved D4 holder is unchanged from V28. These correspondingly
versioned fit projects keep the same fit dimensions and have no magnet pauses.

| Test | Bambu Studio project |
| --- | --- |
| **Sloped flat-face D4** | [3MF](projects/DiceBox_V32_FlatBase_D4Only.3mf) |
| Level flat-face D4 (control) | [3MF](projects/DiceBox_V32_LevelBase_D4Only.3mf) |
| Point-down D4 | [3MF](projects/DiceBox_V32_PointDown_D4Only.3mf) |
| Six separate holders | [3MF](projects/DiceBox_V32_FlatBase_Fit.3mf) |

[Current STL and fit STEP exports](cad/exports/v32/) ·
[CAD build instructions](cad/README.md).

All 24 full print projects and four fit projects passed digital geometry,
assembly, archive and plate-placement checks. Physical and slicer testing
are not yet performed. Historical projects and the V29–V31 experiments
are retained below. The CLI remains limited to the three design choices.

## V31 — corner distortion study (experimental)

V31 explores three alternatives based on V30 B, rather than further
distorting the regular flat roof to force the pattern through the
three-face junction. All three retain the 1.75 mm vertical corner
bevel, 44/8 wall column counts, sloped D4 and calibrated interior.
Their base STL files are byte-for-byte identical to V30 B.

![V31 corner comparison](renders/V31-Corner-Comparison.jpg)

![V31 long bevel near corner](renders/V31-LongEnd-Comparison.jpg)

The V30 B regular roof pitch was 3.9663 mm versus 4.0676 mm on the
long walls. The approximately 0.10 mm pitch difference accumulated
to about 2.2 mm of horizontal drift near the ends of the long bevel,
and the two halves of its diagonal rim had local horizontal scale
factors of 1.42 and 1.60 relative to the virtual lattice.

| Study | Roof pitch | Diagonal chamfer at roof | Long/end edge maximum groove shift | Print projects |
| --- | --- | --- | --- | --- |
| Balanced | 3.9663 mm | 2.0 mm | 0.055 / 0.075 mm | [3 mm](projects/DiceBox_V31_BalancedFine_FlatBase_Hexagons_Hexagons_10x3x2.3mf) / [4 mm](projects/DiceBox_V31_BalancedFine_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| **Tapered** | **4.0676 mm (locked)** | **0.946 mm** | **0.010 / 0.005 mm** | [3 mm](projects/DiceBox_V31_TaperedFine_FlatBase_Hexagons_Hexagons_10x3x2.3mf) / [4 mm](projects/DiceBox_V31_TaperedFine_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| Local relief | 4.0676 mm (locked) | 1.75 mm | 0.010 / 0.005 mm outside caps | [3 mm](projects/DiceBox_V31_LockedFine_FlatBase_Hexagons_Hexagons_10x3x2.3mf) / [4 mm](projects/DiceBox_V31_LockedFine_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |

**Balanced:** change only the top diagonal chamfer to 2.0 mm and let
its midpoint interpolate between adjacent face stations. The local
horizontal scale at the diagonal rim is now ~1.286 on both halves,
close to the approximate diagonal developed-height scale ~1.284:
the local enlargement is more isotropic, though the full cell still
folds and shears in places.

**Tapered (recommended continuous pattern):** lock the roof pitch to the
actual long-wall pitch. Move the short roof edge inset from 1.75 to
1.5295 mm, using the mirrored quarter-pitch crossing of the regular
roof lattice to preserve groove alignment on the ends as well. This
makes the roof and shoulder long-face station mapping identical in
physical X, eliminating accumulated horizontal drift. Taper the
diagonal corner chamfer from 1.75 mm at the shoulder to 0.946 mm
at the roof, so its developed sloping length matches the long bevel
(2.475 mm). Some deformation remains at the small upper diagonal
and where the three surfaces meet.

**Local relief:** use the same locked pitch, retain the 1.75 mm top
diagonal chamfer, and fade the texture only in small triangular
regions at the four upper corners. The 4.0 mm plan-distance cap
with a 0.6 mm fade and tapered vertical boundary leaves the rest
of the roof and walls patterned. This avoids visible distorted
cells at the junction but deliberately interrupts the honeycomb there.
The vertical corner columns below the cap remain centred.

All six print projects passed the digital assembly, clearance, die
insertion, pocket, magnet and archive checks. The groove measurements
are on the cutter/surface meshes before subtraction. Physical print
and slicer testing remain outstanding. The selected Tapered prototype is now the V32 default; the other
V31 prototype files remain available for comparison.

[Balanced overview](renders/V31-Balanced-Overview.jpg) ·
[Tapered overview](renders/V31-Tapered-Overview.jpg) ·
[Local relief overview](renders/V31-Locked-Overview.jpg) ·
[STL exports](cad/exports/corner-refine/) ·
[Reproduction instructions](cad/README.md#experimental-corner-distortion-study-v31).

## V30 — equal, narrower lid bevels (experimental)

V30 refines both continuous V29 variants without changing their
bases, mating seams, internal geometry or wall column counts (the
base STLs are byte-for-byte identical to the corresponding V29
exports). The 2.5 mm and 1.75 mm vertical corner bevels are retained.
The lid now has a single 45-degree upper bevel plane along each
straight side/end, with horizontal inset **and** vertical rise equal
to the corresponding vertical corner bevel. The roof remains a
regular planar honeycomb.

![Long bevel comparison](renders/V30-LongBevel-Comparison.jpg)

![Corner comparison](renders/V30-Corner-Comparison.jpg)

| Variant | V29 long-side upper inset / rise | V30 upper inset / rise | Planar roof pitch | Max straight long-edge mismatch |
| --- | --- | --- | --- | --- |
| A | 3.376 / 2.71 mm | 2.5 / 2.5 mm | 5.072 mm | 0.010 mm |
| B | 2.934 / 2.71 mm | 1.75 / 1.75 mm | 3.966 mm | 0.020 mm |

B's horizontal upper bevel is about 40% narrower and its developed
sloping length falls from 3.994 to 2.475 mm. A's developed length
falls from 4.329 to 3.536 mm. The former two-slope transition is
replaced by a single plane; the pattern's vertical metric is now
exactly the developed distance on that plane. The planar roof row is
allowed to cross the fold slightly off its centre (0.821 mm for A,
1.010 mm for B) and the side lattice phase is adjusted accordingly.
The small residual phase correction is distributed over the upper
vertical wall, not stretched onto the bevel itself. The horizontal
pitch still transitions slightly to match the roof, and cells that
span a fold or the three-face junction still bend.

All long-edge groove centres match within 0.020 mm; A's two outermost
end grooves nearest the miter deviate by up to 0.105 mm, a trade-off
for its narrower top. B's maximum end mismatch is 0.040 mm.
These measurements are on the cutter/surface meshes before Boolean
subtraction. All four full 3MFs passed digital assembly, clearance,
dice insertion, magnet and archive checks. They have not been
physically printed or slicer-tested.

| Variant | 10 × 3 × 2 mm | 10 × 4 × 2 mm |
| --- | --- | --- |
| A — equal 2.5 mm | [3MF](projects/DiceBox_V30_StandardEqual_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [3MF](projects/DiceBox_V30_StandardEqual_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| B — equal 1.75 mm | [3MF](projects/DiceBox_V30_FineEqual_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [3MF](projects/DiceBox_V30_FineEqual_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |

[A overview](renders/V30-A-V30-Overview.jpg) ·
[B overview](renders/V30-B-V30-Overview.jpg) ·
[STL exports](cad/exports/narrow-bevel/) ·
[Reproduction instructions](cad/README.md#experimental-equal-lid-bevel-study-v30).
V28 was the production exterior default during this study; V32 now
uses the approved V31 tapered exterior.

## V29 — bevel-centred hexagon study (experimental)

The sloped flat-face D4 from V28 is now the confirmed default. V29
compares three exterior treatments using that same calibrated interior.
At the time of this experiment the standard V28 exterior remained the
default; V32 now uses the approved V31 tapered exterior.

![V29 corner comparison](renders/V29-Corner-Comparison.jpg)

![V27 versus V29 roof comparison](renders/V29-Roof-Comparison.jpg)

| Study | Vertical corner bevel | Wall pitch, long / end | Planar roof pitch | Bambu Studio projects |
| --- | --- | --- | --- | --- |
| **A: Continuous, standard** | 2.5 mm | 5.251 / 5.256 mm | 5.051 mm | [3 mm](projects/DiceBox_V29_AlignedStandard_FlatBase_Hexagons_Hexagons_10x3x2.3mf) / [4 mm](projects/DiceBox_V29_AlignedStandard_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| **B: Continuous, fine** | 1.75 mm | 4.068 / 3.997 mm | 3.916 mm | [3 mm](projects/DiceBox_V29_AlignedFine_FlatBase_Hexagons_Hexagons_10x3x2.3mf) / [4 mm](projects/DiceBox_V29_AlignedFine_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| **C: Smooth frame** | 2.5 mm | 5.251 / 5.256 mm | 5.252 mm | [3 mm](projects/DiceBox_V29_Framed_FlatBase_Hexagons_Hexagons_10x3x2.3mf) / [4 mm](projects/DiceBox_V29_Framed_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |

Pitch means hexagon centre-to-centre spacing along a row. All three
centre the wall lattice on the four diagonal bevel midpoints (within
0.011 mm), rather than counting each bevel as an independent face.
The zigzag join still follows cell boundaries. A uses 34 columns along
each side and six along each end; B uses 44 and eight, with narrower
0.8 mm grooves instead of 1.1 mm.

A and B start with a single regular hexagonal lattice across the entire
planar roof, then adapt the upper bevel depth and the pattern mapping
on the bevel to meet it. The horizontal roof inset is 2.8625 mm along X
and approximately 3.376 mm (A) or 2.934 mm (B) along Y.
The maximum measured mismatch of the groove centres at the four
straight roof edges is 0.010 mm (76 crossings) for A and 0.025 mm
(100 crossings) for B, measured on the cutter/surface meshes before
Boolean subtraction. Remaining transition distortion is concentrated
on the bevels and three-face corner junctions; it is not eliminated
on those non-coplanar surfaces.

C intentionally separates the regular roof honeycomb from the walls
with a smooth bevel and 1.15 mm roof border. It is the cleanest roof
transition, but sacrifices the continuous pattern across that border.

A is the suggested first continuous-pattern prototype because its long
and short face pitches differ by less than 0.1%, while retaining the
existing 2.5 mm vertical bevel. All six projects passed the digital
assembly, clearance, die insertion, magnet and print-project checks.
The exterior envelope remains 180 × 33 × 29.6 mm. Physical print and
slicer validation have not yet been performed.

[A overview](renders/V29-AlignedStandard-Overview.jpg) ·
[A end](renders/V29-AlignedStandard-End.jpg) ·
[B overview](renders/V29-AlignedFine-Overview.jpg) ·
[C overview](renders/V29-Framed-Overview.jpg) ·
[STL exports](cad/exports/bevel-study/) · [Reproduction instructions](cad/README.md#experimental-bevel-centred-study-v29)

## V28 — enlarged, sloped flat-face D4 seat

![V28 open box with sloped flat-face D4](renders/V28-Open.jpg)

Physical feedback: the level flat-base D4 holder was about 0.5 mm too small.
V28 increases the horizontal clearance from 0.40 to 0.65 mm per edge
(0.50 mm total additional width). The default `flat-base` D4 now rests
on a triangular floor sloped by 19.471°, so the triangular face toward the
D6 is vertical. The floor is a true contact plane, not a loose offset
of the tilted solid. Its normal is preserved while expanding the footprint.
The nominal die top remains 22.0 mm above the fit-test bed and 0.6 mm
below the assembled roof; the modelled projected D4/D6 gap is 3.50 mm.
The nominal pocket tools remain at least 0.70 mm apart in X at the flared
mouth. The point-down alternative, all other dice seats, magnets,
2.5 mm exterior chamfers and exterior patterning are unchanged. The separate
V27 square-corner study is still experimental.

[Seated D4 close-up](renders/V28-D4-Detail.jpg) ·
[Side profile](renders/V28-D4-Side.jpg) ·
[Sloped holder](renders/V28-D4-Fit-Sloped.jpg) ·
[Enlarged level holder](renders/V28-D4-Fit-Level.jpg)

### D4 fit tests — print first

| Test | Bambu Studio project |
| --- | --- |
| **New sloped flat face, +0.50 mm width** | [3MF](projects/DiceBox_V28_FlatBase_D4Only.3mf) |
| Level flat face, +0.50 mm width (control) | [3MF](projects/DiceBox_V28_LevelBase_D4Only.3mf) |
| Point-down reference | [3MF](projects/DiceBox_V28_PointDown_D4Only.3mf) |
| Six separate holders with new sloped D4 | [3MF](projects/DiceBox_V28_FlatBase_Fit.3mf) |

Try the sloped and level tests with the actual die. Both have the same
clearance increase to isolate the effect of the tilt. The level control is
a fit-test only, not an additional full-case design choice. The slope
creates a deeper low end (D6 side), without changing the maximum die
height. Check that the actual die touches the floor, goes in easily and
is removable; with the die seated, check the top height from the bed.
These tests have no magnets or pauses.

### V28 full print projects

The three design choices remain D4 orientation, side pattern and lid design.
`flat-base` now means the sloped flat-face seat. Both magnet presets are
available and the first row was the V28 default.

| D4 | Outside | Top | 10 × 3 × 2 mm | 10 × 4 × 2 mm |
| --- | --- | --- | --- | --- |
| **Sloped flat face** | **Hexagons** | **Lorean** | [3 mm](projects/DiceBox_V28_FlatBase_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_FlatBase_Hexagons_Lorean_10x4x2.3mf) |
| Sloped flat face | Hexagons | Hexagons | [3 mm](projects/DiceBox_V28_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| Sloped flat face | Hexagons | Blank | [3 mm](projects/DiceBox_V28_FlatBase_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_FlatBase_Hexagons_None_10x4x2.3mf) |
| Sloped flat face | Smooth | Lorean | [3 mm](projects/DiceBox_V28_FlatBase_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_FlatBase_None_Lorean_10x4x2.3mf) |
| Sloped flat face | Smooth | Hexagons | [3 mm](projects/DiceBox_V28_FlatBase_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_FlatBase_None_Hexagons_10x4x2.3mf) |
| Sloped flat face | Smooth | Blank | [3 mm](projects/DiceBox_V28_FlatBase_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_FlatBase_None_None_10x4x2.3mf) |
| Point down | Hexagons | Lorean | [3 mm](projects/DiceBox_V28_PointDown_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_PointDown_Hexagons_Lorean_10x4x2.3mf) |
| Point down | Hexagons | Hexagons | [3 mm](projects/DiceBox_V28_PointDown_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_PointDown_Hexagons_Hexagons_10x4x2.3mf) |
| Point down | Hexagons | Blank | [3 mm](projects/DiceBox_V28_PointDown_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_PointDown_Hexagons_None_10x4x2.3mf) |
| Point down | Smooth | Lorean | [3 mm](projects/DiceBox_V28_PointDown_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_PointDown_None_Lorean_10x4x2.3mf) |
| Point down | Smooth | Hexagons | [3 mm](projects/DiceBox_V28_PointDown_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_PointDown_None_Hexagons_10x4x2.3mf) |
| Point down | Smooth | Blank | [3 mm](projects/DiceBox_V28_PointDown_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V28_PointDown_None_None_10x4x2.3mf) |

[STL and fit STEP exports](cad/exports/v28/) · [CAD build instructions](cad/README.md).
The exterior appearance is unchanged from V26, so its closed-case renders
remain representative. All 24 full projects and four fit projects passed
digital geometry, assembly, dice insertion, magnet, archive and plate
checks. The unchanged 0.20 mm layer profile retains pauses at 15.8 mm
(base) and 13.0 mm (lid). These are unsliced and physically untested;
print the D4 test first.

## V27 — square-corner alignment study (experimental)

This archived prototype (not the current default) tests zero outer vertical chamfer,
retaining the original top/bottom bevels, 4.03 mm internal register, flat-base
D4 and the contoured mating seam. It is not a new selectable design option.

![V27 square-corner prototype](renders/V27-SquareStudy-Overview.jpg)

[Corner close-up](renders/V27-SquareStudy-Corner.jpg) ·
[End / lid alignment](renders/V27-SquareStudy-End.jpg) ·
[Roof from above](renders/V27-SquareStudy-Roof.jpg) ·
[V26 2.5 mm chamfer, same close-up angle](renders/V26-Chamfer-Comparison.jpg)

- The long faces have 33 columns (5.455 mm across flats); the ends have
  six (5.500 mm). This is a 0.83% pitch difference on the vertical faces.
  All four vertical edges bisect a cell on alternating rows.
- The short-end roof pattern changes orientation through a Voronoi transition
  over four columns, rather than twisting the whole roof. Some cells near the
  transition are not regular hexagons. The roof and wall groove peak positions
  agreed at every one of 78 measured edge crossings (0.005 mm sample step in
  the pre-boolean texture meshes). The bevel still compresses the end cells
  toward the roof.
- The nominal 0.18 mm zigzag seam opens locally to 0.44 mm near sharp corners
  for lateral fit clearance; the middle of each short end stays at 0.18 mm.
  Both projects passed the aligned assembly, ±0.23 mm lateral shift, vertical
  removal, die insertion, pocket, magnet, project and plate checks. 60 probes
  around the ends found a maximum gap error of 0.005 mm and maximum groove
  centre error of 0.189 mm. This is digital verification only, not a sliced or
  physically printed fit result.

| All-hexagon V27 prototype | Print project |
| --- | --- |
| 10 × 3 × 2 mm magnets | [3MF](projects/DiceBox_V27_SquareStudy_FlatBase_Hexagons_Hexagons_10x3x2.3mf) |
| 10 × 4 × 2 mm magnets | [3MF](projects/DiceBox_V27_SquareStudy_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |

Rebuild with `python cad/square_study.py`. The separate study export folder
is [cad/exports/square-study](cad/exports/square-study), with both STL pairs
and the unchanged sizing references.

## V26 — compact corners and flat-base D4

![V26 default box: hexagonal sides and Lorean top](renders/V26-Default.jpg)

**V26 defaults (superseded by V28):** 2.5 mm outer chamfers, level flat-base D4, hexagonal sides,
and Lorean top. The point-down D4, smooth sides, and blank or hexagonal top
are still selectable. The outer chamfer is now constant through the height,
eliminating the broad V25 shoulder. The internal 4.03 mm register,
calibrated die placements, magnets, thumb opening and 180 × 33 × 29.6 mm
enclosure remain unchanged. The honeycomb uses 76 columns around the wall;
the 0.18 mm zigzag join opens very slightly to 0.24 mm at the short ends.
The top-to-side groove phase differs by about 0.12 mm along the long roof
edges on the fully hexagonal version.

[Default flat-base D4 seated](renders/V26-D4-FlatBase.jpg) · [D4 detail](renders/V26-D4-FlatBase-Detail.jpg) · [Point-down alternative](renders/V26-D4-PointDown.jpg)

[Hexagonal top](renders/V26-Hexagons.jpg) · [Corner close-up](renders/V26-Corner-Detail.jpg) · [Blank top](renders/V26-Hexagon-Sides.jpg) · [Smooth](renders/V26-Smooth.jpg) · [Smooth / Lorean](renders/V26-Smooth-Lorean.jpg) · [Smooth / hexagonal top](renders/V26-Smooth-Hexagons.jpg)

### V26 print projects

Choose either magnet size. The first row is the default in source and
the live preview; the remaining 11 configurations are also prebuilt.

| D4 | Outside | Top | 10 × 3 × 2 mm | 10 × 4 × 2 mm |
| --- | --- | --- | --- | --- |
| **Flat base** | **Hexagons** | **Lorean** | [3 mm](projects/DiceBox_V26_FlatBase_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_FlatBase_Hexagons_Lorean_10x4x2.3mf) |
| Flat base | Hexagons | Hexagons | [3 mm](projects/DiceBox_V26_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| Flat base | Hexagons | Blank | [3 mm](projects/DiceBox_V26_FlatBase_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_FlatBase_Hexagons_None_10x4x2.3mf) |
| Flat base | Smooth | Lorean | [3 mm](projects/DiceBox_V26_FlatBase_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_FlatBase_None_Lorean_10x4x2.3mf) |
| Flat base | Smooth | Hexagons | [3 mm](projects/DiceBox_V26_FlatBase_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_FlatBase_None_Hexagons_10x4x2.3mf) |
| Flat base | Smooth | Blank | [3 mm](projects/DiceBox_V26_FlatBase_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_FlatBase_None_None_10x4x2.3mf) |
| Point down | Hexagons | Lorean | [3 mm](projects/DiceBox_V26_PointDown_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_PointDown_Hexagons_Lorean_10x4x2.3mf) |
| Point down | Hexagons | Hexagons | [3 mm](projects/DiceBox_V26_PointDown_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_PointDown_Hexagons_Hexagons_10x4x2.3mf) |
| Point down | Hexagons | Blank | [3 mm](projects/DiceBox_V26_PointDown_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_PointDown_Hexagons_None_10x4x2.3mf) |
| Point down | Smooth | Lorean | [3 mm](projects/DiceBox_V26_PointDown_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_PointDown_None_Lorean_10x4x2.3mf) |
| Point down | Smooth | Hexagons | [3 mm](projects/DiceBox_V26_PointDown_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_PointDown_None_Hexagons_10x4x2.3mf) |
| Point down | Smooth | Blank | [3 mm](projects/DiceBox_V26_PointDown_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V26_PointDown_None_None_10x4x2.3mf) |


### Fit tests

Print the [flat-base D4-only test](projects/DiceBox_V26_FlatBase_D4Only.3mf)
before committing to a complete case if the flat-base D4 fit is untested.
The [point-down D4-only test](projects/DiceBox_V26_PointDown_D4Only.3mf) and
[six separate holders for the full set](projects/DiceBox_V26_FlatBase_Fit.3mf)
are also available. The point-down seating calibration and flat-base D4 tool
are unchanged from V25. The fit tests are unsliced and use no magnets or pauses.

[Full-case and fit STL/STEP exports](cad/exports/v26/) · [CAD build, validation and live preview instructions](cad/README.md).

All 24 full projects and the three fit projects passed digital checks,
including the end/corner seam, 0.23 mm lateral displacement, vertical
opening, dice insertion, the existing pocket geometry (including the
flat-base D4), magnet cavities, plate positions and 3MF archive checks.
The 0.20 mm layer profile and pauses at 15.8 mm (base) and 13.0 mm (lid)
are retained. Physical print/toolpath verification has not yet been done.

## V25 corner study — experimental smaller chamfers

![Side-by-side comparison of all three chamfers](renders/CornerStudy-Comparison.jpg)

[Original 4.03 mm detail](renders/CornerStudy-4p03-Detail.jpg) · [2.5 mm detail](renders/CornerStudy-2p5-Detail.jpg) · [1.5 mm detail](renders/CornerStudy-1p5-Detail.jpg)

The V25 corner widens from a nominal 4.03 mm at the join to a horizontal
diagonal face width of 11.54 mm at the shoulder. The study removes that
wide shoulder while keeping the top/bottom X/Y bevel insets, the original
internal lip, die pockets, magnet cavities, thumb grip and overall size.
The two compact profiles have a constant chamfer at every height. Their
side pattern keeps regular spacing along the central long panels and
absorbs the remaining bevel distortion in narrower corner transitions.
The circumference uses 76 whole columns for both candidates to keep both
long roof edges and the zigzag seam in phase.

| CAD measure | V25 4.03 mm | 2.5 mm | 1.5 mm |
| --- | ---: | ---: | ---: |
| Widest horizontal diagonal corner face | 11.54 mm | 3.54 mm | 2.12 mm |
| Horizontal chamfer scale relative to seam | 1–2.02× | 1× | 1× |
| Long-side transition length at each end | 9.90 mm | 7.70 mm | 7.70 mm |
| Actual lattice pitch | 5.481 mm | 5.528 mm | 5.559 mm |
| Sampled top/side groove phase shift | 0.20 mm | 0.12 mm | 0.08 mm |
| Nominal external seam gap, long side / end | 0.18 / 0.18 mm | 0.18 / 0.24 mm | 0.18 / 0.36 mm |

Extra clearance tapers in over the last 10 mm of each end, maintaining
the original 0.18 mm seam along the long sides. The 2.5 mm version is the
recommended compromise: the shoulder distortion is eliminated without the
sharper corner and wider end clearance of the 1.5 mm option. Some distortion
at the roof/chamfer and short-end transitions remains.

### Experimental print projects

Both the top and sides are hexagonal. Both D4 orientations and both
embedded magnet sizes are provided. These are separate studies; the normal
V25 generator and all original projects remain unchanged.

| Chamfer | D4 | 10 × 3 × 2 mm | 10 × 4 × 2 mm |
| --- | --- | --- | --- |
| 2.5 mm | Point down | [3 mm](projects/DiceBox_V25_Corner2p5_PointDown_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_Corner2p5_PointDown_Hexagons_Hexagons_10x4x2.3mf) |
| 2.5 mm | Flat base | [3 mm](projects/DiceBox_V25_Corner2p5_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_Corner2p5_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| 1.5 mm | Point down | [3 mm](projects/DiceBox_V25_Corner1p5_PointDown_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_Corner1p5_PointDown_Hexagons_Hexagons_10x4x2.3mf) |
| 1.5 mm | Flat base | [3 mm](projects/DiceBox_V25_Corner1p5_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_Corner1p5_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |

[STL exports](cad/exports/corner-study/) · [Rebuild and verify](cad/README.md#corner-study)

All eight candidate projects passed digital mesh, assembly, 0.23 mm
lateral displacement, vertical opening, dice insertion, magnet-pocket
and plate/3MF checks. End/corner seam samples had maximum groove-centre
deviation of 0.119 mm and 0.126 mm respectively at 0.55 mm inward from the
perimeter. The original V25 hexagonal meshes were regenerated without
geometric change and all 24 V25 projects passed the existing verifier.
The geometry has not been physically printed or sliced; inspect toolpaths
at the corners and the magnet pauses before printing.

## V25 — continuous honeycomb and hidden zigzag seam

![Continuous honeycomb](renders/V25-Continuous.jpg)

[Close-up of the join](renders/V25-Seam-detail.jpg) · [Partially open](renders/V25-Seam-open.jpg) · [Two-tone view](renders/V25-Two-tone.jpg)

The side honeycomb follows a common lattice with the top honeycomb when both
are selected. Both long top edges use matching lattice phase (the sampled groove
profiles differ by about 0.20 mm, less than one 0.4 mm nozzle width), and the
central top rows retain regular spacing; the small corrective compression is confined to
the outer edge rows. Short-end and chamfer transitions remain distorted
because a flat hexagonal lattice cannot wrap all the edges of this shape
without adjustment. The original plain/Lorean top choices remain available.

For hexagon sides, the external join traces the border between two hexagon
rows instead of crossing their faces. It has approximately 1.58 mm total
peak-to-trough height and 0.18 mm vertical clearance hidden in the V-groove.
A narrow outer band transfers between lid and base, with clearance behind the
teeth. The original concealed alignment lip, thumb opening, enclosure
dimensions, dice seats and magnet pockets are unchanged. Smooth sides retain
the original flat seam. All three design options remain independent.

All 24 3MFs passed digital checks for assembled clearance, lateral offsets of
0.23 mm, vertical lifting, dice insertion, magnet safeguards, and unchanged
0.2 mm printer settings and pause heights (15.8 mm base / 13.0 mm lid).
The seam is also checked on both long sides, and top/side groove phase on
both top edges. Physical layer paths, seam quality and fit are not yet verified; inspect
the narrow teeth and the first layer of the honeycomb roof in Bambu Studio.

### V25 ready-to-slice print projects

| D4 | Outside | Top | 10 × 3 × 2 mm | 10 × 4 × 2 mm |
| --- | --- | --- | --- | --- |
| Point down | Smooth | Blank | [3 mm](projects/DiceBox_V25_PointDown_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_PointDown_None_None_10x4x2.3mf) |
| Point down | Smooth | Hexagons | [3 mm](projects/DiceBox_V25_PointDown_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_PointDown_None_Hexagons_10x4x2.3mf) |
| Point down | Smooth | Lorean | [3 mm](projects/DiceBox_V25_PointDown_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_PointDown_None_Lorean_10x4x2.3mf) |
| Point down | Hexagons | Blank | [3 mm](projects/DiceBox_V25_PointDown_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_PointDown_Hexagons_None_10x4x2.3mf) |
| Point down | Hexagons | Hexagons | [3 mm](projects/DiceBox_V25_PointDown_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_PointDown_Hexagons_Hexagons_10x4x2.3mf) |
| Point down | Hexagons | Lorean | [3 mm](projects/DiceBox_V25_PointDown_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_PointDown_Hexagons_Lorean_10x4x2.3mf) |
| Flat base | Smooth | Blank | [3 mm](projects/DiceBox_V25_FlatBase_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_FlatBase_None_None_10x4x2.3mf) |
| Flat base | Smooth | Hexagons | [3 mm](projects/DiceBox_V25_FlatBase_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_FlatBase_None_Hexagons_10x4x2.3mf) |
| Flat base | Smooth | Lorean | [3 mm](projects/DiceBox_V25_FlatBase_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_FlatBase_None_Lorean_10x4x2.3mf) |
| Flat base | Hexagons | Blank | [3 mm](projects/DiceBox_V25_FlatBase_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_FlatBase_Hexagons_None_10x4x2.3mf) |
| Flat base | Hexagons | Hexagons | [3 mm](projects/DiceBox_V25_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| Flat base | Hexagons | Lorean | [3 mm](projects/DiceBox_V25_FlatBase_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V25_FlatBase_Hexagons_Lorean_10x4x2.3mf) |


[Standalone D4 flat-base fit test](projects/DiceBox_V25_FlatBase_D4Only.3mf) — geometrically unchanged from V24. [STL](cad/exports/v25/fit-separate/D4_FlatBase.stl) · [STEP](cad/exports/v25/fit-separate/V25_FlatBase_D4Only_STEP.zip).

[CAD instructions](cad/README.md). The V24 and earlier revisions below are retained for comparison.


## V24 — uniform hexagons and selectable design

![Lorean lid](renders/V24-Lorean.jpg)

![Hexagon lid](renders/V24-Hexagons.jpg)

[Side detail](renders/V24-Side-detail.jpg) · [Flat-base D4 seated](renders/V24-Flat-base.jpg)

[Completely smooth](renders/V24-Smooth.jpg) · [Smooth sides, hexagon top](renders/V24-Smooth-Hexagons.jpg) · [Smooth sides, Lorean top](renders/V24-Smooth-Lorean.jpg) · [Hexagon sides, blank top](renders/V24-Hexagon-Sides.jpg)

Keep the 180 × 33 × 29.6 mm enclosure, calibrated dice positions, centred
seam, original scoop and embedded magnet pockets. The long-side honeycomb
now uses fixed anchors, with deformation confined to corner transitions
of roughly two cells. Rows use actual developed bevel height. The optional
hexagon roof is recessed 0.45 mm into the existing lid, with a narrow edge
fade; it is a separate lattice from the side pattern.

Three independent design choices: D4 orientation, outside texture, and
top design. See [CAD instructions](cad/README.md) for all 12 combinations.
Both magnet widths have identical layer-pause positions to V23.

### Ready-to-slice print projects

| D4 | Outside | Top | 10 × 3 × 2 mm | 10 × 4 × 2 mm |
| --- | --- | --- | --- | --- |
| Point down | Smooth | Blank | [3 mm](projects/DiceBox_V24_PointDown_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_PointDown_None_None_10x4x2.3mf) |
| Point down | Smooth | Hexagons | [3 mm](projects/DiceBox_V24_PointDown_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_PointDown_None_Hexagons_10x4x2.3mf) |
| Point down | Smooth | Lorean | [3 mm](projects/DiceBox_V24_PointDown_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_PointDown_None_Lorean_10x4x2.3mf) |
| Point down | Hexagons | Blank | [3 mm](projects/DiceBox_V24_PointDown_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_PointDown_Hexagons_None_10x4x2.3mf) |
| Point down | Hexagons | Hexagons | [3 mm](projects/DiceBox_V24_PointDown_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_PointDown_Hexagons_Hexagons_10x4x2.3mf) |
| Point down | Hexagons | Lorean | [3 mm](projects/DiceBox_V24_PointDown_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_PointDown_Hexagons_Lorean_10x4x2.3mf) |
| Flat base | Smooth | Blank | [3 mm](projects/DiceBox_V24_FlatBase_None_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_FlatBase_None_None_10x4x2.3mf) |
| Flat base | Smooth | Hexagons | [3 mm](projects/DiceBox_V24_FlatBase_None_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_FlatBase_None_Hexagons_10x4x2.3mf) |
| Flat base | Smooth | Lorean | [3 mm](projects/DiceBox_V24_FlatBase_None_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_FlatBase_None_Lorean_10x4x2.3mf) |
| Flat base | Hexagons | Blank | [3 mm](projects/DiceBox_V24_FlatBase_Hexagons_None_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_FlatBase_Hexagons_None_10x4x2.3mf) |
| Flat base | Hexagons | Hexagons | [3 mm](projects/DiceBox_V24_FlatBase_Hexagons_Hexagons_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_FlatBase_Hexagons_Hexagons_10x4x2.3mf) |
| Flat base | Hexagons | Lorean | [3 mm](projects/DiceBox_V24_FlatBase_Hexagons_Lorean_10x3x2.3mf) | [4 mm](projects/DiceBox_V24_FlatBase_Hexagons_Lorean_10x4x2.3mf) |


- [D4 flat-base standalone test](projects/DiceBox_V24_FlatBase_D4Only.3mf)
- [D4 test STL](cad/exports/v24/fit-separate/D4_FlatBase.stl)
- [D4 test STEP](cad/exports/v24/fit-separate/V24_FlatBase_D4Only_STEP.zip)

All 24 projects (12 design combinations, each with two magnet presets)
passed mesh, assembled clearance, dice insertion,
magnet-pocket and print-project checks. The flat-base D4 fixture also passed
digital geometry and plate checks. Projects are unsliced and not physically
tested. Check the top pattern's first layers and pause markers in Bambu Studio.
Older sections below are historical; to reproduce a revision, check out its
Git commit rather than using obsolete CLI flags with V24.


## V23 — continuous honeycomb texture

![V23 front and end](renders/V23-Honeycomb-Front.jpg)

[Rear view](renders/V23-Honeycomb-Back.jpg) · [Corner detail](renders/V23-Honeycomb-Corner.jpg) · [End detail](renders/V23-Honeycomb-End.jpg)

V23 engraves a continuous honeycomb into the existing compact V22 box.
The circumference is filled with an integer number of cells (5.481 mm
across flats at the centre seam), 1.1 mm V-grooves, and 0.45 mm maximum
horizontal depth. The lattice continues over the chamfered corners and
both ends, and aligns between the base and assembled lid. Grooves fade
over 0.9 mm beside the thin mating seam and 0.7 mm beside each print-bed
face. The top engraving, bottom face, original thumb scoop and hidden
mating surfaces are retained. The hexagons distort naturally on the bevels.

**180 × 33 × 29.6 mm**, same V22 calibrated pockets and magnet locations.
Digital verification found no pocket changes, no collisions, intact
magnet cavities and a minimum sampled lid rim thickness of 0.80 mm.
The 0.20 mm layer pause markers remain **15.8 mm base, 13.0 mm lid**.
The V23 projects are unsliced; confirm layer paths, wall thickness and
the magnet pauses in Bambu Studio. Physical texture quality has not been tested.

- [Full box – 10 × 3 × 2 mm magnets](projects/Lorean_V23_CAD_10x3x2.3mf)
- [Full box – 10 × 4 × 2 mm magnets](projects/Lorean_V23_CAD_10x4x2.3mf)
- [Six-holder fit test](projects/Lorean_V23_CAD_Fit.3mf) — identical V22 fit geometry; no reprint needed solely for texture.
- [Native STEP archive](cad/exports/v23/Lorean_V23_CAD_STEP.tar.xz)

Rebuild using `python cad/build.py`, `python cad/package.py`,
`python cad/verify_v23.py`. Edit `texture_cell`, `texture_width`,
`texture_depth` and the fade distances in `cad/parameters.py`.
Set `honeycomb=False` to restore the V22 smooth exterior. The texture
is real B-rep geometry, not a material or image map; allow extra CAD
rebuild time. The V22 design remains reproducible via `--legacy-v22`.


## V22 — more space between the D4 and D6

![V22 seated dice from above](renders/V22-CAD-Top.png)
![V22 seated dice, angled](renders/V22-CAD-Angle.png)

The compact 180 × 33 × 29.6 mm box is unchanged. Move only the D4
1 mm towards the left end; its projected gap to the D6 grows from 1.98
to 2.98 mm. Its end clearance is 10.08 mm. The nominal D4 point is now
0.58 mm from the inner lid end wall; a full 2 mm shift would intersect
the wall. The D4 seat remains point-down, with unchanged shape and depth.
The lid, engraving, magnets, lip, thumb grip, all other pockets and magnet
pause markers remain exactly as in V21. Check actual D4 fit and clearance
before committing to the full print.

- [Full box – 10 × 3 × 2 mm magnets](projects/Lorean_V22_CAD_10x3x2.3mf)
- [Full box – 10 × 4 × 2 mm magnets](projects/Lorean_V22_CAD_10x4x2.3mf)
- [Six-holder fit test](projects/Lorean_V22_CAD_Fit.3mf) — same individual
  holder geometry as V21; no reprint needed solely for this change.
- [Native base STEP files](cad/exports/v22/Lorean_V22_CAD_STEP.zip)
  and [unchanged V21 lid STEP files](cad/exports/v21/Lorean_V21_CAD_STEP.zip)
- [Empty base, above](renders/V22-CAD-Empty-Top.png)

Build with `python cad/build.py --legacy-v22 --reuse-v21-lid`, package with
`python cad/package.py --legacy-v22`, verify with `python cad/verify_v22.py`.
Pause markers remain **15.8 mm base, 13.0 mm lid** at 0.20 mm layers.

## V21 — compact Copper Crown dice box

![V21 seated dice from above](renders/V21-CAD-Top.png)
![V21 seated dice, angled](renders/V21-CAD-Angle.png)

Closed size **180 × 33 × 29.6 mm** (34.1% smaller bounding volume than V20).
The seven calibrated V20 cavities are translated, not scaled or rotated.
The full projected D4 and D20 end clearances are 11.08 and 11.09 mm respectively.
The centre seam, thumb opening and alignment lip are retained. The lid roof
is 2.8 mm thick and the 0.6 mm recessed Copper Crown art is uniformly scaled
to 80% to fit the compact face.

Both 10 × 3 × 2 and 10 × 4 × 2 magnet versions retain four concealed
cavities per half; magnet centres are moved inward to protect the corner walls.
New pause markers for 0.20 mm layers: **15.8 mm base, 13.0 mm lid**.
Verify the pauses and cavity roofs in Bambu Studio Preview before printing.

- [Full box – 10 × 3 × 2 mm magnets](projects/Lorean_V21_CAD_10x3x2.3mf)
- [Full box – 10 × 4 × 2 mm magnets](projects/Lorean_V21_CAD_10x4x2.3mf)
- [Six-holder fit test](projects/Lorean_V21_CAD_Fit.3mf) — identical V20
  contact geometry and test height. No need to reprint unaffected holders.
- [Native STEP files (base and lid)](cad/exports/v21/Lorean_V21_CAD_STEP.zip)
- [Individual fit-holder STEP files](cad/exports/v21/fit-separate/Lorean_V21_Fit_STEP.zip)
- [Empty base, above](renders/V21-CAD-Empty-Top.png) · [Closed lid](renders/V21-CAD-Closed.png)

V21 preserves the V20 nominal lid clearances, including the 0.1 mm CAD
reference clearance at the D10/percentile. The intended real-dice headroom
is 0.6 mm. The closest modelled dice (D4/D6) have about 1.8 mm gap in X;
check both actual dice and removal before committing to the final box.
The physical fit and magnetic holding force remain untested in V21.
Verify digitally with `python cad/verify_v21.py` and `python cad/verify_fit_test.py`.
Fit tests retain their 22 mm target height above the test bed.

## V20 — second physical fit corrections

![V20 calibrated base](renders/V20-CAD-Top.png)

Following the second test print:

- Raise D10 and its matching percentile pocket **0.5 mm**.
- Raise D20 **1.0 mm**.
- Retain all other seat depths, die shapes, widths, positions and orientations,
  including the V19 D20 half-turn.

The separate fit holders retain their common bed reference. The real-dice
target is still 22.0 mm above the test bed (0.6 mm intended lid clearance).
The CAD reference D10 and percentile now have 0.1 mm nominal lid clearance
because of their calibrated rise; physical feedback, not the idealized die
models, is the basis for the correction. Check both real D10s against the
target height and lid closure; the percentile shares the D10 adjustment.

- [Six-holder fit test](projects/Lorean_V20_CAD_Fit.3mf) — select just D10 and D20 for a quick final check.
- [Full box – 10 × 3 × 2 mm magnets](projects/Lorean_V20_CAD_10x3x2.3mf)
- [Full box – 10 × 4 × 2 mm magnets](projects/Lorean_V20_CAD_10x4x2.3mf)
- [Native base STEP files](cad/exports/v20/Lorean_V20_CAD_STEP.zip)
- [Individual fit holder STEP files](cad/exports/v20/fit-separate/Lorean_V20_Fit_STEP.zip)

![V20 open box](renders/V20-CAD-Case.png)

![V20 fit holders](renders/V20-CAD-Fit.png)

The lid, magnet pockets, pause markers and outer geometry are unchanged.
The digital checks verify the exact +0.5/+1.0 mm contact-surface shifts,
unchanged other geometry, print-plate bounds and lid collision clearance
for the representative CAD dice. The revised seats still require physical
confirmation. Verify with `python cad/verify_v20.py` and
`python cad/verify_fit_test.py`.

## V19 — D20 half-turn

![V19 pocket orientation from above](renders/V19-CAD-Top.png)

D20 alone is rotated 180 degrees around its vertical centre axis, reversing
the triangular floor orientation. It retains the calibrated dimensions,
depth, centre position and longitudinal symmetry. All other pockets,
external case geometry, lid, alignment and pause markers are unchanged.
The nearest web at 0.15 mm below the rim remains 3.61 mm wide.

- [Six-holder fit test](projects/Lorean_V19_CAD_Fit.3mf)
- [Full box – 10 × 3 × 2 mm magnets](projects/Lorean_V19_CAD_10x3x2.3mf)
- [Full box – 10 × 4 × 2 mm magnets](projects/Lorean_V19_CAD_10x4x2.3mf)
- [Native base STEP files](cad/exports/v19/Lorean_V19_CAD_STEP.zip)
- [Individual fit holder STEP files](cad/exports/v19/fit-separate/Lorean_V19_Fit_STEP.zip)

![D20 close-up](renders/V19-CAD-D20.png)

`flip_d20` in [parameters.py](cad/parameters.py) controls the half-turn.
All V18 files remain available; the fit calibration itself is unchanged.
Verify the physical fit if not already tested before committing to the full
box. Digital revision check: `python cad/verify_v19.py`.

## V18 — symmetric, point-left dice pockets

![V18 pocket orientation from above](renders/V18-CAD-Top.png)

The seven pocket styles are arranged symmetrically along the box's long
centreline. The D4, D8, D10, percentile, D12 and D20 each have a point
facing the D4 end; the square D6 remains aligned with the case sides.
All V17 calibrated die sizes, facet angles and Z depths are retained.
The actual mouth outlines are mirrored across the centreline; the
smallest separating wall at 0.15 mm below the rim is 4.09 mm.
The lid, outer shell, alignment lip, magnets and pauses are unchanged.

- **[V18 separate fit test](projects/Lorean_V18_CAD_Fit.3mf)** — six independent holders; 22 mm seated height target; same fit geometry as V17, rotated.
- [Full box – 10 × 3 × 2 mm magnets](projects/Lorean_V18_CAD_10x3x2.3mf)
- [Full box – 10 × 4 × 2 mm magnets](projects/Lorean_V18_CAD_10x4x2.3mf)
- [Native base STEP files](cad/exports/v18/Lorean_V18_CAD_STEP.zip)
- [Individual fit holders (STEP)](cad/exports/v18/fit-separate/Lorean_V18_Fit_STEP.zip)

![V18 open box](renders/V18-CAD-Case.png)

![V18 separate fit holders](renders/V18-CAD-Fit.png)

Fit-test holders are rotated to match the case; the old group boundary
has been removed so the D20 maintains a continuous outer wall. Orientation
does not require a new size calibration, but the V17 measured-height
corrections remain provisional pending the physical test. Print the fit test
before the full box if that has not yet been done.

Rebuild the archived V18 with `python cad/build.py --legacy-v18 --reuse-v16-lid`, then
`python cad/package.py --legacy-v18`. Verify with `python cad/verify_v18.py` and
`python cad/verify_fit_test.py --legacy-v18`. Prior V17 files remain available.

## V17 — calibrated to the first physical fit test

**[Print this six-holder fit test](projects/Lorean_V17_CAD_Fit.3mf)**

![V17 calibrated fit holders](renders/V17-CAD-Fit.png)

The D4 with no point/edge relief won the comparison. The remaining five
holder designs are resized using Karl's observed fit. Amounts are total
reductions in the largest nominal horizontal span, not per-side reductions;
die geometry is scaled proportionally to retain its facet angles.

| Die | Width reduction | Seating-depth correction |
|---|---:|---:|
| D4 | 0 mm | 1.9 mm deeper; plain seat |
| D6 | 1.8 mm | — |
| D8 | 1.5 mm | — |
| D10 / percentile | 1.5 mm | — |
| D12 | 0.5 mm | — |
| D20 | 0.5 mm | 1.1 mm deeper, provisional |

All six holders now use the same bed reference (5.8 mm above the full
case bottom) and the same rim height (11.8 mm). Target actual seated die tops
are **22.0 mm above the print bed**. That corresponds to 0.6 mm lid headroom
in the full case. The prior D4 top was 21.5 mm on the original 8.2 mm
reference, and the D20 top was 22.5 mm on the 6.4 mm reference; correcting
their full-case tops to 27.8 mm gives the 1.9 and 1.1 mm depth adjustments.
The D20 correction is an estimate after resizing; real dice can seat
differently, and the unmeasured dice still use nominal heights.

Test each die, including both D10s, for lateral play, ease of removal and
seated height from the same flat table. Report the heights for all seven dice.
The new test contains 16.88 cm³ of solid geometry (slightly more than the
previous seven-holder test because of the shared floor datum); actual
filament use and time depend on slicing. The print profile is unchanged.

### V17 full box (wait for the second fit test before printing)

- [10 × 3 × 2 mm magnets](projects/Lorean_V17_CAD_10x3x2.3mf)
- [10 × 4 × 2 mm magnets](projects/Lorean_V17_CAD_10x4x2.3mf)
- [Native base STEP files](cad/exports/v17/Lorean_V17_CAD_STEP.zip)
- [Individual fit holders (STEP)](cad/exports/v17/fit-separate/Lorean_V17_Fit_STEP.zip)

The lid, exterior, alignment, thumb opening and magnet cavities are unchanged.
The default lid STEP remains in the V16 native CAD archive. As before, confirm
magnet pauses at 17.4 mm (base) and 14.6 mm (lid) in Bambu Studio.
Physical fit of the calibrated revision is not yet verified.

Edit [parameters.py](cad/parameters.py). Rebuild only the previous test with
`python cad/fit_test.py --legacy-v17`; the default live preview now shows V18.

## V16 native CAD edition (build123d)

The [parametric V16 rebuild](cad/README.md) generates the case, both magnetic
closures, the seven fitted pockets, Copper Crown engraving and ultralight test
as native OpenCascade solids without using an STL as input. Edit
[the dimensions](cad/parameters.py) and regenerate the design. The existing
mesh-derived V16 below is unchanged.

![Native CAD edition](renders/V16-CAD-Fitted.png)

- [Native STEP archive](cad/exports/Lorean_V16_CAD_STEP.tar.xz)
- [Previous CAD fit test – seven separate holders](projects/Lorean_V16_CAD_Fit_Separate.3mf)
- [Previous connected CAD ultralight fit test](projects/Lorean_V16_CAD_Fit_Ultra.3mf)
- [CAD – 10 × 3 × 2 mm magnets](projects/Lorean_V16_CAD_10x3x2.3mf)
- [CAD – 10 × 4 × 2 mm magnets](projects/Lorean_V16_CAD_10x4x2.3mf)

The CAD version's external profiles are a cleaned-up parametric reconstruction,
and its internal lid ceiling is flat at the existing clearance datum.
This archived edition was used for the first physical fit test; see V17 above.

### V16 fit test — separate holders

![Seven independent holders](renders/V16-CAD-Fit-Separate.png)

- No connecting bridges. Each holder is independently selectable and reprintable.
- One shared D10/percentile holder; test both dice in it.
- Two point-down D4 holders: the existing relieved seat (left) and a plain
  triangular seat without the point or edge reliefs (right). Both have the
  same outer mask, depth, supporting faces and mouth bevel.
- D6, D8, D12 and D20 retain their original seats and heights.
- Solid volume is 15.38 cm³, 12.9% less than the previous CAD ultralight
  test. Maximum height is still 11.2 mm. The A1 mini PLA 0.20 mm profile is
  unchanged, with no magnets or pauses; sliced time and filament are not measured.
- [Individual native STEP solids](cad/exports/fit-separate/Lorean_V16_Fit_Separate_STEP.zip)
  and [STL files](cad/exports/fit-separate/).

![D4 comparison: relief on left, plain on right](renders/V16-CAD-Fit-D4-Comparison.png)

Compare the same D4 in each holder, checking seating height and ease of removal.
The plain seat has no extra point/ridge allowance and may bind with real dice
or printer tolerances. Test both D10s separately in the shared holder. The V16 full
box remains archived; V17 adopts the preferred plain D4.

Rebuild the archived fit test: `python cad/fit_test.py --legacy-v16`. Verify with
`python cad/verify_fit_test.py --legacy-v16`; live preview: `python cad/preview.py --part fit --watch`.

## V16 · Lorean’s Copper Crown

[Print the ultralight fit test first](projects/Lorean_V16_Fit_Ultra.3mf) · [Open the iPhone preview](renders/V16-Lorean.usdz) · [Inspect the engraving](renders/Lorean-Crown-Detail.png)

![Copper Crown exterior](renders/Lorean-Crown.png)
![Flat V16 base and engraved lid](renders/V16-Fitted.png)

The one-piece PLA base has seven shaped pockets in one flat surface. The D4 sits point-down on three sloping faces. There are no finger scoops, liners or removable inserts. The shallow external thumb grip, centred seam and alignment lip remain. The V11 engraved lid is unchanged. Copper and dark teal illustrate separate filament choices.

### A1 mini projects

| File | Contents |
|---|---|
| [Ultralight fit test](projects/Lorean_V16_Fit_Ultra.3mf) | Fast PLA settings, tapered pockets, no magnets or pauses |
| [Lightweight fit test](projects/Lorean_V16_Fit_Lite.3mf) | Two compact pocket sets, no magnets or pauses |
| [Original height gauge test](projects/Lorean_V16_Fit_Test.3mf) | Two ruler gauges on one plate, no magnets or pauses |
| [10 × 3 × 2 mm](projects/Lorean_V16_10x3x2.3mf) | Base on plate 1, lid on plate 2, eight magnets |
| [10 × 4 × 2 mm](projects/Lorean_V16_10x4x2.3mf) | Base on plate 1, lid on plate 2, eight magnets |

Open as a project in Bambu Studio. With 0.20 mm layers, verify the pause markers at **17.4 mm for the base** and **14.6 mm for the lid** before slicing and check the toolpaths before printing. See [Printing](#printing) for polarity and insertion.

### Ultralight fit test

![Ultralight pocket test](renders/V16-FitUltra-Empty.png)

A separate faster V16 fit test preserves the same seven contact surfaces and reference floor planes.
It keeps the 0.20 mm layer height and 0.4 mm nozzle of the full box. The nominal
margin around the cavity is reduced to 1 mm, and the outside of each foot is
tapered over its bottom 3 mm. This avoids unsupported hollow ceilings. The
two groups are connected by 0.8 mm high, 4 mm wide bridges and placed closer
together on the single plate. No magnet cavities or insertion pauses.

- Solid geometry volume: 17.66 cm³ vs 22.82 cm³ for the lightweight test
  (22.6% less), or 54.91 cm³ for the original height gauge (67.8% less).
- Maximum height is unchanged at 11.2 mm (56 layers at 0.2 mm).
- Faster process: two walls, 5% rectilinear infill, three top and bottom layers,
  0.6 mm top shell thickness, supports off. Speeds and filament profile unchanged.
- Mesh, cavity contact surfaces, representative dice, plate bounds and
  geometric 0.2 mm layer overhang checks passed. Actual extrusion paths,
  sliced time and filament use have not been measured. Check Bambu Studio
  Preview and ensure the first layers have adequate adhesion before printing.

The tapered foot replaces the proposed hollow underside: small internal
recesses would add perimeter paths and little material saving. Use the same
fit and height checks as the lightweight test. Do not use the faster profile
for the final magnet-equipped box.

Rebuild:
```sh
python3 build_fit_ultra.py
python3 package_fit_ultra.py
DICE_FIT_ULTRA=1 blender -b --python studio_fit_lite.py
```

### Lightweight fit test

![Lightweight pocket test](renders/V16-FitLite-Empty.png)

The smaller test removes the tall ruler stops, cuts away unused perimeter material and links the pockets with 1.2 mm floor-level bridges. The original seating surfaces are preserved. Both groups keep their original vertical reference planes. There is no change to the full V16 box.

- Solid geometry volume drops from 54.9 to 22.8 cm³ (58% less).
- Maximum part height drops from 22 to 11.2 mm (49% lower, 56 instead of 110 layers at 0.2 mm).
- 1.6 mm nominal material beyond the cavity outlines, subject to the original tray's edges.
- Use the included PLA setup for consistent fit. The actual slicer time and filament savings depend on infill and toolpaths.

Place all seven dice and check seating and removal. Without the ruler stops, the original height-gauge test is still the simplest way to directly check lid clearance. Alternatively, measure the top of each seated die from the flat table: target heights are 19.6 mm on the D4/D6/D8 group and 21.4 mm on the remaining group.

Rebuild the compact test from the checked-in V16 gauges:

~~~sh
python3 build_fit_lite.py
python3 package_fit_lite.py
blender -b --python studio_fit_lite.py
~~~

### Checking the fit with the original ruler gauges

Place the D4, D6 and D8 in the shorter tray. Place the D10, percentile die, D12 and D20 in the longer tray. Rest a straight ruler across the raised stops on each tray. It should clear every die without rocking. Check that each die lifts out easily. If a die lifts the ruler, adjust its seat before printing the full case.

The target is 0.6 mm of headroom. Assumed resting heights in the order above are 17.2, 16, 15.2, 16.4, 16.4, 18.4 and 20 mm. Real dice vary. The digital model passed collision checks. Physical fit, noise and magnetic hold remain untested.

[Gauge layout](renders/V16-Gauges.png) · [Pocket detail](renders/V16-Detail.png) · [Dice seated](renders/V16-Seated.png)

### Rebuild V16

Use Python 3.12 from the repository root. The scripts regenerate the versioned outputs. The lid and base both use the tracked V5 meshes. The original project template is in upload/. Files named for dice are sizing models used for verification and rendering.

~~~sh
python3 -m pip install -r requirements-v16.txt
python3 lid16.py
python3 build16.py
python3 check16.py
python3 packagev16.py
python3 verify16.py
~~~

Run `python3 mobile16.py` to regenerate the USDZ and `blender -b --python studio16.py` to render the interior previews.

## Previous design · V5

V5 restores the original shallow thumb recess across both halves and removes the corner spikes. The lid's outer lip seats in the base and stops behind the grip. The flush seam stays centred.

![Closed V5 case](renders/V5-Closed.png)

[Open case](renders/V5-Open.png) · [Corner detail](renders/V5-Corner.png) · [3D previews for iPhone](renders/)

## V5 projects

Start with the [72 mm grip test](projects/V5_Grip_Test.3mf). Both halves print on one plate without magnets or pauses.

Choose the project that matches your eight magnets. Plate 1 is the base and plate 2 is the lid.

- [10 × 3 × 2 mm magnets](projects/Dice_Box_V5_10x3x2_Embedded.3mf)
- [10 × 4 × 2 mm magnets](projects/Dice_Box_V5_10x4x2_Embedded.3mf)

At 0.20 mm layer height, check the **base pause at 17.4 mm** and the **lid pause at 14.6 mm** in the sliced preview. The heights differ because of the stepped joint.

## Earlier projects and magnet tests

| Project | Plate 1 | Plate 2 | Expected pause |
|---|---|---|---|
| [Lip and scoop](projects/Lip_and_Scoop_Test.3mf) | Both 56 mm centre sections | — | None |
| [Magnet fit tests](projects/Magnet_Fit_Tests.3mf) | Two 10 × 3 × 2 mm coupons | Two 10 × 4 × 2 mm coupons | Layer 20, 4.0 mm |
| [V2 for 3 mm wide magnets](projects/Dice_Box_V2_10x3x2_Embedded.3mf) | Base | Lid | Layer 80, 16.0 mm |
| [V2 for 4 mm wide magnets](projects/Dice_Box_V2_10x4x2_Embedded.3mf) | Base | Lid | Layer 80, 16.0 mm |

## Printing

Open the 3MF as a project in Bambu Studio. The profile uses PLA, a 0.4 mm nozzle, 0.20 mm layers, three walls and 10% 3D honeycomb infill. Keep the diagonal orientation and print each full half separately. Check bed clearance, including any brim.

These are unsliced prototypes. Mesh and digital alignment checks have been run. Physical fit, closure force and slicer pause behaviour still need testing. The centre sections test local fit only. They cannot reveal binding along the whole case.

Check the pause in Preview before the first layer that bridges the cavities. Four magnets go in each half, with opposite poles facing up on the lid and base. Each pocket has 0.2 mm total clearance in each dimension. Ensure each magnet sits flat, secure and below the nozzle path before resuming. Keep loose magnets away from children and pets.

## Rebuilding V5

From the repository root, use Python with manifold3d, NumPy, SciPy and Pillow. The build uses the checked-in V2 meshes.

~~~sh
python3 build5.py
python3 check5.py
python3 packagev5.py
~~~

For optional previews, run `python3 mobile5.py` with usd-core installed and `blender -b --python studio5.py` for the PNG renders.

## Rebuilding earlier versions

Run from the repository root with Blender 4.3 and Python 3 with NumPy, SciPy and Pillow. The scripts overwrite their generated outputs. The original STL is in input/ and the A1 mini project template is in upload/.

~~~sh
blender -b --python v2build.py
python3 vcheck.py
blender -b --python fit.py
python3 packagev2.py
~~~

The V2 STLs in v2/ use 3 or 4 to indicate magnet width in millimetres. The earlier flat-rim version and magnet coupons can be regenerated with modify.py in Blender, then validate.py and make_projects.py in Python. Their STLs are in out/. STL files do not contain pauses.

## Credits

Based on [Cool D&D Dice-Set Container (Beginner Friendly)](https://makerworld.com/en/models/980387) by Nollva, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original A1 mini profile by Little Printy. Upstream designs [434601](https://www.printables.com/model/434601) and [428297](https://www.printables.com/model/428297). Polyhedral dice icons by Lonnie Tapscott via The Noun Project, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Changes include enclosed magnet pockets, placement and pause metadata, test pieces, the lip and scoop.



