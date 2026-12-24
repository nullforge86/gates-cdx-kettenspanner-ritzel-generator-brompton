# BromForge

### Gates CDX Riemenspanner-Ritzel-Generator (Brompton)

**Erzeugt Umlenkrollen und Führungsritzel für den Riemenspanner des Brompton. Läuft als Webseite, Android-App, Linux-Programm und FreeCAD-Bedienfeld.**

> English version: [README.md](README.md)

![FreeCAD](https://img.shields.io/badge/FreeCAD-1.1%2B-blue) ![Python](https://img.shields.io/badge/Python-GTK%20%7C%20PySide6-green) ![Web](https://img.shields.io/badge/Web-Browser-orange) ![Android](https://img.shields.io/badge/Android-APK-brightgreen)

[![⚙ Konfigurator öffnen](https://img.shields.io/badge/%E2%9A%99%20Konfigurator%20%C3%B6ffnen-Live--Vorschau%20im%20Browser-blue?style=for-the-badge)](https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/)

[![📱 Android-App](https://img.shields.io/badge/%F0%9F%93%B1%20Android--App-APK%20herunterladen-brightgreen?style=for-the-badge)](https://github.com/nullforge86/gates-cdx-kettenspanner-ritzel-generator-brompton/releases/download/app/ritzel-generator.apk)

Die Android-App bringt alles mit und funktioniert ohne Internet. Wie man sie installiert, steht in der [Anleitung](APK-HERUNTERLADEN.md).

<img src="bilder/titelbild.png" alt="Ritzel, Ritzel mit Speichen, Spannrolle und Riemenschutz, alles mit dem Tool erzeugt" width="720">

---

## Worum es geht

Wer sein Brompton auf den Riemenantrieb **Gates Carbon Drive (CDX)** umgebaut hat, etwa mit einem Kinetics-Umbausatz, braucht im Riemenspanner passende Umlenkrollen. Dieses Tool berechnet sie aus wenigen Maßen und liefert fertige 3D-Körper für den 3D-Drucker oder die CNC-Fräse. Es passt zum originalen wie zum umgebauten Riemenspanner.

Gemeint ist das kugelgelagerte **Führungsritzel im Riemenspanner**, nicht das Antriebsritzel an der Hinterradnabe. Es läuft mit und hält den Riemen in der Spur, überträgt aber kein Drehmoment.

---

## Vier Versionen

<table>
<tr>
<td width="50%" valign="top" align="center"><a href="docs/de/web.md"><img src="bilder/ansicht-web.png" alt="Web (Browser)" width="100%"></a><br><b>Web (Browser)</b><br>Nichts zu installieren. Im Browser einstellen und das STL laden, für die Standardgrößen auch STEP.</td>
<td width="50%" valign="top" align="center"><a href="docs/de/linux-app.md"><img src="bilder/ansicht-linux.png" alt="Linux-App (GTK, Cinnamon)" width="100%"></a><br><b>Linux-App (GTK, Cinnamon)</b><br>Eigenes Fenster im Systemdesign, ohne Browser und offline. Baut STEP lokal mit FreeCAD.</td>
</tr>
<tr>
<td width="50%" valign="top" align="center"><a href="docs/de/android.md"><img src="bilder/ansicht-android.png" alt="Android-App" height="380"></a><br><b>Android-App</b><br>Fürs Handy, läuft offline. Installation per APK.</td>
<td width="50%" valign="top" align="center"><a href="docs/de/freecad.md"><img src="bilder/panel.png" alt="FreeCAD-Bedienfeld" height="380"></a><br><b>FreeCAD-Bedienfeld</b><br>Exakte CAD-Körper mit echten Verrundungen, Export als STEP und STL.</td>
</tr>
</table>

| Ich möchte … | Version |
|---|---|
| schnell etwas ausprobieren | **Web** |
| am Rechner arbeiten, ohne Browser | **Linux-App** |
| unterwegs am Handy einstellen | **Android-App** |
| eine STEP-Datei mit eigenen Werten | **Linux-App** oder **FreeCAD** |
| exakte Verrundungen oder den Körper selbst weiter bearbeiten | **FreeCAD** |

Alle Unterschiede im Detail: [Versionen im Vergleich](docs/de/versionen.md)

---

## Schnellstart

1. **Web:** [Konfigurator öffnen](https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/), Werte eintragen, STL herunterladen. [Mehr](docs/de/web.md)
2. **Linux-App:** `linux/bauen-deb.sh` ausführen, dann `sudo apt install ./linux/dist/ritzel-generator_*_all.deb`. Danach steht „Ritzel-Generator“ im Menü. [Mehr](docs/de/linux-app.md)
3. **Android:** [APK herunterladen](https://github.com/nullforge86/gates-cdx-kettenspanner-ritzel-generator-brompton/releases/download/app/ritzel-generator.apk) und installieren. [Mehr](docs/de/android.md)
4. **FreeCAD:** Projektordner kopieren und `freecad/main.py` als Makro starten. Das Bedienfeld „Zahnrad Setup“ erscheint rechts. [Mehr](docs/de/freecad.md)

---

## Was das Tool kann

* **Alles einstellbar:** Zähnezahl von 12 bis 19, Eingriffswinkel, Zahnabstand, Kopf- und Fußrundung und die Zahntiefe.
* **Geometrie aus dem Alltag:** Ein Mittelsteg führt den Riemen (Breite und Ø einstellbar, bei Ø 0 wird er automatisch berechnet). Seitliche Mulden lassen Schmutz herausfallen, Bohrung und Absätze nehmen die Kugellager auf.
* **Speichen zum Materialsparen:** Durchbrüche im Steg, gerade oder geschwungen. Bei 19 Zähnen spart das rund ein Viertel Material. Siehe [Speichen](docs/de/speichen.md).
* **Druckfertige Dateien:** Die STL-Netze sind geschlossen, Slicer lesen sie ohne Reparatur. STEP-Dateien haben exakte CAD-Verrundungen.
* **Spannrolle und Riemenschutz-Bügel** gibt es ebenfalls.
* **Eine Quelle für alle Versionen:** Felder und Standardwerte stehen nur in `params.json`. `npm test` prüft, dass Web und CAD gleich rechnen, `npm run test:dicht` prüft, dass die Netze geschlossen sind.
* **Im Einsatz erprobt:** gedruckt aus PA12-CF und inzwischen über 2800 km gelaufen. Siehe [3D-Druck](docs/de/3d-druck.md).

---

## Dokumentation

Die Seiten bauen aufeinander auf. Wer neu ist, liest sie am besten der Reihe nach.

| Thema | Seite |
|---|---|
| 1 · Die vier Versionen im Vergleich | [versionen.md](docs/de/versionen.md) |
| 2 · Web-Version | [web.md](docs/de/web.md) |
| 3 · Linux-App (GTK, Cinnamon) | [linux-app.md](docs/de/linux-app.md) |
| 4 · Android-App | [android.md](docs/de/android.md) |
| 5 · FreeCAD-Bedienfeld | [freecad.md](docs/de/freecad.md) |
| 6 · 3D-Druck (PA12-CF) | [3d-druck.md](docs/de/3d-druck.md) |
| 7 · Speichen | [speichen.md](docs/de/speichen.md) |
| 8 · Passende Kugellager | [kugellager.md](docs/de/kugellager.md) |
| 9 · Projektstruktur | [projektstruktur.md](docs/de/projektstruktur.md) |
| 10 · Rechtliches und Haftung | [rechtliches.md](docs/de/rechtliches.md) |

---

## Rechtliches

Gates® und CDX® sind eingetragene Marken der Gates Corporation, Brompton und Kinetics sind Marken ihrer jeweiligen Eigentümer. Dieses Projekt ist ein unabhängiges Hobby-Tool und hat mit den Herstellern nichts zu tun. Die Geometrie wurde selbst vermessen. Die Teile sind **nur für den privaten Gebrauch** gedacht, im Straßenverkehr fährst du sie auf eigene Verantwortung. Mehr dazu unter [Rechtliches und Haftung](docs/de/rechtliches.md).
