# -*- coding: utf-8 -*-
"""
Byte Tycoon – Figuren, Schritt 1: Spieler (Stufe 1), Kundin (normal), Kunde (eilig), Taube.

Jede Figur besteht aus einem Modell pro Körperteil (<figur>_kopf, _rumpf, _arm_l, _arm_r, _bein_l, _bein_r).
Jedes Teil entsteht dort, wo es an der stehenden Figur sitzt; gelenk() legt den Ursprung ins Gelenk und meldet
den Punkt für andockpunkte.json (Rahmen = Figurtyp).

Ruhehaltung: aufrecht, Arme leicht vom Körper weg hängend, Beine gerade, Blick nach −Y.
_l = eigene linke Seite der Figur = +X. Arme und Beine werden für +X gebaut und für rechts gespiegelt.

Der Mensch-Bauplan (mensch, kopf, rumpf, arm, bein, schuh) gilt für alle Figuren; modelle_figuren2.py nutzt ihn
für die weiteren Spielerstufen, Kunden und Mitarbeiter.
"""
import math
from contextlib import nullcontext

from mathutils import Matrix

import bau
import teile
from bau import V, modell

# ==============================================================================
# Hilfen
# ==============================================================================


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


def lerp(a, b, t):
    return a + (b - a) * t


def klemm(t, a=0.0, b=1.0):
    return max(a, min(b, t))


def se_ring(z, a, yv, yh, n, p=2.0, xc=0.0, versatz=0.5, ym=None):
    """Waagrechter Ring (Superellipse) auf Höhe z: halbe Breite a, vorne bis yv (< 0), hinten bis yh (> 0);
    p = 2 Ellipse, größer = eckiger. Gegen den Uhrzeigersinn von oben; versatz 0,5: vorne liegt eine Fläche."""
    ym = (yv + yh) / 2 if ym is None else ym
    e = 2.0 / p
    pts = []
    for k in range(n):
        w = math.radians(-90.0 + 360.0 * (k + versatz) / n)
        c, s = math.cos(w), math.sin(w)
        x = xc + a * math.copysign(abs(c) ** e, c)
        y = ym - (ym - yv) * abs(s) ** e if s < 0 else ym + (yh - ym) * abs(s) ** e
        pts.append((x, y, z))
    return pts


def tab_wert(tab, z):
    """Lineare Interpolation in [(z, a, yv, yh, p), …] (nach z sortiert)."""
    if z <= tab[0][0]:
        return tuple(tab[0][1:])
    for r0, r1 in zip(tab, tab[1:]):
        if z <= r1[0]:
            t = (z - r0[0]) / (r1[0] - r0[0])
            return tuple(lerp(a, b, t) for a, b in zip(r0[1:], r1[1:]))
    return tuple(tab[-1][1:])


def zmap(paare, z):
    """Stückweise lineare Abbildung [(alt, neu), …] (auch über die Enden hinaus)."""
    for (a0, b0), (a1, b1) in zip(paare, paare[1:]):
        if z <= a1:
            return b0 + (z - a0) * (b1 - b0) / (a1 - a0)
    (a0, b0), (a1, b1) = paare[-2], paare[-1]
    return b0 + (z - a0) * (b1 - b0) / (a1 - a0)


def _mitte(pts, f):
    n = len(f)
    return (sum(pts[i][0] for i in f) / n, sum(pts[i][1] for i in f) / n, sum(pts[i][2] for i in f) / n)


def huelle(m, ringe, mat_fn, oben=None, unten=None, glatt=55, schieb=None):
    """Netz aus gleich langen Ringen. mat_fn(mitte, j, k) → Material der Fläche zwischen Ring j und j+1, Segment k
    (j = −1: Deckel/Spitze am ersten Ring, j = letzter Ring: am letzten). oben/unten (am letzten/ersten Ring):
    Punkt (Spitze), True (Deckel als n-Eck) oder None (offen). Die Flächen werden nach außen gedreht.
    schieb = (Materialmenge, fn): Ecken, deren Flächen alle aus der Menge sind, um fn(punkt) verschieben (Haare)."""
    n = len(ringe[0])
    pts = [tuple(p) for r in ringe for p in r]
    flaechen, fmats = [], []

    def ix(j, k):
        return j * n + (k % n)

    for j in range(len(ringe) - 1):
        for k in range(n):
            f = [ix(j, k), ix(j, k + 1), ix(j + 1, k + 1), ix(j + 1, k)]
            flaechen.append(f)
            fmats.append(mat_fn(_mitte(pts, f), j, k))
    J = len(ringe) - 1
    if oben is True:
        f = [ix(J, k) for k in range(n)]
        flaechen.append(f)
        fmats.append(mat_fn(_mitte(pts, f), J, -1))
    elif oben is not None:
        pts.append(tuple(oben))
        t = len(pts) - 1
        for k in range(n):
            f = [ix(J, k), ix(J, k + 1), t]
            flaechen.append(f)
            fmats.append(mat_fn(_mitte(pts, f), J, k))
    if unten is True:
        f = [ix(0, k) for k in reversed(range(n))]
        flaechen.append(f)
        fmats.append(mat_fn(_mitte(pts, f), -1, -1))
    elif unten is not None:
        pts.append(tuple(unten))
        b = len(pts) - 1
        for k in range(n):
            f = [ix(0, k + 1), ix(0, k), b]
            flaechen.append(f)
            fmats.append(mat_fn(_mitte(pts, f), -1, k))
    sp = V([sum(p[i] for p in pts) / len(pts) for i in range(3)])
    summe = 0.0
    for f in flaechen:
        a, b, c = V(pts[f[0]]), V(pts[f[1]]), V(pts[f[2]])
        summe += (b - a).cross(c - a).dot(V(_mitte(pts, f)) - sp)
    if summe < 0:
        flaechen = [list(reversed(f)) for f in flaechen]
    if schieb:
        menge, fn = schieb
        nach = {}
        for f, mt in zip(flaechen, fmats):
            for i in f:
                nach.setdefault(i, set()).add(mt)
        pts = [tuple(V(p) + fn(V(p))) if nach.get(i) and nach[i] <= menge else p for i, p in enumerate(pts)]
    m.netz(pts, flaechen, fmats, glatt=glatt)
    return pts


def netz_aussen(m, punkte, flaechen, mat, innen, glatt=None):
    """Kleines Netz, dessen Flächen von innen weg zeigen."""
    I = V(innen)
    neu = []
    for f in flaechen:
        a, b, c = (V(punkte[i]) for i in f[:3])
        nrm = (b - a).cross(c - a)
        mt = V(_mitte(punkte, f))
        neu.append(list(reversed(f)) if nrm.dot(mt - I) < 0 else list(f))
    m.netz(punkte, neu, mat, glatt=glatt)


