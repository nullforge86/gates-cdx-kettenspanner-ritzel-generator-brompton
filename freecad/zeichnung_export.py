# zeichnung_export.py
# Gibt fertige Zeichenblaetter (zeichnung_blatt.Blatt) als SVG, PDF und DXF
# aus. Bewusst OHNE FreeCAD-Import und ohne Zusatzpakete.
#
#   SVG  Anzeige in der App
#   PDF  Vektor-PDF im Blattformat, zum Ausdrucken im angegebenen Massstab
#   DXF  R12 (liest jedes CAD). Jede Ansicht steht in WAHRER GROESSE (1:1)
#        und in mm, Kontur/Masse/Text liegen auf eigenen Layern.

import math
from xml.sax.saxutils import escape

from zeichnung_blatt import VERSAL, textbreite

# Stil: (Linienbreite mm, Strichmuster mm, DXF-Farbe, DXF-Linientyp)
STILE = {
    'KONTUR': (0.5, None, 7, 'CONTINUOUS'),
    'SCHMAL': (0.25, None, 8, 'CONTINUOUS'),
    'MITTE': (0.25, (8, 1.5, 0.6, 1.5), 1, 'CENTER'),
    'PHANTOM': (0.25, (8, 1.2, 0.6, 1.2, 0.6, 1.2), 6, 'PHANTOM'),
    'SCHNITT': (0.7, None, 5, 'CONTINUOUS'),
    'SCHRAFFUR': (0.18, None, 8, 'CONTINUOUS'),
    'MASSLINIE': (0.25, None, 3, 'CONTINUOUS'),
    'HILFSLINIE': (0.25, None, 3, 'CONTINUOUS'),
    'HINWEIS': (0.25, None, 3, 'CONTINUOUS'),
    'PFEIL': (0.0, None, 3, 'CONTINUOUS'),
    'TEXT': (0.0, None, 3, 'CONTINUOUS'),
    'RAHMEN': (0.5, None, 7, 'CONTINUOUS'),
    'TABELLE': (0.25, None, 7, 'CONTINUOUS'),
}


def _voll(d):
    return d[3] - d[2] >= 2 * math.pi - 1e-9


# ── SVG ────────────────────────────────────────────────────────────────────
def svg(blatt):
    H = blatt.h
    z = ['<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" '
         'viewBox="0 0 %g %g">' % (blatt.b, H, blatt.b, H),
         '<title>%s</title>' % escape(blatt.titel),
         '<rect width="100%" height="100%" fill="#fff"/>',
         '<g fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round">']
    texte = []
    for art, d, stil, _ in blatt.elemente:
        lw, muster, _, _ = STILE[stil]
        attr = 'stroke-width="%g"' % lw
        if muster:
            attr += ' stroke-dasharray="%s" stroke-linecap="butt"' % ' '.join('%g' % m for m in muster)
        if art == 'L':
            (x0, y0), (x1, y1) = d
            z.append('<path d="M%.3f %.3fL%.3f %.3f" %s/>' % (x0, H - y0, x1, H - y1, attr))
        elif art == 'A':
            (cx, cy), r, a0, a1 = d
            if _voll(d):
                z.append('<circle cx="%.3f" cy="%.3f" r="%.3f" %s/>' % (cx, H - cy, r, attr))
            else:
                z.append('<path d="M%.3f %.3fA%.3f %.3f 0 %d 0 %.3f %.3f" %s/>' % (
                    cx + r * math.cos(a0), H - cy - r * math.sin(a0), r, r,
                    a1 - a0 > math.pi, cx + r * math.cos(a1), H - cy - r * math.sin(a1), attr))
        elif art == 'P':
            z.append('<path d="M%s" %s/>' % ('L'.join('%.3f %.3f' % (x, H - y) for x, y in d), attr))
        elif art == 'F':
            z.append('<path d="M%sZ" fill="#000" stroke="none"/>'
                     % 'L'.join('%.3f %.3f' % (x, H - y) for x, y in d))
        elif art == 'T':
            (x, y), t, h, w, anker, fett = d
            texte.append('<text transform="translate(%.3f %.3f) rotate(%.3f)" font-size="%.3f" '
                         'text-anchor="%s"%s>%s</text>' % (
                             x, H - y, -w, h / VERSAL,
                             {'l': 'start', 'm': 'middle', 'r': 'end'}[anker],
                             ' font-weight="bold"' if fett else '', escape(t)))
    z.append('</g><g fill="#000" font-family="Liberation Sans, Arial, Helvetica, sans-serif">')
    return '\n'.join(z + texte + ['</g></svg>'])


# ── PDF ────────────────────────────────────────────────────────────────────
MM = 72.0 / 25.4


