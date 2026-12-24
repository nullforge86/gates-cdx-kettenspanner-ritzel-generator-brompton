// speichen.js
// Kontur-Mathematik der Speichen-Durchbrüche — Port von
// freecad/speichen_geometrie.py, Formel für Formel identisch. Änderungen
// bitte IMMER in beiden Dateien, sonst driften Vorschau und CAD-Körper.
// Punkte sind [x, y]; ein Segment ist {typ:'linie'|'bogen', ...}.

export const MIN_RING = 5.0;       // freie Ringbreite [mm], ab der gebaut wird
export const MIN_OEFFNUNG = 3.0;   // kleinste Bogenlänge am Innenring [mm]
export const MIN_ARM = 2.0;        // dünnster zulässiger Arm [mm]
export const MIN_DICKE = 2.0;      // dünnste axiale Armdicke [mm]
export const MIN_VERTIEFUNG = 0.2; // flachere Stufen lohnen nicht [mm]
export const MIN_SPITZE = 1.6;     // schmalste Öffnung an der Nabe bei breitem Fuß [mm]
export const MIN_SPITZE_R = 0.5;   // kleinste Rundung am schmalen Ende [mm]
export const FLACHE_ECKE = 60.0;   // flacher knickt eine Ecke am Kranz: größer runden [Grad]
export const MAX_BOGEN = 2000.0;   // flachere Flanken werden als Gerade gebaut [mm]

