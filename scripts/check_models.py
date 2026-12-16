# -*- coding: utf-8 -*-
"""
Byte Tycoon – prüft alle Modell-Dateien und andockpunkte.json ohne Blender.

    python scripts/check_models.py

Geprüft wird:
  * Kopf jeder Datei: genau version 1, spiel „tycoon“, models; höchstens 130 Modelle und 3 MB pro Datei;
    jedes Modell steht in der Datei, die spez.py vorsieht
  * Modell: id nur a–z, 0–9, _ (höchstens 24 Zeichen), Eintrag genau {"teile": [...]}, 1 bis 6 Teile
  * Teil: genau mat, farbe, emit, pos, nor, uv, idx; mat aus der Liste (15), farbe #rrggbb, emit 0–3,
    „leuchtend“ genau dann, wenn emit > 0; alle Zahlen ganzzahlig, pos −6000…6000, nor −127…127,
    gültige Indizes, keine entarteten Dreiecke, Umlaufsinn passt zu den Normalen (gegen den Uhrzeigersinn
    von außen); UV 0–1 bei glas, leuchtend, schild
  * Dreiecke pro Modell (spez.py) und pro Figur (Summe der Teile), Leuchtstärken laut spez.py
  * Größe laut spez.py und Lage pro Art (frei, hoch, stock, raster, rad)
  * andockpunkte.json: Rahmen = Modell oder Figurtyp, höchstens 6 Teile, jedes Teil ist ein Modell
    (Wiederholungen als <id>_2, <id>_3 …), jedes Andockteil hat einen Rahmen; zusammengesetzt (Rahmen + Teile
    an ihren Punkten) steht alles auf Z = 0, Figuren haben ihre Größe
"""
import json
import math
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import spez  # noqa: E402

REPO = os.path.dirname(HIER)
HEX = re.compile(r"^#[0-9a-f]{6}$")
TEIL_FELDER = {"mat", "farbe", "emit", "pos", "nor", "uv", "idx"}
TEIL_FREI = {"rolle", "ao"}             # freiwillig (Prompt 2)
KOPIE = re.compile(r"^(.+)_(\d+)$")


