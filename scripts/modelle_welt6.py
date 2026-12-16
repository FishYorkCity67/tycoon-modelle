# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 6: Fabrik und Wolkenkratzer (Fabrikhallen-Stück, Fließband gerade und Kurve, Roboterarm mit
vier Gelenkteilen, Gabelstapler mit Gabel, Europalette, Koffer-Lkw mit Rädern, Laderampe, Hochhaus aus Eingang,
Etage und Dach).

Fabrikhalle: ein Stück ist 11,6 m breit (X) und 6 m tief, mit Sheddach (zwei Zähne, Oberlichter nach hinten +Y).
Die Stirnseiten ±X sind offen; Stücke werden im Abstand 11,6 m in X aneinandergereiht und ergeben eine lange
Halle. Nichts ragt über ±5,80 m hinaus.

Fließbänder: Bandoberkante 0,865 m, Band 0,60 m breit, Führungsleisten bis 0,95 m. Das gerade Stück läuft entlang
Y (2 m, Enden bei y = ±1). Die Kurve füllt genau ein Feld von 2 × 2 m: Einlauf an der Kante −Y bei x = 0, Auslauf
an der Kante +X bei y = 0 (Mittellinie Radius 1 m um die Ecke +X/−Y). So passen gerade Stücke und Kurven im
2-m-Raster aneinander.

Roboterarm: Sockel (Rahmen) und vier Teile, alle in Ruhelage im Raum des Sockels gebaut. Kette: Sockel →
Drehteil (dreht um Z) → Oberarm (Schulter, dreht um X, in Ruhe senkrecht) → Unterarm (Ellbogen, dreht um X,
in Ruhe waagrecht nach vorne) → Greifer (Handgelenk, dreht um X, zeigt in Ruhe nach unten).

Gabelstapler: steht auf eigenen Rädern; die Gabel (Gabelträger mit Lastschutzgitter) ist ein Andockteil und
gleitet am Mast in Z. Lkw: Koffer-Lkw ohne Räder (lkw_rad vorne einfach, hinten Zwillingsreifen), schwebt wie
die Autos; die Kofferseiten sind Schild-Flächen (UV 0–1) für ein Logo.

