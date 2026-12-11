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
        m.zyl((w - 0.11, ya, 0.85), (w - 0.11, ya, 1.35), 0.014, 6, griff)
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
        m.quader((xc - 0.07, AY - 0.16, za), (xc + 0.07, AY - 0.04, za + 0.04), gestell, fase=0.008,
                 kanten="-y&+z -x&+z +x&+z" if za > 2 else None)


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
    laden_huelle(m, mt, {"boden": dunkel, "decke": wand, "wand": wand, "schwelle": dunkel}, (dunkel, rahmen))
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
    Schrift auf den Scheiben, Tür offen, Bank und Kundenstopper vor der Tür; innen Holzboden, Pendelleuchten,
    Wandregal und Tafel."""
    wand = M("beton", "#e2d9c6")
    rahmen = M("metall", "#8f9294")
    glas = M("glas", "#43525b")
    licht = M("leuchtend", "#ffe2b0", emit=1.2)
    stoff = M("stoff", "#a65440")
    holz = M("holz", "#8a5a36")
    mt = {"wand": wand, "rahmen": rahmen, "glas": glas, "dunkel": glas, "licht": licht}
    d = DECAL
    laden_huelle(m, mt, {"boden": holz, "decke": wand, "wand": wand, "schwelle": rahmen}, (rahmen, rahmen))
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
        ecken = [(2.62, y0, 0.0), (3.22, y0, 0.0), (3.22, y1, 0.95), (2.62, y1, 0.95)]
        bau.platte3d(m, ecken, 0.025, holz, oben=(0.0, s, 0.18))
    nf = V((0.0, -0.95, 0.18)).normalized()
    tafel = [V((2.68, -4.92 + 0.18 * t, 0.95 * t)) + nf * 0.023 for t in (0.10, 0.92)]
    m.poly([(2.68, tafel[0].y, tafel[0].z), (3.16, tafel[0].y, tafel[0].z), (3.16, tafel[1].y, tafel[1].z),
            (2.68, tafel[1].y, tafel[1].z)], rahmen, tuple(nf))
    for t, text, h in ((0.70, "WAFFELN", 0.055), (0.48, "3,50€", 0.07), (0.27, "KAFFEE", 0.05)):
        pm = V((2.92, -4.92 + 0.18 * t, 0.95 * t)) + nf * 0.034
        schrift_schraeg(m, text, tuple(pm), neig, h, wand)
    # Rückseite: ein Fenster mit Licht
    rueckfenster(m, mt, (-2.6, 0.0, 2.6), 1.00, 2.40, 1.0, licht=(1,))
    # innen: Pendelleuchten, Wandregal mit Gläsern und Dosen, Tafel, Uhr, Tür zum Lager
    for x in (-1.8, 0.0, 1.8):
        m.zyl((x, 0.40, L_ZD), (x, 0.40, 2.36), 0.006, 4, rahmen, deckel=(False, False))
        m.dreh([(0.0, 2.37), (0.03, 2.37), (0.17, 2.20), (0.0, 2.20)], 8, rahmen, mats=[rahmen, rahmen, licht],
               M=bau.T(x, 0.40, 0.0), glatt=None)
    for z in (1.30, 1.68, 2.06):
        m.quader((-3.10, L_YI1 - 0.26, z - 0.03), (-0.70, L_YI1, z), holz, ohne="+y")
    for k, x in enumerate((-2.95, -2.70, -2.45, -2.20, -1.95, -1.70, -1.45, -1.20, -0.95)):
        for j, z in enumerate((1.30, 1.68)):
            if (k + j) % 3 == 0:
                m.quader((x - 0.08, L_YI1 - 0.20, z), (x + 0.08, L_YI1 - 0.06, z + 0.22), stoff, ohne="-z")
            else:
                m.zyl((x, L_YI1 - 0.13, z), (x, L_YI1 - 0.13, z + 0.20), 0.055, 6, glas)
    m.quader((0.60, L_YI1 - 0.03, 1.20), (2.40, L_YI1, 2.30), holz, ohne="+y")
    m.rf("-y", L_YI1 - 0.03 - d, (0.66, 2.34), (1.26, 2.24), rahmen)
    for k, z in enumerate((2.06, 1.88, 1.70, 1.52, 1.34)):
        m.rf("-y", L_YI1 - 0.03 - 2 * d, (0.80, 1.70 + 0.12 * (k % 3)), (z, z + 0.04), wand)
        m.rf("-y", L_YI1 - 0.03 - 2 * d, (2.00, 2.20), (z, z + 0.04), wand)
    m.zyl((-L_XI, -1.20, 2.40), (-L_XI + 0.04, -1.20, 2.40), 0.16, 12, rahmen, deckel=(False, True))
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
    laden_huelle(m, mt, {"boden": stein, "decke": stein, "wand": stein, "schwelle": stein}, (stein, stein))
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
    teile.schrift(m, "PATISSERIE", (-2.125, yb, 0.72), 0.09, gold)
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
    m.dreh([(0.0, 2.52), (0.05, 2.52), (0.40, 2.40), (0.40, 2.37), (0.0, 2.37)], 12, gold,
           mats=[gold, gold, gold, licht], M=bau.T(0.0, 0.40, 0.0), glatt=None)
    for k in range(6):
        w = 2 * math.pi * k / 6
        m.kugel((0.36 * math.cos(w), 0.40 + 0.36 * math.sin(w), 2.46), 0.05, 6, 3, licht)
    for y in (-1.6, 1.4):
        for x, s in ((-L_XI, 1.0), (L_XI, -1.0)):
            m.quader((x, y - 0.05, 1.80), (x + s * 0.10, y + 0.05, 1.86), gold)
            m.quader((x + s * 0.06, y - 0.06, 1.86), (x + s * 0.18, y + 0.06, 2.10), licht, ohne="-z")
    for z in (1.20, 1.60, 2.00):
        m.quader((-1.20, L_YI1 - 0.28, z - 0.025), (1.20, L_YI1 - 2 * d, z), gold, ohne="+y")
    for k in range(10):
        x = -1.08 + k * 0.24
        z = (1.20, 1.60)[k % 2]
        m.zyl((x, L_YI1 - 0.14, z), (x, L_YI1 - 0.14, z + 0.24 - 0.05 * (k % 3)), 0.045, 6, glas)
    m.quader((-L_XI + 2 * d, -2.80, L_ZB), (-3.35, 1.20, 0.44), stoff, fase=0.02, kanten="+z")
    m.quader((-L_XI + 2 * d, -2.80, 0.44), (-3.72, 1.20, 1.05), stoff, fase=0.02, kanten="+z -x&+z")
    m.quader((L_XI - 2 * d, -1.10, 0.95), (L_XI - 0.04, 0.70, 2.25), gold, ohne="+x")
    m.rf("-x", L_XI - 0.04 - d, (-1.04, 0.64), (1.01, 2.19), glas)
    for x, y in ((-3.40, 3.40), (3.40, 3.40)):
        m.zyl((x, y, L_ZB), (x, y, 0.50), 0.20, 8, stein, r1=0.24, deckel=(False, True))
        m.kugel((x, y, 0.95), 0.36, 8, 4, gruen, rz=0.48)
