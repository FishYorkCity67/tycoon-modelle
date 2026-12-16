# -*- coding: utf-8 -*-
"""
Byte Tycoon – Menschen (Prompt 2): Kleidung und die einzelnen Figuren, ohne Blender nutzbar.

    import mensch_figuren as mf
    teile, punkte, farben = mf.figur("kunde_normal")
    # teile: {"kopf": ([Netz, …], gelenk), "rumpf": …, "arm_l": …, …}
    # punkte: Andockpunkte des Rahmens (Gelenke + Knie, Ellbogen, Taille, Hände, Auge) in Metern
    # farben: Material-Schlüssel → (mat, "#rrggbb", rolle oder None)
"""
import math

import mensch_geo as g
import mensch_extras as mx
from mensch_geo import Netz, add, sub, mul, mix, lerp, norm, cross, dot, rad, weich, gauss

# ==============================================================================
# Rumpf mit Kleidung
# ==============================================================================

OBEN_SAUM = {        # Saum des Oberteils über der Hüfte (m, Bezugsgröße); None = in der Hose
    "tshirt": 0.040, "hoodie": -0.015, "pulli": 0.020, "hemd": None, "polo": 0.040, "sakko": -0.080,
    "weste": None, "strick": -0.030, "mantel": None, "bluse": None, "sportshirt": 0.030, "jeansjacke": 0.035,
    "blazer": -0.060,
}
OBEN_ZUG = {"tshirt": 0.006, "hoodie": 0.014, "pulli": 0.010, "hemd": 0.005, "polo": 0.006, "sakko": 0.013,
            "weste": 0.007, "strick": 0.011, "mantel": 0.020, "bluse": 0.005, "sportshirt": 0.003,
            "jeansjacke": 0.012, "blazer": 0.011, "pelz": 0.030}


def rumpf_vorne(K, x, zz, zug=0.0):
    """Punkt auf der Vorderseite des Rumpfs bei (x, z) – für aufgesetzte Teile (Revers, Krawatte, Taschen)."""
    a, f, b, p, cy = g.rumpf_quer(K, zz)
    a += zug
    f += zug
    xx = max(-0.98 * a, min(0.98 * a, x))
    y = -f * (1 - abs(xx / a) ** p) ** (1.0 / p)
    y = g.brust_form(K, zz, 0.0, xx, y)
    return K.haltung((xx, y + cy, zz))


def rumpf_hinten(K, x, zz, zug=0.0):
    a, f, b, p, cy = g.rumpf_quer(K, zz)
    a += zug
    b += zug
    xx = max(-0.98 * a, min(0.98 * a, x))
    y = b * (1 - abs(xx / a) ** p) ** (1.0 / p)
    return K.haltung((xx, y + cy, zz))


def flicken(n, K, x0, x1, z0, z1, mat, zug, nx=2, nz=2, vorne=True, form=None):
    """Aufgesetzte Fläche auf Rumpf-Vorder- oder Rückseite (Tasche, Latz, Einsatz): Gitter nx × nz.
    form(u, v) → (x, z) bildet das Einheitsquadrat ab (für Trapeze, Dreiecke)."""
    fn = rumpf_vorne if vorne else rumpf_hinten
    reihen = []
    for j in range(nz + 1):
        r = []
        for i in range(nx + 1):
            uu, vv = i / nx, j / nz
            if form is not None:
                x, zz = form(uu, vv)
            else:
                x, zz = lerp(x0, x1, uu), lerp(z0, z1, vv)
            r.append(fn(K, x, zz, zug))
        reihen.append(r)
    I = [n.ring(r) for r in reihen]
    for j in range(nz):
        for i in range(nx):
            q = [I[j][i], I[j][i + 1], I[j + 1][i + 1], I[j + 1][i]]
            if not vorne:
                q.reverse()
            n.f(q, mat)
    return I


def streifen(n, pts, breite, mat, normal_fn, dicke=0.0):
    """Band entlang einer Punktfolge (Träger, Gurt, Kette): Breite quer zur Laufrichtung und zur Normalen."""
    links, rechts = [], []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        t = norm(sub(b, a))
        nn = normal_fn(p)
        q = norm(cross(nn, t))
        links.append(add(add(p, mul(q, breite / 2)), mul(nn, dicke)))
        rechts.append(add(add(p, mul(q, -breite / 2)), mul(nn, dicke)))
    A = n.ring(rechts)
    B = n.ring(links)
    for i in range(len(pts) - 1):
        f = [A[i], A[i + 1], B[i + 1], B[i]]
        pa, pb, pc = n.pts[f[0]], n.pts[f[1]], n.pts[f[2]]
        nn = cross(sub(pb, pa), sub(pc, pa))
        if dot(nn, normal_fn(pts[i])) < 0:
            f.reverse()
        n.f(f, mat)


def rumpf_normale(K, p):
    """Grobe Außennormale am Rumpf (waagerecht vom Rumpfmittelpunkt weg)."""
    c = (0.0, 0.0, p[2])
    d = sub(p, c)
    return norm((d[0], d[1], 0.0))


def rumpf_teil(K, c):
    o = c["oben"]
    u = c["unten"]
    sc = K.sc
    typ = o["typ"]
    zug_o = o.get("zug", OBEN_ZUG.get(typ, 0.008)) * sc
    zug_u = u.get("zug_rumpf", 0.004) * sc
    saum_rel = o.get("saum", OBEN_SAUM.get(typ))
    extra = []
    z_saum = None
    if saum_rel is not None:
        z_saum = K.z["huefte"] + saum_rel * sc
        extra += [(z_saum - 0.003 * sc, "saum_u"), (z_saum, "saum")]
        if o.get("bund"):
            extra.append((z_saum + o["bund"] * sc, "bund"))
    z_g = K.z["huefte"] + u.get("bund_hoehe", 0.075) * sc
    guertel = u.get("guertel")
    if guertel and z_saum is None:
        extra += [(z_g - 0.017 * sc, "guertel_u"), (z_g + 0.017 * sc, "guertel_o")]
    elif z_saum is None:
        # Bund ohne Gürtel: Stufe zwischen Oberteil und Hose
        extra += [(z_g - 0.006 * sc, "bund_u"), (z_g, "bund_o")]
        guertel = None
    else:
        guertel = None

    zonen = []
    for bezug, r0, r1, zm in o.get("zonen", []):
        z0, z1 = K.z[bezug] + r0 * sc, K.z[bezug] + r1 * sc
        zonen.append((z0, z1, zm))
        extra += [(z0, "zone"), (z1, "zone")]

    def zugabe(zz, art):
        if art == "boden":
            return zug_u * 0.6
        if art in ("guertel_u", "guertel_o"):
            return zug_u + 0.004 * sc
        if art == "saum_u":
            return zug_u
        if art == "bund_u":
            return zug_u
        if z_saum is not None:
            return zug_o if zz >= z_saum - 1e-6 else zug_u
        return zug_o if zz >= z_g - 1e-6 else zug_u

    def mat_band(zz, art):
        if art == "guertel_u":
            return "guertel"
        if art in ("saum_u", "bund_u"):
            return "oberteil" if art == "saum_u" else "hose"
        if art == "bund_o":
            return "oberteil"
        if z_saum is not None:
            return "oberteil" if zz >= z_saum - 0.004 * sc else "hose"
        return "oberteil" if zz >= z_g + 0.017 * sc - 1e-6 else "hose"

    def mat_band_z(zz, art):
        m_ = mat_band(zz, art)
        if m_ == "oberteil":
            for z0, z1, zm in zonen:
                if z0 - 1e-6 <= zz < z1 - 1e-6:
                    return zm
        return m_

    form_fn = o.get("form")
    ringe = g.rumpf_ringe(K, extra, zugabe, mat_band_z, form_fn=form_fn)

    n = Netz(glatt=68)
    mat_fn = o.get("mat_fn")
    pts_ringe = [r[0] for r in ringe]
    mats = [r[1] for r in ringe[:-1]]
    if mat_fn is None:
        idx = n.loft(pts_ringe, mats)
    else:
        idx = n.loft(pts_ringe, lambda j, k, m: mat_fn(m, mats[j]) or mats[j])
    # unten: Fächer zum Schritt, oben: Fächer in den Hals (vom Kopf verdeckt)
    unten = n.p(K.haltung((0.0, 0.012 * sc, K.z["schritt"] - 0.012 * sc)))
    n.spitze(idx[0], unten, "hose", oben=False)
    oben = n.p(K.haltung((0.0, K.hals[1] - 0.004 * sc, K.z["hals"] + 0.004 * sc)))
    n.spitze(idx[-1], oben, mats[-1] if o.get("hals_mat") is None else o["hals_mat"], oben=True)
    netze = [n]
    if o.get("ausschnitt"):
        netze.append(mx.v_einsatz()(K, c))
    for fn in c.get("rumpf_extra", []):
        r = fn(K, c)
        if r is not None:
            netze.append(r)
    return netze, {"z_saum": z_saum, "z_guertel": z_g if guertel else None}


