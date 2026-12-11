# -*- coding: utf-8 -*-
"""
Byte Tycoon – Wohnen: Wohnung, Loft und Villa als Raum- und Fassaden-Stücke, Sofa, Bett, Fernseher, Küchenzeile,
Pool-Stück, Gartenzaun, Villa-Garage mit Sektionaltor (Andockteil), Vitrine und fünf Sammelobjekte.

Räume (wohnung_raum, loft_raum, villa_raum) sind wie das Startzimmer vorne (−Y) offen: Boden auf z = 0, Wände
links, rechts und hinten (12 cm), Decke darüber. Fenster, Türen, Lampen und Heizkörper sind fest eingebaut, Möbel
sind eigene Modelle. Die Stufen: Mietwohnung (Laminat, weiße Wände, Holzlamellen-Wand) → Loft (Backstein,
Stahlfenster, 4 m hoch, Stahlträger) → Villa (Schachbrett-Parkett, Stuck, Fenstertüren, Kamin, Kronleuchter).

Die Fassaden sind Stockwerk-Stücke (Art „stock“) zum Stapeln wie Altbau und Plattenbau: wohnung_fassade
(Mehrfamilienhaus mit Balkon, 8 × 8 × 3 m), loft_fassade (Fabrik-Backstein mit Stahl-Sprossenfenstern,
8 × 8 × 4 m), villa_fassade (moderne Villa, zwei Geschosse und Dach in einem Stück, 11,6 × 8 m).

Das Garagentor der Villa-Garage ist ein Andockteil mit dem Ursprung an seiner Oberkante (Mitte); zum Öffnen dreht
das Spiel es um +90° um X, dann liegt es waagrecht unter der Garagendecke.

Die Sammelobjekte stehen in der Vitrine (Fachböden siehe hinweis in spez.py); sie sind freie Modelle.
"""
import math

import bau
import teile
from bau import V, modell
from modelle_strasse import AB, AD, AH, AHI, AY, altbau_huelle, fallrohr, rueckfenster
from modelle_verkehr import seitenkoerper


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


DECAL = 0.010          # Abstand von Aufklebern auf Wänden und Böden
WAND = 0.12            # Wanddicke der Räume


# ==============================================================================
# Räume
# ==============================================================================


def raum_huelle(m, xi, yv, yr, h, wand_h, wand_s, decke, loecher_h=(), loecher_l=(), loecher_r=(), wand_r=None):
    """Raum vorne offen: Rückwand y = yr … yr + WAND, Seitenwände x = ±xi … ±(xi + WAND), Decke darüber.
    loecher_h = [(x0, x1, z0, z1)] in der Rückwand, loecher_l/_r = [(y0, y1, z0, z1)] in den Seitenwänden.
    wand_h/wand_s/wand_r: Material der Rück-, linken und rechten Wand (wand_r = wand_s, wenn None)."""
    d = WAND
    teile.wand(m, -xi - d, xi + d, yr, yr + d, 0.0, h, list(loecher_h), wand_h, oben=False)
    teile.wand_y(m, yv, yr, -xi - d, -xi, 0.0, h, list(loecher_l), wand_s, oben=False, rechts=False)
    teile.wand_y(m, yv, yr, xi, xi + d, 0.0, h, list(loecher_r), wand_r or wand_s, oben=False, rechts=False)
    m.quader((-xi - d, yv, h), (xi + d, yr + d, h + d), decke)


def fenster_innen(m, x0, x1, z0, z1, y, mt, pfosten=(), riegel=(), b=0.06, tiefe=0.07, bank=0.0, griffe=()):
    """Fenster oder Fenstertür in einer Öffnung der Rückwand (Rahmenmitte bei y): Blendrahmen, Pfosten bei x in
    pfosten, Riegel bei z in riegel, Scheiben von beiden Seiten; bank > 0: Fensterbank innen (so weit vor der
    Wand); griffe = [(x, z)] auf der Raumseite. mt: {"rahmen", "glas", "bank", "griff"}."""
    r = mt["rahmen"]
    h = b / 2
    t = tiefe / 2
    m.sweep([(x0 + h, y, z0 + h), (x1 - h, y, z0 + h), (x1 - h, y, z1 - h), (x0 + h, y, z1 - h)],
            bau.rechteck(-h, -t, h, t), r, normale=(0.0, 1.0, 0.0), zu=True)
    s = b * 0.8
    for x in pfosten:
        m.quader((x - s / 2, y - t, z0 + b), (x + s / 2, y + t, z1 - b), r, ohne="-z +z")
    for z in riegel:
        m.quader((x0 + b, y - t + 0.004, z - s / 2), (x1 - b, y + t - 0.004, z + s / 2), r, ohne="-x +x")
    for s_, yy in (("-y", y - 0.004), ("+y", y + 0.004)):
        m.rf(s_, yy, (x0 + b, x1 - b), (z0 + b, z1 - b), mt["glas"])
    if bank > 0:
        m.quader((x0 - 0.05, y - t - bank, z0 - 0.025), (x1 + 0.05, y - t, z0 + 0.012), mt["bank"], fase=0.006,
                 kanten="-y&+z", ohne="+y")
    for gx, gz in griffe:
        g = mt["griff"]
        m.quader((gx - 0.015, y - t - 0.012, gz - 0.035), (gx + 0.015, y - t, gz + 0.035), g, ohne="+y")
        m.quader((gx - 0.010, y - t - 0.030, gz - 0.12), (gx + 0.010, y - t - 0.012, gz + 0.012), g)


def raster_innen(m, x0, x1, z0, z1, y, rahmen, glas, spalten, zeilen, b=0.05, s=0.022, tiefe=0.06):
    """Stahl-Sprossenfenster in einer Öffnung der Rückwand, von innen und außen gleich: Blendrahmen, Sprossen als
    Flächen 8 mm vor der Scheibe auf beiden Seiten."""
    h, t = b / 2, tiefe / 2
    m.sweep([(x0 + h, y, z0 + h), (x1 - h, y, z0 + h), (x1 - h, y, z1 - h), (x0 + h, y, z1 - h)],
            bau.rechteck(-h, -t, h, t), rahmen, normale=(0.0, 1.0, 0.0), zu=True)
    for s_, yy, yg in (("-y", y - 0.012, y - 0.004), ("+y", y + 0.012, y + 0.004)):
        m.rf(s_, yg, (x0 + b, x1 - b), (z0 + b, z1 - b), glas)
        for i in range(1, spalten):
            x = x0 + (x1 - x0) * i / spalten
            m.rf(s_, yy, (x - s / 2, x + s / 2), (z0 + b, z1 - b), rahmen)
        d = 0.001 if s_ == "-y" else -0.001
        for j in range(1, zeilen):
            z = z0 + (z1 - z0) * j / zeilen
            m.rf(s_, yy - d, (x0 + b, x1 - b), (z - s / 2, z + s / 2), rahmen)


def leiste(m, a, b, mat, h=0.06, t=0.015, seite="-y", fase=0.004):
    """Sockelleiste an einer Wand: seite = Blickrichtung der Leiste (−y: an der Rückwand, +x: an der linken Wand,
    −x: an der rechten Wand); a = (Anfang, Ende) entlang der Wand, b = Lage der Wandfläche."""
    if seite == "-y":
        m.quader((a[0], b - t, 0.0), (a[1], b, h), mat, fase=fase, kanten="-y&+z", ohne="-z +y")
    elif seite == "+x":
        m.quader((b, a[0], 0.0), (b + t, a[1], h), mat, fase=fase, kanten="+x&+z", ohne="-z -x")
    else:
        m.quader((b - t, a[0], 0.0), (b, a[1], h), mat, fase=fase, kanten="-x&+z", ohne="-z +x")


def dielen(m, x0, x1, y0, y1, n, mat, fuge=0.006, seed=7, z=0.003):
    """Dielen entlang Y (n Reihen über x0…x1) mit versetzten Stößen; darunter liegt eine Fläche in Fugenfarbe."""
    b = (x1 - x0 - (n + 1) * fuge) / n
    for i in range(n):
        xa = x0 + fuge + i * (b + fuge)
        stoss = y0 + 0.35 + ((i * seed) % 11) / 11.0 * (y1 - y0 - 0.7)
        m.rf("+z", z, (xa, xa + b), (y0, stoss - fuge / 2), mat)
        m.rf("+z", z, (xa, xa + b), (stoss + fuge / 2, y1), mat)


def schalter(m, seite, wert, u, z, mat, breite=0.08):
    """Lichtschalter oder Steckdose: flaches Kästchen auf einer Wand (seite wie rf, Blickrichtung der Fläche)."""
    s = 1.0 if seite[0] == "+" else -1.0
    a, b = sorted((wert, wert + s * 0.012))
    w = breite / 2
    if seite[1] == "y":
        m.quader((u - w, a, z - w), (u + w, b, z + w), mat, ohne="+y" if s < 0 else "-y")
    else:
        m.quader((a, u - w, z - w), (b, u + w, z + w), mat, ohne="+x" if s < 0 else "-x")


# --- Wohnung (Stufe 2) ----------------------------------------------------------

W_XI, W_YV, W_YR, W_H = 2.50, -2.00, 2.00, 2.70


