// ── Druck-Empfehlungen: EINZIGE Datenquelle (Single Source of Truth) ─
// Wird von zwei Ausgaben genutzt:
//   • web/js/print.js   → rendert den App-Tab (HTML)
//   • tools/gen-readme.mjs → generiert die README-Abschnitte (Markdown)
// Werte NUR hier pflegen; danach `npm run build` (baut App + READMEs).
// Zweisprachig (de/en) in einem, damit nichts doppelt gepflegt wird.

export const H = {
  de: {
    heading: '🖨️ Druck-Empfehlungen: PA12-CF für Gates CDX Ritzel',
    fieldtest: '✅ Im Einsatz erprobt: Ein Ritzel aus PA12-CF ist in rund 5 Monaten 2800 bis 2850 km gelaufen und noch immer in Betrieb.',
    props_label: 'Eigenschaften PA12-CF',
    settings: 'Druckeinstellungen',
    printers: 'Kompatible Drucker für PA12-CF',
    reqs: 'Anforderungen',
    notes: 'Wichtige Hinweise',
    finish: 'Oberfläche glätten und versiegeln (optional)',
    finish_warn: 'Funktionsflächen abkleben, weder beschichten noch schleifen: Lagersitz und Bohrung (Passung für das F605-2RS) sowie die Zahnflanken, auf denen der Riemen läuft.',
    disclaimer: '⚠️ Die Angaben stammen aus Herstellerangaben, Datenblättern, Drucker-Dokumentationen, Erfahrungen aus der Community und eigener Praxis. Eine Garantie gibt es nicht. Bitte vor dem Einsatz selbst testen und mit aktuellen Quellen abgleichen. Gedacht für Hobby-Projekte, eine kommerzielle Nutzung nur mit Genehmigung.',
  },
  en: {
    heading: '🖨️ Print recommendations: PA12-CF for Gates CDX sprocket',
    fieldtest: '✅ Proven in use: a PA12-CF sprocket has run 2,800 to 2,850 km over about 5 months and is still in service.',
    props_label: 'PA12-CF properties',
    settings: 'Print settings',
    printers: 'Compatible printers for PA12-CF',
    reqs: 'Requirements',
    notes: 'Important notes',
    finish: 'Smoothing and sealing the surface (optional)',
    finish_warn: 'Mask the functional surfaces and neither coat nor sand them: bearing seat and bore (the fit for the F605-2RS) and the tooth flanks the belt runs on.',
    disclaimer: '⚠️ This information comes from manufacturer specs, datasheets, printer documentation, community experience and my own use. There is no guarantee. Test it yourself before relying on it and check it against current sources. Meant for hobby projects; commercial use only with permission.',
  },
};

// Materialeigenschaften von PA12-CF (relevant fürs Ritzel im Riemenantrieb)
export const PROPS = {
  de: [
    'sehr verschleißfest', 'steif und formstabil', 'geringe Feuchtigkeitsaufnahme',
    'gute Gleiteigenschaften (leiser Lauf)', 'hohe Dauerfestigkeit',
    'chemikalienbeständig', 'leicht',
  ],
  en: [
    'highly wear-resistant', 'stiff and dimensionally stable', 'low moisture absorption',
    'good sliding properties (quiet running)', 'high fatigue endurance',
    'chemically resistant', 'lightweight',
  ],
};