def pfad_punkt(pfad, s):
    """Punkt und Richtung bei Bogenlänge s entlang eines Polygonzugs (an Ecken gemittelte Richtung)."""
    P = [V(p) for p in pfad]
    rest = s
    for i in range(len(P) - 1):
        d = P[i + 1] - P[i]
        L = d.length
        if rest <= L + 1e-9 or i == len(P) - 2:
            t = d.normalized()
            p = P[i] + t * rest
            if abs(rest - L) < 1e-6 and i < len(P) - 2:
                t = (t + (P[i + 2] - P[i + 1]).normalized()).normalized()
            return p, t
        rest -= L
    return P[-1], (P[-1] - P[-2]).normalized()


def rohr_ringe(pfad, stellen, seg, ref=(1.0, 0.0, 0.0), flach=1.0, versatz=0.5):
    """Ringe senkrecht zu einem Polygonzug an den Stellen [(Bogenlänge, Radius), …]. b-Achse (Winkel 0) liegt
    möglichst in ref-Richtung und wird mit flach gestaucht."""
    ringe = []
    for s, r in stellen:
        p, t = pfad_punkt(pfad, s)
        n = V(ref).cross(t)
        if n.length < 1e-6:
            n = V((0.0, 1.0, 0.0)).cross(t)
        n.normalize()
        b = t.cross(n)
        ringe.append([tuple(p + r * (b * flach * math.cos(w) + n * math.sin(w)))
                      for w in (2 * math.pi * (k + versatz) / seg for k in range(seg))])
    return ringe


def pfad_laengen(pfad):
    out, s = [0.0], 0.0
    for a, b in zip(pfad, pfad[1:]):
        s += (V(b) - V(a)).length
        out.append(s)
    return out


def farben(f):
    """Materialien einer Figur: Schlüssel → Blender-Material."""
    out = {}
    for key, val in f["farben"].items():
        out[key] = M(val[0], val[1], val[2] if len(val) > 2 else None)
    return out


# ==============================================================================
# Körpermaße
# ==============================================================================

# Kopf: z über dem Halsgelenk, halbe Breite, vorne, hinten, Eckigkeit (Kopfmaß 1 = erwachsener Mann)
KOPF_TAB = [
    (-0.030, 0.059, -0.046, 0.068, 2.0),
    (0.025, 0.057, -0.045, 0.066, 2.0),
    (0.058, 0.056, -0.074, 0.072, 2.0),
    (0.080, 0.066, -0.089, 0.080, 2.2),
    (0.102, 0.071, -0.094, 0.089, 2.4),
    (0.127, 0.074, -0.095, 0.097, 2.5),
    (0.153, 0.077, -0.092, 0.103, 2.6),
    (0.178, 0.078, -0.090, 0.106, 2.6),
    (0.203, 0.078, -0.095, 0.106, 2.5),
    (0.232, 0.074, -0.090, 0.100, 2.3),
    (0.258, 0.062, -0.075, 0.087, 2.1),
    (0.278, 0.040, -0.048, 0.058, 2.0),
]
KOPF_SPITZE = (0.004, 0.288)       # y, z der Scheitelspitze (ohne Haare)

KOERPER = {
    "mann": dict(
        H=1.76, kopf=1.0, z_huefte=0.915, x_huefte=0.094, z_knie=0.50, z_knoechel=0.085,
        z_schulter=1.395, x_schulter=0.180, arm_ab=(0.040, 0.058), l_oberarm=0.300, l_unterarm=0.255,
        r_arm=(0.050, 0.046, 0.042, 0.041, 0.034),
        r_bein=(0.080, 0.067, 0.050, 0.051, 0.040, 0.033),
        hand=1.0, fuss=1.0,
        rumpf=[  # z, halbe Breite, vorne, hinten, Eckigkeit
            (0.815, 0.138, -0.072, 0.082, 2.2),
            (0.875, 0.166, -0.092, 0.108, 2.4),
            (0.955, 0.170, -0.097, 0.106, 2.5),
            (1.040, 0.156, -0.097, 0.090, 2.6),
            (1.130, 0.159, -0.104, 0.090, 2.7),
            (1.225, 0.170, -0.116, 0.098, 2.7),
            (1.315, 0.178, -0.116, 0.102, 2.7),
            (1.392, 0.186, -0.096, 0.100, 2.6),
            (1.432, 0.150, -0.070, 0.082, 2.3),
            (1.454, 0.066, -0.048, 0.068, 2.0),
        ]),
    "frau": dict(
        H=1.68, kopf=0.95, z_huefte=0.875, x_huefte=0.090, z_knie=0.475, z_knoechel=0.080,
        z_schulter=1.325, x_schulter=0.165, arm_ab=(0.036, 0.050), l_oberarm=0.285, l_unterarm=0.235,
        r_arm=(0.043, 0.040, 0.036, 0.035, 0.029),
        r_bein=(0.082, 0.066, 0.046, 0.047, 0.037, 0.030),
        hand=0.9, fuss=0.9,
        rumpf=[
            (0.775, 0.140, -0.068, 0.084, 2.2),
            (0.835, 0.170, -0.088, 0.112, 2.4),
            (0.910, 0.167, -0.090, 0.104, 2.5),
            (0.990, 0.136, -0.086, 0.082, 2.6),
            (1.075, 0.140, -0.094, 0.082, 2.6),
            (1.150, 0.150, -0.124, 0.088, 2.6),
            (1.230, 0.157, -0.118, 0.092, 2.6),
            (1.322, 0.168, -0.088, 0.092, 2.5),
            (1.368, 0.132, -0.062, 0.074, 2.3),
            (1.391, 0.058, -0.044, 0.062, 2.0),
        ]),
}


def mensch(f):
    """Maße einer Figur aus Typ und Größe ableiten (schreibt in f)."""
    kd = KOERPER[f["typ"]]
    s = f["H"] / kd["H"]
    f.setdefault("kopf_mass", kd["kopf"] * s ** 0.35)
    for key in ("z_huefte", "x_huefte", "z_knie", "z_knoechel", "z_schulter", "x_schulter", "l_oberarm",
                "l_unterarm"):
        f.setdefault(key, kd[key] * s)
    f["bx"] = s * f.get("breit", 1.0)
    f["by"] = s * f.get("tief", f.get("breit", 1.0))
    f["arm_ab"] = tuple(v * f["bx"] for v in kd["arm_ab"])
    f["r_arm"] = [r * f["bx"] for r in kd["r_arm"]]
    f["r_bein"] = [r * f["bx"] for r in kd["r_bein"]]
    f.setdefault("hand", kd["hand"] * s)
    f.setdefault("fuss", kd["fuss"] * s)
    f["z_hals"] = f["H"] - KOPF_SPITZE[1] * f["kopf_mass"] - f["haar_dicke"][1] - f.get("kopf_aufsatz", 0.0)
    tab = kd["rumpf"]
    paare = [(0.0, 0.0), (kd["z_huefte"], f["z_huefte"]), (kd["z_schulter"], f["z_schulter"]), (tab[-1][0], f["z_hals"])]
    f["rumpf_tab"] = [(zmap(paare, z), a * f["bx"], yv * f["by"], yh * f["by"], p) for z, a, yv, yh, p in tab]
    return f


