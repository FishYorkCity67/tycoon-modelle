# -*- coding: utf-8 -*-
"""
Byte Tycoon – schreibt Modellliste, Dateien und Andockteile in README.md (zwischen <!-- DATEIEN -->,
<!-- MODELLE -->, <!-- PUNKTE --> und den passenden Endmarken) und gibt die Prüfung aus. Ohne Blender:

    python scripts/readme.py
"""
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import check_models  # noqa: E402
import spez  # noqa: E402

REPO = os.path.dirname(HIER)


def _de(x, n=2):
    return ("%.*f" % (n, x)).replace(".", ",")


def _tausend(n):
    return format(n, ",").replace(",", ".")


def dateiliste(erg):
    zeilen = ["| Datei | Inhalt | Modelle | Dreiecke | Größe |", "|---|---|---:|---:|---:|"]
    inhalt = {}
    for mid in spez.REIHENFOLGE:
        b = spez.SPEZ[mid]["block"]
        d = spez.SPEZ[mid]["datei"]
        if b not in inhalt.setdefault(d, []):
            inhalt[d].append(b)
    for d in spez.DATEIEN:
        i = erg["dateien"].get(d)
        if i is None and not inhalt.get(d):
            continue                      # Datei ist geplant, hat aber noch keine Modelle
        if i is None:
            zeilen.append("| `%s` | %s | – | – | noch nicht gebaut |" % (d, "; ".join(inhalt.get(d, []))))
        else:
            zeilen.append("| `%s` | %s | %d | %s | %s MB |" % (d, "; ".join(inhalt.get(d, [])), i["modelle"],
                                                            _tausend(i["dreiecke"]), _de(i["bytes"] / 1e6)))
    return "\n".join(zeilen)


def modellliste(erg):
    fertig = [mid for mid in spez.REIHENFOLGE if mid in erg["modelle"]]
    tris = sum(erg["werte"][mid]["dreiecke"] for mid in fertig if mid in erg["werte"])
    zeilen = ["%d von %d Modellen gebaut, zusammen %s Dreiecke." % (len(fertig), len(spez.REIHENFOLGE),
                                                                    _tausend(tris))]
    for block in spez.BLOECKE:
        ids = [mid for mid in spez.ids_im_block(block) if mid in erg["modelle"]]
        if not ids:
            continue
        datei = spez.SPEZ[ids[0]]["datei"]
        zeilen += ["", "### %s (`%s`)" % (block, datei), "",
                   "| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |",
                   "|---|---|---:|---|---|"]
        for mid in ids:
            w = erg["werte"].get(mid, {})
            bild = "previews/%s.png" % mid
            zelle = ('<img src="%s" width="110" alt="%s">' % (bild, mid)
                     if os.path.exists(os.path.join(REPO, bild)) else "")
            s = spez.SPEZ[mid]
            hw = s.get("hinweis")
            zeilen.append("| %s | **%s**<br>`%s` | %d / %d | %s%s | %s |" % (
                zelle, s["name"], mid, w.get("dreiecke", 0), s["max"],
                check_models.groesse_text(w.get("groesse", [0, 0, 0])), "<br>(%s)" % hw if hw else "",
                ", ".join(sorted(set(w.get("mats", []))))))
        figs = [f for f in spez.FIGUREN if spez.FIGUREN[f][1] == block
                and all(t in erg["modelle"] for t in spez.figur_teile(f))]
        if figs:
            grenzen = sorted({spez.FIGUREN[f][3] for f in figs})
            zeilen += ["", "Figuren zusammen (Summe der Teile, Grenze %s):" % " bzw. ".join(_tausend(g) for g in grenzen), ""]
            for f in figs:
                summe = sum(erg["werte"][t]["dreiecke"] for t in spez.figur_teile(f))
                zeilen.append("- `%s` – %s: %s Dreiecke (Grenze %s)" % (f, spez.FIGUREN[f][0], _tausend(summe),
                                                                         _tausend(spez.FIGUREN[f][3])))
    offen = [mid for mid in spez.REIHENFOLGE if mid not in erg["modelle"]]
    if offen:
        zeilen += ["", "Noch nicht gebaut (%d): %s" % (len(offen), ", ".join("`%s`" % mid for mid in offen))]
    return "\n".join(zeilen)


def punkteliste(erg):
    punkte = erg["punkte"] or {}
    zeilen = ["| Rahmen | Andockteil (Modell) | Punkt X, Y, Z (m) | Art |", "|---|---|---|---|"]
    for rahmen, teile in punkte.items():
        for schl, p in teile.items():
            mid = check_models.teil_modell(schl, spez.SPEZ) or "?"
            art = {"gelenk": "Gelenk", "rad": "Rad", "teil": "beweglich"}.get(spez.SPEZ.get(mid, {}).get("art"),
                                                                              "wechselbar")
            if mid.startswith("schnee_"):
                art = "ein-/ausblendbar"
            zeilen.append("| `%s` | `%s`%s | %s | %s |" % (rahmen, schl, "" if schl == mid else " (= `%s`)" % mid,
                                                          ", ".join(_de(c, 3) for c in p), art))
    return "\n".join(zeilen) if len(zeilen) > 2 else "(noch keine)"


def _ersetzen(text, anfang, ende, inhalt):
    a, e = text.index(anfang) + len(anfang), text.index(ende)
    return text[:a] + "\n" + inhalt + "\n" + text[e:]


def main():
    erg = check_models.repo_pruefen(REPO)
    pfad = os.path.join(REPO, "README.md")
    with open(pfad, encoding="utf-8") as f:
        text = f.read()
    text = _ersetzen(text, "<!-- DATEIEN -->", "<!-- /DATEIEN -->", dateiliste(erg))
    text = _ersetzen(text, "<!-- MODELLE -->", "<!-- /MODELLE -->", modellliste(erg))
    text = _ersetzen(text, "<!-- PUNKTE -->", "<!-- /PUNKTE -->", punkteliste(erg))
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(erg["zusammenfassung"])
    for g in erg["gesamt"]:
        print("FEHLER:", g)
    for mid, f in erg["fehler"].items():
        print("FEHLER %s: %s" % (mid, "; ".join(f)))
    return 1 if (erg["fehler"] or erg["gesamt"]) else 0


if __name__ == "__main__":
    sys.exit(main())
