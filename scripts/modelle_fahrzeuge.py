# -*- coding: utf-8 -*-
"""
Byte Tycoon – Fahrzeuge: E-Roller, Kleinwagen, Lieferwagen, Sportwagen, Limousine und ihre Räder.

Wie bei Taxi und Kombi (modelle_verkehr.py) schweben die Karosserien ohne Räder; die Räder sind eigene Modelle
(Art „rad“: Ursprung in der Radmitte, Achse entlang X, links und rechts gleich) und sitzen über andockpunkte.json:
<rad> vorne links (+X), <rad>_2 vorne rechts, <rad>_3 hinten links, <rad>_4 hinten rechts. Die Achshöhe ist
achshoehe(r), so steht das zusammengesetzte Fahrzeug auf Z = 0.

Kleinwagen, Lieferwagen und Limousine fahren auf pkw_rad, der Sportwagen auf sportwagen_rad, der E-Roller auf
roller_rad (vorne) und roller_rad_2 (hinten). Vorne ist −Y; die rechte Fahrzeugseite (Bordstein, Schiebetür des
Lieferwagens) ist −X. Schrift auf den Seiten liest sich von außen.
"""
import math

from mathutils import Vector

import bau
import teile
from bau import modell
from modelle_verkehr import (R_PKW, SEG_RAD, achshoehe, autorad, bilinear, blatt, kasten, pkw_mats, radlauf, scheibe,
                             schlitze, seitenkoerper, text_hinten)

V = Vector
R_ROLLER = 0.11                 # 8,5-Zoll-Vollgummirad
R_SPORT, B_SPORT = 0.34, 0.26   # Sportwagen: größere, breite Räder


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


# ------------------------------------------------------------------------------
# Hilfen
# ------------------------------------------------------------------------------

def kante(P, y, z):
    """Index des Umrisspunkts (y, z) in den Punkten aus seitenkoerper."""
    return next(i for i, p in enumerate(P) if abs(p.y - y) < 1e-6 and abs(p.z - z) < 1e-6)


def paar(m, P, N, X, i, x_innen, t0, t1, tiefe, mat, x_aussen=None):
    """Zwei flache Kästen (Scheinwerfer, Rückleuchten) links und rechts auf der Fläche über der Umrisskante i,
    von ±x_innen bis ±x_aussen (None: bis kurz vor die Fase)."""
    pa, pb = P[i], P[(i + 1) % len(P)]
    xa = x_aussen if x_aussen is not None else min(X[i], X[(i + 1) % len(P)]) - 0.015
    for s in (1.0, -1.0):
        x0, x1 = sorted((s * x_innen, s * xa))
        kasten(m, pa, pb, N[i], x0, x1, t0, t1, tiefe, mat)


def kennzeichen(m, weiss, schrift, y, z, text, hinten=False, b=0.26):
    """Kennzeichen (52 × 11 cm) auf einer Fläche bei y, Unterkante z; vorne liest es sich von −Y, hinten von +Y."""
    if hinten:
        m.quader((-b, y, z), (b, y + 0.012, z + 0.11), weiss, ohne="-y")
        text_hinten(m, text, (0.0, y + 0.015, z + 0.055), 0.055, schrift)
    else:
        m.quader((-b, y - 0.012, z), (b, y, z + 0.11), weiss, ohne="+y")
        teile.schrift(m, text, (0.0, y - 0.015, z + 0.055), 0.055, schrift)


def text_seite(m, text, x, yc, z, hoehe, mat):
    """Schrift auf einer Fahrzeugseite bei x (> 0: linke Seite, liest sich von +X; < 0: rechte, von −X)."""
    if x > 0:
        M_ = bau.T(x, yc, 0.0) @ bau.R(90.0, 'Z')
    else:
        M_ = bau.T(x, yc, 0.0) @ bau.R(-90.0, 'Z')
    with m.trafo(M_):
        teile.schrift(m, text, (0.0, 0.0, z), hoehe, mat)