@modell("wohnung_raum")
def wohnung_raum(m):
    """Mietwohnung, Wohnzimmer: Laminat, weiße Wände, Fenster mit Heizkörper, Balkontür, Zimmertür rechts,
    Akzentwand aus Eichenlamellen links, flache Deckenleuchte."""
    wand = M("beton", "#e8e4da")
    boden = M("holz", "#c79d6e")
    dunkel = M("holz", "#5e4431")
    weiss = M("plastik", "#efede6")
    glas = M("glas", "#7d93a0")
    licht = M("leuchtend", "#ffe4b9", emit=1.2)
    xi, yv, yr, h = W_XI, W_YV, W_YR, W_H
    yw = yr + WAND / 2
    fen = (-2.05, -0.65, 0.90, 2.25)
    btuer = (0.35, 1.30, 0.0, 2.25)
    ztuer = (0.70, 1.62, 0.0, 2.05)
    raum_huelle(m, xi, yv, yr, h, wand, wand, wand, loecher_h=[fen, btuer], loecher_r=[ztuer])
    # Boden: Fugenfläche, darauf Laminatdielen
    m.rf("+z", 0.0, (-xi, xi), (yv, yr), dunkel)
    dielen(m, -xi, xi, yv, yr, 25, boden)
    # Sockelleisten (nicht hinter der Lamellenwand und nicht in den Türen)
    for a in ((-xi, btuer[0]), (btuer[1], xi)):
        leiste(m, a, yr, weiss)
    leiste(m, (yv, -1.32), -xi, weiss, seite="+x")
    leiste(m, (1.32, yr), -xi, weiss, seite="+x")
    for a in ((yv, ztuer[0] - 0.07), (ztuer[1] + 0.07, yr)):
        leiste(m, a, xi, weiss, seite="-x")
    # Fenster mit Fensterbank und Heizkörper, Balkontür
    mt = {"rahmen": weiss, "glas": glas, "bank": weiss, "griff": weiss}
    fenster_innen(m, *fen, yw, mt, pfosten=((fen[0] + fen[1]) / 2,), bank=0.16,
                  griffe=(((fen[0] + fen[1]) / 2 + 0.07, 1.55),))
    fenster_innen(m, *btuer, yw, mt, riegel=(0.32,), griffe=((btuer[1] - 0.10, 1.05),))
    hx0, hx1 = fen[0] + 0.20, fen[1] - 0.20
    m.quader((hx0, yr - 0.105, 0.16), (hx1, yr - 0.075, 0.74), weiss, fase=0.008, kanten="x")
    m.quader((hx0 + 0.01, yr - 0.065, 0.18), (hx1 - 0.01, yr - 0.035, 0.72), weiss, ohne="+y")
    m.rf("+z", 0.742, (hx0 + 0.01, hx1 - 0.01), (yr - 0.07, yr - 0.035), dunkel)
    m.zyl((hx1 - 0.03, yr - 0.09, 0.74), (hx1 - 0.03, yr - 0.09, 0.82), 0.022, 8, weiss)
    for x in (hx0 + 0.05, hx1 - 0.05):
        m.zyl((x, yr - 0.05, 0.16), (x, yr - 0.05, 0.0), 0.012, 6, weiss, deckel=(False, False))
    # Zimmertür rechts (geschlossen) mit Zarge und Drücker
    ya, yb = ztuer[0], ztuer[1]
    m.quader((xi + 0.035, ya + 0.01, 0.01), (xi + 0.075, yb - 0.01, 2.04), weiss, fase=0.004, kanten="x")
    for y0, y1 in ((ya - 0.07, ya + 0.01), (yb - 0.01, yb + 0.07)):
        m.quader((xi - 0.012, y0, 0.0), (xi + 0.035, y1, 2.12), weiss, ohne="-z +x")
    m.quader((xi - 0.012, ya - 0.07, 2.04), (xi + 0.035, yb + 0.07, 2.12), weiss, ohne="-z +x -y +y")
    m.quader((xi + 0.022, ya + 0.08, 1.03), (xi + 0.035, ya + 0.12, 1.10), dunkel, ohne="+x")
    m.stab((xi + 0.0, ya + 0.10, 1.065), (xi - 0.012, ya + 0.24, 1.06), 0.018, 0.016, dunkel, fase=0.004,
           normale=(0.0, 0.0, 1.0))
    # Lichtschalter neben der Tür, Steckdosen
    schalter(m, "-x", xi, ya - 0.18, 1.05, weiss)
    schalter(m, "-x", xi, -1.20, 0.30, weiss)
    schalter(m, "-y", yr, 2.05, 0.30, weiss)
    schalter(m, "-y", yr, -0.30, 0.30, weiss)
    # Akzentwand links: Eichenlamellen auf dunklem Filz, Boden bis Decke
    y0, y1, n = -1.32, 1.32, 32
    m.rf("+x", -xi + 0.002, (y0, y1), (0.0, h), dunkel)
    bl = (y1 - y0) / n
    for k in range(n):
        ya_ = y0 + k * bl + 0.014
        m.quader((-xi, ya_, 0.0), (-xi + 0.025, ya_ + bl - 0.028, h), boden, ohne="-x -z +z")
    # Deckenleuchte (flache Kuppel)
    m.dreh([(0.0, h - 0.075), (0.15, h - 0.065), (0.21, h - 0.035), (0.22, h - 0.015), (0.22, h)], 12, licht,
           mats=[licht, licht, licht, weiss], glatt=None)


# --- Loft (Stufe 3) ---------------------------------------------------------------

L_XI, L_YV, L_YR, L_H = 4.00, -3.00, 3.00, 4.00
L_FENSTER = ((-3.40, -1.50), (-0.95, 0.95), (1.50, 3.40))
L_FZ = (0.75, 3.55)


def fugen_reihen(m, seite, wert, a0, a1, zs, loecher, mat, breite=0.014):
    """Waagrechte Mörtelfugen (je breite hoch) auf einer Wand zwischen a0 und a1, unterbrochen von Öffnungen
    loecher = [(a, b, z0, z1)] (a/b entlang der Wand)."""
    for z in zs:
        luecken = sorted((a, b) for a, b, za, zb in loecher if za - 0.01 < z < zb + 0.01)
        x = a0
        for a, b in luecken + [(a1, a1)]:
            if a - x > 0.05:
                m.rf(seite, wert, (x, a), (z, z + breite), mat)
            x = max(x, b)


@modell("loft_raum")
def loft_raum(m):
    """Loft in einer alten Fabrik: Backsteinwände mit Mörtelfugen, drei Stahl-Sprossenfenster, geschliffener
    Betonboden mit Fugen, Stahlträger und Lüftungsrohr unter der Decke, Gusseisen-Heizkörper, Stahlstütze,
    Schiebetür aus Stahl und Glas rechts, drei Pendelleuchten mit Glühbirnen."""
    ziegel = M("stein", "#8e5040")
    hell = M("beton", "#cbc3b3")
    boden = M("beton", "#8a867f")
    stahl = M("metall", "#2c2d2f")
    glas = M("glas", "#8299a6")
    licht = M("leuchtend", "#ffc78b", emit=1.5)
    xi, yv, yr, h = L_XI, L_YV, L_YR, L_H
    yw = yr + WAND / 2
    loecher = [(xa, xb) + L_FZ for xa, xb in L_FENSTER]
    stuer = (0.40, 2.10, 0.0, 2.60)
    raum_huelle(m, xi, yv, yr, h, ziegel, ziegel, hell, loecher_h=loecher, loecher_r=[stuer], wand_r=hell)
    # Betonboden mit Fugenschnitten
    m.rf("+z", 0.0, (-xi, xi), (yv, yr), boden)
    for x in (-2.0, 0.0, 2.0):
        m.rf("+z", 0.002, (x - 0.006, x + 0.006), (yv, yr), stahl)
    for y in (-1.0, 1.0):
        m.rf("+z", 0.002, (-xi, xi), (y - 0.006, y + 0.006), stahl)
    # Mörtelfugen auf Rück- und linker Wand
    zs = [0.15 + 0.15 * k for k in range(26)]
    fugen_reihen(m, "-y", yr - 0.003, -xi, xi, zs, loecher, hell, breite=0.011)
    for z in zs:
        m.rf("+x", -xi + 0.003, (yv, yr), (z, z + 0.011), hell)
    # Stahlfenster mit Betonbank
    for xa, xb in L_FENSTER:
        raster_innen(m, xa, xb, L_FZ[0], L_FZ[1], yw, stahl, glas, 3, 5)
        m.quader((xa - 0.06, yr - 0.10, L_FZ[0] - 0.05), (xb + 0.06, yw - 0.03, L_FZ[0] + 0.01), hell, fase=0.008,
                 kanten="-y&+z", ohne="+y")
    # Gusseisen-Heizkörper unter dem mittleren Fenster, Rohre in die Wand
    for k in range(8):
        x = -0.49 + k * 0.14
        m.quader((x - 0.05, yr - 0.20, 0.10), (x + 0.05, yr - 0.08, 0.66), stahl, ohne="+y -z")
    for z in (0.16, 0.60):
        m.zyl((-0.66, yr - 0.14, z), (0.66, yr - 0.14, z), 0.025, 6, stahl, deckel=(False, False))
    m.rohr([(0.66, yr - 0.14, 0.16), (0.80, yr - 0.14, 0.16), (0.80, yr - 0.14, 0.0)], 0.02, 6, stahl)
    # Elektro: Rohr auf Putz zur Schalterdose
    m.rohr([(-xi + 0.03, 1.60, h), (-xi + 0.03, 1.60, 1.15)], 0.012, 4, stahl, deckel=(False, False), glatt=None)
    m.quader((-xi, 1.53, 1.02), (-xi + 0.05, 1.67, 1.16), stahl, ohne="-x")
    # Schiebetür rechts: Laufschiene, Stahlrahmen mit Glas (3 × 4 Felder), Griffstange
    ys0, ys1 = stuer[0] - 0.05, stuer[1] + 0.05
    xd = xi - 0.05
    m.quader((xi - 0.04, ys0 - 0.70, 2.70), (xi, ys1 + 0.10, 2.76), stahl, ohne="+x")
    for y in (ys0 + 0.20, ys1 - 0.20):
        m.zyl((xd - 0.012, y, 2.70), (xd + 0.012, y, 2.70), 0.04, 8, stahl)
    m.sweep([(xd, ys0 + 0.025, 0.035), (xd, ys1 - 0.025, 0.035), (xd, ys1 - 0.025, 2.645), (xd, ys0 + 0.025, 2.645)],
            bau.rechteck(-0.025, -0.02, 0.025, 0.02), stahl, normale=(1.0, 0.0, 0.0), zu=True)
    for s_, xx, xg in (("-x", xd - 0.012, xd - 0.004), ("+x", xd + 0.012, xd + 0.004)):
        m.rf(s_, xg, (ys0 + 0.05, ys1 - 0.05), (0.06, 2.62), glas)
        for i in (1, 2):
            y = ys0 + (ys1 - ys0) * i / 3
            m.rf(s_, xx, (y - 0.012, y + 0.012), (0.06, 2.62), stahl)
        for j in (1, 2, 3):
            z = 0.06 + 2.56 * j / 4
            m.rf(s_, xx - (0.001 if s_ == "-x" else -0.001), (ys0 + 0.05, ys1 - 0.05), (z - 0.012, z + 0.012), stahl)
    m.stab((xd - 0.06, ys0 + 0.12, 0.85), (xd - 0.06, ys0 + 0.12, 1.45), 0.025, 0.025, stahl,
           normale=(1.0, 0.0, 0.0))
    # Stahlträger (I-Profil) quer unter der Decke, Stütze, Lüftungsrohr
    iprof = [(-0.08, -0.15), (0.08, -0.15), (0.08, -0.135), (0.007, -0.135), (0.007, -0.015), (0.08, -0.015),
             (0.08, 0.0), (-0.08, 0.0), (-0.08, -0.015), (-0.007, -0.015), (-0.007, -0.135), (-0.08, -0.135)]
    for y in (-1.40, 1.40):
        m.sweep([(-xi, y, h), (xi, y, h)], iprof, stahl, normale=(0.0, 0.0, 1.0), deckel=(False, False))
    m.zyl((2.20, 1.40, 0.0), (2.20, 1.40, h - 0.15), 0.08, 8, stahl, deckel=(False, False))
    m.quader((2.08, 1.28, 0.0), (2.32, 1.52, 0.06), stahl, fase=0.01, kanten="+z", ohne="-z")
    m.quader((2.08, 1.28, h - 0.21), (2.32, 1.52, h - 0.15), stahl, ohne="+z")
    xl, zl = 3.30, h - 0.45
    m.zyl((xl, yv + 0.05, zl), (xl, yr, zl), 0.20, 10, stahl, deckel=(True, False))
    for y in (-2.2, 0.0, 2.2):
        m.zyl((xl, y - 0.04, zl), (xl, y + 0.04, zl), 0.215, 10, stahl, glatt=None)
        m.quader((xl - 0.01, y - 0.01, zl + 0.21), (xl + 0.01, y + 0.01, h), stahl, ohne="+z")
    # Pendelleuchten: Kabel, Fassung, Glühbirne
    for x in (-1.40, 0.0, 1.40):
        m.zyl((x, 0.10, h), (x, 0.10, 2.62), 0.005, 4, stahl, deckel=(False, False), glatt=None)
        m.zyl((x, 0.10, 2.62), (x, 0.10, 2.56), 0.018, 8, stahl, deckel=(True, False))
        m.dreh([(0.010, 2.56), (0.032, 2.52), (0.042, 2.47), (0.030, 2.42), (0.0, 2.405)], 8, licht,
               M=bau.T(x, 0.10, 0.0))


