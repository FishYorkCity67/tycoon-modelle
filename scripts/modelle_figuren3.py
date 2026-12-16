# -*- coding: utf-8 -*-
"""
Byte Tycoon – Figuren, Teil 3: Mitarbeiterinnen und Mitarbeiter (Verkäuferin am Waffelstand, Büroangestellter,
Fabrikarbeiter, Croupière) und der Türsteher vor dem Casino.

Gebaut mit dem Mensch-Bauplan aus modelle_figuren.py (Kopf, Rumpf, Arme, Beine, Schuhe). Dazu kommen hier:
  * Farben pro Körperteil: farben_kopf / farben_rumpf / farben_arm / farben_bein ersetzen einzelne Farben, z. B.
    die Weste am Rumpf und das Hemd an den Armen
  * eigene Arme (arm3) mit weiteren Haltungen: „vorne“ (Unterarme fast waagrecht nach vorn, wie am Spieltisch),
    „falten“/„falten_u“ (Hände vor dem Bauch übereinander), „becher“ (Kaffeebecher vor der Brust); dazu
    gekrempelte Ärmel und Handschuhe
  * eigene Beine (bein3) für die Arbeitshose mit Kniepolstern und Reflexstreifen
  * Kopfbedeckungen (Cap, Bauhelm), Dutt, Brille, Bart, Ohrhörer
Unter Cap und Helm fehlen dem Kopf zwei Ringe des Oberkopfs (unsichtbar, spart Dreiecke). Namen, die in
modelle_figuren mitbenutzt werden (Haarschnitte), tragen das Präfix „f3_“.

Die Gelenke liegen wie bei allen Figuren: Hals, Schultern, Hüften; _l ist die eigene linke Seite (+X).
"""
import math
from contextlib import nullcontext

import bau
import modelle_figuren as mf
import teile
from bau import V
from modelle_figuren import farben, huelle, rohr_ringe

# Kopf ohne die beiden Ringe des Oberkopfs (für Figuren mit Cap oder Helm)
KOPF_BEDECKT = [r for r in mf.KOPF_TAB if r[0] not in (0.232, 0.258)]

mf.HAARSCHNITTE["f3_glatze"] = lambda th, zr: False


def _teil_f(f, teil):
    """Figur-Daten mit den Farben eines Körperteils (farben_<teil> ersetzt einzelne Schlüssel)."""
    over = f.get("farben_" + teil)
    if not over:
        return f
    g = dict(f)
    g["farben"] = dict(f["farben"], **over)
    return g


def _netz_zu(m, punkte, flaechen, mat, richtung, glatt=None):
    m.netz(punkte, teile._richten(punkte, flaechen, lambda i, mt: richtung), mat, glatt=glatt)


# ==============================================================================
# Arme und Hände
# ==============================================================================


def _haltung(f, pose, J, Lu, Lf, de, dw):
    """Ellbogen E, Handgelenk W, Handrichtung, Richtung, in der die Hand flach ist, und Daumen
    ((Ansatz in Handmaß), Richtung) für eine Haltung (gebaut für den linken Arm, +X)."""
    xs, zs = J.x, J.z
    if pose == "vorne":            # Unterarme nach vorn, Handflächen nach unten
        E = V((xs + 0.75 * de, 0.030, zs - 0.99 * Lu))
        t = V((-0.10, -0.97, -0.20)).normalized()
        W = E + t * Lf
        hd = (t + V((-0.04, 0.0, -0.10))).normalized()
        return E, W, hd, (0.0, 0.0, 1.0), ((-0.020, -0.004, 0.004), (-0.50, -0.86, 0.05))
    if pose in ("falten", "falten_u"):   # Hände vor dem Bauch, die linke über der rechten
        u = pose == "falten_u"
        E = V((xs + 1.2 * de, -0.045 * f["by"], zs - 0.97 * Lu))
        ziel = V((0.075 * f["bx"], (-0.205 if u else -0.222) * f["by"], f["z_huefte"] + (0.03 if u else 0.06)))
        t = (ziel - E).normalized()
        W = E + t * Lf
        hd = V((-0.88, -0.10, -0.45)).normalized()
        return E, W, hd, (0.0, 1.0, 0.0), ((-0.004, -0.014, 0.020), (-0.55, -0.15, 0.80))
    if pose == "becher":           # Unterarm angewinkelt, Becher vor der Brust
        E = V((xs + de, -0.015, zs - 0.98 * Lu))
        t = V((-0.18, -0.78, 0.60)).normalized()
        W = E + t * Lf
        hd = V((-0.22, -0.95, 0.20)).normalized()
        return E, W, hd, (1.0, 0.0, 0.0), ((-0.012, -0.006, 0.018), (-0.35, -0.70, 0.62))
    E = V((xs + de, 0.012, zs - Lu))
    W = V((xs + dw, -0.004, zs - Lu - Lf))
    t = (W - E).normalized()
    hd = (t + V((-0.06, -0.05, 0.0))).normalized()
    return E, W, hd, (1.0, 0.0, 0.0), ((-0.006, -0.020, 0.0), (-0.008, -0.016, -0.050))


