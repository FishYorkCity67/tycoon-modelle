# -*- coding: utf-8 -*-
"""
Byte Tycoon – Welt 3: eigener Laden in drei Stufen (leer, eingerichtet, edel), Ladentheke, Bistrotisch,
Bistrostuhl, Ampel, Zebrastreifen, Foodtruck mit Seitenklappe.

Die Läden sind Erdgeschoss-Stücke (Art „stock“, 8 × 8 × 3 m) im Raster des Altbaus: gleiche Fassadenebene,
gleiches Gurtgesims, das Fallrohr an derselben Stelle. So passen altbau_og und altbau_dach darüber, und alle
drei Stufen ersetzen einander am selben Platz. Anders als die Altbau-Geschosse sind sie innen begehbar: Boden
bei z = 0,02, Decke bei 2,90, Tür in der Mitte der Fassade, oben mit einer Decke geschlossen.

Straßen-Stücke (hier der Zebrastreifen, später Straße gerade, Kurve, Kreuzung): gefahren wird entlang Y, die
Asphalt-Oberkante liegt bei z = 0 (dort stehen die Räder). Ein Stück ist ein Fahrstreifen von 4 m: am Rand −X
liegt die Rinne (0,25 m) vor dem Bordstein, am Rand +X die Straßenmitte. Eine zweispurige Straße sind zwei
Stücke nebeneinander, das zweite um 180° gedreht. Die Konstanten STR_* nutzen die Stadt-Stücke mit.

Der Foodtruck schwebt wie die Autos ohne Räder (pkw_rad … pkw_rad_4). Die Verkaufsluke liegt auf der rechten
Fahrzeugseite (−X, zum Gehweg). Die Seitenklappe ist ein eigenes Modell mit dem Ursprung in der Scharnierlinie an
ihrer Oberkante; zum Öffnen dreht das Spiel sie um +Y, bei 90° steht sie waagrecht als Vordach.
"""
import math

import bau
import teile
from bau import V, modell
from modelle_strasse import (AB, AD, AH, AHI, AY, ROHR, altbau_huelle, altbau_mats, fallrohr,
                             graffiti_blasen, rueckfenster)
from modelle_verkehr import R_PKW, _band, achshoehe, blatt, kasten, radlauf, seitenkoerper, text_hinten
from modelle_zubehoer import kasse_basis


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


DECAL = 0.010          # Abstand von Aufklebern auf Fassade und Boden

# Straßen-Stücke im 4-m-Raster (Zebrastreifen hier, Straße gerade/Kurve/Kreuzung, Gehweg, Rasen in
# modelle_stadt.py): Fahrstreifen entlang Y, Asphalt-Oberkante z = 0, Stücke reichen bis z = −STR_DICKE.
# Rinne am Rand −X, dort schließt der Gehweg an; sein Bordstein gehört zum Gehweg-Stück (dessen Kante +X).
# Gehweg und Rasen haben ihre Oberkante auf STR_BORD. Am Rand +X liegt die halbe Mittellinie.
STR_ASPHALT = "#4a4a4c"
STR_MARKE = "#dcd8cf"            # Fahrbahnmarkierung
STR_RINNE = 0.25                 # Breite der Rinne am Rand −X
STR_DICKE = 0.15
STR_BORD = 0.15                  # Bordstein-, Gehweg- und Rasenhöhe
STR_LINIE = (0.06, 1.0)          # Mittellinie am Rand +X: 6 cm pro Stück (zusammen 12 cm), Strich y −1 … +1

# ------------------------------------------------------------------------------
# Laden (Erdgeschoss unter altbau_og / altbau_dach)
# ------------------------------------------------------------------------------

L_FENSTER = ((-3.45, -0.80), (0.80, 3.45))       # Schaufenster in X
L_FZ = (0.45, 2.25)                              # Brüstung und Sturz der Schaufenster
L_TUER = (-0.55, 0.55, 2.30)                     # Tür: x0, x1, Sturz
L_XI, L_YI0, L_YI1 = 3.85, AY + AD, 3.83         # Innenwände: x ±, Fassade innen, Rückwand innen
L_ZB, L_ZD = 0.02, 2.90                          # Boden und Decke innen
L_YG = AY + 0.10                                 # Ebene der Schaufensterscheiben
L_YT = AY + 0.13                                 # Mitte der Türzarge
GESIMS = [(0.0, 0.0), (-0.04, 0.0), (-0.04, 0.05), (-0.11, 0.12), (-0.11, 0.16), (-0.08, 0.18), (0.0, 0.18)]
MK_X, MK_ZW, MK_AUS, MK_GEF, MK_VOL = 3.40, 2.38, 1.10, 0.18, 0.16    # Markise
SCHILD_Z = (2.50, 2.78)                          # Schildband über der Markise


def laden_huelle(m, mt, innen, rohr):
    """Fassade mit zwei Schaufenstern und Tür, Seiten- und Rückwand wie beim Altbau, Gurtgesims, Fallrohr;
    innen Boden, Decke und Wände, oben geschlossen. innen = {"boden", "wand", "decke", "schwelle"};
    rohr = (Standrohr, Rohr)."""
    loecher = [(L_FENSTER[0][0], L_FENSTER[0][1]) + L_FZ, (L_TUER[0], L_TUER[1], 0.0, L_TUER[2]),
               (L_FENSTER[1][0], L_FENSTER[1][1]) + L_FZ]
    altbau_huelle(m, mt, loecher)
    m.sweep([(-AB / 2, AY, 2.82), (AB / 2, AY, 2.82)], GESIMS, mt["wand"], normale=(0.0, 0.0, 1.0), offen=True)
    m.rf("+z", L_ZB, (-L_XI, L_XI), (L_YI0, L_YI1), innen["boden"])
    m.rf("-z", L_ZD, (-L_XI, L_XI), (L_YI0, L_YI1), innen["decke"])
    m.rf("+x", -L_XI, (L_YI0, L_YI1), (L_ZB, L_ZD), innen["wand"])
    m.rf("-x", L_XI, (L_YI0, L_YI1), (L_ZB, L_ZD), innen["wand"])
    m.rf("-y", L_YI1, (-L_XI, L_XI), (L_ZB, L_ZD), innen["wand"])
    m.rf("+z", AH, (-AB / 2, AB / 2), (AY, AHI), mt["wand"])
    m.quader((L_TUER[0], AY, 0.0), (L_TUER[1], L_YI0, L_ZB), innen["schwelle"], ohne="-z -x +x +y")
    x, y = ROHR
    m.zyl((x, y, 0.0), (x, y, 0.80), 0.06, 6, rohr[0], deckel=(False, True))
    fallrohr(m, rohr[1], 0.78, AH, (1.40, 2.40))


def schaufenster(m, xa, xb, rahmen, glas, brett, b=0.06, oberlicht=0.42, sprosse=False):
    """Scheibe bei L_YG (von außen sichtbar), Rahmen 12 mm davor und dahinter, außen Sohlbank, innen Brett."""
    za, zb = L_FZ
    m.rf("-y", L_YG, (xa, xb), (za, zb), glas)
    xm = (xa + xb) / 2
    for s, y in (("-y", L_YG - 0.012), ("+y", L_YG + 0.012)):
        m.rf(s, y, (xa, xb), (zb - b, zb), rahmen)
        m.rf(s, y, (xa, xb), (za, za + b), rahmen)
        m.rf(s, y, (xa, xa + b), (za + b, zb - b), rahmen)
        m.rf(s, y, (xb - b, xb), (za + b, zb - b), rahmen)
        zk = zb - b
        if oberlicht:
            zm = zb - oberlicht
            m.rf(s, y, (xa + b, xb - b), (zm - b / 2, zm + b / 2), rahmen)
            zk = zm - b / 2
        if sprosse:
            m.rf(s, y, (xm - b / 2, xm + b / 2), (za + b, zk), rahmen)
    m.quader((xa - 0.03, AY - 0.05, za - 0.03), (xb + 0.03, L_YG, za + 0.015), rahmen, fase=0.008,
             kanten="-y&+z", ohne="+y")
    m.quader((xa, L_YG + 0.012, za), (xb, L_YI0 + 0.05, za + 0.025), brett, ohne="-y -x +x")


def _fluegel(m, w, h, rahmen, glas, griff):
    """Türflügel lokal: Breite 0…w entlang X (Scharnier bei x = 0), Dicke ±0,025 in Y, Höhe 0,01…h."""
    d, s, zs = 0.025, 0.09, 0.22
    m.quader((0.0, -d, 0.01), (s, d, h), rahmen)
    m.quader((w - s, -d, 0.01), (w, d, h), rahmen)
    m.quader((s, -d, 0.01), (w - s, d, zs), rahmen, ohne="-x +x")
    m.quader((s, -d, h - s), (w - s, d, h), rahmen, ohne="-x +x")
    m.rf("-y", -0.005, (s, w - s), (zs, h - s), glas)
    m.rf("+y", 0.005, (s, w - s), (zs, h - s), glas)
    for sy in (-1.0, 1.0):
        ya = sy * (d + 0.05)
        m.zyl((w - 0.11, ya, 0.85), (w - 0.11, ya, 1.35), 0.014, 4, griff, w0=0.0)
        for zz in (0.90, 1.30):
            m.zyl((w - 0.11, sy * d, zz), (w - 0.11, ya, zz), 0.009, 4, griff, deckel=(False, False))