# --- Villa (Stufe 4) ----------------------------------------------------------------

V_XI, V_YV, V_YR, V_H = 4.00, -3.00, 3.00, 3.00
V_FENSTER = ((-3.20, -1.80), (-0.70, 0.70), (1.80, 3.20))
V_FZ = (0.0, 2.55)


def kronleuchter_klein(m, z_decke, gold, licht, glas, n=6, r=0.36, zk=2.30):
    """Kronleuchter: Stange, Körper, n Arme mit Tüllen und Kerzenbirnen, Glasbehang unten."""
    m.zyl((0.0, 0.0, z_decke - 0.03), (0.0, 0.0, zk + 0.16), 0.012, 6, gold, deckel=(False, False))
    m.dreh([(0.0, zk - 0.12), (0.035, zk - 0.08), (0.075, zk), (0.06, zk + 0.07), (0.03, zk + 0.12), (0.03, zk + 0.18),
            (0.0, zk + 0.19)], 6, gold)
    for k in range(n):
        w = 2 * math.pi * (k + 0.5) / n
        c, s = math.cos(w), math.sin(w)
        p0 = (0.06 * c, 0.06 * s, zk + 0.01)
        p1 = (r * c, r * s, zk + 0.06)
        m.stab(p0, p1, 0.014, 0.014, gold, normale=(0.0, 0.0, 1.0))
        m.zyl((r * c, r * s, zk + 0.04), (r * c, r * s, zk + 0.08), 0.028, 5, gold, deckel=(False, True))
        m.dreh([(0.012, zk + 0.08), (0.012, zk + 0.15), (0.008, zk + 0.17), (0.0, zk + 0.195)], 5, licht,
               M=bau.T(r * c, r * s, 0.0), glatt=None)
    m.dreh([(0.0, zk - 0.12), (0.03, zk - 0.16), (0.022, zk - 0.22), (0.0, zk - 0.27)], 6, glas, glatt=None)


@modell("villa_raum")
def villa_raum(m):
    """Villa, Salon: Schachbrett-Parkett, drei Fenstertüren, Stuckgesims und Rosette, Kronleuchter, Kamin aus
    weißem Marmor mit goldgerahmtem Spiegel, Flügeltür mit Verdachung, Wandfelder, zwei Wandleuchten."""
    weiss = M("lack", "#ece3d1")
    hell = M("holz", "#c08a52")
    dunkel = M("holz", "#6f4a2f")
    gold = M("gold", "#c9a24c")
    glas = M("glas", "#8aa3b0")
    licht = M("leuchtend", "#ffe1af", emit=1.5)
    xi, yv, yr, h = V_XI, V_YV, V_YR, V_H
    yw = yr + WAND / 2
    loecher = [(xa, xb) + V_FZ for xa, xb in V_FENSTER]
    tuer = (-0.80, 0.80, 0.0, 2.40)
    raum_huelle(m, xi, yv, yr, h, weiss, weiss, weiss, loecher_h=loecher, loecher_r=[tuer])
    # Parkett: dunkle Fläche, helle Felder (1 m) aus je vier Stäben im Schachbrett
    m.rf("+z", 0.0, (-xi, xi), (yv, yr), dunkel)
    g = 0.008
    w = (1.0 - 3 * g) / 3
    for i in range(8):
        for j in range(6):
            if (i + j) % 2:
                continue
            xa, ya = -xi + i, yv + j
            for k in range(3):
                x0 = xa + g / 2 + k * (w + g)
                m.rf("+z", 0.002, (x0, x0 + w), (ya + g / 2, ya + 1.0 - g / 2), hell)
    # Fenstertüren mit Oberlicht und goldenen Griffen
    mt = {"rahmen": weiss, "glas": glas, "bank": weiss, "griff": gold}
    for xa, xb in V_FENSTER:
        xm = (xa + xb) / 2
        fenster_innen(m, xa, xb, V_FZ[0], V_FZ[1], yw, mt, pfosten=(xm,), riegel=(2.05,), b=0.07,
                      griffe=((xm - 0.07, 1.10),))
    # Sockelleisten (hoch), Wandfelder an den Seitenwänden
    for a in ((-xi, -3.20), (-1.80, -0.70), (0.70, 1.80), (3.20, xi)):
        leiste(m, a, yr, weiss, h=0.14, t=0.02, fase=0.0)
    for a in ((yv, -0.92), (0.92, yr)):
        leiste(m, a, -xi, weiss, h=0.14, t=0.02, seite="+x", fase=0.0)
    for a in ((yv, tuer[0] - 0.12), (tuer[1] + 0.12, yr)):
        leiste(m, a, xi, weiss, h=0.14, t=0.02, seite="-x", fase=0.0)
    for ya, yb in ((-2.70, -1.30), (1.30, 2.70)):
        m.quader((-xi, ya, 0.30), (-xi + 0.02, yb, 0.95), weiss, ohne="-x")
        m.quader((xi - 0.02, ya, 0.30), (xi, yb, 0.95), weiss, ohne="+x")
    # Stuckgesims rundum unter der Decke, Rosette mit Kronleuchter
    gesims = [(0.0, 0.0), (0.0, -0.16), (-0.03, -0.15), (-0.05, -0.11), (-0.10, -0.07), (-0.14, -0.03), (-0.17, 0.0)]
    m.sweep([(-xi, yv, h), (-xi, yr, h), (xi, yr, h), (xi, yv, h)], gesims, weiss, normale=(0.0, 0.0, 1.0),
            offen=True)
    m.dreh([(0.0, h - 0.03), (0.16, h - 0.04), (0.30, h - 0.02), (0.42, h)], 12, weiss, glatt=None)
    kronleuchter_klein(m, h, gold, licht, glas)
    # Kamin links: Marmor, Brennraum, Holzscheite, Kaminplatte, Spiegel mit Goldrahmen
    m.quader((-xi, -0.80, 0.0), (-xi + 0.24, -0.52, 1.10), weiss, fase=0.01, kanten="+x", ohne="-x -z")
    m.quader((-xi, 0.52, 0.0), (-xi + 0.24, 0.80, 1.10), weiss, fase=0.01, kanten="+x", ohne="-x -z")
    m.quader((-xi, -0.52, 0.78), (-xi + 0.22, 0.52, 1.10), weiss, ohne="-x -y +y +z")
    m.quader((-xi, -0.92, 1.10), (-xi + 0.30, 0.92, 1.17), weiss, fase=0.012, kanten="+x&+z +x&-z", ohne="-x")
    m.rf("+x", -xi + 0.06, (-0.52, 0.52), (0.0, 0.78), dunkel)
    m.rf("-y", 0.52, (-xi + 0.06, -xi + 0.24), (0.0, 0.78), dunkel)
    m.rf("+y", -0.52, (-xi + 0.06, -xi + 0.24), (0.0, 0.78), dunkel)
    m.rf("-z", 0.78, (-xi + 0.06, -xi + 0.22), (-0.52, 0.52), dunkel)
    m.quader((-xi + 0.24, -1.00, 0.0), (-xi + 0.62, 1.00, 0.03), weiss, fase=0.008, kanten="+z", ohne="-z")
    m.zyl((-xi + 0.14, -0.32, 0.07), (-xi + 0.16, 0.30, 0.08), 0.055, 5, hell)
    m.quader((-xi, -0.62, 1.38), (-xi + 0.05, 0.62, 2.48), gold, fase=0.015, kanten="+x", ohne="-x")
    m.rf("+x", -xi + 0.05 + 0.002, (-0.54, 0.54), (1.46, 2.40), glas)
    # Flügeltür rechts: Zarge, Verdachung, zwei Flügel mit Füllungen und goldenen Griffen
    ya, yb = tuer[0], tuer[1]
    xt = xi + 0.05
    for y0, y1 in ((ya - 0.12, ya), (yb, yb + 0.12)):
        m.quader((xi - 0.02, y0, 0.0), (xi + 0.04, y1, 2.52), weiss, ohne="-z +x")
    m.quader((xi - 0.02, ya - 0.12, 2.40), (xi + 0.04, yb + 0.12, 2.52), weiss, ohne="-z +x -y +y")
    m.quader((xi - 0.06, ya - 0.20, 2.52), (xi + 0.04, yb + 0.20, 2.62), weiss, fase=0.02, kanten="-x&+z -x&-z",
             ohne="+x")
    for y0, y1 in ((ya + 0.005, -0.003), (0.003, yb - 0.005)):
        m.quader((xt, y0, 0.005), (xt + 0.04, y1, 2.395), weiss, ohne="+x")
        for za, zb in ((0.20, 0.95), (1.15, 2.25)):
            m.quader((xt - 0.012, y0 + 0.10, za), (xt, y1 - 0.10, zb), weiss, fase=0.006, kanten="-x", ohne="+x")
    for s in (-1, 1):
        m.stab((xt - 0.01, s * 0.06, 1.08), (xt - 0.06, s * 0.06, 1.08), 0.016, 0.016, gold)
        m.stab((xt - 0.06, s * 0.06, 1.08), (xt - 0.06, s * 0.17, 1.075), 0.016, 0.014, gold)
    # Wandleuchten zwischen den Fenstertüren
    for x in (-1.25, 1.25):
        m.quader((x - 0.05, yr - 0.02, 1.80), (x + 0.05, yr, 1.98), gold, ohne="+y")
        m.stab((x, yr - 0.02, 1.86), (x, yr - 0.16, 1.92), 0.016, 0.016, gold, normale=(1.0, 0.0, 0.0))
        m.zyl((x, yr - 0.17, 1.91), (x, yr - 0.17, 1.95), 0.026, 5, gold, deckel=(False, True))
        m.dreh([(0.012, 1.95), (0.012, 2.02), (0.007, 2.04), (0.0, 2.07)], 5, licht, M=bau.T(x, yr - 0.17, 0.0),
               glatt=None)


# ==============================================================================
# Fassaden (Stockwerk-Stücke)
# ==============================================================================