const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mul = (a, k) => [a[0] * k, a[1] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
const laenge = a => Math.hypot(a[0], a[1]);
const pol = (r, t) => [r * Math.cos(t), r * Math.sin(t)];
const winkel = a => Math.atan2(a[1], a[0]);

function kreisKreis(c0, r0, c1, r1) {
  const d = laenge(sub(c1, c0));
  if (d < 1e-9 || d > r0 + r1 || d < Math.abs(r0 - r1)) return [];
  const a = (r0 * r0 - r1 * r1 + d * d) / (2 * d);
  const h2 = r0 * r0 - a * a;
  if (h2 < 0) return [];
  const h = Math.sqrt(h2), e = mul(sub(c1, c0), 1 / d);
  const m = add(c0, mul(e, a)), n = [-e[1], e[0]];
  return [add(m, mul(n, h)), sub(m, mul(n, h))];
}

const naechster = (punkte, ziel) => punkte.length
  ? punkte.reduce((b, p) => laenge(sub(p, ziel)) < laenge(sub(b, ziel)) ? p : b)
  : null;

// Bogen p0->p1 auf dem kurzen Weg. a0/a1 gegen den Uhrzeigersinn sortiert
// (für FreeCAD), `ccw` hält die tatsächliche Durchlaufrichtung fest.
function bogen(mitte, radius, p0, p1) {
  const a0 = winkel(sub(p0, mitte));
  let delta = winkel(sub(p1, mitte)) - a0;
  while (delta > Math.PI) delta -= 2 * Math.PI;
  while (delta <= -Math.PI) delta += 2 * Math.PI;
  const ccw = delta > 0;
  return {
    typ: 'bogen', c: mitte, r: radius, p0, p1, ccw,
    a0: ccw ? a0 : a0 + delta, a1: ccw ? a0 + delta : a0,
  };
}
const linie = (p0, p1) => ({ typ: 'linie', p0, p1 });

// ── freier Ring zwischen Nabenkragen und Zahnkranz ────────────────────────
//
// Innen reichen die Öffnungen bis an den Zylinder (Nabe) heran, damit die
// Speichen direkt auf ihm stehen. Nur wenn zwischen ihnen und Bohrung oder
// Lagersitz weniger als die Wandstärke bliebe, rücken sie nach außen.
// volleWand = true rechnet mit der ganzen Wand um den Zylinder; damit prüft
// speichenFreigabe() den Platz.
export const NABEN_ABSTAND = 0.3;  // so dicht steht der Speichenfuß am Zylinder [mm]
export function ringRadien(rKopf, p, volleWand = false) {
  const breite = p.breite, steg = p.steg_w;
  const rFuss = rKopf - p.tiefe;
  const mulden = p.tasche_b > 0 && p.seiten_t > 0 && steg > 0 && steg < breite;
  let grenze = rFuss;
  if (mulden) {
    const rFlach = rKopf - p.seiten_t;
    // Die Mulde wird zur Stirnfläche hin tiefer; erst darunter steht Material
    // über die volle Breite — nur dort darf geschnitten werden.
    const rFace = rFlach - Math.tan(p.mulde_winkel * Math.PI / 180)
      * Math.max(0, breite / 2 - steg / 2);
    grenze = Math.min(rFuss, rFace);
  }
  const wand = p.speichen_wand;          // außen am Kranz, innen um Bohrung/Lagersitz
  let ri = Math.max(p.nabe_d, p.bohrung_d) / 2 + wand;
  if (!volleWand) {
    // Eine Kantenrundung braucht ihren Radius zusätzlich als Platz.
    const abstand = NABEN_ABSTAND + Math.max(p.speichen_kante || 0, 0);
    ri = Math.min(ri, Math.max(p.nabe_d / 2 + abstand,
                               Math.max(p.bohrung_d, p.lager_d) / 2 + wand));
  }
  return { ri, ra: grenze - wand };
}

// Zurückgesetzte Arme: Kranz und Nabe behalten die volle Breite, der Ring
// dazwischen wird auf beiden Stirnseiten gleich tief abgesenkt. Liefert die
// Tiefe je Seite [mm]; 0 heißt: keine Stufe, die Arme bleiben voll breit.
export function vertiefung(breite, dicke) {
  if (!(dicke > 0)) return 0;
  const t = (breite - Math.max(dicke, MIN_DICKE)) / 2;
  return t >= MIN_VERTIEFUNG ? t : 0;
}

// Querschnitt der beiden Stufen in (r, z), je ein geschlossener Umlauf gegen
// den Uhrzeigersinn: oben und unten. Der Grund läuft mit einer Hohlkehle in
// die Wand an Nabe und Kranz — ohne sie stünde dort eine scharfe Kante. Der
// Kehlradius ist die Stufentiefe, höchstens knapp die halbe Ringbreite.
// Jeder Umlauf reicht 1 mm über die Stirnfläche hinaus, damit der Schnitt
// sauber austritt. Segmente wie in rolle.js (Linie, Bogen mit Punkt `pm`).
export function kehlRadius(t, ri, ra) {
  return Math.max(0, Math.min(t, (ra - ri) / 2 - 0.25));
}

function kehle(c, radius, a0, a1) {
  const auf = (a) => [c[0] + radius * Math.cos(a), c[1] + radius * Math.sin(a)];
  return { typ: 'bogen', c, r: radius, a0, a1,
           p0: auf(a0), pm: auf((a0 + a1) / 2), p1: auf(a1) };
}

export function stufenProfil(breite, t, ri, ra) {
  if (!(t > 0) || !(ra > ri)) return [];
  const k = kehlRadius(t, ri, ra), H = Math.PI / 2;
  const rund = k > 0.01;
  const zb = breite / 2 - t, zo = breite / 2 + 1;
  const oben = [linie([ri, zo], [ri, zb + k])];
  if (rund) oben.push(kehle([ri + k, zb + k], k, 2 * H, 3 * H));
  oben.push(linie([ri + k, zb], [ra - k, zb]));
  if (rund) oben.push(kehle([ra - k, zb + k], k, 3 * H, 4 * H));
  oben.push(linie([ra, zb + k], [ra, zo]), linie([ra, zo], [ri, zo]));

  const unten = [linie([ri, -zb - k], [ri, -zo]), linie([ri, -zo], [ra, -zo]),
                 linie([ra, -zo], [ra, -zb - k])];
  if (rund) unten.push(kehle([ra - k, -zb - k], k, 0, H));
  unten.push(linie([ra - k, -zb], [ri + k, -zb]));
  if (rund) unten.push(kehle([ri + k, -zb - k], k, H, 2 * H));
  return [oben, unten];
}

// Ist genug Platz, um Speichen überhaupt anzubieten? `ab` ist der Eintrag
// "sichtbar_ab" aus params.json. Unter MIN_RING baut kontur() nie etwas,
// darum gilt diese Breite immer als Untergrenze.
export function freigabe(ri, ra, ab) {
  const ring = Math.max(0, ra - ri);
  const flaeche = ring > 0 ? Math.PI * (ra * ra - ri * ri) : 0;
  const ringMin = Math.max(ab.ring_mm || 0, MIN_RING);
  const flaecheMin = ab.flaeche_mm2 || 0;
  return { frei: ring >= ringMin && flaeche >= flaecheMin,
           ring, ringMin, flaeche, flaecheMin };
}

export function istSinnvoll(ri, ra, anzahl, armB, minOffen = MIN_OEFFNUNG) {
  const n = Math.round(anzahl);
  if (n < 3 || armB < MIN_ARM) return false;
  if (ra - ri < MIN_RING || ri <= armB / 2) return false;
  const offen = ri * (2 * Math.PI / n - 2 * Math.asin(Math.min(1, armB / (2 * ri))));
  return offen >= minOffen;
}

// ── Arm-Mittellinie: Gerade (Schwung 0) oder Kreisbogen ───────────────────
function arm(alpha, ri, ra, schwung) {
  if (Math.abs(schwung) < 1e-4)
    return ['linie', pol(1, alpha), pol(1, alpha + Math.PI / 2)];
  const [ax, ay] = pol(ri, alpha);
  const [bx, by] = pol((ri + ra) / 2, alpha + schwung * 0.35);
  const [cx, cy] = pol(ra, alpha + schwung);
  const d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by));
  if (Math.abs(d) < 1e-9)
    return ['linie', pol(1, alpha), pol(1, alpha + Math.PI / 2)];
  const q = (x, y) => x * x + y * y;
  const ux = (q(ax, ay) * (by - cy) + q(bx, by) * (cy - ay) + q(cx, cy) * (ay - by)) / d;
  const uy = (q(ax, ay) * (cx - bx) + q(bx, by) * (ax - cx) + q(cx, cy) * (bx - ax)) / d;
  const mitte = [ux, uy];
  return ['bogen', mitte, laenge(sub([ax, ay], mitte))];
}

