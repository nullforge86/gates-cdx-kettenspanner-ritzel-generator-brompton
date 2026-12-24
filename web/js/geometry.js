import * as THREE from 'three';
import { mergeVertices, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { csgOp, alsGeometrie, ADDITION, SUBTRACTION } from './csg.js';
import { ringRadien, kontur, vertiefung, stufenProfil } from './speichen.js';
import { radien, konturPunkte } from './zahnprofil.js';
import { radien as rolleRadien, ringRadien as rolleRing,
         profil as rolleProfilSegmente, maengel } from './rolle.js';

const dir2 = t => new THREE.Vector2(Math.cos(t), Math.sin(t));

// Zahnprofil. Die Kontur-Mathematik steht in zahnprofil.js — dieselben
// Formeln liegen in freecad/zahnprofil.py, `npm test` haelt beide gleich.
export function zahnShape(p) {
  const { rKopf } = radien(p);
  const shape = new THREE.Shape(
    konturPunkte(p).map(([x, y]) => new THREE.Vector2(x, y)));
  if (p.bohrung_d > 0) {
    const hole = new THREE.Path();
    hole.absarc(0, 0, p.bohrung_d / 2, 0, Math.PI * 2, true);
    shape.holes.push(hole);
  }
  return { shape, rKopf };
}

// Schmutzabweiser-Mulde: Trapez-Prisma je Zahnlücke und Seite —
// Geometrie wie _add_schmutztaschen im Generator (r_flach/r_tief, Steg bleibt)
export function muldenGeometrie(p, rKopf) {
  if (p.tasche_b <= 0 || p.seiten_t <= 0) return null;
  const w2 = p.steg_w / 2;
  if (w2 >= p.breite / 2) return null;
  const b2 = p.breite / 2 + 1;         // wie im Generator: sicher durch die Stirnfläche
  const rOut = rKopf + 2;
  // Drehpunkt an der Steg-Kante: seiten_t = Tiefe am Steg,
  // der Winkel macht die Mulde nach außen (Stirnseite) tiefer
  const rFlach = Math.min(rKopf - p.seiten_t, rOut - 0.2);
  const rTief  = Math.max(
    rFlach - Math.tan(p.mulde_winkel * Math.PI / 180) * (b2 - w2), 0.5);

  const teile = [];
  for (const seite of [1, -1]) {
    // Profil in (radial, axial): Boden schräg von (rFlach, Steg) zu (rTief, Stirn).
    // Für die Unterseite Punktreihenfolge umdrehen, damit die Windung
    // gegen den Uhrzeigersinn bleibt (sonst umgestülptes CSG-Volumen).
    const punkte = [
      new THREE.Vector2(rFlach, seite * w2),
      new THREE.Vector2(rOut,   seite * w2),
      new THREE.Vector2(rOut,   seite * b2),
      new THREE.Vector2(rTief,  seite * b2),
    ];
    if (seite < 0) punkte.reverse();
    const prof = new THREE.Shape(punkte);
    // Mulden-Rundung (mulde_r): runder Bevel am Schneidkörper ->
    // die Muldenkanten im Teil werden entsprechend verrundet
    const mr = Math.max(0, Math.min(p.mulde_r, p.tasche_b / 2 - 0.05));
    const tiefe_b = mr > 0.01 ? p.tasche_b - 2 * mr : p.tasche_b;
    const prisma = new THREE.ExtrudeGeometry(prof, mr > 0.01 ? {
      depth: tiefe_b, bevelEnabled: true, bevelSegments: 6,
      bevelSize: mr, bevelThickness: mr, bevelOffset: -mr,
    } : { depth: tiefe_b, bevelEnabled: false });
    prisma.translate(0, 0, -tiefe_b / 2);
    for (let i = 0; i < p.zaehne; i++) {
      const a = 2 * Math.PI * (i + 0.5) / p.zaehne;   // Zahnlücke, nicht Zahn!
      const geo = prisma.clone();
      // lokal: X=radial, Y=Weltachse Z, Z=tangential
      const m = new THREE.Matrix4().makeBasis(
        new THREE.Vector3(Math.cos(a), Math.sin(a), 0),
        new THREE.Vector3(0, 0, 1),
        new THREE.Vector3(Math.sin(a), -Math.cos(a), 0));
      geo.applyMatrix4(m);
      teile.push(geo);
    }
    prisma.dispose();
  }
  return teile;      // Liste: csgOp vereinigt sie selbst
}

// Zurückgesetzte Arme: je Stirnseite ein Drehkörper zwischen Nabenwand und
// Kranzwand. Der Querschnitt kommt aus speichen.js — mit Hohlkehle am Grund,
// damit die Stufe weich in Nabe und Kranz läuft. Ritzel und Rolle teilen ihn.
function stufenKoerper(breite, dicke, ri, ra) {
  const teile = [];
  const t = vertiefung(breite, dicke);
  for (const umlauf of stufenProfil(breite, t, ri, ra)) {
    const ecken = [];
    for (const seg of umlauf) {
      if (seg.typ === 'linie') { ecken.push(seg.p0); continue; }
      const n = 10;                      // Punkte je Viertelkreis
      for (let i = 0; i < n; i++) {
        const a = seg.a0 + (seg.a1 - seg.a0) * (i / n);
        ecken.push([seg.c[0] + seg.r * Math.cos(a), seg.c[1] + seg.r * Math.sin(a)]);
      }
    }
    const prof = ecken.map(([r, z]) => new THREE.Vector2(r, z));
    prof.push(prof[0].clone());          // Umlauf schließen
    const geo = new THREE.LatheGeometry(prof, 96);
    geo.rotateX(Math.PI / 2);            // Lathe dreht um Y → auf die Z-Achse
    teile.push(geo);
  }
  return teile;
}

const konturVon = (p, ri, ra) =>
  kontur(p.speichen_n, p.speichen_b, ri, ra, p.speichen_r, p.speichen_schwung || 0,
         p.speichen_fuss_b, p.speichen_fuss_w);

// Speichen-Werte, die im Ring keinen Platz haben und darum kleiner gebaut
// werden: [[Feldname, gebauter Wert], ...]. Leer heißt: alles wie eingestellt.
export function speichenBegrenzt(p, rKopf, rolle) {
  if (!(p.speichen_n >= 3) || !(p.speichen_b > 0)) return [];
  const { ri, ra } = rolle ? rolleRing(p) : ringRadien(rKopf, p);
  const k = konturVon(p, ri, ra);
  if (!k.oeffnungen.length) return [];
  const paare = [['speichen_b', k.kopf_b], ['speichen_schwung', k.schwung],
                 ['speichen_fuss_w', k.fuss_grad]];
  if (p.speichen_fuss_b > 0) paare.splice(1, 0, ['speichen_fuss_b', k.fuss_b]);
  return paare.filter(([key, ist]) => Math.abs(ist - (p[key] || 0)) > 0.05);
}

// Speichen-Durchbrüche — Kontur aus speichen.js, identisch zum Generator
// (_add_speichen). Ein Schneidkörper über die volle Breite je Öffnung.
export function speichenGeometrie(p, rKopf) {
  if (!(p.speichen_n >= 3) || !(p.speichen_b > 0)) return null;
  const { ri, ra } = ringRadien(rKopf, p);
  const { oeffnungen } = konturVon(p, ri, ra);
  if (!oeffnungen.length) return null;
  const teile = speichenPrismen(oeffnungen, p.breite + 2);
  teile.push(...stufenKoerper(p.breite, p.speichen_dicke, ri, ra));
  return teile;
}

// Dieselben Durchbrüche für die Spannrolle: andere Radien, sonst nichts —
// auch Schwung und zurückgesetzte Arme laufen über dieselben Formeln.
export function rolleSpeichen(p) {
  if (!(p.speichen_n >= 3) || !(p.speichen_b > 0)) return null;
  const { ri, ra } = rolleRing(p);
  const { oeffnungen } = konturVon(p, ri, ra);
  if (!oeffnungen.length) return null;
  const teile = speichenPrismen(oeffnungen, p.rolle_b + 2);
  teile.push(...stufenKoerper(p.rolle_b, p.speichen_dicke, ri, ra));
  return teile;
}

// `speichen_kante` bleibt hier bewusst aussen vor: die Vorschau zeigt die
// Öffnungskanten scharf, gebaut werden sie gerundet.
//
// Drei Anläufe, die Rundung hier zu schneiden, haben je einen eigenen Fehler
// produziert (Miter-Zacken beim Versetzen der Kontur nach aussen; ein
// Aufhänger, weil der Viertelkreis tangential auf der Stirnfläche lag; Knicke,
// weil kontur() die Eckenrundung der aufgeweiteten Fassung deckelt). Der
// Radius im STEP kommt ohnehin aus FreeCAD — dort ist es ein echter
// OCC-Fillet auf den Kanten, keine CSG.

// Umriss einer Öffnung als Punktliste. Die Teilung richtet sich nach der
// Bogenlänge: zwischen zwei großen Eckrundungen bleibt manchmal nur ein
// Bogenrest von wenigen hundertstel Millimetern. Fest in 48 Stücke zerlegt,
// ergäbe er Dreiecke ohne Fläche — dann ist der Schneidkörper nicht mehr
// geschlossen, und manifold bricht ab.
const PUNKT_ABSTAND = 0.05;   // mm, dichter sitzen Punkte auf einem Bogen nie
function umriss(oef) {
  const pts = [];
  const dazu = (x, y) => {
    const v = pts[pts.length - 1];
    if (!v || Math.hypot(v.x - x, v.y - y) > PUNKT_ABSTAND / 5) pts.push(new THREE.Vector2(x, y));
  };
  for (const seg of oef) {
    dazu(...seg.p0);
    if (seg.typ === 'linie') continue;
    // a0/a1 sind gegen den Uhrzeigersinn sortiert; `ccw` sagt, wie der
    // Umlauf tatsächlich läuft — sonst zieht die Kurve die falsche Seite.
    const von = seg.ccw ? seg.a0 : seg.a1, bis = seg.ccw ? seg.a1 : seg.a0;
    const n = Math.max(1, Math.min(48, Math.floor(seg.r * Math.abs(bis - von) / PUNKT_ABSTAND)));
    for (let i = 1; i < n; i++) {
      const a = von + (bis - von) * i / n;
      dazu(seg.c[0] + seg.r * Math.cos(a), seg.c[1] + seg.r * Math.sin(a));
    }
  }
  // Schließt der letzte Punkt fast auf dem ersten, entfällt er.
  if (pts.length > 1 && pts[0].distanceTo(pts[pts.length - 1]) <= PUNKT_ABSTAND / 5) pts.pop();
  return pts;
}

// Ein Schneidkörper je Öffnung, über die volle Breite (tiefe).
function speichenPrismen(oeffnungen, tiefe) {
  const teile = [];
  for (const oef of oeffnungen) {
    const shape = new THREE.Shape(umriss(oef));
    const geo = new THREE.ExtrudeGeometry(shape, {
      depth: tiefe, bevelEnabled: false });
    geo.translate(0, 0, -tiefe / 2);
    teile.push(geo);
  }
  return teile;      // Liste: csgOp vereinigt sie selbst
}

// Normalen nach dem letzten Schnitt neu berechnen.
//
// three-bvh-csg erbt die Normalen der Ausgangskoerper und interpoliert sie auf
// die neuen Schnittdreiecke. An Ecken kommt dabei Unsinn heraus: gemessen am
// Ritzel (z=18, 5 Speichen) tragen 576 von 41.631 Dreiecken eine Normale, die
// bis zu 89 Grad von ihrer eigenen Flaeche abweicht. Solche Dreiecke werden
// falsch beleuchtet und erscheinen als dunkle Kerben an den Kanten.
//
// toCreasedNormals glaettet nur ueber Kanten unterhalb des Knickwinkels:
// Bohrung und Rundungen bleiben glatt, echte Kanten bleiben scharf.
// 20 Grad. Geglaettet werden nur Flaechen, die ohnehin fast in einer Ebene
// liegen: die Segmente der Bohrung stehen 5,6 Grad zueinander, die einer
// Rundung 3,75 Grad — die werden glatt. Alles darueber bleibt getrennt.
//
// Mit 60 Grad wurden Normalen ueber echte Kanten hinweg verrechnet. Dabei
// kippen einzelne Dreiecke an den Kanten ins Dunkle, und das sieht wie
// dreieckige Kerben im Koerper aus.
const KNICKWINKEL = Math.PI / 9;        // 20 Grad

function normalenRichten(geometrie) {
  // Erst zusammenschweissen: die CSG liefert lose Dreiecke, benachbarte
  // Flaechen teilen sich keinen Eckpunkt. Ohne das findet die Glaettung
  // keine Nachbarn und laesst alles facettiert.
  // Das Ergebnis von csgOp ist schon verschweisst und indiziert — dann
  // entfaellt das teure mergeVertices.
  const welded = geometrie.index ? geometrie : mergeVertices(geometrie, 1e-4);
  return toCreasedNormals(welded, KNICKWINKEL);
}

export function buildMeshes(p, mat) {
  const g = new THREE.Group();
  const { shape, rKopf } = zahnShape(p);

  // Grundkörper — Zahn-Rundung (zahn_r) als runder Bevel an beiden
  // Stirnflächen-Kanten, wie die ZahnVerrundung im Generator
  const zr = Math.max(0, Math.min(p.zahn_r, p.breite / 2 - 0.05));
  let gear;
  if (zr > 0.01) {
    gear = new THREE.ExtrudeGeometry(shape, {
      depth: p.breite - 2 * zr, curveSegments: 24,
      bevelEnabled: true, bevelSegments: 6,
      bevelSize: zr, bevelThickness: zr, bevelOffset: -zr,
    });
    gear.translate(0, 0, -(p.breite - 2 * zr) / 2);
  } else {
    gear = new THREE.ExtrudeGeometry(shape, { depth: p.breite, bevelEnabled: false, curveSegments: 24 });
    gear.translate(0, 0, -p.breite / 2);
  }

  // Mulden per CSG abziehen — wie die Pocket-Schleife im Generator
  const mulden = muldenGeometrie(p, rKopf);
  if (mulden) gear = csgOp(gear, mulden, SUBTRACTION);

  // Riemenführung: z-Eck (Ecken auf den Zähnen), Loch = Nabe.
  // Breite 0 = keine Führung, Ø 0 = automatisch (Zahnkranz minus 1,1 mm).
  if (p.fuehrung_w > 0) {
    const rG = p.fuehrung_d > 0 ? p.fuehrung_d / 2 : rKopf - 1.1;
    const poly = [];
    for (let i = 0; i < p.zaehne; i++)
      poly.push(dir2(2 * Math.PI * i / p.zaehne).multiplyScalar(rG));
    const fs = new THREE.Shape(poly);
    const inner = Math.max(p.nabe_d, p.bohrung_d) / 2;
    if (inner > 0) {
      const hole = new THREE.Path();
      hole.absarc(0, 0, inner, 0, Math.PI * 2, true);
      fs.holes.push(hole);
    }
    const fg = new THREE.ExtrudeGeometry(fs, { depth: p.fuehrung_w, bevelEnabled: false, curveSegments: 24 });
    fg.translate(0, 0, -p.fuehrung_w / 2);
    gear = csgOp(gear, fg, ADDITION);
  }

  // Nabe mit Bohrung + Lagersitz-Senkungen: Drehteil (Lathe).
  // Jede Ecke doppelt einfügen: sonst mittelt Three.js die Normalen
  // über die Kante und der Zylinder wirkt abgerundet statt scharfkantig.
  if (p.nabe_d > 0 && p.nabe_l > 0) {
    const R = p.nabe_d / 2, rB = Math.max(p.bohrung_d / 2, 0.1);
    const rS_ = Math.max(p.lager_d / 2, rB), t = Math.min(p.lager_t, p.nabe_l / 2), L = p.nabe_l / 2;
    // Reihenfolge ist bewusst SO herum: andersherum zeigt die Hülle nach
    // innen (negatives Volumen) und das STL ist umgestülpt.
    const ecken = [
      [rS_, L - t], [rB, L - t], [rB, -L + t], [rS_, -L + t],
      [rS_, -L], [R, -L], [R, L], [rS_, L],
    ];
    const prof = [];
    for (let i = 0; i < ecken.length; i++) {
      const [r1, z1] = ecken[i], [r2, z2] = ecken[(i + 1) % ecken.length];
      prof.push(new THREE.Vector2(r1, z1), new THREE.Vector2(r2, z2));
    }
    const lathe = new THREE.LatheGeometry(prof, 64);
    lathe.rotateX(Math.PI / 2);   // Lathe dreht um Y → auf Z-Achse kippen
    gear = csgOp(gear, lathe, ADDITION);
  }

  // Speichen zuletzt schneiden — nach Führungsring und Nabe. Andersherum
  // legt der Führungsring (geschlossene Scheibe bis zur Nabe) eine dünne
  // Haut über jede Öffnung, die beim flachen Druck in der Luft hinge.
  const speichen = speichenGeometrie(p, rKopf);
  if (speichen) gear = csgOp(gear, speichen, SUBTRACTION);

  // Ein einziger wasserdichter Körper — sauber für STL/Slicer
  const koerper = new THREE.Mesh(normalenRichten(alsGeometrie(gear)), mat);
  koerper.castShadow = true;
  // KEIN receiveShadow: das Teil schattiert sich sonst selbst, und bei einer
  // Schattenkarte mit rund 0,07 mm je Texel entstehen daraus Streifen quer
  // ueber Zahnflanken und Oeffnungswaende (Shadow Acne). Die frueher damit
  // gewonnene Tiefe in den Mulden ist den Preis nicht wert. Der Schatten auf
  // dem Boden bleibt -- der kommt von castShadow.
  koerper.receiveShadow = false;
  g.add(koerper);
  return { g, rKopf };
}

// ── Spannrolle ─────────────────────────────────────────────────────────────
// Ein Drehteil: rolle.js liefert den Querschnitt als Linien und Kreisbögen —
// dieselben Segmente, aus denen FreeCAD den CAD-Körper dreht. Hier werden die
// Bögen in Punkte zerlegt, weil LatheGeometry nur Punkte kennt; im STEP
// bleiben es echte Radien.
const BOGEN_PUNKTE = 6;

export function rolleProfil(p) {
  const pts = [];
  for (const seg of rolleProfilSegmente(p)) {
    if (seg.typ === 'linie') { pts.push(seg.p0, seg.p1); continue; }
    for (let i = 0; i <= BOGEN_PUNKTE; i++) {
      const a = seg.a0 + (seg.a1 - seg.a0) * (i / BOGEN_PUNKTE);
      pts.push([seg.c[0] + seg.r * Math.cos(a), seg.c[1] + seg.r * Math.sin(a)]);
    }
  }
  return pts;
}

export function rolleMeshes(p, mat) {
  const g = new THREE.Group();
  const r = rolleRadien(p);

  // Unbaubare Kombinationen (Kranz unter der Nabe, Lagersitz zu tief …)
  // erkennt rolle.js. Dann bleibt die Vorschau leer statt zu entgleisen.
  if (maengel(p).length) return { g, rKopf: Math.max(r.rAussen, 1) };

  const ecken = rolleProfil(p);
  const prof = [];
  for (let i = 0; i < ecken.length; i++) {
    const [r1, z1] = ecken[i], [r2, z2] = ecken[(i + 1) % ecken.length];
    prof.push(new THREE.Vector2(r1, z1), new THREE.Vector2(r2, z2));
  }
  let koerper = new THREE.LatheGeometry(prof, 96);
  koerper.rotateX(Math.PI / 2);        // Lathe dreht um Y → auf die Z-Achse kippen

  const speichen = rolleSpeichen(p);
  if (speichen) koerper = csgOp(koerper, speichen, SUBTRACTION);

  const mesh = new THREE.Mesh(normalenRichten(alsGeometrie(koerper)), mat);
  mesh.castShadow = true;
  mesh.receiveShadow = false;   // wie beim Ritzel: keine Selbstverschattung
  g.add(mesh);
  return { g, rKopf: r.rAussen };
}
