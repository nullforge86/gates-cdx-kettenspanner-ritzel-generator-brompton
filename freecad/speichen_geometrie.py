# speichen_geometrie.py
# Kontur-Mathematik der Speichen-Durchbrueche im Steg zwischen Nabe und
# Zahnkranz. Bewusst OHNE FreeCAD-Import: dieselben Formeln liegen 1:1 in
# web/js/speichen.js, damit Live-Vorschau und CAD-Koerper identisch schneiden.
#
# Geliefert werden exakte Segmente (Linien und Kreisboegen) statt eines
# Polygonzugs — daraus wird im Generator ein sauberes Sketch mit wenigen
# Kanten (gut fuer STEP/CNC) statt hunderter Facetten.

import math

MIN_RING = 5.0        # ab dieser freien Ringbreite [mm] lohnen sich Speichen
MIN_OEFFNUNG = 3.0    # kleinste Bogenlaenge einer Oeffnung am Innenring [mm]
MIN_ARM = 2.0         # duennster zulaessiger Arm [mm]
MIN_DICKE = 2.0       # duennste axiale Armdicke [mm]
MIN_VERTIEFUNG = 0.2  # flachere Stufen lohnen nicht [mm]
MIN_SPITZE = 1.6      # schmalste Oeffnung an der Nabe bei breitem Fuss [mm]
MIN_SPITZE_R = 0.5    # kleinste Rundung am schmalen Ende [mm]
FLACHE_ECKE = 60.0     # flacher knickt eine Ecke am Kranz: groesser runden [Grad]
MAX_BOGEN = 2000.0    # flachere Flanken werden als Gerade gebaut [mm]


# ── kleine Vektor-Helfer ──────────────────────────────────────────────────
def _add(a, b):  return (a[0] + b[0], a[1] + b[1])
def _sub(a, b):  return (a[0] - b[0], a[1] - b[1])
def _mul(a, k):  return (a[0] * k, a[1] * k)
def _dot(a, b):  return a[0] * b[0] + a[1] * b[1]
def _laenge(a):  return math.hypot(a[0], a[1])
def _pol(r, t):  return (r * math.cos(t), r * math.sin(t))
def _winkel(a):  return math.atan2(a[1], a[0])


def _runde(x):
    """Auf die naechste ganze Zahl runden, .5 aufwaerts — wie das
    Math.round() in web/js/speichen.js.

    int() wuerde abschneiden: eine Speichenzahl von 4,6 aus dem Web-Formular
    haette in der Vorschau 5 Arme ergeben, im CAD-Koerper aber 4."""
    return math.floor(float(x) + 0.5)


def _kreis_kreis(c0, r0, c1, r1):
    """Schnittpunkte zweier Kreise (0, 1 oder 2 Punkte)."""
    d = _laenge(_sub(c1, c0))
    if d < 1e-9 or d > r0 + r1 or d < abs(r0 - r1):
        return []
    a = (r0 * r0 - r1 * r1 + d * d) / (2 * d)
    h2 = r0 * r0 - a * a
    if h2 < 0:
        return []
    h = math.sqrt(h2)
    e = _mul(_sub(c1, c0), 1.0 / d)                 # Einheitsvektor c0->c1
    m = _add(c0, _mul(e, a))
    n = (-e[1], e[0])
    return [_add(m, _mul(n, h)), _sub(m, _mul(n, h))]


def _naechster(punkte, ziel):
    """Der Kandidat mit dem kleinsten Abstand zu `ziel` (None bei leer)."""
    if not punkte:
        return None
    return min(punkte, key=lambda p: _laenge(_sub(p, ziel)))


def _bogen(mitte, radius, p0, p1):
    """Segment-Datensatz fuer einen Kreisbogen p0->p1 auf dem kurzen Weg.
    a0/a1 sind fuer FreeCAD gegen den Uhrzeigersinn sortiert; `ccw` haelt
    die tatsaechliche Durchlaufrichtung fuer die Vorschau fest."""
    a0 = _winkel(_sub(p0, mitte))
    a1 = _winkel(_sub(p1, mitte))
    delta = a1 - a0
    while delta > math.pi:
        delta -= 2 * math.pi
    while delta <= -math.pi:
        delta += 2 * math.pi
    ccw = delta > 0
    va, vb = (a0, a0 + delta) if ccw else (a0 + delta, a0)
    return {'typ': 'bogen', 'c': mitte, 'r': radius,
            'p0': p0, 'p1': p1, 'ccw': ccw, 'a0': va, 'a1': vb}