// seite = +1: Öffnung liegt beim größeren Polarwinkel, -1: davor.
function flanke(a, seite, armB, ri, ra, schwung, alpha) {
  if (a[0] === 'linie') return ['linie', a[1], a[2], seite * armB / 2, seite];
  const [, mitte, r] = a;
  const pM = pol((ri + ra) / 2, alpha + schwung * 0.35);
  let eT = [-pM[1], pM[0]];
  eT = mul(eT, 1 / (laenge(eT) || 1));                  // tangential, +Winkel
  const probe = add(pM, mul(eT, seite * armB / 2));
  const aussen = laenge(sub(probe, mitte)) > r ? 1 : -1;  // Öffnung außerhalb?
  return ['bogen', mitte, r + aussen * armB / 2, aussen];
}

// { mitte, r } des Kreises durch drei Punkte, null wenn sie (fast) auf einer
// Geraden liegen.
function kreisDurch([ax, ay], [bx, by], [cx, cy]) {
  const d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by));
  if (Math.abs(d) < 1e-9) return null;
  const qa = ax * ax + ay * ay, qb = bx * bx + by * by, qc = cx * cx + cy * cy;
  const mitte = [(qa * (by - cy) + qb * (cy - ay) + qc * (ay - by)) / d,
                 (qa * (cx - bx) + qb * (ax - cx) + qc * (bx - ax)) / d];
  const r = laenge(sub([ax, ay], mitte));
  return r <= MAX_BOGEN ? { mitte, r } : null;
}

