# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 1: Zubehör (Waffeleisen mit Deckel, Waffeln, Teller, Becher, Getränkekühlschrank,
Kakao-/Kaffeemaschine, Kasse mit Schublade, Geld, Kauf-Feld).

Waffeleisen und Kasse stehen so, wie sie im Stand stehen: Kundenseite −Y, Bedienseite +Y (Griffe, Tasten,
Schublade). Die Stände bauen den festen Teil mit denselben Funktionen (eisen_basis, kasse_basis) ein; Deckel und
Schublade docken dort genauso an.
"""
import math

import bau
import teile
from bau import modell


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


# ------------------------------------------------------------------------------
# Waffeleisen
# ------------------------------------------------------------------------------

EISEN_FARBE = "#b9bcbf"
EISEN_SCHARNIER = (0.0, -0.19, 0.08)
EISEN_PLATTEN = ((-0.066, 0.066), (-0.15, 0.03))    # Mitten in X, Bereich in Y (je 11,8 × 18 cm)


def eisen_mats(lampe=True):
    return {"koerper": M("metall", EISEN_FARBE), "platte": M("metall", "#2f3133"),
            "rippe": M("metall", "#56595c"), "griff": M("plastik", "#1f1f1f"),
            "lampe": M("leuchtend", "#ff8a2a", emit=1.0) if lampe else None}


def _waffelgitter(m, mat, z, richtung, xc, y0, y1, breite=0.006):
    """Rippen einer Waffelplatte (3 längs, 5 quer) als Flächen auf Höhe z, sichtbar nach richtung (+z/−z)."""
    for dx in (-0.0295, 0.0, 0.0295):
        m.rf(richtung, z, (xc + dx - breite / 2, xc + dx + breite / 2), (y0 + 0.004, y1 - 0.004), mat)
    ym = (y0 + y1) / 2
    for k in (-2, -1, 0, 1, 2):
        y = ym + k * 0.03
        m.rf(richtung, z, (xc - 0.055, xc + 0.055), (y - breite / 2, y + breite / 2), mat)


def eisen_basis(m, mt, name="waffeleisen_deckel", voll=True):
    """Unterteil des Waffeleisens (Ursprung: Mitte unten, noch nicht zentriert). Meldet den Andockpunkt name für
    den Deckel. voll=False: einfacher (für die Stände) – ohne Füße, Gitter und Kabel."""
    z1 = 0.062
    z0 = 0.012 if voll else 0.0
    m.quader((-0.15, -0.20, z0), (0.15, 0.10, z1), mt["koerper"], fase=0.008, kanten="+z")
    if voll:
        for x in (-0.12, 0.12):
            for y in (-0.17, 0.07):
                m.zyl((x, y, 0.0), (x, y, z0), 0.012, 6, mt["griff"], deckel=(False, False))
    # untere Backplatten (2 mm über dem Gehäuse) mit Rippen
    (xa, xb), (ya, yb) = EISEN_PLATTEN
    for xc in (xa, xb):
        m.rf("+z", z1 + 0.002, (xc - 0.059, xc + 0.059), (ya, yb), mt["platte"])
        if voll:
            _waffelgitter(m, mt["rippe"], z1 + 0.004, "+z", xc, ya, yb)
    # Scharnier hinten (zwei äußere Ösen)
    for xa_, xb_ in ((-0.10, -0.05), (0.05, 0.10)):
        m.quader((xa_, -0.205, 0.05), (xb_, -0.175, 0.09), mt["griff"])
    # Tragegriff vorne (zur Bedienseite)
    m.sweep([(-0.08, 0.095, 0.037), (-0.08, 0.235, 0.037), (0.08, 0.235, 0.037), (0.08, 0.095, 0.037)],
            bau.rechteck(-0.008, -0.008, 0.008, 0.008, fase=0.003), mt["griff"], normale=(0.0, 0.0, 1.0),
            deckel=(False, False))
    # Drehknopf und Kontrolllampe
    m.zyl((-0.115, 0.098, 0.037), (-0.115, 0.118, 0.037), 0.013, 8, mt["griff"], deckel=(False, True))
    if mt.get("lampe") is not None:
        m.zyl((0.115, 0.098, 0.037), (0.115, 0.106, 0.037), 0.006, 6, mt["lampe"], deckel=(False, True))
    if voll:
        m.rohr([(0.11, -0.195, 0.03), (0.11, -0.215, 0.02), (0.11, -0.222, 0.004)], 0.004, 4, mt["griff"],
               deckel=(False, True), glatt=None)
    m.punkt(name, EISEN_SCHARNIER)


@modell("waffeleisen")
def waffeleisen(m):
    eisen_basis(m, eisen_mats(), voll=True)


@modell("waffeleisen_deckel")
def waffeleisen_deckel(m):
    mt = eisen_mats(lampe=False)
    holz = M("holz", "#7a5232")
    za, zb = 0.074, 0.114
    m.quader((-0.14, -0.185, za), (0.14, 0.092, zb), mt["koerper"], fase=0.012, kanten="+z")
    # obere Backplatten an der Unterseite (2 mm darunter), Rippen noch 2 mm tiefer
    (xa, xb), (ya, yb) = EISEN_PLATTEN
    for xc in (xa, xb):
        m.rf("-z", za - 0.002, (xc - 0.059, xc + 0.059), (ya, yb), mt["platte"])
        _waffelgitter(m, mt["rippe"], za - 0.004, "-z", xc, ya, yb)
    # Scharnier-Öse, Plakette, Bügelgriff aus Holz
    m.quader((-0.045, -0.205, 0.065), (0.045, -0.175, 0.095), mt["griff"])
    m.rf("+z", zb + 0.002, (-0.04, 0.04), (-0.10, -0.06), mt["griff"])
    for x in (-0.11, 0.11):
        m.rf("+z", zb + 0.002, (x - 0.006, x + 0.006), (-0.15, 0.06), mt["rippe"])
    m.sweep([(-0.06, 0.07, zb - 0.004), (-0.06, 0.128, zb + 0.014), (0.06, 0.128, zb + 0.014), (0.06, 0.07, zb - 0.004)],
            bau.rechteck(-0.009, -0.009, 0.009, 0.009, fase=0.003), holz, normale=(0.0, 0.0, 1.0),
            deckel=(False, False))
    m.drehpunkt(EISEN_SCHARNIER)


# ------------------------------------------------------------------------------
# Waffeln
# ------------------------------------------------------------------------------

WAFFEL_H = 0.025


def waffel_basis(m, teig_farbe="#b5772f", rippe_farbe="#ddab5a"):
    """Brüsseler Waffel 11 × 17 cm: dunklerer Boden (Taschen), helles Rippengitter mit Rand."""
    teig = M("essen", teig_farbe)
    rippe = M("essen", rippe_farbe)
    x, y, h0, h = 0.055, 0.085, 0.016, WAFFEL_H
    m.quader((-x, -y, 0.0), (x, y, h0), teig, ohne="-z")
    r = 0.008
    for a, b in (((-x, -y), (x, -y + r)), ((-x, y - r), (x, y)), ((-x, -y + r), (-x + r, y - r)),
                 ((x - r, -y + r), (x, y - r))):
        m.quader((a[0], a[1], h0), (b[0], b[1], h), rippe, fase=0.002, kanten="+z", ohne="-z")
    br = 0.006
    for dx in (-0.0235, 0.0, 0.0235):
        m.quader((dx - br / 2, -y + r, h0), (dx + br / 2, y - r, h - 0.001), rippe, ohne="-z -y +y")
    for k in range(1, 6):
        yy = -y + r + k * (2 * (y - r)) / 6
        m.quader((-x + r, yy - br / 2, h0), (x - r, yy + br / 2, h - 0.001), rippe, ohne="-z -x +x")


@modell("waffel")
def waffel(m):
    waffel_basis(m)


@modell("waffel_puderzucker")
def waffel_puderzucker(m):
    waffel_basis(m)
    zucker = M("essen", "#f4f1ea")
    # Zucker liegt auf den Rippen (1 mm darüber) und als Häufchen in den Taschen
    x, y, r = 0.055, 0.085, 0.008
    zr = WAFFEL_H                                   # Oberkante der inneren Rippen + 1 mm
    for dx, (ya, yb) in zip((-0.0235, 0.0, 0.0235), ((-0.05, 0.03), (-0.068, 0.062), (-0.02, 0.055))):
        m.rf("+z", zr, (dx - 0.003, dx + 0.003), (ya, yb), zucker)
    for k, (xa, xb) in zip(range(1, 6), ((-0.02, 0.03), (-0.04, 0.035), (-0.045, 0.045), (-0.03, 0.04),
                                         (-0.01, 0.03))):
        yy = -y + r + k * (2 * (y - r)) / 6
        m.rf("+z", zr, (xa, xb), (yy - 0.003, yy + 0.003), zucker)
    m.rf("+z", WAFFEL_H + 0.001, (-0.03, 0.03), (-y, -y + r), zucker)
    m.rf("+z", WAFFEL_H + 0.001, (x - r, x), (-0.04, 0.03), zucker)
    for i, (cx, cy) in enumerate(((0.012, -0.012), (-0.035, 0.035), (0.035, 0.064), (0.012, -0.068),
                                  (-0.012, 0.012), (0.035, -0.038), (-0.035, -0.038), (0.012, 0.038))):
        s = 0.007 + 0.002 * (i % 2)
        m.rf("+z", 0.018, (cx - s, cx + s), (cy - s, cy + s), zucker)


@modell("waffel_schoko")
def waffel_schoko(m):
    waffel_basis(m)
    schoko = M("essen", "#4a2a1a")
    z = WAFFEL_H + 0.0025
    pfad = [(-0.045, -0.072), (0.042, -0.05), (-0.04, -0.022), (0.044, 0.004), (-0.042, 0.03), (0.04, 0.056),
            (-0.03, 0.074)]
    for (ax, ay), (bx, by) in zip(pfad, pfad[1:]):
        m.stab((ax, ay, z), (bx, by, z), 0.007, 0.003, schoko)
    teile.ebene(m, teile.fleck((0.004, 0.0), 0.022, 8, 7, zack=0.25), schoko, "z", WAFFEL_H + 0.002, 1)


def erdbeere(m, mitte, laenge, winkel, rot, gruen):
    """Liegende Erdbeere: Spitze in Richtung winkel (Grad, um Z), Blätter am dicken Ende."""
    cx, cy, cz = mitte
    r = laenge * 0.42
    Mx = bau.T(cx, cy, cz + r * 0.85) @ bau.R(winkel, 'Z') @ bau.R(90, 'Y')
    m.dreh([(0.0, -laenge * 0.45), (r * 0.8, -laenge * 0.38), (r, -laenge * 0.12), (r * 0.6, laenge * 0.25),
            (0.0, laenge * 0.5)], 5, rot, M=Mx, glatt=60)
    # Blätter: flacher Fünfstern quer zur Achse am dicken Ende
    w = math.radians(winkel)
    d = (math.cos(w), math.sin(w))
    ex, ey, ez = cx - d[0] * laenge * 0.47, cy - d[1] * laenge * 0.47, cz + r * 0.85
    pts = []
    for k in range(10):
        a = 2 * math.pi * k / 10
        rr = 0.011 if k % 2 == 0 else 0.005
        u, v = rr * math.cos(a), rr * math.sin(a)
        pts.append((ex - d[1] * u, ey + d[0] * u, ez + v))
    for k in range(0, 10, 2):
        m.poly([(ex - d[0] * 0.001, ey - d[1] * 0.001, ez), pts[k - 1], pts[k], pts[(k + 1) % 10]], gruen,
               (-d[0], -d[1], 0.0))


@modell("waffel_erdbeeren")
def waffel_erdbeeren(m):
    waffel_basis(m)
    rot = M("essen", "#c0262d")
    gruen = M("pflanze", "#4f8a32")
    z = WAFFEL_H - 0.001
    for (x, y, w) in ((-0.018, -0.045, 20.0), (0.02, 0.0, 160.0), (-0.012, 0.05, 75.0)):
        erdbeere(m, (x, y, z), 0.034, w, rot, gruen)


def sahnetupfer(m, mitte, r, h, mat):
    """Sahnetupfer aus der Spritztülle: sternförmige Ringe, gedreht, oben spitz."""
    cx, cy, cz = mitte
    ringe = []
    for j, (f, z) in enumerate(((1.0, 0.0), (0.92, 0.32), (0.68, 0.62), (0.36, 0.86))):
        ring = []
        for k in range(10):
            a = 2 * math.pi * k / 10 + j * 0.35
            rr = r * f * (1.0 if k % 2 == 0 else 0.8)
            ring.append((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + h * z))
        ringe.append(ring)
    ringe.append([(cx + r * 0.08, cy, cz + h)])
    m.loft(ringe, mat, deckel=(False, False), glatt=80)


@modell("waffel_sahne")
def waffel_sahne(m):
    waffel_basis(m)
    sahne = M("essen", "#f6f1e4")
    z = WAFFEL_H - 0.002
    sahnetupfer(m, (-0.008, -0.035, z), 0.03, 0.045, sahne)
    sahnetupfer(m, (0.01, 0.038, z), 0.026, 0.038, sahne)


# ------------------------------------------------------------------------------
# Geschirr
# ------------------------------------------------------------------------------

@modell("teller")
def teller(m):
    weiss = M("keramik", "#f2efe8")
    blau = M("keramik", "#5a7fa8")
    prof = [(0.0, 0.006), (0.075, 0.006), (0.09, 0.01), (0.114, 0.021), (0.12, 0.024), (0.12, 0.021),
            (0.092, 0.006), (0.066, 0.0), (0.058, 0.0), (0.056, 0.003), (0.0, 0.003)]
    mats = [weiss, weiss, weiss, blau, weiss, weiss, weiss, weiss, weiss, weiss]
    m.dreh(prof, 14, weiss, mats=mats, glatt=50)


@modell("becher")
def becher(m):
    papier = M("plastik", "#f4f1ea")
    huelle = M("holz", "#b08a5a")
    deckel = M("plastik", "#3a2a22")
    prof = [(0.0, 0.0), (0.028, 0.0), (0.0315, 0.03), (0.0365, 0.075), (0.040, 0.105), (0.043, 0.107),
            (0.043, 0.113), (0.039, 0.116), (0.030, 0.118), (0.0, 0.118)]
    mats = [papier, papier, huelle, papier, deckel, deckel, deckel, deckel, deckel]
    m.dreh(prof, 12, papier, mats=mats, glatt=50)
    # Trinköffnung im Deckel
    m.quader((-0.008, -0.037, 0.116), (0.008, -0.027, 0.121), deckel, ohne="-z")


# ------------------------------------------------------------------------------
# Getränkekühlschrank
# ------------------------------------------------------------------------------

@modell("getraenkekuehlschrank")
def getraenkekuehlschrank(m):
    rot = M("lack", "#b8322c")
    innen = M("plastik", "#e3e6e8")
    dunkel = M("plastik", "#24262a")
    glas = M("glas", "#a9c3cc")
    licht = M("leuchtend", "#f4f6f8", emit=1.2)
    dose = M("metall", "#c6cacd")
    x, y0, y1, h = 0.30, -0.31, 0.31, 1.70
    xo, zo0, zo1 = 0.255, 0.17, 1.45          # Öffnung (innen)
    yi = y0 + 0.04                             # Innenraum beginnt hinter der Front
    # Gehäuse: Seiten, Rückwand, Deckel, Sockel; Front mit Öffnung
    for sx in (-1, 1):
        xa, xb = sorted((sx * x, sx * xo))
        m.quader((xa, y0, 0.0), (xb, y1, h), rot, ohne="-z")
    m.quader((-xo, y1 - 0.04, 0.0), (xo, y1, h), rot, ohne="-x +x -z")
    m.quader((-xo, y0, zo1), (xo, y1 - 0.04, h), rot, ohne="-x +x +y")
    m.quader((-xo, y0, 0.0), (xo, y1 - 0.04, zo0), rot, ohne="-x +x -z +y")
    # Innenverkleidung
    m.rf("-y", y1 - 0.042, (-xo + 0.002, xo - 0.002), (zo0, zo1), innen)
    for sx in (-1, 1):
        m.rf("-x" if sx > 0 else "+x", sx * (xo - 0.002), (yi, y1 - 0.04), (zo0, zo1), innen)
    m.rf("-z", zo1 - 0.002, (-xo, xo), (yi, y1 - 0.04), innen)
    m.rf("+z", zo0 + 0.002, (-xo, xo), (yi, y1 - 0.04), innen)
    # Lichtleiste innen oben, Leuchtkasten über der Tür
    m.quader((-0.20, yi + 0.01, zo1 - 0.03), (0.20, yi + 0.04, zo1 - 0.002), licht, ohne="+z")
    m.quader((-0.27, y0 - 0.012, 1.49), (0.27, y0, 1.66), licht, ohne="+y")
    # Lüftungsgitter unten
    m.rf("-y", y0 - 0.002, (-0.26, 0.26), (0.03, 0.14), dunkel)
    for i in range(6):
        z = 0.045 + i * 0.016
        m.rf("-y", y0 - 0.004, (-0.24, 0.24), (z, z + 0.006), rot)
    # Fächer mit Ware
    boeden = (zo0 + 0.002, 0.48, 0.80, 1.12)
    for zb in boeden[1:]:
        m.quader((-xo, yi, zb - 0.012), (xo, y1 - 0.04, zb), dose, ohne="-x +x +y")
    for j, zb in enumerate(boeden):
        for i in range(5):
            xx = -0.2 + i * 0.1
            yy = yi + 0.07
            art = (i + j) % 3
            if art == 0:
                m.zyl((xx, yy, zb), (xx, yy, zb + 0.12), 0.033, 6, rot if j % 2 else dose, deckel=(False, True),
                      glatt=None)
            elif art == 1:
                m.dreh([(0.034, 0.0), (0.034, 0.16), (0.012, 0.21), (0.012, 0.235), (0.0, 0.235)], 6, dunkel,
                       M=bau.T(xx, yy, zb), glatt=50)
            else:
                m.dreh([(0.032, 0.0), (0.032, 0.15), (0.011, 0.20), (0.011, 0.222), (0.0, 0.222)], 6, glas,
                       M=bau.T(xx, yy, zb), glatt=50)
    # Glastür mit Rahmen, Griff und Scharnieren
    yt = y0 - 0.025
    m.rf("-y", yt, (-0.245, 0.245), (zo0 + 0.02, zo1 - 0.02), glas)
    for (a, b) in (((-0.275, zo0 - 0.01), (-0.245, zo1 + 0.01)), ((0.245, zo0 - 0.01), (0.275, zo1 + 0.01)),
                   ((-0.245, zo0 - 0.01), (0.245, zo0 + 0.02)), ((-0.245, zo1 - 0.02), (0.245, zo1 + 0.01))):
        m.quader((a[0], yt - 0.004, a[1]), (b[0], y0, b[1]), dunkel, ohne="+y")
    m.quader((0.205, yt - 0.04, 0.55), (0.225, yt - 0.025, 1.05), dose)
    for z in (0.62, 0.98):
        m.quader((0.205, yt - 0.025, z - 0.01), (0.225, yt - 0.004, z + 0.01), dose)
    for z in (zo0 - 0.01, zo1 - 0.02):
        m.quader((-0.30, yt - 0.01, z), (-0.27, y0, z + 0.03), dunkel, ohne="+y")


# ------------------------------------------------------------------------------
# Kakao- und Kaffeemaschine
# ------------------------------------------------------------------------------

@modell("kaffeemaschine")
def kaffeemaschine(m):
    lack = M("lack", "#2b2d31")
    chrom = M("chrom", "#c9ccce")
    schwarz = M("plastik", "#151617")
    licht = M("leuchtend", "#9fd2ff", emit=0.8)
    glas = M("glas", "#8a9aa2")
    bohnen = M("essen", "#4a2e1e")
    x, y0, y1, h = 0.17, -0.20, 0.23, 0.50
    nx, nz0, nz1, nt = 0.10, 0.05, 0.27, 0.12      # Ausgabenische
    teile.wand(m, -x, x, y0, y0 + 0.02, 0.0, h, [(-nx, nx, nz0, nz1)], lack, unten=False)
    m.quader((-x, y0 + 0.02, 0.0), (x, y1, h), lack, fase=0.012, kanten="+z", ohne="-z -y")
    # Nische: Rückwand, Seiten, Decke (innen sichtbar)
    yn = y0 + nt
    m.rf("-y", yn, (-nx, nx), (nz0, nz1), schwarz)
    m.rf("+x", -nx, (y0, yn), (nz0, nz1), lack)
    m.rf("-x", nx, (y0, yn), (nz0, nz1), lack)
    m.rf("-z", nz1, (-nx, nx), (y0, yn), lack)
    # Ausgabe: Block mit zwei Düsen
    m.quader((-0.05, y0 + 0.03, nz1 - 0.035), (0.05, yn, nz1), schwarz, ohne="+z +y")
    for dx in (-0.02, 0.02):
        m.zyl((dx, y0 + 0.055, nz1 - 0.035), (dx, y0 + 0.055, nz1 - 0.055), 0.007, 6, chrom, deckel=(False, True))
    # Abtropfschale mit Gitter
    m.quader((-0.115, y0 - 0.03, 0.0), (0.115, yn, nz0 + 0.012), chrom, fase=0.004, kanten="+z", ohne="-z")
    for i in range(6):
        xx = -0.085 + i * 0.034
        m.rf("+z", nz0 + 0.014, (xx - 0.006, xx + 0.006), (y0 - 0.02, yn - 0.01), schwarz)
    # Bedienfeld: Chromblende, Anzeige, Tasten
    yf = y0 - 0.002
    m.rf("-y", yf, (-0.15, 0.15), (0.30, 0.48), chrom)
    m.rf("-y", yf - 0.002, (-0.09, 0.09), (0.40, 0.46), licht)
    for i in range(4):
        xx = -0.09 + i * 0.06
        m.quader((xx - 0.018, yf - 0.008, 0.32), (xx + 0.018, yf - 0.002, 0.37), schwarz, ohne="+y")
    # Bohnenbehälter oben (Glas, Bohnen sichtbar), schwarzer Deckel
    m.quader((-0.09, -0.02, h), (0.09, 0.16, h + 0.035), bohnen, ohne="-z")
    m.quader((-0.10, -0.03, h), (0.10, 0.17, h + 0.05), glas, ohne="-z +z")
    m.quader((-0.105, -0.035, h + 0.05), (0.105, 0.175, h + 0.06), schwarz, fase=0.004, kanten="+z")


# ------------------------------------------------------------------------------
# Kasse und Schublade
# ------------------------------------------------------------------------------

KASSE_SCHUB = (0.0, 0.20, 0.012)


def kasse_mats(licht=True):
    return {"koerper": M("plastik", "#33363b"), "tasten": M("plastik", "#d9d9d4"),
            "licht": M("leuchtend", "#a8e0a0", emit=0.8) if licht else None}


def kasse_basis(m, mt, name="kasse_schublade", voll=True):
    """Kasse ohne Schublade (Ursprung Mitte unten, noch nicht zentriert): Unterteil mit Schubladenfach (offen nach
    +Y), Tastenpult zur Bedienseite, Anzeige beidseitig auf einem Mast, Bondrucker. Meldet den Andockpunkt name."""
    k = mt["koerper"]
    # Unterteil mit Fach
    m.quader((-0.20, -0.20, 0.092), (0.20, 0.20, 0.10), k)
    for xa, xb in ((-0.20, -0.185), (0.185, 0.20)):
        m.quader((xa, -0.20, 0.0), (xb, 0.20, 0.092), k, ohne="-z +z")
    m.quader((-0.185, -0.20, 0.0), (0.185, -0.185, 0.092), k, ohne="-z +z -x +x")
    m.quader((-0.185, -0.185, 0.0), (0.185, 0.20, 0.012), k, ohne="-z -x +x -y")
    # Tastenpult (Keil, Schräge zur Bedienseite)
    m.sweep([(-0.19, 0.0, 0.0), (0.19, 0.0, 0.0)], [(0.19, 0.10), (0.19, 0.118), (-0.04, 0.17), (-0.04, 0.10)], k,
            normale=(0.0, 0.0, 1.0), offen=True)
    nrm = (0.0, 0.052, 0.23)
    ln = math.sqrt(nrm[1] ** 2 + nrm[2] ** 2)
    ny, nz = nrm[1] / ln, nrm[2] / ln
    reihen = 4 if voll else 2
    for j in range(reihen):
        s0 = 0.10 + j * (0.75 / reihen)
        s1 = s0 + 0.75 / reihen * 0.7
        for i in range(5 if voll else 1):
            if voll:
                xa, xb = -0.15 + i * 0.062, -0.15 + i * 0.062 + 0.045
            else:
                xa, xb = -0.15, 0.15
            pts = []
            for (xx, s) in ((xa, s0), (xb, s0), (xb, s1), (xa, s1)):
                yy, zz = 0.19 - 0.23 * s, 0.118 + 0.052 * s
                pts.append((xx, yy + ny * 0.002, zz + nz * 0.002))
            m.poly(pts, mt["tasten"], (0.0, ny, nz))
    # Mast mit Anzeige (Kunde −Y, Bedienung +Y)
    m.quader((-0.012, -0.142, 0.10), (0.012, -0.118, 0.225), k, ohne="-z")
    m.quader((-0.075, -0.16, 0.22), (0.075, -0.10, 0.29), k, fase=0.006, kanten="y")
    if mt.get("licht") is not None:
        m.rf("-y", -0.162, (-0.06, 0.06), (0.232, 0.278), mt["licht"])
        m.rf("+y", -0.098, (-0.06, 0.06), (0.232, 0.278), mt["licht"])
    # Bondrucker mit Papier
    if voll:
        m.quader((-0.19, -0.19, 0.10), (-0.10, -0.06, 0.16), k, fase=0.008, kanten="+z", ohne="-z")
        m.quader((-0.17, -0.105, 0.16), (-0.12, -0.103, 0.20), mt["tasten"])
    m.punkt(name, KASSE_SCHUB)


@modell("kasse")
def kasse(m):
    kasse_basis(m, kasse_mats(), voll=True)


@modell("kasse_schublade")
def kasse_schublade(m):
    k = M("plastik", "#33363b")
    fach = M("plastik", "#6b6f75")
    schein_g = M("lack", "#8fb79a")
    schein_b = M("lack", "#8aa6c9")
    gold = M("gold", "#cfa944")
    chrom = M("chrom", "#c9ccce")
    x, y0, y1, z0, z1 = 0.178, -0.155, 0.195, 0.014, 0.088
    # Front (füllt die Öffnung bis auf 2 mm), mit Griffmulde und Schloss
    m.quader((-0.183, y1, z0), (0.183, 0.205, 0.090), k, fase=0.003, kanten="+y")
    m.rf("+y", 0.207, (-0.08, 0.08), (0.06, 0.072), fach)
    m.zyl((0.13, 0.205, 0.066), (0.13, 0.209, 0.066), 0.006, 6, chrom, deckel=(False, True))
    # Wanne: Boden, Seiten, Rückwand
    m.quader((-x, y0, z0), (x, y1, z0 + 0.004), fach, ohne="-z +y")
    for xa, xb in ((-x, -x + 0.004), (x - 0.004, x)):
        m.quader((xa, y0, z0), (xb, y1, z1 - 0.01), fach, ohne="-z +y")
    m.quader((-x + 0.004, y0, z0), (x - 0.004, y0 + 0.004, z1 - 0.01), fach, ohne="-z -x +x")
    # Münzfächer vorne (5), Scheinfächer hinten (4) mit Scheinen
    ym = 0.075
    m.quader((-x + 0.004, ym, z0), (x - 0.004, ym + 0.004, z1 - 0.025), fach, ohne="-z -x +x")
    for i in range(1, 5):
        xx = -x + i * (2 * x) / 5
        m.quader((xx - 0.002, ym + 0.004, z0), (xx + 0.002, y1, z1 - 0.025), fach, ohne="-z -y +y")
    for i in range(5):
        xx = -x + (i + 0.5) * (2 * x) / 5
        m.zyl((xx, 0.135, z0 + 0.004), (xx, 0.135, z0 + 0.004 + 0.006 + 0.002 * (i % 3)), 0.015, 8, gold,
              deckel=(False, True), glatt=None)
    for i in range(1, 4):
        xx = -x + i * (2 * x) / 4
        m.quader((xx - 0.002, y0 + 0.004, z0), (xx + 0.002, ym, z1 - 0.01), fach, ohne="-z -y +y")
    for i in range(4):
        xa = -x + i * (2 * x) / 4 + 0.008
        xb = xa + (2 * x) / 4 - 0.016
        m.quader((xa, y0 + 0.012, z0 + 0.004), (xb, ym - 0.006, z0 + 0.016 + 0.004 * (i % 2)),
                 schein_g if i % 2 == 0 else schein_b, ohne="-z")
    m.drehpunkt(KASSE_SCHUB)


# ------------------------------------------------------------------------------
# Geld und Kauf-Feld
# ------------------------------------------------------------------------------

@modell("geldschein")
def geldschein(m):
    grund = M("lack", "#8fb79a")
    band = M("lack", "#5d8a6c")
    hell = M("lack", "#e4eadf")
    m.quader((-0.07, -0.035, 0.0), (0.07, 0.035, 0.001), grund)
    m.rf("+z", 0.002, (-0.07, 0.02), (-0.012, 0.012), band)
    teile.ebene(m, bau.kreis(0.016, 10, mitte=(0.042, 0.0)), hell, "z", 0.002, 1)
    for x in (-0.062, 0.062):
        m.rf("+z", 0.002, (x - 0.004, x + 0.004), (-0.028, 0.028), band)


@modell("muenze")
def muenze(m):
    gold = M("gold", "#cfa944")
    silber = M("chrom", "#c7c9cb")
    m.dreh([(0.0, 0.0), (0.013, 0.0), (0.013, 0.002), (0.0085, 0.002), (0.0, 0.002)], 12, gold,
           mats=[gold, gold, gold, silber], glatt=None)


@modell("muenzstapel")
def muenzstapel(m):
    gold = M("gold", "#cfa944")
    dunkel = M("gold", "#b08a36")
    silber = M("chrom", "#c7c9cb")
    r, d = 0.013, 0.002
    z = 0.0
    for gruppe, (dx, dy) in zip((4, 4, 3), ((0.0, 0.0), (0.0015, -0.001), (-0.001, 0.0015))):
        prof, mats = [], []
        for k in range(gruppe):
            prof.append((r, z + k * d))
            mats.append(gold if k % 2 == 0 else dunkel)
        prof.append((r, z + gruppe * d))
        oben = z + gruppe * d
        if gruppe == 3:
            prof += [(0.0085, oben), (0.0, oben)]
            mats += [gold, silber]
        else:
            prof.append((0.0, oben))
            mats.append(gold)
        m.dreh(prof, 10, gold, mats=mats, M=bau.T(dx, dy, 0.0), glatt=None)
        z = oben


@modell("kauf_feld")
def kauf_feld(m):
    licht = M("leuchtend", "#7fe08a", emit=1.5)
    grund = M("lack", "#2f6b3c")
    prof = [(0.0, 0.010), (0.68, 0.010), (0.70, 0.020), (0.78, 0.020), (0.80, 0.0)]
    m.dreh(prof, 24, grund, mats=[grund, licht, licht, licht], glatt=None)
    teile.schrift(m, "€", (0.0, 0.0, 0.012), 0.40, licht, ebene="xy")