def _linie(p0, p1):
    return {'typ': 'linie', 'p0': p0, 'p1': p1}


# ── freier Ring zwischen Nabenkragen und Zahnkranz ────────────────────────
NABEN_ABSTAND = 0.3    # so dicht steht der Speichenfuss am Zylinder [mm]


def ring_radien(r_kopf, p, volle_wand=False):
    """(r_innen, r_aussen) des Bereichs, in dem Speichen liegen duerfen.

    Massgeblich ist NICHT der Zahnfuss, sondern die Schmutzmulde: sie wird
    zur Stirnflaeche hin tiefer und endet dort weiter innen als am Mittelsteg.
    Erst unterhalb davon steht Material ueber die volle Breite.

    Innen reichen die Oeffnungen bis an den Zylinder (Nabe) heran, damit die
    Speichen direkt auf ihm stehen. Nur wenn zwischen ihnen und Bohrung oder
    Lagersitz weniger als die Wandstaerke bliebe, ruecken sie nach aussen.
    volle_wand=True rechnet mit der ganzen Wand um den Zylinder; damit prueft
    speichen_freigabe den Platz."""
    breite = float(p['breite'])
    steg = float(p['steg_w'])
    r_fuss = r_kopf - float(p['tiefe'])
    mulden = (float(p['tasche_b']) > 0 and float(p['seiten_t']) > 0
              and 0 < steg < breite)
    if mulden:
        r_flach = r_kopf - float(p['seiten_t'])
        r_face = r_flach - (math.tan(math.radians(float(p['mulde_winkel'])))
                            * max(0.0, breite / 2.0 - steg / 2.0))
        grenze = min(r_fuss, r_face)
    else:
        grenze = r_fuss
    wand = float(p['speichen_wand'])          # aussen am Kranz, innen um Bohrung/Lagersitz
    r_aussen = grenze - wand
    r_innen = max(float(p['nabe_d']), float(p['bohrung_d'])) / 2.0 + wand
    if not volle_wand:
        kern = max(float(p['bohrung_d']), float(p['lager_d'])) / 2.0
        # Eine Kantenrundung braucht ihren Radius zusaetzlich als Platz.
        abstand = NABEN_ABSTAND + max(float(p.get('speichen_kante', 0.0) or 0.0), 0.0)
        r_innen = min(r_innen, max(float(p['nabe_d']) / 2.0 + abstand,
                                   kern + wand))
    return r_innen, r_aussen


def vertiefung(breite, dicke):
    """Zurueckgesetzte Arme: Kranz und Nabe behalten die volle Breite, der
    Ring dazwischen wird auf beiden Stirnseiten gleich tief abgesenkt.
    Liefert die Tiefe je Seite [mm]; 0 heisst: keine Stufe."""
    if not dicke > 0:
        return 0.0
    t = (breite - max(dicke, MIN_DICKE)) / 2.0
    return t if t >= MIN_VERTIEFUNG else 0.0


def kehl_radius(t, r_innen, r_aussen):
    """Radius der Hohlkehle am Grund der Stufe: die Stufentiefe, hoechstens
    knapp die halbe Ringbreite."""
    return max(0.0, min(t, (r_aussen - r_innen) / 2.0 - 0.25))


def _kehle(c, radius, a0, a1):
    def auf(a):
        return (c[0] + radius * math.cos(a), c[1] + radius * math.sin(a))
    return {'typ': 'bogen', 'c': c, 'r': radius, 'a0': a0, 'a1': a1,
            'p0': auf(a0), 'pm': auf((a0 + a1) / 2.0), 'p1': auf(a1)}


