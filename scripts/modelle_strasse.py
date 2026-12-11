# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 1: Straße im Armenviertel.

Gebäude sind Stockwerk-Stücke (Art „stock“): Grundfläche genau B × T um den Ursprung, die Fassade liegt bei
y = −T/2 und schaut nach −Y. Das Spiel stapelt: Erdgeschoss bei 0, jedes Obergeschoss 3 m höher, oben das Dach.
Erd- und Obergeschosse haben weder Boden noch Decke; erst das Dach schließt oben ab. Fenster: Glas vor einer
dunklen Rückwand, leuchtende Fenster ohne Glas (teile.fenster_vorne). Die Rückwand der Geschosse liegt 2 cm
hinter der Grenze, damit die aufgesetzten Rückfenster genau auf ihr enden. Das Fallrohr des Altbaus läuft an
derselben Stelle durch alle Stücke.
"""
import math

import bau
import teile
from bau import modell


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


def schuessel(m, M_, mat, lnb_mat, seg=8):
    """Satellitenschüssel; lokal: Rückseite im Ursprung, Öffnung nach +Z, Arm unten (−Y)."""
    with m.trafo(M_):
        m.dreh([(0.0, 0.0), (0.15, 0.012), (0.27, 0.048), (0.27, 0.060), (0.15, 0.025), (0.0, 0.013)], seg, mat,
               glatt=60)
        m.stab((0.0, -0.22, 0.06), (0.0, -0.02, 0.33), 0.018, 0.018, mat)
        m.quader((-0.03, -0.05, 0.31), (0.03, 0.01, 0.39), lnb_mat)


def graffiti_blasen(m, blasen, rand_mat, farb_mat, achse, wert, richtung, rand=0.04):
    """Bubble-Graffiti: je Blase ein dunkler Umriss und die Füllung 12 mm davor (blasen = [(u, v, r, seed)])."""
    for u, v, r, s in blasen:
        teile.ebene(m, teile.fleck((u, v), r + rand, n=8, seed=s, zack=0.25, streck=(0.8, 1.0)), rand_mat, achse,
                    wert, richtung)
        teile.ebene(m, teile.fleck((u, v), r, n=8, seed=s, zack=0.25, streck=(0.8, 1.0)), farb_mat, achse,
                    wert + richtung * 0.012, richtung)


# ------------------------------------------------------------------------------
# Altbau (8 × 8 m, Stockwerk 3 m)
# ------------------------------------------------------------------------------

AB, AT, AH = 8.0, 8.0, 3.0
AY = -AT / 2                   # Fassadenebene
AD = 0.30                      # Dicke der Fassadenwand
AHI = AT / 2 - 0.02            # Rückwand der Geschosse
ROHR = (3.78, AY - 0.075)      # Fallrohr (x, y), Radius 0,05
OG_ACHSEN = (-2.85, -0.95, 0.95, 2.85)


def altbau_mats():
    mt = {"wand": M("beton", "#c2ab84"), "dunkel": M("stein", "#4c4742"), "rahmen": M("metall", "#8f9294"),
          "glas": M("glas", "#43525b"), "licht": M("leuchtend", "#ffd49a", emit=0.8)}
    mt["bank"] = mt["dunkel"]
    return mt


def altbau_huelle(m, mt, loecher):
    """Fassadenwand mit Öffnungen, glatte Seiten- und Rückwand; ohne Boden und Decke."""
    teile.wand(m, -AB / 2, AB / 2, AY, AY + AD, 0.0, AH, loecher, mt["wand"], oben=False, unten=False)
    m.rf("-x", -AB / 2, (AY + AD, AHI), (0.0, AH), mt["wand"])
    m.rf("+x", AB / 2, (AY + AD, AHI), (0.0, AH), mt["wand"])
    m.rf("+y", AHI, (-AB / 2, AB / 2), (0.0, AH), mt["wand"])


def fallrohr(m, mat, z0, z1, schellen):
    x, y = ROHR
    m.zyl((x, y, z0), (x, y, z1), 0.05, 6, mat, deckel=(False, False))
    for z in schellen:
        m.zyl((x, y, z), (x, y, z + 0.04), 0.062, 6, mat)
        m.quader((x - 0.012, AY - 0.03, z + 0.01), (x + 0.012, AY, z + 0.03), mat, ohne="+y")


def rueckfenster(m, mt, xs, za, zb, breite, licht=()):
    for i, x in enumerate(xs):
        teile.fenster_flach(m, "+y", AHI, (x - breite / 2, x + breite / 2), (za, zb), mt, licht=(i in licht))


@modell("altbau_eg")
def altbau_eg(m):
    mt = altbau_mats()
    wand, dunkel, rahmen, glas, licht = mt["wand"], mt["dunkel"], mt["rahmen"], mt["glas"], mt["licht"]
    farbe = M("lack", "#c04a72")                       # Graffiti
    laden = (-3.55, -0.85, 0.0, 2.30)
    fen = (-0.10, 1.10, 0.95, 2.35)
    tuer = (2.05, 3.25, 0.15, 2.55)
    altbau_huelle(m, mt, [laden, fen, tuer])
    # Sockel aus dunklem Stein
    for xa, xb in ((-AB / 2, laden[0]), (laden[1], tuer[0]), (tuer[1], AB / 2)):
        m.quader((xa, AY - 0.03, 0.0), (xb, AY, 0.45), dunkel, fase=0.01, kanten="-y&+z", ohne="-z +y")
    # Geschlossener Laden: Rollladen mit Führungsschienen und Kasten, altes Schild mit fehlendem Buchstaben
    ys = AY + 0.10
    m.rf("-y", ys, (laden[0], laden[1]), (0.0, laden[3]), rahmen)
    for i in range(1, 23):
        z = 0.10 * i
        m.rf("-y", ys - 0.012, (laden[0] + 0.05, laden[1] - 0.05), (z - 0.007, z), dunkel)
    m.quader((laden[0], AY + 0.03, 0.0), (laden[0] + 0.05, ys, laden[3]), rahmen, ohne="-z +y +z -x")
    m.quader((laden[1] - 0.05, AY + 0.03, 0.0), (laden[1], ys, laden[3]), rahmen, ohne="-z +y +z +x")
    m.quader((laden[0] - 0.05, AY - 0.12, laden[3]), (laden[1] + 0.05, AY, laden[3] + 0.22), rahmen, fase=0.02,
             kanten="-y&+z", ohne="+y")
    lm = (laden[0] + laden[1]) / 2
    m.quader((laden[0] - 0.10, AY - 0.06, 2.55), (laden[1] + 0.10, AY, 2.78), rahmen, ohne="+y")
    teile.schrift(m, "IMB SS", (lm, AY - 0.072, 2.665), 0.14, dunkel)
    # Fenster mit Gitter
    teile.fenster_vorne(m, *fen, AY, 0.14, mt, spalten=2, oberlicht=0.40)
    for i in range(5):
        x = fen[0] + 0.12 + i * (fen[1] - fen[0] - 0.24) / 4
        m.zyl((x, AY + 0.05, fen[2]), (x, AY + 0.05, fen[3]), 0.011, 4, rahmen, deckel=(False, False))
    for z in (fen[2] + 0.30, fen[3] - 0.30):
        m.quader((fen[0], AY + 0.04, z - 0.02), (fen[1], AY + 0.06, z + 0.02), rahmen, ohne="-x +x")
    # Haustür: zwei Flügel (unten Füllung, oben Glas), darüber ein leuchtendes Oberlicht (Treppenhaus)
    xa, xb, za, zb = tuer
    yt = AY + 0.12
    zo = za + 2.10
    xm = (xa + xb) / 2
    m.rf("-y", yt, (xa, xb), (zo, zb), licht)
    m.rf("-y", yt, (xa, xb), (za, zo), dunkel)
    for x0, x1 in ((xa + 0.05, xm - 0.025), (xm + 0.025, xb - 0.05)):
        m.rf("-y", yt - 0.010, (x0, x1), (za + 0.05, za + 0.95), rahmen)
        m.rf("-y", yt - 0.010, (x0, x1), (za + 1.05, zo - 0.05), glas)
    yf = yt - 0.022
    for a, b in (((xa, xb), (zo - 0.05, zo + 0.03)), ((xa, xa + 0.05), (za, zo - 0.05)),
                 ((xb - 0.05, xb), (za, zo - 0.05)), ((xm - 0.025, xm + 0.025), (za, zo - 0.05)),
                 ((xa + 0.05, xm - 0.025), (za, za + 0.05)), ((xm + 0.025, xb - 0.05), (za, za + 0.05)),
                 ((xa + 0.05, xm - 0.025), (za + 0.95, za + 1.05)), ((xm + 0.025, xb - 0.05), (za + 0.95, za + 1.05)),
                 ((xa, xa + 0.05), (zo + 0.03, zb - 0.04)), ((xb - 0.05, xb), (zo + 0.03, zb - 0.04)),
                 ((xa, xb), (zb - 0.04, zb))):
        m.rf("-y", yf, a, b, rahmen)
    m.quader((xm - 0.13, yf - 0.05, za + 1.00), (xm - 0.04, yf, za + 1.03), dunkel)
    m.quader((xa - 0.10, AY - 0.34, 0.0), (xb + 0.10, AY, za), dunkel, fase=0.01, kanten="-y&+z", ohne="-z +y")
    # Lampe über der Tür, Klingelschild, Hausnummer
    lx = xb + 0.25
    m.quader((lx - 0.02, AY - 0.10, 2.38), (lx + 0.02, AY, 2.41), dunkel, ohne="+y -y")
    m.quader((lx - 0.08, AY - 0.20, 2.28), (lx + 0.08, AY - 0.10, 2.42), dunkel, ohne="-y")
    m.rf("-y", AY - 0.20, (lx - 0.08, lx + 0.08), (2.28, 2.42), licht)
    m.quader((xb + 0.06, AY - 0.03, 1.20), (xb + 0.16, AY, 1.50), rahmen, ohne="+y")
    for k in range(3):
        z = 1.26 + k * 0.08
        m.rf("-y", AY - 0.042, (xb + 0.09, xb + 0.13), (z, z + 0.035), dunkel)
    m.quader((xm - 0.09, AY - 0.02, 2.62), (xm + 0.09, AY, 2.77), rahmen, ohne="+y")
    teile.schrift(m, "7", (xm, AY - 0.032, 2.695), 0.10, dunkel)
    # Gurtgesims zum Obergeschoss
    gesims = [(0.0, 0.0), (-0.04, 0.0), (-0.04, 0.05), (-0.11, 0.12), (-0.11, 0.16), (-0.08, 0.18), (0.0, 0.18)]
    m.sweep([(-AB / 2, AY, 2.82), (AB / 2, AY, 2.82)], gesims, wand, normale=(0.0, 0.0, 1.0), offen=True)
    # Fallrohr: unten das gusseiserne Standrohr
    x, y = ROHR
    m.zyl((x, y, 0.0), (x, y, 0.80), 0.06, 6, dunkel, deckel=(False, True))
    fallrohr(m, rahmen, 0.78, AH, (1.40, 2.40))
    # Graffiti: Blasen auf dem Rollladen, Tags auf Putz und Sockel
    graffiti_blasen(m, [(-3.05, 1.05, 0.34, 3), (-2.45, 1.12, 0.36, 5), (-1.85, 1.00, 0.33, 7)], dunkel, farbe,
                    "y", ys - 0.024, -1)
    teile.riss(m, [(1.35, 1.10), (1.50, 1.45), (1.62, 1.12), (1.78, 1.50), (1.90, 1.20)], 0.035, farbe, "y",
               AY - 0.012, -1)
    teile.riss(m, [(-0.60, 0.12), (-0.45, 0.36), (-0.30, 0.10), (-0.12, 0.34), (0.05, 0.16), (0.25, 0.30)], 0.03,
               farbe, "y", AY - 0.042, -1)
    teile.riss(m, [(-3.98, 1.62), (-3.88, 1.95), (-3.80, 1.66), (-3.70, 1.98)], 0.03, dunkel, "y", AY - 0.012, -1)
    # Putzrisse, abgeplatzter Putz, alte Telefonleitung
    teile.riss(m, [(1.12, 2.36), (1.20, 2.50), (1.16, 2.62), (1.27, 2.79)], 0.012, dunkel, "y", AY - 0.010, -1)
    teile.riss(m, [(-3.85, 0.55), (-3.74, 0.85), (-3.80, 1.10), (-3.66, 1.42)], 0.012, dunkel, "y", AY - 0.010, -1)
    for (u, v), r, s in (((0.48, 0.70), 0.07, 4), ((0.66, 0.62), 0.05, 6)):
        teile.ebene(m, teile.fleck((u, v), r, n=7, seed=s, zack=0.45, streck=(1.6, 0.8)), dunkel, "y",
                    AY - 0.010, -1)
    m.rohr([(laden[1] + 0.10, AY - 0.012, 2.72), (-0.40, AY - 0.012, 2.795), (1.95, AY - 0.012, 2.795),
            (1.95, AY - 0.012, 1.70)], 0.008, 4, dunkel, glatt=None, deckel=(False, True))
    rueckfenster(m, mt, (-2.6, 0.0, 2.6), 1.00, 2.40, 1.0, licht=(1,))


@modell("altbau_og")
def altbau_og(m):
    mt = altbau_mats()
    wand, dunkel, rahmen = mt["wand"], mt["dunkel"], mt["rahmen"]
    gruen = M("pflanze", "#5d7a3c")
    za, zb, hb = 0.80, 2.50, 0.55
    loecher = [(x - hb, x + hb, za, zb) for x in OG_ACHSEN]
    altbau_huelle(m, mt, loecher)
    for i, (xa, xb, _, _) in enumerate(loecher):
        teile.fenster_vorne(m, xa, xb, za, zb, AY, 0.14, mt, spalten=2, oberlicht=0.42, licht=(i == 1))
        # Faschen um das Fenster und eine kleine Verdachung darüber
        m.quader((xa - 0.10, AY - 0.025, za - 0.06), (xa, AY, zb + 0.10), wand, ohne="+y +z")
        m.quader((xb, AY - 0.025, za - 0.06), (xb + 0.10, AY, zb + 0.10), wand, ohne="+y +z")
        m.quader((xa, AY - 0.025, zb), (xb, AY, zb + 0.10), wand, ohne="+y -x +x +z")
        m.quader((xa - 0.16, AY - 0.08, zb + 0.10), (xb + 0.16, AY, zb + 0.20), wand, fase=0.025, kanten="-y&+z",
                 ohne="+y")
    band = [(0.0, 0.0), (-0.05, 0.02), (-0.05, 0.09), (0.0, 0.11)]
    m.sweep([(-AB / 2, AY, 0.58), (AB / 2, AY, 0.58)], band, wand, normale=(0.0, 0.0, 1.0), offen=True)
    fallrohr(m, rahmen, 0.0, AH, (0.90, 2.20))
    # Blumenkasten vor dem dritten Fenster
    xa, xb = loecher[2][0], loecher[2][1]
    m.quader((xa + 0.02, AY - 0.25, za - 0.03), (xb - 0.02, AY - 0.06, za + 0.15), dunkel, fase=0.01, kanten="+z")
    for x in (xa + 0.15, xb - 0.15):
        m.quader((x - 0.01, AY - 0.22, za - 0.07), (x + 0.01, AY, za - 0.03), rahmen, ohne="+y +z")
    for k, x in enumerate((xa + 0.16, xa + 0.42, xa + 0.68, xa + 0.94)):
        m.kugel((x, AY - 0.16, za + 0.17), 0.11, 6, 3, gruen, rz=0.08 + 0.03 * (k % 2), glatt=None)
    # Satellitenschüssel zwischen drittem und viertem Fenster
    schuessel(m, bau.T(1.90, AY - 0.36, 1.86) @ bau.R(-18.0, 'Z') @ bau.R(68.0, 'X'), rahmen, dunkel)
    m.stab((1.90, AY, 1.78), (1.90, AY - 0.33, 1.82), 0.04, 0.04, rahmen)
    # Riss und abgeplatzter Putz
    teile.riss(m, [(-2.05, 1.40), (-1.95, 1.75), (-2.00, 2.05), (-1.88, 2.42), (-1.92, 2.75)], 0.013, dunkel, "y",
               AY - 0.010, -1)
    for (u, v), r, s in (((-3.78, 1.32), 0.07, 9), ((-3.66, 1.20), 0.045, 2), ((-3.84, 1.14), 0.035, 5)):
        teile.ebene(m, teile.fleck((u, v), r, n=7, seed=s, zack=0.45, streck=(1.5, 0.8)), dunkel, "y",
                    AY - 0.010, -1)
    rueckfenster(m, mt, OG_ACHSEN, 0.85, 2.35, 1.0, licht=(2,))


@modell("altbau_dach")
def altbau_dach(m):
    mt = altbau_mats()
    wand, dunkel, rahmen = mt["wand"], mt["dunkel"], mt["rahmen"]
    ziegel = M("keramik", "#8c4a38")
    ZF, DICKE, D = 4.60, 0.20, 0.03          # Firsthöhe, Dachstärke, Stufe der Ziegelreihen
    YV = AY - 0.15                           # Traufe vorne (hinten endet das Dach bündig bei +T/2)
    ZR = 0.34                                # Unterkante der Dachrinne

    def zd(y):
        return ZF - abs(y)

    def reihen(y0, y1, n):
        pts = []
        for i in range(n):
            ya = y0 + (y1 - y0) * i / n
            yb = y0 + (y1 - y0) * (i + 1) / n
            pts += [(ya, zd(ya) + D), (yb, zd(yb))]
        return pts

    NV = 14
    vorne = reihen(YV, 0.0, NV)
    hinten = list(reversed(reihen(AT / 2, 0.0, 13)))[1:]
    profil = [(AY, zd(AY) - DICKE), (YV, zd(YV) - DICKE)] + vorne + hinten + [(AT / 2, zd(AT / 2) - DICKE)]
    mats = [dunkel, dunkel] + [ziegel] * (len(profil) - 4) + [wand, wand]
    m.sweep([(-AB / 2, 0.0, 0.0), (AB / 2, 0.0, 0.0)], profil, ziegel, normale=(0.0, 0.0, 1.0), offen=True,
            deckel=(False, False), mats=mats)
    # Giebel: Mauer bis unter das Dach, darüber das Dach im Schnitt
    giebel = [(AY, 0.0), (AT / 2, 0.0), (AT / 2, zd(AT / 2) - DICKE), (0.0, ZF - DICKE), (AY, zd(AY) - DICKE)]
    rand = profil[1:] + [(0.0, ZF - DICKE)]       # ohne den ersten Punkt: der läge auf der Kante zum First
    for x, s in ((-AB / 2, -1), (AB / 2, 1)):
        teile.ebene(m, giebel, wand, "x", x, s)
        teile.ebene(m, rand, ziegel, "x", x, s)
    # Kniestock vorne und hinten
    m.rf("-y", AY, (-AB / 2, AB / 2), (0.0, zd(AY) - DICKE), wand)
    m.rf("+y", AT / 2, (-AB / 2, AB / 2), (0.0, zd(AT / 2) - DICKE), wand)
    # First, Schneefanggitter
    m.rohr([(-AB / 2, 0.0, ZF), (AB / 2, 0.0, ZF)], 0.075, 6, ziegel, deckel=(True, True), glatt=None)
    yg = YV + (0.0 - YV) * 1.2 / NV
    m.rohr([(-AB / 2, yg, zd(yg) + 0.08), (AB / 2, yg, zd(yg) + 0.08)], 0.014, 4, rahmen, deckel=(True, True),
           glatt=None)
    for x in (-3.4, -1.7, 0.0, 1.7, 3.4):
        m.stab((x, yg, zd(yg) + 0.01), (x, yg, zd(yg) + 0.09), 0.02, 0.012, rahmen, normale=(1.0, 0.0, 0.0),
               deckel=(False, True))
    # Dachrinne mit Fallrohr
    rinne = [(-0.01, 0.10), (-0.01, 0.03), (-0.04, 0.0), (-0.10, 0.0), (-0.13, 0.03), (-0.13, 0.11),
             (-0.115, 0.11), (-0.115, 0.04), (-0.095, 0.018), (-0.045, 0.018), (-0.025, 0.04), (-0.025, 0.10)]
    m.sweep([(-AB / 2, YV, ZR), (AB / 2, YV, ZR)], rinne, rahmen, normale=(0.0, 0.0, 1.0))
    x, y = ROHR
    m.rohr([(x, YV - 0.07, ZR + 0.01), (x, YV - 0.07, 0.22), (x, y, 0.075), (x, y, 0.0)], 0.05, 6, rahmen,
           glatt=None)
    # Zwei Gauben in den Achsen der Obergeschossfenster, die rechte mit Licht
    for xc, hell in ((-0.95, False), (0.95, True)):
        yg_, zg0, zg1 = -3.45, 0.95, 2.70
        teile.wand(m, xc - 0.65, xc + 0.65, yg_, yg_ + 0.12, zg0, zg1, [(xc - 0.40, xc + 0.40, 1.35, 2.35)], wand,
                   oben=False, links=False, rechts=False)
        teile.fenster_vorne(m, xc - 0.40, xc + 0.40, 1.35, 2.35, yg_, 0.09, mt, spalten=2, licht=hell, bank=0.04)
        for s in (-1, 1):
            wange = [(yg_, zg0), (-1.25, zg0), (-1.25, 3.16), (yg_, zg1)]
            teile.ebene(m, wange, rahmen, "x", xc + s * 0.65, s)
        bau.platte3d(m, [(xc - 0.74, -3.62, 2.655), (xc + 0.74, -3.62, 2.655), (xc + 0.74, -1.20, 3.165),
                         (xc - 0.74, -1.20, 3.165)], 0.05, rahmen, oben=(0.0, 0.0, 1.0))
    # Schornstein, alte Fernsehantenne
    m.quader((2.15, 0.10, 3.80), (2.65, 0.60, 4.92), wand, ohne="-z")
    m.quader((2.10, 0.05, 4.92), (2.70, 0.65, 4.97), dunkel, fase=0.01)
    ax = -2.40
    m.zyl((ax, 0.0, 4.45), (ax, 0.0, 5.02), 0.02, 5, rahmen, deckel=(False, True))
    m.stab((ax, -0.50, 4.95), (ax, 0.40, 4.95), 0.02, 0.02, rahmen)
    for k, lg in enumerate((0.52, 0.46, 0.42, 0.38, 0.34)):
        yy = -0.45 + k * 0.20
        m.stab((ax - lg / 2, yy, 4.95), (ax + lg / 2, yy, 4.95), 0.012, 0.012, rahmen)
    # Zwei fehlende Ziegel (dunkle Stellen auf einer Reihe)
    for xa_, xb_, i in ((-3.10, -2.78, 4), (2.92, 3.22, 8)):
        ya = YV + (0.0 - YV) * i / NV
        yb = YV + (0.0 - YV) * (i + 1) / NV
        pa, pb = (ya, zd(ya) + D), (yb, zd(yb))
        dy, dz = pb[0] - pa[0], pb[1] - pa[1]
        lg = math.hypot(dy, dz)
        ny, nz = -dz / lg, dy / lg
        q = [(pa[0] + dy * t + ny * 0.012, pa[1] + dz * t + nz * 0.012) for t in (0.15, 0.85)]
        m.poly([(xa_, q[0][0], q[0][1]), (xb_, q[0][0], q[0][1]), (xb_, q[1][0], q[1][1]), (xa_, q[1][0], q[1][1])],
               dunkel, (0.0, ny, nz))
    m.punkt("schnee_altbau", (0.0, 0.0, 0.0))               # Schneehaube (modelle_wetter.py)


# ------------------------------------------------------------------------------
# Plattenbau (10,8 × 10 m, Stockwerk 3 m, drei Plattenfelder à 3,6 m)
# ------------------------------------------------------------------------------

PB, PT, PH = 10.8, 10.0, 3.0
PY = -PT / 2
PD = 0.30
PHI = PT / 2 - 0.02


def platten_mats():
    mt = {"platte": M("beton", "#bdb7aa"), "dunkel": M("beton", "#5c5a55"), "rahmen": M("metall", "#a3a6a8"),
          "glas": M("glas", "#43525b"), "licht": M("leuchtend", "#ffd49a", emit=0.8)}
    mt["bank"] = mt["rahmen"]
    return mt


def platten_huelle(m, mt, loecher, sockel=None):
    """Fassade mit Öffnungen (optional unten ein dunkler, 3 cm zurückgesetzter Sockel bis z = sockel),
    glatte Seiten- und Rückwand; ohne Boden und Decke."""
    if sockel:
        l_unten = [(a, b, c, min(d, sockel)) for a, b, c, d in loecher if c < sockel]
        l_oben = [(a, b, max(c, sockel), d) for a, b, c, d in loecher if d > sockel]
        teile.wand(m, -PB / 2, PB / 2, PY + 0.03, PY + PD, 0.0, sockel, l_unten, mt["dunkel"], oben=False,
                   unten=False)
        teile.wand(m, -PB / 2, PB / 2, PY, PY + PD, sockel, PH, l_oben, mt["platte"], oben=False, unten=True)
    else:
        teile.wand(m, -PB / 2, PB / 2, PY, PY + PD, 0.0, PH, loecher, mt["platte"], oben=False, unten=False)
    m.rf("-x", -PB / 2, (PY + PD, PHI), (0.0, PH), mt["platte"])
    m.rf("+x", PB / 2, (PY + PD, PHI), (0.0, PH), mt["platte"])
    m.rf("+y", PHI, (-PB / 2, PB / 2), (0.0, PH), mt["platte"])


def platten_fugen(m, mt, z0):
    for x in (-1.8, 1.8):
        m.rf("-y", PY - 0.010, (x - 0.015, x + 0.015), (z0, PH), mt["dunkel"])
    m.rf("-y", PY - 0.010, (-PB / 2, PB / 2), (PH - 0.025, PH), mt["dunkel"])


def platten_rueck(m, mt, za, zb, licht=()):
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):
        teile.fenster_flach(m, "+y", PHI, (x - 0.65, x + 0.65), (za, zb), mt, licht=(i in licht))


@modell("plattenbau_eg")
def plattenbau_eg(m):
    mt = platten_mats()
    platte, dunkel, rahmen, licht = mt["platte"], mt["dunkel"], mt["rahmen"], mt["licht"]
    blau = M("lack", "#3d86b8")
    S = 0.85
    f_l, f_r = (-4.35, -2.85, 1.10, 2.55), (2.85, 4.35, 1.10, 2.55)
    tuer = (-0.70, 0.70, 0.45, 2.65)
    k_l, k_r = (-4.00, -3.20, 0.25, 0.60), (3.20, 4.00, 0.25, 0.60)
    platten_huelle(m, mt, [f_l, f_r, tuer, k_l, k_r], sockel=S)
    teile.fenster_vorne(m, *f_l, PY, 0.14, mt, spalten=2, licht=True)
    teile.fenster_vorne(m, *f_r, PY, 0.14, mt, spalten=2)
    for k in (k_l, k_r):
        teile.fenster_vorne(m, *k, PY + 0.03, 0.10, mt, spalten=1, bank=0)
        for i in range(4):
            x = k[0] + 0.12 + i * (k[1] - k[0] - 0.24) / 3
            m.zyl((x, PY + 0.07, k[2]), (x, PY + 0.07, k[3]), 0.01, 4, rahmen, deckel=(False, False))
    # Hauseingang: Glastür mit beleuchtetem Flur, drei Stufen, Geländer, Vordach mit Lampe und Hausnummer
    teile.fenster_vorne(m, *tuer, PY, 0.20, mt, spalten=2, oberlicht=0.45, licht=True, bank=0, fuellung=0.75)
    for k in range(3):
        m.quader((-1.0, PY - 0.90 + 0.30 * k, 0.15 * k), (1.0, PY + 0.03, 0.15 * (k + 1)), dunkel, ohne="-z +y")
    m.rohr([(1.10, PY - 0.95, 0.92), (1.10, PY - 0.10, 1.37), (1.10, PY - 0.02, 1.37)], 0.02, 5, rahmen,
           glatt=None, deckel=(True, False))
    for y, z in ((PY - 0.85, 0.97), (PY - 0.25, 1.29)):
        m.zyl((1.10, y, 0.0), (1.10, y, z), 0.018, 5, rahmen, deckel=(False, False))
    m.quader((-1.30, PY - 0.95, 2.72), (1.30, PY, 2.86), dunkel, ohne="+y")
    m.quader((-0.30, PY - 0.62, 2.69), (0.30, PY - 0.38, 2.72), rahmen, ohne="+z -z")
    m.rf("-z", 2.69, (-0.30, 0.30), (PY - 0.62, PY - 0.38), licht)
    teile.schrift(m, "12", (0.0, PY - 0.962, 2.79), 0.10, licht)
    # Briefkästen und Klingeltableau neben der Tür
    m.quader((-1.65, PY - 0.12, 1.00), (-0.95, PY, 1.55), rahmen, ohne="+y")
    for i in range(3):
        for j in range(2):
            x0 = -1.62 + j * 0.34
            z0 = 1.05 + i * 0.17
            m.rf("-y", PY - 0.132, (x0 + 0.04, x0 + 0.28), (z0 + 0.09, z0 + 0.11), dunkel)
    m.quader((0.82, PY - 0.03, 1.30), (0.98, PY, 1.65), rahmen, ohne="+y")
    for i in range(4):
        m.rf("-y", PY - 0.042, (0.86, 0.94), (1.36 + i * 0.07, 1.39 + i * 0.07), dunkel)
    platten_fugen(m, mt, S)
    # Graffiti: Blasen auf dem Sockel (heller Umriss, blaue Füllung), Tags auf den Platten
    graffiti_blasen(m, [(-2.85, 0.45, 0.26, 2), (-2.33, 0.48, 0.27, 6), (-1.80, 0.44, 0.24, 8)], platte, blau,
                    "y", PY + 0.03 - 0.012, -1, rand=0.035)
    teile.riss(m, [(4.45, 1.20), (4.60, 1.55), (4.72, 1.22), (4.88, 1.58), (5.02, 1.30), (5.18, 1.52)], 0.04, blau,
               "y", PY - 0.012, -1)
    teile.riss(m, [(1.10, 2.05), (1.25, 2.35), (1.38, 2.08), (1.55, 2.38)], 0.03, dunkel, "y", PY - 0.012, -1)
    platten_rueck(m, mt, 1.10, 2.50, licht=(2,))


@modell("plattenbau_og")
def plattenbau_og(m):
    mt = platten_mats()
    platte, dunkel, rahmen, licht = mt["platte"], mt["dunkel"], mt["rahmen"], mt["licht"]
    orange = M("lack", "#c9844a")
    t_l, f_l = (-4.95, -4.10, 0.15, 2.35), (-3.80, -2.40, 0.85, 2.30)
    trh = (-0.60, 0.60, 0.30, 2.75)
    f_r, t_r = (2.40, 3.80, 0.85, 2.30), (4.10, 4.95, 0.15, 2.35)
    platten_huelle(m, mt, [t_l, f_l, trh, f_r, t_r])
    teile.fenster_vorne(m, *f_l, PY, 0.14, mt, spalten=2)
    teile.fenster_vorne(m, *f_r, PY, 0.14, mt, spalten=2, licht=True)
    for t in (t_l, t_r):
        teile.fenster_vorne(m, *t, PY, 0.14, mt, spalten=1, bank=0, fuellung=0.85)
    # Treppenhaus: Glasbausteine, nachts beleuchtet
    teile.fenster_vorne(m, *trh, PY, 0.10, mt, spalten=4, licht=True, bank=0)
    for i in range(1, 8):
        z = trh[2] + i * (trh[3] - trh[2]) / 8
        m.rf("-y", PY + 0.10 - 0.022, (trh[0] + 0.05, trh[1] - 0.05), (z - 0.02, z + 0.02), rahmen)
    # Zwei Balkone mit farbigen Brüstungsplatten
    for xa, xb in ((-5.30, -2.10), (2.10, 5.30)):
        yv = PY - 0.98
        m.quader((xa, yv, 0.0), (xb, PY, 0.15), dunkel, ohne="+y")
        m.quader((xa, yv, 0.15), (xb, yv + 0.08, 1.05), orange, ohne="-z +z")
        for x0, x1 in ((xa, xa + 0.08), (xb - 0.08, xb)):
            m.quader((x0, yv + 0.08, 0.15), (x1, PY, 1.05), orange, ohne="-z +z -y +y")
        m.quader((xa - 0.01, yv - 0.01, 1.05), (xb + 0.01, yv + 0.09, 1.09), rahmen)
        for x0, x1 in ((xa - 0.01, xa + 0.09), (xb - 0.09, xb + 0.01)):
            m.quader((x0, yv + 0.09, 1.05), (x1, PY, 1.09), rahmen, ohne="-y +y")
    # Satellitenschüsseln auf beiden Balkonen
    for x, d in ((-3.0, 14.0), (4.55, -16.0)):
        m.zyl((x, PY - 0.52, 0.15), (x, PY - 0.52, 1.36), 0.022, 5, rahmen, deckel=(False, True))
        schuessel(m, bau.T(x, PY - 0.56, 1.42) @ bau.R(d, 'Z') @ bau.R(66.0, 'X'), rahmen, dunkel)
    platten_fugen(m, mt, 0.0)
    platten_rueck(m, mt, 0.85, 2.30, licht=(0,))


@modell("plattenbau_dach")
def plattenbau_dach(m):
    platte = M("beton", "#bdb7aa")
    dunkel = M("beton", "#5c5a55")
    rahmen = M("metall", "#a3a6a8")
    dach = M("beton", "#4f4d4a")
    blau = M("lack", "#3d86b8")
    za, d, zf = 0.80, 0.25, 0.15
    x0, x1, y0, y1 = -PB / 2, PB / 2, PY, PT / 2
    # Attika außen und innen, Dachfläche, Abdeckblech
    m.rf("-y", y0, (x0, x1), (0.0, za), platte)
    m.rf("+y", y1, (x0, x1), (0.0, za), platte)
    m.rf("-x", x0, (y0, y1), (0.0, za), platte)
    m.rf("+x", x1, (y0, y1), (0.0, za), platte)
    m.rf("+y", y0 + d, (x0 + d, x1 - d), (zf, za), platte)
    m.rf("-y", y1 - d, (x0 + d, x1 - d), (zf, za), platte)
    m.rf("+x", x0 + d, (y0 + d, y1 - d), (zf, za), platte)
    m.rf("-x", x1 - d, (y0 + d, y1 - d), (zf, za), platte)
    m.rf("+z", zf, (x0 + d, x1 - d), (y0 + d, y1 - d), dach)
    m.quader((x0, y0 - 0.03, za), (x1, y0 + d, za + 0.05), rahmen)
    m.quader((x0, y1 - d, za), (x1, y1, za + 0.05), rahmen)
    m.quader((x0, y0 + d, za), (x0 + d, y1 - d, za + 0.05), rahmen, ohne="-y +y")
    m.quader((x1 - d, y0 + d, za), (x1, y1 - d, za + 0.05), rahmen, ohne="-y +y")
    for x in (-1.8, 1.8):
        m.rf("-y", y0 - 0.010, (x - 0.015, x + 0.015), (0.0, za), dunkel)
    # Graffiti auf der Attika (wie es Sprayer auf Plattenbaudächern machen)
    graffiti_blasen(m, [(-4.30, 0.42, 0.24, 1), (-3.80, 0.44, 0.26, 4), (-3.28, 0.41, 0.23, 7),
                        (-2.80, 0.43, 0.25, 3)], dunkel, blau, "y", y0 - 0.012, -1, rand=0.03)
    # Aufbau für Aufzugsmaschine und Lüftung
    m.quader((-1.40, 1.30, zf), (1.40, 3.90, 1.50), platte, ohne="-z")
    m.quader((-1.45, 1.25, 1.50), (1.45, 3.95, 1.56), rahmen)
    m.rf("-y", 1.288, (-0.90, 0.90), (0.40, 1.20), dunkel)
    for k in range(5):
        m.rf("-y", 1.276, (-0.88, 0.88), (0.45 + k * 0.15, 0.48 + k * 0.15), rahmen)
    m.quader((1.40, 2.10, zf), (1.42, 3.10, 1.30), rahmen, ohne="-z")
    # Lüftungsrohre, Dachluke, Antennenmast, zwei Schüsseln
    for x, y in ((-3.8, 2.6), (-3.2, 2.9), (3.6, -2.2)):
        m.zyl((x, y, zf), (x, y, 0.70), 0.08, 6, rahmen, deckel=(False, False))
        m.zyl((x, y, 0.70), (x, y, 0.76), 0.12, 6, rahmen)
    m.quader((2.40, -3.60, zf), (3.20, -2.80, 0.34), rahmen, fase=0.02, kanten="+z", ohne="-z")
    mx, my = 3.9, 2.4
    m.zyl((mx, my, zf), (mx, my, 1.90), 0.03, 5, rahmen, deckel=(False, True))
    for z, lg in ((1.45, 0.70), (1.65, 0.55), (1.82, 0.40)):
        m.stab((mx - lg / 2, my, z), (mx + lg / 2, my, z), 0.015, 0.015, rahmen)
    for x in (-1.6, -0.6):
        m.stab((x, -3.30, zf), (x, -3.30, 0.55), 0.04, 0.04, rahmen, normale=(1.0, 0.0, 0.0), deckel=(False, True))
        schuessel(m, bau.T(x, -3.36, 0.58) @ bau.R(64.0, 'X'), rahmen, dunkel)
    m.punkt("schnee_plattenbau", (0.0, 0.0, 0.0))           # Schneehaube (modelle_wetter.py)


# ------------------------------------------------------------------------------
# Kiosk
# ------------------------------------------------------------------------------

@modell("kiosk")
def kiosk(m):
    gruen = M("lack", "#4e7259")
    dunkel = M("metall", "#34373a")
    glas = M("glas", "#8fa7b0")
    licht = M("leuchtend", "#fff0c4", emit=1.4)
    schild = M("schild", "#ece6d4")
    rot = M("plastik", "#c4473a")
    x0, x1, y0, y1, zs, zd = -1.20, 1.20, -0.80, 1.00, 0.08, 2.50
    w = 0.06
    fa, fb, fz0, fz1 = -0.85, 0.85, 0.95, 2.05
    yi = -0.38                                   # Rückwand der Auslage
    # Sockel und Hülle mit Verkaufsfenster
    m.quader((x0 + 0.02, y0 + 0.02, 0.0), (x1 - 0.02, y1 - 0.02, zs), dunkel, ohne="-z +z")
    teile.wand(m, x0, x1, y0, y0 + w, zs, zd, [(fa, fb, fz0, fz1)], gruen, oben=False, unten=True)
    m.rf("-x", x0, (y0 + w, y1), (zs, zd), gruen)
    m.rf("+x", x1, (y0 + w, y1), (zs, zd), gruen)
    m.rf("+y", y1, (x0, x1), (zs, zd), gruen)
    m.rf("-z", zs, (x0, x1), (y0 + w, y1), gruen)
    # Auslage hinter dem Fenster: Regale voller Waren, Deckenlicht
    m.rf("-y", yi, (fa, fb), (fz0, fz1), dunkel)
    m.rf("+x", fa, (y0 + w, yi), (fz0, fz1), dunkel)
    m.rf("-x", fb, (y0 + w, yi), (fz0, fz1), dunkel)
    m.rf("+z", fz0, (fa, fb), (y0 + w, yi), gruen)
    m.rf("-z", fz1, (fa, fb), (y0 + w, yi), licht)
    farben = [rot, schild, gruen, rot, schild, dunkel, rot]
    k = 0
    for z, hmax in ((1.30, 0.24), (1.62, 0.22), (1.90, 0.13)):
        m.quader((fa, yi - 0.16, z - 0.02), (fb, yi, z), gruen, ohne="+y -x +x")
        x = fa + 0.03
        while True:
            bw = 0.12 + 0.05 * ((k * 7) % 3)
            if x + bw > fb - 0.03:
                break
            bh = min(hmax, 0.10 + 0.05 * ((k * 5) % 3))
            m.quader((x, yi - 0.13, z), (x + bw, yi - 0.02, z + bh), farben[k % len(farben)], ohne="+y -z")
            x += bw + 0.03
            k += 1
    # Schiebefenster: links zu, rechts offen
    xm = (fa + fb) / 2
    m.rf("-y", y0 + 0.02, (fa, xm + 0.03), (fz0, fz1), glas)
    for a, b in (((fa, fb), (fz0, fz0 + 0.04)), ((fa, fb), (fz1 - 0.04, fz1)), ((fa, fa + 0.04), (fz0 + 0.04, fz1 - 0.04)),
                 ((fb - 0.04, fb), (fz0 + 0.04, fz1 - 0.04)), ((xm - 0.01, xm + 0.04), (fz0 + 0.04, fz1 - 0.04))):
        m.rf("-y", y0 + 0.008, a, b, dunkel)
    # Ablage vor dem Fenster mit Zeitungsstapel, Preistafeln links und rechts
    m.quader((-0.95, y0 - 0.28, 0.91), (0.95, y0, 0.95), dunkel, fase=0.008, kanten="-y&+z", ohne="+y")
    for x in (-0.80, 0.80):
        m.stab((x, y0 - 0.24, 0.915), (x, y0 - 0.005, 0.72), 0.03, 0.012, dunkel, normale=(1.0, 0.0, 0.0))
    m.quader((0.30, y0 - 0.24, 0.95), (0.62, y0 - 0.04, 0.985), schild)
    for xa_, xb_ in ((x0 + 0.04, fa - 0.05), (fb + 0.05, x1 - 0.04)):
        m.quader((xa_, y0 - 0.02, 1.05), (xb_, y0, 1.85), schild, ohne="+y")
        m.rf("-y", y0 - 0.032, (xa_, xb_), (1.70, 1.85), rot)
        for k in range(4):
            z = 1.18 + k * 0.12
            m.rf("-y", y0 - 0.032, (xa_ + 0.03, xb_ - 0.09), (z, z + 0.025), dunkel)
            m.rf("-y", y0 - 0.032, (xb_ - 0.07, xb_ - 0.03), (z, z + 0.025), rot)
    # Dach mit Lichtleiste, Leuchtschrift
    m.quader((-1.35, -1.12, zd), (1.35, 1.10, zd + 0.12), dunkel, fase=0.02, kanten="+z")
    m.rf("-z", zd - 0.010, (-1.05, 1.05), (-1.06, -0.92), licht)
    m.quader((-1.00, -1.10, zd + 0.12), (1.00, -0.92, zd + 0.42), dunkel, ohne="-z")
    teile.schrift(m, "KIOSK", (0.0, -1.112, zd + 0.27), 0.18, licht)
    # Seitentür, Lüftungsgitter hinten
    m.rf("+x", x1 + 0.010, (0.30, 0.90), (zs + 0.02, 2.15), dunkel)
    m.quader((x1 + 0.010, 0.36, 1.10), (x1 + 0.05, 0.46, 1.13), gruen)
    m.rf("+y", y1 + 0.010, (-0.30, 0.30), (2.00, 2.20), dunkel)
    # Zeitungsständer
    rx0, rx1, ry = 0.98, 1.32, -1.10
    for x in (rx0, rx1):
        m.stab((x, ry - 0.10, 0.0), (x, ry + 0.08, 1.15), 0.02, 0.02, dunkel, normale=(1.0, 0.0, 0.0),
               schnitt=((0.0, 0.0, 1.0), None))
    for z in (0.35, 0.65, 0.95):
        bau.platte3d(m, [(rx0, ry - 0.12, z), (rx1, ry - 0.12, z), (rx1, ry + 0.06, z + 0.10),
                         (rx0, ry + 0.06, z + 0.10)], 0.01, dunkel, oben=(0.0, 0.0, 1.0))
        n = math.hypot(0.18, 0.10)
        oy, oz = -0.10 / n * 0.016, 0.18 / n * 0.016
        m.poly([(rx0 + 0.02, ry - 0.10 + oy, z + 0.011 + oz), (rx1 - 0.02, ry - 0.10 + oy, z + 0.011 + oz),
                (rx1 - 0.02, ry + 0.05 + oy, z + 0.094 + oz), (rx0 + 0.02, ry + 0.05 + oy, z + 0.094 + oz)],
               schild, (0.0, -0.10, 0.18))
    # Kundenstopper (beschreibbar) vor dem Kiosk
    ax0, ax1, ay = -1.20, -0.70, -1.27
    for s in (-1, 1):
        un = ay + s * 0.17
        ob = ay + s * 0.015
        z0 = 0.003                       # die Platte ist 25 mm dick und schräg: so bleibt ihre Kante über 0
        bau.platte3d(m, [(ax0, un, z0), (ax1, un, z0), (ax1, ob, 0.80), (ax0, ob, 0.80)], 0.025, rot,
                     oben=(0.0, s, 0.0))
        lg = math.hypot(0.155, 0.80 - z0)
        ny, nz = s * (0.80 - z0) / lg, 0.155 / lg

        def p(x, t, un=un, ob=ob, ny=ny, nz=nz, z0=z0):
            return (x, un + (ob - un) * t + ny * 0.0225, z0 + (0.80 - z0) * t + nz * 0.0225)
        m.poly([p(ax0 + 0.05, 0.08), p(ax1 - 0.05, 0.08), p(ax1 - 0.05, 0.92), p(ax0 + 0.05, 0.92)], schild,
               (0.0, ny, nz))
    # Getränkekisten an der rechten Seite
    cx0, cx1, cy0, cy1, ch = 1.22, 1.58, -0.62, -0.22, 0.81
    m.quader((cx0, cy0, 0.0), (cx1, cy1, ch), rot, ohne="-z +z")
    e = 0.015
    m.rf("+y", cy0 + e, (cx0 + e, cx1 - e), (ch - 0.07, ch), rot)
    m.rf("-y", cy1 - e, (cx0 + e, cx1 - e), (ch - 0.07, ch), rot)
    m.rf("+x", cx0 + e, (cy0 + e, cy1 - e), (ch - 0.07, ch), rot)
    m.rf("-x", cx1 - e, (cy0 + e, cy1 - e), (ch - 0.07, ch), rot)
    m.rf("+z", ch - 0.07, (cx0 + e, cx1 - e), (cy0 + e, cy1 - e), dunkel)
    for qa, qb in (((cx0, cx0 + e), (cy0, cy1)), ((cx1 - e, cx1), (cy0, cy1)), ((cx0 + e, cx1 - e), (cy0, cy0 + e)),
                   ((cx0 + e, cx1 - e), (cy1 - e, cy1))):
        m.rf("+z", ch, qa, qb, rot)
    for bx, by in ((1.30, -0.53), (1.40, -0.43), (1.50, -0.53), (1.32, -0.31)):
        m.zyl((bx, by, ch - 0.07), (bx, by, ch + 0.05), 0.028, 5, dunkel, deckel=(False, True))
    for z in (0.27, 0.54):
        m.rf("-y", cy0 - 0.010, (cx0, cx1), (z - 0.006, z + 0.006), dunkel)
        m.rf("+x", cx1 + 0.010, (cy0, cy1), (z - 0.006, z + 0.006), dunkel)
    for z in (0.0, 0.27, 0.54):
        m.rf("-y", cy0 - 0.010, (cx0 + 0.10, cx1 - 0.10), (z + 0.19, z + 0.23), dunkel)
    # Tags an der linken Wand
    teile.riss(m, [(-0.40, 1.10), (-0.25, 1.45), (-0.10, 1.15), (0.08, 1.50), (0.22, 1.20)], 0.04, dunkel, "x",
               x0 - 0.012, -1)
    teile.riss(m, [(0.35, 0.60), (0.50, 0.90), (0.62, 0.62), (0.80, 0.95)], 0.035, rot, "x", x0 - 0.012, -1)
    m.punkt("schnee_kiosk", (0.0, 0.0, 0.0))                # Schneehaube (modelle_wetter.py)


# ------------------------------------------------------------------------------
# Bushaltestelle
# ------------------------------------------------------------------------------

@modell("bushaltestelle")
def bushaltestelle(m):
    metall = M("metall", "#6c7276")
    glas = M("glas", "#a6bdc4")
    licht = M("leuchtend", "#f2eedf", emit=1.2)
    schild = M("schild", "#e8e2d0")
    gelb = M("lack", "#e3b520")
    gruen = M("lack", "#2c6e48")
    X, yv, yh, H = 1.85, -0.45, 0.55, 2.40
    for x in (-X, X):
        for y in (yv, yh):
            m.quader((x - 0.04, y - 0.04, 0.0), (x + 0.04, y + 0.04, H), metall, ohne="-z +z")
    # Dach mit grüner Blende und Lichtband
    m.quader((-X - 0.13, -0.82, H), (X + 0.13, 0.68, H + 0.10), metall, fase=0.015, kanten="+z")
    m.rf("-y", -0.832, (-X - 0.13, X + 0.13), (H + 0.015, H + 0.075), gruen)
    m.rf("+y", 0.692, (-X - 0.13, X + 0.13), (H + 0.015, H + 0.075), gruen)
    m.rf("-z", H - 0.010, (-1.40, 1.40), (-0.58, -0.44), licht)
    # Rückwand und linke Seite aus Glas
    for xa, xb in ((-X + 0.04, -0.03), (0.03, X - 0.04)):
        m.rf("-y", yh - 0.004, (xa, xb), (0.15, 2.28), glas)
        m.rf("+y", yh + 0.004, (xa, xb), (0.15, 2.28), glas)
    m.quader((-X + 0.04, yh - 0.025, 0.08), (X - 0.04, yh + 0.025, 0.15), metall, ohne="-x +x")
    m.quader((-X + 0.04, yh - 0.025, 2.28), (X - 0.04, yh + 0.025, 2.34), metall, ohne="-x +x")
    m.quader((-0.03, yh - 0.025, 0.15), (0.03, yh + 0.025, 2.28), metall, ohne="-z +z")
    m.rf("-x", -X - 0.004, (yv + 0.04, yh - 0.04), (0.15, 2.28), glas)
    m.rf("+x", -X + 0.004, (yv + 0.04, yh - 0.04), (0.15, 2.28), glas)
    m.quader((-X - 0.025, yv + 0.04, 0.08), (-X + 0.025, yh - 0.04, 0.15), metall, ohne="-y +y")
    m.quader((-X - 0.025, yv + 0.04, 2.28), (-X + 0.025, yh - 0.04, 2.34), metall, ohne="-y +y")
    # Rechte Seite: beleuchtete Werbevitrine
    m.quader((X - 0.06, yv + 0.05, 0.25), (X + 0.06, yh - 0.05, 2.20), metall)
    m.rf("-x", X - 0.072, (yv + 0.10, yh - 0.10), (0.32, 2.13), licht)
    m.rf("+x", X + 0.072, (yv + 0.10, yh - 0.10), (0.32, 2.13), licht)
    # Sitzbank mit Kaffeebecher und liegengelassener Zeitung
    m.quader((-1.35, 0.22, 0.43), (0.75, 0.48, 0.47), metall, fase=0.01, kanten="+z")
    for x in (-1.15, 0.55):
        m.quader((x - 0.03, 0.30, 0.0), (x + 0.03, 0.42, 0.43), metall, ohne="-z +z")
    m.dreh([(0.03, 0.0), (0.04, 0.11), (0.0, 0.11)], 8, schild, M=bau.T(0.30, 0.36, 0.47), glatt=None)
    m.zyl((0.30, 0.36, 0.505), (0.30, 0.36, 0.54), 0.039, 8, gruen, deckel=(False, False))
    m.quader((-0.95, 0.27, 0.47), (-0.62, 0.45, 0.478), schild)
    # Haltestellenmast mit H-Schild, Namensschild, Fahrplan und Abfallkorb
    px, py = 2.20, -0.62
    m.zyl((px, py, 0.0), (px, py, 2.70), 0.03, 6, metall, deckel=(False, True))
    zh = 2.45
    m.zyl((px, py - 0.03, zh), (px, py + 0.03, zh), 0.21, 12, metall)
    for s in (-1, 1):
        yy = py + s * 0.03
        teile.ebene(m, bau.kreis(0.21, 12, mitte=(px, zh)), gruen, "y", yy + s * 0.010, s)
        teile.ebene(m, bau.kreis(0.18, 12, mitte=(px, zh)), gelb, "y", yy + s * 0.020, s)
        teile.schrift(m, "H", (px, yy + s * 0.030, zh), 0.20, gruen, normal=(0.0, float(s), 0.0))
    m.quader((px - 0.22, py - 0.04, 2.08), (px + 0.22, py + 0.04, 2.20), metall)
    m.rf("-y", py - 0.050, (px - 0.20, px + 0.20), (2.10, 2.18), schild)
    m.rf("+y", py + 0.050, (px - 0.20, px + 0.20), (2.10, 2.18), schild)
    teile.schrift(m, "MARKT", (px, py - 0.062, 2.14), 0.05, gruen)
    m.quader((px - 0.18, py - 0.08, 1.15), (px + 0.18, py - 0.02, 1.65), metall)
    m.rf("-y", py - 0.092, (px - 0.15, px + 0.15), (1.18, 1.62), schild)
    m.rf("-y", py - 0.104, (px - 0.13, px + 0.13), (1.54, 1.58), gruen)
    for k in range(6):
        z = 1.24 + k * 0.045
        m.rf("-y", py - 0.104, (px - 0.13, px + (0.13 if k % 2 else 0.05)), (z, z + 0.015), metall)
    m.dreh([(0.0, 0.56), (0.15, 0.56), (0.165, 0.95), (0.145, 0.95), (0.135, 0.62), (0.0, 0.62)], 8, metall,
           M=bau.T(px, py + 0.20, 0.0), glatt=None)
    m.quader((px - 0.02, py + 0.02, 0.85), (px + 0.02, py + 0.07, 0.90), metall)
    # Aufkleber an einem Pfosten, Kratz-Tag auf der Rückwand
    for z, mat in ((1.35, gelb), (1.48, schild), (1.60, gruen)):
        m.rf("-y", yv - 0.052, (-X - 0.03, -X + 0.03), (z, z + 0.08), mat)
    teile.riss(m, [(-1.20, 1.20), (-1.05, 1.50), (-0.92, 1.22), (-0.76, 1.55), (-0.62, 1.30)], 0.03, gruen, "y",
               yh - 0.016, -1)
    m.punkt("schnee_bushaltestelle", (0.0, 0.0, 0.0))       # Schneehaube (modelle_wetter.py)


# ------------------------------------------------------------------------------
# Straßenlaterne
# ------------------------------------------------------------------------------

@modell("laterne")
def laterne(m):
    mast = M("metall", "#5f6468")
    dunkel = M("metall", "#2f3235")
    licht = M("leuchtend", "#fff1c8", emit=2.0)
    papier = M("schild", "#ebe5d5")
    rot = M("lack", "#c84a3a")
    blau = M("lack", "#3c78b8")
    m.dreh([(0.13, 0.0), (0.13, 0.06), (0.115, 0.10), (0.115, 0.62), (0.09, 0.66), (0.0, 0.66)], 8, dunkel,
           glatt=None)
    m.rf("-y", -0.115 * math.cos(math.pi / 8) - 0.010, (-0.035, 0.035), (0.20, 0.45), mast)   # Wartungsklappe
    m.dreh([(0.088, 0.64), (0.062, 4.56), (0.0, 4.58)], 8, mast, glatt=40)
    m.rohr([(0.0, 0.0, 4.45), (0.0, 0.0, 4.70), (0.0, -0.08, 4.84), (0.0, -0.25, 4.92), (0.0, -0.55, 4.95),
            (0.0, -0.70, 4.95)], 0.035, 6, mast, glatt=50)
    m.quader((-0.13, -0.98, 4.88), (0.13, -0.62, 4.97), dunkel, fase=0.015, kanten="+z", ohne="-z")
    m.rf("-z", 4.88, (-0.13, 0.13), (-0.98, -0.62), licht)
    # Halteverbotsschild
    zs = 2.55
    yp = -0.070 * math.cos(math.pi / 8)
    m.zyl((0.0, yp - 0.025, zs), (0.0, yp - 0.015, zs), 0.20, 12, mast)
    teile.ebene(m, bau.kreis(0.20, 12, mitte=(0.0, zs)), rot, "y", yp - 0.035, -1)
    teile.ebene(m, bau.kreis(0.165, 12, mitte=(0.0, zs)), blau, "y", yp - 0.045, -1)
    for d in (1, -1):
        c, s_ = math.cos(math.radians(45 * d)), math.sin(math.radians(45 * d))
        L, B = 0.165, 0.022
        pts = [(-L * c + B * s_, -L * s_ - B * c), (L * c + B * s_, L * s_ - B * c),
               (L * c - B * s_, L * s_ + B * c), (-L * c - B * s_, -L * s_ + B * c)]
        teile.ebene(m, [(u, zs + v) for u, v in pts], rot, "y", yp - 0.055 - (0.010 if d < 0 else 0.0), -1)
    m.quader((-0.03, yp - 0.02, zs - 0.03), (0.03, yp + 0.01, zs + 0.03), dunkel)
    # Aufkleber und ein Zettel am Mast

    def am_mast(phi, z, w, h, mat):
        r = (0.088 - (0.088 - 0.062) * (z - 0.64) / 3.92) * math.cos(math.pi / 8) + 0.010
        c, s_ = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        tx, ty = -s_, c
        m.poly([(r * c - tx * w / 2, r * s_ - ty * w / 2, z), (r * c + tx * w / 2, r * s_ + ty * w / 2, z),
                (r * c + tx * w / 2, r * s_ + ty * w / 2, z + h), (r * c - tx * w / 2, r * s_ - ty * w / 2, z + h)],
               mat, (c, s_, 0.0))
    am_mast(270, 1.50, 0.12, 0.17, papier)
    for phi, z, mat in ((270, 1.18, rot), (225, 1.30, blau), (315, 1.05, papier), (0, 1.42, rot), (180, 1.12, blau),
                        (270, 1.92, blau)):
        am_mast(phi, z, 0.05, 0.07, mat)


# ------------------------------------------------------------------------------
# Kleinkram am Straßenrand
# ------------------------------------------------------------------------------

@modell("muelltonne")
def muelltonne(m):
    koerper = M("plastik", "#3f4b45")
    deckel = M("plastik", "#232526")
    sack = M("plastik", "#2f4f7a")
    pappe = M("holz", "#b28a5b")
    etikett = M("schild", "#e6e1d3")
    r1 = bau.ring(-0.235, -0.265, 0.235, 0.245, 0.05, 0.05, seg=2)
    r2 = bau.ring(-0.275, -0.315, 0.275, 0.295, 0.06, 0.93, seg=2)
    r3 = bau.ring(-0.29, -0.33, 0.29, 0.31, 0.06, 0.935, seg=2)
    r4 = bau.ring(-0.29, -0.33, 0.29, 0.31, 0.06, 0.99, seg=2)
    m.loft([r1, r2, r3, r4], koerper, deckel=(True, True), glatt=None)
    # Deckel hinten angeschlagen, vorne angehoben (der Sack quillt heraus)
    with m.trafo(bau.T(0.0, 0.31, 0.99) @ bau.R(-9.0, 'X') @ bau.T(0.0, -0.31, -0.99)):
        m.quader((-0.30, -0.345, 0.99), (0.30, 0.33, 1.035), deckel, fase=0.012, kanten="+z")
        m.quader((-0.30, -0.365, 0.955), (0.30, -0.345, 1.035), deckel)
    m.kissen(-0.20, -0.33, 0.16, -0.02, 0.92, 1.03, 0.08, sack, seg=1, wulst=0.025, kuppel=0.02)
    bau.platte3d(m, [(0.12, -0.25, 0.95), (0.27, -0.30, 0.95), (0.25, -0.33, 1.07), (0.10, -0.28, 1.07)], 0.006,
                 pappe)
    # Griff, Räder, Füße, Aufkleber
    m.rohr([(-0.24, 0.30, 0.88), (-0.24, 0.37, 0.90), (0.24, 0.37, 0.90), (0.24, 0.30, 0.88)], 0.015, 5, deckel,
           glatt=None)
    rz = 0.10 * math.cos(math.pi / 8) + 0.0005          # Radmitte: die unterste Facette liegt auf dem Boden
    for x in (-0.25, 0.25):
        m.dreh([(0.0, -0.025), (0.10, -0.025), (0.10, 0.025), (0.0, 0.025)], 8, deckel,
               M=bau.T(x, 0.27, rz) @ bau.R(90.0, 'Y'), glatt=None)
    m.zyl((-0.23, 0.27, rz), (0.23, 0.27, rz), 0.012, 4, deckel, deckel=(False, False))
    for x in (-0.17, 0.17):
        m.quader((x - 0.04, -0.25, 0.0), (x + 0.04, -0.17, 0.055), deckel, ohne="+z")

    def yv(z):
        return -0.265 - 0.05 * (z - 0.05) / 0.88 - 0.010
    m.poly([(-0.10, yv(0.55), 0.55), (0.10, yv(0.55), 0.55), (0.10, yv(0.70), 0.70), (-0.10, yv(0.70), 0.70)],
           etikett, (0.0, -1.0, 0.057))


@modell("fahrradstaender")
def fahrradstaender(m):
    stahl = M("metall", "#8d9194")
    kette = M("metall", "#3a3c3e")
    gelb = M("lack", "#d8a521")
    aufkleber = M("schild", "#ebe5d5")
    rot = M("lack", "#c84a3a")
    for c in (-0.85, 0.0, 0.85):
        pfad = [(c - 0.30, 0.0, 0.0), (c - 0.30, 0.0, 0.62), (c - 0.247, 0.0, 0.747), (c - 0.12, 0.0, 0.80),
                (c + 0.12, 0.0, 0.80), (c + 0.247, 0.0, 0.747), (c + 0.30, 0.0, 0.62), (c + 0.30, 0.0, 0.0)]
        m.rohr(pfad, 0.028, 6, stahl, normale=(0.0, 1.0, 0.0), glatt=50)
        for x in (c - 0.30, c + 0.30):
            m.rf("+z", 0.008, (x - 0.04, x + 0.04), (-0.04, 0.04), stahl)
    # Kette um ein Bein gewickelt, mit Vorhängeschloss (das Rad ist längst weg)
    xb = -0.55
    pts = []
    for i in range(10):
        a = i * 0.75
        pts.append((xb + 0.036 * math.cos(a), 0.036 * math.sin(a), 0.30 + i * 0.012))
    m.rohr(pts, 0.008, 4, kette, glatt=None)
    m.quader((xb + 0.03, -0.012, 0.22), (xb + 0.075, 0.012, 0.28), gelb)
    m.zyl((xb + 0.0525, 0.0, 0.28), (xb + 0.0525, 0.0, 0.31), 0.012, 4, kette, deckel=(False, False))
    for x, mat in ((-0.06, aufkleber), (0.04, rot), (0.90, aufkleber)):
        m.rf("-y", -0.038, (x - 0.035, x + 0.035), (0.785, 0.815), mat)


@modell("gully")
def gully(m):
    guss = M("metall", "#2f3133")
    loch = M("beton", "#151617")
    laub = M("pflanze", "#7b6a3a")
    laub2 = M("pflanze", "#8f5a2c")
    a, i_ = 0.25, 0.20
    for x0, y0, x1, y1 in ((-a, -a, a, -i_), (-a, i_, a, a), (-a, -i_, -i_, i_), (i_, -i_, a, i_)):
        m.quader((x0, y0, 0.0), (x1, y1, 0.02), guss, ohne="-z")
    m.rf("+z", 0.004, (-i_, i_), (-i_, i_), loch)
    n = 8
    for k in range(n):
        x = -i_ + (k + 0.5) * 2 * i_ / n
        m.quader((x - 0.012, -i_, 0.006), (x + 0.012, i_, 0.02), guss, ohne="-z -y +y")
    m.quader((-i_, -0.012, 0.006), (i_, 0.012, 0.019), guss, ohne="-z -x +x")
    m.poly([(-0.10, -0.06, 0.021), (-0.03, -0.10, 0.022), (0.00, -0.04, 0.024), (-0.07, -0.01, 0.023)], laub,
           (0.0, 0.0, 1.0))
    m.poly([(0.06, 0.03, 0.021), (0.14, 0.05, 0.023), (0.12, 0.12, 0.024), (0.05, 0.09, 0.022)], laub2,
           (0.0, 0.0, 1.0))
    m.poly([(-0.16, 0.10, 0.021), (-0.10, 0.08, 0.022), (-0.09, 0.15, 0.023)], laub, (0.0, 0.0, 1.0))


@modell("hydrant")
def hydrant(m):
    rot = M("lack", "#a5332b")
    kappe = M("metall", "#a4a7a9")
    dunkel = M("metall", "#2c2e30")
    rost = M("lack", "#6d4733")
    weiss = M("lack", "#e4e0d4")
    prof = [(0.15, 0.0), (0.15, 0.035), (0.105, 0.05), (0.10, 0.52), (0.112, 0.53), (0.112, 0.58), (0.10, 0.59),
            (0.10, 0.80), (0.115, 0.83), (0.075, 0.90), (0.0, 0.915)]
    mats = [dunkel, dunkel, rot, rot, weiss, rot, rot, rot, rot, rot]
    m.dreh(prof, 8, rot, mats=mats, glatt=50)
    # Abgänge: zwei B-Kupplungen seitlich, eine A-Kupplung vorne
    for s in (-1, 1):
        m.zyl((s * 0.09, 0.0, 0.70), (s * 0.165, 0.0, 0.70), 0.04, 6, rot, deckel=(False, False))
        m.dreh([(0.0, 0.0), (0.05, 0.0), (0.05, 0.035), (0.03, 0.045), (0.0, 0.045)], 6, kappe,
               M=bau.T(s * 0.165, 0.0, 0.70) @ bau.R(90.0 * s, 'Y'), glatt=None)
        m.quader((s * 0.185 - 0.01, -0.065, 0.69), (s * 0.185 + 0.01, -0.045, 0.71), kappe)
        m.rohr([(s * 0.19, 0.02, 0.66), (s * 0.15, 0.06, 0.60), (s * 0.10, 0.05, 0.62)], 0.005, 3, dunkel,
               glatt=None)
    m.zyl((0.0, -0.09, 0.45), (0.0, -0.14, 0.45), 0.055, 6, rot, deckel=(False, False))
    m.dreh([(0.0, 0.0), (0.065, 0.0), (0.065, 0.035), (0.04, 0.045), (0.0, 0.045)], 6, kappe,
           M=bau.T(0.0, -0.14, 0.45) @ bau.R(90.0, 'X'), glatt=None)
    m.zyl((0.0, 0.0, 0.905), (0.0, 0.0, 0.95), 0.026, 5, dunkel)
    # Abgeplatzte Farbe

    def fleck_am(phi, z, w, h):
        r = 0.10 * math.cos(math.pi / 8) + 0.014
        c, s_ = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        tx, ty = -s_, c
        m.poly([(r * c - tx * w / 2, r * s_ - ty * w / 2, z), (r * c + tx * w / 2, r * s_ + ty * w / 2, z),
                (r * c + tx * w / 2, r * s_ + ty * w / 2, z + h), (r * c - tx * w / 2, r * s_ - ty * w / 2, z + h)],
               rost, (c, s_, 0.0))
    for phi, z, w, h in ((270, 0.20, 0.05, 0.04), (225, 0.33, 0.035, 0.05), (315, 0.68, 0.04, 0.03),
                         (90, 0.30, 0.05, 0.06)):
        fleck_am(phi, z, w, h)


@modell("bauzaun")
def bauzaun(m):
    stahl = M("metall", "#a3a6a8")
    beton = M("beton", "#8b8780")
    plane = M("schild", "#e8e3d6")
    gelb = M("lack", "#e5b721")
    dunkel = M("plastik", "#2b2b2b")
    gras = M("pflanze", "#6a8a3a")
    X = 1.70
    for x in (-X, X):
        m.quader((x - 0.09, -0.35, 0.0), (x + 0.09, 0.35, 0.14), beton, fase=0.02, kanten="+z", ohne="-z")
        m.zyl((x, 0.0, 0.10), (x, 0.0, 0.16), 0.02, 4, stahl, deckel=(False, False))
    m.rohr([(-X, 0.0, 0.16), (X, 0.0, 0.16), (X, 0.0, 2.02), (-X, 0.0, 2.02)], 0.02, 4, stahl, zu=True,
           normale=(0.0, 1.0, 0.0), glatt=None)
    # Gitter aus Drähten (beidseitig sichtbar)
    for i in range(11):
        x = -1.50 + i * 0.30
        m.rf("-y", -0.003, (x - 0.006, x + 0.006), (0.16, 2.02), stahl)
        m.rf("+y", 0.003, (x - 0.006, x + 0.006), (0.16, 2.02), stahl)
    for i in range(5):
        z = 0.45 + i * 0.35
        m.rf("-y", -0.007, (-X, X), (z - 0.006, z + 0.006), stahl)
        m.rf("+y", 0.007, (-X, X), (z - 0.006, z + 0.006), stahl)
    # Bauplane (beschreibbar) mit Kabelbindern und einem Tag, Warnschild
    m.rf("-y", -0.035, (-1.15, 1.15), (0.55, 1.55), plane)
    m.rf("+y", -0.025, (-1.15, 1.15), (0.55, 1.55), plane)
    for x in (-1.12, 1.12):
        for z in (0.58, 1.52):
            m.rf("-y", -0.047, (x - 0.015, x + 0.015), (z - 0.02, z + 0.02), dunkel)
    teile.riss(m, [(-0.90, 0.75), (-0.70, 1.10), (-0.52, 0.80), (-0.30, 1.18), (-0.12, 0.86)], 0.04, dunkel, "y",
               -0.047, -1)
    m.rf("-y", -0.040, (1.22, 1.58), (1.15, 1.55), gelb)
    m.rf("+y", -0.030, (1.22, 1.58), (1.15, 1.55), gelb)
    teile.ebene(m, [(1.26, 1.22), (1.54, 1.22), (1.40, 1.48)], dunkel, "y", -0.052, -1)
    teile.ebene(m, [(1.31, 1.26), (1.49, 1.26), (1.40, 1.42)], gelb, "y", -0.064, -1)
    m.rf("-y", -0.076, (1.39, 1.41), (1.30, 1.37), dunkel)
    m.rf("-y", -0.076, (1.39, 1.41), (1.27, 1.29), dunkel)
    # Unkraut an den Füßen
    for x, y in ((-1.80, -0.20), (-1.52, 0.25), (1.80, 0.18), (1.52, -0.28)):
        m.zyl((x, y, 0.0), (x, y, 0.16), 0.06, 4, gras, r1=0.0, deckel=(False, False), glatt=None)
