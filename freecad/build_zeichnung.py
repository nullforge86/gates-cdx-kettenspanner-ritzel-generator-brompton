# build_zeichnung.py
# Baut das Teil wie build_headless.py und zeichnet daraus die Technische
# Zeichnung: SVG je Blatt (Anzeige), PDF und DXF. STEP und STL entstehen
# weiterhin nur in build_headless.py.
#
# Aufruf:  freecadcmd build_zeichnung.py
# Umgebung wie dort: PARAMS_JSON, OUTPUT_DIR, REPO_DIR. PARAMS_JSON darf
# zusaetzlich "sprache" enthalten ("de" oder "en"). Mit "buegel": true kommt
# beim Ritzel ein Blatt fuer den Riemenschutz-Buegel dazu.
#
# Der Koerper liegt danach als koerper.brep im Ausgabeordner. Steht in der
# Umgebung KOERPER ein solcher Pfad, wird nicht neu gebaut, sondern nur
# gezeichnet (Sprache gewechselt).
#
# bericht.json haelt fest, welche Masse gezeichnet wurden, wo der Koerper von
# der Eingabe abweicht (hinweise) und was die Blattpruefung bemaengelt
# (verstoesse, im Normalfall leer).

import json
import os
import sys

REPO_DIR = os.environ.get('REPO_DIR', os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import FreeCAD as App
import Part

import zeichnung_export
from ritzel_params import lade_parameter
from zahnrad_params import default_fields
from zeichnung import Zeichnung
from zeichnung_sprache import offen, t


def main():
    out_dir = os.environ.get('OUTPUT_DIR', 'output')
    os.makedirs(out_dir, exist_ok=True)
    try:
        eingabe = json.loads(os.environ.get('PARAMS_JSON') or '{}')
    except ValueError:
        eingabe = {}
    rolle, sprache = eingabe.get('bauteil') == 'rolle', eingabe.get('sprache', 'de')
    params = lade_parameter(default_fields('rolle' if rolle else 'ritzel'))
    App.newDocument('ZahnradDokument')
    fertig = os.environ.get('KOERPER')
    if fertig and os.path.isfile(fertig):
        shape = Part.Shape()
        shape.read(fertig)
    elif rolle:
        from rolle_generator import baue_rolle
        shape = baue_rolle(params)
    else:
        from zahnrad_generator import ZahnradVollGenerator
        teil = ZahnradVollGenerator().make_fertigteil(params)
        shape = teil.Shape if teil else None
    if shape is None or not shape.isValid() or shape.Volume <= 0:
        print('Fehler: Es konnte kein gueltiger Koerper erzeugt werden.')
        sys.exit(1)

    shape.exportBrep(os.path.join(out_dir, 'koerper.brep'))
    buegel = None
    if eingabe.get('buegel') and not rolle:
        from riemenschutz_generator import baue_buegel
        buegel = baue_buegel(params['zaehne'], params['spitzen_abstand'], params['spitzen_d'])
    z = Zeichnung(shape, params, rolle, melden=print, sprache=sprache, buegel=buegel)
    verstoesse = z.pruefe()

    def ziel(name):
        return os.path.join(out_dir, name)
    for i, blatt in enumerate(z.blaetter, 1):
        with open(ziel('blatt_%d.svg' % i), 'w', encoding='utf-8') as f:
            f.write(zeichnung_export.svg(blatt))
    with open(ziel('zeichnung.pdf'), 'wb') as f:
        f.write(zeichnung_export.pdf(z.blaetter))
    with open(ziel('zeichnung.dxf'), 'w', encoding='ascii', newline='\r\n') as f:
        f.write(zeichnung_export.dxf(z.blaetter))
    with open(ziel('bericht.json'), 'w', encoding='utf-8') as f:
        json.dump({'titel': t(z.titel), 'hinweise': [t(h) for h in z.m.hinweise],
                   'verstoesse': [t(v) for v in verstoesse],
                   'masse': [m for b in z.blaetter for m in b.masse]}, f, ensure_ascii=False, indent=1)
    if offen():
        print('Ohne Uebersetzung: %s' % '; '.join(offen()))
    print('Zeichnung fertig: %d Blätter' % len(z.blaetter))


# freecadcmd setzt __name__ auf den Modulnamen, darum direkt aufrufen
main()
