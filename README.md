# BromForge

### Gates CDX Belt Tensioner Sprocket Generator (Brompton)

**Generates idler pulleys and guide sprockets for the Brompton belt tensioner. Runs as a web page, Android app, Linux program and FreeCAD panel.**

> Deutsche Version: [README.de.md](README.de.md)

![FreeCAD](https://img.shields.io/badge/FreeCAD-1.1%2B-blue) ![Python](https://img.shields.io/badge/Python-GTK%20%7C%20PySide6-green) ![Web](https://img.shields.io/badge/Web-Browser-orange) ![Android](https://img.shields.io/badge/Android-APK-brightgreen)

[![⚙ Open Configurator](https://img.shields.io/badge/%E2%9A%99%20Open%20Configurator-Live--Preview%20in%20Browser-blue?style=for-the-badge)](https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/)

[![📱 Android app](https://img.shields.io/badge/%F0%9F%93%B1%20Android%20app-download%20APK-brightgreen?style=for-the-badge)](https://github.com/nullforge86/gates-cdx-kettenspanner-ritzel-generator-brompton/releases/download/app/ritzel-generator.apk)

The Android app is self-contained and works without internet. The [installation guide](APK-HERUNTERLADEN.md) is in German; the short version is on the [Android page](docs/en/android.md).

<img src="bilder/titelbild.png" alt="Sprocket, sprocket with spokes, idler roller and belt guard, all made with the tool" width="720">

---

## What it is for

If you have converted your Brompton to the **Gates Carbon Drive (CDX)** belt drive, for example with a Kinetics kit, the belt tensioner needs matching idler pulleys. This tool calculates them from a handful of dimensions and gives you finished 3D solids for a 3D printer or CNC mill. It works for the original tensioner as well as modified ones.

What it makes is the ball-bearing **guide sprocket in the belt tensioner**, not the drive sprocket on the rear hub. It turns with the belt and keeps it on track, but transmits no torque.

---

## Four versions

<table>
<tr>
<td width="50%" valign="top" align="center"><a href="docs/en/web.md"><img src="bilder/ansicht-web.png" alt="Web (browser)" width="100%"></a><br><b>Web (browser)</b><br>Nothing to install. Set it up in the browser and download the STL, plus STEP for the standard sizes.</td>
<td width="50%" valign="top" align="center"><a href="docs/en/linux-app.md"><img src="bilder/ansicht-linux.png" alt="Linux app (GTK, Cinnamon)" width="100%"></a><br><b>Linux app (GTK, Cinnamon)</b><br>Its own window in your system theme, no browser, works offline. Builds STEP locally with FreeCAD.</td>
</tr>
<tr>
<td width="50%" valign="top" align="center"><a href="docs/en/android.md"><img src="bilder/ansicht-android.png" alt="Android app" height="380"></a><br><b>Android app</b><br>For your phone, works offline. Installed as an APK.</td>
<td width="50%" valign="top" align="center"><a href="docs/en/freecad.md"><img src="bilder/panel.png" alt="FreeCAD panel" height="380"></a><br><b>FreeCAD panel</b><br>Exact CAD solids with real fillets, export as STEP and STL.</td>
</tr>
</table>

| I want to … | Version |
|---|---|
| try it out quickly | **Web** |
| work on my computer without a browser | **Linux app** |
| adjust things on my phone | **Android app** |
| get a STEP file with my own values | **Linux app** or **FreeCAD** |
| get exact fillets or keep editing the solid | **FreeCAD** |

All differences in detail: [Versions compared](docs/en/versionen.md)

---

## Quick start

1. **Web:** [open the configurator](https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/), enter your values, download the STL. [More](docs/en/web.md)
2. **Linux app:** run `linux/bauen-deb.sh`, then `sudo apt install ./linux/dist/ritzel-generator_*_all.deb`. "Ritzel-Generator" then shows up in the menu. [More](docs/en/linux-app.md)
3. **Android:** [download the APK](https://github.com/nullforge86/gates-cdx-kettenspanner-ritzel-generator-brompton/releases/download/app/ritzel-generator.apk) and install it. [More](docs/en/android.md)
4. **FreeCAD:** copy the project folder and run `freecad/main.py` as a macro. The "Zahnrad Setup" panel appears on the right. [More](docs/en/freecad.md)

---

## What it does

* **Everything is adjustable:** tooth count from 12 to 19, pressure angle, tooth spacing, tip and root rounding, and tooth depth.
* **Geometry made for daily riding:** a central ridge guides the belt (width and Ø adjustable; at Ø 0 it is calculated automatically). Pockets on both sides let dirt drop out, and the bore and recesses hold the ball bearings.
* **Spokes to save material:** openings in the web, straight or swept. At 19 teeth that saves about a quarter of the material. See [Spokes](docs/en/speichen.md).
* **Print-ready files:** the STL meshes are closed, so slicers read them without repair. STEP files have exact CAD fillets.
* **Idler roller and belt guard** are included as well.
* **One source for every version:** fields and defaults live only in `params.json`. `npm test` checks that web and CAD calculate the same, `npm run test:dicht` checks that the meshes are closed.
* **Tested on the road:** printed in PA12-CF and past 2,800 km so far. See [3D printing](docs/en/3d-druck.md).

---

## Documentation

The pages build on each other. If you are new, read them in order.

| Topic | Page |
|---|---|
| 1 · The four versions compared | [versionen.md](docs/en/versionen.md) |
| 2 · Web version | [web.md](docs/en/web.md) |
| 3 · Linux app (GTK, Cinnamon) | [linux-app.md](docs/en/linux-app.md) |
| 4 · Android app | [android.md](docs/en/android.md) |
| 5 · FreeCAD panel | [freecad.md](docs/en/freecad.md) |
| 6 · 3D printing (PA12-CF) | [3d-druck.md](docs/en/3d-druck.md) |
| 7 · Spokes | [speichen.md](docs/en/speichen.md) |
| 8 · Matching ball bearings | [kugellager.md](docs/en/kugellager.md) |
| 9 · Project structure | [projektstruktur.md](docs/en/projektstruktur.md) |
| 10 · Legal and liability | [rechtliches.md](docs/en/rechtliches.md) |

---

## Legal

Gates® and CDX® are registered trademarks of Gates Corporation; Brompton and Kinetics are trademarks of their respective owners. This is an independent hobby project with no connection to the manufacturers. The geometry was measured independently. The parts are **for private use only**, and riding them on public roads is at your own risk. Details under [Legal and liability](docs/en/rechtliches.md).
