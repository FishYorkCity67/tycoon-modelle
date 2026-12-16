# -*- coding: utf-8 -*-
"""
Byte Tycoon – Zubereitung (Prompt 2, Punkt 3): Waffelstand, 3D-Druck, Café → models_zubereitung.json.

Handwerkzeuge (Art „werkzeug“): Ursprung im Griffpunkt (Mitte des Griffs, wo die Faust sitzt), so wie sie
auf dem Tisch liegen oder stehen (+Z oben); das Arbeitsende zeigt nach −Y. Alles andere: Ursprung unten in
der Mitte. teig_1/2/3 haben denselben Ursprung wie teigschuessel und liegen genau darin.
Aufgesetzte Flächen (Aufdrucke, Klebeband) liegen mindestens 1 mm vor ihrer Unterlage (mm-Raster im Export).
"""
import math

import bau
import teile
from bau import modell, T, R
import modelle_zubehoer as zub

EDELSTAHL = "#c3c6c8"
CHROM = "#d5d8da"
PAPPE = "#b08a5a"
SCHWARZ = "#24262a"


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


def auf_boden(m):
    """Unterkante auf z = 0 legen."""
    z0 = min(v.co.z for v in m.bm.verts)
    m.verschieben((0.0, 0.0, -z0))


def band_uv(m, reihen, mat, us, vs, glatt=60):
    """Weiches Viereck-Band mit festen UV: reihen = Punktreihen (unten → oben), Punkte jeder Reihe gegen den
    Uhrzeigersinn von oben; us = u je Spalte, vs = v je Reihe."""
    tb, gl, fl, uvl = m._neu()
    V_ = [[tb.verts.new(p) for p in r] for r in reihen]
    fl_uv = []
    for j in range(len(V_) - 1):
        for k in range(len(V_[j]) - 1):
            f = tb.faces.new((V_[j][k], V_[j][k + 1], V_[j + 1][k + 1], V_[j + 1][k]))
            fl_uv.append((f, ((us[k], vs[j]), (us[k + 1], vs[j]), (us[k + 1], vs[j + 1]), (us[k], vs[j + 1]))))
    m._faces_setzen(tb, [f for f, _ in fl_uv], mat, None, glatt)
    for f, uvs in fl_uv:
        f[fl] = 1
        for lp, uv in zip(f.loops, uvs):
            lp[uvl].uv = uv
    m._glaetten(tb, glatt)
    m._uebernehmen(tb, None)


def lage_y(x=0.0, y=0.0, z=0.0):
    """Matrix: lokale Z-Achse (Drehkörper) liegt längs +Y, Anfang in (x, y, z)."""
    return T(x, y, z) @ R(-90, 'X')