# ==============================================================================
# Arme mit Ärmeln
# ==============================================================================


def arm_teil(K, c, faust=False, extra=None, fein=False):
    """Linker Arm (für rechts spiegeln). c["oben"]["aermel"]: lang, kurz, ohne, gekrempelt.
    fein=True (Ich-Arme): 16 statt 8 Ecken pro Ring, Bündchen mit Rippen am langen Ärmel, Hand mit
    dreigliedrigen Fingern (mensch_geo.hand_fein)."""
    o = c["oben"]
    sc = K.sc
    seg = 16 if fein else g.ARM_SEG

    class _G:                                   # g.arm_ring mit der Ringgröße dieses Arms, sonst wie g
        def __getattr__(self, name):
            return getattr(g, name)

        @staticmethod
        def arm_ring(K_, t, **kw):
            kw.setdefault("seg", seg)
            return g.arm_ring(K_, t, **kw)
    gg = _G()
    typ = o["typ"]
    aermel = o.get("aermel", "lang")
    zug = o.get("zug_arm", OBEN_ZUG.get(typ, 0.008) * 0.75) * sc
    am = o.get("aermel_mat", "oberteil")
    n = Netz(glatt=70)
    t_hg = K.Lo + K.Lu
    t_e = K.Lo

    def falten(stark):
        def mod(phi, x, y):
            # Falten in der Armbeuge (vorne) und am Ellbogen hinten
            if y < 0:
                k = 1.0 - stark * 0.10 * (0.5 + 0.5 * math.cos(3 * phi))
                return x, y * k
            return x, y
        return mod

    if aermel == "lang":
        ringe = []
        mats = []
        t_m = t_hg - 0.014 * sc
        rin = gg.arm_ring(K, t_m, zug=0.0035 * sc)
        if fein:
            # Bündchen: runde Kante, gerippter Bund (8 Rippen), darüber bauscht der Ärmel
            def rippen(phi, x, y):
                k = 1.0 + 0.045 * math.cos(8 * phi)
                return x * k, y * k
            zc = 0.0075 * sc
            ringe += [rin, gg.arm_ring(K, t_m - 0.003 * sc, zug=zc + 0.002 * sc),
                      gg.arm_ring(K, t_m - 0.010 * sc, zug=zc + 0.003 * sc, mod=rippen),
                      gg.arm_ring(K, t_m - 0.042 * sc, zug=zc + 0.003 * sc, mod=rippen),
                      gg.arm_ring(K, t_m - 0.050 * sc, zug=zc + 0.001 * sc),
                      gg.arm_ring(K, t_m - 0.066 * sc, zug=zug + 0.012 * sc)]
            mats += [am] * 6
        else:
            rout = gg.arm_ring(K, t_m, zug=zug + 0.010 * sc, min_r=0.030 * sc)
            ringe += [rin, rout]
            mats += [am, am]
        stellen = [(t_e + 0.050 * sc, 0.003, None),
                   (t_e + 0.018 * sc, 0.0, falten(1.0)), (t_e - 0.018 * sc, 0.0, falten(-0.6)),
                   (t_e - 0.050 * sc, 0.0, None), (0.120 * sc, 0.001, None),
                   (0.000, 0.0, None), (-0.030 * sc, -0.004, None)]
        for t, zz, mod in stellen:
            ringe.append(gg.arm_ring(K, t, zug=zug + zz * sc, mod=mod, p=o.get("arm_p", 2.2)))
            mats.append(am)
        idx = n.loft(ringe, mats[:-1])
        n.deckel(idx[0], am, oben=False)
        top = n.p(add(g.arm_achse(K, -0.050 * sc), (-0.012 * sc, 0.0, 0.0)))
        n.spitze(idx[-1], top, am, oben=True)
    else:
        # Hautarm vom Handgelenk bis in den Ärmel
        if aermel == "kurz":
            t_saum = o.get("aermel_t", 0.150) * sc
        elif aermel == "gekrempelt":
            t_saum = t_e + 0.065 * sc
        else:
            t_saum = None
        haut_st = [(t_hg, None), (t_e + 0.120 * sc, None), (t_e + 0.050 * sc, None), (t_e + 0.018 * sc, None),
                   (t_e - 0.018 * sc, None), (t_e - 0.050 * sc, None)]
        if t_saum is not None:
            haut_st = [(t, m) for t, m in haut_st if t > t_saum + 0.012 * sc]
            haut_st.append((t_saum - 0.025 * sc, None))
            ringe = [gg.arm_ring(K, t) for t, _ in haut_st]
            idx = n.loft(ringe, "haut")      # offen: unten steckt die Hand, oben steckt er im Ärmel
            # Ärmel
            dick = 0.016 * sc if aermel == "gekrempelt" else 0.006 * sc
            ar = [gg.arm_ring(K, t_saum, zug=0.002 * sc), gg.arm_ring(K, t_saum, zug=zug + dick)]
            ms = [am, am]
            if aermel == "gekrempelt":
                ar.append(gg.arm_ring(K, t_saum - 0.045 * sc, zug=zug + dick))
                ms.append(am)
                st = [(t_e - 0.018 * sc, 0.0), (t_e - 0.050 * sc, 0.0), (0.140 * sc, 0.0), (0.050 * sc, 0.002),
                      (0.0, 0.0)]
            else:
                st = [(0.000, 0.0)]
            st.append((-0.030 * sc, -0.004))
            for t, zz in st:
                if t < t_saum - 0.05 * sc:
                    ar.append(gg.arm_ring(K, t, zug=zug + zz * sc))
                    ms.append(am)
            idx2 = n.loft(ar, ms[:-1])
            n.deckel(idx2[0], am, oben=False)
            top = n.p(add(g.arm_achse(K, -0.050 * sc), (-0.012 * sc, 0.0, 0.0)))
            n.spitze(idx2[-1], top, am, oben=True)
        else:
            haut_st += [(0.140 * sc, None), (0.050 * sc, None), (0.0, None), (-0.030 * sc, None)]
            ringe = [gg.arm_ring(K, t) for t, _ in haut_st]
            idx = n.loft(ringe, "haut")      # unten offen: dort steckt die Hand
            top = n.p(add(g.arm_achse(K, -0.048 * sc), (-0.012 * sc, 0.0, 0.0)))
            n.spitze(idx[-1], top, "haut", oben=True)
    netze = [n]
    h = g.hand_fein(K, faust=faust) if fein else g.hand(K, faust=faust)
    netze.append(h)
    for fn in (extra or []):
        r = fn(K, c)
        if r is not None:
            netze.append(r)
    return netze


# ==============================================================================
# Beine
# ==============================================================================