def karosserie(m, mt, b, spur, yv, yh, vorne, hinten, kab, xs, fenster, rad="pkw_rad", r=R_PKW, rb=0.37,
               zu=0.24, fase=0.03, rahmen=None):
    """Pkw-Grundkörper wie pkw() in modelle_verkehr, aber mit eigener Breite und Spur.
    b: halbe Karosseriebreite; spur: Radmitte in X; vorne/hinten/kab/fenster wie bei pkw(); xs = (Gürtellinie,
    Dachkante, Dachfläche) als halbe Breiten der Fahrgastzelle; zu: Unterkante der Schweller; rahmen: Material
    für Rahmen um die Seitenscheiben (Chrom bei der Limousine). Gibt (P, N, X, Zelle) zurück."""
    L, S, G = mt["lack"], mt["schwarz"], mt["glas"]
    zr = achshoehe(r)
    gf, gr, tf, tr, zb, zt = kab
    sil = (vorne[-1:]
           + [(y, z, 0.0, S) for y, z in radlauf(yv, zr, rb, zu)]
           + [(y, z, 0.0, S) for y, z in radlauf(yh, zr, rb, zu)]
           + hinten
           + [(gr, zb, 0.0, L), (gf, zb, 0.0, S)]
           + vorne[:-1])
    P, N, X = seitenkoerper(m, sil, b, fase, L)
    for i, (s, y) in enumerate(((1.0, yv), (-1.0, yv), (1.0, yh), (-1.0, yh))):
        m.punkt(rad + ("" if i == 0 else "_%d" % (i + 1)), (s * spur, y, zr))

    # Fahrgastzelle: Seiten und Scheiben dunkel, Dach in Lack
    xb, xt, xd = xs
    zd = zt + 0.02
    FLb, FRb, RRb, RLb = V((-xb, gf, zb)), V((xb, gf, zb)), V((xb, gr, zb)), V((-xb, gr, zb))
    FLt, FRt, RRt, RLt = V((-xt, tf, zt)), V((xt, tf, zt)), V((xt, tr, zt)), V((-xt, tr, zt))
    FLd, FRd, RRd, RLd = (V((-xd, tf + 0.03, zd)), V((xd, tf + 0.03, zd)), V((xd, tr - 0.03, zd)),
                          V((-xd, tr - 0.03, zd)))
    n_front = V((0.0, -(zt - zb), tf - gf))
    n_heck = V((0.0, zt - zb, gr - tr))
    seite_l, seite_r = V((-(zt - zb), 0.0, xb - xt)), V((zt - zb, 0.0, xb - xt))
    m.poly([FLb, FRb, FRt, FLt], S, n_front)
    m.poly([RLb, RRb, RRt, RLt], S, n_heck)
    m.poly([FLb, RLb, RLt, FLt], S, seite_l)
    m.poly([FRb, RRb, RRt, FRt], S, seite_r)
    m.poly([FLt, FRt, FRd, FLd], L, (0.0, -1.0, 1.0))
    m.poly([RLt, RRt, RRd, RLd], L, (0.0, 1.0, 1.0))
    m.poly([FLt, RLt, RLd, FLd], L, (-1.0, 0.0, 1.0))
    m.poly([FRt, RRt, RRd, FRd], L, (1.0, 0.0, 1.0))
    m.poly([FLd, FRd, RRd, RLd], L, (0.0, 0.0, 1.0))
    nf = scheibe(m, (FLb, FRb, FRt, FLt), 0.035, 0.965, 0.07, 0.93, 0.010, n_front, G)
    scheibe(m, (RLb, RRb, RRt, RLt), 0.06, 0.94, 0.10, 0.90, 0.010, n_heck, G)
    for u0, u1 in fenster:
        for ecken, n in (((FLb, RLb, RLt, FLt), seite_l), ((FRb, RRb, RRt, FRt), seite_r)):
            if rahmen is not None:
                scheibe(m, ecken, u0 - 0.012, u1 + 0.012, 0.05, 0.94, 0.006, n, rahmen)
            scheibe(m, ecken, u0, u1, 0.09, 0.90, 0.010, n, G)
    # Scheibenwischer liegen auf der Frontscheibe
    for u0, u1 in ((0.10, 0.46), (0.54, 0.90)):
        a = bilinear(FLb, FRb, FRt, FLt, u0, 0.08) + nf * 0.020
        e = bilinear(FLb, FRb, FRt, FLt, u1, 0.11) + nf * 0.020
        m.stab(tuple(a), tuple(e), 0.014, 0.010, S, normale=tuple(nf))
    zelle = dict(hinten=(RLb, RRb, RRt, RLt), n_heck=n_heck, zd=zd)
    return P, N, X, zelle


def seitenteile(m, mt, b, zb, spiegel, tueren, griffe, leiste, griff_mat=None, leiste_mat=None, spiegel_mat=None):
    """Außenspiegel, Türfugen, Griffe und Leiste auf beiden Seiten. spiegel = (y, Unterkante, x Arm innen,
    x außen); tueren = [(y, z unten), …] (Fugen bis knapp unter die Gürtellinie zb); leiste = (y0, y1, z0, z1)."""
    L, S, G = mt["lack"], mt["schwarz"], mt["glas"]
    ys, zs, xi, xa = spiegel
    sm = spiegel_mat or L

    def seite():
        m.stab((xi, ys, zs + 0.03), (xa - 0.05, ys, zs + 0.05), 0.03, 0.02, sm, normale=(0.0, 1.0, 0.0))
        m.quader((xa - 0.065, ys - 0.045, zs), (xa, ys + 0.035, zs + 0.10), sm, fase=0.008)
        m.quader((xa - 0.058, ys + 0.035, zs + 0.01), (xa - 0.007, ys + 0.045, zs + 0.09), G, ohne="-y")
        for y, z0 in tueren:
            m.quader((b, y - 0.004, z0), (b + 0.006, y + 0.004, zb - 0.045), S, ohne="-x")
        for y in griffe:
            m.quader((b, y, zb - 0.125), (b + 0.014, y + 0.13, zb - 0.095), griff_mat or S, fase=0.004, ohne="-x")
        if leiste:
            m.quader((b, leiste[0], leiste[2]), (b + 0.015, leiste[1], leiste[3]), leiste_mat or S, fase=0.005,
                     ohne="-x")
    m.beidseitig_x(seite)


