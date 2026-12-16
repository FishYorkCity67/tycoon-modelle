# -*- coding: utf-8 -*-
"""
Byte Tycoon – Menschen (Prompt 2): Zubehör und Kleidungs-Details, ohne Blender nutzbar.

Jede Funktion hier gibt eine Bau-Funktion zurück, die eine Figur-Beschreibung (mensch_figuren.py) in ihre
Listen rumpf_extra (fn(K, c)), kopf_extra (fn(K, Kp, c)) oder arm_extra_l/_r (fn(K, c)) aufnimmt. Alle
Netze liegen im Raum der Figur (Meter, Ursprung zwischen den Füßen, vorne −Y, links +X); Arm-Zubehör wird
für den linken Arm gebaut (rechts spiegelt mensch_figuren). Die Material-Schlüssel (z. B. "hemd",
"krawatte") müssen in den Farben der Figur stehen.
"""
import math

import mensch_geo as g
from mensch_geo import Netz, add, sub, mul, mix, lerp, norm, cross, dot, rad, weich, drehen

WELT = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


# ==============================================================================
# Grundformen
# ==============================================================================


def senkrecht(t, ref=None):
    """(u, v) senkrecht zu t mit u × v = t; v möglichst in Richtung ref."""
    if ref is None:
        ref = (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 else (0.0, 1.0, 0.0)
    v = sub(ref, mul(t, dot(ref, t)))
    if g.laenge(v) < 1e-9:
        v = (1.0, 0.0, 0.0) if abs(t[0]) < 0.9 else (0.0, 1.0, 0.0)
        v = sub(v, mul(t, dot(v, t)))
    v = norm(v)
    u = cross(v, t)
    return u, v


def rohr(n, pts, r, seg, mat, zu=(True, True), ref=None, flach=1.0, ring_zu=False, versatz=0.0):
    """Rohr entlang pts mit Radius r (Zahl oder Liste). ref: Richtung, in die die zweite Querachse zeigt
    (Zahl, Vektor oder fn(i, p)). flach < 1 drückt den Querschnitt in dieser Richtung flach.
    ring_zu: geschlossene Schleife."""
    m = len(pts)
    rs = list(r) if isinstance(r, (list, tuple)) else [r] * m
    ringe = []
    for i in range(m):
        if ring_zu:
            a, b = pts[(i - 1) % m], pts[(i + 1) % m]
        else:
            a, b = pts[max(0, i - 1)], pts[min(m - 1, i + 1)]
        t = norm(sub(b, a))
        rr = ref(i, pts[i]) if callable(ref) else ref
        u, v = senkrecht(t, rr)
        ring = []
        for k in range(seg):
            w = 2 * math.pi * (k + versatz) / seg
            ring.append(add(pts[i], add(mul(u, rs[i] * math.cos(w)), mul(v, rs[i] * flach * math.sin(w)))))
        ringe.append(ring)
    idx = n.loft(ringe, mat)
    if ring_zu:
        n.band(idx[-1], idx[0], mat)
    else:
        if zu[0]:
            n.deckel(idx[0], mat, oben=False)
        if zu[1]:
            n.deckel(idx[-1], mat, oben=True)
    return idx


def ellipsoid(n, c, r, mat, seg=8, reihen=4, achsen=WELT, oben_flach=1.0, unten_flach=1.0):
    """Ellipsoid um c mit Halbachsen r = (rx, ry, rz) entlang der achsen."""
    ex, ey, ez = achsen
    rx, ry, rz = r
    ringe = []
    for j in range(1, reihen):
        th = math.pi * j / reihen
        z = -math.cos(th)
        s = math.sin(th)
        z *= unten_flach if z < 0 else oben_flach
        ring = []
        for k in range(seg):
            w = 2 * math.pi * k / seg
            ring.append(add(c, add(add(mul(ex, rx * s * math.cos(w)), mul(ey, ry * s * math.sin(w))),
                                   mul(ez, rz * z))))
        ringe.append(ring)
    idx = n.loft(ringe, mat)
    unten = n.p(add(c, mul(ez, -rz * unten_flach)))
    oben = n.p(add(c, mul(ez, rz * oben_flach)))
    n.spitze(idx[0], unten, mat, oben=False)
    n.spitze(idx[-1], oben, mat, oben=True)
    return idx


def kasten(n, c, h, mat, achsen=WELT, mats=None):
    """Quader um c mit halben Kantenlängen h entlang der achsen. mats: {"+x": key, …} für einzelne Seiten."""
    ex, ey, ez = achsen
    hx, hy, hz = h

    def P(sx, sy, sz):
        return add(c, add(add(mul(ex, sx * hx), mul(ey, sy * hy)), mul(ez, sz * hz)))
    seiten = {
        "+x": ([P(1, -1, -1), P(1, 1, -1), P(1, 1, 1), P(1, -1, 1)], ex),
        "-x": ([P(-1, -1, -1), P(-1, 1, -1), P(-1, 1, 1), P(-1, -1, 1)], mul(ex, -1)),
        "+y": ([P(-1, 1, -1), P(1, 1, -1), P(1, 1, 1), P(-1, 1, 1)], ey),
        "-y": ([P(-1, -1, -1), P(1, -1, -1), P(1, -1, 1), P(-1, -1, 1)], mul(ey, -1)),
        "+z": ([P(-1, -1, 1), P(1, -1, 1), P(1, 1, 1), P(-1, 1, 1)], ez),
        "-z": ([P(-1, -1, -1), P(1, -1, -1), P(1, 1, -1), P(-1, 1, -1)], mul(ez, -1)),
    }
    for nm, (q, ref) in seiten.items():
        n.f_nach(n.ring(q), (mats or {}).get(nm, mat), ref)


def rundkasten(n, c, h, fase, mat, achsen=WELT, mats=None, unten=True, oben=True, z_mat=None):
    """Quader mit abgeschrägten senkrechten Kanten und Fasen oben/unten (8 Ecken pro Ring)."""
    ex, ey, ez = achsen
    hx, hy, hz = h

    def ring(zz, ein):
        ax, ay = hx - ein, hy - ein
        fx, fy = min(fase, ax * 0.9), min(fase, ay * 0.9)
        q = [(ax, -ay + fy), (ax, ay - fy), (ax - fx, ay), (-ax + fx, ay), (-ax, ay - fy), (-ax, -ay + fy),
             (-ax + fx, -ay), (ax - fx, -ay)]
        return [add(c, add(add(mul(ex, x), mul(ey, y)), mul(ez, zz))) for x, y in q]
    f = min(fase, hz * 0.45)
    ringe = [ring(-hz, f * 0.8), ring(-hz + f, 0.0), ring(hz - f, 0.0), ring(hz, f * 0.8)]
    mats_b = [mat] * 3 if z_mat is None else [z_mat(0), z_mat(1), z_mat(2)]
    idx = n.loft(ringe, mats_b)
    if unten:
        n.deckel(idx[0], mat, oben=False)
    if oben:
        n.deckel(idx[-1], mat, oben=True)
    return idx


def platte(n, pts, dicke, mat, ref, rand_mat=None):
    """Polygon pts (eben genug) mit Dicke: Vorderseite zeigt nach ref, Rückseite um dicke dahinter."""
    ref = norm(ref)
    a = n.ring(pts)
    b = n.ring([sub(p, mul(ref, dicke)) for p in pts])
    n.f_nach(a, mat, ref)
    n.f_nach(list(reversed(b)), mat, mul(ref, -1))
    m = len(pts)
    mitte = mul(sum_v(pts), 1.0 / m)
    for k in range(m):
        k2 = (k + 1) % m
        q = [a[k], a[k2], b[k2], b[k]]
        aus = sub(mul(add(pts[k], pts[k2]), 0.5), mitte)
        n.f_nach(q, rand_mat or mat, aus)


def sum_v(pts):
    s = (0.0, 0.0, 0.0)
    for p in pts:
        s = add(s, p)
    return s


def bogen(p0, p1, durch, k=6):
    """Quadratische Bézier-Kurve von p0 über den Kontrollpunkt durch nach p1 (k+1 Punkte)."""
    out = []
    for i in range(k + 1):
        t = i / k
        out.append(add(add(mul(p0, (1 - t) ** 2), mul(durch, 2 * (1 - t) * t)), mul(p1, t * t)))
    return out


# ==============================================================================
# Rumpf: Hilfen
# ==============================================================================


def hals_ring(K, zz, zug=0.0, seg=12, phi0=0.0, phi1=360.0):
    """Punkte um den Hals (des Kopf-Teils) in Höhe zz, gegen den Uhrzeigersinn von oben, ab vorne."""
    s = K.hk / 0.23
    cy = K.hals[1] + 0.004 * s
    a, f, b = 0.054 * s + zug, 0.052 * s + zug, 0.058 * s + zug
    if K.art == "w":
        a, f, b = a * 0.95, f * 0.95, b * 0.95
    pts = []
    voll = abs(phi1 - phi0) >= 359.9
    n_ = seg if voll else seg + 1
    for k in range(n_):
        phi = rad(phi0 + (phi1 - phi0) * k / seg)
        x = a * math.sin(phi)
        y = -(f if math.cos(phi) > 0 else b) * math.cos(phi)
        pts.append((x, cy + y, zz))
    return pts


def rumpf_punkt(K, x, zz, zug=0.0, vorne=True):
    import mensch_figuren as mf
    return mf.rumpf_vorne(K, x, zz, zug) if vorne else mf.rumpf_hinten(K, x, zz, zug)


def rumpf_z(K, z0, z1, extra=()):
    """Höhen für aufgesetzte Teile zwischen z0 und z1: die Enden, alle Rumpf-Ringe dazwischen und extra – so
    liegen ihre Flächen parallel zu denen des Rumpfs und schneiden nicht in Wölbungen."""
    ringe = g.rumpf_ringe(K, [], lambda zz, a: 0.0, lambda zz, a: "o")
    lo, hi = min(z0, z1), max(z0, z1)
    rand = 0.004 * K.sc
    zs = [z0, z1] + [r[2] for r in ringe if lo + rand < r[2] < hi - rand] + [e for e in extra if lo + rand < e < hi - rand]
    zs = sorted(set(round(z, 6) for z in zs))
    return zs if z0 <= z1 else zs[::-1]


def aussen(K, p):
    """Waagerechte Außenrichtung am Rumpf."""
    d = (p[0], p[1] - 0.01 * K.sc, 0.0)
    return norm(d)


# ==============================================================================
# Rumpf: Kragen, Krawatte, Revers, Kapuze …
# ==============================================================================


def oben_zug(K, c):
    import mensch_figuren as mf
    o = c["oben"]
    return o.get("zug", mf.OBEN_ZUG.get(o["typ"], 0.008)) * K.sc


def oeffnung_ring(K, c):
    """Oberster Ring des Rumpfs (Halsausschnitt) mit der Zugabe des Oberteils."""
    zug = oben_zug(K, c)
    ringe = g.rumpf_ringe(K, [], lambda zz, art: zug, lambda zz, art: "o")
    return ringe[-1][0]


def oeffnung(K, ring, phi, extra=0.0, dz=0.0):
    """Punkt des Halsausschnitts im Winkel phi (Grad, 0 vorne, 90 = +X), extra nach außen."""
    cy = sum(p[1] for p in ring) / len(ring)
    ang = []
    for p in ring:
        ang.append(math.degrees(math.atan2(p[0], -(p[1] - cy))) % 360.0)
    order = sorted(range(len(ring)), key=lambda i: ang[i])
    ph = phi % 360.0
    for a_, b_ in zip(order, order[1:] + order[:1]):
        a0, a1 = ang[a_], ang[b_]
        span = (a1 - a0) % 360.0
        off = (ph - a0) % 360.0
        if off <= span + 1e-9:
            t = off / span if span > 0 else 0.0
            p = mix(ring[a_], ring[b_], t)
            break
    d = norm((p[0], p[1] - cy, 0.0))
    return add(add(p, mul(d, extra)), (0.0, 0.0, dz))


def hemdkragen(mat="hemd", hoehe=0.032, offen=0.030, spitze=0.050, umschlag=True):
    """Hemd-/Polokragen auf dem Halsausschnitt: Steg schmiegt sich an den Hals, der umgeschlagene Kragen fällt
    nach außen; vorne zwei Spitzen. offen: halbe Lücke vorne (m)."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=50)
        ring = oeffnung_ring(K, c)
        a0 = math.degrees(math.asin(min(0.9, offen * sc / 0.075)))
        phis = [a0 + (360 - 2 * a0) * k / 10 for k in range(11)]
        cy = sum(p[1] for p in ring) / len(ring)
        A, B, C, D = [], [], [], []
        for k, phi in enumerate(phis):
            b = oeffnung(K, ring, phi, extra=0.001 * sc, dz=-0.004 * sc)
            d = norm((b[0], b[1] - cy, 0.0))
            hinten = 0.5 - 0.5 * math.cos(rad(phi))
            h = hoehe * sc * (0.8 + 0.2 * hinten)
            top = add(add(b, mul(d, -0.014 * sc)), (0.0, 0.0, h))
            A.append(b)
            B.append(top)
            C.append(add(top, mul(d, 0.004 * sc)))
            fall = h * (0.85 if umschlag else 0.1)
            D.append(add(add(b, mul(d, 0.010 * sc)), (0.0, 0.0, h - fall + 0.006 * sc)))
        if umschlag:
            for idx_, sg in ((0, 1), (len(D) - 1, -1)):
                x, y, zz = D[idx_]
                D[idx_] = (sg * offen * sc * 0.5, y - 0.006 * sc, zz - spitze * sc * 0.6)
        IA, IB, IC, ID = n.ring(A), n.ring(B), n.ring(C), n.ring(D)
        for k in range(len(phis) - 1):
            pm = mul(add(A[k], A[k + 1]), 0.5)
            d = norm((pm[0], pm[1] - cy, 0.0))
            # Steg innen (zum Hals), Kragen außen, Unterseite des Umschlags
            n.f_nach([IA[k], IA[k + 1], IB[k + 1], IB[k]], mat, mul(d, -1.0))
            n.f_nach([IC[k], IC[k + 1], ID[k + 1], ID[k]], mat, add(d, (0.0, 0.0, 0.5)))
            n.f_nach([IB[k], IB[k + 1], IC[k + 1], IC[k]], mat, (0.0, 0.0, 1.0))
        return n
    return fn


def rollkragen(mat="hemd", hoehe=0.050):
    """Rollkragen: Schlauch vom Halsausschnitt den Hals hinauf, oben umgeschlagen."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=60)
        ring = oeffnung_ring(K, c)
        z0 = oeffnung(K, ring, 0.0)[2]
        phis = [360.0 * k / 12 for k in range(12)]
        unten = [oeffnung(K, ring, ph, extra=0.002 * sc, dz=-0.004 * sc) for ph in phis]
        oben_a = [add(p, (0.0, 0.0, 0.0)) for p in mx_hals(K, z0 + hoehe * sc, 0.010 * sc, phis)]
        oben_i = [p for p in mx_hals(K, z0 + hoehe * sc - 0.004 * sc, 0.002 * sc, phis)]
        idx = n.loft([unten, oben_a, oben_i], mat)
        return n
    return fn


def mx_hals(K, zz, zug, phis):
    s = K.hk / 0.23
    cy = K.hals[1] + 0.004 * s
    out = []
    for ph in phis:
        w = rad(ph)
        a, f, b = 0.054 * s + zug, 0.052 * s + zug, 0.058 * s + zug
        out.append((a * math.sin(w), cy - (f if math.cos(w) > 0 else b) * math.cos(w), zz + 0.012 * sc_(K) * (1 - math.cos(w)) / 2))
    return out


def sc_(K):
    return K.sc


def krawatte(mat="krawatte", breite=0.085, laenge=None, knoten=0.030):
    """Krawatte vom Knoten am Kragen bis knapp über den Gürtel (bei Sakko/Weste bis zum Ende des V-Ausschnitts,
    darunter verschwindet sie unter dem Stoff)."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        ring = oeffnung_ring(K, c)
        zug = oben_zug(K, c) + 0.003 * sc
        vorne = oeffnung(K, ring, 0.0)
        z_k = vorne[2] - 0.012 * sc
        a_ = c["oben"].get("ausschnitt")
        if a_:
            z_e = K.z[a_.get("bezug", "taille")] + a_["z_unten"] * sc + 0.004 * sc
            spitz = False
        else:
            z_e = K.z["huefte"] + (laenge if laenge is not None else 0.100) * sc
            spitz = True
        kp = (0.0, vorne[1] - 0.004 * sc, z_k)
        kasten(n, kp, (knoten * sc * 0.5, 0.008 * sc, knoten * sc * 0.55), mat,
               achsen=((1, 0, 0), (0, 1, 0), norm((0.0, -0.25, 1.0))))
        z0 = z_k - knoten * sc * 0.5
        z1 = z_e + (0.03 * sc if spitz else 0.0)
        zs = rumpf_z(K, z0, z1)
        bs = [lerp(knoten * 0.9, breite, ((z0 - zz) / max(1e-6, z0 - z1)) ** 0.6) for zz in zs]
        if spitz:
            zs.append(z_e)
            bs.append(0.0)
        L, R = [], []
        for zz, b in zip(zs, bs):
            p = rumpf_punkt(K, 0.0, zz, zug)
            p = (p[0], min(p[1], kp[1] + 0.004 * sc), p[2])
            if b == 0.0:
                L.append(p)
                R.append(p)
            else:
                L.append(add(p, (b * sc * 0.5, 0.0, 0.0)))
                R.append(add(p, (-b * sc * 0.5, 0.0, 0.0)))
        for i in range(len(zs) - 1):
            q = [n.p(R[i]), n.p(L[i]), n.p(L[i + 1]), n.p(R[i + 1])]
            n.f_nach(q, mat, (0.0, -1.0, 0.0))
        return n
    return fn


def fliege(mat="fliege"):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        vorne = oeffnung(K, oeffnung_ring(K, c), 0.0)
        m = (0.0, vorne[1] - 0.006 * sc, vorne[2] - 0.004 * sc)
        for sx in (1, -1):
            pts = [add(m, (sx * 0.006 * sc, 0.0, 0.007 * sc)), add(m, (sx * 0.055 * sc, 0.006 * sc, 0.022 * sc)),
                   add(m, (sx * 0.055 * sc, 0.006 * sc, -0.022 * sc)), add(m, (sx * 0.006 * sc, 0.0, -0.007 * sc))]
            platte(n, pts, 0.010 * sc, mat, (0.0, -1.0, 0.0))
        kasten(n, add(m, (0.0, -0.002 * sc, 0.0)), (0.009 * sc, 0.007 * sc, 0.009 * sc), mat)
        return n
    return fn


def v_ausschnitt(K, z_unten, breite_oben, z_oben=None):
    """fn(m) → True, wenn der Flächenmittelpunkt m im V-Ausschnitt vorne liegt."""
    z_o = z_oben if z_oben is not None else K.z["hals"] + 0.02 * K.sc

    def drin(m):
        if m[2] < z_unten or m[1] > 0.0:
            return False
        t = (m[2] - z_unten) / max(1e-6, z_o - z_unten)
        return abs(m[0]) < breite_oben * K.sc * min(1.0, t) + 0.004 * K.sc
    return drin


def v_einsatz():
    """Hemd-Einsatz im V-Ausschnitt (c["oben"]["ausschnitt"]): eigene Fläche knapp über dem Oberteil, damit die
    Kante sauber verläuft; Revers und Krawatte liegen darüber."""
    def fn(K, c):
        sc = K.sc
        a_ = c["oben"]["ausschnitt"]
        n = Netz(glatt=None)
        zug = oben_zug(K, c) + (0.0025 if K.art == "w" else 0.0015) * sc
        z_u = K.z[a_.get("bezug", "taille")] + a_["z_unten"] * sc
        z_o = K.z["hals"] + 0.02 * sc
        ring = oeffnung_ring(K, c)
        z_top = oeffnung(K, ring, 0.0)[2] + 0.004 * sc
        nx = 6 if K.art == "w" else 4
        reihen = []
        for zz in rumpf_z(K, z_u, z_top, extra=[lerp(z_u, z_top, 0.3)]):
            tv = (zz - z_u) / max(1e-6, z_o - z_u)
            w = a_["breite"] * sc * min(1.0, tv) + 0.004 * sc
            reihen.append([rumpf_punkt(K, (i / nx * 2 - 1) * w, zz, zug) for i in range(nx + 1)])
        I = [n.ring(r) for r in reihen]
        for j in range(len(I) - 1):
            for i in range(nx):
                n.f_nach([I[j][i], I[j][i + 1], I[j + 1][i + 1], I[j + 1][i]], a_["mat"], (0.0, -1.0, 0.0))
        return n
    return fn


REVERS_FORM = [(0.0, 0.12), (0.5, 0.85), (0.80, 1.15), (0.88, 1.05), (1.0, 0.40)]


def revers(mat="oberteil", z_knopf_rel=0.020, breite=0.070, hals_x=0.050, kragen=True):
    """Revers einer Jacke: Klappen entlang der Kante des V-Ausschnitts (c["oben"]["ausschnitt"]) vom obersten
    Knopf bis zum Hals, dazu der Kragen um den Nacken."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        zug = oben_zug(K, c)
        a_ = c["oben"].get("ausschnitt") or dict(z_unten=z_knopf_rel, breite=hals_x)
        z_u = K.z[a_.get("bezug", "taille")] + a_["z_unten"] * sc
        z_o = K.z["hals"] + 0.02 * sc
        ring = oeffnung_ring(K, c)
        z_top = oeffnung(K, ring, 60.0)[2] - 0.004 * sc
        zs = rumpf_z(K, z_u, z_top, extra=[lerp(z_u, z_top, t) for t, _ in REVERS_FORM[1:-1]])
        for sx in (1, -1):
            innen, aussen_ = [], []
            for zz in zs:
                t = (zz - z_u) / max(1e-6, z_top - z_u)
                tv = (zz - z_u) / max(1e-6, z_o - z_u)
                xi = sx * (a_["breite"] * sc * min(1.0, tv) - 0.006 * sc)
                b = breite * sc * g.tab(REVERS_FORM, t)[0]
                innen.append(rumpf_punkt(K, xi, zz, zug + 0.004 * sc))
                aussen_.append(rumpf_punkt(K, xi + sx * b, zz, zug + 0.003 * sc))
            I = n.ring(innen)
            A = n.ring(aussen_)
            for i in range(len(zs) - 1):
                n.f_nach([I[i], A[i], A[i + 1], I[i + 1]], mat, (0.0, -1.0, 0.0))
        if kragen:
            pts = [oeffnung(K, ring, phi, extra=0.006 * sc, dz=0.006 * sc) for phi in range(55, 306, 25)]
            rohr(n, pts, 0.012 * sc, 4, mat, ref=(0.0, 0.0, 1.0), flach=0.7)
        return n
    return fn


def kapuze(mat="oberteil", innen_mat=None):
    """Kapuze, die im Nacken auf dem Rücken liegt: Wulst um den Nacken und Rückenteil."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=55)
        s = K.hk / 0.23
        z0 = K.hals[2] - 0.004 * sc
        ring = oeffnung_ring(K, c)
        pts, rs = [], []
        for k in range(9):
            phi = 50 + 260 * k / 8
            hinten = 0.5 - 0.5 * math.cos(rad(phi))
            r_ = (0.014 + 0.020 * hinten) * sc
            pts.append(oeffnung(K, ring, phi, extra=r_ * 0.6, dz=r_ * 0.3))
            rs.append(r_)
        rohr(n, pts, rs, 6, mat, ref=(0.0, 0.0, 1.0), flach=0.75)
        # Rückenteil: hängt als flacher Sack über den Rücken
        zug = c["oben"].get("zug", 0.014) * sc
        z0, z1 = K.hals[2] - 0.020 * sc, K.z["brust"] - 0.040 * sc
        zs = rumpf_z(K, z0, z1)
        bs = [g.tab([(z1, 0.030), (K.z["schulter"] - 0.050 * sc, 0.100), (z0, 0.090)], zz)[0] for zz in zs]
        reihen = []
        for zz, b in zip(zs, bs):
            r = [rumpf_punkt(K, x * sc, zz, zug + 0.020 * sc, vorne=False) for x in (b, b * 0.5, 0.0, -b * 0.5, -b)]
            reihen.append(r)
        I = [n.ring(r) for r in reihen]
        for j in range(len(I) - 1):
            for i in range(4):
                n.f_nach([I[j][i], I[j][i + 1], I[j + 1][i + 1], I[j + 1][i]], mat, (0.0, 1.0, 0.2))
        return n
    return fn


def kordeln(mat="kordel", laenge=0.17, abstand=0.040):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        zug = c["oben"].get("zug", 0.014) * sc
        for sx in (1, -1):
            z0 = K.hals[2] - 0.020 * sc
            pts = [rumpf_punkt(K, sx * abstand * sc, zz, zug + 0.004 * sc)
                   for zz in (z0, z0 - laenge * 0.5 * sc, z0 - laenge * sc)]
            pts[0] = (pts[0][0], pts[0][1] - 0.006 * sc, pts[0][2])
            rohr(n, pts, 0.004 * sc, 3, mat)
        return n
    return fn


def flicken_fn(mat, x0, x1, z0_rel, z1_rel, bezug="taille", zug_extra=0.004, vorne=True, nx=2, nz=1,
               form=None):
    """Aufgesetzte Fläche (Tasche, Latz, Loch, Logo) auf dem Rumpf; z relativ zu K.z[bezug] (× sc)."""
    import mensch_figuren as mf

    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        zug = c["oben"].get("zug", mf.OBEN_ZUG.get(c["oben"]["typ"], 0.008)) * sc + zug_extra * sc
        zb = K.z[bezug]
        zs = rumpf_z(K, zb + z0_rel * sc, zb + z1_rel * sc)
        nz_ = len(zs) - 1

        def fm(u, v):
            j = int(round(v * nz_))
            zz = zs[j]
            vv = (zz - zs[0]) / max(1e-9, zs[-1] - zs[0])
            if form is not None:
                x, _ = form(u, vv)
                return x * sc, zz
            return lerp(x0, x1, u) * sc, zz
        mf.flicken(n, K, x0 * sc, x1 * sc, zs[0], zs[-1], mat, zug, nx=nx, nz=nz_, vorne=vorne, form=fm)
        return n
    return fn


def loch(mat="loch", x=0.06, z_rel=0.03, r=0.020):
    """Kleines ausgefranstes Loch im Oberteil."""
    import mensch_figuren as mf

    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        zug = c["oben"].get("zug", mf.OBEN_ZUG.get(c["oben"]["typ"], 0.008)) * sc + 0.0015 * sc
        zb = K.z["taille"] + z_rel * sc
        pts = []
        for k, f in enumerate((1.0, 0.65, 1.1, 0.75, 0.95, 0.6, 1.05)):
            w = 2 * math.pi * k / 7
            pts.append(rumpf_punkt(K, x * sc + r * sc * f * math.cos(w), zb + r * sc * f * math.sin(w), zug))
        m = rumpf_punkt(K, x * sc, zb, zug)
        I = n.ring(pts)
        q = n.p(m)
        for k in range(7):
            n.f_nach([I[k], I[(k + 1) % 7], q], mat, (0.0, -1.0, 0.0))
        return n
    return fn


def schuerze(mat="schuerze", band_mat=None, z_oben_rel=0.050, unten=0.20, breite_o=0.10, breite_u=0.19):
    """Latzschürze: Latz auf der Brust, Rock bis unter den Schritt, Nackenband und Bindebänder."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        bm = band_mat or mat
        zug = oben_zug(K, c) + 0.006 * sc
        z_o = K.z["brust"] + z_oben_rel * sc
        z_t = K.z["taille"]
        z_h = K.z["huefte"]
        z_u = K.z["schritt"] - unten * sc
        breite = [(z_u, breite_u * 1.03), (z_h, breite_u), (z_t, breite_u * 0.92), (lerp(z_t, z_o, 0.5), breite_o * 1.05),
                  (z_o, breite_o)]
        zs = rumpf_z(K, z_o, z_h) + [lerp(z_h, z_u, 0.5), z_u]
        y_h = rumpf_punkt(K, 0.0, z_h, zug)[1]
        reihen = []
        for zz in zs:
            b = g.tab(breite, zz)[0]
            r = []
            for u in (-1.0, -0.5, 0.0, 0.5, 1.0):
                x = u * b * sc
                if zz >= z_h:
                    p = rumpf_punkt(K, x, zz, zug)
                else:
                    t = (z_h - zz) / max(1e-6, z_h - z_u)
                    p0 = rumpf_punkt(K, x, z_h, zug)
                    p = (x, min(p0[1], y_h + 0.010 * sc) - 0.030 * sc * t, zz)
                r.append(p)
            reihen.append(r)
        I = [n.ring(r) for r in reihen]
        for j in range(len(I) - 1):
            for i in range(4):
                n.f_nach([I[j][i], I[j][i + 1], I[j + 1][i + 1], I[j + 1][i]], mat, (0.0, -1.0, 0.0))
        # Rückseite des Rocks (zwischen den Beinen sichtbar)
        for j in range(len(I) - 3, len(I) - 1):
            q = [I[j][0], I[j][4], I[j + 1][4], I[j + 1][0]]
            n.f_nach(q, mat, (0.0, 1.0, 0.0))
        # Nackenband
        s = K.hk / 0.23
        for sx in (1, -1):
            p0 = reihen[0][4 if sx > 0 else 0]
            hals = hals_ring(K, K.hals[2] + 0.004 * sc, zug=0.006 * sc, seg=8, phi0=sx * 40, phi1=sx * 180)
            pts = [p0, add(p0, (0.0, 0.0, 0.03 * sc))] + [hals[i] for i in (1, 3, 5, 8)]
            rohr(n, pts, 0.006 * sc, 3, bm, zu=(True, False), ref=(0.0, 0.0, 1.0), flach=0.5)
        # Bindebänder um die Taille nach hinten, Schleife hinten
        for sx in (1, -1):
            pts = []
            for k in range(6):
                phi = rad(sx * (60 + 118 * k / 5))
                a, f, b, p, cy = g.rumpf_quer(K, z_t)
                rr = 1.0 / ((abs(math.sin(phi)) / (a + zug)) ** 2.2 +
                            (abs(math.cos(phi)) / ((f if math.cos(phi) > 0 else b) + zug)) ** 2.2) ** (1 / 2.2)
                pts.append(K.haltung((rr * math.sin(phi), cy - rr * math.cos(phi), z_t)))
            rohr(n, pts, 0.008 * sc, 3, bm, ref=(0.0, 0.0, 1.0), flach=0.4)
        hinten = rumpf_punkt(K, 0.0, z_t, zug + 0.010 * sc, vorne=False)
        for sx in (1, -1):
            platte(n, [hinten, add(hinten, (sx * 0.05 * sc, 0.0, 0.025 * sc)),
                       add(hinten, (sx * 0.04 * sc, 0.0, -0.10 * sc))], 0.004 * sc, bm, (0.0, 1.0, 0.0))
        return n
    return fn


def kette(mat="kette", tiefe=0.090, r=0.005, seg=3, glieder=14):
    """Kette um den Hals, auf der Brust liegend."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=40)
        zug = oben_zug(K, c) + 0.006 * sc
        s = K.hk / 0.23
        ring = oeffnung_ring(K, c)
        pts = []
        for k in range(glieder):
            w = 2 * math.pi * k / glieder
            vorne = max(0.0, math.cos(w))
            x = 0.068 * s * math.sin(w)
            zz = K.hals[2] - 0.010 * sc - tiefe * sc * vorne ** 2.0 + 0.015 * sc * (1 - vorne)
            if math.cos(w) > 0.2:
                p = rumpf_punkt(K, x, zz, zug)
            else:
                p = oeffnung(K, ring, math.degrees(w), extra=0.004 * sc, dz=-0.004 * sc)
            pts.append(p)
        rohr(n, pts, r * sc, seg, mat, ring_zu=True, ref=lambda i, p: aussen(K, p))
        return n
    return fn


def rucksack(mat="rucksack", gurt_mat=None, breite=0.30, hoehe=0.40, tiefe=0.14):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        gm = gurt_mat or mat
        zug = c["oben"].get("zug", 0.010) * sc
        z_m = K.z["brust"] - 0.06 * sc
        r = rumpf_punkt(K, 0.0, z_m, zug, vorne=False)
        c_ = (0.0, r[1] + tiefe * sc * 0.5 + 0.004 * sc, z_m - 0.01 * sc)
        rundkasten(n, c_, (breite * sc * 0.5, tiefe * sc * 0.5, hoehe * sc * 0.5), 0.035 * sc, mat)
        # Vordertasche
        vt = (0.0, c_[1] + tiefe * sc * 0.5 + 0.020 * sc, c_[2] - hoehe * sc * 0.22)
        rundkasten(n, vt, (breite * sc * 0.36, 0.025 * sc, hoehe * sc * 0.18), 0.012 * sc, mat)
        # Träger über die Schultern
        for sx in (1, -1):
            x = sx * 0.075 * sc
            zt = K.z["schulter"] + 0.02 * sc
            p_top = rumpf_punkt(K, x, zt - 0.03 * sc, zug + 0.004 * sc, vorne=False)
            pts = [(x, c_[1] - tiefe * sc * 0.4, c_[2] + hoehe * sc * 0.35),
                   (x, p_top[1] + 0.004 * sc, zt - 0.005 * sc),
                   (x * 1.1, K.schulter[1] - 0.004 * sc, zt + 0.022 * sc),
                   add(rumpf_punkt(K, x * 1.25, K.z["schulter"] - 0.04 * sc, zug + 0.006 * sc), (0, 0, 0)),
                   rumpf_punkt(K, x * 1.45, K.z["brust"] - 0.04 * sc, zug + 0.006 * sc),
                   rumpf_punkt(K, x * 1.75, K.z["taille"] + 0.04 * sc, zug + 0.008 * sc),
                   (x * 1.9, c_[1] - tiefe * sc * 0.4, c_[2] - hoehe * sc * 0.4)]
            rohr(n, pts, 0.022 * sc, 4, gm, flach=0.25, ref=lambda i, p: aussen(K, p), versatz=0.5)
        return n
    return fn


def warnweste_zonen(K, streifen=((-0.045, -0.015), (0.035, 0.065)), bezug="taille"):
    """Höhen (relativ, × sc) zweier Reflexstreifen um den Rumpf."""
    return [(K.z[bezug] + a * K.sc, K.z[bezug] + b * K.sc) for a, b in streifen]


def traeger_streifen(mat="reflex", x=0.075, breite=0.040):
    """Senkrechte Reflexstreifen vorne über die Schultern (Warnweste)."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        zug = c["oben"].get("zug", 0.010) * sc + 0.003 * sc
        for sx in (1, -1):
            zs = rumpf_z(K, K.z["taille"] + 0.065 * sc, K.z["schulter"] - 0.04 * sc)
            L = [rumpf_punkt(K, sx * (x + breite / 2) * sc, zz, zug) for zz in zs]
            R = [rumpf_punkt(K, sx * (x - breite / 2) * sc, zz, zug) for zz in zs]
            for i in range(len(zs) - 1):
                n.f_nach([n.p(L[i]), n.p(R[i]), n.p(R[i + 1]), n.p(L[i + 1])], mat, (0.0, -1.0, 0.0))
        return n
    return fn


def pelzkragen(mat="pelz"):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=60)
        s = K.hk / 0.23
        ring = oeffnung_ring(K, c)
        pts, rs = [], []
        for k in range(11):
            phi = 20 + 320 * k / 10
            hinten = 0.5 - 0.5 * math.cos(rad(phi))
            r_ = (0.024 + 0.010 * hinten) * sc
            pts.append(oeffnung(K, ring, phi, extra=r_ * 0.5,
                                dz=r_ * 0.2 - 0.05 * sc * max(0.0, math.cos(rad(phi))) ** 2))
            rs.append(r_)
        rohr(n, pts, rs, 6, mat, ref=(0.0, 0.0, 1.0), flach=0.8)
        return n
    return fn