def _aermel(f, Lu, Lf):
    """Stellen (Bogenlänge, Radius, Farbschlüssel danach) vom Schultergelenk bis zum Handgelenk."""
    ra, o = f["r_arm"], f["oben"]
    d = o["arm"]
    art = o.get("aermel")
    if art == "krempel":           # Ärmel bis unter den Ellbogen hochgekrempelt
        return [(0.0, ra[0] + d, "oben"), (0.5 * Lu, ra[1] + d, "oben"), (Lu + 0.015, ra[2] + d + 0.004, "oben"),
                (Lu + 0.070, ra[3] + d + 0.010, "oben"), (Lu + 0.071, ra[3] + 0.001, "haut"), (Lu + Lf, ra[4], None)]
    if art == "handschuh":         # Bündchen der Jacke, darunter die Stulpe des Handschuhs
        return [(0.0, ra[0] + d, "oben"), (0.5 * Lu, ra[1] + d, "oben"), (Lu, ra[2] + d, "oben"),
                (Lu + Lf - 0.075, ra[4] + d + 0.004, "oben"), (Lu + Lf - 0.074, ra[4] + 0.013, "handschuh"),
                (Lu + Lf, ra[4] + 0.009, None)]
    return mf.aermel_stellen(f, Lu, Lf)


def hand3(m, f, W, hd, ref, daumen, mat):
    """Hand wie in modelle_figuren, aber mit frei wählbarer Richtung, flacher Seite und Daumen."""
    k = f["hand"]
    hd = V(hd).normalized()
    pfad = [W - hd * 0.02 * k, W + hd * 0.17 * k]
    ringe = rohr_ringe(pfad, [(0.0, 0.027 * k), (0.115 * k, 0.041 * k), (0.19 * k, 0.031 * k)], 8, ref=ref,
                       flach=0.42)
    huelle(m, ringe, lambda *a: mat, oben=tuple(W + hd * 0.185 * k), glatt=60)
    ansatz, richtung = daumen
    T0 = W + hd * 0.03 * k + V(ansatz) * k
    d = V(richtung).normalized() * 0.053 * k
    T1 = T0 + d
    ringe = rohr_ringe([T0, T1], [(0.0, 0.012 * k), (d.length, 0.0095 * k)], 5)
    huelle(m, ringe, lambda *a: mat, oben=tuple(T1 + d.normalized() * 0.014 * k), glatt=60)


def arm3(m, f, seite):
    mt = farben(f)
    xs, zs = f["x_schulter"], f["z_schulter"]
    J = V((xs, 0.0, zs))
    pose = f.get("pose_" + ("l" if seite > 0 else "r"), "haengen")
    E, W, hd, ref, daumen = _haltung(f, pose, J, f["l_oberarm"], f["l_unterarm"], *f["arm_ab"])
    st = _aermel(f, (E - J).length, (W - E).length)
    ringe = rohr_ringe([J, E, W], [(s, r) for s, r, _ in st], 8)
    bm = [mt[key] for _, _, key in st[:-1]]
    kuppe = J + V((0.0, 0.0, 0.75 * st[0][1]))
    with (nullcontext() if seite > 0 else m.gespiegelt()):
        huelle(m, ringe, lambda c, j, k: bm[min(max(j, 0), len(bm) - 1)], oben=True, unten=tuple(kuppe), glatt=50)
        hand3(m, f, W, hd, ref, daumen, mt.get("handschuh", mt["haut"]))
        extra = f.get("arm_extra", {}).get("l" if seite > 0 else "r")
        if extra:
            extra(m, f, dict(mats=mt, W=W, E=E, J=J, t=(W - E).normalized(), hd=hd))
    m.gelenk(f["fig"], (seite * xs, 0.0, zs))


