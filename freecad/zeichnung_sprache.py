# zeichnung_sprache.py
# Sprache der Technischen Zeichnung. Der Zeichen-Code schreibt deutsche Texte;
# Blatt.text() und die Hinweise laufen durch t(). Bei Englisch kommt die
# Uebersetzung aus der Tabelle und Zahlen bekommen einen Dezimalpunkt.
#
# Neuer deutscher Text im Zeichen-Code: hier eintragen. Nach einer englischen
# Zeichnung listet offen(), was noch fehlt; build_zeichnung.py gibt es aus.

import re

SPRACHE = 'de'
_fehlend = set()

# ganze Texte
TEXTE = {
    # Schriftfeld
    'Benennung': 'Title', 'Zeichnungsnummer': 'Drawing no.', 'Werkstoff': 'Material',
    'nicht festgelegt': 'not specified', 'Volumen': 'Volume', 'Maßstab': 'Scale', 'Format': 'Size',
    'Allgemeintoleranzen': 'General tolerances', 'Datum': 'Date', 'Blatt': 'Sheet', 'Projektion': 'Projection',
    'siehe Ansichten': 'see views',
    # Blatt 1
    'Kenndaten (am CAD-Körper gemessen)': 'Key data (measured on CAD body)', 'Hinweise': 'Notes',
    'Zähnezahl': 'Number of teeth', 'Zahnteilung (Sehne)': 'Tooth pitch (chord)', 'Teilungswinkel': 'Pitch angle',
    'Teilkreis Ø': 'Pitch circle Ø', 'Kopfkreis Ø': 'Tip circle Ø', 'Fußkreis Ø': 'Root circle Ø',
    'Riemenführung': 'Belt guide', '  Fläche bis Drehachse': '  Flat to axis',
    '  Höhe über Lückengrund': '  Height above gap root',
    'Außen-Ø': 'Outer Ø', 'Breite': 'Width', 'Laufkranz-Dicke': 'Tread thickness',
    # Blatt 2 und 3
    'Weitere Angaben': 'Further data', 'Rundung der Zahnkontur': 'Tooth contour rounding',
    'Seitliche Schmutzabweiser': 'Side dirt shields', 'siehe Blatt 3': 'see sheet 3',
    'Volle Scheibe: keine weiteren Einzelheiten': 'Solid disc: no further details',
    'Schmutzabweiser': 'Dirt shields', 'Anzahl': 'Quantity', 'Lage': 'Position',
    'mittig in jeder Zahnlücke, beide Seiten gleich': 'centred in each tooth gap, both sides equal',
    # Riemenschutz-Buegel
    'Riemenschutz-Bügel (am CAD-Körper gemessen)': 'Belt guard (measured on CAD body)', 'Rückansicht': 'Rear view',
    'Passend zu': 'Fits', 'Dicke am Bund': 'Thickness at collar', 'Arm': 'Arm', 'Fuß': 'Foot', 'Armende': 'Arm end', 'Sackloch': 'Blind hole',
    'bündig mit dem Fuß, gleiche Ellipse': 'flush with the foot, same ellipse', 'von der Rückseite': 'from the rear face',
    # Speichen-Oeffnung
    'Nr.': 'No.', 'Art': 'Type', 'Radius': 'Radius', 'Mitte x': 'Centre x', 'Mitte y': 'Centre y',
    'Anfang x': 'Start x', 'Anfang y': 'Start y', 'Bogen': 'Arc', 'Gerade': 'Line',
    'Kontur W auf halber Breite (Ursprung = Drehachse)': 'Contour W at mid-width (origin = axis)',
    'Lage und Maße der Öffnungen': 'Position and size of openings',
    'Anzahl, gleichmäßig verteilt': 'Quantity, equally spaced', 'kleinste Armbreite': 'Smallest arm width',
    'Fläche je Öffnung': 'Area per opening', 'W ab Zahn oben, links herum': 'W from top tooth, ccw',
    'Wand bis Lückengrund': 'Wall to gap root', 'Dicke der Speichen': 'Spoke thickness',
    'Kantenradius': 'Edge radius', 'Hohlkehle am Rand': 'Fillet at rim',
    # Namen in den Hinweisen (wie in der App)
    'Bohrung Ø': 'Bore Ø', 'Lagersitz Ø': 'Bearing seat Ø', 'Nabe Ø': 'Hub Ø', 'Lagersitz Tiefe': 'Bearing seat depth',
    'Kopf Ø': 'Head Ø', 'Fuß Ø': 'Foot Ø', 'Tiefe': 'Depth', 'Mitte-Mitte': 'Center-to-center', 'Breite Z': 'Width Z',
    'Riemenführung Breite': 'Belt guide width', 'Riemenführung Ø': 'Belt guide Ø', 'Steg Breite': 'Web width',
    'Tiefe am Steg': 'Depth at web', 'Mulden-Winkel': 'Pocket angle', 'Mulden-Breite': 'Pocket width',
    'Mulden-Rundung': 'Pocket rounding', 'Zahn-Rundung': 'Tooth rounding', 'Kanten-Rundung': 'Edge rounding',
    'Speichen-Dicke': 'Spoke thickness', 'Speichen': 'Spokes', 'Kantenradius der Speichen': 'Spoke edge radius',
}