@modell("wohnung_fassade")
def wohnung_fassade(m):
    """Mehrfamilienhaus, ein Geschoss: hellgrauer Putz, Deckenband, vier Fenster mit dunklen Rahmen und Faschen,
    Balkon mit Glasbrüstung und Pflanzkasten vor Wohnzimmerfenster und Balkontür; hinten flache Fenster."""
    putz = M("beton", "#e2dfd7")
    akzent = M("beton", "#8e918d")
    rahmen = M("plastik", "#3a3d40")
    glas = M("glas", "#43525b")
    licht = M("leuchtend", "#ffd89f", emit=1.0)
    gruen = M("pflanze", "#5d7a3c")
    mt = {"wand": putz, "rahmen": rahmen, "glas": glas, "dunkel": rahmen, "licht": licht, "bank": rahmen}
    bad = (-3.55, -2.85, 1.45, 2.30)
    wohn = (-2.30, -0.85, 0.85, 2.40)
    btuer = (-0.50, 0.50, 0.20, 2.40)
    schlaf = (1.20, 2.50, 0.85, 2.40)
    kueche = (2.95, 3.60, 1.05, 2.40)
    altbau_huelle(m, mt, [bad, wohn, btuer, schlaf, kueche])
    d = DECAL
    # Deckenband unten
    m.quader((-AB / 2, AY - 0.02, 0.0), (AB / 2, AY, 0.20), akzent, ohne="+y -x +x")
    # Fenster
    for i, (xa, xb, za, zb) in enumerate((bad, wohn, schlaf, kueche)):
        teile.fenster_vorne(m, xa, xb, za, zb, AY, 0.14, mt, spalten=1 if i in (0, 3) else 2, licht=(i in (1, 3)),
                            bank=0.06 if i != 1 else 0.0, rahmen_b=0.055)
        if i in (2, 3):     # Faschen aus dunklerem Putz
            m.quader((xa - 0.10, AY - 0.03, za - 0.06), (xa, AY, zb + 0.10), akzent, ohne="+y")
            m.quader((xb, AY - 0.03, za - 0.06), (xb + 0.10, AY, zb + 0.10), akzent, ohne="+y")
            m.quader((xa, AY - 0.03, zb), (xb, AY, zb + 0.10), akzent, ohne="+y -x +x")
    teile.fenster_vorne(m, *btuer, AY, 0.14, mt, spalten=1, bank=0.0, licht=True, rahmen_b=0.055)
    # Balkon: Platte, Pfosten, Handlauf, Glasbrüstung, Pflanzkasten
    bx0, bx1, by = -2.55, 0.75, AY - 1.15
    m.quader((bx0, by, 0.0), (bx1, AY, 0.17), akzent, fase=0.01, kanten="-y&+z -x&+z +x&+z", ohne="+y")
    m.rf("+z", 0.172, (bx0 + 0.05, bx1 - 0.05), (by + 0.05, AY - 0.02), putz)
    pf = [(bx0 + 0.03, by + 0.03), (-0.90, by + 0.03), (bx1 - 0.03, by + 0.03), (bx0 + 0.03, AY - 0.45),
          (bx1 - 0.03, AY - 0.45)]
    for x, y in pf:
        m.quader((x - 0.025, y - 0.025, 0.17), (x + 0.025, y + 0.025, 1.12), rahmen, ohne="-z")
    hl = [(bx0 + 0.03, AY, 1.12), (bx0 + 0.03, by + 0.03, 1.12), (bx1 - 0.03, by + 0.03, 1.12), (bx1 - 0.03, AY, 1.12)]
    m.sweep(hl, bau.rechteck(-0.03, -0.015, 0.03, 0.015), rahmen, normale=(0.0, 0.0, 1.0))
    for a, b_ in (((bx0 + 0.06, -0.93), (0.32, 1.06)), ((-0.87, bx1 - 0.06), (0.32, 1.06))):
        m.rf("-y", by + 0.03, a, b_, glas)
        m.rf("+y", by + 0.035, a, b_, glas)
    for x, s in ((bx0 + 0.03, 1), (bx1 - 0.03, -1)):
        m.rf("-x", x, (by + 0.06, AY - 0.05), (0.32, 1.06), glas)
        m.rf("+x", x + 0.005 * s, (by + 0.06, AY - 0.05), (0.32, 1.06), glas)
    m.quader((bx0 + 0.15, by + 0.10, 0.17), (-1.20, by + 0.36, 0.50), rahmen, fase=0.01, kanten="+z")
    for k, x in enumerate((-2.25, -1.90, -1.55)):
        m.kugel((x, by + 0.23, 0.58 + 0.03 * (k % 2)), 0.17, 6, 3, gruen, rz=0.14, glatt=None)
    # Wandlampe auf dem Balkon, Fallrohr
    m.quader((0.62, AY - 0.06, 2.05), (0.72, AY, 2.20), rahmen, ohne="+y")
    m.rf("-y", AY - 0.061, (0.635, 0.705), (2.07, 2.18), licht)
    fallrohr(m, rahmen, 0.0, AH, (0.90, 2.20))
    # Rückseite
    rueckfenster(m, mt, (-2.6, 0.0, 2.6), 0.90, 2.40, 1.2, licht=(0,))


def stahlfenster_vorne(m, xa, xb, za, zb, y0, tiefe, mt, spalten, zeilen, licht=False, b=0.06, s=0.03):
    """Sprossenfenster in einer Fassadenöffnung (Blick von −Y): Rückwand dunkel mit Glas oder leuchtend,
    Stahlrahmen und Sprossen davor."""
    yr = y0 + tiefe
    if licht:
        m.rf("-y", yr, (xa, xb), (za, zb), mt["licht"])
    else:
        m.rf("-y", yr, (xa, xb), (za, zb), mt["dunkel"])
        m.rf("-y", yr - 0.010, (xa, xb), (za, zb), mt["glas"])
    yf = yr - 0.022
    r = mt["rahmen"]
    for a, b_ in (((xa, xb), (zb - b, zb)), ((xa, xb), (za, za + b)), ((xa, xa + b), (za + b, zb - b)),
                  ((xb - b, xb), (za + b, zb - b))):
        m.rf("-y", yf, a, b_, r)
    for i in range(1, spalten):
        x = xa + (xb - xa) * i / spalten
        m.rf("-y", yf, (x - s / 2, x + s / 2), (za + b, zb - b), r)
    for j in range(1, zeilen):
        z = za + (zb - za) * j / zeilen
        m.rf("-y", yf - 0.001, (xa + b, xb - b), (z - s / 2, z + s / 2), r)


@modell("loft_fassade")
def loft_fassade(m):
    """Fabrik-Backstein, ein 4 m hohes Geschoss: zwei große Stahl-Sprossenfenster mit Rollschicht darüber,
    Sohlbänke, Lisene auf dem Mittelpfeiler, dunkles Geschossband, Gesims aus Formsteinen, zwei Maueranker,
    Fabriklampe, gusseisernes Fallrohr; hinten flache Fenster."""
    ziegel = M("stein", "#8e4f3a")
    dunkel_z = M("stein", "#5e3326")
    hell = M("beton", "#cfc7b6")
    stahl = M("metall", "#2c2e30")
    glas = M("glas", "#43525b")
    licht = M("leuchtend", "#ffd29b", emit=1.0)
    b, t, h = 8.0, 8.0, 4.0
    y0, d = -t / 2, 0.36
    yh = t / 2 - 0.02
    fen = ((-3.40, -0.95, 0.70, 3.40), (0.95, 3.40, 0.70, 3.40))
    teile.wand(m, -b / 2, b / 2, y0, y0 + d, 0.0, h, list(fen), ziegel, oben=False, unten=False)
    m.rf("-x", -b / 2, (y0 + d, yh), (0.0, h), ziegel)
    m.rf("+x", b / 2, (y0 + d, yh), (0.0, h), ziegel)
    m.rf("+y", yh, (-b / 2, b / 2), (0.0, h), ziegel)
    mt = {"rahmen": stahl, "glas": glas, "dunkel": stahl, "licht": licht}
    for i, (xa, xb, za, zb) in enumerate(fen):
        stahlfenster_vorne(m, xa, xb, za, zb, y0, 0.20, mt, 4, 5, licht=(i == 1))
        m.quader((xa - 0.10, y0 - 0.025, zb), (xb + 0.10, y0, zb + 0.24), dunkel_z, ohne="+y")
        m.quader((xa - 0.06, y0 - 0.07, za - 0.07), (xb + 0.06, y0 + 0.20, za + 0.005), hell, fase=0.01,
                 kanten="-y&+z", ohne="+y")
    # Lisene auf dem Mittelpfeiler (vorstehendes Mauerwerk)
    li = 0.55
    m.quader((-li, y0 - 0.05, 0.30), (li, y0, h - 0.30), ziegel, fase=0.01, kanten="-y&-x -y&+x", ohne="+y -z +z")
    # Mörtelfugen (Rollschichten, Fenster und Lisene ausgespart; auf der Lisene eigene Reihen)
    zs = [0.55 + 0.25 * k for k in range(13)]
    loecher = [(xa - 0.10, xb + 0.10, za - 0.07, zb + 0.24) for xa, xb, za, zb in fen] + [(-li, li, 0.0, h)]
    fugen_reihen(m, "-y", y0 - 0.003, -b / 2, b / 2, zs, loecher, hell, breite=0.016)
    for z in zs:
        m.rf("-y", y0 - 0.053, (-li + 0.01, li - 0.01), (z, z + 0.016), hell)
    # Geschossband unten und Gesims oben
    m.quader((-b / 2, y0 - 0.04, 0.0), (b / 2, y0, 0.30), dunkel_z, fase=0.012, kanten="-y&+z", ohne="+y -z -x +x")
    ges = [(0.0, 0.0), (-0.05, 0.0), (-0.05, 0.06), (-0.10, 0.10), (-0.10, 0.18), (-0.06, 0.22), (0.0, 0.22)]
    m.sweep([(-b / 2, y0, h - 0.30), (b / 2, y0, h - 0.30)], ges, dunkel_z, normale=(0.0, 0.0, 1.0), offen=True,
            deckel=(False, False))
    # Maueranker (S-Form) auf Höhe der Decke: auf der Lisene und am linken Pfeiler
    for xc, yy in ((0.0, y0 - 0.065), (-3.72, y0 - 0.015)):
        m.rohr([(xc - 0.16, yy, 3.60), (xc - 0.09, yy, 3.66), (xc, yy, 3.52), (xc + 0.09, yy, 3.38),
                (xc + 0.16, yy, 3.44)], 0.014, 4, stahl, glatt=None, deckel=(True, True))
        m.quader((xc - 0.035, yy - 0.01, 3.49), (xc + 0.035, yy + 0.015, 3.56), stahl, ohne="+y")    # Gusseisernes Fallrohr rechts, Fabriklampe über dem rechten Fenster
    x, y = 3.70, y0 - 0.075
    m.zyl((x, y, 0.0), (x, y, h), 0.055, 6, stahl, deckel=(False, False))
    for z in (0.9, 2.2, 3.5):
        m.zyl((x, y, z), (x, y, z + 0.05), 0.068, 6, stahl)
        m.quader((x - 0.012, y0 - 0.03, z + 0.01), (x + 0.012, y0, z + 0.04), stahl, ohne="+y")
    m.rohr([(2.17, y0, 3.82), (2.17, y0 - 0.28, 3.82), (2.17, y0 - 0.38, 3.74)], 0.015, 4, stahl, glatt=None)
    m.dreh([(0.0, 3.76), (0.03, 3.76), (0.16, 3.64), (0.0, 3.66)], 8, stahl, mats=[stahl, stahl, licht],
           M=bau.T(2.17, y0 - 0.40, 0.0), glatt=None)
    # Rückseite
    mt_r = {"rahmen": stahl, "dunkel": stahl, "licht": licht}
    for i, xc in enumerate((-2.6, 0.0, 2.6)):
        teile.fenster_flach(m, "+y", yh, (xc - 0.70, xc + 0.70), (0.80, 3.30), mt_r, spalten=3, licht=(i == 2))