def becher(m, f, ctx):
    """Kaffeebecher (to go) senkrecht in der Hand, auf der Innenseite der Handfläche: Becher, Papphülse, Deckel."""
    mt, W, hd = ctx["mats"], ctx["W"], ctx["hd"]
    k = f["hand"]
    c = W + hd * 0.095 * k + V((-0.040, 0.0, 0.0))
    z0, z1 = c.z - 0.070, c.z + 0.055
    m.zyl((c.x, c.y, z0), (c.x, c.y, z1), 0.030, 8, mt["becher"], r1=0.040, deckel=(True, False), glatt=None)
    m.zyl((c.x, c.y, z0 + 0.035), (c.x, c.y, z0 + 0.085), 0.0340, 8, mt["huelse"], r1=0.0374,
          deckel=(False, False), glatt=None)
    m.zyl((c.x, c.y, z1), (c.x, c.y, z1 + 0.013), 0.042, 8, mt["deckel"], r1=0.036, deckel=(False, True), glatt=None)


# ==============================================================================
# Beine (Arbeitshose)
# ==============================================================================


def bein3(m, f, seite):
    """Weite Arbeitshose mit Kniepolster vorne (drei Facetten) und Reflexband unten am Schienbein."""
    mt = farben(f)
    xh, zh, zk, za = f["x_huefte"], f["z_huefte"], f["z_knie"], f["z_knoechel"]
    Hj, K, A = V((xh, 0.0, zh)), V((xh + 0.004, -0.008, zk)), V((xh + 0.008, 0.004, za))
    L1, L2 = (K - Hj).length, (A - K).length
    rb = f["r_bein"]
    d = f["hose"]["dicke"]

    def sz(z):
        return L1 + (zk - z) / (zk - za) * L2

    st = [(0.0, rb[0] + d, "hose"), (0.45 * L1, rb[1] + d, "hose"), (L1 - 0.065, rb[2] + d + 0.004, "knie"),
          (L1 + 0.075, rb[3] + d + 0.006, "hose"), (sz(0.33), rb[4] + d + 0.011, "reflex"),
          (sz(0.28), rb[4] + d + 0.012, "hose"), (sz(za + 0.07), rb[4] + d + 0.015, None)]
    ringe = rohr_ringe([Hj, K, A], [(s, r) for s, r, _ in st], 8)
    bm = [key for _, _, key in st[:-1]]

    def mat_fn(c, j, k):
        key = bm[min(max(j, 0), len(bm) - 1)]
        if key == "knie":
            return mt["knie"] if k in (4, 5, 6) else mt["hose"]
        return mt[key]

    kuppe = Hj + V((0.0, 0.0, 0.7 * st[0][1]))
    with (nullcontext() if seite > 0 else m.gespiegelt()):
        huelle(m, ringe, mat_fn, oben=True, unten=tuple(kuppe), glatt=50)
        mf.schuh(m, f, A)
    m.gelenk(f["fig"], (seite * xh, 0.0, zh))


# ==============================================================================
# Köpfe: Cap, Helm, Dutt, Brille, Bart, Ohrhörer
# ==============================================================================


def _schale(m, mat, yc, z0, z1, rx, ry, prof, seg=10):
    """Halbschale (Kappe, Helm) über dem Oberkopf: Profil (r, z) in Anteilen von rx/ry und z1 − z0."""
    m.dreh(prof, seg, mat, M=bau.T(0.0, yc, z0) @ bau.S(rx, ry, z1 - z0), glatt=60)


def _schirm(m, mat, yc, z0, rx, ry, winkel, breite, neig=0.15, dicke=0.006, zu=False):
    """Schirm an der Unterkante einer Schale: winkel in Grad (−90 = vorne), breite(winkel) in m.
    Oberseite, Unterseite und Außenkante."""
    innen, aussen = [], []
    for a in winkel:
        w = math.radians(a)
        c, s = math.cos(w), math.sin(w)
        p = V((rx * c, yc + ry * s, z0))
        nrm = V((c / rx, s / ry, 0.0)).normalized()
        b = breite(a)
        innen.append(p)
        aussen.append(p + nrm * b + V((0.0, 0.0, -neig * b)))
    n = len(winkel)
    unten = V((0.0, 0.0, -dicke))
    pts = [tuple(p) for p in innen] + [tuple(q) for q in aussen]
    pts += [tuple(p + unten) for p in innen] + [tuple(q + unten) for q in aussen]
    seg = range(n) if zu else range(n - 1)
    oben = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in seg]
    _netz_zu(m, pts, oben, mat, (0.0, 0.0, 1.0))
    _netz_zu(m, pts, [[2 * n + a for a in fl] for fl in oben], mat, (0.0, 0.0, -1.0))
    for i in seg:
        j = (i + 1) % n
        q = (V(pts[n + i]) + V(pts[n + j])) / 2
        aus = q - V((0.0, yc, q.z))
        _netz_zu(m, pts, [[n + i, n + j, 3 * n + j, 3 * n + i]], mat, tuple(aus))


def _kopf_masse(f, k):
    """Mitte (y) und halbe Breite/Tiefe des Kopfs auf Stirnhöhe, mit Haar."""
    ds = f["haar_dicke"][0]
    return 0.0055 * k, 0.078 * k + ds, 0.1005 * k + ds


