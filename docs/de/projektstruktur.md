# Projektstruktur

[← Übersicht](../../README.de.md) · [Alle Seiten](../../README.de.md#dokumentation)

---

Eine Codebasis, vier Versionen. Damit nichts durcheinandergerät, hat jede Version ihren eigenen Ordner.

| Ordner / Datei | Inhalt |
|---|---|
| `params.json` | **Einzige Quelle** für Eingabefelder, Standardwerte und Grenzen. Web und FreeCAD lesen beide daraus. |
| `web/` | **Web-Version** und zugleich der Rechenkern für Android-App und Linux-App. |
| `web/js/geometry.js` | Geometrie der Live-Vorschau (Ritzel, Spannrolle). |
| `web/js/csg.js` | Boolesche Operationen mit `manifold-3d` (WebAssembly). Liefert geschlossene Körper. |
| `web/js/step.js` | STEP-Download: fertige Dateien aus dem Release, eigene Werte über `cloud.js`. |
| `web/js/zeichnung.js` | Reiter Technische Zeichnung: fertige Serie und eigene Werte. |
| `web/js/cloud.js` | Startet einen Bau mit eigenen Werten über den Vermittler in `worker/` (Adresse in `web/js/config.js`). |
| `web/js/print-data.js` | Inhalt des Reiters Druck-Empfehlungen und der Seite [3D-Druck](3d-druck.md). |
| `web/js/zahnprofil.js`, `speichen.js` | Gemeinsame Kontur-Mathematik. `npm test` hält sie gleich mit der Python-Seite. |
| `android/` | **Android-App** (Kotlin-WebView, kopiert `web/` ins App-Paket). |
| `linux/` | **Linux-App** (GTK im Cinnamon-Stil). `bauen-deb.sh` baut das Paket. |
| `linux/freecad-starter/` | Doppelklick-Starter, der FreeCAD mit dem Bedienfeld öffnet. |
| `freecad/main.py` | **FreeCAD-Version:** Einstiegspunkt, lädt alle Module. |
| `freecad/zahnrad_ui.py` | Das Bedienfeld mit Eingaben, Knöpfen und dem Speichern der Werte. |
| `freecad/zahnrad_generator.py` | Geometrie: Skizze des Zahnprofils und Aufbau des 3D-Körpers. |
| `freecad/zahnprofil.py`, `speichen_geometrie.py` | Kontur-Mathematik, ohne FreeCAD-Import. |
| `freecad/zeichnung.py` | Technische Zeichnung: Ansichten, Schnitt und Maße aus dem CAD-Körper. |
| `freecad/zeichnung_blatt.py`, `zeichnung_export.py`, `zeichnung_sprache.py` | Anordnung und Prüfung der Bemaßung, Ausgabe als SVG, PDF und DXF, englische Texte. Ohne FreeCAD-Import. |
| `freecad/build_zeichnung.py` | Erstellt die Zeichnung ohne Oberfläche. Nutzt die Linux-App. |
| `tools/zeichnungen_serie.py` | Zeichnet die ganze Serie für die Web-Version (läuft in `release-serie.yml`). |
| `freecad/build_headless.py` | Baut STEP und STL ohne Oberfläche. Nutzen die Release-Serie in GitHub Actions und der STEP-Bau der Linux-App. |
| `worker/` | STEP-Vermittler (Cloudflare Worker) für den Cloud-Bau mit eigenen Werten. |
| `tools/` | Prüfungen und Hilfen: `golden-test.mjs` (`npm test`), `dicht-test.mjs` (`npm run test:dicht`), `gen-readme.mjs` (`npm run docs`). |
| `.github/workflows/` | Veröffentlichung der Webseite, Bau der APK und der Release-Serie, Prüfungen. |
| `bilder/`, `docs/` | Bilder und diese Dokumentation. |

## Eine Quelle statt zwei

Die Geometrie gibt es zweimal: in Python für das CAD und in JavaScript für die Vorschau. Wer zwei Fassungen pflegt, bekommt früher oder später Abweichungen, und dann zeigt der Konfigurator etwas anderes, als in der STEP-Datei steht. Zwei Vorkehrungen verhindern das.

**Parameter gibt es nur einmal.** Eingabefelder, Standardwerte und die Grenzen der Zähnezahl stehen ausschließlich in `params.json`. FreeCAD liest die Datei beim Start, die Web-Version bekommt sie beim Bauen ins Bundle gepackt. Werte also bitte nirgendwo sonst eintragen.

**Die Formeln werden nachgerechnet.** Die gemeinsame Kontur-Mathematik (`zahnprofil`, `speichen_geometrie` bzw. `speichen.js`) liegt in Modulen, die weder FreeCAD noch Three.js brauchen. `npm test` rechnet beide Fassungen für rund 20 Parametersätze durch und vergleicht Radien, Konturpunkte und Speichen-Öffnungen auf ein Nanometer genau. Jede Abweichung lässt den Lauf scheitern, und das auf jedem Zweig (siehe `.github/workflows/pruefen.yml`).

Dafür reichen `python3` und Node ab Version 20. FreeCAD und Three.js müssen nicht installiert sein.

```
npm test
```