@modell("villa_fassade")
def villa_fassade(m):
    """Moderne Villa, Erdgeschoss und Obergeschoss mit Flachdach in einem Stück: weißer Putz, Obergeschoss links
    0,8 m auskragend und mit Zedernholz verkleidet (Bandfenster), unten große Glasfront zur Holzterrasse, Eingang
    mit Holztür, Vordach, Stufe und Pflanzkübeln, Wandleuchten, Einbauleuchten in der Untersicht."""
    putz = M("beton", "#ebe8e1")
    holz = M("holz", "#8a5a36")
    rahmen = M("metall", "#303336")
    glas = M("glas", "#43525b")
    licht = M("leuchtend", "#ffdba9", emit=1.0)
    gruen = M("pflanze", "#4f7a3d")
    mt = {"rahmen": rahmen, "glas": glas, "dunkel": rahmen, "licht": licht, "bank": rahmen}
    B, T = 11.6, 8.0
    xa, xb, y0, yh = -B / 2, B / 2, -T / 2, T / 2 - 0.02
    d, zo, zd, zt = 0.30, 3.00, 5.60, 5.80          # Wand, Obergeschoss, Dach, Attika
    xk, yk = 1.60, y0 - 0.80                         # Auskragung bis x = 1,6, vorne bei y = −4,8
    glasfront = (-5.40, -1.20, 0.10, 2.75)
    tuer = (2.00, 2.95, 0.15, 2.50)
    seitlicht = (3.05, 3.35, 0.15, 2.50)
    fen_eg = (4.20, 5.20, 1.00, 2.20)
    fen_og = (2.60, 4.70, 3.60, 5.00)
    band = (-5.00, 0.90, 3.65, 5.00)
    # Erdgeschoss, Obergeschoss rechts, Auskragung links
    teile.wand(m, xa, xb, y0, y0 + d, 0.0, zo, [glasfront, tuer, seitlicht, fen_eg], putz, oben=False, unten=False)
    teile.wand(m, xk, xb, y0, y0 + d, zo, zd, [fen_og], putz, oben=False, unten=False, links=False)
    teile.wand(m, xa, xk, yk, yk + d, zo, zd, [band], holz, oben=False, unten=False)
    m.rf("-z", zo, (xa, xk), (yk, y0), putz)
    m.rf("-x", xa, (yk + d, y0), (zo, zd), holz)
    m.rf("+x", xk, (yk + d, y0), (zo, zd), holz)
    for x in (-4.2, -2.4, -0.6):
        m.rf("-z", zo - 0.003, (x - 0.06, x + 0.06), (yk + 0.34, yk + 0.46), licht)
    # Fugen der Holzverkleidung
    for z in (3.25, 3.50, 5.15, 5.40):
        m.rf("-y", yk - 0.004, (xa, xk), (z, z + 0.012), rahmen)
    for x0_, x1_ in ((xa, band[0]), (band[1], xk)):
        for z in (3.75, 4.00, 4.25, 4.50, 4.75):
            m.rf("-y", yk - 0.004, (x0_, x1_), (z, z + 0.012), rahmen)
    # Seiten und Rückwand
    m.rf("-x", xa + 0.02, (y0 + d, yh), (0.0, zd), putz)
    m.rf("+x", xb - 0.02, (y0 + d, yh), (0.0, zd), putz)
    m.rf("+y", yh, (xa, xb), (0.0, zd), putz)
    # Dach und Attika (umlaufend, mit Blechabdeckung)
    m.rf("+z", zd, (xa, xb), (y0, yh), rahmen)
    m.rf("+z", zd, (xa, xk), (yk, y0), rahmen)
    umlauf = [(xa, yk, zd), (xk, yk, zd), (xk, y0, zd), (xb, y0, zd), (xb, T / 2, zd), (xa, T / 2, zd)]
    m.sweep(umlauf, bau.rechteck(0.0, 0.0, 0.25, 0.17), putz, normale=(0.0, 0.0, 1.0), zu=True)
    m.sweep(umlauf, bau.rechteck(0.0, 0.17, 0.25, zt - zd), rahmen, normale=(0.0, 0.0, 1.0), zu=True)
    # Glasfront (leuchtend), Bandfenster, Fenster
    teile.fenster_vorne(m, *glasfront, y0, 0.14, mt, spalten=3, licht=True, bank=0.0, rahmen_b=0.06)
    teile.fenster_vorne(m, *band, yk, 0.14, mt, spalten=4, licht=False, bank=0.0, rahmen_b=0.05)
    teile.fenster_vorne(m, *fen_og, y0, 0.14, mt, spalten=2, licht=True, bank=0.04, rahmen_b=0.05)
    teile.fenster_vorne(m, *fen_eg, y0, 0.14, mt, spalten=1, licht=False, bank=0.04, rahmen_b=0.05)
    teile.fenster_vorne(m, *seitlicht, y0, 0.10, mt, spalten=1, licht=True, bank=0.0, rahmen_b=0.04)
    # Haustür aus Holz mit Griffstange, Vordach, Stufe
    xt0, xt1, zt0, zt1 = tuer
    yt = y0 + 0.10
    m.rf("-y", yt, (xt0, xt1), (zt0, zt1), holz)
    for z in (0.55, 0.95, 1.35, 1.75, 2.15):
        m.rf("-y", yt - 0.003, (xt0 + 0.05, xt1 - 0.05), (z, z + 0.012), rahmen)
    m.stab((xt1 - 0.12, yt - 0.06, 0.70), (xt1 - 0.12, yt - 0.06, 1.90), 0.03, 0.03, rahmen, normale=(0.0, 1.0, 0.0))
    for z in (0.75, 1.85):
        m.quader((xt1 - 0.13, yt - 0.06, z - 0.01), (xt1 - 0.11, yt, z + 0.01), rahmen)
    m.quader((1.75, y0 - 1.00, 2.75), (3.60, y0, 2.87), putz, fase=0.01, kanten="-y", ohne="+y")
    m.rf("-z", 2.747, (2.60, 2.76), (y0 - 0.55, y0 - 0.40), licht)
    m.quader((1.85, y0 - 0.45, 0.0), (3.50, y0, 0.15), putz, fase=0.01, kanten="-y&+z", ohne="+y -z")
    # Holzterrasse vor der Glasfront
    m.quader((-5.60, y0 - 1.00, 0.0), (-1.00, y0, 0.10), holz, ohne="+y -z")
    for k in range(1, 8):
        y = y0 - 1.00 + k * 0.125
        m.rf("+z", 0.102, (-5.60, -1.00), (y - 0.006, y + 0.006), rahmen)
    # Pflanzkübel mit Gräsern beim Eingang, Hausnummer, Wandleuchten
    for xc in (1.40, 3.80):
        m.quader((xc - 0.22, y0 - 0.62, 0.0), (xc + 0.22, y0 - 0.18, 0.62), rahmen, fase=0.01, kanten="+z", ohne="-z")
        m.dreh([(0.0, 1.25), (0.26, 0.80), (0.18, 0.62), (0.0, 0.62)], 6, gruen, M=bau.T(xc, y0 - 0.40, 0.0),
               glatt=None)
    teile.schrift(m, "42", (3.85, y0 - DECAL, 2.10), 0.16, rahmen)
    for x in (-0.80, 5.45):
        m.quader((x - 0.05, y0 - 0.10, 1.90), (x + 0.05, y0, 2.30), rahmen, ohne="+y")
        m.rf("-y", y0 - 0.101, (x - 0.035, x + 0.035), (1.93, 2.27), licht)
    # Fenster an den Seiten und hinten (flach)
    for x, s in ((xa + 0.02, "-x"), (xb - 0.02, "+x")):
        teile.fenster_flach(m, s, x, (-1.6, 0.4), (1.0, 2.3), mt, spalten=2)
        teile.fenster_flach(m, s, x, (-1.6, 0.4), (3.7, 5.0), mt, spalten=2, licht=(s == "+x"))
    for i, xc in enumerate((-3.8, 0.0, 3.8)):
        teile.fenster_flach(m, "+y", yh, (xc - 1.0, xc + 1.0), (0.4, 2.6), mt, spalten=2, licht=(i == 1))
        teile.fenster_flach(m, "+y", yh, (xc - 0.9, xc + 0.9), (3.6, 5.0), mt, spalten=2, licht=(i == 0))


# ==============================================================================
# Möbel
# ==============================================================================


@modell("sofa")
def sofa(m):
    """Dreisitzer: Sockel, Armlehnen und Rücken in dunklerem Stoff, je drei Sitz- und Rückenkissen, zwei
    Zierkissen, konische Füße aus Nussholz."""
    stoff = M("stoff", "#5f7186")
    rahmen = M("stoff", "#4a586a")
    zier = M("stoff", "#c49b3d")
    zier2 = M("stoff", "#d6c6a8")
    fuss = M("holz", "#6b4a31")
    xa, ya, yb = 1.10, -0.475, 0.475
    for sx in (-1, 1):
        for y in (ya + 0.08, yb - 0.08):
            m.zyl((sx * (xa - 0.08), y, 0.0), (sx * (xa - 0.08), y, 0.13), 0.017, 6, fuss, r1=0.026,
                  deckel=(True, False))
    m.kissen(-xa + 0.03, ya + 0.04, xa - 0.03, yb - 0.01, 0.12, 0.39, 0.03, rahmen, boden=True)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * xa, sx * (xa - 0.19)))
        m.kissen(x0, ya, x1, yb, 0.12, 0.64, 0.05, rahmen, seg=2, wulst=0.006)
    m.kissen(-xa + 0.17, 0.29, xa - 0.17, yb, 0.36, 0.80, 0.04, rahmen)
    w = (2 * (xa - 0.19)) / 3
    for k in range(3):
        x0 = -xa + 0.19 + k * w
        m.kissen(x0 + 0.005, ya + 0.02, x0 + w - 0.005, 0.30, 0.38, 0.52, 0.05, stoff, seg=2, wulst=0.008,
                 kuppel=0.012)
        m.kissen(x0 + 0.01, 0.11, x0 + w - 0.01, 0.29, 0.52, 0.85, 0.06, stoff, seg=2, wulst=0.012,
                 M=bau.T(0.0, 0.29, 0.52) @ bau.R(-9.0, 'X') @ bau.T(0.0, -0.29, -0.52))
    for sx, mat in ((-1, zier), (1, zier2)):
        M_ = bau.T(sx * 0.66, 0.08, 0.68) @ bau.R(-sx * 12.0, 'Z') @ bau.R(72.0, 'X')
        m.kissen(-0.18, -0.18, 0.18, 0.18, -0.05, 0.05, 0.07, mat, seg=2, wulst=0.022, boden=True, M=M_)


def _decke_z(x, y):
    """Höhe der Bettdecke: oben leicht gewellt, an den Rändern herunterhängend."""
    z = 0.635 + 0.010 * math.sin(7.0 * x + 2.0) * math.sin(5.0 * y + 1.0)
    e = max(0.0, abs(x) - 0.76) / 0.10
    f = max(0.0, -1.0 - y) / 0.06
    return z - 0.085 * min(1.0, e) ** 1.5 - 0.06 * min(1.0, f)