def ladentuer(m, zarge, fluegel, glas, griff, offen):
    """Zarge mit Oberlicht in der Türöffnung; Flügel zu oder 90° nach innen offen (Scharnier links)."""
    x0, x1, zt = L_TUER
    y, b, zk = L_YT, 0.06, 2.12
    m.quader((x0, y - 0.03, 0.0), (x0 + b, y + 0.03, zt), zarge, ohne="-x -z +z")
    m.quader((x1 - b, y - 0.03, 0.0), (x1, y + 0.03, zt), zarge, ohne="+x -z +z")
    m.quader((x0 + b, y - 0.03, zk), (x1 - b, y + 0.03, zk + 0.05), zarge, ohne="-x +x")
    m.quader((x0 + b, y - 0.03, zt - 0.04), (x1 - b, y + 0.03, zt), zarge, ohne="-x +x +z")
    m.rf("-y", y, (x0 + b, x1 - b), (zk + 0.05, zt - 0.04), glas)
    m.rf("+y", y, (x0 + b, x1 - b), (zk + 0.05, zt - 0.04), glas)
    w = x1 - x0 - 2 * b - 0.01
    if offen:
        M_ = bau.T(x0 + b + 0.025, y + 0.03, 0.0) @ bau.R(90.0, 'Z')
    else:
        M_ = bau.T(x0 + b + 0.005, y, 0.0)
    with m.trafo(M_):
        _fluegel(m, w, zk - 0.005, fluegel, glas, griff)


def markise(m, stoff, gestell, form="bogen", riss=False, kante=None):
    """Gelenkarm-Markise über Fenstern und Tür: Kassette an der Wand, Tuch (oben und unten sichtbar), Volant
    gebogt oder gerade, Fallstange, zwei Gelenkarme. riss: Mittelstück abgerissen, ein Fetzen hängt herab.
    kante: Material einer Paspel am geraden Volant."""
    x0, x1 = -MK_X, MK_X
    ya, za = AY - 0.15, MK_ZW
    ye, ze = AY - MK_AUS, MK_ZW - MK_GEF
    m.quader((x0 - 0.06, AY - 0.16, MK_ZW - 0.04), (x1 + 0.06, AY, MK_ZW + 0.10), gestell, fase=0.03,
             kanten="-y&+z -y&-z", ohne="+y")
    n_oben = V((0.0, -(za - ze), ye - ya)).normalized() * -1.0
    if n_oben.z < 0:
        n_oben = -n_oben

    def p(x, t):
        return (x, ya + (ye - ya) * t, za + (ze - za) * t)

    def tuch(pts):
        m.poly(pts, stoff, tuple(n_oben))
        m.poly(pts, stoff, tuple(-n_oben))

    def volant(xa, xb):
        if form == "bogen":
            n = max(1, round((xb - xa) / 0.45))
            s = (xb - xa) / n
            pts = [(xa, ze)]
            for k in range(n):
                pts += [(xa + k * s, ze - 0.55 * MK_VOL), (xa + (k + 0.5) * s, ze - MK_VOL)]
            pts += [(xb, ze - 0.55 * MK_VOL), (xb, ze)]
        else:
            pts = [(xa, ze), (xa, ze - MK_VOL), (xb, ze - MK_VOL), (xb, ze)]
        teile.ebene(m, pts, stoff, "y", ye, -1)
        teile.ebene(m, pts, stoff, "y", ye, 1)

    if riss:
        ra, rb = -0.90, 0.40
        tuch([p(x0, 0.0), p(ra, 0.0), p(ra, 1.0), p(x0, 1.0)])
        tuch([p(rb, 0.0), p(x1, 0.0), p(x1, 1.0), p(rb, 1.0)])
        kanten_t = [(ra, 0.86), (-0.62, 0.52), (-0.35, 0.70), (-0.05, 0.44), (0.18, 0.62), (rb, 0.80)]
        for (xa, ta), (xb, tb) in zip(kanten_t, kanten_t[1:]):
            tuch([p(xa, 0.0), p(xb, 0.0), p(xb, tb), p(xa, ta)])
        # herabhängender Fetzen an der Risskante
        a, b = p(-0.33, 0.69), p(-0.07, 0.46)
        fetzen = [a, b, (b[0] + 0.03, b[1] - 0.05, b[2] - 0.55), (a[0] - 0.02, a[1] - 0.08, a[2] - 0.42)]
        m.poly(fetzen, stoff, (0.0, -1.0, 0.15))
        m.poly(fetzen, stoff, (0.0, 1.0, -0.15))
        volant(x0, ra)
        volant(rb, x1)
    else:
        tuch([p(x0, 0.0), p(x1, 0.0), p(x1, 1.0), p(x0, 1.0)])
        volant(x0, x1)
        if kante is not None:
            m.rf("-y", ye - DECAL, (x0, x1), (ze - MK_VOL + 0.015, ze - MK_VOL + 0.035), kante)
    # Fallstange, Gelenkarme mit Wandkonsolen
    m.stab((x0, ye + 0.035, ze - 0.035), (x1, ye + 0.035, ze - 0.035), 0.06, 0.05, gestell, normale=(0.0, 0.0, 1.0))
    for x in (-2.90, 2.90):
        m.quader((x - 0.05, AY - 0.06, 1.88), (x + 0.05, AY, 2.04), gestell, ohne="+y")
        m.stab((x, AY - 0.06, 1.96), (x, ye + 0.06, ze - 0.06), 0.05, 0.035, gestell, normale=(1.0, 0.0, 0.0))


def laterne_wand(m, xc, gestell, licht):
    """Kleine Wandlaterne neben der Tür (auf dem schmalen Pfeiler)."""
    m.quader((xc - 0.02, AY - 0.05, 1.95), (xc + 0.02, AY, 2.01), gestell, ohne="+y")
    m.quader((xc - 0.055, AY - 0.15, 1.90), (xc + 0.055, AY - 0.05, 2.06), licht, ohne="+y")
    for za in (1.86, 2.06):
        m.quader((xc - 0.07, AY - 0.16, za), (xc + 0.07, AY - 0.04, za + 0.04), gestell, ohne="+y")


def schrift_schraeg(m, text, mitte, neigung, hoehe, mat):
    """Schrift auf einer nach hinten geneigten Fläche (neigung in Grad, Normale nach −Y und oben)."""
    with m.trafo(bau.T(*mitte) @ bau.R(-neigung, 'X')):
        teile.schrift(m, text, (0.0, 0.0, 0.0), hoehe, mat)