def bein_teil(K, c):
    """Linkes Bein mit Hose (und Haut darunter bei kurzen Hosen) und Schuh."""
    u = c["unten"]
    sc = K.sc
    L = K.z["huefte"] - K.z["fuss"]
    t_k = K.z["huefte"] - K.z["knie"]
    laenge = u.get("laenge", "lang")
    zug = u.get("zug", 0.008) * sc
    weite = u.get("weite", 0.058) * sc        # Hosenbein unten (halbe Breite)
    n = Netz(glatt=66)

    def knie_falten(phi, x, y):
        if y > 0:
            return x, y * (1.0 - 0.06 * (0.5 + 0.5 * math.cos(2 * phi)))
        return x, y

    def kniebuegel(phi, x, y):
        if y > 0:
            return x, y * 0.94
        return x, y

    stellen_o = [(t_k - 0.050 * sc, 0.006, None), (t_k - 0.018 * sc, 0.008, kniebuegel),
                 (t_k + 0.018 * sc, 0.008, knie_falten), (t_k + 0.050 * sc, 0.010, None),
                 (t_k + 0.130 * sc, 0.012, None)]
    stellen_ob = [(K.z["huefte"] - K.z["schritt"] + 0.140 * sc, 0.006, None),
                  (K.z["huefte"] - K.z["schritt"], 0.005, None), (0.0, 0.005, None), (-0.045 * sc, 0.0, None)]
    if laenge == "lang":
        z_saum = u.get("saum_z", 0.066) * sc + K.sohle * 0.5
        t_s = K.z["huefte"] - z_saum
        jog = u.get("buendchen", False)

        def saum_mod(phi, x, y):
            # vorne liegt das Hosenbein auf dem Schuh (höher), hinten tiefer
            return x, y

        ringe = []
        if jog:
            r_b = 0.040 * sc
            ringe.append(g.bein_ring(K, t_s, zug_aus=0.0, min_r=r_b * 0.8))
            ringe.append(g.bein_ring(K, t_s, zug_aus=0.008 * sc, min_r=r_b))
            ringe.append(g.bein_ring(K, t_s - 0.05 * sc, zug_aus=0.010 * sc, min_r=r_b))
            ringe.append(g.bein_ring(K, t_s - 0.11 * sc, zug_aus=0.020 * sc, min_r=weite))
        else:
            ringe.append(g.bein_ring(K, t_s, zug_aus=0.0, min_r=weite - 0.006 * sc))
            ringe.append(g.bein_ring(K, t_s, zug_aus=0.0, min_r=weite))
            ringe.append(g.bein_ring(K, K.z["huefte"] - K.z["fuss"] - 0.16 * sc, zug_aus=zug, min_r=weite))
        for t, zz, mod in stellen_o[::-1] + []:
            pass
        for t, zz, mod in sorted(stellen_o, key=lambda s_: -s_[0]):
            ringe.append(g.bein_ring(K, t, zug_aus=zug + zz * sc * 0.5, mod=mod,
                                     min_r=weite * (0.95 if t > t_k else 0.0)))
        for t, zz, mod in stellen_ob:
            ringe.append(g.bein_ring(K, t, zug_aus=zz * sc + zug * 0.6, mod=mod))
        # Saum unten schräg: vorne höher
        for r in ringe[:2 + (2 if jog else 1)]:
            pass
        ringe = [_saum_schraeg(r, K) if i < (4 if jog else 3) else r for i, r in enumerate(ringe)]
        idx = n.loft(ringe, "hose")
        n.deckel(idx[0], "hose", oben=False)
        top = n.p(add(K.huefte, (0.008 * sc, 0.0, 0.070 * sc)))
        n.spitze(idx[-1], top, "hose", oben=True)
    else:
        # kurz (über dem Knie) oder 3/4 (Wade): Hose, darunter Haut (und Socke)
        if laenge == "kurz":
            t_s = t_k - u.get("ueber_knie", 0.06) * sc
        else:
            t_s = t_k + 0.17 * sc
        socke = u.get("socke")
        t_fuss = L
        haut = []
        hs = [(t_fuss - 0.004 * sc, "socke" if socke else "haut"),
              (t_fuss - 0.050 * sc, "socke" if socke else "haut"),
              (t_fuss - 0.075 * sc if socke else None, "haut"),
              (t_k + 0.130 * sc, "haut"), (t_k + 0.050 * sc, "haut"), (t_k + 0.018 * sc, "haut"),
              (t_k - 0.018 * sc, "haut"), (t_k - 0.050 * sc, "haut"), (t_k - 0.130 * sc, "haut")]
        hs = [(t, m) for t, m in hs if t is not None and t > t_s + 0.03 * sc or (t is not None and t == hs[0][0])]
        hs.append((t_s - 0.03 * sc, "haut"))
        ringe = [g.bein_ring(K, t, zug_aus=(0.002 * sc if m == "socke" else 0.0)) for t, m in hs]
        mats = [m for _, m in hs[:-1]]
        idx = n.loft(ringe, mats)
        n.deckel(idx[0], mats[0], oben=False)
        n.deckel(idx[-1], "haut", oben=True)
        # Hose
        eng = u.get("eng", False)
        zz = 0.002 * sc if eng else zug
        hr = [g.bein_ring(K, t_s, zug_aus=0.001 * sc), g.bein_ring(K, t_s, zug_aus=zz + 0.004 * sc)]
        for t, z_, mod in sorted(stellen_o, key=lambda s_: -s_[0]):
            if t < t_s - 0.03 * sc:
                hr.append(g.bein_ring(K, t, zug_aus=zz + (0 if eng else z_ * sc * 0.5), mod=mod))
        for t, z_, mod in stellen_ob:
            hr.append(g.bein_ring(K, t, zug_aus=(0.002 * sc if eng else z_ * sc + zug * 0.6), mod=mod))
        idx2 = n.loft(hr, "hose")
        n.deckel(idx2[0], "hose", oben=False)
        top = n.p(add(K.huefte, (0.008 * sc, 0.0, 0.070 * sc)))
        n.spitze(idx2[-1], top, "hose", oben=True)
    netze = [n]
    sch = g.schuh(K, c["schuh"], zunge=c.get("schnuerung"))
    netze.append(sch)
    return netze


def _saum_schraeg(r, K):
    """Hosensaum: vorne liegt er auf dem Schuh auf (höher), hinten fällt er tiefer."""
    cy = sum(p[1] for p in r) / len(r)
    out = []
    for x, y, z in r:
        out.append((x, y, z + 0.18 * (cy - y) * (1.0 if y < cy else 0.6)))
    return out


# ==============================================================================
# Kopf
# ==============================================================================


def kopf_teil(K, c):
    gs = c.get("gesicht", {})
    Kp = g.Kopf(K, gs)
    haut, _ = g.kopf_haut(Kp)
    netze = [haut]
    weiss = Netz(glatt=None)
    iris = Netz(glatt=None)
    lid = Netz(glatt=50)
    g.augen(Kp, weiss, iris, n_lid=lid)
    netze += [weiss, iris, lid]
    hn = Netz(glatt=40)
    g.brauen(Kp, hn, dicke=gs.get("brauen", 1.0))
    g.mundlinie(Kp, iris, breite=gs.get("mund", 1.0))
    if c.get("ohren", True):
        g.ohren(Kp, haut)
    fr = c.get("frisur")
    if fr is not None:
        hn.dazu(g.haare(Kp, fr(Kp) if callable(fr) else fr))
    netze.append(hn)
    for fn in c.get("kopf_extra", []):
        r = fn(K, Kp, c)
        if r is not None:
            netze.append(r)
    return netze, Kp


# ==============================================================================
# Frisuren
# ==============================================================================


def winkel_tab(tabelle):
    """fn(phi) aus [(|phi|, wert), …] – links und rechts gleich."""
    def fn(phi):
        a = abs(((phi + 180.0) % 360.0) - 180.0)
        return g.tab([(p, w) for p, w in tabelle], a)[0]
    return fn


ANSATZ_MANN = [(0, 52), (20, 54), (38, 62), (58, 74), (70, 100), (78, 100), (86, 80), (96, 74), (105, 82),
               (113, 112), (124, 124), (145, 130), (180, 132)]
