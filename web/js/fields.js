import { t, i18n } from './i18n.js';
import { radien } from './zahnprofil.js';
import { ringRadien, freigabe } from './speichen.js';
import { ringRadien as rolleRing } from './rolle.js';
// Bauteile, Eingabefelder, Standardwerte und Grenzen kommen aus der
// gemeinsamen Quelle params.json — dieselbe Datei liest auch
// freecad/zahnrad_params.py. esbuild bettet den Inhalt beim Bauen ins
// Bundle ein, der Browser lädt also nichts nach (siehe package.json).
import PARAMS from '../../params.json' with { type: 'json' };

// ── Bauteile ───────────────────────────────────────────────────────────────
// Jedes Bauteil bringt seine eigenen Abschnitte mit. Im Formular steht immer
// nur EINES davon — deshalb dürfen sich Ritzel und Rolle Feldnamen teilen
// (bohrung_d heißt bei beiden dasselbe).
const NACH_ID = Object.fromEntries(PARAMS.bauteile.map(b => [b.id, b]));
export const BAUTEILE = PARAMS.bauteile.map(
  ({ id, i18n, de }) => ({ id, i18n, de }));
export const STANDARD_BAUTEIL = PARAMS.bauteile[0].id;

const teil = (bauteil) => NACH_ID[bauteil] || NACH_ID[STANDARD_BAUTEIL];

// ── Felddefinitionen ───────────────────────────────────────────────────────
// Form je Abschnitt: [fieldset-Id, [ [key, i18n-Schlüssel, Standard, Schritt] ]]

// Alle Felder, ungefiltert. Grundlage für defaults(): auch Felder, die das
// Formular nicht zeigt, brauchen ihren Standardwert — er geht beim Bauen an
// FreeCAD, und der Abgleich JS/Python in tools/golden-test.mjs prüft ihn.
function alleFelder(bauteil) {
  return teil(bauteil).abschnitte.map(
    a => [a.id, a.felder.map(f => [f.key, f.i18n, f.standard, f.schritt])]);
}

// Fürs Formular: Felder mit "nur_freecad" bleiben draußen. Sie ergeben online
// keinen Sinn, weil die Vorschau sie nicht darstellen kann — der Wert wirkt
// erst im CAD. Abschnitte, die dadurch leer werden, fallen ganz weg.
export function sections(bauteil = STANDARD_BAUTEIL) {
  return teil(bauteil).abschnitte
    .map(a => [a.id, a.felder.filter(f => !f.nur_freecad)
                             .map(f => [f.key, f.i18n, f.standard, f.schritt])])
    .filter(([, felder]) => felder.length > 0);
}

export function defaults(bauteil = STANDARD_BAUTEIL) {
  const d = {};
  for (const [, felder] of alleFelder(bauteil))
    for (const [key,, def] of felder) d[key] = def;
  return d;
}

// Zähnegrenzen hat nur das Ritzel; für Bauteile ohne Zähne ist es null.
export function grenzen(bauteil = STANDARD_BAUTEIL) {
  const b = teil(bauteil);
  return b.zaehne_min === undefined
    ? null : { min: b.zaehne_min, max: b.zaehne_max };
}

// Bisherige Namen bleiben gültig: sie meinen das erste Bauteil (Ritzel).
export const SECTIONS = sections();
export const DEFAULTS = defaults();
export const ZAEHNE_MIN = grenzen().min, ZAEHNE_MAX = grenzen().max;

export const inputs = {};

// ── Speichen erst anbieten, wenn Platz dafür ist ───────────────────────────
// Die Schwellen stehen in params.json ("sichtbar_ab" am Abschnitt). Das
// Gegenstück für FreeCAD ist speichen_freigabe() in zahnrad_params.py.
const speichenAbschnitt = (bauteil) =>
  teil(bauteil).abschnitte.find(a => a.sichtbar_ab);