def cap(m, f, ctx):
    """Schirmmütze: Schale über dem Oberkopf (Oberkante = Figurhöhe), Schirm vorne, Knopf oben."""
    mt, k, zh = ctx["mats"], ctx["k"], ctx["zh"]
    yc, a, b = _kopf_masse(f, k)
    z0, z1 = zh + 0.214 * k, f["H"]
    rx, ry = a + 0.006, b + 0.008
    _schale(m, mt["cap"], yc, z0, z1, rx, ry,
            [(1.0, 0.0), (0.99, 0.30), (0.94, 0.60), (0.76, 0.85), (0.40, 0.98), (0.0, 1.0)])
    _schirm(m, mt["cap"], yc, z0 + 0.004, rx, ry, [-150 + 20 * i for i in range(7)],
            lambda w: 0.072 * max(0.0, (-math.sin(math.radians(w)) - 0.5) / 0.5) ** 0.5 + 0.003, neig=0.25)


def helm(m, f, ctx):
    """Bauhelm: hohe Schale mit Mittelgrat, rundum ein Rand, vorne breiter (Oberkante = Figurhöhe)."""
    mt, k, zh = ctx["mats"], ctx["k"], ctx["zh"]
    yc, a, b = _kopf_masse(f, k)
    z0, z1 = zh + 0.210 * k, f["H"]
    rx, ry = a + 0.014, b + 0.018
    prof = [(1.0, 0.0), (0.97, 0.36), (0.84, 0.70), (0.52, 0.93), (0.0, 1.0)]
    h = z1 - 0.008 - z0
    _schale(m, mt["helm"], yc, z0, z0 + h, rx, ry, prof)
    _schirm(m, mt["helm"], yc, z0 + 0.003, rx, ry, [-90 + 36 * i for i in range(10)],
            lambda w: 0.016 + 0.030 * max(0.0, -math.sin(math.radians(w))) ** 1.5
            + 0.006 * max(0.0, math.sin(math.radians(w))), neig=0.35, dicke=0.007, zu=True)

    def prof_z(r):
        for (ra, za), (rb, zb) in zip(prof, prof[1:]):
            if rb <= r <= ra:
                return za + (zb - za) * (ra - r) / (ra - rb)
        return 1.0
    # Mittelgrat von der Stirn über den Scheitel zum Nacken (Profil: radial, quer)
    grat = [(0.0, yc + t * ry, z0 + h * prof_z(abs(t)) + 0.002) for t in (-0.86, -0.45, 0.0, 0.45, 0.86)]
    m.sweep(grat, [(-0.003, -0.011), (-0.003, 0.011), (0.009, 0.0)], mt["helm"],
            normale=(1.0, 0.0, 0.0), deckel=(False, False))


def dutt(m, f, ctx):
    """Haarknoten am Hinterkopf (Haar zurückgekämmt)."""
    mt, k, zh = ctx["mats"], ctx["k"], ctx["zh"]
    ds, do, dh = f["haar_dicke"]
    m.kugel((0.0, 0.106 * k + dh + 0.018, zh + 0.205 * k), 0.036, 8, 4, mt["haar"], rz=0.031)


def ohrringe(m, f, ctx):
    """Kleine goldene Ohrhänger unter dem Haar."""
    mt, k, zh = ctx["mats"], ctx["k"], ctx["zh"]
    for s in (-1.0, 1.0):
        x = s * (0.079 * k + f["haar_dicke"][0] * 0.5)
        m.zyl((x, 0.008, zh + 0.128 * k), (x, 0.008, zh + 0.112 * k), 0.0015, 3, mt["gold"], glatt=None)
        m.kugel((x, 0.008, zh + 0.106 * k), 0.0065, 6, 3, mt["gold"])


def croupier_kopf(m, f, ctx):
    dutt(m, f, ctx)
    ohrringe(m, f, ctx)


