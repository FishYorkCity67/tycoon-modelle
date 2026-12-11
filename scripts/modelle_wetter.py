# -*- coding: utf-8 -*-
"""
Byte Tycoon – Wetter und Jahreszeit: Pfütze, Regenschirm, Lichterkette, Weihnachtsbaum für den Marktplatz und
Schneehauben für Dächer und Stände.

Die Schneehauben sind Andockteile ihres Gastes (Art „teil“): jede ist im Bau-Raum des Gastes gebaut (dieselben Maße
wie in modelle_stand.py, modelle_markt.py und modelle_strasse.py), ihr Ursprung ist der Ursprung dieses Bau-Raums.
Der Gast meldet m.punkt("schnee_…", (0, 0, 0)); nach dem Zentrieren des Gastes steht dort die Verschiebung, so liegt
die Haube genau auf. Das Spiel blendet sie im Winter ein und sonst aus; sie bewegt sich nicht.
Schnee ist mattes Weiß mit einem Hauch Blau, an den Kanten weich gerundet und mit Überhang; Eiszapfen sind Glas.
"""
import math

from mathutils import Vector

import bau
import teile
from bau import modell
from modelle_figuren import netz_aussen
from modelle_stadt import _tannen_stufe

V = Vector


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


def schnee_mats():
    return M("stoff", "#e8eef2"), M("glas", "#cfe2ea")


def auf_boden(m):
    """Alles so verschieben, dass die tiefste Ecke auf z = 0 liegt (für Dinge mit krummer Unterseite)."""
    zmin = min(v.co.z for v in m.bm.verts)
    m.verschieben((0.0, 0.0, -zmin))


# ------------------------------------------------------------------------------
# Bausteine für Schnee
# ------------------------------------------------------------------------------

def _vier(x):
    return tuple(x) if isinstance(x, (tuple, list)) else (x, x, x, x)


def decke(m, mat, O, U, Vv, N, rect, h, ueber=0.0, rand=0.04, fase=0.0, w0=0.0015, lip=0.35):
    """Schneedecke auf einer ebenen Fläche. O Ursprung, U/Vv Achsen in der Fläche, N Normale (nach oben).
    rect = (u0, u1, v0, v1) Auflage; ueber = Überhang je Seite (u0, u1, v0, v1) – dort steht der Schnee über die Kante;
    rand = um so viel ist die Oberseite je Seite eingezogen (0 an Seiten, an die eine andere Decke stößt);
    h Dicke, fase > 0 rundet die Ecken ab. Drei Ringe: Auflage, Wulst (lip·h hoch), Oberseite."""
    O, U, Vv, N = V(O), V(U).normalized(), V(Vv).normalized(), V(N).normalized()
    u0, u1, v0, v1 = rect
    ue, ra = _vier(ueber), _vier(rand)

    def ring(e, w):
        a0, a1, b0, b1 = u0 - e[0], u1 + e[1], v0 - e[2], v1 + e[3]
        if fase > 0:
            pts2 = bau.rechteck(a0, b0, a1, b1, min(fase, (a1 - a0) / 2 - 0.002, (b1 - b0) / 2 - 0.002))
        else:
            pts2 = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
        return [tuple(O + U * a + Vv * b + N * w) for a, b in pts2]
    oben = tuple(0.5 * e - r for e, r in zip(ue, ra))
    m.loft([ring((0.0,) * 4, w0), ring(ue, w0 + lip * h), ring(oben, w0 + h)], mat, deckel=(True, True), glatt=50)


def wulst(m, mat, unten, oben, x0, x1, e=0.06, f=0.35):
    """Schneewulst entlang X mit dem Querschnitt unten (Auflage) + oben (Oberseite), je von −Y nach +Y; an den
    Enden x0/x1 sinkt die Oberseite auf f ihrer Höhe ab (weiche Kante)."""
    def ring(x, k):
        o = [(b[0] + k * (t[0] - b[0]), b[1] + k * (t[1] - b[1])) for b, t in zip(unten, oben)]
        return [(x, y, z) for y, z in list(unten) + list(reversed(o))]
    m.loft([ring(x0, f), ring(x0 + e, 1.0), ring(x1 - e, 1.0), ring(x1, f)], mat, deckel=(True, True), glatt=50)


