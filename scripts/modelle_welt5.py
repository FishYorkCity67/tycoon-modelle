# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 5: Casino. Spielautomat mit drei Walzen, Roulette-Tisch mit Kessel, Blackjack-, Poker- und
Würfeltisch, Video-Poker-Automat, Plinko-Wand, Glücksrad mit Scheibe, Keno-Bildschirm, Rubbellos-Automat,
Crash-Monitor, Kisten-Station mit Deckel, Chip-Kasse, Bar, Kronleuchter, roter Teppich mit Absperrung und die
Leuchtreklame CASINO für außen.

Edel und dunkel: Mahagoni, Gold, roter Samt, grüner Filz, schwarzes Leder. Alles steht mit der Spielerseite
nach −Y. Bewegliche Teile sind eigene Modelle (Art „teil“), in Ruhelage gebaut, Ursprung im Drehpunkt:
  spielautomat_walze   Walzenmitte, dreht um X (drei Kopien nebeneinander)
  roulette_kessel      Kesselmitte unten, dreht um Z
  gluecksrad_scheibe   Nabe, dreht um Y
  kisten_deckel        Scharnierachse hinten oben, dreht um X
Spieltische tragen ihre Markierungen auf dem Filz; Felder, auf die das Spiel Zahlen oder Bilder zeichnen soll
(Glücksrad, Plinko, Kasse), sind „schild“-Flächen mit UV 0–1, die Keno-Felder leuchtende Flächen mit UV 0–1.
Leuchtende Materialien tragen ihre Leuchtstärke im Blender-Namen, damit dieselbe Farbe in anderen Welten mit
anderer Stärke vorkommen darf.
"""
import math

from mathutils import Matrix

import bau
import teile
from bau import V, modell


def M(typ, farbe, emit=None):
    """Material; leuchtende Materialien tragen die Leuchtstärke im Namen (dieselbe Farbe darf in anderen
    Modellen mit anderer Stärke vorkommen)."""
    if typ == "leuchtend":
        return bau.material(typ, farbe, name="%s_e%g" % (farbe.lstrip("#"), emit), emit=emit)
    return bau.material(typ, farbe, emit=emit)


HOLZ = "#3d2619"          # dunkles Mahagoni
GOLD = "#c9a24c"
SAMT = "#7a1f26"
FILZ = "#1f5a3c"
LEDER = "#2a1b15"
ROT = "#a3242a"
SCHWARZ = "#1e1d1c"
CREME = "#ece5d3"
LICHT = "#ffd98a"


# ------------------------------------------------------------------------------
# Hilfen
# ------------------------------------------------------------------------------

def koerper(m, punkte, flaechen, mats, glatt=None):
    """Konvexer Körper aus Ecken und Flächen; jede Fläche wird vom Schwerpunkt weg gedreht."""
    c = V((0.0, 0.0, 0.0))
    for p in punkte:
        c += V(p)
    c /= len(punkte)
    neu = []
    for f in flaechen:
        a, b, d = (V(punkte[i]) for i in f[:3])
        nrm = (b - a).cross(d - a)
        mt = sum((V(punkte[i]) for i in f), V((0.0, 0.0, 0.0))) / len(f)
        neu.append(list(reversed(f)) if nrm.dot(mt - c) < 0 else list(f))
    m.netz(punkte, neu, mats, glatt=glatt)


def prisma(m, pts, z0, z1, oben, seite, unten=None):
    """Senkrechtes Prisma über einem konvexen Vieleck pts = [(x, y), …] gegen den Uhrzeigersinn.
    oben/unten = None: Deckel weglassen."""
    n = len(pts)
    punkte = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
    fl, mats = [], []
    if oben is not None:
        fl.append(list(range(n, 2 * n)))
        mats.append(oben)
    if unten is not None:
        fl.append(list(range(n - 1, -1, -1)))
        mats.append(unten)
    for i in range(n):
        j = (i + 1) % n
        fl.append([i, j, n + j, n + i])
        mats.append(seite)
    m.netz(punkte, fl, mats)


def keil(m, x0, x1, pts, mat):
    """Prisma entlang X über einem konvexen Vieleck pts = [(y, z), …] (Pulte, Schrägen)."""
    n = len(pts)
    punkte = [(x0, y, z) for y, z in pts] + [(x1, y, z) for y, z in pts]
    fl = [list(range(n)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        fl.append([i, j, n + j, n + i])
    koerper(m, punkte, fl, mat)


def bogen(cx, cy, a, b, t0, t1, n):
    """Punkte auf einer Ellipse (Halbachsen a, b) von Winkel t0 bis t1 (Bogenmaß), n Abschnitte."""
    return [(cx + a * math.cos(t0 + (t1 - t0) * i / n), cy + b * math.sin(t0 + (t1 - t0) * i / n))
            for i in range(n + 1)]


def ring_flach(m, cx, cy, z, r0, r1, seg, mat):
    """Flacher Kreisring auf Höhe z (von oben sichtbar)."""
    pts, fl = [], []
    for k in range(seg):
        w = 2 * math.pi * k / seg
        pts += [(cx + r0 * math.cos(w), cy + r0 * math.sin(w), z), (cx + r1 * math.cos(w), cy + r1 * math.sin(w), z)]
    for k in range(seg):
        j = (k + 1) % seg
        fl.append([2 * k, 2 * k + 1, 2 * j + 1, 2 * j])
    m.netz(pts, fl, mat)


def rahmen_rf(m, seite, wert, a, b, d, mat):
    """Rechteckiger Rahmen aus vier Streifen (Breite d) auf einer achsparallelen Ebene, wie rf."""
    (a0, a1), (b0, b1) = a, b
    m.rf(seite, wert, (a0, a1), (b0, b0 + d), mat)
    m.rf(seite, wert, (a0, a1), (b1 - d, b1), mat)
    m.rf(seite, wert, (a0, a0 + d), (b0 + d, b1 - d), mat)
    m.rf(seite, wert, (a1 - d, a1), (b0 + d, b1 - d), mat)


def stapel(m, x, y, z, n, mat, r=0.02):
    """Chipstapel aus n Chips (je 3,4 mm)."""
    m.zyl((x, y, z), (x, y, z + 0.0034 * n), r, 6, mat, glatt=None)


def polster(b=0.06, h=0.06):
    """Querschnitt eines gepolsterten Tischrands (innen +x, oben +y); die Unterkante ist die letzte Kante
    und fällt mit offen=True weg."""
    return [(b, 0.0), (b, h * 0.5), (b * 0.5, h), (-b * 0.5, h), (-b, h * 0.5), (-b, 0.0)]


def karte(m, x, y, z, mat, quer=False):
    """Spielkarte flach auf dem Tisch."""
    w, h = (0.044, 0.032) if quer else (0.032, 0.044)
    m.rf("+z", z, (x - w, x + w), (y - h, y + h), mat)


# ------------------------------------------------------------------------------
# Spielautomat und Walze
# ------------------------------------------------------------------------------

WALZE_R, WALZE_B = 0.095, 0.125
WALZE_X = (-0.14, 0.0, 0.14)
WALZE_Y, WALZE_Z = -0.13, 1.16


@modell("spielautomat")
def spielautomat(m):
    """Einarmiger Bandit: Sockel, Unterteil mit leuchtender Bauchscheibe und Münzschale, schräges Tastenpult,
    offenes Walzenfenster mit Goldrahmen (dahinter docken drei Walzen an, kein Glas davor), Aufsatz mit
    Leuchtschild und Statuslicht, Hebel rechts."""
    lack = M("lack", "#6e1b24")
    gold = M("gold", GOLD)
    dunkel = M("plastik", "#1b1a19")
    licht = M("leuchtend", LICHT, emit=1.4)
    chrom = M("chrom", "#d5d8da")
    w, yv, yh = 0.31, -0.28, 0.30
    fx0, fx1, fz0, fz1 = -0.215, 0.215, 1.06, 1.26       # Walzenfenster
    yr = -0.03                                           # Rückwand hinter den Walzen
    # Sockel und Unterteil
    m.quader((-w + 0.02, yv + 0.02, 0.0), (w - 0.02, yh - 0.02, 0.10), dunkel, ohne="-z")
    m.quader((-w, yv, 0.10), (w, yh, 0.86), lack, fase=0.012, kanten="z", ohne="-z +z")
    # Fensterteil: Rückblock, Pfosten, Brüstung, Sturz; Laibungen und Rückwand dunkel
    m.quader((-w, yr, 0.86), (w, yh, 1.36), lack, fase=0.012, kanten="+y&-x +y&+x", ohne="-z +z")
    for xa, xb in ((-w, fx0), (fx1, w)):
        m.quader((xa, yv, 0.86), (xb, yr, 1.36), lack, ohne="-z +z +y")
    m.quader((fx0, yv, 0.86), (fx1, yr, fz0), lack, ohne="-x +x -z +y")
    m.quader((fx0, yv, fz1), (fx1, yr, 1.36), lack, ohne="-x +x +z +y")
    m.rf("+z", fz0 + 0.002, (fx0, fx1), (yv + 0.01, yr), dunkel)
    m.rf("-z", fz1 - 0.002, (fx0, fx1), (yv + 0.01, yr), dunkel)
    m.rf("+x", fx0 + 0.002, (yv + 0.01, yr), (fz0, fz1), dunkel)
    m.rf("-x", fx1 - 0.002, (yv + 0.01, yr), (fz0, fz1), dunkel)
    m.rf("-y", yr - 0.002, (fx0, fx1), (fz0, fz1), dunkel)
    for s in (-1.0, 1.0):       # Gewinnlinie: kleine Pfeile links und rechts im Fenster (kein Glas davor)
        xa = s * fx1
        m.poly([(xa, yv - 0.001, WALZE_Z - 0.014), (xa - s * 0.018, yv - 0.001, WALZE_Z),
                (xa, yv - 0.001, WALZE_Z + 0.014)], gold, (0.0, -1.0, 0.0))
    m.sweep([(fx0 - 0.02, yv - 0.008, fz0 - 0.02), (fx1 + 0.02, yv - 0.008, fz0 - 0.02),
             (fx1 + 0.02, yv - 0.008, fz1 + 0.02), (fx0 - 0.02, yv - 0.008, fz1 + 0.02)],
            bau.rechteck(-0.02, -0.008, 0.02, 0.008), gold, normale=(0.0, 1.0, 0.0), zu=True)
    m.rf("-y", yv - 0.002, (0.24, 0.29), (0.94, 0.99), dunkel)            # Kartenschlitz
    # Aufsatz mit Leuchtschild
    m.quader((-w, yv, 1.36), (w, yh, 1.85), lack, fase=0.02, kanten="+z", ohne="-z")
    m.quader((-w - 0.008, yv - 0.008, 1.355), (w + 0.008, yh + 0.008, 1.385), gold)
    m.zyl((0.20, 0.08, 1.85), (0.20, 0.08, 1.93), 0.035, 8, licht, deckel=(False, True), glatt=None)   # Statuslicht
    m.rf("-y", yv - 0.002, (-0.265, 0.265), (1.43, 1.79), licht)
    rahmen_rf(m, "-y", yv - 0.004, (-0.275, 0.275), (1.42, 1.80), 0.014, gold)
    teile.schrift(m, "777", (0.0, yv - 0.005, 1.61), 0.16, lack)
    # Bauchscheibe und Münzschale
    m.rf("-y", yv - 0.002, (-0.25, 0.25), (0.36, 0.76), licht)
    rahmen_rf(m, "-y", yv - 0.004, (-0.26, 0.26), (0.35, 0.77), 0.014, gold)
    teile.schrift(m, "BYTE", (0.0, yv - 0.005, 0.56), 0.11, lack)
    m.quader((-0.15, yv - 0.07, 0.16), (0.15, yv, 0.26), chrom, fase=0.01, kanten="-y&+z", ohne="+y")
    m.rf("+z", 0.2605, (-0.13, 0.13), (yv - 0.055, yv - 0.008), dunkel)
    for s in (-1.0, 1.0):
        m.rf("+x" if s > 0 else "-x", s * (w + 0.001), (yv + 0.05, yh - 0.05), (0.40, 0.42), gold)
    # Tastenpult
    keil(m, -w, w, [(yv, 0.80), (yv, 0.99), (-0.39, 0.92), (-0.39, 0.86)], lack)
    m.rf("-y", -0.392, (-w, w), (0.872, 0.908), gold)
    with m.trafo(bau.T(0.0, -0.335, 0.955) @ bau.R(math.degrees(math.atan2(0.07, 0.11)), 'X')):
        for x in (-0.22, -0.13, -0.04, 0.05):
            m.quader((x - 0.035, -0.022, 0.0), (x + 0.035, 0.022, 0.010), licht, ohne="-z")
        m.quader((0.13, -0.03, 0.0), (0.25, 0.03, 0.016), licht, ohne="-z")
    # Hebel rechts
    m.zyl((w, -0.02, 1.12), (w + 0.05, -0.02, 1.12), 0.045, 8, chrom, deckel=(False, True), glatt=None)
    m.zyl((w + 0.035, -0.02, 1.12), (w + 0.055, -0.07, 1.50), 0.011, 6, chrom, deckel=(False, False))
    m.kugel((w + 0.055, -0.07, 1.535), 0.035, 8, 4, lack)
    for i, x in enumerate(WALZE_X):
        m.punkt("spielautomat_walze" + ("" if i == 0 else "_%d" % (i + 1)), (x, WALZE_Y, WALZE_Z))


SYMBOLE = ("7", "kirsche", "bar", "glocke", "zitrone", "kirsche", "gold7", "bar", "kirsche", "glocke", "zitrone",
           "bar")


@modell("spielautomat_walze")
def spielautomat_walze(m):
    """Walze mit zwölf Feldern (je 30°), Symbole aus Farbflächen: 7, Kirsche, BAR, Glocke, Zitrone, goldene 7.
    In Ruhelage zeigt die rote 7 nach vorne (−Y)."""
    trommel = M("plastik", "#efe8d8")
    chrom = M("chrom", "#d5d8da")
    rot = M("lack", ROT)
    gold = M("gold", GOLD)
    schwarz = M("lack", SCHWARZ)
    gruen = M("lack", "#3f7a4d")
    r, hb, n = WALZE_R, WALZE_B / 2, 12

    def p(x, phi):
        return (x, -r * math.cos(phi), r * math.sin(phi))
    kanten = [math.radians(30.0 * k - 15.0) for k in range(n)]
    punkte = [p(-hb, w) for w in kanten] + [p(hb, w) for w in kanten]
    fl = [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)] + [list(range(n)), list(range(n, 2 * n))]
    koerper(m, punkte, fl, [trommel] * n + [chrom, chrom])
    ra = r * math.cos(math.radians(15.0)) + 0.0012
    for k, sym in enumerate(SYMBOLE):
        phi = math.radians(30.0 * k)
        c, s = math.cos(phi), math.sin(phi)
        Mx = Matrix(((1.0, 0.0, 0.0, 0.0), (0.0, c, s, -ra * c), (0.0, -s, c, ra * s), (0.0, 0.0, 0.0, 1.0)))
        with m.trafo(Mx):           # lokal: x entlang der Achse, z entlang des Umfangs, −y nach außen
            if sym in ("7", "gold7"):
                teile.schrift(m, "7", (0.0, 0.0, 0.0), 0.034, rot if sym == "7" else gold)
            elif sym == "kirsche":
                for cx, cz in ((-0.011, -0.008), (0.010, -0.011)):
                    m.rf("-y", 0.0, (cx - 0.007, cx + 0.007), (cz - 0.007, cz + 0.007), rot)
                for cx, cz in ((-0.011, -0.001), (0.010, -0.004)):
                    m.poly([(cx - 0.0015, 0.0, cz), (cx + 0.0015, 0.0, cz), (0.0015, 0.0, 0.015),
                            (-0.0015, 0.0, 0.015)], gruen, (0.0, -1.0, 0.0))
            elif sym == "bar":
                m.rf("-y", 0.0, (-0.034, 0.034), (-0.012, 0.012), schwarz)
                teile.schrift(m, "BAR", (0.0, -0.0008, 0.0), 0.014, trommel)
            elif sym == "glocke":
                m.poly([(-0.016, 0.0, -0.012), (0.016, 0.0, -0.012), (0.011, 0.0, 0.006), (0.005, 0.0, 0.013),
                        (-0.005, 0.0, 0.013), (-0.011, 0.0, 0.006)], gold, (0.0, -1.0, 0.0))
            else:
                m.poly([(0.019 * math.cos(a), 0.0, 0.011 * math.sin(a)) for a in
                        (math.radians(30 + 60 * i) for i in range(6))], gold, (0.0, -1.0, 0.0))
    m.drehpunkt((0.0, 0.0, 0.0))


# ------------------------------------------------------------------------------
# Roulette
# ------------------------------------------------------------------------------

RT_KESSEL = (-0.80, 0.0)        # Mitte der Kesselmulde
RT_KZ = 0.89                    # Boden der Mulde = Unterkante des Kessels
RT_Z = 0.84                     # Filz
ROT_ZAHLEN = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
KESSEL_FOLGE = (0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14,
                31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26)


@modell("roulette_tisch")
def roulette_tisch(m):
    """Roulette-Tisch: Sockel, Platte mit Filz, Polsterrand, links die Mulde für den Kessel, rechts das Tableau
    mit 36 Zahlenfeldern, Null, Dutzenden und einfachen Chancen; ein paar Chipstapel."""
    holz = M("holz", HOLZ)
    filz = M("stoff", FILZ)
    leder = M("stoff", LEDER)
    gold = M("gold", GOLD)
    rot = M("lack", ROT)
    schwarz = M("lack", SCHWARZ)
    kx, ky = RT_KESSEL
    z = RT_Z
    # Unterbau
    m.quader((-1.10, -0.42, 0.0), (1.10, 0.42, 0.06), holz, fase=0.01, kanten="+z", ohne="-z")
    m.quader((-1.04, -0.36, 0.06), (1.04, 0.36, 0.70), holz, fase=0.02, kanten="z", ohne="-z +z")
    for y in (-0.361, 0.361):
        m.rf("-y" if y < 0 else "+y", y, (-0.98, 0.98), (0.60, 0.62), gold)
        m.rf("-y" if y < 0 else "+y", y, (-0.98, 0.98), (0.12, 0.14), gold)
    prisma(m, bau.rund_rechteck(-1.30, -0.70, 1.30, 0.70, 0.30, 3), 0.70, z, holz, holz, holz)
    m.rf("+z", z + 0.002, (-0.30, 1.16), (-0.57, 0.57), filz)
    # Polsterrand um das Tableau
    pfad = [(-0.32, -0.63)] + bogen(1.00, -0.40, 0.23, 0.23, -math.pi / 2, 0.0, 3) \
        + bogen(1.00, 0.40, 0.23, 0.23, 0.0, math.pi / 2, 3) + [(-0.32, 0.63)]
    m.sweep([(x, y, z + 0.002) for x, y in pfad], polster(), leder, normale=(0.0, 0.0, 1.0), offen=True)
    # Kesselmulde
    m.dreh([(0.50, 0.70), (0.50, 0.93), (0.48, 0.95), (0.42, 0.95), (0.37, RT_KZ), (0.0, RT_KZ)], 20, holz,
           mats=[holz, gold, holz, holz, holz], M=bau.T(kx, ky, 0.0))
    m.punkt("roulette_kessel", (kx, ky, RT_KZ))
    # Tableau: 12 × 3 Zahlenfelder, Null, Dutzende, einfache Chancen
    zt = z + 0.004
    x0, dx, y0, dy = -0.13, 0.10, -0.06, 0.13
    for n in range(1, 37):
        c, r = (n - 1) // 3, (n - 1) % 3
        xa, ya = x0 + c * dx, y0 + r * dy
        m.rf("+z", zt, (xa + 0.008, xa + dx - 0.008), (ya + 0.010, ya + dy - 0.010), rot if n in ROT_ZAHLEN else schwarz)
    lw = 0.006
    for y in (-0.32, -0.19, y0, y0 + 3 * dy):
        m.rf("+z", zt, (x0, x0 + 12 * dx), (y - lw / 2, y + lw / 2), gold)
    for x in (x0, x0 + 4 * dx, x0 + 8 * dx, x0 + 12 * dx):
        m.rf("+z", zt, (x - lw / 2, x + lw / 2), (-0.32, -0.06), gold)
    for k in (1, 2, 4, 5):
        x = x0 + k * 0.2
        m.rf("+z", zt, (x - lw / 2, x + lw / 2), (-0.32, -0.19), gold)
    m.rf("+z", zt, (x0 - 0.12, x0), (y0 - lw / 2, y0 + lw / 2), gold)
    m.rf("+z", zt, (x0 - 0.12, x0), (y0 + 3 * dy - lw / 2, y0 + 3 * dy + lw / 2), gold)
    m.rf("+z", zt, (x0 - 0.12 - lw, x0 - 0.12), (y0, y0 + 3 * dy), gold)
    teile.schrift(m, "0", (x0 - 0.06, y0 + 1.5 * dy, zt), 0.06, gold, ebene="xy")
    for k, text in enumerate(("1-12", "13-24", "25-36")):
        teile.schrift(m, text, (x0 + (2 + 4 * k) * dx, -0.125, zt), 0.04, gold, ebene="xy")
    for k, text in enumerate(("1-18", "EVEN", "", "", "ODD", "19-36")):
        cx = x0 + 0.1 + k * 0.2
        if text:
            teile.schrift(m, text, (cx, -0.255, zt), 0.032, gold, ebene="xy")
        else:
            mat = rot if k == 2 else schwarz
            m.poly([(cx - 0.06, -0.255, zt), (cx, -0.29, zt), (cx + 0.06, -0.255, zt), (cx, -0.22, zt)], mat,
                   (0.0, 0.0, 1.0))
    # Chipstapel
    for x, y, n, mat in ((0.22, 0.01, 5, rot), (0.52, 0.27, 3, gold), (0.79, -0.125, 6, schwarz),
                         (0.35, -0.255, 4, rot), (-0.22, 0.45, 9, gold), (-0.17, 0.45, 7, rot)):
        stapel(m, x, y, zt, n, mat)


@modell("roulette_kessel")
def roulette_kessel(m):
    """Drehender Kessel: Holzschüssel mit Goldrand, 37 Fächer (europäische Folge, die 0 grün), Konus und
    Drehkreuz aus Chrom. Ursprung unten in der Mitte; in Ruhelage liegt die 0 bei −Y."""
    holz = M("holz", HOLZ)
    gold = M("gold", GOLD)
    chrom = M("chrom", "#d5d8da")
    rot = M("lack", ROT)
    schwarz = M("lack", SCHWARZ)
    gruen = M("lack", "#2f7a4a")
    m.dreh([(0.355, 0.0), (0.355, 0.035), (0.295, 0.040)], 18, holz, mats=[holz, gold], glatt=None)
    m.dreh([(0.245, 0.030), (0.08, 0.070), (0.0, 0.070)], 18, holz, glatt=None)
    n = len(KESSEL_FOLGE)
    r0, r1 = 0.238, 0.300
    pts, fl, mats = [], [], []
    for k in range(n):
        w = math.radians(-90.0 + 360.0 * (k - 0.5) / n)
        pts += [(r0 * math.cos(w), r0 * math.sin(w), 0.028), (r1 * math.cos(w), r1 * math.sin(w), 0.036)]
    for k in range(n):
        j = (k + 1) % n
        fl.append([2 * k, 2 * k + 1, 2 * j + 1, 2 * j])
        mats.append(gruen if k == 0 else (rot if k % 2 else schwarz))
    koerper_frei = [list(f) for f in fl]
    m.netz(pts, koerper_frei, mats)
    for k in range(n):        # Stege zwischen den Fächern
        w = math.radians(-90.0 + 360.0 * (k - 0.5) / n)
        c, s = math.cos(w), math.sin(w)
        q = (-s * 0.0018, c * 0.0018)
        m.poly([(r0 * c - q[0], r0 * s - q[1], 0.0300), (r1 * c - q[0], r1 * s - q[1], 0.0380),
                (r1 * c + q[0], r1 * s + q[1], 0.0380), (r0 * c + q[0], r0 * s + q[1], 0.0300)], gold,
               (0.0, 0.0, 1.0))
    # Drehkreuz
    m.dreh([(0.07, 0.068), (0.05, 0.085), (0.018, 0.10), (0.018, 0.165), (0.03, 0.175), (0.0, 0.19)], 8, chrom)
    for a in range(4):
        w = math.radians(45.0 + 90.0 * a)
        e = (0.10 * math.cos(w), 0.10 * math.sin(w), 0.150)
        m.stab((0.0, 0.0, 0.150), e, 0.012, 0.012, chrom)
        m.quader((e[0] - 0.012, e[1] - 0.012, 0.140), (e[0] + 0.012, e[1] + 0.012, 0.162), chrom)
    m.drehpunkt((0.0, 0.0, 0.0))


# ------------------------------------------------------------------------------
# Blackjack und Poker
# ------------------------------------------------------------------------------

@modell("blackjack_tisch")
def blackjack_tisch(m):
    """Halbmondtisch: Fuß, Platte mit Filz, Polsterrand an der Spielerseite (−Y), sieben Spielfelder, Schrift,
    Chiprack und Kartenschlitten beim Croupier (+Y), Karten und Chips."""
    holz = M("holz", HOLZ)
    filz = M("stoff", FILZ)
    leder = M("stoff", LEDER)
    gold = M("gold", GOLD)
    weiss = M("plastik", CREME)
    rot = M("lack", ROT)
    z = 0.78
    rand = bogen(0.0, 0.60, 1.05, 1.20, math.pi, 2 * math.pi, 16)
    prisma(m, rand, 0.70, z, filz, holz, holz)
    m.quader((-1.05, 0.555, z), (1.05, 0.60, z + 0.02), holz, fase=0.008, kanten="+z")
    # Fuß: verkleinerte Tischform
    fuss = [(x * 0.5, 0.25 + (y - 0.25) * 0.5) for x, y in rand]
    prisma(m, fuss, 0.06, 0.70, None, holz)
    prisma(m, [(x * 0.58, 0.25 + (y - 0.25) * 0.58) for x, y in rand], 0.0, 0.06, holz, gold)
    # Polsterrand
    pfad = bogen(0.0, 0.60, 0.99, 1.14, math.pi, 2 * math.pi, 16)
    m.sweep([(x, y, z) for x, y in pfad], polster(0.06, 0.07), leder, normale=(0.0, 0.0, 1.0), offen=True)
    # Spielfelder, Schrift, Karten, Chips
    zf = z + 0.003
    plaetze = []
    for k in range(7):
        t = math.pi + math.pi * (k + 1) / 8
        cx, cy = 0.80 * math.cos(t), 0.60 + 0.92 * math.sin(t)
        plaetze.append((cx, cy))
        ring_flach(m, cx, cy, zf, 0.050, 0.058, 8, gold)
    teile.schrift(m, "PAYS 3 TO 2", (0.0, 0.10, zf), 0.045, gold, ebene="xy")
    teile.schrift(m, "INSURANCE PAYS 2 TO 1", (0.0, -0.02, zf), 0.026, gold, ebene="xy")
    karte(m, -0.04, 0.36, zf + 0.001, weiss)
    karte(m, 0.04, 0.36, zf + 0.001, rot)
    for k in (1, 3, 5):
        cx, cy = plaetze[k]
        karte(m, cx - 0.035, cy + 0.11, zf + 0.001, weiss)
        karte(m, cx + 0.035, cy + 0.11, zf + 0.001, weiss)
    for k, n, mat in ((1, 4, rot), (3, 6, weiss), (5, 3, gold), (6, 5, rot)):
        stapel(m, plaetze[k][0], plaetze[k][1], zf, n, mat)
    # Chiprack, Kartenschlitten, Ablage
    m.quader((-0.34, 0.43, z), (0.34, 0.57, z + 0.012), gold, ohne="-z")
    for k, mat in enumerate((rot, weiss, leder, gold, rot, weiss, leder, gold)):
        x = -0.28 + k * 0.08
        m.quader((x - 0.034, 0.445, z + 0.012), (x + 0.034, 0.555, z + 0.034), mat, fase=0.009,
                 kanten="+z&-x +z&+x", ohne="-z")
    m.quader((0.56, 0.33, z), (0.68, 0.53, z + 0.11), leder, fase=0.012, kanten="+z")
    m.rf("-y", 0.328, (0.58, 0.66), (z + 0.035, z + 0.09), weiss)
    m.quader((-0.68, 0.38, z), (-0.56, 0.50, z + 0.07), leder, fase=0.008, kanten="+z")
    m.rf("+z", z + 0.0705, (-0.665, -0.575), (0.395, 0.485), weiss)


@modell("poker_tisch")
def poker_tisch(m):
    """Ovaler Pokertisch: zwei Säulenfüße, Holzrand mit Getränkehaltern, Filz, schwarzer Polsterrand, sieben
    Plätze mit verdeckten Karten und Chips, fünf offene Karten, Pot und Dealer-Button."""
    holz = M("holz", HOLZ)
    filz = M("stoff", FILZ)
    leder = M("stoff", "#1f1a17")
    gold = M("gold", GOLD)
    weiss = M("plastik", CREME)
    rot = M("lack", ROT)
    z = 0.74
    for x in (-0.70, 0.70):
        m.quader((x - 0.30, -0.30, 0.0), (x + 0.30, 0.30, 0.05), holz, fase=0.01, kanten="+z", ohne="-z")
        m.quader((x - 0.18, -0.18, 0.05), (x + 0.18, 0.18, 0.66), holz, fase=0.02, kanten="z", ohne="-z +z")
    prisma(m, bau.rund_rechteck(-1.30, -0.70, 1.30, 0.70, 0.69, 4), 0.66, z, holz, holz, holz)
    m.flaeche([(x, y, z + 0.002) for x, y in bau.rund_rechteck(-1.02, -0.42, 1.02, 0.42, 0.41, 4)], filz)
    pfad = bau.rund_rechteck(-1.24, -0.64, 1.24, 0.64, 0.63, 4)
    m.sweep([(x, y, z + 0.002) for x, y in pfad], polster(0.06, 0.058), leder, normale=(0.0, 0.0, 1.0), zu=True,
            offen=True)
    zf = z + 0.004
    for k in range(8):
        t = math.radians(-90.0 + 45.0 * k)
        hx, hy = 1.12 * math.cos(t), 0.50 * math.sin(t)
        m.flaeche([(hx + 0.035 * math.cos(w), hy + 0.035 * math.sin(w), z + 0.002)
                   for w in (2 * math.pi * i / 8 for i in range(8))], gold)
        if k == 4:
            continue                          # Croupier sitzt an der Seite +Y
        px, py = 0.80 * math.cos(t), 0.30 * math.sin(t)
        karte(m, px - 0.02, py, zf, rot)
        karte(m, px + 0.02, py + 0.01, zf + 0.001, rot)
        stapel(m, px + 0.09 * (1 if px <= 0 else -1), py, zf, 3 + k % 4, (rot, gold, weiss)[k % 3])
    for i in range(5):
        karte(m, -0.20 + i * 0.10, 0.0, zf, weiss)
    for x, n, mat in ((-0.05, 7, rot), (0.0, 5, gold), (0.05, 8, weiss)):
        stapel(m, x, 0.13, zf, n, mat)
    m.zyl((0.30, 0.18, zf), (0.30, 0.18, zf + 0.008), 0.03, 8, weiss, glatt=None)
    teile.schrift(m, "D", (0.30, 0.18, zf + 0.0085), 0.025, rot, ebene="xy")


# ------------------------------------------------------------------------------
# Video-Poker
# ------------------------------------------------------------------------------

@modell("videopoker")
def videopoker(m):
    """Video-Poker-Automat: Sockel, Gehäuse, Tastenpult mit HOLD-Tasten, schräger Bildschirm mit fünf Karten und
    Gewinntabelle, Aufsatz mit Leuchtschild."""
    lack = M("lack", "#262a33")
    gold = M("gold", GOLD)
    dunkel = M("plastik", "#151515")
    schirm = M("leuchtend", "#3f6fb0", emit=1.2)
    weiss = M("leuchtend", "#f2efe6", emit=1.2)
    amber = M("leuchtend", "#ffbf4d", emit=1.2)
    w = 0.30
    m.quader((-w + 0.02, -0.23, 0.0), (w - 0.02, 0.28, 0.08), dunkel, ohne="-z")
    m.quader((-w, -0.25, 0.08), (w, 0.30, 0.92), lack, fase=0.012, kanten="z", ohne="-z +z")
    keil(m, -w, w, [(-0.25, 0.92), (0.30, 0.92), (0.30, 1.45), (-0.12, 1.45)], lack)
    m.quader((-w, -0.12, 1.45), (w, 0.30, 1.55), lack, fase=0.012, kanten="+z", ohne="-z")
    m.rf("-y", -0.122, (-0.27, 0.27), (1.465, 1.535), amber)
    teile.schrift(m, "POKER", (0.0, -0.124, 1.50), 0.045, dunkel)
    for s in (-1.0, 1.0):
        m.rf("+x" if s > 0 else "-x", s * (w + 0.001), (-0.20, 0.25), (0.86, 0.88), gold)
        m.rf("+x" if s > 0 else "-x", s * (w + 0.001), (-0.20, 0.25), (0.20, 0.22), gold)
    m.rf("-y", -0.252, (-0.22, 0.22), (0.30, 0.70), dunkel)
    rahmen_rf(m, "-y", -0.254, (-0.23, 0.23), (0.29, 0.71), 0.012, gold)
    m.rf("-y", -0.256, (-0.08, 0.08), (0.58, 0.62), gold)                  # Geldschein-Einzug
    # Bildschirm auf der Schräge
    neig = math.degrees(math.atan2(0.13, 0.53))
    with m.trafo(bau.T(0.0, -0.185, 1.185) @ bau.R(-neig, 'X')):
        m.rf("-y", -0.002, (-0.28, 0.28), (-0.26, 0.26), dunkel)
        m.rf("-y", -0.004, (-0.245, 0.245), (-0.21, 0.21), schirm)
        for i in range(5):
            x = -0.18 + i * 0.09
            m.rf("-y", -0.006, (x - 0.038, x + 0.038), (-0.10, 0.03), weiss)
            m.rf("-y", -0.008, (x - 0.030, x - 0.012), (0.004, 0.022), dunkel)
            m.rf("-y", -0.008, (x - 0.012, x + 0.012), (-0.050, -0.026), dunkel)
        teile.schrift(m, "ROYAL FLUSH 800", (0.0, -0.006, 0.150), 0.024, amber)
        teile.schrift(m, "HOLD", (-0.18, -0.006, -0.145), 0.018, amber)
        teile.schrift(m, "HOLD", (0.0, -0.006, -0.145), 0.018, amber)
    # Tastenpult
    keil(m, -w, w, [(-0.25, 0.80), (-0.25, 0.93), (-0.37, 0.89), (-0.37, 0.83)], lack)
    m.rf("-y", -0.372, (-w, w), (0.845, 0.875), gold)
    with m.trafo(bau.T(0.0, -0.31, 0.91) @ bau.R(math.degrees(math.atan2(0.04, 0.12)), 'X')):
        for i in range(5):
            x = -0.22 + i * 0.085
            m.quader((x - 0.032, -0.02, 0.0), (x + 0.032, 0.02, 0.010), amber, ohne="-z")
        m.quader((0.20, -0.025, 0.0), (0.27, 0.025, 0.016), weiss, ohne="-z")


# ------------------------------------------------------------------------------
# Plinko
# ------------------------------------------------------------------------------

@modell("plinko_wand")
def plinko_wand(m):
    """Plinko-Wand: Holzsockel, blaue Spielwand mit 77 Stiften im Versatz, neun Fächer mit Wertschildern unten,
    Goldrahmen mit Glühbirnen an den Seiten, Leuchtschrift PLINKO oben, ein Puck zwischen den Stiften."""
    holz = M("holz", HOLZ)
    lack = M("lack", "#1d2c52")
    gold = M("gold", GOLD)
    chrom = M("chrom", "#d5d8da")
    licht = M("leuchtend", LICHT, emit=1.4)
    schild = M("schild", CREME)
    m.quader((-0.90, -0.25, 0.0), (0.90, 0.25, 0.30), holz, fase=0.015, kanten="+z z", ohne="-z")
    m.quader((-0.86, -0.02, 0.30), (0.86, 0.04, 2.60), lack, ohne="-z")
    for s in (-1.0, 1.0):                   # Stützen hinten
        m.stab((s * 0.60, 0.22, 0.30), (s * 0.60, 0.04, 1.30), 0.06, 0.04, holz, normale=(1.0, 0.0, 0.0))
    m.sweep([(-0.86, 0.01, 0.30), (0.86, 0.01, 0.30), (0.86, 0.01, 2.60), (-0.86, 0.01, 2.60)],
            bau.rechteck(-0.04, -0.045, 0.04, 0.045), gold, normale=(0.0, 1.0, 0.0), zu=True)
    # Kopf mit Leuchtschrift
    m.quader((-0.82, -0.05, 2.28), (0.82, -0.02, 2.31), gold, ohne="+y")
    teile.schrift(m, "PLINKO", (0.0, -0.022, 2.445), 0.20, licht)
    # Fächer
    m.quader((-0.82, -0.08, 0.30), (0.82, -0.02, 0.33), gold, ohne="+y -z")
    for k in range(10):
        x = -0.81 + k * 0.18
        m.quader((x - 0.008, -0.06, 0.33), (x + 0.008, -0.02, 0.62), gold, ohne="+y -z")
        if k < 9:
            m.rf("-y", -0.021, (x + 0.025, x + 0.155), (0.36, 0.46), schild)
    # Stifte
    for i in range(9):
        z = 0.78 + i * 0.165
        xs = [-0.72 + k * 0.18 for k in range(9)] if i % 2 == 0 else [-0.81 + k * 0.18 for k in range(1, 9)]
        for x in xs:
            m.zyl((x, -0.02, z), (x, -0.055, z), 0.012, 4, chrom, deckel=(False, True), glatt=None)
    m.zyl((0.0, -0.045, 1.5225), (0.0, -0.02, 1.5225), 0.045, 8, gold, deckel=(True, False), glatt=None)
    # Glühbirnen auf dem Rahmen
    for s in (-1.0, 1.0):
        for i in range(10):
            z = 0.45 + i * 0.22
            m.quader((s * 0.86 - 0.02, -0.055, z - 0.02), (s * 0.86 + 0.02, -0.035, z + 0.02), licht, ohne="+y")


# ------------------------------------------------------------------------------
# Glücksrad
# ------------------------------------------------------------------------------

GR_NABE = (0.0, -0.05, 1.70)
GR_R = 1.02
GR_D = 0.025


@modell("gluecksrad")
def gluecksrad(m):
    """Gestell des Glücksrads: Podest mit Samtblende, zwei Beine, Lichterkranz mit 24 Birnen hinter der Scheibe,
    Achse, goldener Zeiger oben. Die Scheibe dockt in der Nabe an."""
    lack = M("lack", "#2a1d2e")
    gold = M("gold", GOLD)
    holz = M("holz", HOLZ)
    licht = M("leuchtend", LICHT, emit=1.4)
    samt = M("stoff", SAMT)
    chrom = M("chrom", "#d5d8da")
    cx, cy, cz = GR_NABE
    m.quader((-1.20, -0.40, 0.0), (1.20, 0.40, 0.20), holz, fase=0.015, kanten="+z", ohne="-z")
    m.rf("-y", -0.401, (-1.14, 1.14), (0.04, 0.16), samt)
    rahmen_rf(m, "-y", -0.402, (-1.15, 1.15), (0.03, 0.17), 0.012, gold)
    for s in (-1.0, 1.0):
        m.stab((s * 0.80, 0.16, 0.20), (s * 0.12, 0.16, 1.64), 0.09, 0.07, lack, normale=(0.0, 1.0, 0.0))
    m.quader((-0.16, 0.10, 1.60), (0.16, 0.22, 1.80), lack, fase=0.015)
    m.zyl((cx, 0.10, cz), (cx, cy + GR_D, cz), 0.05, 8, chrom, deckel=(False, False))
    # Kranz hinter der Scheibe (Vorderseite bei y = 0)
    m.dreh([(1.04, 0.05), (1.20, 0.05), (1.20, 0.13), (1.04, 0.13)], 24, lack, mats=[lack, gold, lack],
           M=bau.T(cx, cy, cz) @ bau.R(-90.0, 'X'))
    for k in range(4):
        w = math.radians(45.0 + 90.0 * k)
        m.stab((cx, 0.06, cz), (cx + 1.05 * math.cos(w), 0.06, cz + 1.05 * math.sin(w)), 0.06, 0.04, lack,
               normale=(0.0, 1.0, 0.0))
    for k in range(24):
        w = math.radians(7.5 + 15.0 * k)
        x, z = cx + 1.12 * math.cos(w), cz + 1.12 * math.sin(w)
        m.quader((x - 0.025, -0.025, z - 0.025), (x + 0.025, 0.0, z + 0.025), licht, ohne="+y")
    # Zeiger oben
    m.quader((-0.07, -0.13, 2.84), (0.07, 0.10, 2.98), gold, fase=0.015, kanten="+z")
    bau.platte3d(m, [(-0.055, -0.10, 2.86), (0.055, -0.10, 2.86), (0.0, -0.10, 2.68)], 0.012, gold,
                 oben=(0.0, -1.0, 0.0))
    m.punkt("gluecksrad_scheibe", GR_NABE)


@modell("gluecksrad_scheibe")
def gluecksrad_scheibe(m):
    """Scheibe mit 24 Feldern zu je 15° (rot, creme, blau; zwei goldene Jackpot-Felder), Goldstegen, Stiften am
    Rand, Wertschildern (schild, UV 0–1) und goldener Nabe. In Ruhelage steht ein Jackpot-Feld oben unter dem
    Zeiger."""
    rot = M("lack", ROT)
    creme = M("lack", "#e8dfca")
    blau = M("lack", "#2c4f86")
    gold = M("gold", GOLD)
    chrom = M("chrom", "#d5d8da")
    schild = M("schild", "#f3eee2")
    cx, cy, cz = GR_NABE
    R, rh, d, n = GR_R, 0.17, GR_D, 24
    yv = cy - d

    def pt(r, w, y=yv):
        return (cx + r * math.cos(w), y, cz + r * math.sin(w))
    for k in range(n):
        w0, w1 = math.radians(82.5 + 15.0 * k), math.radians(97.5 + 15.0 * k)
        mat = gold if k in (0, 12) else (rot, creme, blau, creme)[k % 4]
        m.poly([pt(rh, w0), pt(R, w0), pt(R, w1), pt(rh, w1)], mat, (0.0, -1.0, 0.0))
        q = 0.006
        e = (-math.sin(w0) * q, math.cos(w0) * q)
        a, b = pt(rh, w0, yv - 0.0015), pt(R, w0, yv - 0.0015)
        m.poly([(a[0] - e[0], a[1], a[2] - e[1]), (b[0] - e[0], b[1], b[2] - e[1]), (b[0] + e[0], b[1], b[2] + e[1]),
                (a[0] + e[0], a[1], a[2] + e[1])], gold, (0.0, -1.0, 0.0))
        p = pt(0.97, w0)
        m.zyl(p, (p[0], yv - 0.06, p[2]), 0.012, 4, chrom, deckel=(False, True), glatt=None)
        c = pt(0.78, (w0 + w1) / 2, yv - 0.003)
        m.rf("-y", c[1], (c[0] - 0.06, c[0] + 0.06), (c[2] - 0.06, c[2] + 0.06), schild)
    m.poly([pt(R, math.radians(7.5 + 15.0 * k), cy + d) for k in range(n)], blau, (0.0, 1.0, 0.0))
    m.dreh([(R, -d), (R, d)], n, gold, M=bau.T(cx, cy, cz) @ bau.R(-90.0, 'X'), glatt=None)
    m.dreh([(rh + 0.01, 0.0), (0.14, 0.04), (0.06, 0.07), (0.0, 0.08)], 12, gold,
           M=bau.T(cx, yv, cz) @ bau.R(90.0, 'X'))
    m.drehpunkt(GR_NABE)


# ------------------------------------------------------------------------------
# Würfeltisch
# ------------------------------------------------------------------------------

@modell("wuerfeltisch")
def wuerfeltisch(m):
    """Craps-Wanne: Holzwand mit Goldband und Polsterrand, Filzboden auf 0,78 m mit beidseitigem Tableau (PASS
    LINE, FIELD, Zahlenfelder 4–10), SEVEN in der Mitte, zwei Würfel und Chips."""
    holz = M("holz", HOLZ)
    leder = M("stoff", LEDER)
    gold = M("gold", GOLD)
    filz = M("stoff", FILZ)
    linie = M("stoff", "#e6dcc3")
    rot = M("lack", ROT)
    zb = 0.78
    pfad = bau.rund_rechteck(-1.60, -0.80, 1.60, 0.80, 0.45, 3)
    prof = [(0.08, 0.0), (0.08, 0.30), (0.0, 0.42), (0.0, 0.83), (0.0, 0.86), (0.03, 0.95), (0.12, 0.95),
            (0.16, 0.88), (0.16, zb)]
    m.sweep([(x, y, 0.0) for x, y in pfad], prof, holz, normale=(0.0, 0.0, 1.0), zu=True, offen=True,
            mats=[holz, holz, holz, gold, leder, leder, leder, leder, holz])
    m.flaeche([(x, y, zb) for x, y in bau.rund_rechteck(-1.44, -0.64, 1.44, 0.64, 0.29, 3)], filz)
    zl = zb + 0.002
    lw = 0.012
    wz = 1.10 / 6

    def hlinie(x0, x1, y):
        m.rf("+z", zl, (min(x0, x1), max(x0, x1)), (y - lw / 2, y + lw / 2), linie)

    def vlinie(x, y0, y1):
        m.rf("+z", zl, (x - lw / 2, x + lw / 2), (y0, y1), linie)
    for sx in (-1.0, 1.0):
        xa, xb = sx * 0.22, sx * 1.32
        for y in (-0.56, -0.44, -0.36, -0.20, 0.12, 0.40):
            hlinie(xa, xb, y)
        vlinie(xa, -0.56, 0.40)
        vlinie(xb, -0.56, 0.40)
        x0 = min(xa, xb)
        for k in range(1, 6):
            vlinie(x0 + k * wz, 0.12, 0.40)
        for k, zahl in enumerate(("4", "5", "6", "8", "9", "10")):
            teile.schrift(m, zahl, (x0 + (k + 0.5) * wz, 0.26, zl), 0.10, linie, ebene="xy")
        xm = (xa + xb) / 2
        teile.schrift(m, "PASS LINE", (xm, -0.50, zl), 0.06, linie, ebene="xy")
        teile.schrift(m, "FIELD", (xm, -0.28, zl), 0.07, linie, ebene="xy")
    for y in (-0.40, 0.30):
        hlinie(-0.18, 0.18, y)
    vlinie(-0.18, -0.40, 0.30)
    vlinie(0.18, -0.40, 0.30)
    teile.schrift(m, "SEVEN", (0.0, -0.30, zl), 0.05, rot, ebene="xy")
    # Würfel und Chips
    for x, y, wk, augen in ((-0.05, 0.02, 25.0, 5), (0.06, -0.06, -14.0, 2)):
        with m.trafo(bau.T(x, y, zb) @ bau.R(wk, 'Z')):
            m.quader((-0.02, -0.02, 0.0), (0.02, 0.02, 0.04), rot, fase=0.005)
            pos = [(-0.009, -0.009), (0.009, 0.009), (-0.009, 0.009), (0.009, -0.009), (0.0, 0.0)][:augen]
            for px, py in pos:
                m.rf("+z", 0.0405, (px - 0.0025, px + 0.0025), (py - 0.0025, py + 0.0025), linie)
    for x, y, n, mat in ((0.60, -0.50, 4, rot), (-0.75, -0.28, 6, gold), (0.95, 0.26, 3, rot), (-0.40, 0.26, 5, gold)):
        stapel(m, x, y, zl, n, mat)


# ------------------------------------------------------------------------------
# Bildschirme und Automaten
# ------------------------------------------------------------------------------

KENO_GEZOGEN = {3, 7, 12, 18, 21, 26, 30, 34, 39, 41, 47, 52, 55, 58, 63, 66, 70, 74, 77, 80}


@modell("keno_bildschirm")
def keno_bildschirm(m):
    """Keno-Anzeige auf zwei Standfüßen: Bildschirm mit 80 Zahlenfeldern (8 × 10, jedes Feld eine eigene
    leuchtende Fläche mit UV 0–1 für die Zahl), 20 gezogene Felder leuchten gold, Leuchtschrift KENO."""
    lack = M("lack", "#1b1c20")
    metall = M("metall", "#55585c")
    gold = M("gold", GOLD)
    grund = M("leuchtend", "#1f3c73", emit=1.2)
    feld = M("leuchtend", "#d6e2f0", emit=1.2)
    treffer = M("leuchtend", "#ffc94a", emit=1.2)
    for s in (-1.0, 1.0):
        x = s * 0.55
        m.quader((x - 0.08, -0.20, 0.0), (x + 0.08, 0.20, 0.04), metall, fase=0.008, kanten="+z", ohne="-z")
        m.quader((x - 0.04, -0.03, 0.04), (x + 0.04, 0.03, 1.32), metall, ohne="-z")
    m.quader((-0.90, -0.06, 1.30), (0.90, 0.06, 2.40), lack, fase=0.015, kanten="y")
    m.rf("-y", -0.062, (-0.85, 0.85), (1.35, 2.24), grund)
    rahmen_rf(m, "-y", -0.063, (-0.87, 0.87), (1.33, 2.26), 0.012, gold)
    for r in range(8):
        for c in range(10):
            n = r * 10 + c + 1
            x0, z1 = -0.80 + c * 0.16, 2.20 - r * 0.105
            m.rf("-y", -0.064, (x0, x0 + 0.14), (z1 - 0.085, z1), treffer if n in KENO_GEZOGEN else feld)
    teile.schrift(m, "KENO", (0.0, -0.063, 2.325), 0.09, treffer)


@modell("rubbellos_automat")
def rubbellos_automat(m):
    """Rubbellos-Automat: sechs Lose im Schaufenster (schild mit goldenem Rubbelfeld), Touchscreen, Ablage zum
    Rubbeln, Losausgabe und Geldschein-Einzug, Leuchtschild RUBBELLOS."""
    lack = M("lack", "#1f4b5a")
    chrom = M("chrom", "#d5d8da")
    licht = M("leuchtend", "#bfe3ff", emit=1.2)
    schild = M("schild", "#efe6cf")
    gold = M("gold", GOLD)
    dunkel = M("plastik", "#151515")
    w = 0.30
    m.quader((-w + 0.02, -0.21, 0.0), (w - 0.02, 0.26, 0.06), chrom, ohne="-z")
    m.quader((-w, -0.23, 0.06), (w, 0.28, 1.55), lack, fase=0.015, kanten="z", ohne="-z +z")
    for s in (-1.0, 1.0):
        xa, xb = sorted((s * (w - 0.01), s * (w + 0.022)))
        m.quader((xa, -0.245, 0.06), (xb, -0.20, 1.55), chrom, fase=0.006, kanten="z")
    # Schaufenster mit Losen
    m.rf("-y", -0.232, (-0.265, 0.265), (0.975, 1.485), dunkel)
    for r in range(2):
        for c in range(3):
            x0, z0 = -0.25 + c * 0.17, 1.00 + r * 0.24
            m.rf("-y", -0.234, (x0, x0 + 0.15), (z0, z0 + 0.22), schild)
            m.rf("-y", -0.236, (x0 + 0.02, x0 + 0.13), (z0 + 0.03, z0 + 0.10), gold)
    rahmen_rf(m, "-y", -0.238, (-0.275, 0.275), (0.965, 1.495), 0.014, chrom)
    # Touchscreen, Ablage, Ausgabe, Einzug
    m.rf("-y", -0.232, (-0.20, 0.20), (0.72, 0.90), licht)
    rahmen_rf(m, "-y", -0.234, (-0.21, 0.21), (0.71, 0.91), 0.012, chrom)
    m.quader((-w, -0.30, 0.66), (w, -0.23, 0.68), chrom, fase=0.006, kanten="-y")
    m.quader((-0.12, -0.27, 0.50), (0.12, -0.23, 0.58), chrom, fase=0.008, kanten="-y")
    m.rf("-y", -0.271, (-0.09, 0.09), (0.53, 0.55), dunkel)
    m.quader((0.15, -0.25, 0.50), (0.25, -0.23, 0.58), chrom, ohne="+y")
    m.rf("-y", -0.251, (0.17, 0.23), (0.535, 0.545), dunkel)
    # Kopf mit Leuchtschild
    m.quader((-w, -0.25, 1.55), (w, 0.28, 1.75), lack, fase=0.015, kanten="+z", ohne="-z")
    m.rf("-y", -0.252, (-0.28, 0.28), (1.58, 1.72), licht)
    teile.schrift(m, "RUBBELLOS", (0.0, -0.254, 1.65), 0.06, dunkel)


@modell("crash_monitor")
def crash_monitor(m):
    """Crash-Spiel: großer Monitor auf Säule und Fußplatte; auf dem Bildschirm steigt eine grüne Kurve, an der
    Spitze eine Rakete, oben links der Multiplikator 2.47X, darüber die Leuchtschrift CRASH."""
    lack = M("lack", "#17181b")
    metall = M("metall", "#55585c")
    gold = M("gold", GOLD)
    grund = M("leuchtend", "#14202e", emit=1.2)
    kurve = M("leuchtend", "#5be38a", emit=1.2)
    weiss = M("leuchtend", "#f4f6f8", emit=1.2)
    m.quader((-0.50, -0.25, 0.0), (0.50, 0.25, 0.04), metall, fase=0.01, kanten="+z", ohne="-z")
    m.quader((-0.09, -0.06, 0.04), (0.09, 0.06, 1.28), metall, fase=0.01, kanten="z", ohne="-z")
    m.quader((-0.90, -0.07, 1.25), (0.90, 0.05, 2.30), lack, fase=0.015, kanten="y")
    ys = -0.072
    m.rf("-y", ys, (-0.85, 0.85), (1.30, 2.15), grund)
    rahmen_rf(m, "-y", ys - 0.001, (-0.87, 0.87), (1.28, 2.17), 0.012, gold)
    teile.schrift(m, "CRASH", (0.0, ys - 0.001, 2.235), 0.08, weiss)
    m.rf("-y", ys - 0.002, (-0.785, -0.775), (1.38, 2.08), weiss)
    m.rf("-y", ys - 0.002, (-0.785, 0.78), (1.375, 1.385), weiss)
    for z in (1.60, 1.84):                    # Hilfslinien
        m.rf("-y", ys - 0.002, (-0.775, -0.745), (z - 0.004, z + 0.004), weiss)
    pts = []
    for i in range(13):
        t = i / 12
        pts.append((-0.77 + 1.22 * t, 1.39 + 0.60 * (math.exp(2.4 * t) - 1.0) / (math.exp(2.4) - 1.0)))
    yk = ys - 0.003
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        d = math.hypot(xb - xa, zb - za)
        qx, qz = -(zb - za) / d * 0.012, (xb - xa) / d * 0.012
        m.poly([(xa - qx, yk, za - qz), (xb - qx, yk, zb - qz), (xb + qx, yk, zb + qz), (xa + qx, yk, za + qz)], kurve,
               (0.0, -1.0, 0.0))
    (xa, za), (xb, zb) = pts[-2], pts[-1]
    a = math.degrees(math.atan2(zb - za, xb - xa))
    with m.trafo(bau.T(xb, yk - 0.001, zb) @ bau.R(-a, 'Y')):
        m.poly([(-0.02, 0.0, -0.022), (0.07, 0.0, -0.022), (0.11, 0.0, 0.0), (0.07, 0.0, 0.022), (-0.02, 0.0, 0.022)],
               weiss, (0.0, -1.0, 0.0))
        for s in (-1.0, 1.0):
            m.poly([(-0.02, 0.0, s * 0.022), (0.03, 0.0, s * 0.022), (-0.03, 0.0, s * 0.05)], weiss, (0.0, -1.0, 0.0))
        m.poly([(-0.02, -0.001, -0.014), (-0.02, -0.001, 0.014), (-0.075, -0.001, 0.0)], kurve, (0.0, -1.0, 0.0))
    teile.schrift(m, "2.47X", (-0.35, ys - 0.002, 1.95), 0.16, weiss)


# ------------------------------------------------------------------------------
# Kisten-Station
# ------------------------------------------------------------------------------

KD_ACHSE = (0.0, 0.23, 1.12)          # Scharnier der Kiste: hinten oben
KISTE_HOLZ = "#6b4527"


@modell("kisten_station")
def kisten_station(m):
    """Achteckiger Sockel mit Lichtband am Boden, Goldkranz und Samtauflage, darauf eine Schatzkiste mit
    Goldbeschlägen; innen leuchtet der Schatz (Goldbarren, Münzen). Der Deckel dockt hinten oben an."""
    lack = M("lack", "#2b1d38")
    gold = M("gold", GOLD)
    holz = M("holz", KISTE_HOLZ)
    samt = M("stoff", SAMT)
    licht = M("leuchtend", "#ffcf6a", emit=1.4)
    c = math.cos(math.pi / 8)
    prisma(m, bau.kreis(0.60 / c, 8), 0.0, 0.08, lack, lack)
    prisma(m, bau.kreis(0.55 / c, 8), 0.08, 0.12, None, licht)
    prisma(m, bau.kreis(0.53 / c, 8), 0.12, 0.74, None, lack)
    prisma(m, bau.kreis(0.56 / c, 8), 0.74, 0.79, gold, gold, gold)
    prisma(m, bau.kreis(0.52 / c, 8), 0.79, 0.82, samt, samt)
    for k in range(8):                       # goldene Lisenen auf den Sockelflächen
        w = 2 * math.pi * k / 8
        nx, ny = math.cos(w), math.sin(w)
        tx, ty = -ny, nx
        r = 0.531
        m.poly([(r * nx - 0.02 * tx, r * ny - 0.02 * ty, 0.16), (r * nx + 0.02 * tx, r * ny + 0.02 * ty, 0.16),
                (r * nx + 0.02 * tx, r * ny + 0.02 * ty, 0.70), (r * nx - 0.02 * tx, r * ny - 0.02 * ty, 0.70)], gold,
               (nx, ny, 0.0))
    # Truhe
    bx, by, z0, z1, t = 0.35, 0.23, 0.82, 1.12, 0.03
    m.quader((-bx, -by, z0), (bx, by, z1), holz, ohne="+z -z")
    m.rf("+x", -bx + t, (-by + t, by - t), (z1 - 0.06, z1), holz)
    m.rf("-x", bx - t, (-by + t, by - t), (z1 - 0.06, z1), holz)
    m.rf("+y", -by + t, (-bx + t, bx - t), (z1 - 0.06, z1), holz)
    m.rf("-y", by - t, (-bx + t, bx - t), (z1 - 0.06, z1), holz)
    m.rf("+z", z1, (-bx, bx), (-by, -by + t), holz)
    m.rf("+z", z1, (-bx, bx), (by - t, by), holz)
    m.rf("+z", z1, (-bx, -bx + t), (-by + t, by - t), holz)
    m.rf("+z", z1, (bx - t, bx), (-by + t, by - t), holz)
    m.rf("+z", z1 - 0.06, (-bx + t, bx - t), (-by + t, by - t), licht)
    for x, y in ((-0.16, -0.06), (0.02, 0.05), (0.17, -0.07)):
        m.quader((x - 0.06, y - 0.025, z1 - 0.06), (x + 0.06, y + 0.025, z1 - 0.025), gold, fase=0.008,
                 kanten="+z", ohne="-z")
    for x, y in ((-0.05, -0.10), (0.20, 0.10), (-0.22, 0.09)):
        m.zyl((x, y, z1 - 0.06), (x, y, z1 - 0.052), 0.026, 6, gold, deckel=(False, True), glatt=None)
    for x in (-0.22, 0.22):
        m.rf("-y", -by - 0.002, (x - 0.025, x + 0.025), (z0, z1), gold)
        m.rf("+y", by + 0.002, (x - 0.025, x + 0.025), (z0, z1), gold)
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            xa, xb = sorted((sx * (bx - 0.03), sx * (bx + 0.006)))
            ya, yb = sorted((sy * (by - 0.03), sy * (by + 0.006)))
            m.quader((xa, ya, z0), (xb, yb, z0 + 0.06), gold)
    m.quader((-0.045, -by - 0.015, z1 - 0.10), (0.045, -by, z1 - 0.01), gold, fase=0.006, kanten="-y")
    m.punkt("kisten_deckel", KD_ACHSE)


@modell("kisten_deckel")
def kisten_deckel(m):
    """Gewölbter Truhendeckel mit zwei Goldbändern und Überfalle; Ursprung in der Scharnierachse hinten oben."""
    holz = M("holz", KISTE_HOLZ)
    gold = M("gold", GOLD)
    bx, by, z1, n = 0.35, 0.23, KD_ACHSE[2], 8
    rand = [(-by * math.cos(math.pi * i / n), z1 + by * math.sin(math.pi * i / n)) for i in range(n + 1)]
    keil(m, -bx, bx, rand, holz)
    rb = by + 0.004
    for x in (-0.22, 0.22):
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            p = [(x - 0.025, -rb * math.cos(a0), z1 + rb * math.sin(a0)), (x + 0.025, -rb * math.cos(a0), z1 + rb * math.sin(a0)),
                 (x + 0.025, -rb * math.cos(a1), z1 + rb * math.sin(a1)), (x - 0.025, -rb * math.cos(a1), z1 + rb * math.sin(a1))]
            am = (a0 + a1) / 2
            m.poly(p, gold, (0.0, -math.cos(am), math.sin(am)))
    m.quader((-0.03, -by - 0.012, z1 - 0.045), (0.03, -by, z1 + 0.04), gold, fase=0.005, kanten="-y")
    m.drehpunkt(KD_ACHSE)


# ------------------------------------------------------------------------------
# Kasse, Bar, Kronleuchter, Teppich, Leuchtreklame
# ------------------------------------------------------------------------------

@modell("chip_kasse")
def chip_kasse(m):
    """Kassenhäuschen für Chips: Holzwände, Theke mit Füllungen und Marmorplatte, goldenes Gitter mit zwei
    Schaltern, innen Arbeitstisch mit Chipstapeln, zwei Kurstafeln (schild, UV 0–1) und Deckenlicht, oben ein
    Fries mit Leuchtschrift KASSE."""
    holz = M("holz", HOLZ)
    gold = M("gold", GOLD)
    stein = M("stein", "#ddd6c8")
    licht = M("leuchtend", LICHT, emit=1.4)
    rot = M("lack", ROT)
    schild = M("schild", "#efe8d8")
    for s in (-1.0, 1.0):
        xa, xb = sorted((s * 1.22, s * 1.30))
        m.quader((xa, -0.70, 0.0), (xb, 0.70, 2.30), holz, fase=0.012, kanten="z", ohne="-z +z")
    m.quader((-1.22, 0.62, 0.0), (1.22, 0.70, 2.30), holz, ohne="-x +x -z +z")
    m.quader((-1.22, -0.66, 0.0), (1.22, -0.40, 1.05), holz, ohne="-x +x -z +z")
    for x0, x1 in ((-1.10, -0.42), (-0.34, 0.34), (0.42, 1.10)):
        rahmen_rf(m, "-y", -0.662, (x0, x1), (0.18, 0.92), 0.014, gold)
    m.rf("-y", -0.662, (-1.22, 1.22), (0.0, 0.10), rot)
    m.quader((-1.30, -0.70, 1.05), (1.30, -0.36, 1.10), stein, fase=0.01, kanten="-y&+z -y&-z")
    # Gitter mit zwei Schaltern
    yg = -0.48
    m.quader((-1.22, yg - 0.015, 2.20), (1.22, yg + 0.015, 2.30), gold, ohne="-x +x +z")
    m.quader((-1.22, yg - 0.015, 1.44), (1.22, yg + 0.015, 1.48), gold, ohne="-x +x")
    schalter = ((-0.78, -0.32), (0.32, 0.78))
    x = -1.18
    while x < 1.20:
        frei = any(a < x < b for a, b in schalter)
        m.zyl((x, yg, 1.48 if frei else 1.10), (x, yg, 2.20), 0.008, 6, gold, deckel=(False, False), glatt=None)
        x += 0.08
    for a, b in schalter:
        m.quader((a - 0.02, -0.62, 1.10), (b + 0.02, -0.40, 1.12), stein, fase=0.006, kanten="+z")
    m.kugel((-0.92, -0.58, 1.13), 0.035, 6, 3, gold, rz=0.03)
    # Innen
    m.quader((-1.22, 0.30, 0.0), (1.22, 0.62, 0.95), holz, ohne="-x +x +y -z")
    for i in range(10):
        stapel(m, -1.0 + i * 0.22, 0.46, 0.95, 8 + (i * 3) % 7, rot if i % 2 else gold, r=0.025)
    for x0, x1 in ((-0.95, -0.15), (0.15, 0.95)):
        m.rf("-y", 0.618, (x0, x1), (1.40, 1.95), schild)
        rahmen_rf(m, "-y", 0.616, (x0 - 0.02, x1 + 0.02), (1.38, 1.97), 0.02, gold)
    m.quader((-0.50, -0.10, 2.24), (0.50, 0.10, 2.30), licht, ohne="+z")
    # Fries mit Leuchtschrift
    m.quader((-1.30, -0.70, 2.30), (1.30, 0.70, 2.60), holz, fase=0.015, kanten="+z")
    teile.schrift(m, "KASSE", (0.0, -0.702, 2.45), 0.15, licht)
    for z in (2.33, 2.565):
        m.rf("-y", -0.702, (-1.25, 1.25), (z, z + 0.012), gold)


def flasche(m, x, y, z, h, mat):
    m.zyl((x, y, z), (x, y, z + h * 0.68), 0.035, 5, mat, deckel=(False, True), glatt=None)
    m.quader((x - 0.012, y - 0.012, z + h * 0.68), (x + 0.012, y + 0.012, z + h), mat, ohne="-z")


@modell("bar")
def bar(m):
    """Casino-Bar: Theke mit Füllungen, Leuchtband und Steinplatte, Fußstange, drei Barhocker mit Samtpolster;
    dahinter Buffet mit Spiegel, drei beleuchteten Regalböden, Flaschen und Krone. Gäste sitzen auf der
    Seite −Y, der Barkeeper steht zwischen Theke und Buffet."""
    holz = M("holz", HOLZ)
    stein = M("stein", "#34302c")
    gold = M("gold", GOLD)
    samt = M("stoff", SAMT)
    glas = M("glas", "#4a5f5a")
    licht = M("leuchtend", "#ffcf8a", emit=1.2)
    # Theke
    m.quader((-1.50, -0.45, 0.0), (1.50, -0.12, 1.02), holz, fase=0.015, kanten="z", ohne="-z +z")
    for x0, x1 in ((-1.40, -0.52), (-0.44, 0.44), (0.52, 1.40)):
        rahmen_rf(m, "-y", -0.452, (x0, x1), (0.18, 0.86), 0.014, gold)
    m.rf("-y", -0.452, (-1.48, 1.48), (0.93, 0.97), licht)
    m.rf("-y", -0.452, (-1.50, 1.50), (0.0, 0.08), stein)
    m.quader((-1.56, -0.55, 1.02), (1.56, -0.08, 1.07), stein, fase=0.012, kanten="-y&+z -x&+z +x&+z")
    m.zyl((-1.45, -0.56, 0.22), (1.45, -0.56, 0.22), 0.025, 6, gold)
    for x in (-1.20, 0.0, 1.20):
        m.quader((x - 0.015, -0.56, 0.205), (x + 0.015, -0.45, 0.235), gold, ohne="+y")
    for x in (-0.60, 0.45, 0.85):
        m.zyl((x, -0.30, 1.07), (x, -0.30, 1.17), 0.035, 6, glas, deckel=(True, False), glatt=None)
    m.zyl((0.10, -0.20, 1.07), (0.10, -0.20, 1.40), 0.03, 6, gold, deckel=(False, True))
    m.stab((0.10, -0.20, 1.36), (0.10, -0.34, 1.32), 0.03, 0.03, gold, normale=(1.0, 0.0, 0.0))
    # Buffet, Spiegel, Regale, Krone
    m.quader((-1.60, 0.72, 0.0), (1.60, 1.10, 0.90), holz, fase=0.012, kanten="z", ohne="-z")
    m.quader((-1.64, 0.68, 0.90), (1.64, 1.10, 0.94), stein, fase=0.008, kanten="-y&+z")
    m.quader((-1.64, 1.06, 0.94), (1.64, 1.10, 2.30), holz, ohne="-z +z")
    m.rf("-y", 1.058, (-1.56, 1.56), (0.94, 2.28), glas)
    for s in (-1.0, 1.0):
        xa, xb = sorted((s * 1.56, s * 1.64))
        m.quader((xa, 0.82, 0.94), (xb, 1.06, 2.30), holz, ohne="+y -z +z")
    for z in (1.30, 1.70, 2.08):
        m.quader((-1.56, 0.84, z - 0.03), (1.56, 1.058, z), holz, ohne="+y -x +x")
        m.rf("-z", z - 0.031, (-1.50, 1.50), (0.95, 1.04), licht)
    m.quader((-1.70, 0.74, 2.30), (1.70, 1.10, 2.50), holz, fase=0.015, kanten="-y&+z -x&+z +x&+z")
    m.rf("-y", 0.738, (-1.66, 1.66), (2.33, 2.345), gold)
    for k, z in enumerate((0.94, 1.30, 1.70)):
        for i in range(8):
            x = -1.33 + i * 0.38 + (0.08 if k == 1 else 0.0)
            flasche(m, x, 0.96, z, 0.26 + 0.05 * ((i + k) % 3), glas)
    # Barhocker
    for x in (-1.0, 0.0, 1.0):
        y = -0.85
        m.dreh([(0.0, 0.0), (0.22, 0.0), (0.20, 0.03), (0.0, 0.04)], 8, gold, M=bau.T(x, y, 0.0))
        m.zyl((x, y, 0.04), (x, y, 0.70), 0.03, 6, gold, deckel=(False, False))
        m.dreh([(0.17, 0.30), (0.17, 0.33)], 8, gold, M=bau.T(x, y, 0.0), glatt=None)
        m.dreh([(0.0, 0.70), (0.20, 0.70), (0.21, 0.75), (0.19, 0.80), (0.0, 0.80)], 8, samt, M=bau.T(x, y, 0.0))


@modell("kronleuchter")
def kronleuchter(m):
    """Kronleuchter für eine Decke in 4,00 m Höhe: Baldachin, Stange, gedrechselter Mittelteil, acht geschwungene
    Arme unten und vier oben mit Kerzen und Flammen (leuchtend), Kristalle unter den unteren Armen."""
    gold = M("gold", GOLD)
    kerze = M("leuchtend", "#f4ecd8", emit=1.6)
    flamme = M("leuchtend", "#ffcf70", emit=1.6)
    kristall = M("glas", "#dce6ea")
    m.dreh([(0.0, 3.93), (0.11, 3.93), (0.13, 4.00), (0.0, 4.00)], 8, gold)
    m.zyl((0.0, 0.0, 3.55), (0.0, 0.0, 3.93), 0.012, 6, gold, deckel=(False, False))
    m.dreh([(0.0, 2.80), (0.04, 2.88), (0.10, 3.03), (0.14, 3.11), (0.06, 3.18), (0.04, 3.30), (0.07, 3.38),
            (0.025, 3.48), (0.025, 3.55), (0.0, 3.55)], 8, gold)

    def arm(w, pfad, rk):
        c, s = math.cos(w), math.sin(w)
        P = [(r * c, r * s, z) for r, z in pfad]
        m.rohr(P, 0.012, 4, gold, deckel=(False, True))
        zk = pfad[-1][1]
        M_ = bau.T(rk * c, rk * s, 0.0)
        m.dreh([(0.0, zk), (0.05, zk + 0.02), (0.04, zk + 0.04), (0.0, zk + 0.04)], 5, gold, M=M_, glatt=None)
        m.zyl((rk * c, rk * s, zk + 0.04), (rk * c, rk * s, zk + 0.14), 0.016, 5, kerze, deckel=(False, True),
              glatt=None)
        m.dreh([(0.010, zk + 0.145), (0.0, zk + 0.19)], 4, flamme, M=M_, glatt=None)
    for k in range(8):
        w = 2 * math.pi * k / 8
        arm(w, [(0.12, 3.10), (0.30, 2.99), (0.48, 3.00), (0.58, 3.07)], 0.58)
        m.dreh([(0.0, -0.04), (0.018, 0.0), (0.0, 0.04)], 4, kristall,
               M=bau.T(0.30 * math.cos(w), 0.30 * math.sin(w), 2.935), glatt=None)
    for k in range(4):
        arm(2 * math.pi * (k + 0.5) / 4, [(0.04, 3.38), (0.20, 3.33), (0.30, 3.40)], 0.30)


@modell("roter_teppich")
def roter_teppich(m):
    """Roter Teppich (1,2 × 6 m) mit goldenen Randstreifen, links und rechts je vier goldene Pfosten mit
    durchhängenden Samtkordeln."""
    teppich = M("stoff", "#8e1c22")
    kordel = M("stoff", "#6e141b")
    gold = M("gold", GOLD)
    m.quader((-0.60, -3.0, 0.0), (0.60, 3.0, 0.015), teppich, ohne="-z")
    for s in (-1.0, 1.0):
        m.rf("+z", 0.0155, tuple(sorted((s * 0.50, s * 0.54))), (-2.97, 2.97), gold)
    ys = (-2.85, -0.95, 0.95, 2.85)
    for s in (-1.0, 1.0):
        x = s * 0.80
        for y in ys:
            m.dreh([(0.0, 0.0), (0.15, 0.0), (0.15, 0.025), (0.03, 0.06), (0.025, 0.93), (0.045, 0.96), (0.0, 1.0)],
                   6, gold, M=bau.T(x, y, 0.0))
        for y0, y1 in zip(ys, ys[1:]):
            pts = [(x, y0 + (y1 - y0) * t, 0.92 - 0.64 * t * (1 - t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
            m.rohr(pts, 0.018, 4, kordel)


@modell("casino_schild")
def casino_schild(m):
    """Leuchtreklame CASINO zum Aufstellen auf Dach oder Vordach: dunkle Tafel mit Goldrahmen, rote
    Leuchtbuchstaben, Glühbirnen rundum, goldener Stern oben, Stahlstützen mit Füßen nach hinten."""
    lack = M("lack", "#2a1a2e")
    gold = M("gold", GOLD)
    metall = M("metall", "#55585c")
    rot = M("leuchtend", "#ff3b4e", emit=2.0)
    birne = M("leuchtend", LICHT, emit=2.0)
    z0, z1 = 0.55, 1.95
    m.quader((-2.85, -0.05, z0), (2.85, 0.10, z1), lack)
    m.sweep([(-2.85, 0.025, z0), (2.85, 0.025, z0), (2.85, 0.025, z1), (-2.85, 0.025, z1)],
            bau.rechteck(-0.06, -0.09, 0.06, 0.09), gold, normale=(0.0, 1.0, 0.0), zu=True)
    teile.schrift(m, "CASINO", (0.0, -0.05, (z0 + z1) / 2), 0.85, rot, dicke=0.05)
    yb = -0.065
    for z in (z0, z1):
        for i in range(21):
            x = -2.70 + i * 0.27
            m.quader((x - 0.03, yb - 0.025, z - 0.03), (x + 0.03, yb, z + 0.03), birne, ohne="+y")
    for s in (-1.0, 1.0):
        for i in range(5):
            z = 0.79 + i * 0.23
            m.quader((s * 2.85 - 0.03, yb - 0.025, z - 0.03), (s * 2.85 + 0.03, yb, z + 0.03), birne, ohne="+y")
    for s in (-1.0, 1.0):
        x = s * 2.0
        m.quader((x - 0.05, -0.02, 0.02), (x + 0.05, 0.08, z0 - 0.06), metall, ohne="-z")
        m.stab((x, 0.40, 0.02), (x, 0.08, z0 - 0.06), 0.05, 0.05, metall, normale=(1.0, 0.0, 0.0))
        m.quader((x - 0.10, -0.05, 0.0), (x + 0.10, 0.42, 0.02), metall, ohne="-z")
    stern = []
    for k in range(10):
        w = math.radians(90.0 + 36.0 * k)
        r = 0.10 if k % 2 == 0 else 0.042
        stern.append((r * math.cos(w), 2.085 + r * math.sin(w)))
    teile.ebene(m, stern, gold, "y", -0.051, -1)
    teile.ebene(m, stern, gold, "y", 0.101, 1)