# ==============================================================================
# Kopf
# ==============================================================================


def _haar_kurz(th, zr):
    if th <= -55:
        g = 0.250
    elif th <= -25:
        g = lerp(0.250, 0.205, (th + 55) / 30)
    elif th <= 10:
        g = 0.200
    elif th <= 60:
        g = lerp(0.200, 0.088, (th - 10) / 50)
    else:
        g = 0.085
    return zr > g


def _haar_zopf(th, zr):
    """Zurückgekämmt, an den Seiten über die Ohren."""
    if th <= -55:
        g = 0.250
    elif th <= -25:
        g = lerp(0.250, 0.135, (th + 55) / 30)
    elif th <= 30:
        g = 0.122
    else:
        g = lerp(0.122, 0.068, klemm((th - 30) / 30))
    return zr > g


HAARSCHNITTE = {"kurz": _haar_kurz, "zopf": _haar_zopf}


def kopf(m, f):
    mt = farben(f)
    k = f["kopf_mass"]
    zh = f["z_hals"]
    kinn = f.get("kinn", 1.0)
    reihen = []
    for i, (z, a, yv, yh, p) in enumerate(f.get("kopf_tab", KOPF_TAB)):
        fa = kinn if 2 <= i <= 4 else 1.0
        reihen.append((zh + z * k, a * k * fa, yv * k, yh * k, p))
    ringe = [se_ring(z, a, yv, yh, 12, p) for z, a, yv, yh, p in reihen]
    spitze = (0.0, KOPF_SPITZE[0] * k, zh + KOPF_SPITZE[1] * k)
    y0 = 0.006 * k
    schnitt = HAARSCHNITTE[f["haar"]]

    def mat_fn(c, j, kk):
        th = math.degrees(math.atan2(c[1] - y0, abs(c[0])))
        return mt["haar"] if schnitt(th, (c[2] - zh) / k) else mt["haut"]

    ds, do, dh = f["haar_dicke"]
    wirr = f.get("haar_wirr", 0.0)
    C = V((0.0, y0, zh + 0.165 * k))

    def schieb(p):
        zr = (p.z - zh) / k
        d = lerp(lerp(ds, dh, klemm((p.y - C.y) / (0.08 * k))), do, klemm((zr - 0.19) / 0.08))
        if wirr:
            d *= 1.0 + wirr * math.sin(37.0 * p.x + 23.0 * p.y + 17.0 * p.z)
        return (p - C).normalized() * d

    huelle(m, ringe, mat_fn, oben=spitze, unten=True, glatt=60, schieb=({mt["haar"]}, schieb))

    fv = teile.flaeche_fn(ringe, -1)
    # Augen (weiß, Iris), Brauen
    for sx in (-1, 1):
        ex, ez = sx * 0.032 * k, zh + 0.178 * k
        w, h = 0.0118 * k, 0.0056 * k
        um = [(ex - sx * w, ez + 0.0006 * k), (ex - sx * w * 0.4, ez - h), (ex + sx * w * 0.5, ez - h * 0.85),
              (ex + sx * w, ez + h * 0.15), (ex + sx * w * 0.35, ez + h), (ex - sx * w * 0.5, ez + h * 0.9)]
        teile.aufkleber(m, ringe, um, mt["augenweiss"], abstand=0.0012, teilung=1)
        ri = 0.0052 * k
        um = [(ex + ri * math.cos(a), ez + ri * 0.95 * math.sin(a)) for a in
              (math.radians(30 + 60 * i) for i in range(6))]
        teile.aufkleber(m, ringe, um, mt["augen"], abstand=0.0022, teilung=1)
        bz = zh + 0.197 * k
        bd = f.get("braue", 1.0)
        um = [(sx * 0.016 * k, bz), (sx * 0.050 * k, bz + 0.0025 * k), (sx * 0.050 * k, bz + (0.0025 + 0.006 * bd) * k),
              (sx * 0.016 * k, bz + 0.0068 * bd * k)]
        teile.aufkleber(m, ringe, um, mt["haar"], abstand=0.0022, teilung=1)
    # Mund
    mb, mu, mo = f.get("mund", (0.021, 0.0035, 0.004))
    mz = zh + 0.102 * k
    teile.aufkleber(m, ringe, [(-mb * k, mz), (0.0, mz - mu * k), (mb * k, mz), (0.0, mz + mo * k)], mt["lippen"],
                    abstand=0.0012, teilung=1)
    # Nase
    nz0, nz1 = zh + 0.195 * k, zh + 0.126 * k
    nb = f.get("nase", 1.0)
    punkte = [(0.0, fv(0.0, nz0) + 0.0005, nz0),
              (0.0, fv(0.0, zh + 0.135 * k) - 0.022 * k * nb, zh + 0.133 * k),
              (0.017 * k, fv(0.017 * k, nz1) + 0.0005, nz1),
              (-0.017 * k, fv(-0.017 * k, nz1) + 0.0005, nz1)]
    netz_aussen(m, punkte, [[0, 2, 1], [0, 1, 3], [2, 3, 1]], mt["haut"],
                innen=(0.0, fv(0.0, zh + 0.15 * k) + 0.02, zh + 0.15 * k))
    # Ohren
    if f.get("ohren", True):
        for sx in (-1, 1):
            zo = zh + 0.142 * k
            ecken = []
            for yy, zz in ((0.0, 0.048), (0.020, 0.053), (0.030, 0.033), (0.022, 0.004), (0.004, 0.0)):
                x = sx * (0.080 + 0.18 * zz + 0.25 * yy) * k
                ecken.append((x, (yy - 0.004) * k, zo + zz * k))
            bau.platte3d(m, ecken, 0.011 * k, mt["haut"], oben=(sx, 0.0, 0.0))
    if f.get("kopf_extra"):
        f["kopf_extra"](m, f, dict(mats=mt, ringe=ringe, k=k, zh=zh, fv=fv))
    m.gelenk(f["fig"], (0.0, 0.0, zh))