def zapfen(m, mat, liste):
    """Eiszapfen: [(x, y, z oben, Länge), …], dünne vierkantige Kegel nach unten."""
    for x, y, z, lg in liste:
        m.zyl((x, y, z), (x, y, z - lg), 0.012 + 0.03 * lg, 4, mat, r1=0.0, deckel=(True, False), glatt=None)


X_, Y_, Z_ = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


# ------------------------------------------------------------------------------
# Schneehauben
# ------------------------------------------------------------------------------

@modell("schnee_waffelstand_1")
def schnee_waffelstand_1(m):
    """Schnee auf dem achteckigen Sonnenschirm (Mitte −0,30 | 0,40, Spitze 2,16, Rand 1,86 bei r = 1,0), am Rand
    ein Wulst über dem Volant, drei Eiszapfen."""
    schnee, eis = schnee_mats()
    px, py, za, ze, R = -0.30, 0.40, 2.16, 1.86, 1.0
    k = (za - ze) / R

    def z(r, d):
        return za - k * r + d
    prof = [(0.0, za + 0.085), (0.32, z(0.32, 0.075)), (0.70, z(0.70, 0.06)), (0.93, z(0.93, 0.035)),
            (1.012, ze - 0.012), (0.96, z(0.96, 0.004)), (0.0, za + 0.004)]
    m.dreh(prof, 8, schnee, M=bau.T(px, py, 0.0), glatt=50, w0=0.0)
    zapfen(m, eis, [(px + math.cos(w), py + math.sin(w), ze - 0.095, lg)          # am unteren Rand des Volants
                    for w, lg in ((math.pi / 4, 0.08), (math.pi, 0.12), (1.5 * math.pi, 0.06))])
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("schnee_waffelstand_2")
def schnee_waffelstand_2(m):
    """Schnee auf dem Satteldach (Firstwulst, Überhang an den Traufen und Giebeln), auf dem Schild, Eiszapfen
    an den Traufen (vorne nur neben dem Schild)."""
    schnee, eis = schnee_mats()
    L = math.hypot(0.9, 0.5)
    ny, nz = 0.5 / L, 0.9 / L

    def p(y, off):                         # Punkt über der Mittelebene der Dachplatten, off entlang der Normalen
        s = 1.0 if y >= 0 else -1.0
        return (y + s * ny * off, 2.75 - 0.5 * abs(y) / 0.9 + nz * off)
    # vorne endet der Schnee hinter dem Schild (es steht 3,5 cm vor der Traufe), hinten hängt er über
    unten = [p(-0.905, 0.045), p(-0.86, 0.055), (0.0, 2.75 + 0.055 / nz), p(0.86, 0.055), p(0.965, 0.045)]
    oben = [p(-0.895, 0.075), p(-0.80, 0.125), (0.0, 2.75 + 0.14 / nz), p(0.80, 0.125), p(0.955, 0.08)]
    wulst(m, schnee, unten, oben, -1.31, 1.31)
    decke(m, schnee, (0.0, 0.0, 2.52), X_, Y_, Z_, (-0.95, 0.95, -0.935, -0.895), 0.045,
          ueber=(0.02, 0.02, 0.012, 0.012), rand=0.012)
    zv, zh = p(-0.905, 0.045)[1] + 0.006, p(0.965, 0.045)[1] + 0.012
    zapfen(m, eis, [(-1.20, -0.922, zv, 0.12), (-1.06, -0.922, zv, 0.07), (1.03, -0.922, zv, 0.15),
                    (1.20, -0.922, zv, 0.08), (-0.85, 0.975, zh, 0.10), (-0.20, 0.975, zh, 0.16),
                    (0.45, 0.975, zh, 0.07), (1.05, 0.975, zh, 0.12)])
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("schnee_waffelstand_3")
def schnee_waffelstand_3(m):
    """Schnee auf dem Wagendach (die Dachlüfter schauen heraus), auf der Leuchtschrift und dem Vordach über der
    Luke, Eiszapfen an Dach und Vordach."""
    schnee, eis = schnee_mats()
    decke(m, schnee, (0.0, 0.0, 2.82), X_, Y_, Z_, (-1.99, 1.99, -1.04, 1.04), 0.06, ueber=0.045, rand=0.05,
          fase=0.08)
    decke(m, schnee, (0.0, 0.0, 3.10), X_, Y_, Z_, (-1.29, 1.29, -0.99, -0.89), 0.045, ueber=(0.02, 0.02, 0.012, 0.012),
          rand=0.012)
    wv = math.radians(15.0)
    d = V((0.0, -math.cos(wv), math.sin(wv)))
    n = V((0.0, math.sin(wv), math.cos(wv)))
    O = V((0.0, -1.05, 2.38)) + n * 0.022
    decke(m, schnee, O, X_, d, n, (-1.61, 1.31, 0.0, 0.62), 0.05, ueber=(0.02, 0.02, 0.0, 0.04), rand=0.02)
    ye = O + d * 0.64 + n * 0.008
    zapfen(m, eis, [(x, ye.y, ye.z, lg) for x, lg in ((-1.20, 0.10), (-0.45, 0.16), (0.50, 0.08),
                                                                     (1.10, 0.13))])
    zapfen(m, eis, [(-1.88, -1.075, 2.84, 0.12), (1.80, -1.075, 2.84, 0.09), (-1.40, 1.075, 2.84, 0.14),
                    (0.20, 1.075, 2.84, 0.08), (1.50, 1.075, 2.84, 0.11)])
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("schnee_marktstand")
def schnee_marktstand(m):
    """Schnee auf dem schrägen Planendach der Deko-Stände (vorne 2,12 m, hinten 2,46 m), Eiszapfen vorne links
    und rechts vom Namen und hinten."""
    schnee, eis = schnee_mats()
    yv, yh, zv, zh = -0.90, 0.90, 2.12, 2.46
    lg = math.hypot(yh - yv, zh - zv)
    d = V((0.0, (yh - yv) / lg, (zh - zv) / lg))
    n = V((0.0, -(zh - zv) / lg, (yh - yv) / lg))
    O = V((0.0, yv, zv)) + n * 0.0105
    decke(m, schnee, O, X_, d, n, (-1.25, 1.25, 0.0, lg), 0.07, ueber=(0.03, 0.03, 0.05, 0.035), rand=0.04, fase=0.06)
    zapfen(m, eis, [(x, -0.935, 2.142, l_) for x, l_ in ((-1.15, 0.12), (-0.95, 0.07), (-0.55, 0.10), (0.60, 0.14),
                                                         (1.05, 0.08))])
    zapfen(m, eis, [(x, 0.915, 2.49, l_) for x, l_ in ((-0.80, 0.11), (0.10, 0.16), (0.90, 0.09))])
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("schnee_kiosk")
def schnee_kiosk(m):
    """Schnee auf dem Kioskdach (vorne bündig unter dem Schild) und auf dem Leuchtkasten, Eiszapfen."""
    schnee, eis = schnee_mats()
    decke(m, schnee, (0.0, 0.0, 2.62), X_, Y_, Z_, (-1.33, 1.33, -1.10, 1.08), 0.06, ueber=(0.04, 0.04, 0.0, 0.045),
          rand=0.05, fase=0.06)
    decke(m, schnee, (0.0, 0.0, 2.92), X_, Y_, Z_, (-0.99, 0.99, -1.09, -0.93), 0.045, ueber=0.015, rand=0.015)
    zapfen(m, eis, [(-0.90, 1.118, 2.638, 0.14), (-0.20, 1.118, 2.638, 0.08), (0.70, 1.118, 2.638, 0.17),
                    (1.367, -0.50, 2.64, 0.10), (1.367, 0.40, 2.64, 0.07), (-1.367, 0.10, 2.64, 0.13),
                    (-1.22, -1.13, 2.60, 0.09), (1.22, -1.13, 2.60, 0.12)])
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("schnee_bushaltestelle")
def schnee_bushaltestelle(m):
    """Schnee auf dem Wartehallendach und oben auf dem H-Schild, Eiszapfen an der Dachkante."""
    schnee, eis = schnee_mats()
    decke(m, schnee, (0.0, 0.0, 2.50), X_, Y_, Z_, (-1.965, 1.965, -0.805, 0.665), 0.06, ueber=0.04, rand=0.05,
          fase=0.06)
    px, py, zh, r = 2.20, -0.62, 2.45, 0.21
    decke(m, schnee, (px, py, zh + r * math.cos(math.radians(15.0))), X_, Y_, Z_, (-0.05, 0.05, -0.03, 0.03), 0.035,
          ueber=(0.02, 0.02, 0.008, 0.008), rand=0.01)
    zapfen(m, eis, [(x, -0.847, 2.52, l_) for x, l_ in ((-1.60, 0.10), (-0.90, 0.16), (-0.10, 0.07), (0.70, 0.13),
                                                         (1.50, 0.09))])
    zapfen(m, eis, [(x, 0.695, 2.518, l_) for x, l_ in ((-1.20, 0.12), (0.30, 0.08), (1.30, 0.15))])
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("schnee_altbau")
def schnee_altbau(m):
    """Schnee auf dem 45°-Dach des Altbaus: vorne in Streifen um die beiden Gauben herum, hinten durchgehend,
    ein Wulst über dem First, Schnee auf den Gaubendächern und dem Schornstein, Eiszapfen an der Dachrinne."""
    schnee, eis = schnee_mats()
    s2 = math.sqrt(2.0)
    YV, ZF = -4.15, 4.60
    w0 = 0.014                                     # ≈ 2 cm über den Ziegelreihen
    h = 0.07
    Of, Vf, Nf = (0.0, YV, ZF + YV), (0.0, 1.0, 1.0), (0.0, -1.0, 1.0)

    def v(y):                                      # Abstand von der Traufe entlang der Dachfläche
        return (y - YV) * s2
    vr, vg0, vg1 = v(0.0), v(-3.47), v(-1.45)
    for u0, u1, ra in ((-4.0, -1.69, (0.05, 0.0, 0.0, 0.0)), (-0.21, 0.21, (0.0, 0.0, 0.0, 0.0)),
                       (1.69, 4.0, (0.0, 0.05, 0.0, 0.0))):
        decke(m, schnee, Of, X_, Vf, Nf, (u0, u1, 0.0, vr), h, ueber=(0.0, 0.0, 0.06, 0.0), rand=ra, w0=w0)
    for xc in (-0.95, 0.95):
        decke(m, schnee, Of, X_, Vf, Nf, (xc - 0.74, xc + 0.74, 0.0, vg0), h, ueber=(0.0, 0.0, 0.06, 0.0), rand=0.0,
              w0=w0)
        decke(m, schnee, Of, X_, Vf, Nf, (xc - 0.74, xc + 0.74, vg1, vr), h, rand=(0.0, 0.0, 0.03, 0.0), w0=w0)
        # Gaubendach
        lg = math.hypot(2.42, 0.51)
        dg, ng = V((0.0, 2.42 / lg, 0.51 / lg)), V((0.0, -0.51 / lg, 2.42 / lg))
        Og = V((xc, -3.62, 2.655)) + ng * 0.025
        decke(m, schnee, Og, X_, dg, ng, (-0.74, 0.74, 0.0, (-1.40 + 3.62) / dg.y), 0.06,
              ueber=(0.03, 0.03, 0.05, 0.0), rand=(0.03, 0.03, 0.03, 0.0))
    # hinten bis an die Rückkante (+4,0)
    decke(m, schnee, (0.0, 4.0, ZF - 4.0), X_, (0.0, -1.0, 1.0), (0.0, 1.0, 1.0), (-4.0, 4.0, 0.0, 4.0 * s2), h,
          ueber=(0.0, 0.0, 0.03, 0.0), rand=(0.05, 0.05, 0.0, 0.0), w0=w0)
    # Firstwulst über dem Firstrohr
    wulst(m, schnee, [(-0.24, ZF - 0.24 + 0.03), (0.0, ZF + 0.02), (0.24, ZF - 0.24 + 0.03)],
          [(-0.24, ZF - 0.24 + 0.13), (0.0, ZF + 0.16), (0.24, ZF - 0.24 + 0.13)], -4.0, 4.0)
    decke(m, schnee, (2.40, 0.35, 4.97), X_, Y_, Z_, (-0.29, 0.29, -0.29, 0.29), 0.06, ueber=0.02, rand=0.03)
    zapfen(m, eis, [(x, -4.22, 0.345, l_) for x, l_ in ((-3.50, 0.18), (-2.60, 0.10), (-1.00, 0.24), (0.40, 0.12),
                                                        (2.20, 0.20), (3.10, 0.09))])
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("schnee_plattenbau")
def schnee_plattenbau(m):
    """Schnee auf dem Flachdach des Plattenbaus, an der Attika angeweht, auf der Attika-Abdeckung, dem Aufbau und
    der Dachluke; Eiszapfen vorne an der Attika."""
    schnee, eis = schnee_mats()
    x1, y1, zf = 5.145, 4.745, 0.152

    def ring(e, z):
        return [(-x1 + e, -y1 + e, z), (x1 - e, -y1 + e, z), (x1 - e, y1 - e, z), (-x1 + e, y1 - e, z)]
    m.loft([ring(0.0, zf), ring(0.0, 0.31), ring(0.60, 0.25)], schnee, deckel=(True, True), glatt=50)
    za = 0.85
    decke(m, schnee, (0.0, 0.0, za), X_, Y_, Z_, (-5.40, 5.40, -5.03, -4.75), 0.06, ueber=(0.02, 0.02, 0.03, 0.02),
          rand=0.02)
    decke(m, schnee, (0.0, 0.0, za), X_, Y_, Z_, (-5.40, 5.40, 4.75, 5.0), 0.06, ueber=(0.02, 0.02, 0.02, 0.03),
          rand=0.02)
    for s in (-1, 1):
        a, b = sorted((s * 5.40, s * 5.15))
        ue = (0.03, 0.02, 0.0, 0.0) if s < 0 else (0.02, 0.03, 0.0, 0.0)
        decke(m, schnee, (0.0, 0.0, za), X_, Y_, Z_, (a, b, -4.75, 4.75), 0.06, ueber=ue, rand=(0.02, 0.02, 0.0, 0.0))
    decke(m, schnee, (0.0, 0.0, 1.56), X_, Y_, Z_, (-1.45, 1.45, 1.25, 3.95), 0.07, ueber=0.03, rand=0.04, fase=0.05)
    decke(m, schnee, (0.0, 0.0, 0.34), X_, Y_, Z_, (2.42, 3.18, -3.58, -2.82), 0.05, ueber=0.02, rand=0.03)
    zapfen(m, eis, [(x, -5.016, 0.802, l_) for x, l_ in ((-4.60, 0.14), (-2.00, 0.09), (0.80, 0.18), (3.50, 0.11),
                                                       (4.90, 0.07))])
    m.drehpunkt((0.0, 0.0, 0.0))


