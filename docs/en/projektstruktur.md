# Project structure

[← Overview](../../README.md) · [All pages](../../README.md#documentation)

---

One code base, four versions. To keep them apart, each version has its own folder.

| Folder / file | Contents |
|---|---|
| `params.json` | **Single source** for input fields, defaults and limits. Both web and FreeCAD read it. |
| `web/` | **Web version**, and at the same time the calculation core for the Android app and the Linux app. |
| `web/js/geometry.js` | Geometry for the live preview (sprocket, idler roller). |
| `web/js/csg.js` | Boolean operations with `manifold-3d` (WebAssembly). Produces closed solids. |
| `web/js/step.js` | STEP download: ready-made files from the release, custom values through `cloud.js`. |
| `web/js/zeichnung.js` | Technical drawing tab: ready-made series and custom values. |
| `web/js/cloud.js` | Starts a build with custom values through the relay in `worker/` (address in `web/js/config.js`). |
| `web/js/print-data.js` | Content of the Print guide tab and of the [3D printing](3d-druck.md) page. |
| `web/js/zahnprofil.js`, `speichen.js` | Shared contour maths. `npm test` keeps it in line with the Python side. |
| `android/` | **Android app** (Kotlin WebView that copies `web/` into the app package). |
| `linux/` | **Linux app** (GTK in Cinnamon style). `bauen-deb.sh` builds the package. |
| `linux/freecad-starter/` | Double-click launcher that opens FreeCAD with the panel. |
| `freecad/main.py` | **FreeCAD version:** entry point, loads all modules. |
| `freecad/zahnrad_ui.py` | The panel: inputs, buttons and saving the values. |
| `freecad/zahnrad_generator.py` | Geometry: tooth-profile sketch and building the 3D solid. |
| `freecad/zahnprofil.py`, `speichen_geometrie.py` | Contour maths, without importing FreeCAD. |
| `freecad/zeichnung.py` | Technical drawing: views, section and dimensions taken from the CAD body. |
| `freecad/zeichnung_blatt.py`, `zeichnung_export.py`, `zeichnung_sprache.py` | Placing and checking the dimensions, output as SVG, PDF and DXF, English texts. No FreeCAD import. |
| `freecad/build_zeichnung.py` | Creates the drawing without a user interface. Used by the Linux app. |
| `tools/zeichnungen_serie.py` | Draws the whole series for the web version (runs in `release-serie.yml`). |
| `freecad/build_headless.py` | Builds STEP and STL without a GUI. Used by the release series in GitHub Actions and by the Linux app's STEP build. |
| `worker/` | STEP relay (Cloudflare Worker) for cloud builds with custom values. |
| `tools/` | Checks and helpers: `golden-test.mjs` (`npm test`), `dicht-test.mjs` (`npm run test:dicht`), `gen-readme.mjs` (`npm run docs`). |
| `.github/workflows/` | Publishing the website, building the APK and the release series, checks. |
| `bilder/`, `docs/` | Images and this documentation. |

## One source instead of two

The geometry exists twice: in Python for CAD and in JavaScript for the preview. Maintain two copies and sooner or later they drift apart, and then the configurator shows something different from what ends up in the STEP file. Two measures prevent that.

**Parameters exist only once.** Input fields, defaults and the tooth-count limits live only in `params.json`. FreeCAD reads the file at startup, and the web version gets it packed into its bundle at build time. So please do not enter values anywhere else.

**The formulas are cross-checked.** The shared contour maths (`zahnprofil`, `speichen_geometrie` and `speichen.js`) lives in modules that need neither FreeCAD nor Three.js. `npm test` runs both implementations over some 20 parameter sets and compares radii, contour points and spoke openings to within a nanometre. Any difference fails the run, on every branch (see `.github/workflows/pruefen.yml`).

All you need is `python3` and Node 20 or later. FreeCAD and Three.js do not have to be installed.

```
npm test
```
