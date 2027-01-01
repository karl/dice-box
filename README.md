# Dice box for the Bambu Lab A1 mini

Choose a pattern and a magnet size. Each project has a plain grip, a base on plate 1 and a matching lid on plate 2. The default is **RegularHex with 10 × 4 × 2 mm magnets**.

## Build from a design link

In the [configurator](https://karl.github.io/dice-box/), expand **Advanced · Dice sizes (mm)**. Measure the D4 from flat base to tip and all others across opposite flat faces. Use **Share design** to copy the URL. QR codes include the same settings.

From the repository root, install dependencies once and paste the whole link in quotes.

```sh
python -m pip install -r cad/requirements.txt
python cad/build.py 'https://karl.github.io/dice-box/?pattern=RegularHex&d6=15&d100=15.45'
```

This writes `dice-box.3mf` in the current directory. Choose a different path with `-o`. The builder reads the URL locally. Pattern, font, grip text, magnet width and dice sizes affect the build. Colour and view only affect the preview. Individual flags override URL values. The defaults are equivalent to running this command.

```sh
python cad/build.py --d4 16.94 --d6 14.82 --d8 14.70 --d10 15.82 --d100 15.62 --d12 18.52 --d20 19.92 -o measured.3mf
```

Each build replaces the existing pockets in the selected master. The box and dice centres stay fixed. The builder rejects sizes that violate spacing or clearance checks. All dice have 1.6 mm nominal headroom after orientation. The horizontal fit allowance is 0.55 mm per side (0.65 mm for the sloped D4), with an additional 0.30 mm flare at the mouth. No per-die width reductions or height corrections are applied. The D10 and D100 use the existing 23:16.4 tip-to-tip to face-to-face ratio. Real dice can have different proportions or rounded corners.

**Stock files** — The Moon Grove, Briarwood, Oakfall, Silverleaf, Deepforge, Astral Ward, Serpent Knot and RegularHex downloads below and the [seven-piece fit test](projects/Fit.3mf) use the measured defaults. Other prebuilt projects and the interactive preview retain stock pockets. Generate a fresh 3MF for other patterns or custom sizes. Check fit physically before printing a full box.

| Exterior | 10 × 4 × 2 mm | 10 × 3 × 2 mm |
| --- | --- | --- |
| Regular hexagons, 5.4 mm | [3MF](projects/RegularHex-10x4x2.3mf) | [3MF](projects/RegularHex-10x3x2.3mf) |
| Triangles | [3MF](projects/Triangles-10x4x2.3mf) | [3MF](projects/Triangles-10x3x2.3mf) |
| Rhombi | [3MF](projects/Rhombi-10x4x2.3mf) | [3MF](projects/Rhombi-10x3x2.3mf) |
| Octagons and diamonds | [3MF](projects/OctagonDiamond-10x4x2.3mf) | [3MF](projects/OctagonDiamond-10x3x2.3mf) |
| Masonry | [3MF](projects/Masonry-10x4x2.3mf) | [3MF](projects/Masonry-10x3x2.3mf) |
| Herringbone | [3MF](projects/Herringbone-10x4x2.3mf) | [3MF](projects/Herringbone-10x3x2.3mf) |
| Draconic armour | [3MF](projects/DraconicArmour-10x4x2.3mf) | [3MF](projects/DraconicArmour-10x3x2.3mf) |
| Arcane lattice | [3MF](projects/ArcaneLattice-10x4x2.3mf) | [3MF](projects/ArcaneLattice-10x3x2.3mf) |
| [Raised mail](https://karl.github.io/dice-box/?pattern=ChainmailRaised) | [3MF](projects/ChainmailRaised-10x4x2.3mf) | [3MF](projects/ChainmailRaised-10x3x2.3mf) |
| [Diagonal mail](https://karl.github.io/dice-box/?pattern=ChainmailDiagonal) | [3MF](projects/ChainmailDiagonal-10x4x2.3mf) | [3MF](projects/ChainmailDiagonal-10x3x2.3mf) |
| Woodland weave | [3MF](projects/WoodlandWeave-10x4x2.3mf) | [3MF](projects/WoodlandWeave-10x3x2.3mf) |
| [Braided halls](https://karl.github.io/dice-box/?pattern=BraidedHalls) | [3MF](projects/BraidedHalls-10x4x2.3mf) | [3MF](projects/BraidedHalls-10x3x2.3mf) |
| [Tidal ribbons](https://karl.github.io/dice-box/?pattern=TidalRibbons) | [3MF](projects/TidalRibbons-10x4x2.3mf) | [3MF](projects/TidalRibbons-10x3x2.3mf) |
| [The key keeper](https://karl.github.io/dice-box/?pattern=TheKeyKeeper) | [3MF](projects/TheKeyKeeper-10x4x2.3mf) | [3MF](projects/TheKeyKeeper-10x3x2.3mf) |
| [Three whirlpools](https://karl.github.io/dice-box/?pattern=ThreeWhirlpools) | [3MF](projects/ThreeWhirlpools-10x4x2.3mf) | [3MF](projects/ThreeWhirlpools-10x3x2.3mf) |
| [Rose windows](https://karl.github.io/dice-box/?pattern=RoseWindows) | [3MF](projects/RoseWindows-10x4x2.3mf) | [3MF](projects/RoseWindows-10x3x2.3mf) |
| [Oathstone](https://karl.github.io/dice-box/?pattern=Oathstone) | [3MF](projects/Oathstone-10x4x2.3mf) | [3MF](projects/Oathstone-10x3x2.3mf) |
| [The star compass](https://karl.github.io/dice-box/?pattern=TheStarCompass) | [3MF](projects/TheStarCompass-10x4x2.3mf) | [3MF](projects/TheStarCompass-10x3x2.3mf) |
| [Vault of the smith](https://karl.github.io/dice-box/?pattern=VaultOfTheSmith) | [3MF](projects/VaultOfTheSmith-10x4x2.3mf) | [3MF](projects/VaultOfTheSmith-10x3x2.3mf) |
| [Wyrm tide](https://karl.github.io/dice-box/?pattern=WyrmTide) | [3MF](projects/WyrmTide-10x4x2.3mf) | [3MF](projects/WyrmTide-10x3x2.3mf) |
| [The rune tree](https://karl.github.io/dice-box/?pattern=TheRuneTree) | [3MF](projects/TheRuneTree-10x4x2.3mf) | [3MF](projects/TheRuneTree-10x3x2.3mf) |
| [Crypt of the Hollow King](https://karl.github.io/dice-box/?pattern=CryptOfTheHollowKing) | [3MF](projects/CryptOfTheHollowKing-10x4x2.3mf) | [3MF](projects/CryptOfTheHollowKing-10x3x2.3mf) |
| [The Drowned Grotto](https://karl.github.io/dice-box/?pattern=TheDrownedGrotto) | [3MF](projects/TheDrownedGrotto-10x4x2.3mf) | [3MF](projects/TheDrownedGrotto-10x3x2.3mf) |
| [The Minotaur’s Maze](https://karl.github.io/dice-box/?pattern=TheMinotaursMaze) | [3MF](projects/TheMinotaursMaze-10x4x2.3mf) | [3MF](projects/TheMinotaursMaze-10x3x2.3mf) |
| [Smuggler’s Hollow](https://karl.github.io/dice-box/?pattern=SmugglersHollow) | [3MF](projects/SmugglersHollow-10x4x2.3mf) | [3MF](projects/SmugglersHollow-10x3x2.3mf) |
| [The Apothecary](https://karl.github.io/dice-box/?pattern=TheApothecary) | [3MF](projects/TheApothecary-10x4x2.3mf) | [3MF](projects/TheApothecary-10x3x2.3mf) |
| [Tide Fans](https://karl.github.io/dice-box/?pattern=TideFans) | [3MF](projects/TideFans-10x4x2.3mf) | [3MF](projects/TideFans-10x3x2.3mf) |
| [Cairo Pentagons](https://karl.github.io/dice-box/?pattern=CairoPentagons) | [3MF](projects/CairoPentagons-10x4x2.3mf) | [3MF](projects/CairoPentagons-10x3x2.3mf) |
| [Truchet Ribbons](https://karl.github.io/dice-box/?pattern=TruchetRibbons) | [3MF](projects/TruchetRibbons-10x4x2.3mf) | [3MF](projects/TruchetRibbons-10x3x2.3mf) |
| [Fractured Basalt](https://karl.github.io/dice-box/?pattern=FracturedBasalt) | [3MF](projects/FracturedBasalt-10x4x2.3mf) | [3MF](projects/FracturedBasalt-10x3x2.3mf) |
| [Hemp Blossom](https://karl.github.io/dice-box/?pattern=HempBlossom) | [3MF](projects/HempBlossom-10x4x2.3mf) | [3MF](projects/HempBlossom-10x3x2.3mf) |
| [Moon Petals](https://karl.github.io/dice-box/?pattern=MoonPetals) | [3MF](projects/MoonPetals-10x4x2.3mf) | [3MF](projects/MoonPetals-10x3x2.3mf) |
| [Elven Lanterns](https://karl.github.io/dice-box/?pattern=ElvenLanterns) | [3MF](projects/ElvenLanterns-10x4x2.3mf) | [3MF](projects/ElvenLanterns-10x3x2.3mf) |
| [Serpent Braid](https://karl.github.io/dice-box/?pattern=SerpentBraid) | [3MF](projects/SerpentBraid-10x4x2.3mf) | [3MF](projects/SerpentBraid-10x3x2.3mf) |
| [Sunspire](https://karl.github.io/dice-box/?pattern=Sunspire) | [3MF](projects/Sunspire-10x4x2.3mf) | [3MF](projects/Sunspire-10x3x2.3mf) |
| [Shifting Shards](https://karl.github.io/dice-box/?pattern=ShiftingShards) | [3MF](projects/ShiftingShards-10x4x2.3mf) | [3MF](projects/ShiftingShards-10x3x2.3mf) |
| [Crystal Causeway](https://karl.github.io/dice-box/?pattern=CrystalCauseway) | [3MF](projects/CrystalCauseway-10x4x2.3mf) | [3MF](projects/CrystalCauseway-10x3x2.3mf) |
| [Astral Court](https://karl.github.io/dice-box/?pattern=AstralCourt) | [3MF](projects/AstralCourt-10x4x2.3mf) | [3MF](projects/AstralCourt-10x3x2.3mf) |
| [Woven Steel](https://karl.github.io/dice-box/?pattern=WovenSteel) | [3MF](projects/WovenSteel-10x4x2.3mf) | [3MF](projects/WovenSteel-10x3x2.3mf) |
| [Pinwheel Paving](https://karl.github.io/dice-box/?pattern=PinwheelPaving) | [3MF](projects/PinwheelPaving-10x4x2.3mf) | [3MF](projects/PinwheelPaving-10x3x2.3mf) |
| [Wyrmhide](https://karl.github.io/dice-box/?pattern=Wyrmhide) | [3MF](projects/Wyrmhide-10x4x2.3mf) | [3MF](projects/Wyrmhide-10x3x2.3mf) |
| [Dragonspine](https://karl.github.io/dice-box/?pattern=Dragonspine) | [3MF](projects/Dragonspine-10x4x2.3mf) | [3MF](projects/Dragonspine-10x3x2.3mf) |
| [Storm Drake](https://karl.github.io/dice-box/?pattern=StormDrake) | [3MF](projects/StormDrake-10x4x2.3mf) | [3MF](projects/StormDrake-10x3x2.3mf) |
| [Ancient Hide](https://karl.github.io/dice-box/?pattern=AncientHide) | [3MF](projects/AncientHide-10x4x2.3mf) | [3MF](projects/AncientHide-10x3x2.3mf) |
| [Moon Grove](https://karl.github.io/dice-box/?pattern=MoonGrove) | [3MF](projects/MoonGrove-10x4x2.3mf) | [3MF](projects/MoonGrove-10x3x2.3mf) |
| [Briarwood](https://karl.github.io/dice-box/?pattern=Briarwood) | [3MF](projects/Briarwood-10x4x2.3mf) | [3MF](projects/Briarwood-10x3x2.3mf) |
| [Oakfall](https://karl.github.io/dice-box/?pattern=Oakfall) | [3MF](projects/Oakfall-10x4x2.3mf) | [3MF](projects/Oakfall-10x3x2.3mf) |
| [Silverleaf](https://karl.github.io/dice-box/?pattern=Silverleaf) | [3MF](projects/Silverleaf-10x4x2.3mf) | [3MF](projects/Silverleaf-10x3x2.3mf) |
| [Deepforge](https://karl.github.io/dice-box/?pattern=Deepforge) | [3MF](projects/Deepforge-10x4x2.3mf) | [3MF](projects/Deepforge-10x3x2.3mf) |
| [Astral Ward](https://karl.github.io/dice-box/?pattern=AstralWard) | [3MF](projects/AstralWard-10x4x2.3mf) | [3MF](projects/AstralWard-10x3x2.3mf) |
| [Serpent Knot](https://karl.github.io/dice-box/?pattern=SerpentKnot) | [3MF](projects/SerpentKnot-10x4x2.3mf) | [3MF](projects/SerpentKnot-10x3x2.3mf) |
| [Raised Wyrmhide](https://karl.github.io/dice-box/?pattern=RaisedWyrmhide) | [3MF](projects/RaisedWyrmhide-10x4x2.3mf) | [3MF](projects/RaisedWyrmhide-10x3x2.3mf) |
| [Ancient Dragon](https://karl.github.io/dice-box/?pattern=AncientDragon) | [3MF](projects/AncientDragon-10x4x2.3mf) | [3MF](projects/AncientDragon-10x3x2.3mf) |
| [Basilisk Hide](https://karl.github.io/dice-box/?pattern=BasiliskHide) | [3MF](projects/BasiliskHide-10x4x2.3mf) | [3MF](projects/BasiliskHide-10x3x2.3mf) |
| [Eldritch Tentacles](https://karl.github.io/dice-box/?pattern=EldritchTentacles) | [3MF](projects/EldritchTentacles-10x4x2.3mf) | [3MF](projects/EldritchTentacles-10x3x2.3mf) |
| [Eldritch Leviathan](https://karl.github.io/dice-box/?pattern=EldritchLeviathan) | [3MF](projects/EldritchLeviathan-10x4x2.3mf) | [3MF](projects/EldritchLeviathan-10x3x2.3mf) |
| [Phoenix Feathers](https://karl.github.io/dice-box/?pattern=PhoenixFeathers) | [3MF](projects/PhoenixFeathers-10x4x2.3mf) | [3MF](projects/PhoenixFeathers-10x3x2.3mf) |
| [Forged Mithril](https://karl.github.io/dice-box/?pattern=ForgedMithril) | [3MF](projects/ForgedMithril-10x4x2.3mf) | [3MF](projects/ForgedMithril-10x3x2.3mf) |
| [Obsidian Shards](https://karl.github.io/dice-box/?pattern=ObsidianShards) | [3MF](projects/ObsidianShards-10x4x2.3mf) | [3MF](projects/ObsidianShards-10x3x2.3mf) |
| [Molten Earth](https://karl.github.io/dice-box/?pattern=MoltenEarth) | [3MF](projects/MoltenEarth-10x4x2.3mf) | [3MF](projects/MoltenEarth-10x3x2.3mf) |
| Smooth | [3MF](projects/Smooth-10x4x2.3mf) | [3MF](projects/Smooth-10x3x2.3mf) |


![Fifty-four exterior patterns and the fixed lid interior](renders/exteriors.png)

## Interactive preview

The [3D configurator](site/README.md) lets you rotate and zoom the box, open the lid and inspect custom grip text in each font, plus a dedicated Lid view for the interior dice engravings. The grip uses natural filament shading without a text readability toggle. The static GitHub Pages build is in [docs](docs/). To try it locally, run `python -m http.server 3000 --directory docs` and open [localhost:3000](http://localhost:3000).

## Silverleaf variations

The original Silverleaf remains available. These three raised designs use full-length compositions. The previews show the lid artwork before print compensation.

**[Moon Grove](https://karl.github.io/dice-box/?pattern=MoonGrove)** · A crescent and star framed by two sweeping branches, with smaller stars among the leaves.

![Moon Grove lid](docs/MoonGrove-lid.png)

**[Briarwood](https://karl.github.io/dice-box/?pattern=Briarwood)** · Crossing vines, berry clusters and changing leaf sizes along the whole lid.

![Briarwood lid](docs/Briarwood-lid.png)

**[Oakfall](https://karl.github.io/dice-box/?pattern=Oakfall)** · Broad lobed oak leaves with branching veins and scattered acorns.

![Oakfall lid](docs/Oakfall-lid.png)

Moon Grove and Briarwood use 0.65 mm nominal relief and Oakfall uses 0.70 mm. Check adhesion and bridging in the slicer before printing the lid face down. The meshes have been checked digitally.

Run `python cad/relief.py --pattern MoonGrove` to regenerate a master pair for each magnet width, then `python cad/build.py --pattern moon-grove --magnet-width 4` to build a project. Run `python cad/preview_grove.py` after a site build to refresh the full lid previews.

## Four raised exteriors

| [Silverleaf](https://karl.github.io/dice-box/?pattern=Silverleaf) | [Deepforge](https://karl.github.io/dice-box/?pattern=Deepforge) | [Astral Ward](https://karl.github.io/dice-box/?pattern=AstralWard) | [Serpent Knot](https://karl.github.io/dice-box/?pattern=SerpentKnot) |
| --- | --- | --- | --- |
| ![Leaves](cad/relief/Silverleaf.png) | ![Studs](cad/relief/Deepforge.png) | ![Stars](cad/relief/AstralWard.png) | ![Braid](cad/relief/SerpentKnot.png) |
| Veined leaves on winding stems · 0.70 mm | Octagonal settings and rivets · 0.65 mm | Eight-pointed stars in circular seals · 0.75 mm | Fluted strands around beads · 0.70 mm |

Depths are nominal maxima. The relief wraps over both long bevels and fades near the joint and grip. The projects use measured dice defaults. Keep the lid face down and inspect the first layer and bridges in the slicer before printing. Digital checks only.

To rebuild, run `python cad/relief.py --pattern AstralWard` and then `python cad/build.py --pattern astral-ward --magnet-width 4`. Use width 3 for the narrower magnets.

## V50 — Eldritch Leviathan

[Open Eldritch Leviathan](https://karl.github.io/dice-box/?pattern=EldritchLeviathan) for the single continuous composition. A slit-pupil eye sits on the lid. Tapered arms twist over both bevels and curl around the grip, with a different pair of tips on each short end. The earlier Eldritch Tentacles pattern remains available.

![Unfolded relief artwork before print compensation](renders/leviathan.png)

The 0.9 mm relief tapers near the joint. Keep the supplied lid orientation and check the first layer and bridging in your slicer. Digital checks only. Regenerate the masters with `python cad/relief.py --pattern EldritchLeviathan`, the artwork with `python cad/preview_leviathan.py`, and the projects with `python cad/build.py --pattern eldritch-leviathan --magnet-width 4` and width 3.

## V49 — six sculpted exteriors

Basilisk Hide (0.65 mm), Eldritch Tentacles (0.90 mm), Phoenix Feathers (0.75 mm), Forged Mithril (0.55 mm), Obsidian Shards (0.85 mm) and Molten Earth (0.85 mm) use continuous relief over the long walls, roof and bevels. Depths are nominal maxima. The end panels use a centred crop. The grip remains clear and relief tapers near the alignment lip.

The texture-up studies were adapted for the face-down lid. The crests have wider flat contact areas and isolated tips are trimmed back until they meet a supported part of the surface. The supplied projects use 0.2 mm layers. Check the first layer and bridging in the slicer before printing. These designs have only been checked digitally.

To regenerate a design, run `python cad/relief.py --pattern PhoenixFeathers` followed by `python cad/build.py --pattern phoenix-feathers --magnet-width 4`. Repeat with width 3 for the other magnet size.

## V48 — sculpted dragon scales

Raised Wyrmhide uses the closer overlapping rows (4.45 mm pitch, 10.8 mm wide) with approximately 0.5 mm of roof relief after smoothing the 0.6 mm profile. Ancient Dragon has irregular plates with larger scales along the spine and up to 0.8 mm of relief. Both wrap over the roof and long sides with separate end panels. The crests stay within the smooth shell envelope. Relief tapers to a maximum of 0.42 mm near the alignment lip and fades out around the grip.

Run `python cad/relief.py` to regenerate both sets of meshes and thumbnails. Use `python cad/build.py --pattern raised-wyrmhide` or `--pattern ancient-dragon` to package a project. Keep the supplied face-down lid orientation. The scale crests share the build plane. Check first-layer adhesion and the short bridges across valleys in the slicer before printing. These surfaces have only been tested digitally.

## V47 — dragon scales

Wyrmhide, Dragonspine, Storm Drake and Ancient Hide use [three SVG panels each](cad/dragons/). The 0.40 mm recessed artwork follows the lid across the bevels and both long walls. The grip remains available for lettering. Both magnet sizes have been checked digitally. Inspect the small details in the slicer before printing.

## V46 — Atlas tilings

The ten Atlas designs use [the approved SVG panels](cad/tilings/). The 0.40 mm engraving follows both long faces across the top bevels, leaving the grip clear for custom lettering. Separate panels decorate the two short ends. Shifting Shards uses a fixed Penrose-inspired layout so both magnet sizes and the viewer share the same arrangement.

Both magnet sizes have been checked digitally. Inspect the fine points of Hemp Blossom and Astral Court in the slicer before printing. Physical print detail remains untested.

## V45 — four new tilings

Tide Fans, Cairo Pentagons, Truchet Ribbons and Fractured Basalt have a 0.40 mm engraving across the lid, bevels and long sides. The [SVGs](cad/tilings/) fix the layout for both magnet sizes, including the irregular cells and ribbon paths. Tide Fans and Cairo Pentagons repeat the same panel on both short ends.

Both magnet sizes have been checked digitally. Physical print detail remains untested.

## V44 — dungeon maps and The Apothecary

The four maps and The Apothecary use [three SVGs each](cad/adventures/). A 0.40 mm engraving runs continuously across both long faces and the lid. Each short face has its own emblem. In The Minotaur’s Maze, trace the passage from the left opening to the right through the bull’s chamber. The outlined grip is outside the maze.

Both magnet sizes have been checked digitally. Inspect the finer map symbols and vial details in the slicer before printing. These designs have yet to be physically tested.

## V43 — rune engravings

Oathstone, The star compass, Vault of the smith, Wyrm tide and The rune tree use original fantasy glyphs. The glyphs are decorative and do not spell out a message. Each design uses a 0.40 mm deep continuous engraving on the long panels and roof, with a distinct motif on each end. The name grip and mechanical dimensions are unchanged. The table links to each interactive preset and both magnet widths.

The [rune SVGs](cad/runes/) use the same coordinate system as the Celtic artwork. The [wrap importer](cad/wraps.py) places the two end panels facing outwards and keeps the main drawing aligned across the bevels. To rebuild both projects for one pattern, run `python cad/rebuild.py --pattern the-star-compass`. For a personalised project, run `python cad/build.py --pattern the-star-compass --magnet-width 4 --text Karl`.

These designs have been checked digitally. Review the narrow strokes and gaps in the slicer before printing. Physical print detail has yet to be tested.

## V42 — Celtic interlace

Braided halls, Tidal ribbons, The key keeper, Three whirlpools and Rose windows each use one continuous 0.40 mm deep engraving across both long faces and the lid. Each short end has its own motif centred on the join. The name grip, seating and magnet geometry are unchanged. The links in the table open the viewer. All five designs are digital prototypes awaiting a physical print.

The [source SVGs](cad/interlace/) use millimetres and a single even-odd path of closed polylines per panel. Each wrap is centred on the lid and runs down towards the grip. The two end drawings face outwards. The CAD importer simplifies contours within 0.055 mm and applies the existing mitered bevel treatment. To rebuild both magnet widths for one design run `python cad/rebuild.py --pattern tidal-ribbons`. To make a custom project run `python cad/build.py --pattern tidal-ribbons --magnet-width 4 --text Karl`.

## V41 — chainmail choices and lighting

Raised mail and Diagonal mail replace the original Chainmail option. Old Chainmail links select Raised mail. Its recessed background uses the same filament colour as the rings, with shadows from the raised links. Both printable designs are unchanged from V40.

## V40 — two more chainmail options

**Raised mail** leaves the 1.52 mm wide four-in-one rings at the original surface and recesses the background by 0.40 mm. **Diagonal mail** engraves round links and oval connectors at 45° with 0.84 mm wide grooves, also 0.40 mm deep. The pattern names in the table open the corresponding viewer presets. The original Chainmail option was retired in V41. Both additions have been checked digitally and await a physical print.

## V39 — fantasy exteriors (2026-12-31)

- **Draconic armour** has overlapping pointed scales with double rims, swept horns and diamond bosses.
- **Arcane lattice** joins eight-point compass roses with circular dials and nested diamond seals.
- **Chainmail** alternates over and under at each crossing. Octagonal collars frame diamond rivets.
- **Woodland weave** centres a row of veined leaf rosettes on the lid. Curved stems, berries and four-point buds fill the spaces between them.

The designs use new repeat spacing to make room for detail at the existing nominal 0.84 mm groove width and 0.40 mm depth. The viewer and both magnet variants use the same exterior designs. Check fine details in the slicer before printing.

## V38 — continuous fantasy engraving across exterior bevels (2026-12-31)

- All exterior engraving families share the fold-miter geometry helpers in `cad/surface_folds.py`. The original hexagon V-groove and interlocking seam and the geometric tile relief profiles retain their existing construction and dimensions.
- Draconic Armour, Arcane Lattice, Chainmail and Woodland Weave now use continuous developed fields across the lower wall bevel, upper wall bevel and roof edges, including the four straight end transitions. The former 0.22 mm blank border on both sides of each horizontal fold is removed. The nominal 0.84 mm groove width and 0.40 mm depth are maintained; the short-end phase now follows the roof instead of being independently centred. Woodland Weave is shifted by half a repeat to keep its natural leaf gap away from the wall fold.
- The small diagonal corner frames, 0.65 mm bed-edge margin, plain grip and mechanical seam remain intentional. The 1.75 mm bevel dimensions, dice seats, alignment register and magnet pockets are unchanged. Both magnet widths and the web meshes are rebuilt. `python -m unittest discover -s cad -p test_exterior_folds.py` ray-tests actual engraving floors at the folds. Physical print testing is still required.

## Red Granite preview correction (2026-12-31)

- Speckles now intersect every exterior surface, including the flat top and bottom. Their nominal size, average density and colour are unchanged; this is a viewer-only fix and the V37 print geometry is unchanged.

## V37 — consistent exterior bevels (2026-12-31)

- Top, bottom and vertical exterior edges now share a 1.75 mm, 45° nominal chamfer. Both halves use the same exterior profile, including the diagonal corner transitions. Previously the bottom chamfer was 2.71 mm tall with approximately 2.86/2.72 mm setbacks.
- The 180 × 33 × 29.6 mm closed envelope, grip, dice seats, alignment register and magnet pocket dimensions and pauses are unchanged. Pattern fields are regenerated over the new profile rather than stretching the old meshes. The deliberate grip, mating seam and engraved detail are not chamfers and retain their separate dimensions.
- Physical print testing is still required.

## V36 — deeper personalised name (2026-12-31)

- Grip name recess is now 0.8 mm deep rather than 0.4 mm, with unchanged letter outlines, position, fit, font choices and grip shape. The print builder and web configurator use the same depth. Plain-grip projects are unaffected.
- At the cavity-facing wall, nominal material behind the engraved floor is 1.632 mm; at the lid register the sampled minimum is approximately 0.668 mm. Do not increase depth further without revisiting the register thickness. Physical print testing is still needed.

## Additional fantasy grip fonts (2026-12-31)

Five new optional typefaces are available in the CAD CLI and web configurator: Cinzel Decorative Bold, Germania One, Metamorphous, Caesar Dressing and Alegreya SC Bold. The existing five options and default MedievalSharp are unchanged. The new TrueType files and original SIL Open Font License notices are vendored under `cad/fonts/` and included in the browser build. They use a small outline expansion to help retain fine strokes, with the same 38 × 9.4 mm automatic fit and 0.8 mm recess. Physical print testing is still required; preview long inscriptions in the slicer.
![Comparison of fitted grip font outlines](renders/grip-fonts.png)

## V35 — more printable lid engravings (2026-12-31)

- Rotated D4, D8, D10, D100, D12 and D20 without altering icon positions, 0.9 mm groove width, 0.8 mm groove depth, label size, seat sizes, lid dimensions or magnet pockets. D6 already had sufficiently large faces and is unchanged.
- Every visible raised face in the production dice motifs now admits a circle at least 1.5 mm in diameter; the smallest improved from 0.55 mm (D10) to 1.57 mm (D20). The count of raised dice faces is unchanged. This is a geometric metric, not a print guarantee.
- Arachne was already enabled. The lid object now overrides outer wall / inner wall / top surface / gap fill speeds to 30 / 60 / 25 / 35 mm/s, respectively, with a 6 mm small-perimeter threshold (50% speed). The base and global profile retain V34 settings; 0.20 mm layer height and magnet pauses are unchanged. These overrides affect the whole lid, not just the engravings. Check the Speed preview after slicing.
- [Lid engraving test (3MF)](projects/LidEngravingTest.3mf) or [STL](projects/LidEngravingTest.stl): a single 175 × 75 × 2.8 mm slab, with three engraved rows, no magnet pauses, and the lid's print settings. A = previous motifs, B = optimised angles (production default), C = same angles with 0.8 mm grooves. Compare the three rows using the same PLA, then decide whether to adopt C. No brim is configured to keep the coupon within the A1 mini bed; check adhesion and bed placement before printing.
- The default remains B until physical test feedback. Inspect the final 4 engraving layers in the Bambu Studio extrusion preview for continuous fill, particularly D8, D10, D12 and D20. No physical or Bambu Studio slice has been verified yet.

![A/B/C engraving test layout](renders/lid-engraving-test.png)

## V34 — physical print feedback (2026-12-30)

- Every calibrated die seat is lowered by 1.0 mm, without changing the nominal die sizes, orientations or the previous per-die corrections.
- Interior lid dice motifs and labels are recessed 0.8 mm instead of 0.4 mm. The exterior lid pattern depth is unchanged.
- RegularHex uses a planar lower bevel and preserves the straight-panel pattern pitch into that bevel. The small diagonal corners still accommodate the change in perimeter.
- RegularHex mating peaks and valleys are clipped by 0.30 mm in Z to form approximately 1 mm-wide flat tips on straight faces; the mating band is thicker (1.10 versus 0.95 mm). The internal register is unchanged.
- Magnet pocket height remains 2.2 mm. Total XY clearance is 0.15 mm on the base and 0.10 mm on the lid (previously 0.20 mm each). Test real magnets before committing to a full print; tolerances are provisional.
- The Quality profile uses 60 mm/s outer walls, 120 mm/s inner walls, 60 mm/s top surfaces, and 1500 mm/s² outer-wall acceleration, with the established slow first layer. 

## Fantasy exterior patterns

Four engraved patterns use approximately 0.84 mm-wide, 0.40 mm-deep grooves: staggered draconic armour plates, arcane compass stars and circles, diagonal chain links and paired woodland leaves. Motifs use physical face coordinates and developed bevel distance, with aligned repeats on the walls and roof and shared mitered depths at the folds. Only the small diagonal corner frames and the lower bed-edge margin remain smooth. The straight seam, original smooth V34 mechanical geometry, grip, dice seats and both magnet widths are retained. These patterns are digitally verified prototypes, not yet physically print-tested.

## Printing

Open the unsliced 3MF as a project in Bambu Studio. The A1 mini profile uses a 0.4 mm nozzle, 0.20 mm layers, Bambu PLA Basic and textured PEI. The first layer remains at 25 mm/s and first-layer infill at 40 mm/s. Bambu Studio shares those settings across both plates.

Check the sliced preview for the magnet pauses before printing. Insert four magnets per half, checking that each pair attracts and each magnet sits below the covering layer. The base pauses at **15.8 mm** and the lid at **13.0 mm**. The dice fit test needs no magnets. For the tighter magnet pockets, print an [open 4 mm coupon](projects/MagnetFit-10x4x2.stl) or [3 mm coupon](projects/MagnetFit-10x3x2.stl) with the same PLA, 0.4 mm nozzle and quality settings. From the notched end the total XY clearances are 0.10, 0.15, 0.20, 0.25 and 0.30 mm; test that magnets can be pressed fully below the surface and cannot easily lift. Use the measured clearance before printing a whole case. If a magnet is loose or protruding, do not resume until it is secure and below the covering layer.

The projects have been checked digitally. The complete range has not been physically print-tested.

## Personalise the grip

Use Python 3.12 and the GEOS C library (3.10 or later, available as libgeos-c1v5 on Debian). Run from the repository root.

```sh
python -m pip install -r cad/requirements.txt
python cad/build.py --pattern herringbone --text "Mira" --font Uncial --magnet-width 3
python cad/build.py --pattern smooth
```

Omit `--text` for a plain grip. A custom inscription of up to 30 characters is centred across the seam, scaled to fit 38 × 9.4 mm and recessed 0.8 mm (previously 0.4 mm). Check fine strokes in the sliced preview. Custom projects go in `projects/custom/` and are ignored by Git.

| Option | Values in command-line spelling, default first |
| --- | --- |
| `--pattern` | `regular-hex`, `triangles`, `rhombi`, `octagon-diamond`, `masonry`, `herringbone`, `draconic-armour`, `arcane-lattice`, `chainmail-raised`, `chainmail-diagonal`, `woodland-weave`, `braided-halls`, `tidal-ribbons`, `the-key-keeper`, `three-whirlpools`, `rose-windows`, `oathstone`, `the-star-compass`, `vault-of-the-smith`, `wyrm-tide`, `the-rune-tree`, `crypt-of-the-hollow-king`, `the-drowned-grotto`, `the-minotaurs-maze`, `smugglers-hollow`, `the-apothecary`, `tide-fans`, `cairo-pentagons`, `truchet-ribbons`, `fractured-basalt`, `hemp-blossom`, `moon-petals`, `elven-lanterns`, `serpent-braid`, `sunspire`, `shifting-shards`, `crystal-causeway`, `astral-court`, `woven-steel`, `pinwheel-paving`, `wyrmhide`, `dragonspine`, `storm-drake`, `ancient-hide`, `raised-wyrmhide`, `ancient-dragon`, `basilisk-hide`, `eldritch-tentacles`, `eldritch-leviathan`, `phoenix-feathers`, `forged-mithril`, `obsidian-shards`, `molten-earth`, `moon-grove`, `briarwood`, `oakfall`, `silverleaf`, `deepforge`, `astral-ward`, `serpent-knot`, `smooth` |
| `--magnet-width` | `4`, `3` |
| `--text` or `--name` | Empty or custom text |
| `--font` | `Medieval` (MedievalSharp), `Serif` (DejaVu Serif Bold), `Almendra` (Almendra Bold Italic), `Uncial` (Uncial Antiqua), `Pirata` (Pirata One), `CinzelDecorative` (Cinzel Decorative Bold), `GermaniaOne` (Germania One), `Metamorphous` (Metamorphous), `CaesarDressing` (Caesar Dressing), `AlegreyaSC` (Alegreya SC Bold) |

## CAD and checks

The builder uses the plain mesh pairs in `cad/models/` and geometry-free Bambu templates in `cad/templates/`. To regenerate a pattern from CAD for both magnet widths, install Blender 4.3 with `blender` on the path. Intermediate geometry goes in `cad/exports/`.

```sh
python cad/rebuild.py --pattern regular-hex
python cad/fit_test.py
python cad/engraving_test.py
python cad/preview.py
python cad/verify.py
python -m unittest discover -s cad
```

Verification checks the archives, print-bed bounds, closed meshes, cavity dimensions, mating clearance, speed settings and pause markers. The tests exercise all ten fonts on both halves for each exterior and magnet size.

## Credits

Based on [Cool D&D Dice-Set Container (Beginner Friendly)](https://makerworld.com/en/models/980387) by Nollva, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original A1 mini profile by Little Printy. Upstream designs [434601](https://www.printables.com/model/434601) and [428297](https://www.printables.com/model/428297). Polyhedral dice icons by Lonnie Tapscott via The Noun Project, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Changes include enclosed magnet pockets, placement and pause metadata, test pieces, the lip and scoop.