@modell("laden_1")
def laden_1(m):
    """Leerer Laden: verblasste, zerrissene Markise, altes Schild mit abgefallenem Buchstaben, Plakate und
    „ZU VERMIETEN“ an den Scheiben, Tür zu; innen nackte Wände, Leiter, Kartons, eine nackte Glühbirne."""
    mt = altbau_mats()
    wand, dunkel, rahmen, glas = mt["wand"], mt["dunkel"], mt["rahmen"], mt["glas"]
    stoff = M("stoff", "#8e7e6c")
    papier = M("schild", "#e6dfcf")
    d = DECAL
    laden_huelle(m, mt, {"boden": M("fliese", "#5e5850"), "decke": wand, "wand": wand, "schwelle": dunkel},
                (dunkel, rahmen))
    for xa, xb in ((-AB / 2, L_TUER[0]), (L_TUER[1], AB / 2)):
        m.quader((xa, AY - 0.03, 0.0), (xb, AY, 0.45), dunkel, fase=0.01, kanten="-y&+z", ohne="-z +y")
    for xa, xb in L_FENSTER:
        schaufenster(m, xa, xb, rahmen, glas, rahmen, sprosse=True)
    ladentuer(m, rahmen, rahmen, glas, rahmen, offen=False)
    markise(m, stoff, rahmen, riss=True)
    # altes Schild: dunkler Kasten, Buchstaben abgeschraubt (helle Reste), einer fehlt ganz
    zs = SCHILD_Z
    m.quader((-3.30, AY - 0.10, zs[0]), (3.30, AY, zs[1]), dunkel, fase=0.01, kanten="-y", ohne="+y")
    teile.schrift(m, "SCH HE", (0.0, AY - 0.10 - d, (zs[0] + zs[1]) / 2), 0.17, rahmen)
    # Plakate und Zettel außen auf den Scheiben (nicht über den Rahmen)
    yp, yb = L_YG - d, L_YG - 2 * d
    m.rf("-y", yp, (-3.05, -1.55), (1.15, 1.70), papier)
    teile.schrift(m, "ZU", (-2.30, yb, 1.56), 0.11, dunkel)
    teile.schrift(m, "VERMIETEN", (-2.30, yb, 1.32), 0.11, dunkel)
    for xa, xb, za, zb in ((1.10, 1.62, 0.70, 1.42), (1.75, 2.15, 0.75, 1.30), (2.70, 3.25, 1.05, 1.62)):
        m.rf("-y", yp, (xa, xb), (za, zb), papier)
    m.poly([(2.25, yp, 0.62), (2.62, yp, 0.66), (2.58, yp, 1.10), (2.21, yp, 1.06)], papier, (0.0, -1.0, 0.0))
    # Zettel an der Tür, Aufkleber an der Zarge
    xt = L_TUER[0] + 0.065
    m.rf("-y", L_YT - 0.005 - d, (xt + 0.30, xt + 0.68), (1.30, 1.62), papier)
    teile.schrift(m, "GESCHLOSSEN", (xt + 0.49, L_YT - 0.005 - 2 * d, 1.46), 0.035, dunkel)
    for za, h in ((1.10, 0.05), (1.22, 0.07), (1.40, 0.04)):
        m.rf("-y", L_YT - 0.03 - d, (L_TUER[1] - 0.055, L_TUER[1] - 0.008), (za, za + h), papier)
    # Graffiti: Blasen auf dem Sockel, Tags auf den Pfeilern und dem Schild, Risse
    graffiti_blasen(m, [(1.35, 0.22, 0.13, 3), (1.75, 0.25, 0.14, 5), (2.15, 0.21, 0.13, 8)], wand, stoff, "y",
                    AY - 0.03 - d, -1, rand=0.035)
    teile.riss(m, [(-3.95, 1.20), (-3.85, 1.52), (-3.76, 1.25), (-3.66, 1.55), (-3.55, 1.30)], 0.03, dunkel,
               "y", AY - d, -1)
    teile.riss(m, [(0.58, 1.05), (0.66, 1.40), (0.70, 1.12), (0.76, 1.46)], 0.025, stoff, "y", AY - d, -1)
    teile.riss(m, [(1.90, 2.56), (2.10, 2.72), (2.25, 2.55), (2.45, 2.73), (2.62, 2.58)], 0.03, stoff, "y",
               AY - 0.10 - d, -1)
    teile.riss(m, [(-1.80, 2.30), (-1.72, 2.46), (-1.78, 2.62), (-1.66, 2.80)], 0.012, dunkel, "y", AY - d, -1)
    teile.riss(m, [(3.60, 0.55), (3.52, 0.95), (3.62, 1.30), (3.55, 1.72)], 0.012, dunkel, "y", AY - d, -1)
    # Rückseite: Fenster ohne Licht
    rueckfenster(m, mt, (-2.6, 0.0, 2.6), 1.00, 2.40, 1.0)
    # innen: Leiter an der Wand, Kartons, Eimer, Glühbirne, alte Regalwinkel, Post hinter der Tür
    for y in (1.00, 1.46):
        m.stab((3.30, y, L_ZB), (3.82, y, 2.20), 0.05, 0.025, rahmen, normale=(0.0, 1.0, 0.0))
    for k in range(5):
        t = 0.12 + k * 0.19
        m.stab((3.30 + 0.52 * t, 1.00, L_ZB + 2.18 * t), (3.30 + 0.52 * t, 1.46, L_ZB + 2.18 * t), 0.03, 0.02,
               rahmen, normale=(0.0, 0.0, 1.0))
    for (xa, ya, xb, yb, h) in ((-3.70, 2.90, -3.10, 3.70, 0.45), (-3.05, 3.20, -2.55, 3.72, 0.38),
                                (-3.60, 3.05, -3.15, 3.55, 0.36)):
        z0 = L_ZB if h != 0.36 else L_ZB + 0.45
        m.quader((xa, ya, z0), (xb, yb, z0 + h), stoff, ohne="-z")
    m.zyl((2.90, 2.80, L_ZB), (2.90, 2.80, L_ZB + 0.32), 0.15, 8, papier, deckel=(False, True))
    m.zyl((0.0, 0.40, L_ZD), (0.0, 0.40, 2.30), 0.006, 4, dunkel, deckel=(False, False))
    m.kugel((0.0, 0.40, 2.25), 0.045, 6, 4, glas)
    for x in (-2.6, -1.4, 1.4, 2.6):
        for z in (1.60, 2.10):
            m.quader((x - 0.015, L_YI1 - 0.22, z - 0.04), (x + 0.015, L_YI1, z), rahmen, ohne="+y")
    for xa, ya, w, h in ((-0.30, -3.55, 0.21, 0.15), (-0.05, -3.40, 0.15, 0.10), (0.15, -3.60, 0.30, 0.21)):
        m.rf("+z", L_ZB + d, (xa, xa + w), (ya, ya + h), papier)


@modell("laden_2")
def laden_2(m):
    """Eingerichteter Laden (Café): frisch gestrichen, Markise mit Bogenvolant, Holzschild mit Leuchtschrift,
    Schrift auf den Scheiben, Tür offen, Bank und Kundenstopper vor der Tür; innen Terrakotta-Fliesen, Pendelleuchten,
    Wandregal und Tafel."""
    wand = M("beton", "#e2d9c6")
    rahmen = M("metall", "#8f9294")
    glas = M("glas", "#43525b")
    licht = M("leuchtend", "#ffe2b0", emit=1.2)
    stoff = M("stoff", "#a65440")
    holz = M("holz", "#8a5a36")
    mt = {"wand": wand, "rahmen": rahmen, "glas": glas, "dunkel": glas, "licht": licht}
    d = DECAL
    laden_huelle(m, mt, {"boden": M("fliese", "#9c5f3f"), "decke": wand, "wand": wand, "schwelle": rahmen},
                (rahmen, rahmen))
    for xa, xb in ((-AB / 2, L_TUER[0]), (L_TUER[1], AB / 2)):
        m.quader((xa, AY - 0.02, 0.0), (xb, AY, 0.30), rahmen, ohne="-z +y")
    for xa, xb in L_FENSTER:
        schaufenster(m, xa, xb, rahmen, glas, holz)
    ladentuer(m, holz, holz, glas, rahmen, offen=True)
    markise(m, stoff, rahmen)
    for xc in (-0.675, 0.675):
        laterne_wand(m, xc, rahmen, licht)
    # Holzschild mit Leuchtbuchstaben
    zs = SCHILD_Z
    m.quader((-2.40, AY - 0.06, zs[0]), (2.40, AY, zs[1]), holz, fase=0.012, kanten="-y", ohne="+y")
    teile.schrift(m, "CAFE", (0.0, AY - 0.06 - d, (zs[0] + zs[1]) / 2), 0.19, licht)
    # Schrift auf den Scheiben
    yb = L_YG - d
    teile.schrift(m, "CAFE", (-2.125, yb, 1.22), 0.28, wand)
    teile.schrift(m, "WAFFELN", (2.125, yb, 1.22), 0.20, wand)
    m.rf("-y", yb, (1.40, 2.85), (1.02, 1.04), wand)
    # Hausnummer
    m.quader((3.52, AY - 0.02, 2.02), (3.68, AY, 2.18), rahmen, ohne="+y")
    teile.schrift(m, "9", (3.60, AY - 0.02 - d, 2.10), 0.10, wand)
    # Bank vor dem linken Fenster
    m.quader((-3.25, -4.44, 0.43), (-1.35, -4.08, 0.47), holz, fase=0.01, kanten="+z")
    for x in (-3.15, -1.45):
        m.quader((x - 0.02, -4.40, 0.0), (x + 0.02, -4.12, 0.43), rahmen, ohne="-z +z")
    # Kundenstopper (Aufsteller) vor dem rechten Pfeiler
    neig = math.degrees(math.atan2(0.18, 0.95))
    for s in (-1.0, 1.0):
        y0, y1 = -4.74 + s * 0.18, -4.74
        ecken = [(2.62, y0, 0.004), (3.22, y0, 0.004), (3.22, y1, 0.95), (2.62, y1, 0.95)]
        bau.platte3d(m, ecken, 0.025, holz, oben=(0.0, s, 0.18))
    nf = V((0.0, -0.95, 0.18)).normalized()
    tafel = [V((2.68, -4.92 + 0.18 * t, 0.95 * t)) + nf * 0.023 for t in (0.10, 0.92)]
    m.poly([(2.68, tafel[0].y, tafel[0].z), (3.16, tafel[0].y, tafel[0].z), (3.16, tafel[1].y, tafel[1].z),
            (2.68, tafel[1].y, tafel[1].z)], rahmen, tuple(nf))
    for t, text, h in ((0.68, "WAFFELN", 0.055), (0.40, "3,50€", 0.08)):
        pm = V((2.92, -4.92 + 0.18 * t, 0.95 * t)) + nf * 0.034
        schrift_schraeg(m, text, tuple(pm), neig, h, wand)
    # Rückseite: ein Fenster mit Licht
    rueckfenster(m, mt, (-2.6, 0.0, 2.6), 1.00, 2.40, 1.0, licht=(1,))
    # innen: Pendelleuchten, Wandregal mit Gläsern und Dosen, Tafel, Uhr, Tür zum Lager
    for x in (-1.8, 0.0, 1.8):
        m.zyl((x, 0.40, L_ZD), (x, 0.40, 2.36), 0.006, 4, rahmen, deckel=(False, False))
        m.dreh([(0.0, 2.37), (0.03, 2.37), (0.17, 2.20), (0.0, 2.20)], 6, rahmen, mats=[rahmen, rahmen, licht],
               M=bau.T(x, 0.40, 0.0), glatt=None)
    for z in (1.30, 1.68, 2.06):
        m.quader((-3.10, L_YI1 - 0.26, z - 0.03), (-0.70, L_YI1, z), holz, ohne="+y")
    for k, x in enumerate((-2.95, -2.70, -2.45, -2.20, -1.95, -1.70, -1.45, -1.20, -0.95)):
        for j, z in enumerate((1.30, 1.68)):
            if (k + j) % 3 == 0:
                m.quader((x - 0.08, L_YI1 - 0.20, z), (x + 0.08, L_YI1 - 0.06, z + 0.22), stoff, ohne="-z")
            else:
                m.zyl((x, L_YI1 - 0.13, z), (x, L_YI1 - 0.13, z + 0.20), 0.055, 5, glas, deckel=(False, True))
    m.quader((0.60, L_YI1 - 0.03, 1.20), (2.40, L_YI1, 2.30), holz, ohne="+y")
    m.rf("-y", L_YI1 - 0.03 - d, (0.66, 2.34), (1.26, 2.24), rahmen)
    for k, z in enumerate((2.06, 1.88, 1.70, 1.52, 1.34)):
        m.rf("-y", L_YI1 - 0.03 - 2 * d, (0.80, 1.70 + 0.12 * (k % 3)), (z, z + 0.04), wand)
        m.rf("-y", L_YI1 - 0.03 - 2 * d, (2.00, 2.20), (z, z + 0.04), wand)
    m.zyl((-L_XI, -1.20, 2.40), (-L_XI + 0.04, -1.20, 2.40), 0.16, 8, rahmen, deckel=(False, True))
    m.rf("+x", -L_XI + 0.04 + d, (-1.33, -1.07), (2.27, 2.53), wand)
    m.rf("-y", L_YI1 - d, (2.70, 3.60), (L_ZB, 2.12), holz)
    m.quader((2.78, L_YI1 - 0.06, 1.02), (2.92, L_YI1 - d, 1.06), rahmen, ohne="+y")