def knoepfe(mat="knopf", xs=(0.0,), zs_rel=(0.0,), bezug="taille", r=0.007, zug_extra=0.006):
    import mensch_figuren as mf

    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        zug = c["oben"].get("zug", mf.OBEN_ZUG.get(c["oben"]["typ"], 0.008)) * sc + zug_extra * sc
        for x in xs:
            for zr in zs_rel:
                p = rumpf_punkt(K, x * sc, K.z[bezug] + zr * sc, zug)
                d = (0.0, -1.0, 0.0)
                ring = [add(p, (r * sc * math.cos(w), 0.0, r * sc * math.sin(w)))
                        for w in (0.0, 2.1, 4.2)]
                I = n.ring(ring)
                q = n.p(add(p, (0.0, -0.002 * sc, 0.0)))
                for k in range(3):
                    n.f_nach([I[k], I[(k + 1) % 3], q], mat, d)
        return n
    return fn


# ==============================================================================
# Kopf: Brillen, Mützen, Hüte, Kopfhörer, Bart, Zopf, Dutt
# ==============================================================================


def auge_mitte(Kp, seite):
    s = Kp.s
    z0 = Kp.zeile_z["lid_u"]
    z1 = Kp.zeile_z["lid_o"]
    ze = lerp(z0, z1, 0.52)
    xc = seite * 0.0315 * s * Kp.breite
    r, cy = Kp.basis_r(math.degrees(math.atan2(abs(xc), 0.098 * s)), ze)
    yc = Kp.cy + cy - math.sqrt(max(0.0, r * r - xc * xc))
    return (xc, yc, ze)