ANSATZ_FRAU = [(0, 50), (25, 53), (45, 62), (62, 80), (76, 100), (90, 92), (110, 98), (140, 124), (180, 132)]


def frisur_kurz(Kp, volumen=1.0, ansatz=None, oben=0.020, seite=0.004, strubbel=0.0, pony=0.0, scheitel=0.0,
                spitzen_l=3.0, glatt=40, spalten=16, reihen=6, bis=None):
    """Kurzhaar: Volumen oben (oben, Meter), anliegend an den Seiten (seite), Strähnen-Spitzen am Ansatz.
    strubbel: unruhige Dicke und längere Spitzen; pony: Stirnfransen (Grad); scheitel: Seitenscheitel (Grad
    Verschiebung der vollsten Stelle)."""
    s = Kp.s
    ans = winkel_tab(ansatz or ANSATZ_MANN)

    def dicke(th, phi):
        ta = ans(phi)
        t = klemm_(1.0 - th / ta)
        a = abs(((phi - scheitel + 180) % 360) - 180)
        vorne = 0.75 + 0.25 * math.cos(math.radians(a))      # vorne voller
        d = seite + (oben * volumen * vorne - seite) * (t ** 0.55)
        if strubbel:
            d *= 1.0 + strubbel * 0.45 * math.sin(phi * 0.23 + th * 0.17) * math.cos(phi * 0.11 - th * 0.07)
        return max(0.0025, d) * s

    def spitzen(phi):
        k = int(round((phi % 360) / (360.0 / spalten) - 0.5))
        a = abs(((phi + 180) % 360) - 180)
        l = spitzen_l * (1.0 + 0.8 * (k % 2)) * (1.0 + strubbel)
        if a < 40 and pony:
            l += pony * (1.0 - a / 40.0) * (0.7 + 0.6 * (k % 2))
        return l

    if bis is not None:
        # Abstand der Reihen höchstens ~20°, sonst schneiden die Flächen in den Schädel
        reihen = max(reihen, int(math.ceil((max(t for _, t in (ansatz or ANSATZ_MANN)) - bis) / 20.0)) + 1)
    return g.Frisur(lambda phi: ans(phi), dicke, spitzen, spalten=spalten, reihen=reihen, glatt=glatt,
                    bis=(lambda phi: bis) if bis is not None else None)


def klemm_(t):
    return max(0.0, min(1.0, t))


# ==============================================================================
# Figuren
# ==============================================================================

FARBEN_STANDARD = {
    "auge": ("keramik", "#eee8de", None),
    "iris": ("plastik", "#3b2a1f", None),
    "sohle": ("gummi", "#2a2826", None),
}


def figur_daten(fig):
    return FIGUREN[fig]()




# ==============================================================================
# Frisuren (weitere)
# ==============================================================================


def frisur_kranz(Kp, oben=0.007, bis=80.0, offen=(66.0, 294.0)):
    """Haarkranz: Glatze oben und vorne, Haare an den Seiten und hinten."""
    s = Kp.s
    ans = winkel_tab(ANSATZ_MANN)

    def bis_fn(phi):
        return bis - 28.0 * (1 - math.cos(rad(phi))) / 2        # hinten reicht der Kranz höher

    def dicke(th, phi):
        t = klemm_((th - bis_fn(phi)) / max(1.0, ans(phi) - bis_fn(phi)))
        return (0.0015 + oben * math.sin(math.pi * t) ** 0.8) * s

    return g.Frisur(lambda phi: ans(phi), dicke, lambda phi: 1.0, spalten=13, reihen=5, glatt=40,
                    offen=offen, bis=bis_fn)


def frisur_lang(Kp, unten=0.035, volumen=1.0, pony=0.0, scheitel=0.0, ansatz=None, gesicht=60.0, hinten=0.020,
                spalten=16, reihen=5, glatt=45, strubbel=0.0):
    """Lange Haare: Gesicht frei (|phi| < gesicht), an Seiten und hinten bis unten (m über der Schulter-
    höhe, negativ = darunter) herabhängend."""
    K = Kp.K
    s = Kp.s
    ans = winkel_tab(ansatz or ANSATZ_FRAU)
    z_u = K.z["schulter"] + unten * K.sc

    def dicke(th, phi):
        ta = ans(phi)
        t = klemm_(1.0 - th / ta)
        a = abs(((phi - scheitel + 180) % 360) - 180)
        vorne = 0.8 + 0.2 * math.cos(math.radians(a))
        d = (0.007 + (0.020 * volumen * vorne - 0.007) * (t ** 0.6))
        if strubbel:
            d *= 1.0 + strubbel * 0.35 * math.sin(phi * 0.31 + th * 0.13)
        return max(0.004, d) * s

    def haengen(phi):
        a = abs(((phi + 180) % 360) - 180)
        if a < gesicht:
            return None
        k = int(round((phi % 360) / (360.0 / spalten) - 0.5))
        zz = z_u + 0.10 * K.sc * klemm_((gesicht + 45.0 - a) / 45.0) + 0.022 * K.sc * (k % 2)
        return (zz, (0.010 + hinten * klemm_((a - 110.0) / 70.0)) * s * volumen)

    def spitzen(phi):
        a = abs(((phi + 180) % 360) - 180)
        k = int(round((phi % 360) / (360.0 / spalten) - 0.5))
        l = 2.5 * (1.0 + 0.6 * (k % 2))
        if a < 40 and pony:
            l += pony * (1.0 - a / 40.0)
        return l

    return g.Frisur(lambda phi: ans(phi), dicke, spitzen, spalten=spalten, reihen=reihen, glatt=glatt,
                    haengen=haengen)


def frisur_eng(Kp, ansatz=None, oben=0.010):
    """Eng anliegend, nach hinten gekämmt (für Zopf und Dutt)."""
    return frisur_kurz(Kp, ansatz=ansatz or ANSATZ_FRAU, oben=oben, seite=0.004, pony=0.0, scheitel=180.0,
                       spitzen_l=1.5, glatt=45, spalten=14, reihen=5)


# ==============================================================================
# Figur zusammensetzen
# ==============================================================================

FARBEN_STANDARD = {
    "auge": ("keramik", "#eee8de", None),
    "iris": ("plastik", "#3b2a1f", None),
    "sohle": ("gummi", "#2a2826", None),
}


def figur_daten(fig):
    return FIGUREN[fig]()


def arm_beugen(netze, K, grad):
    """Linken Arm im Ellbogen beugen (Unterarm nach vorn); weicher Übergang ±3,5 cm um das Gelenk."""
    d, u, v = K.arm_rahmen()
    sc = K.sc
    E = K.ellbogen
    achse = mul(u, -1.0)

    def fn(p):
        t = dot(sub(p, K.schulter), d)
        w = weich((t - (K.Lo - 0.035 * sc)) / (0.070 * sc))
        if w <= 0.0:
            return p
        return g.drehen(p, achse, rad(grad) * w, E)
    return [n.abgebildet(fn) for n in netze], fn


# Arm-Extras, die zur Kleidung gehören und auch an den Faust- und Ich-Armen bleiben (Requisiten wie Handy,
# Aktentasche, Leine fallen dort weg; das Spiel gibt der Faust ein Werkzeug in die Hand)
KLEIDUNG_EXTRAS = ("manschette", "uhr")