def _pdf_inhalt(blatt):
    z = ['1 J 1 j 0 G 0 g']
    n = lambda *v: ' '.join('%.3f' % (x * MM) for x in v)       # noqa: E731
    for art, d, stil, _ in blatt.elemente:
        lw, muster, _, _ = STILE[stil]
        if art in 'LAP':
            z.append('%.3f w %s' % (lw * MM, '0 J [%s] 0 d' % n(*muster) if muster else '1 J [] 0 d'))
        if art == 'L':
            z.append('%s m %s l S' % (n(*d[0]), n(*d[1])))
        elif art == 'P':
            z.append('%s m %s S' % (n(*d[0]), ' '.join('%s l' % n(*q) for q in d[1:])))
        elif art == 'F':
            z.append('%s m %s h f' % (n(*d[0]), ' '.join('%s l' % n(*q) for q in d[1:])))
        elif art == 'A':
            (cx, cy), r, a0, a1 = d
            teile = max(1, int(math.ceil((a1 - a0) / (math.pi / 4) - 1e-9)))
            dw = (a1 - a0) / teile
            k = 4.0 / 3.0 * math.tan(dw / 4.0) * r
            z.append('%s m' % n(cx + r * math.cos(a0), cy + r * math.sin(a0)))
            for i in range(teile):
                u, v = a0 + i * dw, a0 + (i + 1) * dw
                z.append('%s c' % n(
                    cx + r * math.cos(u) - k * math.sin(u), cy + r * math.sin(u) + k * math.cos(u),
                    cx + r * math.cos(v) + k * math.sin(v), cy + r * math.sin(v) - k * math.cos(v),
                    cx + r * math.cos(v), cy + r * math.sin(v)))
            z.append('S')
        elif art == 'T':
            (x, y), t, h, w, anker, fett = d
            br = textbreite(t, h) * {'l': 0.0, 'm': 0.5, 'r': 1.0}[anker]
            co, si = math.cos(math.radians(w)), math.sin(math.radians(w))
            roh = t.encode('cp1252', 'replace')
            z.append('BT /%s %.3f Tf %.5f %.5f %.5f %.5f %s Tm <%s> Tj ET' % (
                'F2' if fett else 'F1', h / VERSAL * MM, co, si, -si, co,
                n(x - br * co, y - br * si), roh.hex()))
    return '\n'.join(z).encode('ascii')


def pdf(blaetter):
    """Mehrseitiges Vektor-PDF (Bytes)."""
    import zlib
    objekte = [b'<< /Type /Catalog /Pages 2 0 R >>', None,
               b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
               b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>']
    titel = blaetter[0].titel.encode('utf-16-be').hex()
    objekte.append(('<< /Title <feff%s> /Producer (Ritzel-Generator) >>' % titel).encode())
    seiten = []
    for bl in blaetter:
        strom = zlib.compress(_pdf_inhalt(bl))
        objekte.append(b'<< /Length %d /Filter /FlateDecode >>\nstream\n' % len(strom)
                       + strom + b'\nendstream')
        objekte.append(('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.3f %.3f] /Contents %d 0 R '
                        '/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>'
                        % (bl.b * MM, bl.h * MM, len(objekte))).encode())
        seiten.append(len(objekte))
    objekte[1] = ('<< /Type /Pages /Count %d /Kids [%s] >>'
                  % (len(seiten), ' '.join('%d 0 R' % s for s in seiten))).encode()
    aus, orte = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n'), []
    for i, o in enumerate(objekte, 1):
        orte.append(len(aus))
        aus += b'%d 0 obj\n' % i + o + b'\nendobj\n'
    xref = len(aus)
    aus += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objekte) + 1)
    aus += b''.join(b'%010d 00000 n \n' % o for o in orte)
    aus += (b'trailer\n<< /Size %d /Root 1 0 R /Info 5 0 R >>\nstartxref\n%d\n%%%%EOF\n'
            % (len(objekte) + 1, xref))
    return bytes(aus)


# ── DXF ────────────────────────────────────────────────────────────────────
def _dxf_text(t):
    """R12 kennt nur ASCII; Sonderzeichen als %%-Codes bzw. \\U+XXXX."""
    for a, b in (('Ø', '%%c'), ('°', '%%d'), ('±', '%%p'), ('×', 'x'), ('–', '-'), ('³', '3'),
                 ('²', '2'), ('Ä', 'Ae'), ('Ö', 'Oe'), ('Ü', 'Ue'), ('ä', 'ae'), ('ö', 'oe'),
                 ('ü', 'ue'), ('ß', 'ss')):
        t = t.replace(a, b)
    return t.encode('ascii', 'replace').decode()