def brille(mat="brille", glas_mat=None, sonne=False, breite=0.026, hoehe=0.017, abstand=0.013):
    """Brille: Fassung je Glas (6 Ecken), Steg, Bügel bis zum Ohr. sonne: gefüllte dunkle Gläser."""
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=None)
        for seite in (1, -1):
            xc, yc, ze = auge_mitte(Kp, seite)
            yb = yc - abstand * s
            xm = seite * max(abs(xc), breite * s + 0.004 * s)
            umriss = []
            for k, (cx_, cz_) in enumerate(((1.0, 0.55), (0.35, 1.0), (-0.9, 0.85), (-1.0, -0.25), (-0.5, -1.0),
                                            (0.75, -0.85))):
                x = xm + seite * cx_ * breite * s * (1.05 if sonne else 1.0)
                zz = ze + 0.002 * s + cz_ * hoehe * s * (1.08 if sonne else 1.0)
                yy = yb + 0.004 * s * (cx_ * seite * seite) ** 2 * (1 if cx_ > 0 else 0.3)
                umriss.append((x, yy, zz))
            if seite < 0:
                umriss = list(reversed(umriss))
            mitte = (xm, yb, ze + 0.002 * s)
            dicke = 0.0022 * s
            innen = [mix(mitte, p, 0.80) for p in umriss]
            A = n.ring(umriss)
            B = n.ring(innen)
            Ah = n.ring([add(p, (0.0, dicke, 0.0)) for p in umriss])
            Bh = n.ring([add(p, (0.0, dicke, 0.0)) for p in innen])
            for k in range(6):
                k2 = (k + 1) % 6
                n.f_nach([A[k], A[k2], B[k2], B[k]], mat, (0.0, -1.0, 0.0))
                n.f_nach([Ah[k], Ah[k2], Bh[k2], Bh[k]], mat, (0.0, 1.0, 0.0))
            if sonne or glas_mat:
                gm = glas_mat or mat
                q = n.p(add(mitte, (0.0, 0.0005 * s, 0.0)))
                for k in range(6):
                    n.f_nach([B[k], B[(k + 1) % 6], q], gm, (0.0, -1.0, 0.0))
            # Bügel: vom äußeren Rand zum Ohr
            aus = umriss[0] if seite > 0 else umriss[-1]
            r_k, cy_k = Kp.basis_r(90.0, ze + 0.004 * s)
            ohr = (seite * (r_k + 0.004 * s), Kp.cy + cy_k + 0.012 * s, ze - 0.002 * s)
            vorne = (seite * (r_k + 0.004 * s), yb + 0.012 * s, ze + 0.006 * s)
            pts = [add(aus, (0.0, 0.001 * s, 0.0)), vorne, ohr, add(ohr, (-seite * 0.004 * s, 0.020 * s, -0.020 * s))]
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                for sg in (1, -1):
                    o = (sg * seite * 0.0006 * s, 0.0, 0.0)
                    q = [n.p(add(add(a, o), (0, 0, 0.002 * s))), n.p(add(add(b, o), (0, 0, 0.002 * s))),
                         n.p(add(add(b, o), (0, 0, -0.002 * s))), n.p(add(add(a, o), (0, 0, -0.002 * s)))]
                    n.f_nach(q, mat, (sg * seite, 0.0, 0.0))
        # Steg
        l = auge_mitte(Kp, 1)
        yb = l[1] - abstand * s
        kasten(n, (0.0, yb + 0.001 * s, l[2] + 0.006 * s), (0.008 * s, 0.0015 * s, 0.0018 * s), mat)
        return n
    return fn