def arm_variante(fig, seite, faust=True, fein=False):
    """Faust- oder Ich-Arm: gestreckt in Ruhehaltung wie der Arm der Figur (gleiches Schultergelenk), gleiche
    Kleidung, ohne Requisiten und ohne Beugung. Gibt (Netze, Gelenk, Griffpunkt, Farben) zurück; der
    Griffpunkt ist die Mitte der Faust im Raum der stehenden Figur."""
    c = figur_daten(fig)
    K = g.Koerper(**c["koerper"])
    farben = dict(FARBEN_STANDARD)
    farben.update(c["farben"])
    extra = [fn for fn in c.get("arm_extra_" + seite, []) if fn.__qualname__.split(".")[0] in KLEIDUNG_EXTRAS]
    netze = arm_teil(K, c, faust=faust, extra=extra, fein=fein)
    gp = K.griffpunkt()
    gelenk = K.schulter
    if seite == "r":
        netze = [n.gespiegelt() for n in netze]
        gp = (-gp[0], gp[1], gp[2])
        gelenk = (-gelenk[0], gelenk[1], gelenk[2])
    return netze, gelenk, gp, farben


def figur(fig):
    """Alle Teile einer Figur: {teil: ([Netz, …], gelenk)}, Andockpunkte, Farben, Körper."""
    c = figur_daten(fig)
    K = g.Koerper(**c["koerper"])
    farben = dict(FARBEN_STANDARD)
    farben.update(c["farben"])
    teile = {}
    kopf, Kp = kopf_teil(K, c)
    teile["kopf"] = (kopf, K.hals)
    rumpf, info = rumpf_teil(K, c)
    teile["rumpf"] = (rumpf, K.becken)
    gp = K.griffpunkt()
    haende = {}
    for seite, sg in (("l", 1), ("r", -1)):
        netze = arm_teil(K, c, faust=c.get("faust_" + seite, False), extra=c.get("arm_extra_" + seite))
        W, d, u, v = mx.hand_rahmen(K)
        hp = gp
        if c.get("beuge_" + seite):
            netze, fn = arm_beugen(netze, K, c["beuge_" + seite])
            hp = fn(gp)
            rahmen = (fn(W), norm(sub(fn(add(W, d)), fn(W))), norm(sub(fn(add(W, u)), fn(W))),
                      norm(sub(fn(add(W, v)), fn(W))))
        else:
            rahmen = (W, d, u, v)
        for fn2 in c.get("arm_nach_" + seite, []):
            netze.append(fn2(K, c, rahmen=rahmen))
        if sg < 0:
            netze = [n.gespiegelt() for n in netze]
            hp = (-hp[0], hp[1], hp[2])
        haende[seite] = hp
        teile["arm_" + seite] = (netze, (sg * K.schulter[0], K.schulter[1], K.schulter[2]))
    bein_l = bein_teil(K, c)
    teile["bein_l"] = (bein_l, K.huefte)
    teile["bein_r"] = ([n.gespiegelt() for n in bein_l], (-K.huefte[0], K.huefte[1], K.huefte[2]))
    punkte = {
        "knie_l": K.knie, "knie_r": (-K.knie[0], K.knie[1], K.knie[2]),
        "ellbogen_l": K.ellbogen, "ellbogen_r": (-K.ellbogen[0], K.ellbogen[1], K.ellbogen[2]),
        "taille": K.taille, "hand_l": haende["l"], "hand_r": haende["r"],
        "auge": (0.0, min(p[1] for p in kopf[1].pts) - 0.002 * K.sc if kopf[1].pts else 0.0, K.augen_z),
    }
    return teile, punkte, farben, K


# ==============================================================================
# Die Figuren
# ==============================================================================

HAUT = {"hell": "#f0c8a8", "rosig": "#e8b597", "mittel": "#d4a07c", "warm": "#c8987a", "oliv": "#b8865f",
        "braun": "#9a6646", "dunkel": "#6e452c", "tief": "#4f3020"}
HAAR = {"schwarz": "#1e1a17", "dunkel": "#3a2a1e", "braun": "#5a3d28", "hellbraun": "#7a5636",
        "blond": "#b8935a", "hellblond": "#cdb07a", "rot": "#8e3f1f", "grau": "#8f8b86", "weiss": "#a9a49c"}


def S(farbe, rolle=None, mat="stoff", emit=None):
    return (mat, farbe, rolle) if emit is None else (mat, farbe, rolle, emit)


def basis_farben(haut, haar, oben, hose, schuhe, sohle="#2a2826"):
    return {"haut": S(HAUT.get(haut, haut), "haut", "haut"), "haare": S(HAAR.get(haar, haar), "haare", "haare"),
            "oberteil": S(oben, "oberteil"), "hose": S(hose, "hose"),
            "schuhe": schuhe if isinstance(schuhe, tuple) else S(schuhe, "schuhe"),
            "sohle": S(sohle, None, "gummi")}


SNEAKER = dict(sohle=0.028, kappe=0.050, rist=0.078, schaft=0.085)
HALBSCHUH = dict(sohle=0.016, absatz=0.012, kappe=0.038, rist=0.070, schaft=0.078, spitze=0.022, rund=0.8)
STIEFEL = dict(sohle=0.030, absatz=0.010, kappe=0.056, rist=0.088, schaft=0.105, schaft_hoch=0.10)
PUMPS = dict(sohle=0.010, absatz=0.040, kappe=0.030, rist=0.052, schaft=0.050, spitze=0.030, rund=0.7)
LAUFSCHUH = dict(sohle=0.032, kappe=0.048, rist=0.074, schaft=0.080)


def schuh(art, **kw):
    d = dict(art)
    d.update(kw)
    return g.SchuhArt(**d)


def _spieler1():
    f = basis_farben("mittel", "dunkel", "#6b6f73", "#44474c", "#b9b2a4", "#8f897e")
    f.update(kordel=S("#d8d3c8", None, "plastik"), loch=S("#2a2725"))
    return dict(
        koerper=dict(groesse=1.78, art="m", sohle=0.026),
        farben=f,
        oben=dict(typ="hoodie", aermel="lang", bund=0.035),
        unten=dict(typ="jogging", buendchen=True, zug=0.012, weite=0.060, bund_hoehe=0.085),
        schuh=schuh(SNEAKER, sohle=0.026, rist=0.080),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.024, strubbel=0.9, pony=6.0, spitzen_l=4.0),
        gesicht=dict(nase=1.05, kinn=0.95),
        rumpf_extra=[mx.kapuze(), mx.kordeln(),
                     mx.flicken_fn("oberteil", -0.105, 0.105, 0.015, 0.125, bezug="huefte", zug_extra=0.006,
                                   form=lambda u, v: (lerp(-0.105, 0.105, u) * (1 - 0.18 * v), 0.015 + 0.11 * v)),
                     mx.loch(x=0.075, z_rel=0.060, r=0.018)],
    )


def _spieler2():
    f = basis_farben("mittel", "braun", "#2f6068", "#b7a27c", "#eceae4", "#f2f0ea")
    f.update(guertel=S("#5a3a24", "akzent", "leder"), knopf=S("#e8e4da", None, "plastik"))
    return dict(
        koerper=dict(groesse=1.78, art="m", sohle=0.028),
        farben=f,
        oben=dict(typ="polo", aermel="kurz", aermel_t=0.135),
        unten=dict(typ="chino", guertel=True, weite=0.056),
        schuh=schuh(SNEAKER),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.020, pony=2.0, scheitel=-35.0, spitzen_l=2.0),
        rumpf_extra=[mx.hemdkragen("oberteil", hoehe=0.026, offen=0.020, spitze=0.040),
                     mx.knoepfe(zs_rel=(0.150, 0.110), bezug="taille", r=0.006)],
    )


def _spieler3():
    f = basis_farben("mittel", "hellbraun", "#3b3f47", "#2e3138", ("leder", "#5a3a26", "schuhe"), "#2a201a")
    f.update(hemd=S("#e9eef2", "oberteil"), krawatte=S("#7a2630", "akzent"), guertel=S("#2a201a", None, "leder"),
             knopf=S("#1e1e20", None, "plastik"))
    return dict(
        koerper=dict(groesse=1.78, art="m", sohle=0.018),
        farben=f,
        oben=dict(typ="weste", aermel="lang", aermel_mat="hemd", zug_arm=0.006,
                  ausschnitt=dict(z_unten=0.075, breite=0.060, mat="hemd")),
        unten=dict(typ="anzughose", guertel=True, weite=0.055),
        schuh=schuh(HALBSCHUH),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.026, pony=3.0, scheitel=-40.0, spitzen_l=2.5, volumen=1.1),
        rumpf_extra=[mx.hemdkragen("hemd"), mx.krawatte(),
                     mx.knoepfe(zs_rel=(0.055, 0.010, -0.035), r=0.006)],
    )