def zopf(m, f, ctx):
    """Pferdeschwanz mit Haargummi (hinten am Kopf)."""
    mt, k, zh = ctx["mats"], ctx["k"], ctx["zh"]
    yb = 0.106 * k
    pfad = [V((0.0, yb - 0.004, zh + 0.200 * k)), V((0.0, yb + 0.030 * k, zh + 0.160 * k)),
            V((0.0, yb + 0.030 * k, zh + 0.040 * k))]
    s = pfad_laengen(pfad)
    radien = (0.016, 0.025, 0.015)
    ringe = rohr_ringe(pfad, [(si, r * k) for si, r in zip(s, radien)], 6)
    huelle(m, ringe, lambda *a: mt["haar"], oben=(0.0, yb + 0.022 * k, zh - 0.004 * k), unten=True, glatt=60)
    g = rohr_ringe(pfad, [(0.28 * s[1], 0.0205 * k), (0.42 * s[1], 0.0218 * k)], 6)
    huelle(m, g, lambda *a: mt["gummi"], glatt=60)


# ==============================================================================
# Rumpf
# ==============================================================================


def rumpf_zonen(f):
    """Kleidungszonen von unten nach oben: (z bis, Dicke über der Haut, Farbschlüssel); z None = bis zum Hals."""
    o, h = f["oben"], f["hose"]
    zu = f["z_huefte"] + o["saum"]
    zonen = [(zu, h["dicke"], "hose")]
    if o.get("band"):
        zonen.append((zu + o.get("band_h", 0.04), o["band"], "oben"))
    zonen.append((None, o["dicke"], "oben"))
    return zonen


def rumpf(m, f):
    mt = farben(f)
    tab = f["rumpf_tab"]
    zonen = rumpf_zonen(f)
    grenzen = [z for z, _, _ in zonen if z is not None]
    ebenen = [r[0] for r in tab if all(abs(r[0] - g) > 0.012 for g in grenzen)]
    for g in grenzen:
        ebenen += [g - 0.0006, g + 0.0006]
    ebenen.sort()

    def zone(z):
        for i, (zb, _, _) in enumerate(zonen):
            if zb is None or z < zb:
                return i
        return len(zonen) - 1

    n = 12
    ringe, zi = [], []
    for z in ebenen:
        a, yv, yh, p = tab_wert(tab, z)
        i = zone(z)
        d = zonen[i][1]
        ringe.append(se_ring(z, a + d, yv - d, yh + d, n, p))
        zi.append(i)
    kragen = mt[f["oben"].get("kragen", "oben")]

    def mat_fn(c, j, k):
        if j < 0:
            return mt[zonen[0][2]]
        if j >= len(ringe) - 1:
            return kragen
        i0, i1 = zi[j], zi[j + 1]
        if i0 != i1:
            return mt[zonen[i0][2]] if zonen[i0][1] > zonen[i1][1] else mt[zonen[i1][2]]
        return mt[zonen[i0][2]]

    c0 = [sum(p[i] for p in ringe[0]) / n for i in range(3)]
    huelle(m, ringe, mat_fn, oben=True, unten=(c0[0], c0[1], c0[2] - 0.012), glatt=50)
    if f.get("rumpf_extra"):
        f["rumpf_extra"](m, f, dict(mats=mt, ringe=ringe, fv=teile.flaeche_fn(ringe, -1),
                                    fh=teile.flaeche_fn(ringe, 1)))
    m.gelenk(f["fig"], (0.0, 0.0, f["z_huefte"]))


def _loch(cx, cz, g=1.0):
    return [(cx - 0.022 * g, cz + 0.001 * g), (cx - 0.009 * g, cz - 0.014 * g), (cx + 0.013 * g, cz - 0.011 * g),
            (cx + 0.024 * g, cz + 0.003 * g), (cx + 0.007 * g, cz + 0.016 * g), (cx - 0.013 * g, cz + 0.012 * g)]


def hoodie_extra(m, f, ctx):
    """Kapuze auf dem Rücken, Kängurutasche, Kordeln, Löcher."""
    mt, fv, fh, rg = ctx["mats"], ctx["fv"], ctx["fh"], ctx["ringe"]
    zh, zs, bx = f["z_hals"], f["z_schulter"], f["bx"]
    zu = f["z_huefte"] + f["oben"]["saum"]
    teile.relief(m, fh, (0.0, zh - 0.080 * bx), 0.128 * bx, 0.078 * bx, 0.042, mt["oben"], seite=1, ringe=2, seg=10,
                 form=lambda w: 1.0 - 0.30 * max(0.0, -math.sin(w)))
    z0, z1 = zu + 0.055, zu + 0.185
    teile.platte_auf(m, fv, [(-0.105 * bx, z0), (0.105 * bx, z0), (0.078 * bx, z1), (-0.078 * bx, z1)], 0.006,
                     mt["oben2"], teilung=2, innen=1)
    for sx in (-1, 1):
        x = sx * 0.032 * bx
        za, ze = zh - 0.010, zh - 0.155
        teile.band_auf(m, fv, [(x, za), (x + sx * 0.005, ze)], 0.007, mt["kordel"], abstand=0.0025)
    for cx, cz, seite, g in ((0.075 * bx, zs - 0.13, 1, 1.0), (-0.095 * bx, zu + 0.235, -1, 0.9),
                             (-0.115 * bx, zu + 0.07, 1, 0.7)):
        teile.aufkleber(m, rg, _loch(cx, cz, g), mt["haut"], abstand=0.0015, seite=seite, teilung=1)


def sakko_extra(m, f, ctx):
    """Hemd und Krawatte im Ausschnitt, Revers, Knöpfe, Einstecktuch, Taschenklappen."""
    mt, fv, rg = ctx["mats"], ctx["fv"], ctx["ringe"]
    zh, zs, zhf, bx = f["z_hals"], f["z_schulter"], f["z_huefte"], f["bx"]
    zk = zhf + 0.20 * bx
    teile.aufkleber(m, fv, [(-0.068 * bx, zh - 0.004), (0.068 * bx, zh - 0.004), (0.013, zk + 0.012),
                            (-0.013, zk + 0.012)], mt["hemd"], abstand=0.0015)
    # Krawatte: Knoten und Blatt; das Blatt verschwindet unten im Ausschnitt
    teile.aufkleber(m, fv, [(-0.011, zh - 0.006), (0.011, zh - 0.006), (0.0075, zh - 0.030), (-0.0075, zh - 0.030)],
                    mt["krawatte"], abstand=0.0034)
    teile.aufkleber(m, fv, [(-0.0065, zh - 0.030), (0.0065, zh - 0.030), (0.015, zk + 0.042), (0.0, zk + 0.018),
                            (-0.015, zk + 0.042)], mt["krawatte"], abstand=0.0030)
    for sx in (-1, 1):       # Revers etwas dunkler als der Stoff (eine Kante statt einer dicken Platte)
        um = [(sx * 0.068 * bx, zh - 0.004), (sx * 0.108 * bx, zh - 0.032), (sx * 0.050 * bx, zk + 0.045),
              (sx * 0.013, zk + 0.012)]
        teile.aufkleber(m, fv, um, mt["revers"], abstand=0.0022)
    for zz in (zk - 0.004, zk - 0.105 * bx):
        teile.aufkleber(m, rg, [(-0.007, zz), (0.0, zz - 0.007), (0.007, zz), (0.0, zz + 0.007)], mt["knopf"],
                        abstand=0.0025, teilung=1)
    zt = zs - 0.10 * bx
    teile.platte_auf(m, fv, [(0.075 * bx, zt), (0.118 * bx, zt), (0.114 * bx, zt + 0.020), (0.100 * bx, zt + 0.030),
                             (0.085 * bx, zt + 0.022)], 0.004, mt["tuch"], teilung=1)
    for sx in (-1, 1):       # Taschenklappen
        x0, x1 = sx * 0.055 * bx, sx * 0.150 * bx
        z0 = zhf + 0.035 * bx
        teile.aufkleber(m, fv, [(x0, z0), (x1, z0), (x1, z0 + 0.038), (x0, z0 + 0.038)], mt["revers"],
                        abstand=0.0015)


