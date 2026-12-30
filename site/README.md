# Dice Box viewer

Use Node 22.12+ from this directory. Run `npm ci` then `npm run dev` for local development. Run `npm run build` and commit the resulting `docs/` directory whenever the viewer, plain meshes or fonts change.

The production build uses relative URLs for GitHub Pages. Publish from the `main` branch and `/docs` folder. The published folder contains the seven surface designs, the five grip fonts, the browser application and license notices. A public viewer makes those assets downloadable even when the GitHub repository is private.

The build script indexes the base and lid STL vertices for the 4 mm magnet version. Both widths have the same exterior. The viewer uses WebGL 2 and a worker running Manifold in WebAssembly to subtract the grip letters from each half. The font contours and lighting are for preview. Use the CAD builder and sliced layer preview for printing.

Grip text stays in the browser. Share links include the design and text in the URL fragment. Color is a visual preview of filament and does not change a print project.

For a smoke test, serve `docs/` over HTTP, rotate and zoom, then check Closed, Open and Grip. Enter text and change all fonts and patterns. Copy the design link, reset the box, then reopen the link and confirm the design returns. Check the same controls in a narrow viewport.

## Mobile gestures

Drag on the model with one finger to orbit. Pinch with two fingers to zoom or slide both fingers to pan. Scroll over the customization panel to reach the remaining settings. Expanding the viewer and changing the available screen height preserve the camera. Use the target button to recenter.

To check touch behavior, install Python Playwright and Pillow, then run `python -m playwright install chromium`. Start a local server in the repository root with `python -m http.server 3000 --directory docs` and run `python site/test_mobile.py http://localhost:3000/` in another terminal. The test sends Chromium touch gestures and compares the rendered model before and after camera changes.