# ------------------------------------------------------------------------------
# Pfütze, Regenschirm, Lichterkette, Weihnachtsbaum
# ------------------------------------------------------------------------------

@modell("pfuetze")
def pfuetze(m):
    """Pfütze: unregelmäßiger Wasserspiegel, ein nasser dunkler Rand, drei Ringe von Regentropfen."""
    nass = M("stein", "#3d3c3a")
    wasser = M("glas", "#5b6f78")
    hell = M("glas", "#9fb2b9")
    n = 16

    def umriss(s):
        pts = []
        for k in range(n):
            w = 2 * math.pi * k / n
            f = 1.0 - 0.16 * (0.5 + 0.5 * math.sin(3.0 * w + 0.8)) - 0.07 * (0.5 + 0.5 * math.sin(5.0 * w + 2.1))
            pts.append((0.86 * s * f * math.cos(w), 0.60 * s * f * math.sin(w)))
        return pts
    aussen, innen = umriss(1.0), umriss(0.92)
    for k in range(n):
        j = (k + 1) % n
        m.poly([(*aussen[k], 0.0), (*aussen[j], 0.0), (*innen[j], 0.002), (*innen[k], 0.002)], nass, (0.0, 0.0, 1.0))
    teile.ebene(m, innen, wasser, "z", 0.003, 1)
    for (x, y), r in (((0.22, 0.08), 0.07), ((-0.30, -0.12), 0.05), ((0.02, -0.22), 0.04)):
        a, b = bau.kreis(r, 8, mitte=(x, y)), bau.kreis(r + 0.012, 8, mitte=(x, y))
        for k in range(8):
            j = (k + 1) % 8
            m.poly([(*a[k], 0.004), (*b[k], 0.004), (*b[j], 0.004), (*a[j], 0.004)], hell, (0.0, 0.0, 1.0))