def stufen_profil(breite, t, r_innen, r_aussen):
    """Querschnitt der beiden Stufen in (r, z), je ein geschlossener Umlauf
    gegen den Uhrzeigersinn: oben und unten. Der Grund laeuft mit einer
    Hohlkehle in die Wand an Nabe und Kranz — ohne sie stuende dort eine
    scharfe Kante. Jeder Umlauf reicht 1 mm ueber die Stirnflaeche hinaus.
    Segmente wie in rolle_geometrie (Linie, Bogen mit Punkt 'pm')."""
    ri, ra = r_innen, r_aussen
    if not t > 0 or not ra > ri:
        return []
    k = kehl_radius(t, ri, ra)
    H = math.pi / 2.0
    rund = k > 0.01
    zb, zo = breite / 2.0 - t, breite / 2.0 + 1.0

    def li(p0, p1):
        return {'typ': 'linie', 'p0': p0, 'p1': p1}

    oben = [li((ri, zo), (ri, zb + k))]
    if rund:
        oben.append(_kehle((ri + k, zb + k), k, 2 * H, 3 * H))
    oben.append(li((ri + k, zb), (ra - k, zb)))
    if rund:
        oben.append(_kehle((ra - k, zb + k), k, 3 * H, 4 * H))
    oben += [li((ra, zb + k), (ra, zo)), li((ra, zo), (ri, zo))]

    unten = [li((ri, -zb - k), (ri, -zo)), li((ri, -zo), (ra, -zo)),
             li((ra, -zo), (ra, -zb - k))]
    if rund:
        unten.append(_kehle((ra - k, -zb - k), k, 0.0, H))
    unten.append(li((ra - k, -zb), (ri + k, -zb)))
    if rund:
        unten.append(_kehle((ri + k, -zb - k), k, H, 2 * H))
    return [oben, unten]


def freigabe(r_innen, r_aussen, ab):
    """Ist genug Platz, um Speichen ueberhaupt anzubieten? `ab` ist der
    Eintrag "sichtbar_ab" aus params.json. Unter MIN_RING baut kontur() nie
    etwas, darum gilt diese Breite immer als Untergrenze."""
    ring = max(0.0, r_aussen - r_innen)
    flaeche = math.pi * (r_aussen ** 2 - r_innen ** 2) if ring > 0 else 0.0
    ring_min = max(ab.get('ring_mm') or 0.0, MIN_RING)
    flaeche_min = ab.get('flaeche_mm2') or 0.0
    return {'frei': ring >= ring_min and flaeche >= flaeche_min,
            'ring': ring, 'ringMin': ring_min,
            'flaeche': flaeche, 'flaecheMin': flaeche_min}


def ist_sinnvoll(r_innen, r_aussen, anzahl, arm_b, min_offen=MIN_OEFFNUNG):
    """Automatik-Schwelle: zu schmaler Ring -> gar keine Speichen bauen."""
    n = _runde(anzahl)
    if n < 3 or float(arm_b) < MIN_ARM:
        return False
    if r_aussen - r_innen < MIN_RING or r_innen <= arm_b / 2.0:
        return False
    offen = r_innen * (2 * math.pi / n
                       - 2 * math.asin(min(1.0, arm_b / (2 * r_innen))))
    return offen >= min_offen


# ── Arm-Mittellinie: Gerade (Schwung 0) oder Kreisbogen ───────────────────
def _arm(alpha, ri, ra, schwung):
    """Mittellinie eines Arms als ('linie', u, v) oder ('bogen', mitte, r)."""
    if abs(schwung) < 1e-4:
        return ('linie', _pol(1.0, alpha), _pol(1.0, alpha + math.pi / 2))
    p_i = _pol(ri, alpha)
    p_a = _pol(ra, alpha + schwung)
    p_m = _pol((ri + ra) / 2.0, alpha + schwung * 0.35)
    # Umkreismittelpunkt der drei Punkte
    ax, ay = p_i
    bx, by = p_m
    cx, cy = p_a
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-9:
        return ('linie', _pol(1.0, alpha), _pol(1.0, alpha + math.pi / 2))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay)
          + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx)
          + (cx * cx + cy * cy) * (bx - ax)) / d
    mitte = (ux, uy)
    return ('bogen', mitte, _laenge(_sub(p_i, mitte)))


def _flanke(arm, seite, arm_b, ri, ra, schwung, alpha):
    """Begrenzung der Oeffnung an einem Arm.
    seite = +1: Oeffnung liegt im Uhrzeigersinn *nach* dem Arm (groesserer
    Polarwinkel), seite = -1: davor."""
    if arm[0] == 'linie':
        _, u, v = arm
        return ('linie', u, v, seite * arm_b / 2.0, seite)
    _, mitte, r = arm
    p_m = _pol((ri + ra) / 2.0, alpha + schwung * 0.35)
    e_t = (-p_m[1], p_m[0])
    e_t = _mul(e_t, 1.0 / (_laenge(e_t) or 1.0))            # tangential, +Winkel
    probe = _add(p_m, _mul(e_t, seite * arm_b / 2.0))
    aussen = 1 if _laenge(_sub(probe, mitte)) > r else -1    # Oeffnung ausserhalb?
    return ('bogen', mitte, r + aussen * arm_b / 2.0, aussen)