// Wie flanke(), aber mit eigenem Speichenfuß: der Arm ist an der Nabe fussB
// breit und am Kranz armB, sein Fußpunkt ist um fussW [rad] entgegen dem
// Schwung versetzt, auf halber Höhe steht er bei wMitte. Die Mittellinie geht durch Fuß, Mitte und Kopf; die Flanke
// durch dieselben drei Stellen, je um die halbe örtliche Armbreite senkrecht
// zur Mittellinie versetzt.
function freieFlanke(seite, armB, fussB, fussW, ri, ra, schwung, wMitte, alpha) {
  const mLinie = [pol(ri, alpha - fussW),
                  pol((ri + ra) / 2, alpha + wMitte),
                  pol(ra, alpha + schwung)];
  const kreis = kreisDurch(...mLinie);
  const sehne = sub(mLinie[2], mLinie[0]);
  const breiten = [fussB, (fussB + armB) / 2, armB];
  const punkte = mLinie.map((p, i) => {
    let e = kreis ? sub(p, kreis.mitte) : [-sehne[1], sehne[0]];
    e = mul(e, 1 / (laenge(e) || 1));
    // Normale so drehen, dass sie zum größeren Polarwinkel zeigt
    if (e[1] * p[0] - e[0] * p[1] < 0) e = mul(e, -1);
    return add(p, mul(e, seite * breiten[i] / 2));
  });
  const rand = kreisDurch(...punkte);
  if (!rand) {
    let u = sub(punkte[2], punkte[0]);
    u = mul(u, 1 / (laenge(u) || 1));
    const v = [-u[1], u[0]];
    return ['linie', u, v, dot(punkte[0], v), seite];
  }
  const probe = add(punkte[1], sub(punkte[1], mLinie[1]));   // weiter in die Öffnung
  return ['bogen', rand.mitte, rand.r, laenge(sub(probe, rand.mitte)) > rand.r ? 1 : -1];
}

// Verrundete Ecke zwischen Flanke und Randkreis (Radius rRand um 0).
// randAussen: die Öffnung liegt INNERHALB des Randkreises.
function ecke(fl, rRand, randAussen, rc, referenz) {
  const rZiel = randAussen ? rRand - rc : rRand + rc;
  let x, pF;
  if (fl[0] === 'linie') {
    const [, u, v, d, s] = fl;
    const k = add(mul(u, Math.sqrt(Math.max(rRand * rRand - d * d, 0))), mul(v, d));
    if (rc <= 1e-6) return [k, k, null];
    const dv = d + s * rc, t2 = rZiel * rZiel - dv * dv;
    if (t2 <= 0) return [k, k, null];
    x = add(mul(u, Math.sqrt(t2)), mul(v, dv));
    pF = add(mul(u, dot(x, u)), mul(v, d));             // Lot auf die Flanke
  } else {
    const [, mitte, rF, s] = fl;
    const k = naechster(kreisKreis([0, 0], rRand, mitte, rF), referenz);
    if (!k) return [null, null, null];
    if (rc <= 1e-6) return [k, k, null];
    x = naechster(kreisKreis([0, 0], rZiel, mitte, rF + s * rc), k);
    if (!x) return [k, k, null];
    pF = add(mitte, mul(sub(x, mitte), rF / (laenge(sub(x, mitte)) || 1)));
  }
  return [pF, mul(x, rRand / (laenge(x) || 1)), x];
}

const flankenSegment = (fl, p0, p1) =>
  fl[0] === 'linie' ? linie(p0, p1) : bogen(fl[1], fl[2], p0, p1);

