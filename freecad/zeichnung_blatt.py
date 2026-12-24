# zeichnung_blatt.py
# Zeichenblatt fuer die Technische Zeichnung: Ansichten, Masse, Anordnung und
# Pruefung. Bewusst OHNE FreeCAD-Import: rechnet nur in Papier-Millimetern
# (Ursprung unten links, y nach oben) und ist so mit blossem python3 testbar.
#
# Regeln (angelehnt an DIN EN ISO 129-1):
#   - Masslinien liegen ausserhalb der Kontur oder in einem Hohlraum
#   - Hilfslinien beginnen genau an der gemessenen Kante
#   - kleine Masse innen, grosse aussen, damit sich nichts kreuzt
#   - ein Mass steht einmal; eine Wiederholung steht als Hilfsmass in Klammern
# pruefe() rechnet das fertige Blatt nach und nennt jeden Verstoss.

import math

import zeichnung_sprache

SCHRIFT = 3.5           # Hoehe der Masszahlen [mm]
PFEIL = 3.0             # Laenge der Masspfeile
PFEIL_B = 1.0           # Breite der Masspfeile
UEBERSTAND = 2.0        # Hilfslinie ueber die Masslinie hinaus
ABSTAND_1 = 10.0        # erste Masslinie bis Kontur
ABSTAND_N = 8.0         # Masslinie bis Masslinie
TEXT_AB = 1.3           # Text ueber der Masslinie

# Zeichenbreiten von Helvetica/Liberation Sans in 1/1000 der Schriftgroesse
_BREITE = {' ': 278, '(': 333, ')': 333, '+': 584, ',': 278, '-': 333, '.': 278,
           '/': 278, ':': 278, '=': 584, '±': 584, '×': 584, '°': 400, 'Ø': 778,
           '–': 556, 'I': 278, 'J': 500, 'L': 556, 'M': 833, 'W': 944, 'A': 667,
           'B': 667, 'E': 667, 'F': 611, 'K': 667, 'P': 667, 'S': 667, 'T': 611,
           'V': 667, 'X': 667, 'Y': 667, 'Z': 611, 'Ä': 667, 'G': 778, 'O': 778,
           'Q': 778, 'Ö': 778, 'c': 500, 'f': 278, 'i': 222, 'j': 222, 'k': 500,
           'l': 222, 'm': 833, 'r': 333, 's': 500, 't': 278, 'v': 500, 'w': 722,
           'x': 500, 'y': 500, 'z': 500, 'ß': 611, '³': 333, '²': 333, '%': 889}
# Versalhoehe / Schriftgroesse: SCHRIFT meint wie in ISO 3098 die Versalhoehe
VERSAL = 0.716


def textbreite(text, h):
    gross = h / VERSAL
    return sum(_BREITE.get(c, 722 if c.isupper() else 556) for c in text) * gross / 1000.0


def zahl(wert, stellen=2):
    """12.0 -> '12', 10.2 -> '10,2', 57.5096 -> '57,51'"""
    t = ('%.*f' % (stellen, wert)).rstrip('0').rstrip('.') if stellen else '%.0f' % wert
    t = '0' if t in ('-0', '') else t
    return t if zeichnung_sprache.englisch() else t.replace('.', ',')