def _haube(Kp, th_rand, aufmass, spalten=12, reihen=3, rand_fn=None):
    """Punkte einer Kappe über dem Kopf: Reihen vom Rand (th_rand(phi)) zum Scheitel, aufmass(th, phi) über
    der Kopfhaut (Haare inklusive)."""
    rows = []
    for j in range(reihen):
        r = []
        for k in range(spalten):
            phi = 360.0 * k / spalten
            ta = th_rand(phi) if callable(th_rand) else th_rand
            th = ta * (1 - j / reihen)
            p = Kp.kugel(th, phi)
            nn = Kp.kugel_normale(th, phi)
            r.append(add(p, mul(nn, aufmass(th, phi))))
        rows.append(r)
    top = Kp.kugel(0.0, 0.0)
    return rows, add(top, (0.0, 0.0, aufmass(0.0, 0.0)))


def kappe(mat="kappe", schirm_mat=None, aufmass=0.014, schirm=0.072):
    """Baseballkappe: Haube über den Haaren, Schirm nach vorn."""
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=55)
        rows, top = _haube(Kp, lambda phi: 64.0 + 26.0 * (1 - math.cos(rad(phi))) / 2,
                           lambda th, phi: aufmass * s * (0.7 + 0.3 * th / 90.0), spalten=12, reihen=3)
        unten = [add(p, (0.0, 0.0, 0.0)) for p in rows[0]]
        innen = [mix(p, (Kp.cx, Kp.cy, p[2]), 0.06) for p in unten]
        idx = n.loft([innen] + rows, mat)
        n.spitze(idx[-1], n.p(top), mat, oben=True)
        # Schirm: vorne, leicht gebogen
        sm = schirm_mat or mat
        vor = []
        hint = []
        for k in range(5):
            phi = -48 + 96 * k / 4
            th_s = 64.0 + 26.0 * (1 - math.cos(rad(phi))) / 2
            p = Kp.kugel(th_s, phi)
            nn = Kp.kugel_normale(th_s, phi)
            b = add(p, mul(nn, aufmass * s * 0.8))
            hint.append(b)
            d = norm((math.sin(rad(phi)), -math.cos(rad(phi)), 0.0))
            ll = schirm * s * max(0.12, math.cos(rad(phi * 1.75)))
            vor.append(add(add(b, mul(d, ll)), (0.0, 0.0, -0.006 * s - 0.006 * s * math.cos(rad(phi)))))
        H = n.ring(hint)
        V = n.ring(vor)
        Hu = n.ring([add(p, (0, 0, -0.004 * s)) for p in hint])
        Vu = n.ring([add(p, (0, 0, -0.004 * s)) for p in vor])
        for k in range(4):
            n.f_nach([H[k], H[k + 1], V[k + 1], V[k]], sm, (0.0, -0.2, 1.0))
            n.f_nach([Hu[k], Hu[k + 1], Vu[k + 1], Vu[k]], sm, (0.0, 0.2, -1.0))
            n.f_nach([V[k], V[k + 1], Vu[k + 1], Vu[k]], sm, (0.0, -1.0, 0.0))
        # Knopf oben
        kasten(n, add(top, (0.0, 0.0, 0.002 * s)), (0.006 * s, 0.006 * s, 0.003 * s), mat)
        return n
    return fn