def _spieler4():
    f = basis_farben("mittel", "schwarz", "#1f2738", "#1f2738", ("leder", "#151414", "schuhe"), "#111010")
    f.update(hemd=S("#f3f3f0", None), krawatte=S("#7d1e2b", "akzent"), uhr=S("#d4af37", None, "gold"),
             brille=S("#141414", None, "plastik"), brillenglas=S("#1c2228", None, "glas"),
             tuch=S("#f3f3f0", None), knopf=S("#151515", None, "plastik"))
    return dict(
        koerper=dict(groesse=1.78, art="m", sohle=0.018, breite=1.02),
        farben=f,
        oben=dict(typ="sakko", aermel="lang", ausschnitt=dict(z_unten=0.025, breite=0.075, mat="hemd")),
        unten=dict(typ="anzughose", weite=0.056),
        schuh=schuh(HALBSCHUH, spitze=0.026),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.018, pony=0.0, scheitel=180.0, spitzen_l=1.5, spalten=14),
        kopf_extra=[mx.brille("brille", "brillenglas", sonne=True)],
        rumpf_extra=[mx.hemdkragen("hemd", hoehe=0.028, spitze=0.025, offen=0.018), mx.krawatte(), mx.revers(),
                     mx.flicken_fn("tuch", 0.070, 0.110, 0.150, 0.172, zug_extra=0.007),
                     mx.knoepfe(zs_rel=(0.015,), r=0.007, zug_extra=0.007)],
        arm_extra_l=[mx.manschette("hemd"), mx.uhr("uhr")],
        arm_extra_r=[mx.manschette("hemd")],
    )


def _kunde_normal():
    return dict(
        koerper=dict(groesse=1.76, art="m"),
        farben={"haut": ("haut", "#c8987a", "haut"), "haare": ("haare", "#3d2c20", "haare"),
                "oberteil": ("stoff", "#6d7f8e", "oberteil"), "hose": ("stoff", "#3a4d6b", "hose"),
                "schuhe": ("stoff", "#d9d5cc", "schuhe"), "sohle": ("gummi", "#e8e4dc", None),
                "guertel": ("leder", "#4a3324", "akzent")},
        oben=dict(typ="tshirt", aermel="kurz"),
        unten=dict(typ="jeans", guertel=True),
        schuh=g.SchuhArt(sohle=0.028, kappe=0.05, rist=0.078, schaft=0.085),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.018, pony=4.0, scheitel=25.0),
    )


def _kunde_eilig():
    f = basis_farben("rosig", "braun", "#4b5059", "#4b5059", ("leder", "#2a1d15", "schuhe"), "#1a1410")
    f.update(hemd=S("#cfdcea", None), krawatte=S("#24365a", "akzent"), tasche=S("#4a2e1c", None, "leder"),
             beschlag=S("#c8c2b4", None, "metall"), handy=S("#1e1d1c", None, "plastik"),
             display=S("#cfe2f3", None, "leuchtend", 0.8))
    return dict(
        koerper=dict(groesse=1.80, art="m", sohle=0.018),
        farben=f,
        oben=dict(typ="sakko", aermel="lang", ausschnitt=dict(z_unten=0.030, breite=0.070, mat="hemd")),
        unten=dict(typ="anzughose", weite=0.056),
        schuh=schuh(HALBSCHUH),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.020, pony=2.0, scheitel=40.0, spitzen_l=2.0),
        rumpf_extra=[mx.hemdkragen("hemd", hoehe=0.028, spitze=0.025, offen=0.018), mx.krawatte(), mx.revers()],
        faust_l=True, beuge_l=78.0, arm_extra_l=[mx.handy()],
        faust_r=True, arm_extra_r=[mx.aktentasche()],
    )


def _kunde_vip():
    f = basis_farben("hell", "hellblond", "#dccbb0", "#1c1b1d", ("leder", "#141313", "schuhe"), "#0e0d0d")
    f.update(pelz=S("#e8dcc6", None), kette=S("#d6ae3a", None, "gold"))
    f["oberteil"] = S("#dccbb0", "oberteil")
    return dict(
        koerper=dict(groesse=1.72, art="w", sohle=0.050),
        farben=f,
        oben=dict(typ="pelz", aermel="lang", saum=-0.078, zug=0.026, zug_arm=0.020),
        unten=dict(typ="hose", weite=0.050, zug=0.004),
        schuh=schuh(PUMPS),
        frisur=lambda Kp: frisur_lang(Kp, unten=0.000, volumen=1.25, scheitel=30.0, strubbel=0.5),
        gesicht=dict(lippen=1.2),
        rumpf_extra=[mx.pelzkragen(), mx.kette()],
    )


def _kunde_kritiker():
    f = basis_farben("rosig", "grau", "#6a5946", "#3d3f44", ("leder", "#3a2a1e", "schuhe"), "#1c1510")
    f.update(hemd=S("#2c2f36", None), brille=S("#2a211b", None, "plastik"), block=S("#7a2a22", None, "leder"),
             papier=S("#f2efe6", None, "plastik"), bart=S(HAAR["grau"], "haare", "haare"))
    return dict(
        koerper=dict(groesse=1.77, art="m", sohle=0.018, bauch=0.3),
        farben=f,
        oben=dict(typ="sakko", aermel="lang", ausschnitt=dict(z_unten=0.050, breite=0.065, mat="hemd")),
        unten=dict(typ="anzughose", weite=0.056),
        schuh=schuh(HALBSCHUH),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.016, pony=2.0, scheitel=-30.0, spitzen_l=2.0, spalten=14),
        gesicht=dict(nase=1.1, kinn=0.9),
        kopf_extra=[mx.brille("brille"), mx.bart("haare")],
        rumpf_extra=[mx.rollkragen("hemd"), mx.revers()],
        faust_l=True, beuge_l=72.0, arm_extra_l=[mx.notizblock()],
    )


def _kunde_kind():
    f = basis_farben("hell", "hellblond", "#d9503c", "#3d5a8a", "#4f86c6", "#f2f0ea")
    f.update(socke=S("#f0eee8", None), logo=S("#f4d35e", None))
    return dict(
        koerper=dict(groesse=1.25, art="k", sohle=0.024),
        farben=f,
        oben=dict(typ="tshirt", aermel="kurz", aermel_t=0.10),
        unten=dict(typ="shorts", laenge="kurz", ueber_knie=0.03, socke=True, zug=0.012, bund_hoehe=0.06),
        schuh=schuh(SNEAKER, sohle=0.024, kappe=0.042, rist=0.062, schaft=0.065),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.024, strubbel=1.0, pony=8.0, spitzen_l=4.0),
        rumpf_extra=[mx.flicken_fn("logo", -0.040, 0.040, 0.050, 0.110, zug_extra=0.003)],
    )


def _kunde_rentner():
    f = basis_farben("rosig", "weiss", "#7d7f62", "#6c6a66", ("leder", "#4a3424", "schuhe"), "#22180f")
    f.update(hemd=S("#dcd6c8", None), knopf=S("#3a2c20", None, "plastik"), leine=S("#8a2b22", None, "leder"),
             beschlag=S("#b0aca4", None, "metall"), brille=S("#9c9488", None, "metall"))
    return dict(
        koerper=dict(groesse=1.714, art="m", sohle=0.020, gebeugt=0.8, bauch=0.4),
        farben=f,
        oben=dict(typ="strick", aermel="lang", ausschnitt=dict(z_unten=0.010, breite=0.070, mat="hemd")),
        unten=dict(typ="stoffhose", weite=0.060),
        schuh=schuh(HALBSCHUH, sohle=0.020, rund=1.0, spitze=0.014),
        frisur=lambda Kp: frisur_kranz(Kp),
        gesicht=dict(nase=1.1, wangen=0.8),
        kopf_extra=[mx.brille("brille")],
        rumpf_extra=[mx.hemdkragen("hemd", hoehe=0.030), mx.knoepfe(zs_rel=(-0.020, -0.075, -0.130), r=0.007)],
        faust_r=True, beuge_r=28.0, arm_nach_r=[mx.leine(ziel=(0.45, -0.7296, 0.5149))],
    )


