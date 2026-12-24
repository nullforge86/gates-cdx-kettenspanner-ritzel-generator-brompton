# Linux app (GTK, Cinnamon style)

[← Overview](../../README.md) · [All pages](../../README.md#documentation)

---

<img src="../../bilder/ansicht-linux.png" alt="Linux app in Cinnamon style" width="720">

A standalone **GTK program** for Linux Mint and Cinnamon. Form, tabs and buttons are real GTK widgets and follow your system theme, including colours, font and light or dark mode. **No browser** opens, no Chrome either, and everything works offline.

The calculations use the same logic as the web version. It runs invisibly in the background and the interface reads its fields from there. Only the 3D preview is an embedded web view.

The tabs are the same as on the web: Sprocket, Idler roller and Print guide, plus the DE/EN language switch and a toggle for the explanations. Downloaded files, meaning STL and STEP, end up in `~/Downloads`. If you start the program a second time, it simply brings the open window to the front.

## STEP built locally with FreeCAD

The Linux app builds STEP files itself, using your installed FreeCAD and the same build logic as the FreeCAD version (`freecad/build_headless.py`). It needs no internet and no cloud service, and you can use any values. It builds the sprocket or the idler roller, and with **With belt guard** ticked also the guard for the sprocket.

FreeCAD has to be installed for this, for example with `flatpak install flathub org.freecad.FreeCAD`. With fillets, a build takes a few minutes. While it runs, the same button lets you cancel it. If something goes wrong, the log is in `~/.cache/ritzel-generator/letzter-step-bau.log`.

## Installing

Build and install the package from the project folder:

```bash
npm install            # once
linux/bauen-deb.sh
sudo apt install ./linux/dist/ritzel-generator_*_all.deb
```

Then start "Ritzel-Generator" from the application menu, or run `ritzel-generator` in a terminal. The package pulls in `python3-gi`, `gir1.2-gtk-3.0` and `gir1.2-webkit2-4.1` automatically.

## Trying it without installing

```bash
npm install && npm run build:shell && npm run build:viewer
python3 linux/ritzel-generator.py
```

Technical details about the files are in [`linux/README.md`](../../linux/README.md) (German).