def pulli_extra(m, f, ctx):
    """Gesäßtaschen der Jeans, Umhängetasche mit Gurt."""
    mt, fv, fh, rg = ctx["mats"], ctx["fv"], ctx["fh"], ctx["ringe"]
    zh, zs, zhf, bx = f["z_hals"], f["z_schulter"], f["z_huefte"], f["bx"]
    for sx in (-1, 1):
        x0, x1 = sx * 0.035 * bx, sx * 0.118 * bx
        z0, z1 = zhf - 0.075, zhf + 0.012
        um = [(x0, z1), (x1, z1), (x1 - sx * 0.006, z0 + 0.018), ((x0 + x1) / 2, z0), (x0 + sx * 0.006, z0 + 0.018)]
        teile.aufkleber(m, rg, um, mt["hose2"], abstand=0.0015, seite=1, teilung=1)
    # Tasche vorne links an der Hüfte
    tx0, tx1 = -0.015 * bx, 0.150 * bx
    tz0 = zhf - 0.045
    tz1 = tz0 + 0.150
    yf = min(fv(x, z) for x in (tx0, (tx0 + tx1) / 2, tx1) for z in (tz0, (tz0 + tz1) / 2, tz1))
    m.quader((tx0, yf - 0.058, tz0), (tx1, yf - 0.003, tz1), mt["tasche"], fase=0.012, kanten="z")
    m.rf("-y", yf - 0.0595, (tx0 + 0.006, tx1 - 0.006), (tz1 - 0.072, tz1 + 0.0015), mt["gurt"])     # Klappe
    m.rf("+z", tz1 + 0.0015, (tx0 + 0.006, tx1 - 0.006), (yf - 0.0595, yf - 0.030), mt["gurt"])
    # Gurt: vorne von der rechten Schulter zur Tasche, hinten zur linken Hüfte, oben über die Schulter
    xg = -0.082 * bx
    zg = zh - 0.006
    teile.band_auf(m, fv, [(xg, zg), (-0.045 * bx, zs - 0.06), (0.03 * bx, zs - 0.20), (0.10 * bx, tz1 + 0.05),
                           (tx1 - 0.012, tz1 + 0.004)], 0.024, mt["gurt"], seite=-1, abstand=0.0022)
    teile.band_auf(m, fh, [(xg, zg), (0.0, zs - 0.14), (0.10 * bx, zs - 0.33), (0.16 * bx, zhf + 0.02)], 0.024,
                   mt["gurt"], seite=1, abstand=0.0022)
    m.rf("+z", zh + 0.0015, (xg - 0.012, xg + 0.012), (fv(xg, zg) - 0.002, fh(xg, zg) + 0.002), mt["gurt"])


# ==============================================================================
# Arme und Hände
# ==============================================================================


def aermel_stellen(f, Lu, Lf):
    """[(Bogenlänge, Radius, Farbschlüssel der Fläche danach)] vom Schultergelenk bis zum Handgelenk."""
    ra, o = f["r_arm"], f["oben"]
    d = o["arm"]
    st = [(0.0, ra[0] + d, "oben"), (0.5 * Lu, ra[1] + d, "oben"), (Lu, ra[2] + d, "oben")]
    if o.get("manschette"):      # Hemdmanschette schaut aus dem Ärmel
        st += [(Lu + Lf - 0.028, ra[4] + d, "oben"), (Lu + Lf - 0.027, ra[4] + 0.005, o["manschette"]),
               (Lu + Lf, ra[4] + 0.005, None)]
    else:                        # Bündchen
        st += [(Lu + Lf - 0.045, ra[4] + d + 0.003, "oben"), (Lu + Lf - 0.044, ra[4] + 0.007, "oben"),
               (Lu + Lf, ra[4] + 0.006, None)]
    return st


def arm(m, f, seite):
    mt = farben(f)
    xs, zs = f["x_schulter"], f["z_schulter"]
    J = V((xs, 0.0, zs))
    Lu, Lf = f["l_oberarm"], f["l_unterarm"]
    de, dw = f["arm_ab"]
    pose = f.get("pose_" + ("l" if seite > 0 else "r"), "haengen")
    if pose == "handy":
        E = V((xs + de + 0.006, 0.030, zs - Lu))
        t_u = V((-0.12, -0.97, 0.20)).normalized()
        W = E + t_u * Lf
    else:
        E = V((xs + de, 0.012, zs - Lu))
        W = V((xs + dw, -0.004, zs - Lu - Lf))
        t_u = (W - E).normalized()
    st = aermel_stellen(f, (E - J).length, (W - E).length)
    ringe = rohr_ringe([J, E, W], [(s, r) for s, r, _ in st], 8)
    bm = [mt[key] for _, _, key in st[:-1]]
    kuppe = J + V((0.0, 0.0, 0.75 * st[0][1]))
    with (nullcontext() if seite > 0 else m.gespiegelt()):
        huelle(m, ringe, lambda c, j, k: bm[min(max(j, 0), len(bm) - 1)], oben=True, unten=tuple(kuppe), glatt=50)
        hand(m, f, W, t_u, pose, mt["haut"])
        extra = f.get("arm_extra", {}).get("l" if seite > 0 else "r")
        if extra:
            extra(m, f, dict(mats=mt, W=W, E=E, J=J, t=t_u))
    m.gelenk(f["fig"], (seite * xs, 0.0, zs))


