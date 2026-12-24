# Linux-App (GTK, Cinnamon-Stil)

[← Übersicht](../../README.de.md) · [Alle Seiten](../../README.de.md#dokumentation)

---

<img src="../../bilder/ansicht-linux.png" alt="Linux-App im Cinnamon-Stil" width="720">

Ein eigenständiges **GTK-Programm** für Linux Mint und Cinnamon. Formular, Reiter und Knöpfe sind echte GTK-Bausteine und übernehmen dein Systemdesign mit Farben, Schrift und Hell- oder Dunkelmodus. Es öffnet sich **kein Browser** und kein Chrome, und alles läuft offline.

Gerechnet wird mit derselben Logik wie in der Web-Version. Sie läuft unsichtbar im Hintergrund, die Oberfläche holt sich die Felder von dort. Nur die 3D-Vorschau ist eine eingebettete WebView.

Die Reiter sind dieselben wie im Web: Ritzel, Spannrolle und Druck-Empfehlungen. Dazu kommen die Sprachwahl DE/EN und ein Schalter für die Erklärungen. Heruntergeladene Dateien, also STL und STEP, landen in `~/Downloads`. Startest du das Programm ein zweites Mal, holt es einfach das offene Fenster nach vorn.

## STEP lokal mit FreeCAD

Die Linux-App baut STEP-Dateien selbst, und zwar mit dem installierten FreeCAD und derselben Baulogik wie die FreeCAD-Version (`freecad/build_headless.py`). Dafür braucht es weder Internet noch einen Cloud-Dienst, und die Werte sind frei wählbar. Gebaut wird das Ritzel oder die Spannrolle, mit dem Häkchen **Mit Riemenschutz-Bügel** auch der Bügel zum Ritzel.

FreeCAD muss dafür installiert sein, zum Beispiel mit `flatpak install flathub org.freecad.FreeCAD`. Mit Verrundungen dauert ein Bau einige Minuten. Solange er läuft, kannst du ihn über denselben Knopf abbrechen. Geht etwas schief, steht das Protokoll in `~/.cache/ritzel-generator/letzter-step-bau.log`.

## Installieren

Im Projektordner das Paket bauen und einspielen:

```bash
npm install            # einmalig
linux/bauen-deb.sh
sudo apt install ./linux/dist/ritzel-generator_*_all.deb
```

Danach startest du „Ritzel-Generator“ aus dem Anwendungsmenü oder mit `ritzel-generator` im Terminal. Das Paket zieht `python3-gi`, `gir1.2-gtk-3.0` und `gir1.2-webkit2-4.1` automatisch nach.

## Ohne Installation ausprobieren

```bash
npm install && npm run build:shell && npm run build:viewer
python3 linux/ritzel-generator.py
```

Technische Details zu den Dateien stehen in [`linux/README.md`](../../linux/README.md).
