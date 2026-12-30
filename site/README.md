# Dice Box viewer

Use Node 22.12+ from this directory. Run `npm ci` then `npm run dev` for local development. Run `npm run build` and commit the resulting `docs/` directory whenever the viewer, plain meshes or fonts change.

The production build uses relative URLs for GitHub Pages. Publish from the `main` branch and `/docs` folder. The published folder contains the seven surface designs, the five grip fonts, the browser application and license notices. A public viewer makes those assets downloadable even when the GitHub repository is private.

The build script indexes the base and lid STL vertices for the 4 mm magnet version. Both widths have the same exterior. The viewer uses WebGL 2 and a worker running Manifold in WebAssembly to subtract the grip letters from each half. The font contours and lighting are for preview. Use the CAD builder and sliced layer preview for printing.

Grip text stays in the browser. Share links include the design and text in the URL fragment. Color is a visual preview of filament and does not change a print project.

For a smoke test, serve `docs/` over HTTP, rotate and zoom, then check Closed, Open and Grip. Enter text and change all fonts and patterns. Copy the design link, reset the box, then reopen the link and confirm the design returns. Check the same controls in a narrow viewport.