def hand(m, f, W, t_u, pose, haut):
    k = f["hand"]
    if pose == "handy":
        hd, ref = t_u, (0.0, 0.0, 1.0)
    else:
        hd, ref = (t_u + V((-0.06, -0.05, 0.0))).normalized(), (1.0, 0.0, 0.0)
    pfad = [W - hd * 0.02 * k, W + hd * 0.17 * k]
    ringe = rohr_ringe(pfad, [(0.0, 0.027 * k), (0.115 * k, 0.041 * k), (0.19 * k, 0.031 * k)], 8, ref=ref,
                       flach=0.42)
    huelle(m, ringe, lambda *a: haut, oben=tuple(W + hd * 0.185 * k), glatt=60)
    if pose == "handy":
        T0 = W + hd * 0.035 * k + V((-0.022, 0.0, 0.004)) * k
        T1 = T0 + hd * 0.045 * k + V((0.004, 0.0, 0.012)) * k
    else:
        T0 = W + hd * 0.03 * k + V((-0.006, -0.020, 0.0)) * k
        T1 = T0 + V((-0.008, -0.016, -0.050)) * k
    d = T1 - T0
    ringe = rohr_ringe([T0, T1], [(0.0, 0.012 * k), (d.length, 0.0095 * k)], 5)
    huelle(m, ringe, lambda *a: haut, oben=tuple(T1 + d.normalized() * 0.014 * k), glatt=60)


def aktentasche(m, f, ctx):
    """Aktentasche in der hängenden Hand (Griff vor den Fingern)."""
    mt, W = ctx["mats"], ctx["W"]
    k = f["hand"]
    cx, cy, zt = W.x + 0.006, W.y - 0.012, W.z - 0.19 * k
    m.quader((cx - 0.0425, cy - 0.205, zt - 0.30), (cx + 0.0425, cy + 0.205, zt), mt["koffer"], fase=0.014,
             kanten="x")
    gp = [(cx, cy - 0.062, zt - 0.004), (cx, cy - 0.048, zt + 0.030), (cx, cy + 0.048, zt + 0.030),
          (cx, cy + 0.062, zt - 0.004)]
    m.sweep(gp, bau.rechteck(-0.007, -0.0055, 0.007, 0.0055), mt["koffer"], normale=(1.0, 0.0, 0.0))
    for yy in (cy - 0.125, cy + 0.125):      # Schlösser flach auf der Außenseite
        m.rf("+x", cx + 0.0435, (yy - 0.013, yy + 0.013), (zt - 0.042, zt - 0.016), mt["schloss"])


def handy(m, f, ctx):
    """Handy flach in der Hand, Bildschirm zum Gesicht (leuchtend)."""
    mt, W, d = ctx["mats"], ctx["W"], ctx["t"]
    k = f["hand"]
    Zl = V((0.0, 0.40, 0.92)).normalized()
    Yl = (d - Zl * d.dot(Zl)).normalized()
    Xl = Yl.cross(Zl)
    P = W + d * 0.09 * k + V((0.0, 0.0, 0.024))
    Mx = Matrix(((Xl.x, Yl.x, Zl.x, P.x), (Xl.y, Yl.y, Zl.y, P.y), (Xl.z, Yl.z, Zl.z, P.z), (0.0, 0.0, 0.0, 1.0)))
    with m.trafo(Mx):
        m.quader((-0.036, -0.076, -0.0045), (0.036, 0.076, 0.0045), mt["handy"], fase=0.006, kanten="z")
        m.rf("+z", 0.0047, (-0.032, 0.032), (-0.070, 0.070), mt["display"])


# ==============================================================================
# Beine und Schuhe
# ==============================================================================

SCHUHE = {   # Ringe: (y ab Knöchel, Breite, Höhe); Spitze (y, z); Sohlenhöhe; Fase oben
    "sneaker": dict(hs=0.026, c=0.024, ringe=[(0.062, 0.080, 0.100), (-0.030, 0.100, 0.097), (-0.150, 0.104, 0.068),
                                              (-0.200, 0.084, 0.052)], spitze=(-0.222, 0.032)),
    "leder": dict(hs=0.016, c=0.018, ringe=[(0.058, 0.072, 0.086), (-0.030, 0.090, 0.080), (-0.155, 0.094, 0.055),
                                            (-0.212, 0.070, 0.040)], spitze=(-0.238, 0.026)),
    "stiefel": dict(hs=0.024, c=0.020, ringe=[(0.058, 0.078, 0.150), (-0.022, 0.092, 0.146), (-0.140, 0.096, 0.066),
                                              (-0.195, 0.076, 0.046)], spitze=(-0.215, 0.028)),
}


def schuh(m, f, A):
    mt = farben(f)
    s = SCHUHE[f["schuh"]]
    k = f["fuss"]
    hs, c = s["hs"], s["c"] * k
    ringe = []
    for dy, w, h in s["ringe"]:
        y = A.y + dy * k
        w, h = w * k, h * k
        x0, x1 = A.x - w / 2, A.x + w / 2
        cr = max(0.004, min(c, h - hs - 0.003, w / 2 - 0.004))    # Fase darf nie unter die Sohlenkante reichen
        pts2 = [(x0, 0.0), (x1, 0.0), (x1, hs), (x1, h - cr), (x1 - cr, h), (x0 + cr, h), (x0, h - cr), (x0, hs)]
        ringe.append([(px, y, pz) for px, pz in pts2])
    dy0, _, h0 = s["ringe"][0]
    ferse = (A.x, A.y + (dy0 + 0.014) * k, h0 * k * 0.45)
    spitze = (A.x, A.y + s["spitze"][0] * k, s["spitze"][1] * k)
    huelle(m, ringe, lambda cc, j, kk: mt["sohle"] if cc[2] < hs * 0.98 else mt["schuh"], oben=spitze, unten=ferse,
           glatt=35)


