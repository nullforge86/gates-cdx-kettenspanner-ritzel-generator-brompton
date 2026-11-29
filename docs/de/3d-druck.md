# 3D-Druck (PA12-CF)

[← Übersicht](../../README.de.md) · [Alle Seiten](../../README.de.md#dokumentation)

---

Dieselben Empfehlungen stehen im Reiter **Druck-Empfehlungen** des [Konfigurators](https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/). Beide werden aus einer Datei erzeugt (`web/js/print-data.js`), deshalb stimmen sie immer überein. Änderungen also dort machen und dann `npm run docs` ausführen, nicht hier im Text.

<!-- PRINT:START (auto-generiert aus web/js/print-data.js, nicht von Hand ändern; `npm run docs`) -->
> ✅ Im Einsatz erprobt: Ein Ritzel aus PA12-CF ist in rund 5 Monaten 2800 bis 2850 km gelaufen und noch immer in Betrieb.
>
> **Eigenschaften PA12-CF:** sehr verschleißfest · steif und formstabil · geringe Feuchtigkeitsaufnahme · gute Gleiteigenschaften (leiser Lauf) · hohe Dauerfestigkeit · chemikalienbeständig · leicht

### Druckeinstellungen

| Parameter | Empfehlung | Details |
|---|---|---|
| **Filament** | PA12-CF | Nylon mit Kohlenstofffasern. Sehr verschleißfest und steif, nimmt weniger Feuchtigkeit auf als PA6. |
| **Düse** | ≥ 0,4 mm, gehärteter Stahl | Die Fasern verstopfen kleinere Düsen und schleifen Messing ab. Deshalb eine Düse aus gehärtetem Stahl oder mit Rubinspitze nehmen. |
| **Füllung** | 100 % | Die Flansche brauchen volle Füllung, sonst halten sie nicht lange. |
| **Schichthöhe** | 0,12–0,16 mm | Die Zahnflanken führen den Riemen. Je feiner die Lagen, desto ruhiger und vibrationsärmer läuft er. |
| **Druckgeschwindigkeit** | langsam, ca. 20–40 mm/s | Das Filament ist abrasiv und zähflüssig. Langsam gedruckt haften die Schichten besser und die Maße stimmen genauer. |
| **Kühlung (Bauteillüfter)** | 0–20 %, so wenig wie möglich | Zu viel Kühlung schwächt die Schichthaftung. Den Bauteillüfter also aus lassen oder nur ganz schwach laufen lassen. |
| **Orientierung** | flach auf der Stirnfläche | Die Zähne entstehen so von der Seite, die Flanken brauchen kein Stützmaterial. |
| **Unterstützung** | nur Nabe und Öffnungen | Der 1 mm tiefe Lagersitz druckt sich sauber ohne Stützen. |
| **Düsen-Temperatur** | 250–280 °C, Start bei 260 °C | PA12-CF braucht viel und vor allem gleichmäßige Hitze. Bei 260 °C anfangen und nach Bedarf in Schritten von 5 °C anpassen. |
| **Bett-Temperatur** | 80–120 °C | Ohne beheiztes Bett geht es nicht. Je wärmer das Bett, desto weniger verzieht sich das Teil und desto seltener lösen sich Schichten. |
| **Gehäuse-Temperatur** | 60–80 °C | Ein beheiztes Gehäuse macht die Druckqualität deutlich gleichmäßiger. Bei einem so anspruchsvollen Material lohnt sich das. |
| **Trocknung** | 8 Stunden bei 70 °C | Vor dem Druck trocknen, wenn die Spule offen lag. Bei langen Drucken die Spule in einer Drybox oder mit Trockenmittel halten, denn Nylon zieht auch während des Drucks Feuchtigkeit. |

### Kompatible Drucker für PA12-CF

- Prusa XL + Enclosure
- Bambu Lab X1 Carbon
- Prusa MK3S+ / MK3.9S + Enclosure
- Zortrax M300+ / M300 Dual
- Ultimaker S5 Pro

**Anforderungen:** Beheiztes Druckbett (80–120 °C) · Beheiztes Gehäuse (ideal 60–80 °C) · Zuverlässige Kühlung des Hotends · Gute Haftung auf dem Bett (z. B. PEI oder Garolite)

### Wichtige Hinweise

1. **PA12-CF ist anspruchsvoll:** Das Material verzeiht wenig. Wer noch nie mit Nylon gedruckt hat, sollte mit etwas Einfacherem anfangen.
2. **Lagerung:** Spule trocken aufbewahren, am besten mit Silica-Gel.
3. **Tempern (optional):** Wird das Teil nach dem Druck getempert, hält es Dauerlast besser aus und bleibt formstabiler. Üblich sind 1 bis 2 Stunden knapp unter der Erweichungstemperatur und danach langsames Abkühlen, die genauen Werte nennt der Hersteller. Vorher an einem Probeteil ausprobieren, denn das Teil kann sich leicht verziehen.
4. **Passung für das Lager:** PA12-CF schwindet beim Abkühlen. Bewährt hat sich, die Bohrung für den Lager-Außenring 0,2 mm größer anzulegen, beim F605-2RS also 14,2 statt 14 mm. Dann sitzt das Lager fest. Der Schwund ist von Drucker zu Drucker anders, deshalb mit einem Probedruck prüfen.
5. **Bruchfestigkeit:** PA12-CF ist sehr steif, aber spröder als reines PA12. Schläge und Überlast verträgt es schlechter.
6. **Erst ein Probeteil:** Bevor du das eigentliche Teil druckst, einen Probedruck machen und Maße und Oberfläche prüfen.
7. **Gesundheit:** Beim Schleifen und Bohren entsteht feiner Faserstaub, der Atemwege und Haut reizt. Absaugung und eine FFP2- oder FFP3-Maske verwenden.

### Oberfläche glätten und versiegeln (optional)

> ⚠️ Funktionsflächen abkleben, weder beschichten noch schleifen: Lagersitz und Bohrung (Passung für das F605-2RS) sowie die Zahnflanken, auf denen der Riemen läuft.

1. **Füllen:** Die Schichtlinien mit dünnflüssigem Sekundenkleber, Epoxid (z. B. XTC-3D) oder 2K-Füllprimer füllen. Schleifen allein reicht bei faserverstärktem Nylon nicht.
2. **Nass schleifen:** In Stufen von 240 über 400 und 600 bis 1000 oder feiner. Nass geschliffen bleibt der Faserstaub gebunden. Wer trocken arbeitet, trägt eine FFP2- oder FFP3-Maske.
3. **Versiegeln:** Eine dünne Schicht Epoxid oder 2K-PU-Klarlack auftragen, der UV- und wetterfest ist. Das Nylon vorher entfetten und leicht anschleifen, sonst hält die Schicht schlecht. Bei Bedarf hilft ein Haftvermittler für Kunststoff.
4. **Reihenfolge:** Wer tempert, tempert zuerst und versiegelt danach. Die Hitze würde die Beschichtung zerstören.
5. **Nicht ratsam:** Chemisches Dampfglätten braucht Ameisensäure, die giftig und ätzend ist. Das lässt man als Hobby besser bleiben. Heißluft oder Flamme verziehen das Teil.

> ⚠️ Die Angaben stammen aus Herstellerangaben, Datenblättern, Drucker-Dokumentationen, Erfahrungen aus der Community und eigener Praxis. Eine Garantie gibt es nicht. Bitte vor dem Einsatz selbst testen und mit aktuellen Quellen abgleichen. Gedacht für Hobby-Projekte, eine kommerzielle Nutzung nur mit Genehmigung.
<!-- PRINT:END -->