def _schnitt(a, b, c, d, eps=1e-6):
    """Kreuzen sich die Strecken a-b und c-d wirklich (nicht nur beruehren)?"""
    def k(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    la = math.dist(a, b) or 1.0
    lc = math.dist(c, d) or 1.0
    k1, k2 = k(a, b, c) / la, k(a, b, d) / la
    k3, k4 = k(c, d, a) / lc, k(c, d, b) / lc
    return (min(k1, k2) < -eps and max(k1, k2) > eps
            and min(k3, k4) < -eps and max(k3, k4) > eps)


def _strecke_im_viereck(a, b, ecken):
    """Laeuft die Strecke durch das (gedrehte) Rechteck oder liegt sie darin?"""
    # Innen: alle Kreuzprodukte gleiches Vorzeichen
    def innen(p):
        v = [(ecken[(i + 1) % 4][0] - ecken[i][0]) * (p[1] - ecken[i][1])
             - (ecken[(i + 1) % 4][1] - ecken[i][1]) * (p[0] - ecken[i][0]) for i in range(4)]
        return all(x > 1e-6 for x in v) or all(x < -1e-6 for x in v)
    if innen(a) or innen(b):
        return True
    return any(_schnitt(a, b, ecken[i], ecken[(i + 1) % 4]) for i in range(4))


def punkt_strecke(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = 0.0 if n < 1e-18 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def bogen_punkte(c, r, a0, a1, toleranz=0.01):
    """Bogen a0 -> a1 (gegen den Uhrzeigersinn) als Punktliste."""
    schritt = 2 * math.acos(max(-1.0, 1 - min(toleranz / max(r, 1e-9), 1.0)))
    n = max(2, int(math.ceil(abs(a1 - a0) / max(schritt, 1e-3))))
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n),
             c[1] + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


class Ansicht:
    """Eine Ansicht: Bauteil-Koordinaten (mm) * Massstab + Ursprung auf dem Blatt."""

    def __init__(self, blatt, name, massstab, ursprung):
        self.blatt, self.name = blatt, name
        self.m, self.o = massstab, ursprung
        blatt.ansichten.append(self)

    def p(self, punkt):
        return (self.o[0] + self.m * punkt[0], self.o[1] + self.m * punkt[1])

    # ── Geometrie ──
    def kanten(self, kanten, stil='KONTUR'):
        """Kanten in Bauteil-Koordinaten: ('L', p, q), ('A', c, r, a0, a1),
        ('P', [punkte])."""
        for k in kanten:
            if k[0] == 'L':
                self.blatt.linie(self.p(k[1]), self.p(k[2]), stil, self)
            elif k[0] == 'A':
                self.blatt.bogen(self.p(k[1]), k[2] * self.m, k[3], k[4], stil, self)
            else:
                self.blatt.zug([self.p(q) for q in k[1]], stil, self)

    def schraffur(self, gebiete, abstand=2.2, winkel=45.0):
        """Schraffiert Flaechen; gebiete = Liste geschlossener Punktzuege
        (Bauteil-Koordinaten), Loecher ergeben sich nach gerade/ungerade."""
        w = math.radians(winkel)
        co, si = math.cos(w), math.sin(w)
        zuege = [[self.p(q) for q in g] for g in gebiete]
        dreh = [[(x * co + y * si, -x * si + y * co) for x, y in z] for z in zuege]
        if not dreh:
            return
        vmin = min(v for z in dreh for _, v in z)
        vmax = max(v for z in dreh for _, v in z)
        v = (math.floor(vmin / abstand) + 0.5) * abstand
        while v < vmax:
            xs = []
            for z in dreh:
                for (u0, v0), (u1, v1) in zip(z, z[1:] + z[:1]):
                    if (v0 <= v) != (v1 <= v):
                        xs.append(u0 + (v - v0) * (u1 - u0) / (v1 - v0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                if b - a > 0.05:
                    self.blatt.linie((a * co - v * si, a * si + v * co),
                                     (b * co - v * si, b * si + v * co), 'SCHRAFFUR', self)
            v += abstand

    # ── Masse ──
    def _pruefpunkt(self, anker):
        self.blatt.anker.append((self, anker))

    def mass(self, p1, p2, richtung, lage, vorsatz='', nachsatz='', wert=None,
             klammer=False, halb=False, name='', hohlraum=False, text_seite=1):
        """Lineares Mass zwischen zwei Kantenpunkten (Bauteil-Koordinaten).

        richtung  'h' oder 'v' (Lage der Masslinie)
        lage      Papier-Koordinate der Masslinie (y bei 'h', x bei 'v')
        halb      Durchmesser mit nur EINER Kante: p2 liegt auf der Achse, die
                  Masslinie laeuft ueber die Achse hinaus und hat einen Pfeil
        """
        b = self.blatt
        i = 0 if richtung == 'h' else 1
        gemessen = abs(p2[i] - p1[i]) * (2 if halb else 1)
        if wert is not None and abs(wert - gemessen) > 0.006:
            b.verstoss.append('%s: Mass %s passt nicht zur Kante (%.3f statt %.3f)'
                              % (self.name, name, gemessen, wert))
        text = vorsatz + zahl(gemessen) + nachsatz
        if klammer:
            text = '(' + text + ')'
        a, c = self.p(p1), self.p(p2)
        self._pruefpunkt(p1)
        if not halb:
            self._pruefpunkt(p2)

        def auf(t, quer=0.0):
            return (t, lage + quer) if richtung == 'h' else (lage - quer, t)
        for q in ((a,) if halb else (a, c)):
            start = q[1 - i]
            vz = 1.0 if lage > start else -1.0
            if abs(lage - start) > 0.3:
                ende = lage + vz * UEBERSTAND
                b.linie(q, (q[0], ende) if richtung == 'h' else (ende, q[1]), 'HILFSLINIE', self)
        t0, t1 = a[i], c[i]
        breite = textbreite(text, SCHRIFT)
        if halb:
            vz = 1.0 if t0 > t1 else -1.0
            ende = t1 - vz * 6.0
            b.linie(auf(t0), auf(ende), 'MASSLINIE', self)
            b.pfeil(auf(t0), auf(t0 - vz), self)
            b.text(auf((t0 + t1) / 2.0, TEXT_AB), text, SCHRIFT, 0 if richtung == 'h' else 90,
                   'm', self, mass=True)
        else:
            lo, hi = min(t0, t1), max(t0, t1)
            # Klammern reichen unter die Grundlinie und wuerden die Pfeile beruehren
            passt_text = hi - lo >= breite + (2 * PFEIL + 0.5 if '(' in text else 1.0)
            passt_pfeil = hi - lo >= 2 * PFEIL + 1.5
            if passt_pfeil:
                b.linie(auf(lo), auf(hi), 'MASSLINIE', self)
                b.pfeil(auf(lo), auf(lo + 1), self)
                b.pfeil(auf(hi), auf(hi - 1), self)
            links, rechts = lo, hi
            if not passt_pfeil:
                links, rechts = lo - PFEIL - 1.0, hi + PFEIL + 1.0
            if not passt_text:
                if text_seite > 0:
                    mitte = rechts + 1.0 + breite / 2.0
                    rechts = rechts + 1.5 + breite
                else:
                    mitte = links - 1.0 - breite / 2.0
                    links = links - 1.5 - breite
            else:
                mitte = (lo + hi) / 2.0
            if not passt_pfeil:
                for u, v in ((links, lo), (lo, hi), (hi, rechts)):
                    b.linie(auf(u), auf(v), 'MASSLINIE', self)
                b.pfeil(auf(lo), auf(lo - 1), self)
                b.pfeil(auf(hi), auf(hi + 1), self)
            elif not passt_text:
                b.linie(auf(hi if text_seite > 0 else links),
                        auf(rechts if text_seite > 0 else lo), 'MASSLINIE', self)
            b.text(auf(mitte, TEXT_AB), text, SCHRIFT, 0 if richtung == 'h' else 90,
                   'm', self, mass=True)
        b.masse.append({'ansicht': self.name, 'name': name, 'text': text, 'wert': gemessen})

    def hinweis(self, punkt, richtungen, text, laengen=(8, 11, 14, 18, 22, 27, 33, 40),
                name='', wert=None, durch_kontur=False, weiter=0.0, pruefen=True, notfalls=False):
        """Mass an einer Hinweislinie: Pfeil auf `punkt`, dann ein kurzer
        waagerechter Strich mit dem Text darueber. Probiert Richtungen (Grad)
        und Laengen durch und nimmt die erste kollisionsfreie Lage; `weiter`
        verlaengert die Linie zusaetzlich. notfalls = darf eine Kante kreuzen,
        wenn es keine freie Lage gibt."""
        b = self.blatt
        if pruefen:
            self._pruefpunkt(punkt)
        a = self.p(punkt)
        fertig = zeichnung_sprache.t(text)      # englisch kann breiter sein
        breite = textbreite(fertig, SCHRIFT)
        beste = None
        for ln in laengen:
            for w in richtungen:
                w_ = math.radians(w)
                q = (a[0] + (ln + weiter) * math.cos(w_), a[1] + (ln + weiter) * math.sin(w_))
                vz = 1.0 if math.cos(w_) >= -1e-9 else -1.0
                e = (q[0] + vz * (breite + 1.0), q[1])
                mitte = ((q[0] + e[0]) / 2.0, q[1] + TEXT_AB)
                strafe = b.strafe(fertig, mitte, [(a, q), (q, e)], durch_kontur)
                if beste is None or strafe < beste[0] - 1e-9:
                    beste = (strafe, q, e, mitte)
                if strafe == 0:
                    break
            if beste[0] == 0:
                break
        if beste[0] > 0 and notfalls and not durch_kontur:
            self.hinweis(punkt, richtungen, text, laengen, name, wert, True, weiter, False)
            return
        _, q, e, mitte = beste
        stil = 'HINWEIS' if durch_kontur else 'MASSLINIE'
        b.linie(a, q, stil, self)
        b.linie(q, e, stil, self)
        b.pfeil(a, q, self)
        b.text(mitte, text, SCHRIFT, 0, 'm', self, mass=True)
        b.masse.append({'ansicht': self.name, 'name': name, 'text': text, 'wert': wert})

    def durchmesser_innen(self, r, text, winkel, name='', wert=None):
        """Durchmesser im Hohlraum einer Bohrung: Masslinie durch die Mitte,
        Text auf einer Haelfte darueber."""
        b = self.blatt
        if math.hypot(0.37 * r * self.m + textbreite(text, SCHRIFT) / 2.0 + 0.5, SCHRIFT + 1.8) > r * self.m:
            return                      # Bohrung zu klein fuer den Text
        w = math.radians(winkel)
        e = (math.cos(w), math.sin(w))
        for vz in (1, -1):
            self._pruefpunkt((vz * r * e[0], vz * r * e[1]))
        p, q = self.p((-r * e[0], -r * e[1])), self.p((r * e[0], r * e[1]))
        b.linie(p, q, 'MASSLINIE', self)
        b.pfeil(p, q, self)
        b.pfeil(q, p, self)
        halb = r * self.m
        t = halb * 0.37
        mitte = (self.o[0] + t * e[0] - e[1] * 1.8, self.o[1] + t * e[1] + e[0] * 1.8)
        b.unterbrechen(b._ecken(mitte, text, SCHRIFT, winkel, 'm', rand=0.8), self)
        b.text(mitte, text, SCHRIFT, winkel, 'm', self, mass=True)
        b.masse.append({'ansicht': self.name, 'name': name, 'text': text, 'wert': wert})

    def winkelmass(self, scheitel, a0, a1, radius, text, anker=(), name='', wert=None,
                   schenkel=(None, None), text_aussen=False):
        """Winkelmass: Bogen um `scheitel` (Bauteil-Koordinaten) mit Radius in
        Papier-mm, a0 < a1 in Grad. schenkel = Papier-Radius, ab dem je Seite
        eine Hilfslinie bis zum Bogen laeuft (None = keine)."""
        b = self.blatt
        s = self.p(scheitel)
        for q in anker:
            self._pruefpunkt(q)
        r0, r1 = math.radians(a0), math.radians(a1)

        def auf(w, r=radius):
            return (s[0] + r * math.cos(w), s[1] + r * math.sin(w))
        for w, ab in zip((r0, r1), schenkel):
            if ab is not None:
                b.linie(auf(w, ab), auf(w, radius + UEBERSTAND), 'HILFSLINIE', self)
        breite = textbreite(text, SCHRIFT)
        bogen = radius * (r1 - r0)
        dw = PFEIL / radius
        if bogen >= 2 * PFEIL + 1.5:
            b.bogen(s, radius, r0, r1, 'MASSLINIE', self)
            b.pfeil(auf(r0), auf(r0 + dw), self)
            b.pfeil(auf(r1), auf(r1 - dw), self)
        else:
            b.bogen(s, radius, r0 - 2.2 * dw, r1 + 2.2 * dw, 'MASSLINIE', self)
            b.pfeil(auf(r0), auf(r0 - dw), self)
            b.pfeil(auf(r1), auf(r1 + dw), self)
        wm = (r0 + r1) / 2.0
        if text_aussen or bogen < breite + 1.0:
            # waagerechter Text ausserhalb des Bogens
            c, si = math.cos(wm), math.sin(wm)
            # die dem Bogen zugewandte Ecke des Textes liegt am Bogen
            r = radius + 2.0
            mitte = (s[0] + r * c + (breite / 2.0) * (0 if abs(c) < .3 else math.copysign(1, c)),
                     s[1] + r * si + (0.6 if si > .35 else -SCHRIFT if si < -.35 else -SCHRIFT / 2.0))
            b.text(mitte, text, SCHRIFT, 0, 'm', self, mass=True)
        else:
            # Hoehe des Bogens unter dem Text: sonst schneidet er die Ecken an
            pfeilhoehe = radius - math.sqrt(max(radius ** 2 - (breite / 2.0) ** 2, 0.0))
            dreh = math.degrees(wm) - 90.0
            r = radius + 0.8
            if dreh <= -90.01 or dreh > 90.01:        # untere Haelfte: Text nicht kopfueber
                dreh += 180.0
                r = radius - 0.8 - pfeilhoehe
            b.text(auf(wm, r), text, SCHRIFT, dreh, 'm', self, mass=True)
        b.masse.append({'ansicht': self.name, 'name': name, 'text': text, 'wert': wert})


class Blatt:
    def __init__(self, breite=420.0, hoehe=297.0, titel=''):
        self.b, self.h, self.titel = breite, hoehe, zeichnung_sprache.t(titel)
        self.elemente = []      # (art, daten, stil, ansicht)
        self.texte = []         # (ecken, text, ansicht, index)
        self.ansichten, self.anker, self.masse, self.verstoss = [], [], [], []

    # ── Zeichnen ──
    def linie(self, p, q, stil, ansicht=None):
        if math.dist(p, q) > 1e-6:
            self.elemente.append(('L', (p, q), stil, ansicht))

    def bogen(self, c, r, a0, a1, stil, ansicht=None):
        self.elemente.append(('A', (c, r, a0, a1), stil, ansicht))

    def kreis(self, c, r, stil, ansicht=None):
        self.bogen(c, r, 0.0, 2 * math.pi, stil, ansicht)

    def zug(self, punkte, stil, ansicht=None):
        pts = list(punkte[:1])
        for q in punkte[1:]:            # doppelte Punkte stoeren manche DXF-Leser
            if math.dist(q, pts[-1]) > 1e-4:
                pts.append(q)
        if len(pts) > 1:
            self.elemente.append(('P', pts, stil, ansicht))

    def unterbrechen(self, ecken, ansicht, stil='MITTE'):
        """Mittellinien (oder Schraffur) der Ansicht dort aussparen, wo ein
        Text steht."""
        neu = []
        for e in self.elemente:
            if e[2] != stil or e[0] != 'L' or e[3] is not ansicht \
                    or not _strecke_im_viereck(*e[1], ecken):
                neu.append(e)
                continue
            p, q = e[1]
            n = max(8, int(math.dist(p, q) * 10))
            pts = [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n + 1)]
            innen = [i for i in range(n) if _strecke_im_viereck(pts[i], pts[i + 1], ecken)]
            for a, b in ((0, innen[0] - 1), (innen[-1] + 2, n)):
                if b - a > 5:
                    neu.append(('L', (pts[a], pts[b]), stil, ansicht))
        self.elemente = neu
        self._cache = []

    def buchstabe(self, c, r, start, text, ansicht=None, h=5.0):
        """Kennbuchstabe am Kreis (Papier-mm) an der ersten freien Stelle ab
        Winkel `start` [Grad]."""
        beste = None
        for d in range(0, 181, 6):
            for w in (start - d, start + d):
                w_ = math.radians(w)
                m = (c[0] + r * math.cos(w_), c[1] + r * math.sin(w_) - h / 2.0)
                s = self.strafe(text, m, [], False, h)
                if beste is None or s < beste[0]:
                    beste = (s, m)
        self.text(beste[1], text, h, 0, 'm', ansicht)

    def pfeil(self, spitze, gegen, ansicht=None):
        """Gefuellter Masspfeil: Spitze auf `spitze`, Koerper Richtung `gegen`."""
        d = math.dist(spitze, gegen) or 1.0
        e = ((gegen[0] - spitze[0]) / d, (gegen[1] - spitze[1]) / d)
        f = (spitze[0] + PFEIL * e[0], spitze[1] + PFEIL * e[1])
        h = PFEIL_B / 2.0
        self.elemente.append(('F', [spitze, (f[0] - e[1] * h, f[1] + e[0] * h),
                                    (f[0] + e[1] * h, f[1] - e[0] * h)], 'PFEIL', ansicht))

    def text(self, p, text, h=SCHRIFT, winkel=0.0, anker='l', ansicht=None, mass=False,
             fett=False):
        """Text mit Grundlinie bei p; anker l/m/r."""
        text = zeichnung_sprache.t(text)
        self.elemente.append(('T', (p, text, h, winkel, anker, fett), 'TEXT', ansicht))
        self.texte.append((self._ecken(p, text, h, winkel, anker), text, mass))

    @staticmethod
    def _ecken(p, text, h, winkel, anker, rand=0.25, unten=0.0):
        br = textbreite(text, h)
        x0 = {'l': 0.0, 'm': -br / 2.0, 'r': -br}[anker]
        tief = 0.3 * h if any(c in text for c in 'gjpqy()') else 0.2 * h if ',' in text else 0.0
        w = math.radians(winkel)
        co, si = math.cos(w), math.sin(w)
        return [(p[0] + x * co - y * si, p[1] + x * si + y * co) for x, y in
                ((x0 - rand, -tief - unten), (x0 + br + rand, -tief - unten),
                 (x0 + br + rand, h + rand), (x0 - rand, h + rand))]

    # ── Kollisionen ──
    @staticmethod
    def _strecken(e):
        art, d = e[0], e[1]
        if art == 'L':
            return [d]
        if art == 'A':
            pts = bogen_punkte(*d, toleranz=0.03)
        elif art in 'PF':
            pts = d + ([d[0]] if art == 'F' else [])
        else:
            return []
        return list(zip(pts, pts[1:]))

    def _alle_strecken(self, stile=None, ab=0):
        """Zerlegte Elemente, zwischengespeichert (das Blatt waechst nur)."""
        if not hasattr(self, '_cache'):
            self._cache = []
        while len(self._cache) < len(self.elemente):
            e = self.elemente[len(self._cache)]
            self._cache.append((e[2], self._strecken(e)))
        for i, (stil, st) in enumerate(self._cache):
            if i >= ab and (stile is None or stil in stile):
                for s in st:
                    yield i, stil, s

    def strafe(self, text, mitte, strecken, durch_kontur, h=SCHRIFT):
        """0 = freie Lage; sonst je Konflikt ein Punkt."""
        ecken = self._ecken(mitte, text, h, 0, 'm', rand=0.8, unten=0.9)
        n = 0
        xs, ys = [q[0] for q in ecken], [q[1] for q in ecken]
        if min(xs) < 22 or max(xs) > self.b - 12 or min(ys) < 12 or max(ys) > self.h - 12:
            n += 20
        for anderer, _, _ in self.texte:
            if _vierecke_treffen(ecken, anderer):
                n += 10
            for p, q in strecken:
                if _strecke_im_viereck(p, q, anderer):
                    n += 5
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        for _, stil, (p, q) in self._alle_strecken():
            if (max(p[0], q[0]) >= x0 and min(p[0], q[0]) <= x1
                    and max(p[1], q[1]) >= y0 and min(p[1], q[1]) <= y1
                    and _strecke_im_viereck(p, q, ecken)):
                n += 3
            if stil in ('MASSLINIE', 'HILFSLINIE', 'HINWEIS', 'PFEIL') or (
                    stil == 'KONTUR' and not durch_kontur):
                for a, c in strecken:
                    # am Pfeil selbst darf die Linie die Kante beruehren
                    if _schnitt(a, c, p, q) and punkt_strecke(strecken[0][0], p, q) > 0.12:
                        n += 1
        return n

    def pruefe(self):
        """Rechnet das fertige Blatt nach. Liefert eine Liste von Verstoessen
        (leer = in Ordnung)."""
        fehler = list(self.verstoss)
        strecken = list(self._alle_strecken())
        # 1. Texte: nicht aufeinander, von keiner Linie durchkreuzt, im Rahmen
        for i, (ecken, text, mass) in enumerate(self.texte):
            xs, ys = [q[0] for q in ecken], [q[1] for q in ecken]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            if x0 < 20 or x1 > self.b - 10 or y0 < 10 or y1 > self.h - 10:
                fehler.append('Text "%s" ragt ueber den Rahmen' % text)
            for anderer, t2, _ in self.texte[i + 1:]:
                if _vierecke_treffen(ecken, anderer):
                    fehler.append('Texte "%s" und "%s" ueberdecken sich' % (text, t2))
            for _, stil, (p, q) in strecken:
                if (max(p[0], q[0]) >= x0 and min(p[0], q[0]) <= x1
                        and max(p[1], q[1]) >= y0 and min(p[1], q[1]) <= y1
                        and _strecke_im_viereck(p, q, ecken)):
                    fehler.append('Text "%s" wird von %s gekreuzt' % (text, stil))
                    break
        # 2. Masslinien kreuzen weder die Kontur noch einander noch Hilfslinien
        ml = [s for s in strecken if s[1] == 'MASSLINIE']
        for i, _, (a, c) in ml:
            for j, stil, (p, q) in strecken:
                if i == j or stil not in ('KONTUR', 'MASSLINIE', 'HILFSLINIE'):
                    continue
                if stil == 'MASSLINIE' and j < i:
                    continue
                if (max(p[0], q[0]) < min(a[0], c[0]) or min(p[0], q[0]) > max(a[0], c[0])
                        or max(p[1], q[1]) < min(a[1], c[1]) or min(p[1], q[1]) > max(a[1], c[1])):
                    continue
                if not _schnitt(a, c, p, q):
                    continue
                if stil == 'KONTUR' and min(punkt_strecke(a, p, q), punkt_strecke(c, p, q)) < 0.12:
                    continue            # Pfeilspitze sitzt auf der Kante
                if stil == 'HILFSLINIE' and _eigene(self.elemente, i, j):
                    continue            # Masslinie schneidet nur ihre eigene Hilfslinie
                x = _schnittpunkt(a, c, p, q)
                fehler.append('Masslinie kreuzt %s bei (%.0f, %.0f)' % (stil, x[0], x[1]))
        # 3. Jedes Mass beginnt an echter Geometrie seiner Ansicht
        je = {}
        for e in self.elemente:
            if e[2] in ('KONTUR', 'SCHMAL', 'MITTE', 'PHANTOM') and e[3] is not None:
                je.setdefault(id(e[3]), []).append(e)
        for ansicht, q in self.anker:
            p = ansicht.p(q)
            d = 1e9
            for e in je.get(id(ansicht), []):
                if e[0] == 'A':
                    c, r, a0, a1 = e[1]
                    w = (math.atan2(p[1] - c[1], p[0] - c[0]) - a0) % (2 * math.pi)
                    if w <= a1 - a0 + 1e-6 or w > 2 * math.pi - 1e-6:
                        d = min(d, abs(math.dist(p, c) - r))
                        continue
                for s in self._strecken(e):
                    d = min(d, punkt_strecke(p, *s))
            if d > 0.05:
                fehler.append('%s: Massanfang (%.2f, %.2f) liegt %.2f mm neben der Kante'
                              % (ansicht.name, q[0], q[1], d))
        return fehler


def _schnittpunkt(a, b, c, d):
    n = (b[0] - a[0]) * (d[1] - c[1]) - (b[1] - a[1]) * (d[0] - c[0]) or 1e-12
    t = ((c[0] - a[0]) * (d[1] - c[1]) - (c[1] - a[1]) * (d[0] - c[0])) / n
    return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))


def _eigene(elemente, i, j):
    """Gehoert die Hilfslinie j zum selben Mass wie die Masslinie i? Ein Mass
    legt seine Hilfslinien unmittelbar vor der Masslinie an."""
    lo, hi = min(i, j), max(i, j)
    return hi - lo <= 6 and all(e[0] != 'T' for e in elemente[lo:hi])


def _vierecke_treffen(a, b):
    """Trennachsen-Test fuer zwei (gedrehte) Rechtecke."""
    for v in (a, b):
        for i in range(2):
            n = (-(v[i + 1][1] - v[i][1]), v[i + 1][0] - v[i][0])
            pa = [q[0] * n[0] + q[1] * n[1] for q in a]
            pb = [q[0] * n[0] + q[1] * n[1] for q in b]
            if max(pa) <= min(pb) + 1e-9 or max(pb) <= min(pa) + 1e-9:
                return False
    return True