@modell("laden_3")
def laden_3(m):
    """Edler Laden: Fassade mit Natursteinplatten, Pilaster und Sockel, Goldschrift, dunkelgrüne Markise mit
    goldener Paspel, Laternen, Buchskegel in Pflanzkübeln, Tür offen; innen grüne Wandbespannung, Leuchter,
    goldene Regale, Samtbank, Spiegel."""
    stein = M("stein", "#d6cbb4")
    gold = M("gold", "#c9a24c")
    glas = M("glas", "#43525b")
    licht = M("leuchtend", "#ffe6a3", emit=1.5)
    stoff = M("stoff", "#24402f")
    gruen = M("pflanze", "#3e5f33")
    mt = {"wand": stein, "rahmen": gold, "glas": glas, "dunkel": glas, "licht": licht}
    d = DECAL
    laden_huelle(m, mt, {"boden": M("marmor", "#e6dfd2"), "decke": stein, "wand": stein, "schwelle": stein},
                (stein, stein))
    # Sockel, Pilaster mit Kapitell und Goldband
    for xa, xb in ((-AB / 2, L_TUER[0]), (L_TUER[1], AB / 2)):
        m.quader((xa, AY - 0.05, 0.0), (xb, AY, 0.40), stein, fase=0.015, kanten="-y&+z", ohne="-z +y")
    for xa, xb in ((-4.0, -3.45), (-0.80, -0.55), (0.55, 0.80), (3.45, 4.0)):
        ia, ib = max(xa, -3.98) + 0.01, min(xb, 3.98) - 0.01
        m.quader((ia, AY - 0.02, 0.40), (ib, AY, 2.30), stein, ohne="+y -z")
        m.quader((xa, AY - 0.045, 2.30), (xb, AY, 2.40), stein, fase=0.012, kanten="-y&+z -y&-z", ohne="+y")
        m.rf("-y", AY - 0.045 - d, (xa + 0.01, xb - 0.01), (2.335, 2.355), gold)
    for xa, xb in L_FENSTER:
        schaufenster(m, xa, xb, gold, glas, stein, b=0.04)
    ladentuer(m, gold, gold, glas, gold, offen=True)
    markise(m, stoff, gold, form="gerade", kante=gold)
    for xc in (-0.675, 0.675):
        laterne_wand(m, xc, gold, licht)
    # Goldschrift im Schildband, Goldlinien darüber und darunter
    zs = SCHILD_Z
    teile.schrift(m, "GRAND CAFE", (0.0, AY - d, (zs[0] + zs[1]) / 2), 0.17, gold)
    for z in (zs[0], zs[1] - 0.012):
        m.rf("-y", AY - d, (-2.40, 2.40), (z, z + 0.012), gold)
    yb = L_YG - d
    teile.schrift(m, "TORTEN", (-2.125, yb, 0.72), 0.09, gold)
    teile.schrift(m, "SEIT 1924", (2.125, yb, 0.72), 0.09, gold)
    # Fußmatte, Pflanzkübel mit Buchskegeln
    m.quader((-0.50, -4.58, 0.0), (0.50, -4.06, 0.012), stoff, ohne="-z")
    for xc in (-1.15, 1.15):
        m.quader((xc - 0.21, -4.52, 0.0), (xc + 0.21, -4.10, 0.46), stein, fase=0.015, kanten="+z", ohne="-z")
        m.quader((xc - 0.225, -4.535, 0.46), (xc + 0.225, -4.085, 0.49), gold, ohne="-z")
        m.rf("+z", 0.49 + d, (xc - 0.19, xc + 0.19), (-4.50, -4.12), gruen)
        m.dreh([(0.0, 1.30), (0.22, 0.56), (0.12, 0.50), (0.0, 0.50)], 8, gruen, M=bau.T(xc, -4.31, 0.0), glatt=None)
    # Rückseite
    rueckfenster(m, mt, (-2.6, 0.0, 2.6), 1.00, 2.40, 1.0, licht=(0, 2))
    # innen: grüne Wandbespannung mit Goldleiste, Leuchter, Wandleuchten, Regal, Samtbank, Spiegel, Pflanzen
    for seite, wert, a in (("+x", -L_XI + d, (-3.40, 3.50)), ("-x", L_XI - d, (-3.40, 3.50)),
                           ("-y", L_YI1 - d, (-3.50, 3.50))):
        m.rf(seite, wert, a, (0.15, 2.60), stoff)
    m.rf("+x", -L_XI + 2 * d, (-3.40, 3.50), (1.00, 1.03), gold)
    m.rf("-x", L_XI - 2 * d, (-3.40, 3.50), (1.00, 1.03), gold)
    m.rf("-y", L_YI1 - 2 * d, (-3.50, 3.50), (1.00, 1.03), gold)
    m.zyl((0.0, 0.40, L_ZD), (0.0, 0.40, 2.50), 0.008, 4, gold, deckel=(False, False))
    m.dreh([(0.0, 2.52), (0.05, 2.52), (0.40, 2.40), (0.40, 2.37), (0.0, 2.37)], 8, gold,
           mats=[gold, gold, gold, licht], M=bau.T(0.0, 0.40, 0.0), glatt=None, w0=0.0)
    for k in range(6):
        w = 2 * math.pi * k / 6
        m.kugel((0.36 * math.cos(w), 0.40 + 0.36 * math.sin(w), 2.46), 0.05, 4, 2, licht)
    for y in (-1.6, 1.4):
        for x, s in ((-L_XI, 1.0), (L_XI, -1.0)):
            m.quader((x + s * 0.02, y - 0.06, 1.86), (x + s * 0.14, y + 0.06, 2.10), licht, ohne="-z")
    for z in (1.20, 1.60, 2.00):
        m.quader((-1.20, L_YI1 - 0.28, z - 0.025), (1.20, L_YI1 - 2 * d, z), gold, ohne="+y")
    for k in range(6):
        x = -1.00 + k * 0.40
        z = (1.20, 1.60)[k % 2]
        m.zyl((x, L_YI1 - 0.14, z), (x, L_YI1 - 0.14, z + 0.24 - 0.05 * (k % 3)), 0.045, 5, glas,
              deckel=(False, True))
    m.quader((-L_XI + 2 * d, -2.80, L_ZB), (-3.35, 1.20, 0.44), stoff, fase=0.02, kanten="+z")
    m.quader((-L_XI + 2 * d, -2.80, 0.44), (-3.72, 1.20, 1.05), stoff, fase=0.02, kanten="+z -x&+z")
    m.quader((L_XI - 2 * d, -1.10, 0.95), (L_XI - 0.04, 0.70, 2.25), gold, ohne="+x")
    m.rf("-x", L_XI - 0.04 - d, (-1.04, 0.64), (1.01, 2.19), glas)
    for x, y in ((-3.40, 3.40), (3.40, 3.40)):
        m.zyl((x, y, L_ZB), (x, y, 0.50), 0.20, 6, stein, r1=0.24, deckel=(False, True))
        m.kugel((x, y, 0.95), 0.36, 6, 3, gruen, rz=0.48)


