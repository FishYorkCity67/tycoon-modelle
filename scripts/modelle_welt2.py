# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 2: Garage mit 3D-Druckern (Garage mit Rolltor, Werkbank, Regal, Neonröhre, Laptop, drei
3D-Drucker mit Druckkopf und Druckbett als Andockteilen, gedruckte Teile, Paket, Paketstapel).

Die Garage ist innen begehbar. Das Rolltor ist ein eigenes Modell mit dem Ursprung an seiner Oberkante im
Rollkasten: zum Öffnen staucht das Spiel es in Z zum Ursprung hin, dann verschwindet es im Kasten.
Die Drucker stehen mit der Bedienseite nach −Y. Der Druckkopf gleitet entlang X auf seiner Brücke, das
Druckbett beim offenen Drucker entlang Y, bei den geschlossenen entlang Z. Ursprung des Kopfs ist die
Düsenspitze, Ursprung des Betts die Mitte der Druckfläche: ein gedrucktes Teil steht im Spiel genau auf dem
Andockpunkt des Betts.
"""
import math

import bau
import teile
from bau import V, modell


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


DECAL = 0.010          # Abstand von Aufklebern auf Fassade und Boden


# ------------------------------------------------------------------------------
# Garage
# ------------------------------------------------------------------------------

G_X, G_Y = 3.20, 3.20                           # halbe Außenmaße
G_W = 0.20                                      # Wanddicke
G_H = 2.80                                      # lichte Höhe innen
TOR_X, TOR_H = 2.40, 2.45                       # Toröffnung x ±2,40, z 0…2,45
TOR_OBEN = (0.0, -G_Y + G_W + 0.03, 2.50)       # Oberkante des Rolltors, im Spalt vor dem Rollkasten


@modell("garage")
def garage(m):
    putz = M("beton", "#c6c0b1")
    sockel = M("beton", "#8e8a83")
    blech = M("metall", "#8a8f93")
    dunkel = M("plastik", "#323438")
    lampe = M("leuchtend", "#ffe0ad", emit=1.0)
    weiss = M("schild", "#e8e5dc")
    xi, yi = G_X - G_W, G_Y - G_W
    d = DECAL
    # Boden innen (auch in der Toröffnung) mit Ölflecken
    m.rf("+z", 0.0, (-xi, xi), (-yi, yi), sockel)
    m.rf("+z", 0.0, (-TOR_X, TOR_X), (-G_Y, -yi), sockel)
    teile.ebene(m, teile.fleck((0.35, -0.40), 0.42, 9, 4, streck=(1.0, 0.7)), dunkel, "z", d, 1)
    teile.ebene(m, teile.fleck((-1.10, 1.20), 0.16, 7, 8), dunkel, "z", d, 1)
    # Wände, Dach mit Dachbahn, Attika mit Blechabdeckung
    teile.wand(m, -G_X, G_X, -G_Y, -yi, 0.0, G_H, [(-TOR_X, TOR_X, 0.0, TOR_H)], putz, oben=False)
    teile.wand(m, -G_X, G_X, yi, G_Y, 0.0, G_H, [], putz, oben=False)
    for sx in (-1, 1):
        xa, xb = sorted((sx * xi, sx * G_X))
        m.quader((xa, -yi, 0.0), (xb, yi, G_H), putz, ohne="-y +y -z +z")
    zd, zk = G_H + 0.20, 3.17
    m.quader((-G_X, -G_Y, G_H), (G_X, G_Y, zd), putz, ohne="+z")
    m.rf("+z", zd, (-xi, xi), (-yi, yi), dunkel)
    rand = (((-G_X, -G_Y), (G_X, -yi), ""), ((-G_X, yi), (G_X, G_Y), ""),
            ((-G_X, -yi), (-xi, yi), "-y +y "), ((xi, -yi), (G_X, yi), "-y +y "))
    for (x0, y0), (x1, y1), oh in rand:
        m.quader((x0, y0, zd), (x1, y1, zk), putz, ohne=oh + "-z +z")
        m.quader((x0, y0, zk), (x1, y1, 3.20), blech, ohne=oh + "-z")
    # Dach: Pfützenränder und ein Lüfter
    for c, r, s in (((-1.4, -1.0), 0.55, 3), ((1.6, 1.9), 0.35, 6)):
        teile.ebene(m, teile.fleck(c, r, 8, s, streck=(1.0, 0.6)), sockel, "z", zd + d, 1)
    m.quader((1.10, 0.90, zd), (1.40, 1.20, 3.10), blech, ohne="-z")
    m.quader((1.05, 0.85, 3.10), (1.45, 1.25, 3.15), blech)
    # Sockel außen (2 cm vor der Wand, 30 cm hoch)
    zs, ds = 0.30, 0.02
    for (x0, y0), (x1, y1), oh in (((-G_X, -G_Y - ds), (-TOR_X, -G_Y), "+y"),
                                   ((TOR_X, -G_Y - ds), (G_X, -G_Y), "+y"),
                                   ((-G_X, G_Y), (G_X, G_Y + ds), "-y"),
                                   ((-G_X - ds, -G_Y - ds), (-G_X, G_Y + ds), "+x"),
                                   ((G_X, -G_Y - ds), (G_X + ds, G_Y + ds), "-x")):
        m.quader((x0, y0, 0.0), (x1, y1, zs), sockel, ohne=oh + " -z")
    # Rolltor-Führung: Schienen innen neben der Öffnung, Rollkasten mit Endkappen unter der Decke
    for sx in (-1, 1):
        xa, xb = sorted((sx * 2.48, sx * 2.56))
        m.quader((xa, -yi, 0.0), (xb, -yi + 0.08, G_H), blech, ohne="-y -z +z")
    m.quader((-2.58, -yi + 0.07, 2.45), (2.58, -yi + 0.41, G_H), blech, ohne="-x +x +z")
    for sx in (-1, 1):
        xa, xb = sorted((sx * 2.58, sx * 2.62))
        m.quader((xa, -yi + 0.06, 2.44), (xb, -yi + 0.42, G_H), dunkel, ohne="+z")
    # Lichtschalter und Schlüsselschalter neben dem Tor, Motorkabel im Kanal zum Rollkasten
    m.quader((2.62, -yi, 1.00), (2.70, -yi + 0.015, 1.08), dunkel, ohne="-y")
    m.quader((2.76, -yi, 0.98), (2.86, -yi + 0.05, 1.14), dunkel, ohne="-y")
    m.rf("+y", -yi + 0.051, (2.80, 2.82), (1.05, 1.08), blech)
    m.quader((2.79, -yi, 1.14), (2.83, -yi + 0.015, 2.72), dunkel, ohne="-y -z")
    m.quader((2.60, -yi, 2.68), (2.79, -yi + 0.015, 2.72), dunkel, ohne="-y +x")
    m.quader((2.59, -yi + 0.015, 2.68), (2.61, -yi + 0.06, 2.72), dunkel, ohne="-y +y")
    # Kabelkanal mit Steckdosen an der Rückwand, Sicherungskasten links
    m.quader((-2.85, yi - 0.02, 1.10), (2.85, yi, 1.13), dunkel, ohne="+y")
    m.quader((-2.85, yi - 0.02, 1.13), (-2.82, yi, G_H), dunkel, ohne="+y +z")
    for x in (-1.8, -0.2, 1.6):
        m.quader((x - 0.04, yi - 0.035, 1.06), (x + 0.04, yi - 0.02, 1.17), dunkel, ohne="+y")
    m.quader((-xi, 1.50, 1.45), (-xi + 0.08, 2.00, 1.95), dunkel, ohne="-x")
    m.rf("+x", -xi + 0.081, (1.56, 1.70), (1.78, 1.88), weiss)
    # Außenlampe über dem Tor
    m.quader((-0.13, -G_Y - 0.10, 2.56), (0.13, -G_Y, 2.72), dunkel, fase=0.01, ohne="+y")
    m.rf("-z", 2.559, (-0.10, 0.10), (-G_Y - 0.08, -G_Y - 0.02), lampe)
    m.rf("-y", -G_Y - 0.101, (-0.10, 0.10), (2.58, 2.66), lampe)
    # Schild „Ausfahrt freihalten“ und Hausnummer
    ys = -G_Y - 0.012
    m.quader((2.52, ys, 1.48), (3.12, -G_Y, 1.72), weiss, ohne="+y")
    teile.schrift(m, "AUSFAHRT", (2.82, ys - 0.002, 1.645), 0.045, dunkel)
    teile.schrift(m, "FREIHALTEN", (2.82, ys - 0.002, 1.555), 0.045, dunkel)
    m.quader((-2.95, ys, 1.95), (-2.71, -G_Y, 2.13), weiss, ohne="+y")
    teile.schrift(m, "12", (-2.83, ys - 0.002, 2.04), 0.11, dunkel)
    # Fallrohre hinten an beiden Ecken mit Speier durch die Attika
    yp = G_Y + 0.07
    for sx in (-1, 1):
        xp = sx * 2.90
        m.quader((xp - 0.06, G_Y - 0.10, 3.02), (xp + 0.06, yp + 0.03, 3.10), blech)
        m.zyl((xp, yp, 3.02), (xp, yp, 0.16), 0.045, 6, blech, deckel=(False, False))
        m.zyl((xp, yp, 0.16), (xp, yp + 0.03, 0.06), 0.045, 6, blech)
        for z in (0.9, 2.2):
            m.quader((xp - 0.015, G_Y, z), (xp + 0.015, yp, z + 0.03), blech)
    # Rückseite: Lüftungsgitter, Regenspuren unter der Attika
    m.quader((1.30, G_Y, 2.20), (1.70, G_Y + 0.03, 2.45), blech, ohne="-y")
    for i in range(4):
        z = 2.24 + i * 0.05
        m.rf("+y", G_Y + 0.031, (1.34, 1.66), (z, z + 0.03), dunkel)
    for xa, xb, zb in ((-2.20, -2.13, 2.30), (-0.62, -0.52, 2.55), (0.84, 0.90, 2.40), (2.10, 2.18, 2.62)):
        m.rf("+y", G_Y + d, (xa, xb), (zb, 3.16), sockel)
    # Graffiti-Tag an der linken Seitenwand (von außen gesehen läuft +Y nach links: Striche gespiegelt),
    # Risse im Putz, Schmutzfleck rechts unten
    for zug in ([(-1.9, 0.95), (-1.75, 1.55), (-1.55, 1.05), (-1.35, 1.50), (-1.25, 0.95)],
                [(-1.05, 0.95), (-1.0, 1.50), (-0.75, 1.45), (-0.80, 1.22), (-0.95, 1.20), (-0.65, 0.95)],
                [(-0.45, 1.45), (-0.20, 1.50), (-0.33, 1.48), (-0.33, 0.95)],
                [(-2.0, 0.82), (-1.1, 0.86), (-0.2, 0.80)]):
        teile.riss(m, [(-2.1 - y, z) for y, z in zug], 0.05, dunkel, "x", -G_X - d, -1)
    teile.riss(m, [(2.42, 2.46), (2.54, 2.62), (2.48, 2.76), (2.60, 2.97)], 0.014, dunkel, "y", -G_Y - d, -1)
    teile.riss(m, [(-2.5, 2.95), (-2.38, 2.70), (-2.52, 2.48), (-2.42, 2.30)], 0.014, dunkel, "x", G_X + d, 1)
    teile.riss(m, [(1.10, 0.32), (1.18, 0.62), (1.08, 0.85), (1.15, 1.10)], 0.014, dunkel, "x", G_X + d, 1)
    teile.ebene(m, teile.fleck((0.40, 0.55), 0.35, 8, 2, streck=(1.0, 0.5)), sockel, "x", G_X + d, 1)
    m.punkt("garage_rolltor", TOR_OBEN)


@modell("garage_rolltor")
def garage_rolltor(m):
    """Rolltor aus 27 gewölbten Lamellen (echtes Zickzack-Profil, vorne und hinten), Endschiene mit
    Gummilippe, Griff und Schloss, unten Straßendreck, ein Graffiti-Tag."""
    lack = M("lack", "#cfccc3")
    dreck = M("lack", "#a59f92")
    fuge = M("plastik", "#2f3032")
    blech = M("metall", "#8a8f93")
    farbe = M("plastik", "#4a6f8f")
    xa, yc, zt = 2.50, TOR_OBEN[1], TOR_OBEN[2]
    y0, y1 = yc - 0.02, yc + 0.02                  # Vorder- und Rückseite der Lamellen an den Fugen
    zu, hl, tv, th, n = 0.07, 0.09, 0.012, 0.008, 27
    hf = 0.010                                     # Höhe der dunklen Fugenfläche unten an jeder Lamelle
    # Profil in (y, z), gegen den Uhrzeigersinn: unten nach hinten, hinten hoch, oben nach vorne, vorne runter.
    # Jede Lamelle: lange, leicht nach oben gewandte Fläche und darunter eine kurze dunkle Fuge.
    pts = [(y0, zu)]
    for k in range(n):
        za = zu + k * hl
        pts += [(y1, za), (y1 + th, za + hf)]
    pts.append((y1, zt))
    for k in range(n - 1, -1, -1):
        za = zu + k * hl
        pts += [(y0, za + hl), (y0 - tv, za + hf)]
    mats = []
    for i, (ya, za) in enumerate(pts):
        yb, zb = pts[(i + 1) % len(pts)]
        if abs(zb - za) < hf + 1e-6:
            mats.append(fuge)
        elif max(ya, yb) <= y0 + 1e-6 and max(za, zb) <= zu + 2 * hl + 1e-6:
            mats.append(dreck)
        else:
            mats.append(lack)
    m.sweep([(-xa, 0.0, 0.0), (xa, 0.0, 0.0)], pts, lack, normale=(0.0, 0.0, 1.0), mats=mats,
            deckel=(False, False))
    # Endschiene mit Gummilippe, Griffbügel und Schloss
    m.quader((-xa, y0 - 0.016, 0.015), (xa, y1 + 0.012, zu), blech, ohne="-x +x")
    m.quader((-xa, y0 - 0.012, 0.0), (xa, y1 + 0.008, 0.015), fuge, ohne="-x +x +z")
    for x in (-0.13, 0.13):
        m.quader((x - 0.012, y0 - 0.05, 0.034), (x + 0.012, y0 - 0.016, 0.050), blech, ohne="+y")
    m.stab((-0.16, y0 - 0.058, 0.042), (0.16, y0 - 0.058, 0.042), 0.016, 0.016, blech)
    m.zyl((0.30, y0 - 0.016, 0.042), (0.30, y0 - 0.024, 0.042), 0.012, 8, blech, deckel=(False, True))
    m.rf("-y", y0 - 0.025, (0.297, 0.303), (0.034, 0.050), fuge)
    # Graffiti-Tag rechts
    yg = y0 - tv - DECAL
    for zug in ([(0.85, 0.70), (1.00, 1.35), (1.12, 0.80), (1.26, 1.32), (1.36, 0.72)],
                [(1.48, 0.75), (1.52, 1.30), (1.72, 1.20), (1.55, 1.02), (1.80, 0.78)],
                [(0.80, 0.62), (1.30, 0.55), (1.90, 0.64)]):
        teile.riss(m, zug, 0.045, farbe, "y", yg, -1)
    m.drehpunkt(TOR_OBEN)


# ------------------------------------------------------------------------------
# Werkbank, Regal, Neonröhre, Laptop
# ------------------------------------------------------------------------------

@modell("werkbank")
def werkbank(m):
    platte = M("holz", "#a27d52")
    lochw = M("holz", "#7c6244")
    gestell = M("lack", "#55636f")
    stahl = M("metall", "#9ca2a6")
    rot = M("plastik", "#a33b2d")
    schwarz = M("plastik", "#1f2022")
    X0, YV, YH = 0.90, -0.375, 0.37
    zp = 0.86
    zt = zp + 0.04
    # Gestell: Beine (hinten bis oben für die Lochwand), Zargen, oberer Riegel
    for sx in (-1, 1):
        xa, xb = sorted((sx * (X0 - 0.05), sx * X0))
        m.quader((xa, YV + 0.005, 0.0), (xb, YV + 0.055, zp), gestell, ohne="+z")
        m.quader((xa, YH - 0.05, 0.0), (xb, YH, 1.90), gestell)
        m.quader((xa, YV + 0.055, 0.12), (xb, YH - 0.05, 0.16), gestell, ohne="-y +y")
        m.quader((xa, YV + 0.055, zp - 0.06), (xb, YH - 0.05, zp), gestell, ohne="-y +y +z")
    m.quader((-X0 + 0.05, YV + 0.005, zp - 0.06), (X0 - 0.05, YV + 0.045, zp), gestell, ohne="-x +x +z")
    m.quader((-X0 + 0.05, YH - 0.05, 1.86), (X0 - 0.05, YH, 1.90), gestell, ohne="-x +x")
    # Arbeitsplatte, Ablage unten, Lochwand mit Löchern
    m.quader((-X0, YV, zp), (X0, YH - 0.05, zt), platte)
    m.quader((-X0 + 0.05, YV + 0.055, 0.16), (X0 - 0.05, YH - 0.05, 0.18), platte, ohne="-x +x")
    yl = YH - 0.05 - 0.016
    m.quader((-X0, yl, zt), (X0, YH - 0.05, 1.86), lochw, ohne="+y")
    for i in range(10):
        for k in range(5):
            x, z = -0.765 + i * 0.17, 1.00 + k * 0.17
            m.rf("-y", yl - 0.002, (x - 0.008, x + 0.008), (z - 0.008, z + 0.008), schwarz)
    # Schubladenblock rechts
    m.quader((0.30, YV + 0.045, 0.42), (X0 - 0.05, YH - 0.05, zp), gestell, ohne="+z")
    for za, zb in ((0.43, 0.54), (0.555, 0.665), (0.68, 0.79)):
        m.quader((0.31, YV + 0.03, za), (0.83, YV + 0.045, zb), gestell, ohne="+y")
        zm = (za + zb) / 2
        m.stab((0.50, YV + 0.023, zm), (0.64, YV + 0.023, zm), 0.014, 0.012, stahl)
    # Schraubstock vorne links
    xv = -0.55
    m.quader((xv - 0.09, -0.33, zt), (xv + 0.09, -0.18, zt + 0.03), stahl)
    m.quader((xv - 0.06, -0.38, zt + 0.03), (xv + 0.06, -0.20, zt + 0.10), stahl)
    m.quader((xv - 0.08, -0.40, zt + 0.07), (xv + 0.08, -0.37, zt + 0.15), stahl)
    m.quader((xv - 0.08, -0.46, zt + 0.07), (xv + 0.08, -0.43, zt + 0.15), stahl)
    m.quader((xv - 0.035, -0.43, zt + 0.07), (xv + 0.035, -0.40, zt + 0.10), stahl)
    m.zyl((xv, -0.46, zt + 0.09), (xv, -0.50, zt + 0.09), 0.012, 6, stahl)
    m.stab((xv - 0.10, -0.505, zt + 0.09), (xv + 0.10, -0.505, zt + 0.09), 0.012, 0.012, stahl)
    for sx in (-1, 1):
        m.quader((xv + sx * 0.10 - 0.012, -0.517, zt + 0.078), (xv + sx * 0.10 + 0.012, -0.493, zt + 0.102), rot)
    # Werkzeug an der Lochwand
    yw = yl - 0.014

    def haken(x, z):
        m.quader((x - 0.004, yw - 0.006, z - 0.004), (x + 0.004, yl, z + 0.004), stahl, ohne="+y")
    haken(-0.765, 1.68)
    m.stab((-0.765, yw, 1.64), (-0.765, yw, 1.30), 0.03, 0.024, rot, normale=(0.0, 1.0, 0.0))
    m.quader((-0.83, yw - 0.016, 1.62), (-0.70, yw + 0.012, 1.68), stahl)
    for x, lg in ((-0.56, 0.22), (-0.49, 0.26), (-0.42, 0.30)):
        haken(x, 1.68)
        m.stab((x, yw, 1.67), (x, yw, 1.67 - lg), 0.022, 0.006, stahl, normale=(0.0, 1.0, 0.0))
        m.quader((x - 0.02, yw - 0.004, 1.67 - lg - 0.03), (x + 0.02, yw + 0.004, 1.67 - lg), stahl)
    m.quader((-0.25, yw - 0.006, 1.665), (-0.02, yl, 1.675), stahl, ohne="+y")
    for x in (-0.20, -0.13, -0.06):
        m.zyl((x, yw, 1.665), (x, yw, 1.565), 0.014, 6, rot)
        m.zyl((x, yw, 1.565), (x, yw, 1.40), 0.004, 4, stahl, deckel=(False, True))
    haken(0.10, 1.68)
    for dx in (-1, 1):
        m.stab((0.10 + dx * 0.025, yw, 1.38), (0.10 + dx * 0.006, yw, 1.56), 0.018, 0.012, rot,
               normale=(0.0, 1.0, 0.0))
        m.stab((0.10 + dx * 0.006, yw, 1.56), (0.10 - dx * 0.003, yw, 1.65), 0.014, 0.010, stahl,
               normale=(0.0, 1.0, 0.0))
    haken(0.27, 1.50)
    m.poly([(0.32, yw, 1.31), (0.72, yw, 1.35), (0.72, yw, 1.40), (0.32, yw, 1.47)], stahl, (0.0, -1.0, 0.0))
    m.quader((0.22, yw - 0.012, 1.32), (0.33, yw + 0.008, 1.47), platte)
    haken(0.80, 1.60)
    m.quader((0.765, yw - 0.035, 1.50), (0.835, yw + 0.005, 1.57), schwarz)
    # auf und unter der Platte: Teilekasten, roter Werkzeugkoffer
    m.quader((0.35, 0.06, zt), (0.62, 0.22, zt + 0.045), schwarz, ohne="-z")
    m.quader((-0.62, -0.22, 0.18), (-0.12, 0.10, 0.40), rot, fase=0.012)
    m.stab((-0.47, -0.06, 0.40), (-0.27, -0.06, 0.40), 0.03, 0.03, schwarz)
    for x in (-0.55, -0.19):
        m.quader((x - 0.02, -0.226, 0.33), (x + 0.02, -0.22, 0.37), stahl, ohne="+y")


@modell("regal")
def regal(m):
    blau = M("lack", "#3f5d80")
    orange = M("lack", "#c4692b")
    span = M("holz", "#c5a87a")
    pappe = M("holz", "#ad8758")
    kiste = M("plastik", "#59656f")
    dose = M("metall", "#a3a8ab")
    bx, by, h, s = 0.60, 0.25, 2.00, 0.05
    # Ständer und Diagonalen der Seitenrahmen
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * bx, sx * (bx - s)))
            y0, y1 = sorted((sy * by, sy * (by - s)))
            m.quader((x0, y0, 0.0), (x1, y1, h), blau)
        xm = sx * (bx - s / 2)
        for z0, z1, vorn in ((0.14, 0.56, True), (0.66, 1.08, False), (1.18, 1.60, True)):
            ya, yb = (-by + s, by - s) if vorn else (by - s, -by + s)
            m.stab((xm, ya, z0), (xm, yb, z1), 0.025, 0.012, blau, normale=(1.0, 0.0, 0.0))
    # Böden: Traversen vorne und hinten, Spanplatte darauf
    ebenen = (0.10, 0.62, 1.14, 1.66)
    for z in ebenen:
        for sy in (-1, 1):
            y0, y1 = sorted((sy * by, sy * (by - s)))
            m.quader((-bx + s, y0, z - 0.09), (bx - s, y1, z), orange, ohne="-x +x")
        m.quader((-bx + s, -by, z), (bx - s, by, z + 0.018), span, ohne="-x +x")
    z1, z2, z3, z4 = (e + 0.018 for e in ebenen)

    def karton(x0, y0, x1, y1, za, zb, mat=pappe):
        m.quader((x0, y0, za), (x1, y1, zb), mat)
        xm_ = (x0 + x1) / 2
        m.rf("+z", zb + 0.001, (xm_ - 0.003, xm_ + 0.003), (y0, y1), kiste)
    # unten: zwei Kartons, Farbeimer
    karton(-0.53, -0.19, -0.12, 0.19, z1, z1 + 0.30)
    karton(-0.08, -0.16, 0.26, 0.16, z1, z1 + 0.25)
    m.zyl((0.41, -0.02, z1), (0.41, -0.02, z1 + 0.19), 0.085, 8, dose, glatt=None)
    m.zyl((0.41, -0.02, z1 + 0.05), (0.41, -0.02, z1 + 0.13), 0.087, 8, orange, glatt=None, deckel=(False, False))
    # zweite Ebene: drei Sichtlagerkästen mit Etikett
    for x in (-0.37, 0.0, 0.37):
        m.quader((x - 0.165, -0.20, z2), (x + 0.165, 0.20, z2 + 0.18), kiste, fase=0.008)
        m.rf("-y", -0.201, (x - 0.06, x + 0.06), (z2 + 0.11, z2 + 0.15), pappe)
    # dritte Ebene: drei Filamentrollen, ein Karton
    zr = z3 + 0.10 * math.cos(math.pi / 10)
    for x, mat in ((-0.44, kiste), (-0.32, pappe), (-0.20, orange)):
        m.zyl((x - 0.033, 0.0, zr), (x + 0.033, 0.0, zr), 0.10, 10, mat, glatt=None)
        m.zyl((x - 0.035, 0.0, zr), (x + 0.035, 0.0, zr), 0.028, 6, span, glatt=None)
    karton(0.05, -0.20, 0.52, 0.20, z3, z3 + 0.27)
    # oben: großer Karton, Werkzeugkiste
    karton(-0.52, -0.21, 0.05, 0.20, z4, z4 + 0.28)
    m.quader((0.14, -0.15, z4), (0.50, 0.12, z4 + 0.18), kiste, fase=0.01)
    m.stab((0.22, -0.015, z4 + 0.18), (0.42, -0.015, z4 + 0.18), 0.03, 0.025, dose)


@modell("neonroehre")
def neonroehre(m):
    gehaeuse = M("lack", "#e5e3dc")
    roehre = M("leuchtend", "#eef3fb", emit=2.0)
    fassung = M("plastik", "#8e908d")
    m.quader((-0.75, -0.08, 0.055), (0.75, 0.08, 0.12), gehaeuse, fase=0.012, kanten="-z")
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.70, sx * 0.75))
        m.quader((xa, -0.07, 0.0), (xb, 0.07, 0.055), fassung, ohne="+z")
    for y in (-0.04, 0.04):
        m.zyl((-0.70, y, 0.022), (0.70, y, 0.022), 0.015, 8, roehre, deckel=(False, False))


@modell("laptop")
def laptop(m):
    koerper = M("plastik", "#474a4f")
    tasten = M("plastik", "#1d1e21")
    bild = M("leuchtend", "#d5e5f0", emit=1.0)
    alu = M("metall", "#9a9fa4")
    sticker = M("schild", "#d6b24c")
    xb, y0, y1, hb = 0.17, -0.12, 0.115, 0.018
    m.quader((-xb, y0, 0.0), (xb, y1, hb), koerper, fase=0.004, kanten="+z")
    zt = hb + 0.001
    for r in range(4):
        y = 0.028 + r * 0.019
        for c in range(12):
            x = -0.1375 + c * 0.025
            m.rf("+z", zt, (x - 0.0105, x + 0.0105), (y - 0.008, y + 0.008), tasten)
    yr = 0.009
    m.rf("+z", zt, (-0.065, 0.065), (yr - 0.008, yr + 0.008), tasten)
    for x in (-0.125, -0.10, 0.10, 0.125):
        m.rf("+z", zt, (x - 0.0105, x + 0.0105), (yr - 0.008, yr + 0.008), tasten)
    m.rf("+z", zt, (-0.055, 0.055), (-0.105, -0.03), alu)
    m.zyl((-0.13, y1 - 0.004, hb), (0.13, y1 - 0.004, hb), 0.006, 6, alu)
    # Deckel: Scharnier hinten oben, 105° geöffnet; Bildschirm mit Slicer (Leisten, Modell, Fortschritt)
    with m.trafo(bau.T(0.0, y1 - 0.004, hb) @ bau.R(-15.0, 'X')):
        m.quader((-xb, -0.007, 0.0), (xb, 0.0, 0.228), koerper, fase=0.003)
        m.rf("-y", -0.008, (-0.155, 0.155), (0.016, 0.212), bild)
        m.rf("-y", -0.009, (-0.155, 0.155), (0.196, 0.212), tasten)
        m.rf("-y", -0.009, (-0.155, -0.10), (0.016, 0.196), tasten)
        m.rf("-y", -0.009, (-0.06, 0.12), (0.030, 0.040), tasten)
        teile.ebene(m, [(0.022, 0.07), (0.048, 0.07), (0.048, 0.145), (0.035, 0.172), (0.022, 0.145)], tasten,
                    "y", -0.009, -1)
        teile.ebene(m, [(0.010, 0.06), (0.022, 0.075), (0.022, 0.10)], tasten, "y", -0.009, -1)
        teile.ebene(m, [(0.060, 0.06), (0.048, 0.10), (0.048, 0.075)], tasten, "y", -0.009, -1)
        m.rf("+y", 0.001, (-0.03, 0.03), (0.09, 0.15), sticker)


# ------------------------------------------------------------------------------
# 3D-Drucker 1: offener Drucker mit verfahrbarem Bett (Y) und Kopf auf der X-Brücke
# ------------------------------------------------------------------------------

D1_DUESE = (0.0, -0.040, 0.114)
D1_BETT = (0.0, -0.040, 0.112)


@modell("drucker_1")
def drucker_1(m):
    R = M("metall", "#2c2f33")
    S = M("plastik", "#1b1c1e")
    anzeige = M("leuchtend", "#a6d5cc", emit=1.0)
    filament = M("plastik", "#c27a3e")
    chrom = M("chrom", "#c3c7ca")
    # Füße, Grundrahmen, Y-Schiene, Ständer, Querprofil oben
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.quader((sx * 0.20 - 0.015, sy * 0.19 - 0.015, 0.0), (sx * 0.20 + 0.015, sy * 0.19 + 0.015, 0.02), S)
        m.quader((sx * 0.20 - 0.01, -0.21, 0.02), (sx * 0.20 + 0.01, 0.21, 0.06), R)
        m.quader((sx * 0.20 - 0.01, -0.01, 0.06), (sx * 0.20 + 0.01, 0.03, 0.47), R, ohne="-z")
    for sy in (-1, 1):
        m.quader((-0.19, sy * 0.19 - 0.01, 0.02), (0.19, sy * 0.19 + 0.01, 0.06), R, ohne="-x +x")
    m.quader((-0.02, -0.18, 0.04), (0.02, 0.18, 0.08), R)
    m.quader((-0.21, -0.01, 0.47), (0.21, 0.03, 0.49), R)
    # X-Brücke mit Z-Schlitten, X-Motor, Zahnriemen; Z-Motor mit Gewindespindel; Extruder
    m.quader((-0.19, -0.03, 0.165), (0.19, -0.01, 0.185), R)
    for sx in (-1, 1):
        m.quader((sx * 0.20 - 0.03, -0.035, 0.15), (sx * 0.20 + 0.03, 0.07, 0.20), S)
    m.quader((-0.19, -0.075, 0.155), (-0.15, -0.035, 0.195), S)
    m.rf("-y", -0.031, (-0.15, 0.17), (0.172, 0.178), S)
    m.quader((-0.235, 0.035, 0.06), (-0.195, 0.075, 0.10), S)
    m.zyl((-0.215, 0.055, 0.10), (-0.215, 0.055, 0.46), 0.004, 6, chrom)
    m.quader((-0.25, -0.03, 0.40), (-0.21, 0.03, 0.45), S)
    m.stab((-0.255, -0.02, 0.45), (-0.255, 0.02, 0.41), 0.012, 0.008, chrom, normale=(1.0, 0.0, 0.0))
    # Steuerkasten vorne rechts mit Anzeige und Drehknopf
    m.quader((0.10, -0.26, 0.0), (0.24, -0.19, 0.075), S, fase=0.004)
    m.rf("-y", -0.261, (0.115, 0.195), (0.022, 0.062), anzeige)
    m.zyl((0.222, -0.26, 0.042), (0.222, -0.275, 0.042), 0.009, 8, chrom)
    # Rollenhalter oben mit Filamentrolle
    zr = 0.595
    for sx in (-1, 1):
        m.quader((sx * 0.045 - 0.005, -0.005, 0.49), (sx * 0.045 + 0.005, 0.015, zr + 0.01), S, ohne="-z")
    m.zyl((-0.05, 0.005, zr), (0.05, 0.005, zr), 0.006, 6, chrom)
    for sx in (-1, 1):
        xa, xb = sorted((sx * 0.027, sx * 0.033))
        m.zyl((xa, 0.005, zr), (xb, 0.005, zr), 0.10, 12, S, glatt=None)
    m.zyl((-0.027, 0.005, zr), (0.027, 0.005, zr), 0.088, 12, filament, glatt=None, deckel=(False, False))
    m.punkt("drucker_1_kopf", D1_DUESE)
    m.punkt("drucker_1_bett", D1_BETT)


@modell("drucker_1_kopf")
def drucker_1_kopf(m):
    S = M("plastik", "#1b1c1e")
    platte = M("metall", "#2c2f33")
    block = M("metall", "#b8bbbe")
    luefter = M("metall", "#6c7075")
    duese = M("gold", "#b08d3c")
    x, y, z = D1_DUESE
    m.quader((x - 0.035, -0.037, 0.150), (x + 0.035, -0.031, 0.205), platte)
    m.quader((x - 0.026, -0.068, 0.128), (x + 0.026, -0.037, 0.188), S, fase=0.004)
    m.zyl((x, -0.068, 0.160), (x, -0.071, 0.160), 0.018, 8, luefter)
    m.quader((x - 0.011, y - 0.009, 0.120), (x + 0.013, y + 0.009, 0.132), block)
    m.zyl((x, y, 0.120), (x, y, z), 0.004, 6, duese, r1=0.0012)
    m.quader((x + 0.018, -0.076, 0.122), (x + 0.03, -0.045, 0.132), S)
    m.drehpunkt(D1_DUESE)


@modell("drucker_1_bett")
def drucker_1_bett(m):
    pei = M("plastik", "#2b2d30")
    alu = M("metall", "#a7abaf")
    knopf = M("plastik", "#c27a3e")
    x, y, z = D1_BETT
    a = 0.118
    m.quader((x - a, y - a, z - 0.004), (x + a, y + a, z), pei)
    m.quader((x - a + 0.005, y - a + 0.005, z - 0.010), (x + a - 0.005, y + a - 0.005, z - 0.004), alu)
    m.quader((x - 0.09, y - 0.10, z - 0.030), (x + 0.09, y + 0.10, z - 0.024), alu)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = x + sx * 0.10, y + sy * 0.10
            m.zyl((cx, cy, z - 0.024), (cx, cy, z - 0.010), 0.005, 6, alu, deckel=(False, False))
            m.zyl((cx, cy, z - 0.040), (cx, cy, z - 0.030), 0.014, 8, knopf, glatt=None)
    m.drehpunkt(D1_BETT)


# ------------------------------------------------------------------------------
# 3D-Drucker 2: geschlossener Drucker; die Glastür ist offen und liegt flach an der linken Seite, Bett fährt in Z
# ------------------------------------------------------------------------------

D2_DUESE = (0.0, -0.020, 0.300)
D2_BETT = (0.0, -0.020, 0.298)


@modell("drucker_2")
def drucker_2(m):
    dunkel = M("lack", "#3b3e43")
    hell = M("lack", "#c7cacd")
    glas = M("glas", "#b7cbd2")
    S = M("plastik", "#1c1d1f")
    licht = M("leuchtend", "#d3e8f4", emit=1.0)
    chrom = M("chrom", "#c3c7ca")
    X, Y0, Y1, H, zb, w = 0.26, -0.26, 0.26, 0.62, 0.08, 0.015
    xi, yi = X - w, Y1 - w
    # Füße, Unterteil, Seitenwände, Rückwand
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.quader((sx * 0.22 - 0.02, sy * 0.22 - 0.02, 0.0), (sx * 0.22 + 0.02, sy * 0.22 + 0.02, 0.012), S)
    m.quader((-X, Y0, 0.012), (X, Y1, zb), dunkel, ohne="+z")
    for sx in (-1, 1):
        xa, xb = sorted((sx * X, sx * xi))
        m.quader((xa, Y0, zb), (xb, Y1, H), dunkel, ohne="-z +z")
    m.quader((-xi, yi, zb), (xi, Y1, H), dunkel, ohne="-x +x -z +z")
    # Deckel: Rahmen und Glas (darunter der Bauraum)
    for (x0, y0), (x1, y1), oh in (((-X, Y0), (X, Y0 + 0.03), ""), ((-X, Y1 - 0.03), (X, Y1), ""),
                                   ((-X, Y0 + 0.03), (-X + 0.03, Y1 - 0.03), "-y +y"),
                                   ((X - 0.03, Y0 + 0.03), (X, Y1 - 0.03), "-y +y")):
        m.quader((x0, y0, H), (x1, y1, H + 0.012), hell, ohne=oh)
    m.rf("+z", H + 0.006, (-X + 0.03, X - 0.03), (Y0 + 0.03, Y1 - 0.03), glas)
    # Frontrahmen um die Öffnung, innen ein Querträger mit Lichtleiste
    yf = Y0 - 0.006
    for (x0, z0), (x1, z1) in (((-X, H - 0.04), (X, H)), ((-X, zb - 0.01), (X, zb + 0.02)),
                               ((-X, zb + 0.02), (-X + 0.02, H - 0.04)), ((X - 0.02, zb + 0.02), (X, H - 0.04))):
        m.quader((x0, yf, z0), (x1, Y0, z1), hell, ohne="+y")
    m.quader((-xi, Y0, H - 0.04), (xi, Y0 + 0.03, H), dunkel, ohne="-x +x -y +z")
    m.quader((-0.20, Y0 + 0.008, H - 0.052), (0.20, Y0 + 0.022, H - 0.04), licht, ohne="+z")
    # Front des Unterteils: Blende, Anzeige, Taste, Kartenschlitz
    m.rf("-y", Y0 - 0.001, (-X + 0.01, X - 0.01), (0.016, zb - 0.012), hell)
    m.rf("-y", Y0 - 0.002, (-0.20, -0.10), (0.024, 0.060), licht)
    m.zyl((0.20, Y0 - 0.001, 0.042), (0.20, Y0 - 0.008, 0.042), 0.010, 8, S)
    m.rf("-y", Y0 - 0.002, (0.10, 0.13), (0.036, 0.042), S)
    # Bauraum: Boden, Y-Schienen an den Seitenwänden, Schlitten, X-Brücke, Führungsstangen und Spindel
    m.rf("+z", zb, (-xi, xi), (Y0, yi), S)
    zs = 0.46
    for sx in (-1, 1):
        xa, xb = sorted((sx * xi, sx * (xi - 0.015)))
        m.quader((xa, Y0 + 0.03, zs), (xb, yi, zs + 0.015), S, ohne=("-x" if sx < 0 else "+x") + " +y")
        xa, xb = sorted((sx * 0.20, sx * 0.23))
        m.quader((xa, -0.035, 0.42), (xb, 0.025, zs + 0.015), S)
        m.zyl((sx * 0.20, 0.225, zb), (sx * 0.20, 0.225, H), 0.005, 6, chrom, deckel=(False, True))
    m.quader((-0.20, -0.015, 0.42), (0.20, 0.005, 0.445), S, ohne="-x +x")
    m.zyl((0.0, 0.232, zb), (0.0, 0.232, H), 0.006, 6, chrom, deckel=(False, True))
    # Glastür: um 180° aufgeklappt, liegt flach vor der linken Seitenwand; Scharniere vorne, Griff hinten
    xt = -X - 0.006
    m.poly([(xt, Y0 + 0.006, zb + 0.004), (xt, Y1 - 0.006, zb + 0.004), (xt, Y1 - 0.006, H - 0.004),
            (xt, Y0 + 0.006, H - 0.004)], glas, (-1.0, 0.0, 0.0))
    for z0, z1 in ((zb + 0.004, zb + 0.024), (H - 0.024, H - 0.004)):
        m.quader((xt - 0.004, Y0 + 0.006, z0), (-X, Y1 - 0.006, z1), S, ohne="+x")
    for z in (zb + 0.06, H - 0.10):
        m.zyl((-X - 0.005, Y0 - 0.005, z), (-X - 0.005, Y0 - 0.005, z + 0.04), 0.007, 6, S)
    m.quader((xt - 0.016, Y1 - 0.05, 0.28), (xt, Y1 - 0.035, 0.44), S)
    # Lüftungsschlitze rechts, Filamentrolle hinten
    for i in range(4):
        z = 0.50 + i * 0.025
        m.rf("+x", X + 0.001, (-0.15, 0.15), (z, z + 0.010), S)
    zr = 0.36
    m.zyl((0.0, Y1, zr), (0.0, Y1 + 0.09, zr), 0.012, 6, S)
    for ya, yb in ((Y1 + 0.02, Y1 + 0.026), (Y1 + 0.079, Y1 + 0.085)):
        m.zyl((0.0, ya, zr), (0.0, yb, zr), 0.10, 12, S, glatt=None)
    m.zyl((0.0, Y1 + 0.026, zr), (0.0, Y1 + 0.079, zr), 0.088, 12, hell, glatt=None, deckel=(False, False))
    m.punkt("drucker_2_kopf", D2_DUESE)
    m.punkt("drucker_2_bett", D2_BETT)


@modell("drucker_2_kopf")
def drucker_2_kopf(m):
    gehaeuse = M("lack", "#3b3e43")
    front = M("lack", "#c7cacd")
    S = M("plastik", "#1c1d1f")
    duese = M("gold", "#b08d3c")
    x, y, z = D2_DUESE
    m.quader((x - 0.032, y - 0.025, z + 0.014), (x + 0.032, y + 0.035, z + 0.12), gehaeuse, fase=0.004)
    m.quader((x - 0.028, y - 0.031, z + 0.04), (x + 0.028, y - 0.025, z + 0.112), front, ohne="+y")
    m.zyl((x, y - 0.031, z + 0.076), (x, y - 0.035, z + 0.076), 0.017, 8, S)
    m.quader((x - 0.022, y - 0.030, z + 0.006), (x + 0.022, y - 0.008, z + 0.014), S)
    m.zyl((x, y, z + 0.014), (x, y, z), 0.005, 6, duese, r1=0.0012)
    m.drehpunkt(D2_DUESE)


@modell("drucker_2_bett")
def drucker_2_bett(m):
    platte = M("metall", "#9c8a5e")
    rahmen = M("plastik", "#1c1d1f")
    alu = M("metall", "#a7abaf")
    x, y, z = D2_BETT
    a = 0.16
    m.quader((x - a, y - a, z - 0.003), (x + a, y + a, z), platte)
    m.quader((x - a + 0.004, y - a + 0.004, z - 0.012), (x + a - 0.004, y + a - 0.004, z - 0.003), alu)
    for sx in (-1, 1):
        m.quader((x + sx * 0.20 - 0.015, 0.08, z - 0.030), (x + sx * 0.20 + 0.015, 0.24, z - 0.012), rahmen)
    m.quader((x - 0.185, y + a - 0.01, z - 0.030), (x + 0.185, 0.24, z - 0.012), rahmen)
    m.drehpunkt(D2_BETT)


# ------------------------------------------------------------------------------
# 3D-Drucker 3: Industriedrucker mit offenem Bauraum, Bett fährt in Z
# ------------------------------------------------------------------------------

D3_X0, D3_X1 = -0.56, 0.30            # Bauraum in X
D3_DUESE = (-0.13, -0.02, 0.842)
D3_BETT = (-0.13, -0.02, 0.840)


@modell("drucker_3")
def drucker_3(m):
    weiss = M("lack", "#d8dad7")
    dunkel = M("lack", "#34373c")
    gelb = M("lack", "#d1a12c")
    licht = M("leuchtend", "#d6eaf6", emit=1.0)
    S = M("plastik", "#1c1d1f")
    stahl = M("metall", "#8f949a")
    X, Y0, Y1 = 0.60, -0.45, 0.45
    zs, zu, zo, H = 0.08, 0.62, 1.40, 1.60
    yr = 0.41
    # Sockel, Unterschrank, Oberteil, linke Wand, Bediensäule rechts, Rückwand; innen dunkel verkleidet
    m.quader((-X + 0.03, Y0 + 0.03, 0.0), (X - 0.03, Y1 - 0.03, zs), dunkel, ohne="-z +z")
    m.quader((-X, Y0, zs), (X, Y1, zu), weiss, ohne="+z")
    m.quader((-X, Y0, zo), (X, Y1, H), weiss, ohne="-z")
    m.quader((-X, Y0, zu), (D3_X0, Y1, zo), weiss, ohne="-z +z +x")
    m.quader((D3_X1, Y0, zu), (X, Y1, zo), weiss, ohne="-z +z -x")
    m.quader((D3_X0, yr, zu), (D3_X1, Y1, zo), weiss, ohne="-z +z -x +x -y")
    m.rf("+x", D3_X0, (Y0, yr), (zu, zo), dunkel)
    m.rf("-x", D3_X1, (Y0, yr), (zu, zo), dunkel)
    m.rf("-y", yr, (D3_X0, D3_X1), (zu, zo), dunkel)
    m.rf("+z", zu, (D3_X0, D3_X1), (Y0, yr), dunkel)
    m.rf("-z", zo, (D3_X0, D3_X1), (Y0, yr), dunkel)
    # Lichtleiste, X-Brücke, Führungsstangen
    m.quader((D3_X0 + 0.04, Y0 + 0.02, zo - 0.018), (D3_X1 - 0.04, Y0 + 0.04, zo), licht, ohne="+z")
    m.quader((D3_X0, 0.02, 1.00), (D3_X1, 0.06, 1.04), stahl, ohne="-x +x")
    for x in (D3_X0 + 0.08, D3_X1 - 0.08):
        m.zyl((x, 0.36, zu), (x, 0.36, zo), 0.012, 6, stahl, deckel=(False, False))
    # gelber Sicherheitsrahmen um den Bauraum
    yf = Y0 - 0.002
    for (x0, z0), (x1, z1) in (((D3_X0 - 0.03, zo), (D3_X1 + 0.03, zo + 0.03)),
                               ((D3_X0 - 0.03, zu - 0.03), (D3_X1 + 0.03, zu)),
                               ((D3_X0 - 0.03, zu), (D3_X0, zo)), ((D3_X1, zu), (D3_X1 + 0.03, zo))):
        m.rf("-y", yf, (x0, x1), (z0, z1), gelb)
    # Unterschrank mit zwei Türen und Griffen
    m.rf("-y", yf, (-0.003, 0.003), (zs + 0.03, zu - 0.07), S)
    m.rf("-y", yf, (-X + 0.02, X - 0.02), (zu - 0.068, zu - 0.062), S)
    for x in (-0.06, 0.06):
        m.quader((x - 0.01, Y0 - 0.03, 0.30), (x + 0.01, Y0, 0.46), stahl, ohne="+y")
    # Bediensäule: Touchscreen, Not-Aus auf gelbem Feld, Schlüsselschalter
    m.quader((0.35, Y0 - 0.012, 1.02), (0.55, Y0, 1.30), S, ohne="+y")
    m.rf("-y", Y0 - 0.013, (0.36, 0.54), (1.035, 1.285), licht)
    m.quader((0.40, Y0 - 0.004, 0.80), (0.50, Y0, 0.90), gelb, ohne="+y")
    m.zyl((0.45, Y0 - 0.004, 0.85), (0.45, Y0 - 0.03, 0.85), 0.03, 8, S)
    m.zyl((0.45, Y0, 0.72), (0.45, Y0 - 0.012, 0.72), 0.012, 6, stahl, deckel=(False, True))
    # Oberteil: Lüftungsschlitze, Typenschild; Seitengitter rechts
    for i in range(5):
        z = 1.45 + i * 0.022
        m.rf("-y", yf, (-0.50, 0.10), (z, z + 0.010), S)
    m.rf("-y", yf, (0.30, 0.52), (1.47, 1.53), dunkel)
    for i in range(6):
        z = 0.95 + i * 0.03
        m.rf("+x", X + 0.002, (-0.20, 0.20), (z, z + 0.014), S)
    # Signalsäule oben
    xt, yt = 0.48, 0.30
    m.zyl((xt, yt, H), (xt, yt, H + 0.03), 0.035, 8, S)
    m.zyl((xt, yt, H + 0.03), (xt, yt, H + 0.07), 0.012, 6, stahl, deckel=(False, False))
    m.zyl((xt, yt, H + 0.07), (xt, yt, H + 0.11), 0.03, 8, S, glatt=None)
    m.zyl((xt, yt, H + 0.11), (xt, yt, H + 0.15), 0.03, 8, gelb, glatt=None, deckel=(False, False))
    m.zyl((xt, yt, H + 0.15), (xt, yt, H + 0.19), 0.03, 8, licht, glatt=None, deckel=(False, False))
    m.zyl((xt, yt, H + 0.19), (xt, yt, H + 0.20), 0.026, 8, S, glatt=None)
    m.punkt("drucker_3_kopf", D3_DUESE)
    m.punkt("drucker_3_bett", D3_BETT)


@modell("drucker_3_kopf")
def drucker_3_kopf(m):
    gehaeuse = M("metall", "#8f949a")
    front = M("lack", "#d8dad7")
    S = M("plastik", "#1c1d1f")
    duese = M("gold", "#b08d3c")
    x, y, z = D3_DUESE
    m.quader((x - 0.07, y - 0.05, z + 0.03), (x + 0.07, 0.065, z + 0.158), gehaeuse, fase=0.006)
    m.quader((x - 0.065, y - 0.056, z + 0.04), (x + 0.065, y - 0.05, z + 0.15), front, ohne="+y")
    for dx in (-0.03, 0.03):
        m.zyl((x + dx, y - 0.056, z + 0.10), (x + dx, y - 0.06, z + 0.10), 0.02, 8, S)
    m.quader((x - 0.025, y - 0.02, z + 0.012), (x + 0.045, y + 0.02, z + 0.03), gehaeuse)
    m.zyl((x, y, z + 0.012), (x, y, z), 0.006, 6, duese, r1=0.0015)
    m.zyl((x + 0.03, y, z + 0.012), (x + 0.03, y, z + 0.006), 0.005, 6, duese, r1=0.0015)
    m.drehpunkt(D3_DUESE)


@modell("drucker_3_bett")
def drucker_3_bett(m):
    platte = M("metall", "#4b4e53")
    rahmen = M("metall", "#8f949a")
    S = M("plastik", "#1c1d1f")
    x, y, z = D3_BETT
    ax, ay = 0.36, 0.33
    m.quader((x - ax, y - ay, z - 0.012), (x + ax, y + ay, z), platte)
    m.quader((x - ax + 0.02, y - ay + 0.02, z - 0.05), (x + ax - 0.02, y + ay - 0.02, z - 0.012), rahmen,
             ohne="+z")
    for xs in (D3_X0 + 0.08, D3_X1 - 0.08):
        m.quader((xs - 0.03, y + ay - 0.02, z - 0.05), (xs + 0.03, 0.39, z - 0.012), rahmen)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = x + sx * (ax - 0.03), y + sy * (ay - 0.03)
            m.quader((cx - 0.02, cy - 0.02, z), (cx + 0.02, cy + 0.02, z + 0.006), S, ohne="-z")
    m.drehpunkt(D3_BETT)


# ------------------------------------------------------------------------------
# Gedruckte Teile
# ------------------------------------------------------------------------------

@modell("druck_figur")
def druck_figur(m):
    """Kleiner Roboter auf runder Platte."""
    pla = M("plastik", "#6f8fad")
    dunkel = M("plastik", "#2b2d31")
    m.zyl((0.0, 0.0, 0.0), (0.0, 0.0, 0.006), 0.028, 10, pla, glatt=None)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.004, sx * 0.013))
        m.quader((x0, -0.006, 0.006), (x1, 0.006, 0.036), pla)
        x0, x1 = sorted((sx * 0.018, sx * 0.026))
        m.quader((x0, -0.005, 0.044), (x1, 0.005, 0.072), pla)
    m.quader((-0.018, -0.012, 0.036), (0.018, 0.012, 0.076), pla, fase=0.002)
    m.quader((-0.014, -0.012, 0.078), (0.014, 0.012, 0.104), pla, fase=0.002)
    m.zyl((0.0, 0.0, 0.104), (0.0, 0.0, 0.114), 0.0015, 4, dunkel, deckel=(False, False))
    m.kugel((0.0, 0.0, 0.117), 0.004, 6, 3, dunkel)
    for x in (-0.006, 0.006):
        m.rf("-y", -0.013, (x - 0.003, x + 0.003), (0.088, 0.095), dunkel)
    m.rf("-y", -0.013, (-0.006, 0.006), (0.082, 0.084), dunkel)
    m.rf("-y", -0.013, (-0.010, 0.010), (0.050, 0.064), dunkel)


@modell("druck_handyhalter")
def druck_handyhalter(m):
    """Handyständer: Fuß mit Lippe vorne, schräge Lehne (65°), Stützrippe hinten."""
    pla = M("plastik", "#c27a3e")
    w = 0.04
    m.quader((-w, -0.05, 0.0), (w, 0.05, 0.008), pla, fase=0.002, kanten="+z")
    m.quader((-w, -0.05, 0.008), (w, -0.038, 0.024), pla, fase=0.002, kanten="+z")
    a = math.radians(65.0)
    d = V((0.0, math.cos(a), math.sin(a)))
    p0 = V((0.0, -0.018, 0.006))
    p1 = p0 + d * 0.118
    bau.platte3d(m, [(-w, p0.y, p0.z), (w, p0.y, p0.z), (w, p1.y, p1.z), (-w, p1.y, p1.z)], 0.008, pla)
    q = p0 + d * 0.085 + V((0.0, math.sin(a), -math.cos(a))) * 0.004
    bau.platte3d(m, [(0.0, 0.046, 0.008), (0.0, q.y, q.z), (0.0, -0.014, 0.008)], 0.008, pla)


@modell("druck_vase")
def druck_vase(m):
    """Gedrehte Vase (Spiralmodus): Achteck, das sich nach oben um 45° dreht, innen hohl."""
    pla = M("plastik", "#7f9b85")
    innen = M("plastik", "#57705d")
    n = 8
    tw = math.radians(45.0) / 0.22

    def ring(z, r):
        return [(r * math.cos(tw * z + 2 * math.pi * k / n), r * math.sin(tw * z + 2 * math.pi * k / n), z)
                for k in range(n)]
    prof = [(0.0, 0.040), (0.03, 0.054), (0.08, 0.060), (0.14, 0.046), (0.19, 0.036), (0.22, 0.042),
            (0.22, 0.038), (0.17, 0.033)]
    ringe = [ring(z, r) for z, r in prof]
    m.loft(ringe, pla, deckel=(True, True), mats=[pla] * 6 + [innen])
    m.poly([(x, y, z + 0.001) for x, y, z in ringe[-1]], innen, (0.0, 0.0, 1.0))


@modell("druck_rakete")
def druck_rakete(m):
    weiss = M("plastik", "#e2e0d8")
    rot = M("plastik", "#b4483b")
    dunkel = M("plastik", "#2c2e32")
    m.dreh([(0.0, 0.02), (0.012, 0.02), (0.017, 0.035), (0.018, 0.05), (0.018, 0.16), (0.0152, 0.195)], 10, weiss,
           glatt=None)
    m.dreh([(0.0, 0.195), (0.0152, 0.195), (0.0105, 0.222), (0.0045, 0.242), (0.0, 0.25)], 10, rot, glatt=None)
    m.dreh([(0.0, 0.022), (0.006, 0.022), (0.009, 0.008), (0.0, 0.008)], 8, dunkel, glatt=None)
    m.zyl((0.0, 0.0, 0.06), (0.0, 0.0, 0.07), 0.0186, 10, rot, glatt=None, deckel=(False, False))
    for k in range(4):
        w = k * math.pi / 2
        c, s = math.cos(w), math.sin(w)
        pts = [(r * c, r * s, z) for r, z in ((0.011, 0.075), (0.011, 0.022), (0.042, 0.0), (0.042, 0.032))]
        bau.platte3d(m, pts, 0.004, rot)
    m.zyl((0.0, -0.016, 0.13), (0.0, -0.020, 0.13), 0.007, 8, dunkel)


@modell("druck_schachfigur")
def druck_schachfigur(m):
    """Turm."""
    pla = M("plastik", "#2d2e31")
    m.dreh([(0.0, 0.0), (0.024, 0.0), (0.024, 0.007), (0.020, 0.012), (0.015, 0.020), (0.0135, 0.064),
            (0.0185, 0.072), (0.0185, 0.084), (0.0, 0.084)], 10, pla, glatt=None)
    for k in range(4):
        w = math.pi / 4 + k * math.pi / 2
        with m.trafo(bau.T(0.0125 * math.cos(w), 0.0125 * math.sin(w), 0.084) @ bau.R(math.degrees(w), 'Z')):
            m.quader((-0.005, -0.006, 0.0), (0.005, 0.006, 0.012), pla)


@modell("druck_helm")
def druck_helm(m):
    """Gedruckter Helm mit T-Visier und Kamm."""
    grau = M("plastik", "#9a9da0")
    dunkel = M("plastik", "#2b2d30")
    rot = M("plastik", "#a8483c")
    n = 12
    ringe = [(0.00, 0.105, 0.135), (0.05, 0.115, 0.147), (0.10, 0.12, 0.152), (0.155, 0.118, 0.148),
             (0.21, 0.10, 0.126), (0.25, 0.066, 0.083)]
    pts = [[V((rx * math.cos(math.radians(-105.0 + 30.0 * k)), ry * math.sin(math.radians(-105.0 + 30.0 * k)), z))
            for k in range(n)] for z, rx, ry in ringe]

    def mat(j, k):
        if j == 2 and k in (11, 0, 1):
            return dunkel
        if j in (0, 1) and k == 0:
            return dunkel
        return grau
    for j in range(len(pts) - 1):
        for k in range(n):
            q = [pts[j][k], pts[j][(k + 1) % n], pts[j + 1][(k + 1) % n], pts[j + 1][k]]
            mp = (q[0] + q[1] + q[2] + q[3]) / 4
            m.poly(q, mat(j, k), (mp.x, mp.y, 0.3 * mp.z))
    spitze = V((0.0, 0.0, 0.278))
    for k in range(n):
        q = [pts[-1][k], pts[-1][(k + 1) % n], spitze]
        m.poly(q, grau, (0.0, 0.0, 1.0))
    m.poly(list(reversed(pts[0])), dunkel, (0.0, 0.0, -1.0))
    # Kamm: läuft auf der Oberfläche von vorne über den Scheitel nach hinten
    m.sweep([(0.0, -0.125, 0.20), (0.0, -0.07, 0.2535), (0.0, 0.02, 0.271), (0.0, 0.093, 0.238), (0.0, 0.133, 0.18)],
            bau.rechteck(-0.008, -0.006, 0.026, 0.006), rot, normale=(1.0, 0.0, 0.0))


# ------------------------------------------------------------------------------
# Paket, Paketstapel
# ------------------------------------------------------------------------------

def _etikett(m, seite, wert, u0, u1, v0, v1, schild, druck):
    """Versandetikett mit Strichcode und drei Textzeilen auf der Fläche seite ("+z" oder "-y") bei wert;
    u = X-Bereich, v = Y-Bereich (oben) bzw. Z-Bereich (vorne)."""
    m.rf(seite, wert, (u0, u1), (v0, v1), schild)
    w2 = wert + (0.001 if seite[0] == "+" else -0.001)
    x = u0 + 0.01
    for w in (0.004, 0.002, 0.006, 0.002, 0.003, 0.005, 0.002, 0.004, 0.003, 0.002):
        if x + w > u1 - 0.01:
            break
        m.rf(seite, w2, (x, x + w), (v0 + 0.01, v0 + 0.035), druck)
        x += w + 0.003
    for k in range(3):
        v = v0 + 0.05 + k * 0.016
        if v + 0.006 < v1 - 0.005:
            m.rf(seite, w2, (u0 + 0.01, u1 - 0.02 - 0.015 * k), (v, v + 0.006), druck)


def _karton(m, a, b, mats, etikett=None, pfeile=False):
    """Karton zwischen den Ecken a und b mit Klebeband über den Deckel und an Front und Rückseite;
    etikett: None, "oben" oder "vorne"; pfeile: „Oben“-Pfeile auf der +X-Seite."""
    pappe, band, schild, druck = mats
    (x0, y0, z0), (x1, y1, z1) = a, b
    m.quader((x0, y0, z0), (x1, y1, z1), pappe)
    xm = (x0 + x1) / 2
    bb = min(0.025, (x1 - x0) * 0.08)
    lg = min(0.07, (z1 - z0) * 0.35)
    m.rf("+z", z1 + 0.001, (xm - bb, xm + bb), (y0, y1), band)
    m.rf("-y", y0 - 0.001, (xm - bb, xm + bb), (z1 - lg, z1), band)
    m.rf("+y", y1 + 0.001, (xm - bb, xm + bb), (z1 - lg, z1), band)
    if etikett == "oben":
        u0 = xm + bb + 0.02
        _etikett(m, "+z", z1 + 0.001, u0, min(x1 - 0.02, u0 + 0.13), y0 + 0.03, min(y1 - 0.03, y0 + 0.13),
                 schild, druck)
    elif etikett == "vorne":
        _etikett(m, "-y", y0 - 0.001, x0 + 0.03, min(xm - bb - 0.02, x0 + 0.16), z0 + 0.04,
                 min(z1 - lg - 0.02, z0 + 0.14), schild, druck)
    if pfeile:
        for dy in (-0.03, 0.03):
            yc = (y0 + y1) / 2 + dy
            zc = z0 + (z1 - z0) * 0.62
            teile.ebene(m, [(yc - 0.018, zc), (yc + 0.018, zc), (yc, zc + 0.03)], druck, "x", x1 + 0.001, 1)
            m.rf("+x", x1 + 0.001, (yc - 0.006, yc + 0.006), (zc - 0.035, zc), druck)


@modell("paket")
def paket(m):
    mats = (M("holz", "#b08a5a"), M("plastik", "#c8b58e"), M("schild", "#efede6"), M("plastik", "#2c2d30"))
    _karton(m, (-0.20, -0.15, 0.0), (0.20, 0.15, 0.25), mats, etikett="oben", pfeile=True)


@modell("paketstapel")
def paketstapel(m):
    hell, dunkel_ = M("holz", "#b08a5a"), M("holz", "#9a7549")
    band, schild, druck = M("plastik", "#c8b58e"), M("schild", "#efede6"), M("plastik", "#2c2d30")
    stapel = [((-0.60, -0.40, 0.0), (-0.01, 0.00, 0.40), hell, "vorne", False),
              ((0.01, -0.40, 0.0), (0.60, -0.02, 0.40), dunkel_, None, True),
              ((-0.60, 0.02, 0.0), (0.10, 0.40, 0.40), dunkel_, None, False),
              ((0.12, 0.00, 0.0), (0.60, 0.40, 0.40), hell, None, True),
              ((-0.55, -0.38, 0.40), (0.05, 0.02, 0.76), dunkel_, "vorne", False),
              ((0.08, -0.36, 0.40), (0.56, 0.06, 0.72), hell, None, True),
              ((-0.50, 0.08, 0.40), (0.50, 0.38, 0.74), hell, "oben", False),
              ((-0.40, -0.30, 0.76), (0.10, 0.10, 1.06), hell, None, False),
              ((0.12, -0.34, 0.72), (0.52, 0.04, 1.00), dunkel_, "oben", True)]
    for a, b, pappe, etikett, pfeile in stapel:
        _karton(m, a, b, (pappe, band, schild, druck), etikett=etikett, pfeile=pfeile)
    with m.trafo(bau.T(-0.13, -0.09, 1.06) @ bau.R(10.0, 'Z')):
        _karton(m, (-0.17, -0.13, 0.0), (0.17, 0.13, 0.24), (dunkel_, band, schild, druck), etikett="oben")