# ------------------------------------------------------------------------------
# Räder
# ------------------------------------------------------------------------------

@modell("roller_rad")
def roller_rad(m):
    """8,5-Zoll-Vollgummirad: Reifen, Felge mit fünf Speichen, Nabe."""
    reifen = M("plastik", "#232527")
    felge = M("metall", "#a8acaf")
    nabe = M("chrom", "#d3d6d8")
    r = R_ROLLER
    prof = [(0.0, 0.012), (0.025, 0.012), (0.072, 0.012), (0.085, 0.025), (r, 0.018), (r, -0.018),
            (0.085, -0.025), (0.072, -0.012), (0.025, -0.012), (0.0, -0.012)]
    mats = [nabe, felge, felge, reifen, reifen, reifen, felge, felge, nabe]
    m.dreh(prof, SEG_RAD, reifen, M=bau.R(90.0, 'Y'), mats=mats, glatt=None)
    for s in (1.0, -1.0):
        schlitze(m, reifen, s * 0.0135, s, 5, 0.032, 0.064, 0.006, 0.008)
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("sportwagen_rad")
def sportwagen_rad(m):
    """19-Zoll-Rad mit flachem Reifen und dunkler Sechsspeichenfelge."""
    autorad(m, R_SPORT, B_SPORT, 0.250, 0.060, M("plastik", "#1f2123"), M("metall", "#4b4e53"),
            M("chrom", "#cfd2d4"), 6, (0.016, 0.026))


# ------------------------------------------------------------------------------
# E-Roller
# ------------------------------------------------------------------------------