def bein(m, f, seite):
    mt = farben(f)
    xh, zh, zk, za = f["x_huefte"], f["z_huefte"], f["z_knie"], f["z_knoechel"]
    Hj, K, A = V((xh, 0.0, zh)), V((xh + 0.004, -0.008, zk)), V((xh + 0.008, 0.004, za))
    L1, L2 = (K - Hj).length, (A - K).length
    rb = f["r_bein"]          # oben, Oberschenkel, Knie, Wade, unten, Knöchel
    h = f["hose"]
    d = h["dicke"]
    art = h["art"]

    def sz(z):
        return L1 + (zk - z) / (zk - za) * L2

    if art == "jogging":
        st = [(0.0, rb[0] + d, "hose"), (0.5 * L1, rb[1] + d, "hose"), (L1 - 0.05, rb[2] + d + 0.003, "hose"),
              (L1 + 0.12, rb[3] + d, "hose"), (sz(za + 0.085), rb[4] + d + 0.006, "hose"),
              (sz(za + 0.062), rb[5] + 0.011, "hose"), (sz(za + 0.020), rb[5] + 0.010, None)]
    elif art == "jeans":
        zs_ = h.get("saum", 0.03)
        st = [(0.0, rb[0] + d, "hose"), (0.45 * L1, rb[1] + d, "hose"), (L1, rb[2] + d, "hose"),
              (L1 + 0.4 * L2, rb[3] + d, "hose")]
        if h.get("umschlag"):
            st += [(sz(zs_ + 0.047), rb[4] + d + 0.012, "hose2"), (sz(zs_ + 0.043), rb[4] + d + 0.018, "hose2"),
                   (sz(zs_), rb[4] + d + 0.018, None)]
        else:
            st += [(sz(zs_), rb[4] + d + 0.012, None)]
    else:   # anzug
        st = [(0.0, rb[0] + d, "hose"), (0.45 * L1, rb[1] + d, "hose"), (L1, rb[2] + d + 0.004, "hose"),
              (L1 + 0.45 * L2, rb[3] + d + 0.002, "hose"), (sz(0.05), rb[4] + d + 0.008, None)]
    ringe = rohr_ringe([Hj, K, A], [(s, r) for s, r, _ in st], 8)
    bm = [key for _, _, key in st[:-1]]

    def mat_fn(c, j, k):
        key = bm[min(max(j, 0), len(bm) - 1)]
        if art == "jogging" and 0 <= j < len(bm) and key == "hose":
            if k == 7 and j <= 4:
                return mt["streifen"]
            if k == 5 and j == 2:
                return mt["knie"]
        return mt[key]

    kuppe = Hj + V((0.0, 0.0, 0.7 * st[0][1]))
    with (nullcontext() if seite > 0 else m.gespiegelt()):
        huelle(m, ringe, mat_fn, oben=True, unten=tuple(kuppe), glatt=50)
        schuh(m, f, A)
    m.gelenk(f["fig"], (seite * xh, 0.0, zh))


# ==============================================================================
# Figuren anmelden
# ==============================================================================

TEILE_MENSCH = (("kopf", kopf), ("rumpf", rumpf),
                ("arm_l", lambda m, f: arm(m, f, 1)), ("arm_r", lambda m, f: arm(m, f, -1)),
                ("bein_l", lambda m, f: bein(m, f, 1)), ("bein_r", lambda m, f: bein(m, f, -1)))


def figur_anmelden(f):
    mensch(f)
    if f["fig"] in bau.spez.MENSCHEN:      # Menschen baut jetzt modelle_menschen.py (Prompt 2)
        return f
    for teil, fn in TEILE_MENSCH:
        bau.modell("%s_%s" % (f["fig"], teil))(lambda m, f=f, fn=fn: fn(m, f))
    return f


SPIELER1 = figur_anmelden(dict(
    fig="spieler1", typ="mann", H=1.76,
    farben=dict(
        haut=("plastik", "#c99a75"), lippen=("plastik", "#a5705f"), augen=("plastik", "#2a211b"),
        augenweiss=("plastik", "#ebe5da"), haar=("stoff", "#3b2a1f"),
        oben=("stoff", "#7e817f"), oben2=("stoff", "#6b6e6c"), kordel=("stoff", "#d6d1c5"),
        hose=("stoff", "#3c414a"), streifen=("stoff", "#bdb8ac"), knie=("stoff", "#474d57"),
        schuh=("stoff", "#cdc7bb"), sohle=("plastik", "#8b877f"),
    ),
    haar="kurz", haar_dicke=(0.008, 0.020, 0.012), haar_wirr=0.35,
    oben=dict(art="hoodie", dicke=0.015, band=0.010, saum=0.07, arm=0.011),
    hose=dict(art="jogging", dicke=0.009),
    schuh="sneaker",
    rumpf_extra=hoodie_extra,
))

KUNDIN = figur_anmelden(dict(
    fig="kunde_normal", typ="frau", H=1.68, kinn=0.93, mund=(0.020, 0.0042, 0.0045), nase=0.85, braue=0.7,
    ohren=False,
    farben=dict(
        haut=("plastik", "#e2bc9c"), lippen=("plastik", "#b5675e"), augen=("plastik", "#3b2d22"),
        augenweiss=("plastik", "#ebe5da"), haar=("stoff", "#b48d58"), gummi=("stoff", "#7a2e33"),
        oben=("stoff", "#c0973f"), hose=("stoff", "#44607f"), hose2=("stoff", "#5a7698"),
        tasche=("plastik", "#9a5b2e"), gurt=("stoff", "#5a3d2a"),
        schuh=("plastik", "#7b5034"), sohle=("plastik", "#3f2d21"),
    ),
    haar="zopf", haar_dicke=(0.014, 0.017, 0.016),
    oben=dict(art="pulli", dicke=0.009, band=0.006, band_h=0.035, saum=0.065, arm=0.008),
    hose=dict(art="jeans", dicke=0.004, saum=0.105, umschlag=True),
    schuh="stiefel",
    rumpf_extra=pulli_extra, kopf_extra=zopf,
))

EILIG = figur_anmelden(dict(
    fig="kunde_eilig", typ="mann", H=1.81,
    farben=dict(
        haut=("plastik", "#8d5d3f"), lippen=("plastik", "#6e4334"), augen=("plastik", "#1f1915"),
        augenweiss=("plastik", "#e6dfd3"), haar=("stoff", "#1f1b18"),
        oben=("stoff", "#2b3a55"), revers=("stoff", "#212c42"), hemd=("stoff", "#b9cde0"),
        krawatte=("stoff", "#7a2e33"),
        knopf=("plastik", "#1e1d1c"), tuch=("stoff", "#eeeae0"), hose=("stoff", "#2b3a55"),
        schuh=("lack", "#1e1d1c"), sohle=("plastik", "#3a2a20"),
        koffer=("plastik", "#6b4a31"), schloss=("metall", "#c19e55"),
        handy=("plastik", "#1e1d1c"), display=("leuchtend", "#cfe2f3", 0.8),
    ),
    haar="kurz", haar_dicke=(0.005, 0.009, 0.006),
    oben=dict(art="sakko", dicke=0.013, saum=-0.075, arm=0.009, manschette="hemd", kragen="hemd"),
    hose=dict(art="anzug", dicke=0.007),
    schuh="leder",
    pose_l="handy",
    rumpf_extra=sakko_extra, arm_extra={"l": handy, "r": aktentasche},
))


# ==============================================================================
# Taube (Rahmen "taube": rumpf, kopf, fluegel_l, fluegel_r)
# ==============================================================================

TAUBE_FARBEN = dict(koerper=("stoff", "#8b909a"), fluegel=("stoff", "#9ba0a9"), dunkel=("stoff", "#3c3e44"),
                    kopf=("stoff", "#7c818c"), hals=("stoff", "#5d7867"), schnabel=("plastik", "#3b3735"),
                    wachs=("plastik", "#ddd9d0"), auge=("plastik", "#d0752c"), fuss=("plastik", "#b9605a"))

