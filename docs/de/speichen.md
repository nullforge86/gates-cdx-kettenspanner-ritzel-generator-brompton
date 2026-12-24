# Speichen (Material sparen)

[← Übersicht](../../README.de.md) · [Alle Seiten](../../README.de.md#dokumentation)

---

Zwischen Nabe und Zahnkranz sitzt ein massiver Steg über die volle Breite. Für die Festigkeit braucht man ihn nicht. Das Teil ist eine kugelgelagerte Umlenkrolle und überträgt kein Drehmoment, der Steg hält nur den Zahnkranz mittig zur Nabe. Mit dem Feld **Speichen** lassen sich deshalb Durchbrüche hineinschneiden.

| Feld | Bedeutung |
|---|---|
| `Speichen` | Anzahl der Arme. **0 schaltet die Speichen ab** (Standard beim Ritzel), sinnvoll sind 4 bis 6. |
| `Kopf-Breite` | Breite eines Arms am Kranz, quer zur Speiche gemessen (Standard 4,5 mm). Bei `Fuß-Breite` 0 gilt sie für den ganzen Arm. Schmaler als 2 mm wird kein Arm gebaut. |
| `Fuß-Breite` | Breite eines Arms an der Nabe. 0 heißt: so breit wie `Kopf-Breite`. Ist der Fuß breiter, laufen die Öffnungen innen schmal zu. Es bleibt dort immer eine Öffnung von mindestens 1,6 mm stehen. |
| `Schwung (°)` | Bei 0° laufen die Speichen gerade nach außen. Größere Werte biegen die Arme seitlich ab. Passt der Wert nicht in den Ring, wird er automatisch verkleinert. |
| `Fuß-Schwung (°)` | Verschiebt den Fuß an der Nabe. Positive Werte geben mehr Bogen, negative weniger. Bei 0 bleibt der Fuß, wo er ist. |
| `Wandstärke` | Material, das am Zahnkranz und rund um Bohrung und Lagersitz mindestens stehen bleibt (Standard 2,0 mm). Am Zylinder (Nabe) stehen die Speichen direkt an, solange diese Wand dort eingehalten ist. Je dicker die Wand, desto schmaler wird der freie Ring. Unter 5 mm bleibt der Steg voll. |
| `Speichen-Dicke` | Dicke der Arme quer zur Scheibe. Bei 0 sind die Arme so breit wie das Ritzel. Ein kleinerer Wert setzt sie auf beiden Seiten gleich weit zurück, Kranz und Nabe bleiben voll. Der Grund der Stufe läuft mit einer Hohlkehle in Nabe und Kranz, es bleibt dort keine scharfe Kante. Dünner als 2 mm werden die Arme nicht. Beim flachen Druck hängen zurückgesetzte Arme unten in der Luft und brauchen Stützen. |
| `Speichen-Rundung` | Eckenradius der Öffnungen. Er wird direkt in die Skizze gezeichnet, nicht als 3D-Verrundung. Am Kranz darf er größer sein als die Armbreite, damit auch schmale Arme weich in den Kranz laufen. An der Nabe ist er höchstens so groß wie die Armbreite. |
| `Kantenradius` | Rundet die Kanten der Öffnungen an den Stirnflächen (0 = scharf). Dieses Feld gibt es nur im FreeCAD-Bedienfeld. |

## Tropfenform

Mit `Fuß-Breite` und `Speichen-Rundung` werden die Öffnungen zu Tropfen: am Kranz rund, an der Nabe schmal. Ein guter Startpunkt für eine Spannrolle mit 45 mm Außen-Ø:

| Feld | 10 Speichen | 12 Speichen |
|---|---|---|
| `Kopf-Breite` | 3,0 | 2,5 |
| `Fuß-Breite` | 4,5 | 3,5 |
| `Schwung (°)` | 20 | 25 |
| `Fuß-Schwung (°)` | 0 | 10 |
| `Speichen-Rundung` | 4,0 | 4,0 |

Sobald die Arme schwingen oder einer der beiden Fuß-Werte nicht 0 ist, werden beide Enden so rund wie möglich gebaut, höchstens mit der eingestellten Rundung. Eine Ausnahme ist die flache Ecke am Kranz: Sie bekommt automatisch einen größeren Radius, sonst bliebe dort eine Kante sichtbar. Passen die Werte nicht in den Ring, macht das Tool zuerst Kopf und Fuß schmaler und nimmt erst danach Fuß-Schwung und Schwung zurück. Was dann wirklich gebaut wird, steht oben in der Infozeile.

## Ab wann es sich lohnt

Wie weit die Speichen nach außen reichen dürfen, bestimmt nicht der Zahnfuß, sondern die Schmutzmulde. Sie wird über den `Mulden-Winkel` zur Stirnfläche hin tiefer und reicht dort rund 2,8 mm weiter nach innen als am Mittelsteg. Erst unterhalb davon steht Material über die volle Breite. Bleiben zwischen Nabenkragen und Zahnkranz weniger als 5 mm frei, baut das Tool gar keine Speichen und der Steg bleibt voll.

Mit den Standardwerten liegt die Grenze bei 17 Zähnen:

| Zähne | Freier Ring | Ersparnis mit 5 geraden Speichen |
|---|---|---|
| ≤ 16 | < 5 mm | keine, Steg bleibt voll |
| 17 | 6,4 mm | 4,9 cm³ (≈ 5,2 g) |
| 18 | 8,0 mm | 6,6 cm³ (≈ 7,0 g) |
| 19 | 9,6 mm | 8,6 cm³ (≈ 9,1 g) |

## Ab wann die Felder erscheinen

Reicht der Platz nicht, zeigt der Abschnitt statt der Eingabefelder nur einen Hinweis mit dem freien Ring, den du hast, und dem, der nötig ist. Sobald genug Platz da ist, erscheinen die Felder von selbst. Eingetragene Werte bleiben gemerkt, zählen aber nicht, solange die Felder ausgeblendet sind.

Die Schwellen stehen in `params.json` beim Abschnitt Speichen unter `sichtbar_ab`, getrennt für Ritzel (`sec4`) und Spannrolle (`rsec2`):

| Wert | Bedeutung |
|---|---|
| `ring_mm` | Mindestbreite des freien Rings (Standard 5 mm). Kleinere Werte wirken nicht, weil unter 5 mm nie Speichen gebaut werden. |
| `flaeche_mm2` | Mindestfläche des freien Rings in mm² (Standard beim Ritzel 500 mm², bei der Spannrolle 0 = wird nicht geprüft). |
| `wand_mm` | Wandstärke, mit der gerechnet wird (Standard 2 mm, nur beim Ritzel). Das Feld `Wandstärke` selbst zählt hier nicht mit. |

Beim Ritzel heißt das mit den Standardwerten:

| Nabe und Bohrung | Felder erscheinen | Freie Fläche dort |
|---|---|---|
| Nabe Ø 20 mm | ab 17 Zähnen | 606 mm² |
| ohne Nabe (`Nabe Ø` 0), Bohrung 10 bis 12 mm | ab 15 Zähnen | 565 bis 518 mm² |

Nach einer Änderung muss die Web-Version neu gebaut werden (`npm run build`). FreeCAD liest die Datei beim Start.

Wer auch bei kleineren Ritzeln Speichen möchte, muss vorher `Tiefe am Steg` oder `Mulden-Winkel` verkleinern.

Die Spannrolle hat keinen Zahnkranz und keine Mulden. Bei ihr sind standardmäßig 5 Speichen eingeschaltet. `Schwung (°)` und `Speichen-Dicke` gibt es bei ihr genauso wie beim Ritzel, die Wandstärke ergibt sich aus `Nabe Ø` und `Dicke der Lauffläche`.

## Speichen und STEP

Die fertigen Release-Dateien für 12 bis 19 Zähne sind ohne Speichen gebaut. Sobald du Speichen einschaltest, weichen deine Werte vom Standard ab, und die Web-Version bietet dann nur noch das STL an. Ein STEP mit Speichen baut dir die [Linux-App](linux-app.md) lokal mit FreeCAD, oder du erzeugst den Körper direkt im [FreeCAD-Bedienfeld](freecad.md).
