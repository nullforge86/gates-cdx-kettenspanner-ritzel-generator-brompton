"""Tests für Blatt, Blattprüfung und Export der Technischen Zeichnung
(ohne GTK, ohne FreeCAD).

Aufruf im Projektordner:  python3 -m unittest discover -s linux -p 'test_*.py'
"""
import math
import os
import re
import sys
import unittest
import xml.dom.minidom

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'freecad'))
import zeichnung_export as ex  # noqa: E402
import zeichnung_sprache as sprache  # noqa: E402
from zeichnung_blatt import Ansicht, Blatt, zahl  # noqa: E402


def rechteck():
    """Rechteck 40 × 20 mm im Maßstab 2:1, Mitte auf (200, 150)."""
    bl = Blatt(titel='Probe Ø')
    a = Ansicht(bl, 'Probe', 2.0, (200.0, 150.0))
    e = [(-20, -10), (20, -10), (20, 10), (-20, 10)]
    a.kanten([('L', p, q) for p, q in zip(e, e[1:] + e[:1])])
    return bl, a


class Zeichnung(unittest.TestCase):
    def test_zahlen(self):
        self.assertEqual([zahl(x) for x in (12.0, 10.2, 57.5096, -0.001)], ['12', '10,2', '57,51', '0'])

    def test_sauberes_blatt(self):
        bl, a = rechteck()
        a.mass((-20, 10), (20, 10), 'h', 180, wert=40)
        a.mass((20, 10), (20, -10), 'v', 250, 'Ø', wert=20)
        self.assertEqual(bl.pruefe(), [])
        self.assertEqual([m['text'] for m in bl.masse], ['40', 'Ø20'])

    def fehler(self, muster, bl):
        self.assertTrue(any(re.search(muster, f) for f in bl.pruefe()), bl.pruefe())

    def test_findet_mass_neben_der_kante(self):
        bl, a = rechteck()
        a.mass((-19, 11), (20, 10), 'h', 180)
        self.fehler('neben der Kante', bl)

    def test_findet_falschen_wert(self):
        bl, a = rechteck()
        a.mass((-20, 10), (20, 10), 'h', 180, wert=41)
        self.fehler('passt nicht zur Kante', bl)

    def test_findet_mass_im_bauteil(self):
        bl, a = rechteck()
        a.kanten([('L', (0, -10), (0, 10))])
        a.mass((-20, 10), (20, 10), 'h', 150)
        self.fehler('Masslinie kreuzt KONTUR', bl)

    def test_findet_uebereinander(self):
        bl, a = rechteck()
        a.mass((-20, 10), (20, 10), 'h', 180)
        a.mass((-20, 10), (20, 10), 'h', 181)
        self.fehler('ueberdecken sich', bl)

    def test_findet_text_im_rand(self):
        bl, _ = rechteck()
        bl.text((5, 100), 'zu weit links')
        self.fehler('ragt ueber den Rahmen', bl)

    def test_englisch(self):
        self.addCleanup(sprache.setze, 'de')
        sprache.setze('en')
        self.assertEqual(zahl(10.2), '10.2')
        for de, en in (('Werkstoff', 'Material'), ('Spannrolle Ø40 – Einzelheiten', 'Idler roller Ø40 – Details'),
                       ('CDX-Ritzel z = 17 – Schmutzabweiser', 'CDX sprocket z = 17 – Dirt shields'),
                       ('Mulden-Rundung: Eingabe 2 mm, am Körper gemessen 1 mm',
                        'Pocket rounding: input 2 mm, measured on body 1 mm'),
                       ('CDX-ROLLE-40', 'CDX-ROLLE-40'), ('B–B (10:1)', 'B–B (10:1)'), ('Ø16', 'Ø16')):
            self.assertEqual(sprache.t(de), en)
        self.assertEqual(sprache.offen(), [])
        sprache.t('Neuer Text')
        self.assertEqual(sprache.offen(), ['Neuer Text'])

    def test_hinweis_weicht_aus(self):
        bl, a = rechteck()
        for _ in range(3):
            a.hinweis((20, 0), [0, 20, -20, 40, -40], 'R5')
        self.assertEqual(bl.pruefe(), [])

    def test_export(self):
        bl, a = rechteck()
        a.kanten([('A', (0, 0), 5, 0, 2 * math.pi), ('A', (0, 0), 7, 0, 1), ('P', [(0, 0), (1, 1), (1, 1), (2, 0)])])
        a.mass((-20, 10), (20, 10), 'h', 180, 'Ø')
        xml.dom.minidom.parseString(ex.svg(bl))
        pdf = ex.pdf([bl, bl])
        start = int(pdf.rsplit(b'startxref\n', 1)[1].split()[0])
        self.assertEqual(pdf[start:start + 4], b'xref')
        for nr, ort in enumerate(re.findall(rb'(\d{10}) 00000 n', pdf), 1):
            self.assertTrue(pdf[int(ort):].startswith(b'%d 0 obj' % nr))
        self.assertIn(b'/Count 2', pdf)
        z = ex.dxf([bl]).split('\n')
        paare = list(zip(z[::2], z[1::2]))
        self.assertEqual(paare[-1], ('0', 'EOF'))
        # Ansichten in wahrer Größe: Kreis r = 5 und 40 mm lange Kante
        i = paare.index(('0', 'CIRCLE'))
        self.assertEqual(float(dict(paare[i:i + 6])['40']), 5.0)
        i = paare.index(('0', 'LINE'))
        l = dict(paare[i:i + 8])
        self.assertAlmostEqual(math.hypot(float(l['11']) - float(l['10']), float(l['21']) - float(l['20'])), 40.0)
        self.assertTrue(any(w == '%%c40' for _, w in paare))


if __name__ == '__main__':
    unittest.main()
