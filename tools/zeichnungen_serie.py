#!/usr/bin/env python3
"""Technische Zeichnungen der Serie fuer die Web-Version.

Die Web-Seite kann nicht selbst zeichnen (dafuer braucht es den CAD-Koerper).
Dieses Skript zeichnet darum alle Groessen mit Standardwerten auf Vorrat, auf
Deutsch und Englisch. Ergebnis im Zielordner:

  ritzel_z14_de_1.svg ...   Blaetter fuer die Anzeige
  ritzel_z14_de.pdf / .dxf  Downloads
  ritzel_z14_buegel_de ...  dasselbe mit Blatt fuer den Riemenschutz-Buegel
  index.json                Liste aller Teile (liest web/js/zeichnung.js)

Aufruf:   python3 tools/zeichnungen_serie.py ZIEL [teil ...]
          teil = rolle oder Zaehnezahl; ohne Angabe die ganze Serie
          teil = eigen: Werte aus PARAMS_JSON (build-ritzel.yml, Dateien eigen_de.pdf ...)
Umgebung: FREECADCMD (Standard: freecadcmd), JOBS (Standard: 2)
"""

import concurrent.futures
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Muss zu release-serie.yml und SERIE_MIN/SERIE_MAX in web/js/step.js passen.
SERIE = ['rolle'] + [str(z) for z in range(12, 20)]


def zeichne(teil, ziel):
    """Zeichnet ein Teil in beiden Sprachen, Ritzel der Serie ohne und mit
    Buegel; der Koerper wird nur einmal gebaut."""
    if teil == 'eigen':
        werte = json.loads(os.environ.get('PARAMS_JSON') or '{}')
    else:
        werte = {'bauteil': 'rolle'} if teil == 'rolle' else {'zaehne': int(teil)}
    basis = teil if teil in ('eigen', 'rolle') else 'ritzel_z' + teil
    varianten = [(basis, werte)]
    if teil not in ('eigen', 'rolle'):
        varianten.append((basis + '_buegel', {**werte, 'buegel': True}))
    eintraege, koerper = {}, None
    with tempfile.TemporaryDirectory(dir=ziel) as tmp:
        for basis, werte, sprache in [(b, w, s) for b, w in varianten for s in ('de', 'en')]:
            aus = os.path.join(tmp, basis + sprache)
            params = {**werte, 'sprache': sprache}
            env = {**os.environ, 'PARAMS_JSON': json.dumps(params), 'OUTPUT_DIR': aus,
                   'REPO_DIR': os.path.join(WURZEL, 'freecad')}
            if koerper:
                env['KOERPER'] = koerper
            lauf = subprocess.run([*shlex.split(os.environ.get('FREECADCMD', 'freecadcmd')),
                                   os.path.join(WURZEL, 'freecad', 'build_zeichnung.py')],
                                  env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors='replace')
            # freecadcmd meldet Fehler im Skript nicht zuverlaessig ueber den
            # Rueckgabewert, darum zaehlt der Bericht.
            try:
                with open(os.path.join(aus, 'bericht.json'), encoding='utf-8') as f:
                    bericht = json.load(f)
            except (OSError, ValueError):
                raise RuntimeError('%s (%s): keine Zeichnung\n%s' % (teil, sprache, (lauf.stdout + lauf.stderr)[-3000:]))
            # Bei freien Werten gibt es die Zeichnung trotzdem, die Seite weist darauf hin.
            if bericht['verstoesse'] and teil != 'eigen':
                raise RuntimeError('%s (%s): %s' % (teil, sprache, '; '.join(bericht['verstoesse'])))
            if 'Ohne Uebersetzung' in lauf.stdout:
                raise RuntimeError('%s: %s' % (teil, lauf.stdout[lauf.stdout.index('Ohne Uebersetzung'):][:500]))
            koerper = os.path.join(aus, 'koerper.brep')
            name = '%s_%s' % (basis, sprache)
            blaetter = sorted(f for f in os.listdir(aus) if f.startswith('blatt_'))
            for i, blatt in enumerate(blaetter, 1):
                shutil.copyfile(os.path.join(aus, blatt), os.path.join(ziel, '%s_%d.svg' % (name, i)))
            for endung in ('pdf', 'dxf'):
                shutil.copyfile(os.path.join(aus, 'zeichnung.' + endung), os.path.join(ziel, '%s.%s' % (name, endung)))
            eintraege[name] = {'blaetter': len(blaetter), 'titel': bericht['titel'], 'hinweise': bericht['hinweise'],
                               'masse': len(bericht['masse']), 'verstoesse': bericht['verstoesse']}
    print('fertig:', teil, flush=True)
    return eintraege


def main():
    ziel, teile = os.path.abspath(sys.argv[1]), sys.argv[2:] or SERIE
    os.makedirs(ziel, exist_ok=True)
    index = {}
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get('JOBS', '2'))) as pool:
        for eintraege in pool.map(lambda t: zeichne(t, ziel), teile):
            index.update(eintraege)
    with open(os.path.join(ziel, 'index.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=1)


main()
