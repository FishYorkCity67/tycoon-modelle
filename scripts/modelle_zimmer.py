# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 1: Startzimmer (Raum, Tür, Fenster, Matratze, Campingkocher, Röhrenfernseher, Wäscheleine,
Pizzakarton).

Das Zimmer ist vorne (−Y) offen. Tür und Fenster sind eigene Modelle und sitzen über andockpunkte.json in den
Öffnungen der Rückwand: die Tür dreht um ihre Scharnierachse (Ursprung) ins Zimmer, das Fenster („hoch“) steht
mit seinem Ursprung auf dem Boden unter der Öffnung.
"""
import math

import bau
import teile
from bau import V, modell


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


# Maße des Zimmers (innen x ±1,80, Boden von y −1,66 bis zur Rückwand bei 1,54)
XI = 1.80
WAND = 0.12
Y_VORNE, Y_RUECK = -1.66, 1.54
H_RAUM, DECKE = 2.70, 0.12
TUER = (0.61, 1.49, 0.0, 2.06)            # Öffnung x0, x1, z0, z1
FENSTER = (-1.27, -0.25, 0.89, 2.21)
Y_WAND = Y_RUECK + WAND / 2               # Mitte der Rückwand
TUER_ANGEL = (0.62, Y_RUECK + 0.005, 0.0)  # Scharnierachse: linke Kante, Zimmerseite des Türblatts


@modell("startzimmer")
def startzimmer(m):
    wand = M("beton", "#b5ae9b")
    dreck = M("beton", "#857e6b")
    holz = M("holz", "#6b5240")
    dunkel = M("plastik", "#2b2926")
    birne = M("leuchtend", "#ffe2b0", emit=1.2)
    plakat = M("schild", "#ddd3bb")
    y_aussen = Y_RUECK + WAND
    # Boden: dunkle Unterlage, darauf Dielen mit Fugen
    m.rf("+z", 0.0, (-XI, XI), (Y_VORNE, Y_RUECK), dunkel)
    n = 24
    fuge = 0.006
    b = (2 * XI - (n + 1) * fuge) / n
    for i in range(n):
        x0 = -XI + fuge + i * (b + fuge)
        stoss = Y_VORNE + 0.4 + ((i * 7) % 11) / 11.0 * 2.2
        m.rf("+z", 0.004, (x0, x0 + b), (Y_VORNE, stoss - 0.003), holz)
        m.rf("+z", 0.004, (x0, x0 + b), (stoss + 0.003, Y_RUECK), holz)
    # Wände und Decke
    teile.wand(m, -XI - WAND, XI + WAND, Y_RUECK, y_aussen, 0.0, H_RAUM, [TUER, FENSTER], wand, oben=False)
    for sx in (-1, 1):
        xa, xb = sorted((sx * XI, sx * (XI + WAND)))
        m.quader((xa, Y_VORNE, 0.0), (xb, Y_RUECK, H_RAUM), wand, ohne="+y -z +z")
    m.quader((-XI - WAND, Y_VORNE, H_RAUM), (XI + WAND, y_aussen, H_RAUM + DECKE), wand)
    # Sockelleisten und Türzarge
    for sx in (-1, 1):
        xa, xb = sorted((sx * XI, sx * (XI - 0.015)))
        m.quader((xa, Y_VORNE, 0.0), (xb, Y_RUECK - 0.015, 0.06), holz, ohne="-z -y")
    for xa, xb in ((-XI, TUER[0] - 0.06), (TUER[1] + 0.06, XI)):
        m.quader((xa, Y_RUECK - 0.015, 0.0), (xb, Y_RUECK, 0.06), holz, ohne="-z +y")
    yz = (Y_RUECK - 0.015, Y_RUECK)
    m.quader((TUER[0] - 0.06, yz[0], 0.0), (TUER[0], yz[1], TUER[3] + 0.06), holz, ohne="-z +y")
    m.quader((TUER[1], yz[0], 0.0), (TUER[1] + 0.06, yz[1], TUER[3] + 0.06), holz, ohne="-z +y")
    m.quader((TUER[0], yz[0], TUER[3]), (TUER[1], yz[1], TUER[3] + 0.06), holz, ohne="+y")
    # Feuchte Flecken und Risse
    yw = Y_RUECK - 0.003
    teile.ebene(m, teile.fleck((-1.55, 2.48), 0.32, 8, 3, streck=(1.0, 0.6)), dreck, "y", yw, -1)
    teile.ebene(m, teile.fleck((1.70, 0.30), 0.10, 7, 5, streck=(1.0, 1.6)), dreck, "y", yw, -1)
    teile.ebene(m, teile.fleck((0.9, 0.2), 0.30, 8, 7, streck=(1.0, 0.55)), dreck, "x", XI - 0.003, -1)
    teile.ebene(m, teile.fleck((-0.6, 2.55), 0.40, 8, 9, streck=(1.0, 0.35)), dreck, "x", -XI + 0.003, 1)
    teile.riss(m, [(-0.18, 2.70), (-0.10, 2.52), (-0.16, 2.40), (-0.05, 2.25)], 0.012, dreck, "y", yw, -1)
    teile.riss(m, [(1.60, 2.70), (1.55, 2.45), (1.63, 2.30), (1.58, 2.12), (1.66, 1.95)], 0.012, dreck, "y", yw, -1)
    teile.riss(m, [(-1.20, 1.02), (-1.05, 1.20), (-1.12, 1.38), (-0.98, 1.55)], 0.01, dreck, "x", -XI + 0.003, 1)
    teile.riss(m, [(0.70, 2.70), (0.62, 2.48), (0.74, 2.30)], 0.01, dreck, "x", XI - 0.003, -1)
    # Schmutzrand über den Sockelleisten
    teile.ebene(m, [(-XI, 0.06), (TUER[0] - 0.06, 0.06), (TUER[0] - 0.06, 0.10), (-XI, 0.13)], dreck, "y", yw, -1)
    # zerrissenes Plakat an der linken Wand
    teile.ebene(m, [(-0.32, 1.30), (0.10, 1.30), (0.10, 1.74), (0.0, 1.90), (-0.32, 1.90)], plakat, "x",
                -XI + 0.003, 1)
    # Lichtschalter (Bakelit) neben der Tür und Steckdose rechts
    m.quader((TUER[1] + 0.12, Y_RUECK - 0.012, 1.02), (TUER[1] + 0.20, Y_RUECK, 1.10), dunkel, ohne="+y")
    m.quader((TUER[1] + 0.15, Y_RUECK - 0.02, 1.05), (TUER[1] + 0.17, Y_RUECK - 0.012, 1.07), plakat, ohne="+y")
    m.quader((XI - 0.012, 0.90, 0.28), (XI, 0.98, 0.36), dunkel, ohne="+x")
    # Glühbirne an der Decke
    m.zyl((0.0, 0.0, H_RAUM), (0.0, 0.0, 2.40), 0.004, 4, dunkel, deckel=(False, False))
    m.zyl((0.0, 0.0, 2.40), (0.0, 0.0, 2.34), 0.017, 8, dunkel)
    m.zyl((0.0, 0.0, 2.34), (0.0, 0.0, 2.315), 0.011, 8, birne, r1=0.016, deckel=(False, False))
    m.kugel((0.0, 0.0, 2.29), 0.03, 8, 4, birne, rz=0.032)
    # Tür und Fenster
    m.punkt("startzimmer_tuer", TUER_ANGEL)
    m.punkt("fenster_klebeband", ((FENSTER[0] + FENSTER[1]) / 2, Y_WAND, 0.0))


@modell("startzimmer_tuer")
def startzimmer_tuer(m):
    lack = M("lack", "#d8d0bc")
    fuellung = M("lack", "#c2b89f")
    griff = M("metall", "#8f8574")
    holz = M("holz", "#8a6a4a")
    x0, x1 = TUER_ANGEL[0], TUER_ANGEL[0] + 0.86
    y0, y1 = Y_RUECK + 0.005, Y_RUECK + 0.055
    z0, z1 = 0.01, 2.05
    m.quader((x0, y0, z0), (x1, y1, z1), lack, fase=0.004, kanten="y")
    # Füllungen auf beiden Seiten (zwei hohe, eine kurze)
    for yy, sg in ((y0, -1), (y1, 1)):
        for (fa, fb, ga, gb) in ((0.12, 0.74, 0.18, 0.92), (0.12, 0.74, 1.05, 1.92)):
            xa, xb = x0 + fa, x0 + fb
            ya, yb = sorted((yy, yy + sg * 0.006))
            m.quader((xa, ya, ga), (xb, yb, gb), fuellung, ohne=("+y" if sg < 0 else "-y"))
    # Drücker und Schlüsselloch auf beiden Seiten
    xg = x1 - 0.07
    for yy, sg in ((y0, -1), (y1, 1)):
        m.zyl((xg, yy, 1.05), (xg, yy + sg * 0.012, 1.05), 0.026, 8, griff)
        m.zyl((xg, yy + sg * 0.012, 1.05), (xg, yy + sg * 0.05, 1.05), 0.009, 6, griff)
        m.stab((xg + 0.004, yy + sg * 0.05, 1.05), (xg - 0.12, yy + sg * 0.055, 1.04), 0.02, 0.012, griff, fase=0.003)
        m.quader((xg - 0.006, min(yy, yy + sg * 0.003), 0.93), (xg + 0.006, max(yy, yy + sg * 0.003), 0.96), griff)
    # abgeplatzter Lack (Holz schaut durch) und ein Kratzer auf der oberen Füllung
    yv = y0 - 0.002
    teile.ebene(m, teile.fleck((x1 - 0.06, 0.78), 0.035, 6, 2), holz, "y", yv, -1)
    teile.ebene(m, teile.fleck((x0 + 0.30, 0.10), 0.06, 6, 4, streck=(1.0, 0.5)), holz, "y", yv, -1)
    teile.ebene(m, teile.fleck((x0 + 0.08, 1.60), 0.035, 5, 6), holz, "y", yv, -1)
    teile.riss(m, [(x0 + 0.30, 1.50), (x0 + 0.42, 1.44), (x0 + 0.55, 1.47)], 0.005, holz, "y", y0 - 0.008, -1)
    m.drehpunkt(TUER_ANGEL)


@modell("fenster_klebeband")
def fenster_klebeband(m):
    rahmen = M("lack", "#e2dccb")
    glas = M("glas", "#55626b")
    band = M("plastik", "#c9b98a")
    dunkel = M("plastik", "#2b2926")
    blech = M("metall", "#8d9397")
    bank = M("stein", "#a8a294")
    x0, x1, z0, z1 = -0.55, 0.55, 0.85, 2.25
    zb = 0.89                                    # Unterkante der Öffnung
    # Blendrahmen (8 cm, die äußeren 4 cm stecken in der Wand)
    m.sweep([(x0 + 0.04, 0.0, zb), (x1 - 0.04, 0.0, zb), (x1 - 0.04, 0.0, z1 - 0.04), (x0 + 0.04, 0.0, z1 - 0.04)],
            bau.rechteck(-0.04, -0.035, 0.04, 0.035), rahmen, normale=(0.0, 1.0, 0.0), zu=True)
    # Kreuz: senkrechter Pfosten und Kämpfer
    xi0, xi1, zi0, zi1 = x0 + 0.08, x1 - 0.08, zb + 0.04, z1 - 0.08
    zk = zi0 + 0.66 * (zi1 - zi0)
    m.quader((-0.03, -0.03, zi0), (0.03, 0.03, zi1), rahmen)
    m.quader((xi0, -0.03, zk - 0.03), (xi1, 0.03, zk + 0.03), rahmen, ohne="-x +x")
    # Scheiben (von beiden Seiten sichtbar)
    for (a, b_), (c, d) in (((xi0, -0.03), (zi0, zk - 0.03)), ((0.03, xi1), (zi0, zk - 0.03)),
                             ((xi0, -0.03), (zk + 0.03, zi1)), ((0.03, xi1), (zk + 0.03, zi1))):
        m.rf("-y", -0.004, (a, b_), (c, d), glas)
        m.rf("+y", 0.004, (a, b_), (c, d), glas)
    # Sprung in der linken unteren Scheibe, mit Klebeband überklebt
    yv = -0.007
    mx, mz = (xi0 - 0.03) / 2, (zi0 + zk) / 2
    for pfad in ([(mx, mz), (mx - 0.12, mz + 0.18), (mx - 0.16, mz + 0.30)],
                 [(mx, mz), (mx + 0.14, mz + 0.10), (mx + 0.19, mz + 0.24)],
                 [(mx, mz), (mx + 0.06, mz - 0.17), (mx + 0.03, mz - 0.30)],
                 [(mx, mz), (mx - 0.16, mz - 0.08)]):
        teile.riss(m, pfad, 0.005, dunkel, "y", yv, -1)
    for w in (35, -35):
        c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
        lg, br = 0.26, 0.025
        ecken = [(mx + c * u - s * v, mz + s * u + c * v) for u, v in ((-lg, -br), (lg, -br), (lg, br), (-lg, br))]
        teile.ebene(m, ecken, band, "y", yv - 0.002 - (0.001 if w < 0 else 0.0), -1)
    teile.ebene(m, [(xi0 + 0.02, zk - 0.07), (-0.05, zk - 0.07), (-0.05, zk - 0.035), (xi0 + 0.02, zk - 0.035)],
                band, "y", yv - 0.004, -1)
    # Griff (Olive) auf der Zimmerseite
    m.quader((0.03, -0.045, zk - 0.20), (0.045, -0.03, zk - 0.16), blech)
    m.quader((0.035, -0.06, zk - 0.19), (0.042, -0.045, zk - 0.11), blech)
    # Fensterbank innen (Stein), Blech außen; beide 1 cm über der Brüstung, damit nichts flackert
    m.quader((x0 - 0.02, -0.10, z0), (x1 + 0.02, -0.04, zb + 0.01), bank, fase=0.006, kanten="-y&+z")
    m.quader((x0 + 0.04, 0.04, zb - 0.015), (x1 - 0.04, 0.10, zb + 0.01), blech, ohne="-y")


@modell("matratze")
def matratze(m):
    bezug = M("stoff", "#d3c9b2")
    fleck = M("stoff", "#a99b7c")
    decke = M("stoff", "#4f5d6e")
    kissen = M("stoff", "#e2dccd")
    x0, x1, y0, y1, h = -0.45, 0.45, -1.0, 1.0, 0.17
    m.kissen(x0, y0, x1, y1, 0.0, h, 0.05, bezug, seg=2, wulst=0.012, boden=False)
    # Steppnähte und Flecken oben (2 mm über dem Bezug)
    for x in (-0.15, 0.15):
        m.rf("+z", h + 0.002, (x - 0.004, x + 0.004), (y0 + 0.08, y1 - 0.08), fleck)
    for y in (-0.6, -0.2, 0.2, 0.6):
        m.rf("+z", h + 0.002, (x0 + 0.08, x1 - 0.08), (y - 0.004, y + 0.004), fleck)
    teile.ebene(m, teile.fleck((0.12, -0.35), 0.16, 8, 2, streck=(1.0, 0.7)), fleck, "z", h + 0.002, 1)
    teile.ebene(m, teile.fleck((-0.25, 0.45), 0.09, 7, 5), fleck, "z", h + 0.002, 1)

    # zerknüllte Decke über der unteren Hälfte, rechts über die Kante hängend
    def hoehe(x, y):
        welle = 0.018 * math.sin(9.0 * x + 3.0 * y) + 0.012 * math.sin(5.0 * y - 4.0 * x + 1.0)
        return h + 0.05 + welle
    m.hoehenfeld(-0.47, -0.97, 0.50, 0.12, 8, 8, hoehe, decke, rand=lambda x, y: (0.04 if x > 0.45 else h - 0.02),
                 glatt=70)
    # umgeschlagene Kante oben
    m.kissen(-0.48, 0.06, 0.51, 0.20, h + 0.02, h + 0.09, 0.03, decke, seg=1, wulst=0.01)
    # Kopfkissen
    m.kissen(-0.30, 0.50, 0.28, 0.92, h, h + 0.11, 0.06, kissen, seg=2, wulst=0.02, kuppel=0.02)


@modell("campingkocher")
def campingkocher(m):
    kartusche = M("lack", "#2f5fa0")
    stahl = M("metall", "#4a4d50")
    alu = M("metall", "#b8bbbd")
    flamme = M("leuchtend", "#ffb54a", emit=1.5)
    schwarz = M("plastik", "#1e1d1c")
    etikett = M("lack", "#e9e5dc")
    # Gaskartusche mit Etikett-Band
    m.dreh([(0.0, 0.0), (0.054, 0.0), (0.056, 0.006), (0.056, 0.025), (0.056, 0.055), (0.052, 0.070), (0.030, 0.082),
            (0.0, 0.084)], 12, kartusche, mats=[kartusche, kartusche, kartusche, etikett, kartusche, kartusche, kartusche])
    # Ventil, Brennerkopf
    m.zyl((0.0, 0.0, 0.082), (0.0, 0.0, 0.098), 0.016, 8, stahl)
    m.zyl((0.012, 0.0, 0.090), (0.045, 0.0, 0.088), 0.006, 6, stahl)
    m.zyl((0.045, 0.0, 0.088), (0.060, 0.0, 0.088), 0.011, 8, schwarz)
    m.dreh([(0.0, 0.098), (0.022, 0.098), (0.030, 0.108), (0.030, 0.114), (0.0, 0.114)], 10, stahl)
    # Flammen im Kreis (kleine Kegel, leicht nach außen geneigt)
    for k in range(8):
        w = 2 * math.pi * k / 8
        c, s = math.cos(w), math.sin(w)
        m.zyl((0.025 * c, 0.025 * s, 0.112), (0.033 * c, 0.033 * s, 0.132), 0.006, 4, flamme, r1=0.0,
              deckel=(True, False), glatt=None)
    # Topfauflage: drei Arme
    for k in range(3):
        w = 2 * math.pi * k / 3 + 0.3
        c, s = math.cos(w), math.sin(w)
        m.sweep([(0.02 * c, 0.02 * s, 0.100), (0.075 * c, 0.075 * s, 0.112), (0.075 * c, 0.075 * s, 0.124)],
                bau.rechteck(-0.003, -0.003, 0.003, 0.003), stahl, normale=(-s, c, 0.0))
    # Topf mit Deckel und Stiel
    zt = 0.124
    m.dreh([(0.0, zt), (0.082, zt), (0.090, zt + 0.006), (0.090, zt + 0.092), (0.094, zt + 0.096),
            (0.088, zt + 0.096)], 12, alu)
    m.dreh([(0.090, zt + 0.096), (0.084, zt + 0.104), (0.040, zt + 0.110), (0.0, zt + 0.110)], 12, alu)
    m.zyl((0.0, 0.0, zt + 0.110), (0.0, 0.0, zt + 0.118), 0.012, 8, schwarz)
    m.stab((0.088, 0.0, zt + 0.08), (0.170, 0.0, zt + 0.09), 0.022, 0.012, schwarz, fase=0.004)


@modell("roehrenfernseher")
def roehrenfernseher(m):
    gehaeuse = M("plastik", "#5b5650")
    dunkel = M("plastik", "#26241f")
    bild = M("leuchtend", "#a9b5ad", emit=0.6)
    antenne = M("metall", "#a7acaf")
    deckchen = M("stoff", "#e6dfcf")
    band = M("plastik", "#c9b98a")
    b, h, t = 0.56, 0.44, 0.24
    y0 = -0.24
    # Gehäuse: Frontkasten, dahinter die verjüngte Bildröhre
    m.quader((-b / 2, y0, 0.0), (b / 2, y0 + t, h), gehaeuse, fase=0.012, kanten="y")
    y1, y2 = y0 + 0.40, y0 + 0.48
    hinten = [[(-0.25, y0 + t, 0.02), (0.25, y0 + t, 0.02), (0.25, y0 + t, 0.42), (-0.25, y0 + t, 0.42)],
              [(-0.17, y1, 0.08), (0.17, y1, 0.08), (0.17, y1, 0.36), (-0.17, y1, 0.36)],
              [(-0.11, y2, 0.12), (0.11, y2, 0.12), (0.11, y2, 0.32), (-0.11, y2, 0.32)]]
    m.loft(hinten, gehaeuse, deckel=(False, True))
    # Lüftungsschlitze auf der Schräge oben (2 mm über der Fläche)
    for i in range(5):
        x = -0.08 + i * 0.04
        pts = []
        for xx, yy in ((x - 0.008, y0 + 0.27), (x + 0.008, y0 + 0.27), (x + 0.008, y0 + 0.37), (x - 0.008, y0 + 0.37)):
            f = (yy - (y0 + t)) / (y1 - y0 - t)
            pts.append((xx, yy, 0.42 + (0.36 - 0.42) * f + 0.002))
        m.poly(pts, dunkel, (0.0, 0.35, 1.0))
    # Front: Rahmen, gewölbter Bildschirm, Bedienleiste
    yf = y0 - 0.002
    teile.ebene(m, [(-0.24, 0.07), (0.15, 0.07), (0.15, 0.40), (-0.24, 0.40)], dunkel, "y", yf, -1)

    def schirm_y(x, z):
        u, v = (x + 0.045) / 0.18, (z - 0.235) / 0.15
        return yf - 0.002 - 0.009 * max(0.0, 1.0 - 0.6 * (u * u + v * v))
    pts = []
    flaechen = []
    xs = [-0.225, -0.135, -0.045, 0.045, 0.135]
    zs = [0.085, 0.16, 0.235, 0.31, 0.385]
    for z in zs:
        for x in xs:
            pts.append((x, schirm_y(x, z), z))
    n = len(xs)
    for j in range(len(zs) - 1):
        for i in range(n - 1):
            a = j * n + i
            flaechen.append([a, a + 1, a + n + 1, a + n])
    m.netz(pts, flaechen, bild, glatt=60)
    # Sprünge im Bild: Bänder, die der Wölbung folgen
    for pfad in ([(-0.02, 0.27), (-0.09, 0.33), (-0.13, 0.38)], [(-0.02, 0.27), (0.06, 0.31), (0.12, 0.35)],
                 [(-0.02, 0.27), (0.01, 0.18), (-0.03, 0.10)], [(-0.02, 0.27), (-0.12, 0.22), (-0.20, 0.24)]):
        for k in range(len(pfad) - 1):
            (ax, az), (bx, bz) = pfad[k], pfad[k + 1]
            lg = math.hypot(bx - ax, bz - az)
            w = 0.003 * (1.0 - 0.4 * k)
            qx, qz = -(bz - az) / lg * w, (bx - ax) / lg * w
            ecken = [(ax - qx, az - qz), (bx - qx, bz - qz), (bx + qx, bz + qz), (ax + qx, az + qz)]
            m.poly([(x, schirm_y(x, z) - 0.002, z) for x, z in ecken], dunkel, (0.0, -1.0, 0.0))
    # Knöpfe und Lautsprecher rechts
    for z in (0.33, 0.26):
        m.zyl((0.205, y0 + 0.002, z), (0.205, y0 - 0.016, z), 0.016, 8, dunkel)
    for i in range(4):
        z = 0.10 + i * 0.025
        teile.ebene(m, [(0.17, z), (0.24, z), (0.24, z + 0.01), (0.17, z + 0.01)], dunkel, "y", yf, -1)
    # Klebeband über einen Riss im Gehäuse
    teile.ebene(m, [(0.16, 0.405), (0.27, 0.37), (0.275, 0.39), (0.165, 0.425)], band, "y", yf, -1)
    # Häkeldeckchen und Zimmerantenne
    zo = h
    ym = y0 + 0.12
    teile.ebene(m, [(0.11 * math.cos(2 * math.pi * k / 10), ym + 0.09 * math.sin(2 * math.pi * k / 10))
                    for k in range(10)], deckchen, "z", zo + 0.002, 1)
    m.dreh([(0.0, zo + 0.003), (0.05, zo + 0.003), (0.045, zo + 0.025), (0.02, zo + 0.04), (0.0, zo + 0.042)], 8,
           dunkel, M=bau.T(0.0, ym, 0.0))
    m.zyl((0.0, ym, zo + 0.035), (-0.27, ym + 0.04, zo + 0.34), 0.004, 4, antenne, deckel=(False, True))
    m.zyl((0.0, ym, zo + 0.035), (0.13, ym + 0.02, zo + 0.25), 0.004, 4, antenne, deckel=(False, False))
    m.zyl((0.13, ym + 0.02, zo + 0.25), (0.27, ym - 0.04, zo + 0.31), 0.004, 4, antenne, deckel=(False, True))


@modell("waescheleine")
def waescheleine(m):
    leine = M("stoff", "#d6d1c5")
    shirt = M("stoff", "#6a84a0")
    tuch = M("stoff", "#b5603f")
    dunkel = M("stoff", "#3c414a")
    klammer = M("plastik", "#3f7a4d")
    haken = M("metall", "#8d9397")
    zl = 1.95
    xa, xe = -1.17, 1.17

    def z_leine(x):
        return zl - 0.035 * (1.0 - (x / xe) ** 2)
    # Haken an beiden Enden (Platte, Haken)
    for sx in (-1, 1):
        x = sx * 1.195
        m.quader((x - 0.005, -0.03, zl - 0.04), (x + 0.005, 0.03, zl + 0.02), haken)
        m.sweep([(x, 0.0, zl), (sx * 1.16, 0.0, zl), (sx * 1.16, 0.0, zl + 0.02)],
                bau.rechteck(-0.004, -0.004, 0.004, 0.004), haken, normale=(0.0, 1.0, 0.0))
    pfad = [(x, 0.0, z_leine(x)) for x in [xa + (xe - xa) * i / 6 for i in range(7)]]
    m.rohr(pfad, 0.003, 4, leine, deckel=(True, True), glatt=None)

    def stoffteil(umriss, mat):
        """Flaches Wäschestück (Umriss in x/z), 6 mm dick."""
        bau.platte3d(m, [(x, 0.0, z) for x, z in umriss], 0.006, mat, oben=(0.0, -1.0, 0.0))

    def klammern(x):
        z = z_leine(x)
        m.quader((x - 0.006, -0.008, z - 0.05), (x + 0.006, 0.008, z + 0.012), klammer)
    # T-Shirt mit Ärmeln und dunklem Halsausschnitt
    xs, zt = -0.62, z_leine(-0.62) - 0.005
    stoffteil([(xs - 0.24, zt - 0.56), (xs + 0.24, zt - 0.56), (xs + 0.24, zt), (xs - 0.24, zt)], shirt)
    stoffteil([(xs - 0.24, zt - 0.03), (xs - 0.24, zt - 0.19), (xs - 0.36, zt - 0.14), (xs - 0.33, zt - 0.03)], shirt)
    stoffteil([(xs + 0.24, zt - 0.19), (xs + 0.24, zt - 0.03), (xs + 0.33, zt - 0.03), (xs + 0.36, zt - 0.14)], shirt)
    teile.ebene(m, [(xs - 0.07, zt - 0.001), (xs + 0.07, zt - 0.001), (xs + 0.04, zt - 0.06), (xs - 0.04, zt - 0.06)],
                dunkel, "y", -0.005, -1)
    klammern(xs - 0.2)
    klammern(xs + 0.2)
    # Handtuch mit zwei Streifen
    xh = 0.05
    zh = z_leine(xh) - 0.004
    stoffteil([(xh - 0.25, zh - 0.79), (xh + 0.25, zh - 0.775), (xh + 0.25, zh), (xh - 0.25, zh)], tuch)
    for zz in (zh - 0.69, zh - 0.73):
        teile.ebene(m, [(xh - 0.25, zz), (xh + 0.25, zz + 0.006), (xh + 0.25, zz + 0.024), (xh - 0.25, zz + 0.018)],
                    leine, "y", -0.005, -1)
    klammern(xh - 0.22)
    klammern(xh + 0.22)
    # Socken und Boxershorts
    for x, mat in ((0.48, leine), (0.60, dunkel)):
        z = z_leine(x) - 0.004
        stoffteil([(x - 0.04, z - 0.24), (x + 0.04, z - 0.24), (x + 0.04, z), (x - 0.04, z)], mat)
        stoffteil([(x - 0.04, z - 0.24), (x + 0.04, z - 0.24), (x + 0.07, z - 0.31), (x - 0.02, z - 0.31)], mat)
        klammern(x)
    xb = 0.90
    zb_ = z_leine(xb) - 0.004
    stoffteil([(xb - 0.17, zb_ - 0.18), (xb + 0.17, zb_ - 0.18), (xb + 0.17, zb_), (xb - 0.17, zb_)], dunkel)
    for sx in (-1, 1):
        stoffteil([(xb + sx * 0.17, zb_ - 0.18), (xb + sx * 0.02, zb_ - 0.18), (xb + sx * 0.03, zb_ - 0.33),
                   (xb + sx * 0.17, zb_ - 0.31)], dunkel)
    teile.ebene(m, [(xb - 0.17, zb_), (xb + 0.17, zb_), (xb + 0.17, zb_ - 0.035), (xb - 0.17, zb_ - 0.035)], shirt, "y",
                -0.005, -1)
    klammern(xb - 0.13)
    klammern(xb + 0.13)


@modell("pizzakarton")
def pizzakarton(m):
    pappe = M("holz", "#b08a5a")
    fett = M("holz", "#8f6c43")
    teig = M("essen", "#d9a84e")
    tomate = M("essen", "#b8402c")
    kaese = M("essen", "#e8c96a")
    druck = M("lack", "#a83a2e")
    a = 0.165
    d = 0.008
    hb = 0.038
    # Unterteil: Boden und vier Wände
    m.quader((-a, -a, 0.0), (a, a, 0.003), pappe)
    for (p, q) in (((-a, -a, 0.0), (a, -a + d, hb)), ((-a, a - d, 0.0), (a, a, hb)),
                   ((-a, -a + d, 0.0), (-a + d, a - d, hb)), ((a - d, -a + d, 0.0), (a, a - d, hb))):
        m.quader(p, q, pappe, ohne="-z")
    teile.ebene(m, teile.fleck((0.07, 0.06), 0.05, 7, 3), fett, "z", 0.005, 1)
    teile.ebene(m, teile.fleck((-0.10, -0.08), 0.035, 6, 8), fett, "z", 0.005, 1)
    # Deckel: hinten am Scharnier, offen (leicht nach hinten gekippt)
    w = math.radians(95.0)
    c, s = math.cos(w), math.sin(w)

    def deckel_punkt(u, v, n=0.0):
        """u: quer (x), v: entlang des Deckels vom Scharnier, n: aus der Deckelfläche (Innenseite = −)."""
        return (u, a - v * c + n * s, hb + v * s + n * c)
    L = 2 * a
    ecken = [deckel_punkt(-a, 0.0), deckel_punkt(a, 0.0), deckel_punkt(a, L), deckel_punkt(-a, L)]
    bau.platte3d(m, ecken, 0.004, pappe, oben=(0.0, 1.0, 0.0))
    # Druck außen auf dem Deckel (Kreis und zwei Balken), 2 mm über der Pappe
    n_out = 0.004
    kreis = [deckel_punkt(0.05 * math.cos(2 * math.pi * k / 10), 0.20 + 0.05 * math.sin(2 * math.pi * k / 10), n_out)
             for k in range(10)]
    m.poly(kreis, druck, (0.0, s, c))
    for v0 in (0.08, 0.11):
        q = [deckel_punkt(-0.10, v0, n_out), deckel_punkt(0.10, v0, n_out), deckel_punkt(0.10, v0 + 0.018, n_out),
             deckel_punkt(-0.10, v0 + 0.018, n_out)]
        m.poly(q, druck, (0.0, s, c))
    # Fettfleck innen am Deckel
    fl = [deckel_punkt(0.04 + 0.05 * math.cos(2 * math.pi * k / 7), 0.12 + 0.04 * math.sin(2 * math.pi * k / 7),
                       -0.004) for k in range(7)]
    m.poly(fl, fett, (0.0, -s, -c))
    # zwei Stücke Pizza (Dreiecke mit Rand, Belag)
    zp = 0.004
    for (cx, cy, rot) in ((-0.02, -0.02, 200.0), (0.05, 0.04, 280.0)):
        r = math.radians(rot)
        spitze = (cx, cy)
        l1 = (cx + 0.125 * math.cos(r - 0.33), cy + 0.125 * math.sin(r - 0.33))
        l2 = (cx + 0.125 * math.cos(r + 0.33), cy + 0.125 * math.sin(r + 0.33))
        bau.platte3d(m, [(spitze[0], spitze[1], zp + 0.004), (l1[0], l1[1], zp + 0.004), (l2[0], l2[1], zp + 0.004)],
                     0.008, teig, oben=(0.0, 0.0, 1.0))
        teile.ebene(m, [(spitze[0] + (l1[0] - spitze[0]) * 0.08 + (l2[0] - spitze[0]) * 0.04,
                         spitze[1] + (l1[1] - spitze[1]) * 0.08 + (l2[1] - spitze[1]) * 0.04),
                        (spitze[0] + (l1[0] - spitze[0]) * 0.86, spitze[1] + (l1[1] - spitze[1]) * 0.86),
                        (spitze[0] + (l2[0] - spitze[0]) * 0.86, spitze[1] + (l2[1] - spitze[1]) * 0.86)],
                    kaese, "z", zp + 0.010, 1)
        m.stab((l1[0], l1[1], zp + 0.009), (l2[0], l2[1], zp + 0.009), 0.016, 0.012, teig, fase=0.004)
        for f in (0.35, 0.62):
            px = spitze[0] + ((l1[0] + l2[0]) / 2 - spitze[0]) * f
            py = spitze[1] + ((l1[1] + l2[1]) / 2 - spitze[1]) * f
            teile.ebene(m, [(px + 0.014 * math.cos(2 * math.pi * k / 6), py + 0.014 * math.sin(2 * math.pi * k / 6))
                            for k in range(6)], tomate, "z", zp + 0.012, 1)
    # Krümel
    for (x, y) in ((0.10, -0.10), (0.12, 0.09), (-0.12, 0.10)):
        m.quader((x - 0.006, y - 0.004, 0.003), (x + 0.006, y + 0.004, 0.009), teig)
