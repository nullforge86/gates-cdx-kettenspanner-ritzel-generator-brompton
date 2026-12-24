# STEP-Vermittler (Cloudflare Worker)

> **Stand: abgeschaltet.** In `web/js/config.js` ist `STEP_API` leer, die Web-Version bietet für eigene Werte deshalb nur das STL an. STEP mit eigenen Werten bauen zurzeit die Linux-App (lokal mit FreeCAD) und das FreeCAD-Bedienfeld. Die Anleitung unten beschreibt, wie man den Dienst wieder in Betrieb nimmt.

Der Worker ist ein kleiner, kostenloser Serverless-Dienst, mit dem die Web-Version STEP-Dateien für eigene Werte bauen lassen kann. Er verwahrt einen GitHub-Token als Secret, denn der darf nie in die öffentliche Webseite. Damit startet er den Actions-Bau `build-ritzel.yml` mit den gewählten Werten, wartet auf das Ergebnis und reicht das STEP-ZIP mit Ritzel und Bügel an den Browser weiter.

Ohne Worker läuft die Seite ganz normal. Bei eigenen Werten erscheint dann statt des Bau-Knopfs nur ein Hinweis, das STL lässt sich weiterhin herunterladen.

## Läuft der Worker schon und nur die Adresse hat sich geändert

Der Worker lässt nur Anfragen von der Adresse in `ALLOWED_ORIGIN` zu. Nach einem Umzug des GitHub-Kontos müssen im Cloudflare-Dashboard unter **Workers → ritzel-step → Settings → Variables** diese beiden Werte stimmen:

- `REPO`: `nullforge86/gates-cdx-kettenspanner-ritzel-generator-brompton`
- `ALLOWED_ORIGIN`: `https://nullforge86.github.io`

Danach `STEP_API` in `web/js/config.js` eintragen (Schritt 3 unten).

## Einrichtung

Einmalig, dauert etwa zehn Minuten.

### 1. Feingranularen GitHub-Token anlegen

In GitHub unter **Settings → Developer settings → Fine-grained personal access tokens → Generate new token**:

- **Resource owner:** dein Account
- **Repository access:** *Only select repositories*, dann dieses Repository
- **Permissions → Repository → Actions:** *Read and write*
- **Permissions → Repository → Contents:** *Read-only* (nötig für den Zugriff auf die Artefakte)
- Ablaufdatum nach Wunsch

Den Token sofort kopieren, GitHub zeigt ihn nur einmal an.

### 2. Worker veröffentlichen

Node.js muss installiert sein. Dann im Ordner `worker/`:

```bash
cd worker
npx wrangler login          # einmalig, öffnet den Browser
# vorher in wrangler.toml prüfen, ob ALLOWED_ORIGIN auf deine Pages-Adresse zeigt
npx wrangler deploy
npx wrangler secret put GITHUB_TOKEN   # den Token aus Schritt 1 einfügen
```

`wrangler deploy` gibt die Adresse des Workers aus, zum Beispiel `https://ritzel-step.<dein-name>.workers.dev`. Trag sie erst in die Webseite ein, wenn der Worker unter dieser Adresse tatsächlich antwortet.

### 3. Webseite verbinden

In `web/js/config.js` die Adresse eintragen:

```js
export const STEP_API = 'https://ritzel-step.<dein-name>.workers.dev';
```

Nach Commit und Push veröffentlicht GitHub Pages die Seite neu. Bei abweichenden Werten erscheint dann der Knopf „📐 STEP für diese Werte bauen“.

## Was zur Laufzeit passiert

1. Der Browser schickt `POST /build` mit `{ params }`. Der Worker prüft die Werte, startet den Bau und gibt eine `id` zurück.
2. Der Browser fragt `GET /status?id=…` ab, bis der Bau fertig ist.
3. Der Browser lädt `GET /result?id=…`. Der Worker holt das Artefakt `step-download` und gibt es als ZIP weiter.

Ein Bau dauert typischerweise zwei bis fünf Minuten.

## Sicherheit und Missbrauch

- Der Worker nimmt nur die bekannten Parameter an und begrenzt sie auf sinnvolle Bereiche (`RANGES` in `step-proxy.js`). Beliebige Eingaben kommen nicht durch.
- Er kann ausschließlich `build-ritzel.yml` auf `main` starten, sonst nichts.
- Der Endpunkt ist öffentlich. Wer verhindern will, dass jemand massenhaft Bauten anstößt, kann in Cloudflare **Rate Limiting** oder **Turnstile** davorschalten.
