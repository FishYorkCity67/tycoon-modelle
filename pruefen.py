#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Byte Tycoon – prüft alle Dateien dieses Repos gegen die Regeln, ohne Blender und ohne Zusatzpakete:

    python3 pruefen.py            # gibt jeden Fehler aus und endet mit 1, sonst eine Zeile „alles in Ordnung“

Geprüft werden:
  * models*.json        Grundformat (version, spiel, ids, teile, mat, farbe, emit, pos, nor, uv, idx),
                        neue Felder (rolle, ao), Grenzen (Dreiecke, Teile, Modelle und MB pro Datei),
                        doppelte ids über alle Dateien, entartete und gekippte Dreiecke,
                        waagerechte spiegelnde Böden (fliese, marmor, wasser)
  * models/<id>.json    Einzeldateien müssen dem Modell in der Sammeldatei entsprechen
  * andockpunkte*.json  höchstens 16 Punkte pro Rahmen, Schlüssel bis 32 Zeichen, Meter mit |v| ≤ 8
  * Menschen            je Figur 6 Teilmodelle und 14 Andockpunkte, Dreiecke pro Teil und Figur,
                        rolle/mat für Haut und Haare, Größe und Stand auf dem Boden
  * animationen.json    Namen, fps, Bildzahl, Kanäle, Quaternionen, becken_pos, schritt_m, Knie/Ellbogen
  * texturen/           512×512-JPGs bis 150 KB, drei pro Material, texturen.json passend dazu
