# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 1: Waffelstände 1–3 (ersetzen einander am selben Platz).

Die Waffeleisen und die Kasse sind fest eingebaut (gleiche Bau-Funktionen wie die Einzelmodelle, nur einfacher);
die Deckel (waffeleisen_deckel, _2) und die Kassen-Schublade docken über andockpunkte.json an.
Kundenseite ist −Y, der Verkäufer steht auf der +Y-Seite der Theke.
"""
import math

import bau
import teile
from bau import modell
from modelle_zubehoer import EISEN_FARBE, eisen_basis, kasse_basis


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


def bretterfugen(m, seite, wert, a, b, n, mat, breite=0.006, senkrecht=True):
    """n Fugen als schmale Streifen auf einer achsparallelen Fläche (a, b: Bereiche wie bei rf)."""
    for i in range(1, n + 1):
        if senkrecht:
            u = a[0] + (a[1] - a[0]) * i / (n + 1)
            m.rf(seite, wert, (u - breite / 2, u + breite / 2), b, mat)
        else:
            v = b[0] + (b[1] - b[0]) * i / (n + 1)
            m.rf(seite, wert, a, (v - breite / 2, v + breite / 2), mat)


# ------------------------------------------------------------------------------
# Stufe 1: wackliger Klapptisch, Sonnenschirm, ein Waffeleisen, Pappschild
# ------------------------------------------------------------------------------

@modell("waffelstand_1")
def waffelstand_1(m):
    hell = M("plastik", "#e7e4dc")
    metall = M("metall", EISEN_FARBE)
    stoff = M("stoff", "#c8553f")
    pappe = M("holz", "#b9905f")
    dunkel = M("plastik", "#262729")
    lampe = M("leuchtend", "#ff8a2a", emit=1.0)
    zt = 0.74
    # Klapptisch: Kunststoffplatte, zwei Beingestelle; das linke vordere Bein ist zu kurz (Pappe drunter)
    m.quader((-0.60, -0.30, zt - 0.03), (0.60, 0.30, zt), hell, fase=0.008, kanten="+z")
    zb = zt - 0.042
    for x in (-0.47, 0.47):
        unten = 0.014 if x < 0 else 0.0
        m.rohr([(x, -0.25, unten), (x, -0.25, zb), (x, 0.25, zb), (x, 0.25, 0.0)], 0.012, 6, metall)
        m.rohr([(x, -0.25, 0.15), (x, 0.25, 0.15)], 0.009, 4, metall, glatt=None)
        m.rohr([(x, 0.0, 0.15), (x * 0.35, 0.0, zb)], 0.008, 4, metall, glatt=None)
    m.quader((-0.50, -0.28, 0.0), (-0.44, -0.22, 0.014), pappe)
    m.zyl((0.47, -0.25, 0.30), (0.47, -0.25, 0.37), 0.016, 6, hell, deckel=(False, False))
    # Waffeleisen (Deckel dockt an)
    mt = {"koerper": metall, "platte": dunkel, "griff": dunkel, "lampe": lampe}
    with m.trafo(bau.T(0.20, -0.02, zt)):
        eisen_basis(m, mt, "waffeleisen_deckel", voll=False)
    # Kabel: hinten aus dem Eisen, über die Tischkante, zur Steckdosenleiste hinter dem Tisch
    m.rohr([(0.31, -0.21, 0.765), (0.32, -0.245, 0.746), (0.56, -0.255, 0.746), (0.605, -0.24, 0.72),
            (0.62, -0.20, 0.40), (0.63, -0.15, 0.07), (0.64, -0.09, 0.013), (0.55, 0.40, 0.009),
            (0.31, 0.725, 0.009)], 0.005, 4, dunkel, glatt=None)
    # Steckdosenleiste weit hinten, damit der Verkäufer hinter dem Eisen frei steht
    m.quader((0.05, 0.70, 0.0), (0.31, 0.75, 0.04), hell, fase=0.006, kanten="+z")
    for x in (0.10, 0.17, 0.24):
        m.rf("+z", 0.042, (x - 0.018, x + 0.018), (0.71, 0.74), dunkel)
    m.rohr([(0.05, 0.725, 0.008), (-0.08, 0.85, 0.008), (-0.10, 1.10, 0.008)], 0.006, 4, dunkel, glatt=None)
    # Sonnenschirm mit Kunststofffuß
    px, py = -0.30, 0.40
    m.dreh([(0.0, 0.06), (0.20, 0.06), (0.22, 0.0)], 10, dunkel, M=bau.T(px, py, 0.0), glatt=None)
    m.zyl((px, py, 0.06), (px, py, 0.20), 0.03, 6, dunkel, deckel=(False, True))
    za, ze, R = 2.16, 1.86, 1.0
    m.zyl((px, py, 0.20), (px, py, za), 0.019, 6, metall, deckel=(False, False))
    m.zyl((px, py, za - 0.01), (px, py, za + 0.05), 0.022, 6, metall, r1=0.0, deckel=(False, False))
    n = 8
    rand = [(px + R * math.cos(2 * math.pi * k / n), py + R * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        (ax, ay), (bx, by) = rand[k], rand[(k + 1) % n]
        dreieck = [(px, py, za), (ax, ay, ze), (bx, by, ze)]
        m.poly(dreieck, stoff, (0.0, 0.0, 1.0))
        m.poly(dreieck, stoff, (0.0, 0.0, -1.0))
        volant = [(ax, ay, ze), (bx, by, ze), (bx, by, ze - 0.10), (ax, ay, ze - 0.10)]
        mx, my = (ax + bx) / 2 - px, (ay + by) / 2 - py
        m.poly(volant, stoff, (mx, my, 0.0))
        m.poly(volant, stoff, (-mx, -my, 0.0))
    # Streben vom Schieber zu den Speichen, Schieber
    zs = 1.60
    m.zyl((px, py, zs - 0.04), (px, py, zs + 0.04), 0.028, 6, dunkel)
    for k in range(n):
        ax, ay = rand[k]
        f = 0.5
        m.stab((px + (ax - px) * 0.05, py + (ay - py) * 0.05, zs + 0.03),
               (px + (ax - px) * f, py + (ay - py) * f, za - (za - ze) * f - 0.012), 0.008, 0.008, metall,
               deckel=(False, False))
    # Pappschild an der Tischkante, leicht schief
    with m.trafo(bau.T(-0.12, -0.302, 0.52) @ bau.R(-3.0, 'Y')):
        m.quader((-0.31, -0.004, -0.205), (0.31, 0.0, 0.205), pappe)
        teile.schrift(m, "WAFFELN", (0.0, -0.006, 0.075), 0.08, dunkel)
        teile.schrift(m, "2€", (0.0, -0.006, -0.085), 0.11, dunkel)
        for x in (-0.26, 0.26):
            m.rf("-y", -0.006, (x - 0.035, x + 0.035), (0.15, 0.215), hell)
    # Pappkarton mit Vorräten unter dem Tisch (offene Klappen)
    x0, x1, y0, y1, h = -0.50, -0.12, -0.13, 0.17, 0.28
    m.quader((x0, y0, 0.0), (x1, y1, h), pappe, ohne="-z +z")
    m.quader((x0 + 0.01, y0 + 0.01, 0.0), (x1 - 0.01, y1 - 0.01, h - 0.02), hell, ohne="-z")
    for (a, b, d) in (((x0, y0), (x1, y0), (0.0, -1.0)), ((x1, y1), (x0, y1), (0.0, 1.0)),
                      ((x0, y1), (x0, y0), (-1.0, 0.0)), ((x1, y0), (x1, y1), (1.0, 0.0))):
        L = 0.11 if d[1] else 0.13
        klappe = [(a[0], a[1], h), (b[0], b[1], h), (b[0] + d[0] * L, b[1] + d[1] * L, h - 0.05),
                  (a[0] + d[0] * L, a[1] + d[1] * L, h - 0.05)]
        m.poly(klappe, pappe, (d[0], d[1], 1.0))
        m.poly(klappe, pappe, (-d[0], -d[1], -1.0))
    # Campinghocker hinter dem Tisch
    hx, hy, hz = 0.58, 0.78, 0.44
    waag = ((0.0, 0.0, 1.0), (0.0, 0.0, 1.0))          # Beine unten und oben waagrecht abgeschnitten
    for sx in (-1, 1):
        m.stab((hx + sx * 0.15, hy - 0.15, 0.0), (hx + sx * 0.15, hy + 0.15, hz), 0.018, 0.018, metall,
               normale=(1.0, 0.0, 0.0), schnitt=waag)
        m.stab((hx + sx * 0.15, hy + 0.15, 0.0), (hx + sx * 0.15, hy - 0.15, hz), 0.018, 0.018, metall,
               normale=(1.0, 0.0, 0.0), schnitt=waag)
    m.quader((hx - 0.17, hy - 0.16, hz), (hx + 0.17, hy + 0.16, hz + 0.025), stoff)
    # Auf dem Tisch: Teigkanne, Pappteller, Küchenrolle, Geldkassette
    kx, ky = -0.10, 0.12
    m.dreh([(0.07, 0.0), (0.075, 0.02), (0.07, 0.18), (0.045, 0.22), (0.0, 0.225)], 8, hell,
           M=bau.T(kx, ky, zt), glatt=50)
    m.zyl((kx, ky, zt + 0.215), (kx, ky, zt + 0.245), 0.03, 6, dunkel, deckel=(False, True))
    m.rohr([(kx + 0.06, ky, zt + 0.17), (kx + 0.11, ky, zt + 0.15), (kx + 0.11, ky, zt + 0.07),
            (kx + 0.07, ky, zt + 0.05)], 0.01, 4, hell, glatt=None)
    m.dreh([(0.10, 0.0), (0.115, 0.04), (0.0, 0.04)], 8, hell, M=bau.T(-0.43, -0.10, zt), glatt=None)
    m.zyl((-0.47, 0.17, zt), (-0.47, 0.17, zt + 0.24), 0.055, 8, hell, deckel=(False, True))
    teile.ebene(m, bau.kreis(0.02, 6, mitte=(-0.47, 0.17)), pappe, "z", zt + 0.242, 1)
    m.quader((0.41, 0.065, zt), (0.57, 0.215, zt + 0.08), metall, fase=0.006, kanten="+z")
    m.sweep([(0.46, 0.14, zt + 0.078), (0.46, 0.14, zt + 0.10), (0.52, 0.14, zt + 0.10), (0.52, 0.14, zt + 0.078)],
            bau.rechteck(-0.005, -0.005, 0.005, 0.005), dunkel, normale=(0.0, 1.0, 0.0), deckel=(False, False))
    m.punkt("schnee_waffelstand_1", (0.0, 0.0, 0.0))        # Schneehaube (modelle_wetter.py)


# ------------------------------------------------------------------------------
# Stufe 2: Holzbude mit Satteldach, zwei Waffeleisen, Topping-Regal, Kasse
# ------------------------------------------------------------------------------

@modell("waffelstand_2")
def waffelstand_2(m):
    hell = M("holz", "#a7784b")
    dunkel = M("holz", "#5e3f27")
    metall = M("metall", EISEN_FARBE)
    grau = M("plastik", "#33363b")
    licht = M("leuchtend", "#ffa040", emit=1.0)
    creme = M("lack", "#ece6d6")
    X = 1.075                        # Mitte der Pfosten in X
    yv, yh = -0.65, 0.70             # Pfosten vorne / hinten
    zt = 0.99                        # Thekenoberkante

    def dach_z(y):
        return 2.75 - 0.5 * min(abs(y), 0.9) / 0.9

    # Pfosten
    for sx in (-1, 1):
        for y in (yv, yh):
            m.quader((sx * X - 0.045, y - 0.045, 0.0), (sx * X + 0.045, y + 0.045, dach_z(y) - 0.01), hell,
                     ohne="-z +z")
    # Satteldach: zwei Platten, Schindelreihen, First
    for s in (-1, 1):
        ecken = [(-1.25, s * 0.90, 2.25), (1.25, s * 0.90, 2.25), (1.25, 0.0, 2.75), (-1.25, 0.0, 2.75)]
        bau.platte3d(m, ecken, 0.04, hell, oben=(0.0, 0.0, 1.0))
        laenge = math.hypot(0.90, 0.5)
        ny, nz = s * 0.5 / laenge, 0.90 / laenge          # Normale der Dachfläche
        for k in range(3):
            t0, t1 = k * 0.31, k * 0.31 + 0.36
            pa = (s * 0.90 * (1 - t0), 2.25 + 0.5 * t0)
            pb = (s * 0.90 * (1 - t1), 2.25 + 0.5 * t1)
            ua, ub = 0.02 + 0.026, 0.02 + 0.008
            reihe = [(-1.27, pa[0] + ny * ua, pa[1] + nz * ua), (1.27, pa[0] + ny * ua, pa[1] + nz * ua),
                     (1.27, pb[0] + ny * ub, pb[1] + nz * ub), (-1.27, pb[0] + ny * ub, pb[1] + nz * ub)]
            bau.platte3d(m, reihe, 0.012, dunkel, oben=(0.0, 0.0, 1.0))
    m.stab((-1.28, 0.0, 2.785), (1.28, 0.0, 2.785), 0.12, 0.04, dunkel)
    # Giebel (Brett-Dreiecke) und Querbalken an den Seiten
    for sx in (-1, 1):
        x = sx * X
        m.stab((x, yv, 2.30), (x, yh, 2.30), 0.07, 0.07, dunkel, normale=(0.0, 0.0, 1.0))
        giebel = [(x, yv, 2.335), (x, yh, 2.335), (x, yh, dach_z(yh) - 0.025), (x, 0.0, dach_z(0.0) - 0.025),
                  (x, yv, dach_z(yv) - 0.025)]
        m.poly(giebel, hell, (1.0, 0.0, 0.0))
        m.poly(giebel, hell, (-1.0, 0.0, 0.0))
    # Theke: Kasten mit Brettfugen, dunkle Platte
    m.quader((-1.03, -0.65, 0.0), (1.03, -0.20, zt - 0.04), hell, ohne="-z +z")
    bretterfugen(m, "-y", -0.652, (-1.03, 1.03), (0.0, zt - 0.06), 9, dunkel)
    m.quader((-1.12, -0.74, zt - 0.04), (1.12, -0.15, zt), dunkel, fase=0.01, kanten="+z")
    # Seitenwände (halbhoch) und Rückwand
    for sx in (-1, 1):
        m.quader((sx * X - 0.015, yv + 0.045, 0.0), (sx * X + 0.015, yh - 0.045, zt - 0.04), hell, ohne="-z")
    m.quader((-X + 0.045, yh - 0.015, 0.0), (X - 0.045, yh + 0.015, 2.30), hell, ohne="-z")
    bretterfugen(m, "-y", yh - 0.017, (-X + 0.045, X - 0.045), (0.0, 2.28), 10, dunkel)
    # Topping-Regal an der Rückwand (zwei Bretter mit Konsolen)
    ys = yh - 0.015
    for z in (1.30, 1.62):
        m.quader((-0.95, ys - 0.18, z - 0.025), (0.10, ys, z), dunkel, ohne="+y")
        for x in (-0.85, 0.0):
            m.quader((x - 0.015, ys - 0.12, z - 0.11), (x + 0.015, ys, z - 0.025), dunkel, ohne="+y +z")
    zr1, zr2 = 1.30, 1.62
    for i, x in enumerate((-0.86, -0.76)):
        m.dreh([(0.03, 0.0), (0.03, 0.16), (0.012, 0.20), (0.008, 0.23), (0.0, 0.23)], 5, grau,
               M=bau.T(x, ys - 0.08, zr1), glatt=50)
    m.dreh([(0.035, 0.0), (0.035, 0.10), (0.02, 0.13), (0.0, 0.14)], 6, metall, M=bau.T(-0.62, ys - 0.08, zr1),
           glatt=50)
    m.dreh([(0.04, 0.0), (0.04, 0.22), (0.02, 0.25), (0.0, 0.25)], 6, metall, M=bau.T(-0.45, ys - 0.08, zr1),
           glatt=50)
    m.dreh([(0.09, 0.0), (0.10, 0.05), (0.0, 0.05)], 8, creme, M=bau.T(-0.20, ys - 0.09, zr1), glatt=None)
    for i, x in enumerate((-0.85, -0.70, -0.55)):
        m.zyl((x, ys - 0.08, zr2), (x, ys - 0.08, zr2 + 0.10), 0.045, 6, creme, deckel=(False, False))
        m.zyl((x, ys - 0.08, zr2 + 0.10), (x, ys - 0.08, zr2 + 0.122), 0.047, 6, grau, deckel=(False, True))
    m.dreh([(0.10, 0.0), (0.11, 0.06), (0.0, 0.06)], 8, creme, M=bau.T(-0.22, ys - 0.09, zr2), glatt=None)
    # Preistafel rechts an der Rückwand (Schriftzeilen als Striche)
    m.quader((0.25, ys - 0.02, 1.20), (0.95, ys, 1.90), dunkel, ohne="+y")
    for i, (a, b) in enumerate(((0.30, 0.62), (0.30, 0.70), (0.30, 0.58), (0.30, 0.66))):
        z = 1.76 - i * 0.14
        m.rf("-y", ys - 0.022, (a, b), (z, z + 0.03), creme)
        m.rf("-y", ys - 0.022, (0.78, 0.90), (z, z + 0.03), creme)
    # Zwei Waffeleisen und die Kasse auf der Theke
    mt = {"koerper": metall, "platte": grau, "griff": grau, "lampe": licht}
    for x, name in ((-0.55, "waffeleisen_deckel"), (-0.12, "waffeleisen_deckel_2")):
        with m.trafo(bau.T(x, -0.42, zt)):
            eisen_basis(m, mt, name, voll=False)
    with m.trafo(bau.T(0.62, -0.42, zt)):
        kasse_basis(m, {"koerper": grau, "tasten": creme, "licht": None}, "kasse_schublade", voll=False)
    # Serviettenspender und Pappteller
    m.quader((0.90, -0.62, zt), (1.00, -0.54, zt + 0.12), metall, fase=0.006, kanten="+z")
    m.rf("+z", zt + 0.122, (0.915, 0.985), (-0.61, -0.55), creme)
    m.dreh([(0.10, 0.0), (0.115, 0.05), (0.0, 0.05)], 8, creme, M=bau.T(-0.92, -0.50, zt), glatt=None)
    # Schild über dem Dach vorne
    m.quader((-0.95, -0.935, 2.22), (0.95, -0.895, 2.52), dunkel, fase=0.01, kanten="y")
    teile.schrift(m, "WAFFELN", (0.0, -0.938, 2.37), 0.18, creme)
    # Lichterkette unter der vorderen Traufe
    pfad, birnen = [], []
    for i in range(13):
        f = i / 12
        x = -1.05 + 2.10 * f
        z = 2.20 - 0.09 * math.sin(math.pi * ((f * 2) % 1.0)) if i not in (0, 6, 12) else 2.20
        pfad.append((x, -0.70, z))
        if i % 2 == 1:
            birnen.append((x, -0.70, z - 0.04))
    m.sweep(pfad, bau.kreis(0.004, 3), grau, glatt=None)
    for b in birnen:
        m.kugel(b, 0.022, 4, 2, licht, rz=0.03, glatt=None)
    m.punkt("schnee_waffelstand_2", (0.0, 0.0, 0.0))        # Schneehaube (modelle_wetter.py)


# ------------------------------------------------------------------------------
# Stufe 3: edler Verkaufswagen mit Leuchtschrift, Kühltheke, Platz für einen Mitarbeiter
# ------------------------------------------------------------------------------

@modell("waffelstand_3")
def waffelstand_3(m):
    creme = M("lack", "#f1ece1")
    bordeaux = M("lack", "#6d2333")
    metall = M("metall", EISEN_FARBE)
    glas = M("glas", "#9fb6bf")
    neon = M("leuchtend", "#ff5a8a", emit=1.6)
    grau = M("plastik", "#33363b")
    x0, x1, y0, y1, zb, zd = -2.0, 2.0, -1.05, 1.05, 0.55, 2.75
    w = 0.05
    zf, zt = zb + 0.05, 1.45                     # Innenboden, Theke
    luke = (-1.60, 1.30, zt, 2.35)
    # Aufbau: Wände (vorne mit Verkaufsluke, hinten zwei Fenster), Boden, Dach
    teile.wand(m, x0, x1, y0, y0 + w, zb, zd, [luke], creme, oben=False, unten=True)
    fenster = [(-1.5, -0.7, 1.5, 2.2), (0.3, 1.1, 1.5, 2.2)]
    teile.wand(m, x0, x1, y1 - w, y1, zb, zd, fenster, creme, oben=False, unten=True)
    for xa, xb in ((x0, x0 + w), (x1 - w, x1)):
        m.quader((xa, y0 + w, zb), (xb, y1 - w, zd), creme, ohne="+z")
    m.quader((x0 + w, y0 + w, zb), (x1 - w, y1 - w, zf), grau, ohne="-x +x -y +y")
    m.quader((x0 - 0.02, y0 - 0.02, zd), (x1 + 0.02, y1 + 0.02, zd + 0.07), creme, fase=0.03, kanten="+z")
    for xa, xb, za, ze in fenster:
        m.rf("+y", y1 - w / 2, (xa, xb), (za, ze), glas)
        m.rf("-y", y1 - w / 2, (xa, xb), (za, ze), glas)
    # Bordeaux-Streifen unten und oben rundum (2 mm vor der Wand)
    for (za, ze) in ((zb + 0.03, zb + 0.30), (zd - 0.13, zd - 0.09)):
        m.rf("-y", y0 - 0.002, (x0, x1), (za, ze), bordeaux)
        m.rf("+y", y1 + 0.002, (x0, x1), (za, ze), bordeaux)
        m.rf("-x", x0 - 0.002, (y0, y1), (za, ze), bordeaux)
        m.rf("+x", x1 + 0.002, (y0, y1), (za, ze), bordeaux)
    # Tür hinten (+X) mit Fenster, Griff und Stufen
    m.rf("+x", x1 + 0.004, (-0.40, 0.40), (zb + 0.33, 2.48), bordeaux)
    m.rf("+x", x1 + 0.006, (-0.25, 0.25), (1.75, 2.30), glas)
    m.quader((x1 + 0.004, 0.26, 1.50), (x1 + 0.03, 0.33, 1.53), metall)
    for dx, z in ((0.20, 0.38), (0.36, 0.16)):
        m.quader((x1, -0.35, z), (x1 + dx, 0.35, z + 0.035), metall)
    # Verkaufsluke: unten Klappe als Ablage, oben Klappe als Vordach
    la, lb = luke[0] - 0.03, luke[1] + 0.03
    m.quader((la, y0 - 0.30, zt - 0.04), (lb, y0, zt), metall, fase=0.008, kanten="-y&+z")
    for x in (la + 0.15, lb - 0.15):
        m.stab((x, y0 - 0.28, zt - 0.03), (x, y0, zt - 0.32), 0.02, 0.012, metall, normale=(1.0, 0.0, 0.0))
    wv = math.radians(15.0)
    lv = 0.62
    ya, za_ = y0, luke[3] + 0.03
    ye, ze_ = y0 - lv * math.cos(wv), za_ + lv * math.sin(wv)
    vordach = [(la, ya, za_), (lb, ya, za_), (lb, ye, ze_), (la, ye, ze_)]
    bau.platte3d(m, vordach, 0.04, creme, oben=(0.0, 0.0, 1.0))
    nz, ny = math.cos(wv), math.sin(wv)
    m.poly([(x, y + ny * 0.022, z + nz * 0.022) for x, y, z in vordach], bordeaux, (0.0, ny, nz))
    m.poly([(la + 0.05, ye + 0.03, ze_ - 0.022 - 0.01), (lb - 0.05, ye + 0.03, ze_ - 0.022 - 0.01),
            (lb - 0.05, ye + 0.08, ze_ - 0.035 - 0.01), (la + 0.05, ye + 0.08, ze_ - 0.035 - 0.01)], neon,
           (0.0, 0.0, -1.0))
    for x in (la + 0.25, lb - 0.25):
        m.stab((x, y0 - 0.002, 1.98), (x, y0 - 0.42, za_ + 0.42 * math.tan(wv) - 0.03), 0.02, 0.02, metall,
               normale=(1.0, 0.0, 0.0))
    # Innen: Thekenschrank mit Edelstahlplatte
    m.quader((x0 + w, y0 + w, zf), (x1 - w, -0.45, zt - 0.03), creme, ohne="-z -x +x -y")
    m.quader((x0 + w, y0 + w, zt - 0.03), (x1 - w, -0.42, zt), metall, ohne="-x +x -y")
    # Kühltheke mit Glashaube und Toppings
    ka, kb = -1.55, -0.35
    yk0, yk1, zk = y0 + w + 0.02, -0.55, zt + 0.07
    m.quader((ka, yk0, zt), (kb, yk1, zk), grau, ohne="-z")
    for xx in (-1.35, -0.95, -0.55):
        m.quader((xx - 0.17, yk0 + 0.05, zk), (xx + 0.17, yk1 - 0.04, zk + 0.035), metall, ohne="-z")
    for i in range(5):
        m.kugel((-1.47 + i * 0.06, -0.80 + (i % 2) * 0.06, zk + 0.05), 0.022, 4, 2, bordeaux, rz=0.026, glatt=None)
    for i in range(4):
        m.kugel((-1.06 + i * 0.07, -0.78 + (i % 2) * 0.05, zk + 0.045), 0.03, 5, 2, creme, rz=0.03, glatt=None)
    m.rf("+z", zk + 0.037, (-0.70, -0.40), (yk0 + 0.07, yk1 - 0.06), grau)
    gv = [(ka, yk0, zk), (kb, yk0, zk), (kb, yk0 + 0.18, zk + 0.30), (ka, yk0 + 0.18, zk + 0.30)]
    go = [(ka, yk0 + 0.18, zk + 0.30), (kb, yk0 + 0.18, zk + 0.30), (kb, yk1, zk + 0.30), (ka, yk1, zk + 0.30)]
    for flaeche, n_ in ((gv, (0.0, -0.86, 0.5)), (go, (0.0, 0.0, 1.0))):
        m.poly(flaeche, glas, n_)
        m.poly(flaeche, glas, tuple(-c for c in n_))
    for x in (ka, kb):
        seite = [(x, yk0, zk), (x, yk1, zk), (x, yk1, zk + 0.30), (x, yk0 + 0.18, zk + 0.30)]
        m.poly(seite, glas, (1.0, 0.0, 0.0))
        m.poly(seite, glas, (-1.0, 0.0, 0.0))
    # Zwei Waffeleisen und die Kasse auf der Theke
    mt = {"koerper": metall, "platte": grau, "griff": grau, "lampe": None}
    for x, name in ((0.05, "waffeleisen_deckel"), (0.42, "waffeleisen_deckel_2")):
        with m.trafo(bau.T(x, -0.75, zt)):
            eisen_basis(m, mt, name, voll=False)
    with m.trafo(bau.T(0.95, -0.75, zt)):
        kasse_basis(m, {"koerper": grau, "tasten": creme, "licht": None}, "kasse_schublade", voll=False)
    # Leuchtschrift auf dem Dach
    zs0, zs1 = zd + 0.10, 3.10
    for x in (-1.0, 1.0):
        m.quader((x - 0.04, -0.98, zd + 0.07), (x + 0.04, -0.90, zs0), grau, ohne="-z")
    m.quader((-1.30, -1.00, zs0), (1.30, -0.88, zs1), grau, fase=0.01, kanten="y")
    teile.schrift(m, "WAFFELN", (0.0, -1.002, (zs0 + zs1) / 2), 0.17, neon)
    for (a, b) in (((-1.26, zs0 + 0.02), (1.26, zs0 + 0.032)), ((-1.26, zs1 - 0.032), (1.26, zs1 - 0.02))):
        m.rf("-y", -1.002, (a[0], b[0]), (a[1], b[1]), neon)
    # Dachlüfter
    for x in (-0.6, 0.8):
        m.quader((x - 0.18, 0.25, zd + 0.07), (x + 0.18, 0.60, zd + 0.15), metall, fase=0.015, kanten="+z", ohne="-z")
    # Fahrgestell: Längsträger, Räder (nur Außenseite), Stützen, Deichsel mit Stützrad und Gaskasten
    for s in (-1, 1):
        m.quader((x0 + 0.1, s * 0.60 - 0.04, zb - 0.10), (x1 - 0.1, s * 0.60 + 0.04, zb), grau, ohne="+z")
        yr = s * 0.86
        Mr = bau.T(0.25, yr, 0.25) @ bau.R(-90.0 * s, 'X')
        m.dreh([(0.0, 0.085), (0.15, 0.085), (0.16, 0.07), (0.245, 0.07), (0.25, 0.04), (0.25, -0.085)], 10, grau,
               mats=[metall, metall, grau, grau, grau], M=Mr, glatt=40)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 1.85, sy * 0.88
            m.stab((x, y, zb), (x, y, 0.03), 0.05, 0.05, metall, normale=(1.0, 0.0, 0.0), deckel=(False, False))
            m.quader((x - 0.07, y - 0.07, 0.0), (x + 0.07, y + 0.07, 0.03), metall, ohne="-z")
    for s in (-1, 1):
        m.stab((x0 + 0.02, s * 0.55, zb - 0.05), (-2.55, 0.0, 0.47), 0.06, 0.08, grau)
    m.quader((-2.64, -0.05, 0.42), (-2.50, 0.05, 0.52), metall, fase=0.01)
    m.zyl((-2.40, 0.0, 0.10), (-2.40, 0.0, 0.55), 0.025, 6, metall, deckel=(False, True))
    m.dreh([(0.0, -0.03), (0.07, -0.03), (0.07, 0.03), (0.0, 0.03)], 8, grau,
           M=bau.T(-2.40, 0.0, 0.07) @ bau.R(90.0, 'X'), glatt=40)
    m.quader((-2.36, -0.30, zb - 0.03), (-2.08, 0.30, zb + 0.37), creme, fase=0.02, kanten="+z")
    m.rf("-x", -2.362, (-0.25, 0.25), (zb + 0.24, zb + 0.29), bordeaux)
    m.punkt("schnee_waffelstand_3", (0.0, 0.0, 0.0))        # Schneehaube (modelle_wetter.py)
