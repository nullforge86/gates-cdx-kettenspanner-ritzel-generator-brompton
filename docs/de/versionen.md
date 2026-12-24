# Die vier Versionen im Vergleich

[← Übersicht](../../README.de.md) · [Alle Seiten](../../README.de.md#dokumentation)

---

Alle vier Versionen erzeugen dasselbe Ritzel. Sie unterscheiden sich darin, **wo sie laufen** und **was sie exportieren**.

| | Web | Linux-App | Android-App | FreeCAD |
|---|---|---|---|---|
| Läuft in | Browser (Chrome, Firefox, …) | eigenem GTK-Fenster im Cinnamon-Stil, **ohne Browser** | Handy | FreeCAD (z. B. als Flatpak) |
| Installation | keine | `.deb`-Paket | APK | Ordner kopieren |
| Offline | teilweise, nach dem ersten Besuch | ja | ja | ja |
| 3D-Vorschau | ja | ja | ja | im FreeCAD-Fenster |
| Verrundungen | angenähert | angenähert | angenähert | **exakt (CAD)** |
| STL-Export | ja (Bügel auf Wunsch) | ja | ja | ja (über „Fertigteil“) |
| STEP-Export | nur Standardwerte: fertige Dateien für 12 bis 19 Zähne | ja, **lokal mit FreeCAD**, beliebige Werte, ohne Internet | nein | ja (über „Fertigteil“) |
| Riemenführung Ø `0` | automatisch | automatisch | automatisch | automatisch |
| Riemenführung Breite `0` | kein Ring | kein Ring | kein Ring | kein Ring |

**Welche Version passt?**

- Schnell ausprobieren, nichts installieren: **Web**.
- Am Rechner arbeiten, ohne Browser und offline: **Linux-App**.
- Unterwegs und offline: **Android-App**.
- Exakte Verrundungen, eigene Änderungen am Körper, STEP direkt aus dem CAD: **FreeCAD**.

**STEP mit eigenen Werten:** Die Web-Version konnte eigene Werte früher über einen Cloud-Dienst als STEP bauen lassen. Dieser Dienst ist zurzeit abgeschaltet. Wer eine STEP-Datei mit eigenen Maßen braucht, nimmt die Linux-App oder FreeCAD.

Web-Version, Android-App und Linux-App rechnen mit **demselben Kern** aus `web/`. Ändert sich dort etwas, betrifft das alle drei. FreeCAD hat eigenen Python-Code und teilt mit den anderen nur `params.json`.