// fussB (Armbreite an der Nabe, 0 = wie armB) und fussGrad (Versatz des
// Fußpunkts) formen den Speichenfuß, siehe konturFuss().
export function kontur(anzahl, armB, ri, ra, rundung, schwungGrad, fussB = 0, fussGrad = 0) {
  const n = Math.round(anzahl);
  const leer = { oeffnungen: [], schwung: 0, rundung: 0, kopf_b: 0, fuss_b: 0, fuss_grad: 0 };
  // Dünner als MIN_ARM wird kein Arm: dann gilt das Mindestmaß.
  if (armB > 0) armB = Math.max(armB, MIN_ARM);
  const freiGeformt = fussB > 0 || Math.abs(fussGrad) > 1e-4 || Math.abs(schwungGrad) > 1e-4;
  // Mit eigenem Fuß darf die Öffnung an der Nabe schmaler sein: sie soll dort
  // ja spitz zulaufen.
  // Zu breite Arme begrenzt konturFuss() selbst.
  if (!istSinnvoll(ri, ra, n, freiGeformt ? Math.min(armB, MIN_ARM) : armB,
                   freiGeformt ? MIN_SPITZE : MIN_OEFFNUNG)) return leer;
  const teilung = 2 * Math.PI / n;
  // Geschwungene Arme immer hier: nur dieser Weg rundet die flache Ecke am
  // Kranz weich aus.
  if (freiGeformt)
    return konturFuss(n, teilung, armB, ri, ra, rundung, schwungGrad, fussB, fussGrad) || leer;
  // Zwei Radien: am Kranz (Speichenkopf) ist die Öffnung breit, dort darf
  // die Rundung größer sein als der Arm breit ist — sonst wirken schmale
  // Arme am Kopf eckig. An der Nabe ist es eng, dort deckelt die Armbreite.
  const ring = ra - ri;
  const grenzeA = Math.max(Math.min(rundung, ring / 3, 0.45 * (ra * teilung - armB)), 0);
  const grenzeI = Math.max(Math.min(rundung, ring / 3, armB), 0);

  for (const anteil of [1, 0.75, 0.5, 0.25, 0]) {
    const schwung = schwungGrad * Math.PI / 180 * anteil;
    // Kopf und Nabe fallen getrennt zurück: passt die Rundung an der engen
    // Nabe nicht, soll der Kopf deswegen nicht eckig werden.
    for (const fA of [1, 0.6, 0.3, 0]) {
      for (const fI of [1, 0.6, 0.3, 0]) {
        const rcA = grenzeA * fA, rcI = grenzeI * fI;
        const oeffnungen = versuch(n, teilung, armB, ri, ra, rcA, rcI, schwung);
        if (oeffnungen.length && plausibel(oeffnungen, ri, ra))
          return { oeffnungen, schwung: schwung * 180 / Math.PI, rundung: rcA,
                   kopf_b: armB, fuss_b: armB, fuss_grad: 0 };
      }
    }
    if (Math.abs(schwungGrad) < 1e-4) break;   // radial: Kaskade bringt nichts
  }
  return leer;
}

