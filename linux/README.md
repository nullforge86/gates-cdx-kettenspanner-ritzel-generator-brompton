# Linux-App

> **GTK im Cinnamon-Stil, kein Chrome.** Chrome ist nur für die Web-Version (`../web/`) zuständig. Diese
> Anwendung öffnet weder ein Chrome-Fenster noch einen `localhost`-Link noch eine installierte Chrome-Web-App.

Ein eigenständiges GTK-Programm im Systemdesign von Cinnamon und Mint. Formular, Reiter und Knöpfe sind GTK-Bausteine, ein Browser ist nicht im Spiel, und alles läuft offline.

Gerechnet wird mit der Logik aus `../web/`. Sie läuft im Hintergrund, die Oberfläche liest die Felder daraus aus und schreibt Änderungen zurück. Nur die 3D-Vorschau ist eine WebView. Downloads landen in `~/Downloads`.

**STEP lokal:** Die STEP-Knöpfe bauen mit dem installierten FreeCAD (`../freecad/build_headless.py`), nie über die Cloud oder ein GitHub-Release. FreeCAD wird in dieser Reihenfolge gesucht: zuerst die Umgebungsvariable `RITZEL_FREECADCMD`, dann `freecadcmd` oder `FreeCADCmd` im PATH, zuletzt das Flatpak `org.freecad.FreeCAD`. Das Fehlerprotokoll liegt in `~/.cache/ritzel-generator/letzter-step-bau.log`.

| Datei | Inhalt |
|---|---|
| `ritzel-generator.py` | Die Anwendung |
| `step_lokal.py` | Lokaler STEP-Bau mit FreeCAD, ohne GTK und dadurch testbar |
| `zeichnung_ansicht.py` | Reiter „Technische Zeichnung“: Anzeige, PDF und DXF speichern |
| `test_zeichnung.py` | Tests für Blatt, Blattprüfung und Export der Zeichnung |
| `test_step_lokal.py` | Tests zum STEP-Bau: `python3 -m unittest discover -s linux -p 'test_*.py'` |
| `bauen-deb.sh` | Baut das Paket `dist/ritzel-generator_<version>_all.deb` |
| `freecad-starter/` | Doppelklick-Starter für die FreeCAD-Version (`../freecad/`) |

## Bauen und installieren

```bash
npm install            # einmalig
linux/bauen-deb.sh
sudo apt install ./linux/dist/ritzel-generator_*_all.deb
```

Danach „Ritzel-Generator“ im Anwendungsmenü starten oder `ritzel-generator` im Terminal eingeben.

## Ohne Installation ausprobieren

```bash
npm run build:shell && npm run build:viewer
python3 linux/ritzel-generator.py
```

Aus dem Projektordner gestartet, nutzt das Programm die `web/` des Projekts und nicht die installierte Kopie.

Nötig sind `python3-gi`, `gir1.2-gtk-3.0` und `gir1.2-webkit2-4.1`, für STEP zusätzlich FreeCAD (`flatpak install flathub org.freecad.FreeCAD`).