def _kreis_durch(a, b, c):
    """(mitte, radius) des Kreises durch drei Punkte, None wenn sie (fast)
    auf einer Geraden liegen."""
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-9:
        return None
    qa, qb, qc = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
    m = ((qa * (by - cy) + qb * (cy - ay) + qc * (ay - by)) / d,
         (qa * (cx - bx) + qb * (ax - cx) + qc * (bx - ax)) / d)
    r = _laenge(_sub(a, m))
    return (m, r) if r <= MAX_BOGEN else None


def _freie_flanke(seite, arm_b, fuss_b, fuss_w, ri, ra, schwung, w_mitte, alpha):
    """Wie _flanke, aber mit eigenem Speichenfuss: der Arm ist an der Nabe
    fuss_b breit und am Kranz arm_b, sein Fusspunkt ist um fuss_w [rad]
    entgegen dem Schwung versetzt, auf halber Hoehe steht er bei w_mitte. Die Mittellinie geht durch Fuss, Mitte und
    Kopf; die Flanke durch dieselben drei Stellen, je um die halbe oertliche
    Armbreite senkrecht zur Mittellinie versetzt."""
    m_linie = [_pol(ri, alpha - fuss_w),
               _pol((ri + ra) / 2.0, alpha + w_mitte),
               _pol(ra, alpha + schwung)]
    kreis = _kreis_durch(*m_linie)
    sehne = _sub(m_linie[2], m_linie[0])
    punkte = []
    for p, b in zip(m_linie, (fuss_b, (fuss_b + arm_b) / 2.0, arm_b)):
        e = _sub(p, kreis[0]) if kreis else (-sehne[1], sehne[0])
        e = _mul(e, 1.0 / (_laenge(e) or 1.0))
        # Normale so drehen, dass sie zum groesseren Polarwinkel zeigt
        if e[1] * p[0] - e[0] * p[1] < 0:
            e = _mul(e, -1.0)
        punkte.append(_add(p, _mul(e, seite * b / 2.0)))
    rand = _kreis_durch(*punkte)
    if rand is None:
        u = _sub(punkte[2], punkte[0])
        u = _mul(u, 1.0 / (_laenge(u) or 1.0))
        v = (-u[1], u[0])
        return ('linie', u, v, _dot(punkte[0], v), seite)
    mitte, r = rand
    probe = _add(punkte[1], _sub(punkte[1], m_linie[1]))     # weiter in die Oeffnung
    return ('bogen', mitte, r, 1 if _laenge(_sub(probe, mitte)) > r else -1)


def _ecke(flanke, r_rand, rand_aussen, rc, referenz):
    """Verrundete Ecke zwischen Flanke und Randkreis (Radius r_rand um den
    Ursprung). rand_aussen=True: die Oeffnung liegt INNERHALB des Randkreises.
    `referenz` ist das zugehoerige Ende der Arm-Mittellinie — daran wird bei
    gebogenen Flanken die richtige der beiden Schnittloesungen erkannt.
    Liefert (punkt_auf_flanke, punkt_auf_rand, mittelpunkt_der_rundung)."""
    r_ziel = r_rand - rc if rand_aussen else r_rand + rc
    if flanke[0] == 'linie':
        _, u, v, d, s = flanke
        t_scharf = math.sqrt(max(r_rand * r_rand - d * d, 0.0))
        k = _add(_mul(u, t_scharf), _mul(v, d))          # Ecke ohne Rundung
        if rc <= 1e-6:
            return k, k, None
        dv = d + s * rc
        t2 = r_ziel * r_ziel - dv * dv
        if t2 <= 0:
            return k, k, None
        x = _add(_mul(u, math.sqrt(t2)), _mul(v, dv))    # Mittelpunkt der Rundung
        p_f = _add(_mul(u, _dot(x, u)), _mul(v, d))      # Lot auf die Flanke
    else:
        _, mitte, r_f, s = flanke
        k = _naechster(_kreis_kreis((0.0, 0.0), r_rand, mitte, r_f), referenz)
        if k is None:
            return None, None, None
        if rc <= 1e-6:
            return k, k, None
        x = _naechster(_kreis_kreis((0.0, 0.0), r_ziel, mitte, r_f + s * rc), k)
        if x is None:
            return k, k, None
        p_f = _add(mitte, _mul(_sub(x, mitte),
                               r_f / (_laenge(_sub(x, mitte)) or 1.0)))
    return p_f, _mul(x, r_rand / (_laenge(x) or 1.0)), x


def _flanken_segment(flanke, p0, p1):
    """Flankenstueck von p0 nach p1 — Linie oder konzentrischer Bogen."""
    if flanke[0] == 'linie':
        return _linie(p0, p1)
    return _bogen(flanke[1], flanke[2], p0, p1)