// Öffnungen mit eigener Breite am Kopf (armB) und am Fuß (fussB, 0 = wie der
// Kopf). Passt etwas nicht, ändert sich zuerst nur die Biegung in der Mitte,
// dann werden die Breiten kleiner und erst zuletzt Fußversatz und Schwung. So
// springt beim Einstellen einer Breite nicht die ganze Form.
function konturFuss(n, teilung, armB, ri, ra, rundung, schwungGrad, fussB, fussGrad) {
  const ring = ra - ri, rad = Math.PI / 180;
  // Zwischen zwei Füßen bleibt immer eine kleine Öffnung stehen.
  const fussMax = Math.max(2 * ri * Math.sin(teilung / 2) - MIN_SPITZE, MIN_ARM);
  const kopfMax = Math.max(2 * ra * Math.sin(teilung / 2) - MIN_SPITZE, MIN_ARM);
  const kopfW = Math.min(Math.max(armB, MIN_ARM), kopfMax);
  const fussW = Math.min(Math.max(fussB > 0 ? fussB : armB, MIN_ARM), fussMax);
  // Positiv heißt immer: mehr Bogen, egal wohin die Arme schwingen.
  const richtung = schwungGrad < 0 ? -1 : 1;

  // Öffnungen mit Rundungsstufe iA (Kopf) und iI (Fuß), 0 bis 10, oder null.
  // Auch die kleinste Stufe ist nie scharf, wenn eine Rundung gewünscht ist.
  const bau = (kopf, fuss, schwung, versatz, biegung, iA, iI) => {
    const grenzeA = Math.max(Math.min(rundung, 0.48 * ring, 0.5 * (ra * teilung - kopf)), 0);
    const grenzeI = Math.max(Math.min(rundung, ring / 3), 0);
    const kleinsteA = Math.min(grenzeA, MIN_SPITZE_R);
    const kleinsteI = Math.min(grenzeI, MIN_SPITZE_R);
    const rcA = kleinsteA + (grenzeA - kleinsteA) * iA / 10;
    const rcI = kleinsteI + (grenzeI - kleinsteI) * iI / 10;
    // Winkel der Mittellinie auf halber Ringhöhe: 0 = kräftiger Bogen,
    // 1 = gleichmäßig zwischen Fuß und Kopf
    const mitte = schwung * 0.35 * (1 - biegung) + (schwung - versatz) / 2 * biegung;
    const mindest = 0.9 * Math.min(kopf, fuss);
    const flanken = (a, seite) =>
      freieFlanke(seite, kopf, fuss, versatz, ri, ra, schwung, mitte, a);
    const baue = (rA, rB) =>
      versuch(n, teilung, kopf, ri, ra, rA, rcI, schwung, flanken, versatz, rB);
    const oeffnungen = baue(rcA, rcA);
    return oeffnungen.length && plausibel(oeffnungen, ri, ra)
      && armeHeil(oeffnungen, ri, ra, mindest) ? { oeffnungen, rcA, mindest, baue } : null;
  };
  const biegungFuer = (kopf, fuss, schwung, versatz) => {
    for (let b = 0; b < 5; b++)
      if (bau(kopf, fuss, schwung, versatz, b / 4, 0, 0)) return b / 4;
    return null;
  };

  // Breiten von voll bis zum Minimum, die kleinste Änderung zuerst
  const stufen = [];
  if (fussB > 0) {
    for (let summe = 0; summe <= 20; summe++)
      for (let i = 0; i <= 10; i++)
        if (summe - i >= 0 && summe - i <= 10) stufen.push([i, summe - i]);
  } else for (let i = 0; i <= 10; i++) stufen.push([i, i]);

  for (let sI = 20; sI >= 0; sI--) {
    const schwung = schwungGrad * rad * sI / 20;
    for (let vI = 4; vI >= 0; vI--) {
      const versatz = fussGrad * rad * richtung * vI / 4;
      // Geht es mit den schmalsten Armen nicht, geht es gar nicht.
      if (biegungFuer(MIN_ARM, MIN_ARM, schwung, versatz) !== null) {
        for (const [iK, iF] of stufen) {
          const kopf = kopfW - (kopfW - MIN_ARM) * iK / 10;
          const fuss = fussW - (fussW - MIN_ARM) * iF / 10;
          const biegung = biegungFuer(kopf, fuss, schwung, versatz);
          if (biegung === null) continue;
          // Beide Enden so rund wie möglich, das Kopfende zuerst.
          for (let iA = 10; iA >= 0; iA--) {
            for (let iI = 10; iI >= 0; iI--) {
              const f = bau(kopf, fuss, schwung, versatz, biegung, iA, iI);
              if (f) return {
                oeffnungen: flacheEckeRunden(f.oeffnungen, f.rcA, f.mindest, ri, ra, f.baue),
                schwung: schwung / rad, rundung: f.rcA,
                kopf_b: kopf, fuss_b: fuss, fuss_grad: versatz / rad * richtung };
            }
          }
        }
      }
      if (Math.abs(fussGrad) < 1e-4) break;
    }
    if (Math.abs(schwungGrad) < 1e-4) break;
  }
  return null;
}