@modell("bett")
def bett(m):
    """Doppelbett 1,60 × 2,00 m: Eichenrahmen auf Füßen, gepolstertes Kopfteil mit vier Steppbahnen, Matratze,
    Bettdecke mit umgeschlagenem Laken, zwei Kopfkissen, Plaid am Fußende (Kopfteil an der Wand, +Y)."""
    holz = M("holz", "#b98c5c")
    polster = M("stoff", "#8a8579")
    weiss = M("stoff", "#ece8df")
    decke = M("stoff", "#8fa3b5")
    plaid = M("stoff", "#b5603f")
    for sx in (-1, 1):
        for y in (-0.97, 0.90):
            m.quader((sx * 0.80 - 0.03, y - 0.03, 0.0), (sx * 0.80 + 0.03, y + 0.03, 0.12), holz, ohne="-z +z")
    m.quader((-0.86, -1.05, 0.12), (0.86, 0.97, 0.36), holz, fase=0.015, kanten="+z z", ohne="-z")
    for k in range(4):
        x0 = -0.90 + k * 0.45
        m.kissen(x0 + 0.003, 0.95, x0 + 0.447, 1.05, 0.30, 1.00, 0.03, polster, wulst=0.004)
    m.quader((-0.90, 0.97, 0.12), (0.90, 1.04, 0.30), holz, ohne="-z")
    m.kissen(-0.80, -1.00, 0.80, 0.95, 0.36, 0.58, 0.05, weiss, seg=2, wulst=0.004)
    m.hoehenfeld(-0.86, -1.06, 0.86, 0.42, 8, 6, _decke_z, decke, rand=0.43)
    m.kissen(-0.86, 0.30, 0.86, 0.47, 0.58, 0.665, 0.03, weiss, wulst=0.004)
    for x0, x1 in ((-0.76, -0.04), (0.04, 0.76)):
        m.kissen(x0, 0.56, x1, 0.93, 0.585, 0.73, 0.07, weiss, seg=2, wulst=0.02, kuppel=0.015)
    m.hoehenfeld(-0.88, -0.86, 0.88, -0.50, 6, 2, lambda x, y: _decke_z(x * 0.98, y) + 0.016, plaid, rand=0.40)


@modell("fernseher")
def fernseher(m):
    """65-Zoll-Flachbildfernseher auf zwei schrägen Metallfüßen; Bild leuchtend (UV 0–1), Standby-LED."""
    S = M("plastik", "#1c1d1f")
    fuss = M("metall", "#55585c")
    bild = M("leuchtend", "#4e6e8e", emit=1.0)
    led = M("leuchtend", "#cf3f2d", emit=1.0)
    x, z0, z1 = 0.725, 0.07, 0.90
    m.quader((-x, -0.014, z0), (x, 0.014, z1), S, fase=0.004, kanten="y")
    m.quader((-0.48, 0.014, z0 + 0.12), (0.48, 0.055, z1 - 0.20), S, fase=0.02, kanten="+y", ohne="-y")
    m.rf("-y", -0.0145, (-x + 0.012, x - 0.012), (z0 + 0.026, z1 - 0.012), bild)
    m.rf("-y", -0.015, (-0.008, 0.008), (z0 + 0.008, z0 + 0.016), led)
    for sx in (-1, 1):
        xf = sx * 0.56
        m.quader((xf - 0.04, -0.012, z0 - 0.01), (xf + 0.04, 0.012, z0 + 0.03), fuss)
        for ye in (-0.12, 0.155):
            m.stab((xf, 0.0, z0), (xf + sx * 0.02, ye, 0.0), 0.012, 0.03, fuss, normale=(1.0, 0.0, 0.0),
                   schnitt=(None, (0.0, 0.0, 1.0)))


@modell("kueche")
def kueche(m):
    """Küchenzeile 3 m (an der Wand, +Y): Hochschrank mit Kühl-Gefrier-Kombination, Spüle mit Armatur,
    Geschirrspüler, Backofen unter dem Kochfeld, Schubladen, Hängeschränke, Dunstabzug, Fliesenspiegel,
    LED-Leiste unter den Hängeschränken."""
    front = M("lack", "#7f9886")
    platte = M("holz", "#b98c5c")
    metall = M("metall", "#b8bbbd")
    schwarz = M("plastik", "#18191a")
    fliese = M("keramik", "#ece9e2")
    licht = M("leuchtend", "#ffefd3", emit=1.0)
    yf, yk, yb = -0.29, -0.272, 0.325          # Front, Korpus vorne, Wand
    # Hochschrank links
    m.quader((-1.5, -0.26, 0.0), (-0.9, yb, 0.10), schwarz, ohne="+y -z +x")
    m.quader((-1.5, yf, 0.10), (-0.9, yb, 2.20), front, ohne="-y +y -z +x")
    m.rf("-y", yf, (-1.5, -0.9), (0.10, 2.20), schwarz)
    for za, zb in ((0.10, 0.85), (0.85, 2.20)):
        m.quader((-1.4985, yf - 0.018, za + 0.0015), (-0.9015, yf, zb - 0.0015), front, ohne="+y")
        zm = (za + zb) / 2
        m.stab((-0.96, yf - 0.03, zm - 0.18), (-0.96, yf - 0.03, zm + 0.18), 0.014, 0.014, metall,
               normale=(0.0, 1.0, 0.0))
    # Unterschränke: Sockel, Korpus, Fronten
    m.quader((-0.9, -0.24, 0.0), (1.5, yb, 0.10), schwarz, ohne="+y -z -x")
    m.quader((-0.9, yk, 0.10), (1.5, yb, 0.86), front, ohne="-y +y -z +z -x")
    m.rf("-y", yk, (-0.9, 1.5), (0.10, 0.86), schwarz)
    fronten = [(-0.9, -0.3, 0.10, 0.86, "tuer"), (-0.3, 0.3, 0.10, 0.86, "tuer"), (0.3, 0.9, 0.10, 0.20, "schub"),
               (0.9, 1.5, 0.10, 0.36, "schub"), (0.9, 1.5, 0.36, 0.61, "schub"), (0.9, 1.5, 0.61, 0.86, "schub")]
    for xa, xb, za, zb, art in fronten:
        m.quader((xa + 0.0015, yf, za + 0.0015), (xb - 0.0015, yk, zb - 0.0015), front, ohne="+y")
        zg = zb - 0.06 if art == "tuer" else (za + zb) / 2
        m.stab((xa + 0.10, yf - 0.007, zg), (xb - 0.10, yf - 0.007, zg), 0.014, 0.014, metall)
    # Backofen: Edelstahlrahmen, schwarze Glastür, Griff, Bedienleiste
    m.quader((0.3015, yf, 0.2015), (0.8985, yk, 0.8585), metall, ohne="+y")
    m.rf("-y", yf - 0.001, (0.34, 0.86), (0.25, 0.68), schwarz)
    m.rf("-y", yf - 0.001, (0.34, 0.86), (0.76, 0.84), schwarz)
    m.stab((0.36, yf - 0.03, 0.72), (0.84, yf - 0.03, 0.72), 0.018, 0.018, metall)
    # Arbeitsplatte mit Spüle und Armatur, Kochfeld
    loch = (-0.80, -0.22, -0.40, 0.18)
    bau.platte_mit_ausschnitt(m, (-0.9, -0.325, 0.86), (1.5, yb, 0.90), loch, platte, fase=0.003)
    bau.becken(m, loch, 0.90, 0.72, metall)
    m.rf("+z", 0.721, (-0.62, -0.58), (-0.04, 0.0), schwarz)
    m.zyl((-0.60, 0.25, 0.90), (-0.60, 0.25, 0.96), 0.024, 8, metall)
    m.rohr([(-0.60, 0.25, 0.96), (-0.60, 0.25, 1.20), (-0.60, 0.20, 1.25), (-0.60, 0.10, 1.22),
            (-0.60, 0.05, 1.14)], 0.012, 6, metall, deckel=(False, True))
    m.stab((-0.60, 0.27, 1.03), (-0.60, 0.33, 1.05), 0.012, 0.012, metall)
    m.quader((0.32, -0.24, 0.90), (0.88, 0.25, 0.906), schwarz, fase=0.002, kanten="+z")
    for x in (0.47, 0.73):
        for y in (-0.10, 0.12):
            m.dreh([(0.09, 0.9065), (0.10, 0.9065), (0.10, 0.9075), (0.09, 0.9075)], 8, metall,
                   M=bau.T(x, y, 0.0), glatt=None)
    m.rf("+z", 0.9065, (0.50, 0.70), (-0.23, -0.20), metall)
    # Fliesenspiegel
    m.rf("-y", yb - 0.001, (-0.9, 1.5), (0.90, 1.45), fliese)
    # Hängeschränke mit Dunstabzug, LED-Leiste
    for xa, xb, za in ((-0.9, 0.3, 1.45), (0.3, 0.9, 1.62), (0.9, 1.5, 1.45)):
        m.quader((xa, 0.0, za), (xb, yb, 2.20), front, ohne="-y +y")
        m.rf("-y", 0.0, (xa, xb), (za, 2.20), schwarz)
    hf = [(-0.9, -0.3, 1.45), (-0.3, 0.3, 1.45), (0.3, 0.9, 1.62), (0.9, 1.5, 1.45)]
    for xa, xb, za in hf:
        m.quader((xa + 0.0015, -0.018, za + 0.0015), (xb - 0.0015, 0.0, 2.1985), front, ohne="+y")
        m.stab((xa + 0.10, -0.025, za + 0.05), (xb - 0.10, -0.025, za + 0.05), 0.014, 0.014, metall)
    m.quader((0.30, -0.06, 1.50), (0.90, yb, 1.62), metall, fase=0.01, kanten="-y")
    m.rf("-z", 1.499, (0.34, 0.86), (-0.04, 0.20), schwarz)
    for xa, xb in ((-0.88, 0.28), (0.92, 1.48)):
        m.rf("-z", 1.448, (xa, xb), (0.02, 0.045), licht)


# ==============================================================================
# Garten: Pool, Zaun
# ==============================================================================


@modell("pool")
def pool(m):
    """Pool-Stück im 4-m-Raster: Becken 3,2 × 3,2 m, 1,4 m tief, hellblaue Fliesen mit dunklem Wasserlinienband,
    Bahnmarkierung am Boden, Wasserfläche (Glas), Beckenrand aus Naturstein mit Plattenfugen, Einstiegsleiter aus
    Edelstahl, Skimmer."""
    stein = M("stein", "#d8d0bf")
    fuge = M("stein", "#9d968a")
    fliese = M("keramik", "#9ccfdb")
    band = M("keramik", "#2f6f8f")
    wasser = M("glas", "#4fb3c8")
    chrom = M("chrom", "#d5d8da")
    r, a, zt, zb, zw = 2.0, 1.6, 0.03, -1.40, -0.12
    loch = (-a, -a, a, a)
    bau.platte_mit_ausschnitt(m, (-r, -r, 0.0), (r, r, zt), loch, stein, fase=0.006)
    bau.becken(m, loch, zt, zb, fliese)
    # Plattenfugen auf dem Rand (40-cm-Platten)
    zf = zt + 0.0015
    for k in range(1, 10):
        u = -r + 0.4 * k
        for (ya, yb) in ((-r, -a), (a, r)):
            m.rf("+z", zf, (u - 0.005, u + 0.005), (ya, yb), fuge)
        for (xa, xb) in ((-r, -a), (a, r)):
            m.rf("+z", zf, (xa, xb), (u - 0.005, u + 0.005), fuge)
    for s in (-1, 1):
        m.rf("+z", zf, (-r, r), (s * 1.8 - 0.005, s * 1.8 + 0.005), fuge)
        m.rf("+z", zf, (s * 1.8 - 0.005, s * 1.8 + 0.005), (-1.8, 1.8), fuge)
    # Wasserlinienband, Bahnmarkierung, Skimmer
    d = 0.003
    m.rf("+x", -a + d, (-a, a), (-0.22, -0.02), band)
    m.rf("-x", a - d, (-a, a), (-0.22, -0.02), band)
    m.rf("+y", -a + d, (-a, a), (-0.22, -0.02), band)
    m.rf("-y", a - d, (-a, a), (-0.22, -0.02), band)
    m.rf("+z", zb + d, (-0.10, 0.10), (-a + 0.40, a - 0.40), band)
    m.rf("+z", zb + d, (-0.30, 0.30), (-a + 0.40, -a + 0.50), band)
    m.rf("+z", zb + d, (-0.30, 0.30), (a - 0.50, a - 0.40), band)
    m.rf("+x", -a + 2 * d, (0.60, 0.85), (-0.20, -0.05), fuge)
    # Wasser
    m.rf("+z", zw, (-a, a), (-a, a), wasser)
    # Leiter: zwei Holme über den Rand ins Wasser, drei Stufen
    for x in (0.75, 1.20):
        m.rohr([(x, a + 0.32, zt), (x, a + 0.32, 0.62), (x, a + 0.22, 0.80), (x, a - 0.04, 0.72), (x, a - 0.10, 0.40),
                (x, a - 0.10, -0.95)], 0.022, 6, chrom, deckel=(False, True))
        m.zyl((x, a + 0.32, zt), (x, a + 0.32, zt + 0.012), 0.04, 6, chrom, deckel=(False, True))
    for z in (-0.30, -0.60, -0.90):
        m.quader((0.75, a - 0.17, z - 0.02), (1.20, a - 0.03, z + 0.02), chrom, ohne="-x +x")