def brille(m, f, ctx):
    """Brille: zwei rechteckige Fassungen, Steg, Bügel bis zu den Ohren."""
    mt, k, zh, fv = ctx["mats"], ctx["k"], ctx["zh"], ctx["fv"]
    ez = zh + 0.180 * k
    prof = [(-0.0026, -0.0022), (0.0026, -0.0022), (0.0, 0.0026)]
    yr = min(fv(x, z) for x in (0.0, 0.03 * k, 0.06 * k) for z in (ez - 0.014, ez + 0.014)) - 0.010
    xi, xa = 0.009 * k, 0.062 * k
    zu_, zo = ez - 0.016, ez + 0.014
    for s in (-1.0, 1.0):
        ecken = [(s * xi, yr, zu_ + 0.003), (s * xa, yr + 0.004, zu_), (s * (xa + 0.002), yr + 0.004, zo),
                 (s * xi, yr, zo)]
        m.sweep(ecken, prof, mt["brille"], normale=(0.0, 1.0, 0.0), zu=True)
        m.stab((s * (xa + 0.002), yr + 0.006, zo - 0.003), (s * 0.087 * k, 0.010, zo - 0.010), 0.0035, 0.004,
               mt["brille"], normale=(0.0, 0.0, 1.0))
    m.stab((-xi, yr, zo - 0.004), (xi, yr, zo - 0.004), 0.004, 0.0035, mt["brille"], normale=(0.0, 0.0, 1.0))


def bart(m, f, ctx):
    """Kurzer Kinnbart mit Koteletten und Oberlippenbart (vorne auf dem Gesicht)."""
    mt, k, zh, rg = ctx["mats"], ctx["k"], ctx["zh"], ctx["ringe"]
    um = [(-0.068, 0.140), (-0.060, 0.070), (-0.030, 0.034), (0.030, 0.034), (0.060, 0.070), (0.068, 0.140),
          (0.056, 0.134), (0.030, 0.092), (0.0, 0.087), (-0.030, 0.092), (-0.056, 0.134)]
    teile.aufkleber(m, rg, [(x * k, zh + z * k) for x, z in um], mt["haar"], abstand=0.0016)
    um = [(-0.027, 0.107), (0.027, 0.107), (0.021, 0.119), (-0.021, 0.119)]
    teile.aufkleber(m, rg, [(x * k, zh + z * k) for x, z in um], mt["haar"], abstand=0.0016)


def ohrhoerer(m, f, ctx):
    """Ohrhörer im rechten Ohr, Spiralkabel hinter dem Ohr in den Kragen."""
    mt, k, zh = ctx["mats"], ctx["k"], ctx["zh"]
    m.kugel((-0.086 * k, 0.004, zh + 0.160 * k), 0.008, 6, 3, mt["augen"])
    m.rohr([(-0.088 * k, 0.010, zh + 0.152 * k), (-0.080 * k, 0.040, zh + 0.085 * k),
            (-0.060 * k, 0.062, zh - 0.010)], 0.0024, 4, mt["augen"])


def tuersteher_kopf(m, f, ctx):
    bart(m, f, ctx)
    ohrhoerer(m, f, ctx)


def verkaeufer_kopf(m, f, ctx):
    mf.zopf(m, f, ctx)
    cap(m, f, ctx)


# ==============================================================================
# Rumpf-Extras
# ==============================================================================


def schuerze_extra(m, f, ctx):
    """Latzschürze: Latz mit Logo und Halsband, frei hängender Rock bis über die Knie, Bänder und Schleife hinten."""
    mt, fv, fh = ctx["mats"], ctx["fv"], ctx["fh"]
    zh, zs, zhf, bx = f["z_hals"], f["z_schulter"], f["z_huefte"], f["bx"]
    zt, zl = zhf + 0.105, zs - 0.085           # Bund und Oberkante des Latzes
    sz = mt["schuerze"]
    teile.aufkleber(m, fv, [(-0.086 * bx, zt), (0.086 * bx, zt), (0.074 * bx, zl), (-0.074 * bx, zl)], sz,
                    abstand=0.004)
    zm = (zt + zl) / 2 + 0.01
    teile.aufkleber(m, fv, bau.kreis(0.026, 6, w0=0.0, mitte=(0.0, zm)), mt["logo"], abstand=0.0055)
    for s in (-1.0, 1.0):
        teile.band_auf(m, fv, [(s * 0.068 * bx, zl - 0.004), (s * 0.052 * bx, zh - 0.002)], 0.018, sz, abstand=0.0042)
    # Rock: hängt vom Bund gerade nach unten und etwas nach vorn, vorne und hinten sichtbar
    xs = [-0.122, -0.060, 0.0, 0.060, 0.122]
    oben = [(x * bx, fv(x * bx, zt) - 0.006, zt) for x in xs]
    y_u = min(p[1] for p in oben) - 0.032
    unten = [(x * bx * 1.30, y_u + 0.010 * abs(x) / 0.122, f["schuerze_unten"]) for x in xs]
    n = len(xs)
    pts = oben + unten
    fl = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
    _netz_zu(m, pts, fl, sz, (0.0, -1.0, 0.0))
    _netz_zu(m, pts, fl, sz, (0.0, 1.0, 0.0))
    # Bund mit Bändern nach hinten, Schleife und Enden
    teile.band_auf(m, fv, [(-0.15 * bx, zt + 0.008), (0.15 * bx, zt + 0.008)], 0.022, sz, abstand=0.0065)
    teile.band_auf(m, fh, [(-0.17 * bx, zt + 0.008), (0.17 * bx, zt + 0.008)], 0.022, sz, abstand=0.0025)
    for s in (-1.0, 1.0):
        teile.aufkleber(m, fh, [(s * 0.004, zt - 0.002), (s * 0.004, zt + 0.018), (s * 0.048, zt + 0.032),
                                (s * 0.052, zt - 0.010)], sz, abstand=0.0045)
        teile.band_auf(m, fh, [(s * 0.008, zt), (s * 0.022, zt - 0.150)], 0.020, sz, abstand=0.0045)