"""
import glob
import json
import math
import os
import re
import struct
import sys

REPO = os.path.dirname(os.path.abspath(__file__))

MATERIALIEN = ("holz", "metall", "lack", "plastik", "keramik", "chrom", "stoff", "pflanze", "glas",
               "leuchtend", "schild", "stein", "beton", "essen", "gold",
               "spiegel", "wasser", "fliese", "marmor", "asphalt", "gummi", "leder", "haut", "haare")
ROLLEN = ("haut", "haare", "oberteil", "hose", "schuhe", "akzent")
TEIL_FELDER = {"mat", "farbe", "emit", "pos", "nor", "uv", "idx", "rolle", "ao"}
SPIEGELND = ("fliese", "marmor", "wasser")

ID_MUSTER = re.compile(r"^[a-z0-9_]{1,24}$")
SCHLUESSEL_MUSTER = re.compile(r"^[a-z0-9_]{1,32}$")
FARBE_MUSTER = re.compile(r"^#[0-9a-f]{6}$")

MAX_TEILE = 8
MAX_DREIECKE = 2500
MAX_MODELLE_DATEI = 130
MAX_BYTES_DATEI = 3 * 1000 * 1000
MAX_ECKEN_TEIL = 65000
POS_MAX = 6000
MAX_PUNKTE_RAHMEN = 16
PUNKT_MAX_M = 8.0

# Menschen
MENSCH_TEILE = {"kopf": 900, "rumpf": 900, "arm_l": 300, "arm_r": 300, "bein_l": 300, "bein_r": 300}
MENSCH_FIGUR_MAX = 3000
MENSCH_PUNKTE = ("kopf", "rumpf", "arm_l", "arm_r", "bein_l", "bein_r", "knie_l", "knie_r",
                 "ellbogen_l", "ellbogen_r", "taille", "hand_l", "hand_r", "auge")
# Größen aus der Vorgabe (Scheitel; Haare, Hut oder Helm dürfen bis 13 cm darüber reichen)
MENSCH_GROESSE = {"spieler1": 1.78, "spieler2": 1.78, "spieler3": 1.78, "spieler4": 1.78,
                  "kunde_normal": 1.76, "kunde_kind": 1.25, "kunde_rentner": 1.70, "kundin": 1.66}

# Animationen
KANAELE_QUAT = ("becken", "taille", "hals", "huefte_l", "knie_l", "huefte_r", "knie_r",
                "schulter_l", "ellbogen_l", "schulter_r", "ellbogen_r")
KANAELE = ("becken_pos",) + KANAELE_QUAT

# Texturen
TEXTUR_MATERIALIEN = ("holz", "stein", "beton", "asphalt", "stoff", "fliese", "marmor", "metall", "leder", "pflanze")
TEXTUR_ARTEN = ("farbe", "normal", "rau")
TEXTUR_MAX_BYTES = 150 * 1024


class Bericht:
    def __init__(self):
        self.fehler = []
        self.zahlen = {}

    def f(self, wo, text):
        self.fehler.append("%s: %s" % (wo, text))


def ist_int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def ist_zahl(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def json_laden(pfad, b):
    try:
        with open(pfad, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        b.f(os.path.relpath(pfad, REPO), "kein gültiges JSON (%s)" % e)
        return None


# ------------------------------------------------------------------------------------------------
# Modelle
# ------------------------------------------------------------------------------------------------

def teil_pruefen(wo, t, b, mensch):
    """Prüft ein Teil; gibt (Dreiecke, Ecken als Liste von (x, y, z) in mm) zurück."""
    if not isinstance(t, dict):
        b.f(wo, "Teil ist kein Objekt")
        return 0, []
    fremd = set(t) - TEIL_FELDER
    if fremd:
        b.f(wo, "unbekannte Felder %s" % sorted(fremd))
    for k in ("mat", "farbe", "emit", "pos", "nor", "uv", "idx"):
        if k not in t:
            b.f(wo, "Feld %s fehlt" % k)
            return 0, []
    mat = t["mat"]
    if mat not in MATERIALIEN:
        b.f(wo, "unbekanntes Material %r" % (mat,))
    if not isinstance(t["farbe"], str) or not FARBE_MUSTER.match(t["farbe"]):
        b.f(wo, "farbe %r ist nicht #rrggbb" % (t["farbe"],))
    emit = t["emit"]
    if not ist_zahl(emit) or not 0 <= emit <= 3:
        b.f(wo, "emit %r nicht in 0–3" % (emit,))
    elif emit > 0 and mat != "leuchtend":
        b.f(wo, "emit > 0, aber Material %s (nur leuchtend darf leuchten)" % mat)
    pos, nor, uv, idx = t["pos"], t["nor"], t["uv"], t["idx"]
    for name, liste in (("pos", pos), ("nor", nor), ("uv", uv), ("idx", idx)):
        if not isinstance(liste, list) or not all(ist_int(v) for v in liste):
            b.f(wo, "%s muss eine Liste ganzer Zahlen sein" % name)
            return 0, []
    if len(pos) % 3 or not pos:
        b.f(wo, "pos: Länge %d ist kein Vielfaches von 3" % len(pos))
        return 0, []
    nv = len(pos) // 3
    if nv > MAX_ECKEN_TEIL:
        b.f(wo, "%d Ecken (höchstens %d pro Teil)" % (nv, MAX_ECKEN_TEIL))
    if max(pos) > POS_MAX or min(pos) < -POS_MAX:
        b.f(wo, "pos außerhalb −6000…6000 mm (%d … %d)" % (min(pos), max(pos)))
    if len(nor) != len(pos):
        b.f(wo, "nor hat %d Werte, erwartet %d (eine Normale pro Ecke)" % (len(nor), len(pos)))
        return 0, []
    if nor and (max(nor) > 127 or min(nor) < -127):
        b.f(wo, "nor außerhalb −127…127")
    if len(uv) != 2 * nv:
        b.f(wo, "uv hat %d Werte, erwartet %d (2 pro Ecke)" % (len(uv), 2 * nv))
    if len(idx) % 3 or not idx:
        b.f(wo, "idx: Länge %d ist kein Vielfaches von 3" % len(idx))
        return 0, []
    if max(idx) >= nv or min(idx) < 0:
        b.f(wo, "idx verweist auf Ecken außerhalb 0…%d" % (nv - 1))
        return 0, []
    if "rolle" in t:
        if not mensch:
            b.f(wo, "rolle gibt es nur bei Menschen")
        elif t["rolle"] not in ROLLEN:
            b.f(wo, "rolle %r nicht in %s" % (t["rolle"], ", ".join(ROLLEN)))
    if mensch and mat in ("haut", "haare") and t.get("rolle") != mat:
        b.f(wo, "Material %s braucht rolle %s" % (mat, mat))
    if "ao" in t:
        ao = t["ao"]
        if not isinstance(ao, list) or not all(ist_int(v) and 0 <= v <= 255 for v in ao):
            b.f(wo, "ao muss ganze Zahlen 0–255 enthalten")
        elif len(ao) != nv:
            b.f(wo, "ao hat %d Werte, erwartet %d (einer pro Ecke)" % (len(ao), nv))
    P = [(pos[3 * i], pos[3 * i + 1], pos[3 * i + 2]) for i in range(nv)]
    N = [(nor[3 * i], nor[3 * i + 1], nor[3 * i + 2]) for i in range(nv)]
    entartet = gekippt = schraeg = 0
    for j in range(0, len(idx), 3):
        a, c1, c2 = idx[j], idx[j + 1], idx[j + 2]
        A, B, C = P[a], P[c1], P[c2]
        u = (B[0] - A[0], B[1] - A[1], B[2] - A[2])
        v = (C[0] - A[0], C[1] - A[1], C[2] - A[2])
        g = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if g == (0, 0, 0):
            entartet += 1
            continue
        if N[a] == N[c1] == N[c2]:
            n = N[a]
            if g[0] * n[0] + g[1] * n[1] + g[2] * n[2] < 0:
                gekippt += 1
        if mat in SPIEGELND:
            lg = math.sqrt(g[0] ** 2 + g[1] ** 2 + g[2] ** 2)
            if abs(g[2]) > 0.95 * lg and not (A[2] == B[2] == C[2]):
                schraeg += 1
    if entartet:
        b.f(wo, "%d entartete Dreiecke (ohne Fläche)" % entartet)
    if gekippt:
        b.f(wo, "%d flache Dreiecke mit Umlaufsinn gegen die Normale (nicht CCW von außen)" % gekippt)
    if schraeg:
        b.f(wo, "%d fast waagerechte %s-Dreiecke sind nicht exakt waagerecht" % (schraeg, mat))
    return len(idx) // 3, P


def modelle_pruefen(b):
    dateien = sorted(os.path.basename(p) for p in glob.glob(os.path.join(REPO, "models*.json")))
    alle = {}           # id → (datei, modell)
    tris = {}
    boxen = {}
    for datei in dateien:
        pfad = os.path.join(REPO, datei)
        groesse = os.path.getsize(pfad)
        if groesse > MAX_BYTES_DATEI:
            b.f(datei, "%.2f MB (höchstens 3 MB pro Datei – zweite Datei anlegen)" % (groesse / 1e6))
        d = json_laden(pfad, b)
        if d is None:
            continue
        if not isinstance(d, dict) or d.get("version") != 1 or d.get("spiel") != "tycoon" \
                or not isinstance(d.get("models"), dict):
            b.f(datei, 'Kopf muss {"version": 1, "spiel": "tycoon", "models": {…}} sein')
            continue
        fremd = set(d) - {"version", "spiel", "models"}
        if fremd:
            b.f(datei, "unbekannte Felder %s" % sorted(fremd))
        if len(d["models"]) > MAX_MODELLE_DATEI:
            b.f(datei, "%d Modelle (höchstens %d pro Datei)" % (len(d["models"]), MAX_MODELLE_DATEI))
        mensch_datei = datei.startswith("models_menschen")
        for mid, m in d["models"].items():
            wo = "%s/%s" % (datei, mid)
            if not ID_MUSTER.match(mid):
                b.f(wo, "id muss aus a–z, 0–9 und _ bestehen, höchstens 24 Zeichen")
            if mid in alle:
                b.f(wo, "id kommt doppelt vor (auch in %s)" % alle[mid][0])
                continue
            alle[mid] = (datei, m)
            if not isinstance(m, dict) or not isinstance(m.get("teile"), list):
                b.f(wo, "Modell braucht eine Liste teile")
                continue
            if set(m) - {"teile"}:
                b.f(wo, "unbekannte Felder %s" % sorted(set(m) - {"teile"}))
            if not 1 <= len(m["teile"]) <= MAX_TEILE:
                b.f(wo, "%d Teile (1–%d)" % (len(m["teile"]), MAX_TEILE))
            summe = 0
            mn, mx = [1e9] * 3, [-1e9] * 3
            for i, t in enumerate(m["teile"]):
                n, P = teil_pruefen("%s teil %d (%s)" % (wo, i, t.get("mat") if isinstance(t, dict) else "?"),
                                    t, b, mensch_datei)
                summe += n
                for p in P:
                    for k in range(3):
                        mn[k] = min(mn[k], p[k])
                        mx[k] = max(mx[k], p[k])
            if summe > MAX_DREIECKE:
                b.f(wo, "%d Dreiecke (höchstens %d pro Modell)" % (summe, MAX_DREIECKE))
            tris[mid] = summe
            boxen[mid] = (mn, mx)
    # Einzeldateien in models/
    for pfad in sorted(glob.glob(os.path.join(REPO, "models", "*.json"))):
        mid = os.path.basename(pfad)[:-5]
        wo = "models/%s.json" % mid
        if mid not in alle:
            b.f(wo, "Einzeldatei ohne Modell in einer Sammeldatei")
            continue
        d = json_laden(pfad, b)
        if d is None:
            continue
        if d.get("models") != {mid: alle[mid][1]}:
            b.f(wo, "weicht vom Modell in %s ab" % alle[mid][0])
    b.zahlen["modelle"] = len(alle)
    b.zahlen["dateien"] = len(dateien)
    b.zahlen["dreiecke"] = sum(tris.values())
    return alle, tris, boxen


# ------------------------------------------------------------------------------------------------
# Andockpunkte und Menschen
# ------------------------------------------------------------------------------------------------

def punkte_pruefen(b, alle):
    rahmen_alle = {}
    for pfad in sorted(glob.glob(os.path.join(REPO, "andockpunkte*.json"))):
        datei = os.path.basename(pfad)
        d = json_laden(pfad, b)
        if d is None:
            continue
        if not isinstance(d, dict):
            b.f(datei, "muss ein Objekt {rahmen: {schluessel: [x, y, z]}} sein")
            continue
        for rahmen, punkte in d.items():
            wo = "%s/%s" % (datei, rahmen)
            if rahmen in rahmen_alle:
                b.f(wo, "Rahmen kommt doppelt vor (auch in %s)" % rahmen_alle[rahmen][0])
                continue
            if not SCHLUESSEL_MUSTER.match(rahmen):
                b.f(wo, "Rahmenname muss aus a–z, 0–9 und _ bestehen")
            if not isinstance(punkte, dict):
                b.f(wo, "Punkte müssen ein Objekt sein")
                continue
            rahmen_alle[rahmen] = (datei, punkte)
            if len(punkte) > MAX_PUNKTE_RAHMEN:
                b.f(wo, "%d Punkte (höchstens %d pro Rahmen)" % (len(punkte), MAX_PUNKTE_RAHMEN))
            for k, v in punkte.items():
                if not SCHLUESSEL_MUSTER.match(k):
                    b.f(wo, "Schlüssel %r: a–z, 0–9 und _, höchstens 32 Zeichen" % k)
                if not isinstance(v, list) or len(v) != 3 or not all(ist_zahl(x) for x in v):
                    b.f(wo, "%s: braucht [x, y, z] in Metern" % k)
                elif max(abs(x) for x in v) > PUNKT_MAX_M:
                    b.f(wo, "%s: %s liegt weiter als 8 m weg (Meter, nicht mm?)" % (k, v))
    b.zahlen["rahmen"] = len(rahmen_alle)
    return rahmen_alle


def menschen_pruefen(b, alle, tris, boxen, rahmen_alle):
    figuren = set()
    for mid, (datei, _) in alle.items():
        if datei.startswith("models_menschen"):
            for teil in MENSCH_TEILE:
                if mid.endswith("_" + teil):
                    figuren.add(mid[:-len(teil) - 1])
    for rahmen, (datei, _) in rahmen_alle.items():
        if datei == "andockpunkte_menschen.json":
            figuren.add(rahmen)
    for fig in sorted(figuren):
        wo = "Mensch %s" % fig
        fehlt = [t for t in MENSCH_TEILE if "%s_%s" % (fig, t) not in alle]
        if fehlt:
            b.f(wo, "Teilmodelle fehlen: %s" % ", ".join(fehlt))
            continue
        falsch = [t for t in MENSCH_TEILE if not alle["%s_%s" % (fig, t)][0].startswith("models_menschen")]
        if falsch:
            b.f(wo, "Teile nicht in models_menschen*.json: %s" % ", ".join(falsch))
        summe = 0
        for t, grenze in MENSCH_TEILE.items():
            n = tris["%s_%s" % (fig, t)]
            summe += n
            if n > grenze:
                b.f(wo, "%s hat %d Dreiecke (höchstens %d)" % (t, n, grenze))
        if summe > MENSCH_FIGUR_MAX:
            b.f(wo, "%d Dreiecke (höchstens %d pro Figur)" % (summe, MENSCH_FIGUR_MAX))
        kopf = alle["%s_kopf" % fig][1]
        if not any(isinstance(t, dict) and t.get("rolle") == "haut" for t in kopf.get("teile", [])):
            b.f(wo, "Kopf ohne Teil mit rolle haut")
        if fig not in rahmen_alle:
            b.f(wo, "kein Rahmen in andockpunkte_menschen.json")
            continue
        datei, punkte = rahmen_alle[fig]
        if datei != "andockpunkte_menschen.json":
            b.f(wo, "Rahmen steht in %s statt andockpunkte_menschen.json" % datei)
        fehlt = ["%s_%s" % (fig, k) for k in MENSCH_PUNKTE if "%s_%s" % (fig, k) not in punkte]
        if fehlt:
            b.f(wo, "Andockpunkte fehlen: %s" % ", ".join(fehlt))
            continue
        # zusammengesetzt: Teil (mm, relativ zum Gelenk) + Gelenkpunkt (m)
        zmin, zmax = 1e9, -1e9
        for t in MENSCH_TEILE:
            mn, mx = boxen["%s_%s" % (fig, t)]
            g = punkte["%s_%s" % (fig, t)]
            zmin = min(zmin, mn[2] / 1000.0 + g[2])
            zmax = max(zmax, mx[2] / 1000.0 + g[2])
        if abs(zmin) > 0.002:
            b.f(wo, "steht nicht auf dem Boden (Unterkante %.3f m)" % zmin)
        h = zmax - zmin
        soll = MENSCH_GROESSE.get(fig)
        if soll is not None:
            if not soll - 0.01 <= h <= soll + 0.13:
                b.f(wo, "%.3f m hoch, soll %.2f m (Haare/Hut bis +0,13)" % (h, soll))
        elif not 1.0 <= h <= 2.1:
            b.f(wo, "%.3f m hoch – unplausibel" % h)
        p = {k: punkte["%s_%s" % (fig, k)] for k in MENSCH_PUNKTE}
        if not (p["knie_l"][2] < p["bein_l"][2] < p["taille"][2] < p["arm_l"][2] < p["auge"][2]):
            b.f(wo, "Andockpunkte in falscher Höhenfolge (Knie < Hüfte < Taille < Schulter < Auge)")
        if not (p["arm_l"][0] > 0 > p["arm_r"][0] and p["bein_l"][0] > 0 > p["bein_r"][0]):
            b.f(wo, "links muss +X sein (arm_l/bein_l mit x > 0)")
    b.zahlen["menschen"] = len(figuren)


# ------------------------------------------------------------------------------------------------
# Animationen
# ------------------------------------------------------------------------------------------------

def _achse_winkel(q):
    w, x, y, z = q
    s = math.sqrt(x * x + y * y + z * z)
    winkel = 2 * math.degrees(math.atan2(s, abs(w)))
    if s < 1e-9:
        return 0.0, (1.0, 0.0, 0.0)
    sg = 1.0 if w >= 0 else -1.0
    return winkel, (sg * x / s, sg * y / s, sg * z / s)


def animationen_pruefen(b):
    pfad = os.path.join(REPO, "animationen.json")
    if not os.path.exists(pfad):
        return
    d = json_laden(pfad, b)
    if d is None:
        return
    wo0 = "animationen.json"
    if d.get("version") != 1 or d.get("spiel") != "tycoon" or not isinstance(d.get("animationen"), dict):
        b.f(wo0, 'Kopf muss {"version": 1, "spiel": "tycoon", "huefte_hoehe_m": …, "animationen": {…}} sein')
        return
    if not ist_zahl(d.get("huefte_hoehe_m")) or not 0.3 < d["huefte_hoehe_m"] < 1.5:
        b.f(wo0, "huefte_hoehe_m fehlt oder ist unplausibel")
    fremd = set(d) - {"version", "spiel", "huefte_hoehe_m", "animationen"}
    if fremd:
        b.f(wo0, "unbekannte Felder %s" % sorted(fremd))
    for name, a in d["animationen"].items():
        wo = "%s/%s" % (wo0, name)
        if not ID_MUSTER.match(name):
            b.f(wo, "Name muss wie eine id sein (a–z, 0–9, _, höchstens 24 Zeichen)")
        if not isinstance(a, dict):
            b.f(wo, "muss ein Objekt sein")
            continue
        fremd = set(a) - {"fps", "schleife", "schritt_m", "kanaele"}
        if fremd:
            b.f(wo, "unbekannte Felder %s" % sorted(fremd))
        if not ist_int(a.get("fps")) or not 10 <= a["fps"] <= 60:
            b.f(wo, "fps %r nicht in 10–60" % (a.get("fps"),))
        if not isinstance(a.get("schleife"), bool):
            b.f(wo, "schleife muss true oder false sein")
        if "schritt_m" in a:
            if not a.get("schleife"):
                b.f(wo, "schritt_m nur bei Schleifen")
            if not ist_zahl(a["schritt_m"]) or not 0.3 <= a["schritt_m"] <= 4:
                b.f(wo, "schritt_m %r nicht in 0,3–4" % (a["schritt_m"],))
        k = a.get("kanaele")
        if not isinstance(k, dict) or not k:
            b.f(wo, "kanaele fehlen")
            continue
        fremd = set(k) - set(KANAELE)
        if fremd:
            b.f(wo, "unbekannte Kanäle %s" % sorted(fremd))
        laengen = {len(v) for v in k.values() if isinstance(v, list)}
        if len(laengen) != 1:
            b.f(wo, "Kanäle unterschiedlich lang: %s" % sorted(laengen))
            continue
        n = laengen.pop()
        if not 2 <= n <= 240:
            b.f(wo, "%d Bilder (2–240)" % n)
        for kn, werte in k.items():
            if kn not in KANAELE:
                continue
            dim = 3 if kn == "becken_pos" else 4
            for i, v in enumerate(werte):
                if not isinstance(v, list) or len(v) != dim or not all(ist_zahl(x) for x in v):
                    b.f(wo, "%s Bild %d: braucht %d Zahlen" % (kn, i, dim))
                    break
                if any(abs(x - round(x, 4)) > 1e-9 for x in v):
                    b.f(wo, "%s Bild %d: mehr als 4 Nachkommastellen" % (kn, i))
                    break
                if dim == 3:
                    if math.sqrt(sum(x * x for x in v)) > 1.5:
                        b.f(wo, "becken_pos Bild %d: %.2f m weg (höchstens 1,5)" % (i, math.sqrt(sum(x * x for x in v))))
                        break
                    continue
                lq = math.sqrt(sum(x * x for x in v))
                if abs(lq - 1) > 0.01:
                    b.f(wo, "%s Bild %d: Quaternion hat Länge %.4f" % (kn, i, lq))
                    break
                if kn.startswith(("knie", "ellbogen")):
                    winkel, ach = _achse_winkel(v)
                    if winkel < 3.0:
                        continue
                    ab = math.degrees(math.acos(min(1.0, abs(ach[0]))))
                    if ab > 5.5:
                        b.f(wo, "%s Bild %d: dreht %.1f° neben der X-Achse (höchstens 5°)" % (kn, i, ab))
                        break
                    # Knie beugen nach hinten (+X-Drehung), Ellbogen nach vorn (−X-Drehung)
                    if kn.startswith("knie") and ach[0] < 0 or kn.startswith("ellbogen") and ach[0] > 0:
                        b.f(wo, "%s Bild %d: beugt in die falsche Richtung (%.0f°)" % (kn, i, winkel))
                        break
    b.zahlen["animationen"] = len(d["animationen"])


# ------------------------------------------------------------------------------------------------
# Texturen
# ------------------------------------------------------------------------------------------------

def jpg_groesse(pfad):
    """(Breite, Höhe) aus dem SOF-Kopf eines JPGs oder None."""
    with open(pfad, "rb") as f:
        daten = f.read()
    if daten[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(daten):
        if daten[i] != 0xFF:
            i += 1
            continue
        marke = daten[i + 1]
        if marke in (0xD8, 0x01) or 0xD0 <= marke <= 0xD7 or marke == 0xFF:
            i += 1 if marke == 0xFF else 2
            continue
        laenge = struct.unpack(">H", daten[i + 2:i + 4])[0]
        if marke in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h, w = struct.unpack(">HH", daten[i + 5:i + 9])
            return w, h
        i += 2 + laenge
    return None


def texturen_pruefen(b):
    ordner = os.path.join(REPO, "texturen")
    if not os.path.isdir(ordner):
        return
    d = json_laden(os.path.join(ordner, "texturen.json"), b) if os.path.exists(
        os.path.join(ordner, "texturen.json")) else None
    if d is None:
        b.f("texturen", "texturen/texturen.json fehlt")
        return
    if d.get("version") != 1 or not isinstance(d.get("texturen"), dict):
        b.f("texturen/texturen.json", 'muss {"version": 1, "texturen": {…}} sein')
        return
    for mat, e in d["texturen"].items():
        wo = "texturen/texturen.json/%s" % mat
        if mat not in MATERIALIEN:
            b.f(wo, "unbekanntes Material")
        if not isinstance(e, dict) or set(e) != {"meter", "staerke"}:
            b.f(wo, "braucht genau meter und staerke")
            continue
        if not ist_zahl(e["meter"]) or not 0.1 <= e["meter"] <= 4:
            b.f(wo, "meter %r nicht in 0,1–4" % (e["meter"],))
        if not ist_zahl(e["staerke"]) or not 0 <= e["staerke"] <= 1:
            b.f(wo, "staerke %r nicht in 0–1" % (e["staerke"],))
        for art in TEXTUR_ARTEN:
            pfad = os.path.join(ordner, "%s_%s.jpg" % (mat, art))
            if not os.path.exists(pfad):
                b.f(wo, "%s_%s.jpg fehlt" % (mat, art))
    for mat in TEXTUR_MATERIALIEN:
        if mat not in d["texturen"]:
            b.f("texturen/texturen.json", "Eintrag für %s fehlt" % mat)
    for pfad in sorted(glob.glob(os.path.join(ordner, "*"))):
        name = os.path.basename(pfad)
        if name == "texturen.json":
            continue
        m = re.match(r"^([a-z]+)_(farbe|normal|rau)\.jpg$", name)
        if not m:
            b.f("texturen/" + name, "unerwartete Datei (nur <mat>_farbe/normal/rau.jpg und texturen.json)")
            continue
        if m.group(1) not in d["texturen"]:
            b.f("texturen/" + name, "Material fehlt in texturen.json")
        if os.path.getsize(pfad) > TEXTUR_MAX_BYTES:
            b.f("texturen/" + name, "%d KB (höchstens 150 KB)" % (os.path.getsize(pfad) // 1024))
        g = jpg_groesse(pfad)
        if g is None:
            b.f("texturen/" + name, "kein JPG")
        elif g != (512, 512):
            b.f("texturen/" + name, "%d×%d statt 512×512" % g)
    b.zahlen["texturen"] = len(d["texturen"])


def main():
    b = Bericht()
    alle, tris, boxen = modelle_pruefen(b)
    rahmen = punkte_pruefen(b, alle)
    menschen_pruefen(b, alle, tris, boxen, rahmen)
    animationen_pruefen(b)
    texturen_pruefen(b)
    for f in b.fehler:
        print("FEHLER", f)
    z = b.zahlen
    teile = ["%d Modelle in %d Dateien" % (z.get("modelle", 0), z.get("dateien", 0)),
             "%d Dreiecke" % z.get("dreiecke", 0), "%d Rahmen" % z.get("rahmen", 0),
             "%d Menschen" % z.get("menschen", 0)]
    if "animationen" in z:
        teile.append("%d Animationen" % z["animationen"])
    if "texturen" in z:
        teile.append("%d Texturen" % z["texturen"])
    if b.fehler:
        print("pruefen.py: %d Fehler (%s)" % (len(b.fehler), ", ".join(teile)))
        return 1
    print("pruefen.py: alles in Ordnung (%s)" % ", ".join(teile))
    return 0


if __name__ == "__main__":
    sys.exit(main())
