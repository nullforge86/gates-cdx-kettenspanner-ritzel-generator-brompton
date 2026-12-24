"""
Reiter „Technische Zeichnung“ der Linux-App.

Zeigt die Zeichnungsblätter, die freecad/build_zeichnung.py aus dem fertigen
CAD-Körper erzeugt, und speichert sie als PDF oder DXF. Ritzel oder Spannrolle
wählt man in der Liste oben, vorgewählt ist das zuletzt bearbeitete Teil. Haben sich dessen Werte seit der
letzten Zeichnung geändert, zeichnet der Reiter beim Öffnen von selbst neu.
"""
import json
import os
import shutil
import time

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('WebKit2', '4.1')
from gi.repository import Gtk, GLib, WebKit2   # noqa: E402

import step_lokal   # noqa: E402

TEXTE = {
    'zurueck': ('Zurück', 'Back'),
    'zurueck_tip': ('Zurück zum Formular und zur 3D-Vorschau (Esc)', 'Back to the form and the 3D preview (Esc)'),
    'teil': ('Zeichnung von:', 'Drawing of:'),
    'neu': ('Zeichnung neu erstellen', 'Redraw'),
    'abbrechen': ('Abbrechen', 'Cancel'),
    'pdf': ('PDF speichern', 'Save PDF'),
    'dxf': ('DXF speichern', 'Save DXF'),
    'blatt': ('Blatt %d', 'Sheet %d'),
    'kleiner': ('Verkleinern (Mausrad)', 'Zoom out (mouse wheel)'),
    'ganz': ('Ganzes Blatt zeigen (Doppelklick)', 'Show whole sheet (double click)'),
    'groesser': ('Vergrößern (Mausrad). Blatt mit gedrückter Maustaste verschieben.',
                 'Zoom in (mouse wheel). Drag with the mouse to move the sheet.'),
    'laeuft': ('FreeCAD baut den Körper und zeichnet … %d:%02d', 'FreeCAD is building and drawing … %d:%02d'),
    'fertig': ('%d Maße, alle am CAD-Körper gemessen.', '%d dimensions, all measured on the CAD body.'),
    'abweichung': ('Am Körper anders als eingegeben:', 'Body differs from the input:'),
    'verstoss': ('Bitte prüfen, die Blattprüfung meldet:', 'Please check, the sheet test reports:'),
    'abgebrochen': ('Abgebrochen.', 'Cancelled.'),
    'fehler': ('Die Zeichnung konnte nicht erstellt werden.', 'The drawing could not be created.'),
    'gespeichert': ('Gespeichert unter:\n%s', 'Saved to:\n%s'),
    'protokoll': ('Vollständiges Protokoll:', 'Full log:'),
    'kein_freecad': ('Die Zeichnung braucht FreeCAD. Installieren mit:\nflatpak install flathub ' + step_lokal.FLATPAK_ID,
                     'The drawing needs FreeCAD. Install it with:\nflatpak install flathub ' + step_lokal.FLATPAK_ID),
    'kein_skript': ('Die FreeCAD-Bau-Skripte (freecad/) fehlen.', 'The FreeCAD build scripts (freecad/) are missing.'),
}
# Zoom 1 = ganzes Blatt sichtbar. Alle Blätter liegen in einer Seite, damit
# Zoom und Ausschnitt beim Blattwechsel erhalten bleiben.
HTML = """<html><head><meta charset="utf-8"><style>
html,body{margin:0;height:100%%;overflow:hidden;background:#8a8a8a}
#feld{width:100%%;height:100%%;overflow:scroll;display:flex;cursor:grab;user-select:none;-webkit-user-select:none}
#feld.zieht{cursor:grabbing}
#rand{margin:auto;padding:14px;flex:none}
.blatt{display:none}.blatt.da{display:block}
.blatt svg{display:block;width:100%%;height:auto;box-shadow:0 0 12px #0008}
::-webkit-scrollbar{width:16px;height:16px;background:#6b6b6b}
::-webkit-scrollbar-thumb{background:#d0d0d0;border:3px solid #6b6b6b;border-radius:8px}
::-webkit-scrollbar-thumb:hover{background:#fff}
::-webkit-scrollbar-corner{background:#6b6b6b}
</style></head><body><div id="feld"><div id="rand">%s</div></div><script>
const feld = document.getElementById('feld'), rand = document.getElementById('rand');
const RAND = 14, MIN = 0.25, MAX = 12;
let zoom = 1;
function seite() { return document.querySelector('.blatt.da'); }
function ganz() {
  const v = seite().querySelector('svg').viewBox.baseVal;
  return Math.max(50, Math.min(feld.clientWidth - 2 * RAND, (feld.clientHeight - 2 * RAND) * v.width / v.height));
}
function groesse() { if (seite()) seite().style.width = ganz() * zoom + 'px'; }
// x, y = Punkt im Fenster, der beim Zoomen stehen bleibt
function zoomen(faktor, x = feld.clientWidth / 2, y = feld.clientHeight / 2) {
  if (!seite()) return;
  const a = seite().getBoundingClientRect(), u = (x - a.left) / a.width, v = (y - a.top) / a.height;
  zoom = Math.max(MIN, Math.min(MAX, zoom * faktor));
  groesse();
  const b = seite().getBoundingClientRect();
  feld.scrollLeft += b.left + u * b.width - x;
  feld.scrollTop += b.top + v * b.height - y;
}
function einpassen() { zoom = 1; groesse(); }
function zeige(i) {
  const x = feld.scrollLeft, y = feld.scrollTop;
  document.querySelectorAll('.blatt').forEach((b, n) => b.classList.toggle('da', n === i));
  groesse();
  feld.scrollLeft = x; feld.scrollTop = y;
}
feld.addEventListener('wheel', e => {
  e.preventDefault();
  if (e.shiftKey) feld.scrollLeft += e.deltaY || e.deltaX;
  else if (e.deltaY) zoomen(Math.exp(-Math.max(-120, Math.min(120, e.deltaY)) / 500), e.clientX, e.clientY);
}, { passive: false });
let zug = null;
feld.addEventListener('mousedown', e => {
  if (e.button > 1 || e.clientX >= feld.clientWidth || e.clientY >= feld.clientHeight) return;  // Scrollbalken
  e.preventDefault();
  zug = [e.clientX + feld.scrollLeft, e.clientY + feld.scrollTop];
  feld.classList.add('zieht');
});
window.addEventListener('mousemove', e => {
  if (!zug) return;
  if (!e.buttons) { loslassen(); return; }
  feld.scrollLeft = zug[0] - e.clientX;
  feld.scrollTop = zug[1] - e.clientY;
});
function loslassen() { zug = null; feld.classList.remove('zieht'); }
window.addEventListener('mouseup', loslassen);
feld.addEventListener('dblclick', einpassen);
window.addEventListener('resize', groesse);
zeige(%d);
</script></body></html>"""