@modell("regenschirm")
def regenschirm(m):
    """Aufgespannter Stockschirm: acht Bahnen mit gewelltem Rand, Speichen und Streben darunter, Holzgriff
    als Haken unten."""
    stoff = M("stoff", "#7a2e33")
    metall = M("metall", "#8f9497")
    holz = M("holz", "#4a3324")
    chrom = M("chrom", "#d5d8da")
    n, R0, za, zr, zs = 8, 0.50, 0.925, 0.70, 0.735
    apex = V((0.0, 0.0, za))

    def pol(r, w, z):
        return V((r * math.cos(w), r * math.sin(w), z))
    A = [pol(0.27, 2 * math.pi * k / n, 0.875) for k in range(n)]
    B = [pol(R0, 2 * math.pi * k / n, zr) for k in range(n)]
    S = [pol(0.465, 2 * math.pi * (k + 0.5) / n, zs) for k in range(n)]
    for k in range(n):
        j = (k + 1) % n
        for t in ((apex, A[k], A[j]), (A[k], B[k], S[k]), (A[k], S[k], A[j]), (A[j], S[k], B[j])):
            mt = (t[0] + t[1] + t[2]) / 3
            m.poly([tuple(p) for p in t], stoff, (mt.x, mt.y, 1.0))
            m.poly([tuple(p) for p in t], stoff, (-mt.x, -mt.y, -1.0))
    # Speichen und Streben (flache Streifen, von unten sichtbar), Laufring
    for k in range(n):
        w = 2 * math.pi * k / n
        q = V((-math.sin(w), math.cos(w), 0.0)) * 0.005
        p0, p1 = pol(0.015, w, za - 0.03), pol(R0 - 0.01, w, zr - 0.008)
        pm = pol(0.25, w, za - 0.03 + (zr - za) * 0.48 - 0.008)
        pr = pol(0.012, w, 0.60)
        for a, b in ((p0, p1), (pr, pm)):
            pts = [tuple(a - q), tuple(a + q), tuple(b + q), tuple(b - q)]
            m.poly(pts, metall, (0.0, 0.0, -1.0))
            m.poly(pts, metall, (0.0, 0.0, 1.0))
    m.zyl((0.0, 0.0, 0.11), (0.0, 0.0, za + 0.005), 0.008, 5, metall, deckel=(False, False), glatt=None)
    m.zyl((0.0, 0.0, 0.58), (0.0, 0.0, 0.62), 0.014, 6, metall, glatt=None)
    m.zyl((0.0, 0.0, za), (0.0, 0.0, za + 0.028), 0.008, 4, chrom, r1=0.002, deckel=(False, False), glatt=None)
    m.rohr([(0.0, 0.0, 0.135), (0.0, 0.0, 0.05), (0.012, 0.0, 0.022), (0.040, 0.0, 0.014), (0.068, 0.0, 0.024),
            (0.080, 0.0, 0.052)], 0.014, 5, holz, deckel=(True, True), glatt=None)
    auf_boden(m)


