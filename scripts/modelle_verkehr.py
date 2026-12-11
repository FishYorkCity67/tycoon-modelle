# -*- coding: utf-8 -*-
"""
Byte Tycoon – Fahrrad und Verkehr: altes Fahrrad, Taxi, Kombi, Stadtbus und ihre Räder.

Die Karosserien schweben über dem Boden. Die Räder sind eigene Modelle (Art „rad“: Ursprung in der Radmitte,
Achse entlang X, beide Seiten gleich) und sitzen über andockpunkte.json. Die Achshöhe ist genau der Abstand von
der Radmitte zur untersten Kante des Rad-Vielecks, so steht das zusammengesetzte Fahrzeug auf Z = 0.
Vorne ist −Y; die rechte Fahrzeugseite (Bordstein, Bustüren, Kette) ist −X.
"""
import math

from mathutils import Vector

import bau
import teile
from bau import modell

V = Vector
SEG_RAD = 16                    # gerade Zahl: Rad spiegelgleich, unten liegt eine flache Kante
R_PKW, B_PKW = 0.32, 0.21
R_BUS, B_BUS = 0.50, 0.30
R_FAHRRAD = 0.35


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


def achshoehe(r):
    """Höhe der Radmitte über dem Boden: das Rad-Vieleck steht auf einer Kante (Abstand r · cos(π/SEG_RAD))."""
    return round(r * math.cos(math.pi / SEG_RAD), 4)


# ------------------------------------------------------------------------------
# Hilfen
# ------------------------------------------------------------------------------

def radlauf(ya, za, r, zb, n=6):
    """Bogen des Radausschnitts in der Seitenansicht (y, z): von vorne unten über die Radmitte (ya, za) nach
    hinten unten, Anfang und Ende auf der Unterkante zb."""
    d = math.asin((za - zb) / r)
    t0, t1 = math.pi + d, -d
    return [(ya + r * math.cos(t0 + (t1 - t0) * i / n), za + r * math.sin(t0 + (t1 - t0) * i / n))
            for i in range(n + 1)]


def _band(umriss, z0, z1):
    """Teil des Vielecks (y, z) zwischen z0 und z1 (Sutherland-Hodgman gegen zwei waagrechte Geraden)."""
    def schneiden(pts, drin, z):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            if drin(b):
                if not drin(a):
                    out.append((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]), z))
                out.append(b)
            elif drin(a):
                out.append((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]), z))
        return out
    p = schneiden(umriss, lambda q: q[1] >= z0, z0)
    p = schneiden(p, lambda q: q[1] <= z1, z1) if p else p
    sauber = []
    for q in p:
        if not sauber or abs(q[0] - sauber[-1][0]) + abs(q[1] - sauber[-1][1]) > 1e-6:
            sauber.append(q)
    if len(sauber) > 1 and abs(sauber[0][0] - sauber[-1][0]) + abs(sauber[0][1] - sauber[-1][1]) <= 1e-6:
        sauber.pop()
    return sauber