export const SPECS = [
  { p:{de:'Filament',en:'Filament'},
    v:{de:'PA12-CF',en:'PA12-CF'},
    d:{de:'Nylon mit Kohlenstofffasern. Sehr verschleißfest und steif, nimmt weniger Feuchtigkeit auf als PA6.',
       en:'Nylon reinforced with carbon fibre. Very wear-resistant and stiff, absorbs less moisture than PA6.'} },
  { p:{de:'Düse',en:'Nozzle'},
    v:{de:'≥ 0,4 mm, gehärteter Stahl',en:'≥ 0.4 mm, hardened steel'},
    d:{de:'Die Fasern verstopfen kleinere Düsen und schleifen Messing ab. Deshalb eine Düse aus gehärtetem Stahl oder mit Rubinspitze nehmen.',
       en:'The fibres clog smaller nozzles and wear down brass, so use a hardened steel or ruby-tipped nozzle.'} },
  { p:{de:'Füllung',en:'Infill'},
    v:{de:'100 %',en:'100%'},
    d:{de:'Die Flansche brauchen volle Füllung, sonst halten sie nicht lange.',
       en:'The flanges need full infill, otherwise they will not last.'} },
  { p:{de:'Schichthöhe',en:'Layer height'},
    v:{de:'0,12–0,16 mm',en:'0.12–0.16 mm'},
    d:{de:'Die Zahnflanken führen den Riemen. Je feiner die Lagen, desto ruhiger und vibrationsärmer läuft er.',
       en:'The tooth flanks guide the belt. Finer layers make it run more smoothly, with less vibration.'} },
  { p:{de:'Druckgeschwindigkeit',en:'Print speed'},
    v:{de:'langsam, ca. 20–40 mm/s',en:'slow, about 20–40 mm/s'},
    d:{de:'Das Filament ist abrasiv und zähflüssig. Langsam gedruckt haften die Schichten besser und die Maße stimmen genauer.',
       en:'The filament is abrasive and viscous. Printing slowly improves layer adhesion and dimensional accuracy.'} },
  { p:{de:'Kühlung (Bauteillüfter)',en:'Cooling (part fan)'},
    v:{de:'0–20 %, so wenig wie möglich',en:'0–20%, as little as possible'},
    d:{de:'Zu viel Kühlung schwächt die Schichthaftung. Den Bauteillüfter also aus lassen oder nur ganz schwach laufen lassen.',
       en:'Too much cooling weakens layer adhesion, so keep the part fan off or very low.'} },
  { p:{de:'Orientierung',en:'Orientation'},
    v:{de:'flach auf der Stirnfläche',en:'flat on the end face'},
    d:{de:'Die Zähne entstehen so von der Seite, die Flanken brauchen kein Stützmaterial.',
       en:'The teeth are then printed from the side and the flanks need no support.'} },
  { p:{de:'Unterstützung',en:'Support'},
    v:{de:'nur Nabe und Öffnungen',en:'only hub and openings'},
    d:{de:'Der 1 mm tiefe Lagersitz druckt sich sauber ohne Stützen.',
       en:'The 1 mm deep bearing seat prints cleanly without supports.'} },
  { p:{de:'Düsen-Temperatur',en:'Nozzle temperature'},
    v:{de:'250–280 °C, Start bei 260 °C',en:'250–280 °C, start at 260 °C'},
    d:{de:'PA12-CF braucht viel und vor allem gleichmäßige Hitze. Bei 260 °C anfangen und nach Bedarf in Schritten von 5 °C anpassen.',
       en:'PA12-CF needs high and, above all, steady heat. Start at 260 °C and adjust in 5 °C steps as needed.'} },
  { p:{de:'Bett-Temperatur',en:'Bed temperature'},
    v:{de:'80–120 °C',en:'80–120 °C'},
    d:{de:'Ohne beheiztes Bett geht es nicht. Je wärmer das Bett, desto weniger verzieht sich das Teil und desto seltener lösen sich Schichten.',
       en:'A heated bed is a must. The warmer it is, the less the part warps and the less often layers separate.'} },
  { p:{de:'Gehäuse-Temperatur',en:'Chamber temperature'},
    v:{de:'60–80 °C',en:'60–80 °C'},
    d:{de:'Ein beheiztes Gehäuse macht die Druckqualität deutlich gleichmäßiger. Bei einem so anspruchsvollen Material lohnt sich das.',
       en:'A heated enclosure makes print quality noticeably more consistent. With a material this demanding, it pays off.'} },
  { p:{de:'Trocknung',en:'Drying'},
    v:{de:'8 Stunden bei 70 °C',en:'8 hours at 70 °C'},
    d:{de:'Vor dem Druck trocknen, wenn die Spule offen lag. Bei langen Drucken die Spule in einer Drybox oder mit Trockenmittel halten, denn Nylon zieht auch während des Drucks Feuchtigkeit.',
       en:'Dry before printing if the spool has been sitting open. For long prints keep the spool in a dry box or with desiccant, because nylon keeps absorbing moisture while it prints.'} },
];

export const PRINTERS = [
  'Prusa XL + Enclosure',
  'Bambu Lab X1 Carbon',
  'Prusa MK3S+ / MK3.9S + Enclosure',
  'Zortrax M300+ / M300 Dual',
  'Ultimaker S5 Pro',
];

export const REQS = {
  de: [
    'Beheiztes Druckbett (80–120 °C)',
    'Beheiztes Gehäuse (ideal 60–80 °C)',
    'Zuverlässige Kühlung des Hotends',
    'Gute Haftung auf dem Bett (z. B. PEI oder Garolite)',
  ],
  en: [
    'Heated bed (80–120 °C)',
    'Heated chamber (ideally 60–80 °C)',
    'Reliable hotend cooling',
    'Good bed adhesion (e.g. PEI or Garolite)',
  ],
};