@modell("lichterkette")
def lichterkette(m):
    """Lichterkette in zwei Bögen: dünnes Kabel, an jeder Fassung eine bunte Birne."""
    kabel = M("plastik", "#2a2c2e")
    farben = [M("leuchtend", c, emit=1.8) for c in ("#ffd27a", "#ff7a5c", "#7fdc8a", "#7fb0ff")]
    oben, unten = 0.50, 0.095

    def z_kabel(x):                      # zwei Durchhänge: x −2 … 0 und 0 … +2
        t = (x + 2.0) / 2.0 if x <= 0.0 else x / 2.0
        return oben - (oben - unten) * (1.0 - (2.0 * t - 1.0) ** 2)
    for x0 in (-2.0, 0.0):
        pfad = [(x0 + 2.0 * i / 8, 0.0, z_kabel(x0 + 2.0 * i / 8)) for i in range(9)]
        m.sweep(pfad, bau.kreis(0.005, 3), kabel, glatt=None)
    for i in range(18):
        x = -1.89 + i * (3.78 / 17)
        zc = z_kabel(x)
        m.zyl((x, 0.0, zc - 0.004), (x, 0.0, zc - 0.026), 0.009, 3, kabel, deckel=(False, True), glatt=None)
        m.kugel((x, 0.0, zc - 0.054), 0.026, 4, 2, farben[i % 4], rz=0.030, glatt=None, w0=0.0)
    auf_boden(m)


