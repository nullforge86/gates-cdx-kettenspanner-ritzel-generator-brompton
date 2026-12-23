# Speichen (Material sparen)

[← Übersicht](../../README.de.md) · [Alle Seiten](../../README.de.md#dokumentation)

---

Zwischen Nabe und Zahnkranz sitzt ein massiver Steg über die volle Breite. Für die Festigkeit braucht man ihn nicht. Das Teil ist eine kugelgelagerte Umlenkrolle und überträgt kein Drehmoment, der Steg hält nur den Zahnkranz mittig zur Nabe. Mit dem Feld **Speichen** lassen sich deshalb Durchbrüche hineinschneiden.

| Feld | Bedeutung |
|---|---|
| `Speichen` | Anzahl der Arme. **0 schaltet die Speichen ab** (Standard beim Ritzel), sinnvoll sind 4 bis 6. |
| `Speichen Breite` | Breite eines Arms, quer zur Speiche gemessen (Standard 4,5 mm). |
| `Schwung (°)` | Bei 0° laufen die Speichen gerade nach außen. Größere Werte biegen die Arme seitlich ab. Passt der Wert nicht in den Ring, wird er automatisch verkleinert. |
| `Wandstärke` | Material, das am Zahnkranz **und** an der Nabe stehen bleibt (Standard 2,0 mm). Weil die Wand auf beiden Seiten wächst, kostet jeder Millimeter mehr den freien Ring 2 mm. Ab einer gewissen Stärke bleibt der Steg deshalb voll. Die Obergrenzen: 2,5 mm bei 17 Zähnen, 3,0 mm bei 18, 4,0 mm bei 19. |
| `Speichen-Dicke` | Dicke der Arme quer zur Scheibe. Bei 0 sind die Arme so breit wie das Ritzel. Ein kleinerer Wert setzt sie auf beiden Seiten gleich weit zurück, Kranz und Nabe bleiben voll. Der Grund der Stufe läuft mit einer Hohlkehle in Nabe und Kranz, es bleibt dort keine scharfe Kante. Dünner als 2 mm werden die Arme nicht. Beim flachen Druck hängen zurückgesetzte Arme unten in der Luft und brauchen Stützen. |
| `Speichen-Rundung` | Eckenradius der Öffnungen. Er wird direkt in die Skizze gezeichnet, nicht als 3D-Verrundung. Am Kranz darf er größer sein als die Armbreite, damit auch schmale Arme weich in den Kranz laufen. An der Nabe ist er höchstens so groß wie die Armbreite. |
| `Kantenradius` | Rundet die Kanten der Öffnungen an den Stirnflächen (0 = scharf). Dieses Feld gibt es nur im FreeCAD-Bedienfeld. |

## Ab wann es sich lohnt

Wie weit die Speichen nach außen reichen dürfen, bestimmt nicht der Zahnfuß, sondern die Schmutzmulde. Sie wird über den `Mulden-Winkel` zur Stirnfläche hin tiefer und reicht dort rund 2,8 mm weiter nach innen als am Mittelsteg. Erst unterhalb davon steht Material über die volle Breite. Bleiben zwischen Nabenkragen und Zahnkranz weniger als 5 mm frei, baut das Tool gar keine Speichen und der Steg bleibt voll.

Mit den Standardwerten liegt die Grenze bei 17 Zähnen:

| Zähne | Freier Ring | Ersparnis mit 5 geraden Speichen |
|---|---|---|
| ≤ 16 | < 5 mm | keine, Steg bleibt voll |
| 17 | 6,4 mm | 4,9 cm³ (≈ 5,2 g) |
| 18 | 8,0 mm | 6,6 cm³ (≈ 7,0 g) |
| 19 | 9,6 mm | 8,6 cm³ (≈ 9,1 g) |

Wer auch bei kleineren Ritzeln Speichen möchte, muss vorher `Tiefe am Steg` oder `Mulden-Winkel` verkleinern.

Die Spannrolle hat keinen Zahnkranz und keine Mulden. Bei ihr sind standardmäßig 5 Speichen eingeschaltet. `Schwung (°)` und `Speichen-Dicke` gibt es bei ihr genauso wie beim Ritzel, die Wandstärke ergibt sich aus `Nabe Ø` und `Dicke der Lauffläche`.

## Speichen und STEP

Die fertigen Release-Dateien für 12 bis 19 Zähne sind ohne Speichen gebaut. Sobald du Speichen einschaltest, weichen deine Werte vom Standard ab, und die Web-Version bietet dann nur noch das STL an. Ein STEP mit Speichen baut dir die [Linux-App](linux-app.md) lokal mit FreeCAD, oder du erzeugst den Körper direkt im [FreeCAD-Bedienfeld](freecad.md).