@modell("e_roller")
def e_roller(m):
    """Elektro-Tretroller: Trittbrett mit Akku und Griffband, Lenksäule mit Klappgelenk, Lenker mit Griffen,
    Bremshebel, Klingel und Display, Scheinwerfer an der Lenksäule, Schutzbleche, Rücklicht am hinteren
    Schutzblech, Seitenständer links (eingeklappt)."""
    lack = M("lack", "#3d4a57")
    akzent = M("lack", "#c49b3d")
    alu = M("metall", "#b8bbbd")
    schwarz = M("plastik", "#1f2224")
    licht = M("leuchtend", "#ffe6a3", emit=1.5)
    rot = M("leuchtend", "#c8302a", emit=1.0)
    za = achshoehe(R_ROLLER)
    yv, yh = -0.42, 0.42
    m.punkt("roller_rad", (0.0, yv, za))
    m.punkt("roller_rad_2", (0.0, yh, za))
    A = V((0.0, yv, za))
    u = V((0.0, 0.14, 0.91)).normalized()              # Lenkachse durch die Vorderachse, nach hinten geneigt

    def ax(t, x=0.0):
        p = A + u * t
        return (x, p.y, p.z)

    # Trittbrett: Akkukasten mit Fasen, Griffband, gelbe Zierlinie an den Seiten, Ladebuchse
    yd0, yd1 = -0.30, 0.27
    m.quader((-0.075, yd0, 0.088), (0.075, yd1, 0.135), lack, fase=0.018, kanten="z -z&-x -z&+x -z&-y -z&+y")
    m.rf("+z", 0.1355, (-0.063, 0.063), (yd0 + 0.03, yd1 - 0.03), schwarz)
    m.rf("+x", 0.0755, (yd0 + 0.04, yd1 - 0.04), (0.112, 0.119), akzent)
    m.rf("-x", -0.0755, (yd0 + 0.04, yd1 - 0.04), (0.112, 0.119), akzent)
    m.rf("-x", -0.0758, (0.17, 0.20), (0.098, 0.106), schwarz)
    # Hals vom Brett zum Steuerkopf
    m.stab((0.0, yd0 + 0.03, 0.112), ax(0.17), 0.045, 0.062, lack, normale=(1.0, 0.0, 0.0))
    # Gabel (zwei Scheiden), Gabelkrone, Steuerkopf, Klappgelenk mit Hebel
    for sx in (1.0, -1.0):
        m.stab(ax(0.0, sx * 0.034), ax(0.15, sx * 0.034), 0.022, 0.008, lack, normale=(1.0, 0.0, 0.0))
    m.zyl((-0.042, A.y, A.z), (0.042, A.y, A.z), 0.008, 6, alu)
    c = V(ax(0.15))
    m.quader((-0.042, c.y - 0.02, c.z - 0.012), (0.042, c.y + 0.02, c.z + 0.012), lack, fase=0.006)
    m.zyl(ax(0.16), ax(0.30), 0.027, 8, lack)
    m.zyl(ax(0.30), ax(0.345), 0.031, 8, schwarz)
    h0, h1 = V(ax(0.305)), V(ax(0.34))
    m.stab((0.034, h0.y - 0.005, h0.z), (0.040, h1.y - 0.05, h1.z + 0.10), 0.018, 0.008, akzent,
           normale=(1.0, 0.0, 0.0))
    # Lenksäule (Alu) mit gelbem Ring, Scheinwerfer vorne
    m.zyl(ax(0.345), ax(1.06), 0.019, 8, alu, deckel=(False, True))
    m.zyl(ax(0.36), ax(0.385), 0.0215, 8, akzent, deckel=(False, False))
    lp = V(ax(0.90))
    m.quader((-0.032, lp.y - 0.050, lp.z - 0.026), (0.032, lp.y - 0.014, lp.z + 0.026), schwarz, fase=0.006)
    m.rf("-y", lp.y - 0.0505, (-0.025, 0.025), (lp.z - 0.019, lp.z + 0.019), licht)
    # Lenker: Querrohr, Griffe, Bremshebel links, Gasdaumen rechts, Display, Klingel
    t = V(ax(1.06))
    zl = t.z
    m.zyl((-0.17, t.y, zl), (0.17, t.y, zl), 0.012, 6, alu)
    m.quader((-0.035, t.y - 0.022, zl - 0.02), (0.035, t.y + 0.022, zl + 0.02), lack, fase=0.006)
    for sx in (1.0, -1.0):
        m.zyl((sx * 0.15, t.y, zl), (sx * 0.245, t.y, zl), 0.017, 6, schwarz)
    m.stab((0.12, t.y - 0.015, zl + 0.012), (0.215, t.y - 0.075, zl - 0.004), 0.010, 0.006, schwarz,
           normale=(0.0, 0.0, 1.0))
    m.quader((-0.145, t.y - 0.035, zl - 0.012), (-0.12, t.y - 0.012, zl + 0.012), schwarz)
    m.quader((-0.040, t.y - 0.030, zl + 0.020), (0.040, t.y + 0.022, zl + 0.034), schwarz, fase=0.005)
    m.dreh([(0.0, 0.020), (0.016, 0.014), (0.018, 0.0), (0.0, 0.0)], 8, alu, M=bau.T(-0.08, t.y, zl + 0.012),
           glatt=None)
    # Schutzblech vorne über dem Rad
    def blech(mitte, w0, w1, r, n=7):
        pts = []
        for i in range(n + 1):
            w = math.radians(w0 + (w1 - w0) * i / n)
            pts.append((0.0, mitte.y + r * math.cos(w), mitte.z + r * math.sin(w)))
        m.sweep(pts, bau.rechteck(-0.003, -0.030, 0.003, 0.030), schwarz, normale=(1.0, 0.0, 0.0))
        return pts
    blech(A, 40.0, 150.0, 0.128)
    # hinten: Ausfallenden vom Brett zur Achse, Schutzblech (Fußbremse) mit Rücklicht
    for sx in (1.0, -1.0):
        m.stab((sx * 0.036, yd1 - 0.03, 0.118), (sx * 0.036, yh, za), 0.034, 0.008, lack, normale=(1.0, 0.0, 0.0))
    m.zyl((-0.044, yh, za), (0.044, yh, za), 0.008, 6, alu)
    B = V((0.0, yh, za))
    pts = blech(B, 165.0, 15.0, 0.126)
    e = V(pts[-1])
    m.quader((-0.022, e.y - 0.006, e.z - 0.032), (0.022, e.y + 0.012, e.z + 0.004), schwarz)
    m.rf("+y", e.y + 0.0125, (-0.017, 0.017), (e.z - 0.026, e.z - 0.002), rot)
    # Seitenständer links, eingeklappt unter dem Brett
    m.stab((0.07, 0.06, 0.095), (0.082, 0.24, 0.080), 0.012, 0.008, schwarz, normale=(0.0, 0.0, 1.0))


# ------------------------------------------------------------------------------
# Kleinwagen
# ------------------------------------------------------------------------------