// Schwingt der Arm, ist eine der beiden Ecken am Kranz flach. Mit demselben
// Radius wie die enge Ecke bleibt dort nur ein kurzer Bogen, der wie eine Kante
// aussieht. Sie bekommt darum den größten Radius, der passt.
// bau(radiusA, radiusB) baut die Öffnungen neu.
function flacheEckeRunden(oeffnungen, rcA, mindest, ri, ra, bau) {
  if (rcA <= 1e-6) return oeffnungen;        // Rundung 0: scharfe Ecken gewollt
  // Reihenfolge der Segmente: Flanke A, Ecke A, Kranz, Ecke B, Flanke B ...
  const eckeA = oeffnungen[0][1], eckeB = oeffnungen[0][3];
  const winkelA = eckeA.a1 - eckeA.a0, winkelB = eckeB.a1 - eckeB.a0;
  if (Math.min(winkelA, winkelB) > FLACHE_ECKE * Math.PI / 180) return oeffnungen;
  for (let i = 40; i > 4; i--) {
    const gross = rcA * i / 4;               // 10-fach abwärts bis 1,25-fach
    const neu = winkelA < winkelB ? bau(gross, rcA) : bau(rcA, gross);
    if (neu.length && plausibel(neu, ri, ra) && armeHeil(neu, ri, ra, mindest)) return neu;
  }
  return oeffnungen;
}

// Läuft der Randbogen p0->p1 gegen den Uhrzeigersinn und bleibt in einer
// Teilung? Sonst haben sich die beiden Eckrundungen überholt.
function vorwaerts(p0, p1, teilung) {
  const zwei = 2 * Math.PI;
  const d = (((winkel(p1) - winkel(p0)) % zwei) + zwei) % zwei;
  return d > 1e-6 && d < teilung;
}

// `flanken(alpha, seite)` liefert die Flanken eines eigenen Speichenfußes,
// dessen Fußpunkt um `versatz` verschoben ist. rcA gilt für beide Ecken am
// Kranz, außer rcB gibt der zweiten (Flanke B) einen eigenen Radius.
function versuch(n, teilung, armB, ri, ra, rcA, rcI, schwung, flanken = null, versatz = 0, rcB = rcA) {
  const oeffnungen = [];
  for (let k = 0; k < n; k++) {
    const a0 = teilung * k, a1 = a0 + teilung;
    const fa = flanken ? flanken(a0, +1) : flanke(arm(a0, ri, ra, schwung), +1, armB, ri, ra, schwung, a0);
    const fb = flanken ? flanken(a1, -1) : flanke(arm(a1, ri, ra, schwung), -1, armB, ri, ra, schwung, a1);
    const ecken = [
      ecke(fa, ra, true,  rcA, pol(ra, a0 + schwung)),
      ecke(fb, ra, true,  rcB, pol(ra, a1 + schwung)),
      ecke(fb, ri, false, rcI, pol(ri, a1 - versatz)),
      ecke(fa, ri, false, rcI, pol(ri, a0 - versatz)),
    ];
    if (ecken.some(e => e[0] === null)) return [];
    const [[aOutF, aOutR, aOutM], [bOutF, bOutR, bOutM],
           [bInF, bInR, bInM], [aInF, aInR, aInM]] = ecken;
    if (!vorwaerts(aOutR, bOutR, teilung) || !vorwaerts(aInR, bInR, teilung)) return [];
    // Geht eine Rundung nicht, liefert ecke() eine scharfe Ecke. Hier zählt das
    // nicht als Lösung, ein kleinerer Radius muss her.
    if (flanken && [rcA, rcB, rcI, rcI].some((rc, i) => rc > 1e-6 && !ecken[i][2])) return [];
    // Eigener Fuß: die Rundungen einer Flanke dürfen sich nicht überholen.
    if (flanken && !(laenge(aInF) < laenge(aOutF) - 0.01
                     && laenge(bInF) < laenge(bOutF) - 0.01)) return [];

    const seg = [flankenSegment(fa, aInF, aOutF)];      // Flanke A nach außen
    if (aOutM) seg.push(bogen(aOutM, rcA, aOutF, aOutR));
    seg.push(bogen([0, 0], ra, aOutR, bOutR));
    if (bOutM) seg.push(bogen(bOutM, rcB, bOutR, bOutF));
    seg.push(flankenSegment(fb, bOutF, bInF));          // Flanke B nach innen
    if (bInM) seg.push(bogen(bInM, rcI, bInF, bInR));
    seg.push(bogen([0, 0], ri, bInR, aInR));
    if (aInM) seg.push(bogen(aInM, rcI, aInR, aInF));
    // Eigener Fuß: läuft eine Eckrundung rückwärts, kreuzt sich die Kontur.
    if (flanken && seg.some(q => q.typ === 'bogen' && !q.ccw
                              && [aOutM, bOutM, aInM, bInM].includes(q.c))) return [];
    oeffnungen.push(seg);
  }
  return oeffnungen;
}

