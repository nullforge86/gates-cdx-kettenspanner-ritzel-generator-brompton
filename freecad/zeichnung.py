# zeichnung.py
# Technische Zeichnung aus dem FERTIGEN CAD-Koerper (Ritzel oder Spannrolle).
#
# Ablauf:
#   1. Koerper vermessen  (Messung): Zylinder, Ebenen und Schnittprofile des
#      Shapes. Die Eingabewerte dienen nur dazu, die richtige Flaeche zu
#      FINDEN — eingetragen wird immer das gemessene Mass. Weicht es von der
#      Eingabe ab (z. B. verkleinerte Rundung), steht es in `hinweise`.
#   2. Ansichten erzeugen: TechDraw rechnet die sichtbaren Kanten, der Schnitt
#      ist ein echter Schnitt durch den Koerper.
#   3. Bemassen und pruefen: zeichnung_blatt.py
#
# Der Koerper wird nur gelesen, nie veraendert.
#
# Lage: Drehachse = Z. Projektionsmethode 1 (Europa): die Ansicht von links
# steht rechts neben der Vorderansicht.

import datetime
import math

import FreeCAD as App
import Part
import TechDraw

import zahnprofil
import zeichnung_sprache
from zeichnung_blatt import (ABSTAND_1, ABSTAND_N, Ansicht, Blatt, SCHRIFT, bogen_punkte,
                             punkt_strecke, textbreite, zahl)

V = App.Vector
TOL = 2e-3                          # Zuordnung Flaeche <-> Eingabewert [mm]
MASSSTAEBE = (10.0, 5.0, 2.0, 1.0, 0.5, 0.2)      # DIN ISO 5455


# ── Kanten aus FreeCAD in 2D-Kanten wandeln ───────────────────────────────
def _kante(e, uv=lambda p: (p.x, p.y)):
    """Part-Kante -> ('L'|'A'|'P', ...) fuer Ansicht.kanten()."""
    a, b = e.FirstParameter, e.LastParameter
    c = e.Curve
    if c.TypeId == 'Part::GeomLine':
        return ('L', uv(e.valueAt(a)), uv(e.valueAt(b)))
    n = 7
    pts = [uv(e.valueAt(a + (b - a) * i / (n - 1.0))) for i in range(n)]
    if c.TypeId != 'Part::GeomCircle' and all(
            punkt_strecke(q, pts[0], pts[-1]) < 1e-4 for q in pts[1:-1]) \
            and math.dist(pts[0], pts[-1]) > 1e-6:
        return ('L', pts[0], pts[-1])
    kreis = _kreis(pts[0], pts[2], pts[4])
    if kreis and kreis[1] < 500 and all(
            abs(math.dist(q, kreis[0]) - kreis[1]) < 5e-4 for q in pts):
        m, r = kreis
        w = [math.atan2(q[1] - m[1], q[0] - m[0]) for q in pts]
        summe = sum((w[i + 1] - w[i] + math.pi) % (2 * math.pi) - math.pi for i in range(n - 1))
        if abs(abs(summe) - 2 * math.pi) < 1e-3:
            return ('A', m, r, 0.0, 2 * math.pi)
        a0 = w[0] if summe > 0 else w[-1]
        return ('A', m, r, a0, a0 + abs(summe))
    try:
        return ('P', [uv(q) for q in e.discretize(Deflection=0.005)])
    except Exception:
        return ('P', [uv(e.valueAt(a + (b - a) * i / 24.0)) for i in range(25)])


def _kreis(a, b, c):
    d = 2 * (a[0] * (b[1] - c[1]) + b[0] * (c[1] - a[1]) + c[0] * (a[1] - b[1]))
    if abs(d) < 1e-9:
        return None
    qa, qb, qc = (p[0] ** 2 + p[1] ** 2 for p in (a, b, c))
    m = ((qa * (b[1] - c[1]) + qb * (c[1] - a[1]) + qc * (a[1] - b[1])) / d,
         (qa * (c[0] - b[0]) + qb * (a[0] - c[0]) + qc * (b[0] - a[0])) / d)
    return m, math.dist(a, m)


def _punkte(k):
    if k[0] == 'L':
        return [k[1], k[2]]
    return bogen_punkte(*k[1:], toleranz=0.002) if k[0] == 'A' else list(k[1])


def _drehen(shape, basis):
    """Kopie so gedreht, dass basis = (u, v, w) auf X, Y, Z faellt; danach
    zeigt TechDraw u nach rechts und v nach oben, Blick gegen w."""
    u, v, w = basis
    m = App.Matrix(u.x, u.y, u.z, 0, v.x, v.y, v.z, 0, w.x, w.y, w.z, 0, 0, 0, 0, 1)
    return shape.transformed(m, True)


# TechDraw.projectEx liefert [V, V1, VN, VO, VI, H, ...]: sichtbare Kanten,
# weiche Uebergaenge, Naehte, Umrisse; ab H dasselbe verdeckt
_SICHTBAR, _WEICH, _UMRISS = 0, 1, 3


def sichtbare_kanten(shape, basis, weich=False):
    """Sichtbare Koerperkanten und Umrisse. Mit weich=True kommt eine zweite
    Liste dazu: die Lichtkanten an gerundeten Uebergaengen."""
    g = TechDraw.projectEx(_drehen(shape, basis), V(0, 0, 1))
    gesehen = set()
    aus = _ohne_stummel(_sammeln(g, (_SICHTBAR, _UMRISS), gesehen))
    return (aus, _sammeln(g, (_WEICH,), gesehen)) if weich else aus


def _ohne_stummel(kanten, zusatz=(), laenge=0.8):
    """Entfernt kurze Kantenreste, deren Ende frei in der Flaeche steht. Sie
    entstehen an den Naehten kleiner Rundungen und gehoeren zu keiner
    Koerperkante. Endet die Kante auf einer anderen Linie, bleibt sie.
    zusatz = weitere Strecken, an denen eine Kante enden darf."""
    zuege = [_punkte(k) for k in kanten]

    def frei(q, i):
        return not any(punkt_strecke(q, x, y) < 0.02 for j, p in enumerate(zuege) if j != i
                       for x, y in zip(p, p[1:])) and \
            not any(punkt_strecke(q, x, y) < 0.02 for x, y in zusatz)
    return [k for i, (k, p) in enumerate(zip(kanten, zuege))
            if sum(math.dist(x, y) for x, y in zip(p, p[1:])) >= laenge
            or not (frei(p[0], i) or frei(p[-1], i))]


