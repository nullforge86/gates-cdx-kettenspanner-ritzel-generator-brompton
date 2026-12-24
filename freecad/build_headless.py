# build_headless.py
# Baut das Gates-CDX-Ritzel headless (ohne FreeCAD-GUI) und exportiert
# STEP + STL. Nutzt ausschliesslich die bestehende Baulogik aus
# zahnrad_generator.py / zahnrad_params.py -- keine Aenderung am Original.
#
# Aufruf:  freecadcmd build_headless.py
# Parameter kommen ueber die Umgebungsvariable PARAMS_JSON (JSON-Objekt,
# ueberschreibt nur die angegebenen Felder; Rest = Standardwerte).
#
# Gebaut werden Ritzel und Riemenschutz-Buegel. Steht in PARAMS_JSON das
# Feld "bauteil": "rolle", entsteht stattdessen die Spannrolle — sie haengt
# an keiner Zaehnezahl und braucht daher keine Serie. Mit "buegel": false
# entsteht nur das Ritzel (Linux-App ohne Buegel-Haekchen).

import os
import sys

REPO_DIR = os.environ.get('REPO_DIR', os.path.dirname(os.path.abspath(__file__)))
if REPO_DIR not in sys.path:
    sys.path.insert(0, REPO_DIR)

import FreeCAD as App
import Part

from zahnrad_generator import ZahnradVollGenerator
from zahnrad_params import DEFAULT_FIELDS
from ritzel_params import lade_parameter


def baue_rolle_datei(out_dir):
    """Spannrolle als STEP + STL. Eigene Standardwerte, eigener Dateiname —
    die Rolle haengt an keiner Zaehnezahl."""
    from zahnrad_params import default_fields
    from rolle_generator import baue_rolle
    import MeshPart

    params = lade_parameter(default_fields('rolle'))
    print("Baue Spannrolle mit Parametern:")
    import json
    print(json.dumps(params, indent=2, ensure_ascii=False))

    shape = baue_rolle(params)
    basis = "spannrolle_d%.0f_b%.0f" % (params['rolle_d'], params['rolle_b'])
    step_pfad = os.path.join(out_dir, basis + ".step")
    stl_pfad = os.path.join(out_dir, basis + ".stl")
    shape.exportStep(step_pfad)
    mesh = MeshPart.meshFromShape(
        Shape=shape, LinearDeflection=0.05, AngularDeflection=0.5, Relative=False)
    mesh.write(stl_pfad)
    print(f"Fertig: {step_pfad}")
    print(f"Fertig: {stl_pfad}")


def main():
    out_dir = os.environ.get('OUTPUT_DIR', 'output')
    os.makedirs(out_dir, exist_ok=True)

    # Welches Bauteil? Die Rolle geht einen eigenen, kuerzeren Weg.
    roh = os.environ.get('PARAMS_JSON', '')
    mit_buegel = True
    if roh:
        import json as _json
        try:
            wahl = _json.loads(roh)
            mit_buegel = bool(wahl.get('buegel', True))
            if wahl.get('bauteil') == 'rolle':
                App.newDocument("ZahnradDokument")
                baue_rolle_datei(out_dir)
                return
        except ValueError:
            pass

    params = lade_parameter(DEFAULT_FIELDS)
    print("Baue Ritzel mit Parametern:")
    import json
    print(json.dumps(params, indent=2, ensure_ascii=False))

    App.newDocument("ZahnradDokument")

    generator = ZahnradVollGenerator()
    teil = generator.make_fertigteil(params)

    if teil is None or not teil.Shape.isValid() or teil.Shape.Volume <= 0:
        print("Fehler: Es konnte kein gueltiger Koerper erzeugt werden.")
        sys.exit(1)

    z = int(params['zaehne'])
    basisname = f"ritzel_z{z}"
    step_pfad = os.path.join(out_dir, f"{basisname}.step")
    stl_pfad = os.path.join(out_dir, f"{basisname}.stl")

    Part.export([teil], step_pfad)

    # STL über MeshPart mit definierter Auflösung exportieren —
    # exportStl() tesselliert extrem fein und erzeugt >300-MB-Dateien.
    # 0,05 mm Abweichung ist für ein ~47-mm-Druckteil mehr als genau.
    import MeshPart
    mesh = MeshPart.meshFromShape(
        Shape=teil.Shape,
        LinearDeflection=0.05,
        AngularDeflection=0.5,
        Relative=False,
    )
    mesh.write(stl_pfad)

    print(f"Fertig: {step_pfad}")
    print(f"Fertig: {stl_pfad}")

    if not mit_buegel:
        return

    # ── Riemenschutz-Buegel (parametrisch) — STEP + STL ──
    from riemenschutz_generator import baue_buegel
    buegel = baue_buegel(
        params['zaehne'], params['spitzen_abstand'], params['spitzen_d'])
    if not buegel.isValid() or buegel.Volume <= 0:
        print("Warnung: Buegel-Koerper ungueltig — uebersprungen.")
    else:
        b_step = os.path.join(out_dir, f"riemenschutz_z{z}.step")
        b_stl = os.path.join(out_dir, f"riemenschutz_z{z}.stl")
        buegel.exportStep(b_step)
        mesh_b = MeshPart.meshFromShape(
            Shape=buegel,
            LinearDeflection=0.05,
            AngularDeflection=0.5,
            Relative=False,
        )
        mesh_b.write(b_stl)
        print(f"Fertig: {b_step}")
        print(f"Fertig: {b_stl}")


# freecadcmd setzt __name__ auf den Modulnamen (nicht "__main__"),
# daher main() direkt aufrufen — sonst passiert still gar nichts.
main()