def dxf(blaetter):
    """Alle Blaetter in einer Datei, nebeneinander. Jede Ansicht wird um ihren
    Ursprung auf 1:1 gebracht; Rahmen und Tabellen folgen dem Hauptmassstab."""
    aus = []
    g = lambda *paare: aus.extend('%s\n%s' % (c, ('%.6f' % w) if isinstance(w, float) else w)  # noqa: E731
                                  for c, w in paare)
    g((0, 'SECTION'), (2, 'HEADER'), (9, '$ACADVER'), (1, 'AC1009'),
      (9, '$INSUNITS'), (70, 4), (9, '$LTSCALE'), (40, 0.5), (0, 'ENDSEC'))
    g((0, 'SECTION'), (2, 'TABLES'))
    typen = {'CONTINUOUS': (), 'CENTER': (8.0, -1.5, 0.6, -1.5),
             'PHANTOM': (8.0, -1.2, 0.6, -1.2, 0.6, -1.2)}
    g((0, 'TABLE'), (2, 'LTYPE'), (70, len(typen)))
    for name, m in typen.items():
        g((0, 'LTYPE'), (2, name), (70, 0), (3, name), (72, 65), (73, len(m)),
          (40, float(sum(abs(x) for x in m))), *[(49, float(x)) for x in m])
    g((0, 'ENDTAB'), (0, 'TABLE'), (2, 'LAYER'), (70, len(STILE)))
    for name, (_, _, farbe, typ) in STILE.items():
        g((0, 'LAYER'), (2, name), (70, 0), (62, farbe), (6, typ))
    g((0, 'ENDTAB'), (0, 'TABLE'), (2, 'STYLE'), (70, 1), (0, 'STYLE'), (2, 'STANDARD'),
      (70, 0), (40, 0.0), (41, 1.0), (50, 0.0), (71, 0), (42, 3.5), (3, 'arial.ttf'), (4, ''),
      (0, 'ENDTAB'), (0, 'ENDSEC'), (0, 'SECTION'), (2, 'ENTITIES'))
    x_blatt = 0.0
    for bl in blaetter:
        haupt = bl.ansichten[0].m if bl.ansichten else 1.0
        for art, d, stil, ans in bl.elemente:
            if ans is None:
                f, (ox, oy), (ux, uy) = 1.0 / haupt, (x_blatt, 0.0), (0.0, 0.0)
            else:
                f, (ux, uy) = 1.0 / ans.m, ans.o
                ox, oy = x_blatt + ux / haupt, uy / haupt

            def q(p):
                return ox + (p[0] - ux) * f, oy + (p[1] - uy) * f
            if art == 'L':
                (a, b), (c, e) = q(d[0]), q(d[1])
                g((0, 'LINE'), (8, stil), (10, a), (20, b), (30, 0.0), (11, c), (21, e), (31, 0.0))
            elif art == 'A':
                a, b = q(d[0])
                if _voll(d):
                    g((0, 'CIRCLE'), (8, stil), (10, a), (20, b), (30, 0.0), (40, d[1] * f))
                else:
                    g((0, 'ARC'), (8, stil), (10, a), (20, b), (30, 0.0), (40, d[1] * f),
                      (50, math.degrees(d[2]) % 360.0), (51, math.degrees(d[3]) % 360.0))
            elif art == 'P':
                g((0, 'POLYLINE'), (8, stil), (66, 1), (10, 0.0), (20, 0.0), (30, 0.0), (70, 0))
                for p in d:
                    a, b = q(p)
                    g((0, 'VERTEX'), (8, stil), (10, a), (20, b), (30, 0.0))
                g((0, 'SEQEND'), (8, stil))
            elif art == 'F':
                (a, b), (c, e), (h, i) = (q(p) for p in d)
                g((0, 'SOLID'), (8, stil), (10, a), (20, b), (30, 0.0), (11, c), (21, e), (31, 0.0),
                  (12, h), (22, i), (32, 0.0), (13, h), (23, i), (33, 0.0))
            elif art == 'T':
                p, t, h, w, anker, _ = d
                a, b = q(p)
                g((0, 'TEXT'), (8, stil), (10, a), (20, b), (30, 0.0), (40, h * f), (1, _dxf_text(t)),
                  (50, float(w)), (7, 'STANDARD'), (72, {'l': 0, 'm': 1, 'r': 2}[anker]))
                if anker != 'l':
                    g((11, a), (21, b), (31, 0.0))
        x_blatt += (bl.b + 30.0) / haupt
    g((0, 'ENDSEC'), (0, 'EOF'))
    return '\n'.join(aus) + '\n'