# ------------------------------------------------------------------------------
# Ladentheke, Bistrotisch, Bistrostuhl
# ------------------------------------------------------------------------------

THEKE_H = 0.96         # Oberkante der Arbeitsplatte


@modell("theke")
def theke(m):
    """Ladentheke: Holzkorpus mit Fugen, zurückgesetztem Sockel und Fußstange zur Kundenseite (−Y), Steinplatte,
    links eine Kuchenvitrine, rechts die Kasse (Anzeige zum Kunden, Schublade zur Bedienseite +Y, dockt an);
    hinten offene Fächer mit Kartons, Tellern, Bechern und Gläsern."""
    holz = M("holz", "#7a5232")
    stein = M("stein", "#dcd6ca")
    dunkel = M("plastik", "#33363b")
    glas = M("glas", "#b5c6cc")
    kuchen = M("essen", "#c98d5a")
    licht = M("leuchtend", "#a8e0a0", emit=0.8)
    h = THEKE_H
    # Sockel, Korpus (Front, Seiten, Boden, Fachboden, Mittelwand), Arbeitsplatte
    m.quader((-0.97, -0.30, 0.0), (0.97, 0.33, 0.08), dunkel, ohne="-z")
    m.quader((-1.0, -0.34, 0.08), (1.0, -0.31, h - 0.03), holz, ohne="-z +z")
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 1.0, s * 0.97))
        m.quader((x0, -0.31, 0.08), (x1, 0.33, h - 0.03), holz, ohne="-z -y +z")
    m.quader((-0.97, -0.31, 0.08), (0.97, 0.33, 0.10), holz, ohne="-z -x +x -y")
    m.quader((-0.97, -0.31, 0.48), (0.97, 0.33, 0.50), holz, ohne="-x +x -y")
    m.quader((-0.01, -0.31, 0.10), (0.01, 0.33, h - 0.03), holz, ohne="-y -z +z")
    m.quader((-1.03, -0.37, h - 0.03), (1.03, 0.35, h), stein, fase=0.006, kanten="+z")
    # Fugen in der Front, Fußstange
    for k in range(1, 10):
        x = -1.0 + k * 0.2
        m.rf("-y", -0.342, (x - 0.004, x + 0.004), (0.10, h - 0.05), dunkel)
    m.zyl((-0.92, -0.42, 0.16), (0.92, -0.42, 0.16), 0.018, 6, dunkel)
    for x in (-0.80, 0.0, 0.80):
        m.stab((x, -0.34, 0.16), (x, -0.41, 0.16), 0.02, 0.02, dunkel, deckel=(False, False))
    # Kuchenvitrine: Glas rundum, schwarze Kanten, Torte und Gugelhupf
    xa, xb, ya, yb, zo = -0.95, -0.10, -0.29, 0.25, 1.25
    m.quader((xa, ya, h), (xb, yb, h + 0.02), dunkel, ohne="-z")
    m.rf("-y", ya, (xa, xb), (h + 0.02, zo), glas)
    m.rf("+y", yb, (xa, xb), (h + 0.02, zo), glas)
    m.rf("-x", xa, (ya, yb), (h + 0.02, zo), glas)
    m.rf("+x", xb, (ya, yb), (h + 0.02, zo), glas)
    m.rf("+z", zo, (xa, xb), (ya, yb), glas)
    for x in (xa, xb - 0.012):
        for y in (ya, yb - 0.012):
            m.quader((x, y, h + 0.02), (x + 0.012, y + 0.012, zo), dunkel, ohne="-z +z")
    for (x0, y0, x1, y1) in ((xa, ya, xb, ya + 0.012), (xa, yb - 0.012, xb, yb)):
        m.quader((x0, y0, zo - 0.012), (x1, y1, zo + 0.004), dunkel, ohne="-z")
    m.zyl((-0.72, -0.03, h + 0.02), (-0.72, -0.03, h + 0.10), 0.11, 8, kuchen, deckel=(False, True))
    m.dreh([(0.10, 0.0), (0.095, 0.05), (0.065, 0.095), (0.03, 0.08), (0.0, 0.085)], 8, kuchen,
           M=bau.T(-0.34, -0.03, h + 0.02), glatt=50)
    # Kasse (wie das Einzelmodell, Tasten in der Farbe der Platte)
    with m.trafo(bau.T(0.55, -0.02, h)):
        kasse_basis(m, {"koerper": dunkel, "tasten": stein, "licht": licht}, voll=True)
    # Bedienseite: Kartons unten, Teller, Becher und Gläser im Fach
    m.quader((-0.88, -0.25, 0.10), (-0.48, 0.25, 0.38), holz, ohne="-z")
    m.quader((-0.42, -0.20, 0.10), (-0.10, 0.22, 0.30), dunkel, ohne="-z")
    m.quader((0.15, -0.22, 0.10), (0.70, 0.20, 0.26), holz, ohne="-z")
    m.zyl((-0.60, 0.08, 0.50), (-0.60, 0.08, 0.60), 0.11, 8, stein, deckel=(False, True))
    for k, x in enumerate((0.20, 0.34, 0.48)):
        m.zyl((x, 0.14, 0.50), (x, 0.14, 0.50 + 0.22 - 0.04 * k), 0.04, 6, stein, deckel=(False, True))
    for x in (-0.86, -0.30):
        m.zyl((x, 0.12, 0.50), (x, 0.12, 0.66), 0.055, 6, glas, deckel=(False, True))


@modell("tisch")
def tisch(m):
    """Bistrotisch: runde Marmorplatte (Ø 70 cm) mit Kante auf einer gusseisernen Säule mit Manschetten, vier
    geschwungenen Füßen und Tragkreuz; darauf eine kleine Vase mit Blume und ein Kartenaufsteller."""
    stein = M("stein", "#e2ddd2")
    guss = M("metall", "#2f2e2d")
    keramik = M("keramik", "#e9e4d8")
    gruen = M("pflanze", "#4f7a3d")
    bluete = M("pflanze", "#b8423a")
    karte = M("schild", "#efe8d6")
    zt = 0.75
    m.dreh([(0.0, zt), (0.343, zt), (0.35, zt - 0.007), (0.35, zt - 0.022), (0.33, zt - 0.028),
            (0.0, zt - 0.028)], 16, stein, glatt=35, w0=0.0)
    m.zyl((0.0, 0.0, 0.08), (0.0, 0.0, zt - 0.028), 0.03, 8, guss, deckel=(False, False))
    m.dreh([(0.0, 0.03), (0.07, 0.03), (0.055, 0.10), (0.03, 0.13)], 8, guss, glatt=40)
    m.dreh([(0.03, zt - 0.13), (0.05, zt - 0.06), (0.05, zt - 0.028)], 8, guss, glatt=40)
    for k in range(4):
        with m.trafo(bau.R(45.0 + 90.0 * k, 'Z')):
            m.sweep([(0.04, 0.0, 0.07), (0.13, 0.0, 0.045), (0.27, 0.0, 0.020)],
                    bau.rechteck(-0.016, -0.013, 0.016, 0.013), guss, normale=(0.0, 1.0, 0.0))
            m.quader((0.255, -0.018, 0.0), (0.29, 0.018, 0.012), guss, ohne="-z")
            m.stab((0.04, 0.0, zt - 0.040), (0.24, 0.0, zt - 0.034), 0.024, 0.012, guss, deckel=(False, True))
    # Vase mit Blume, Kartenaufsteller
    m.dreh([(0.0, 0.0), (0.028, 0.0), (0.036, 0.04), (0.016, 0.10), (0.02, 0.115), (0.0, 0.112)], 6, keramik,
           M=bau.T(0.11, 0.09, zt), glatt=50)
    m.zyl((0.11, 0.09, zt + 0.11), (0.122, 0.082, zt + 0.20), 0.003, 4, gruen, deckel=(False, False))
    bau.platte3d(m, [(0.116, 0.086, zt + 0.14), (0.160, 0.076, zt + 0.165), (0.118, 0.087, zt + 0.17)], 0.003, gruen)
    m.kugel((0.123, 0.081, zt + 0.212), 0.024, 5, 3, bluete, rz=0.019)
    for s in (-1.0, 1.0):
        y0, y1 = -0.06 + s * 0.022, -0.06
        bau.platte3d(m, [(-0.18, y0, zt), (-0.06, y0, zt), (-0.06, y1, zt + 0.13), (-0.18, y1, zt + 0.13)], 0.003,
                     karte, oben=(0.0, s, 0.17))


