# Dice Box viewer

Use Node 22.12+ from this directory. Run `npm ci` then `npm run dev` for local development. Run `npm run build` and commit the resulting `docs/` directory whenever the viewer, plain meshes or fonts change.

The production build uses relative URLs for GitHub Pages. Publish from the `main` branch and `/docs` folder. The published folder contains the sixty-one surface designs, the ten grip fonts, the browser application and license notices. A public viewer makes those assets downloadable even when the GitHub repository is private.

The exterior picker starts with raised reliefs, followed by dragons and armour, runes and magic, maps and adventures, knotwork and weaving, decorative tiles, and geometry and plain finishes. Run `node test-patterns.mjs` to check every pattern appears exactly once.

The build script indexes the base and lid STL vertices for the 4 mm magnet version. Both widths have the same exterior. The viewer uses WebGL 2 and a worker running Manifold in WebAssembly to subtract the grip letters 0.8 mm into each half. The font contours and lighting are for preview. Use the CAD builder and sliced layer preview for printing.

The original five fantasy pattern meshes use uninterrupted developed engraving fields across the horizontal bevel folds; the viewer displays the same geometry as the print projects. The deliberate diagonal corner frames and bed-edge margin remain.

The [dragon engravings](../cad/dragons/) use `?pattern=Wyrmhide`, `?pattern=Dragonspine`, `?pattern=StormDrake`, `?pattern=AncientHide`.

Use `?pattern=RaisedWyrmhide` and `?pattern=AncientDragon` for the sculpted versions. The other sculpted surfaces use `?pattern=MoonGrove`, `?pattern=Briarwood`, `?pattern=Oakfall`, `?pattern=Silverleaf`, `?pattern=Deepforge`, `?pattern=AstralWard`, `?pattern=SerpentKnot`,  `?pattern=BasiliskHide`, `?pattern=EldritchTentacles`, `?pattern=EldritchLeviathan`, `?pattern=PhoenixFeathers`, `?pattern=ForgedMithril`, `?pattern=ObsidianShards`, `?pattern=MoltenEarth`. Their thumbnails come from the CAD height fields and their surfaces use the scene lighting without extra groove tint.

The Atlas tilings use the following pattern links, with the same SVGs as the CAD builder.