export function speichenFreigabe(bauteil, p) {
  const ab = speichenAbschnitt(bauteil).sichtbar_ab;
  // Mit fester Wandstärke rechnen: hinge die Freigabe am Feld „Wandstärke“,
  // könnte es sich selbst ausblenden und wäre nicht mehr erreichbar.
  const q = ab.wand_mm === undefined ? p : { ...p, speichen_wand: ab.wand_mm };
  const { ri, ra } = bauteil === 'rolle' ? rolleRing(q) : ringRadien(radien(q).rKopf, q, true);
  return freigabe(ri, ra, ab);
}

// Blendet die Speichen-Felder ein oder aus. Die Werte bleiben dabei stehen und
// sind wieder da, sobald der Platz reicht. Die Linux-App liest die Klasse
// `gesperrt` und den Text `.sperrnote` mit (linux/ritzel-generator.py).
export function zeigeSpeichenFelder(bauteil = STANDARD_BAUTEIL) {
  const sec = document.getElementById(speichenAbschnitt(bauteil).id);
  if (!sec) return;
  const f = speichenFreigabe(bauteil, eingaben(bauteil));
  sec.classList.toggle('gesperrt', !f.frei);
  let note = sec.querySelector('.sperrnote');
  if (!note) {
    note = document.createElement('div'); note.className = 'sperrnote';
    sec.append(note);
  }
  // Abrunden: 4,96 mm soll nicht als „5,0 mm (nötig 5,0 mm)“ dastehen.
  const zahl = (v, n) => (Math.floor(v * 10 ** n + 1e-6) / 10 ** n)
    .toLocaleString(i18n.lang, { minimumFractionDigits: n, maximumFractionDigits: n });
  const teile = [`${t('spokes_ring')} ${zahl(f.ring, 1)} mm (${t('spokes_min')} ${zahl(f.ringMin, 1)} mm)`];
  if (f.flaecheMin > 0)
    teile.push(`${t('spokes_area')} ${zahl(f.flaeche, 0)} mm² (${t('spokes_min')} ${zahl(f.flaecheMin, 0)} mm²)`);
  note.textContent = f.frei ? ''
    : `${t('spokes_locked')}: ${teile.join(', ')}. ${t('spokes_more_' + bauteil)}`;
}

// Eingabefeld mit − und + wie ein GTK-Drehfeld (Mint/Cinnamon). Die Pfeile des
// Browsers sind ausgeblendet (siehe style.css); die Knöpfe zählen um `step`,
// halten Grenzen ein und lösen dieselben Ereignisse aus wie eine Eingabe.
function spinFeld(inp) {
  const wrap = document.createElement('div'); wrap.className = 'spin';
  const knopf = (zeichen, richtung, name) => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'spinbtn'; b.textContent = zeichen;
    b.setAttribute('aria-label', name); b.tabIndex = -1;
    b.addEventListener('click', () => {
      const step = parseFloat(inp.step) || 1;
      const stellen = (String(step).split('.')[1] || '').length;
      let v = (parseFloat(inp.value) || 0) + richtung * step;
      if (inp.min !== '') v = Math.max(parseFloat(inp.min), v);
      if (inp.max !== '') v = Math.min(parseFloat(inp.max), v);
      inp.value = String(+v.toFixed(Math.max(stellen, 2)));
      inp.dispatchEvent(new Event('input', { bubbles: true }));
      inp.dispatchEvent(new Event('change', { bubbles: true }));
    });
    return b;
  };
  wrap.append(inp, knopf('−', -1, '−'), knopf('+', 1, '+'));
  return wrap;
}

// Zuletzt eingetragene Werte je Bauteil. Das Formular wird bei jedem Reiter-
// und Sprachwechsel neu gebaut; ohne dieses Gedächtnis stünden danach wieder
// überall die Standardwerte. Hält bis zum Neuladen der Seite.
const gemerkt = {};
let gebautesBauteil = null;