// Stützpunkte einer Öffnung, gleich viele auf jedem Segment.
function punkteAuf(oef, jeSegment = 8) {
  const pts = [];
  for (const seg of oef)
    for (let i = 0; i < jeSegment; i++) {
      const t = i / jeSegment;
      if (seg.typ === 'linie') pts.push(add(seg.p0, mul(sub(seg.p1, seg.p0), t)));
      else {
        const a0 = seg.ccw ? seg.a0 : seg.a1, a1 = seg.ccw ? seg.a1 : seg.a0;
        pts.push(add(seg.c, pol(seg.r, a0 + (a1 - a0) * t)));
      }
    }
  return pts;
}

// Bleibt zwischen zwei Öffnungen überall ein Arm von `mindest` stehen, und
// bleiben auch die Bögen im Ring? Alle Öffnungen sind gleich, darum genügen
// die ersten beiden.
function armeHeil(oeffnungen, ri, ra, mindest) {
  const p0 = punkteAuf(oeffnungen[0]), p1 = punkteAuf(oeffnungen[1]);
  if (p0.some(p => laenge(p) < ri - 0.02 || laenge(p) > ra + 0.02)) return false;
  return p0.every(a => p1.every(b => laenge(sub(a, b)) >= mindest));
}

export function flaeche(oeffnungen, punkteJeBogen = 24) {
  let gesamt = 0;
  for (const oef of oeffnungen) {
    const pts = [];
    for (const seg of oef) {
      if (seg.typ === 'linie') { pts.push(seg.p0); continue; }
      const a0 = seg.ccw ? seg.a0 : seg.a1, a1 = seg.ccw ? seg.a1 : seg.a0;
      for (let i = 0; i < punkteJeBogen; i++)
        pts.push(add(seg.c, pol(seg.r, a0 + (a1 - a0) * i / punkteJeBogen)));
    }
    let s = 0;
    for (let i = 0; i < pts.length; i++) {
      const p = pts[i], q = pts[(i + 1) % pts.length];
      s += p[0] * q[1] - q[0] * p[1];
    }
    gesamt += Math.abs(s) / 2;
  }
  return gesamt;
}

function plausibel(oeffnungen, ri, ra) {
  const ring = Math.PI * (ra * ra - ri * ri);
  const gesamt = flaeche(oeffnungen);
  if (gesamt < 1 || gesamt > 0.95 * ring) return false;
  for (const oef of oeffnungen) {
    if (flaeche([oef]) < 1) return false;
    for (let i = 0; i < oef.length; i++) {
      const seg = oef[i], folge = oef[(i + 1) % oef.length];
      if (laenge(sub(seg.p1, folge.p0)) > 0.02) return false;
      for (const p of [seg.p0, seg.p1]) {
        const r = laenge(p);
        if (r < ri - 0.02 || r > ra + 0.02) return false;
      }
    }
  }
  return true;
}