class ZeichnungsAnsicht(Gtk.Box):
    def __init__(self, app):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.app, self.de = app, True
        self.stand = {}                 # (Bauteil, Sprache) -> {params, arbeit, ergebnis}
        self.lauf = None                # laufender Auftrag
        self.params, self.blatt = None, 0
        self.gezeigt = None             # Stand, dessen Blätter geladen sind

        leiste = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        for seite in ('start', 'end', 'top', 'bottom'):
            getattr(leiste, f'set_margin_{seite}')(8)
        # Zurück zum Formular. Die Auswahl ist bewusst eine Liste: Knöpfe mit
        # denselben Namen wie die Reiter oben würden mit ihnen verwechselt.
        self.zurueck_btn = Gtk.Button(image=Gtk.Image.new_from_icon_name('go-previous-symbolic', Gtk.IconSize.BUTTON),
                                      always_show_image=True)
        self.zurueck_btn.connect('clicked', lambda *_: self.app.reiter[self.app.teil].set_active(True))
        leiste.pack_start(self.zurueck_btn, False, False, 0)
        self.teil_label, self.teil_wahl = Gtk.Label(), Gtk.ComboBoxText()
        for name in ('gen', 'rolle'):
            self.teil_wahl.append(name, name)
        self.teil_wahl.connect('changed', self.teil_waehlen)
        leiste.pack_start(self.teil_label, False, False, 0)
        leiste.pack_start(self.teil_wahl, False, False, 0)
        self.buegel_chk = Gtk.CheckButton()     # dasselbe Häkchen wie im Formular
        self.buegel_chk.connect('toggled', self.buegel_umschalten)
        self.blatt_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.blatt_box.get_style_context().add_class('linked')
        leiste.pack_start(self.blatt_box, False, False, 0)
        self.blatt_knoepfe = []
        self.zoom_knoepfe = []
        zoom_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        zoom_box.get_style_context().add_class('linked')
        for symbol, schritt in (('zoom-out-symbolic', 'zoomen(1 / 1.25)'), ('zoom-fit-best-symbolic', 'einpassen()'),
                                ('zoom-in-symbolic', 'zoomen(1.25)')):
            b = Gtk.Button.new_from_icon_name(symbol, Gtk.IconSize.BUTTON)
            b.connect('clicked', self.im_blatt, schritt)
            self.zoom_knoepfe.append(b)
            zoom_box.pack_start(b, False, False, 0)
        leiste.pack_start(zoom_box, False, False, 0)
        self.dxf_btn, self.pdf_btn, self.neu_btn = Gtk.Button(), Gtk.Button(), Gtk.Button()
        self.pdf_btn.get_style_context().add_class('suggested-action')
        self.pdf_btn.connect('clicked', self.speichern, 'pdf')
        self.dxf_btn.connect('clicked', self.speichern, 'dxf')
        self.neu_btn.connect('clicked', self.neu_klick)
        for b in (self.pdf_btn, self.dxf_btn, self.neu_btn):
            leiste.pack_end(b, False, False, 0)
        self.pack_start(leiste, False, False, 0)

        self.status = Gtk.Label(xalign=0, wrap=True, selectable=True)
        # Häkchen in der zweiten Zeile: oben würde es das Fenster verbreitern
        zeile = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        zeile.set_margin_start(12)
        zeile.set_margin_end(12)
        zeile.set_margin_bottom(8)
        self.buegel_chk.set_valign(Gtk.Align.START)
        zeile.pack_start(self.buegel_chk, False, False, 0)
        zeile.pack_start(self.status, True, True, 0)
        self.pack_start(zeile, False, False, 0)

        self.web = WebKit2.WebView()
        self.web.connect('context-menu', lambda *a: True)
        self.pack_start(self.web, True, True, 0)
        self.aktualisieren()

    def t(self, name):
        return TEXTE[name][0 if self.de else 1]

    def setze_sprache(self, de):
        if de != self.de:
            self.de = de
            self.aktualisieren()
            if self.app.bauteil == 'zeichnung':
                self.app.zeichnung_lesen()     # Zeichnung in der neuen Sprache

    # ── Zeichnen ────────────────────────────────────────────────────
    def zeige(self, params_text):
        """Reiter geöffnet: Zeichnung zeigen, bei geänderten Werten neu bauen."""
        if not params_text:
            return
        params = json.loads(params_text)
        if 'zaehne' not in params:
            params['bauteil'] = 'rolle'
        if ('bauteil' in params) != (self.app.teil == 'rolle'):
            return                       # inzwischen umgeschaltet, die nächste Antwort gilt
        params['sprache'] = 'de' if self.de else 'en'
        self.params = params
        if self.lauf and self.lauf['params'] != params:
            self.abbrechen()
        if self.lauf is None and self.aktueller_stand() is None:
            self.starten()
        self.aktualisieren()

    def fertiger_koerper(self):
        """Ritzel mit denselben Werten aus einer früheren Zeichnung. Sprache und
        Bügel ändern nur die Blätter, nicht diesen Körper."""
        def werte(p):
            return {k: v for k, v in p.items() if k not in ('sprache', 'buegel')}
        for s in self.stand.values():
            if werte(s['params']) == werte(self.params):
                return os.path.join(s['arbeit'], 'output', 'koerper.brep')
        return None

    def starten(self, nur_zeichnen=True):
        if self.lauf or self.params is None or not self.app.lokal_moeglich():
            return
        try:
            proc, arbeit = self.app.freecad_starten(self.params, 'build_zeichnung.py', 'zeichnung-',
                                                     self.fertiger_koerper() if nur_zeichnen else None)
        except (OSError, GLib.Error) as e:
            self.app.meldung(f"{self.t('fehler')}\n{e}", Gtk.MessageType.ERROR)
            return
        self.lauf = {'proc': proc, 'arbeit': arbeit, 'params': self.params, 'teil': self.app.teil,
                     'start': time.monotonic()}
        GLib.timeout_add_seconds(1, self.takt, self.lauf)
        proc.communicate_utf8_async(None, None, self.ausgabe, self.lauf)

    def takt(self, lauf):
        if self.lauf is not lauf:
            return False
        self.status.set_text(self.t('laeuft') % divmod(int(time.monotonic() - lauf['start']), 60))
        return True

    def ausgabe(self, proc, res, lauf):
        try:
            lauf['ausgabe'] = proc.communicate_utf8_finish(res)[1] or ''
        except GLib.Error as e:
            lauf['ausgabe'] = str(e)
        proc.wait_async(None, self.beendet, lauf)

    def beendet(self, proc, res, lauf):
        try:
            proc.wait_finish(res)
        except GLib.Error:
            pass
        if self.lauf is not lauf:        # abgebrochen oder überholt
            shutil.rmtree(lauf['arbeit'], ignore_errors=True)
            return
        self.lauf = None
        ergebnis = step_lokal.lies_zeichnung(lauf['arbeit'])
        if ergebnis and proc.get_if_exited() and proc.get_exit_status() == 0:
            platz = (lauf['teil'], lauf['params']['sprache'])
            alt = self.stand.get(platz)
            if alt:
                shutil.rmtree(alt['arbeit'], ignore_errors=True)
            self.stand[platz] = {**lauf, 'ergebnis': ergebnis}
            self.aktualisieren()
            return
        shutil.rmtree(lauf['arbeit'], ignore_errors=True)
        log = os.path.join(GLib.get_user_cache_dir(), 'ritzel-generator', 'letzte-zeichnung.log')
        with open(log, 'w', encoding='utf-8') as f:
            f.write(lauf['ausgabe'])
        self.aktualisieren()
        self.status.set_text(f"{self.t('fehler')}\n{step_lokal.letzte_zeilen(lauf['ausgabe'], 4)}\n"
                             f"{self.t('protokoll')} {log}")

    def abbrechen(self):
        lauf, self.lauf = self.lauf, None
        if lauf:
            lauf['proc'].force_exit()     # beendet() räumt den Ordner weg

    def neu_klick(self, *_):
        if self.lauf:
            self.abbrechen()
            self.aktualisieren()
            self.status.set_text(self.t('abgebrochen'))
        else:
            self.starten(nur_zeichnen=False)
            self.aktualisieren()

    # ── Anzeige ─────────────────────────────────────────────────────
    def aktueller_stand(self):
        """Nur eine Zeichnung, die zu den jetzigen Werten passt."""
        s = self.stand.get((self.app.teil, 'de' if self.de else 'en'))
        return s if s and s['params'] == self.params else None

    def teil_waehlen(self, wahl):
        name = wahl.get_active_id()
        if name and name != self.app.teil:
            self.app.zeichnung_teil(name)

    def buegel_umschalten(self, chk):
        an = chk.get_active()
        if self.params and an != bool(self.params.get('buegel')):
            self.app.buegel_chk.set_active(an)     # gibt es an die Seite weiter
            self.app.zeichnung_lesen()

    def aktualisieren(self):
        stand = self.aktueller_stand()
        self.zurueck_btn.set_label(self.t('zurueck'))
        self.zurueck_btn.set_tooltip_text(self.t('zurueck_tip'))
        self.teil_label.set_text(self.t('teil'))
        for zeile, name in zip(self.teil_wahl.get_model(), ('gen', 'rolle')):
            zeile[0] = self.app.reiter[name].get_label()
        self.teil_wahl.set_active_id(self.app.teil)
        self.buegel_chk.set_label(self.app.buegel_chk.get_label())
        self.buegel_chk.set_visible(self.app.teil == 'gen')
        if self.params and 'buegel' in self.params:
            self.buegel_chk.set_active(self.params['buegel'])
        self.pdf_btn.set_label(self.t('pdf'))
        self.dxf_btn.set_label(self.t('dxf'))
        self.neu_btn.set_label(self.t('abbrechen' if self.lauf else 'neu'))
        self.neu_btn.set_sensitive(self.app.lokal_moeglich())
        for b in (self.pdf_btn, self.dxf_btn):
            b.set_sensitive(stand is not None)
        for b, name in zip(self.zoom_knoepfe, ('kleiner', 'ganz', 'groesser')):
            b.set_sensitive(stand is not None)
            b.set_tooltip_text(self.t(name))
        for b in self.blatt_box.get_children():
            self.blatt_box.remove(b)
        if stand is None:
            self.gezeigt = None
            self.web.load_html('<body style="background:#8a8a8a"></body>', None)
            if not self.app.lokal_moeglich():
                self.status.set_text(self.t('kein_freecad' if self.app.freecad is None else 'kein_skript'))
            elif self.lauf:
                self.takt(self.lauf)
            else:
                self.status.set_text('')
            return
        blaetter, bericht = stand['ergebnis']['blaetter'], stand['ergebnis']['bericht']
        self.blatt = min(self.blatt, len(blaetter) - 1)
        erster = None
        for i in range(len(blaetter)):
            b = Gtk.RadioButton.new_with_label_from_widget(erster, self.t('blatt') % (i + 1))
            b.set_mode(False)
            erster = erster or b
            b.set_active(i == self.blatt)
            b.connect('toggled', self.blatt_waehlen, i)
            self.blatt_box.pack_start(b, False, False, 0)
        self.blatt_box.show_all()
        zeilen = ['%s: %s' % (bericht['titel'], self.t('fertig') % len(bericht['masse']))]
        for name, liste in (('abweichung', bericht['hinweise']), ('verstoss', bericht['verstoesse'])):
            if liste:
                zeilen.append(self.t(name) + ' ' + '; '.join(liste))
        self.status.set_text('\n'.join(zeilen))
        self.blatt_zeigen()

    def blatt_zeigen(self):
        stand = self.aktueller_stand()
        if stand is None:
            return
        if self.gezeigt is stand:
            self.im_blatt(None, 'zeige(%d)' % self.blatt)
            return
        self.gezeigt = stand
        blaetter = ''.join('<div class="blatt">%s</div>' % b for b in stand['ergebnis']['blaetter'])
        self.web.load_html(HTML % (blaetter, self.blatt), None)

    def blatt_waehlen(self, knopf, i):
        if knopf.get_active():
            self.blatt = i
            self.blatt_zeigen()

    def im_blatt(self, _, befehl):
        """Befehl in der angezeigten Seite ausführen (Zoom, Blattwechsel)."""
        if self.gezeigt:
            self.web.evaluate_javascript(befehl, -1, None, None, None, None)

    def speichern(self, _, endung):
        stand = self.aktueller_stand()
        if stand is None:
            return
        ordner = GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_DOWNLOAD) or os.path.expanduser('~')
        try:
            os.makedirs(ordner, exist_ok=True)
            stamm, ende = os.path.splitext(step_lokal.zeichnungsname(stand['params'], endung))
            ziel, n = os.path.join(ordner, stamm + ende), 1
            while os.path.exists(ziel):
                ziel, n = os.path.join(ordner, f'{stamm} ({n}){ende}'), n + 1
            shutil.copyfile(stand['ergebnis']['dateien'][endung], ziel)
        except OSError as e:
            self.app.meldung(str(e), Gtk.MessageType.ERROR)
            return
        self.app.meldung(self.t('gespeichert') % ziel)

    def aufraeumen(self):
        """Fenster geschlossen: FreeCAD beenden, Arbeitsordner löschen."""
        lauf = self.lauf
        self.abbrechen()
        for s in [lauf, *self.stand.values()]:
            if s:
                shutil.rmtree(s['arbeit'], ignore_errors=True)
        self.stand.clear()