@modell("kleinwagen")
def kleinwagen(m):
    """Kleiner Fünftürer mit Schrägheck: kurze Haube, steile Heckklappe mit Wischer, Dachantenne."""
    mt = pkw_mats("#6b8560")
    L, S, W = mt["lack"], mt["schwarz"], mt["weiss"]
    E = 0.06
    b = 0.82
    vorne = [(-0.86, 0.955, 0.0, L), (-1.58, 0.87, 0.02, L), (-1.80, 0.79, E, L), (-1.89, 0.64, E, L),
             (-1.91, 0.45, E, L), (-1.87, 0.27, E, S)]
    hinten = [(1.87, 0.28, E, L), (1.92, 0.46, E, L), (1.92, 0.86, E, L)]
    kab = (-0.78, 1.86, 0.02, 1.46, 0.98, 1.44)
    P, N, X, zelle = karosserie(m, mt, b, 0.70, -1.20, 1.22, vorne, hinten, kab, (0.72, 0.60, 0.56),
                                fenster=[(0.07, 0.40), (0.43, 0.72), (0.75, 0.88)], rb=0.36)
    seitenteile(m, mt, b, 0.98, spiegel=(-0.56, 0.94, 0.70, 0.86), tueren=[(-0.84, 0.30), (0.28, 0.30), (0.98, 0.64)],
                griffe=[0.00, 0.78], leiste=(-0.80, 0.86, 0.48, 0.54))
    # Front: Scheinwerfer, schmaler Grill, Lufteinlass, Stoßfänger, Kennzeichen
    i_licht = kante(P, -1.80, 0.79)
    paar(m, P, N, X, i_licht, 0.36, 0.10, 0.90, 0.014, mt["licht"])
    pa, pb = P[i_licht], P[i_licht + 1]
    kasten(m, pa, pb, N[i_licht], -0.28, 0.28, 0.30, 0.80, 0.012, S)
    pa, pb = P[i_licht + 1], P[i_licht + 2]
    kasten(m, pa, pb, N[i_licht + 1], -0.42, 0.42, 0.25, 0.75, 0.010, S)
    m.quader((-0.77, -1.95, 0.28), (0.77, -1.89, 0.46), S, fase=0.012)
    kennzeichen(m, W, S, -1.95, 0.315, "B KW 205", b=0.24)
    # Heck: Rückleuchten hoch an den Ecken, Stoßfänger, Kennzeichen, Heckwischer, Auspuff
    i_heck = kante(P, 1.92, 0.46)
    paar(m, P, N, X, i_heck, 0.50, 0.40, 0.95, 0.014, mt["rot"])
    m.quader((-0.77, 1.89, 0.28), (0.77, 1.95, 0.46), S, fase=0.012)
    kennzeichen(m, W, S, 1.92, 0.50, "B KW 205", hinten=True, b=0.24)
    RLb, RRb, RRt, RLt = zelle["hinten"]
    nh = zelle["n_heck"].normalized()
    a = bilinear(RLb, RRb, RRt, RLt, 0.50, 0.12) + nh * 0.020
    e = bilinear(RLb, RRb, RRt, RLt, 0.18, 0.55) + nh * 0.020
    m.stab(tuple(a), tuple(e), 0.012, 0.010, S, normale=tuple(nh))
    m.zyl((-0.45, 1.80, 0.29), (-0.45, 1.962, 0.29), 0.026, 6, S, deckel=(False, True))
    # Dachantenne
    zd = zelle["zd"]
    m.quader((-0.02, 1.26, zd), (0.02, 1.34, zd + 0.02), S, ohne="-z")
    m.stab((0.0, 1.30, zd + 0.02), (0.0, 1.44, zd + 0.17), 0.008, 0.008, S, normale=(1.0, 0.0, 0.0))


# ------------------------------------------------------------------------------
# Limousine
# ------------------------------------------------------------------------------