def kontur(anzahl, arm_b, r_innen, r_aussen, rundung, schwung_grad,
           fuss_b=0.0, fuss_grad=0.0):
    """Alle Speichen-Oeffnungen im Ring r_innen..r_aussen.

    Liefert {'oeffnungen': [[segment, ...], ...], 'schwung': ..., 'rundung': ...}
    mit den TATSAECHLICH gebauten Werten. Sind Schwung oder Verrundung fuer
    den vorhandenen Platz zu gross, werden sie schrittweise zurueckgenommen —
    wie die Radius-Kaskade der Verrundungen im Generator. Bleibt gar nichts
    Baubares uebrig, ist 'oeffnungen' leer und der Steg bleibt voll.

    fuss_b (Armbreite an der Nabe, 0 = wie arm_b) und fuss_grad (Versatz des
    Fusspunkts) formen den Speichenfuss, siehe _kontur_fuss."""
    n = _runde(anzahl)
    leer = {'oeffnungen': [], 'schwung': 0.0, 'rundung': 0.0,
            'kopf_b': 0.0, 'fuss_b': 0.0, 'fuss_grad': 0.0}
    # Duenner als MIN_ARM wird kein Arm: dann gilt das Mindestmass.
    if float(arm_b) > 0:
        arm_b = max(float(arm_b), MIN_ARM)
    frei_geformt = (float(fuss_b) > 0 or abs(float(fuss_grad)) > 1e-4
                    or abs(float(schwung_grad)) > 1e-4)
    # Mit eigenem Fuss darf die Oeffnung an der Nabe schmaler sein: sie soll
    # dort ja spitz zulaufen.
    # Zu breite Arme begrenzt _kontur_fuss selbst.
    if not ist_sinnvoll(r_innen, r_aussen, n,
                        min(arm_b, MIN_ARM) if frei_geformt else arm_b,
                        MIN_SPITZE if frei_geformt else MIN_OEFFNUNG):
        return leer
    teilung = 2 * math.pi / n
    # Geschwungene Arme immer hier: nur dieser Weg rundet die flache Ecke am
    # Kranz weich aus.
    if frei_geformt:
        return _kontur_fuss(n, teilung, float(arm_b), r_innen, r_aussen,
                            float(rundung), float(schwung_grad),
                            float(fuss_b), float(fuss_grad)) or leer
    # Zwei Radien: am Kranz (Speichenkopf) ist die Oeffnung breit, dort darf
    # die Rundung groesser sein als der Arm breit ist — sonst wirken schmale
    # Arme am Kopf eckig. An der Nabe ist es eng, dort bleibt der Deckel bei
    # der Armbreite.
    ring = r_aussen - r_innen
    grenze_a = max(min(float(rundung), ring / 3.0,
                       0.45 * (r_aussen * teilung - float(arm_b))), 0.0)
    grenze_i = max(min(float(rundung), ring / 3.0, float(arm_b)), 0.0)

    for anteil in (1.0, 0.75, 0.5, 0.25, 0.0):
        schwung = math.radians(float(schwung_grad)) * anteil
        # Kopf und Nabe fallen getrennt zurueck: passt die Rundung an der
        # engen Nabe nicht, soll der Kopf deswegen nicht eckig werden.
        for f_a in (1.0, 0.6, 0.3, 0.0):
            for f_i in (1.0, 0.6, 0.3, 0.0):
                rc_a, rc_i = grenze_a * f_a, grenze_i * f_i
                oeffnungen = _kontur_versuch(n, teilung, arm_b, r_innen,
                                             r_aussen, rc_a, rc_i, schwung)
                if oeffnungen and _plausibel(oeffnungen, r_innen, r_aussen):
                    return {'oeffnungen': oeffnungen,
                            'schwung': math.degrees(schwung), 'rundung': rc_a,
                            'kopf_b': arm_b, 'fuss_b': arm_b, 'fuss_grad': 0.0}
        if abs(schwung_grad) < 1e-4:
            break                      # radial: Schwung-Kaskade bringt nichts
    return leer