@modell("stuhl")
def stuhl(m):
    """Bistrostuhl aus Bugholz: runder Sitz mit Geflecht, vier Beine mit Fußring, die Hinterbeine laufen als
    Bogen über die Lehne, darin eine zweite Schlaufe. Sitzhöhe 46 cm, Vorderseite −Y."""
    holz = M("holz", "#4a3020")
    geflecht = M("holz", "#c9a46a")
    yc, zs, rs = -0.03, 0.462, 0.21
    m.dreh([(0.0, zs), (0.185, zs), (rs, zs - 0.010), (rs, zs - 0.032), (0.17, zs - 0.045), (0.0, zs - 0.045)], 12,
           holz, mats=[geflecht, holz, holz, holz, holz], M=bau.T(0.0, yc, 0.0), glatt=40, w0=0.0)
    # Vorderbeine (leicht gespreizt, unten dünner)
    for s in (-1.0, 1.0):
        m.zyl((s * 0.185, -0.205, 0.004), (s * 0.135, -0.155, zs - 0.04), 0.013, 6, holz, r1=0.017,
              deckel=(True, False))
    # Hinterbeine und Lehnenbogen in einem Zug
    seite = [(0.165, 0.245, 0.0), (0.150, 0.150, 0.42), (0.143, 0.170, 0.60), (0.137, 0.222, 0.78),
             (0.110, 0.246, 0.855)]
    pfad = seite + [(0.0, 0.256, 0.880)] + [(-x, y, z) for x, y, z in reversed(seite)]
    m.rohr(pfad, 0.0145, 6, holz, deckel=(True, True), glatt=60, schnitt=((0.0, 0.0, 1.0), (0.0, 0.0, 1.0)))
    # innere Schlaufe der Lehne
    ring = []
    for k in range(10):
        a = 2 * math.pi * k / 10
        z = 0.645 + 0.150 * math.sin(a)
        ring.append((0.092 * math.cos(a), 0.168 + (z - 0.60) * 0.28, z))
    m.rohr(ring, 0.011, 5, holz, zu=True, glatt=60)
    # Fußring
    ring = []
    for k in range(12):
        a = 2 * math.pi * k / 12
        ring.append((0.196 * math.cos(a), 0.012 + 0.240 * math.sin(a), 0.20))
    m.rohr(ring, 0.010, 5, holz, zu=True, glatt=60)


# ------------------------------------------------------------------------------
# Ampel und Zebrastreifen
# ------------------------------------------------------------------------------


@modell("ampel")
def ampel(m):
    """Ampel an der Kreuzung: Mast mit Fuß, Signalgeber für die Autos (rot, gelb, grün mit Schuten) auf schwarzer
    Kontrastblende mit hellem Rand nach −Y, seitlich (+X) der Fußgänger-Signalgeber mit rotem und grünem
    Männchen, am Mast der gelbe Anforderungstaster. Jede Lichtfarbe ist ein eigenes Teil; das Spiel schaltet
    die Phasen über die Farbe."""
    mast = M("metall", "#8c9093")
    schwarz = M("lack", "#1f2123")
    rot = M("leuchtend", "#d8352a", emit=2.0)
    gelb = M("leuchtend", "#e8a52a", emit=2.0)
    gruen = M("leuchtend", "#3fbf6a", emit=2.0)
    taster = M("lack", "#d9b23a")
    ym = 0.10
    m.zyl((0.0, ym, 0.0), (0.0, ym, 0.12), 0.075, 8, mast, deckel=(False, True))
    m.zyl((0.0, ym, 0.12), (0.0, ym, 3.30), 0.055, 8, mast, deckel=(False, True))
    # Signalgeber für Autos
    m.quader((-0.20, 0.045, 2.27), (0.20, 0.065, 3.37), schwarz)
    for a, b in (((-0.20, 0.20), (3.33, 3.37)), ((-0.20, 0.20), (2.27, 2.31)), ((-0.20, -0.16), (2.31, 3.33)),
                 ((0.16, 0.20), (2.31, 3.33))):
        m.rf("-y", 0.044, a, b, mast)
    m.quader((-0.13, -0.08, 2.35), (0.13, 0.045, 3.29), schwarz, fase=0.02, kanten="y", ohne="+y")
    bogen = [(0.115 * math.cos(math.radians(w)), 0.115 * math.sin(math.radians(w))) for w in (0, 45, 90, 135, 180)]
    bogen += [(0.103 * math.cos(math.radians(w)), 0.103 * math.sin(math.radians(w))) for w in (180, 135, 90, 45, 0)]
    for zc, mat in ((3.125, rot), (2.82, gelb), (2.515, gruen)):
        teile.ebene(m, bau.kreis(0.095, 8, mitte=(0.0, zc)), mat, "y", -0.082, -1)
        m.sweep([(0.0, -0.08, zc), (0.0, -0.21, zc)], bogen, schwarz, normale=(0.0, 0.0, 1.0), deckel=(False, True))
    # Fußgänger-Signalgeber (schaut nach +X): oben rotes Männchen, unten grünes
    m.quader((0.05, -0.02, 1.70), (0.16, 0.22, 2.24), schwarz, fase=0.015, kanten="x")
    xs = 0.161
    for (u0, u1, v0, v1) in ((0.090, 0.110, 2.16, 2.18), (0.082, 0.118, 2.07, 2.15), (0.068, 0.132, 2.11, 2.135),
                             (0.083, 0.096, 2.00, 2.07), (0.104, 0.117, 2.00, 2.07)):
        m.rf("+x", xs, (u0, u1), (v0, v1), rot)
    m.rf("+x", xs, (0.096, 0.114), (1.905, 1.925), gruen)
    for pts in ([(0.087, 1.83), (0.113, 1.83), (0.118, 1.895), (0.092, 1.895)],
                [(0.087, 1.835), (0.100, 1.835), (0.080, 1.75), (0.067, 1.75)],
                [(0.100, 1.835), (0.113, 1.835), (0.135, 1.75), (0.122, 1.75)],
                [(0.090, 1.89), (0.098, 1.875), (0.076, 1.835), (0.068, 1.85)],
                [(0.110, 1.89), (0.118, 1.878), (0.138, 1.86), (0.132, 1.848)]):
        teile.ebene(m, pts, gruen, "x", xs, 1)
    for z in (2.235, 1.965):
        m.quader((0.16, -0.01, z), (0.21, 0.21, z + 0.012), schwarz)
    # Anforderungstaster
    m.quader((0.05, 0.03, 0.92), (0.12, 0.17, 1.15), taster, fase=0.01, kanten="x")
    m.rf("+x", 0.1205, (0.06, 0.14), (0.97, 1.03), schwarz)
    m.rf("+x", 0.1205, (0.085, 0.115), (1.06, 1.10), schwarz)


@modell("zebrastreifen")
def zebrastreifen(m):
    """Fahrstreifen-Stück mit Zebrastreifen (4 × 4 m, Fahrtrichtung Y, nach den STR_*-Maßen): Asphalt mit
    Flickstelle und Rissen, Rinne aus Granit am Rand −X mit Straßenablauf, weiße Balken (50 cm breit, 3 m lang)
    parallel zur Fahrtrichtung; am Rand +X liegt ein halber Balken, der im gedrehten Nachbarstück weitergeht.
    Abgefahrene Stellen auf den Balken."""
    asphalt = M("beton", STR_ASPHALT)
    flick = M("beton", "#3b3b3d")
    marke = M("lack", STR_MARKE)
    rinne = M("stein", "#8e8b85")
    gitter = M("metall", "#3a3836")
    r, d = 2.0, STR_DICKE
    xr = -r + STR_RINNE
    m.rf("+z", 0.0, (xr, r), (-r, r), asphalt)
    m.rf("+z", 0.0, (-r, xr), (-r, r), rinne)
    m.rf("-y", -r, (-r, r), (-d, 0.0), asphalt)
    m.rf("+y", r, (-r, r), (-d, 0.0), asphalt)
    m.rf("-x", -r, (-r, r), (-d, 0.0), asphalt)
    m.rf("+x", r, (-r, r), (-d, 0.0), asphalt)
    for k in range(1, 8):
        y = -r + k * 0.5
        m.rf("+z", 0.002, (-r, xr), (y - 0.006, y + 0.006), flick)
    # Straßenablauf in der Rinne
    m.rf("+z", 0.003, (-1.97, -1.78), (1.45, 1.85), gitter)
    for k in range(5):
        y = 1.49 + k * 0.075
        m.rf("+z", 0.005, (-1.95, -1.80), (y, y + 0.03), flick)
    # Flickstelle und Risse im Asphalt
    teile.ebene(m, [(0.35, -1.95), (1.55, -1.92), (1.60, -1.58), (0.42, -1.55)], flick, "z", 0.002, 1)
    teile.riss(m, [(-1.55, 1.62), (-1.30, 1.75), (-1.05, 1.66), (-0.75, 1.82), (-0.50, 1.78)], 0.025, flick, "z",
               0.0015, 1)
    teile.riss(m, [(0.55, 1.95), (0.62, 1.70), (0.80, 1.62), (0.86, 1.52)], 0.02, flick, "z", 0.0015, 1)
    # Balken
    for x0, x1 in ((-1.25, -0.75), (-0.25, 0.25), (0.75, 1.25), (1.75, 2.0)):
        m.rf("+z", 0.004, (x0, x1), (-1.5, 1.5), marke)
    for (cx, cy, rr, s) in ((-1.0, -0.35, 0.10, 2), (0.05, 0.55, 0.13, 5), (1.0, -0.80, 0.09, 7), (1.0, 0.20, 0.07, 3)):
        teile.ebene(m, teile.fleck((cx, cy), rr, n=6, seed=s, zack=0.3, streck=(0.9, 1.6)), asphalt, "z", 0.006, 1)