def helm(mat="helm", aufmass=0.030):
    """Bauhelm: hohe Schale mit Mittelgrat und umlaufender Krempe (vorne länger)."""
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=45)
        sp = 10
        rows, top = _haube(Kp, 78.0, lambda th, phi: aufmass * s * (1.0 + 0.25 * (1 - th / 78.0)), spalten=sp,
                           reihen=3)
        # Krempe: außen am Rand
        rand = rows[0]
        krempe_o, krempe_u = [], []
        for k, p in enumerate(rand):
            phi = 360.0 * k / sp
            d = norm((math.sin(rad(phi)), -math.cos(rad(phi)), 0.0))
            ll = (0.028 + 0.022 * max(0.0, math.cos(rad(phi)))) * s
            q = add(add(p, mul(d, ll)), (0.0, 0.0, -0.010 * s))
            krempe_o.append(q)
            krempe_u.append(add(q, (0.0, 0.0, -0.006 * s)))
        unten_innen = [add(p, (0.0, 0.0, -0.008 * s)) for p in rand]
        idx = n.loft([unten_innen, krempe_u, krempe_o] + rows, mat)
        n.spitze(idx[-1], n.p(top), mat, oben=True)
        # Grat über die Mitte
        pts = [rows[1][0], rows[2][0], top, rows[2][sp // 2], rows[1][sp // 2]]
        pts = [add(p, (0.0, 0.0, 0.004 * s)) for p in pts]
        rohr(n, pts, 0.010 * s, 3, mat, ref=(1.0, 0.0, 0.0), flach=0.6)
        return n
    return fn


def hut(mat="hut", band_mat="hutband", aufmass=0.018, hoehe=0.105, krempe=0.055):
    """Herrenhut (Fedora): ovale Krone mit Kniff, Band, ringsum Krempe."""
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=50)
        sp = 10
        th_r = 66.0
        basis = []
        for k in range(sp):
            phi = 360.0 * k / sp
            p = Kp.kugel(th_r, phi)
            nn = Kp.kugel_normale(th_r, phi)
            basis.append(add(p, mul(nn, aufmass * s)))
        zb = sum(p[2] for p in basis) / sp
        cx = sum(p[0] for p in basis) / sp
        cy = sum(p[1] for p in basis) / sp
        basis = [(p[0], p[1], zb) for p in basis]
        band_o = [(p[0], p[1], zb + 0.022 * s) for p in basis]
        mitte_ = [(cx + (p[0] - cx) * 0.97, cy + (p[1] - cy) * 0.97, zb + 0.065 * s) for p in basis]
        oben_ = []
        for k, p in enumerate(basis):
            phi = 360.0 * k / sp
            kniff = 0.012 * s * max(0.0, math.cos(rad(phi))) + 0.008 * s
            oben_.append((cx + (p[0] - cx) * 0.86, cy + (p[1] - cy) * 0.86, zb + hoehe * s - kniff))
        # Krempe
        kr_i = [(cx + (p[0] - cx) * 1.0, cy + (p[1] - cy) * 1.0, zb - 0.002 * s) for p in basis]
        kr_a = []
        for k, p in enumerate(basis):
            phi = 360.0 * k / sp
            d = norm((p[0] - cx, p[1] - cy, 0.0))
            hoch = 0.012 * s * abs(math.sin(rad(phi)))           # an den Seiten aufgebogen
            kr_a.append(add(add(p, mul(d, krempe * s)), (0.0, 0.0, -0.004 * s + hoch - 0.008 * s *
                                                         max(0.0, math.cos(rad(phi))))))
        kr_au = [add(p, (0.0, 0.0, -0.004 * s)) for p in kr_a]
        kr_iu = [add(p, (0.0, 0.0, -0.006 * s)) for p in kr_i]
        idx = n.loft([kr_iu, kr_au, kr_a, kr_i], mat)
        idx2 = n.loft([basis, band_o, mitte_, oben_], [band_mat, mat, mat])
        # Deckel mit Mittelkniff
        top = n.p((cx, cy + 0.004 * s, zb + hoehe * s - 0.018 * s))
        n.spitze(idx2[-1], top, mat, oben=True)
        return n
    return fn


def kopfhoerer(mat="kopfhoerer", polster_mat=None):
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=45)
        zc = (Kp.zeile_z["nase0"] + Kp.zeile_z["braue"]) / 2
        pts = []
        for k in range(9):
            w = math.pi * k / 8
            th = 90.0 - 180.0 * k / 8
            phi = 92.0 if th >= 0 else -92.0
            q = Kp.kugel(abs(th) if th != 0 else 0.0, phi if th != 0 else 0.0)
            nn = Kp.kugel_normale(abs(th), phi)
            pts.append(add(q, mul(nn, 0.024 * s)))
        pts = [p for p in pts if p[2] > zc + 0.02 * s]
        rohr(n, pts, 0.007 * s, 4, mat, ref=(0.0, 1.0, 0.0), flach=0.5)
        pm = polster_mat or mat
        for seite in (1, -1):
            r, cy = Kp.basis_r(92.0, zc)
            c_ = (seite * (r + 0.020 * s), Kp.cy + cy + 0.006 * s, zc)
            ex = (seite * 1.0, 0.0, 0.0)
            if seite > 0:
                ellipsoid(n, c_, (0.030 * s, 0.040 * s, 0.014 * s), mat, seg=6, reihen=3,
                          achsen=((0.0, 1.0, 0.0), (0.0, 0.0, 1.0), ex))
            else:
                ellipsoid(n, c_, (0.040 * s, 0.030 * s, 0.014 * s), mat, seg=6, reihen=3,
                          achsen=((0.0, 0.0, 1.0), (0.0, 1.0, 0.0), ex))
        return n
    return fn