- [Hemp Blossom](https://karl.github.io/dice-box/?pattern=HempBlossom)
- [Moon Petals](https://karl.github.io/dice-box/?pattern=MoonPetals)
- [Elven Lanterns](https://karl.github.io/dice-box/?pattern=ElvenLanterns)
- [Serpent Braid](https://karl.github.io/dice-box/?pattern=SerpentBraid)
- [Sunspire](https://karl.github.io/dice-box/?pattern=Sunspire)
- [Shifting Shards](https://karl.github.io/dice-box/?pattern=ShiftingShards)
- [Crystal Causeway](https://karl.github.io/dice-box/?pattern=CrystalCauseway)
- [Astral Court](https://karl.github.io/dice-box/?pattern=AstralCourt)
- [Woven Steel](https://karl.github.io/dice-box/?pattern=WovenSteel)
- [Pinwheel Paving](https://karl.github.io/dice-box/?pattern=PinwheelPaving)

Open the other [tiling designs](../cad/tilings/) with `?pattern=TideFans`, `?pattern=CairoPentagons`, `?pattern=TruchetRibbons`, `?pattern=FracturedBasalt`.

The four dungeon maps and The Apothecary use [the same artwork as the print files](../cad/adventures/). Direct links accept `?pattern=CryptOfTheHollowKing`, `?pattern=TheDrownedGrotto`, `?pattern=TheMinotaursMaze`, `?pattern=SmugglersHollow`, `?pattern=TheApothecary`.

For the rune engravings use `?pattern=Oathstone`, `?pattern=TheStarCompass`, `?pattern=VaultOfTheSmith`, `?pattern=WyrmTide` or `?pattern=TheRuneTree`. The rune thumbnails use the same [SVGs](../cad/runes/) as the printable models. The offsets in `options.js` select a representative area of each design.

The five Celtic designs use one continuous drawing over the long faces and roof with separate left and right end panels. The thumbnails show crops of the actual artwork. Use `?pattern=BraidedHalls`, `?pattern=TidalRibbons`, `?pattern=TheKeyKeeper`, `?pattern=ThreeWhirlpools` or `?pattern=RoseWindows`. Run `python site/test_wraps.py http://localhost:3000/` from the repository root with the built site running to check the presets and grip engraving.

Use `?pattern=ChainmailRaised` for Raised mail or `?pattern=ChainmailDiagonal` for Diagonal mail. Legacy `?pattern=Chainmail` links open Raised mail. Its broad recessed field receives cast shadows without the extra tint used for narrow grooves.

The address bar updates with each design change. Copy the URL or use **Share design** to restore the pattern, color, font, grip text and selected view. Default values are omitted. Reset clears the design parameters.

Select **QR code** beside Share to scan the same link or download a PNG. Anyone with the code can read the grip text. Generation runs locally using the MIT-licensed QRCode encoder by Kazuhiko Arase (from qrcode-terminal 0.12.0). The encoder loads on first use. The build copies both QR scripts into the static site through prepare.js.

For example, append this to the site URL: `?pattern=Rhombi&color=NeonCity&font=Uncial&text=Rowan&view=grip`

The grip uses the normal filament colour by default. Closed and Grip use a more front-facing camera and directional, raking light with real shadows to show the recessed text in the natural filament colour. Open retains the overhead view. Lid opens the box, slides the base out of sight, then frames the inner lid almost straight-on with lighting tuned for the dice engravings. The Lid view is shared as `?view=lid`; the retired contrast parameter is removed from old links. The engraving is computed locally. Grip text appears in the URL and can be recorded in browser history and server logs when the link is opened. The filament picker defaults to Bambu Green. Edit `colors` in `options.js` to maintain the eight PLA filament choices. The keys are used in shared URLs.

The preview uses approximate [SpoolmanDB](https://github.com/Donkie/SpoolmanDB) shades with simulated finishes. Silk colour shifts, wood grain and marble flecks will vary in print. Red Granite is rendered as mostly solid terracotta with sparse, dark rounded inclusions, based on the supplied Bambu Lab reference photo. Its object-space sphere field allows inclusions to cross cell boundaries, so the flat lid and base, sides and bevels all show flecks without changing their nominal diameter, average density or colour. The simulated material is not a toolpath prediction. Selecting a filament leaves the print project unchanged. Choose the appropriate material profile in the slicer before printing.

On Linux with Mesa EGL, NumPy and PyOpenGL installed, run `python site/test_granite.py` from the repository root to render the actual GLSL fleck mask over flat, vertical and bevelled planes and check continuity across cell boundaries.

Run `node site/test_grip_worker.mjs docs` from the repository root to verify both 0.8 mm engraving floors for every font in the built worker and WASM.

For a smoke test, serve `docs/` over HTTP, rotate and zoom, then check Closed, Open, Grip and Lid. Enter text and change all fonts and patterns. Copy the design link, reset the box, then reopen the link and confirm the design returns. Check the same controls in a narrow viewport.

## View transitions

Closed, Open, Grip and Lid use a shared 1.2-second ease-in/ease-out transition for the lid, base separation, lighting, camera orbit, zoom and target. Switching views midway starts from the displayed pose. Manual camera interaction takes control immediately, while the lid finishes moving. Initial links and reduced-motion preferences use the final view without animation. Run `node test_views.mjs` to check transition timing and camera interpolation, and `node test_lid_view.mjs` (after preparing the public meshes) to ray-test all seven engravings in phone and desktop viewports.

## Mobile gestures

Drag on the model with one finger to orbit. Pinch with two fingers to zoom or slide both fingers to pan. Scroll over the customization panel to reach the remaining settings. Expanding the viewer and changing the available screen height preserve the camera. Use the target button to recenter.

To check touch behavior, install Python Playwright and Pillow, then run `python -m playwright install chromium`. Start a local server in the repository root with `python -m http.server 3000 --directory docs` and run `python site/test_mobile.py http://localhost:3000/` in another terminal. The test sends Chromium touch gestures and compares the rendered model before and after camera changes.

## Measurements

The Advanced panel in `measurements.js` reads and writes positive millimetre values for d4, d6, d8, d10, d100, d12 and d20, plus magnet_width (3 or 4). Defaults are omitted. Share and QR use the current URL. The viewer keeps the static meshes. Run `python cad/build.py 'URL'` from the repository root to validate the selected sizes and cut the actual pockets. Run `python -m unittest discover -s cad -p test_measurements.py` to verify CAD and site defaults.