def _kontur_fuss(n, teilung, arm_b, ri, ra, rundung, schwung_grad, fuss_b, fuss_grad):
    """Oeffnungen mit eigener Breite am Kopf (arm_b) und am Fuss (fuss_b, 0 =
    wie der Kopf). Passt etwas nicht, aendert sich zuerst nur die Biegung in
    der Mitte, dann werden die Breiten kleiner und erst zuletzt Fussversatz und
    Schwung. So springt beim Einstellen einer Breite nicht die ganze Form."""
    ring = ra - ri
    # Zwischen zwei Fuessen bleibt immer eine kleine Oeffnung stehen.
    fuss_max = max(2 * ri * math.sin(teilung / 2.0) - MIN_SPITZE, MIN_ARM)
    kopf_max = max(2 * ra * math.sin(teilung / 2.0) - MIN_SPITZE, MIN_ARM)
    kopf_w = min(max(arm_b, MIN_ARM), kopf_max)
    fuss_w = min(max(fuss_b if fuss_b > 0 else arm_b, MIN_ARM), fuss_max)
    # Positiv heisst immer: mehr Bogen, egal wohin die Arme schwingen.
    richtung = -1.0 if schwung_grad < 0 else 1.0

    def bau(kopf, fuss, schwung, versatz, biegung, i_a, i_i):
        """Oeffnungen mit Rundungsstufe i_a (Kopf) und i_i (Fuss), 0 bis 10,
        oder None. Auch die kleinste Stufe ist nie scharf, wenn eine Rundung
        gewuenscht ist."""
        grenze_a = max(min(rundung, 0.48 * ring, 0.5 * (ra * teilung - kopf)), 0.0)
        grenze_i = max(min(rundung, ring / 3.0), 0.0)
        kleinste_a = min(grenze_a, MIN_SPITZE_R)
        kleinste_i = min(grenze_i, MIN_SPITZE_R)
        rc_a = kleinste_a + (grenze_a - kleinste_a) * i_a / 10.0
        rc_i = kleinste_i + (grenze_i - kleinste_i) * i_i / 10.0
        # Winkel der Mittellinie auf halber Ringhoehe: 0 = kraeftiger Bogen,
        # 1 = gleichmaessig zwischen Fuss und Kopf
        mitte = (schwung * 0.35 * (1.0 - biegung)
                 + (schwung - versatz) / 2.0 * biegung)
        mindest = 0.9 * min(kopf, fuss)

        def versuch(ra_, rb_):
            return _kontur_versuch(
                n, teilung, kopf, ri, ra, ra_, rc_i, schwung,
                lambda a, seite: _freie_flanke(seite, kopf, fuss, versatz, ri, ra,
                                               schwung, mitte, a),
                versatz, rb_)

        oeffnungen = versuch(rc_a, rc_a)
        if (oeffnungen and _plausibel(oeffnungen, ri, ra)
                and _arme_heil(oeffnungen, ri, ra, mindest)):
            return oeffnungen, rc_a, mindest, versuch
        return None

    def biegung_fuer(kopf, fuss, schwung, versatz):
        for b in range(5):
            if bau(kopf, fuss, schwung, versatz, b / 4.0, 0, 0):
                return b / 4.0
        return None

    # Breiten von voll bis zum Minimum, die kleinste Aenderung zuerst
    if fuss_b > 0:
        stufen = [(i, summe - i) for summe in range(21) for i in range(11)
                  if 0 <= summe - i <= 10]
    else:
        stufen = [(i, i) for i in range(11)]
    for s_i in range(20, -1, -1):
        schwung = math.radians(schwung_grad) * s_i / 20.0
        for v_i in range(4, -1, -1):
            versatz = math.radians(fuss_grad) * richtung * v_i / 4.0
            # Geht es mit den schmalsten Armen nicht, geht es gar nicht.
            if biegung_fuer(MIN_ARM, MIN_ARM, schwung, versatz) is not None:
                for i_k, i_f in stufen:
                    kopf = kopf_w - (kopf_w - MIN_ARM) * i_k / 10.0
                    fuss = fuss_w - (fuss_w - MIN_ARM) * i_f / 10.0
                    biegung = biegung_fuer(kopf, fuss, schwung, versatz)
                    if biegung is None:
                        continue
                    # Beide Enden so rund wie moeglich, das Kopfende zuerst.
                    for i_a in range(10, -1, -1):
                        for i_i in range(10, -1, -1):
                            fertig = bau(kopf, fuss, schwung, versatz, biegung,
                                         i_a, i_i)
                            if fertig:
                                oeffnungen, rc_a, mindest, versuch = fertig
                                return {'oeffnungen': _flache_ecke_runden(
                                            oeffnungen, rc_a, mindest, ri, ra,
                                            versuch),
                                        'schwung': math.degrees(schwung),
                                        'rundung': rc_a, 'kopf_b': kopf,
                                        'fuss_b': fuss,
                                        'fuss_grad': math.degrees(versatz) * richtung}
            if abs(fuss_grad) < 1e-4:
                break
        if abs(schwung_grad) < 1e-4:
            break
    return None