# zusammengesetzte Texte; Klammern in der Vorlage sind Gruppen, \1 .. werden
# selbst wieder uebersetzt
MUSTER = [
    (r'Gates-CDX-Ritzel z = (\d+)', r'Gates CDX sprocket z = \1'),
    (r'CDX-Ritzel z = (\d+)', r'CDX sprocket z = \1'),
    (r'Spannrolle Ø(.+?)', r'Idler roller Ø\1'),
    (r'(.+) – Einzelheiten', r'\1 – Details'),
    (r'(.+) – Schmutzabweiser', r'\1 – Dirt shields'),
    (r'Riemenschutz-Bügel z = (\d+)', r'Belt guard z = \1'),
    (r'CDX-BÜGEL-Z(\d+)', r'CDX-GUARD-Z\1'),
    (r'Ritzel z = (\d+)', r'Sprocket z = \1'),
    (r'verjüngt sich gerade von (.+) auf (.+) mm', r'straight taper from \1 to \2 mm'),
    (r'Ellipse (.+ × .+) mm', r'Ellipse \1 mm'),
    (r'(Ø.+), (.+) tief', r'\1, \2 deep'),
    (r'(\d+) von (\d+)', r'\1 of \2'),
    (r'(\d+)-Eck, Breite (.+) mm', r'\1-sided, width \2 mm'),
    (r'(\d+) je Stirnseite, (\d+) gesamt', r'\1 per face, \2 in total'),
    (r'Y \(Schnitt durch die Lücke\)(.*)', r'Y (section through the gap)\1'),
    (r'Z \(Lücke von außen\)(.*)', r'Z (gap from outside)\1'),
    (r'Seitlicher Schmutzabweiser, Schnitt wie Y(.*)', r'Side dirt shield, section as Y\1'),
    (r'1\. Alle Maße in mm\. Maße in Klammern sind Hilfsmaße\.',
     r'1. All dimensions in mm. Dimensions in brackets are auxiliary.'),
    (r'2\. Sichtbare Kanten breit, verdeckte Kanten nicht dargestellt \(siehe Schnitt A–A\)\.',
     r'2. Visible edges wide, hidden edges not shown (see section A–A).'),
    (r'3\. Schnitt A–A: oben durch einen Zahn, unten durch eine Zahnlücke\.',
     r'3. Section A–A: top through a tooth, bottom through a tooth gap.'),
    (r'3\. Schnitt A–A: oben durch einen Zahn, unten durch eine Zahnlücke \(in die Ebene gedreht\)\.',
     r'3. Section A–A: top through a tooth, bottom through a tooth gap (rotated into the plane).'),
    (r'3\. Schnitt A–A: oben durch eine Speiche, unten durch eine Öffnung \(in die Ebene gedreht\)\.',
     r'3. Section A–A: top through a spoke, bottom through an opening (rotated into the plane).'),
    # Hinweise ueber dem Blatt
    (r'(.+): Eingabe (.+), am Körper gemessen (.+)', r'\1: input \2, measured on body \3'),
    (r'CAD-Körper hat (\d+) Zähne statt (\d+)', r'CAD body has \1 teeth instead of \2'),
    (r'Riemenführung: Der Ring steht nicht über den Lückengrund hinaus und ist am fertigen Körper nicht vorhanden',
     r'Belt guide: the ring does not rise above the gap root and is not present on the finished body'),
    (r'Speichen: (\d+) Öffnungen am Körper statt (\d+)', r'Spokes: \1 openings on the body instead of \2'),
    (r'Speichen: am Körper keine Öffnungen vorhanden', r'Spokes: no openings on the body'),
    (r'Speichen: Kontur W ist nicht geschlossen', r'Spokes: contour W is not closed'),
    (r'(.+): am Körper nicht wie eingegeben vorhanden', r'\1: not present on the body as entered'),
    (r'(.+): am Körper nicht vorhanden', r'\1: not present on the body'),
    # Blattpruefung
    (r'Blatt (\d+): (.+)', r'Sheet \1: \2'),
    (r'Text "(.+)" ragt ueber den Rahmen', r'text "\1" crosses the frame'),
    (r'Texte "(.+)" und "(.+)" ueberdecken sich', r'texts "\1" and "\2" overlap'),
    (r'Text "(.+)" wird von (.+) gekreuzt', r'text "\1" is crossed by \2'),
    (r'Masslinie kreuzt (.+) bei (.+)', r'dimension line crosses \1 at \2'),
    (r'(.+): Massanfang (.+) liegt (.+) mm neben der Kante', r'\1: dimension origin \2 is \3 mm off the edge'),
    (r'(.+): Mass (.+) passt nicht zur Kante \((.+) statt (.+)\)',
     r'\1: dimension \2 does not match the edge (\3 instead of \4)'),
]
_MUSTER = [(re.compile(a), b) for a, b in MUSTER]
# braucht keine Uebersetzung: Zahlen, Einheiten, Kennbuchstaben, Zeichnungsnummern
_NEUTRAL = re.compile(r'(CDX-(RITZEL-Z|ROLLE-).+|A3|[A-Z](–[A-Z])?( \(.+\))?|[^A-Za-zÄÖÜäöüß]*'
                      r'(R|mm|cm|z)?[^A-Za-zÄÖÜäöüß]*)$')


def setze(sprache):
    global SPRACHE
    SPRACHE = 'en' if sprache == 'en' else 'de'
    _fehlend.clear()


def englisch():
    return SPRACHE == 'en'


def t(text):
    """Text in der eingestellten Sprache."""
    if SPRACHE == 'de':
        return text
    if text in TEXTE:
        return TEXTE[text]
    for muster, neu in _MUSTER:
        m = muster.fullmatch(text)
        if m:
            return re.sub(r'\\(\d)', lambda g: _teil(m.group(int(g.group(1)))), neu)
    if not _NEUTRAL.match(text) and text not in TEXTE.values():
        _fehlend.add(text)
    return text


def _teil(text):
    if text in TEXTE:
        return TEXTE[text]
    for muster, neu in _MUSTER:
        m = muster.fullmatch(text)
        if m:
            return re.sub(r'\\(\d)', lambda g: _teil(m.group(int(g.group(1)))), neu)
    return text


def offen():
    """Texte, fuer die seit setze() keine Uebersetzung gefunden wurde."""
    return sorted(_fehlend)