Hochhaus: Stockwerk-Stücke 11,6 × 11,6 m. Eingang (3 m) unten, beliebig viele Etagen (3 m) darüber, oben das
Dach mit Hubschrauberlandeplatz und einem leeren Schild (Material schild, UV 0–1) für den Spielernamen.
Fassade: Glas zwischen Stahlschwertern im Raster 1,45 m, dunkles Brüstungsband an jeder Geschossdecke.
"""
import math

import bau
import teile
from bau import V, modell
from modelle_verkehr import _band, achshoehe, autorad, blatt, radlauf, seitenkoerper, text_hinten  # noqa: F401


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


DECAL = 0.010          # Abstand von Aufklebern auf großen Flächen
GELB = "#d9a82c"       # Warnfarbe


def warnstreifen(m, achse, wert, richtung, ua, ub, va, vb, mat, breite=0.10):
    """Schräge Streifen (45°, Abstand 2 × breite) auf dem Rechteck ua…ub × va…vb einer achsparallelen Ebene
    (u, v wie bei teile.ebene). Den gelben Grund baut der Aufrufer."""
    rechteck = [(ua, va), (ub, va), (ub, vb), (ua, vb)]
    h = vb - va
    c = ua - h
    while c < ub:
        para = [(c, va), (c + breite, va), (c + breite + h, vb), (c + h, vb)]
        s = teile._schneiden(para, rechteck)
        if len(s) >= 3:
            s = teile._putzen(s)
            if s:
                teile.ebene(m, s, mat, achse, wert, richtung)
        c += 2 * breite


def bogen(mitte, r, w0, w1, n, z=0.0):
    """Punkte auf einem Kreisbogen (Winkel in Grad, von w0 nach w1)."""
    return [kreispunkt(mitte, r, w0 + (w1 - w0) * k / n, z) for k in range(n + 1)]


def kreispunkt(mitte, r, w, z=0.0):
    return (mitte[0] + r * math.cos(math.radians(w)), mitte[1] + r * math.sin(math.radians(w)), z)


# ------------------------------------------------------------------------------
# Fabrikhalle
# ------------------------------------------------------------------------------

F_X, F_Y = 5.80, 3.00              # halbe Außenmaße
F_W = 0.25                         # Wanddicke
F_TRAUFE, F_FIRST = 4.60, 5.90     # Oberkante der Längswände, Spitzen der Sheds
F_SOCKEL = 1.00
F_BAND = (3.95, 4.45)              # Lichtband in beiden Längswänden
F_TOR = (-4.70, -1.10, 3.60)       # Toröffnung x0, x1, Höhe
F_TUER = (0.40, 1.40, 2.20)        # Gehtür vorne
F_NOT = (-3.50, -2.55, 2.20)       # Notausgang hinten


def _sicken(m, mat, seite, y, x0, x1, z0, z1, loecher, abstand=0.30, breite=0.03):
    """Senkrechte Sicken (dunkle Streifen) auf einer Wellblechwand, ohne die Öffnungen."""
    x = x0 + abstand / 2
    while x + breite < x1:
        stuecke = [(z0, z1)]
        for la, lb, lz0, lz1 in loecher:
            if la - breite < x < lb:
                neu = []
                for a, b in stuecke:
                    if lz1 <= a or lz0 >= b:
                        neu.append((a, b))
                        continue
                    if lz0 > a:
                        neu.append((a, lz0))
                    if lz1 < b:
                        neu.append((lz1, b))
                stuecke = neu
        for a, b in stuecke:
            if b - a > 0.05:
                m.rf(seite, y, (x, x + breite), (a, b), mat)
        x += abstand


def _laengswand(m, mt, y0, y1, loecher, seite):
    """Längswand: Betonsockel, darüber Wellblech mit Sicken und Lichtband (leuchtend, mit Pfosten)."""
    unten = [(a, b, 0.0, F_SOCKEL) for a, b, _, _ in loecher]
    oben = [(a, b, F_SOCKEL, h) for a, b, _, h in loecher] + [(-F_X + 0.25, F_X - 0.25) + F_BAND]
    teile.wand(m, -F_X, F_X, y0, y1, 0.0, F_SOCKEL, unten, mt["beton"], oben=False)
    teile.wand(m, -F_X, F_X, y0, y1, F_SOCKEL, F_TRAUFE, oben, mt["blech"], oben=False, unten=False)
    s = -1.0 if seite == "-y" else 1.0
    ya = y0 if s < 0 else y1                       # Außenseite
    yi = y1 if s < 0 else y0
    ym = (y0 + y1) / 2
    m.rf(seite, ym, (-F_X + 0.25, F_X - 0.25), F_BAND, mt["licht"])
    m.rf("+y" if s < 0 else "-y", ym - s * 0.02, (-F_X + 0.25, F_X - 0.25), F_BAND, mt["licht"])
    for k in range(9):
        x = -F_X + 0.25 + k * (2 * F_X - 0.5) / 8
        m.rf(seite, ym + s * 0.01, (x - 0.025, x + 0.025), F_BAND, mt["anthrazit"])
    _sicken(m, mt["sicke"], seite, ya + s * DECAL, -F_X, F_X, F_SOCKEL, F_BAND[0],
            [(a - 0.05, b + 0.05, 0.0, h) for a, b, _, h in loecher])
    return ya, yi


@modell("fabrikhalle")
def fabrikhalle(m):
    """Hallen-Stück mit Sheddach: Betonsockel, Wellblech mit Sicken, Lichtband, offenes Rolltor mit Rollkasten,
    Rammschutz-Pollern und Warnstreifen, Gehtür mit Vordach und Lampe, Schriftzug FABRIK; innen Betonboden mit
    gelben Fahrweg-Linien, Stützen und Unterzug an den Stirnseiten, vier Hallenstrahler."""
    mt = {"beton": M("beton", "#aca79e"), "blech": M("metall", "#9aa0a5"), "sicke": M("metall", "#757b81"),
          "anthrazit": M("lack", "#34373a"), "gelb": M("lack", GELB), "licht": M("leuchtend", "#fde9c2", emit=1.0)}
    beton, blech, sicke, anth, gelb, licht = (mt[k] for k in ("beton", "blech", "sicke", "anthrazit", "gelb",
                                                              "licht"))
    # Längswände vorne (Tor, Gehtür) und hinten (Notausgang)
    _laengswand(m, mt, -F_Y, -F_Y + F_W, [(F_TOR[0], F_TOR[1], 0.0, F_TOR[2]), (F_TUER[0], F_TUER[1], 0.0, F_TUER[2])],
                "-y")
    _laengswand(m, mt, F_Y - F_W, F_Y, [(F_NOT[0], F_NOT[1], 0.0, F_NOT[2])], "+y")
    # Boden innen und in den Öffnungen, gelbe Fahrweg-Linien, schraffierte Fläche hinter dem Tor
    yi0, yi1 = -F_Y + F_W, F_Y - F_W
    m.rf("+z", 0.0, (-F_X, F_X), (yi0, yi1), beton)
    for a, b, _ in (F_TOR, F_TUER):
        m.rf("+z", 0.0, (a, b), (-F_Y, yi0), beton)
    m.rf("+z", 0.0, (F_NOT[0], F_NOT[1]), (yi1, F_Y), beton)
    for y in (-1.45, 1.30):
        m.rf("+z", 0.004, (-F_X, F_X), (y, y + 0.10), gelb)
    warnstreifen(m, "z", 0.004, 1, F_TOR[0] + 0.1, F_TOR[1] - 0.1, yi0 + 0.05, -1.65, gelb, breite=0.12)
    # Sheddach: zwei Zähne, Dachfläche anthrazit, Untersicht hell, Oberlichter (Glas) nach hinten
    for y0 in (-F_Y, 0.0):
        y1 = y0 + 3.0
        prof = [(y0, F_TRAUFE), (y0 + F_W, F_TRAUFE), (y1 - 0.10, F_FIRST - 0.16), (y1, F_FIRST - 0.16),
                (y1, F_FIRST)]
        m.sweep([(-F_X, 0.0, 0.0), (F_X, 0.0, 0.0)], prof, blech, normale=(0.0, 0.0, 1.0),
                mats=[blech, blech, blech, anth, anth], deckel_mat=anth)
    for yg, zu in ((-0.05, F_TRAUFE), (F_Y, F_TRAUFE)):          # Oberlichter aus Lichtplatten
        m.rf("+y", yg, (-F_X, F_X), (zu + 0.04, F_FIRST - 0.18), licht)
        m.rf("-y", yg - 0.02, (-F_X, F_X), (zu + 0.04, F_FIRST - 0.18), licht)
        for k in range(9):
            x = -F_X + k * 2 * F_X / 8
            xa, xb = max(x - 0.03, -F_X), min(x + 0.03, F_X)
            m.rf("+y", yg + 0.008, (xa, xb), (zu + 0.04, F_FIRST - 0.18), anth)
        m.quader((-F_X, yg - 0.10, zu - 0.04), (F_X, yg + 0.04, zu + 0.05), anth, ohne="-x +x")
    # Unterzug unter der Kehle und Stützen an beiden Stirnseiten (zwei Stücke teilen sich die Fuge)
    m.quader((-F_X, -0.16, 4.28), (F_X, 0.25, F_TRAUFE - 0.04), anth)
    for sx in (-1, 1):
        xa, xb = sorted((sx * (F_X - 0.20), sx * F_X))
        m.quader((xa, -0.10, 0.0), (xb, 0.10, 4.28), anth, ohne="-z +z")
        sa, sb = (xa - 0.01, xb) if sx > 0 else (xa, xb + 0.01)
        m.quader((sa, -0.11, 0.0), (sb, 0.11, 0.90), gelb, ohne="-z +z")
        xs = xa - 0.011 if sx > 0 else xb + 0.011
        warnstreifen(m, "x", xs, -sx, -0.11, 0.11, 0.05, 0.85, anth, breite=0.06)
    # Rinne vorne, Fallrohre an den Ecken
    m.quader((-F_X, -F_Y - 0.16, F_TRAUFE - 0.10), (F_X, -F_Y, F_TRAUFE + 0.04), sicke, ohne="+y")
    for x in (-F_X + 0.12, F_X - 0.12):
        m.zyl((x, -F_Y - 0.08, F_TRAUFE - 0.10), (x, -F_Y - 0.08, 0.18), 0.05, 6, sicke, deckel=(False, False))
        m.zyl((x, -F_Y - 0.08, 0.18), (x, -F_Y - 0.16, 0.06), 0.05, 6, sicke, deckel=(False, True))
    # Rolltor: aufgerollt im Kasten über der Öffnung, Führungsschienen, Warnstreifen und Rammschutz
    x0, x1, zt = F_TOR
    m.quader((x0 - 0.12, -F_Y - 0.36, zt + 0.02), (x1 + 0.12, -F_Y, zt + 0.32), sicke, fase=0.03,
             kanten="-y&+z -y&-z", ohne="+y")
    for xa, xb in ((x0 - 0.12, x0), (x1, x1 + 0.12)):
        m.quader((xa, -F_Y - 0.10, 0.0), (xb, -F_Y, zt + 0.02), sicke, ohne="+y -z +z")
    m.quader((x0 + 0.05, -F_Y - 0.33, zt - 0.03), (x1 - 0.05, -F_Y - 0.03, zt + 0.02), anth, ohne="+y")
    for xa, xb in ((x0 - 0.42, x0 - 0.14), (x1 + 0.14, x1 + 0.42)):
        m.rf("-y", -F_Y - DECAL, (xa, xb), (0.0, F_SOCKEL), gelb)
        warnstreifen(m, "y", -F_Y - 2 * DECAL, -1, xa, xb, 0.0, F_SOCKEL, anth, breite=0.08)
    for x in (x0 - 0.55, x1 + 0.55):
        m.zyl((x, -F_Y - 0.30, 0.0), (x, -F_Y - 0.30, 1.10), 0.08, 8, gelb, deckel=(False, True))
        for z in (0.55, 0.85):
            m.zyl((x, -F_Y - 0.30, z), (x, -F_Y - 0.30, z + 0.12), 0.083, 8, anth, deckel=(False, False))
    # Gehtür: Blatt, Griff, Stufe, Vordach, Lampe
    t0, t1, th = F_TUER
    m.rf("-y", -F_Y + 0.12, (t0, t1), (0.0, th), anth)
    m.quader((t1 - 0.17, -F_Y + 0.06, 1.02), (t1 - 0.08, -F_Y + 0.12, 1.06), blech, ohne="+y")
    m.quader((t0 - 0.10, -F_Y - 0.30, 0.0), (t1 + 0.10, -F_Y, 0.15), beton, ohne="-z +y")
    m.quader((t0 - 0.20, -F_Y - 0.36, th + 0.22), (t1 + 0.20, -F_Y, th + 0.30), anth, fase=0.01, ohne="+y")
    xm = (t0 + t1) / 2
    m.quader((xm - 0.10, -F_Y - 0.10, th + 0.40), (xm + 0.10, -F_Y, th + 0.52), anth, ohne="+y")
    m.rf("-z", th + 0.399, (xm - 0.08, xm + 0.08), (-F_Y - 0.09, -F_Y - 0.01), licht)
    m.rf("-y", -F_Y - 0.101, (xm - 0.08, xm + 0.08), (th + 0.42, th + 0.48), licht)
    # Schriftzug
    teile.schrift(m, "FABRIK", (3.30, -F_Y - 2 * DECAL, 2.98), 0.55, anth)
    # Notausgang hinten: Tür, Lampe
    n0, n1, nh = F_NOT
    m.rf("+y", F_Y - 0.12, (n0, n1), (0.0, nh), anth)
    m.quader(((n0 + n1) / 2 - 0.10, F_Y, nh + 0.20), ((n0 + n1) / 2 + 0.10, F_Y + 0.08, nh + 0.32), anth,
             ohne="-y")
    m.rf("+y", F_Y + 0.081, ((n0 + n1) / 2 - 0.08, (n0 + n1) / 2 + 0.08), (nh + 0.22, nh + 0.30), licht)
    # Dachlüfter auf beiden Zähnen
    for x, y in ((-2.6, -1.5), (2.6, 1.5)):
        zd = F_TRAUFE + (F_FIRST - F_TRAUFE) * (y - (-F_Y if y < 0 else 0.0)) / 3.0
        m.zyl((x, y, zd - 0.12), (x, y, zd + 0.30), 0.18, 8, blech, deckel=(False, False))
        m.zyl((x, y, zd + 0.30), (x, y, zd + 0.38), 0.27, 8, sicke, r1=0.12)
    # Hallenstrahler an Seilen
    for x in (-2.9, 2.9):
        for y in (-1.5, 1.5):
            zu = 5.14
            m.zyl((x, y, zu), (x, y, 4.12), 0.008, 4, anth, deckel=(False, False))
            m.dreh([(0.0, 4.14), (0.07, 4.14), (0.27, 3.90), (0.0, 3.90)], 8, sicke, mats=[sicke, sicke, licht],
                   M=bau.T(x, y, 0.0), glatt=None)


# ------------------------------------------------------------------------------
# Fließbänder
# ------------------------------------------------------------------------------

FB_Z = 0.865             # Bandoberkante
FB_B = 0.30              # halbe Bandbreite
FB_W = (0.33, 0.39)      # Seitenwange innen/außen (Abstand von der Bandmitte)
FB_ZW = (0.72, 0.88)     # Seitenwange unten/oben
FB_ZL = 0.95             # Oberkante der Führungsleiste
FB_ROLLE = 0.05          # Radius der Umlenkrollen


def fb_mats():
    return {"rahmen": M("lack", "#3d5a73"), "band": M("plastik", "#262729"), "metall": M("metall", "#a6aaad"),
            "gelb": M("lack", GELB), "rot": M("plastik", "#b02a2a")}


def _achtung(m, mt, x, y, z, seite):
    """Warnschild „Einzugsgefahr“: gelbes Dreieck mit schwarzem Rand und Ausrufezeichen auf einer X-Seite."""
    s = 0.045
    for k, (r, mat) in enumerate(((s, mt["band"]), (s * 0.72, mt["gelb"]))):
        pts = [(y - r, z - 0.6 * r), (y + r, z - 0.6 * r), (y, z + 1.1 * r)]
        if seite < 0:
            pts = [(-a + 2 * y, b) for a, b in pts]
        teile.ebene(m, pts, mat, "x", x + seite * (0.002 + 0.002 * k), seite)
    m.rf("+x" if seite > 0 else "-x", x + seite * 0.006, (y - 0.004, y + 0.004), (z - 0.005, z + 0.025), mt["band"])
    m.rf("+x" if seite > 0 else "-x", x + seite * 0.006, (y - 0.004, y + 0.004), (z - 0.018, z - 0.010), mt["band"])


@modell("fliessband_gerade")
def fliessband_gerade(m):
    """Gurtförderer 2 m: Band mit Umlenkrollen, Seitenwangen, Führungsleisten auf Haltern, vier Beine mit
    Fußplatten und Streben, Getriebemotor, Not-Aus, Lichtschranke, Warnschilder."""
    mt = fb_mats()
    L = 1.0
    m.rf("+z", FB_Z, (-FB_B, FB_B), (-L + FB_ROLLE, L - FB_ROLLE), mt["band"])
    m.rf("-z", FB_Z - 2 * FB_ROLLE, (-FB_B, FB_B), (-L + FB_ROLLE, L - FB_ROLLE), mt["band"])
    for s in (-1, 1):
        y = s * (L - FB_ROLLE)
        m.zyl((-FB_B, y, FB_Z - FB_ROLLE), (FB_B, y, FB_Z - FB_ROLLE), FB_ROLLE, 8, mt["band"], deckel=(False, False))
        m.zyl((-FB_W[0], y, FB_Z - FB_ROLLE), (FB_W[0], y, FB_Z - FB_ROLLE), 0.012, 6, mt["metall"],
              deckel=(False, False))

    def seite():
        x0, x1 = FB_W
        m.quader((x0, -L, FB_ZW[0]), (x1, L, FB_ZW[1]), mt["rahmen"], fase=0.008, kanten="+x&+z +x&-z")
        for y in (-0.70, 0.0, 0.70):
            m.quader((x0 + 0.006, y - 0.015, FB_ZW[1]), (x0 + 0.026, y + 0.015, FB_ZL - 0.04), mt["metall"],
                     ohne="-z +z")
        m.stab((x0 + 0.016, -L, FB_ZL - 0.02), (x0 + 0.016, L, FB_ZL - 0.02), 0.022, 0.04, mt["metall"])
        for y in (-0.72, 0.72):
            m.quader((x0, y - 0.025, 0.012), (x0 + 0.05, y + 0.025, FB_ZW[0]), mt["metall"], ohne="-z +z")
            m.quader((x0 - 0.03, y - 0.05, 0.0), (x0 + 0.08, y + 0.05, 0.012), mt["metall"], ohne="-z")
        m.stab((x0 + 0.025, -0.72, 0.22), (x0 + 0.025, 0.72, 0.22), 0.03, 0.03, mt["metall"])
        _achtung(m, mt, x1, 0.45, 0.80, 1)
    m.beidseitig_x(seite)
    for y in (-0.72, 0.72):
        m.stab((-FB_W[0], y, 0.30), (FB_W[0], y, 0.30), 0.03, 0.03, mt["metall"], normale=(0.0, 0.0, 1.0))
    # Getriebemotor unter dem Band
    m.zyl((0.0, 0.62, 0.64), (0.29, 0.62, 0.64), 0.07, 8, mt["rahmen"])
    m.quader((-0.12, 0.54, 0.57), (0.0, 0.70, 0.72), mt["metall"], fase=0.01)
    # Not-Aus rechts (+X), Lichtschranke links (−X)
    m.quader((FB_W[1], -0.80, 0.735), (FB_W[1] + 0.06, -0.70, 0.865), mt["gelb"], fase=0.006, ohne="-x")
    m.zyl((FB_W[1] + 0.06, -0.75, 0.80), (FB_W[1] + 0.085, -0.75, 0.80), 0.026, 8, mt["rot"])
    m.quader((-FB_W[1] - 0.085, 0.55, 0.80), (-FB_W[1], 0.63, 0.89), mt["gelb"], fase=0.006, ohne="+x")


@modell("fliessband_kurve")
def fliessband_kurve(m):
    """Kurve 90° im 2 × 2-m-Feld: Einlauf unten (−Y, x = 0), Auslauf rechts (+X, y = 0); gebogenes Band,
    Seitenwangen und Führungsleisten als Bögen, zwei Beinpaare, Bedienpult mit Tasten und Not-Aus in der freien
    Ecke."""
    mt = fb_mats()
    gruen = M("plastik", "#2f8a4a")
    C = (1.0, -1.0)
    n = 8
    ri, ra = 1.0 - FB_B, 1.0 + FB_B
    I = bogen(C, ri, 180.0, 90.0, n)
    A = bogen(C, ra, 180.0, 90.0, n)
    for k in range(n):
        q = [I[k], A[k], A[k + 1], I[k + 1]]
        m.poly([(p[0], p[1], FB_Z) for p in q], mt["band"], (0.0, 0.0, 1.0))
        m.poly([(p[0], p[1], FB_Z - 2 * FB_ROLLE) for p in q], mt["band"], (0.0, 0.0, -1.0))
    # Umlenkrollen an Ein- und Auslauf
    m.zyl((1.0 - ri, -1.0 + FB_ROLLE, FB_Z - FB_ROLLE), (1.0 - ra, -1.0 + FB_ROLLE, FB_Z - FB_ROLLE),
          FB_ROLLE, 8, mt["band"], deckel=(False, False))
    m.zyl((1.0 - FB_ROLLE, -1.0 + ri, FB_Z - FB_ROLLE), (1.0 - FB_ROLLE, -1.0 + ra, FB_Z - FB_ROLLE),
          FB_ROLLE, 8, mt["band"], deckel=(False, False))
    # Seitenwangen und Führungsleisten
    for r, s in ((1.0 - (FB_W[0] + FB_W[1]) / 2, 1), (1.0 + (FB_W[0] + FB_W[1]) / 2, -1)):
        pfad = bogen(C, r, 180.0, 90.0, n)
        d = (FB_W[1] - FB_W[0]) / 2
        m.sweep(pfad, bau.rechteck(-d, FB_ZW[0], d, FB_ZW[1]), mt["rahmen"], normale=(0.0, 0.0, 1.0))
        rl = r + s * (d - 0.016)
        m.sweep(bogen(C, rl, 180.0, 90.0, n), bau.rechteck(-0.011, FB_ZL - 0.04, 0.011, FB_ZL), mt["metall"],
                normale=(0.0, 0.0, 1.0))
        for w in (165.0, 135.0, 105.0):
            p = kreispunkt(C, rl, w)
            m.zyl((p[0], p[1], FB_ZW[1]), (p[0], p[1], FB_ZL - 0.04), 0.01, 4, mt["metall"], deckel=(False, False))
    # Beine (je Paar innen und außen) mit Querstrebe
    for w in (157.5, 112.5):
        pi_ = kreispunkt(C, 1.0 - 0.355, w)
        pa_ = kreispunkt(C, 1.0 + 0.355, w)
        for p in (pi_, pa_):
            m.quader((p[0] - 0.025, p[1] - 0.025, 0.012), (p[0] + 0.025, p[1] + 0.025, FB_ZW[0]), mt["metall"],
                     ohne="-z +z")
            m.quader((p[0] - 0.05, p[1] - 0.05, 0.0), (p[0] + 0.05, p[1] + 0.05, 0.012), mt["metall"], ohne="-z")
        m.stab((pi_[0], pi_[1], 0.30), (pa_[0], pa_[1], 0.30), 0.03, 0.03, mt["metall"])
    # Bedienpult in der freien Ecke (−X, +Y), Bedienfläche schräg nach −Y
    x0, x1, y0, y1 = -1.0, -0.58, 0.60, 1.0
    m.quader((x0, y0, 0.0), (x1, y1, 0.80), mt["rahmen"], fase=0.012, kanten="z", ohne="+z")
    m.quader((x0 - 0.0, y0 - 0.0, 0.0), (x1, y1, 0.06), mt["band"], ohne="-z +z")
    pult = [(x0, y0, 0.80), (x1, y0, 0.80), (x1, y1, 1.0), (x0, y1, 1.0)]
    m.poly(pult, mt["band"], (0.0, -1.0, 1.0))
    for x in (x0, x1):
        m.poly([(x, y0, 0.80), (x, y1, 0.80), (x, y1, 1.0)], mt["rahmen"], (x - (x0 + x1) / 2, 0.0, 0.0))
    m.rf("+y", y1, (x0, x1), (0.80, 1.0), mt["rahmen"])
    nrm = V((0.0, -0.20, 0.40)).normalized()

    def auf_pult(u, t):
        return V((x0 + (x1 - x0) * u, y0 + 0.40 * t, 0.80 + 0.20 * t)) + nrm * 0.004
    for u, mat in ((0.25, gruen), (0.45, mt["rot"])):
        p = auf_pult(u, 0.35)
        m.zyl(tuple(p), tuple(p + nrm * 0.015), 0.022, 6, mat)
    p = auf_pult(0.75, 0.45)
    m.zyl(tuple(p), tuple(p + nrm * 0.012), 0.045, 8, mt["gelb"])
    m.zyl(tuple(p + nrm * 0.012), tuple(p + nrm * 0.035), 0.030, 8, mt["rot"])


# ------------------------------------------------------------------------------
# Roboterarm (Sockel + Drehteil, Oberarm, Unterarm, Greifer)
# ------------------------------------------------------------------------------

RA_DREH = (0.0, 0.0, 0.45)          # Mitte Drehteller
RA_SCHULTER = (0.0, 0.0, 0.85)      # Schulterachse (X)
RA_ELLE = (0.0, 0.0, 1.60)          # Ellbogenachse (X)
RA_HAND = (0.0, -0.72, 1.60)        # Handgelenk (X)


def ra_mats():
    return {"orange": M("lack", "#d9822b"), "dunkel": M("metall", "#4a4d51"), "schwarz": M("plastik", "#222324"),
            "chrom": M("chrom", "#c9ccce"), "gelb": M("lack", GELB)}


@modell("roboterarm")
def roboterarm(m):
    """Sockel: Grundplatte mit Warnrand und Ankerschrauben, Sockelgehäuse, Anschlusskasten mit Kabelschutz.
    Rahmen für Drehteil, Oberarm, Unterarm und Greifer."""
    mt = ra_mats()
    m.quader((-0.45, -0.45, 0.0), (0.45, 0.45, 0.04), mt["dunkel"], fase=0.008, kanten="+z", ohne="-z")
    z = 0.042
    for (xa, xb, ya, yb) in ((-0.43, 0.43, -0.43, -0.37), (-0.43, 0.43, 0.37, 0.43),
                             (-0.43, -0.37, -0.37, 0.37), (0.37, 0.43, -0.37, 0.37)):
        m.rf("+z", z, (xa, xb), (ya, yb), mt["gelb"])
        warnstreifen(m, "z", z + 0.002, 1, xa, xb, ya, yb, mt["schwarz"], breite=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.33, sy * 0.33
            m.quader((x - 0.025, y - 0.025, 0.04), (x + 0.025, y + 0.025, 0.065), mt["chrom"], ohne="-z")
    m.dreh([(0.30, 0.04), (0.30, 0.09), (0.27, 0.12), (0.27, 0.45), (0.0, 0.45)], 12, mt["orange"],
           mats=[mt["dunkel"], mt["orange"], mt["orange"], mt["dunkel"]], glatt=50)
    # Anschlusskasten hinten, Kabelschutzschlauch in den Boden
    m.quader((-0.10, 0.25, 0.10), (0.10, 0.33, 0.26), mt["dunkel"], fase=0.01, ohne="-y")
    m.rohr([(0.0, 0.33, 0.14), (0.0, 0.38, 0.12), (0.0, 0.42, 0.04)], 0.03, 6, mt["schwarz"],
           deckel=(False, False))
    m.punkt("roboterarm_drehteil", RA_DREH)
    m.punkt("roboterarm_oberarm", RA_SCHULTER)
    m.punkt("roboterarm_unterarm", RA_ELLE)
    m.punkt("roboterarm_greifer", RA_HAND)


@modell("roboterarm_drehteil")
def roboterarm_drehteil(m):
    """Karussell: Drehkranz, Gehäuse, zwei Schulterwangen, Motoren für Achse 1 und 2, Kabelbündel."""
    mt = ra_mats()
    zs = RA_SCHULTER[2]
    m.dreh([(0.28, 0.45), (0.28, 0.50), (0.27, 0.50), (0.27, 0.60), (0.21, 0.66), (0.0, 0.66)], 12, mt["orange"],
           mats=[mt["dunkel"], mt["dunkel"], mt["orange"], mt["orange"], mt["orange"]], glatt=50)
    m.quader((-0.21, -0.17, 0.62), (0.21, 0.15, 0.78), mt["orange"], fase=0.03, kanten="+z z", ohne="-z")
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.135, sx * 0.21))
        m.zyl((xa, 0.0, zs), (xb, 0.0, zs), 0.15, 10, mt["orange"], glatt=40)
    m.zyl((0.21, 0.0, zs), (0.36, 0.0, zs), 0.085, 10, mt["dunkel"])
    m.zyl((0.36, 0.0, zs), (0.38, 0.0, zs), 0.06, 10, mt["orange"])
    m.zyl((0.0, 0.20, 0.55), (0.0, 0.20, 0.80), 0.07, 10, mt["dunkel"])
    m.zyl((0.0, 0.20, 0.80), (0.0, 0.20, 0.82), 0.05, 10, mt["orange"])
    m.rohr([(-0.10, 0.16, 0.64), (-0.19, 0.15, 0.73), (-0.205, 0.08, 0.82)], 0.025, 6, mt["schwarz"],
           deckel=(True, True))
    m.drehpunkt(RA_DREH)


@modell("roboterarm_oberarm")
def roboterarm_oberarm(m):
    """Oberarm (in Ruhe senkrecht): Naben an Schulter und Ellbogen, schlanker Kasten, Achsdeckel, Kabelschlauch."""
    mt = ra_mats()
    zs, ze = RA_SCHULTER[2], RA_ELLE[2]
    m.zyl((-0.13, 0.0, zs), (0.13, 0.0, zs), 0.13, 12, mt["orange"], glatt=40)
    m.zyl((-0.12, 0.0, ze), (0.12, 0.0, ze), 0.10, 12, mt["orange"], glatt=40)
    unten = bau.ring(-0.12, -0.12, 0.12, 0.12, 0.04, zs + 0.06, seg=1)
    oben = bau.ring(-0.105, -0.085, 0.105, 0.085, 0.03, ze - 0.05, seg=1)
    m.loft([unten, oben], mt["orange"], glatt=None)
    for x, s in ((0.13, 1), (-0.13, -1), (0.12, 1), (-0.12, -1)):
        z = zs if abs(x) > 0.125 else ze
        m.zyl((x, 0.0, z), (x + s * 0.006, 0.0, z), 0.06, 8, mt["dunkel"])
    m.rohr([(0.06, 0.10, zs + 0.10), (0.06, 0.15, zs + 0.40), (0.06, 0.10, ze - 0.08)], 0.022, 6, mt["schwarz"],
           deckel=(True, True))
    for z in (zs + 0.22, ze - 0.22):
        m.quader((0.035, 0.08, z - 0.015), (0.085, 0.175, z + 0.015), mt["dunkel"])
    m.drehpunkt(RA_SCHULTER)


@modell("roboterarm_unterarm")
def roboterarm_unterarm(m):
    """Unterarm (in Ruhe waagrecht nach vorne): Ellbogengehäuse mit Motoren hinten, Armrohr, Handgelenkring."""
    mt = ra_mats()
    ze = RA_ELLE[2]
    yh = RA_HAND[1]
    m.zyl((-0.155, 0.0, ze), (0.155, 0.0, ze), 0.125, 12, mt["orange"], glatt=40)
    m.quader((-0.14, 0.0, ze - 0.11), (0.14, 0.30, ze + 0.12), mt["orange"], fase=0.035, kanten="+y z")
    m.zyl((0.0, -0.10, ze), (0.0, yh + 0.12, ze), 0.075, 10, mt["orange"], deckel=(False, False))
    m.zyl((0.0, yh + 0.12, ze), (0.0, yh + 0.06, ze), 0.078, 10, mt["dunkel"], deckel=(False, True))
    m.zyl((0.0, -0.10, ze), (0.0, -0.18, ze), 0.09, 10, mt["dunkel"], deckel=(False, False))
    for x in (-0.07, 0.07):
        m.zyl((x, 0.30, ze + 0.03), (x, 0.40, ze + 0.03), 0.045, 8, mt["dunkel"])
    for x, s in ((0.155, 1), (-0.155, -1)):
        m.zyl((x, 0.0, ze), (x + s * 0.006, 0.0, ze), 0.07, 8, mt["dunkel"])
    m.rf("+z", ze + 0.121, (-0.10, 0.10), (0.10, 0.22), mt["schwarz"])
    m.drehpunkt(RA_ELLE)


@modell("roboterarm_greifer")
def roboterarm_greifer(m):
    """Greifer (zeigt in Ruhe nach unten): Handgelenk, Werkzeugflansch, Pneumatikgreifer mit zwei Fingern,
    Luftschläuche."""
    mt = ra_mats()
    x, y, z = RA_HAND
    m.zyl((x - 0.075, y, z), (x + 0.075, y, z), 0.062, 10, mt["orange"], glatt=40)
    m.zyl((x, y, z - 0.03), (x, y, z - 0.12), 0.045, 10, mt["dunkel"], deckel=(False, True))
    m.zyl((x, y, z - 0.12), (x, y, z - 0.14), 0.062, 10, mt["chrom"])
    m.quader((x - 0.095, y - 0.045, z - 0.23), (x + 0.095, y + 0.045, z - 0.14), mt["dunkel"], fase=0.008)
    m.rf("-y", y - 0.046, (x - 0.07, x + 0.07), (z - 0.20, z - 0.17), mt["gelb"])
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.025, sx * 0.050))
        m.quader((xa, y - 0.022, z - 0.36), (xb, y + 0.022, z - 0.23), mt["chrom"], ohne="+z")
        xi = xa if sx > 0 else xb
        m.rf("-x" if sx > 0 else "+x", xi - sx * 0.002, (y - 0.018, y + 0.018), (z - 0.35, z - 0.29), mt["schwarz"])
    for sx in (-1, 1):
        m.rohr([(sx * 0.06, y + 0.045, z - 0.18), (sx * 0.07, y + 0.08, z - 0.10), (sx * 0.05, y + 0.06, z + 0.05)],
               0.008, 4, mt["schwarz"], deckel=(False, False))
    m.drehpunkt(RA_HAND)


# ------------------------------------------------------------------------------
# Gabelstapler
# ------------------------------------------------------------------------------

GS_B = 0.52                         # halbe Breite des Rumpfs
GS_RV, GS_RH = 0.27, 0.20           # Radradien vorne (Antrieb) und hinten (Lenkung)
GS_YV, GS_YH = -0.58, 0.84          # Achsen
GS_GABEL = (0.0, -1.10, 0.0)        # Andockpunkt der Gabel: Mitte Gabelrücken, Unterkante (Gabel auf dem Boden)
GS_SEG = 12


def gs_rad(m, x, y, r, breite, reifen, felge):
    """Rad in der Stapler-Seite: außen Reifen mit Flanke, Felgenschüssel, innen offen (verdeckt)."""
    h = breite / 2
    s = 1 if x > 0 else -1
    zr = r * math.cos(math.pi / GS_SEG)
    prof = [(r, -h), (r, h - 0.03), (r - 0.03, h), (r * 0.62, h), (0.0, h - 0.02)]
    m.dreh(prof, GS_SEG, reifen, M=bau.T(x, y, zr) @ bau.R(90.0 * s, 'Y'), mats=[reifen, reifen, felge, felge],
           glatt=None)


@modell("gabelstapler")
def gabelstapler(m):
    """Elektro-Gabelstapler: gelber Rumpf mit Gegengewicht und Warnstreifen, Fahrerschutzdach, Sitz, Lenkrad,
    Hebel, Hubmast mit Hubzylinder und Neigezylindern, Scheinwerfer, Rundumleuchte. Die Gabel dockt am Mast an."""
    L = M("lack", "#d9a62e")
    S = M("plastik", "#232425")
    D = M("metall", "#45484c")
    C = M("chrom", "#c9ccce")
    LW = M("leuchtend", "#f6f2e4", emit=1.2)
    LO = M("leuchtend", "#ffa53a", emit=1.2)
    zb = 0.14
    av, ah = GS_RV * math.cos(math.pi / GS_SEG), GS_RH * math.cos(math.pi / GS_SEG)
    sil = ([(-0.96, zb, 0.0, S)]
           + [(y, z, 0.0, S) for y, z in radlauf(GS_YV, av, GS_RV + 0.035, zb)]
           + [(y, z, 0.0, S) for y, z in radlauf(GS_YH, ah, GS_RH + 0.035, zb)]
           + [(1.22, zb, 0.0, L), (1.30, 0.30, 0.02, L), (1.30, 0.86, 0.02, L), (1.18, 1.04, 0.0, L),
              (0.22, 1.04, 0.0, L), (0.12, 0.98, 0.0, L), (0.06, 0.62, 0.0, S), (-0.42, 0.62, 0.0, L),
              (-0.50, 1.02, 0.0, L), (-0.82, 1.02, 0.0, L), (-0.96, 0.82, 0.0, L)])
    seitenkoerper(m, sil, GS_B, 0.03, L)
    # Räder
    for s in (1, -1):
        gs_rad(m, s * 0.43, GS_YV, GS_RV, 0.21, S, D)
        gs_rad(m, s * 0.37, GS_YH, GS_RH, 0.16, S, D)
    # Gegengewicht: Warnstreifen, Anhängebolzen
    m.rf("+y", 1.30 + 0.004, (-0.40, 0.40), (0.42, 0.78), L)
    warnstreifen(m, "y", 1.30 + 0.008, 1, -0.40, 0.40, 0.42, 0.78, S, breite=0.08)
    m.quader((-0.09, 1.30, 0.22), (0.09, 1.38, 0.34), S, ohne="-y")
    m.zyl((0.0, 1.34, 0.34), (0.0, 1.34, 0.42), 0.025, 6, C)
    # Fahrerschutzdach
    for s in (1, -1):
        m.stab((s * 0.46, -0.72, 1.02), (s * 0.48, -0.64, 2.03), 0.05, 0.05, S, normale=(1.0, 0.0, 0.0))
        m.stab((s * 0.46, 1.02, 1.04), (s * 0.48, 0.98, 2.03), 0.05, 0.05, S, normale=(1.0, 0.0, 0.0))
        m.stab((s * 0.48, -0.70, 2.06), (s * 0.48, 1.02, 2.06), 0.05, 0.05, S)
    for y in (-0.68, 1.00):
        m.stab((-0.505, y, 2.06), (0.505, y, 2.06), 0.05, 0.05, S, normale=(0.0, 0.0, 1.0))
    for x in (-0.24, -0.08, 0.08, 0.24):
        m.stab((x, -0.66, 2.06), (x, 0.98, 2.06), 0.03, 0.025, S)
    # Scheinwerfer vorne am Dach, Rundumleuchte hinten
    for s in (1, -1):
        xa, xb = sorted((s * 0.34, s * 0.46))
        m.quader((xa, -0.78, 1.95), (xb, -0.70, 2.03), S, fase=0.01, ohne="+y")
        m.rf("-y", -0.781, (xa + 0.015, xb - 0.015), (1.965, 2.015), LW)
    m.quader((-0.06, 0.88, 2.085), (0.06, 1.00, 2.11), S, ohne="-z")
    m.zyl((0.0, 0.94, 2.11), (0.0, 0.94, 2.24), 0.055, 8, LO)
    # Sitz, Lenkrad, Hebel, Anzeige
    m.kissen(-0.22, 0.30, 0.22, 0.74, 1.04, 1.14, 0.05, S, boden=False)
    with m.trafo(bau.T(0.0, 0.74, 1.12) @ bau.R(-12.0, 'X') @ bau.T(0.0, -0.74, -1.12)):
        m.quader((-0.21, 0.70, 1.12), (0.21, 0.80, 1.58), S, fase=0.03, kanten="y +z")
    m.stab((0.0, -0.66, 1.02), (0.0, -0.46, 1.30), 0.05, 0.05, S, normale=(1.0, 0.0, 0.0))
    with m.trafo(bau.T(0.0, -0.45, 1.31) @ bau.R(-35.0, 'X')):
        m.zyl((0.0, 0.0, -0.015), (0.0, 0.0, 0.015), 0.17, 12, S)
        m.zyl((0.0, 0.0, 0.015), (0.0, 0.0, 0.025), 0.04, 6, D)
    for k in range(3):
        x = 0.24 + 0.06 * k
        m.stab((x, -0.62, 1.02), (x, -0.56, 1.22), 0.015, 0.015, D, normale=(1.0, 0.0, 0.0))
        m.quader((x - 0.02, -0.58, 1.21), (x + 0.02, -0.54, 1.25), S if k else L)
    # Hubmast mit Querträgern, Hubzylinder, Neigezylinder
    ym0, ym1 = -1.06, -0.98
    for s in (1, -1):
        xa, xb = sorted((s * 0.30, s * 0.40))
        m.quader((xa, ym0, 0.06), (xb, ym1, 2.02), D, fase=0.008, kanten="z")
        xa, xb = sorted((s * 0.23, s * 0.29))
        m.quader((xa, ym0 + 0.01, 0.12), (xb, ym1 - 0.01, 1.98), D, ohne="-z +z")
    m.quader((-0.40, ym0, 1.92), (0.40, ym1, 2.02), D)
    m.quader((-0.30, ym0, 0.80), (0.30, ym1, 0.86), D, ohne="-x +x")
    m.zyl((0.0, -0.95, 0.10), (0.0, -0.95, 1.30), 0.045, 8, D)
    m.zyl((0.0, -0.95, 1.30), (0.0, -0.95, 1.88), 0.025, 6, C)
    for s in (1, -1):
        m.zyl((s * 0.46, -0.88, 0.58), (s * 0.43, -0.99, 0.98), 0.03, 6, D)
        m.zyl((s * 0.43, -0.99, 0.98), (s * 0.42, -1.02, 1.08), 0.015, 6, C)
    m.punkt("gabelstapler_gabel", GS_GABEL)


@modell("gabelstapler_gabel")
def gabelstapler_gabel(m):
    """Gabelträger mit Lastschutzgitter und zwei Gabelzinken; gleitet in Z am Mast (0 … 1,90 m)."""
    D = M("metall", "#45484c")
    S = M("plastik", "#232425")
    L = M("lack", "#d9a62e")
    y0 = GS_GABEL[1]
    ya, yb = y0 - 0.06, y0                       # Gabelträger
    for z0 in (0.10, 0.44):
        m.quader((-0.48, ya, z0), (0.48, yb, z0 + 0.10), D, fase=0.008, kanten="-y")
    for s in (1, -1):
        xa, xb = sorted((s * 0.40, s * 0.45))
        m.quader((xa, ya + 0.01, 0.06), (xb, yb + 0.03, 0.58), D, ohne="-z +z")
    # Lastschutzgitter
    for s in (1, -1):
        m.stab((s * 0.45, ya + 0.03, 0.54), (s * 0.45, ya + 0.03, 1.25), 0.05, 0.04, L, normale=(0.0, 1.0, 0.0))
    m.stab((-0.47, ya + 0.03, 1.23), (0.47, ya + 0.03, 1.23), 0.04, 0.05, L, normale=(0.0, 0.0, 1.0))
    for x in (-0.27, -0.09, 0.09, 0.27):
        m.stab((x, ya + 0.03, 0.54), (x, ya + 0.03, 1.21), 0.025, 0.02, L, normale=(0.0, 1.0, 0.0))
    # Gabelzinken (L-Form: Rücken am Träger, Zinke auf dem Boden, Spitze angeschrägt)
    prof = [(yb - 0.02, 0.0), (yb - 0.02, 0.60), (ya - 0.04, 0.60), (ya - 0.04, 0.045), (y0 - 0.88, 0.045),
            (y0 - 0.98, 0.012), (y0 - 0.98, 0.0)]
    for x in (-0.30, 0.30):
        m.sweep([(x - 0.05, 0.0, 0.0), (x + 0.05, 0.0, 0.0)], prof, S, normale=(0.0, 0.0, 1.0))
        m.quader((x - 0.05, ya - 0.045, 0.44), (x + 0.05, ya - 0.035, 0.56), D, ohne="+y")
    m.drehpunkt(GS_GABEL)


# ------------------------------------------------------------------------------
# Europalette
# ------------------------------------------------------------------------------

@modell("palette")
def palette(m):
    """EUR-Palette 1200 × 800 × 144 mm: fünf Deckbretter, drei Querbretter, neun Klötze, drei Bodenbretter,
    Brandzeichen auf den Eckklötzen."""
    brett = M("holz", "#cdae7c")
    klotz = M("holz", "#b4935f")
    brand = M("holz", "#4a3523")
    X, Y = 0.60, 0.40
    zb, zk, zq = 0.022, 0.022 + 0.078, 0.122
    xs = (-X + 0.0725, 0.0, X - 0.0725)
    ys = (-Y + 0.0725, 0.0, Y - 0.0725)
    # Bodenbretter (entlang X)
    for y in ys:
        m.quader((-X, y - 0.05 if y == 0.0 else y - 0.0725, 0.0), (X, y + 0.05 if y == 0.0 else y + 0.0725, zb),
                 brett, ohne="-z")
    # Klötze
    for x in xs:
        for y in ys:
            bx = 0.0725 if x != 0.0 else 0.0725
            by = 0.0725 if y != 0.0 else 0.05
            m.quader((x - bx, y - by, zb), (x + bx, y + by, zk), klotz, ohne="-z +z")
    # Querbretter (entlang Y) über den Klötzen
    for x in xs:
        m.quader((x - 0.0725, -Y, zk), (x + 0.0725, Y, zq), brett, ohne="-z")
    # Deckbretter (entlang X): breit – schmal – breit – schmal – breit
    for yc, b in ((-Y + 0.0725, 0.0725), (-0.1675, 0.05), (0.0, 0.0725), (0.1675, 0.05), (Y - 0.0725, 0.0725)):
        m.quader((-X, yc - b, zq), (X, yc + b, 0.144), brett, fase=0.003, kanten="+z", ohne="-z")
    # Brandzeichen (EPAL) auf den Eckklötzen vorne und hinten
    for x in (xs[0], xs[2]):
        for y, s in ((-Y, "-y"), (Y, "+y")):
            m.rf(s, y + (-0.002 if s == "-y" else 0.002), (x - 0.05, x + 0.05), (zb + 0.02, zk - 0.02), brand)
    for y in ys:
        for x, s in ((-X, "-x"), (X, "+x")):
            m.rf(s, x + (-0.002 if s == "-x" else 0.002), (y - 0.035, y + 0.035), (zb + 0.025, zk - 0.025), brand)


# ------------------------------------------------------------------------------
# Lkw (Koffer-Lkw ohne Räder) und Lkw-Rad
# ------------------------------------------------------------------------------

R_LKW, B_LKW = 0.52, 0.32
YV_LKW, YH_LKW = -3.75, 1.85        # Vorder- und Hinterachse
SPUR_LKW = 1.06                     # Radmitte in X (hinten das äußere Rad der Zwillingsreifen)
ZW_LKW = 0.33                       # Abstand der Zwillingsreifen
KAB_B = 1.25                        # halbe Breite des Fahrerhauses
KOF_B = 1.275                       # halbe Breite des Koffers
KOF_Y = (-2.58, 4.95)               # Koffer vorne/hinten
KOF_Z = (1.15, 3.80)                # Koffer unten/oben


def schrift_x(m, text, x, y, z, hoehe, mat, seite):
    """Schrift auf einer Seitenfläche (seite +1: Fläche bei x zeigt nach +X und liest sich von dort)."""
    with m.trafo(bau.T(x, y, 0.0) @ bau.R(90.0 * seite, 'Z')):
        teile.schrift(m, text, (0.0, 0.0, z), hoehe, mat)


@modell("lkw_rad")
def lkw_rad(m):
    """Lkw-Rad 22,5 Zoll: Stahlscheibenrad mit Handlöchern; hinten als Zwillingsreifen zweimal nebeneinander."""
    autorad(m, R_LKW, B_LKW, 0.29, 0.12, M("plastik", "#232527"), M("metall", "#a3a7aa"),
            M("chrom", "#cfd2d4"), 8, (0.03, 0.04), viereck=True)


@modell("lkw")
def lkw(m):
    """Koffer-Lkw (Motorwagen, 10 m): Frontlenker-Fahrerhaus mit Windleitblech, Grill, Spiegeln, Trittstufen und
    Tür, Rahmen mit Tank und Seitenschutz, Koffer mit Eckprofilen, Schriftzug und Flügeltüren mit
    Verschlussstangen, Unterfahrschutz, Rückleuchten."""
    L = M("lack", "#3c5a78")
    G = M("glas", "#3a4a54")
    S = M("plastik", "#1f2224")
    W = M("schild", "#eeede8")
    LI = M("leuchtend", "#ffe6a3", emit=1.5)
    RO = M("leuchtend", "#c8302a", emit=1.0)
    zr = achshoehe(R_LKW)
    E = 0.08
    zb = 0.85
    # Fahrerhaus
    sil = ([(-5.00, zb, E, S)]
           + [(y, z, 0.0, S) for y, z in radlauf(YV_LKW, zr, 0.62, zb)]
           + [(-2.72, zb, 0.0, L), (-2.72, 3.12, 0.0, L), (-4.70, 3.12, 0.02, L), (-4.98, 2.92, E, S),
              (-5.04, 2.10, E, L), (-5.04, 0.95, E, L)])
    P, N, X = seitenkoerper(m, sil, KAB_B, 0.05, L)
    i_sch = next(i for i, p in enumerate(P) if abs(p.y + 4.98) < 1e-6)
    blatt(m, P[i_sch], P[i_sch + 1], N[i_sch], -X[i_sch] + 0.03, X[i_sch] - 0.03, 0.06, 0.94, 0.010, G)
    i_fr = i_sch + 1
    pa, pb, nf = P[i_fr], P[i_fr + 1], N[i_fr]
    for u0, u1 in ((0.10, 0.46), (0.54, 0.90)):
        a = V((-1.0 + 2.0 * u0, P[i_sch + 1].y - 0.03, 2.16))
        e = V((-1.0 + 2.0 * u1, P[i_sch + 1].y - 0.01, 2.30))
        m.stab(tuple(a), tuple(e), 0.016, 0.010, S, normale=(0.0, -1.0, 0.0))
    yf = pa.y - 0.004
    m.rf("-y", yf, (-0.86, 0.86), (1.22, 1.88), S)
    for z in (1.34, 1.50, 1.66):
        m.rf("-y", yf - 0.004, (-0.82, 0.82), (z, z + 0.05), L)
    teile.schrift(m, "BYTE", (0.0, yf - 0.004, 1.98), 0.10, W)
    m.quader((-1.16, -5.12, 2.92), (1.16, -4.96, 2.99), S, fase=0.01, ohne="+y")
    # Windleitblech auf dem Dach
    xs = 1.15
    pts = [(-xs, -4.40, 3.12), (xs, -4.40, 3.12), (xs, -2.74, 3.12), (-xs, -2.74, 3.12),
           (-xs, -2.74, 3.78), (xs, -2.74, 3.78)]
    m.netz(pts, [[0, 1, 5, 4], [3, 4, 5, 2], [0, 4, 3], [1, 2, 5]], L)
    # Stoßfänger mit Scheinwerfern und Kennzeichen
    m.quader((-1.22, -5.14, 0.40), (1.22, -4.98, 0.86), S, fase=0.02, kanten="-y")
    for s in (1, -1):
        xa, xb = sorted((s * 0.78, s * 1.12))
        m.rf("-y", -5.141, (xa, xb), (0.62, 0.76), LI)
    m.rf("-y", -5.142, (-0.26, 0.26), (0.46, 0.57), W)
    teile.schrift(m, "B LK 420", (0.0, -5.145, 0.515), 0.055, S)
    # Kotflügel vorne, Spiegel, Trittstufen, Tür, Griffe

    def seite():
        bogen_pts = [(KAB_B + 0.02, y, z) for y, z in radlauf(YV_LKW, zr, 0.63, zb + 0.02, n=6)]
        m.sweep(bogen_pts, bau.rechteck(-0.05, 0.0, 0.05, 0.04), S, normale=(1.0, 0.0, 0.0))
        m.stab((KAB_B, -4.86, 2.62), (1.42, -4.86, 2.62), 0.04, 0.03, S)
        m.stab((KAB_B, -4.86, 2.18), (1.42, -4.86, 2.30), 0.03, 0.03, S)
        m.quader((1.38, -4.93, 2.18), (1.48, -4.81, 2.76), S, fase=0.012)
        m.rf("+y", -4.809, (1.39, 1.47), (2.21, 2.73), G)
        for z in (0.48, 0.72):
            m.quader((1.02, -3.16, z), (KAB_B + 0.01, -2.76, z + 0.05), S, ohne="-x")
        m.quader((1.00, -3.18, 0.40), (1.04, -2.74, zb), S, ohne="-x +z")
        b = KAB_B
        for y in (-4.00, -2.92):
            m.rf("+x", b + 0.004, (y - 0.006, y + 0.006), (0.98, 2.98), S)
        m.rf("+x", b + 0.004, (-3.90, -3.02), (2.04, 2.88), S)
        m.rf("+x", b + 0.008, (-3.86, -3.06), (2.08, 2.84), G)
        m.quader((b, -3.20, 1.62), (b + 0.03, -3.04, 1.67), S, ohne="-x")
        m.stab((b + 0.03, -2.80, 1.05), (b + 0.03, -2.80, 2.20), 0.03, 0.03, S, normale=(0.0, 1.0, 0.0))
    m.beidseitig_x(seite)
    # Rahmen, Hilfsrahmen, Tank (links), Batteriekasten (rechts), Seitenschutz
    for s in (1, -1):
        xa, xb = sorted((s * 0.38, s * 0.48))
        m.quader((xa, -4.90, 0.75), (xb, 4.90, 1.05), S)
    m.quader((-0.56, KOF_Y[0], 1.05), (0.56, KOF_Y[1], KOF_Z[0]), S, ohne="+z")
    m.quader((0.62, -2.35, 0.52), (1.20, -1.25, 1.00), S, fase=0.06, kanten="y")
    m.zyl((0.95, -1.80, 1.00), (0.95, -1.80, 1.05), 0.05, 6, S)
    m.quader((-1.18, -2.30, 0.56), (-0.62, -1.40, 1.00), S, fase=0.02, kanten="-x")
    for s in (1, -1):
        x = s * 1.20
        for z in (0.48, 0.80):
            m.stab((x, -1.15, z), (x, YH_LKW - 0.70, z), 0.08, 0.04, S, normale=(1.0, 0.0, 0.0))
        for y in (-1.10, YH_LKW - 0.75):
            xa, xb = sorted((s * 0.48, s * 1.20))
            m.quader((xa, y - 0.03, 0.80), (xb, y + 0.03, 1.05), S, ohne="-z")
    # Kotflügel hinten mit Schmutzfängern
    for s in (1, -1):
        xa, xb = sorted((s * 0.55, s * 1.27))
        m.quader((xa, YH_LKW - 0.66, 1.06), (xb, YH_LKW + 0.66, 1.11), S, ohne="+z")
        m.quader((xa, YH_LKW + 0.66, 0.30), (xb, YH_LKW + 0.68, 1.11), S, ohne="-y")
    # Koffer: Schild-Flächen (UV 0–1) mit Eckprofilen, Rahmen und Schriftzug
    ka, kb = KOF_Y
    za, zt = KOF_Z
    kb_ = KOF_B - 0.02
    m.quader((-kb_, ka + 0.02, za), (kb_, kb - 0.02, zt - 0.02), W, ohne="-z")
    m.rf("-z", za, (-kb_, kb_), (ka + 0.02, kb - 0.02), S)
    for sx in (1, -1):
        for y0, y1 in ((ka, ka + 0.07), (kb - 0.07, kb)):
            xa, xb = sorted((sx * (KOF_B - 0.07), sx * KOF_B))
            m.quader((xa, y0, za), (xb, y1, zt), L, ohne="-z")
        xa, xb = sorted((sx * (KOF_B - 0.06), sx * KOF_B))
        m.quader((xa, ka + 0.07, zt - 0.08), (xb, kb - 0.07, zt), L, ohne="-y +y")
        m.quader((xa, ka + 0.07, za), (xb, kb - 0.07, za + 0.10), L, ohne="-y +y -z")
        schrift_x(m, "BYTE TYCOON", sx * (kb_ + 0.004), 1.10, 2.60, 0.40, L, sx)
    m.quader((-KOF_B + 0.07, kb - 0.07, zt - 0.10), (KOF_B - 0.07, kb, zt), L, ohne="-x +x")
    m.quader((-KOF_B + 0.07, kb - 0.07, za), (KOF_B - 0.07, kb, za + 0.12), L, ohne="-x +x -z")
    # Hecktüren: Mittelfuge, Verschlussstangen mit Griffen, Scharniere
    yt = kb - 0.02
    m.rf("+y", yt + 0.003, (-0.008, 0.008), (za + 0.12, zt - 0.10), S)
    for x in (-0.85, -0.30, 0.30, 0.85):
        m.stab((x, yt + 0.02, za + 0.16), (x, yt + 0.02, zt - 0.14), 0.03, 0.03, S, normale=(0.0, 1.0, 0.0))
        m.quader((x - 0.06, yt, 2.04), (x + 0.06, yt + 0.05, 2.09), S, ohne="-y")
    for sx in (1, -1):
        for z in (1.50, 2.45, 3.40):
            xa, xb = sorted((sx * 1.14, sx * 1.20))
            m.rf("+y", yt + 0.003, (xa, xb), (z, z + 0.12), S)
    # Unterfahrschutz, Rückleuchtenträger mit Leuchten und Kennzeichen
    m.quader((-1.10, 4.80, 0.42), (1.10, 4.96, 0.58), S, fase=0.01)
    for s in (1, -1):
        m.quader((s * 0.43 - 0.04, 4.84, 0.58), (s * 0.43 + 0.04, 4.92, 0.78), S, ohne="-z +z")
    m.quader((-1.22, 4.82, 0.78), (1.22, 4.96, 1.00), S, ohne="+z")
    for s in (1, -1):
        xa, xb = sorted((s * 0.78, s * 1.16))
        m.rf("+y", 4.961, (xa, xb), (0.82, 0.96), RO)
        xa, xb = sorted((s * 0.64, s * 0.74))
        m.rf("+y", 4.961, (xa, xb), (0.82, 0.96), LI)
    m.rf("+y", 4.962, (-0.26, 0.26), (0.83, 0.95), W)
    text_hinten(m, "B LK 420", (0.0, 4.966, 0.89), 0.055, S)
    # Räder
    for name, x, y in (("lkw_rad", SPUR_LKW, YV_LKW), ("lkw_rad_2", -SPUR_LKW, YV_LKW),
                       ("lkw_rad_3", SPUR_LKW, YH_LKW), ("lkw_rad_4", -SPUR_LKW, YH_LKW),
                       ("lkw_rad_5", SPUR_LKW - ZW_LKW, YH_LKW), ("lkw_rad_6", -(SPUR_LKW - ZW_LKW), YH_LKW)):
        m.punkt(name, (x, y, zr))


# ------------------------------------------------------------------------------
# Laderampe
# ------------------------------------------------------------------------------

LR_X = (-3.0, 2.10)                 # Rampe in X (rechts daneben die Treppe bis 3,0)
LR_Y = 1.75                         # halbe Tiefe
LR_H = 1.25                         # Höhe der Rampe (Ladeboden eines Lkw)
LR_TORE = (-1.75, 0.75)             # Mitten der beiden Überladebrücken


@modell("laderampe")
def laderampe(m):
    """Betonrampe mit zwei Überladebrücken (Platte und Vorschubklappe), Gummipuffern, Kantenschutz,
    gelb-schwarzer Warnkante, Sicherheitslinie, Nummernschildern, Andockleuchten, Treppe mit gelben
    Stufenkanten und Pollerleuchte."""
    beton = M("beton", "#aaa69d")
    metall = M("metall", "#7c8186")
    gelb = M("lack", GELB)
    S = M("plastik", "#232527")
    licht = M("leuchtend", "#ffe3ad", emit=1.0)
    weiss = M("schild", "#ecebe5")
    x0, x1 = LR_X
    yv, yh = -LR_Y, LR_Y
    m.quader((x0, yv, 0.0), (x1, yh, LR_H), beton, ohne="-z")
    # Kantenschutz und Warnkante vorne (ohne die Brücken)
    frei = []
    a = x0
    for c in LR_TORE:
        frei.append((a, c - 0.98))
        a = c + 0.98
    frei.append((a, x1))
    for xa, xb in frei:
        m.rf("+z", LR_H + 0.003, (xa, xb), (yv, yv + 0.08), metall)
        m.rf("-y", yv - 0.003, (xa, xb), (LR_H - 0.05, LR_H), metall)
        m.rf("-y", yv - 0.003, (xa, xb), (1.02, LR_H - 0.05), gelb)
        warnstreifen(m, "y", yv - 0.006, -1, xa, xb, 1.02, LR_H - 0.05, S, breite=0.09)
    # Überladebrücken: Platte mit Fugen, Vorschubklappe, Puffer, Nummer, Leuchte
    for i, c in enumerate(LR_TORE):
        xa, xb = c - 0.95, c + 0.95
        m.rf("+z", LR_H + 0.004, (xa, xb), (yv, 0.75), metall)
        for (ua, ub, va, vb) in ((xa - 0.03, xa, yv, 0.78), (xb, xb + 0.03, yv, 0.78), (xa - 0.03, xb + 0.03, 0.75,
                                                                                       0.78)):
            m.rf("+z", LR_H + 0.005, (ua, ub), (va, vb), S)
        for k in range(1, 6):
            y = yv + k * (0.75 - yv) / 6
            m.rf("+z", LR_H + 0.006, (xa + 0.05, xb - 0.05), (y - 0.006, y + 0.006), S)
        bau.platte3d(m, [(xa, yv - 0.012, LR_H), (xb, yv - 0.012, LR_H), (xb, yv - 0.06, 0.90),
                         (xa, yv - 0.06, 0.90)], 0.025, metall, oben=(0.0, -1.0, 0.2))
        m.rf("-y", yv - 0.004, (xa - 0.03, xb + 0.03), (0.86, 1.02), S)
        for s in (-1, 1):
            xp = c + s * 1.08
            m.quader((xp - 0.12, yv - 0.13, 0.92), (xp + 0.12, yv, 1.20), S, fase=0.02, kanten="-y", ohne="+y")
        m.rf("-y", yv - 0.004, (c - 0.22, c + 0.22), (0.30, 0.76), weiss)
        teile.schrift(m, str(i + 1), (c, yv - 0.006, 0.53), 0.30, S)
        xl = c - 1.08 if i == 0 else c + 1.08          # Andockleuchte unter dem äußeren Puffer
        m.quader((xl - 0.10, yv - 0.08, 0.62), (xl + 0.10, yv, 0.86), S, fase=0.01, ohne="+y")
        m.rf("-y", yv - 0.081, (xl - 0.07, xl + 0.07), (0.65, 0.83), licht)
    # Sicherheitslinie 1 m hinter der Kante
    m.rf("+z", LR_H + 0.007, (x0, x1), (yv + 1.00, yv + 1.10), gelb)
    # Treppe rechts: fünf Stufen, die letzte als Podest
    for k in range(5):
        ya = yv + 0.30 * k
        yb = ya + 0.30 if k < 4 else yh
        z = 0.25 * (k + 1)
        m.quader((x1, ya, 0.0), (3.0, yb, z), beton, ohne="-z -x" + (" +y" if k < 4 else ""))
        m.rf("+z", z + 0.003, (x1 + 0.03, 2.97), (ya, ya + 0.05), gelb)
    # Pollerleuchte am Treppenfuß, Rinne im Boden davor
    m.zyl((2.80, yv - 0.20, 0.0), (2.80, yv - 0.20, 0.80), 0.07, 8, metall, deckel=(False, False))
    m.zyl((2.80, yv - 0.20, 0.80), (2.80, yv - 0.20, 0.90), 0.07, 8, licht, deckel=(False, False))
    m.zyl((2.80, yv - 0.20, 0.90), (2.80, yv - 0.20, 0.96), 0.08, 8, metall)


# ------------------------------------------------------------------------------
# Hochhaus (Eingang, Etage, Dach)
# ------------------------------------------------------------------------------

HH = 5.80                    # halbe Kantenlänge
HF = 2 * HH / 8              # Feldbreite 1,45 m
H_ECK = 0.20                 # Eckstütze
H_SCHWERT = 0.035            # halbe Breite der Glasschwerter
H_GLAS = 0.14                # Glasebene hinter der Außenkante
H_RUECK = 0.16               # Rückwand (dunkel oder leuchtend)
H_BR = 2.65                  # Unterkante des Brüstungsbands


def hh_mats(licht, emit):
    return {"metall": M("metall", "#a4a9ad"), "glas": M("glas", "#33495a"), "licht": M("leuchtend", licht, emit=emit),
            "dunkel": M("lack", "#2c3238")}


def _feld(i):
    """Glasbereich von Feld i (0…7) in X, zwischen Schwertern und Eckstützen."""
    xa = -HH + i * HF + (H_SCHWERT if i > 0 else H_ECK)
    xb = -HH + (i + 1) * HF - (H_SCHWERT if i < 7 else H_ECK)
    return xa, xb


def hh_seite(m, mt, lit, unten, oben, deko=None, jal=(), ohne_felder=(), schwerter=range(1, 8)):
    """Eine Fassadenseite in lokaler Lage (Fassade bei y = −HH, schaut nach −Y): Felder 0…7 mit leuchtender
    oder dunkler Rückwand (dunkel mit Glas davor), Glasschwerter, unten Sockel/Sims (unten = (mat, z)), oben
    Brüstungsband (oben = mat). deko(i, xa, xb): Silhouetten vor leuchtenden Feldern; jal: Felder mit
    halb heruntergelassener Jalousie."""
    y_r, y_g = -HH + H_RUECK, -HH + H_GLAS
    x_a, x_b = -HH + H_ECK, HH - H_ECK
    smat, zs = unten
    stuecke, a = [], x_a                       # Sockel/Sims nicht vor den ausgelassenen Feldern (Türen)
    for i in sorted(ohne_felder):
        stuecke.append((a, -HH + i * HF))
        a = -HH + (i + 1) * HF
    stuecke.append((a, x_b))
    for xa, xb in stuecke:
        if xb - xa > 0.01:
            m.rf("-y", -HH + 0.05, (xa, xb), (0.0, zs), smat)
            m.rf("+z", zs, (xa, xb), (-HH + 0.05, y_r), smat)
    m.rf("-y", -HH + 0.05, (x_a, x_b), (H_BR, 3.0), oben)
    m.rf("-z", H_BR, (x_a, x_b), (-HH + 0.05, y_r), oben)
    for i in range(8):
        if i in ohne_felder:
            continue
        xa, xb = _feld(i)
        if i in lit:
            m.rf("-y", y_r, (xa, xb), (zs, H_BR), mt["licht"])
            if deko:
                deko(i, xa, xb)
        else:
            m.rf("-y", y_r, (xa, xb), (zs, H_BR), mt["dunkel"])
            m.rf("-y", y_g, (xa, xb), (zs, H_BR), mt["glas"])
        if i in jal:
            m.rf("-y", y_r - 0.006, (xa, xb), (1.75, H_BR), mt["stoff"])
    for i in schwerter:
        x = -HH + i * HF
        m.quader((x - H_SCHWERT, -HH, 0.0), (x + H_SCHWERT, y_g, 3.0), mt["metall"], ohne="+y -z +z")


def _ecken(m, mat, z0, z1, d=H_ECK, ohne="-z +z"):
    for sx in (-1, 1):
        for sy in (-1, 1):
            xa, xb = sorted((sx * (HH - d), sx * HH))
            ya, yb = sorted((sy * (HH - d), sy * HH))
            m.quader((xa, ya, z0), (xb, yb, z1), mat, ohne=ohne)


def _buero_deko(m, mt, muster):
    """Silhouetten in leuchtenden Bürofeldern: Schreibtisch mit Monitor, Person, Pflanze, Regal."""
    y = -HH + H_RUECK - 0.005
    D = mt["dunkel"]

    def deko(i, xa, xb):
        art = muster.get(i, "tisch")
        if art == "tisch":
            m.rf("-y", y, (xa + 0.12, xb - 0.20), (0.75, 0.80), D)
            m.rf("-y", y, (xa + 0.16, xa + 0.20), (0.08, 0.75), D)
            m.rf("-y", y, (xa + 0.45, xa + 0.80), (0.85, 1.12), D)
        elif art == "person":
            m.rf("-y", y, (xa + 0.59, xa + 0.81), (0.08, 0.86), D)
            teile.ebene(m, [(xa + 0.50, 0.86), (xa + 0.90, 0.86), (xa + 0.92, 1.38), (xa + 0.84, 1.46),
                            (xa + 0.56, 1.46), (xa + 0.48, 1.38)], D, "y", y, -1)
            m.rf("-y", y, (xa + 0.61, xa + 0.79), (1.50, 1.72), D)
        elif art == "pflanze":
            m.rf("-y", y, (xa + 0.25, xa + 0.50), (0.08, 0.40), D)
            teile.ebene(m, [(xa + 0.10, 0.45), (xa + 0.65, 0.45), (xa + 0.52, 1.30), (xa + 0.37, 1.55),
                            (xa + 0.22, 1.30)], D, "y", y, -1)
        elif art == "regal":
            for z in (0.40, 0.85, 1.30, 1.75):
                m.rf("-y", y, (xa + 0.15, xb - 0.15), (z, z + 0.04), D)
            m.rf("-y", y, (xa + 0.15, xa + 0.19), (0.08, 1.79), D)
            m.rf("-y", y, (xb - 0.19, xb - 0.15), (0.08, 1.79), D)
    return deko


@modell("hochhaus_etage")
def hochhaus_etage(m):
    """Büro-Etage (3 m): Glas zwischen Stahlschwertern, Eckstützen, Sims und dunkles Brüstungsband, leuchtende
    Büros mit Silhouetten (Schreibtische, Personen, Pflanzen), Jalousien. Beliebig oft stapelbar."""
    mt = hh_mats("#ffe8c0", 1.0)
    mt["stoff"] = M("stoff", "#cfcac0")
    seiten = [((1, 2, 5), (0, 6), {1: "tisch", 2: "person", 5: "pflanze"}),
              ((0, 3, 4, 7), (5,), {0: "regal", 3: "tisch", 4: "tisch", 7: "person"}),
              ((2, 6), (0, 1, 4), {2: "pflanze", 6: "tisch"}),
              ((1, 4, 5), (7,), {1: "tisch", 4: "person", 5: "regal"})]
    for k, (lit, jal, muster) in enumerate(seiten):
        with m.trafo(bau.R(90.0 * k, 'Z')):
            hh_seite(m, mt, lit, (mt["metall"], 0.08), mt["dunkel"], deko=_buero_deko(m, mt, muster), jal=jal)
    _ecken(m, mt["metall"], 0.0, 3.0)
    m.rf("+z", 3.0, (-HH + H_RUECK, HH - H_RUECK), (-HH + H_RUECK, HH - H_RUECK), mt["dunkel"])     # Geschossdecke


@modell("hochhaus_eingang")
def hochhaus_eingang(m):
    """Erdgeschoss mit Lobby: Steinsockel, Steinband und Eckpfeiler. Der Eingang ist eine 2 m tiefe Nische über
    vier Felder (vor die Fassade darf wegen der ±6-m-Grenze fast nichts ragen): Marmorboden, Decke mit
    Downlights, zwei Stützen, Pflanzkübel, Drehtür vor der hell erleuchteten Lobby; darüber der Schriftzug
    BYTE TOWER. Hinten ein Lieferanteneingang."""
    mt = hh_mats("#ffeac6", 1.2)
    stein = M("stein", "#cbc3b4")
    gruen = M("pflanze", "#3f6a3a")
    mt["stoff"] = mt["dunkel"]
    D, G, ME, LI = mt["dunkel"], mt["glas"], mt["metall"], mt["licht"]

    def lobby(i, xa, xb):
        y = -HH + H_RUECK - 0.005
        if i in (1, 6):
            teile.ebene(m, [(xa + 0.30, 0.10), (xa + 0.80, 0.10), (xa + 0.95, 1.10), (xa + 0.55, 1.75),
                            (xa + 0.15, 1.10)], D, "y", y, -1)
        if i == 2:
            m.rf("-y", y, (xa + 0.10, xb - 0.05), (0.10, 1.05), D)
        if i == 5:
            m.rf("-y", y, (xa + 0.44, xa + 0.66), (0.08, 0.86), D)
            teile.ebene(m, [(xa + 0.35, 0.86), (xa + 0.75, 0.86), (xa + 0.77, 1.38), (xa + 0.69, 1.46),
                            (xa + 0.41, 1.46), (xa + 0.33, 1.38)], D, "y", y, -1)
            m.rf("-y", y, (xa + 0.46, xa + 0.64), (1.50, 1.72), D)

    # Vorderseite: Lobby links und rechts, in der Mitte (Felder 2…5) die Eingangsnische
    hh_seite(m, mt, (0, 1, 6, 7), (stein, 0.30), stein, deko=lobby, ohne_felder=(2, 3, 4, 5), schwerter=(1, 2, 6, 7))
    for k, lit in ((1, (1, 2, 5, 6)), (2, (0, 3, 4)), (3, (2, 5, 6))):
        with m.trafo(bau.R(90.0 * k, 'Z')):
            hh_seite(m, mt, lit, (stein, 0.30), stein, deko=lobby if k != 2 else None,
                     ohne_felder=(6,) if k == 2 else ())
    _ecken(m, stein, 0.0, 3.0, d=0.45)
    m.rf("+z", 3.0, (-HH + H_RUECK, HH - H_RUECK), (-HH + H_RUECK, HH - H_RUECK), D)       # Geschossdecke
    # Eingangsnische: Boden, Seitenwände, Decke mit Downlights, Glasfront mit Drehtür, Lobby dahinter
    wa, wb = -2 * HF, 2 * HF
    yn = -HH + 2.0                         # Glasfront hinten in der Nische
    yt = yn + 1.20                         # Rückwand der Lobby
    m.rf("+z", 0.01, (wa, wb), (-HH, yt), M("marmor", "#d9d3c7"))
    m.rf("+x", wa, (-HH + 0.05, yt), (0.0, H_BR), stein)
    m.rf("-x", wb, (-HH + 0.05, yt), (0.0, H_BR), stein)
    m.rf("-z", H_BR, (wa, wb), (-HH + H_RUECK, yt), D)
    for x in (-1.9, 0.0, 1.9):
        m.rf("-z", H_BR - 0.003, (x - 0.15, x + 0.15), (-HH + 0.75, -HH + 1.05), LI)
    m.rf("-y", yt, (wa, wb), (0.0, H_BR), LI)
    m.rf("-y", yt - 0.005, (-2.40, -1.30), (0.10, 1.05), D)
    teile.schrift(m, "EMPFANG", (-1.85, yt - 0.008, 1.60), 0.10, D)
    teile.ebene(m, [(1.55, 0.10), (2.05, 0.10), (2.20, 1.10), (1.80, 1.80), (1.40, 1.10)], D, "y", yt - 0.005, -1)
    for xa, xb in ((wa, -1.0), (1.0, wb)):
        m.rf("-y", yn, (xa, xb), (0.02, H_BR), G)
        m.rf("+y", yn + 0.005, (xa, xb), (0.02, H_BR), G)
    for x in (wa + 0.04, -1.95, -1.0, 1.0, 1.95, wb - 0.04):
        m.quader((x - 0.04, yn - 0.05, 0.0), (x + 0.04, yn + 0.01, H_BR), ME, ohne="-z +z")
    # Stützen, Pflanzkübel, Fußmatte, Schriftzug über der Nische
    for x in (-1.45, 1.45):
        m.zyl((x, -HH + 0.45, 0.0), (x, -HH + 0.45, H_BR), 0.11, 10, ME, deckel=(False, False))
    for x in (-2.35, 2.35):
        m.quader((x - 0.35, -HH + 0.15, 0.0), (x + 0.35, -HH + 0.85, 0.50), stein, fase=0.02, kanten="+z", ohne="-z")
        m.rf("+z", 0.506, (x - 0.30, x + 0.30), (-HH + 0.20, -HH + 0.80), D)
        for dx, rr in ((-0.12, 0.20), (0.15, 0.16)):
            m.kugel((x + dx, -HH + 0.50, 0.50 + rr * 0.8), rr, 8, 4, gruen)
    m.rf("+z", 0.016, (-1.20, 1.20), (-HH + 0.25, yn - 1.0), D)
    teile.schrift(m, "BYTE TOWER", (0.0, -HH + 0.05 - 0.006, 2.83), 0.20, ME)
    # Drehtür: Glaszylinder (innen und außen sichtbar), Dach, vier Flügel, Mittelsäule
    cx, cy, r = 0.0, yn, 1.0
    n = 12
    for k in range(n):
        w0, w1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        if k in (2, 3, 8, 9):
            continue                           # Durchgänge vorne und hinten offen
        a = (cx + r * math.cos(w0), cy + r * math.sin(w0))
        b = (cx + r * math.cos(w1), cy + r * math.sin(w1))
        q = [(a[0], a[1], 0.02), (b[0], b[1], 0.02), (b[0], b[1], 2.30), (a[0], a[1], 2.30)]
        wm = (w0 + w1) / 2
        m.poly(q, G, (math.cos(wm), math.sin(wm), 0.0))
        m.poly(q, G, (-math.cos(wm), -math.sin(wm), 0.0))
    m.dreh([(0.0, 2.55), (1.05, 2.55), (1.05, 2.30), (0.0, 2.30)], n, ME, M=bau.T(cx, cy, 0.0), glatt=None)
    for w in (45.0, 135.0):
        c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
        q = [(cx - 0.97 * c, cy - 0.97 * s, 0.05), (cx + 0.97 * c, cy + 0.97 * s, 0.05),
             (cx + 0.97 * c, cy + 0.97 * s, 2.25), (cx - 0.97 * c, cy - 0.97 * s, 2.25)]
        m.poly(q, G, (-s, c, 0.0))
        m.poly(q, G, (s, -c, 0.0))
    m.zyl((cx, cy, 0.02), (cx, cy, 2.30), 0.05, 6, ME)
    # Lieferanteneingang hinten (Feld 6 der Rückseite): Tür, Lampe
    with m.trafo(bau.R(180.0, 'Z')):
        xa, xb = _feld(6)
        m.rf("-y", -HH + H_RUECK, (xa, xb), (0.30, H_BR), D)
        m.rf("-y", -HH + H_RUECK - 0.005, (xb - 0.14, xb - 0.08), (1.00, 1.30), ME)
        m.rf("-y", -HH + 0.045, ((xa + xb) / 2 - 0.10, (xa + xb) / 2 + 0.10), (H_BR + 0.05, H_BR + 0.15), LI)


@modell("hochhaus_dach")
def hochhaus_dach(m):
    """Dach: Attika mit Glasschwertern und Abdeckblech, Kiesdach, Hubschrauberlandeplatz auf Stützen (H im
    Kreis, grüne Randfeuer, Stahltreppe), leeres Schild für den Spielernamen an der Vorderkante,
    Treppenhaus-Aufbau mit Antenne und rotem Flugfeuer, zwei Klimageräte."""
    me = M("metall", "#a4a9ad")
    D = M("lack", "#2c3238")
    kies = M("beton", "#6c6a66")
    weiss = M("schild", "#efede6")
    gruen = M("leuchtend", "#7fe08a", emit=1.5)
    rot = M("leuchtend", "#ff4b3e", emit=1.5)
    za, zd = 1.10, 0.30                  # Oberkante Attika, Dachfläche
    ai = HH - 0.30                       # Innenkante der Attika
    for k in range(4):
        with m.trafo(bau.R(90.0 * k, 'Z')):
            m.rf("-y", -HH + 0.05, (-HH + H_ECK, HH - H_ECK), (0.0, za), D)
            for i in range(1, 8):
                x = -HH + i * HF
                m.quader((x - H_SCHWERT, -HH, 0.0), (x + H_SCHWERT, -HH + H_GLAS, za), me, ohne="+y -z +z")
            m.rf("+y", -ai, (-ai, ai), (zd, za), me)
    _ecken(m, me, 0.0, za)
    m.sweep([(-HH, -HH, za), (HH, -HH, za), (HH, HH, za), (-HH, HH, za)], bau.rechteck(0.0, 0.0, 0.35, 0.07), me,
            normale=(0.0, 0.0, 1.0), zu=True)
    m.rf("+z", zd, (-ai, ai), (-ai, ai), kies)
    # Landeplatz
    pc = (0.0, 0.80)
    ph, zp0, zp1 = 3.80, 1.45, 1.65
    for x in (-3.2, 0.0, 3.2):
        for y in (-2.4, 0.8, 4.0):
            m.quader((x - 0.08, y - 0.08, zd), (x + 0.08, y + 0.08, zp0), me, ohne="-z +z")
    m.quader((-ph, pc[1] - ph, zp0), (ph, pc[1] + ph, zp1), me, ohne="+z")
    m.rf("+z", zp1, (-ph, ph), (pc[1] - ph, pc[1] + ph), kies)
    z = zp1 + 0.004
    for (xa, xb, ya, yb) in ((-ph + 0.05, ph - 0.05, pc[1] - ph + 0.05, pc[1] - ph + 0.20),
                             (-ph + 0.05, ph - 0.05, pc[1] + ph - 0.20, pc[1] + ph - 0.05),
                             (-ph + 0.05, -ph + 0.20, pc[1] - ph + 0.20, pc[1] + ph - 0.20),
                             (ph - 0.20, ph - 0.05, pc[1] - ph + 0.20, pc[1] + ph - 0.20)):
        m.rf("+z", z, (xa, xb), (ya, yb), weiss)
    n = 20
    for k in range(n):
        w0, w1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        pts = [(pc[0] + r * math.cos(w), pc[1] + r * math.sin(w), z) for r, w in ((3.0, w0), (3.0, w1), (2.75, w1),
                                                                                    (2.75, w0))]
        m.poly(pts, weiss, (0.0, 0.0, 1.0))
    hx0, hy0 = pc[0], pc[1]
    for (xa, xb, ya, yb) in ((hx0 - 0.75, hx0 - 0.45, hy0 - 1.0, hy0 + 1.0), (hx0 + 0.45, hx0 + 0.75, hy0 - 1.0,
                                                                               hy0 + 1.0),
                             (hx0 - 0.45, hx0 + 0.45, hy0 - 0.15, hy0 + 0.15)):
        m.rf("+z", z, (xa, xb), (ya, yb), weiss)
    for k in range(8):
        w = 2 * math.pi * k / 8 + math.pi / 8
        x = max(-ph + 0.10, min(ph - 0.10, 4.6 * math.cos(w)))
        y = pc[1] + max(-ph + 0.10, min(ph - 0.10, 4.6 * math.sin(w)))
        m.quader((x - 0.05, y - 0.05, zp1), (x + 0.05, y + 0.05, zp1 + 0.06), gruen, ohne="-z")
    # Stahltreppe zum Landeplatz (links)
    xa, xb = -4.72, -3.92
    for k in range(6):
        zk = zd + (zp1 - zd) * (k + 1) / 6
        yk = 2.90 - 0.25 * k
        m.quader((xa, yk - 0.25, zk - 0.04), (xb, yk, zk), me)
    for x in (xa - 0.02, xb + 0.02):
        m.stab((x, 3.05, zd), (x, 1.40, zp1), 0.12, 0.03, me, normale=(1.0, 0.0, 0.0))
    m.stab((xa - 0.02, 3.00, zd + 1.0), (xa - 0.02, 1.45, zp1 + 1.0), 0.04, 0.04, me, normale=(1.0, 0.0, 0.0))
    for y, zz in ((3.00, zd), (1.45, zp1)):
        m.zyl((xa - 0.02, y, zz), (xa - 0.02, y, zz + 1.0), 0.02, 4, me, deckel=(False, False))
    # Schild für den Spielernamen (UV 0–1) auf einem Stahlgestell an der Vorderkante
    ys = -HH + 0.50
    m.quader((-4.28, ys + 0.005, 1.67), (4.28, ys + 0.08, 3.03), me, ohne="-z")
    m.rf("-y", ys, (-4.20, 4.20), (1.75, 2.95), weiss)
    for x in (-3.6, 0.0, 3.6):
        m.quader((x - 0.06, ys + 0.08, zd), (x + 0.06, ys + 0.20, 1.67), me, ohne="-z +z")
        m.stab((x, ys + 0.14, 1.50), (x, ys + 1.10, zd), 0.06, 0.06, me, normale=(1.0, 0.0, 0.0))
    # Treppenhaus-Aufbau hinten rechts mit Tür, Antenne und Flugfeuer
    tx0, tx1, ty0, ty1, zt = 4.00, HH - 0.32, 2.60, HH - 0.32, 2.80
    m.quader((tx0, ty0, zd), (tx1, ty1, zt), me, ohne="-z")
    m.quader((tx0 - 0.04, ty0 - 0.04, zt), (tx1 + 0.0, ty1 + 0.0, zt + 0.06), D, ohne="-z")
    m.rf("-x", tx0 - 0.004, (3.40, 4.30), (zd, 2.40), D)
    m.rf("-x", tx0 - 0.008, (3.48, 3.60), (1.30, 1.36), me)
    ax, ay = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    m.zyl((ax, ay, zt + 0.06), (ax, ay, 3.85), 0.04, 6, me, deckel=(False, False))
    for zz, lg in ((3.20, 0.60), (3.50, 0.40)):
        m.stab((ax - lg / 2, ay, zz), (ax + lg / 2, ay, zz), 0.02, 0.02, me)
    m.kugel((ax, ay, 3.90), 0.06, 6, 3, rot)
    # Klimageräte hinten links
    for y0 in (3.40, 4.55):
        m.quader((-ai + 0.10, y0, zd), (-ai + 1.40, y0 + 0.95, 1.20), me, fase=0.02, kanten="+z", ohne="-z")
        m.poly([(-ai + 0.75 + x, y0 + 0.475 + y, 1.204) for x, y in bau.kreis(0.34, 10)], D, (0.0, 0.0, 1.0))