export function buildFormFields(onChange, bauteil = STANDARD_BAUTEIL) {
  const g = grenzen(bauteil);
  if (gebautesBauteil) {
    const werte = gemerkt[gebautesBauteil] = {};
    for (const key in inputs) werte[key] = inputs[key].value;
  }
  gebautesBauteil = bauteil;
  for (const key in inputs) delete inputs[key];

  // Erst die Zeilen ALLER Bauteile wegräumen, nicht nur die des eigenen:
  // Ritzel und Rolle teilen sich Feldnamen (speichen_n, bohrung_d …).
  // Bliebe das versteckte Feld des anderen Bauteils stehen, stünde dieselbe
  // id zweimal im DOM — und getElementById() in params() läse das falsche.
  for (const b of PARAMS.bauteile)
    for (const a of b.abschnitte) {
      const sec = document.getElementById(a.id);
      if (sec) sec.querySelectorAll('.row, .rownote').forEach(r => r.remove());
    }

  for (const [secId, felder] of sections(bauteil)) {
    const sec = document.getElementById(secId);
    // Fehlt das fieldset im HTML, hat diese Seite den Abschnitt nicht —
    // still überspringen statt am fehlenden Element zu scheitern.
    if (!sec) continue;
    for (const [key, labelKey, def, step] of felder) {
      const row = document.createElement('div'); row.className = 'row';
      const lab = document.createElement('label'); lab.textContent = t(labelKey); lab.htmlFor = key;
      // Kurzer Zusatz („0 = …“): passt nicht ins Label, ist aber wichtig — er steht
      // als graue Zeile unter dem Feld (labelKey_tip in i18n.js) und als Tooltip.
      const tip = t(labelKey + '_tip');
      const zusatz = tip !== labelKey + '_tip' ? tip : '';
      if (zusatz) lab.title = zusatz;
      const inp = document.createElement('input');
      inp.type = 'number'; inp.id = key;
      inp.value = gemerkt[bauteil]?.[key] ?? def; inp.step = step;
      if (key === 'zaehne' && g) {
        inp.min = g.min; inp.max = g.max; inp.step = 1;
        // min/max am <input type=number> begrenzen nur die Pfeil-Buttons,
        // nicht die Tastatureingabe. Darum den Wert beim Verlassen/Bestätigen
        // sichtbar auf [MIN..MAX] einrasten (ganzzahlig), damit die harte
        // Grenze für Nutzer klar erkennbar ist.
        inp.addEventListener('change', () => {
          const v = Math.round(parseFloat(inp.value));
          if (Number.isFinite(v))
            inp.value = Math.min(g.max, Math.max(g.min, v));
          onChange();
        });
      }
      if (lab.title) inp.title = lab.title;
      inp.addEventListener('input', onChange);
      row.append(lab, spinFeld(inp)); sec.append(row);
      if (zusatz) {
        const note = document.createElement('div'); note.className = 'rownote';
        note.textContent = zusatz; sec.append(note);
      }
      inputs[key] = inp;
    }
  }
  zeigeSpeichenFelder(bauteil);
}

// Die Werte, wie sie im Formular stehen.
function eingaben(bauteil = STANDARD_BAUTEIL) {
  // Direkt aus dem DOM lesen (nach ID), nicht aus der `inputs`-Map:
  // so liest der Viewer die vom Shell-Bundle gebauten Felder.
  const std = defaults(bauteil);
  const p = {};
  for (const k in std) {
    const el = document.getElementById(k);
    const v = el ? parseFloat(el.value) : NaN;
    p[k] = Number.isFinite(v) ? v : std[k];
  }
  const g = grenzen(bauteil);
  if (g) p.zaehne = Math.min(g.max, Math.max(g.min, Math.round(p.zaehne)));
  return p;
}

// Soll der Riemenschutz-Bügel mit? Das Häkchen gilt für Vorschau UND Download.
export const mitBuegel = () => !!document.getElementById('buegelchk')?.checked;

// Die Werte, mit denen gebaut wird. Sind die Speichen-Felder ausgeblendet,
// zählt ihr Inhalt nicht: das Teil entsteht ohne Speichen.
export function params(bauteil = STANDARD_BAUTEIL) {
  const p = eingaben(bauteil);
  if (!speichenFreigabe(bauteil, p).frei) {
    for (const f of speichenAbschnitt(bauteil).felder) p[f.key] = f.standard;
    p.speichen_n = 0;
  }
  return p;
}