def scheibe(m, mitte, r, seg, mat, richtung):
    """Flache Kreisscheibe mit Normale richtung (nur ±Y)."""
    x, y, z = mitte
    pts = [(x + r * math.cos(2 * math.pi * k / seg), y, z + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    m.poly(pts, mat, richtung)


# ==============================================================================
# Waffelstand: Werkzeuge
# ==============================================================================

@modell("schneebesen")
def schneebesen(m):
    stahl = M("metall", EDELSTAHL)
    griff = M("plastik", "#2b2a28")
    zc = 0.032                                   # Achse so hoch, dass der Drahtkopf auf dem Tisch liegt
    prof = [(0.0, 0.0), (0.0085, 0.0), (0.0115, 0.008), (0.0125, 0.05), (0.0135, 0.10), (0.0105, 0.117),
            (0.0, 0.12)]
    m.dreh(prof, 8, griff, M=lage_y(0, 0.03, zc), glatt=60,
           mats=[stahl, stahl, griff, griff, griff, griff])
    halb = [(0.009, 0.035), (0.020, -0.02), (0.030, -0.085), (0.0295, -0.125), (0.016, -0.147), (0.0, -0.152)]
    for k in range(4):
        w = math.radians(45 * k + 22.5)
        c, s = math.cos(w), math.sin(w)
        pfad = [(r * c, y, zc + r * s) for r, y in halb] + [(-r * c, y, zc - r * s) for r, y in reversed(halb[:-1])]
        m.rohr(pfad, 0.0019, 3, stahl, glatt=70)
    m.drehpunkt((0.0, 0.09, zc))


@modell("kelle")
def kelle(m):
    stahl = M("metall", EDELSTAHL)
    yk = -0.12
    prof = [(0.0, 0.0), (0.016, 0.001), (0.030, 0.008), (0.038, 0.02), (0.040, 0.034), (0.038, 0.0352),
            (0.0365, 0.0215), (0.0285, 0.0095), (0.015, 0.003), (0.0, 0.0025)]
    m.dreh(prof, 12, stahl, M=T(0, yk, 0), glatt=60, w0=0.0)
    pfad = [(0.0, yk + 0.036, 0.032), (0.0, -0.04, 0.05), (0.0, 0.06, 0.068), (0.0, 0.15, 0.08), (0.0, 0.16, 0.074)]
    m.sweep(pfad, bau.rechteck(-0.0016, -0.0065, 0.0016, 0.0065), stahl, normale=(1, 0, 0), glatt=None)
    m.drehpunkt((0.0, 0.10, 0.074))


@modell("puderzucker_streuer")
def puderzucker_streuer(m):
    stahl = M("metall", EDELSTAHL)
    loch = M("metall", "#3a3836")
    prof = [(0.0, 0.0), (0.030, 0.0), (0.0325, 0.003), (0.0325, 0.085), (0.0312, 0.0875), (0.0325, 0.09),
            (0.0325, 0.10), (0.029, 0.109), (0.021, 0.1155), (0.011, 0.1192), (0.0, 0.12)]
    m.dreh(prof, 14, stahl, glatt=45)
    for k in range(7):
        x, y = (0.0, 0.0) if k == 0 else (0.0085 * math.cos(k * math.pi / 3), 0.0085 * math.sin(k * math.pi / 3))
        m.rf("+z", 0.121, (x - 0.0015, x + 0.0015), (y - 0.0015, y + 0.0015), loch)
    m.drehpunkt((0.0, 0.0, 0.045))


@modell("schoko_flasche")
def schoko_flasche(m):
    braun = M("plastik", "#4a2a1a")
    deckel = M("plastik", "#efe9dc")
    etikett = M("plastik", "#c49b3d")
    prof = [(0.0, 0.0), (0.026, 0.0), (0.030, 0.005), (0.030, 0.05), (0.030, 0.11), (0.030, 0.14), (0.026, 0.152),
            (0.019, 0.156), (0.021, 0.157), (0.021, 0.172), (0.016, 0.176), (0.007, 0.188), (0.0025, 0.2), (0.0, 0.2)]
    mats = [braun, braun, braun, etikett, braun, braun, braun, deckel, deckel, deckel, deckel, deckel, deckel]
    m.dreh(prof, 12, braun, mats=mats, glatt=45)
    m.drehpunkt((0.0, 0.0, 0.08))


@modell("sahne_dose")
def sahne_dose(m):
    dose = M("lack", "#ebe7de")
    band = M("lack", "#3565a3")
    kopf = M("plastik", "#f6f4ee")
    alu = M("metall", "#b8bbbd")
    prof = [(0.0, 0.0), (0.029, 0.0), (0.0325, 0.004), (0.0325, 0.05), (0.0325, 0.12), (0.0325, 0.155),
            (0.029, 0.164), (0.019, 0.172), (0.013, 0.175), (0.0065, 0.178), (0.0045, 0.183), (0.0075, 0.19),
            (0.0085, 0.207), (0.004, 0.22), (0.0, 0.22)]
    mats = [alu, alu, dose, band, dose, alu, alu, alu, alu, kopf, kopf, kopf, kopf, kopf]
    m.dreh(prof, 12, dose, mats=mats, glatt=45)
    m.drehpunkt((0.0, 0.0, 0.09))


# ==============================================================================
# Waffelstand: Schüssel und Teig
# ==============================================================================

SCHUESSEL_INNEN = [(0.0, 0.002), (0.07, 0.002), (0.0915, 0.008), (0.1175, 0.038), (0.1325, 0.081), (0.1385, 0.13)]


def r_innen(z):
    """Innenradius der Teigschüssel auf Höhe z."""
    pts = SCHUESSEL_INNEN[1:]
    if z <= pts[0][1]:
        return pts[0][0]
    for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return pts[-1][0]


@modell("teigschuessel")
def teigschuessel(m):
    stahl = M("metall", EDELSTAHL)
    aussen = [(0.0, 0.0), (0.07, 0.0), (0.093, 0.006), (0.119, 0.036), (0.134, 0.08), (0.140, 0.127), (0.1405, 0.13)]
    innen = list(reversed(SCHUESSEL_INNEN))
    m.dreh(aussen + innen, 16, stahl, glatt=50, w0=0.0)


def _teig_koerper(m, z_oben, mat, mitte=None, seg=16):
    """Teigmasse bis z_oben, an der Schüsselwand (1,5 mm Abstand) und am Boden anliegend."""
    rz = r_innen(z_oben) - 0.0015
    prof = [(0.0, 0.003), (0.0685, 0.003), (r_innen(0.008) - 0.0015, 0.008), (rz, z_oben)]
    if mitte:
        prof += mitte
    else:
        prof.append((0.0, z_oben))
    m.dreh(prof, seg, mat, glatt=55, w0=0.0)
    return rz


@modell("teig_1")
def teig_1(m):
    milch = M("essen", "#eef0eb")
    mehl = M("essen", "#f3e9d2")
    eigelb = M("essen", "#eba32a")
    zm = 0.028
    _teig_koerper(m, zm, milch)
    m.dreh([(0.062, zm - 0.003), (0.046, zm + 0.012), (0.026, zm + 0.027), (0.009, zm + 0.033), (0.0, zm + 0.034)],
           10, mehl, M=T(-0.012, 0.01, 0), glatt=60)
    for x, y in ((0.072, -0.03), (0.05, 0.06)):
        m.kugel((x, y, zm), 0.016, 8, 4, eigelb, rz=0.009, glatt=80)


@modell("teig_2")
def teig_2(m):
    teig = M("essen", "#ecd39a")
    mehl = M("essen", "#f1e2b8")
    z0 = 0.042
    R_ = r_innen(z0) - 0.0015
    n = 16
    radien = [0.25, 0.5, 0.75, 1.0]

    def z(r, w):
        f = r / R_
        return (z0 + (0.0045 * math.sin(3 * w + 9 * f) + 0.0025 * math.cos(7 * w - 11 * f)) * (1 - f ** 4)
                + 0.004 * (1 - f ** 2))

    pts = [(0.0, 0.0, z(0.0, 0.0))]
    for fr in radien:
        r = fr * R_
        for k in range(n):
            w = 2 * math.pi * k / n
            pts.append((r * math.cos(w), r * math.sin(w), z(r, w)))
    r8 = r_innen(0.008) - 0.0015
    for r, zz in ((r8, 0.008), (0.0685, 0.003)):
        for k in range(n):
            w = 2 * math.pi * k / n
            pts.append((r * math.cos(w), r * math.sin(w), zz))
    pts.append((0.0, 0.0, 0.003))

    def ri(j, k):
        return 1 + j * n + (k % n)

    flaechen, mats = [], []
    for k in range(n):
        flaechen.append([0, ri(0, k), ri(0, k + 1)])
        mats.append(teig)
    for j in range(len(radien) - 1):
        for k in range(n):
            flaechen.append([ri(j, k), ri(j + 1, k), ri(j + 1, k + 1), ri(j, k + 1)])
            w = 2 * math.pi * (k + 0.5) / n
            mats.append(mehl if math.sin(2 * w + 3.0 * j) > 0.55 and j < 2 else teig)
    j0 = len(radien) - 1
    for j in (j0, j0 + 1):
        for k in range(n):
            flaechen.append([ri(j + 1, k), ri(j + 1, k + 1), ri(j, k + 1), ri(j, k)])
            mats.append(teig)
    mitte = len(pts) - 1
    for k in range(n):
        flaechen.append([mitte, ri(j0 + 2, k + 1), ri(j0 + 2, k)])
        mats.append(teig)
    m.netz(pts, flaechen, mats, glatt=60)


@modell("teig_3")
def teig_3(m):
    teig = M("essen", "#e3be6e")
    spur = M("essen", "#efd594")
    z0 = 0.052
    _teig_koerper(m, z0, teig, mitte=[(0.07, z0 + 0.001), (0.0, z0 + 0.0022)])
    pfad = []
    for i in range(17):
        t = i / 16
        w = 3.6 * math.pi * t
        r = 0.018 + 0.075 * t
        zz = z0 + 0.0022 * (1 - (r / 0.12) ** 2) + 0.0008
        pfad.append((r * math.cos(w), r * math.sin(w), zz))
    m.rohr(pfad, 0.0026, 3, spur, glatt=70, start_oben=(0, 0, 1))


# ==============================================================================
# Waffelstand: Zutaten und Verpackung
# ==============================================================================

@modell("mehltuete")
def mehltuete(m):
    papier = M("plastik", "#efe9dc")
    blau = M("lack", "#2f5c9a")
    gelb = M("lack", "#dcb43c")
    b, t = 0.055, 0.033
    ringe = [bau.ring(-b + 0.002, -t + 0.002, b - 0.002, t - 0.002, 0.004, 0.0, 1),
             bau.ring(-b, -t, b, t, 0.005, 0.006, 1),
             bau.ring(-b - 0.001, -t - 0.0015, b + 0.001, t + 0.0015, 0.006, 0.075, 1),
             bau.ring(-b, -t, b, t, 0.005, 0.145, 1),
             bau.ring(-b, -0.005, b, 0.005, 0.003, 0.162, 1)]
    m.loft(ringe, papier, deckel=(True, True), glatt=40)
    m.quader((-b, -0.004, 0.158), (b, 0.004, 0.17), papier, ohne="-z")
    for sg in (-1, 1):
        s = "+y" if sg > 0 else "-y"
        m.rf(s, sg * (t + 0.0025), (-b + 0.005, b - 0.005), (0.03, 0.105), blau)
        m.rf(s, sg * (t + 0.0035), (-0.026, 0.026), (0.048, 0.088), gelb)
    auf_boden(m)


@modell("ei")
def ei(m):
    schale = M("essen", "#dcb88f")
    prof = [(0.0, 0.0), (0.012, 0.004), (0.019, 0.012), (0.022, 0.024), (0.0205, 0.036), (0.016, 0.046),
            (0.0095, 0.053), (0.0, 0.058)]
    m.dreh(prof, 10, schale, M=lage_y(0, -0.029, 0.022), glatt=80)
    auf_boden(m)


def _schale_offen(m, x0, y0, x1, y1, h, d, mat, boden_z):
    """Offene Pappschale: vier Wände (Dicke d) mit Innenseiten, Rand oben, Boden innen auf boden_z."""
    m.quader((x0, y0, 0.0), (x1, y1, h), mat, ohne="+z")
    xi0, yi0, xi1, yi1 = x0 + d, y0 + d, x1 - d, y1 - d
    m.rf("+y", yi0, (xi0, xi1), (boden_z, h), mat)
    m.rf("-y", yi1, (xi0, xi1), (boden_z, h), mat)
    m.rf("+x", xi0, (yi0, yi1), (boden_z, h), mat)
    m.rf("-x", xi1, (yi0, yi1), (boden_z, h), mat)
    m.rf("+z", boden_z, (xi0, xi1), (yi0, yi1), mat)
    m.rf("+z", h, (x0, x1), (y0, yi0), mat)
    m.rf("+z", h, (x0, x1), (yi1, y1), mat)
    m.rf("+z", h, (x0, xi0), (yi0, yi1), mat)
    m.rf("+z", h, (xi1, x1), (yi0, yi1), mat)


@modell("eierkarton")
def eierkarton(m):
    pappe = M("stoff", "#c4bba8")
    schale = M("essen", "#dcb88f")
    a, b = 0.0775, 0.0525
    _schale_offen(m, -a, -b, a, b, 0.04, 0.002, pappe, 0.02)
    # Deckel: um 180° nach hinten aufgeklappt, liegt umgedreht (offen nach oben) hinter dem Unterteil
    _schale_offen(m, -a, b, a, 3 * b, 0.03, 0.002, pappe, 0.004)
    prof = [(0.020, 0.016), (0.022, 0.03), (0.018, 0.05), (0.0095, 0.064), (0.0, 0.072)]
    for x in (-0.05, 0.0, 0.05):
        for y in (-0.025, 0.025):
            m.dreh(prof, 7, schale, M=T(x, y, 0), glatt=80)
    auf_boden(m)


@modell("milchtuete")
def milchtuete(m):
    weiss = M("plastik", "#f2f0ea")
    blau = M("lack", "#3565a3")
    kappe = M("plastik", "#2f5c9a")
    a, h, g = 0.035, 0.198, 0.233
    m.quader((-a, -a, 0.0), (a, a, h), weiss, ohne="+z")
    m.netz([(-a, -a, h), (a, -a, h), (a, 0.0, g), (-a, 0.0, g)], [[0, 1, 2, 3]], weiss)
    m.netz([(a, a, h), (-a, a, h), (-a, 0.0, g), (a, 0.0, g)], [[0, 1, 2, 3]], weiss)
    m.netz([(a, -a, h), (a, a, h), (a, 0.0, g)], [[0, 1, 2]], weiss)
    m.netz([(-a, a, h), (-a, -a, h), (-a, 0.0, g)], [[0, 1, 2]], weiss)
    m.quader((-a, -0.0025, g - 0.003), (a, 0.0025, 0.245), weiss, ohne="-z")
    for s, y in (("-y", -a - 0.001), ("+y", a + 0.001)):
        m.rf(s, y, (-a, a), (0.03, 0.15), blau)
    for s, x in (("-x", -a - 0.001), ("+x", a + 0.001)):
        m.rf(s, x, (-a, a), (0.03, 0.15), blau)
    n = (0.0, -math.sqrt(0.5), math.sqrt(0.5))
    p0 = (0.012, -0.0165, h + 0.0185)
    p1 = tuple(p0[i] + n[i] * 0.013 for i in range(3))
    m.zyl(p0, p1, 0.011, 10, kappe)


@modell("zuckertuete")
def zuckertuete(m):
    papier = M("plastik", "#f4f2ec")
    rot = M("lack", "#b3392f")
    b, t, h = 0.0475, 0.030, 0.155
    m.quader((-b, -t, 0.0), (b, t, h), papier, fase=0.002, kanten="z")
    m.quader((-b + 0.002, -0.004, h), (b - 0.002, 0.004, 0.165), papier, ohne="-z")
    for s, y in (("-y", -t - 0.001), ("+y", t + 0.001)):
        m.rf(s, y, (-b + 0.002, b - 0.002), (0.02, 0.075), rot)
    for s, x in (("-x", -b - 0.001), ("+x", b + 0.001)):
        m.rf(s, x, (-t + 0.002, t - 0.002), (0.02, 0.075), rot)


@modell("waffel_teig")
def waffel_teig(m):
    teig = M("essen", "#efd598")
    blase = M("essen", "#f7e7bd")
    m.kissen(-0.055, -0.085, 0.055, 0.085, 0.0, 0.0095, 0.02, teig, seg=2, wulst=0.001, kuppel=0.0015, boden=True)
    for x, y in ((-0.02, -0.04), (0.025, -0.01), (-0.01, 0.03), (0.02, 0.055), (0.03, -0.06)):
        m.zyl((x, y, 0.0102), (x, y, 0.0115), 0.004, 6, blase, deckel=(False, True))
    auf_boden(m)


@modell("waffel_verbrannt")
def waffel_verbrannt(m):
    zub.waffel_basis(m, teig_farbe="#3b2516", rippe_farbe="#553524")
    kohle = M("essen", "#17110d")
    for (cx, cy), r, sd in (((-0.02, -0.05), 0.022, 1), ((0.025, 0.03), 0.026, 2), ((-0.015, 0.06), 0.016, 3)):
        pts = teile.fleck((cx, cy), r, 7, sd, 0.3)
        m.poly([(x, y, zub.WAFFEL_H + 0.001) for x, y in pts], kohle, (0, 0, 1))


@modell("erdbeerschale")
def erdbeerschale(m):
    gruen = M("plastik", "#4f8f3f")
    beere = M("essen", "#c42f2f")
    ringe = [bau.ring(-0.072, -0.047, 0.072, 0.047, 0.01, 0.0, 1),
             bau.ring(-0.08, -0.055, 0.08, 0.055, 0.012, 0.06, 1),
             bau.ring(-0.0785, -0.0535, 0.0785, 0.0535, 0.0105, 0.06, 1),
             bau.ring(-0.0705, -0.0455, 0.0705, 0.0455, 0.0085, 0.002, 1)]
    m.loft(ringe, gruen, deckel=(True, True), glatt=None)
    prof = [(0.0, -0.016), (0.011, -0.013), (0.012, -0.003), (0.0065, 0.010), (0.0, 0.017)]
    lagen = [(-0.05, -0.025, 0.052, 20, 70), (-0.015, -0.03, 0.055, 160, 80), (0.025, -0.022, 0.053, 60, 100),
             (0.055, -0.015, 0.05, -30, 75), (-0.045, 0.02, 0.053, 110, 95), (-0.005, 0.015, 0.064, 30, 60),
             (0.035, 0.02, 0.055, 200, 85), (0.008, -0.008, 0.066, -100, 70)]
    for x, y, z, rz, rx in lagen:
        m.dreh(prof, 5, beere, M=T(x, y, z) @ R(rz, 'Z') @ R(rx, 'X'), glatt=70)
    auf_boden(m)


def _erdbeere(m, beere, blatt, M_):
    """Erdbeere im lokalen Raum: Kelch bei z = 0, Spitze bei z = 0,034."""
    prof = [(0.0, 0.0), (0.009, 0.0015), (0.0125, 0.008), (0.012, 0.016), (0.0085, 0.025), (0.0035, 0.031),
            (0.0, 0.034)]
    m.dreh(prof, 8, beere, M=M_, glatt=70)
    with m.trafo(M_):
        for k in range(5):
            w = 2 * math.pi * k / 5
            c, s = math.cos(w), math.sin(w)
            pts = [(0.0025 * -s, 0.0025 * c, -0.0005), (0.0125 * c, 0.0125 * s, 0.0035),
                   (0.0025 * s, -0.0025 * c, -0.0005)]
            m.poly(pts, blatt, (0, 0, -1))
            m.poly(pts, blatt, (0, 0, 1))
        m.zyl((0.0, 0.0, 0.0), (0.0, 0.0, -0.006), 0.0013, 4, blatt)


@modell("erdbeere")
def erdbeere(m):
    beere = M("essen", "#c42f2f")
    blatt = M("pflanze", "#4f7a3d")
    _erdbeere(m, beere, blatt, T(0, 0.017, 0.0125) @ R(90, 'X'))
    auf_boden(m)


@modell("pappschale")
def pappschale(m):
    pappe = M("holz", "#c9b28a")
    rand = M("lack", "#b3392f")
    ringe = [bau.ring(-0.05, -0.08, 0.05, 0.08, 0.012, 0.0, 2),
             bau.ring(-0.065, -0.095, 0.065, 0.095, 0.016, 0.03, 2),
             bau.ring(-0.0638, -0.0938, 0.0638, 0.0938, 0.0148, 0.03, 2),
             bau.ring(-0.0488, -0.0788, 0.0488, 0.0788, 0.0108, 0.0015, 2)]
    m.loft(ringe, pappe, deckel=(True, True), glatt=35, mats=[pappe, rand, pappe])


@modell("limo_flasche")
def limo_flasche(m):
    glas = bau.material("glas", "#8fbf95", alpha=0.45)
    limo = M("essen", "#e0862c")
    kronkorken = M("metall", "#b8322c")
    etikett = M("schild", "#f2ede0")
    prof = [(0.0, 0.001), (0.026, 0.0), (0.031, 0.004), (0.031, 0.125), (0.028, 0.15), (0.018, 0.172),
            (0.0135, 0.185), (0.0135, 0.2), (0.0145, 0.203), (0.0148, 0.212), (0.012, 0.215), (0.0, 0.215)]
    mats = [glas] * 8 + [kronkorken] * 3
    m.dreh(prof, 12, glas, mats=mats, glatt=50, w0=0.0)
    m.dreh([(0.0, 0.004), (0.0285, 0.006), (0.0285, 0.125), (0.026, 0.148), (0.0165, 0.165), (0.0, 0.165)], 10,
           limo, glatt=50)
    seg = 14
    r = 0.0322
    reihen = []
    for z in (0.045, 0.105):
        reihen.append([(r * math.cos(math.pi / 2 + 2 * math.pi * k / seg),
                        r * math.sin(math.pi / 2 + 2 * math.pi * k / seg), z) for k in range(seg + 1)])
    band_uv(m, reihen, etikett, [k / seg for k in range(seg + 1)], [0.0, 1.0])


@modell("treteimer")
def treteimer(m):
    stahl = M("metall", EDELSTAHL)
    schwarz = M("plastik", SCHWARZ)
    prof = [(0.0, 0.0), (0.125, 0.0), (0.13, 0.004), (0.13, 0.02), (0.13, 0.36), (0.132, 0.362), (0.132, 0.372),
            (0.12, 0.388), (0.08, 0.397), (0.0, 0.40)]
    mats = [schwarz, schwarz, schwarz, stahl, stahl, stahl, stahl, stahl, stahl]
    m.dreh(prof, 16, stahl, mats=mats, glatt=40, w0=0.0)
    m.quader((-0.04, -0.18, 0.005), (0.04, -0.125, 0.02), schwarz, ohne="+y")
    m.quader((-0.03, 0.125, 0.355), (0.03, 0.142, 0.38), schwarz, ohne="-y")


# ==============================================================================
# 3D-Druck
# ==============================================================================

@modell("spachtel")
def spachtel(m):
    griff = M("plastik", "#d27935")
    stahl = M("metall", EDELSTAHL)
    m.quader((-0.015, 0.004, 0.0), (0.015, 0.13, 0.022), griff, fase=0.006, kanten="y")
    m.quader((-0.0165, -0.008, 0.003), (0.0165, 0.006, 0.019), stahl, fase=0.003, kanten="y")
    ringe = [[(-0.014, -0.006, 0.010), (0.014, -0.006, 0.010), (0.014, -0.006, 0.0122), (-0.014, -0.006, 0.0122)],
             [(-0.025, -0.07, 0.0), (0.025, -0.07, 0.0), (0.025, -0.07, 0.001), (-0.025, -0.07, 0.001)]]
    m.loft(ringe, stahl, deckel=(True, True), glatt=None)
    m.drehpunkt((0.0, 0.067, 0.011))


@modell("klebeband_roller")
def klebeband_roller(m):
    rot = M("plastik", "#b3392f")
    band = M("plastik", "#c9a46a")
    pappe = M("holz", PAPPE)
    schwarz = M("plastik", SCHWARZ)
    stahl = M("metall", EDELSTAHL)
    yr = -0.03
    # Seitenplatte (unten): Kreis um die Rolle, zum Griff hin verlängert
    umriss = [(0.048 * math.cos(math.radians(a)), yr + 0.048 * math.sin(math.radians(a)))
              for a in (120, 150, 180, 210, 240, 270, 300, 330, 0, 30, 60)]
    umriss += [(0.016, 0.03), (-0.016, 0.03)]
    m.loft([[(x, y, 0.0) for x, y in umriss], [(x, y, 0.005) for x, y in umriss]], rot, deckel=(True, True),
           glatt=None)
    prof = [(0.035, 0.006), (0.045, 0.006), (0.045, 0.056), (0.038, 0.056), (0.035, 0.056), (0.035, 0.006)]
    m.dreh(prof, 14, band, M=T(0, yr, 0), mats=[band, band, band, pappe, pappe], glatt=40)
    m.zyl((0, yr, 0.005), (0, yr, 0.058), 0.033, 10, rot, deckel=(False, True))
    m.quader((-0.012, 0.012, 0.0), (0.012, 0.065, 0.026), schwarz, fase=0.006, kanten="y")
    # Abreißkante vorne
    m.quader((-0.03, yr - 0.056, 0.0), (0.03, yr - 0.05, 0.056), rot, ohne="-z")
    m.quader((-0.03, yr - 0.058, 0.044), (0.03, yr - 0.056, 0.056), stahl)
    m.drehpunkt((0.0, 0.04, 0.013))


@modell("stuetzen")
def stuetzen(m):
    weiss = M("plastik", "#e3e0d8")
    rest = M("plastik", "#d27935")
    m.quader((-0.03, -0.03, 0.0), (0.03, 0.03, 0.002), weiss)
    pos = (-0.0225, -0.0075, 0.0075, 0.0225)
    for x in pos:
        for y in pos:
            m.quader((x - 0.0015, y - 0.0015, 0.002), (x + 0.0015, y + 0.0015, 0.037), weiss, ohne="-z +z")
    for y in (-0.0075, 0.0075):
        m.quader((-0.0225, y - 0.0005, 0.002), (0.0225, y + 0.0005, 0.03), weiss, ohne="-z")
    for y in pos:
        m.quader((-0.03, y - 0.0015, 0.037), (0.03, y + 0.0015, 0.04), rest, ohne="-z")


def _karton_pfeile(m, mat, y, z0):
    """Zwei „Oben“-Pfeile auf die Vorderseite (−Y)."""
    for dx in (-0.025, 0.025):
        pts = [(dx - 0.006, z0), (dx + 0.006, z0), (dx + 0.006, z0 + 0.02), (dx + 0.014, z0 + 0.02), (dx, z0 + 0.035),
               (dx - 0.014, z0 + 0.02), (dx - 0.006, z0 + 0.02)]
        m.poly([(x, y, z) for x, z in pts], mat, (0, -1, 0))


@modell("karton_offen")
def karton_offen(m):
    pappe = M("holz", PAPPE)
    druck = M("lack", "#32302d")
    a, b, h, d, k = 0.15, 0.10, 0.15, 0.004, 0.10
    m.quader((-a, -b, 0.0), (a, b, d), pappe)
    m.quader((-a, -b, 0.0), (a, -b + d, h), pappe, ohne="-z")
    m.quader((-a, b - d, 0.0), (a, b, h), pappe, ohne="-z")
    m.quader((-a, -b + d, 0.0), (-a + d, b - d, h), pappe, ohne="-z -y +y")
    m.quader((a - d, -b + d, 0.0), (a, b - d, h), pappe, ohne="-z -y +y")
    w = 20
    m.quader((-a, 0.0, 0.0), (a, d, k), pappe, M=T(0, -b, h) @ R(w, 'X'))
    m.quader((-a, -d, 0.0), (a, 0.0, k), pappe, M=T(0, b, h) @ R(-w, 'X'))
    m.quader((0.0, -b, 0.0), (d, b, k), pappe, M=T(-a, 0, h) @ R(-w, 'Y'))
    m.quader((-d, -b, 0.0), (0.0, b, k), pappe, M=T(a, 0, h) @ R(w, 'Y'))
    _karton_pfeile(m, druck, -b - 0.001, 0.08)


@modell("karton_zu")
def karton_zu(m):
    pappe = M("holz", PAPPE)
    band = M("plastik", "#c9a46a")
    druck = M("lack", "#32302d")
    a, b, h = 0.15, 0.10, 0.15
    m.quader((-a, -b, 0.0), (a, b, h - 0.001), pappe, fase=0.002)
    m.rf("+z", h, (-a + 0.002, a - 0.002), (-0.025, 0.025), band)
    for s, x in (("-x", -a - 0.001), ("+x", a + 0.001)):
        m.rf(s, x, (-0.025, 0.025), (h - 0.05, h - 0.002), band)
    _karton_pfeile(m, druck, -b - 0.001, 0.08)


@modell("versandetikett")
def versandetikett(m):
    papier = M("plastik", "#f6f4ee")
    schild = M("schild", "#f6f4ee")
    a, b = 0.05, 0.075
    m.quader((-a, -b, 0.0), (a, b, 0.001), papier, ohne="+z")
    m.flaeche([(-a, -b, 0.001), (a, -b, 0.001), (a, b, 0.001), (-a, b, 0.001)], schild,
              uv=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])


@modell("filamentrolle")
def filamentrolle(m):
    spule = M("plastik", SCHWARZ)
    faden = M("plastik", "#d27935")
    w = 0.0325
    prof = [(0.026, -w), (0.10, -w), (0.10, -w + 0.0025), (0.085, -w + 0.0025), (0.085, w - 0.0025),
            (0.10, w - 0.0025), (0.10, w), (0.026, w), (0.026, -w)]
    mats = [spule, spule, spule, faden, spule, spule, spule, spule]
    m.dreh(prof, 18, spule, M=T(0, 0, 0.10) @ R(90, 'Y'), mats=mats, glatt=35, w0=0.0)


@modell("packtisch")
def packtisch(m):
    buche = M("holz", "#d4b088")
    pappe = M("holz", PAPPE)
    gestell = M("metall", "#494642")
    stahl = M("metall", EDELSTAHL)
    band = M("plastik", "#c9a46a")
    waage = M("lack", "#32302d")
    anzeige = M("leuchtend", "#9fd0a0", emit=0.8)
    papier = M("plastik", "#f6f4ee")
    a, b = 0.75, 0.375
    m.quader((-a, -b, 0.87), (a, b, 0.90), buche, fase=0.004, kanten="+z")
    for x in (-0.69, 0.69):
        for y in (-0.315, 0.315):
            m.quader((x - 0.02, y - 0.02, 0.0), (x + 0.02, y + 0.02, 0.87), gestell, ohne="+z")
    for y in (-0.315, 0.315):
        m.quader((-0.67, y - 0.015, 0.80), (0.67, y + 0.015, 0.87), gestell, ohne="+z")
    for x in (-0.69, 0.69):
        m.quader((x - 0.015, -0.295, 0.80), (x + 0.015, 0.295, 0.87), gestell, ohne="+z")
    m.quader((-0.67, -0.295, 0.14), (0.67, 0.295, 0.16), buche)
    # Kartons auf dem Boden darunter
    m.quader((-0.60, -0.17, 0.16), (-0.20, 0.13, 0.41), pappe)
    m.rf("+z", 0.411, (-0.60, -0.20), (-0.035, -0.005), band)
    m.quader((-0.12, -0.12, 0.16), (0.18, 0.08, 0.31), pappe)
    m.quader((-0.10, -0.10, 0.31), (0.16, 0.06, 0.43), pappe)
    m.rf("+z", 0.431, (-0.10, 0.16), (-0.035, -0.005), band)
    m.quader((0.25, -0.25, 0.16), (0.62, 0.25, 0.21), pappe)
    # Waage (links) mit Anzeige vorne
    m.quader((-0.62, -0.20, 0.90), (-0.32, 0.10, 0.93), waage, fase=0.006, kanten="+z")
    m.quader((-0.61, -0.19, 0.932), (-0.33, 0.09, 0.942), stahl)
    m.quader((-0.54, -0.27, 0.90), (-0.40, -0.205, 0.95), waage, fase=0.004, kanten="+z")
    m.rf("-y", -0.271, (-0.53, -0.41), (0.912, 0.942), anzeige)
    # Klebebandrolle, Etiketten, flacher Karton
    m.dreh([(0.035, 0.90), (0.048, 0.90), (0.048, 0.95), (0.035, 0.95), (0.035, 0.90)], 12, band,
           M=T(0.25, 0.15, 0), glatt=40)
    m.quader((0.40, -0.20, 0.90), (0.50, -0.05, 0.915), papier)
    m.quader((-0.05, 0.05, 0.90), (0.35, 0.30, 0.94), pappe)
    m.rf("+z", 0.941, (-0.05, 0.35), (0.16, 0.19), band)


# ==============================================================================
# Café
# ==============================================================================

@modell("siebtraeger")
def siebtraeger(m):
    chrom = M("chrom", CHROM)
    griff = M("plastik", "#1e1d1c")
    yb = -0.087
    prof = [(0.0, 0.012), (0.026, 0.012), (0.033, 0.017), (0.035, 0.04), (0.037, 0.044), (0.037, 0.048),
            (0.03, 0.048), (0.029, 0.027), (0.0, 0.026)]
    m.dreh(prof, 14, chrom, M=T(0, yb, 0), glatt=45, w0=0.0)
    for sg in (-1, 1):
        m.quader((sg * 0.035, yb - 0.008, 0.039), (sg * 0.046, yb + 0.008, 0.047), chrom)
    m.dreh([(0.013, 0.0121), (0.009, 0.005), (0.004, 0.0), (0.0, 0.0)], 8, chrom, M=T(0, yb, 0), glatt=60)
    m.zyl((0, yb + 0.033, 0.03), (0, -0.02, 0.031), 0.008, 8, chrom, deckel=(False, False))
    m.dreh([(0.0, 0.0), (0.012, 0.0), (0.014, 0.02), (0.016, 0.12), (0.0145, 0.138), (0.008, 0.147), (0.0, 0.148)],
           10, griff, M=T(0, -0.02, 0.031) @ R(-88, 'X'), glatt=60)
    m.drehpunkt((0.0, 0.055, 0.033))


@modell("milchkaennchen")
def milchkaennchen(m):
    stahl = M("metall", EDELSTAHL)
    milch = M("essen", "#f6f3ea")
    prof = [(0.0, 0.0), (0.036, 0.0), (0.038, 0.004), (0.040, 0.04), (0.037, 0.09), (0.034, 0.12), (0.0325, 0.12),
            (0.0355, 0.09), (0.0365, 0.07), (0.0, 0.07)]
    mats = [stahl] * 8 + [milch]
    m.dreh(prof, 14, stahl, mats=mats, glatt=45, w0=0.0)
    m.loft([[(-0.013, -0.033, 0.112), (0.013, -0.033, 0.112), (0.0, -0.047, 0.123)],
            [(-0.013, -0.031, 0.119), (0.013, -0.031, 0.119), (0.0, -0.046, 0.127)]], stahl, deckel=(True, True),
           glatt=None)
    pfad = [(0.0, 0.032, 0.105), (0.0, 0.058, 0.1), (0.0, 0.07, 0.075), (0.0, 0.062, 0.045), (0.0, 0.036, 0.03)]
    m.sweep(pfad, bau.rechteck(-0.004, -0.006, 0.004, 0.006), stahl, normale=(1, 0, 0), glatt=None)
    m.drehpunkt((0.0, 0.068, 0.07))


HEBEL_DREHPUNKT = 0.355
HEBEL_Y = -0.27


@modell("espressomaschine")
def espressomaschine(m):
    chrom = M("chrom", CHROM)
    rot = M("lack", "#a8322c")
    gitter = M("metall", "#3a3836")
    schwarz = M("plastik", "#1e1d1c")
    glas = bau.material("glas", "#dfe9ec", alpha=0.3)
    ziffer = M("keramik", "#f3f1eb")
    licht = M("leuchtend", "#ff8a2a", emit=1.0)
    a, y0, y1 = 0.30, -0.20, 0.25
    for x in (-0.26, 0.26):
        for y in (-0.16, 0.21):
            m.zyl((x, y, 0.0), (x, y, 0.03), 0.015, 8, schwarz, deckel=(True, False))
    m.quader((-a, y0, 0.03), (a, y1, 0.42), chrom, fase=0.012, kanten="z +z")
    m.rf("-y", y0 - 0.002, (-a + 0.02, a - 0.02), (0.11, 0.19), rot)
    for s, x in (("-x", -a - 0.002), ("+x", a + 0.002)):
        m.rf(s, x, (y0 + 0.03, y1 - 0.03), (0.08, 0.36), rot)
    # Tassenablage oben mit Reling
    m.rf("+z", 0.421, (-0.26, 0.26), (y0 + 0.03, y1 - 0.03), gitter)
    reling = [(-0.27, y0 + 0.02, 0.44), (0.27, y0 + 0.02, 0.44), (0.27, y1 - 0.02, 0.44), (-0.27, y1 - 0.02, 0.44)]
    m.rohr(reling, 0.006, 6, chrom, zu=True, glatt=60)
    for x, y, _ in reling:
        m.zyl((x, y, 0.42), (x, y, 0.44), 0.005, 6, chrom, deckel=(False, False))
    # Abtropfschale
    m.quader((-0.28, -0.29, 0.03), (0.28, y0, 0.075), gitter, ohne="+y")
    for k in range(6):
        y = -0.285 + k * 0.0145
        m.rf("+z", 0.076, (-0.27, 0.27), (y, y + 0.006), chrom)
    # Brühgruppen mit Hebellager
    for xg in (-0.14, 0.14):
        prof = [(0.0, 0.215), (0.038, 0.215), (0.045, 0.22), (0.045, 0.24), (0.05, 0.26), (0.05, 0.33), (0.04, 0.36),
                (0.02, 0.38), (0.0, 0.385)]
        m.dreh(prof, 12, chrom, M=T(xg, -0.25, 0), mats=[gitter] + [chrom] * 7, glatt=45)
        m.quader((xg - 0.04, -0.25, 0.24), (xg + 0.04, y0, 0.33), chrom, ohne="+y")
        m.zyl((xg - 0.028, HEBEL_Y, HEBEL_DREHPUNKT), (xg + 0.028, HEBEL_Y, HEBEL_DREHPUNKT), 0.013, 8, chrom)
    m.punkt("espressomaschine_hebel", (0.14, HEBEL_Y, HEBEL_DREHPUNKT))
    m.punkt("espressomaschine_hebel_2", (-0.14, HEBEL_Y, HEBEL_DREHPUNKT))
    # Dampflanze rechts (+X) und Heißwasser links, je mit Drehknopf
    m.rohr([(0.25, y0, 0.31), (0.27, -0.24, 0.30), (0.28, -0.26, 0.26), (0.28, -0.265, 0.13)], 0.005, 6, chrom,
           deckel=(False, True), glatt=60)
    m.rohr([(-0.25, y0, 0.30), (-0.26, -0.235, 0.29), (-0.26, -0.24, 0.21)], 0.006, 6, chrom, deckel=(False, True),
           glatt=60)
    for x in (-0.25, 0.25):
        m.zyl((x, y0, 0.375), (x, y0 - 0.03, 0.375), 0.016, 8, schwarz)
    # Manometer: Chromring, Zifferblatt, Glas, Zeiger
    m.zyl((0.0, y0, 0.34), (0.0, y0 - 0.012, 0.34), 0.036, 14, chrom, deckel=(False, False))
    scheibe(m, (0.0, y0 - 0.008, 0.34), 0.034, 14, ziffer, (0, -1, 0))
    m.poly([(-0.002, y0 - 0.009, 0.338), (0.002, y0 - 0.009, 0.338), (0.018, y0 - 0.009, 0.356)], schwarz,
           (0, -1, 0))
    scheibe(m, (0.0, y0 - 0.011, 0.34), 0.034, 14, glas, (0, -1, 0))
    m.rf("-y", y0 - 0.002, (0.09, 0.11), (0.372, 0.382), licht)


@modell("espressomaschine_hebel")
def espressomaschine_hebel(m):
    chrom = M("chrom", CHROM)
    griff = M("plastik", "#1e1d1c")
    w = math.radians(25)
    d = (0.0, -math.sin(w), math.cos(w))
    p1 = tuple(c * 0.22 for c in d)
    m.zyl((-0.022, 0, 0), (0.022, 0, 0), 0.016, 8, chrom)
    m.stab((0.0, 0.0, 0.0), p1, 0.016, 0.009, chrom, normale=(0, math.cos(w), math.sin(w)))
    Mg, _ = bau.richtung(p1, tuple(p1[i] + d[i] for i in range(3)))
    m.dreh([(0.0, -0.004), (0.011, -0.004), (0.016, 0.03), (0.018, 0.075), (0.014, 0.092), (0.0, 0.097)], 10, griff,
           M=Mg, glatt=60)
    m.drehpunkt((0.0, 0.0, 0.0))


@modell("kaffeemuehle")
def kaffeemuehle(m):
    lack = M("lack", "#1e1d1c")
    chrom = M("chrom", CHROM)
    glas = bau.material("glas", "#9a8a70", alpha=0.4)
    bohnen = M("essen", "#3a2218")
    schwarz = M("plastik", SCHWARZ)
    anzeige = M("leuchtend", "#9fd0e8", emit=0.8)
    m.quader((-0.10, -0.14, 0.0), (0.10, 0.14, 0.10), lack, fase=0.01, kanten="z +z")
    m.quader((-0.075, -0.09, 0.10), (0.075, 0.12, 0.36), lack, fase=0.01, kanten="z")
    yc = 0.015
    m.dreh([(0.0, 0.36), (0.075, 0.36), (0.075, 0.38), (0.06, 0.39), (0.045, 0.39)], 14, chrom, M=T(0, yc, 0),
           glatt=40)
    m.dreh([(0.045, 0.39), (0.09, 0.53), (0.092, 0.534)], 16, glas, M=T(0, yc, 0), glatt=40)
    m.dreh([(0.0, 0.392), (0.043, 0.392), (0.074, 0.488), (0.0, 0.502)], 16, bohnen, M=T(0, yc, 0), glatt=50)
    m.dreh([(0.093, 0.533), (0.093, 0.545), (0.06, 0.555), (0.0, 0.558)], 16, schwarz, M=T(0, yc, 0), glatt=40)
    # Auslauf und Siebträger-Gabel vorne
    m.quader((-0.02, -0.13, 0.20), (0.02, -0.09, 0.26), chrom, fase=0.004, kanten="-y")
    for sg in (-1, 1):
        m.quader((sg * 0.03, -0.14, 0.155), (sg * 0.042, -0.09, 0.165), chrom)
    m.rf("-y", -0.091, (-0.03, 0.03), (0.29, 0.33), anzeige)
    m.zyl((0.075, 0.05, 0.28), (0.088, 0.05, 0.28), 0.012, 8, schwarz)


def _kuchen(m, x, koerper, oben, boden, teller):
    m.zyl((x, 0.0, 0.081), (x, 0.0, 0.0865), 0.115, 16, teller)
    prof = [(0.0, 0.0865), (0.10, 0.0865), (0.10, 0.10), (0.10, 0.152), (0.097, 0.157), (0.0, 0.158)]
    m.dreh(prof, 16, koerper, M=T(x, 0, 0), mats=[boden, boden, koerper, oben, oben], glatt=45)


@modell("kuchenvitrine")
def kuchenvitrine(m):
    holz = M("holz", "#3f2d21")
    weiss = M("keramik", "#f3f1eb")
    glas = bau.material("glas", "#d4e6ea", alpha=0.25)
    chrom = M("chrom", CHROM)
    licht = M("leuchtend", "#fff3d6", emit=1.2)
    schoko = M("essen", "#4a2a1a")
    creme = M("essen", "#f2e4c4")
    rot = M("essen", "#c42f2f")
    a, b, h0, h1 = 0.40, 0.25, 0.08, 0.50
    m.quader((-a, -b, 0.0), (a, b, h0), holz, fase=0.005, kanten="+z")
    m.rf("+z", h0 + 0.001, (-a + 0.015, a - 0.015), (-b + 0.015, b - 0.015), weiss)
    g = 0.004
    ai, bi = a - 0.01, b - 0.01
    m.quader((-ai, -bi, h0), (ai, -bi + g, h1 - 0.01), glas)
    m.quader((-ai, bi - g, h0), (ai, bi, h1 - 0.01), glas)
    m.quader((-ai, -bi + g, h0), (-ai + g, bi - g, h1 - 0.01), glas)
    m.quader((ai - g, -bi + g, h0), (ai, bi - g, h1 - 0.01), glas)
    m.quader((-ai, -bi, h1 - 0.01), (ai, bi, h1 - 0.01 + g), glas)
    k = 0.012
    for x in (-ai, ai):
        for y in (-bi, bi):
            m.quader((x - k / 2, y - k / 2, h0), (x + k / 2, y + k / 2, h1), chrom, ohne="-z")
    for y in (-bi, bi):
        m.quader((-ai + k / 2, y - k / 2, h1 - k), (ai - k / 2, y + k / 2, h1), chrom, ohne="-x +x")
    for x in (-ai, ai):
        m.quader((x - k / 2, -bi + k / 2, h1 - k), (x + k / 2, bi - k / 2, h1), chrom, ohne="-y +y")
    m.quader((-0.36, -0.02, h1 - 0.024), (0.36, 0.02, h1 - 0.012), licht, ohne="+z")
    # drei Kuchen: Schoko mit Sahnetupfen, Sahne mit Erdbeeren, Käsekuchen mit Fruchtspiegel
    _kuchen(m, -0.25, schoko, schoko, schoko, weiss)
    for k_ in range(8):
        w = 2 * math.pi * k_ / 8
        x, y = -0.25 + 0.075 * math.cos(w), 0.075 * math.sin(w)
        m.zyl((x, y, 0.157), (x, y, 0.167), 0.009, 5, creme, deckel=(False, True), r1=0.004)
    _kuchen(m, 0.0, creme, creme, schoko, weiss)
    for k_ in range(5):
        w = 2 * math.pi * k_ / 5 + 0.3
        x, y = 0.065 * math.cos(w), 0.065 * math.sin(w)
        m.dreh([(0.0, 0.0), (0.011, 0.003), (0.0115, 0.012), (0.006, 0.022), (0.0, 0.028)], 5, rot,
               M=T(x, y, 0.156), glatt=70)
    _kuchen(m, 0.25, creme, rot, schoko, weiss)


def _tasse(m, keramik, kaffee=None):
    m.dreh([(0.0, 0.0), (0.045, 0.0), (0.068, 0.011), (0.07, 0.0135), (0.048, 0.0055), (0.0, 0.0055)], 12, keramik,
           glatt=45, w0=0.0)
    prof = [(0.0, 0.0055), (0.024, 0.0055), (0.03, 0.012), (0.042, 0.04), (0.046, 0.068), (0.046, 0.075),
            (0.043, 0.075), (0.0425, 0.066)]
    if kaffee:
        prof += [(0.0422, 0.064), (0.0, 0.064)]
        mats = [keramik] * 8 + [kaffee]
    else:
        prof += [(0.0385, 0.04), (0.027, 0.016), (0.0, 0.014)]
        mats = None
    m.dreh(prof, 12, keramik, mats=mats, glatt=45, w0=0.0)
    pfad = [(0.042, 0.0, 0.064), (0.062, 0.0, 0.062), (0.066, 0.0, 0.046), (0.055, 0.0, 0.03), (0.036, 0.0, 0.024)]
    m.sweep(pfad, bau.rechteck(-0.0025, -0.004, 0.0025, 0.004), keramik, normale=(0, 1, 0), glatt=50)


@modell("tasse")
def tasse(m):
    _tasse(m, M("keramik", "#f3f1eb"))


@modell("tasse_kaffee")
def tasse_kaffee(m):
    _tasse(m, M("keramik", "#f3f1eb"), M("essen", "#7a4a2a"))
    milch = M("essen", "#f1e3c8")
    s = 0.0013
    pts = []
    for k in range(18):
        t = 2 * math.pi * k / 18
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x * s, (y + 2.5) * s, 0.065))
    m.poly(pts, milch, (0, 0, 1))