def buero_extra(m, f, ctx):
    """Hemd mit Kragenspitzen und Krawatte, Brusttasche mit Stift und Ausweis, Gürtel mit Schnalle."""
    mt, fv, fh = ctx["mats"], ctx["fv"], ctx["fh"]
    zh, zs, zhf, bx = f["z_hals"], f["z_schulter"], f["z_huefte"], f["bx"]
    zu = zhf + f["oben"]["saum"]
    for s in (-1.0, 1.0):
        teile.aufkleber(m, fv, [(s * 0.010, zh - 0.004), (s * 0.064 * bx, zh - 0.004), (s * 0.028, zh - 0.052)],
                        mt["hemd2"], abstand=0.0020)
    teile.aufkleber(m, fv, [(-0.011, zh - 0.006), (0.011, zh - 0.006), (0.0075, zh - 0.030), (-0.0075, zh - 0.030)],
                    mt["krawatte"], abstand=0.0034)
    teile.aufkleber(m, fv, [(-0.0065, zh - 0.030), (0.0065, zh - 0.030), (0.021, zu + 0.080), (0.0, zu + 0.050),
                            (-0.021, zu + 0.080)], mt["krawatte"], abstand=0.0030)
    tx0, tx1, tz0, tz1 = 0.050 * bx, 0.118 * bx, zs - 0.215, zs - 0.135
    teile.aufkleber(m, fv, [(tx0, tz1), (tx1, tz1), (tx1, tz0 + 0.010), (0.5 * (tx0 + tx1), tz0),
                            (tx0, tz0 + 0.010)], mt["hemd2"], abstand=0.0020)
    teile.aufkleber(m, fv, [(tx0 + 0.010, tz1 - 0.004), (tx0 + 0.016, tz1 - 0.004), (tx0 + 0.016, tz1 + 0.030),
                            (tx0 + 0.010, tz1 + 0.030)], mt["krawatte"], abstand=0.0032)
    teile.aufkleber(m, fv, [(tx0 + 0.024, tz1 - 0.050), (tx1 - 0.004, tz1 - 0.050), (tx1 - 0.004, tz1 - 0.004),
                            (tx0 + 0.024, tz1 - 0.004)], mt["schild"], abstand=0.0036)
    zg = zu + 0.018
    teile.band_auf(m, fv, [(-0.22 * bx, zg), (0.22 * bx, zg)], 0.032, mt["guertel"], abstand=0.0020)
    teile.band_auf(m, fh, [(-0.22 * bx, zg), (0.22 * bx, zg)], 0.032, mt["guertel"], abstand=0.0020)
    teile.aufkleber(m, fv, [(-0.022, zg - 0.019), (0.022, zg - 0.019), (0.022, zg + 0.019), (-0.022, zg + 0.019)],
                    mt["schild"], abstand=0.0034)


def weste_extra(m, f, ctx):
    """Warnweste über der Arbeitsjacke: zwei Reflexstreifen rundum, vorne zwei über die Brust zu den Schultern."""
    mt, fv, fh = ctx["mats"], ctx["fv"], ctx["fh"]
    zh, zhf, bx = f["z_hals"], f["z_huefte"], f["bx"]
    z_a, z_b = zhf + 0.115, zhf + 0.265
    for fn in (fv, fh):
        for z in (z_a, z_b):
            teile.band_auf(m, fn, [(-0.26 * bx, z), (0.26 * bx, z)], 0.048, mt["reflex"], abstand=0.0024)
    for s in (-1.0, 1.0):
        teile.band_auf(m, fv, [(s * 0.088 * bx, z_b + 0.024), (s * 0.070 * bx, zh - 0.006)], 0.048,
                       mt["reflex"], abstand=0.0024)