def bart(mat="haare", voll=True, schnurrbart=True, dicke=0.005):
    """Bart als Schale über Kinn, Kiefer und Oberlippe (Mund bleibt frei)."""
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=45)
        zeilen = ["hals1", "kiefer", "kinn", "ulippe", "mund", "olippe", "nase0"]
        reihen = [Kp.zeile(nm) for nm in zeilen]
        m = len(reihen[0])
        # nur die vordere Hälfte (Spalten mit y vor der Ohrachse)
        front = sorted([k for k in range(m) if reihen[2][k][1] < Kp.cy + 0.006 * s],
                       key=lambda k: (k - m // 2) % m)
        cxy = (Kp.cx, Kp.cy)

        def raus(p, extra=1.0):
            d = norm((p[0] - cxy[0], p[1] - cxy[1], 0.0))
            return add(p, mul(d, dicke * s * extra))
        pts = [[raus(r[k], 1.0 if j > 0 else 0.6) for k in front] for j, r in enumerate(reihen)]
        I = [n.ring(r) for r in pts]
        # Reihenfolge der Spalten: front ist aufsteigend nach k; Lauf über k gegen den Uhrzeigersinn von oben
        w = len(front)
        for j in range(len(I) - 1):
            nm = zeilen[j]
            for i in range(w - 1):
                if (front[i + 1] - front[i]) % m != 1:
                    continue
                q = [I[j][i], I[j][i + 1], I[j + 1][i + 1], I[j + 1][i]]
                mm = mul(sum_v([n.pts[t] for t in q]), 0.25)
                mund = nm in ("ulippe", "mund") and abs(mm[0]) < 0.026 * s
                if mund:
                    continue
                if nm == "olippe" and not schnurrbart:
                    continue
                if nm == "olippe" and abs(mm[0]) > 0.030 * s:
                    continue
                if not voll and nm in ("hals1", "kiefer") and abs(mm[0]) > 0.035 * s:
                    continue
                d = norm((mm[0] - cxy[0], mm[1] - cxy[1], -0.3 if j == 0 else 0.0))
                n.f_nach(q, mat, d)
        return n
    return fn


def zopf(mat="haare", laenge=0.20, dicke=0.030, hoch=0.0):
    """Pferdeschwanz: vom Hinterkopf nach unten hängend, mit Haargummi."""
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=50)
        th = 70.0 - hoch
        a = Kp.kugel(th, 180.0)
        nn = Kp.kugel_normale(th, 180.0)
        p0 = add(a, mul(nn, 0.006 * s))
        p1 = add(p0, mul(nn, 0.022 * s))
        pts = [p0, p1, add(p1, (0.0, 0.020 * s, -0.050 * s)), add(p1, (0.0, 0.016 * s, -laenge * 0.6 * s)),
               add(p1, (0.0, 0.004 * s, -laenge * s))]
        rs = [dicke * 0.6 * s, dicke * 0.55 * s, dicke * s, dicke * 0.8 * s, dicke * 0.25 * s]
        rohr(n, pts, rs, 6, mat, zu=(True, True))
        return n
    return fn


def dutt(mat="haare", r=0.042, th=40.0):
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=50)
        a = Kp.kugel(th, 180.0)
        nn = Kp.kugel_normale(th, 180.0)
        c_ = add(a, mul(nn, r * 0.75 * s))
        ez = nn
        ex = (1.0, 0.0, 0.0)
        ey = cross(ez, ex)
        ellipsoid(n, c_, (r * s, r * s, r * 0.75 * s), mat, seg=8, reihen=4, achsen=(ex, ey, ez))
        return n
    return fn