@modell("limousine")
def limousine(m):
    """Lange schwarze Limousine: großer Chromgrill, Chromrahmen um die Scheiben, Chromleiste und -griffe,
    getönte Scheiben, schmale Lichter, breite Rückleuchtenleiste, zwei Endrohre, Haubenfigur."""
    L = M("lack", "#1c1d21")
    C = M("chrom", "#d5d8da")
    W = M("schild", "#f1f1ec")
    mt = {"lack": L, "schwarz": L, "glas": M("glas", "#2c353c"), "weiss": W,
          "licht": M("leuchtend", "#ffe6a3", emit=1.5), "rot": M("leuchtend", "#c8302a", emit=1.0)}
    E = 0.07
    b = 0.94
    vorne = [(-1.10, 1.02, 0.0, L), (-2.38, 0.92, 0.02, L), (-2.55, 0.86, E, L), (-2.63, 0.70, E, L),
             (-2.66, 0.47, E, L), (-2.62, 0.28, E, L)]
    hinten = [(2.62, 0.28, E, L), (2.66, 0.48, E, L), (2.66, 0.80, E, L), (2.58, 0.95, E, L), (2.32, 1.00, 0.02, L)]
    kab = (-1.00, 1.70, -0.20, 1.02, 1.01, 1.46)
    P, N, X, zelle = karosserie(m, mt, b, 0.81, -1.62, 1.60, vorne, hinten, kab, (0.83, 0.68, 0.64),
                                fenster=[(0.07, 0.39), (0.42, 0.78), (0.81, 0.92)], rahmen=C)
    seitenteile(m, mt, b, 1.01, spiegel=(-0.80, 0.97, 0.84, 1.03), tueren=[(-1.12, 0.30), (0.12, 0.30), (1.20, 0.30)],
                griffe=[-0.06, 1.00], leiste=(-2.30, 2.30, 0.50, 0.53), griff_mat=C, leiste_mat=C)
    # Front: schmale Scheinwerfer, großer Chromgrill mit senkrechten Stäben, Stoßfänger mit Chromleiste
    i_licht = kante(P, -2.55, 0.86)
    paar(m, P, N, X, i_licht, 0.50, 0.20, 0.85, 0.014, mt["licht"])
    pa, pb, ng = P[i_licht + 1], P[i_licht + 2], N[i_licht + 1]
    kasten(m, pa, pb, ng, -0.36, 0.36, 0.02, 0.96, 0.016, C)
    for k in range(7):
        x = -0.27 + 0.09 * k
        kasten(m, pa, pb, ng, x - 0.018, x + 0.018, 0.10, 0.88, 0.026, L)
    m.quader((-0.86, -2.70, 0.28), (0.86, -2.63, 0.44), L, fase=0.012)
    m.quader((-0.86, -2.705, 0.405), (0.86, -2.69, 0.425), C, ohne="+y")
    kennzeichen(m, W, L, -2.705, 0.29, "B LM 1")
    # Haubenfigur (schlichte Chromfinne) vorne auf der Haube
    m.quader((-0.012, -2.36, 0.92), (0.012, -2.30, 0.935), C)
    bau.platte3d(m, [(0.0, -2.35, 0.935), (0.0, -2.30, 0.935), (0.0, -2.32, 0.995)], 0.012, C, oben=(1.0, 0.0, 0.0))
    # Heck: breite Rückleuchtenleiste mit Chromband, Stoßfänger, Kennzeichen, zwei Endrohre
    i_heck = kante(P, 2.66, 0.48)
    pa, pb, nh = P[i_heck], P[i_heck + 1], N[i_heck]
    xr = min(X[i_heck], X[i_heck + 1]) - 0.015
    kasten(m, pa, pb, nh, -xr, xr, 0.62, 0.88, 0.014, mt["rot"])
    kasten(m, pa, pb, nh, -0.60, 0.60, 0.70, 0.80, 0.022, C)
    m.quader((-0.86, 2.63, 0.28), (0.86, 2.70, 0.44), L, fase=0.012)
    kennzeichen(m, W, L, 2.66, 0.50, "B LM 1", hinten=True)
    for x in (-0.55, 0.55):
        m.zyl((x, 2.55, 0.27), (x, 2.715, 0.27), 0.035, 8, C, deckel=(False, True))
    # Dachantenne (Finne)
    zd = zelle["zd"]
    bau.platte3d(m, [(0.0, 0.80, zd), (0.0, 0.97, zd), (0.0, 0.95, zd + 0.05)], 0.03, L, oben=(1.0, 0.0, 0.0))


# ------------------------------------------------------------------------------
# Sportwagen
# ------------------------------------------------------------------------------

@modell("sportwagen")
def sportwagen(m):
    """Flaches, breites Coupé mit langer Haube und tiefer Nase: Fließheck mit Abrisskante, Lufteinlässe vorne
    und an den Seiten, Haubenschlitze, schmale Lichter, Diffusor mit zwei Endrohren."""
    mt = pkw_mats("#8e2b28")
    L, S, W = mt["lack"], mt["schwarz"], mt["weiss"]
    E = 0.08
    b = 0.96
    vorne = [(-0.60, 0.76, 0.0, L), (-1.80, 0.62, 0.02, L), (-2.10, 0.52, E, L), (-2.26, 0.40, E, S),
             (-2.28, 0.26, E, S), (-2.22, 0.16, E, S)]
    hinten = [(2.21, 0.17, E, S), (2.27, 0.34, E, L), (2.25, 0.62, E, L), (2.20, 0.79, 0.03, L)]
    kab = (-0.52, 1.75, 0.25, 1.05, 0.74, 1.17)
    P, N, X, zelle = karosserie(m, mt, b, 0.80, -1.38, 1.30, vorne, hinten, kab, (0.78, 0.58, 0.54),
                                fenster=[(0.05, 0.64), (0.67, 0.90)], rad="sportwagen_rad", r=R_SPORT, rb=0.39,
                                zu=0.16)
    seitenteile(m, mt, b, 0.74, spiegel=(-0.36, 0.76, 0.76, 1.00), tueren=[(-0.66, 0.22), (0.80, 0.22)],
                griffe=[0.55], leiste=(-0.98, 0.92, 0.17, 0.22))
    # Lufteinlass in der Seite vor dem Hinterrad
    for s in (1.0, -1.0):
        teile.ebene(m, [(0.84, 0.38), (1.00, 0.44), (1.00, 0.64), (0.88, 0.64)], S, "x", s * (b + 0.004), s)
    # Front: schmale, schräge Scheinwerfer, große Einlässe, Splitter, Haubenschlitze, Kennzeichen
    i_licht = kante(P, -1.80, 0.62)
    paar(m, P, N, X, i_licht, 0.50, 0.55, 0.92, 0.012, mt["licht"])
    def hz(y):          # Höhe der Haube (Kante cowl → Haubenspitze) an der Stelle y
        return 0.76 + (0.62 - 0.76) * (y + 0.60) / (-1.80 + 0.60)
    for x in (-0.36, 0.36):
        m.poly([(x - 0.10, -1.55, hz(-1.55) + 0.004), (x + 0.10, -1.55, hz(-1.55) + 0.004),
                (x + 0.10, -1.30, hz(-1.30) + 0.004), (x - 0.10, -1.30, hz(-1.30) + 0.004)], S, (0.0, 0.0, 1.0))
    m.quader((-0.86, -2.31, 0.15), (0.86, -2.20, 0.17), S)
    kennzeichen(m, W, S, -2.285, 0.27, "B SW 77", b=0.24)
    # Heck: durchgehendes Leuchtband, Diffusor mit Rippen, Endrohre, Kennzeichen
    i_heck = kante(P, 2.27, 0.34)
    pa, pb, nh = P[i_heck], P[i_heck + 1], N[i_heck]
    xr = min(X[i_heck], X[i_heck + 1]) - 0.015
    kasten(m, pa, pb, nh, -xr, xr, 0.72, 0.88, 0.014, mt["rot"])
    kennzeichen(m, W, S, 2.27, 0.40, "B SW 77", hinten=True, b=0.24)
    for x in (-0.20, 0.20):
        m.zyl((x, 2.10, 0.25), (x, 2.29, 0.25), 0.042, 8, S, deckel=(False, True))
        m.rf("+y", 2.291, (x - 0.026, x + 0.026), (0.224, 0.276), L)
    for x in (-0.80, -0.55, 0.55, 0.80):
        m.quader((x - 0.012, 2.21, 0.16), (x + 0.012, 2.30, 0.26), S, ohne="-z")
    m.quader((-0.80, 2.15, 0.775), (0.80, 2.21, 0.795), S, ohne="-z")