def dreieck_normale(a, b, c):
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _ist_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _zahl(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


# ------------------------------------------------------------------------------
# Andockpunkte
# ------------------------------------------------------------------------------


def punkte_sortiert(punkte):
    reihe = {mid: i for i, mid in enumerate(spez.REIHENFOLGE)}
    figuren = {f: i for i, f in enumerate(spez.FIGUREN)}

    def rang(r):
        return (0, figuren[r]) if r in figuren else (1, reihe.get(r, 10 ** 6), r)
    return {r: dict(sorted(punkte[r].items())) for r in sorted(punkte, key=rang)}


def punkte_text(punkte):
    """Ein Rahmen pro Zeile."""
    zeilen = ["%s: %s" % (json.dumps(r), json.dumps(t, separators=(", ", ": "))) for r, t in punkte.items()]
    return "{\n" + ",\n".join(" " + z for z in zeilen) + "\n}\n"


def teil_modell(schluessel, ids):
    """Welches Modell ist mit dem Andock-Schlüssel gemeint? <id> oder <id>_2, <id>_3 … (None = keins)."""
    if schluessel in ids:
        return schluessel
    mt = KOPIE.match(schluessel)
    if mt and mt.group(1) in ids:
        return mt.group(1)
    return None


# ------------------------------------------------------------------------------
# Ein Modell
# ------------------------------------------------------------------------------


def modell_pruefen(mid, m, rahmen=()):
    """Gibt (fehler, hinweise, werte) zurück. rahmen: ids, die in andockpunkte.json Rahmen sind
    (bei denen wird „auf dem Boden“ erst zusammengesetzt geprüft)."""
    fehler, hinweise = [], []
    if not spez.ID_MUSTER.match(mid):
        fehler.append("id %r: nur a–z, 0–9, _ und höchstens 24 Zeichen" % mid)
    info = spez.SPEZ.get(mid)
    if info is None:
        return fehler + ["id steht nicht in spez.py"], [], {}
    if not isinstance(m, dict) or set(m) != {"teile"}:
        fehler.append("Eintrag muss genau {\"teile\": [...]} sein, hat %s" % sorted(m) if isinstance(m, dict)
                      else "Eintrag ist kein Objekt")
        return fehler, hinweise, {}
    teile = m["teile"]
    if not isinstance(teile, list) or not 1 <= len(teile) <= spez.MAX_TEILE:
        fehler.append("%s Teile (1 bis %d erlaubt)" % (len(teile) if isinstance(teile, list) else "?",
                                                        spez.MAX_TEILE))
        return fehler, hinweise, {}
    art = info["art"]
    tris = 0
    mn = [math.inf] * 3
    mx = [-math.inf] * 3
    verdreht_flach = verdreht_weich = entartet = 0
    mats, emits, schluessel = [], [], []
    for t in teile:
        mat = t.get("mat")
        mats.append(mat)
        if not (TEIL_FELDER <= set(t) <= TEIL_FELDER | TEIL_FREI):
            fehler.append("%s: Felder %s" % (mat, ", ".join(sorted(set(t) ^ TEIL_FELDER))))
            continue
        if "rolle" in t and t["rolle"] not in spez.ROLLEN:
            fehler.append("%s: Rolle %r ist nicht erlaubt" % (mat, t["rolle"]))
        if "ao" in t:
            ao = t["ao"]
            if (not isinstance(ao, list) or len(ao) != len(t["pos"]) // 3
                    or not all(_ist_int(a) and 0 <= a <= 255 for a in ao)):
                fehler.append("%s: ao braucht eine ganze Zahl 0–255 pro Ecke" % mat)
        if mat not in spez.MATERIALIEN:
            fehler.append("Material %r ist nicht erlaubt" % mat)
        if not HEX.match(str(t["farbe"])):
            fehler.append("Farbe %r ist kein #rrggbb" % t["farbe"])
        emit = t["emit"]
        if not _zahl(emit) or emit < 0 or emit > spez.EMIT_MAX:
            fehler.append("emit %r außerhalb 0–3" % emit)
        elif mat == "leuchtend":
            if emit <= 0:
                fehler.append("leuchtend mit emit 0")
            emits.append(round(float(emit), 2))
        elif emit:
            fehler.append("%s hat emit %s (nur „leuchtend“ leuchtet)" % (mat, emit))
        schluessel.append((mat, t["farbe"], emit, t.get("rolle")))
        pos, nor, uv, idx = t["pos"], t["nor"], t["uv"], t["idx"]
        nv = len(pos) // 3
        if len(pos) % 3 or len(nor) != len(pos) or len(uv) != 2 * nv or len(idx) % 3 or not idx:
            fehler.append("%s: Längen von pos/nor/uv/idx passen nicht" % mat)
            continue
        if nv > spez.MAX_ECKEN_PRO_TEIL:
            fehler.append("%s: %d Ecken (höchstens %d)" % (mat, nv, spez.MAX_ECKEN_PRO_TEIL))
        if not all(_ist_int(x) for x in pos + nor + uv + idx):
            fehler.append("%s: nicht alle Zahlen ganzzahlig" % mat)
            continue
        if max(idx) >= nv or min(idx) < 0:
            fehler.append("%s: Index außerhalb" % mat)
            continue
        if max(nor) > 127 or min(nor) < -127:
            fehler.append("%s: Normale außerhalb −127…127" % mat)
        if max(pos) > spez.POS_MAX or min(pos) < -spez.POS_MAX:
            fehler.append("%s: pos außerhalb −6000…6000 (%d … %d)" % (mat, min(pos), max(pos)))
        P = [(pos[3 * i], pos[3 * i + 1], pos[3 * i + 2]) for i in range(nv)]
        Nn = [(nor[3 * i], nor[3 * i + 1], nor[3 * i + 2]) for i in range(nv)]
        for p in P:
            for a in range(3):
                mn[a] = min(mn[a], p[a])
                mx[a] = max(mx[a], p[a])
        if mat in spez.UV_NULL_EINS and (min(uv) < -1 or max(uv) > 1001):
            fehler.append("%s: UV nicht in 0–1" % mat)
        for j in range(0, len(idx), 3):
            a, b, c = idx[j], idx[j + 1], idx[j + 2]
            g = dreieck_normale(P[a], P[b], P[c])
            if g == (0, 0, 0):
                entartet += 1
                continue
            s = (Nn[a][0] + Nn[b][0] + Nn[c][0], Nn[a][1] + Nn[b][1] + Nn[c][1], Nn[a][2] + Nn[b][2] + Nn[c][2])
            if g[0] * s[0] + g[1] * s[1] + g[2] * s[2] < 0:
                if Nn[a] == Nn[b] == Nn[c]:
                    verdreht_flach += 1
                else:
                    verdreht_weich += 1
        tris += len(idx) // 3
    if len(set(schluessel)) != len(schluessel):
        hinweise.append("zwei Teile mit gleichem Material, gleicher Farbe und gleichem emit")
    if tris > info["max"]:
        fehler.append("%d Dreiecke (höchstens %d)" % (tris, info["max"]))
    if tris > spez.MAX_DREIECKE:
        fehler.append("%d Dreiecke (hart höchstens %d)" % (tris, spez.MAX_DREIECKE))
    if entartet:
        fehler.append("%d entartete Dreiecke" % entartet)
    if verdreht_flach:
        fehler.append("%d flache Dreiecke mit Umlaufsinn gegen die Normale" % verdreht_flach)
    if verdreht_weich:
        hinweise.append("%d weiche Dreiecke mit Umlaufsinn gegen die Normale" % verdreht_weich)
    soll_emit = sorted(set(round(float(e), 2) for e in info["emit"]))
    if sorted(set(emits)) != soll_emit:
        fehler.append("leuchtend mit emit %s, erwartet %s" % (sorted(set(emits)) or "–", soll_emit or "keins"))
    if not tris:
        return fehler + ["keine Dreiecke"], hinweise, {}

    box = [mn[0] / 1000, mn[1] / 1000, mn[2] / 1000, mx[0] / 1000, mx[1] / 1000, mx[2] / 1000]
    gr = [round(box[3] - box[0], 3), round(box[4] - box[1], 3), round(box[5] - box[2], 3)]
    if info["groesse"]:
        for i, achse in enumerate("BTH"):
            soll = info["groesse"][i]
            if soll is None or (art == "stock" and i < 2):
                continue
            erlaubt = max(info["tol"] * soll, 0.0015)
            if abs(gr[i] - soll) > erlaubt + 1e-9:
                fehler.append("%s = %.3f (soll %.3f ± %.3f)" % (achse, gr[i], soll, erlaubt))
    cx, cy = (box[0] + box[3]) / 2, (box[1] + box[4]) / 2

    def nahe(wert, soll, tol, text):
        if abs(wert - soll) > tol + 1e-9:
            fehler.append("%s = %.4f (soll %.4f)" % (text, wert, soll))

    if art == "frei":
        nahe(cx, 0, 0.0015, "Mitte X")
        nahe(cy, 0, 0.0015, "Mitte Y")
        if mid not in rahmen or box[2] < 0:
            nahe(box[2], 0, 0.0005, "Unterkante")
    elif art == "hoch":
        nahe(cx, 0, 0.0015, "Mitte X")
        nahe(cy, 0, 0.0015, "Mitte Y")
        if info["z0"] is not None:
            nahe(box[2], info["z0"], 0.005, "Unterkante")
    elif art == "stock":
        b, t_, h = info["groesse"]
        nahe(box[0], -b / 2, 0.0005, "X links")
        nahe(box[3], b / 2, 0.0005, "X rechts")
        nahe(box[4], t_ / 2, 0.0005, "Y hinten")
        if box[1] < -t_ / 2 - spez.VORBAU - 1e-9 or box[1] > -t_ / 2 + 0.0005:
            fehler.append("Y vorne = %.3f (Fassade bei %.3f, Vorbau höchstens %.2f)" % (box[1], -t_ / 2, spez.VORBAU))
        nahe(box[2], 0, 0.0005, "Unterkante")
        if info["h_genau"]:
            nahe(box[5], h, 0.0005, "Oberkante")
    elif art == "raster":
        r = spez.RASTER / 2
        nahe(box[0], -r, 0.0005, "X links")
        nahe(box[3], r, 0.0005, "X rechts")
        nahe(box[1], -r, 0.0005, "Y vorne")
        nahe(box[4], r, 0.0005, "Y hinten")
    elif art == "werkzeug":
        # Ursprung im Griffpunkt: muss im Werkzeug liegen
        for i, achse in enumerate("XYZ"):
            if not box[i] - 0.0005 <= 0.0 <= box[i + 3] + 0.0005:
                fehler.append("Griffpunkt (Ursprung) liegt in %s außerhalb des Werkzeugs" % achse)
    elif art == "rad":
        nahe(cx, 0, 0.001, "Radmitte X")
        nahe(cy, 0, 0.001, "Radmitte Y")
        nahe((box[2] + box[5]) / 2, 0, 0.001, "Radmitte Z")
    werte = {"dreiecke": tris, "box": box, "groesse": gr, "mats": mats}
    return fehler, hinweise, werte


# ------------------------------------------------------------------------------
# Alles zusammen
# ------------------------------------------------------------------------------


def _lesen(pfad):
    with open(pfad, "rb") as f:
        roh = f.read()
    return json.loads(roh.decode("utf-8")), len(roh)


def montage_box(rahmen, teile, werte):
    """Begrenzung des zusammengesetzten Dings: Rahmen-Modell (falls es eins ist) + Teile an ihren Punkten."""
    mn, mx = [math.inf] * 3, [-math.inf] * 3
    stuecke = []
    if rahmen in werte and werte[rahmen].get("box"):
        stuecke.append((werte[rahmen]["box"], (0.0, 0.0, 0.0)))
    for schl, p in teile.items():
        mid = teil_modell(schl, werte)
        if mid and werte[mid].get("box"):
            stuecke.append((werte[mid]["box"], p))
    for box, p in stuecke:
        for a in range(3):
            mn[a] = min(mn[a], box[a] + p[a])
            mx[a] = max(mx[a], box[a + 3] + p[a])
    return (mn + mx) if stuecke else None


def punkte_pruefen(punkte, werte):
    """Fehlerliste für andockpunkte.json; werte: id → Werte der gebauten Modelle."""
    fehler = []
    alle_ids = set(spez.SPEZ)
    benutzt = set()
    if not isinstance(punkte, dict):
        return ["andockpunkte.json ist kein Objekt"]
    for rahmen, teile in punkte.items():
        if rahmen not in alle_ids and rahmen not in spez.FIGUREN:
            fehler.append("Andockpunkte: Rahmen %r ist weder Modell noch Figurtyp" % rahmen)
        if not isinstance(teile, dict) or not teile:
            fehler.append("Andockpunkte %s: keine Teile" % rahmen)
            continue
        if len(teile) > spez.MAX_TEILE_PRO_RAHMEN:
            fehler.append("Andockpunkte %s: %d Teile (höchstens %d)" % (rahmen, len(teile), spez.MAX_TEILE_PRO_RAHMEN))
        for schl, p in teile.items():
            mid = teil_modell(schl, alle_ids)
            if mid is None and rahmen in spez.MENSCHEN and schl in ["%s_%s" % (rahmen, k) for k in spez.MENSCH_PUNKTE]:
                if not (isinstance(p, list) and len(p) == 3 and all(_zahl(c) for c in p)) or max(abs(c) for c in p) > 8:
                    fehler.append("Andockpunkte %s/%s: kein [x, y, z] mit |Wert| ≤ 8 m" % (rahmen, schl))
                continue
            if mid is None:
                fehler.append("Andockpunkte %s: %r ist kein Modell" % (rahmen, schl))
                continue
            benutzt.add(mid)
            if not (isinstance(p, list) and len(p) == 3 and all(_zahl(c) for c in p)):
                fehler.append("Andockpunkte %s/%s: kein [x, y, z]" % (rahmen, schl))
            elif max(abs(c) for c in p) > spez.POS_MAX / 1000:
                fehler.append("Andockpunkte %s/%s: außerhalb ±6 m" % (rahmen, schl))
            if mid in werte and spez.SPEZ[mid]["art"] not in ("teil", "rad", "gelenk", "frei", "hoch"):
                fehler.append("Andockpunkte %s/%s: Art %s passt nicht" % (rahmen, schl, spez.SPEZ[mid]["art"]))
            if spez.SPEZ[mid]["art"] == "gelenk" and spez.SPEZ[mid]["figur"] != rahmen:
                fehler.append("Andockpunkte %s/%s: Figurteil gehört zu %s" % (rahmen, schl, spez.SPEZ[mid]["figur"]))
    for mid in werte:
        wie = spez.SPEZ[mid].get("wie")
        if wie:                                       # Arm-Variante: dockt am Punkt des normalen Arms an
            basis = "%s_%s" % (spez.SPEZ[mid]["figur"], wie)
            if basis not in benutzt:
                fehler.append("%s: %s hat keinen Andockpunkt" % (mid, basis))
            continue
        if spez.SPEZ[mid]["art"] in ("teil", "rad", "gelenk") and mid not in benutzt:
            fehler.append("%s: Andockteil ohne Rahmen in andockpunkte.json" % mid)
    # zusammengesetzt prüfen: Figuren und alles mit Rädern
    for rahmen, teile in punkte.items():
        if not isinstance(teile, dict):
            continue
        box = montage_box(rahmen, teile, werte)
        if box is None:
            continue
        hat_rad = any(spez.SPEZ.get(teil_modell(s, alle_ids) or "", {}).get("art") == "rad" for s in teile)
        if rahmen in spez.FIGUREN:
            name, _, _, grenze, hoehe, glieder = spez.FIGUREN[rahmen]
            soll = set(spez.figur_teile(rahmen))
            gebaut = soll & set(werte)
            if gebaut != soll:
                continue                                  # Figur noch nicht vollständig gebaut
            if rahmen in spez.MENSCHEN:
                fehlt = ["%s_%s" % (rahmen, k) for k in spez.MENSCH_PUNKTE if "%s_%s" % (rahmen, k) not in teile]
                if fehlt:
                    fehler.append("Figur %s: Andockpunkte fehlen: %s" % (rahmen, ", ".join(fehlt)))
            fremd = {teil_modell(s, alle_ids) for s in teile if teil_modell(s, alle_ids)} - soll
            if fremd:
                fehler.append("Figur %s: fremde Teile %s" % (rahmen, sorted(str(f) for f in fremd)))
            if abs(box[2]) > 0.0015:
                fehler.append("Figur %s: steht nicht auf Z = 0 (Unterkante %.4f)" % (rahmen, box[2]))
            h_ist = box[5] - box[2]
            if rahmen in spez.MENSCHEN:
                # Größe bis zum Scheitel; Haare, Hut und Helm dürfen bis 13 cm dazukommen
                if h_ist < hoehe - 0.01 or h_ist > hoehe + 0.13:
                    fehler.append("Figur %s: %.3f m hoch (Körper %.2f, mit Haaren/Hut höchstens +0,13)" % (
                        rahmen, h_ist, hoehe))
            elif abs(h_ist - hoehe) > 0.04 * hoehe:
                fehler.append("Figur %s: %.3f m hoch (soll %.2f)" % (rahmen, h_ist, hoehe))
            # mittig: der Rumpf (Requisiten in einer Hand dürfen die Gesamtbreite einseitig machen)
            schl_r = next((s for s in teile if teil_modell(s, alle_ids) == rahmen + "_rumpf"), None)
            rb = werte.get(rahmen + "_rumpf", {}).get("box")
            if schl_r and rb:
                mitte_x = (rb[0] + rb[3]) / 2 + teile[schl_r][0]
                if abs(mitte_x) > 0.02:
                    fehler.append("Figur %s: Rumpf nicht mittig in X (%.3f)" % (rahmen, mitte_x))
            summe = sum(werte[m]["dreiecke"] for m in soll)
            if summe > grenze:
                fehler.append("Figur %s: %d Dreiecke zusammen (höchstens %d)" % (rahmen, summe, grenze))
        elif hat_rad and abs(box[2]) > 0.0015:
            fehler.append("%s mit Rädern: steht nicht auf Z = 0 (Unterkante %.4f)" % (rahmen, box[2]))
    return fehler


def repo_pruefen(repo=None):
    """Liest alle vorhandenen Modell-Dateien und andockpunkte.json und prüft alles."""
    repo = repo or REPO
    gesamt, dateien, modelle = [], {}, {}
    for datei in spez.DATEIEN + sorted(f for f in os.listdir(repo) if f.startswith("models_unbekannt")):
        pfad = os.path.join(repo, datei)
        if not os.path.exists(pfad):
            continue
        try:
            daten, nbytes = _lesen(pfad)
        except (OSError, ValueError) as e:
            gesamt.append("%s: nicht lesbar (%s)" % (datei, e))
            continue
        if set(daten) != {"version", "spiel", "models"} or daten.get("version") != 1 or daten.get("spiel") != "tycoon":
            gesamt.append("%s: Kopf muss genau version 1, spiel „tycoon“ und models sein" % datei)
        ms = daten.get("models", {})
        if len(ms) > spez.MAX_MODELLE_PRO_DATEI:
            gesamt.append("%s: %d Modelle (höchstens %d)" % (datei, len(ms), spez.MAX_MODELLE_PRO_DATEI))
        if nbytes > spez.MAX_JSON_BYTES:
            gesamt.append("%s: %.2f MB (höchstens 3 MB)" % (datei, nbytes / 1e6))
        for mid, m in ms.items():
            if mid in modelle:
                gesamt.append("%s: steht in zwei Dateien" % mid)
            if mid in spez.SPEZ and spez.SPEZ[mid]["datei"] != datei:
                gesamt.append("%s: steht in %s, gehört nach %s" % (mid, datei, spez.SPEZ[mid]["datei"]))
            modelle[mid] = m
        dateien[datei] = {"modelle": len(ms), "bytes": nbytes}
    punkte = {}
    for name in ("andockpunkte.json", "andockpunkte_menschen.json"):
        pfad = os.path.join(repo, name)
        if os.path.exists(pfad):
            try:
                p_, _ = _lesen(pfad)
            except (OSError, ValueError) as e:
                gesamt.append("%s: nicht lesbar (%s)" % (name, e))
                continue
            for r in p_:
                if r in punkte:
                    gesamt.append("%s: Rahmen %s steht schon in einer anderen Andockpunkte-Datei" % (name, r))
            punkte.update(p_)
    rahmen = set(punkte) if isinstance(punkte, dict) else set()
    ergebnisse = {mid: modell_pruefen(mid, m, rahmen) for mid, m in modelle.items()}
    werte = {mid: e[2] for mid, e in ergebnisse.items() if e[2]}
    gesamt += punkte_pruefen(punkte, werte)
    for d, info in dateien.items():
        info["dreiecke"] = sum(werte[m]["dreiecke"] for m in werte if spez.SPEZ.get(m, {}).get("datei") == d)
    fehlen = [mid for mid in spez.REIHENFOLGE if mid not in modelle]
    zeilen = ["%s: %d Modelle, %d Dreiecke, %.2f MB" % (d, i["modelle"], i["dreiecke"], i["bytes"] / 1e6)
              for d, i in dateien.items()]
    return {
        "dateien": dateien, "punkte": punkte,
        "fehler": {mid: e[0] for mid, e in ergebnisse.items() if e[0]},
        "hinweise": {mid: e[1] for mid, e in ergebnisse.items() if e[1]},
        "werte": werte, "gesamt": gesamt, "fehlen": fehlen,
        "zusammenfassung": "\n".join(zeilen + ["noch offen: %d von %d" % (len(fehlen), len(spez.REIHENFOLGE))]),
        "modelle": modelle,
    }


def _de(x, n=2):
    return ("%.*f" % (n, x)).replace(".", ",")


def groesse_text(gr):
    st = 3 if min(gr) < 0.1 else 2
    return " × ".join(_de(g, st) for g in gr)


def tabelle(erg):
    zeilen = ["| Modell | Datei | Dreiecke | max | Größe B × T × H (m) | Prüfung |", "|---|---|---:|---:|---|---|"]
    for mid in spez.REIHENFOLGE:
        if mid not in erg["modelle"]:
            continue
        w = erg["werte"].get(mid, {})
        f = erg["fehler"].get(mid)
        zeilen.append("| `%s` | %s | %d | %d | %s | %s |" % (
            mid, spez.SPEZ[mid]["datei"], w.get("dreiecke", 0), spez.SPEZ[mid]["max"],
            groesse_text(w.get("groesse", [0, 0, 0])), "ok" if not f else "**" + "; ".join(f) + "**"))
    return "\n".join(zeilen)


def main(argv):
    erg = repo_pruefen(REPO)
    print(tabelle(erg))
    print()
    print(erg["zusammenfassung"])
    for mid, h in erg["hinweise"].items():
        print("Hinweis %s: %s" % (mid, "; ".join(h)))
    for g in erg["gesamt"]:
        print("FEHLER:", g)
    for mid, f in erg["fehler"].items():
        print("FEHLER %s: %s" % (mid, "; ".join(f)))
    return 1 if (erg["fehler"] or erg["gesamt"]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
