# build_zeichnung.py
# Baut das Teil wie build_headless.py und zeichnet daraus die Technische
# Zeichnung: SVG je Blatt (Anzeige), PDF und DXF. STEP und STL entstehen
# weiterhin nur in build_headless.py.
#
# Aufruf:  freecadcmd build_zeichnung.py
# Umgebung wie dort: PARAMS_JSON, OUTPUT_DIR, REPO_DIR.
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

import zeichnung_export
from ritzel_params import lade_parameter
from zahnrad_params import default_fields
from zeichnung import Zeichnung


def main():
    out_dir = os.environ.get('OUTPUT_DIR', 'output')
    os.makedirs(out_dir, exist_ok=True)
    try:
        rolle = json.loads(os.environ.get('PARAMS_JSON') or '{}').get('bauteil') == 'rolle'
    except ValueError:
        rolle = False
    params = lade_parameter(default_fields('rolle' if rolle else 'ritzel'))
    App.newDocument('ZahnradDokument')
    if rolle:
        from rolle_generator import baue_rolle
        shape = baue_rolle(params)
    else:
        from zahnrad_generator import ZahnradVollGenerator
        teil = ZahnradVollGenerator().make_fertigteil(params)
        shape = teil.Shape if teil else None
    if shape is None or not shape.isValid() or shape.Volume <= 0:
        print('Fehler: Es konnte kein gueltiger Koerper erzeugt werden.')
        sys.exit(1)

    z = Zeichnung(shape, params, rolle, melden=print)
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
        json.dump({'titel': z.titel, 'hinweise': z.m.hinweise, 'verstoesse': verstoesse,
                   'masse': [m for b in z.blaetter for m in b.masse]}, f, ensure_ascii=False, indent=1)
    print('Zeichnung fertig: %d Blätter' % len(z.blaetter))


# freecadcmd setzt __name__ auf den Modulnamen, darum direkt aufrufen
main()