@modell("kuchenstueck")
def kuchenstueck(m):
    teller = M("keramik", "#f3f1eb")
    boden = M("essen", "#e3c27e")
    creme = M("essen", "#f6f1e4")
    beere = M("essen", "#c42f2f")
    blatt = M("pflanze", "#4f7a3d")
    m.dreh([(0.0, 0.0), (0.05, 0.0), (0.075, 0.009), (0.08, 0.012), (0.078, 0.013), (0.055, 0.004), (0.0, 0.004)],
           14, teller, glatt=45, w0=0.0)
    ax, ay, r = 0.0, -0.045, 0.105
    umriss = [(ax, ay)] + [(ax + r * math.cos(math.radians(w)), ay + r * math.sin(math.radians(w)))
                           for w in (112, 101, 90, 79, 68)]
    umriss = list(reversed(umriss))
    hoehen = [0.004, 0.026, 0.036, 0.058, 0.066]
    m.loft([[(x, y, z) for x, y in umriss] for z in hoehen], creme, deckel=(True, True), glatt=None,
           mats=[boden, creme, boden, creme])
    m.kugel((0.0, 0.025, 0.066), 0.012, 6, 3, creme, rz=0.009, glatt=80)
    _erdbeere(m, beere, blatt, T(0.0, 0.025, 0.062))


@modell("tablett")
def tablett(m):
    holz = M("holz", "#8a5a35")
    a, b = 0.225, 0.165
    ringe = [bau.ring(-a + 0.006, -b + 0.006, a - 0.006, b - 0.006, 0.03, 0.0, 2),
             bau.ring(-a, -b, a, b, 0.035, 0.02, 2),
             bau.ring(-a + 0.005, -b + 0.005, a - 0.005, b - 0.005, 0.03, 0.02, 2),
             bau.ring(-a + 0.011, -b + 0.011, a - 0.011, b - 0.011, 0.024, 0.005, 2)]
    m.loft(ringe, holz, deckel=(True, True), glatt=35)