// Leitwort (t) + Detail (d) – parallel zu SPECS, damit die Darstellung
// zum Parameter-Raster passt (fettes Leitwort statt Fließtext-Block).
export const NOTES = [
  { t:{de:'PA12-CF ist anspruchsvoll', en:'PA12-CF is demanding'},
    d:{de:'Das Material verzeiht wenig. Wer noch nie mit Nylon gedruckt hat, sollte mit etwas Einfacherem anfangen.', en:'The material is unforgiving. If you have never printed nylon before, start with something easier.'} },
  { t:{de:'Lagerung', en:'Storage'},
    d:{de:'Spule trocken aufbewahren, am besten mit Silica-Gel.', en:'Keep the spool dry, ideally with silica gel.'} },
  { t:{de:'Tempern (optional)', en:'Annealing (optional)'},
    d:{de:'Wird das Teil nach dem Druck getempert, hält es Dauerlast besser aus und bleibt formstabiler. Üblich sind 1 bis 2 Stunden knapp unter der Erweichungstemperatur und danach langsames Abkühlen, die genauen Werte nennt der Hersteller. Vorher an einem Probeteil ausprobieren, denn das Teil kann sich leicht verziehen.',
       en:'Annealing the part after printing makes it stronger and more dimensionally stable under constant load. Typical is 1 to 2 hours just below the softening temperature, then a slow cool-down; the manufacturer gives the exact values. Try it on a test piece first, because the part may warp slightly.'} },
  { t:{de:'Passung für das Lager', en:'Bearing fit'},
    d:{de:'PA12-CF schwindet beim Abkühlen. Bewährt hat sich, die Bohrung für den Lager-Außenring 0,2 mm größer anzulegen, beim F605-2RS also 14,2 statt 14 mm. Dann sitzt das Lager fest. Der Schwund ist von Drucker zu Drucker anders, deshalb mit einem Probedruck prüfen.',
       en:'PA12-CF shrinks as it cools. Making the bore for the bearing outer ring 0.2 mm larger has worked well, so 14.2 instead of 14 mm for the F605-2RS. That gives a firm press fit. Shrinkage varies between printers, so check with a test print.'} },
  { t:{de:'Bruchfestigkeit', en:'Fracture strength'},
    d:{de:'PA12-CF ist sehr steif, aber spröder als reines PA12. Schläge und Überlast verträgt es schlechter.',
       en:'PA12-CF is very stiff but more brittle than plain PA12. It handles impacts and overload less well.'} },
  { t:{de:'Erst ein Probeteil', en:'Test piece first'},
    d:{de:'Bevor du das eigentliche Teil druckst, einen Probedruck machen und Maße und Oberfläche prüfen.',
       en:'Before printing the real part, do a test print and check dimensions and surface.'} },
  { t:{de:'Gesundheit', en:'Health'},
    d:{de:'Beim Schleifen und Bohren entsteht feiner Faserstaub, der Atemwege und Haut reizt. Absaugung und eine FFP2- oder FFP3-Maske verwenden.',
       en:'Sanding and drilling create fine fibre dust that irritates airways and skin. Use extraction and an FFP2 or FFP3 mask.'} },
];

// Oberfläche glätten und versiegeln, rein kosmetisch und optional. Reihenfolge:
// füllen → nass schleifen → versiegeln. Funktionsflächen maskieren (H.finish_warn).
export const FINISH = [
  { t:{de:'Füllen', en:'Fill'},
    d:{de:'Die Schichtlinien mit dünnflüssigem Sekundenkleber, Epoxid (z. B. XTC-3D) oder 2K-Füllprimer füllen. Schleifen allein reicht bei faserverstärktem Nylon nicht.',
       en:'Fill the layer lines with thin CA glue, epoxy (e.g. XTC-3D) or 2K filler primer. Sanding alone is not enough on fibre-reinforced nylon.'} },
  { t:{de:'Nass schleifen', en:'Wet-sand'},
    d:{de:'In Stufen von 240 über 400 und 600 bis 1000 oder feiner. Nass geschliffen bleibt der Faserstaub gebunden. Wer trocken arbeitet, trägt eine FFP2- oder FFP3-Maske.',
       en:'Work up from 240 through 400 and 600 to 1000 or finer. Sanding wet keeps the fibre dust down. For dry work, wear an FFP2 or FFP3 mask.'} },
  { t:{de:'Versiegeln', en:'Seal'},
    d:{de:'Eine dünne Schicht Epoxid oder 2K-PU-Klarlack auftragen, der UV- und wetterfest ist. Das Nylon vorher entfetten und leicht anschleifen, sonst hält die Schicht schlecht. Bei Bedarf hilft ein Haftvermittler für Kunststoff.',
       en:'Apply a thin coat of epoxy or UV- and weather-resistant 2K PU clear coat. Degrease and lightly scuff the nylon first, otherwise the coat will not stick well. A plastic adhesion promoter helps if needed.'} },
  { t:{de:'Reihenfolge', en:'Order'},
    d:{de:'Wer tempert, tempert zuerst und versiegelt danach. Die Hitze würde die Beschichtung zerstören.',
       en:'If you anneal, do it before sealing. The heat would ruin the coating.'} },
  { t:{de:'Nicht ratsam', en:'Not advisable'},
    d:{de:'Chemisches Dampfglätten braucht Ameisensäure, die giftig und ätzend ist. Das lässt man als Hobby besser bleiben. Heißluft oder Flamme verziehen das Teil.',
       en:'Chemical vapour smoothing needs formic acid, which is toxic and corrosive. Better avoided at home. A heat gun or flame will warp the part.'} },
];