TAUBE_KOERPER = [  # y, halbe Breite, z Mitte, halbe Höhe
    (-0.080, 0.028, 0.168, 0.030), (-0.062, 0.046, 0.152, 0.050), (-0.030, 0.056, 0.140, 0.060),
    (0.015, 0.055, 0.142, 0.055), (0.060, 0.044, 0.148, 0.042), (0.100, 0.028, 0.151, 0.024)]

TAUBE_FLUEGEL = [  # y, x Mitte, z Mitte, halbe Höhe, halbe Dicke
    (-0.045, 0.048, 0.172, 0.022, 0.010), (-0.010, 0.058, 0.162, 0.038, 0.012), (0.040, 0.056, 0.158, 0.036, 0.011),
    (0.090, 0.044, 0.158, 0.024, 0.008), (0.135, 0.030, 0.158, 0.013, 0.005)]


def _tm():
    return {k: M(*v) for k, v in TAUBE_FARBEN.items()}


def _ring_xz(y, a, zc, b, n=8, xc=0.0, versatz=0.5):
    return [(xc + a * math.cos(w), y, zc + b * math.sin(w)) for w in (2 * math.pi * (k + versatz) / n for k in range(n))]


@modell("taube_rumpf")
def taube_rumpf(m):
    mt = _tm()
    ringe = [_ring_xz(y, a, zc, b) for y, a, zc, b in TAUBE_KOERPER]
    huelle(m, ringe, lambda *a: mt["koerper"], oben=(0.0, 0.112, 0.152), unten=(0.0, -0.090, 0.176), glatt=60)
    bau.platte3d(m, [(-0.024, 0.092, 0.156), (0.024, 0.092, 0.156), (0.040, 0.182, 0.133), (-0.040, 0.182, 0.133)],
                 0.012, mt["koerper"], oben=(0.0, 0.25, 1.0))
    bau.platte3d(m, [(-0.040, 0.182, 0.133), (0.040, 0.182, 0.133), (0.044, 0.206, 0.127), (-0.044, 0.206, 0.127)],
                 0.012, mt["dunkel"], oben=(0.0, 0.25, 1.0))
    for sx in (-1, 1):
        p0, p1 = V((sx * 0.022, 0.006, 0.095)), V((sx * 0.025, -0.006, 0.010))
        ringe = rohr_ringe([p0, p1], [(0.0, 0.0065), ((p1 - p0).length, 0.0055)], 4)
        huelle(m, ringe, lambda *a: mt["fuss"], oben=True, glatt=None)
        x0, y0 = sx * 0.025, -0.006
        for tx, ty in ((-0.013, -0.030), (0.0, -0.036), (0.013, -0.030), (0.0, 0.022)):
            lg = math.hypot(tx, ty)
            qx, qy = -ty / lg * 0.0042, tx / lg * 0.0042
            pts = [(x0 + qx, y0 + qy, 0.0), (x0 - qx, y0 - qy, 0.0), (x0 + tx, y0 + ty, 0.0),
                   (x0 + tx * 0.35, y0 + ty * 0.35, 0.006)]
            netz_aussen(m, pts, [[0, 2, 3], [2, 1, 3], [1, 0, 3]], mt["fuss"],
                        innen=(x0 + tx * 0.3, y0 + ty * 0.3, 0.0015))
    m.gelenk("taube", (0.0, 0.010, 0.100))


@modell("taube_kopf")
def taube_kopf(m):
    mt = _tm()
    pfad = [V((0.0, -0.064, 0.160)), V((0.0, -0.080, 0.205)), V((0.0, -0.088, 0.233))]
    s = pfad_laengen(pfad)
    ringe = rohr_ringe(pfad, [(s[0], 0.032), (s[1], 0.025), (s[2], 0.019)], 8)
    huelle(m, ringe, lambda c, j, k: mt["hals"] if j <= 0 else mt["kopf"], oben=True, unten=True, glatt=60)
    with m.trafo(bau.T(0.0, -0.095, 0.252) @ bau.S(1.0, 1.2, 1.0)):
        m.kugel((0.0, 0.0, 0.0), 0.0215, 8, 4, mt["kopf"], rz=0.021)
    m.zyl((0.0, -0.119, 0.250), (0.0, -0.140, 0.2462), 0.0052, 4, mt["schnabel"], r1=0.0, deckel=(True, False))
    netz_aussen(m, [(0.004, -0.119, 0.2545), (-0.004, -0.119, 0.2545), (0.0, -0.127, 0.2532), (0.0, -0.117, 0.2585)],
                [[0, 1, 3], [0, 2, 1], [1, 2, 3], [0, 3, 2]], mt["wachs"], innen=(0.0, -0.1205, 0.2552))
    for sx in (-1, 1):
        sd = "+x" if sx > 0 else "-x"
        m.rf(sd, sx * 0.0205, (-0.108, -0.099), (0.2515, 0.2585), mt["auge"])
        m.rf(sd, sx * 0.0212, (-0.1055, -0.1015), (0.2535, 0.2565), mt["schnabel"])
    m.gelenk("taube", (0.0, -0.066, 0.172))


def _fl(y):
    tab = TAUBE_FLUEGEL
    for r0, r1 in zip(tab, tab[1:]):
        if r0[0] <= y <= r1[0]:
            t = (y - r0[0]) / (r1[0] - r0[0])
            return [lerp(a, b, t) for a, b in zip(r0[1:], r1[1:])]
    return list(tab[-1][1:])


def taube_fluegel(m, seite):
    mt = _tm()
    ringe = [[(x, y, z + h), (x + t, y, z), (x, y, z - h), (x - t, y, z)] for y, x, z, h, t in TAUBE_FLUEGEL]
    with (nullcontext() if seite > 0 else m.gespiegelt()):
        huelle(m, ringe, lambda c, j, k: mt["dunkel"] if j >= 3 else mt["fluegel"], oben=(0.020, 0.185, 0.156),
               unten=(0.040, -0.066, 0.176), glatt=None)
        for y0, y1 in ((0.022, 0.036), (0.055, 0.069)):
            pts = []
            for y in (y0, y1):
                x, z, h, t = _fl(y)
                nrm = V((h, 0.0, t)).normalized() * 0.0015
                pts += [tuple(V((x, y, z + h)) + nrm), tuple(V((x + t, y, z)) + nrm)]
            x, z, h, t = _fl((y0 + y1) / 2)
            netz_aussen(m, pts, [[0, 1, 3, 2]], mt["dunkel"], innen=(x - 0.01, (y0 + y1) / 2, z))
    m.gelenk("taube", (seite * 0.050, -0.050, 0.172))


modell("taube_fluegel_l")(lambda m: taube_fluegel(m, 1))
modell("taube_fluegel_r")(lambda m: taube_fluegel(m, -1))