@modell("gartenzaun")
def gartenzaun(m):
    """Moderner Gartenzaun, 4 m: sieben waagrechte Lärchenlatten an anthrazitfarbenen Pfosten (links und in der
    Mitte; der linke Pfosten des nächsten Stücks schließt rechts an), Pfostenkappen."""
    holz = M("holz", "#9a6a42")
    pfosten = M("metall", "#3a3d40")
    for k in range(7):
        z = 0.12 + k * 0.128
        m.quader((-2.0, -0.05, z), (2.0, -0.029, z + 0.11), holz, fase=0.004, kanten="-y&+z")
    for x in (-1.955, 0.0):
        m.quader((x - 0.04, -0.029, 0.0), (x + 0.04, 0.05, 1.01), pfosten, ohne="-z")
        m.quader((x - 0.045, -0.034, 1.01), (x + 0.045, 0.05, 1.025), pfosten, ohne="-z")


# ==============================================================================
# Villa-Garage mit Sektionaltor
# ==============================================================================

VG_X, VG_Y = 3.20, 3.25          # halbe Außenmaße
VG_W, VG_H = 0.20, 2.65          # Wanddicke, lichte Höhe
VG_TOR = 2.55                    # Toröffnung x ±2,55, z 0 … 2,30
VG_TOR_H = 2.30
VG_TOR_OBEN = (0.0, -VG_Y + VG_W + 0.045, 2.33)      # Oberkante des Tors, Mitte (innen hinter dem Sturz)


@modell("villa_garage")
def villa_garage(m):
    """Doppelgarage zur Villa: weißer Putz, Lärchenverkleidung an der rechten Seite, Flachdach mit Attika und
    Blechabdeckung, Toröffnung für das Sektionaltor (Andockteil), Nebentür rechts, Fenster links, Wandleuchte,
    Hausnummer; innen Betonboden, Deckenleuchte und Wallbox."""
    putz = M("beton", "#ebe8e1")
    holz = M("holz", "#9a6a42")
    rahmen = M("metall", "#33363a")
    boden = M("beton", "#8f8b84")
    licht = M("leuchtend", "#ffe3b5", emit=1.0)
    glas = M("glas", "#43525b")
    X, Y, W, H = VG_X, VG_Y, VG_W, VG_H
    xi, yi = X - W, Y - W
    seitentuer = (1.20, 2.20, 0.0, 2.10)
    fenster = (-0.60, 0.80, 1.40, 2.05)
    # Boden innen und in der Toröffnung
    m.rf("+z", 0.0, (-xi, xi), (-yi, yi), boden)
    m.rf("+z", 0.0, (-VG_TOR, VG_TOR), (-Y, -yi), boden)
    # Wände
    teile.wand(m, -X, X, -Y, -yi, 0.0, H, [(-VG_TOR, VG_TOR, 0.0, VG_TOR_H)], putz, oben=False)
    teile.wand(m, -X, X, yi, Y, 0.0, H, [], putz, oben=False)
    teile.wand_y(m, -yi, yi, -X, -xi, 0.0, H, [fenster], putz, oben=False, links=False, rechts=False)
    teile.wand_y(m, -yi, yi, xi, X, 0.0, H, [seitentuer], putz, oben=False, links=False, rechts=False)
    # Dach mit Attika
    zd, za = H + 0.20, 3.00
    m.quader((-X, -Y, H), (X, Y, zd), putz, ohne="+z")
    m.rf("+z", zd, (-xi, xi), (-yi, yi), boden)
    umlauf = [(-X, -Y, zd), (X, -Y, zd), (X, Y, zd), (-X, Y, zd)]
    m.sweep(umlauf, bau.rechteck(0.0, 0.0, W, za - zd - 0.03), putz, normale=(0.0, 0.0, 1.0), zu=True)
    m.sweep(umlauf, bau.rechteck(0.0, za - zd - 0.03, W, za - zd), rahmen, normale=(0.0, 0.0, 1.0), zu=True)
    # Lärchenverkleidung auf der rechten Seitenwand (neben der Tür)
    for ya, yb in ((-Y, seitentuer[0] - 0.10), (seitentuer[1] + 0.10, Y)):
        m.quader((X, ya, 0.15), (X + 0.025, yb, H), holz, ohne="-x")
        for k in range(1, 10):
            z = 0.15 + k * 0.25
            m.rf("+x", X + 0.026, (ya, yb), (z, z + 0.012), rahmen)
    # Nebentür (anthrazit) mit Zarge und Griff, Fenster links
    y0, y1, _, zt = seitentuer
    xt = X - 0.06
    m.rf("+x", xt, (y0, y1), (0.0, zt), rahmen)
    m.quader((xt - 0.01, y0, zt - 0.01), (X + 0.03, y1, zt + 0.06), rahmen, ohne="-x")
    m.stab((xt + 0.07, y0 + 0.12, 1.00), (xt + 0.07, y0 + 0.30, 1.00), 0.02, 0.02, putz)
    fy0, fy1, fz0, fz1 = fenster
    xf = -xi - 0.08
    m.rf("-x", xf, (fy0, fy1), (fz0, fz1), rahmen)
    m.rf("-x", xf - 0.01, (fy0 + 0.05, fy1 - 0.05), (fz0 + 0.05, fz1 - 0.05), glas)
    m.rf("+x", -xi - 0.07, (fy0 + 0.05, fy1 - 0.05), (fz0 + 0.05, fz1 - 0.05), glas)
    m.quader((-X - 0.05, fy0 - 0.04, fz0 - 0.04), (-X, fy1 + 0.04, fz0 + 0.01), rahmen, ohne="+x")
    # Sturz-Blende über dem Tor, Wandleuchte, Hausnummer
    m.quader((-VG_TOR - 0.05, -Y - 0.02, VG_TOR_H), (VG_TOR + 0.05, -Y, VG_TOR_H + 0.12), rahmen, ohne="+y")
    m.quader((-2.95, -Y - 0.10, 1.95), (-2.85, -Y, 2.35), rahmen, ohne="+y")
    m.rf("-y", -Y - 0.101, (-2.935, -2.865), (1.98, 2.32), licht)
    teile.schrift(m, "42", (2.88, -Y - DECAL, 2.15), 0.16, rahmen)
    # Innen: Deckenleuchte, Wallbox mit Kabel, Lichtschalter
    for x in (-1.2, 1.2):
        m.quader((x - 0.06, -0.70, H - 0.06), (x + 0.06, 0.70, H), rahmen, ohne="+z")
        m.rf("-z", H - 0.061, (x - 0.04, x + 0.04), (-0.66, 0.66), licht)
    m.quader((-1.90, yi - 0.12, 1.00), (-1.50, yi, 1.45), rahmen, fase=0.02, kanten="-y")
    m.rf("-y", yi - 0.121, (-1.80, -1.60), (1.34, 1.37), licht)
    m.rohr([(-1.70, yi - 0.06, 1.00), (-1.70, yi - 0.10, 0.60), (-1.50, yi - 0.30, 0.02), (-0.80, yi - 0.50, 0.02)],
           0.012, 4, rahmen, glatt=None)
    m.quader((xi - 0.012, seitentuer[0] - 0.20, 1.02), (xi, seitentuer[0] - 0.12, 1.10), rahmen, ohne="+x")
    m.punkt("villa_garagentor", VG_TOR_OBEN)


@modell("villa_garagentor")
def villa_garagentor(m):
    """Sektionaltor in Anthrazit: vier Paneele mit Fugen (außen und innen), Fensterreihe im obersten Paneel,
    Griffmulde, Gummilippe unten, innen Scharniere und Laufrollen an den Seiten."""
    lack = M("lack", "#3a3d40")
    fuge = M("plastik", "#1e1f21")
    metall = M("metall", "#9a9ea2")
    glas = M("glas", "#43525b")
    x, yc, zo = 2.62, VG_TOR_OBEN[1], VG_TOR_OBEN[2]
    y0, y1 = yc - 0.02, yc + 0.02
    m.quader((-x, y0, 0.015), (x, y1, zo), lack, fase=0.006, kanten="y")
    m.quader((-x + 0.01, y0 + 0.002, 0.0), (x - 0.01, y1 - 0.002, 0.015), fuge, ohne="+z")
    hs = (zo - 0.015) / 4
    for k in range(1, 4):
        z = 0.015 + k * hs
        m.rf("-y", y0 - 0.002, (-x, x), (z - 0.006, z + 0.006), fuge)
        m.rf("+y", y1 + 0.002, (-x, x), (z - 0.006, z + 0.006), fuge)
    zf = 0.015 + 3 * hs + 0.18
    for i in range(6):
        xa = -2.20 + i * 0.75
        for s, yy in (("-y", y0 - 0.002), ("+y", y1 + 0.002)):
            m.rf(s, yy, (xa, xa + 0.55), (zf, zf + 0.22), glas)
    m.quader((-0.25, y0 - 0.025, 0.20), (0.25, y0, 0.24), metall, fase=0.006, kanten="-y")
    for sx in (-1, 1):
        for k in range(5):
            z = min(max(0.015 + k * hs, 0.10), zo - 0.10)
            m.quader((sx * (x - 0.10) - 0.03, y1, z - 0.04), (sx * (x - 0.10) + 0.03, y1 + 0.03, z + 0.04), metall,
                     ohne="-y")
            m.zyl((sx * x, y1 + 0.03, z), (sx * (x + 0.04), y1 + 0.03, z), 0.03, 6, metall, deckel=(False, True))
    m.drehpunkt(VG_TOR_OBEN)


# ==============================================================================
# Vitrine und Sammelobjekte
# ==============================================================================