@modell("weihnachtsbaum")
def weihnachtsbaum(m):
    """Großer Weihnachtsbaum für den Marktplatz: Holzkasten als Ständer, acht Zweigstufen, rote und goldene
    Kugeln, warmweiße Lichter, leuchtender Stern auf der Spitze."""
    gruen = M("pflanze", "#24402f")
    gruen2 = M("pflanze", "#2e5038")
    holz = M("holz", "#7b5a3a")
    rot = M("lack", "#a8262b")
    gold = M("gold", "#d4a937")
    licht = M("leuchtend", "#ffd98a", emit=1.8)
    m.quader((-0.42, -0.42, 0.0), (0.42, 0.42, 0.40), holz, fase=0.025, kanten="+z")
    for s in (("-y", -0.421), ("+y", 0.421), ("-x", -0.421), ("+x", 0.421)):     # rotes Band mit Goldkante
        m.rf(s[0], s[1], (-0.40, 0.40), (0.16, 0.24), rot)
        m.rf(s[0], s[1] * 1.002, (-0.40, 0.40), (0.235, 0.25), gold)
    m.dreh([(0.13, 0.40), (0.11, 1.0)], 6, holz, glatt=None)
    stufen = [(0.75, 2.10, 1.60), (1.35, 2.65, 1.42), (1.95, 3.20, 1.22), (2.55, 3.75, 1.02), (3.10, 4.25, 0.82),
              (3.65, 4.75, 0.62), (4.15, 5.20, 0.44), (4.60, 5.50, 0.26)]
    n = 9
    for i, (z0, z1, r) in enumerate(stufen):
        dreh = 0.23 * i
        _tannen_stufe(m, z0, z1, r, n, gruen if i % 2 == 0 else gruen2, dreh=dreh)
        if i < 7:                                          # Kugeln an den Zweigspitzen
            for j in range(0, n, 2 if i < 3 else 3):
                w = 2 * math.pi * j / n + dreh
                rk = 0.10 if i < 4 else 0.08
                m.kugel((0.95 * r * math.cos(w), 0.95 * r * math.sin(w), z0 - rk - 0.01), rk, 5, 3,
                        rot if (i + j) % 2 == 0 else gold, glatt=None)
        for j in ((0, 1, 3, 4, 6, 7) if i < 6 else (0, 3, 6)):   # Lichter in den Lücken zwischen den Spitzen
            w = 2 * math.pi * (j + 0.5) / n + dreh
            m.kugel((0.80 * r * math.cos(w), 0.80 * r * math.sin(w), z0 + 0.10 * r - 0.01), 0.03, 4, 2, licht,
                    rz=0.04, glatt=None)
    # Stern: zwei gekreuzte, nach vorne und hinten zugespitzte Sterne
    zc, ra, ri = 5.56, 0.24, 0.10
    for dreh in (0.0, 90.0):
        with m.trafo(bau.T(0.0, 0.0, zc) @ bau.R(dreh, 'Z')):
            rand = [((ra if k % 2 == 0 else ri) * math.sin(math.pi * k / 5), 0.0,
                     (ra if k % 2 == 0 else ri) * math.cos(math.pi * k / 5)) for k in range(10)]
            punkte = rand + [(0.0, -0.05, 0.0), (0.0, 0.05, 0.0)]
            fl = []
            for k in range(10):
                j = (k + 1) % 10
                fl.append([k, j, 10])
                fl.append([j, k, 11])
            netz_aussen(m, punkte, fl, licht, innen=(0.0, 0.0, 0.0))
    m.zyl((0.0, 0.0, 5.40), (0.0, 0.0, 5.48), 0.02, 5, gold, glatt=None)