def haarband(mat="haarband", breite=0.020):
    """Stirnband (Sport)."""
    def fn(K, Kp, c):
        s = Kp.s
        n = Netz(glatt=50)
        pts = []
        for k in range(12):
            phi = 360.0 * k / 12
            th = 62.0 + 20.0 * (1 - math.cos(rad(phi))) / 2
            p = Kp.kugel(th, phi)
            nn = Kp.kugel_normale(th, phi)
            pts.append(add(p, mul(nn, 0.010 * s)))
        rohr(n, pts, breite * 0.5 * s, 3, mat, ring_zu=True, flach=0.35,
             ref=lambda i, p: norm((p[0] - Kp.cx, p[1] - Kp.cy, 0.0)), versatz=0.5)
        return n
    return fn


# ==============================================================================
# Arme: Uhr, Manschette, getragene Dinge (linker Arm, Hand in Ruhe hängend)
# ==============================================================================


def hand_rahmen(K):
    """Griffpunkt W und Achsen d (zur Hand nach unten), u (nach außen), v (nach hinten) des linken Arms."""
    d, u, v = K.arm_rahmen()
    return K.griffpunkt(), d, u, v


def uhr(mat="uhr", glas_mat=None, t_rel=-0.035):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        t = K.Lo + K.Lu + t_rel * sc
        r0 = g.arm_ring(K, t - 0.009 * sc, zug=0.0025 * sc, seg=8)
        r1 = g.arm_ring(K, t + 0.009 * sc, zug=0.0025 * sc, seg=8)
        idx = n.loft([r0, r1], mat)
        d, u, v = K.arm_rahmen()
        c_ = add(g.arm_achse(K, t), mul(u, 0.022 * sc))
        kasten(n, c_, (0.005 * sc, 0.016 * sc, 0.015 * sc), mat, achsen=(u, v, mul(d, -1.0)),
               mats={"+x": glas_mat or mat})
        return n
    return fn