def _flache_ecke_runden(oeffnungen, rc_a, mindest, ri, ra, versuch):
    """Schwingt der Arm, ist eine der beiden Ecken am Kranz flach. Mit
    demselben Radius wie die enge Ecke bleibt dort nur ein kurzer Bogen, der
    wie eine Kante aussieht. Sie bekommt darum den groessten Radius, der
    passt. versuch(radius_a, radius_b) baut die Oeffnungen neu."""
    if rc_a <= 1e-6:
        return oeffnungen                  # Rundung 0: scharfe Ecken gewollt
    # Reihenfolge der Segmente: Flanke A, Ecke A, Kranz, Ecke B, Flanke B ...
    ecke_a, ecke_b = oeffnungen[0][1], oeffnungen[0][3]
    winkel_a = ecke_a['a1'] - ecke_a['a0']
    winkel_b = ecke_b['a1'] - ecke_b['a0']
    if min(winkel_a, winkel_b) > math.radians(FLACHE_ECKE):
        return oeffnungen
    for i in range(40, 4, -1):
        gross = rc_a * i / 4.0             # 10-fach abwaerts bis 1,25-fach
        neu = versuch(gross, rc_a) if winkel_a < winkel_b else versuch(rc_a, gross)
        if neu and _plausibel(neu, ri, ra) and _arme_heil(neu, ri, ra, mindest):
            return neu
    return oeffnungen


def _vorwaerts(p0, p1, teilung):
    """Laeuft der Randbogen p0->p1 gegen den Uhrzeigersinn und bleibt in
    einer Teilung? Sonst haben sich die beiden Eckrundungen ueberholt."""
    d = (_winkel(p1) - _winkel(p0)) % (2 * math.pi)
    return 1e-6 < d < teilung


def _kontur_versuch(n, teilung, arm_b, r_innen, r_aussen, rc_a, rc_i, schwung,
                    flanken=None, versatz=0.0, rc_b=None):
    """Ein Bauversuch mit festem Schwung und festen Verrundungen
    (rc_a am Kranz, rc_i an der Nabe). `flanken(alpha, seite)` liefert die
    Flanken eines eigenen Speichenfusses, dessen Fusspunkt um `versatz`
    verschoben ist. rc_a gilt fuer beide Ecken am Kranz, ausser rc_b gibt der
    zweiten (Flanke B) einen eigenen Radius."""
    if rc_b is None:
        rc_b = rc_a
    oeffnungen = []
    for k in range(n):
        a0 = teilung * k
        a1 = a0 + teilung
        if flanken:
            fa, fb = flanken(a0, +1), flanken(a1, -1)
        else:
            fa = _flanke(_arm(a0, r_innen, r_aussen, schwung), +1,
                         arm_b, r_innen, r_aussen, schwung, a0)
            fb = _flanke(_arm(a1, r_innen, r_aussen, schwung), -1,
                         arm_b, r_innen, r_aussen, schwung, a1)
        ecken = [_ecke(fa, r_aussen, True,  rc_a, _pol(r_aussen, a0 + schwung)),
                 _ecke(fb, r_aussen, True,  rc_b, _pol(r_aussen, a1 + schwung)),
                 _ecke(fb, r_innen,  False, rc_i, _pol(r_innen, a1 - versatz)),
                 _ecke(fa, r_innen,  False, rc_i, _pol(r_innen, a0 - versatz))]
        if any(e[0] is None for e in ecken):
            return []
        (a_out_f, a_out_r, a_out_m) = ecken[0]
        (b_out_f, b_out_r, b_out_m) = ecken[1]
        (b_in_f,  b_in_r,  b_in_m)  = ecken[2]
        (a_in_f,  a_in_r,  a_in_m)  = ecken[3]
        if not (_vorwaerts(a_out_r, b_out_r, teilung)
                and _vorwaerts(a_in_r, b_in_r, teilung)):
            return []
        # Geht eine Rundung nicht, liefert _ecke eine scharfe Ecke. Hier zaehlt
        # das nicht als Loesung, ein kleinerer Radius muss her.
        if flanken and any(rc > 1e-6 and e[2] is None for rc, e in
                           zip((rc_a, rc_b, rc_i, rc_i), ecken)):
            return []
        # Eigener Fuss: die Rundungen einer Flanke duerfen sich nicht ueberholen.
        if flanken and not (_laenge(a_in_f) < _laenge(a_out_f) - 0.01
                            and _laenge(b_in_f) < _laenge(b_out_f) - 0.01):
            return []

        seg = [_flanken_segment(fa, a_in_f, a_out_f)]          # Flanke A nach aussen
        if a_out_m:
            seg.append(_bogen(a_out_m, rc_a, a_out_f, a_out_r))
        seg.append(_bogen((0.0, 0.0), r_aussen, a_out_r, b_out_r))
        if b_out_m:
            seg.append(_bogen(b_out_m, rc_b, b_out_r, b_out_f))
        seg.append(_flanken_segment(fb, b_out_f, b_in_f))      # Flanke B nach innen
        if b_in_m:
            seg.append(_bogen(b_in_m, rc_i, b_in_f, b_in_r))
        seg.append(_bogen((0.0, 0.0), r_innen, b_in_r, a_in_r))
        if a_in_m:
            seg.append(_bogen(a_in_m, rc_i, a_in_r, a_in_f))
        # Eigener Fuss: laeuft eine Eckrundung rueckwaerts, kreuzt sich die Kontur.
        if flanken and any(q['typ'] == 'bogen' and not q['ccw']
                           and q['c'] in (a_out_m, b_out_m, a_in_m, b_in_m)
                           for q in seg):
            return []
        oeffnungen.append(seg)
    return oeffnungen