def _verkaeufer():
    f = basis_farben("oliv", "schwarz", "#f2f0ea", "#25272b", "#1e1f22", "#e8e6e0")
    f.update(schuerze=S("#2f6b3f", "akzent"), kappe=S("#2f6b3f", "akzent"))
    return dict(
        koerper=dict(groesse=1.79, art="m", sohle=0.026),
        farben=f,
        oben=dict(typ="tshirt", aermel="kurz"),
        unten=dict(typ="hose", weite=0.056),
        schuh=schuh(SNEAKER, sohle=0.026),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.006, spitzen_l=0.8, spalten=12, reihen=3, bis=62.0),
        kopf_extra=[mx.kappe("kappe")],
        rumpf_extra=[mx.schuerze("schuerze", breite_o=0.090, breite_u=0.145)],
    )


def _buero():
    f = basis_farben("warm", "dunkel", "#dfe8f1", "#3f434b", ("leder", "#2b1d14", "schuhe"), "#1a120c")
    f.update(krawatte=S("#3c5a8a", "akzent"), guertel=S("#221812", None, "leder"))
    return dict(
        koerper=dict(groesse=1.80, art="m", sohle=0.018),
        farben=f,
        oben=dict(typ="hemd", aermel="gekrempelt"),
        unten=dict(typ="anzughose", guertel=True, weite=0.056),
        schuh=schuh(HALBSCHUH),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.022, pony=1.5, scheitel=-45.0, spitzen_l=2.0),
        rumpf_extra=[mx.hemdkragen("oberteil"), mx.krawatte()],
    )


def _arbeiter():
    f = basis_farben("braun", "dunkel", "#e9d62c", "#3e413a", ("leder", "#6a4a2a", "schuhe"), "#2a241c")
    f["oberteil"] = S("#e9d62c", None)
    f.update(hemd=S("#3f5f7d", "oberteil"), reflex=S("#c9ccc8", None, "plastik"), helm=S("#f2c21b", None, "plastik"),
             guertel=S("#2a2017", None, "leder"))
    return dict(
        koerper=dict(groesse=1.82, art="m", sohle=0.030, breite=1.06, bauch=0.2),
        farben=f,
        oben=dict(typ="weste", aermel="gekrempelt", aermel_mat="hemd", zug=0.010,
                  zonen=[("taille", -0.050, -0.020, "reflex"), ("taille", 0.040, 0.070, "reflex")],
                  ausschnitt=dict(z_unten=0.150, breite=0.050, mat="hemd")),
        unten=dict(typ="arbeitshose", guertel=True, zug=0.014, weite=0.064, saum_z=0.12),
        schuh=schuh(STIEFEL),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.006, spitzen_l=0.8, spalten=12, reihen=3, bis=66.0),
        kopf_extra=[mx.helm("helm"), mx.bart("haare", voll=False)],
        rumpf_extra=[mx.traeger_streifen("reflex"), mx.hemdkragen("hemd", hoehe=0.026)],
    )


def _croupier():
    f = basis_farben("hell", "schwarz", "#1a1a1d", "#1a1a1d", ("leder", "#121212", "schuhe"), "#0c0c0c")
    f.update(hemd=S("#f4f2ee", None), fliege=S("#8a1a24", "akzent"), knopf=S("#c9b26a", None, "gold"))
    return dict(
        koerper=dict(groesse=1.70, art="w", sohle=0.030),
        farben=f,
        oben=dict(typ="weste", aermel="lang", aermel_mat="hemd", zug_arm=0.005,
                  ausschnitt=dict(z_unten=0.090, breite=0.055, mat="hemd")),
        unten=dict(typ="anzughose", weite=0.052, zug=0.006),
        schuh=schuh(PUMPS, absatz=0.025, sohle=0.010),
        frisur=lambda Kp: frisur_eng(Kp),
        gesicht=dict(lippen=1.1),
        kopf_extra=[mx.dutt("haare")],
        rumpf_extra=[mx.hemdkragen("hemd", hoehe=0.030, offen=0.012), mx.fliege(),
                     mx.knoepfe(zs_rel=(0.060, 0.020, -0.020), r=0.006)],
    )


def _tuersteher():
    f = basis_farben("dunkel", "schwarz", "#121214", "#121214", ("leder", "#0d0d0d", "schuhe"), "#0a0a0a")
    f.update(hemd=S("#f0f0ee", None), krawatte=S("#121214", "akzent"), knopf=S("#0f0f0f", None, "plastik"))
    return dict(
        koerper=dict(groesse=1.92, art="m", sohle=0.020, breite=1.16, bauch=0.25, hals=1.12, arm=1.12, bein=1.06,
                     brust=1.12),
        farben=f,
        oben=dict(typ="sakko", aermel="lang", zug=0.016, ausschnitt=dict(z_unten=0.030, breite=0.075, mat="hemd")),
        unten=dict(typ="anzughose", weite=0.062),
        schuh=schuh(HALBSCHUH, breite=None),
        frisur=None,
        gesicht=dict(breite=1.06, kiefer=1.08, kinn=1.05),
        kopf_extra=[mx.bart("haare", voll=True, dicke=0.004)],
        rumpf_extra=[mx.hemdkragen("hemd", hoehe=0.028, spitze=0.025, offen=0.018), mx.krawatte(),
                     mx.revers(breite=0.080),
                     mx.knoepfe(zs_rel=(0.020,), r=0.008, zug_extra=0.008)],
        arm_extra_l=[mx.manschette("hemd")], arm_extra_r=[mx.manschette("hemd")],
    )


def _kundin():
    f = basis_farben("warm", "braun", "#b8506a", "#3e5478", "#f0ede6", "#e8e4dc")
    return dict(
        koerper=dict(groesse=1.66, art="w", sohle=0.026),
        farben=f,
        oben=dict(typ="tshirt", aermel="kurz", aermel_t=0.11, zug=0.004),
        unten=dict(typ="jeans", weite=0.048, zug=0.004),
        schuh=schuh(SNEAKER, sohle=0.026, kappe=0.044, rist=0.068, schaft=0.075),
        frisur=lambda Kp: frisur_lang(Kp, unten=-0.040, scheitel=20.0, pony=2.0),
        gesicht=dict(lippen=1.15),
    )


def _kundin_eilig():
    f = basis_farben("rosig", "blond", "#2e2e36", "#2e2e36", ("leder", "#1a1718", "schuhe"), "#101010")
    f.update(hemd=S("#f4f1ec", None), tasche=S("#8a1f2b", None, "leder"), beschlag=S("#d4b14a", None, "gold"))
    return dict(
        koerper=dict(groesse=1.68, art="w", sohle=0.045),
        farben=f,
        oben=dict(typ="blazer", aermel="lang", ausschnitt=dict(z_unten=0.020, breite=0.065, mat="hemd")),
        unten=dict(typ="anzughose", weite=0.050, zug=0.005),
        schuh=schuh(PUMPS, absatz=0.035),
        frisur=lambda Kp: frisur_lang(Kp, unten=0.110, pony=3.0, scheitel=-25.0, gesicht=55.0, volumen=0.9),
        gesicht=dict(lippen=1.1),
        rumpf_extra=[mx.revers(breite=0.060, hals_x=0.042)],
        faust_r=True, arm_extra_r=[mx.handtasche()],
    )


