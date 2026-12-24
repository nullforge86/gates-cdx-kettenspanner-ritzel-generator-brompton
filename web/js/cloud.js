// ── Bau auf GitHub mit eigenen Werten ───────────────────────────────
// Der Vermittler (worker/, Adresse STEP_API) startet build-ritzel.yml mit den
// Werten aus dem Formular. Genutzt vom STEP-Knopf (step.js) und von der
// Technischen Zeichnung (zeichnung.js).
import { STEP_API } from './config.js';

const sleep = (ms) => new Promise(r => setTimeout(r, ms));

// Startet einen Bau und wartet auf ihn (höchstens ~10 Min). art: 'step' oder
// 'zeichnung'. beiStart() läuft, sobald GitHub den Auftrag angenommen hat.
// Liefert die Adresse der fertigen ZIP.
export async function cloudBau(params, art, name, beiStart) {
  const res = await fetch(`${STEP_API}/build`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ params, art }),
  });
  if (!res.ok) throw new Error(`build ${res.status}`);
  const { id } = await res.json();
  if (!id) throw new Error('keine ID');
  beiStart();
  const bisEnde = Date.now() + 10 * 60 * 1000;
  while (Date.now() < bisEnde) {
    await sleep(6000);
    let info;
    try {
      const s = await fetch(`${STEP_API}/status?id=${encodeURIComponent(id)}`);
      if (!s.ok) continue;
      info = await s.json();
    } catch { continue; }          // kurzer Netzausfall: weiter fragen
    if (!info.done) continue;
    if (info.conclusion !== 'success') throw new Error(`build ${info.conclusion}`);
    return `${STEP_API}/result?id=${encodeURIComponent(id)}&name=${name}`;
  }
  throw new Error('timeout');
}

// Packt eine ZIP im Browser aus: Map Dateiname → Blob. Liest das
// Inhaltsverzeichnis am Ende, dort stehen die Größen immer.
export async function entpacke(puffer) {
  const v = new DataView(puffer), text = new TextDecoder();
  let e = puffer.byteLength - 22;
  while (e >= 0 && v.getUint32(e, true) !== 0x06054b50) e--;
  if (e < 0) throw new Error('keine ZIP');
  const dateien = new Map();
  let p = v.getUint32(e + 16, true);
  for (let n = v.getUint16(e + 10, true); n > 0; n--) {
    const art = v.getUint16(p + 10, true), groesse = v.getUint32(p + 20, true);
    const nl = v.getUint16(p + 28, true), lokal = v.getUint32(p + 42, true);
    const name = text.decode(new Uint8Array(puffer, p + 46, nl));
    const start = lokal + 30 + v.getUint16(lokal + 26, true) + v.getUint16(lokal + 28, true);
    const roh = new Blob([new Uint8Array(puffer, start, groesse)]);
    dateien.set(name, art === 0 ? roh
      : await new Response(roh.stream().pipeThrough(new DecompressionStream('deflate-raw'))).blob());
    p += 46 + nl + v.getUint16(p + 30, true) + v.getUint16(p + 32, true);
  }
  return dateien;
}
