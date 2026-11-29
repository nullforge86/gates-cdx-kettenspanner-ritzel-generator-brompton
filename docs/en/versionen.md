# The four versions compared

[← Overview](../../README.md) · [All pages](../../README.md#documentation)

---

All four versions produce the same sprocket. They differ in **where they run** and **what they export**.

| | Web | Linux app | Android app | FreeCAD |
|---|---|---|---|---|
| Runs in | a browser (Chrome, Firefox, …) | its own GTK window in Cinnamon style, **no browser** | your phone | FreeCAD (e.g. as Flatpak) |
| Installation | none | `.deb` package | APK | copy a folder |
| Offline | partly, after the first visit | yes | yes | yes |
| 3D preview | yes | yes | yes | in the FreeCAD window |
| Fillets | approximated | approximated | approximated | **exact (CAD)** |
| STL export | yes (ZIP with guard) | yes | yes | yes (via "Fertigteil") |
| STEP export | standard values only: ready-made files for 12 to 19 teeth | yes, **built locally with FreeCAD**, any values, no internet | no | yes (via "Fertigteil") |
| Belt guide Ø `0` | automatic | automatic | automatic | automatic |
| Belt guide width `0` | no ring | no ring | no ring | no ring |

**Which one fits?**

- Try it quickly without installing anything: **Web**.
- Work on your computer, offline and without a browser: **Linux app**.
- On the go and offline: **Android app**.
- Exact fillets, your own changes to the solid, STEP straight from CAD: **FreeCAD**.

**STEP with your own values:** The web version used to send custom values to a cloud service that built the STEP file. That service is switched off for now. If you need a STEP file with your own dimensions, use the Linux app or FreeCAD.

The web version, the Android app and the Linux app share **the same calculation core** in `web/`. A change there affects all three. FreeCAD has its own Python code and shares only `params.json` with the others.
