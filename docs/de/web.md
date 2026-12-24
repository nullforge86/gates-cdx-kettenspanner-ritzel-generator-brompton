# Web-Version

[← Übersicht](../../README.de.md) · [Alle Seiten](../../README.de.md#dokumentation)

---

<img src="../../bilder/ansicht-web.png" alt="Web-Konfigurator im Browser" width="720">

**Direkt im Browser, ohne Installation:** <https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/>

Zahnprofil, Schmutzmulden, Riemenführung, Nabe und Lagersitze ändern sich sofort, wenn du einen Wert anpasst. Die 3D-Ansicht lässt sich mit Maus oder Finger drehen und zoomen.

Oben gibt es die Reiter **Ritzel**, **Spannrolle**, **Technische Zeichnung** und **Druck-Empfehlungen**, daneben den Sprachumschalter **DE / EN**. Beim Wechseln bleiben deine Werte stehen, bis du die Seite neu lädst. Die Erklärungen zu den Feldern sind anfangs eingeklappt. Der Knopf **ⓘ** rechts in der Reiterleiste blendet sie ein und aus, und der Browser merkt sich die Einstellung für den nächsten Besuch.

## Herunterladen

Das **STL** kommt immer direkt aus dem Browser, egal welche Werte du eingetragen hast. Es ist ein geschlossenes Netz, das Slicer wie Orca, Prusa oder Cura ohne Reparatur einlesen. Die Verrundungen sind dabei angenähert.

Heruntergeladen wird nur das Ritzel. Setzt du das Häkchen **Mit Riemenschutz-Bügel**, erscheint der Bügel in der Vorschau, und du bekommst Ritzel und Bügel zusammen als ZIP. Das gilt für STL und STEP.

Ein **STEP** mit exakten CAD-Verrundungen gibt es für die Standardwerte sofort: Für 12 bis 19 Zähne liegen fertige Dateien im Release „serie“.

Weichen deine Werte vom Standard ab, erscheint der Knopf **STEP für diese Werte bauen**. GitHub baut die Datei dann mit FreeCAD, das dauert ein paar Minuten. Lass die Seite so lange offen, der Download startet von selbst. Das gilt auch für die Spannrolle. Ohne Wartezeit und ohne Internet geht es mit der [Linux-App](linux-app.md) oder [FreeCAD](freecad.md).

## Technische Zeichnung

Der Reiter **Technische Zeichnung** zeigt das bemaßte Teil auf zwei bis vier Blättern, zum Speichern als PDF oder DXF. Mit dem Häkchen **Mit Riemenschutz-Bügel** kommt ein Blatt für den Bügel dazu. Für Ritzel mit 12 bis 19 Zähnen und für die Spannrolle ist sie mit Standardwerten sofort da. Das Mausrad vergrößert, mit gedrückter Maustaste verschiebst du das Blatt, ein Doppelklick zeigt es wieder ganz. Steht die Seite auf Englisch, ist auch die Zeichnung englisch.

Weichen deine Werte vom Standard ab, klickst du auf **Zeichnung erstellen**. GitHub zeichnet sie dann mit FreeCAD, das dauert ein paar Minuten. Lass die Seite so lange offen. Die Zeichnung bleibt da, bis du die Seite neu lädst, speichere sie also vorher. Ohne Wartezeit im Netz geht es mit der [Linux-App](linux-app.md#technische-zeichnung).

## Als App installieren

Der Knopf „Als App installieren“ legt die Webseite als Browser-App ab. Sie startet dann in einem eigenen Fenster und funktioniert nach dem ersten Besuch auch ohne Netz. Das ist aber **nicht** die Linux-Anwendung, auch wenn der Name ähnlich klingt. Die echte Linux-App beschreibt die Seite [Linux-App](linux-app.md).