@modell("vitrine")
def vitrine(m):
    """Vitrine aus Nussbaum mit Glasseiten und zwei Glastüren, Rückwand mit grünem Samt, zwei Glasböden,
    LED-Leisten oben und unter den Böden, goldene Knöpfe und Zierleiste."""
    holz = M("holz", "#5b3e2a")
    glas = M("glas", "#9fb3bc")
    samt = M("stoff", "#24402f")
    licht = M("leuchtend", "#fff1d5", emit=1.2)
    gold = M("gold", "#c9a24c")
    x, y = 0.60, 0.25
    # Sockel, Krone, Eckpfosten, Rückwand
    m.quader((-x, -y, 0.0), (x, y, 0.30), holz, fase=0.01, kanten="+z", ohne="-z")
    m.rf("-y", -y - 0.002, (-x + 0.03, x - 0.03), (0.26, 0.27), gold)
    m.quader((-x, -y, 1.80), (x, y, 1.90), holz, fase=0.012, kanten="+z -z")
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.quader((sx * x - 0.02 - sx * 0.02, sy * y - 0.02 - sy * 0.02, 0.30),
                     (sx * x + 0.02 - sx * 0.02, sy * y + 0.02 - sy * 0.02, 1.80), holz, ohne="-z +z")
    m.quader((-x + 0.04, y - 0.03, 0.30), (x - 0.04, y, 1.80), holz, ohne="-z +z -x +x")
    m.rf("-y", y - 0.031, (-x + 0.04, x - 0.04), (0.30, 1.80), samt)
    m.rf("+z", 0.301, (-x + 0.04, x - 0.04), (-y + 0.04, y - 0.031), samt)
    # Glasseiten, Glastüren (Mittelsprosse), Glasböden
    for sx, s_in, s_out in ((-1, "+x", "-x"), (1, "-x", "+x")):
        m.rf(s_out, sx * (x - 0.02), (-y + 0.04, y - 0.04), (0.30, 1.80), glas)
        m.rf(s_in, sx * (x - 0.025), (-y + 0.04, y - 0.04), (0.30, 1.80), glas)
    m.rf("-y", -y + 0.015, (-x + 0.04, x - 0.04), (0.30, 1.80), glas)
    m.rf("+y", -y + 0.02, (-x + 0.04, x - 0.04), (0.30, 1.80), glas)
    m.quader((-0.012, -y, 0.30), (0.012, -y + 0.03, 1.80), holz, ohne="-z +z")
    for zb in (0.80, 1.31):
        m.quader((-x + 0.04, -y + 0.03, zb), (x - 0.04, y - 0.031, zb + 0.01), glas)
        m.rf("-z", zb - 0.001, (-x + 0.05, x - 0.05), (-y + 0.04, -y + 0.06), licht)
    m.rf("-z", 1.799, (-x + 0.05, x - 0.05), (-y + 0.04, -y + 0.07), licht)
    for xk in (-0.04, 0.04):
        m.zyl((xk, -y, 1.05), (xk, -y - 0.02, 1.05), 0.01, 6, gold)


def _sockel(m, a, b, h, mat, plakette=None):
    """Kleiner schwarzer Sockel mit goldener Plakette vorne."""
    m.quader((-a, -b, 0.0), (a, b, h), mat, fase=0.003, kanten="+z", ohne="-z")
    if plakette is not None:
        m.rf("-y", -b - 0.0015, (-a * 0.55, a * 0.55), (h * 0.25, h * 0.75), plakette)


@modell("sammel_waffeleisen")
def sammel_waffeleisen(m):
    """Goldenes Waffeleisen auf schwarzem Sockel: geschlossenes Eisen mit Waffelmuster auf dem Deckel, Scharnier,
    Bügelgriff, Drehknopf."""
    gold = M("gold", "#d4a937")
    dunkel = M("gold", "#a8822c")
    sockel = M("lack", "#1e1d1c")
    _sockel(m, 0.10, 0.14, 0.02, sockel, plakette=gold)
    m.quader((-0.085, -0.10, 0.02), (0.085, 0.10, 0.048), gold, fase=0.006, kanten="+z")
    m.quader((-0.080, -0.095, 0.050), (0.080, 0.095, 0.072), gold, fase=0.008, kanten="+z")
    for x in (-0.04, 0.0, 0.04):
        m.rf("+z", 0.0722, (x - 0.004, x + 0.004), (-0.07, 0.07), dunkel)
    for y in (-0.05, -0.017, 0.017, 0.05):
        m.rf("+z", 0.0724, (-0.06, 0.06), (y - 0.004, y + 0.004), dunkel)
    for x0, x1 in ((-0.06, -0.025), (0.025, 0.06)):
        m.quader((x0, 0.095, 0.046), (x1, 0.11, 0.064), dunkel)
    m.sweep([(-0.045, -0.095, 0.062), (-0.045, -0.135, 0.066), (0.045, -0.135, 0.066), (0.045, -0.095, 0.062)],
            bau.rechteck(-0.005, -0.005, 0.005, 0.005), dunkel, normale=(0.0, 0.0, 1.0), deckel=(False, False))
    m.zyl((0.07, -0.10, 0.034), (0.07, -0.112, 0.034), 0.009, 8, dunkel)


@modell("sammel_pokal")
def sammel_pokal(m):
    """Goldener Pokal mit zwei Henkeln auf schwarzem Sockel mit Plakette."""
    gold = M("gold", "#d4a937")
    sockel = M("lack", "#1e1d1c")
    _sockel(m, 0.055, 0.055, 0.06, sockel, plakette=gold)
    m.dreh([(0.0, 0.06), (0.042, 0.06), (0.040, 0.072), (0.014, 0.090), (0.010, 0.135), (0.020, 0.150),
            (0.012, 0.165)], 8, gold)
    m.dreh([(0.012, 0.165), (0.040, 0.185), (0.055, 0.230), (0.060, 0.310), (0.052, 0.310), (0.047, 0.235),
            (0.0, 0.200)], 10, gold)
    for s in (-1, 1):
        m.rohr([(s * 0.056, 0.0, 0.285), (s * 0.088, 0.0, 0.282), (s * 0.090, 0.0, 0.230), (s * 0.050, 0.0, 0.205)],
               0.0055, 5, gold, glatt=60)


@modell("sammel_statue")
def sammel_statue(m):
    """Goldene Siegerfigur mit erhobener Münze auf rundem schwarzem Sockel mit Plakette."""
    gold = M("gold", "#d4a937")
    sockel = M("lack", "#1e1d1c")
    m.dreh([(0.0, 0.0), (0.06, 0.0), (0.06, 0.035), (0.052, 0.045), (0.0, 0.045)], 10, sockel, glatt=None)
    m.quader((-0.022, -0.062, 0.010), (0.022, -0.055, 0.030), gold)
    for sx in (-1, 1):
        teile.schlauch(m, [(sx * 0.011, 0.0, 0.050), (sx * 0.013, -0.004, 0.105), (sx * 0.012, 0.0, 0.160)],
                       (0.0085, 0.0085, 0.012), 5, gold, glatt=60, deckel=(True, False))
    teile.schlauch(m, [(0.0, 0.0, 0.150), (0.0, 0.0, 0.195), (0.0, 0.0, 0.232)], (0.020, 0.022, 0.017), 6, gold,
                   glatt=60, flach=0.7, deckel=(True, True))
    m.kugel((0.0, -0.002, 0.252), 0.0135, 6, 4, gold)
    teile.schlauch(m, [(0.020, 0.0, 0.226), (0.034, 0.0, 0.258), (0.030, -0.004, 0.288)], (0.0065, 0.006, 0.0055), 5,
                   gold, glatt=60, deckel=(False, True))
    teile.schlauch(m, [(-0.020, 0.0, 0.226), (-0.030, -0.004, 0.195), (-0.026, -0.010, 0.170)],
                   (0.0065, 0.006, 0.0055), 5, gold, glatt=60, deckel=(False, True))
    m.zyl((0.030, -0.0025, 0.302), (0.030, 0.0025, 0.302), 0.016, 8, gold, glatt=None)


@modell("sammel_modellauto")
def sammel_modellauto(m):
    """Modellauto (rotes Sportcoupé, etwa 1 : 20) auf schwarzer Bodenplatte: Karosserie mit Fasen, getönte
    Scheiben, schwarze Räder mit Chromfelgen, Scheinwerfer."""
    lack = M("lack", "#b3392f")
    schwarz = M("plastik", "#1c1d1f")
    glas = M("glas", "#2f3a42")
    chrom = M("chrom", "#d5d8da")
    m.quader((-0.045, -0.11, 0.0), (0.045, 0.11, 0.006), schwarz, fase=0.002, kanten="+z", ohne="-z")
    sil = [(-0.106, 0.016, 0.0, lack), (0.104, 0.016, 0.0, lack), (0.108, 0.030, 0.003, lack),
           (0.100, 0.040, 0.002, lack), (0.050, 0.046, 0.0, glas), (0.025, 0.062, 0.006, lack),
           (-0.010, 0.063, 0.006, glas), (-0.042, 0.044, 0.0, lack), (-0.104, 0.034, 0.002, lack),
           (-0.110, 0.024, 0.003, lack)]
    seitenkoerper(m, sil, 0.040, 0.006, lack)
    for s in (-1, 1):
        m.poly([(s * 0.0405, -0.036, 0.046), (s * 0.0405, 0.044, 0.048), (s * 0.0405, 0.026, 0.060),
                (s * 0.0405, -0.008, 0.060)], glas, (s, 0.0, 0.0))
    for y in (-0.066, 0.070):
        for s in (-1, 1):
            m.zyl((s * 0.031, y, 0.0185), (s * 0.044, y, 0.0185), 0.0125, 8, schwarz, deckel=(False, True))
            m.rf("+x" if s > 0 else "-x", s * 0.0445, (y - 0.007, y + 0.007), (0.0115, 0.0255), chrom)
    for s in (-1, 1):
        m.rf("-y", -0.1101, (s * 0.024 - 0.008, s * 0.024 + 0.008), (0.024, 0.029), chrom)


@modell("sammel_drucker")
def sammel_drucker(m):
    """Goldener 3D-Drucker (Miniatur des offenen Druckers) auf schwarzem Sockel: Rahmen, Ständer, X-Brücke mit
    Druckkopf, Druckbett mit kleinem Druckteil, Filamentrolle oben."""
    gold = M("gold", "#d4a937")
    dunkel = M("gold", "#a8822c")
    sockel = M("lack", "#1e1d1c")
    _sockel(m, 0.10, 0.10, 0.02, sockel, plakette=gold)
    z0 = 0.02
    for sx in (-1, 1):
        m.quader((sx * 0.075 - 0.005, -0.08, z0), (sx * 0.075 + 0.005, 0.08, z0 + 0.014), gold, ohne="-z")
        m.quader((sx * 0.075 - 0.005, -0.004, z0 + 0.014), (sx * 0.075 + 0.005, 0.010, 0.195), gold, ohne="-z")
    for sy in (-1, 1):
        m.quader((-0.07, sy * 0.075 - 0.005, z0), (0.07, sy * 0.075 + 0.005, z0 + 0.012), gold, ohne="-z -x +x")
    m.quader((-0.082, -0.004, 0.195), (0.082, 0.010, 0.203), gold)
    m.quader((-0.07, -0.016, 0.092), (0.07, -0.004, 0.100), gold, ohne="-x +x")
    m.quader((-0.035, -0.030, 0.082), (-0.005, -0.012, 0.112), dunkel, fase=0.002)
    m.zyl((-0.02, -0.021, 0.082), (-0.02, -0.021, 0.072), 0.003, 5, dunkel, r1=0.001)
    m.quader((-0.045, -0.050, 0.048), (0.045, 0.040, 0.054), dunkel, fase=0.002, kanten="+z")
    m.quader((-0.012, -0.017, 0.054), (0.012, 0.007, 0.068), gold, fase=0.004, kanten="+z")
    for sx in (-1, 1):
        m.quader((sx * 0.018 - 0.003, 0.0, 0.203), (sx * 0.018 + 0.003, 0.006, 0.222), gold, ohne="-z")
    m.zyl((-0.016, 0.003, 0.228), (0.016, 0.003, 0.228), 0.030, 10, dunkel, glatt=None)
