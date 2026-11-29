# FreeCAD panel

[← Overview](../../README.md) · [All pages](../../README.md#documentation)

---

This is where the real CAD solid with exact fillets is made. The panel is called **"Zahnrad Setup"** and its interface is in German; the English names are given in brackets below.

**Requirements:** FreeCAD 1.1 or later, nothing else. It has been tested with the Flatpak on Linux.

**Starting it:**

1. Copy the project folder into your FreeCAD macro directory, or anywhere else you like.
2. In FreeCAD, run `freecad/main.py` as a macro. The panel docks on the right.

On Linux with FreeCAD as a Flatpak you can also double-click `linux/freecad-starter/Ritzel-Generator.desktop`.

<img src="../../bilder/panel.png" alt="Zahnrad Setup panel" width="320">

## Choosing the part

At the very top is the **Bauteil** (part) selector with three entries: **Ritzel** (sprocket), **Spannrolle** (idler roller) and **Riemenschutz-Bügel** (belt guard). Each part has its own fields and buttons.

Sprocket and idler roller come with these buttons:

| Button | What it does |
|---|---|
| **Vorschau** (preview) | Redraws only the tooth-profile sketch, almost instantly. |
| **Körper erzeugen** (create body) | Builds the complete PartDesign solid. |
| **Fertigteil** (finished part) | Creates a clean copy (`RitzelFertig`) without the feature tree. Use it for exporting STL or STEP. |

The **"Rundungen anwenden"** (apply fillets) checkbox turns the fillets on and off. They take most of the calculation time, so leave them off while you are drafting and switch them on for the final part.

## Belt guard

When you select the guard, the panel copies tooth count, centre distance and tip Ø from the sprocket so that it fits. You can still change the values on the guard afterwards.

**Riemenschutz-Bügel erzeugen** (create belt guard) follows the active workbench. In **Part** you get a finished solid, in **Part Design** a body with history. Every other workbench behaves like Part Design. The guard is only available for **12 to 18 teeth**.
