# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 4: Büro (Glasfassaden-Stück, Empfangstresen, Schreibtisch, Bürostuhl, Monitor, Büropflanze,
Kaffeeküche, Besprechungstisch, Chef-Schreibtisch, Aufzugtür mit zwei Schiebeflügeln).

Seiten: Wie bei Werkbank und Laptop ist die Bedienseite der Arbeitsplätze −Y: dort sitzt, wer am Schreibtisch
arbeitet, der Monitor steht hinten auf der Platte und schaut nach −Y. Beim Empfangstresen ist es wie beim
Waffelstand: Besucher kommen von −Y, die Empfangskraft sitzt auf der +Y-Seite.

Die Glasfassade ist ein Stockwerk-Stück (8 × 0,40 × 3 m) zum Stapeln und Aneinanderreihen: fünf Felder zu je
1,60 m, an den Rändern halbe Pfosten (zwei Stücke nebeneinander ergeben einen ganzen), unten ein Bodenstreifen
und oben das Deckenband; gestapelt zeigen beide zusammen die Geschossdecke. Die Scheiben haben eine Vorder- und
eine Rückseite (von innen sieht man hinaus), zwei Felder leuchten nachts.

Die Aufzugtür ist ein Wandstück mit Edelstahl-Portal, Stockwerksanzeige und Rufknopf; dahinter eine flache
Kabine mit Deckenlicht. Die beiden Schiebeflügel sind dasselbe Modell (aufzugtuer_fluegel, _2), symmetrisch um
ihren Ursprung (Mitte der Unterkante): zum Öffnen schiebt das Spiel den linken Flügel um 0,55 m nach −X und den
rechten um 0,55 m nach +X, dann stecken sie hinter der Verkleidung.
"""
import math

import bau
import teile
from bau import V, modell
from modelle_verkehr import text_hinten


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


DECAL = 0.010          # Abstand von Aufklebern


# ------------------------------------------------------------------------------
# Hilfen
# ------------------------------------------------------------------------------

def prisma(m, pts, z0, z1, mat, oben=True, unten=False, seiten=None):
    """Senkrechtes Prisma über dem Grundriss pts = [(x, y), …]; seiten = Material der Seitenflächen."""
    if bau.flaeche_2d(pts) < 0:
        pts = list(reversed(pts))
    n = len(pts)
    for i in range(n):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
        m.poly([(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], seiten or mat, (yb - ya, -(xb - xa), 0.0))
    if oben:
        teile.ebene(m, pts, mat, "z", z1, 1)
    if unten:
        teile.ebene(m, pts, mat, "z", z0, -1)


def platte(m, x0, y0, x1, y1, r, z0, z1, mat, fase=0.005, seg=2, unten=True):
    """Tischplatte mit runden Ecken (Radius r) und umlaufender Fase oben."""
    ringe = [bau.ring(x0, y0, x1, y1, r, z0, seg), bau.ring(x0, y0, x1, y1, r, z1 - fase, seg),
             bau.ring(x0, y0, x1, y1, r, z1, seg, einzug=fase)]
    m.loft(ringe, mat, deckel=(unten, True))


def front(m, xa, xb, za, zb, y, mat, spalt=0.003, dicke=0.018, fase=0.002):
    """Möbelfront (Tür, Schublade) vor der Korpusfläche y (Front nach −Y), mit Fuge rundum."""
    m.quader((xa + spalt, y - dicke, za + spalt), (xb - spalt, y, zb - spalt), mat, fase=fase, kanten="-y",
             ohne="+y")


def griff(m, x0, x1, z, y, mat, r=0.006, abstand=0.03):
    """Bügelgriff waagrecht vor einer Front bei y (zwei Stützen, Stange)."""
    m.stab((x0, y - abstand, z), (x1, y - abstand, z), 2 * r, 2 * r, mat)
    for x in (x0 + 0.012, x1 - 0.012):
        m.quader((x - r * 0.7, y - abstand + r, z - r * 0.7), (x + r * 0.7, y, z + r * 0.7), mat, ohne="+y -z")


def griff_s(m, x, z0, z1, y, mat, r=0.006, abstand=0.03):
    """Bügelgriff senkrecht vor einer Front bei y."""
    m.stab((x, y - abstand, z0), (x, y - abstand, z1), 2 * r, 2 * r, mat, normale=(0.0, 1.0, 0.0))
    for z in (z0 + 0.012, z1 - 0.012):
        m.quader((x - r * 0.7, y - abstand + r, z - r * 0.7), (x + r * 0.7, y, z + r * 0.7), mat, ohne="+y -z")


# ------------------------------------------------------------------------------
# Glasfassade
# ------------------------------------------------------------------------------

GF_B, GF_T, GF_H = 8.0, 0.40, 3.0
GF_FELDER = 5
GF_YG = -0.10                       # Glasebene
GF_ZU, GF_ZO = 0.08, 2.72           # Scheiben von … bis
GF_ZK = 2.30                        # Kämpfer (waagrechte Sprosse)
GF_LICHT = (1, 3)                   # leuchtende Felder


@modell("glasfassade")
def glasfassade(m):
    """Pfosten-Riegel-Fassade: Alu-Pfosten mit Deckleisten, Sockel- und Kopfriegel, Kämpfer, dunkles
    Brüstungsband vor der Geschossdecke, außen eine Sonnenschutz-Lamelle; innen Bodenstreifen mit
    Konvektorgittern und die Deckenstirn."""
    alu = M("metall", "#a7abae")
    band = M("lack", "#4a4f54")
    glas = M("glas", "#3a4a56")
    licht = M("leuchtend", "#d3dee3", emit=1.0)
    boden = M("beton", "#a19d96")
    dunkel = M("plastik", "#2c2e31")
    x0 = -GF_B / 2
    w = GF_B / GF_FELDER
    yb = GF_T / 2
    # Geschossdecke: Bodenstreifen unten, Deckenstirn oben, davor das Brüstungsband
    m.quader((x0, -0.06, 0.0), (-x0, yb, 0.02), boden, ohne="-z")
    m.quader((x0, -0.14, 2.80), (-x0, yb, GF_H), boden, ohne="-y")
    m.quader((x0, -0.165, 2.80), (-x0, -0.14, GF_H), band, fase=0.004, kanten="-y&-z -y&+z", ohne="+y")
    # Riegel unten und oben, Kämpfer
    for i in range(GF_FELDER):
        xa, xb = x0 + i * w + 0.03, x0 + (i + 1) * w - 0.03
        m.quader((xa, -0.17, 0.0), (xb, -0.05, GF_ZU), alu, fase=0.008, kanten="-y&+z", ohne="-x +x -z")
        m.quader((xa, -0.16, GF_ZO), (xb, -0.05, 2.80), alu, ohne="-x +x +z")
        m.quader((xa, -0.15, GF_ZK - 0.025), (xb, -0.06, GF_ZK + 0.025), alu, fase=0.006, kanten="-y&+z -y&-z",
                 ohne="-x +x")
        # Scheiben: außen Glas oder Licht, innen immer Glas
        aussen = licht if i in GF_LICHT else glas
        m.rf("-y", GF_YG, (xa, xb), (GF_ZU, GF_ZO), aussen)
        m.rf("+y", GF_YG + 0.004, (xa, xb), (GF_ZU, GF_ZO), glas)
        # Konvektorgitter im Bodenstreifen
        m.rf("+z", 0.022, (xa + 0.05, xb - 0.05), (0.02, 0.16), dunkel)
        for k in range(7):
            x = xa + 0.10 + k * (xb - xa - 0.20) / 6
            m.rf("+z", 0.024, (x - 0.012, x + 0.012), (0.03, 0.15), alu)
    # Außenjalousie im mittleren Feld halb heruntergelassen (Kasten, Führungsschienen, Lamellen)
    xa, xb = x0 + 2 * w + 0.03, x0 + 3 * w - 0.03
    m.quader((xa, -0.18, 2.62), (xb, -0.12, GF_ZO), alu, fase=0.008, kanten="-y&-z", ohne="-x +x +y")
    for x in (xa + 0.012, xb - 0.012):
        m.quader((x - 0.008, -0.175, GF_ZU), (x + 0.008, -0.155, 2.62), alu, ohne="+y -z")
    for k in range(12):
        z = 2.56 - k * 0.075
        m.poly([(xa + 0.02, -0.170, z), (xb - 0.02, -0.170, z), (xb - 0.02, -0.150, z + 0.055),
                (xa + 0.02, -0.150, z + 0.055)], alu, (0.0, -1.0, 0.35))
    # Pfosten mit Deckleiste (an den Rändern halbe Pfosten)
    for i in range(GF_FELDER + 1):
        x = x0 + i * w
        xa, xb = max(x - 0.03, x0), min(x + 0.03, -x0)
        m.quader((xa, -0.18, 0.0), (xb, 0.03, GF_H), alu, ohne="-z +z")
        ka = "-y&+x" if i == 0 else ("-y&-x" if i == GF_FELDER else "-y&-x -y&+x")
        m.quader((xa, GF_T / -2, 0.0), (xb, -0.18, GF_H), alu, fase=0.008, kanten=ka, ohne="+y -z")
    # Sonnenschutz-Lamelle mit Konsolen an den Pfosten
    m.quader((x0, -0.62, 2.86), (-x0, -GF_T / 2, 2.89), alu, fase=0.008, kanten="-y&+z -y&-z", ohne="+y")
    for i in range(GF_FELDER + 1):
        x = x0 + i * w
        xa, xb = max(x - 0.012, x0), min(x + 0.012, -x0)
        m.poly([(xa, -GF_T / 2, 2.74), (xa, -GF_T / 2, 2.86), (xa, -0.58, 2.86)], alu, (-1.0, 0.0, 0.0))
        m.poly([(xb, -GF_T / 2, 2.74), (xb, -GF_T / 2, 2.86), (xb, -0.58, 2.86)], alu, (1.0, 0.0, 0.0))
        m.poly([(xa, -GF_T / 2, 2.74), (xb, -GF_T / 2, 2.74), (xb, -0.58, 2.86), (xa, -0.58, 2.86)], alu,
               (0.0, -1.0, -1.5))


# ------------------------------------------------------------------------------
# Empfangstresen
# ------------------------------------------------------------------------------

@modell("empfangstresen")
def empfangstresen(m):
    """Tresen mit abgeschrägten Ecken: hohe Theke für Besucher (−Y) mit Holzplatte und Leuchtband darunter,
    Logo „BYTE TYCOON“ in Leuchtschrift; dahinter die tiefere Arbeitsplatte mit Monitor, Tastatur, Telefon,
    Stiftbecher und Pflanze, oben eine Tischklingel."""
    korpus = M("lack", "#e4e1da")
    holz = M("holz", "#b98c5c")
    dunkel = M("plastik", "#2d2f32")
    licht = M("leuchtend", "#f4ead2", emit=1.2)
    chrom = M("chrom", "#cfd2d4")
    gruen = M("pflanze", "#4f7a3d")
    d = DECAL
    vorne = [(-1.30, -0.12), (-1.30, -0.20), (-1.00, -0.50), (1.00, -0.50), (1.30, -0.20), (1.30, -0.12)]
    # Sockel (zurückgesetzt), Korpus der hohen Theke, Seitenwangen, Arbeitsplatte
    sockel = [(-1.26, -0.12), (-1.26, -0.19), (-0.98, -0.46), (0.98, -0.46), (1.26, -0.19), (1.26, -0.12)]
    prisma(m, sockel, 0.0, 0.06, dunkel, oben=False)
    prisma(m, vorne, 0.06, 1.05, korpus, oben=False)
    for sx in (-1, 1):
        xa, xb = sorted((sx * 1.26, sx * 1.30))
        m.quader((xa, -0.12, 0.0), (xb, 0.48, 0.72), korpus, ohne="-y")
    m.quader((-1.30, -0.12, 0.72), (1.30, 0.50, 0.75), holz, fase=0.004, kanten="+y&+z -x&+z +x&+z", ohne="-y")
    # Rollcontainer unter der Arbeitsplatte (Schubladen zur Empfangskraft, +Y)
    m.quader((0.55, -0.10, 0.05), (0.97, 0.40, 0.64), korpus, fase=0.004, kanten="+z")
    for z in (0.25, 0.45):
        m.rf("+y", 0.402, (0.55, 0.97), (z - 0.002, z + 0.002), dunkel)
    for z in (0.20, 0.40, 0.60):
        m.rf("+y", 0.403, (0.68, 0.84), (z - 0.012, z), dunkel)
    for x in (0.59, 0.93):
        m.zyl((x, 0.30, 0.0), (x, 0.30, 0.05), 0.022, 6, dunkel)
    # Thekenplatte oben (steht vorne 3 cm über), Leuchtband unter der Kante
    oben = [(-1.33, -0.09), (-1.33, -0.212), (-1.012, -0.53), (1.012, -0.53), (1.33, -0.212), (1.33, -0.09)]
    prisma(m, oben, 1.05, 1.10, holz, unten=True)
    m.rf("-z", 1.049, (-0.99, 0.99), (-0.528, -0.505), licht)
    # Logo-Band vorne
    m.quader((-0.78, -0.506, 0.78), (0.78, -0.50, 0.98), dunkel, ohne="+y")
    teile.schrift(m, "BYTE TYCOON", (0.0, -0.506 - 0.002, 0.88), 0.095, licht)
    m.rf("-y", -0.508, (-0.70, 0.70), (0.80, 0.81), licht)
    # Schattenfuge über dem Sockel an der Front
    m.rf("-y", -0.5 - 0.001, (-0.99, 0.99), (0.06, 0.075), dunkel)
    # Arbeitsplatz: Monitor (schaut nach +Y zur Empfangskraft), Tastatur, Telefon, Stiftbecher, Pflanze
    zt = 0.75
    m.quader((-0.42, 0.02, zt), (-0.26, 0.12, zt + 0.008), chrom)
    m.quader((-0.355, 0.055, zt + 0.008), (-0.325, 0.075, zt + 0.17), chrom)
    m.quader((-0.60, 0.04, zt + 0.12), (-0.08, 0.07, zt + 0.42), dunkel, fase=0.006, kanten="y")
    m.rf("+y", 0.071, (-0.585, -0.095), (zt + 0.14, zt + 0.405), licht)
    m.quader((-0.56, 0.20, zt), (-0.12, 0.33, zt + 0.015), dunkel, fase=0.004, kanten="+z")
    for r in range(4):
        y = 0.222 + r * 0.025
        m.rf("+z", zt + 0.016, (-0.545, -0.135), (y - 0.008, y + 0.008), korpus)
    m.quader((0.05, 0.12, zt), (0.13, 0.17, zt + 0.02), dunkel, fase=0.006, kanten="+z")
    # Telefon: Basis schräg, Hörer
    m.quader((0.30, 0.10, zt), (0.50, 0.30, zt + 0.04), dunkel, fase=0.01, kanten="+z")
    m.stab((0.32, 0.27, zt + 0.055), (0.48, 0.27, zt + 0.055), 0.04, 0.03, dunkel)
    m.rf("+z", zt + 0.042, (0.34, 0.46), (0.12, 0.22), korpus)
    m.zyl((0.75, 0.25, zt), (0.75, 0.25, zt + 0.10), 0.035, 8, chrom, deckel=(True, False))
    for dx, dy, h in ((-0.01, 0.0, 0.16), (0.012, 0.008, 0.15), (0.0, -0.012, 0.17)):
        m.zyl((0.75 + dx, 0.25 + dy, zt + 0.05), (0.75 + dx * 2, 0.25 + dy * 2, zt + h), 0.004, 4, dunkel)
    m.dreh([(0.0, 0.0), (0.075, 0.0), (0.09, 0.16), (0.0, 0.16)], 8, korpus, M=bau.T(1.05, 0.25, zt), glatt=None)
    m.kugel((1.05, 0.25, zt + 0.25), 0.13, 7, 4, gruen, rz=0.11, glatt=None)
    # Tischklingel auf der hohen Theke
    m.dreh([(0.0, 0.0), (0.045, 0.0), (0.045, 0.006), (0.040, 0.010), (0.034, 0.030), (0.018, 0.046),
            (0.0, 0.050), ], 8, chrom, M=bau.T(0.55, -0.32, 1.10), glatt=40)
    m.zyl((0.55, -0.32, 1.15), (0.55, -0.32, 1.162), 0.006, 6, chrom)
    # Prospektständer aus Acryl (dunkler Rahmen, Faltblätter)
    for k, x in enumerate((-0.80, -0.68)):
        m.poly([(x - 0.05, -0.36, 1.10), (x + 0.05, -0.36, 1.10), (x + 0.05, -0.33, 1.25), (x - 0.05, -0.33, 1.25)],
               korpus if k == 0 else holz, (0.0, -1.0, 0.2))
        m.poly([(x - 0.05, -0.355, 1.10), (x + 0.05, -0.355, 1.10), (x + 0.05, -0.325, 1.25),
                (x - 0.05, -0.325, 1.25)], dunkel, (0.0, 1.0, -0.2))
        m.quader((x - 0.055, -0.38, 1.10), (x + 0.055, -0.30, 1.11), dunkel)


# ------------------------------------------------------------------------------
# Schreibtisch, Bürostuhl, Monitor
# ------------------------------------------------------------------------------

@modell("schreibtisch")
def schreibtisch(m):
    """Bürotisch mit T-Fuß-Gestell, weißer Platte, Kabelwanne und Filz-Sichtschutz hinten, Rollcontainer;
    darauf Tastatur, Maus, Tasse und Stiftbecher (der Monitor ist ein eigenes Modell)."""
    platte_m = M("lack", "#e9e6df")
    gestell = M("lack", "#3a3c3f")
    container = M("lack", "#c9c7c1")
    dunkel = M("plastik", "#2b2d30")
    tasse = M("keramik", "#d6cdbd")
    filz = M("stoff", "#6f8074")
    zt = 0.75
    platte(m, -0.80, -0.40, 0.80, 0.40, 0.02, zt - 0.025, zt, platte_m, fase=0.004)
    # T-Füße: Fußschiene, Säule, Auflager unter der Platte; Traverse dazwischen
    for sx in (-1, 1):
        x = sx * 0.70
        m.quader((x - 0.03, -0.37, 0.0), (x + 0.03, 0.37, 0.035), gestell, fase=0.008, kanten="+z")
        for y in (-0.35, 0.35):
            m.zyl((x, y, 0.0), (x, y, 0.008), 0.02, 6, dunkel, deckel=(False, True))
        m.quader((x - 0.035, 0.015, 0.035), (x + 0.035, 0.085, 0.68), gestell, ohne="-z")
        m.quader((x - 0.025, -0.36, 0.68), (x + 0.025, 0.36, zt - 0.025), gestell, ohne="+z")
    m.quader((-0.665, 0.02, 0.61), (0.665, 0.08, 0.67), gestell, ohne="-x +x")
    # Kabelwanne, Sichtschutz aus Filz
    m.quader((-0.50, 0.16, 0.60), (0.50, 0.32, 0.61), gestell)
    m.quader((-0.50, 0.31, 0.61), (0.50, 0.32, 0.68), gestell, ohne="-z")
    m.quader((-0.66, 0.355, 0.32), (0.66, 0.375, zt - 0.03), filz, fase=0.006)
    # Rollcontainer rechts: Korpus, drei Schubladen mit Griffleiste, Rollen
    xa, xb, ya, yb, za, zb = 0.18, 0.60, -0.30, 0.25, 0.06, 0.62
    m.quader((xa, ya, za), (xb, yb, zb), container, fase=0.004, kanten="+z", ohne="-y")
    m.rf("-y", ya - 0.001, (xa, xb), (za, zb), dunkel)
    for z0, z1 in ((za, 0.26), (0.26, 0.44), (0.44, zb)):
        front(m, xa, xb, z0, z1, ya, container)
        m.rf("-y", ya - 0.020, (xa + 0.10, xb - 0.10), (z1 - 0.03, z1 - 0.018), dunkel)
    for x in (xa + 0.04, xb - 0.04):
        for y in (ya + 0.04, yb - 0.04):
            m.zyl((x, y, 0.0), (x, y, za), 0.025, 6, dunkel)
    # Tastatur, Maus, Tasse, Stiftbecher
    m.quader((-0.24, -0.30, zt), (0.20, -0.16, zt + 0.016), dunkel, fase=0.004, kanten="+z")
    for r in range(5):
        y = -0.285 + r * 0.025
        m.rf("+z", zt + 0.018, (-0.225, 0.185), (y - 0.009, y + 0.009), container)
    m.dreh([(0.0, 0.0), (0.03, 0.0), (0.032, 0.015), (0.02, 0.032), (0.0, 0.036)], 6, dunkel,
           M=bau.T(0.32, -0.22, zt) @ bau.S(0.8, 1.3, 1.0), glatt=None)
    m.zyl((-0.55, 0.05, zt), (-0.55, 0.05, zt + 0.095), 0.04, 8, tasse, deckel=(True, False))
    m.rf("+z", zt + 0.075, (-0.58, -0.52), (0.02, 0.08), dunkel)
    m.sweep([(-0.51, 0.05, zt + 0.075), (-0.48, 0.05, zt + 0.07), (-0.48, 0.05, zt + 0.03), (-0.51, 0.05, zt + 0.025)],
            bau.rechteck(-0.006, -0.004, 0.006, 0.004), tasse, normale=(0.0, 1.0, 0.0))
    m.zyl((-0.68, 0.22, zt), (-0.68, 0.22, zt + 0.10), 0.035, 6, tasse, deckel=(True, False))
    for dx, h in ((-0.01, 0.15), (0.01, 0.14)):
        m.zyl((-0.68 + dx, 0.22, zt + 0.05), (-0.68 + 2 * dx, 0.22 + dx, zt + h), 0.004, 4, gestell)


@modell("buerostuhl")
def buerostuhl(m):
    """Drehstuhl: Fünfsternfuß aus Alu mit Rollen, Gasfeder, Sitzpolster, Netzrücken auf einem Rückenbügel,
    höhenverstellbare Armlehnen."""
    alu = M("metall", "#a8acaf")
    chrom = M("chrom", "#d0d3d5")
    dunkel = M("plastik", "#2a2c2f")
    sitz = M("stoff", "#46525e")
    netz = M("stoff", "#2b3036")
    # Fünfsternfuß (ein Arm zeigt nach hinten +Y), Rollen
    for k in range(5):
        a = math.radians(90.0 + 72.0 * k)
        c, s = math.cos(a), math.sin(a)
        p0, p1 = V((0.045 * c, 0.045 * s, 0.11)), V((0.29 * c, 0.29 * s, 0.085))
        m.stab(tuple(p0), tuple(p1), 0.045, 0.03, alu, fase=0.008)
        t = V((-s, c, 0.0))
        cc = V((0.30 * c, 0.30 * s, 0.03))
        m.quader((0.29 * c - 0.015, 0.29 * s - 0.015, 0.05), (0.29 * c + 0.015, 0.29 * s + 0.015, 0.072), dunkel)
        m.zyl(tuple(cc - t * 0.022), tuple(cc + t * 0.022), 0.03, 8, dunkel, glatt=None, w0=0.0)
    m.zyl((0.0, 0.0, 0.07), (0.0, 0.0, 0.13), 0.055, 10, alu, glatt=None)
    # Gasfeder mit Hülle, Mechanik unter dem Sitz, Hebel
    m.zyl((0.0, 0.0, 0.13), (0.0, 0.0, 0.28), 0.034, 10, dunkel, deckel=(False, True), glatt=None)
    m.zyl((0.0, 0.0, 0.28), (0.0, 0.0, 0.41), 0.022, 8, chrom, deckel=(False, False))
    m.quader((-0.10, -0.10, 0.40), (0.10, 0.12, 0.46), dunkel, fase=0.01, kanten="-z")
    m.stab((0.10, -0.02, 0.43), (0.19, -0.06, 0.42), 0.014, 0.01, dunkel)
    # Sitz: Schale und Polster
    m.quader((-0.24, -0.25, 0.455), (0.24, 0.21, 0.475), dunkel, fase=0.01, kanten="z")
    m.kissen(-0.25, -0.26, 0.25, 0.22, 0.47, 0.545, 0.06, sitz, seg=2, wulst=0.006, kuppel=0.004)
    # Rückenbügel und Netzrücken (leicht nach hinten geneigt)
    m.sweep([(0.0, 0.10, 0.43), (0.0, 0.26, 0.46), (0.0, 0.30, 0.70)], bau.rechteck(-0.03, -0.012, 0.03, 0.012),
            dunkel, normale=(1.0, 0.0, 0.0))
    with m.trafo(bau.T(0.0, 0.265, 0.60) @ bau.R(80.0, 'X')):
        m.quader((-0.245, -0.01, -0.035), (0.245, 0.51, -0.012), dunkel, fase=0.012, kanten="z")
        m.kissen(-0.23, 0.0, 0.23, 0.50, -0.014, 0.025, 0.08, netz, seg=2, kuppel=0.006)
        # Lordosenstütze
        m.quader((-0.20, 0.10, 0.024), (0.20, 0.16, 0.034), dunkel, fase=0.006, kanten="+z")
    # Armlehnen
    for sx in (-1, 1):
        x = sx * 0.275
        m.stab((sx * 0.08, 0.0, 0.43), (x, 0.0, 0.43), 0.04, 0.02, dunkel)
        m.stab((x, 0.0, 0.43), (x, 0.0, 0.665), 0.035, 0.05, dunkel, normale=(1.0, 0.0, 0.0))
        m.quader((x - 0.04, -0.17, 0.665), (x + 0.04, 0.10, 0.695), dunkel, fase=0.01, kanten="z +z")


@modell("monitor")
def monitor(m):
    """27-Zoll-Monitor auf Standfuß, Bildschirm nach −Y (eine leuchtende Fläche, UV 0–1 für den Inhalt)."""
    gehaeuse = M("plastik", "#2b2d30")
    bild = M("leuchtend", "#cad8e2", emit=1.0)
    fuss = M("metall", "#9a9fa4")
    # Standfuß und Hals
    m.quader((-0.13, -0.11, 0.0), (0.13, 0.09, 0.012), fuss, fase=0.004, kanten="+z")
    m.stab((0.0, 0.06, 0.012), (0.0, 0.05, 0.25), 0.065, 0.022, fuss, normale=(0.0, 1.0, 0.0))
    m.quader((-0.035, 0.03, 0.10), (0.035, 0.04, 0.115), gehaeuse)
    # Rahmen, Bildschirm, Rückwand mit Wölbung und Halterung
    m.quader((-0.31, -0.03, 0.09), (0.31, -0.01, 0.46), gehaeuse, fase=0.004, kanten="-y")
    m.rf("-y", -0.031, (-0.300, 0.300), (0.115, 0.452), bild)
    m.quader((-0.26, -0.01, 0.13), (0.26, 0.032, 0.42), gehaeuse, fase=0.02, kanten="+y", ohne="-y")
    m.quader((-0.06, 0.032, 0.22), (0.06, 0.045, 0.32), gehaeuse, ohne="-y")
    # Logo und Betriebslicht auf dem unteren Rand, Kabel hinten
    m.rf("-y", -0.0315, (-0.02, 0.02), (0.099, 0.105), fuss)
    m.rf("-y", -0.0315, (0.26, 0.266), (0.100, 0.104), bild)
    m.rohr([(0.03, 0.045, 0.20), (0.03, 0.085, 0.12), (0.03, 0.10, 0.012)], 0.005, 4, gehaeuse)


# ------------------------------------------------------------------------------
# Büropflanze
# ------------------------------------------------------------------------------

def _blatt(m, basis, d, laenge, breite, oben, unten, haengen=0.18):
    """Großes Blatt (Geigenfeige): Mittelrippe von basis in Richtung d, an der Spitze herabhängend, Ränder leicht
    nach unten gebogen; Ober- und Unterseite in zwei Farben."""
    d = V(d).normalized()
    s = V((0.0, 0.0, 1.0)).cross(d)
    if s.length < 1e-6:
        s = V((1.0, 0.0, 0.0))
    s.normalize()
    n = d.cross(s).normalized()
    B = V(basis)
    stationen = ((0.0, 0.0), (0.25, 0.28), (0.62, 0.48), (0.88, 0.40), (1.0, 0.0))

    def mitte(t):
        return B + d * (laenge * t) - n * (haengen * laenge * t * t)
    mr, li, re = [], [], []
    for t, w in stationen:
        p = mitte(t)
        mr.append(p)
        li.append(p + s * (breite * w) - n * (0.18 * breite * w))
        re.append(p - s * (breite * w) - n * (0.18 * breite * w))
    punkte = [tuple(p) for p in mr] + [tuple(p) for p in li[1:4]] + [tuple(p) for p in re[1:4]]
    # Indizes: Mittelrippe 0…4, links 5…7 (Station 1…3), rechts 8…10
    fl = [[0, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4],
          [0, 1, 8], [1, 2, 9, 8], [2, 3, 10, 9], [3, 4, 10]]
    m.netz(punkte, teile._richten(punkte, fl, lambda i, mt: tuple(n)), oben)
    unten_p = [tuple(V(p) - n * 0.002) for p in punkte]
    m.netz(unten_p, teile._richten(unten_p, fl, lambda i, mt: tuple(-n)), unten)


@modell("bueropflanze")
def bueropflanze(m):
    """Geigenfeige im weißen Pflanzkübel: Stamm, 13 große Blätter in einer Spirale, Kiesel auf der Erde."""
    topf = M("keramik", "#e2ded5")
    erde = M("stein", "#3b2a1e")
    kies = M("stein", "#b9b4aa")
    stamm = M("holz", "#6b4a31")
    blatt_o = M("pflanze", "#3e6a34")
    blatt_u = M("pflanze", "#6b8f52")
    # Kübel: unten schmaler, oben Rand nach innen
    rb, rt = 0.17, 0.20
    ringe = [bau.ring(-rb, -rb, rb, rb, 0.03, 0.0, 2), bau.ring(-rt, -rt, rt, rt, 0.035, 0.44, 2),
             bau.ring(-rt, -rt, rt, rt, 0.035, 0.44, 2, einzug=0.02),
             bau.ring(-rt, -rt, rt, rt, 0.035, 0.41, 2, einzug=0.02)]
    m.loft(ringe, topf, deckel=(True, True))
    teile.ebene(m, bau.rund_rechteck(-rt + 0.02, -rt + 0.02, rt - 0.02, rt - 0.02, 0.015, 2), erde, "z", 0.412, 1)
    for x, y, r in ((0.08, -0.06, 0.025), (-0.10, 0.04, 0.022), (0.02, 0.11, 0.02), (-0.04, -0.12, 0.024),
                    (0.12, 0.09, 0.018)):
        m.kugel((x, y, 0.414), r, 5, 2, kies, rz=r * 0.6, glatt=None)
    # Stamm, leicht gebogen, mit einem Seitenast
    stamm_p = [V((0.0, 0.0, 0.41)), V((0.02, 0.01, 0.95)), V((0.03, -0.01, 1.38))]
    ast_p = [V((0.02, 0.01, 0.85)), V((0.13, -0.06, 1.12))]
    m.zyl(tuple(stamm_p[0]), tuple(stamm_p[1]), 0.020, 6, stamm, r1=0.015, glatt=None)
    m.zyl(tuple(stamm_p[1]), tuple(stamm_p[2]), 0.015, 6, stamm, r1=0.008, glatt=None)
    m.zyl(tuple(ast_p[0]), tuple(ast_p[1]), 0.010, 5, stamm, r1=0.006, glatt=None)

    def auf(pfad, z):
        for a, b in zip(pfad, pfad[1:]):
            if a.z <= z <= b.z or b is pfad[-1]:
                t = max(0.0, min(1.0, (z - a.z) / (b.z - a.z)))
                return tuple(a + (b - a) * t)
    # Blätter in einer Spirale (goldener Winkel), oben steiler; jedes dritte am Seitenast
    n = 13
    for i in range(n):
        t = i / (n - 1)
        z = 0.62 + 0.78 * t
        a = math.radians(30.0 + 137.5 * i)
        hebung = math.radians(18.0 + 40.0 * t)
        d = (math.cos(a) * math.cos(hebung), math.sin(a) * math.cos(hebung), math.sin(hebung))
        if 0.86 < z < 1.12 and i % 3 == 1:
            basis = auf(ast_p, z)
        else:
            basis = auf(stamm_p, z)
        _blatt(m, basis, d, 0.34 - 0.07 * t, 0.24 - 0.05 * t, blatt_o, blatt_u, haengen=0.22 - 0.12 * t)


# ------------------------------------------------------------------------------
# Kaffeeküche
# ------------------------------------------------------------------------------

@modell("kaffeekueche")
def kaffeekueche(m):
    """Küchenzeile 2,40 m: Spülmaschine, Spülenschrank, Schubladen, Unterbau-Kühlschrank; Holz-Arbeitsplatte
    mit Spüle und Bogenarmatur, Kaffeevollautomat mit Tasse, Wasserkocher, Fliesenspiegel, Oberschränke und
    offenes Regal mit Tassen, Leuchtleiste unter den Oberschränken."""
    fr = M("lack", "#c9cfc7")
    kf = dict(fase=0.0)
    holz = M("holz", "#b98c5c")
    dunkel = M("plastik", "#2c2e31")
    chrom = M("chrom", "#cfd2d4")
    kera = M("keramik", "#ebe8e2")
    licht = M("leuchtend", "#fff1d6", emit=0.8)
    X, YB = 1.20, 0.325
    yk = -0.27                      # Korpusfront unten
    # Sockel, Unterschränke, Fronten
    m.quader((-X, -0.22, 0.0), (X, YB - 0.02, 0.10), dunkel, ohne="-z")
    m.quader((-X, yk, 0.10), (X, YB, 0.87), fr, ohne="-y -z +z")
    m.rf("-y", yk - 0.001, (-X, X), (0.10, 0.87), dunkel)
    za, zb = 0.10, 0.87
    front(m, -X, -0.60, za, zb, yk, fr, **kf)                         # Spülmaschine
    griff(m, -1.10, -0.70, zb - 0.06, yk - 0.018, chrom)
    for xa, xb, gx in ((-0.60, -0.30, -0.34), (-0.30, 0.0, -0.26)):   # Spülenschrank, zwei Türen
        front(m, xa, xb, za, zb, yk, fr, **kf)
        griff_s(m, gx, zb - 0.20, zb - 0.06, yk - 0.018, chrom)
    for z0, z1 in ((za, 0.36), (0.36, 0.62), (0.62, zb)):        # Schubladen
        front(m, 0.0, 0.60, z0, z1, yk, fr, **kf)
        griff(m, 0.18, 0.42, z1 - 0.06, yk - 0.018, chrom)
    front(m, 0.60, X, za, zb, yk, fr, **kf)                           # Kühlschrank
    griff_s(m, 0.66, 0.55, 0.80, yk - 0.018, chrom)
    # Arbeitsplatte mit Spüle und Armatur
    loch = (-0.48, -0.18, -0.12, 0.14)
    bau.platte_mit_ausschnitt(m, (-X, -0.30, 0.87), (X, YB, 0.91), loch, holz)
    bau.becken(m, loch, 0.91, 0.74, chrom)
    m.zyl((-0.30, -0.02, 0.741), (-0.30, -0.02, 0.745), 0.03, 8, dunkel, deckel=(False, True))
    m.zyl((-0.30, 0.22, 0.91), (-0.30, 0.22, 0.96), 0.022, 8, chrom, deckel=(False, True))
    m.rohr([(-0.30, 0.22, 0.96), (-0.30, 0.22, 1.20), (-0.30, 0.15, 1.25), (-0.30, 0.06, 1.18)], 0.011, 6, chrom,
           deckel=(False, True))
    m.stab((-0.30, 0.235, 0.985), (-0.30, 0.30, 1.03), 0.012, 0.012, chrom)
    # Fliesenspiegel
    m.rf("-y", YB - 0.008, (-X, X), (0.91, 1.45), kera)
    for z in (1.02, 1.13, 1.24, 1.35):
        m.rf("-y", YB - 0.009, (-X, X), (z - 0.002, z + 0.002), fr)
    # Oberschränke (drei Türen) und offenes Regal
    m.quader((-X, -0.025, 1.45), (0.60, YB, 2.20), fr, ohne="-y")
    m.rf("-y", -0.026, (-X, 0.60), (1.45, 2.20), dunkel)
    for xa, xb in ((-X, -0.60), (-0.60, 0.0), (0.0, 0.60)):
        front(m, xa, xb, 1.45, 2.20, -0.025, fr, **kf)
        griff_s(m, xb - 0.06, 1.49, 1.63, -0.043, chrom)
    for sx in (0.60, X - 0.018):
        m.quader((sx, -0.025, 1.45), (sx + 0.018, YB, 2.20), fr)
    m.rf("-y", YB - 0.009, (0.618, X - 0.018), (1.45, 2.20), fr)
    for z in (1.45, 1.80, 2.182):
        m.quader((0.618, -0.025, z), (X - 0.018, YB - 0.009, z + 0.018), holz, ohne="-x +x")
    for k, x in enumerate((0.70, 0.82, 0.94, 1.06)):
        m.zyl((x, 0.12, 1.468), (x, 0.12, 1.565), 0.04, 6, kera, deckel=(True, False))
        m.rf("+z", 1.545, (x - 0.032, x + 0.032), (0.088, 0.152), dunkel)
        m.zyl((x + 0.04, 0.12, 1.818), (x + 0.04, 0.12, 1.938), 0.035, 6, kera if k % 2 else chrom,
              deckel=(True, False))
    # Leuchtleiste unter den Oberschränken und unter dem Regal
    m.rf("-z", 1.448, (-X + 0.05, 0.55), (0.0, 0.05), licht)
    m.rf("-z", 1.448, (0.65, X - 0.05), (0.0, 0.05), licht)
    # Kaffeevollautomat mit Tasse, Wasserkocher, Küchenrolle
    zt = 0.91
    x0, x1, y0, y1 = 0.18, 0.44, -0.12, 0.28
    m.quader((x0, y0, zt), (x1, y1, zt + 0.38), dunkel, fase=0.015, kanten="+z z")
    m.rf("-y", y0 - 0.001, (x0 + 0.02, x1 - 0.02), (zt + 0.25, zt + 0.36), chrom)
    m.rf("-y", y0 - 0.002, (x0 + 0.06, x1 - 0.06), (zt + 0.29, zt + 0.33), licht)
    m.quader((x0 + 0.06, y0 - 0.06, zt + 0.20), (x1 - 0.06, y0, zt + 0.23), chrom, ohne="+y")
    m.quader((x0 + 0.03, y0 - 0.07, zt), (x1 - 0.03, y0, zt + 0.02), chrom, ohne="+y -z")
    xm = (x0 + x1) / 2
    m.zyl((xm, y0 - 0.04, zt + 0.02), (xm, y0 - 0.04, zt + 0.11), 0.038, 8, kera, deckel=(True, False))
    m.rf("+z", zt + 0.10, (xm - 0.03, xm + 0.03), (y0 - 0.07, y0 - 0.01), dunkel)
    m.dreh([(0.0, 0.0), (0.075, 0.0), (0.07, 0.18), (0.045, 0.22), (0.0, 0.225)], 8, kera,
           M=bau.T(0.85, 0.12, zt), glatt=None)
    m.sweep([(0.85, 0.185, zt + 0.19), (0.85, 0.235, zt + 0.17), (0.85, 0.235, zt + 0.06), (0.85, 0.19, zt + 0.04)],
            bau.rechteck(-0.012, -0.008, 0.012, 0.008), dunkel, normale=(1.0, 0.0, 0.0))
    m.zyl((-1.05, 0.26, 1.30), (-0.80, 0.26, 1.30), 0.06, 8, kera, glatt=None)
    for x in (-1.07, -0.78):
        m.quader((x - 0.008, 0.26, 1.28), (x + 0.008, YB - 0.009, 1.32), chrom, ohne="+y")


# ------------------------------------------------------------------------------
# Besprechungstisch
# ------------------------------------------------------------------------------

@modell("besprechungstisch")
def besprechungstisch(m):
    """Konferenztisch für sechs: Eichenplatte mit runden Ecken auf zwei Kufengestellen, Kabeldurchlass in der
    Mitte, Konferenztelefon, Schreibblöcke mit Stiften, Wasserflaschen und Gläser."""
    holz = M("holz", "#b98c5c")
    gestell = M("lack", "#3a3c3f")
    blech = M("metall", "#9ea2a5")
    dunkel = M("plastik", "#24262a")
    papier = M("schild", "#ede7da")
    glas = M("glas", "#9fb8c0")
    zt = 0.76
    platte(m, -1.50, -0.60, 1.50, 0.60, 0.30, zt - 0.03, zt, holz, fase=0.006, seg=3)
    # Kufengestelle und Traverse
    for sx in (-1, 1):
        x = sx * 1.05
        m.sweep([(x, -0.42, 0.015), (x, 0.42, 0.015), (x, 0.42, zt - 0.045), (x, -0.42, zt - 0.045)],
                bau.rechteck(-0.015, -0.02, 0.015, 0.02), gestell, normale=(1.0, 0.0, 0.0), zu=True)
        for y in (-0.38, 0.38):
            m.quader((x - 0.02, y - 0.03, 0.0), (x + 0.02, y + 0.03, 0.006), dunkel, ohne="-z")
    m.quader((-1.03, -0.03, zt - 0.10), (1.03, 0.03, zt - 0.03), gestell, ohne="-x +x +z")
    # Kabeldurchlass, Konferenztelefon
    m.rf("+z", zt + 0.002, (-0.18, 0.18), (-0.07, 0.07), blech)
    m.rf("+z", zt + 0.004, (-0.18, 0.18), (-0.003, 0.003), dunkel)
    m.dreh([(0.0, 0.0), (0.12, 0.0), (0.12, 0.012), (0.09, 0.03), (0.0, 0.036)], 3, dunkel,
           M=bau.T(0.55, 0.0, zt) @ bau.R(90.0, 'Z'), glatt=None)
    m.rf("+z", zt + 0.038, (0.53, 0.57), (-0.02, 0.02), blech)
    # Plätze: Block, Stift, Glas (vorne und hinten je drei, einer leer)
    for x, sy in ((-0.95, -1), (0.0, -1), (0.95, -1), (-0.95, 1), (0.95, 1)):
        y = sy * 0.38
        with m.trafo(bau.T(x, y, zt) @ bau.R(0.0 if sy < 0 else 180.0, 'Z')):
            m.quader((-0.105, -0.15, 0.0), (0.105, 0.148, 0.008), papier, ohne="-z")
            m.rf("+z", 0.010, (-0.105, 0.105), (0.13, 0.148), dunkel)
            m.stab((0.14, -0.12, 0.006), (0.15, 0.03, 0.006), 0.010, 0.010, dunkel)
            m.zyl((-0.20, 0.10, 0.0), (-0.20, 0.10, 0.10), 0.034, 8, glas, deckel=(True, False), glatt=None)
    # Wasserflaschen mit Deckel
    for x, y in ((-0.40, 0.06), (-0.30, -0.04)):
        m.dreh([(0.0, 0.0), (0.04, 0.0), (0.04, 0.17), (0.016, 0.22), (0.016, 0.235), (0.0, 0.235)], 8, glas,
               M=bau.T(x, y, zt), glatt=None)
        m.zyl((x, y, zt + 0.235), (x, y, zt + 0.255), 0.018, 8, dunkel, deckel=(False, True))


# ------------------------------------------------------------------------------
# Chef-Schreibtisch
# ------------------------------------------------------------------------------

CHEF_H = 1.14


@modell("chefschreibtisch")
def chefschreibtisch(m):
    """Wuchtiger Nussbaum-Schreibtisch: zwei Schubladenkorpusse mit Messingknöpfen (Bedienseite −Y),
    Mittelschublade, Kassetten-Füllungen an Front (+Y) und Seiten; Lederunterlage, Bankierslampe mit grünem
    Glasschirm (leuchtet nach unten), Telefon, Füller, Namensschild „CHEF“ zu den Besuchern (+Y)."""
    holz = M("holz", "#6b4a31")
    leder = M("stoff", "#2c4436")
    gold = M("gold", "#c19e55")
    licht = M("leuchtend", "#ffdca0", emit=0.8)
    schirm = M("glas", "#2f5a3e")
    dunkel = M("plastik", "#1e1d1c")
    X, Y = 1.10, 0.50
    zt = 0.78
    zp = zt - 0.045                                  # Unterkante der Platte
    # Platte mit Profilkante, Lederunterlage
    platte(m, -X, -Y, X, Y, 0.03, zp, zt, holz, fase=0.012)
    m.rf("+z", zt + 0.002, (-0.70, 0.70), (-0.42, 0.30), leder)
    for y in (-0.42, 0.30):
        m.rf("+z", zt + 0.003, (-0.70, 0.70), (y - 0.006, y + 0.006), gold)
    # Korpusse links und rechts mit Sockel
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.52, sx * 1.04))
        m.quader((xa + 0.02, -0.44, 0.0), (xb - 0.02, 0.44, 0.07), dunkel, ohne="-z")
        m.quader((xa, -0.46, 0.07), (xb, 0.46, zp), holz, fase=0.01, kanten="z", ohne="+z")
        # Schubladen (Bedienseite −Y)
        for z0, z1 in ((0.08, 0.30), (0.30, 0.52), (0.52, zp - 0.01)):
            m.quader((xa + 0.03, -0.475, z0 + 0.008), (xb - 0.03, -0.46, z1 - 0.008), holz, fase=0.005,
                     kanten="-y", ohne="+y")
            m.kugel(((xa + xb) / 2, -0.488, (z0 + z1) / 2), 0.014, 6, 3, gold)
        # Kassetten: hinten (Besucherseite) und außen
        for z0, z1 in ((0.12, 0.40), (0.44, zp - 0.04)):
            m.quader((xa + 0.05, 0.46, z0), (xb - 0.05, 0.475, z1), holz, fase=0.008, kanten="+y", ohne="-y")
        xo = xb if sx > 0 else xa
        so = 1 if sx > 0 else -1
        for z0, z1 in ((0.12, 0.40), (0.44, zp - 0.04)):
            m.quader((xo, -0.40, z0), (xo + so * 0.015, 0.40, z1), holz, fase=0.008,
                     kanten="+x" if so > 0 else "-x", ohne="-x" if so > 0 else "+x")
    # Mittelschublade (Kniebereich darunter frei), Mittelwand zur Besucherseite
    m.quader((-0.52, -0.46, zp - 0.11), (0.52, 0.30, zp), holz, ohne="-x +x +z")
    m.quader((-0.48, -0.475, zp - 0.10), (0.48, -0.46, zp - 0.012), holz, fase=0.005, kanten="-y", ohne="+y")
    m.kugel((-0.12, -0.488, zp - 0.056), 0.012, 6, 3, gold)
    m.kugel((0.12, -0.488, zp - 0.056), 0.012, 6, 3, gold)
    m.quader((-0.52, 0.40, 0.10), (0.52, 0.46, zp - 0.11), holz, ohne="-x +x")
    m.quader((-0.46, 0.46, 0.16), (0.46, 0.475, zp - 0.16), holz, fase=0.008, kanten="+y", ohne="-y")
    m.rf("+y", 0.476, (-0.40, 0.40), (0.32, 0.36), gold)
    # Bankierslampe hinten links: Fuß, Stiel, Bügel, grüner Glasschirm, Licht nach unten
    lx, ly = -0.78, 0.26
    m.dreh([(0.0, 0.0), (0.085, 0.0), (0.085, 0.012), (0.06, 0.03), (0.018, 0.04), (0.0, 0.04)], 10, gold,
           M=bau.T(lx, ly, zt), glatt=None)
    m.zyl((lx, ly, zt + 0.04), (lx, ly, zt + 0.25), 0.010, 6, gold)
    m.stab((lx, ly, zt + 0.25), (lx, ly - 0.06, zt + 0.29), 0.012, 0.012, gold)
    zc, rs, ls = zt + 0.29, 0.075, 0.30
    halbkreis = [(rs * math.cos(math.pi * k / 6), rs * math.sin(math.pi * k / 6)) for k in range(7)]
    m.sweep([(lx - ls / 2, ly - 0.06, zc), (lx + ls / 2, ly - 0.06, zc)], halbkreis, schirm,
            normale=(0.0, 0.0, 1.0), offen=True)
    m.rf("-z", zc - 0.002, (lx - ls / 2 + 0.01, lx + ls / 2 - 0.01), (ly - 0.06 - rs + 0.01, ly - 0.06 + rs - 0.01),
         licht)
    m.zyl((lx - ls / 2 - 0.004, ly - 0.06, zc), (lx + ls / 2 + 0.004, ly - 0.06, zc), 0.006, 6, gold)
    m.rohr([(lx + 0.05, ly - 0.06, zc - 0.002), (lx + 0.05, ly - 0.06, zc - 0.09)], 0.003, 4, gold,
           deckel=(False, True))
    # Telefon, Füller mit Halter, Namensschild zur Besucherseite
    m.quader((0.58, 0.05, zt), (0.82, 0.28, zt + 0.05), dunkel, fase=0.012, kanten="+z")
    m.stab((0.60, 0.25, zt + 0.065), (0.80, 0.25, zt + 0.065), 0.045, 0.035, dunkel)
    m.quader((0.20, -0.20, zt), (0.34, -0.12, zt + 0.02), dunkel, fase=0.006, kanten="+z")
    m.stab((0.24, -0.16, zt + 0.03), (0.38, -0.30, zt + 0.06), 0.012, 0.012, gold)
    m.quader((-0.20, 0.32, zt), (0.20, 0.38, zt + 0.07), dunkel, fase=0.008, kanten="+z")
    m.rf("+y", 0.382, (-0.18, 0.18), (zt + 0.01, zt + 0.06), gold)
    text_hinten(m, "CHEF", (0.0, 0.384, zt + 0.035), 0.032, dunkel)
    # Mappe auf der Unterlage
    m.quader((-0.30, -0.36, zt), (0.06, -0.10, zt + 0.012), leder, fase=0.004, kanten="+z")
    m.rf("+z", zt + 0.014, (-0.27, 0.03), (-0.20, -0.19), gold)


# ------------------------------------------------------------------------------
# Aufzugtür
# ------------------------------------------------------------------------------

AZ_OX, AZ_OH = 0.55, 2.10            # Türöffnung: halbe Breite, Höhe
AZ_YF = -0.03                        # Mitte der Flügel (Dicke 0,03)
AZ_FLUEGEL = ((-0.275, AZ_YF, 0.01), (0.275, AZ_YF, 0.01))


@modell("aufzugtuer")
def aufzugtuer(m):
    """Wandstück mit Natursteinverkleidung und Edelstahl-Portal, Schwelle, Stockwerksanzeige mit Pfeilen,
    Rufknöpfen mit Leuchtring; dahinter eine flache Kabine mit Holzrückwand, Spiegel, Handlauf und Deckenlicht.
    Die Flügel docken an (aufzugtuer_fluegel links, _2 rechts)."""
    stein = M("stein", "#cfc8bb")
    stahl = M("metall", "#b8bbbd")
    dunkel = M("plastik", "#232528")
    holz = M("holz", "#9a7a58")
    licht = M("leuchtend", "#f3ecdc", emit=1.0)
    spiegel = M("glas", "#7f8f98")
    X, H = 1.10, 2.70
    po = 0.61                                         # Portal außen
    # Verkleidung mit Öffnung, Fugen der Platten
    teile.wand(m, -X, X, -0.10, -0.06, 0.0, H, [(-po, po, 0.0, AZ_OH + 0.07)], stein)
    for z in (0.90, 1.80):
        for xa, xb in ((-X, -po), (po, X)):
            m.rf("-y", -0.101, (xa, xb), (z - 0.003, z + 0.003), dunkel)
    m.rf("-y", -0.101, (-po, po), (2.40 - 0.003, 2.40 + 0.003), dunkel)
    # Edelstahl-Portal und Schwelle
    for sx in (-1, 1):
        xa, xb = sorted((sx * AZ_OX, sx * po))
        m.quader((xa, -0.13, 0.0), (xb, -0.05, AZ_OH + 0.07), stahl, fase=0.006, kanten="-y", ohne="-z")
    m.quader((-po, -0.13, AZ_OH), (po, -0.05, AZ_OH + 0.07), stahl, fase=0.006, kanten="-y", ohne="-x +x")
    m.quader((-AZ_OX, -0.15, 0.0), (AZ_OX, 0.0, 0.01), stahl, ohne="-z")
    m.rf("+z", 0.012, (-AZ_OX, AZ_OX), (-0.035, -0.025), dunkel)
    # Stockwerksanzeige mit Pfeilen
    m.quader((-0.24, -0.125, 2.27), (0.24, -0.10, 2.47), dunkel, fase=0.008, kanten="-y", ohne="+y")
    teile.schrift(m, "3", (0.0, -0.1265, 2.37), 0.11, licht)
    for sx, sz in ((-1, 1), (1, -1)):
        xc = sx * 0.14
        pts = [(xc - 0.04, 2.37 - sz * 0.03), (xc + 0.04, 2.37 - sz * 0.03), (xc, 2.37 + sz * 0.04)]
        teile.ebene(m, pts, licht if sz > 0 else stahl, "y", -0.1265, -1)
    # Ruftableau rechts mit zwei Knöpfen (Leuchtring) und Stockwerksschild
    m.quader((0.76, -0.115, 0.95), (0.88, -0.10, 1.30), stahl, fase=0.006, kanten="-y", ohne="+y")
    for z, sz in ((1.18, 1), (1.07, -1)):
        m.zyl((0.82, -0.116, z), (0.82, -0.118, z), 0.032, 10, licht, deckel=(False, True))
        m.zyl((0.82, -0.118, z), (0.82, -0.128, z), 0.026, 10, stahl, deckel=(False, True))
        teile.ebene(m, [(0.808, z - sz * 0.008), (0.832, z - sz * 0.008), (0.82, z + sz * 0.010)], dunkel, "y",
                    -0.129, -1)
    m.quader((0.73, -0.105, 1.55), (0.91, -0.10, 1.73), stahl, ohne="+y")
    teile.schrift(m, "3 OG", (0.82, -0.107, 1.64), 0.05, dunkel)
    # Kabine: Boden, Wände, Rückwand aus Holz mit Spiegel und Handlauf, Decke mit Licht
    yk0, yk1 = -0.01, 0.15
    m.rf("+z", 0.0, (-AZ_OX, AZ_OX), (yk0, yk1), dunkel)
    m.rf("-y", yk1, (-AZ_OX, AZ_OX), (0.0, AZ_OH), holz)
    m.rf("+y", yk1, (-X, X), (0.0, H), stein)
    for sx in (-1, 1):
        m.rf("-x" if sx > 0 else "+x", sx * AZ_OX, (yk0, yk1), (0.0, AZ_OH), stahl)
    m.rf("-z", AZ_OH, (-AZ_OX, AZ_OX), (yk0, yk1), stahl)
    m.rf("-z", AZ_OH - 0.002, (-0.40, 0.40), (0.02, 0.12), licht)
    m.rf("-y", yk1 - 0.002, (-0.36, 0.36), (1.00, 1.90), spiegel)
    m.stab((-0.46, yk1 - 0.04, 0.92), (0.46, yk1 - 0.04, 0.92), 0.03, 0.03, stahl, normale=(0.0, 1.0, 0.0))
    for x in (-0.42, 0.42):
        m.quader((x - 0.01, yk1 - 0.03, 0.91), (x + 0.01, yk1, 0.93), stahl, ohne="+y")
    # Rückseite oben und Seiten der Wand bis zur Kabinenrückwand schließen
    for sx in (-1, 1):
        m.rf("+x" if sx > 0 else "-x", sx * X, (-0.06, yk1), (0.0, H), stein)
    m.rf("+z", H, (-X, X), (-0.06, yk1), stein)
    m.punkt("aufzugtuer_fluegel", AZ_FLUEGEL[0])
    m.punkt("aufzugtuer_fluegel_2", AZ_FLUEGEL[1])


@modell("aufzugtuer_fluegel")
def aufzugtuer_fluegel(m):
    """Schiebeflügel aus geschliffenem Edelstahl, beidseitig gleich (für links und rechts): Gummidichtung an
    beiden Kanten, Trittschutzkante unten. Ursprung = Mitte der Unterkante."""
    stahl = M("metall", "#b8bbbd")
    dunkel = M("plastik", "#232528")
    w, d, h = 0.275, 0.015, AZ_OH
    m.quader((-w, -d, 0.0), (w, d, h), stahl, fase=0.003, kanten="z")
    for sy, seite in ((-1, "-y"), (1, "+y")):
        y = sy * (d + 0.0015)
        for xa, xb in ((-w, -w + 0.008), (w - 0.008, w)):
            m.rf(seite, y, (xa, xb), (0.0, h), dunkel)
        m.rf(seite, y, (-w + 0.008, w - 0.008), (0.10, 0.104), dunkel)
        m.rf(seite, y, (-w + 0.008, w - 0.008), (h - 0.06, h - 0.056), dunkel)
    m.drehpunkt((0.0, 0.0, 0.0))