# ------------------------------------------------------------------------------
# Foodtruck mit Seitenklappe
# ------------------------------------------------------------------------------

FT_B = 1.05                          # halbe Breite des Aufbaus
FT_SPUR = 0.90                       # Radmitte in X
FT_ZB = 0.34                         # Unterkante
FT_RB = 0.40                         # Radius der Radausschnitte
FT_YV, FT_YH = -1.75, 1.80           # Vorder- und Hinterachse
FT_LUKE = (-0.85, 1.55, 1.25, 2.30)  # Verkaufsluke rechts (−X): y0, y1, z0, z1
FT_BODEN, FT_DECKE = 0.55, 2.60      # innen
FT_TEILUNG = 1.24                    # Grenze der Zweifarb-Lackierung (unten grün, oben creme)
FT_KLAPPE = (-FT_B - 0.035, (FT_LUKE[0] + FT_LUKE[1]) / 2, FT_LUKE[3] + 0.03)   # Scharnierlinie der Klappe
FT_KENNZ = "B WF 35"


def ft_mats():
    return {"unten": M("lack", "#6f9f95"), "oben": M("lack", "#ebe2c8"), "schwarz": M("plastik", "#1f2224"),
            "glas": M("glas", "#3a4a54"), "licht": M("leuchtend", "#ffe2a0", emit=1.6),
            "rot": M("leuchtend", "#c8302a", emit=1.0)}


def _innenumriss(sil, fase):
    """Umriss der flachen Seitenfläche wie in seitenkoerper (Kanten um die Fase nach innen versetzt)."""
    n = len(sil)
    P = [V((0.0, s[0], s[1])) for s in sil]
    N = [V((0.0, (P[(i + 1) % n] - P[i]).z, -(P[(i + 1) % n] - P[i]).y)).normalized() for i in range(n)]
    F = [s[4] if len(s) > 4 else fase for s in sil]
    E = []
    for i in range(n):
        n1, n2, f1, f2 = N[i - 1], N[i], F[i - 1], F[i]
        k = n1.dot(n2)
        if 1.0 - k * k < 1e-9:
            E.append(P[i] - n1 * f1)
        else:
            E.append(P[i] + n1 * ((-f1 + k * f2) / (1.0 - k * k)) + n2 * ((-f2 + k * f1) / (1.0 - k * k)))
    return [(e.y, e.z) for e in E]


def _band_y(umriss, y0, y1):
    """Teil des Vielecks (y, z) zwischen y0 und y1."""
    return [(y, z) for z, y in _band([(z, y) for y, z in umriss], y0, y1)]


def _flaeche_x(m, stueck, mat, x, richtung):
    if len(stueck) >= 3:
        teile.ebene(m, stueck, mat, "x", x, richtung)


def _schrift_x(m, text, mitte, hoehe, mat, richtung):
    """Schrift auf einer Seitenfläche, lesbar von +X (richtung 1) bzw. −X (−1)."""
    with m.trafo(bau.T(*mitte) @ bau.R(90.0 * richtung, 'Z')):
        teile.schrift(m, text, (0.0, 0.0, 0.0), hoehe, mat)


