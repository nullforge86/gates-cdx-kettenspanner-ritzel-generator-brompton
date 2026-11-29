# FreeCAD-Bedienfeld

[← Übersicht](../../README.de.md) · [Alle Seiten](../../README.de.md#dokumentation)

---

Hier entsteht der echte CAD-Körper mit exakten Verrundungen. Das Bedienfeld heißt **„Zahnrad Setup“** und ist komplett auf Deutsch.

**Voraussetzungen:** FreeCAD 1.1 oder neuer, sonst nichts. Getestet ist es mit dem Flatpak unter Linux.

**Starten:**

1. Den Projektordner in dein FreeCAD-Makroverzeichnis kopieren oder an einen beliebigen anderen Ort.
2. In FreeCAD `freecad/main.py` als Makro ausführen. Das Bedienfeld dockt sich rechts an.

Unter Linux mit FreeCAD als Flatpak geht es auch per Doppelklick auf `linux/freecad-starter/Ritzel-Generator.desktop`.

<img src="../../bilder/panel.png" alt="Bedienfeld „Zahnrad Setup“" width="320">

## Bauteil wählen

Ganz oben steht die Auswahl **Bauteil** mit drei Einträgen: **Ritzel**, **Spannrolle** und **Riemenschutz-Bügel**. Jedes Bauteil bringt seine eigenen Felder und Knöpfe mit.

Für Ritzel und Spannrolle gibt es diese Knöpfe:

| Knopf | Was er tut |
|---|---|
| **Vorschau** | Zeichnet nur die Skizze des Zahnprofils neu. Das geht in einem Augenblick. |
| **Körper erzeugen** | Baut den kompletten PartDesign-Körper. |
| **Fertigteil** | Legt eine saubere Kopie (`RitzelFertig`) ohne Feature-Baum an. Die nimmst du für den Export als STL oder STEP. |

Die Checkbox **„Rundungen anwenden“** schaltet die Verrundungen ein und aus. Sie kosten beim Berechnen die meiste Zeit. Für Entwürfe lässt man sie deshalb aus und schaltet sie erst für das fertige Teil ein.

## Riemenschutz-Bügel

Wählst du den Bügel aus, übernimmt das Bedienfeld Zähnezahl, Mitte-Mitte und Kopf-Ø vom Ritzel, damit er passt. Die Werte lassen sich danach am Bügel noch ändern.

**Riemenschutz-Bügel erzeugen** richtet sich nach der aktiven Arbeitsumgebung. In **Part** entsteht ein fertiger Körper, in **Part Design** ein Body mit Verlauf. Alle anderen Arbeitsumgebungen verhalten sich wie Part Design. Den Bügel gibt es nur für **12 bis 18 Zähne**.