def _plausibel(oeffnungen, r_innen, r_aussen):
    """Notbremse: Stuetzpunkte im Ring, Segmente luecklos aneinander und die
    Summe der Oeffnungen kleiner als der Ring — sonst lieber nicht schneiden."""
    ring = math.pi * (r_aussen ** 2 - r_innen ** 2)
    gesamt = flaeche(oeffnungen)
    if gesamt < 1.0 or gesamt > 0.95 * ring:
        return False
    for oef in oeffnungen:
        if flaeche([oef]) < 1.0:
            return False
    for oef in oeffnungen:
        for i, seg in enumerate(oef):
            folge = oef[(i + 1) % len(oef)]
            if _laenge(_sub(seg['p1'], folge['p0'])) > 0.02:
                return False
            for p in (seg['p0'], seg['p1']):
                r = _laenge(p)
                if r < r_innen - 0.02 or r > r_aussen + 0.02:
                    return False
    return True


def _punkte(oef, je_segment=8):
    """Stuetzpunkte einer Oeffnung, gleich viele auf jedem Segment."""
    pts = []
    for seg in oef:
        for i in range(je_segment):
            t = i / je_segment
            if seg['typ'] == 'linie':
                pts.append(_add(seg['p0'], _mul(_sub(seg['p1'], seg['p0']), t)))
            else:
                a0, a1 = seg['a0'], seg['a1']
                if not seg['ccw']:
                    a0, a1 = a1, a0
                pts.append(_add(seg['c'], _pol(seg['r'], a0 + (a1 - a0) * t)))
    return pts


def _arme_heil(oeffnungen, r_innen, r_aussen, mindest):
    """Bleibt zwischen zwei Oeffnungen ueberall ein Arm von `mindest` stehen,
    und bleiben auch die Boegen im Ring? Alle Oeffnungen sind gleich, darum
    genuegen die ersten beiden."""
    p0, p1 = _punkte(oeffnungen[0]), _punkte(oeffnungen[1])
    if any(not r_innen - 0.02 <= _laenge(p) <= r_aussen + 0.02 for p in p0):
        return False
    return all(_laenge(_sub(a, b)) >= mindest for a in p0 for b in p1)


def flaeche(oeffnungen, punkte_je_bogen=24):
    """Naeherungsweise Gesamtflaeche aller Oeffnungen [mm²] — fuer Ausgaben
    und Tests; die Kontur selbst bleibt exakt."""
    gesamt = 0.0
    for oef in oeffnungen:
        pts = []
        for seg in oef:
            if seg['typ'] == 'linie':
                pts.append(seg['p0'])
                continue
            a0, a1 = seg['a0'], seg['a1']
            if not seg['ccw']:
                a0, a1 = a1, a0
            for i in range(punkte_je_bogen):
                t = a0 + (a1 - a0) * i / punkte_je_bogen
                pts.append(_add(seg['c'], _pol(seg['r'], t)))
        s = 0.0
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            s += p[0] * q[1] - q[0] * p[1]
        gesamt += abs(s) / 2.0
    return gesamt