@modell("foodtruck")
def foodtruck(m):
    """Foodtruck (Kastenwagen) ohne Räder: unten grün, oben creme, Frontscheibe, Fahrertür mit Fenster, Spiegel,
    rechts (−X) die Verkaufsluke mit Rahmen und Ablage, innen Theke, Rückwand mit Waffeleisen, Kaffeemaschine,
    Becherbrett, Preistafel und Leuchtleiste; auf dem Dach ein Leuchtschild WAFFELN und ein Abluftrohr, links
    (+X) die Aufschrift BYTE WAFFELN, hinten Flügeltüren mit Fenstern."""
    mt = ft_mats()
    U, O, S, G = mt["unten"], mt["oben"], mt["schwarz"], mt["glas"]
    zr = achshoehe(R_PKW)
    E = 0.05
    sil = ([(-2.96, 0.37, E, S)]
           + [(y, z, 0.0, S) for y, z in radlauf(FT_YV, zr, FT_RB, FT_ZB)]
           + [(y, z, 0.0, S) for y, z in radlauf(FT_YH, zr, FT_RB, FT_ZB)]
           + [(2.97, 0.36, E, S), (3.00, 0.50, E, U), (3.00, FT_TEILUNG, E, O), (3.00, 2.64, E, O),
              (2.95, 2.72, 0.02, O), (-2.10, 2.72, 0.02, O), (-2.18, 2.62, E, O), (-2.22, 2.32, E, S),
              (-2.58, 1.40, E, O), (-2.88, 1.24, E, U), (-2.97, 1.12, E, U), (-3.00, 0.60, E, S)])
    P, N, X = seitenkoerper(m, sil, FT_B, 0.03, O, baender=[(-1e8, O)])
    umriss = _innenumriss(sil, 0.03)
    for i, s in enumerate((1.0, -1.0, 1.0, -1.0)):
        m.punkt("pkw_rad" + ("" if i == 0 else "_%d" % (i + 1)), (s * FT_SPUR, FT_YV if i < 2 else FT_YH, zr))
    m.punkt("foodtruck_klappe", FT_KLAPPE)

    # Seitenflächen: +X ganz, −X mit der Luke
    y0, y1, z0, z1 = FT_LUKE
    unten = _band(umriss, -1e9, FT_TEILUNG)
    _flaeche_x(m, unten, U, FT_B, 1)
    _flaeche_x(m, _band(umriss, FT_TEILUNG, 1e9), O, FT_B, 1)
    _flaeche_x(m, unten, U, -FT_B, -1)
    _flaeche_x(m, _band(umriss, FT_TEILUNG, z0), O, -FT_B, -1)
    reihe = _band(umriss, z0, z1)
    _flaeche_x(m, _band_y(reihe, -1e9, y0), O, -FT_B, -1)
    _flaeche_x(m, _band_y(reihe, y1, 1e9), O, -FT_B, -1)
    _flaeche_x(m, _band(umriss, z1, 1e9), O, -FT_B, -1)

    # Luke: Rahmen, Ablage mit Konsolen, Innenraum
    m.quader((-FT_B - 0.012, y0 - 0.03, z1), (-FT_B, y1 + 0.03, z1 + 0.03), S, ohne="+x")
    for a, b in ((y0 - 0.03, y0), (y1, y1 + 0.03)):
        m.quader((-FT_B - 0.012, a, z0), (-FT_B, b, z1), S, ohne="+x")
    m.quader((-FT_B - 0.12, y0 - 0.03, 1.17), (-FT_B, y1 + 0.03, 1.20), O, fase=0.008, kanten="-x&+z", ohne="+x")
    for y in (y0 + 0.25, y1 - 0.25):
        bau.platte3d(m, [(-FT_B, y, 1.17), (-FT_B - 0.10, y, 1.17), (-FT_B, y, 1.03)], 0.02, S)
    xi, xt = FT_B - 0.03, -FT_B + 0.50
    ya, yb = y0 - 0.10, y1 + 0.10
    m.rf("+z", z0, (-FT_B, xt), (ya, yb), O)
    m.rf("+x", xt, (ya, yb), (FT_BODEN, z0), S)
    m.rf("+z", FT_BODEN, (xt, xi), (ya, yb), S)
    m.rf("-x", xi, (ya, yb), (FT_BODEN, FT_DECKE), O)
    m.rf("-z", FT_DECKE, (-FT_B, xi), (ya, yb), O)
    m.rf("+y", ya, (-FT_B, xi), (FT_BODEN, FT_DECKE), O)
    m.rf("-y", yb, (-FT_B, xi), (FT_BODEN, FT_DECKE), O)
    m.rf("+x", -FT_B + 0.002, (ya, yb), (z1, FT_DECKE), O)
    m.rf("+x", -FT_B + 0.002, (ya, y0), (z0, z1), O)
    m.rf("+x", -FT_B + 0.002, (y1, yb), (z0, z1), O)
    m.rf("-z", FT_DECKE - 0.004, (-FT_B + 0.12, -FT_B + 0.22), (y0, y1), mt["licht"])
    # Rückwand: Arbeitsfläche mit zwei Waffeleisen und Kaffeemaschine, Becherbrett, Preistafel
    m.quader((xi - 0.55, ya, FT_BODEN), (xi, yb, 1.05), S, ohne="-z +x -y +y")
    m.rf("+z", 1.05, (xi - 0.55, xi), (ya, yb), O)
    for yc in (-0.45, 0.05):
        m.quader((xi - 0.45, yc - 0.18, 1.05), (xi - 0.12, yc + 0.18, 1.15), S, fase=0.01, kanten="+z", ohne="-z")
    m.quader((xi - 0.40, 0.95, 1.05), (xi - 0.05, 1.35, 1.52), S, fase=0.01, kanten="+z -x&z", ohne="-z +x")
    m.quader((xi - 0.22, ya, 2.28), (xi, yb, 2.31), O, ohne="+x -y +y")
    for k in range(5):
        yc = -0.70 + k * 0.22
        m.zyl((xi - 0.11, yc, 2.31), (xi - 0.11, yc, 2.43), 0.045, 5, O, deckel=(False, True))
    m.rf("-x", xi - 0.004, (-0.65, 0.90), (1.48, 2.00), S)
    _schrift_x(m, "WAFFELN", (xi - 0.008, 0.125, 1.90), 0.10, O, -1)
    for k in range(3):
        z = 1.78 - k * 0.10
        m.rf("-x", xi - 0.008, (0.30, 0.80), (z - 0.012, z + 0.012), O)
        m.rf("-x", xi - 0.008, (-0.55, -0.20), (z - 0.012, z + 0.012), O)

    # Fahrerhaus: Frontscheibe mit Wischern, Türen, Fenster, Griffe, Spiegel
    iw = next(i for i, p in enumerate(P) if abs(p.y + 2.22) < 1e-6 and abs(p.z - 2.32) < 1e-6)
    pa, pb, nw = P[iw], P[iw + 1], N[iw]
    blatt(m, pa, pb, nw, -0.90, 0.90, 0.05, 0.95, 0.008, G)
    for xa, xb in ((-0.80, -0.10), (0.05, 0.75)):
        a = pa + (pb - pa) * 0.92
        e = pa + (pb - pa) * 0.86
        m.stab((xa, a.y + nw.y * 0.02, a.z + nw.z * 0.02), (xb, e.y + nw.y * 0.02, e.z + nw.z * 0.02), 0.014, 0.010, S,
               normale=tuple(nw))

    def seite():
        b = FT_B
        m.rf("+x", b + 0.003, (-2.15, -1.50), (1.45, 2.15), S)
        m.rf("+x", b + 0.008, (-2.12, -1.53), (1.48, 2.12), G)
        m.quader((b, -1.43, 0.45), (b + 0.006, -1.41, 2.24), S, ohne="-x")
        m.quader((b, -2.22, 2.22), (b + 0.006, -1.41, 2.24), S, ohne="-x")
        m.quader((b, -1.62, 1.30), (b + 0.016, -1.50, 1.33), S, ohne="-x")
        m.stab((b, -2.12, 1.92), (b + 0.08, -2.22, 1.96), 0.03, 0.02, S, normale=(0.0, 0.0, 1.0))
        m.quader((b + 0.07, -2.26, 1.70), (b + 0.12, -2.18, 1.99), S, fase=0.01, kanten="x")
        m.rf("+y", -2.18 + 0.001, (b + 0.075, b + 0.115), (1.72, 1.97), G)
    m.beidseitig_x(seite)

    # Front: Scheinwerfer, Grill, Stoßfänger, Kennzeichen
    i_f = next(i for i, p in enumerate(P) if abs(p.y + 2.97) < 1e-6 and abs(p.z - 1.12) < 1e-6)
    for s in (1.0, -1.0):
        x0, x1 = sorted((s * 0.62, s * 0.92))
        kasten(m, P[i_f], P[i_f + 1], N[i_f], x0, x1, 0.10, 0.42, 0.016, mt["licht"])
    kasten(m, P[i_f], P[i_f + 1], N[i_f], -0.45, 0.45, 0.10, 0.62, 0.012, S)
    m.quader((-1.00, -3.06, 0.38), (1.00, -2.97, 0.58), S, fase=0.015)
    m.quader((-0.26, -3.072, 0.42), (0.26, -3.06, 0.53), O, ohne="+y")
    teile.schrift(m, FT_KENNZ, (0.0, -3.075, 0.475), 0.05, S)

    # Heck: Flügeltüren mit Fenstern, Rückleuchten, Stoßfänger, Kennzeichen
    i_h = next(i for i, p in enumerate(P) if abs(p.y - 3.00) < 1e-6 and abs(p.z - 0.50) < 1e-6)
    for s in (1.0, -1.0):
        x0, x1 = sorted((s * 0.76, s * 0.94))
        kasten(m, P[i_h], P[i_h + 1], N[i_h], x0, x1, 0.55, 0.95, 0.016, mt["rot"])
        x0, x1 = sorted((s * 0.12, s * 0.80))
        m.rf("+y", 3.003, (x0, x1), (1.85, 2.38), S)
        m.rf("+y", 3.008, (x0 + 0.03, x1 - 0.03), (1.88, 2.35), G)
    m.quader((-0.004, 3.0, 0.55), (0.004, 3.006, 2.58), S, ohne="-y")
    m.quader((-0.95, 3.0, 2.56), (0.95, 3.006, 2.58), S, ohne="-y")
    m.quader((0.05, 3.0, 1.30), (0.10, 3.03, 1.50), S, fase=0.006, ohne="-y")
    m.quader((-1.00, 2.97, 0.38), (1.00, 3.06, 0.56), S, fase=0.015)
    m.quader((-0.26, 3.0, 0.62), (0.26, 3.012, 0.73), O, ohne="-y")
    text_hinten(m, FT_KENNZ, (0.0, 3.015, 0.675), 0.05, S)

    # Dach: Leuchtschild und Abluftrohr; Aufschrift links
    m.quader((-0.05, -1.30, 2.80), (0.05, 0.90, 3.10), S, fase=0.01, kanten="+z x")
    for y in (-1.0, 0.6):
        m.quader((-0.03, y - 0.03, 2.72), (0.03, y + 0.03, 2.80), S, ohne="-z +z")
    _schrift_x(m, "WAFFELN", (0.052, -0.20, 2.95), 0.20, mt["licht"], 1)
    _schrift_x(m, "WAFFELN", (-0.052, -0.20, 2.95), 0.20, mt["licht"], -1)
    m.zyl((0.50, 2.10, 2.72), (0.50, 2.10, 2.92), 0.07, 6, S, deckel=(False, False))
    m.zyl((0.50, 2.10, 2.92), (0.50, 2.10, 2.97), 0.14, 6, S, r1=0.06, deckel=(True, True))
    _schrift_x(m, "BYTE WAFFELN", (FT_B + 0.004, 0.02, 0.80), 0.20, O, 1)


@modell("foodtruck_klappe")
def foodtruck_klappe(m):
    """Seitenklappe der Verkaufsluke, geschlossen gebaut: außen creme mit grüner Schrift WAFFELN und Linie, innen
    grün, schwarze Kante, Griffleiste unten, drei Scharniere oben. Ursprung in der Scharnierlinie."""
    mt = ft_mats()
    U, O, S = mt["unten"], mt["oben"], mt["schwarz"]
    y0, y1, z0, z1 = FT_LUKE
    xa, xb = -FT_B - 0.055, -FT_B - 0.015
    ya, yb = y0 - 0.03, y1 + 0.03
    za, zb = z0 - 0.04, z1 + 0.03
    m.quader((xa, ya, za), (xb, yb, zb), S, fase=0.008, kanten="-x")
    m.rf("-x", xa - 0.001, (ya + 0.03, yb - 0.03), (za + 0.03, zb - 0.03), O)
    m.rf("+x", xb + 0.001, (ya + 0.03, yb - 0.03), (za + 0.03, zb - 0.03), U)
    _schrift_x(m, "WAFFELN", (xa - 0.003, (ya + yb) / 2, (za + zb) / 2 + 0.06), 0.30, U, -1)
    m.rf("-x", xa - 0.003, (ya + 0.20, yb - 0.20), (za + 0.20, za + 0.23), U)
    m.stab((xa - 0.035, ya + 0.40, za + 0.08), (xa - 0.035, yb - 0.40, za + 0.08), 0.02, 0.02, S,
           normale=(0.0, 0.0, 1.0))
    for y in (ya + 0.40, yb - 0.40):
        m.quader((xa - 0.035, y - 0.012, za + 0.07), (xa, y + 0.012, za + 0.09), S, ohne="+x")
    for y in (ya + 0.25, (ya + yb) / 2, yb - 0.25):
        m.quader((xa - 0.008, y - 0.05, zb - 0.012), (-FT_B, y + 0.05, zb + 0.012), S)
    m.drehpunkt(FT_KLAPPE)