def croupier_extra(m, f, ctx):
    """Weste mit V-Ausschnitt: Bluse im Ausschnitt, Fliege, goldene Knöpfe, Namensschild."""
    mt, fv = ctx["mats"], ctx["fv"]
    zh, zs, bx = f["z_hals"], f["z_schulter"], f["bx"]
    zv = zs - 0.175 * bx
    teile.aufkleber(m, fv, [(-0.070 * bx, zh - 0.004), (0.070 * bx, zh - 0.004), (0.0, zv)], mt["bluse"],
                    abstand=0.0015)
    zk = zh - 0.016
    for s in (-1.0, 1.0):
        teile.aufkleber(m, fv, [(s * 0.004, zk - 0.005), (s * 0.030, zk - 0.012), (s * 0.030, zk + 0.012),
                                (s * 0.004, zk + 0.005)], mt["oben"], abstand=0.0035)
    teile.aufkleber(m, fv, [(-0.006, zk - 0.006), (0.006, zk - 0.006), (0.006, zk + 0.006), (-0.006, zk + 0.006)],
                    mt["oben"], abstand=0.0042)
    for i in range(3):
        z = zv - 0.035 - 0.055 * i
        teile.aufkleber(m, fv, [(-0.0065, z), (0.0, z - 0.0065), (0.0065, z), (0.0, z + 0.0065)], mt["knopf"],
                        abstand=0.0025)
    zn = zs - 0.115
    teile.aufkleber(m, fv, [(0.050 * bx, zn - 0.012), (0.108 * bx, zn - 0.012), (0.108 * bx, zn + 0.012),
                            (0.050 * bx, zn + 0.012)], mt["knopf"], abstand=0.0025)


# ==============================================================================
# Figuren anmelden
# ==============================================================================


def anmelden(f):
    mf.mensch(f)
    if f["fig"] in bau.spez.MENSCHEN:      # Menschen baut jetzt modelle_menschen.py (Prompt 2)
        return f
    arm_fn = f.get("arm_fn", arm3)
    bein_fn = f.get("bein_fn", mf.bein)
    teile_ = (("kopf", lambda m: mf.kopf(m, _teil_f(f, "kopf"))),
              ("rumpf", lambda m: mf.rumpf(m, _teil_f(f, "rumpf"))),
              ("arm_l", lambda m: arm_fn(m, _teil_f(f, "arm"), 1)),
              ("arm_r", lambda m: arm_fn(m, _teil_f(f, "arm"), -1)),
              ("bein_l", lambda m: bein_fn(m, _teil_f(f, "bein"), 1)),
              ("bein_r", lambda m: bein_fn(m, _teil_f(f, "bein"), -1)))
    for teil, fn in teile_:
        bau.modell("%s_%s" % (f["fig"], teil))(lambda m, fn=fn: fn(m))
    return f


AUGENWEISS = ("plastik", "#ebe5da")

VERKAEUFERIN = anmelden(dict(
    fig="verkaeufer", typ="frau", H=1.70, kinn=0.94, mund=(0.020, 0.0040, 0.0045), nase=0.85, braue=0.75,
    ohren=False, kopf_tab=KOPF_BEDECKT, kopf_aufsatz=0.012,
    farben=dict(
        haut=("plastik", "#e2b897"), lippen=("plastik", "#b0675e"), augen=("plastik", "#3b2d22"),
        augenweiss=AUGENWEISS, haar=("stoff", "#6b4226"), cap=("stoff", "#7d2f35"), gummi=("stoff", "#7d2f35"),
        oben=("stoff", "#7d2f35"), schuerze=("stoff", "#e4d9c4"), logo=("stoff", "#c49b3d"),
        hose=("stoff", "#39465a"),
        schuh=("stoff", "#e9e5dc"), sohle=("plastik", "#b2ab9f"),
    ),
    haar="zopf", haar_dicke=(0.012, 0.014, 0.016),
    oben=dict(art="shirt", dicke=0.006, saum=0.07, arm=0.006),
    hose=dict(art="jeans", dicke=0.004, saum=0.035),
    schuh="sneaker",
    schuerze_unten=0.585,
    rumpf_extra=schuerze_extra, kopf_extra=verkaeufer_kopf,
))

BUERO = anmelden(dict(
    fig="buero", typ="mann", H=1.78, braue=1.1, nase=1.05,
    farben=dict(
        haut=("plastik", "#e0ad8c"), lippen=("plastik", "#ad6f5f"), augen=("plastik", "#3a4a5a"),
        augenweiss=AUGENWEISS, haar=("stoff", "#4a3324"), brille=("plastik", "#2a2522"),
        oben=("stoff", "#a9c2da"), hemd2=("stoff", "#8fa9c4"), krawatte=("stoff", "#2b3c58"),
        guertel=("plastik", "#3f2d21"), schild=("schild", "#f1efe8"),
        hose=("stoff", "#5c5f66"), schuh=("lack", "#5a3d2a"), sohle=("plastik", "#2a201a"),
        becher=("plastik", "#efebe2"), deckel=("plastik", "#2a2522"), huelse=("plastik", "#a77b4f"),
    ),
    haar="kurz", haar_dicke=(0.006, 0.016, 0.008), haar_wirr=0.15,
    oben=dict(art="hemd", dicke=0.007, saum=0.035, arm=0.007, aermel="krempel"),
    hose=dict(art="anzug", dicke=0.007),
    schuh="leder",
    pose_r="becher", arm_extra={"r": becher},
    rumpf_extra=buero_extra, kopf_extra=brille,
))

