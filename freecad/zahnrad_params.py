# zahnrad_params.py
# Bauteile, Standardwerte und Felddefinitionen für den Konfigurator.
#
# Die Werte stehen NICHT hier, sondern in params.json im Projekt-Wurzel-
# verzeichnis — derselben Datei, aus der auch der Web-Konfigurator
# (web/js/fields.js) baut. Dieses Modul reicht sie nur in der Form weiter,
# die zahnrad_ui.py und ritzel_params.py erwarten. Werte bitte ausschließlich
# in params.json ändern.
#
# Seit dem zweiten Bauteil (Spannrolle) trägt params.json eine Ebene mehr:
# bauteile -> abschnitte -> felder. Die alten Namen ZAEHNE_MIN/MAX,
# FIELD_SECTIONS und DEFAULT_FIELDS meinen weiterhin das Ritzel, damit
# Bedienfeld, Bügel und headless-Bau unverändert weiterlaufen.

import json
import os

import rolle_geometrie
import speichen_geometrie
import zahnprofil

_HIER = os.path.dirname(os.path.abspath(__file__))
PARAMS_DATEI = os.path.join(os.path.dirname(_HIER), "params.json")

with open(PARAMS_DATEI, encoding="utf-8") as _f:
    _PARAMS = json.load(_f)

_BAUTEILE = {b["id"]: b for b in _PARAMS["bauteile"]}
STANDARD_BAUTEIL = _PARAMS["bauteile"][0]["id"]

# Der Riemenschutz-Bügel steht NICHT in params.json: Es gibt ihn nur in FreeCAD
# (die Web-Version zeigt ihn als Häkchen am Ritzel), und seine drei Maße gehören
# zum Ritzel. Sie werden darum aus den Ritzel-Feldern abgeleitet — Beschriftung
# und Standardwert bleiben EINE Quelle.
BUEGEL_ID = "buegel"
BUEGEL_NAME = "Riemenschutz-Bügel"
BUEGEL_FELDER = ("zaehne", "spitzen_abstand", "spitzen_d")
BUEGEL_ZAEHNE = (12, 18)     # Bügel gibt es nur für 12–18 Zähne (riemenschutz_generator)

# (id, Name) je Bauteil — Auswahl „Bauteil“ im Bedienfeld.
BAUTEILE = [(b["id"], b["de"]) for b in _PARAMS["bauteile"]] + [(BUEGEL_ID, BUEGEL_NAME)]


def _teil(bauteil):
    return _BAUTEILE.get(bauteil, _BAUTEILE[STANDARD_BAUTEIL])


def _label(feld):
    """Beschriftung eines Feldes, mit dem Zusatz in Klammern (z. B. „0 = ohne
    Ring“), falls params.json einen kennt."""
    zusatz = feld.get("zusatz")
    return f"{feld['de']} ({zusatz})" if zusatz else feld["de"]


def feld_sektionen(bauteil=STANDARD_BAUTEIL):
    """Eingabefelder eines Bauteils, gegliedert wie das FreeCAD-Bedienfeld
    sie anzeigt. Format je Abschnitt: (Überschrift, [(key, label, default)])."""
    if bauteil == BUEGEL_ID:
        ritzel = {key: (key, label, std)
                  for _, felder in feld_sektionen(STANDARD_BAUTEIL)
                  for key, label, std in felder}
        return [("Bügel (passt zum Ritzel)",
                 [ritzel[k] for k in BUEGEL_FELDER])]
    teil = _teil(bauteil)
    nach_id = {a["id"]: a for a in teil["abschnitte"]}
    reihenfolge = teil.get("reihenfolge_freecad", list(nach_id))
    return [
        (nach_id[_id]["de"],
         [(f["key"], _label(f), f["standard"]) for f in nach_id[_id]["felder"]])
        for _id in reihenfolge
    ]


def default_fields(bauteil=STANDARD_BAUTEIL):
    """Flache Liste aller Felder eines Bauteils (Persistenz & Standardwerte)."""
    return [feld for _, felder in feld_sektionen(bauteil) for feld in felder]


def zaehne_grenzen(bauteil=STANDARD_BAUTEIL):
    """(min, max) — oder None für Bauteile ohne Zähne."""
    if bauteil == BUEGEL_ID:
        return BUEGEL_ZAEHNE
    teil = _teil(bauteil)
    if "zaehne_min" not in teil:
        return None
    return teil["zaehne_min"], teil["zaehne_max"]


def speichen_abschnitt(bauteil):
    """Der Abschnitt mit den Speichen-Feldern (der mit "sichtbar_ab"), oder
    None: der Buegel hat keine Speichen."""
    if bauteil not in _BAUTEILE:
        return None
    return next((a for a in _BAUTEILE[bauteil]["abschnitte"]
                 if "sichtbar_ab" in a), None)


def speichen_freigabe(bauteil, p):
    """Reicht der Platz, um Speichen anzubieten? Gegenstück zu
    speichenFreigabe() in web/js/fields.js. Gerechnet wird mit fester
    Wandstärke, sonst könnte sich das Feld „Wandstärke“ selbst ausblenden."""
    ab = speichen_abschnitt(bauteil)["sichtbar_ab"]
    q = dict(p, speichen_wand=ab["wand_mm"]) if "wand_mm" in ab else p
    if bauteil == "rolle":
        ring = rolle_geometrie.ring_radien(q)
    else:
        ring = speichen_geometrie.ring_radien(
            zahnprofil.radien(q)["r_kopf_max"], q, volle_wand=True)
    return speichen_geometrie.freigabe(ring[0], ring[1], ab)


# ── Bisherige Namen: sie meinen das Ritzel ─────────────────────────────────
ZAEHNE_MIN, ZAEHNE_MAX = zaehne_grenzen("ritzel")
FIELD_SECTIONS = feld_sektionen("ritzel")
DEFAULT_FIELDS = default_fields("ritzel")
