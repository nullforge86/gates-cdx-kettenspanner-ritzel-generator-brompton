// ── Technische Zeichnung ────────────────────────────────────────────
// Zeigt die fertigen Zeichnungen der Serie (12–19 Zähne und Spannrolle, je
// mit Standardwerten). Gezeichnet werden sie am CAD-Körper von
// tools/zeichnungen_serie.py im Workflow release-serie.yml; pages.yml legt
// sie nach web/zeichnungen/. Lokal fehlt der Ordner, dann steht hier nur ein
// Hinweis. Eigene Werte zeichnet die Linux-App.
import { t, i18n } from './i18n.js';
import { params } from './fields.js';
import { istStandard, SERIE_MIN, SERIE_MAX } from './step.js';

const el = (id) => document.getElementById(id);
const ORDNER = 'zeichnungen/';
const RAND = 14, MIN = 0.25, MAX = 12;

let index = null;            // index.json, null = (noch) nicht geladen
let fehler = false;
let teil = 'ritzel_z14', blatt = 1, zoom = 1;
let abweichend = false;      // Werte im Formular ≠ Standard?
let auftrag = 0;             // nur die Antwort auf die letzte Wahl gilt

// ── Vergrößern und Verschieben ──────────────────────────────────────
const feld = () => el('zfeld'), seite = () => el('zblatt');

function ganz() {
  const v = seite().querySelector('svg').viewBox.baseVal, f = feld();
  return Math.max(50, Math.min(f.clientWidth - 2 * RAND, (f.clientHeight - 2 * RAND) * v.width / v.height));
}
function groesse() {
  if (seite().querySelector('svg') && feld().clientWidth) seite().style.width = ganz() * zoom + 'px';
}
// x, y = Punkt im Fenster, der beim Zoomen stehen bleibt
function zoomen(faktor, x, y) {
  const f = feld(), r = f.getBoundingClientRect();
  if (!seite().querySelector('svg')) return;
  x ??= r.left + f.clientWidth / 2; y ??= r.top + f.clientHeight / 2;
  const a = seite().getBoundingClientRect(), u = (x - a.left) / a.width, v = (y - a.top) / a.height;
  zoom = Math.max(MIN, Math.min(MAX, zoom * faktor));
  groesse();
  const b = seite().getBoundingClientRect();
  f.scrollLeft += b.left + u * b.width - x;
  f.scrollTop += b.top + v * b.height - y;
}
function einpassen() { zoom = 1; groesse(); }

function verdrahteFeld() {
  const f = feld();
  f.addEventListener('wheel', (e) => {
    e.preventDefault();
    if (e.shiftKey) f.scrollLeft += e.deltaY || e.deltaX;
    else if (e.deltaY) zoomen(Math.exp(-Math.max(-120, Math.min(120, e.deltaY)) / 500), e.clientX, e.clientY);
  }, { passive: false });
  // Maus: Blatt ziehen. Mit dem Finger verschiebt der Browser selbst.
  let zug = null;
  const los = () => { zug = null; f.classList.remove('zieht'); };
  f.addEventListener('mousedown', (e) => {
    const r = f.getBoundingClientRect();
    if (e.button > 1 || e.clientX - r.left >= f.clientWidth || e.clientY - r.top >= f.clientHeight) return;  // Scrollbalken
    e.preventDefault();
    zug = [e.clientX + f.scrollLeft, e.clientY + f.scrollTop];
    f.classList.add('zieht');
  });
  addEventListener('mousemove', (e) => {
    if (!zug) return;
    if (!e.buttons) { los(); return; }
    f.scrollLeft = zug[0] - e.clientX;
    f.scrollTop = zug[1] - e.clientY;
  });
  addEventListener('mouseup', los);
  f.addEventListener('dblclick', einpassen);
  // Zwei Finger: vergrößern
  let abstand = 0;
  const spreizung = (e) => Math.hypot(e.touches[0].clientX - e.touches[1].clientX, e.touches[0].clientY - e.touches[1].clientY);
  f.addEventListener('touchstart', (e) => { if (e.touches.length === 2) abstand = spreizung(e); }, { passive: true });
  f.addEventListener('touchmove', (e) => {
    if (e.touches.length !== 2 || !abstand) return;
    e.preventDefault();
    const neu = spreizung(e);
    zoomen(neu / abstand, (e.touches[0].clientX + e.touches[1].clientX) / 2, (e.touches[0].clientY + e.touches[1].clientY) / 2);
    abstand = neu;
  }, { passive: false });
  addEventListener('resize', groesse);
}

// ── Anzeige ─────────────────────────────────────────────────────────
const schluessel = () => `${teil}_${i18n.lang}`;