def seitenkoerper(m, sil, b, fase, mat_seite, baender=None):
    """Seitenansicht über die Breite ±b ziehen, mit Fase an beiden Seiten.
    sil = [(y, z, einzug, mat[, fase_kante]), …] gegen den Uhrzeigersinn (y nach rechts, z nach oben). mat gilt
    für die Fläche (und ihre Fasen) über der Kante zum nächsten Punkt; fase_kante ersetzt dort die Fase (Wechsel
    nur an Ecken um 90°, sonst laufen die Fasenkanten auseinander); einzug macht die Fläche an dieser Ecke um so
    viel schmaler (breitere Fase an Nase und Heck). baender = [(z_oben, mat), …]: Seitenflächen waagrecht
    gestreift (jede Grenze muss über den Radausschnitten liegen). Gibt (Punkte, Außennormalen, halbe Breite je
    Punkt) zurück."""
    n = len(sil)
    P = [V((0.0, s[0], s[1])) for s in sil]
    flaeche = sum(P[i].y * P[(i + 1) % n].z - P[(i + 1) % n].y * P[i].z for i in range(n)) / 2
    if flaeche <= 0:
        raise ValueError("Seitenansicht muss gegen den Uhrzeigersinn laufen")
    N = []
    for i in range(n):
        d = P[(i + 1) % n] - P[i]
        N.append(V((0.0, d.z, -d.y)).normalized())
    F = [s[4] if len(s) > 4 else fase for s in sil]
    E = []
    for i in range(n):
        n1, n2, f1, f2 = N[i - 1], N[i], F[i - 1], F[i]
        k = n1.dot(n2)
        if 1.0 - k * k < 1e-9:
            E.append(P[i] - n1 * f1)
        else:
            # Schnitt der beiden um f1 bzw. f2 nach innen versetzten Kanten
            E.append(P[i] + n1 * ((-f1 + k * f2) / (1.0 - k * k)) + n2 * ((-f2 + k * f1) / (1.0 - k * k)))
    X = [b - max(F[i - 1], F[i]) - sil[i][2] for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        mat = sil[i][3]
        m.poly([V((-X[i], P[i].y, P[i].z)), V((-X[j], P[j].y, P[j].z)), V((X[j], P[j].y, P[j].z)),
                V((X[i], P[i].y, P[i].z))], mat, N[i])
        for s in (-1.0, 1.0):
            m.poly([V((s * b, E[i].y, E[i].z)), V((s * b, E[j].y, E[j].z)), V((s * X[j], P[j].y, P[j].z)),
                    V((s * X[i], P[i].y, P[i].z))], mat, N[i] + V((s, 0.0, 0.0)))
    umriss = [(e.y, e.z) for e in E]
    z_unten = -1e9
    for z_oben, mat in (baender or [(1e9, mat_seite)]):
        stueck = _band(umriss, z_unten, z_oben)
        if len(stueck) >= 3:
            teile.ebene(m, stueck, mat, "x", b, 1)
            teile.ebene(m, stueck, mat, "x", -b, -1)
        z_unten = z_oben
    return P, N, X


def blatt(m, pa, pb, nrm, x0, x1, t0, t1, abstand, mat):
    """Einzelne Fläche (Glas) auf der Fläche über der Umrisskante pa → pb, abstand davor."""
    q0, q1 = pa + (pb - pa) * t0, pa + (pb - pa) * t1
    h = nrm * abstand
    m.poly([V((x0, q0.y, q0.z)) + h, V((x1, q0.y, q0.z)) + h, V((x1, q1.y, q1.z)) + h, V((x0, q1.y, q1.z)) + h],
           mat, nrm)


def kasten(m, pa, pb, nrm, x0, x1, t0, t1, tiefe, mat):
    """Flacher Kasten (Licht, Kühlergrill) auf der Fläche über der Umrisskante pa → pb, von x0 bis x1 und
    entlang der Kante von t0 bis t1 (Anteile), tiefe nach außen."""
    q0, q1 = pa + (pb - pa) * t0, pa + (pb - pa) * t1
    h = nrm * (tiefe / 2)
    ecken = [V((x0, q0.y, q0.z)) + h, V((x1, q0.y, q0.z)) + h, V((x1, q1.y, q1.z)) + h, V((x0, q1.y, q1.z)) + h]
    bau.platte3d(m, ecken, tiefe, mat, oben=tuple(nrm))


def bilinear(A, B, C, D, u, v):
    return A * ((1 - u) * (1 - v)) + B * (u * (1 - v)) + C * (u * v) + D * ((1 - u) * v)


def scheibe(m, ecken, u0, u1, v0, v1, abstand, aussen, mat):
    """Glasscheibe im Viereck ecken = (A, B, C, D) (u: A → B, v: A → D), abstand vor der dunklen Fläche."""
    A, B, C, D = ecken
    n = (B - A).cross(D - A).normalized()
    if n.dot(aussen) < 0:
        n = -n
    pts = [bilinear(A, B, C, D, u, v) + n * abstand for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    m.poly(pts, mat, n)
    return n


def text_hinten(m, text, mitte, hoehe, mat):
    """Schrift, die sich von hinten (+Y) liest: um 180° um die senkrechte Achse durch mitte gedreht."""
    cx, cy, cz = mitte
    with m.trafo(bau.T(cx, cy, 0.0) @ bau.R(180.0, 'Z') @ bau.T(-cx, -cy, 0.0)):
        teile.schrift(m, text, (cx, cy, cz), hoehe, mat)


# ------------------------------------------------------------------------------
# Räder
# ------------------------------------------------------------------------------

def schlitze(m, mat, x, seite, n, r0, r1, w0, w1, viereck=False):
    """n dunkle Schlitze zwischen den Speichen einer flachen Felgenscheibe bei x (seite +1/−1);
    w0/w1 = halbe Speichenbreite innen/außen."""
    h = math.pi / n
    di, da = math.asin(w0 / r0), math.asin(w1 / r1)
    for k in range(n):
        a = math.pi / 2 + 2 * math.pi * k / n
        if viereck:
            ws = [(r0, a - h + di), (r0, a + h - di), (r1, a + h - da), (r1, a - h + da)]
        else:
            ws = [(r0, a - h + di), (r0, a + h - di), (r1, a + h - da), (r1, a), (r1, a - h + da)]
        teile.ebene(m, [(r * math.cos(w), r * math.sin(w)) for r, w in ws], mat, "x", x, seite)


def autorad(m, r, breite, felge_r, nabe_r, reifen, felge, kappe, schlitz_n, speiche, viereck=False):
    """Reifen mit flacher Felgenscheibe und Nabenkappe auf beiden Seiten; Achse entlang X."""
    h = breite / 2
    hf = h - 0.02                                   # Felgenscheibe liegt 2 cm tiefer als die Flanke
    prof = [(0.0, hf + 0.008), (nabe_r, hf), (felge_r, hf), (r - 0.02, h), (r, h - 0.03),
            (r, -(h - 0.03)), (r - 0.02, -h), (felge_r, -hf), (nabe_r, -hf), (0.0, -(hf + 0.008))]
    mats = [kappe, felge, reifen, reifen, reifen, reifen, reifen, felge, kappe]
    m.dreh(prof, SEG_RAD, reifen, M=bau.R(90.0, 'Y'), mats=mats, glatt=None)
    r0, r1 = nabe_r + 0.03 * r / R_PKW, felge_r - 0.02 * r / R_PKW
    for s in (1.0, -1.0):
        schlitze(m, reifen, s * (hf + 0.004), s, schlitz_n, r0, r1, speiche[0], speiche[1], viereck)
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("pkw_rad")
def pkw_rad(m):
    autorad(m, R_PKW, B_PKW, 0.205, 0.055, M("plastik", "#232527"), M("metall", "#a8acaf"),
            M("chrom", "#d3d6d8"), 5, (0.0175, 0.025))


@modell("bus_rad")
def bus_rad(m):
    """Stahlscheibenrad mit acht Handlöchern; hinten als Zwillingsreifen zweimal nebeneinander."""
    autorad(m, R_BUS, B_BUS, 0.29, 0.12, M("plastik", "#232527"), M("metall", "#9fa3a6"),
            M("chrom", "#cfd2d4"), 8, (0.03, 0.04), viereck=True)


@modell("fahrrad_rad")
def fahrrad_rad(m):
    """28-Zoll-Laufrad: Reifen, Felge (auch innen geschlossen), 16 Speichen abwechselnd von beiden Nabenseiten."""
    reifen = M("plastik", "#262626")
    chrom = M("chrom", "#c3c7ca")
    speiche = M("metall", "#8f9497")
    r = R_FAHRRAD
    prof = [(0.300, -0.011), (0.300, 0.011), (0.321, 0.016), (r, 0.010), (r, -0.010), (0.321, -0.016),
            (0.300, -0.011)]
    m.dreh(prof, SEG_RAD, reifen, M=bau.R(90.0, 'Y'), mats=[chrom, chrom, reifen, reifen, reifen, chrom],
           glatt=None)
    m.zyl((-0.025, 0.0, 0.0), (0.025, 0.0, 0.0), 0.022, 6, chrom)
    w = 0.003
    for k in range(16):
        a = 2 * math.pi * k / 16 + math.pi / 32
        xf = 0.022 if k % 2 == 0 else -0.022
        c, s = math.cos(a), math.sin(a)
        rh, rr = 0.024, 0.301
        pts = [V((xf, rh * c - w * s, rh * s + w * c)), V((xf, rh * c + w * s, rh * s - w * c)),
               V((0.0, rr * c + w * s, rr * s - w * c)), V((0.0, rr * c - w * s, rr * s + w * c))]
        m.poly(pts, speiche, (1.0, 0.0, 0.0))
        m.poly(pts, speiche, (-1.0, 0.0, 0.0))
    m.drehpunkt((0.0, 0.0, 0.0))


# ------------------------------------------------------------------------------
# Autos (Taxi, Kombi)
# ------------------------------------------------------------------------------

B_PKW_KAR = 0.905               # halbe Breite der Karosserie (ohne Spiegel)
SPUR_PKW = 0.785                # Radmitte in X
ZB_PKW = 0.24                   # Unterkante der Schweller
RB_PKW = 0.37                   # Radius des Radausschnitts


def pkw(m, mt, yv, yh, vorne, hinten, kab, fenster, spiegel_y, tueren, griffe, leiste):
    """Gemeinsamer Aufbau für Taxi und Kombi.
    vorne/hinten: Umrisspunkte (y, z, einzug, mat) der Nase (von der Haube nach unten) und des Hecks (von unten
    nach oben bis zur Gürtellinie); kab = (gf, gr, tf, tr, zb, zt): Fahrgastzelle von der Gürtellinie gf…gr bei zb
    bis zur Dachkante tf…tr bei zt; fenster = [(u0, u1), …] Seitenscheiben; tueren = [(y, z0), …] Fugen;
    griffe = [y, …]; leiste = (y0, y1) Rammschutzleiste."""
    L, S = mt["lack"], mt["schwarz"]
    zr = achshoehe(R_PKW)
    gf, gr, tf, tr, zb, zt = kab
    sil = (vorne[-1:]
           + [(y, z, 0.0, S) for y, z in radlauf(yv, zr, RB_PKW, ZB_PKW)]
           + [(y, z, 0.0, S) for y, z in radlauf(yh, zr, RB_PKW, ZB_PKW)]
           + hinten
           + [(gr, zb, 0.0, L), (gf, zb, 0.0, S)]          # Gürtellinie unter der Zelle, dann Windlauf (schwarz)
           + vorne[:-1])
    P, N, X = seitenkoerper(m, sil, B_PKW_KAR, 0.03, L)
    for i, s in enumerate((1.0, -1.0, 1.0, -1.0)):
        m.punkt("pkw_rad" + ("" if i == 0 else "_%d" % (i + 1)), (s * SPUR_PKW, yv if i < 2 else yh, zr))

    # Fahrgastzelle: Seiten und Scheiben dunkel, Dach in Lack
    xb, xt, xd = 0.80, 0.66, 0.62
    zd = zt + 0.02
    FLb, FRb, RRb, RLb = V((-xb, gf, zb)), V((xb, gf, zb)), V((xb, gr, zb)), V((-xb, gr, zb))
    FLt, FRt, RRt, RLt = V((-xt, tf, zt)), V((xt, tf, zt)), V((xt, tr, zt)), V((-xt, tr, zt))
    FLd, FRd, RRd, RLd = V((-xd, tf + 0.03, zd)), V((xd, tf + 0.03, zd)), V((xd, tr - 0.03, zd)), V((-xd, tr - 0.03, zd))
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
    G = mt["glas"]
    nf = scheibe(m, (FLb, FRb, FRt, FLt), 0.035, 0.965, 0.07, 0.93, 0.010, n_front, G)
    scheibe(m, (RLb, RRb, RRt, RLt), 0.06, 0.94, 0.10, 0.90, 0.010, n_heck, G)
    for u0, u1 in fenster:
        scheibe(m, (FLb, RLb, RLt, FLt), u0, u1, 0.09, 0.90, 0.010, seite_l, G)
        scheibe(m, (FRb, RRb, RRt, FRt), u0, u1, 0.09, 0.90, 0.010, seite_r, G)
    # Scheibenwischer liegen auf der Frontscheibe
    for u0, u1 in ((0.10, 0.46), (0.54, 0.90)):
        a = bilinear(FLb, FRb, FRt, FLt, u0, 0.08) + nf * 0.020
        e = bilinear(FLb, FRb, FRt, FLt, u1, 0.11) + nf * 0.020
        m.stab(tuple(a), tuple(e), 0.014, 0.010, S, normale=tuple(nf))

    # Seitenteile: Spiegel, Türfugen, Griffe, Rammschutzleiste (beide Seiten gleich)
    b = B_PKW_KAR

    def seite():
        m.stab((0.86, spiegel_y, 1.01), (0.95, spiegel_y, 1.05), 0.03, 0.02, L, normale=(0.0, 1.0, 0.0))
        m.quader((0.935, spiegel_y - 0.045, 1.00), (1.00, spiegel_y + 0.035, 1.10), L, fase=0.008)
        m.quader((0.942, spiegel_y + 0.035, 1.01), (0.993, spiegel_y + 0.045, 1.09), G, ohne="-y")
        for y, z0 in tueren:
            m.quader((b, y - 0.004, z0), (b + 0.006, y + 0.004, 0.955), S, ohne="-x")
        for y in griffe:
            m.quader((b, y, 0.875), (b + 0.014, y + 0.13, 0.905), S, fase=0.004, ohne="-x")
        m.quader((b, leiste[0], 0.50), (b + 0.015, leiste[1], 0.56), S, fase=0.005, ohne="-x")
    m.beidseitig_x(seite)
    return P, N, X


def pkw_mats(farbe):
    return {"lack": M("lack", farbe), "glas": M("glas", "#3a4a54"), "schwarz": M("plastik", "#1f2224"),
            "weiss": M("schild", "#f1f1ec"), "licht": M("leuchtend", "#ffe6a3", emit=1.5),
            "rot": M("leuchtend", "#c8302a", emit=1.0)}


def front_und_heck(m, mt, P, N, X, i_licht, i_heck, y_front, y_heck, z_heckklappe, kennzeichen):
    """Scheinwerfer und Grill auf der Lichtfläche (Kante i_licht), Rückleuchten auf der Heckfläche (Kante
    i_heck), Stoßfänger, Kennzeichen mit Schrift, Auspuff."""
    S, W = mt["schwarz"], mt["weiss"]
    pa, pb = P[i_licht], P[(i_licht + 1) % len(P)]
    xl = min(X[i_licht], X[(i_licht + 1) % len(P)]) - 0.015
    for s in (1.0, -1.0):
        x0, x1 = sorted((s * 0.46, s * xl))
        kasten(m, pa, pb, N[i_licht], x0, x1, 0.10, 0.90, 0.014, mt["licht"])
    kasten(m, pa, pb, N[i_licht], -0.40, 0.40, 0.14, 0.94, 0.012, S)
    # Stoßfänger vorne und hinten
    m.quader((-0.84, y_front, 0.30), (0.84, y_front + 0.06, 0.47), S, fase=0.012)
    m.quader((-0.84, y_heck - 0.06, 0.30), (0.84, y_heck, 0.47), S, fase=0.012)
    # Rückleuchten
    qa, qb = P[i_heck], P[(i_heck + 1) % len(P)]
    xr = min(X[i_heck], X[(i_heck + 1) % len(P)]) - 0.015
    for s in (1.0, -1.0):
        x0, x1 = sorted((s * 0.50, s * xr))
        kasten(m, qa, qb, N[i_heck], x0, x1, 0.45, 0.92, 0.014, mt["rot"])
    # Kennzeichen vorne (auf dem Stoßfänger) und hinten (auf der Heckklappe)
    m.quader((-0.26, y_front - 0.012, 0.33), (0.26, y_front, 0.44), W, ohne="+y")
    teile.schrift(m, kennzeichen, (0.0, y_front - 0.015, 0.385), 0.055, S)
    yk = qa.y
    m.quader((-0.26, yk, z_heckklappe), (0.26, yk + 0.012, z_heckklappe + 0.11), W, ohne="-y")
    text_hinten(m, kennzeichen, (0.0, yk + 0.015, z_heckklappe + 0.055), 0.055, S)
    # Auspuff rechts unter dem Stoßfänger
    m.zyl((-0.55, y_heck - 0.16, 0.29), (-0.55, y_heck + 0.012, 0.29), 0.03, 6, S, deckel=(False, True))


@modell("taxi")
def taxi(m):
    mt = pkw_mats("#ebe2c4")
    L, S = mt["lack"], mt["schwarz"]
    E = 0.07
    vorne = [(-1.00, 0.985, 0.0, L), (-2.22, 0.85, 0.02, L), (-2.38, 0.79, E, L), (-2.43, 0.64, E, L),
             (-2.44, 0.44, E, L), (-2.40, 0.27, E, S)]
    hinten = [(2.38, 0.28, E, L), (2.43, 0.46, E, L), (2.43, 0.78, E, L), (2.38, 0.94, E, L), (2.22, 0.99, 0.02, L)]
    gf, gr = -0.92, 1.62
    P, N, X = pkw(m, mt, -1.47, 1.38, vorne, hinten, (gf, gr, -0.20, 0.97, 1.00, 1.43),
                  fenster=[(0.08, 0.43), (0.47, 0.755), (0.79, 0.90)], spiegel_y=-0.70,
                  tueren=[(-1.06, 0.30), (0.22, 0.30), (1.04, 0.55)], griffe=[0.03, 0.86], leiste=(-1.04, 1.00))
    i_licht = next(i for i, p in enumerate(P) if abs(p.y + 2.38) < 1e-6)
    i_heck = next(i for i, p in enumerate(P) if abs(p.y - 2.43) < 1e-6 and abs(p.z - 0.46) < 1e-6)
    front_und_heck(m, mt, P, N, X, i_licht, i_heck, -2.46, 2.46, 0.50, "B TX 74")
    # Taxischild auf dem Dach
    ys = 0.25
    m.quader((-0.24, ys - 0.08, 1.45), (0.24, ys + 0.08, 1.47), S, ohne="-z")
    bau.platte3d(m, [(-0.21, ys, 1.47), (0.21, ys, 1.47), (0.17, ys, 1.59), (-0.17, ys, 1.59)], 0.12,
                 mt["licht"], oben=(0.0, -1.0, 0.0))
    teile.schrift(m, "TAXI", (0.0, ys - 0.063, 1.53), 0.06, S)
    text_hinten(m, "TAXI", (0.0, ys + 0.063, 1.53), 0.06, S)


@modell("kombi")
def kombi(m):
    mt = pkw_mats("#56697a")
    L, S = mt["lack"], mt["schwarz"]
    E = 0.07
    vorne = [(-1.03, 0.985, 0.0, L), (-2.18, 0.85, 0.02, L), (-2.33, 0.79, E, L), (-2.38, 0.64, E, L),
             (-2.39, 0.44, E, L), (-2.35, 0.27, E, S)]
    hinten = [(2.33, 0.28, E, L), (2.38, 0.46, E, L), (2.38, 0.84, E, L)]
    gf, gr = -0.95, 2.34
    P, N, X = pkw(m, mt, -1.45, 1.35, vorne, hinten, (gf, gr, -0.22, 2.18, 1.00, 1.42),
                  fenster=[(0.07, 0.33), (0.36, 0.62), (0.65, 0.93)], spiegel_y=-0.73,
                  tueren=[(-1.04, 0.30), (0.19, 0.30), (1.14, 0.68)], griffe=[-0.02, 0.94], leiste=(-1.02, 0.96))
    i_licht = next(i for i, p in enumerate(P) if abs(p.y + 2.33) < 1e-6)
    i_heck = next(i for i, p in enumerate(P) if abs(p.y - 2.38) < 1e-6 and abs(p.z - 0.46) < 1e-6)
    front_und_heck(m, mt, P, N, X, i_licht, i_heck, -2.41, 2.41, 0.52, "B KM 318")
    # Dachreling
    for s in (1.0, -1.0):
        m.stab((s * 0.52, -0.12, 1.475), (s * 0.52, 2.06, 1.475), 0.03, 0.022, S)
        for y in (-0.10, 2.04):
            m.quader((s * 0.52 - 0.02, y - 0.04, 1.44), (s * 0.52 + 0.02, y + 0.04, 1.465), S, ohne="-z")


# ------------------------------------------------------------------------------
# Stadtbus
# ------------------------------------------------------------------------------

B_BUS_KAR = 1.275               # halbe Wagenbreite (2,55 m)
ZB_BUS = 0.30                   # Unterkante der Schürze
RB_BUS = 0.56                   # Radius des Radausschnitts
SPUR_BUS = 1.10                 # Radmitte in X (hinten das äußere Rad der Zwillingsreifen)
ZWILLING = 0.32                 # Abstand der Zwillingsreifen
YV_BUS, YH_BUS = -3.15, 2.60    # Vorder- und Hinterachse


def _teilung(y0, y1, n, steg=0.08):
    """n gleich breite Scheiben zwischen y0 und y1 mit Stegen dazwischen."""
    w = (y1 - y0 - (n - 1) * steg) / n
    return [(y0 + k * (w + steg), y0 + k * (w + steg) + w) for k in range(n)]


@modell("bus")
def bus(m):
    """12-m-Niederflurbus: runde Dachkanten, dunkles Fensterband mit Glas davor, drei Doppeltüren rechts,
    Zielanzeige vorne, Liniennummer hinten, Klimaanlage auf dem Dach."""
    L = M("lack", "#e3ddcc")
    R = M("lack", "#a33c30")
    G = M("glas", "#3a4a54")
    S = M("plastik", "#1f2224")
    LI = M("leuchtend", "#ffe6a3", emit=1.5)
    RO = M("leuchtend", "#c8302a", emit=1.0)
    b = B_BUS_KAR
    zr = achshoehe(R_BUS)
    fu, fv, fh, fd = 0.04, 0.12, 0.10, 0.15            # Fase unten, vorne, hinten, am Dach
    heck = [(5.80, ZB_BUS, 0.0, L, fh), (5.86, 0.42, 0.0, L, fh), (5.86, 2.55, 0.0, L, fh),
            (5.80, 2.80, 0.0, L, fd), (5.62, 2.90, 0.0, L, fd)]
    front = [(-5.62, 2.90, 0.0, L, fd), (-5.80, 2.82, 0.0, L, fv), (-5.80, 2.50, 0.0, S, fv),
             (-5.86, 0.98, 0.0, L, fv), (-5.86, 0.42, 0.0, L, fv)]
    sil = ([(-5.80, ZB_BUS, 0.0, S, fu)]
           + [(y, z, 0.0, S, fu) for y, z in radlauf(YV_BUS, zr, RB_BUS, ZB_BUS)]
           + [(y, z, 0.0, S, fu) for y, z in radlauf(YH_BUS, zr, RB_BUS, ZB_BUS)]
           + heck + front)
    P, N, X = seitenkoerper(m, sil, b, fu, L, baender=[(1.11, L), (1.20, R), (2.52, S), (1e9, L)])
    k0 = len(sil) - len(front)                          # Index von Fa (vordere Dachkante)
    for name, x, y in (("bus_rad", SPUR_BUS, YV_BUS), ("bus_rad_2", -SPUR_BUS, YV_BUS),
                       ("bus_rad_3", SPUR_BUS, YH_BUS), ("bus_rad_4", -SPUR_BUS, YH_BUS),
                       ("bus_rad_5", SPUR_BUS - ZWILLING, YH_BUS), ("bus_rad_6", -(SPUR_BUS - ZWILLING), YH_BUS)):
        m.punkt(name, (x, y, zr))

    # Front: Zielanzeige, Frontscheibe mit Wischern, rotes Band, Scheinwerfer, Stoßfänger, Kennzeichen
    pa, pb, nz = P[k0 + 1], P[k0 + 2], N[k0 + 1]
    kasten(m, pa, pb, nz, -1.00, 1.00, 0.10, 0.90, 0.014, S)
    teile.schrift(m, "7 MARKTPLATZ", (0.0, pa.y - 0.017, 2.66), 0.13, LI)
    pa, pb, nw = P[k0 + 2], P[k0 + 3], N[k0 + 2]
    blatt(m, pa, pb, nw, -1.12, 1.12, 0.02, 0.98, 0.010, G)
    WA, WB = V((-1.12, pb.y, pb.z)), V((1.12, pb.y, pb.z))
    WC, WD = V((1.12, pa.y, pa.z)), V((-1.12, pa.y, pa.z))
    for u0, u1 in ((0.16, 0.47), (0.58, 0.89)):
        a = bilinear(WA, WB, WC, WD, u0, 0.04) + nw * 0.022
        e = bilinear(WA, WB, WC, WD, u1, 0.42) + nw * 0.022
        m.stab(tuple(a), tuple(e), 0.016, 0.010, S, normale=tuple(nw))
    pa, pb, nl = P[k0 + 3], P[k0 + 4], N[k0 + 3]
    kasten(m, pa, pb, nl, -1.10, 1.10, 0.04, 0.17, 0.010, R)
    for s in (1.0, -1.0):
        x0, x1 = sorted((s * 0.70, s * 1.10))
        kasten(m, pa, pb, nl, x0, x1, 0.48, 0.76, 0.016, LI)
    m.quader((-1.18, -5.92, ZB_BUS), (1.18, -5.84, 0.52), S, fase=0.015, ohne="+y")
    m.quader((-0.26, -5.932, 0.35), (0.26, -5.92, 0.46), L, ohne="+y")
    teile.schrift(m, "B BV 712", (0.0, -5.935, 0.405), 0.055, S)

    # Außenspiegel an Bügeln vor der Frontscheibe
    def spiegel():
        m.stab((1.18, -5.76, 2.70), (1.38, -6.00, 2.57), 0.045, 0.03, S, normale=(0.0, 0.0, 1.0))
        m.quader((1.33, -6.04, 2.02), (1.44, -5.985, 2.58), S, fase=0.01)
        m.quader((1.345, -5.985, 2.05), (1.425, -5.975, 2.55), G, ohne="-y")
    m.beidseitig_x(spiegel)

    # Seitenscheiben (links durchgehend mit Fahrerfenster, rechts zwischen den Türen)
    zf0, zf1 = 1.27, 2.45
    for y0, y1 in [(-5.58, -4.62)] + _teilung(-4.54, 5.56, 7):
        m.rf("+x", b + 0.010, (y0, y1), (zf0, zf1), G)
    for y0, y1 in _teilung(-4.28, -0.68, 3) + _teilung(0.68, 3.27, 2) + [(4.63, 5.56)]:
        m.rf("-x", -(b + 0.010), (y0, y1), (zf0, zf1), G)
    # Doppeltüren rechts (−X): dunkler Rahmen, je Flügel oben und unten Glas
    for y0, y1 in ((-5.56, -4.36), (-0.60, 0.60), (3.35, 4.55)):
        m.quader((-b - 0.008, y0, 0.32), (-b + 0.002, y1, 2.46), S, ohne="+x")
        ym = (y0 + y1) / 2
        for a0, a1 in ((y0 + 0.05, ym - 0.03), (ym + 0.03, y1 - 0.05)):
            m.rf("-x", -b - 0.012, (a0, a1), (1.02, 2.38), G)
            m.rf("-x", -b - 0.012, (a0, a1), (0.42, 0.94), G)
    # Rammschutzleisten
    for y0, y1 in ((-5.60, -3.80), (-2.50, 1.95), (3.25, 5.65)):
        m.quader((b, y0, 0.56), (b + 0.012, y1, 0.62), S, ohne="-x")
    for y0, y1 in ((-4.30, -3.80), (-2.50, -0.66), (0.66, 1.95), (4.61, 5.65)):
        m.quader((-b - 0.012, y0, 0.56), (-b, y1, 0.62), S, ohne="+x")

    # Heck: Scheibe, Liniennummer, Motorgitter, Rückleuchten, Stoßfänger, Kennzeichen
    pa, pb, nh = P[k0 - 4], P[k0 - 3], N[k0 - 4]

    def t(z):
        return (z - pa.z) / (pb.z - pa.z)
    kasten(m, pa, pb, nh, -0.95, 0.95, t(1.62), t(2.32), 0.010, S)
    blatt(m, pa, pb, nh, -0.90, 0.90, t(1.66), t(2.28), 0.014, G)
    kasten(m, pa, pb, nh, -0.30, 0.30, t(2.36), t(2.50), 0.012, S)
    text_hinten(m, "7", (0.0, pa.y + 0.015, 2.43), 0.09, LI)
    kasten(m, pa, pb, nh, -0.85, 0.85, t(0.68), t(1.30), 0.010, S)
    for z in (0.74, 0.85, 0.96, 1.07, 1.18):
        m.quader((-0.82, pa.y + 0.010, z), (0.82, pa.y + 0.022, z + 0.035), L, ohne="-y")
    for s in (1.0, -1.0):
        x0, x1 = sorted((s * 0.95, s * 1.15))
        kasten(m, pa, pb, nh, x0, x1, t(0.55), t(1.45), 0.014, RO)
    m.quader((-1.18, 5.84, ZB_BUS), (1.18, 5.92, 0.52), S, fase=0.015, ohne="-y")
    m.quader((-0.26, 5.92, 0.35), (0.26, 5.932, 0.46), L, ohne="-y")
    text_hinten(m, "B BV 712", (0.0, 5.935, 0.405), 0.055, S)

    # Dach: Klimaanlage mit Lüftern, zwei Dachluken, Kühlerkasten hinten
    m.quader((-0.85, -3.60, 2.88), (0.85, -1.40, 3.18), L, fase=0.03, ohne="-z")
    for x0, x1 in ((-0.62, -0.12), (0.12, 0.62)):
        m.quader((x0, -3.10, 3.18), (x1, -1.90, 3.20), S, ohne="-z")
    for y0 in (0.60, 3.40):
        m.quader((-0.40, y0, 2.88), (0.40, y0 + 0.70, 2.93), S, ohne="-z")
    m.quader((-0.90, 4.60, 2.88), (0.90, 5.45, 3.04), L, fase=0.03, ohne="-z")


# ------------------------------------------------------------------------------
# Altes Fahrrad
# ------------------------------------------------------------------------------

@modell("fahrrad")
def fahrrad(m):
    """Altes Hollandrad: Diamantrahmen, Holzkorb mit Lampe vorne, rostiger Gepäckträger, Ledersattel mit
    Federn, Kette und Kettenblatt rechts (−X), Ständer eingeklappt links."""
    lack = M("lack", "#46624e")
    chrom = M("chrom", "#c3c7ca")
    rost = M("metall", "#7b4a2b")
    schwarz = M("plastik", "#1f2224")
    leder = M("stoff", "#5a3b28")
    korb = M("holz", "#a27c4e")
    za = achshoehe(R_FAHRRAD)
    yv, yh = -0.54, 0.54
    m.punkt("fahrrad_rad", (0.0, yv, za))
    m.punkt("fahrrad_rad_2", (0.0, yh, za))
    FA, RA = V((0.0, yv, za)), V((0.0, yh, za))
    u = V((0.0, 0.342, 0.940)).normalized()             # Lenkachse, nach oben hinten
    Q = FA + V((0.0, 0.940, -0.342)).normalized() * 0.04  # Lenkachse auf Achshöhe (Gabel 4 cm Vorlauf)
    krone, steuer_u, steuer_o, schaft = Q + u * 0.42, Q + u * 0.435, Q + u * 0.59, Q + u * 0.67
    ober_a, unter_a = Q + u * 0.565, Q + u * 0.46
    BB = V((0.0, 0.09, 0.27))                            # Tretlager
    s = V((0.0, 0.309, 0.951)).normalized()              # Sitzrohr, 72°
    sitz, stuetze = BB + s * 0.578, BB + s * 0.68

    def tp(v, x=0.0):
        return (x, v.y, v.z)

    # Rahmen: Sechskantrohre in der Mitte, Streben und Gabel als Vierkant
    m.zyl(tp(steuer_u), tp(steuer_o), 0.019, 6, lack)
    m.zyl(tp(ober_a), tp(sitz), 0.015, 6, lack, deckel=(False, False))
    m.zyl(tp(unter_a), tp(BB), 0.017, 6, lack, deckel=(False, False))
    m.zyl(tp(BB), tp(sitz + s * 0.01), 0.015, 6, lack, deckel=(False, True))
    m.zyl((-0.045, BB.y, BB.z), (0.045, BB.y, BB.z), 0.022, 6, lack)
    m.zyl(tp(sitz), tp(stuetze), 0.012, 6, chrom, deckel=(False, True))
    for sx in (1.0, -1.0):
        m.stab((sx * 0.03, 0.262, 0.80), (sx * 0.055, yh, za), 0.014, 0.012, lack, normale=(1.0, 0.0, 0.0))
        m.stab((sx * 0.03, BB.y, BB.z), (sx * 0.055, yh, za), 0.016, 0.012, lack, normale=(1.0, 0.0, 0.0))
        m.stab(tp(krone, sx * 0.045), (sx * 0.045, yv, za), 0.022, 0.014, lack, normale=(1.0, 0.0, 0.0))
    m.quader((-0.055, krone.y - 0.022, krone.z - 0.016), (0.055, krone.y + 0.022, krone.z + 0.016), lack)
    for y in (yv, yh):
        m.zyl((-0.08, y, za), (0.08, y, za), 0.009, 6, chrom)
    # Rost am Unterrohr und am Oberrohr
    for a, e, t0, t1, r in ((unter_a, BB, 0.70, 0.80, 0.0185), (ober_a, sitz, 0.80, 0.88, 0.0165)):
        m.zyl(tp(a + (e - a) * t0), tp(a + (e - a) * t1), r, 6, rost)

    # Schutzbleche (vorne mit Schmutzfänger und Streben)
    def blech(mitte, w0, w1, n=8, r=0.385):
        pts = []
        for i in range(n + 1):
            w = math.radians(w0 + (w1 - w0) * i / n)
            pts.append((0.0, mitte.y + r * math.cos(w), mitte.z + r * math.sin(w)))
        m.sweep(pts, bau.rechteck(-0.003, -0.027, 0.003, 0.027), lack, normale=(1.0, 0.0, 0.0))
        return pts
    vorne = blech(FA, 45.0, 190.0)
    blech(RA, 115.0, -20.0)
    ende = vorne[-1]
    m.quader((-0.026, ende[1] - 0.006, 0.19), (0.026, ende[1] + 0.004, ende[2] + 0.004), schwarz)
    w = math.radians(150.0)
    for sx in (1.0, -1.0):
        m.stab((sx * 0.030, yv + 0.385 * math.cos(w), za + 0.385 * math.sin(w)), (sx * 0.058, yv, za),
               0.006, 0.006, chrom, normale=(1.0, 0.0, 0.0))

    # Lenker mit Griffen und Klingel
    m.zyl(tp(steuer_o), tp(schaft), 0.012, 6, chrom, deckel=(False, True))
    m.stab(tp(schaft), (0.0, -0.335, 0.965), 0.024, 0.022, chrom, normale=(1.0, 0.0, 0.0))
    m.rohr([(0.25, -0.235, 1.02), (0.20, -0.30, 0.995), (0.09, -0.335, 0.965), (-0.09, -0.335, 0.965),
            (-0.20, -0.30, 0.995), (-0.25, -0.235, 1.02)], 0.011, 6, chrom)
    for sx in (1.0, -1.0):
        m.zyl((sx * 0.25, -0.235, 1.02), (sx * 0.28, -0.125, 1.035), 0.017, 6, schwarz)
    m.dreh([(0.0, 0.028), (0.022, 0.018), (0.024, 0.0), (0.0, 0.0)], 8, chrom, M=bau.T(0.16, -0.3127, 0.995),
           glatt=None)

    # Holzkorb vorne (Wände mit Innenseite, zwei Leisten), Halter, Lampe
    x0, x1, y0, y1, z0, z1, d = -0.17, 0.17, -0.70, -0.40, 0.78, 0.99, 0.012
    m.quader((x0, y0, z0), (x1, y1, z1), korb, ohne="+z")
    m.rf("+z", z1, (x0, x1), (y0, y0 + d), korb)
    m.rf("+z", z1, (x0, x1), (y1 - d, y1), korb)
    m.rf("+z", z1, (x0, x0 + d), (y0 + d, y1 - d), korb)
    m.rf("+z", z1, (x1 - d, x1), (y0 + d, y1 - d), korb)
    m.rf("+y", y0 + d, (x0 + d, x1 - d), (z0 + d, z1), korb)
    m.rf("-y", y1 - d, (x0 + d, x1 - d), (z0 + d, z1), korb)
    m.rf("+x", x0 + d, (y0 + d, y1 - d), (z0 + d, z1), korb)
    m.rf("-x", x1 - d, (y0 + d, y1 - d), (z0 + d, z1), korb)
    m.rf("+z", z0 + d, (x0 + d, x1 - d), (y0 + d, y1 - d), korb)
    for zb in (0.84, 0.925):
        m.sweep([(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb)],
                bau.rechteck(-0.005, -0.008, 0.005, 0.008), korb, normale=(0.0, 0.0, 1.0), zu=True)
    for sx in (1.0, -1.0):
        m.stab((sx * 0.08, -0.335, 0.965), (sx * 0.08, y1 + 0.004, 0.955), 0.014, 0.008, chrom)
        m.stab((sx * 0.10, -0.66, z0 + 0.004), (sx * 0.07, yv, za), 0.010, 0.008, chrom,
               normale=(1.0, 0.0, 0.0))
    m.zyl((0.0, y0, 0.865), (0.0, y0 - 0.068, 0.865), 0.034, 8, chrom)

    # Sattel (Leder) mit Klemme und zwei Federn
    umriss = [(0.035, 0.17), (0.105, 0.37), (0.10, 0.425), (0.07, 0.445), (-0.07, 0.445), (-0.10, 0.425),
              (-0.105, 0.37), (-0.035, 0.17)]
    m.loft([[(x * f, 0.31 + (y - 0.31) * f, z) for x, y in umriss] for f, z in ((0.80, 0.928), (1.0, 0.958),
                                                                            (0.88, 0.974))],
           leder, deckel=(True, True))
    m.quader((-0.02, stuetze.y - 0.02, stuetze.z - 0.012), (0.02, stuetze.y + 0.02, 0.928), chrom)
    m.quader((-0.08, 0.38, 0.862), (0.08, 0.42, 0.876), chrom)
    m.stab((0.0, stuetze.y, stuetze.z - 0.006), (0.0, 0.40, 0.87), 0.012, 0.010, chrom, normale=(1.0, 0.0, 0.0))
    for sx in (1.0, -1.0):
        m.zyl((sx * 0.065, 0.40, 0.876), (sx * 0.065, 0.40, 0.928), 0.014, 6, chrom)

    # Gepäckträger (rostig)
    zt = 0.78
    for x in (-0.065, 0.0, 0.065):
        m.stab((x, 0.30, zt), (x, 0.84, zt), 0.012, 0.010, rost)
    for y in (0.31, 0.83):
        m.stab((-0.075, y, zt), (0.075, y, zt), 0.012, 0.010, rost)
    for sx in (1.0, -1.0):
        m.stab((sx * 0.07, 0.83, zt), (sx * 0.075, yh, za), 0.012, 0.010, rost, normale=(1.0, 0.0, 0.0))
        m.stab((sx * 0.07, 0.31, zt), (sx * 0.036, 0.30, 0.737), 0.010, 0.010, rost, normale=(1.0, 0.0, 0.0))

    # Antrieb rechts: Kettenblatt, Ritzel, Kette, Kurbeln mit Pedalen
    m.zyl((-0.072, BB.y, BB.z), (-0.066, BB.y, BB.z), 0.095, 12, chrom, glatt=None)
    m.zyl((-0.072, yh, za), (-0.066, yh, za), 0.04, 8, chrom, glatt=None)
    for dz0, dz1 in ((0.095, 0.04), (-0.095, -0.04)):
        m.stab((-0.069, BB.y, BB.z + dz0), (-0.069, yh, za + dz1), 0.008, 0.006, rost, normale=(1.0, 0.0, 0.0))
    a = math.radians(20.0)
    kv = V((0.0, -math.cos(a), -math.sin(a)))
    for sx, d in ((-1.0, kv), (1.0, -kv)):
        e = BB + d * 0.17
        m.stab((sx * 0.080, BB.y, BB.z), (sx * 0.080, e.y, e.z), 0.022, 0.012, chrom, normale=(1.0, 0.0, 0.0))
        px0, px1 = sorted((sx * 0.088, sx * 0.188))
        m.quader((px0, e.y - 0.035, e.z - 0.0125), (px1, e.y + 0.035, e.z + 0.0125), schwarz)

    # Ständer (eingeklappt, links) und Luftpumpe unter dem Oberrohr
    m.stab((0.048, 0.13, 0.252), (0.058, 0.45, 0.296), 0.016, 0.010, chrom, normale=(1.0, 0.0, 0.0))
    m.zyl((0.0, -0.24, 0.817), (0.0, 0.18, 0.793), 0.011, 6, schwarz)