ARBEITER = anmelden(dict(
    fig="arbeiter", typ="mann", H=1.82, breit=1.05, braue=1.2, nase=1.1, kinn=1.05,
    kopf_tab=KOPF_BEDECKT, kopf_aufsatz=0.035,
    farben=dict(
        haut=("plastik", "#bd8a66"), lippen=("plastik", "#94604f"), augen=("plastik", "#2a211b"),
        augenweiss=AUGENWEISS, haar=("stoff", "#5a4636"), helm=("lack", "#d6a82c"),
        oben=("stoff", "#de7233"), jacke=("stoff", "#2f3b4f"), reflex=("plastik", "#c9cbc6"),
        hose=("stoff", "#3e4a5c"), knie=("plastik", "#262626"),
        schuh=("plastik", "#2b2724"), sohle=("plastik", "#6b5a44"), handschuh=("stoff", "#b5884f"),
    ),
    farben_arm=dict(oben=("stoff", "#2f3b4f")),
    haar="kurz", haar_dicke=(0.004, 0.008, 0.006),
    oben=dict(art="weste", dicke=0.018, saum=0.03, arm=0.013, aermel="handschuh", kragen="jacke"),
    hose=dict(art="arbeit", dicke=0.013),
    schuh="stiefel", bein_fn=bein3,
    rumpf_extra=weste_extra, kopf_extra=helm,
))

CROUPIER = anmelden(dict(
    fig="croupier", typ="frau", H=1.72, kinn=0.92, mund=(0.019, 0.0040, 0.0045), nase=0.8, braue=0.65,
    ohren=False,
    farben=dict(
        haut=("plastik", "#d6a77e"), lippen=("plastik", "#a3383c"), augen=("plastik", "#2a211b"),
        augenweiss=AUGENWEISS, haar=("stoff", "#2a211d"), gold=("gold", "#c9a24c"),
        oben=("stoff", "#232226"), bluse=("stoff", "#ece8df"), knopf=("gold", "#c9a24c"),
        hose=("stoff", "#2b2b30"), schuh=("lack", "#1e1d1c"), sohle=("plastik", "#2e2a27"),
    ),
    farben_arm=dict(oben=("stoff", "#ece8df")),
    haar="zopf", haar_dicke=(0.010, 0.012, 0.012),
    oben=dict(art="weste", dicke=0.009, saum=-0.03, arm=0.006, kragen="bluse"),
    hose=dict(art="anzug", dicke=0.006),
    schuh="leder",
    pose_l="vorne", pose_r="vorne",
    rumpf_extra=croupier_extra, kopf_extra=croupier_kopf,
))

TUERSTEHER = anmelden(dict(
    fig="tuersteher", typ="mann", H=1.92, breit=1.22, tief=1.12, kinn=1.10, braue=1.3, nase=1.1,
    x_schulter=0.180 * 1.92 / 1.76 * 1.17, x_huefte=0.094 * 1.92 / 1.76 * 1.14,
    farben=dict(
        haut=("plastik", "#b07a58"), lippen=("plastik", "#8a5546"), augen=("plastik", "#161514"),
        augenweiss=AUGENWEISS, haar=("stoff", "#1c1917"),
        oben=("stoff", "#1d1d20"), revers=("stoff", "#121214"), hemd=("stoff", "#e9e6df"),
        krawatte=("stoff", "#121214"), knopf=("plastik", "#0f0f10"), tuch=("stoff", "#e9e6df"),
        hose=("stoff", "#1d1d20"), schuh=("lack", "#121110"), sohle=("plastik", "#2a2522"),
    ),
    haar="f3_glatze", haar_dicke=(0.0, 0.0, 0.0),
    oben=dict(art="sakko", dicke=0.016, saum=-0.085, arm=0.012, manschette="hemd", kragen="hemd"),
    hose=dict(art="anzug", dicke=0.009),
    schuh="leder",
    pose_l="falten", pose_r="falten_u",
    rumpf_extra=mf.sakko_extra, kopf_extra=tuersteher_kopf,
))