function setzeStatus() {
  const e = index && index[schluessel()];
  const zeilen = [];
  if (fehler || (index && !e)) zeilen.push(t('drawing_missing'));
  else if (!e) zeilen.push(t('drawing_loading'));
  else {
    zeilen.push(`${e.titel}: ${e.masse} ${t('drawing_dims')} ${t('drawing_standard')}`);
    if (e.hinweise.length) zeilen.push(`${t('drawing_differs')}: ${e.hinweise.join('; ')}`);
  }
  if (abweichend) zeilen.push(t('drawing_own'));
  el('zstatus').textContent = zeilen.join('\n');
}

function setzeKnoepfe() {
  const e = index && index[schluessel()];
  const box = el('zblaetter');
  box.replaceChildren(...Array.from({ length: e ? e.blaetter : 0 }, (_, i) => {
    const b = document.createElement('button');
    b.textContent = `${t('drawing_sheet')} ${i + 1}`;
    b.setAttribute('aria-pressed', String(i + 1 === blatt));
    b.addEventListener('click', () => { blatt = i + 1; zeige(); });
    return b;
  }));
  const art = i18n.lang === 'en' ? 'drawing' : 'zeichnung';
  for (const endung of ['pdf', 'dxf']) {
    const a = el('z' + endung);
    a.hidden = !e;
    a.href = `${ORDNER}${schluessel()}.${endung}`;
    a.download = `${teil === 'rolle' ? 'spannrolle' : 'cdx_' + teil}_${art}.${endung}`;
  }
}

async function zeige() {
  const nr = ++auftrag;
  if (!index) {
    fehler = false;
    setzeStatus();
    try {
      const r = await fetch(ORDNER + 'index.json', { cache: 'no-cache' });
      if (!r.ok) throw new Error(r.status);
      index = await r.json();
    } catch { fehler = true; }
    if (nr !== auftrag) return;
  }
  const e = index && index[schluessel()];
  if (e) blatt = Math.min(blatt, e.blaetter);
  setzeKnoepfe();
  setzeStatus();
  if (!e) { seite().replaceChildren(); return; }
  try {
    const r = await fetch(`${ORDNER}${schluessel()}_${blatt}.svg`);
    if (!r.ok) throw new Error(r.status);
    const text = await r.text();
    if (nr !== auftrag) return;
    // Vergrößerung und Ausschnitt bleiben beim Blattwechsel stehen
    const f = feld(), x = f.scrollLeft, y = f.scrollTop;
    seite().innerHTML = text;      // eigene, selbst erzeugte Datei
    groesse();
    f.scrollLeft = x; f.scrollTop = y;
  } catch {
    if (nr !== auftrag) return;
    seite().replaceChildren();
    el('zstatus').textContent = t('drawing_missing');
  }
}

// ── Für die Shell ───────────────────────────────────────────────────
// Reiter geöffnet: das Teil vorwählen, das gerade im Formular steht.
export function oeffneZeichnung(bauteil) {
  const p = params(bauteil);
  abweichend = !istStandard(p, bauteil);
  teil = bauteil === 'rolle' ? 'rolle'
    : `ritzel_z${Math.max(SERIE_MIN, Math.min(SERIE_MAX, Math.round(p.zaehne)))}`;
  el('zteil').value = teil;
  zeige();
}

// Texte in der aktuellen Sprache; ist der Reiter offen, auch das Blatt.
export function setzeZeichnungstexte() {
  el('zurueck').textContent = `‹ ${t('drawing_back')}`;
  el('zteillbl').textContent = t('drawing_of');
  const wahl = el('zteil');
  wahl.replaceChildren(
    ...Array.from({ length: SERIE_MAX - SERIE_MIN + 1 }, (_, i) => SERIE_MIN + i)
      .map(z => new Option(`${t('tab_gen')}, ${z} ${t('teeth_label')}`, `ritzel_z${z}`)),
    new Option(t('tab_rolle'), 'rolle'));
  wahl.value = teil;
  for (const [id, text] of [['zminus', 'drawing_out'], ['zganz', 'drawing_fit'], ['zplus', 'drawing_in']]) {
    el(id).title = t(text);
    el(id).setAttribute('aria-label', t(text));
  }
  el('zpdf').textContent = t('drawing_pdf');
  el('zdxf').textContent = t('drawing_dxf');
  if (!el('zeichnungview').hidden) zeige();
}

export function initZeichnung(zurueck) {
  verdrahteFeld();
  el('zurueck').addEventListener('click', zurueck);
  addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && !el('zeichnungview').hidden) zurueck();
  });
  el('zteil').addEventListener('change', () => { teil = el('zteil').value; zeige(); });
  el('zminus').addEventListener('click', () => zoomen(1 / 1.25));
  el('zplus').addEventListener('click', () => zoomen(1.25));
  el('zganz').addEventListener('click', einpassen);
}