# ------------------------------------------------------------------------------
# Lieferwagen
# ------------------------------------------------------------------------------

@modell("lieferwagen")
def lieferwagen(m):
    """Kastenwagen: weiß mit petrolfarbenem Streifen und Schrift PAKETDIENST, Fahrerhaus mit Seitenscheiben,
    Schiebetür rechts (−X) mit Laufschiene, zwei Hecktüren mit Fenstern, hohe Rückleuchten, große Spiegel."""
    L = M("lack", "#e6e3da")
    ST = M("lack", "#2f5c63")
    S = M("plastik", "#1f2224")
    G = M("glas", "#3a4a54")
    LI = M("leuchtend", "#ffe6a3", emit=1.5)
    RO = M("leuchtend", "#c8302a", emit=1.0)
    b = 0.95
    zr = achshoehe(R_PKW)
    yv, yh, spur = -1.72, 1.56, 0.80
    zu, f = 0.26, 0.05
    heck = [(2.54, zu, 0.0, L, f), (2.60, 0.40, 0.0, L, f), (2.60, 2.30, 0.0, L, f), (2.53, 2.42, 0.06, L, f),
            (2.42, 2.46, 0.06, L, f)]
    front = [(-1.14, 2.46, 0.06, L, f), (-1.30, 2.38, 0.04, S, f), (-1.96, 1.30, 0.0, L, f),
             (-2.38, 1.12, 0.02, L, f), (-2.54, 0.98, 0.03, L, f), (-2.60, 0.72, 0.03, L, f), (-2.60, 0.42, 0.0, L, f)]
    sil = ([(-2.54, zu, 0.0, S, f)]
           + [(y, z, 0.0, S, f) for y, z in radlauf(yv, zr, 0.38, zu)]
           + [(y, z, 0.0, S, f) for y, z in radlauf(yh, zr, 0.38, zu)]
           + heck + front)
    P, N, X = seitenkoerper(m, sil, b, f, L, baender=[(1.00, L), (1.08, ST), (1e9, L)])
    for i, (s, y) in enumerate(((1.0, yv), (-1.0, yv), (1.0, yh), (-1.0, yh))):
        m.punkt("pkw_rad" + ("" if i == 0 else "_%d" % (i + 1)), (s * spur, y, zr))

    # Frontscheibe mit Wischern
    i_w = kante(P, -1.30, 2.38)
    pa, pb, nw = P[i_w], P[i_w + 1], N[i_w]
    xw = min(X[i_w], X[i_w + 1]) - 0.05
    blatt(m, pa, pb, nw, -xw, xw, 0.04, 0.97, 0.010, G)
    WA, WB, WC, WD = V((-xw, pb.y, pb.z)), V((xw, pb.y, pb.z)), V((xw, pa.y, pa.z)), V((-xw, pa.y, pa.z))
    for u0, u1 in ((0.12, 0.47), (0.56, 0.91)):
        a = bilinear(WA, WB, WC, WD, u0, 0.05) + nw * 0.022
        e = bilinear(WA, WB, WC, WD, u1, 0.38) + nw * 0.022
        m.stab(tuple(a), tuple(e), 0.016, 0.010, S, normale=tuple(nw))
    # Front: Scheinwerfer und Grill, Stoßfänger mit Kennzeichen
    i_l = kante(P, -2.54, 0.98)
    paar(m, P, N, X, i_l, 0.50, 0.08, 0.60, 0.016, LI)
    pa, pb = P[i_l], P[i_l + 1]
    kasten(m, pa, pb, N[i_l], -0.44, 0.44, 0.10, 0.92, 0.014, S)
    for t0 in (0.30, 0.55):
        kasten(m, pa, pb, N[i_l], -0.40, 0.40, t0, t0 + 0.06, 0.022, L)
    m.quader((-0.93, -2.68, zu), (0.93, -2.58, 0.56), S, fase=0.02)
    kennzeichen(m, L, S, -2.68, 0.36, "B LD 450")

    # Seiten: Fahrerhausfenster, Türfugen, Griffe, Spiegel, Schrift
    def fahrerhaus():
        x = b + 0.005
        um = [(-1.846, 1.34), (-0.98, 1.34), (-0.98, 2.22), (-1.308, 2.22)]
        teile.ebene(m, um, S, "x", x, 1)
        teile.ebene(m, [(y + (0.02 if i in (0, 3) else -0.02), z + (0.02 if i < 2 else -0.02))
                        for i, (y, z) in enumerate(um)], G, "x", x + 0.006, 1)
        m.quader((b, -1.884, 0.70), (b + 0.006, -1.876, 1.28), S, ohne="-x")
        m.quader((b, -0.924, 0.30), (b + 0.006, -0.916, 2.30), S, ohne="-x")
        m.quader((b, -1.14, 1.12), (b + 0.014, -1.01, 1.15), S, fase=0.004, ohne="-x")
        # Spiegel am Bügel
        for y, z in ((-1.72, 1.44), (-1.65, 1.74)):
            m.stab((b - 0.02, y, z), (1.01, -1.77, z + 0.03), 0.03, 0.02, S, normale=(0.0, 0.0, 1.0))
        m.quader((0.98, -1.81, 1.40), (1.06, -1.75, 1.84), S, fase=0.012)
        m.quader((0.987, -1.75, 1.42), (1.053, -1.74, 1.82), G, ohne="-y")
    m.beidseitig_x(fahrerhaus)
    # Schiebetür rechts (−X): Fugen, Griff, Laufschiene hinten
    for y in (-0.84, 0.36):
        m.quader((-b - 0.006, y - 0.004, 0.30), (-b, y + 0.004, 2.30), S, ohne="+x")
    m.quader((-b - 0.006, -0.84, 2.296), (-b, 0.36, 2.304), S, ohne="+x")
    m.quader((-b - 0.016, -0.78, 1.05), (-b, -0.74, 1.30), S, fase=0.004, ohne="+x")
    m.quader((-b - 0.012, 0.36, 1.30), (-b, 2.40, 1.34), S, ohne="+x")
    # Seitenblinker, Tankklappe links, Schrift auf beiden Seiten
    m.quader((b, -2.20, 0.92), (b + 0.008, -2.12, 0.96), LI, ohne="-x")
    m.quader((-b - 0.008, -2.20, 0.92), (-b, -2.12, 0.96), LI, ohne="+x")
    m.quader((b, -0.70, 1.20), (b + 0.004, -0.56, 1.34), S, ohne="-x")
    text_seite(m, "PAKETDIENST", b + 0.004, 0.85, 1.55, 0.20, ST)
    text_seite(m, "PAKETDIENST", -b - 0.004, 0.85, 1.55, 0.20, ST)
    for s in (1.0, -1.0):
        m.rf("+x" if s > 0 else "-x", s * (b + 0.004), (-0.40, 2.10), (1.36, 1.38), ST)

    # Heck: zwei Türen mit Fenstern, Griff, hohe Rückleuchten, dritte Bremsleuchte, Stoßfänger mit Trittstufe
    yr = 2.60
    m.quader((-0.004, yr, 0.42), (0.004, yr + 0.006, 2.28), S, ohne="-y")
    for s in (1.0, -1.0):
        x0, x1 = sorted((s * 0.10, s * 0.74))
        m.rf("+y", yr + 0.004, (x0, x1), (1.52, 2.12), S)
        m.rf("+y", yr + 0.010, (x0 + 0.02, x1 - 0.02), (1.54, 2.10), G)
        x0, x1 = sorted((s * 0.76, s * 0.88))
        m.quader((x0, yr, 0.48), (x1, yr + 0.016, 1.20), RO, ohne="-y")
        m.quader((x0, yr, 1.20), (x1, yr + 0.016, 1.32), LI, ohne="-y")
    m.quader((-0.20, yr, 1.10), (-0.06, yr + 0.016, 1.14), S, fase=0.004, ohne="-y")
    m.quader((-0.18, yr, 2.32), (0.18, yr + 0.010, 2.36), RO, ohne="-y")
    m.quader((-0.93, 2.58, zu), (0.93, 2.70, 0.50), S, fase=0.02)
    m.rf("+z", 0.501, (-0.40, 0.40), (2.60, 2.69), L)
    kennzeichen(m, L, S, yr, 0.58, "B LD 450", hinten=True)