def _sammeln(g, gruppen, gesehen):
    aus = []
    for i in gruppen:
        if g[i].isNull():
            continue
        for e in g[i].Edges:
            k = _kante(e)
            p = _punkte(k)
            m = p[len(p) // 2]
            enden = sorted((tuple(round(c, 3) for c in p[0]), tuple(round(c, 3) for c in p[-1])))
            s = (tuple(enden), round(m[0], 2), round(m[1], 2)) if k[0] != 'L' else tuple(enden)
            if s in gesehen or (k[0] == 'L' and math.dist(k[1], k[2]) < 1e-4):
                continue
            gesehen.add(s)
            aus.append(k)
    return aus


def _in_kreis(kanten, c, r):
    """Schneidet Kanten an einem Kreis ab (fuer Einzelheiten)."""
    return _schneiden(kanten, lambda p: math.dist(p, c) - r)


def _schneiden(kanten, f):
    """Behaelt den Teil der Kanten mit f(p) <= 0."""
    aus = []
    for k in kanten:
        p = _punkte(k)
        innen = [f(q) <= 1e-9 for q in p]
        if k[0] == 'L' and not all(innen):          # Gerade feiner teilen
            n = 60
            p = [(k[1][0] + (k[2][0] - k[1][0]) * i / n, k[1][1] + (k[2][1] - k[1][1]) * i / n)
                 for i in range(n + 1)]
            innen = [f(q) <= 1e-9 for q in p]
        if all(innen):
            aus.append(k)
            continue
        zug = []
        for i, q in enumerate(p):
            if i and innen[i] != innen[i - 1]:
                a, b = (p[i - 1], q) if innen[i - 1] else (q, p[i - 1])
                for _ in range(40):
                    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    a, b = (m, b) if f(m) <= 0 else (a, m)
                zug.append(a)
                if not innen[i]:
                    aus.append(('P', zug))
                    zug = []
            if innen[i]:
                zug.append(q)
        if len(zug) > 1:
            aus.append(('P', zug))
    return aus


# ── Messen am Koerper ──────────────────────────────────────────────────────
class Messung:
    """Liest Masse aus dem Koerper. Alle Radien/Laengen in mm."""

    def __init__(self, shape, params, rolle):
        self.shape, self.p, self.rolle = shape, params, rolle
        self.hinweise = []
        self.zyl, self.ebenen = [], []
        for f in shape.Faces:
            s = f.Surface
            if s.TypeId == 'Part::GeomCylinder':
                c, a = s.Center, s.Axis
                parallel = abs(abs(a.z) - 1) < 1e-6
                bb = f.BoundBox
                self.zyl.append({'r': s.Radius, 'parallel': parallel,
                                 'd': math.hypot(c.x, c.y) if parallel else None,
                                 'w': math.degrees(math.atan2(c.y, c.x)) if parallel else None,
                                 'z0': bb.ZMin, 'z1': bb.ZMax, 'f': f})
            elif s.TypeId == 'Part::GeomPlane':
                self.ebenen.append((s.Axis, s.Position, f))
        flach = [(q.z, f) for n, q, f in self.ebenen if abs(abs(n.z) - 1) < 1e-6]
        self.z_flaechen = sorted({round(z, 4) for z, _ in flach})
        # BoundBox rechnet bei Freiformflaechen mit Zugabe — Masse kommen
        # darum aus den Ebenen
        self.breite = self.z_flaechen[-1] - self.z_flaechen[0]

    def achs_zylinder(self, r_soll=None):
        """Radien der Zylinder um die Drehachse; mit r_soll der passende."""
        rs = sorted({round(z['r'], 4) for z in self.zyl if z['parallel'] and z['d'] < TOL})
        if r_soll is None:
            return rs
        nah = [r for r in rs if abs(r - r_soll) < 0.02]
        return min(nah, key=lambda r: abs(r - r_soll)) if nah else None

    def neben_zylinder(self, r_soll, d_soll):
        """Zylinder parallel zur Achse nahe Radius r_soll und Achsabstand d_soll."""
        nah = [z for z in self.zyl if z['parallel'] and abs(z['r'] - r_soll) < 0.05
               and abs(z['d'] - d_soll) < 0.05]
        return nah

    def vergleiche(self, name, soll, ist, einheit=' mm'):
        if ist is None:
            return
        if abs(soll - ist) > 0.006:
            self.hinweise.append('%s: Eingabe %s%s, am Körper gemessen %s%s'
                                 % (name, zahl(soll), einheit, zahl(ist), einheit))

    def profil(self, winkel):
        """Schnittflaeche der Halbebene bei `winkel` [Grad] als Liste von
        Gebieten; Gebiet = Liste von Umlaeufen; Umlauf = 2D-Kanten in (z, r)."""
        r = 200.0
        w = math.radians(winkel)
        e = V(math.cos(w), math.sin(w), 0)
        halb = Part.Face(Part.makePolygon([V(0, 0, -r), e * r + V(0, 0, -r),
                                           e * r + V(0, 0, r), V(0, 0, r), V(0, 0, -r)]))
        gebiete = []
        for f in self.shape.common(halb).Faces:
            gebiete.append([[_kante(k, lambda q: (q.z, q.x * e.x + q.y * e.y))
                             for k in wire.OrderedEdges] for wire in f.Wires])
        return gebiete


def umlauf_punkte(umlauf):
    """Kanten eines Umlaufs zu einem geschlossenen Punktzug verketten."""
    pts = []
    teile = [_punkte(k) for k in umlauf]
    for i, t in enumerate(teile):
        if not pts:
            n = teile[(i + 1) % len(teile)]
            if min(math.dist(t[0], n[0]), math.dist(t[0], n[-1])) < \
               min(math.dist(t[-1], n[0]), math.dist(t[-1], n[-1])):
                t = t[::-1]
        elif math.dist(pts[-1], t[-1]) < math.dist(pts[-1], t[0]):
            t = t[::-1]
        pts += t if not pts else t[1:]
    return pts


def alle_kanten(gebiete):
    return [k for g in gebiete for u in g for k in u]


# ── Blatt-Rahmen, Schriftfeld, Tabelle ─────────────────────────────────────
def rahmen(bl, titel, nr, blatt, von, massstab, gewicht):
    """Rahmen nach DIN EN ISO 5457, Schriftfeld angelehnt an DIN EN ISO 7200."""
    x0, y0, x1, y1 = 20.0, 10.0, bl.b - 10.0, bl.h - 10.0
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        bl.linie(a, b, 'RAHMEN')
    b, h = 180.0, 36.0
    x, y = x1 - b, y0
    bl.linie((x, y), (x, y + h), 'RAHMEN')
    bl.linie((x, y + h), (x1, y + h), 'RAHMEN')

    def feld(fx, fy, name, wert, gross=3.5, fett=False):
        bl.text((x + fx + 1.5, y + fy + 8.3), name, 1.8)
        bl.text((x + fx + 1.5, y + fy + 2.4), wert, gross, fett=fett)
    for yy in (12.0, 24.0):
        bl.linie((x, y + yy), (x1, y + yy), 'TABELLE')
    for xx, u, o in ((62, 0, 24), (110, 0, 24), (145, 0, 12), (145, 12, 24), (130, 24, 36)):
        bl.linie((x + xx, y + u), (x + xx, y + o), 'TABELLE')
    feld(0, 24, 'Benennung', titel, 5.0, True)
    feld(130, 24, 'Zeichnungsnummer', nr)
    feld(0, 12, 'Werkstoff', 'nicht festgelegt')
    feld(62, 12, 'Volumen', gewicht)
    feld(110, 12, 'Maßstab', massstab, 3.5 if len(massstab) < 9 else 2.5)
    feld(145, 12, 'Format', 'A3')
    feld(0, 0, 'Allgemeintoleranzen', 'nicht festgelegt')
    feld(62, 0, 'Datum', datetime.date.today().strftime('%Y-%m-%d' if zeichnung_sprache.englisch() else '%d.%m.%Y'))
    feld(145, 0, 'Blatt', '%d von %d' % (blatt, von))
    # Sinnbild Projektionsmethode 1 (DIN ISO 5456-2)
    cx, cy = x + 134.0, y + 5.5
    bl.text((x + 111.5, y + 8.3), 'Projektion', 1.8)
    bl.kreis((cx, cy), 3.0, 'SCHMAL')
    bl.kreis((cx, cy), 1.6, 'SCHMAL')
    kx = cx - 13.0
    for a, c in (((kx, cy - 1.6), (kx, cy + 1.6)), ((kx + 7, cy - 3), (kx + 7, cy + 3)),
                 ((kx, cy + 1.6), (kx + 7, cy + 3)), ((kx, cy - 1.6), (kx + 7, cy - 3))):
        bl.linie(a, c, 'SCHMAL')
    bl.linie((kx - 1.5, cy), (kx + 8.5, cy), 'MITTE')
    bl.linie((cx - 4, cy), (cx + 4, cy), 'MITTE')
    bl.linie((cx, cy - 4), (cx, cy + 4), 'MITTE')


def tabelle(bl, x, y, titel, zeilen, breiten, h=2.5, zeile=5.2):
    """Tabelle mit Oberkante y; liefert die Unterkante."""
    b = sum(breiten)
    bl.text((x, y - 4.0), titel, 3.0, fett=True)
    y -= 6.0
    oben = y
    bl.linie((x, y), (x + b, y), 'TABELLE')
    for z in zeilen:
        xx = x
        for t, br in zip(z, breiten):
            bl.text((xx + 1.5, y - (zeile + h) / 2.0 + 0.1), t, h)
            xx += br
        y -= zeile
        bl.linie((x, y), (x + b, y), 'TABELLE')
    xx = x
    for br in [0] + list(breiten):
        xx += br
        bl.linie((xx, oben), (xx, y), 'TABELLE')
    return y


def massstab_text(m):
    return '%s:1' % zahl(m) if m >= 1 else '1:%s' % zahl(1 / m)


def ansicht_titel(bl, x, y, text, m=None):
    bl.text((x, y), text + (' (%s)' % massstab_text(m) if m else ''), 5.0, anker='m')


def mittenkreuz(a, r, ueber=4.0):
    d = r + ueber / a.m
    a.kanten([('L', (-d, 0), (d, 0)), ('L', (0, -d), (0, d))], 'MITTE')


# ── Zeichnung ──────────────────────────────────────────────────────────────
class Zeichnung:
    def __init__(self, shape, params, rolle=False, melden=lambda t: None, sprache='de', buegel=None):
        zeichnung_sprache.setze(sprache)
        self.p, self.rolle, self.melden = params, rolle, melden
        self.titel = ('Spannrolle Ø%s' % zahl(params['rolle_d'])) if rolle \
            else 'Gates-CDX-Ritzel z = %d' % int(params['zaehne'])
        self.nr = ('CDX-ROLLE-%s' % zahl(params['rolle_d'])) if rolle \
            else 'CDX-RITZEL-Z%d' % int(params['zaehne'])
        # Zahn 0 bzw. Arm 0 nach oben drehen
        self.shape = shape.copy()
        self.shape.rotate(V(0, 0, 0), V(0, 0, 1), 90.0)
        self.m = Messung(self.shape, params, rolle)
        self.kenndaten = []
        self._vermessen()
        # Blatt 3 zeigt die Schmutzabweiser; ohne Mulden entfaellt es
        mulden = bool(not rolle and self.mulde)
        self.von = 2 + mulden + (buegel is not None)
        self.blaetter = [self._blatt_1(), self._blatt_2()] + ([self._blatt_3()] if mulden else [])
        if buegel is not None:
            self.blaetter.append(self._blatt_buegel(buegel))

    # ── 1. Vermessen ──
    def _vermessen(self):
        p, m = self.p, self.m
        self.r_bohrung = m.achs_zylinder(p['bohrung_d'] / 2.0) if p['bohrung_d'] > 0 else None
        self.r_lager = m.achs_zylinder(p['lager_d'] / 2.0) if p['lager_d'] > p['bohrung_d'] else None
        if self.r_lager == self.r_bohrung:
            self.r_lager = None
        self.r_nabe = m.achs_zylinder(p['nabe_d'] / 2.0) if p['nabe_d'] > p['bohrung_d'] else None
        for name, key, r in (('Bohrung Ø', 'bohrung_d', self.r_bohrung),
                             ('Lagersitz Ø', 'lager_d', self.r_lager),
                             ('Nabe Ø', 'nabe_d', self.r_nabe)):
            if r:
                m.vergleiche(name, p[key], 2 * r)
        self.z_max = m.z_flaechen[-1]
        self.oeffnungen = self._speichen()
        (self._rolle_messen if self.rolle else self._zahn_messen)()
        self.lager_z = None
        if self.r_lager:
            unten = self._profil_z(self.profil_unten, (self.r_bohrung or 0) + 0.01, self.r_lager - 0.01)
            if unten is not None:
                self.lager_z = unten
                m.vergleiche('Lagersitz Tiefe', p['lager_t'], self.z_max - unten)

    @staticmethod
    def _profil_z(gebiete, r0, r1):
        """Hoechste stirnseitige Profilkante im Radienbereich r0..r1."""
        zs = [k[1][0] for k in alle_kanten(gebiete) if k[0] == 'L'
              and abs(k[1][0] - k[2][0]) < 1e-6 and k[1][0] > 0
              and min(k[1][1], k[2][1]) < r1 and max(k[1][1], k[2][1]) > r0]
        return max(zs) if zs else None

    def _zahn_messen(self):
        p, m = self.p, self.m
        z = self.z = int(p['zaehne'])
        soll = zahnprofil.radien(p)
        r_s, r_f = p['spitzen_d'] / 2.0, p['fuss_d'] / 2.0
        kopf = m.neben_zylinder(r_s, soll['r_bahn'])
        fuss = m.neben_zylinder(r_f, soll['r_fuss_bahn'])
        if not kopf or not fuss:
            raise ValueError('Zahnkontur am CAD-Körper nicht gefunden')
        self.r_kopf, self.r_teil = kopf[0]['r'], kopf[0]['d']
        self.r_fussr, self.r_fussbahn = fuss[0]['r'], fuss[0]['d']
        self.r_aussen = self.r_teil + self.r_kopf
        self.r_fuss = self.r_fussbahn - self.r_fussr
        richtungen = {round(k['w'] % 360, 2) for k in kopf}
        if len(richtungen) != z:
            raise ValueError('CAD-Körper hat %d Zähne statt %d' % (len(richtungen), z))
        self.teilung = 360.0 / z
        self.sehne = 2 * self.r_teil * math.sin(math.pi / z)
        # Luecke nahe 6 Uhr (fuer Schnitt und Einzelheiten)
        self.w_luecke = 90.0 + self.teilung * (round(180.0 / self.teilung - 0.5) + 0.5)
        self.profil_oben = m.profil(90.0)
        self.profil_unten = m.profil(self.w_luecke)
        kanten = alle_kanten(self.profil_oben)
        zs = [q[0] for k in kanten if k[0] == 'L' for q in k[1:] if q[1] > self.r_teil - 1e-3]
        self.z_zahn = max([k[1][0] for k in kanten if k[0] == 'L' and abs(k[1][0] - k[2][0]) < 1e-6
                           and max(k[1][1], k[2][1]) > self.r_teil - 1.0] or zs)
        self.zahnbreite = 2 * self.z_zahn
        for name, key, ist in (('Kopf Ø', 'spitzen_d', 2 * self.r_kopf), ('Fuß Ø', 'fuss_d', 2 * self.r_fussr),
                               ('Tiefe', 'tiefe', self.r_aussen - self.r_fuss),
                               ('Mitte-Mitte', 'spitzen_abstand', self.sehne),
                               ('Breite Z', 'breite', self.zahnbreite)):
            m.vergleiche(name, p[key], ist)
        # Zahnflanken: Ebenen parallel zur Achse, die Kopf- UND Fussbogen beruehren
        wl = math.radians(self.w_luecke)
        cf = V(self.r_fussbahn * math.cos(wl), self.r_fussbahn * math.sin(wl), 0)
        self.flanken = []
        for n, q, f in m.ebenen:
            if abs(n.z) > 1e-6 or abs(abs((cf - q).dot(n)) - self.r_fussr) > 0.05:
                continue
            for s in (-1, 1):
                ck_w = wl + s * math.pi / z
                ck = V(self.r_teil * math.cos(ck_w), self.r_teil * math.sin(ck_w), 0)
                if abs(abs((ck - q).dot(n)) - self.r_kopf) < 0.05 and (cf - q).dot(n) * (ck - q).dot(n) < 0:
                    self.flanken.append((s, n, q))
        self.flanken = [next((x for x in self.flanken if x[0] == s), None) for s in (-1, 1)]
        self.flankenwinkel = None
        if all(self.flanken):
            a = [math.degrees(math.atan2(x[1].y, x[1].x)) % 180 for x in self.flanken]
            d = abs(a[0] - a[1]) % 180
            self.flankenwinkel = min(d, 180 - d)
        # Die Ecken der Riemenfuehrung koennen ueber den Kopfkreis hinausragen
        self.r_max = max(q[1] for k in kanten for q in _punkte(k))
        self._mulde_messen()
        self.kenndaten += [
            ('Zähnezahl', '%d' % z), ('Zahnteilung (Sehne)', zahl(self.sehne) + ' mm'),
            ('Teilungswinkel', zahl(self.teilung, 3) + '°'),
            ('Teilkreis Ø', zahl(2 * self.r_teil, 3) + ' mm'),
            ('Kopfkreis Ø', zahl(2 * self.r_aussen, 3) + ' mm'),
            ('Fußkreis Ø', zahl(2 * self.r_fuss, 3) + ' mm')] + (self.kenn_ring if self.fuehrung else [])

    def _mulde_messen(self):
        """Luecke, Mulde und Riemenfuehrung aus dem Profil der Luecke."""
        p, m = self.p, self.m
        k = [x for x in alle_kanten(self.profil_unten)]
        aussen = [x for x in k if max(q[1] for q in _punkte(x)) > 0]
        # Riemenfuehrung: achsparallele Kante ueber dem Lueckengrund
        self.fuehrung = None
        for x in aussen:
            if x[0] == 'L' and abs(x[1][1] - x[2][1]) < 1e-6 and x[1][1] > self.r_fuss + 0.02 \
                    and abs(x[1][0] + x[2][0]) < 1e-3:
                self.fuehrung = {'r': x[1][1], 'z': abs(x[1][0])}
        if self.fuehrung:
            m.vergleiche('Riemenführung Breite', p['fuehrung_w'], 2 * self.fuehrung['z'])
            self.kenn_ring = [('Riemenführung', '%d-Eck, Breite %s mm' % (self.z, zahl(2 * self.fuehrung['z']))),
                              ('  Fläche bis Drehachse', zahl(self.fuehrung['r'], 3) + ' mm'),
                              ('  Höhe über Lückengrund', zahl(self.fuehrung['r'] - self.r_fuss) + ' mm')]
        elif p.get('fuehrung_w', 0) > 0:
            m.hinweise.append('Riemenführung: Der Ring steht nicht über den Lückengrund hinaus '
                              'und ist am fertigen Körper nicht vorhanden')
        # Mulde: schraege Kante auf der Seite z > 0, Beginn an der Stegkante
        self.mulde = None
        for x in aussen:
            if x[0] == 'L' and min(x[1][0], x[2][0]) > 0.01:
                a, b = sorted((x[1], x[2]))
                dz, dr = b[0] - a[0], a[1] - b[1]
                if abs(a[1] - self.r_fuss) < 1e-3 and dr < 1e-3:
                    continue                # Lueckengrund neben der Fuehrung
                if dz > 0.3 and dr > -1e-6 and a[1] < self.r_aussen \
                        and a[1] > self.r_aussen - p['seiten_t'] - 0.05 and p['tasche_b'] > 0:
                    if self.mulde is None or a[1] > self.mulde['r']:
                        self.mulde = {'z': a[0], 'r': a[1], 'ende': b,
                                      'winkel': math.degrees(math.atan2(dr, dz))}
        if self.mulde:
            m.vergleiche('Steg Breite', p['steg_w'], 2 * self.mulde['z'])
            m.vergleiche('Tiefe am Steg', p['seiten_t'], self.r_aussen - self.mulde['r'])
            m.vergleiche('Mulden-Winkel', p['mulde_winkel'], self.mulde['winkel'], '°')
        # Muldenbreite: Seitenwaende der Tasche, parallel zur Lueckenebene
        self.mulde_b = None
        w = math.radians(self.w_luecke)
        t = V(-math.sin(w), math.cos(w), 0)
        e = V(math.cos(w), math.sin(w), 0)
        lagen = [q.dot(t) for n, q, f in m.ebenen if abs(n.z) < 1e-6 and abs(abs(n.dot(t)) - 1) < 1e-6
                 and f.CenterOfMass.dot(e) > 0 and abs(abs(q.dot(t)) - p['tasche_b'] / 2.0) < 0.05]
        if self.mulde and lagen and min(lagen) < 0 < max(lagen):
            self.mulde_b = (min(lagen), max(lagen))
            m.vergleiche('Mulden-Breite', p['tasche_b'], max(lagen) - min(lagen))
        self.mulde_r = None
        if self.mulde:
            self._quer_schneiden()
            # Bogen, der den Muldenboden (y = 0) beruehrt
            for k in alle_kanten(self.quer):
                if k[0] == 'A' and abs(k[1][1] - k[2]) < 0.01 and abs(k[1][0]) < p['tasche_b'] / 2.0:
                    self.mulde_r = k[2]
            if self.mulde_r:
                m.vergleiche('Mulden-Rundung', p['mulde_r'], self.mulde_r)
            elif p.get('mulde_r', 0) > 0 and p.get('rundungen', True):
                m.hinweise.append('Mulden-Rundung: am Körper nicht vorhanden')
        # Zahn-Rundung: Bogen am Zahnkopf im Zahnprofil
        self.zahn_r = None
        for x in alle_kanten(self.profil_oben):
            if x[0] == 'A' and max(q[1] for q in _punkte(x)) > self.r_aussen - 1e-3:
                self.zahn_r = x[2]
        if p.get('zahn_r', 0) > 0 and p.get('rundungen', True):
            if self.zahn_r:
                m.vergleiche('Zahn-Rundung', p['zahn_r'], self.zahn_r)
            else:
                m.hinweise.append('Zahn-Rundung: am Körper nicht vorhanden')

    def _speichen(self):
        """Umrisse der Speichen-Oeffnungen auf Hoehe z = 0 (exakte Kanten)."""
        n = int(round(self.p.get('speichen_n', 0) or 0))
        self.ring = None
        if n < 3:
            return []
        aus = []
        for w in self.shape.slice(V(0, 0, 1), 0.0):
            k = [_kante(e) for e in w.OrderedEdges]
            pts = umlauf_punkte(k)
            r = [math.hypot(*q) for q in pts]
            f = Part.Face(w)
            s = f.CenterOfMass
            if math.hypot(s.x, s.y) < 0.5:          # Aussenkontur, Bohrung, Nabe
                continue
            aus.append({'draht': w, 'kanten': k, 'punkte': pts, 'r0': min(r), 'r1': max(r),
                        'w': math.degrees(math.atan2(s.y, s.x)) % 360, 'flaeche': f.Area})
        if len(aus) != n:
            if aus:
                self.m.hinweise.append('Speichen: %d Öffnungen am Körper statt %d' % (len(aus), n))
            else:
                self.m.hinweise.append('Speichen: am Körper keine Öffnungen vorhanden')
        if aus:
            r0, r1 = min(o['r0'] for o in aus), max(o['r1'] for o in aus)
            self.ring = (self.m.achs_zylinder(r0) or r0, self.m.achs_zylinder(r1) or r1)
        return aus

    def _rolle_messen(self):
        p, m = self.p, self.m
        self.r_aussen = m.achs_zylinder(p['rolle_d'] / 2.0)
        if not self.r_aussen:
            raise ValueError('Lauffläche am CAD-Körper nicht gefunden')
        self.r_max = self.r_aussen
        m.vergleiche('Außen-Ø', p['rolle_d'], 2 * self.r_aussen)
        m.vergleiche('Breite', p['rolle_b'], m.breite)
        self.w_luecke = 270.0
        w_arm = 90.0
        if self.oeffnungen:
            # Schnitt oben durch einen Arm, unten durch eine Oeffnung
            rm = sum(self.ring) / 2.0

            def frei(w):
                q = V(rm * math.cos(math.radians(w)), rm * math.sin(math.radians(w)), 0)
                return not self.shape.isInside(q, 1e-6, True)

            def mitte(start, soll):
                """Mitte des naechsten freien/vollen Bereichs um `start`."""
                for d in range(0, 181):
                    for vz in (1, -1):
                        if frei(start + vz * d) == soll:
                            w = start + vz * d
                            a = b = w
                            while frei(a - 0.5) == soll and w - a < 90:
                                a -= 0.5
                            while frei(b + 0.5) == soll and b - w < 90:
                                b += 0.5
                            return (a + b) / 2.0
                return start
            self.w_luecke = mitte(270.0, True)
            w_arm = mitte(90.0, False)
        self.w_arm = w_arm
        self.profil_oben = m.profil(w_arm)
        self.profil_unten = m.profil(self.w_luecke)
        self.kante_r = None
        for x in alle_kanten(self.profil_oben):
            if x[0] == 'A' and max(q[1] for q in _punkte(x)) > self.r_aussen - 1e-3:
                self.kante_r = x
        if self.kante_r:
            m.vergleiche('Kanten-Rundung', p['kante_r'], self.kante_r[2])
        self.kenndaten += [('Außen-Ø', zahl(2 * self.r_aussen) + ' mm'), ('Breite', zahl(m.breite) + ' mm')]
        if self.ring:
            self.kenndaten.append(('Laufkranz-Dicke', zahl(self.r_aussen - self.ring[1]) + ' mm'))

    # ── 2./3. Blatt 1: Vorderansicht, Seitenansicht, Schnitt ──
    def _massstab(self):
        """Groesster Normmassstab, bei dem die drei Ansichten aufs Blatt passen."""
        for ms in MASSSTAEBE:
            if (2 * self.r_max * ms <= 150 and
                    2 * self.r_max * ms + 2 * self.m.breite * ms <= 215):
                return ms
        return MASSSTAEBE[-1]

    def _blatt_1(self):
        self.melden('Ansichten werden berechnet …')
        ms = self.ms = self._massstab()
        bl = Blatt(titel=self.titel)
        R, B = self.r_max, self.m.breite
        rahmen(bl, self.titel, self.nr, 1, self.von, massstab_text(ms), zahl(self.shape.Volume / 1000.0) + ' cm³')
        ym = 256.0 - max(R * ms, 45.0)
        xv = 20.0 + 38.0 + R * ms
        xs = xv + R * ms + 40.0 + B * ms / 2.0
        xa = max(xs + B * ms + 48.0, 322.0)
        self._vorderansicht(bl, ms, (xv, ym))
        self._seitenansicht(bl, ms, (xs, ym))
        self._schnitt(bl, ms, (xa, ym))
        y = min(ym - R * ms - 34.0, 98.0)
        unten = tabelle(bl, 26.0, y, 'Kenndaten (am CAD-Körper gemessen)', self.kenndaten, (42, 40))
        hin = ['Alle Maße in mm. Maße in Klammern sind Hilfsmaße.',
               'Sichtbare Kanten breit, verdeckte Kanten nicht dargestellt (siehe Schnitt A–A).']
        if not self.rolle:
            hin.append('Schnitt A–A: oben durch einen Zahn, unten durch eine Zahnlücke%s.'
                       % ('' if self.z % 2 else ' (in die Ebene gedreht)'))
        elif self.oeffnungen:
            hin.append('Schnitt A–A: oben durch eine Speiche, unten durch eine Öffnung (in die Ebene gedreht).')
        for i, t in enumerate(hin):
            bl.text((118.0, y - 9.0 - 5.0 * i), '%d. %s' % (i + 1, t), 2.5)
        bl.text((118.0, y - 4.0), 'Hinweise', 3.0, fett=True)
        self.unterkante = unten
        return bl

    def _vorderansicht(self, bl, ms, o):
        a = Ansicht(bl, 'Vorderansicht', ms, o)
        R, Rm = self.r_aussen, self.r_max
        fest, weich = sichtbare_kanten(self.shape, (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)), True)
        a.kanten(fest)
        a.kanten(weich, 'SCHMAL')
        mittenkreuz(a, Rm)
        y = o[1] - Rm * ms - 24.0
        w = lambda grad, r: (r * math.cos(math.radians(grad)), r * math.sin(math.radians(grad)))   # noqa: E731
        if self.rolle:
            a.mass((-R, 0), (R, 0), 'h', y, 'Ø', wert=2 * R, name='Außen-Ø')
        else:
            # Kopfkreis als Huellkreis: er beruehrt jeden Zahn
            a.kanten([('A', (0, 0), R, 0, 2 * math.pi)], 'PHANTOM')
            a.kanten([('A', (0, 0), self.r_teil, 0, 2 * math.pi)], 'MITTE')
            a.mass((-R, 0), (R, 0), 'h', y, 'Ø', wert=2 * R, name='Kopfkreis Ø')
            t = self.teilung
            # Teil- und Fusskreis von aussen durch je eine Zahnluecke
            links = self._luecke_nahe(165.0)
            a.hinweis(w(links, self.r_teil), [links, links + 4, links - 4, links - 8], 'Ø' + zahl(2 * self.r_teil),
                      name='Teilkreis Ø', wert=2 * self.r_teil, weiter=(Rm - self.r_teil) * ms,
                      durch_kontur=Rm > R + 1e-3)
            links2 = links - t if self._luecke_nahe(135.0) == links else self._luecke_nahe(135.0)
            if not self.fuehrung:       # sonst verdeckt der Ring den Lueckengrund
                a.hinweis(w(links2, self.r_fuss), [links2, links2 + 3, links2 - 3],
                          'Ø' + zahl(2 * self.r_fuss), name='Fußkreis Ø', wert=2 * self.r_fuss,
                          weiter=(Rm - self.r_fuss) * ms)
            # Teilungswinkel zwischen zwei Zahnmitten oben rechts
            k = 1
            w1, w0 = 90.0 - k * t, 90.0 - (k + 1) * t
            ra = Rm * ms + 9.0
            for x in (w0, w1):
                p, q = w(x, self.r_teil - 3.0), w(x, Rm + 2.0 / ms)
                a.kanten([('L', p, q)], 'MITTE')
            a.winkelmass((0, 0), w0, w1, ra, '%d× %s°' % (self.z, zahl(t)),
                         anker=[w(w0, R), w(w1, R)], schenkel=(Rm * ms + 2.5, Rm * ms + 2.5),
                         name='Teilungswinkel', wert=t, text_aussen=True)
        # Nabe und Speichenring als Hinweise durch eine Luecke
        basis = [self._luecke_nahe(x) for x in (320.0,)] if not self.rolle else [330.0]
        if self.r_nabe and self._nabe_sichtbar():
            basis = [self._kreis_winkel(a, self.r_nabe, basis[0])]
            a.hinweis(w(basis[0], self.r_nabe), basis[:1] + [basis[0] + 2, basis[0] - 2],
                      '(Ø%s)' % zahl(2 * self.r_nabe), name='Nabe Ø', wert=2 * self.r_nabe,
                      durch_kontur=True, weiter=(Rm - self.r_nabe) * ms)
        # Schnittverlauf A-A
        d = Rm + 10.0 / ms
        for grad, vz in ((90.0 if not self.rolle else self.w_arm, 1), (self.w_luecke, -1)):
            p, q = a.p(w(grad, d)), a.p(w(grad, d + 6.0 / ms))
            bl.linie(p, q, 'SCHNITT', a)
            # Blickrichtung: von links, die Pfeile zeigen nach rechts
            s = (q[0], q[1] - vz * 1.0)
            bl.linie((s[0] - 9.0, s[1]), s, 'SCHMAL', a)
            bl.pfeil(s, (s[0] - 1.0, s[1]), a)
            bl.text((s[0] - 13.5, s[1] - 2.5), 'A', 5.0, anker='m')
        if abs((self.w_luecke - 270.0)) > 0.01 or (self.rolle and abs(self.w_arm - 90.0) > 0.01):
            for grad in ((self.w_luecke,) if not self.rolle else (self.w_luecke, self.w_arm)):
                a.kanten([('L', (0, 0), w(grad, d))], 'MITTE')
        # Bohrung: Masslinie im Hohlraum; zuletzt, damit der Text alle
        # Mittellinien aussparen kann
        if self.r_bohrung:
            text = '(Ø%s)' % zahl(2 * self.r_bohrung)
            a.durchmesser_innen(self.r_bohrung, text, 30.0, name='Bohrung Ø', wert=2 * self.r_bohrung)
        self.ansicht_vorn = a

    def _luecke_nahe(self, grad):
        """Winkel der Zahnluecke, die `grad` am naechsten liegt."""
        return 90.0 + self.teilung * (round((grad - 90.0) / self.teilung - 0.5) + 0.5)

    @staticmethod
    def _kreis_winkel(a, r, soll):
        """Winkel nahe `soll`, an dem der Kreis r wirklich als Kante gezeichnet
        ist: Zwischen Speichen besteht er nur aus Bogenstuecken."""
        boegen = [e[1] for e in a.blatt.elemente if e[0] == 'A' and e[2] == 'KONTUR' and e[3] is a
                  and math.dist(e[1][0], a.o) < 1e-2 and abs(e[1][1] - r * a.m) < 1e-2]
        kandidaten = []
        for _, _, a0, a1 in boegen:
            rest = (math.radians(soll) - a0) % (2 * math.pi)
            if rest <= a1 - a0:
                return soll
            kandidaten.append(math.degrees((a0 + a1) / 2.0))
        return min(kandidaten, key=lambda g: abs((g - soll + 180) % 360 - 180)) if kandidaten else soll

    def _nabe_sichtbar(self):
        """Hebt sich die Nabe auf der Stirnseite als Kante ab?"""
        return any(abs(z['r'] - self.r_nabe) < TOL and z['parallel'] and z['d'] < TOL
                   and z['z1'] > self.z_max - 0.01 and z['z1'] - z['z0'] > 0.01 for z in self.m.zyl)

    def _seitenansicht(self, bl, ms, o):
        a = Ansicht(bl, 'Seitenansicht', ms, o)
        R, L = self.r_max, self.z_max
        kanten = sichtbare_kanten(self.shape, (V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0)))
        a.kanten(kanten)
        a.kanten([('L', (-L - 4 / ms, 0), (L + 4 / ms, 0))], 'MITTE')
        oben = o[1] + R * ms + ABSTAND_1
        # aeusserste Kontur je Stirnseite: hoechster Punkt der Kante dort
        def ecke(z):
            ys = [q[1] for k in kanten for q in _punkte(k) if abs(q[0] - z) < 1e-3]
            return (z, max(ys)) if ys else None
        if self.rolle:
            a.mass(ecke(-L), ecke(L), 'h', oben, wert=self.m.breite, name='Breite')
            return
        b = self.z_zahn
        a.mass(ecke(-b), ecke(b), 'h', oben, wert=self.zahnbreite, name='Zahnbreite')
        if L > b + 1e-3 and ecke(L):
            # Nabe: von der Unterseite, dort ist der Weg nach aussen frei
            unten = o[1] - R * ms - ABSTAND_1
            u = lambda z: (z, -ecke(z)[1])      # noqa: E731
            a.mass(u(-L), u(L), 'h', unten, wert=self.m.breite, name='Gesamtbreite (Nabe)')

    def _schnitt(self, bl, ms, o):
        a = self.ansicht_schnitt = Ansicht(bl, 'Schnitt A–A', ms, o)
        R, L = self.r_max, self.z_max
        w_oben = self.w_arm if self.rolle else 90.0
        for gebiete, vz, w in ((self.profil_oben, 1, w_oben), (self.profil_unten, -1, self.w_luecke)):
            for g in gebiete:
                umlaeufe = [[self._spiegel(k, vz) for k in u] for u in g]
                for u in umlaeufe:
                    a.kanten(u)
                a.schraffur([[(x, vz * y) for x, y in umlauf_punkte(u)] for u in g])
            self._dahinter(a, w, vz, gebiete)
        a.kanten([('L', (-L - 4 / ms, 0), (L + 4 / ms, 0))], 'MITTE')
        ansicht_titel(bl, o[0], o[1] + R * ms + 15.0, 'A–A')
        # Durchmesser rechts, der kleinste innen
        x = o[0] + L * ms + ABSTAND_1
        stufe = []
        if self.r_bohrung:
            z = self.lager_z if self.lager_z is not None else L
            stufe.append((self.r_bohrung, z, 'Bohrung Ø'))
        if self.lager_z is not None:
            stufe.append((self.r_lager, L, 'Lagersitz Ø'))
        if self.r_nabe and self._nabe_sichtbar():
            stufe.append((self.r_nabe, L, 'Nabe Ø'))
        if self.rolle:
            pass
        for r, z, name in sorted(stufe):
            a.mass((z, r), (z, -r), 'v', x, 'Ø', wert=2 * r, name=name)
            x += ABSTAND_N
        # Fusskreis nur, wenn er am Schnitt als Kante frei liegt
        if not self.rolle:
            z_f = self._fuss_kante()
            if z_f is not None and self.fuehrung:
                a.mass((z_f, -self.r_fuss), (z_f, 0), 'v', x, 'Ø', halb=True, wert=2 * self.r_fuss,
                       name='Fußkreis Ø')
                x += ABSTAND_N
            if self.r_max > self.r_aussen + 1e-3:
                a.mass((self.fuehrung['z'], self.r_max), (self.fuehrung['z'], 0), 'v', x, 'Ø', halb=True,
                       wert=2 * self.r_max, name='Riemenführung Ø')
                x += ABSTAND_N
        elif self.kante_r:
            k = self.kante_r
            mz = max(q[0] for q in _punkte(k))
            c = (abs(k[1][0]) , k[1][1])
            pt = (c[0] + k[2] * math.cos(math.pi / 4), c[1] + k[2] * math.sin(math.pi / 4))
            a.hinweis(pt, [45, 35, 55, 25], '2× R' + zahl(k[2]), name='Kanten-Rundung', wert=k[2])
        # Tiefenmasse links: Lagersitz in der Bohrung, Stufe der Speichen
        if self.lager_z is not None:
            r = max(self.r_bohrung - 9.0 / ms, self.r_bohrung * 0.45) if self.r_bohrung else 0
            a.mass((-self.lager_z, self.r_bohrung or 0), (-L, self.r_lager), 'h', o[1] + r * ms,
                   nachsatz=' (2×)', wert=L - self.lager_z, name='Lagersitz Tiefe', text_seite=-1)

    def _armdicke(self):
        """Dicke der zurueckgesetzten Arme, am Schnittprofil gemessen."""
        if not self.ring or not float(self.p.get('speichen_dicke', 0) or 0) > 0:
            return None
        for gebiete in (self.profil_oben, self.profil_unten):
            grund = [abs(k[1][0]) for k in alle_kanten(gebiete) if k[0] == 'L'
                     and abs(k[1][0] - k[2][0]) < 1e-6 and abs(k[1][1] - k[2][1]) > 0.2
                     and self.ring[0] < (k[1][1] + k[2][1]) / 2.0 < self.ring[1]
                     and abs(k[1][0]) < self._stirn() - 0.02]
            if grund:
                self.m.vergleiche('Speichen-Dicke', self.p['speichen_dicke'], 2 * min(grund))
                return 2 * min(grund)
        return None

    def _ring_radien_gemessen(self, dicke):
        """Kantenradius und Hohlkehle der Oeffnungen aus den Schnittprofilen."""
        aus, soll = [], float(self.p.get('speichen_kante', 0) or 0)
        r0, r1 = self.ring
        radien = [k[2] for g in (self.profil_oben, self.profil_unten) for k in alle_kanten(g)
                  if k[0] == 'A' and all(r0 - soll - 0.1 < q[1] < r1 + soll + 0.1 for q in _punkte(k))]
        if soll > 0:
            nah = [r for r in radien if abs(r - soll) < 0.01]
            if nah:
                aus.append(('Kantenradius', nah[0]))
            else:
                self.m.hinweise.append('Kantenradius der Speichen: am Körper nicht wie eingegeben vorhanden')
        kehle = [r for r in radien if r > soll + 0.01]
        if dicke and kehle:
            aus.append(('Hohlkehle am Rand', max(kehle)))
        return aus

    def _stirn(self):
        return self.m.breite / 2.0 if self.rolle else self.z_zahn

    def _fuss_kante(self):
        """z-Lage (rechts), an der die Kante des Lueckengrunds frei endet."""
        zs = [q[0] for k in alle_kanten(self.profil_unten) for q in (_punkte(k)[0], _punkte(k)[-1])
              if abs(q[1] - self.r_fuss) < 1e-3]
        return max(zs) if zs else None

    @staticmethod
    def _spiegel(k, vz):
        if vz > 0:
            return k
        if k[0] == 'L':
            return ('L', (k[1][0], -k[1][1]), (k[2][0], -k[2][1]))
        if k[0] == 'A':
            return ('A', (k[1][0], -k[1][1]), k[2], -k[4], -k[3])
        return ('P', [(x, -y) for x, y in k[1]])

    def _dahinter(self, a, winkel, vz, gebiete):
        """Sichtbare Kanten hinter der Schnittebene."""
        s = self.shape.copy()
        s.rotate(V(0, 0, 0), V(0, 0, 1), (90.0 if vz > 0 else 270.0) - winkel)
        r = 3 * self.r_aussen
        kasten = Part.makeBox(r, r, 2 * r, V(0, 0 if vz > 0 else -r, -r))
        try:
            kanten = sichtbare_kanten(s.common(kasten), (V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0)))
        except Exception as e:
            self.melden('Kanten hinter dem Schnitt ausgelassen: %s' % e)
            return
        schnitt = []
        for k in alle_kanten(gebiete):
            p = [(x, vz * y) for x, y in _punkte(k)]
            schnitt += list(zip(p, p[1:]))

        def auf_schnitt(q):
            return abs(q[1]) < 1e-3 or any(punkt_strecke(q, *t) < 5e-3 for t in schnitt)
        aus = []
        for k in kanten:
            p = _punkte(k)
            if len(p) == 2:
                p = [p[0], ((p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2), p[1]]
            if not all(auf_schnitt(q) for q in p):
                aus.append(k)
        a.kanten(_ohne_stummel(aus, schnitt))

    # ── Blatt 2: Einzelheiten ──
    def _blatt_2(self):
        self.melden('Einzelheiten werden bemaßt …')
        bl = Blatt(titel=self.titel)
        rahmen(bl, self.titel + ' – Einzelheiten', self.nr, 2, self.von, 'siehe Ansichten',
               zahl(self.shape.Volume / 1000.0) + ' cm³')
        if self.rolle:
            if self.oeffnungen:
                self._einzelheit_speiche(bl, (120.0, 40.0), 190.0, tabelle_bei=(235.0, 280.0))
            else:
                bl.text((210.0, 160.0), 'Volle Scheibe: keine weiteren Einzelheiten', 5.0, anker='m')
        else:
            self._einzelheit_zahn(bl)
            self._einzelheit_luecke(bl)
            if not self.mulde:
                self._ansicht_radial(bl, (362.0, 208.0))
            self._kennungen_yz()
            zeilen = []
            if self.zahn_r:
                zeilen.append(('Rundung der Zahnkontur', 'R%s' % zahl(self.zahn_r)))
            if self.mulde:
                zeilen.append(('Seitliche Schmutzabweiser', 'siehe Blatt 3'))
            if zeilen:
                self.y_rundungen = tabelle(bl, 326.0, 132.0, 'Weitere Angaben', zeilen, (54, 28))
            else:
                self.y_rundungen = 135.0
            if self.oeffnungen:
                self._einzelheit_speiche(bl, (112.0, 0.0), 92.0, tabelle_bei=(196.0, 132.0))
        return bl

    def _einzelheit_zahn(self, bl):
        """X: Zahnluecke in der Vorderansicht, Luecke zeigt nach oben."""
        ms = 5.0
        dreh = 90.0 - self.w_luecke
        rk = self.sehne * 0.98
        ym = self.r_teil - 1.2
        a = Ansicht(bl, 'Einzelheit X', ms, (92.0, 208.0 - ym * ms))
        s = self.shape.copy()
        s.rotate(V(0, 0, 0), V(0, 0, 1), dreh)
        fest, weich = sichtbare_kanten(s, (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)), True)
        a.kanten(_in_kreis(fest, (0, ym), rk))
        a.kanten(_in_kreis(weich, (0, ym), rk), 'SCHMAL')
        a.kanten([('A', (0, ym), rk, 0, 2 * math.pi)], 'SCHMAL')
        ansicht_titel(bl, 92.0, 208.0 - rk * ms - 9.0, 'X', ms)
        t = math.radians(self.teilung)
        kopf = [(self.r_teil * math.cos(math.pi / 2 + s_ * t / 2), self.r_teil * math.sin(math.pi / 2 + s_ * t / 2))
                for s_ in (1, -1)]
        for c in kopf:
            a.kanten([('L', (c[0] - 1.9, c[1]), (c[0] + 1.9, c[1])), ('L', (c[0], c[1] - 1.9), (c[0], c[1] + 1.9))],
                     'MITTE')
        oben = 208.0 + rk * ms + 8.0
        a.mass(kopf[0], kopf[1], 'h', oben, wert=self.sehne, name='Zahnteilung (Sehne)')
        # Kopfradius links aussen
        def auf(c, r, grad):
            return (c[0] + r * math.cos(math.radians(grad)), c[1] + r * math.sin(math.radians(grad)))
        w = 90.0 + math.degrees(t / 2) + 38.0
        a.hinweis(auf(kopf[0], self.r_kopf, w), [w, w + 8, w - 8, w + 16, w - 16, w - 24, w - 32, w + 24, w + 32, w + 40, w + 48], 'R' + zahl(self.r_kopf),
                  name='Kopfradius', wert=self.r_kopf, laengen=(18, 22, 27, 33, 40), notfalls=True)
        # Fussradius: Pfeil im Hohlraum der Luecke auf den Grund, durch den Mittelpunkt
        cf = (0.0, self.r_fussbahn)
        if self.flankenwinkel:
            self._flankenwinkel(a, dreh)
        self._fussradius(bl, a, cf)
        # Kennung in der Vorderansicht
        self._kennung(self.w_luecke, ym, self.sehne * 0.62, 'X')

    def _fussradius(self, bl, a, cf):
        """Pfeil vom Mittelpunkt auf den Lueckengrund. Richtung und Textplatz
        weichen der Kante der Riemenfuehrung aus."""
        r, text = self.r_fussr, 'R' + zahl(self.r_fussr)
        a.kanten([('L', (cf[0] - 0.7, cf[1]), (cf[0] + 0.7, cf[1])), ('L', (cf[0], cf[1] - 0.7), (cf[0], cf[1] + 0.7))],
                 'MITTE')
        p, beste = a.p(cf), None
        breite = textbreite(text, SCHRIFT)
        for grad in (60.0, 72.0, 50.0, 40.0, 30.0, 24.0):
            w = math.radians(270.0 - grad)
            q = a.p((cf[0] + r * math.cos(w), cf[1] + r * math.sin(w)))
            for dx, dy in ((2.0, -8.6), (2.0, 4.6), (2.0, -5.5), (-2.0 - breite, 4.6)):
                m = (p[0] + dx + breite / 2.0, p[1] + dy)
                s = bl.strafe(text, m, [(q, p)], False)
                if beste is None or s < beste[0]:
                    beste = (s, w, q, m)
        _, w, q, m = beste
        a._pruefpunkt((cf[0] + r * math.cos(w), cf[1] + r * math.sin(w)))
        bl.linie(p, q, 'MASSLINIE', a)
        bl.pfeil(q, p, a)
        bl.text(m, text, SCHRIFT, 0, 'm', a, mass=True)
        bl.masse.append({'ansicht': a.name, 'name': 'Fußradius', 'text': text, 'wert': r})

    def _flankenwinkel(self, a, dreh):
        """Winkel zwischen den beiden Flanken der Luecke, im Hohlraum."""
        w = math.radians(dreh)
        geraden = []
        for _, n, q in self.flanken:
            nn = (n.x * math.cos(w) - n.y * math.sin(w), n.x * math.sin(w) + n.y * math.cos(w))
            qq = (q.x * math.cos(w) - q.y * math.sin(w), q.x * math.sin(w) + q.y * math.cos(w))
            geraden.append((nn, nn[0] * qq[0] + nn[1] * qq[1]))
        (n1, d1), (n2, d2) = geraden
        det = n1[0] * n2[1] - n1[1] * n2[0]
        if abs(det) < 1e-6:
            return
        s = ((d1 * n2[1] - d2 * n1[1]) / det, (n1[0] * d2 - n2[0] * d1) / det)
        halb = self.flankenwinkel / 2.0
        # Beruehrpunkte Flanke/Kopfbogen: dort beginnen die Hilfslinien
        t = math.radians(self.teilung) / 2.0
        ank = []
        for vz, (nn, dd) in ((1, geraden[0]), (-1, geraden[1])):
            c = min(((self.r_teil * math.cos(math.pi / 2 + v * t), self.r_teil * math.sin(math.pi / 2 + v * t))
                     for v in (1, -1)), key=lambda c: abs(abs(nn[0] * c[0] + nn[1] * c[1] - dd) - self.r_kopf))
            e = nn[0] * c[0] + nn[1] * c[1] - dd
            ank.append((c[0] - e * nn[0], c[1] - e * nn[1]))
        ank.sort(key=lambda q: -q[0])
        r_ank = math.dist(s, ank[0]) * a.m
        plus = 11.0
        if self.fuehrung:
            ring = (self.fuehrung['r'] - s[1]) * a.m
            plus = next((q for q in (11.0, 5.5, 14.0, 17.0, 20.0)
                         if not r_ank + q - 1.0 < ring < r_ank + q + 6.0), 11.0)
        a.winkelmass(s, 90.0 - halb, 90.0 + halb, r_ank + plus, zahl(self.flankenwinkel) + '°', anker=ank,
                     schenkel=(r_ank, r_ank), name='Flankenwinkel', wert=self.flankenwinkel)

    def _kennung(self, winkel, r, rk, name):
        """Kreis mit Kennbuchstabe in der Vorderansicht."""
        a = self.ansicht_vorn
        w = math.radians(winkel)
        c = (r * math.cos(w), r * math.sin(w))
        a.kanten([('A', c, rk, 0, 2 * math.pi)], 'SCHMAL')
        a.blatt.buchstabe(a.p(c), rk * a.m + 4.4, winkel - 50.0, name, a)

    def _kennungen_yz(self):
        """Y als Kreis im Schnitt, Z als Blickrichtung in der Vorderansicht."""
        a = self.ansicht_schnitt
        bl, rk = a.blatt, self.z_zahn + 2.2
        c = (0.0, -(self.r_fuss + 1.2))
        a.kanten([('A', c, rk, 0, 2 * math.pi)], 'SCHMAL')
        bl.buchstabe(a.p(c), rk * a.m + 4.4, 215.0, 'Y', a)
        v = self.ansicht_vorn
        w = math.radians(self._luecke_nahe(0.0))
        e = (math.cos(w), math.sin(w))
        R = self.r_max * v.m
        q = [(v.o[0] + (R + t) * e[0], v.o[1] + (R + t) * e[1]) for t in (4.0, 12.0, 15.5)]
        bl.linie(q[1], q[0], 'SCHMAL', v)
        bl.pfeil(q[0], q[1], v)
        bl.text((q[2][0], q[2][1] - 2.5), 'Z', 5.0, anker='m')

    def _luecke_im_schnitt(self, bl, name, ms, xo, unten):
        """Schnitt durch die Zahnluecke, aussen oben; unten = Papier-y der
        Bruchlinie. Liefert Ansicht und Radius der Bruchlinie."""
        z, R = self.z_zahn, self.r_aussen
        r0 = min([self.r_fuss] + ([self.mulde['ende'][1]] if self.mulde else [])) - 2.0
        a = Ansicht(bl, name, ms, (xo, unten - r0 * ms))
        for g in self.profil_unten:
            umlaeufe = [_abschneiden(umlauf_punkte(u), r0) for u in g]
            umlaeufe = [u for u in umlaeufe if len(u) > 2]
            if not umlaeufe:
                continue
            a.kanten(_schneiden([k for u in g for k in u], lambda q: r0 - q[1]))
            a.schraffur(umlaeufe)
        n = 24
        a.kanten([('P', [(-z - 0.6 + (2 * z + 1.2) * i / n, r0 + 0.12 * math.sin(i * 1.9)) for i in range(n + 1)])],
                 'SCHMAL')
        a.kanten([('L', (-z, R), (z, R))], 'PHANTOM')       # Spur des Kopfkreises
        return a, r0

    def _blatt_3(self):
        """Seitliche Schmutzabweiser: Laengsschnitt, Schnitt B-B quer zum
        Muldenboden und Blick von aussen."""
        bl = Blatt(titel=self.titel)
        rahmen(bl, self.titel.replace('Gates-', '') + ' – Schmutzabweiser', self.nr, 3, self.von, 'siehe Ansichten',
               zahl(self.shape.Volume / 1000.0) + ' cm³')
        mu, z, R = self.mulde, self.z_zahn, self.r_aussen
        hoch = max(R, self.fuehrung['r'] if self.fuehrung else R) - min(self.r_fuss, mu['ende'][1]) + 2.0
        ms = 10.0 if z <= 6.6 and hoch <= 13.0 else 5.0
        xo, unten = 125.0, 128.0
        a, r0 = self._luecke_im_schnitt(bl, 'Schmutzabweiser längs', ms, xo, unten)
        ansicht_titel(bl, xo, unten - 11.0, 'Seitlicher Schmutzabweiser, Schnitt wie Y', ms)
        w = math.radians(mu['winkel'])
        ecke = (z, mu['r'] - math.tan(w) * (z - mu['z']))    # Boden bis zur Stirnflaeche verlaengert
        if math.dist(ecke, mu['ende']) > 0.01:              # Kante gerundet: Schnittpunkt schmal ausziehen
            tiefer = max([q[1] for k in alle_kanten(self.profil_unten) if k[0] == 'L' for q in _punkte(k)
                          if abs(q[0] - z) < 1e-3 and q[1] < ecke[1]] or [r0])
            a.kanten([('L', mu['ende'], ecke), ('L', (z, tiefer), ecke)], 'SCHMAL')
        # Laengen in Achsrichtung oben
        oben = a.p((0, max(R, self.fuehrung['r'] if self.fuehrung else R)))[1] + ABSTAND_1
        zf = min(self.r_fuss, mu['r'])
        rand = max([q[1] for k in alle_kanten(self.profil_unten) for q in _punkte(k)
                    if abs(q[0] - mu['z']) < 1e-3] or [zf])
        a.mass((mu['z'], rand), (z, R), 'h', oben, wert=z - mu['z'], name='Mulden-Länge')
        a.mass((-mu['z'], rand), (mu['z'], rand), 'h', oben + ABSTAND_N, wert=2 * mu['z'], name='Steg Breite')
        # Tiefen rechts, bezogen auf den Kopfkreis
        x = a.p((z, 0))[0] + ABSTAND_1
        a.mass((mu['z'], mu['r']), (z, R), 'v', x, wert=R - mu['r'], name='Muldentiefe am Steg')
        if mu['winkel'] > 0.5:
            a.mass(ecke, (z, R), 'v', x + ABSTAND_N, wert=R - ecke[1], name='Muldentiefe an der Stirnseite')
            s = (-mu['z'], mu['r'])
            laenge = math.dist((mu['z'], mu['r']), mu['ende']) * ms
            a.winkelmass(s, 180.0, 180.0 + mu['winkel'], (z - mu['z']) * ms / math.cos(w) + 9.0,
                         zahl(mu['winkel']) + '°', anker=[s, (-mu['ende'][0], mu['ende'][1])],
                         schenkel=(0.0, laenge), name='Mulden-Winkel', wert=mu['winkel'], text_aussen=True)
        # schraeg nach unten: waagerecht laege der Pfeil auf der Hilfslinie der Tiefe
        self._kantenrundung(a, r0, (-45, -55, -35, -65, -28))
        # Schnittverlauf B-B, senkrecht auf dem Muldenboden
        n = self.quer_normale
        self._schnitt_b(a, self.quer_mitte, n, (n[1], -n[0]))
        self._mulde_quer(bl, (315.0, 150.0))
        # Blick von aussen und Tabelle
        self._ansicht_radial(bl, (112.0, max(66.0, 27.0 + 5.0 * z)) if z <= 8.05 else (112.0, 66.0), 5.0 if z <= 8.05 else 2.0)
        zeilen = [('Anzahl', '%d je Stirnseite, %d gesamt' % (self.z, 2 * self.z)),
                  ('Lage', 'mittig in jeder Zahnlücke, beide Seiten gleich')]
        tabelle(bl, 232.0, 92.0, 'Schmutzabweiser', zeilen, (40, 86))
        return bl

    def _schnitt_b(self, a, c, n, d):
        """Schnittverlauf mit Pfeilen in Blickrichtung und Buchstaben."""
        bl, m = a.blatt, a.p(c)

        def auf(t, u=0.0):
            return (m[0] + t * n[0] + u * d[0], m[1] + t * n[1] + u * d[1])
        bl.linie(auf(-9.0), auf(16.0), 'MITTE', a)
        for t0, t1, seite in ((16.0, 21.0, 1), (-9.0, -14.0, -1)):
            bl.linie(auf(t0), auf(t1), 'SCHNITT', a)
            s = auf(t1 - seite * 0.8)
            fuss = auf(t1 - seite * 0.8, -8.0)
            bl.linie(fuss, s, 'SCHMAL', a)
            bl.pfeil(s, fuss, a)
            bl.buchstabe(fuss, 4.6, 180.0 + math.degrees(math.atan2(d[1], d[0])), 'B', a)
            bl.unterbrechen(bl.texte[-1][0], a, 'SCHRAFFUR')

    def _quer_schneiden(self):
        """Schnitt senkrecht zum Muldenboden durch dessen Mitte. self.quer =
        Gebiete in (tangential, senkrecht zum Boden), Ursprung am Boden."""
        mu, neig = self.mulde, math.radians(self.mulde['winkel'])
        zm = (mu['z'] + mu['ende'][0]) / 2.0
        self.quer_mitte = c = (zm, mu['r'] - math.tan(neig) * (zm - mu['z']))
        self.quer_normale = n = (math.sin(neig), math.cos(neig))
        w = math.radians(self.w_luecke)
        e, t = V(math.cos(w), math.sin(w), 0), V(-math.sin(w), math.cos(w), 0)
        mitte = V(0, 0, c[0]) + e * c[1]
        hoch = V(0, 0, n[0]) + e * n[1]
        b, u, o = self.sehne / 2.0, 2.5, 14.0
        self.quer_tief = u
        ecken = [mitte + t * x + hoch * y for x, y in ((-b, -u), (b, -u), (b, o), (-b, o), (-b, -u))]
        schnitt = self.shape.common(Part.Face(Part.makePolygon(ecken)))

        def uv(q):
            v = q - mitte
            return (v.dot(t), v.dot(hoch))
        self.quer = [[[_kante(k, uv) for k in wire.OrderedEdges] for wire in f.Wires] for f in schnitt.Faces]

    def _mulde_quer(self, bl, ort):
        """B-B: Schnitt quer zum Muldenboden, wahre Breite und Rundung."""
        b, u, ms = self.sehne / 2.0, self.quer_tief, 10.0
        a = Ansicht(bl, 'Schmutzabweiser quer', ms, ort)

        def am_rand(k):
            p = _punkte(k)
            return any(all(abs(f(q)) < 1e-3 for q in p) for f in
                       (lambda q: q[0] - b, lambda q: q[0] + b, lambda q: q[1] + u))
        kanten = []
        for umlaeufe in self.quer:
            frei = [k for g in umlaeufe for k in g if not am_rand(k)]
            kanten += frei
            a.kanten(frei)
            a.schraffur([umlauf_punkte(g) for g in umlaeufe])
        for k in alle_kanten(self.quer):
            if am_rand(k):                                  # Bruchlinien
                p, q = _punkte(k)[0], _punkte(k)[-1]
                quer = (0.0, 1.0) if abs(p[1] - q[1]) < 1e-3 else (1.0, 0.0)
                a.kanten([('P', [(p[0] + (q[0] - p[0]) * i / 24.0 + quer[0] * 0.08 * math.sin(i * 1.9),
                                  p[1] + (q[1] - p[1]) * i / 24.0 + quer[1] * 0.08 * math.sin(i * 1.9))
                                 for i in range(25)])], 'SCHMAL')
        pts = [q for k in kanten for q in _punkte(k)]
        y1 = max(q[1] for q in pts)
        a.kanten([('L', (0, -u - 0.3), (0, y1 + 0.3))], 'MITTE')
        ansicht_titel(bl, ort[0], ort[1] - u * ms - 11.0, 'B–B', ms)
        if self.mulde_b:
            x0, x1 = self.mulde_b
            wand = []
            for x in (x0, x1):
                ys = [q[1] for k in kanten if k[0] == 'L' and abs(k[1][0] - x) < 2e-3 and abs(k[2][0] - x) < 2e-3
                      for q in _punkte(k)]
                wand.append((x, max(ys)) if ys else None)
            if all(wand):
                a.mass(wand[0], wand[1], 'h', ort[1] + y1 * ms + ABSTAND_1, wert=x1 - x0, name='Mulden-Breite')
        if self.mulde_r:
            for k in kanten:
                if k[0] == 'A' and abs(k[2] - self.mulde_r) < 5e-3 and k[1][0] > 0:
                    # vom Hohlraum aus: Pfeil auf die hohle Seite der Rundung
                    m = (k[3] + k[4]) / 2.0
                    q = (k[1][0] + k[2] * math.cos(m), k[1][1] + k[2] * math.sin(m))
                    g = math.degrees(m) + 180.0
                    a.hinweis(q, [g, g + 8, g - 8, g + 16, g - 16, g + 24, g - 24], '2× R' + zahl(k[2]),
                              name='Mulden-Rundung', wert=k[2], laengen=(8, 10, 12, 14, 17, 20, 24))
                    bl.unterbrechen(bl.texte[-1][0], a)
                    break

    def _einzelheit_luecke(self, bl):
        """Y: Schnitt durch die Zahnluecke, aussen oben."""
        ms = 5.0
        z = self.z_zahn
        xo, R = 232.0, self.r_aussen
        a, r0 = self._luecke_im_schnitt(bl, 'Einzelheit Y', ms, xo, 158.0)
        ansicht_titel(bl, xo, 158.0 - 10.0, 'Y (Schnitt durch die Lücke)', ms)
        oben = a.p((0, max(R, self.fuehrung['r'] if self.fuehrung else R)))[1] + ABSTAND_1
        # Breiten nach oben: schmal innen, breit aussen
        if self.fuehrung:
            f = self.fuehrung
            a.mass((-f['z'], f['r']), (f['z'], f['r']), 'h', oben, wert=2 * f['z'], name='Riemenführung Breite')
            oben += ABSTAND_N
        # Hoehen rechts, bezogen auf den Kopfkreis
        x = a.p((z, 0))[0] + ABSTAND_1
        ragt = bool(self.fuehrung) and self.fuehrung['r'] > R
        if self.fuehrung and not ragt:
            f = self.fuehrung
            if (f['r'] - self.r_fuss) * ms >= 8.0:
                a.mass((self._fuss_kante(), self.r_fuss), (f['z'], f['r']), 'v', x, wert=f['r'] - self.r_fuss,
                       name='Riemenführung Höhe')
            else:       # niedriger Ring: vom Kopfkreis aus gemessen bleibt das Mass lesbar
                a.mass((f['z'], f['r']), (z, R), 'v', x, wert=R - f['r'], name='Riemenführung unter Kopfkreis')
            x += ABSTAND_N
        zf = self._fuss_kante()
        if zf is not None:
            a.mass((zf, self.r_fuss), (z, R), 'v', x, wert=R - self.r_fuss, name='Zahntiefe')
            x += ABSTAND_N
        if ragt:                        # Ring hoeher als die Zaehne: Mass auf die freie linke Seite
            f = self.fuehrung
            a.mass((-zf, self.r_fuss), (-f['z'], f['r']), 'v', a.p((-z, 0))[0] - ABSTAND_1, wert=f['r'] - self.r_fuss,
                   name='Riemenführung Höhe')
        if not self.mulde:
            self._kantenrundung(a, r0)

    def _kantenrundung(self, a, r0, richtungen=(-15, -5, -25, 0, 5, -35, -45, -55)):
        """Rundung der Zahnkontur dort, wo die Luecke auf die Stirnseite trifft."""
        for k in alle_kanten(self.profil_unten):
            if k[0] == 'A' and k[1][0] > 0 and k[1][1] > r0 and self.zahn_r and abs(k[2] - self.zahn_r) < 1e-3:
                w = (k[3] + k[4]) / 2.0
                q = (k[1][0] + k[2] * math.cos(w), k[1][1] + k[2] * math.sin(w))
                a.hinweis(q, richtungen, 'R' + zahl(k[2]), name='Rundung der Zahnkontur', wert=k[2],
                          laengen=(6, 8, 10, 13, 16, 20))
                break

    def _ansicht_radial(self, bl, ort, ms=5.0):
        """Z: Blick von aussen auf die Zahnluecke; ohne Masse."""
        xo, yo = ort
        a = Ansicht(bl, 'Ansicht Z', ms, (xo, yo))
        w = math.radians(self.w_luecke)
        e, t = V(math.cos(w), math.sin(w), 0), V(-math.sin(w), math.cos(w), 0)
        b = self.sehne / 2.0
        kanten, weich = sichtbare_kanten(self.shape, (t * -1.0, V(0, 0, 1), e), True)
        # nur die Luecke: links und rechts bis zur Mitte der Nachbarzaehne
        L = self.z_zahn
        def feld(kk):
            return _schneiden(_schneiden(kk, lambda q: abs(q[0]) - b), lambda q: abs(q[1]) - L - 1e-6)
        k = feld(kanten)
        a.kanten(k)
        a.kanten(feld(weich), 'SCHMAL')
        for x in (-b, b):
            a.kanten([('P', [(x + 0.12 * math.sin(i * 1.9), -L - 0.4 + (2 * L + 0.8) * i / 24.0) for i in range(25)])],
                     'SCHMAL')
        a.kanten([('L', (0, -L - 0.8), (0, L + 0.8))], 'MITTE')
        ansicht_titel(bl, xo, yo - L * ms - (14.0 if L < 7.0 else 11.0), 'Z (Lücke von außen)', ms)

    def _einzelheit_speiche(self, bl, ecke, platz, tabelle_bei):
        """W: eine Speichen-Oeffnung mit Kennzahlen je Bogen."""
        o = min(self.oeffnungen, key=lambda q: abs((q['w'] - 60.0 + 180) % 360 - 180))
        n = len(self.oeffnungen)
        w = math.radians(90.0 - o['w'])
        co, si = math.cos(w), math.sin(w)

        def d(q):
            return (q[0] * co - q[1] * si, q[0] * si + q[1] * co)
        kanten = []
        for k in o['kanten']:
            if k[0] == 'L':
                kanten.append(('L', d(k[1]), d(k[2])))
            elif k[0] == 'A':
                kanten.append(('A', d(k[1]), k[2], k[3] + w, k[4] + w))
            else:
                kanten.append(('P', [d(q) for q in k[1]]))
        pts = [d(q) for q in o['punkte']]
        x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts)
        r0, r1 = self.ring
        for ms in (10.0, 5.0, 2.0, 1.0):
            if (x1 - x0) * ms <= 120 and (r1 - r0) * ms + 40 <= platz + 6:
                break
        # Unterkante: innerer Ringradius
        yb = ecke[1] + (34.0 if ecke[1] else 36.0)
        a = Ansicht(bl, 'Einzelheit W', ms, (ecke[0], yb - r0 * ms))
        a.kanten(kanten)
        # Kreise des Speichenrings nur so weit zeichnen, wie die Oeffnung reicht
        halb = max(abs(math.atan2(q[0], q[1])) for q in pts if math.hypot(*q) < r0 + 0.5) + 1.8 / r0
        for r in (r0, r1):
            h = halb if r == r0 else math.asin(min(0.95, (max(-x0, x1) + 1.2) / r))
            a.kanten([('A', (0, 0), r, math.pi / 2 - h, math.pi / 2 + h)], 'PHANTOM')
        a.kanten([('L', (0, r0 - 2.5 / ms), (0, r1 + 3.0 / ms))], 'MITTE')
        h1 = math.asin(min(0.95, (max(-x0, x1) + 1.2) / r1))
        ansicht_titel(bl, ecke[0], max(13.5, yb - r0 * (1 - math.cos(halb)) * ms - 17.0), 'W', ms)
        for r, ri in ((r1, 1), (r0, -1)):
            h = h1 if r == r1 else halb
            q = (r * math.cos(math.pi / 2 - h * 0.97), r * math.sin(math.pi / 2 - h * 0.97))
            a.hinweis(q, [35, 20, 50, 5] if ri > 0 else [-30, -15, -45, 0], 'Ø' + zahl(2 * r),
                      name='Speichenring %s Ø' % ('außen' if ri > 0 else 'innen'), wert=2 * r)
        # Kennzahlen: neben jedem Bogen, aussen
        flaeche = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))
        zeilen = [('Nr.', 'Art', 'Radius', 'Mitte x', 'Mitte y', 'Anfang x', 'Anfang y')]
        letzter = None
        i = 0
        f = lambda v: zahl(v, 3)            # noqa: E731
        for k in kanten:
            q = _punkte(k)
            if letzter is None:         # Laufrichtung: Ende trifft die naechste Kante
                n_ = _punkte(kanten[1])
                if min(math.dist(q[0], n_[0]), math.dist(q[0], n_[-1])) < \
                        min(math.dist(q[-1], n_[0]), math.dist(q[-1], n_[-1])):
                    q = q[::-1]
            elif math.dist(q[-1], letzter) < math.dist(q[0], letzter):
                q = q[::-1]
            letzter = q[-1]
            i += 1
            if k[0] == 'A':
                zeilen.append((str(i), 'Bogen', 'R' + f(k[2]), f(k[1][0]), f(k[1][1]), f(q[0][0]), f(q[0][1])))
            else:
                zeilen.append((str(i), 'Gerade', '–', '–', '–', f(q[0][0]), f(q[0][1])))
            if k[0] == 'A':
                wm = (k[3] + k[4]) / 2.0
                m = (k[1][0] + k[2] * math.cos(wm), k[1][1] + k[2] * math.sin(wm))
                nrm = (math.cos(wm), math.sin(wm))
            else:
                m = ((q[0][0] + q[-1][0]) / 2, (q[0][1] + q[-1][1]) / 2)
                t = (q[-1][0] - q[0][0], q[-1][1] - q[0][1])
                l = math.hypot(*t) or 1.0
                nrm = (t[1] / l, -t[0] / l)
            innen = _punkt_innen((m[0] + 0.02 * nrm[0], m[1] + 0.02 * nrm[1]), pts)
            if innen:
                nrm = (-nrm[0], -nrm[1])
            a.hinweis(m, [math.degrees(math.atan2(nrm[1], nrm[0])) + v for v in (0, 15, -15, 30, -30, 45, -45, 60, -60)],
                      str(i), laengen=(6, 8, 10, 13, 16, 20), name='Kontur Nr. %d' % i,
                      wert=k[2] if k[0] == 'A' else None, durch_kontur=False)
        tx, ty = tabelle_bei
        ty = tabelle(bl, tx, ty, 'Kontur W auf halber Breite (Ursprung = Drehachse)', zeilen,
                     (9, 15, 19, 19, 19, 21, 21), h=2.5, zeile=4.6)
        arm = self._armbreite()
        rest = [('Anzahl, gleichmäßig verteilt', '%d× %s°' % (n, zahl(360.0 / n))),
                ('kleinste Armbreite', zahl(arm) + ' mm'),
                ('Fläche je Öffnung', zahl(o['flaeche']) + ' mm²')]
        if not self.rolle:
            rest.insert(1, ('W ab Zahn oben, links herum', zahl(self._drehlage(o, n), 3) + '°'))
            rest.append(('Wand bis Lückengrund', zahl(self.r_fuss - self.ring[1]) + ' mm'))
        dicke = self._armdicke()
        if dicke:
            rest.append(('Dicke der Speichen', zahl(dicke) + ' mm'))
        for name, radius in self._ring_radien_gemessen(dicke):
            rest.append((name, 'R' + zahl(radius)))
        lx, ly = (tx, ty - 3.0) if self.rolle else (326.0, self.y_rundungen - 3.0)
        tabelle(bl, lx, ly, 'Lage und Maße der Öffnungen', rest, (54, 28), h=2.5, zeile=4.6)
        if abs(abs(flaeche) / 2.0 - o['flaeche']) > 0.05:
            self.m.hinweise.append('Speichen: Kontur W ist nicht geschlossen')
        # Kennung W in der Vorderansicht: Pfeil auf den Aussenrand der Oeffnung
        v = self.ansicht_vorn
        aussen = max(o['punkte'], key=lambda q: math.hypot(*q))
        g = math.degrees(math.atan2(aussen[1], aussen[0]))
        v.hinweis(aussen, [g + x for x in (0, 5, -5, 10, -10, 16, -16)], 'W', name='Kennung W',
                  durch_kontur=True, weiter=(self.r_max - self.ring[1]) * v.m, pruefen=False)
        v.blatt.masse.pop()

    def _blatt_buegel(self, shape):
        """Riemenschutz-Buegel: Vorderansicht (Fuss zum Betrachter), Schnitt
        A-A laengs durch die Achse und Rueckansicht mit dem Sackloch. Auge im
        Ursprung, Arm nach oben."""
        m = Messung(shape, {}, False)
        r_bohr, r_boss, r_auge = m.achs_zylinder()
        loch = next(z for z in m.zyl if z['parallel'] and z['d'] > 1.0)
        lx, ly = (loch['d'] * f(math.radians(loch['w'])) for f in (math.cos, math.sin))
        fuss = next(e.Curve for e in shape.Edges if e.Curve.TypeId == 'Part::GeomEllipse')
        yf, bf, df = fuss.Center.y, fuss.MajorRadius, fuss.MinorRadius
        # Ebenen von hinten nach vorn: Rueckseite, Lochgrund, Platte, Bund, Fuss
        z0, z_loch, z_platte, z_bund, z_fuss = m.z_flaechen
        oben_b = yf + df
        ms = next((x for x in MASSSTAEBE[1:] if (oben_b + r_auge) * x <= 125.0), MASSSTAEBE[-1])

        bl = Blatt(titel=self.titel)
        rahmen(bl, 'Riemenschutz-Bügel z = %d' % self.z, 'CDX-BÜGEL-Z%d' % self.z, self.von, self.von,
               massstab_text(ms), zahl(shape.Volume / 1000.0) + ' cm³')
        yo = 246.0 - oben_b * ms
        oben, unten = yo + oben_b * ms + ABSTAND_1, yo - r_auge * ms - ABSTAND_1

        def ansicht(name, x, basis):
            a = Ansicht(bl, name, ms, (x, yo))
            a.kanten(sichtbare_kanten(shape, basis))
            a.kanten([('L', (0, -r_auge - 4 / ms), (0, oben_b + 4 / ms)),
                      ('L', (-r_auge - 4 / ms, 0), (r_auge + 4 / ms, 0))], 'MITTE')
            return a

        # Vorderansicht: Laengen links, Schnittverlauf
        xv = 72.0 + r_auge * ms
        a = ansicht('Bügel Vorderansicht', xv, (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)))
        x = xv - r_auge * ms - ABSTAND_1
        a.mass((-r_auge, 0), (-bf, yf), 'v', x, wert=yf, name='Bügel Achse bis Fußmitte')
        a.mass((0, -r_auge), (0, oben_b), 'v', x - ABSTAND_N, wert=oben_b + r_auge, name='Bügel Gesamtlänge')
        w = math.radians(-40.0)
        a.hinweis((r_auge * math.cos(w), r_auge * math.sin(w)), [-40, -30, -50, -20], 'R' + zahl(r_auge),
                  name='Bügel Auge', wert=r_auge)
        for y, vz in ((oben_b, 1), (-r_auge, -1)):
            p, q = a.p((0, y + vz * 8.0 / ms)), a.p((0, y + vz * 14.0 / ms))
            bl.linie(p, q, 'SCHNITT', a)
            s = (q[0], q[1] - vz)
            bl.linie((s[0] - 9.0, s[1]), s, 'SCHMAL', a)
            bl.pfeil(s, (s[0] - 1.0, s[1]), a)
            bl.text((s[0] - 13.5, s[1] - 2.5), 'A', 5.0, anker='m')

        # Schnitt A-A in der Ebene x = 0
        tief = z_fuss - z0
        xs = xv + r_auge * ms + 42.0 - z0 * ms
        a = Ansicht(bl, 'Bügel Schnitt A–A', ms, (xs, yo))
        g = 300.0
        ebene = Part.Face(Part.makePolygon([V(0, -g, -g), V(0, g, -g), V(0, g, g), V(0, -g, g), V(0, -g, -g)]))
        for f in shape.common(ebene).Faces:
            umlaeufe = [[_kante(k, lambda q: (q.z, q.y)) for k in d.OrderedEdges] for d in f.Wires]
            for u in umlaeufe:
                a.kanten(u)
            a.schraffur([umlauf_punkte(u) for u in umlaeufe])
        # Koerperkanten hinter der Ebene: die Raender der Bohrung
        for z in (z0, z_bund):
            a.kanten([('L', (z, -r_bohr), (z, r_bohr))])
        a.kanten([('L', (z0 - 4 / ms, 0), (z_bund + 4 / ms, 0)),
                  ('L', (z0 - 4 / ms, yf), (z_fuss + 4 / ms, yf))], 'MITTE')
        ansicht_titel(bl, a.p(((z0 + z_fuss) / 2.0, 0))[0], oben + 11.0, 'A–A')
        a.mass((z0, oben_b), (z_fuss, oben_b), 'h', oben, wert=tief, name='Bügel Fuß Länge')
        a.mass((z0, -r_auge), (z_platte, -r_auge), 'h', unten, wert=z_platte - z0, name='Bügel Arm Dicke')
        gross = ms >= 2.0        # sonst liegen die Pfeile beider Masse uebereinander
        if gross:
            a.mass((z0, -r_auge), (z_bund, -r_boss), 'h', unten - ABSTAND_N, wert=z_bund - z0,
                   name='Bügel Bund Höhe')
        x = a.p((z_bund, 0))[0] + ABSTAND_1
        a.mass((z_bund, r_boss), (z_bund, -r_boss), 'v', x, 'Ø', wert=2 * r_boss, name='Bügel Bund Ø')
        # Bohrung links: neben dem Bund waere fuer beide Texte kein Platz
        a.mass((z0, r_bohr), (z0, -r_bohr), 'v', a.p((z0, 0))[0] - ABSTAND_1, 'Ø', wert=2 * r_bohr,
               name='Bügel Bohrung Ø')
        a.mass((z_fuss, yf - df), (z_fuss, oben_b), 'v', a.p((z_fuss, 0))[0] + ABSTAND_1, wert=2 * df,
               name='Bügel Fuß Dicke')

        # Rueckansicht: Lage des Sacklochs, Breite am Fuss
        xr = a.p((z_fuss, 0))[0] + 62.0 + r_auge * ms
        a = ansicht('Bügel Rückansicht', xr, (V(-1, 0, 0), V(0, 1, 0), V(0, 0, -1)))
        k, r = (-lx, ly), loch['r']
        kreuz = r + 1.5 / ms
        a.kanten([('L', (k[0] - kreuz, k[1]), (k[0] + kreuz, k[1])),
                  ('L', (k[0], k[1] - kreuz), (k[0], k[1] + kreuz))], 'MITTE')
        ansicht_titel(bl, xr, oben + 11.0, 'Rückansicht')
        a.mass((-bf, yf), (bf, yf), 'h', oben, wert=2 * bf, name='Bügel Fuß Breite')
        a.mass(k, (0, 0), 'h', unten, wert=lx, name='Bügel Sackloch x')
        a.mass(k, (0, 0), 'v', xr - r_auge * ms - ABSTAND_1, wert=ly, name='Bügel Sackloch y')
        w = math.radians(35.0)
        a.hinweis((k[0] + r * math.cos(w), k[1] + r * math.sin(w)), [35, 28, 42, 20, 50],
                  'Ø%s, %s tief' % (zahl(2 * r), zahl(z_loch - z0)), name='Bügel Sackloch Ø', wert=2 * r,
                  durch_kontur=True, weiter=r_auge * ms * 0.8)

        zeilen = [('Passend zu', 'Ritzel z = %d' % self.z),
                  ('Arm', 'verjüngt sich gerade von %s auf %s mm' % (zahl(2 * r_auge), zahl(2 * bf))),
                  ('Fuß', 'Ellipse %s × %s mm' % (zahl(2 * bf), zahl(2 * df))),
                  ('Armende', 'bündig mit dem Fuß, gleiche Ellipse'),
                  ('Sackloch', 'von der Rückseite')]
        if not gross:
            zeilen.append(('Dicke am Bund', zahl(z_bund - z0) + ' mm'))
        tabelle(bl, 26.0, 88.0, 'Riemenschutz-Bügel (am CAD-Körper gemessen)', zeilen, (34, 72))
        return bl

    def _drehlage(self, o, n):
        """Winkel vom Zahn auf 12 Uhr zur naechsten Oeffnungsmitte."""
        # Zaehne und Speichen teilen sich nur die 12-Uhr-Lage (Zahn 0)
        return (o['w'] - 90.0) % (360.0 / n)

    def _armbreite(self):
        """Kleinster Abstand zweier benachbarter Oeffnungen, am CAD gemessen."""
        s = sorted(self.oeffnungen, key=lambda q: q['w'])
        return min(a['draht'].distToShape(b['draht'])[0] for a, b in zip(s, s[1:] + s[:1]))

    # ── Ergebnis ──
    def pruefe(self):
        return ['Blatt %d: %s' % (i + 1, f) for i, b in enumerate(self.blaetter) for f in b.pruefe()]


def _abschneiden(pts, r0):
    """Punktzug auf y >= r0 begrenzen (Sutherland-Hodgman)."""
    aus = []
    for p, q in zip(pts, pts[1:] + pts[:1]):
        if p[1] >= r0:
            aus.append(p)
        if (p[1] >= r0) != (q[1] >= r0):
            t = (r0 - p[1]) / (q[1] - p[1])
            aus.append((p[0] + t * (q[0] - p[0]), r0))
    return aus


def _punkt_innen(p, pts):
    innen = False
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and \
                p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
            innen = not innen
    return innen