def manschette(mat="hemd", laenge=0.030):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        t_hg = K.Lo + K.Lu
        rs = [g.arm_ring(K, t_hg - 0.004 * sc, zug=0.004 * sc), g.arm_ring(K, t_hg - 0.004 * sc, zug=0.007 * sc),
              g.arm_ring(K, t_hg - laenge * sc - 0.012 * sc, zug=0.008 * sc)]
        idx = n.loft(rs, mat)
        return n
    return fn


def aktentasche(mat="tasche", beschlag_mat="beschlag"):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        W, d, u, v = hand_rahmen(K)
        top = add(W, mul(d, 0.040 * sc))
        c_ = add(top, mul(d, 0.150 * sc))
        rundkasten(n, c_, (0.050 * sc, 0.200 * sc, 0.150 * sc), 0.012 * sc, mat, achsen=(u, v, mul(d, -1.0)),
                   unten=False)
        pts = [add(top, mul(v, 0.050 * sc)), add(add(W, mul(v, 0.040 * sc)), mul(d, -0.004 * sc)),
               add(add(W, mul(v, -0.040 * sc)), mul(d, -0.004 * sc)), add(top, mul(v, -0.050 * sc))]
        rohr(n, pts, 0.008 * sc, 3, mat)
        kasten(n, add(top, mul(d, 0.022 * sc)), (0.052 * sc, 0.13 * sc, 0.008 * sc), beschlag_mat,
               achsen=(u, v, mul(d, -1.0)))
        return n
    return fn


def handtasche(mat="tasche", beschlag_mat="beschlag"):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        W, d, u, v = hand_rahmen(K)
        top = add(W, mul(d, 0.075 * sc))
        c_ = add(top, mul(d, 0.090 * sc))
        rundkasten(n, c_, (0.045 * sc, 0.135 * sc, 0.090 * sc), 0.020 * sc, mat, achsen=(u, v, mul(d, -1.0)))
        pts = bogen(add(top, mul(v, 0.08 * sc)), add(top, mul(v, -0.08 * sc)), add(W, mul(d, -0.06 * sc)), 4)
        rohr(n, pts, 0.006 * sc, 3, mat)
        return n
    return fn


def stoffbeutel(mat="beutel", inhalt_mat=None):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        W, d, u, v = hand_rahmen(K)
        top = add(W, mul(d, 0.20 * sc))
        c_ = add(top, mul(d, 0.17 * sc))
        h = (0.050 * sc, 0.180 * sc, 0.170 * sc)
        rundkasten(n, c_, h, 0.03 * sc, mat, achsen=(u, v, mul(d, -1.0)), oben=False)
        # Henkel (beide zusammen in der Faust)
        pts = [add(top, mul(v, 0.10 * sc)), add(W, mul(d, -0.012 * sc)), add(top, mul(v, -0.10 * sc))]
        rohr(n, pts, 0.008 * sc, 3, mat, flach=0.4, ref=u)
        if inhalt_mat:
            # Lauch / Baguette schaut oben heraus
            rohr(n, [add(top, mul(v, 0.06 * sc)), add(add(top, mul(v, 0.11 * sc)), mul(d, -0.16 * sc))],
                 0.020 * sc, 5, inhalt_mat)
        return n
    return fn


def handy(mat="handy", bild_mat="display"):
    """Handy in der Hand, Bildschirm zur Daumenseite (nach dem Beugen des Arms nach oben zum Gesicht)."""
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        W, d, u, v = hand_rahmen(K)
        c_ = add(add(add(W, mul(v, -0.026 * sc)), mul(d, 0.030 * sc)), mul(u, -0.004 * sc))
        h = (0.036 * sc, 0.0045 * sc, 0.074 * sc)
        kasten(n, c_, h, mat, achsen=(u, v, mul(d, -1.0)))
        # Bildschirm: knapp vor der Vorderseite (−v)
        e = add(c_, mul(v, -0.0048 * sc))
        q = [add(add(e, mul(u, sx * 0.032 * sc)), mul(d, sz * 0.068 * sc)) for sx, sz in
             ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        n.f_nach(n.ring(q), bild_mat, mul(v, -1.0))
        return n
    return fn


def notizblock(mat="block", papier_mat="papier"):
    def fn(K, c):
        sc = K.sc
        n = Netz(glatt=None)
        W, d, u, v = hand_rahmen(K)
        c_ = add(add(W, mul(v, -0.040 * sc)), mul(d, 0.050 * sc))
        kasten(n, c_, (0.055 * sc, 0.006 * sc, 0.080 * sc), papier_mat, achsen=(u, v, mul(d, -1.0)),
               mats={"+y": mat, "-z": mat})
        # Spirale oben (zur Hand hin)
        kasten(n, add(c_, mul(d, -0.083 * sc)), (0.050 * sc, 0.006 * sc, 0.004 * sc), mat,
               achsen=(u, v, mul(d, -1.0)))
        return n
    return fn


def leine(mat="leine", clip_mat="beschlag", ziel=None):
    """Hundeleine aus der Faust in einem Bogen bis zum Ziel (Figurraum des linken Arms, also gespiegelt
    angeben, wenn die Leine rechts gehalten wird)."""
    def fn(K, c, rahmen=None):
        sc = K.sc
        n = Netz(glatt=None)
        W, d, u, v = rahmen or hand_rahmen(K)
        p0 = add(W, mul(d, 0.04 * sc))
        e = add(ziel, (0.0, 0.0, 0.030))
        cpt = add(mul(add(p0, e), 0.5), (0.0, 0.0, -0.20))
        pts = [add(W, mul(d, -0.03 * sc))] + bogen(p0, e, cpt, 5)
        rohr(n, pts, 0.0065, 4, mat, ref=(0.0, 0.0, 1.0))
        kasten(n, add(ziel, (0.0, 0.0, 0.016)), (0.007, 0.007, 0.016), clip_mat)
        return n
    return fn
