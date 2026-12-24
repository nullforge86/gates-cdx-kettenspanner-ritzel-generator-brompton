# Ritzel-Generator aufs Handy laden

## Herunterladen

**[ritzel-generator.apk herunterladen](https://github.com/nullforge86/gates-cdx-kettenspanner-ritzel-generator-brompton/releases/download/app/ritzel-generator.apk)**

Hinter dem Link liegt immer die neueste Fassung. Die Datei wird bei jeder Änderung automatisch neu gebaut, der Link bleibt aber gleich. Am besten speicherst du ihn im Handy-Browser als Lesezeichen.

Falls der Link einmal nicht funktioniert: Unter [Releases](https://github.com/nullforge86/gates-cdx-kettenspanner-ritzel-generator-brompton/releases) das Release „Ritzel-Generator (Android-App)“ öffnen und unter „Assets“ auf `ritzel-generator.apk` tippen.

## Installieren

1. Den Link oben **im Browser des Handys** öffnen. `ritzel-generator.apk` wird heruntergeladen.
2. Die Datei öffnen, entweder über die Benachrichtigung oder im Ordner „Downloads“.
3. Wenn Android nachfragt, **„Aus dieser Quelle installieren“ erlauben** und dann auf **Installieren** tippen.

Passiert beim Antippen nichts, fehlt die Freigabe. Du findest sie unter **Einstellungen → Apps → Spezieller App-Zugriff → Unbekannte Apps installieren**. Dort den Browser oder die Dateien-App freischalten.

## Was die App kann

Die App enthält den kompletten Konfigurator und **funktioniert ohne Internet**. Werte ändern, die 3D-Vorschau drehen und das STL für das Ritzel bauen (auf Wunsch mit Bügel als ZIP), das alles passiert auf dem Gerät. Fertige Dateien landen im Ordner „Downloads“.

STEP-Dateien gibt es in der App nicht. Mit ihnen arbeitet man ohnehin am Rechner in einem CAD-Programm. Die fertigen STEP-Dateien für die Standardgrößen liegen im Release „serie“.

## Aktualisieren

Die alte App **nicht vorher deinstallieren**. Die neue APK einfach darüber installieren, die Einstellungen bleiben dabei erhalten.

Manche Browser behalten die alte Datei in „Downloads“ und hängen an die neue eine Nummer an. Lösch die alte `ritzel-generator.apk` dort, dann erwischst du sicher die neue.

## Für Entwickler: Signaturschlüssel anlegen

Das ist nur einmal nötig und nur für den, der die App über GitHub baut. Ohne festen Schlüssel bekommt jede APK aus der CI eine andere Signatur. Android verweigert dann das Installieren über die alte Fassung, und man müsste jedes Mal deinstallieren.

Den Schlüssel einmal am PC anlegen:

```bash
keytool -genkeypair -v -keystore ritzel-generator.jks -keyalg RSA -keysize 2048 \
        -validity 10000 -alias ritzel
```

Dann in GitHub unter *Settings → Secrets and variables → Actions* hinterlegen:

| Name | Inhalt |
|---|---|
| `SIGNIER_KEYSTORE_B64` | Ausgabe von `base64 -w0 ritzel-generator.jks` |
| `SIGNIER_KEYSTORE_PASSWORT` | Passwort der Datei |
| `SIGNIER_ALIAS` | `ritzel` |
| `SIGNIER_ALIAS_PASSWORT` | Passwort des Alias |

**Die `.jks`-Datei gut aufheben.** Geht sie verloren, lässt sich kein Update mehr über eine bestehende Installation legen.

Solange die Schlüssel fehlen, baut GitHub eine Debug-APK. Die lässt sich ganz normal installieren und benutzen, nur Updates darüber funktionieren nicht.

## Selbst bauen

```bash
npm install && npm run build
cd android && ./gradlew assembleDebug
```

Die fertige Datei liegt danach unter `android/app/build/outputs/apk/debug/app-debug.apk`.

## Ganz ohne Installation

Der Konfigurator läuft auch direkt im Browser: <https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/>