def _verkaeuferin():
    f = basis_farben("mittel", "rot", "#f1ede4", "#34465f", "#f0eee8", "#e2dfd8")
    f.update(schuerze=S("#8a2d2d", "akzent"), gummi=S("#1c1c1c", None, "gummi"))
    return dict(
        koerper=dict(groesse=1.65, art="w", sohle=0.026),
        farben=f,
        oben=dict(typ="tshirt", aermel="kurz", aermel_t=0.11, zug=0.004),
        unten=dict(typ="jeans", weite=0.048, zug=0.004),
        schuh=schuh(SNEAKER, sohle=0.026, kappe=0.044, rist=0.068, schaft=0.075),
        frisur=lambda Kp: frisur_eng(Kp, oben=0.010),
        kopf_extra=[mx.zopf("haare", laenge=0.22, dicke=0.024)],
        rumpf_extra=[mx.schuerze("schuerze", breite_o=0.080, breite_u=0.135)],
    )


def _buero_frau():
    f = basis_farben("braun", "schwarz", "#c9d8e6", "#3b3a40", ("leder", "#2a1c18", "schuhe"), "#151010")
    f.update(brille=S("#5a2a30", None, "plastik"))
    return dict(
        koerper=dict(groesse=1.67, art="w", sohle=0.030),
        farben=f,
        oben=dict(typ="bluse", aermel="lang", zug=0.005),
        unten=dict(typ="stoffhose", weite=0.050, zug=0.005, bund_hoehe=0.090),
        schuh=schuh(PUMPS, absatz=0.025, sohle=0.010),
        frisur=lambda Kp: frisur_lang(Kp, unten=0.120, pony=5.0, gesicht=58.0, volumen=1.05),
        kopf_extra=[mx.brille("brille", breite=0.024, hoehe=0.014)],
        rumpf_extra=[mx.hemdkragen("oberteil", hoehe=0.026, offen=0.030)],
    )


def _jogger():
    f = basis_farben("hell", "hellblond", "#e2587f", "#1d1d22", "#f2f2f2", "#d94a6f")
    f.update(haarband=S("#e2587f", "akzent"), uhr=S("#222326", None, "plastik"))
    return dict(
        koerper=dict(groesse=1.68, art="w", sohle=0.032),
        farben=f,
        oben=dict(typ="sportshirt", aermel="kurz", aermel_t=0.09, zug=0.002, saum=0.040),
        unten=dict(typ="leggings", weite=0.036, zug=0.002, bund_hoehe=0.080),
        schuh=schuh(LAUFSCHUH),
        frisur=lambda Kp: frisur_eng(Kp, oben=0.008),
        kopf_extra=[mx.zopf("haare", laenge=0.20, dicke=0.022, hoch=18.0), mx.haarband()],
        arm_extra_l=[mx.uhr("uhr")],
    )


def _teenager():
    f = basis_farben("braun", "schwarz", "#2b3a55", "#5a6f8f", "#1c1c1e", "#f2f0ea")
    f.update(kordel=S("#e8e6e0", None, "plastik"), kopfhoerer=S("#222225", "akzent", "plastik"))
    return dict(
        koerper=dict(groesse=1.74, art="m", sohle=0.028, breite=0.95),
        farben=f,
        oben=dict(typ="hoodie", aermel="lang", bund=0.035),
        unten=dict(typ="jeans", weite=0.054),
        schuh=schuh(SNEAKER),
        frisur=lambda Kp: frisur_kurz(Kp, oben=0.030, strubbel=1.2, pony=5.0, spitzen_l=3.0, volumen=1.1),
        kopf_extra=[mx.kopfhoerer("kopfhoerer")],
        rumpf_extra=[mx.kapuze(), mx.kordeln()],
    )


def _einkaeuferin():
    f = basis_farben("rosig", "grau", "#7a5c8a", "#4a4a52", ("leder", "#5a3e2a", "schuhe"), "#2a1e16")
    f.update(beutel=S("#d9cdb4", None), lauch=S("#5f8a3a", None, "pflanze"), knopf=S("#e6e0d0", None, "plastik"),
             hemd=S("#eee8dc", None))
    return dict(
        koerper=dict(groesse=1.64, art="w", sohle=0.020, bauch=0.3),
        farben=f,
        oben=dict(typ="strick", aermel="lang", ausschnitt=dict(z_unten=0.050, breite=0.055, mat="hemd")),
        unten=dict(typ="stoffhose", weite=0.054),
        schuh=schuh(HALBSCHUH, sohle=0.020, rund=1.0, spitze=0.014),
        frisur=lambda Kp: frisur_kurz(Kp, ansatz=ANSATZ_FRAU, oben=0.034, strubbel=1.4, seite=0.012,
                                      pony=4.0, spitzen_l=3.0),
        rumpf_extra=[mx.knoepfe(zs_rel=(0.030, -0.020, -0.070), r=0.006)],
        faust_r=True, arm_extra_r=[mx.stoffbeutel(inhalt_mat="lauch")],
    )


def _herr_hut():
    f = basis_farben("rosig", "weiss", "#5a4c3c", "#55534f", ("leder", "#2a1d14", "schuhe"), "#1a120c")
    f.update(hut=S("#2e2a26", "akzent"), hutband=S("#141210", None), schal=S("#8a2b2b", None),
             knopf=S("#1d1915", None, "plastik"))
    return dict(
        koerper=dict(groesse=1.75, art="m", sohle=0.018, gebeugt=0.3),
        farben=f,
        oben=dict(typ="mantel", aermel="lang", saum=-0.078, zug=0.020, zug_arm=0.014,
                  ausschnitt=dict(z_unten=0.140, breite=0.055, mat="schal")),
        unten=dict(typ="stoffhose", weite=0.058),
        schuh=schuh(HALBSCHUH),
        frisur=lambda Kp: frisur_kranz(Kp, oben=0.006),
        gesicht=dict(nase=1.12, kinn=1.05),
        kopf_extra=[mx.hut("hut"), mx.bart("haare", voll=False, dicke=0.004)],
        rumpf_extra=[mx.revers(breite=0.075, z_knopf_rel=0.120), mx.knoepfe(xs=(0.04, -0.04),
                                                                            zs_rel=(0.080, -0.010, -0.100))],
    )


def _studentin():
    f = basis_farben("tief", "schwarz", "#6e8a5a", "#3d4f6e", "#e9e6df", "#e0ddd4")
    f.update(rucksack=S("#3b4a6b", "akzent"), gurt=S("#23262c", None))
    return dict(
        koerper=dict(groesse=1.67, art="w", sohle=0.026),
        farben=f,
        oben=dict(typ="pulli", aermel="lang", bund=0.025),
        unten=dict(typ="jeans", weite=0.050, zug=0.005),
        schuh=schuh(SNEAKER, sohle=0.026, kappe=0.044, rist=0.068, schaft=0.075),
        frisur=lambda Kp: frisur_lang(Kp, unten=-0.020, volumen=1.3, strubbel=0.9, pony=3.0),
        rumpf_extra=[mx.rucksack("rucksack", "gurt")],
    )


FIGUREN = {
    "spieler1": _spieler1, "spieler2": _spieler2, "spieler3": _spieler3, "spieler4": _spieler4,
    "kunde_normal": _kunde_normal, "kunde_eilig": _kunde_eilig, "kunde_vip": _kunde_vip,
    "kunde_kritiker": _kunde_kritiker, "kunde_kind": _kunde_kind, "kunde_rentner": _kunde_rentner,
    "verkaeufer": _verkaeufer, "buero": _buero, "arbeiter": _arbeiter, "croupier": _croupier,
    "tuersteher": _tuersteher, "kundin": _kundin, "kundin_eilig": _kundin_eilig,
    "verkaeuferin": _verkaeuferin, "buero_frau": _buero_frau, "jogger": _jogger, "teenager": _teenager,
    "einkaeuferin": _einkaeuferin, "herr_hut": _herr_hut, "studentin": _studentin,
}
