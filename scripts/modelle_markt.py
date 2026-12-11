# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 1: Marktplatz.

Pflaster-Bodenplatte im 4-m-Raster: Oberkante der Steine bei Z = 0, die Fugen liegen 10 mm tiefer. An den Rändern
liegt eine halbe Fuge, so passen Platten auch um 90° gedreht aneinander. Dazu Marktbrunnen, Parkbank, drei
Deko-Stände auf einem gemeinsamen Gestell (Obst, Blumen, Fisch) und ein großer Marktschirm.
"""
import math

from mathutils import Matrix, Vector

import bau
import teile
from bau import modell


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


def basis(p, u, n, d):
    """Matrix: lokale X → u, lokale Y → n, lokale Z → d (jeweils normiert), Ursprung p.
    Rechtshändig nur, wenn u × n = d (z. B. u = n × d)."""
    u, n, d = Vector(u).normalized(), Vector(n).normalized(), Vector(d).normalized()
    return Matrix(((u.x, n.x, d.x, p[0]), (u.y, n.y, d.y, p[1]), (u.z, n.z, d.z, p[2]), (0.0, 0.0, 0.0, 1.0)))


def auf_flaeche(p, n):
    """Matrix: lokale Z-Achse entlang n, Ursprung p (für Dinge, die auf einer schrägen Fläche liegen)."""
    n = Vector(n).normalized()
    a = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.9 else Vector((0.0, 1.0, 0.0))
    u = (a - n * a.dot(n)).normalized()
    return basis(p, u, n.cross(u), n)


# ------------------------------------------------------------------------------
# Pflaster
# ------------------------------------------------------------------------------

def _streu(j, k):
    """Feste Pseudo-Zufallszahl je Stein (damit die dunklen Steine keine Diagonalen bilden)."""
    x = (j * 374761393 + k * 668265263) & 0xffffffff
    x = ((x ^ (x >> 13)) * 1274126177) & 0xffffffff
    return x ^ (x >> 16)


@modell("pflaster")
def pflaster(m):
    hell = M("stein", "#a39d91")
    dunkel = M("stein", "#8c867b")
    fuge = M("stein", "#57524b")
    moos = M("pflanze", "#5f6f37")
    R_, F, TF = 2.0, 0.012, 0.010          # halbe Plattenbreite, Fugenbreite, Fugentiefe
    L, B = 0.50, 0.25                      # Steinlänge (X), Reihentiefe (Y): Läuferverband
    LOCH, RISS, ECKE = (6, 3), (11, 4), (2, 6)
    h = F / 2
    loch = None
    for j in range(16):
        y0, y1 = -R_ + j * B, -R_ + (j + 1) * B
        if j % 2 == 0:
            xs = [-R_ + k * L for k in range(9)]
        else:
            xs = [-R_] + [-R_ + L / 2 + k * L for k in range(8)] + [R_]
        for k, (xa, xb) in enumerate(zip(xs, xs[1:])):
            if (j, k) == LOCH:
                loch = (xa, xb, y0, y1)
                continue
            mat = dunkel if _streu(j, k) % 6 == 0 else hell
            a, b, c, d = xa + h, xb - h, y0 + h, y1 - h
            if (j, k) == RISS:
                # quer gesprungener Stein: zwei Stücke, dazwischen ein schmaler Spalt bis zum Fugenboden
                g, ym = 0.003, (c + d) / 2
                x0, x1, x2 = a + 0.21, a + 0.25, a + 0.19
                m.poly([(a, c, 0.0), (x0 - g, c, 0.0), (x1 - g, ym, 0.0), (x2 - g, d, 0.0), (a, d, 0.0)], mat,
                       (0.0, 0.0, 1.0))
                m.poly([(x0 + g, c, 0.0), (b, c, 0.0), (b, d, 0.0), (x2 + g, d, 0.0), (x1 + g, ym, 0.0)], mat,
                       (0.0, 0.0, 1.0))
            elif (j, k) == ECKE:
                m.poly([(a, c, 0.0), (b - 0.09, c, 0.0), (b, c + 0.07, 0.0), (b, d, 0.0), (a, d, 0.0)], mat,
                       (0.0, 0.0, 1.0))
            else:
                m.rf("+z", 0.0, (a, b), (c, d), mat)
    # Fugenboden; wo ein Stein fehlt, wächst Moos
    xa, xb, y0, y1 = loch
    for a, b in (((-R_, R_), (-R_, y0)), ((-R_, R_), (y1, R_)), ((-R_, xa), (y0, y1)), ((xb, R_), (y0, y1))):
        m.rf("+z", -TF, a, b, fuge)
    m.rf("+z", -TF, (xa, xb), (y0, y1), moos)


# ------------------------------------------------------------------------------
# Marktbrunnen
# ------------------------------------------------------------------------------

@modell("brunnen")
def brunnen(m):
    stein = M("stein", "#b2aa99")
    dunkel = M("stein", "#7b7368")
    wasser = M("glas", "#6a979c")
    bronze = M("metall", "#6d6040")
    moos = M("pflanze", "#5a6a33")
    gold = M("gold", "#d6b04a")
    c8 = math.cos(math.pi / 8)
    # Achteckige Sockelstufe und Becken (die Flächen zeigen genau nach ±X und ±Y)
    m.dreh([(1.95, 0.0), (1.95, 0.12), (1.72, 0.12)], 8, dunkel, glatt=None)
    m.dreh([(1.75, 0.12), (1.75, 0.55), (1.80, 0.57), (1.80, 0.66), (1.52, 0.66), (1.52, 0.20), (0.0, 0.20)], 8,
           stein, mats=[stein, stein, stein, stein, dunkel, dunkel], glatt=None)
    teile.ebene(m, bau.kreis(1.52, 8), wasser, "z", 0.52, 1)
    # Münzen auf dem Beckenboden
    for k in range(14):
        w = k * 2.39996
        r = 0.45 + 0.82 * ((k * 0.618034) % 1.0)
        teile.ebene(m, bau.kreis(0.017, 6, mitte=(r * math.cos(w), r * math.sin(w))), gold, "z", 0.206, 1)
    # Säule mit Schale, darauf ein Zapfen aus Bronze
    saeule = [(0.32, 0.20), (0.32, 0.34), (0.22, 0.42), (0.17, 0.46), (0.17, 1.20), (0.23, 1.27), (0.23, 1.33),
              (0.30, 1.36), (0.60, 1.50), (0.66, 1.54), (0.66, 1.60), (0.60, 1.60), (0.60, 1.58), (0.14, 1.58),
              (0.10, 1.66), (0.10, 1.86), (0.16, 1.92), (0.16, 1.97), (0.08, 2.00), (0.13, 2.06), (0.13, 2.11),
              (0.07, 2.17), (0.0, 2.20)]
    mats = [stein] * 12 + [wasser] + [stein] * 4 + [bronze] * 5
    m.dreh(saeule, 8, stein, mats=mats, glatt=None)
    # Vier Wasserspeier mit Wasserstrahl ins Becken
    for phi in (0.0, 90.0, 180.0, 270.0):
        with m.trafo(bau.R(phi, 'Z')):
            m.quader((0.15, -0.06, 1.00), (0.20, 0.06, 1.12), bronze, fase=0.012)
            m.zyl((0.20, 0.0, 1.05), (0.25, 0.0, 1.05), 0.02, 6, bronze, deckel=(False, False))
            pts = [(0.24 + 0.68 * t, 0.0, 1.05 + 0.12 * t - 0.65 * t * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
            m.rohr(pts, 0.014, 5, wasser, glatt=50)
    # Bronzetafel mit Jahreszahl, Moos unten am Becken
    yp = -1.75 * c8
    m.quader((-0.22, yp - 0.015, 0.28), (0.22, yp + 0.01, 0.46), bronze, ohne="+y")
    teile.schrift(m, "1897", (0.0, yp - 0.027, 0.37), 0.08, gold)
    ra = 1.75 * c8 + 0.010
    teile.ebene(m, teile.fleck((0.35, 0.20), 0.08, n=7, seed=3, zack=0.4, streck=(2.2, 0.8)), moos, "y", -ra, -1)
    teile.ebene(m, teile.fleck((-0.20, 0.18), 0.06, n=7, seed=5, zack=0.4, streck=(2.0, 0.8)), moos, "x", ra, 1)
    teile.ebene(m, teile.fleck((0.30, 0.19), 0.07, n=7, seed=8, zack=0.4, streck=(2.0, 0.8)), moos, "y", ra, 1)
    teile.ebene(m, teile.fleck((0.42, 0.17), 0.05, n=7, seed=2, zack=0.4, streck=(2.0, 0.8)), moos, "x", -ra, -1)


# ------------------------------------------------------------------------------
# Parkbank
# ------------------------------------------------------------------------------

@modell("bank")
def bank(m):
    holz = M("holz", "#94704a")
    eisen = M("metall", "#2f3d34")
    messing = M("gold", "#b0904a")
    weiss = M("lack", "#e6e3da")
    nx = (1.0, 0.0, 0.0)
    waag = ((0.0, 0.0, 1.0), None)
    # Gusseiserne Seitenteile
    for x in (-0.78, 0.78):
        m.stab((x, -0.26, 0.0), (x, -0.23, 0.41), 0.05, 0.04, eisen, normale=nx, schnitt=waag)
        m.stab((x, 0.25, 0.0), (x, 0.17, 0.41), 0.05, 0.04, eisen, normale=nx, schnitt=waag)
        m.stab((x, -0.31, 0.395), (x, 0.21, 0.375), 0.04, 0.04, eisen, normale=nx)
        m.stab((x, 0.17, 0.375), (x, 0.31, 0.84), 0.045, 0.04, eisen, normale=nx)
        m.stab((x, -0.29, 0.62), (x, 0.24, 0.64), 0.04, 0.045, eisen, normale=nx)
        m.stab((x, -0.25, 0.41), (x, -0.27, 0.62), 0.035, 0.035, eisen, normale=nx)

    def sitz_z(y):                       # Oberkante des Sitzträgers
        return 0.395 + (y + 0.31) * (-0.02 / 0.52) + 0.02
    # Sitzlatten; die zweite ist gebrochen, ihr rechtes Stück hängt durch
    for i, (y0, y1) in enumerate(((-0.30, -0.22), (-0.20, -0.12), (-0.10, -0.02), (0.00, 0.08))):
        zb = sitz_z((y0 + y1) / 2)
        if i != 1:
            m.quader((-0.90, y0, zb), (0.90, y1, zb + 0.03), holz, fase=0.006, kanten="+z")
            continue
        m.quader((-0.90, y0, zb), (0.10, y1, zb + 0.03), holz, fase=0.006, kanten="+z")
        m.stab((0.09, -0.175, zb + 0.016), (0.16, -0.168, zb + 0.022), 0.025, 0.012, holz)
        with m.trafo(bau.T(0.78, 0.0, zb) @ bau.R(-4.9, 'Y') @ bau.T(-0.78, 0.0, -zb)):
            m.quader((0.19, y0, zb), (0.90, y1, zb + 0.03), holz, fase=0.006, kanten="+z")
            m.stab((0.20, -0.145, zb + 0.012), (0.14, -0.15, zb + 0.008), 0.022, 0.01, holz)
    # Lehne: drei Latten vor den Lehnenstützen, auf der mittleren ein Messingschild
    d = Vector((0.0, 0.14, 0.465)).normalized()
    nb = Vector((0.0, -d.z, d.y))
    unten = Vector((0.0, 0.17, 0.375))
    for s in (0.18, 0.29, 0.40):
        c = unten + d * s + nb * 0.035
        m.stab((-0.90, c.y, c.z), (0.90, c.y, c.z), 0.09, 0.025, holz, normale=tuple(nb))
        if s == 0.29:
            q = c + nb * 0.0155
            m.stab((-0.07, q.y, q.z), (0.07, q.y, q.z), 0.04, 0.006, messing, normale=tuple(nb))
    # Taubendreck auf dem Sitz
    for (x, y), r, s in (((-0.42, -0.26), 0.022, 1), ((0.55, -0.05), 0.018, 4), ((-0.20, 0.04), 0.014, 7)):
        zt = sitz_z(y) + 0.03 + 0.004
        teile.ebene(m, teile.fleck((x, y), r, n=7, seed=s, zack=0.4, streck=(1.3, 1.0)), weiss, "z", zt, 1)


# ------------------------------------------------------------------------------
# Deko-Marktstände (gemeinsames Gestell)
# ------------------------------------------------------------------------------

YV, YH = -0.90, 0.90          # Vorder- und Hinterkante des Dachs
ZV, ZH = 2.12, 2.46           # Höhe der Dachmitte vorne und hinten


def dach_z(y):
    return ZV + (y - YV) * (ZH - ZV) / (YH - YV)


def kiste(m, x0, y0, z0, x1, y1, h, holz, fuell=None):
    """Offene Holzkiste; fuell = Material der Füllung (2 cm unter dem Rand) oder None (leer)."""
    z1 = z0 + h
    e = 0.015
    m.quader((x0, y0, z0), (x1, y1, z1), holz, ohne="+z")
    for a, b in (((x0, x1), (y0, y0 + e)), ((x0, x1), (y1 - e, y1)), ((x0, x0 + e), (y0 + e, y1 - e)),
                 ((x1 - e, x1), (y0 + e, y1 - e))):
        m.rf("+z", z1, a, b, holz)
    zi = z1 - 0.02 if fuell else z0 + 0.015
    m.rf("+y", y0 + e, (x0 + e, x1 - e), (zi, z1), holz)
    m.rf("-y", y1 - e, (x0 + e, x1 - e), (zi, z1), holz)
    m.rf("+x", x0 + e, (y0 + e, y1 - e), (zi, z1), holz)
    m.rf("-x", x1 - e, (y0 + e, y1 - e), (zi, z1), holz)
    m.rf("+z", zi, (x0 + e, x1 - e), (y0 + e, y1 - e), fuell or holz)
    return zi


def stand_gestell(m, holz, plane, schrift_mat, name):
    """Tisch (Platte bei 0,90 m) mit Tuch davor, vier Pfosten, schräges Dach mit gezackter Blende vorne und dem
    Namen darauf, hinten zwei leere Kisten. Kunden stehen vorne (−Y), der Händler hinter dem Tisch."""
    m.quader((-1.15, -0.55, 0.86), (1.15, 0.25, 0.90), holz, fase=0.006, kanten="+z")
    for x in (-1.08, 1.08):
        for y in (-0.49, 0.19):
            m.quader((x - 0.03, y - 0.03, 0.0), (x + 0.03, y + 0.03, 0.86), holz, ohne="-z +z")
    m.rf("-y", -0.562, (-1.15, 1.15), (0.12, 0.88), plane)
    m.rf("+y", -0.558, (-1.15, 1.15), (0.12, 0.88), plane)
    for x in (-1.20, 1.20):
        m.quader((x - 0.03, -0.65, 0.0), (x + 0.03, -0.59, dach_z(-0.65) - 0.012), holz, ohne="-z")
        m.quader((x - 0.03, 0.67, 0.0), (x + 0.03, 0.73, dach_z(0.67) - 0.012), holz, ohne="-z")
        m.stab((x, -0.59, dach_z(-0.59) - 0.045), (x, 0.67, dach_z(0.67) - 0.045), 0.05, 0.04, holz,
               normale=(1.0, 0.0, 0.0))
    m.quader((-1.17, -0.65, 2.07), (1.17, -0.59, 2.13), holz)
    m.quader((-1.17, 0.67, 2.34), (1.17, 0.73, 2.40), holz)
    bau.platte3d(m, [(-1.25, YV, ZV), (1.25, YV, ZV), (1.25, YH, ZH), (-1.25, YH, ZH)], 0.02, plane,
                 oben=(0.0, 0.0, 1.0))
    zt, zb, zz, n = ZV + 0.01, 1.98, 1.92, 16
    umriss = [(-1.25, zt), (1.25, zt)] + [(1.25 - i * 2.5 / n, zz if i % 2 else zb) for i in range(n + 1)]
    teile.ebene(m, umriss, plane, "y", YV - 0.004, -1)
    teile.ebene(m, umriss, plane, "y", YV + 0.004, 1)
    teile.schrift(m, name, (0.0, YV - 0.016, 2.05), 0.09, schrift_mat)
    for k in range(2):
        kiste(m, 0.55, 0.42, k * 0.26, 1.05, 0.76, 0.25, holz)
    m.punkt("schnee_marktstand", (0.0, 0.0, 0.0))           # Schneehaube (modelle_wetter.py)


def preisschild(m, x, y, z, text, karte, farbe):
    """Kärtchen (10 × 7 cm), das in der Ware steckt, mit Preis."""
    m.rf("-y", y - 0.001, (x - 0.05, x + 0.05), (z, z + 0.07), karte)
    m.rf("+y", y + 0.001, (x - 0.05, x + 0.05), (z, z + 0.07), karte)
    n = len(text)
    hoehe = min(0.035, 5 * 0.085 / (4 * n + 1.2 * (n - 1)))     # höchstens 85 mm breit
    teile.schrift(m, text, (x, y - 0.006, z + 0.035), hoehe, farbe)


@modell("marktstand_obst")
def marktstand_obst(m):
    holz = M("holz", "#8b6c4a")
    plane = M("stoff", "#4d7a4c")
    schild = M("schild", "#efe8d6")
    rot = M("essen", "#b8352c")
    gelb = M("essen", "#e2b934")
    gruen = M("pflanze", "#6c9a3c")
    stand_gestell(m, holz, plane, schild, "OBST")
    m.quader((-1.12, -0.17, 0.90), (1.12, 0.23, 1.02), holz, ohne="-z")
    xs = [(-1.12, -0.40), (-0.36, 0.36), (0.40, 1.12)]
    reihen = [(-0.53, -0.21, 0.90, ("apfel", "banane", "salat"), ("2€", "1€", "1€")),
              (-0.15, 0.17, 1.02, ("tomate", "zitrone", "gurke"), ("3€", "2€", "1€"))]
    for y0, y1, zb, arten, preise in reihen:
        for (x0, x1), art, preis in zip(xs, arten, preise):
            mat = {"apfel": rot, "tomate": rot, "banane": gelb, "zitrone": gelb}.get(art, gruen)
            zi = kiste(m, x0, y0, zb, x1, y1, 0.13, holz, fuell=mat)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if art in ("apfel", "tomate", "zitrone"):
                r, rz = {"apfel": (0.045, 0.042), "tomate": (0.04, 0.034), "zitrone": (0.036, 0.03)}[art]
                for i in range(3):
                    for j in range(2):
                        x = x0 + 0.13 + i * (x1 - x0 - 0.26) / 2 + (0.03 if j else 0.0)
                        y = y0 + 0.09 + j * (y1 - y0 - 0.18)
                        m.kugel((x, y, zi + rz * 0.6), r, 5, 3, mat, rz=rz, glatt=None)
            elif art == "banane":
                for bx, by in ((cx - 0.15, cy - 0.06), (cx + 0.14, cy + 0.02)):
                    for k in range(3):
                        yy, zz = by + k * 0.035, zi + 0.017 + 0.008 * (k == 1)
                        m.rohr([(bx - 0.09, yy, zz + 0.01), (bx, yy - 0.035, zz), (bx + 0.09, yy, zz + 0.01)],
                               0.017, 4, gelb, deckel=(True, True), glatt=None)
            elif art == "salat":
                for dx in (-0.22, 0.0, 0.22):
                    m.kugel((cx + dx, cy, zi + 0.04), 0.10, 6, 3, gruen, rz=0.075, glatt=None)
            else:
                for gx, gy in ((-0.17, -0.07), (0.17, -0.07), (-0.10, 0.07), (0.20, 0.08), (0.0, 0.0)):
                    zg = zi + 0.022 + (0.03 if (gx, gy) == (0.0, 0.0) else 0.0)
                    m.zyl((cx + gx - 0.12, cy + gy, zg), (cx + gx + 0.12, cy + gy, zg), 0.022, 5, gruen)
            preisschild(m, cx + 0.22, y0 + 0.03, zb + 0.11, preis, schild, rot)
    # Papiertüten
    m.quader((0.80, 0.05, 1.02), (1.05, 0.20, 1.10), schild)


def strauss(m, x, y, z, zink, gruen, farben):
    """Zinkeimer mit einem Strauß: Blattwerk als Kuppel, darauf sieben Blüten."""
    T = bau.T(x, y, z)
    m.dreh([(0.0, 0.0), (0.085, 0.0), (0.11, 0.24), (0.0, 0.215)], 8, zink, M=T, glatt=None,
           mats=[zink, zink, gruen])
    m.dreh([(0.095, 0.21), (0.15, 0.33), (0.12, 0.42), (0.0, 0.45)], 6, gruen, M=T, glatt=60)
    for i in range(6):
        w = i * math.pi / 3 + 0.3
        m.kugel((x + 0.105 * math.cos(w), y + 0.105 * math.sin(w), z + 0.415), 0.04, 5, 2, farben[i % len(farben)],
                rz=0.032, glatt=None)
    m.kugel((x, y, z + 0.455), 0.04, 5, 2, farben[-1], rz=0.032, glatt=None)


@modell("marktstand_blumen")
def marktstand_blumen(m):
    holz = M("holz", "#8b6c4a")
    plane = M("stoff", "#a85d63")
    zink = M("metall", "#8f9599")
    gruen = M("pflanze", "#55803a")
    rot = M("pflanze", "#c23a4c")
    gelb = M("pflanze", "#e4c23b")
    stand_gestell(m, holz, plane, gelb, "BLUMEN")
    m.quader((-1.12, -0.14, 0.90), (1.12, 0.23, 1.06), holz, ohne="-z")
    for x, y, z, farben in ((-0.84, -0.36, 0.90, [rot]), (-0.28, -0.36, 0.90, [gelb]), (0.28, -0.36, 0.90, [rot]),
                            (0.84, -0.36, 0.90, [gelb]), (-0.56, 0.05, 1.06, [gelb, rot]), (0.0, 0.05, 1.06, [rot]),
                            (0.56, 0.05, 1.06, [rot, gelb, gelb])):
        strauss(m, x, y, z, zink, gruen, farben)
    # Großer Eimer mit Sonnenblumen vor dem Stand
    bx, by = -0.95, -0.76
    m.dreh([(0.0, 0.0), (0.11, 0.0), (0.14, 0.34), (0.0, 0.31)], 8, zink, M=bau.T(bx, by, 0.0), glatt=None,
           mats=[zink, zink, gruen])
    for dx, dy, h, kipp in ((-0.05, 0.03, 1.10, 0.0), (0.05, 0.02, 0.98, 0.25), (0.0, -0.05, 0.88, -0.2),
                            (0.07, -0.04, 1.18, 0.35)):
        oben = Vector((bx + dx + kipp * 0.12, by + dy - 0.03, h))
        m.zyl((bx + dx, by + dy, 0.30), tuple(oben), 0.008, 4, gruen, deckel=(False, False), glatt=None)
        blick = Vector((kipp * 0.4, -0.8, 0.45)).normalized()
        Mk = auf_flaeche(oben, blick)
        m.dreh([(0.0, -0.012), (0.075, 0.0), (0.0, 0.012)], 8, gelb, M=Mk, glatt=None)
        m.dreh([(0.0, 0.0), (0.032, 0.008), (0.0, 0.02)], 6, holz, M=Mk, glatt=None)


@modell("marktstand_fisch")
def marktstand_fisch(m):
    holz = M("holz", "#8b6c4a")
    plane = M("stoff", "#3f6c92")
    schild = M("schild", "#efe8d6")
    eis = M("keramik", "#e4ecee")
    fisch = M("essen", "#6e7c83")
    gelb = M("essen", "#e2c13a")
    stand_gestell(m, holz, plane, schild, "FISCH")
    # Schräge Auslage: Holzwanne, darin Eis
    m.quader((-1.12, -0.02, 0.90), (1.12, 0.22, 1.05), holz, ohne="-z")
    p0, p1 = Vector((0.0, -0.54, 0.94)), Vector((0.0, 0.22, 1.12))
    d = (p1 - p0).normalized()
    n = Vector((0.0, -d.z, d.y))

    def auf(s, x, h):
        q = p0 + (p1 - p0) * s
        return Vector((x, q.y, q.z)) + n * h

    def ecken(s0, s1, xa, xb, h):
        return [tuple(auf(s0, xa, h)), tuple(auf(s0, xb, h)), tuple(auf(s1, xb, h)), tuple(auf(s1, xa, h))]
    bau.platte3d(m, ecken(0.0, 1.0, -1.12, 1.12, 0.0), 0.08, holz, oben=tuple(n))
    bau.platte3d(m, ecken(0.05, 0.95, -1.08, 1.08, 0.055), 0.03, eis, oben=tuple(n))
    # Fische (auf der Seite liegend, je Reihe schräg in dieselbe Richtung), Zitronen, Preisschilder
    profil = [(0.0, 0.0), (0.012, 0.0), (0.03, 0.04), (0.055, 0.12), (0.05, 0.19), (0.032, 0.26), (0.0, 0.30)]
    schwanz = [(0.0, -0.045, 0.035), (0.065, -0.045, -0.065), (-0.065, -0.045, -0.065)]
    for s, xs, sgn, a in ((0.27, (-0.84, -0.42, 0.0, 0.42, 0.84), 1.0, 0.26), (0.66, (-0.63, -0.21, 0.21, 0.63),
                                                                            -1.0, 0.26)):
        for i, x in enumerate(xs):
            dd = (Vector((sgn * math.cos(a), 0.0, 0.0)) + d * math.sin(a)).normalized()
            c = auf(s, x, 0.092)
            Mf = basis(c - dd * 0.15, n.cross(dd), n, dd) @ bau.S(1.0, 0.4, 1.0)
            m.dreh(profil, 4, fisch, M=Mf, w0=0.0, glatt=None)
            with m.trafo(Mf):
                m.poly(schwanz, fisch, (0.0, 1.0, 0.0))
                m.poly(schwanz, fisch, (0.0, -1.0, 0.0))
    for s, x in ((0.47, -0.63), (0.47, -0.21), (0.47, 0.21), (0.47, 0.63), (0.10, -0.30), (0.10, 0.30)):
        m.dreh([(0.0, 0.0), (0.036, 0.0), (0.03, 0.02), (0.0, 0.028)], 6, gelb, M=auf_flaeche(auf(s, x, 0.068), n),
               glatt=None)
    for x, preis in ((-0.84, "9€"), (0.0, "12€"), (0.84, "8€")):
        q = auf(0.12, x, 0.06)
        preisschild(m, x, q.y, q.z, preis, schild, plane)
    # Styroporkiste hinten links (rechts stehen die leeren Holzkisten des Gestells)
    m.quader((-1.05, 0.40, 0.0), (-0.50, 0.80, 0.30), eis, ohne="-z +z")
    m.quader((-1.07, 0.38, 0.30), (-0.48, 0.82, 0.33), eis)


# ------------------------------------------------------------------------------
# Marktschirm
# ------------------------------------------------------------------------------

@modell("marktschirm")
def marktschirm(m):
    tuch = M("stoff", "#d8c9a5")
    saum = M("stoff", "#a6493a")
    holz = M("holz", "#8a6a48")
    beton = M("beton", "#8d8a84")
    metall = M("metall", "#5e6266")
    A, ZE, ZS = 1.50, 2.12, 2.50                    # halbe Breite, Höhe der Ecken, Höhe der Spitze
    # Fuß: zwei Betonplatten mit Rohrhülse, Holzmast
    m.quader((-0.30, -0.30, 0.0), (0.30, 0.30, 0.07), beton, fase=0.01, kanten="+z", ohne="-z")
    m.quader((-0.20, -0.20, 0.07), (0.20, 0.20, 0.15), beton, fase=0.01, kanten="+z", ohne="-z")
    m.zyl((0.0, 0.0, 0.15), (0.0, 0.0, 0.32), 0.045, 6, metall, deckel=(False, True))
    m.zyl((0.0, 0.0, 0.32), (0.0, 0.0, 2.58), 0.03, 6, holz, deckel=(False, True))
    # Dach: flache Pyramide, die Unterseite 1 cm tiefer
    ecken = [(-A, -A, ZE), (A, -A, ZE), (A, A, ZE), (-A, A, ZE)]
    for i in range(4):
        a, b = Vector(ecken[i]), Vector(ecken[(i + 1) % 4])
        sp = Vector((0.0, 0.0, ZS))
        nrm = (b - a).cross(sp - a)
        m.poly([tuple(a), tuple(b), tuple(sp)], tuch, tuple(nrm))
        tief = Vector((0.0, 0.0, -0.01))
        m.poly([tuple(a + tief), tuple(b + tief), tuple(sp + tief)], tuch, tuple(-nrm))
    # Lüftungskappe über der Spitze (mit Spalt)
    k, zk0, zk1 = 0.20, ZS - 0.02, 2.60
    kk = [(-k, -k, zk0), (k, -k, zk0), (k, k, zk0), (-k, k, zk0)]
    for i in range(4):
        a, b = Vector(kk[i]), Vector(kk[(i + 1) % 4])
        sp = Vector((0.0, 0.0, zk1))
        nrm = (b - a).cross(sp - a)
        m.poly([tuple(a), tuple(b), tuple(sp)], tuch, tuple(nrm))
        m.poly([tuple(a), tuple(b), tuple(sp)], tuch, tuple(-nrm))
    for seite, wert, s in (("y", -k, -1), ("y", k, 1), ("x", -k, -1), ("x", k, 1)):
        teile.ebene(m, [(-k, zk0 - 0.04), (k, zk0 - 0.04), (k, zk0), (-k, zk0)], saum, seite, wert, s)
        teile.ebene(m, [(-k, zk0 - 0.04), (k, zk0 - 0.04), (k, zk0), (-k, zk0)], saum, seite, wert - s * 0.004, -s)
    # Gezackter Saum an allen vier Seiten
    n = 8
    zo, zu, zz = ZE, ZE - 0.13, ZE - 0.19
    umriss = [(-A, zo), (A, zo)] + [(A - i * 2 * A / n, zz if i % 2 else zu) for i in range(n + 1)]
    for seite, wert, s in (("y", -A, -1), ("y", A, 1), ("x", -A, -1), ("x", A, 1)):
        teile.ebene(m, umriss, saum, seite, wert + s * 0.004, s)
        teile.ebene(m, umriss, saum, seite, wert - s * 0.004, -s)
    # Speichen unter dem Dach und Streben zur Schiebehülse
    m.zyl((0.0, 0.0, 1.64), (0.0, 0.0, 1.76), 0.045, 6, metall)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        def p(t, ab):
            return (sx * A * t, sy * A * t, ZE + (ZS - ZE) * (1.0 - t) - ab)
        m.stab(p(0.02, 0.05), p(0.96, 0.035), 0.025, 0.025, holz, normale=(-sy, sx, 0.0))
        m.stab((sx * 0.04, sy * 0.04, 1.72), p(0.45, 0.06), 0.02, 0.02, holz, normale=(-sy, sx, 0.0))
