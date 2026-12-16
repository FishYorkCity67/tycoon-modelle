# -*- coding: utf-8 -*-
"""
Byte Tycoon – Figuren, Schritt 2: Spieler Stufe 2–4, Kundin VIP, Restaurantkritiker, Kind, Rentner und Hund.

Die Menschen nutzen den Bauplan aus modelle_figuren.py (mensch, kopf, schuh, hand, huelle …). Dazu kommen hier
allgemeinere Varianten von Rumpf, Arm und Bein:

  rumpf2   Kleidungszonen frei wählbar (f["zonen"]), optional ein Mantelrock bis über die Knie (f["rock"])
  arm2     Ärmel kurz, hochgekrempelt, mit Manschette oder Pelzbesatz (f["oben"]["aermel"]); Haltungen
           haengen, handy, leine (Unterarm nach vorne unten) und vorne (Richtung f["unterarm_l"/"_r"])
  bein2    zusätzlich kurze Hose mit Socken und Strumpfhose

Spieler 2–4 sind dieselbe Person wie spieler1 (Größe, Haut, Gesicht, Haare), nur besser angezogen.

Hund (Rahmen "hund"): rumpf, kopf und vier Beine (bein_vl/vr vorne, bein_hl/hr hinten), jedes Teil mit dem
Ursprung im Gelenk (Körpermitte, Halsansatz, Schulter, Hüfte). Er schaut wie alle Figuren nach −Y.
Die Leine des Rentners endet am Halsband, wenn der Hund mit Ursprung HUND_PLATZ (im Raum des Rentners) läuft.
"""
import math
from contextlib import nullcontext

from mathutils import Matrix

import bau
import modelle_figuren as mf
import teile
from bau import V, modell
from modelle_figuren import farben, huelle, lerp, pfad_laengen, rohr_ringe, se_ring, tab_wert

# ==============================================================================
# Rumpf mit freien Zonen und Mantelrock
# ==============================================================================


def rumpf2(m, f):
    """Wie modelle_figuren.rumpf; Zonen aus f["zonen"](f) = [(z bis, Dicke, Farbschlüssel), …, (None, …)]."""
    mt = farben(f)
    tab = f["rumpf_tab"]
    zonen = f["zonen"](f) if f.get("zonen") else mf.rumpf_zonen(f)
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
    kragen = mt[f["oben"].get("kragen", zonen[-1][2])]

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
    if f.get("rock"):
        mantelrock(m, f, mt, zonen)
    if f.get("rumpf_extra"):
        f["rumpf_extra"](m, f, dict(mats=mt, ringe=ringe, fv=teile.flaeche_fn(ringe, -1),
                                    fh=teile.flaeche_fn(ringe, 1)))
    m.gelenk(f["fig"], (0.0, 0.0, f["z_huefte"]))


def mantelrock(m, f, mt, zonen):
    """Unterer Teil eines langen Mantels: ausgestellt von der Hüfte bis zum Saum f["rock"]["z"], Saumbesatz und
    Saumkante (von unten sichtbar). Beginnt im Rumpf, die Beine stecken darin."""
    r = f["rock"]
    d = zonen[0][1]
    zh = f["z_huefte"]
    a, yv, yh, p = tab_wert(f["rumpf_tab"], zh)
    zs, w = r["z"], r["weit"]

    def ring(z, s):
        return se_ring(z, (a + d) * s, (yv - d) * s, (yh + d) * s, 10, min(p, 2.3))

    stufen = [(zh + 0.05, 0.96), (lerp(zh, zs, 0.40), lerp(1.03, w, 0.45)),
              (zs + r.get("saum_h", 0.07), lerp(1.03, w, 0.93)), (zs, w), (zs + 0.006, w - 0.045)]
    ringe = [ring(z, s) for z, s in stufen]
    huelle(m, ringe, lambda c, j, k: mt[r["saum"]] if j >= 3 else mt[zonen[0][2]], glatt=50)


# ==============================================================================
# Arme
# ==============================================================================


def aermel2(f, Lu, Lf):
    """[(Bogenlänge, Radius, Farbschlüssel der Fläche danach)] vom Schultergelenk bis zum Handgelenk."""
    ra, o = f["r_arm"], f["oben"]
    d = o["arm"]
    key = o.get("arm_key", "oben")
    art = o.get("aermel", "lang")
    L = Lu + Lf
    if art == "kurz":                           # T-Shirt: Saum über der Mitte des Oberarms
        s1 = 0.48 * Lu
        return [(0.0, ra[0] + d, key), (s1, ra[1] + d + 0.007, key), (s1 + 0.002, ra[1] * 0.97, "haut"),
                (Lu, ra[2], "haut"), (Lu + 0.35 * Lf, ra[3], "haut"), (L, ra[4], None)]
    if art == "gekrempelt":                     # Hemdsärmel bis über den Ellbogen hochgerollt
        return [(0.0, ra[0] + d, key), (0.5 * Lu, ra[1] + d, key), (Lu + 0.012, ra[2] + d + 0.003, key),
                (Lu + 0.014, ra[2] + d + 0.014, key), (Lu + 0.066, ra[3] + d + 0.012, key),
                (Lu + 0.068, ra[3] * 0.99, "haut"), (L, ra[4], None)]
    if art == "pelz":                           # Pelzmantel mit breitem Besatz am Handgelenk
        c = o["manschette"]
        return [(0.0, ra[0] + d, key), (Lu, ra[2] + d + 0.004, key),
                (L - 0.095, ra[4] + d + 0.004, key), (L - 0.093, ra[4] + d + 0.021, c),
                (L - 0.004, ra[4] + 0.006, c), (L, ra[4] + 0.004, None)]
    if art == "manschette" and key != "oben":
        st = mf.aermel_stellen(f, Lu, Lf)
        return [(s, r, key if k == "oben" else k) for s, r, k in st]
    return mf.aermel_stellen(f, Lu, Lf)


RICHTUNG = {"handy": (-0.12, -0.97, 0.20), "leine": (0.10, -0.50, -0.86)}


def arm2(m, f, seite):
    mt = farben(f)
    lr = "l" if seite > 0 else "r"
    xs, zs = f["x_schulter"], f["z_schulter"]
    J = V((xs, 0.0, zs))
    Lu, Lf = f["l_oberarm"], f["l_unterarm"]
    de, dw = f["arm_ab"]
    pose = f.get("pose_" + lr, "haengen")
    if pose == "haengen":
        E = V((xs + de, 0.012, zs - Lu))
        W = V((xs + dw, -0.004, zs - Lu - Lf))
        t_u = (W - E).normalized()
        hpose = "haengen"
    else:
        t_u = V(RICHTUNG.get(pose) or f["unterarm_" + lr]).normalized()
        E = V((xs + de + 0.006, 0.0 if pose == "leine" else 0.030, zs - Lu))
        W = E + t_u * Lf
        hpose = "haengen" if pose == "leine" else "handy"
    st = aermel2(f, (E - J).length, (W - E).length)
    ringe = rohr_ringe([J, E, W], [(s, r) for s, r, _ in st], 8)
    bm = [mt[key] for _, _, key in st[:-1]]
    kuppe = J + V((0.0, 0.0, 0.75 * st[0][1]))
    with (nullcontext() if seite > 0 else m.gespiegelt()):
        huelle(m, ringe, lambda c, j, k: bm[min(max(j, 0), len(bm) - 1)], oben=True, unten=tuple(kuppe), glatt=50)
        mf.hand(m, f, W, t_u, hpose, mt["haut"])
        extra = f.get("arm_extra", {}).get(lr)
        if extra:
            extra(m, f, dict(mats=mt, W=W, E=E, J=J, t=t_u))
    m.gelenk(f["fig"], (seite * xs, 0.0, zs))


# ==============================================================================
# Beine
# ==============================================================================


def bein2(m, f, seite):
    """Wie modelle_figuren.bein; zusätzlich "kurz" (kurze Hose, nackte Knie, Socken) und "strumpf"."""
    h = f["hose"]
    if h["art"] not in ("kurz", "strumpf"):
        mf.bein(m, f, seite)
        return
    mt = farben(f)
    xh, zh, zk, za = f["x_huefte"], f["z_huefte"], f["z_knie"], f["z_knoechel"]
    Hj, K, A = V((xh, 0.0, zh)), V((xh + 0.004, -0.008, zk)), V((xh + 0.008, 0.004, za))
    L1, L2 = (K - Hj).length, (A - K).length
    rb = f["r_bein"]
    d = h["dicke"]

    def sz(z):
        return L1 + (zk - z) / (zk - za) * L2

    if h["art"] == "kurz":
        s1 = h.get("laenge", 0.72) * L1
        rm = lerp(rb[1], rb[2], 0.45)
        st = [(0.0, rb[0] + d, "hose"), (s1, rm + d + 0.016, "hose"), (s1 + 0.002, rm * 0.97, "haut"),
              (L1, rb[2], "haut"), (L1 + 0.40 * L2, rb[3], "haut"),
              (sz(za + h.get("socke", 0.12)), rb[4] + 0.003, "socke"), (sz(za + 0.02), rb[5] + 0.007, None)]
    else:
        st = [(0.0, rb[0] + d, "hose"), (0.45 * L1, rb[1] + d, "hose"), (L1, rb[2] + d, "hose"),
              (L1 + 0.40 * L2, rb[3] + d, "hose"), (sz(0.05), rb[4] + d + 0.002, None)]
    ringe = rohr_ringe([Hj, K, A], [(s, r) for s, r, _ in st], 8)
    bm = [key for _, _, key in st[:-1]]
    kuppe = Hj + V((0.0, 0.0, 0.7 * st[0][1]))
    with (nullcontext() if seite > 0 else m.gespiegelt()):
        huelle(m, ringe, lambda c, j, k: mt[bm[min(max(j, 0), len(bm) - 1)]], oben=True, unten=tuple(kuppe),
               glatt=50)
        mf.schuh(m, f, A)
    m.gelenk(f["fig"], (seite * xh, 0.0, zh))


# ==============================================================================
# Anmelden
# ==============================================================================

TEILE2 = (("kopf", mf.kopf), ("rumpf", rumpf2),
          ("arm_l", lambda m, f: arm2(m, f, 1)), ("arm_r", lambda m, f: arm2(m, f, -1)),
          ("bein_l", lambda m, f: bein2(m, f, 1)), ("bein_r", lambda m, f: bein2(m, f, -1)))


def figur2(f):
    mf.mensch(f)
    if f["fig"] in bau.spez.MENSCHEN:      # Menschen baut jetzt modelle_menschen.py (Prompt 2)
        return f
    for teil, fn in TEILE2:
        modell("%s_%s" % (f["fig"], teil))(lambda m, f=f, fn=fn: fn(m, f))
    return f


def zonen(*stufen):
    """Zonen relativ zur Figur: stufen = [(Bezug, Abstand, Dicke, Schlüssel), …]; Bezug "huefte", "hals" oder None
    für die letzte Zone."""
    def fn(f):
        out = []
        for bezug, ab, dicke, key in stufen:
            z = None if bezug is None else f["z_huefte" if bezug == "huefte" else "z_hals"] + ab
            out.append((z, dicke, key))
        return out
    return fn


# ==============================================================================
# Haare, Brillen, Bärte, Mütze
# ==============================================================================


def _haar_lang(th, zr):
    """Lang und offen: Stirn frei, an den Seiten und hinten bis in den Nacken."""
    if th <= -55:
        g = 0.250
    elif th <= -22:
        g = lerp(0.250, 0.120, (th + 55) / 33)
    else:
        g = 0.020
    return zr > g


mf.HAARSCHNITTE["lang"] = _haar_lang


def langhaar(m, f, ctx):
    """Haare, die seitlich ums Gesicht und hinten bis auf die Schultern fallen (offene Hülle, oben im Kopf)."""
    mt, k, zh = ctx["mats"], ctx["k"], ctx["zh"]
    reihen = [(0.215, 0.066, -0.035, 0.092), (0.150, 0.096, -0.022, 0.126), (0.060, 0.094, 0.000, 0.122),
              (-0.030, 0.090, 0.028, 0.114), (-0.080, 0.078, 0.052, 0.102)]
    ringe = [se_ring(zh + z * k, a * k, yv * k, yh * k, 10, 2.2) for z, a, yv, yh in reihen]
    huelle(m, ringe, lambda *a: mt["haar"], unten=True, glatt=55)


def _brillen_ebene(ctx):
    k, zh, fv = ctx["k"], ctx["zh"], ctx["fv"]
    ez = zh + 0.178 * k
    yb = min(fv(x * k, ez + dz * k) for x in (0.0, 0.02, 0.04, 0.056) for dz in (-0.016, 0.0, 0.014)) - 0.012
    return ez, yb


def _buegel(m, k, ez, yb, mat):
    for sx in (-1, 1):
        x0, x1 = sx * 0.060 * k, sx * 0.080 * k
        m.poly([(x0, yb, ez + 0.012 * k), (x0, yb, ez + 0.006 * k), (x1, 0.012 * k, ez - 0.002 * k),
                (x1, 0.012 * k, ez + 0.003 * k)], mat, (sx, 0.0, 0.0))


def sonnenbrille(m, f, ctx):
    """Dunkle Sonnenbrille: zwei Gläser mit Rahmen in einer Ebene vor den Augen, Steg, Bügel bis zu den Ohren."""
    k = ctx["k"]
    mat = ctx["mats"]["brille"]
    ez, yb = _brillen_ebene(ctx)
    for sx in (-1, 1):
        um = [(sx * 0.010 * k, ez + 0.014 * k), (sx * 0.060 * k, ez + 0.016 * k), (sx * 0.058 * k, ez - 0.004 * k),
              (sx * 0.044 * k, ez - 0.020 * k), (sx * 0.020 * k, ez - 0.018 * k), (sx * 0.010 * k, ez - 0.004 * k)]
        teile.ebene(m, um, mat, "y", yb, -1)
    m.rf("-y", yb, (-0.011 * k, 0.011 * k), (ez + 0.008 * k, ez + 0.013 * k), mat)
    _buegel(m, k, ez, yb, mat)


def rundbrille(m, f, ctx):
    """Runde Brille mit dünnem Metallrahmen (Achteck), ohne Glas."""
    k = ctx["k"]
    mat = ctx["mats"]["brille"]
    ez, yb = _brillen_ebene(ctx)
    ra, ri = 0.023 * k, 0.0195 * k
    for sx in (-1, 1):
        cx = sx * 0.034 * k
        for i in range(8):
            w0, w1 = 2 * math.pi * i / 8 + math.pi / 8, 2 * math.pi * (i + 1) / 8 + math.pi / 8
            q = [(cx + ra * math.cos(w0), ez + ra * math.sin(w0)), (cx + ra * math.cos(w1), ez + ra * math.sin(w1)),
                 (cx + ri * math.cos(w1), ez + ri * math.sin(w1)), (cx + ri * math.cos(w0), ez + ri * math.sin(w0))]
            teile.ebene(m, q, mat, "y", yb, -1)
    m.rf("-y", yb, (-0.012 * k, 0.012 * k), (ez + 0.004 * k, ez + 0.008 * k), mat)
    _buegel(m, k, ez, yb, mat)


def schnurrbart(m, f, ctx, breit=0.030):
    k, zh = ctx["k"], ctx["zh"]
    teile.aufkleber(m, ctx["ringe"], [(-breit * k, zh + 0.107 * k), (-0.010 * k, zh + 0.113 * k),
                                      (0.010 * k, zh + 0.113 * k), (breit * k, zh + 0.107 * k),
                                      (0.016 * k, zh + 0.123 * k), (-0.016 * k, zh + 0.123 * k)],
                    ctx["mats"]["haar"], abstand=0.0035, teilung=1)


def spitzbart(m, f, ctx):
    k, zh = ctx["k"], ctx["zh"]
    teile.aufkleber(m, ctx["ringe"], [(-0.015 * k, zh + 0.060 * k), (0.0, zh + 0.040 * k), (0.015 * k, zh + 0.060 * k),
                                      (0.012 * k, zh + 0.088 * k), (-0.012 * k, zh + 0.088 * k)],
                    ctx["mats"]["haar"], abstand=0.0030, teilung=1)


def kritiker_kopf(m, f, ctx):
    rundbrille(m, f, ctx)
    schnurrbart(m, f, ctx, breit=0.026)
    spitzbart(m, f, ctx)


def schiebermuetze(m, f, ctx):
    """Flache Schiebermütze: Kopfband über den Haaren, nach vorne gezogener Deckel, kurzer Schirm."""
    mt, k, zh = ctx["mats"], ctx["k"], ctx["zh"]
    zt = f["H"]
    z1 = zh + 0.198 * k
    yv1 = -0.097 * k - 0.011
    reihen = [(z1, 0.079 * k + 0.011, yv1, 0.107 * k + 0.011), (zh + 0.250 * k, 0.088 * k, -0.130 * k, 0.110 * k),
              (zt - 0.009, 0.072 * k, -0.122 * k, 0.084 * k)]
    ringe = [se_ring(z, a, yv, yh, 10, 2.3) for z, a, yv, yh in reihen]
    huelle(m, ringe, lambda *a: mt["muetze"], oben=(0.0, -0.025 * k, zt), glatt=40)
    bau.platte3d(m, [(-0.074 * k, yv1 + 0.028, z1 + 0.006), (0.074 * k, yv1 + 0.028, z1 + 0.006),
                     (0.060 * k, yv1 - 0.046, z1 - 0.014), (-0.060 * k, yv1 - 0.046, z1 - 0.014)], 0.008,
                 mt["muetze"], oben=(0.0, 0.0, 1.0))


def rentner_kopf(m, f, ctx):
    schiebermuetze(m, f, ctx)
    schnurrbart(m, f, ctx)


# ==============================================================================
# Kleidung am Rumpf
# ==============================================================================


def _gesaesstaschen(m, f, rg, mat):
    bx, zhf = f["bx"], f["z_huefte"]
    for sx in (-1, 1):
        x0, x1 = sx * 0.035 * bx, sx * 0.118 * bx
        z0, z1 = zhf - 0.075, zhf + 0.012
        um = [(x0, z1), (x1, z1), (x1 - sx * 0.006, z0 + 0.018), ((x0 + x1) / 2, z0), (x0 + sx * 0.006, z0 + 0.018)]
        teile.aufkleber(m, rg, um, mat, abstand=0.0015, seite=1, teilung=1)


def tshirt_extra(m, f, ctx):
    """Rundhals-Bündchen, kleines Logo auf der Brust, Gesäßtaschen der Jeans."""
    mt, fv, rg = ctx["mats"], ctx["fv"], ctx["ringe"]
    zh, zs, bx = f["z_hals"], f["z_schulter"], f["bx"]
    teile.band_auf(m, fv, [(-0.060 * bx, zh - 0.002), (-0.034 * bx, zh - 0.028), (0.034 * bx, zh - 0.028),
                           (0.060 * bx, zh - 0.002)], 0.012, mt["oben2"], abstand=0.0015)
    cx, cz = 0.082 * bx, zs - 0.120
    teile.aufkleber(m, fv, [(cx - 0.030, cz - 0.016), (cx + 0.030, cz - 0.016), (cx + 0.008, cz + 0.020),
                            (cx - 0.004, cz + 0.006)], mt["logo"], abstand=0.0015)
    _gesaesstaschen(m, f, rg, mt["hose2"])


def weste_extra(m, f, ctx):
    """Hemd im V-Ausschnitt der Weste, Kragenspitzen, Knöpfe, Paspeltaschen, Uhrkette, Westenspitzen vorne,
    Rückenteil aus Futterstoff mit Riegel."""
    mt, fv, fh = ctx["mats"], ctx["fv"], ctx["fh"]
    zh, zs, zhf, bx = f["z_hals"], f["z_schulter"], f["z_huefte"], f["bx"]
    zu = zhf + f["oben"]["saum"]
    zk = zhf + 0.285 * bx
    teile.aufkleber(m, fv, [(-0.064 * bx, zh - 0.004), (0.064 * bx, zh - 0.004), (0.011, zk), (-0.011, zk)],
                    mt["hemd"], abstand=0.0015)
    for sx in (-1, 1):
        teile.aufkleber(m, fv, [(sx * 0.026 * bx, zh - 0.008), (sx * 0.070 * bx, zh - 0.004),
                                (sx * 0.050 * bx, zh - 0.056)], mt["hemd"], abstand=0.0032)
    zb = zu + 0.040
    for i in range(4):
        z = zk - 0.022 - i * (zk - 0.022 - zb) / 3
        teile.aufkleber(m, fv, [(-0.0065, z), (0.0, z - 0.0065), (0.0065, z), (0.0, z + 0.0065)], mt["knopf"],
                        abstand=0.0030, teilung=1)
    for sx in (-1, 1):
        x0, x1 = sx * 0.050 * bx, sx * 0.125 * bx
        z0 = zu + 0.085
        teile.aufkleber(m, fv, [(x0, z0), (x1, z0 + 0.008), (x1, z0 + 0.018), (x0, z0 + 0.010)], mt["rueck"],
                        abstand=0.0025)
    teile.band_auf(m, fv, [(0.006, zb + (zk - 0.022 - zb) / 3), (0.050 * bx, zu + 0.100), (0.088 * bx, zu + 0.096)],
                   0.0045, mt["gold"], abstand=0.0034)
    for sx in (-1, 1):
        teile.aufkleber(m, fv, [(sx * 0.003, zu + 0.004), (sx * 0.140 * bx, zu + 0.004), (sx * 0.022 * bx, zu - 0.048)],
                        mt["oben"], abstand=0.0016)
    teile.aufkleber(m, fh, [(-0.135 * bx, zu + 0.010), (0.135 * bx, zu + 0.010), (0.125 * bx, zs - 0.045),
                            (-0.125 * bx, zs - 0.045)], mt["rueck"], abstand=0.0015)
    teile.aufkleber(m, fh, [(-0.070 * bx, zu + 0.055), (0.070 * bx, zu + 0.055), (0.070 * bx, zu + 0.078),
                            (-0.070 * bx, zu + 0.078)], mt["oben"], abstand=0.0030)


def kritiker_extra(m, f, ctx):
    """Sakko offen über dem Rollkragenpulli: Pulli im Ausschnitt, Revers, zwei Knöpfe, Taschenklappen."""
    mt, fv, rg = ctx["mats"], ctx["fv"], ctx["ringe"]
    zh, zs, zhf, bx = f["z_hals"], f["z_schulter"], f["z_huefte"], f["bx"]
    zk = zhf + 0.20 * bx
    teile.aufkleber(m, fv, [(-0.068 * bx, zh - 0.026), (0.068 * bx, zh - 0.026), (0.016, zk + 0.012),
                            (-0.016, zk + 0.012)], mt["rolli"], abstand=0.0015)
    for sx in (-1, 1):
        um = [(sx * 0.068 * bx, zh - 0.026), (sx * 0.110 * bx, zh - 0.050), (sx * 0.050 * bx, zk + 0.045),
              (sx * 0.016, zk + 0.012)]
        teile.aufkleber(m, fv, um, mt["revers"], abstand=0.0022)
    for zz in (zk - 0.004, zk - 0.105 * bx):
        teile.aufkleber(m, rg, [(-0.007, zz), (0.0, zz - 0.007), (0.007, zz), (0.0, zz + 0.007)], mt["knopf"],
                        abstand=0.0025, teilung=1)
    for sx in (-1, 1):
        x0, x1 = sx * 0.055 * bx, sx * 0.150 * bx
        z0 = zhf + 0.035 * bx
        teile.aufkleber(m, fv, [(x0, z0), (x1, z0), (x1, z0 + 0.038), (x0, z0 + 0.038)], mt["revers"],
                        abstand=0.0015)


def strickjacke_extra(m, f, ctx):
    """Strickjacke: Hemd mit Kragen im Ausschnitt, fünf Knöpfe, aufgesetzte Taschen."""
    mt, fv = ctx["mats"], ctx["fv"]
    zh, zhf, bx = f["z_hals"], f["z_huefte"], f["bx"]
    zu = zhf + f["oben"]["saum"]
    zk = zhf + 0.255 * bx
    teile.aufkleber(m, fv, [(-0.062 * bx, zh - 0.004), (0.062 * bx, zh - 0.004), (0.012, zk), (-0.012, zk)],
                    mt["hemd"], abstand=0.0015)
    for sx in (-1, 1):
        teile.aufkleber(m, fv, [(sx * 0.022 * bx, zh - 0.010), (sx * 0.066 * bx, zh - 0.002),
                                (sx * 0.048 * bx, zh - 0.050)], mt["hemd"], abstand=0.0032)
    for i in range(5):
        z = zk - 0.020 - i * (zk - 0.020 - (zu + 0.065)) / 4
        teile.aufkleber(m, fv, [(-0.0065, z), (0.0, z - 0.0065), (0.0065, z), (0.0, z + 0.0065)], mt["knopf"],
                        abstand=0.0034, teilung=1)
    for sx in (-1, 1):
        x0, x1 = sx * 0.040 * bx, sx * 0.140 * bx
        z0 = zu + 0.055
        teile.platte_auf(m, fv, [(x0, z0), (x1, z0), (x1, z0 + 0.105), (x0, z0 + 0.105)], 0.004, mt["oben2"],
                         teilung=1)


def pelz_extra(m, f, ctx):
    """Pelzkragen um Hals und Schultern, Ausschnitt mit schwarzem Kleid, Goldkette mit Anhänger, Pelzbesatz an
    den Vorderkanten."""
    mt, fv = ctx["mats"], ctx["fv"]
    zh, bx = f["z_hals"], f["bx"]
    tab = f["rumpf_tab"]
    d = f["zonen"](f)[0][1]

    def ring(z, plus, s=1.0):
        a, yv, yh, p = tab_wert(tab, z)
        return se_ring(z, (a + d + plus) * s, (yv - d - plus) * s, (yh + d + plus) * s, 10, min(p, 2.4))

    ringe = [ring(zh - 0.090, -0.004), ring(zh - 0.072, 0.032), ring(zh - 0.025, 0.040), ring(zh + 0.012, 0.000)]
    huelle(m, ringe, lambda *a: mt["pelz2"], glatt=60)
    zv = zh - 0.230
    teile.aufkleber(m, fv, [(-0.064 * bx, zh - 0.076), (0.064 * bx, zh - 0.076), (0.0, zv)], mt["kleid"],
                    abstand=0.0015)
    teile.band_auf(m, fv, [(-0.046 * bx, zh - 0.078), (-0.022 * bx, zh - 0.135), (0.0, zh - 0.150),
                           (0.022 * bx, zh - 0.135), (0.046 * bx, zh - 0.078)], 0.006, mt["gold"], abstand=0.0026)
    teile.aufkleber(m, fv, [(-0.011, zh - 0.162), (0.0, zh - 0.186), (0.011, zh - 0.162), (0.0, zh - 0.150)],
                    mt["gold"], abstand=0.0034, teilung=1)
    for sx in (-1, 1):
        teile.band_auf(m, fv, [(sx * 0.066 * bx, zh - 0.072), (sx * 0.010, zv + 0.012)], 0.026, mt["pelz2"],
                       abstand=0.0030)
    teile.band_auf(m, fv, [(0.0, zv + 0.010), (0.0, f["z_huefte"] + 0.050)], 0.030, mt["pelz2"], abstand=0.0030)


def ranzen_extra(m, f, ctx):
    """Schulranzen auf dem Rücken: Kasten, Deckel über Oberseite und Rückseite, Reflektoren, Schloss, Gurte über
    die Schultern und vorne bis unter die Arme."""
    mt, fv, fh, rg = ctx["mats"], ctx["fv"], ctx["fh"], ctx["ringe"]
    zh, zs, bx = f["z_hals"], f["z_schulter"], f["bx"]
    z1 = zs - 0.040
    z0 = z1 - 0.320
    xb = 0.140
    yb = max(fh(x, z) for x in (-xb, -0.06, 0.0, 0.06, xb) for z in (z0, (z0 + z1) / 2, z1)) + 0.004
    t = 0.140
    m.quader((-xb, yb, z0), (xb, yb + t, z1), mt["ranzen"], fase=0.022, kanten="z +z", ohne="-y")
    m.quader((-xb + 0.010, yb + 0.030, z1 - 0.002), (xb - 0.010, yb + t + 0.012, z1 + 0.012), mt["deckel"],
             ohne="-z")
    m.quader((-xb + 0.010, yb + t, z0 + 0.105), (xb - 0.010, yb + t + 0.012, z1 - 0.002), mt["deckel"],
             ohne="-y +z")
    yr = yb + t + 0.0125
    m.rf("+y", yr, (-xb + 0.030, xb - 0.030), (z0 + 0.150, z0 + 0.180), mt["reflektor"])
    m.rf("+y", yr, (-0.026, 0.026), (z0 + 0.110, z0 + 0.134), mt["reflektor"])
    for sx, s in ((1, "+x"), (-1, "-x")):
        m.rf(s, sx * (xb + 0.001), (yb + 0.04, yb + 0.10), (z0 + 0.04, z0 + 0.20), mt["reflektor"])
    # Gurte über die Schultern: vorne an der Brust, über die Schulter, hinten in den Ranzen
    for sx in (-1, 1):
        x = sx * 0.072 * bx
        oben = max(r[0][2] for r in rg if max(abs(p[0]) for p in r) > abs(x) + 0.015)
        zt = oben + 0.006
        pts = [(x, fv(x, zs - 0.07) - 0.004, zs - 0.07), (x, fv(x, zt - 0.012) - 0.006, zt),
               (x, fh(x, zt - 0.012) + 0.006, zt), (x, yb + 0.06, z1 - 0.01)]
        m.sweep(pts, bau.rechteck(-0.0025, -0.016, 0.0025, 0.016), mt["gurt"], normale=(1.0, 0.0, 0.0))
        teile.band_auf(m, fv, [(x, zs - 0.065), (sx * 0.110 * bx, zs - 0.200)], 0.032, mt["gurt"], abstand=0.0025)


# ==============================================================================
# Dinge in der Hand
# ==============================================================================


def _hand_matrix(W, d, k, normale, vor=0.09, hoch=0.024):
    """Lokales Koordinatensystem in der Hand: Z = normale, Y entlang des Unterarms."""
    Zl = V(normale).normalized()
    Yl = (d - Zl * d.dot(Zl)).normalized()
    Xl = Yl.cross(Zl)
    P = W + d * vor * k + V((0.0, 0.0, hoch))
    return Matrix(((Xl.x, Yl.x, Zl.x, P.x), (Xl.y, Yl.y, Zl.y, P.y), (Xl.z, Yl.z, Zl.z, P.z), (0.0, 0.0, 0.0, 1.0)))


def notizblock(m, f, ctx):
    """Notizblock flach in der Hand, schräg zum Gesicht: Pappdeckel, Papier (schild, UV 0–1), Spirale oben."""
    mt = ctx["mats"]
    with m.trafo(_hand_matrix(ctx["W"], ctx["t"], f["hand"], (0.0, 0.45, 0.89), vor=0.085, hoch=0.026)):
        m.quader((-0.052, -0.074, -0.005), (0.052, 0.074, 0.005), mt["block"], fase=0.003, kanten="z")
        m.rf("+z", 0.0052, (-0.047, 0.047), (-0.068, 0.062), mt["papier"])
        m.stab((-0.047, 0.068, 0.0065), (0.047, 0.068, 0.0065), 0.009, 0.007, mt["spirale"], normale=(0.0, 0.0, 1.0))


def stift(m, f, ctx):
    """Kugelschreiber zwischen Daumen und Zeigefinger, Spitze nach innen zum Block."""
    mt, W, d = ctx["mats"], ctx["W"], ctx["t"]
    k = f["hand"]
    p0 = W + d * 0.07 * k + V((0.0, 0.0, 0.024))
    r = (d + V((-0.95, 0.10, -0.35))).normalized()
    p1 = p0 + r * 0.115
    m.zyl(tuple(p0 - r * 0.020), tuple(p1), 0.0055, 6, mt["stift"])
    m.zyl(tuple(p1), tuple(p1 + r * 0.016), 0.0055, 6, mt["stift"], r1=0.0012, deckel=(False, True))


def uhr(m, f, ctx):
    """Goldene Armbanduhr über der Hemdmanschette, Zifferblatt außen (Handrücken)."""
    mt, W, d = ctx["mats"], ctx["W"], ctx["t"]
    ra = f["r_arm"][4]
    P = W - d * 0.014
    m.zyl(tuple(P - d * 0.009), tuple(P + d * 0.009), ra + 0.0105, 8, mt["uhr"], deckel=(False, False))
    n = V((1.0, 0.0, 0.0)) - d * d.x
    n.normalize()
    m.zyl(tuple(P + n * (ra + 0.008)), tuple(P + n * (ra + 0.017)), 0.0155, 8, mt["uhr"],
          mats=[mt["uhr"], mt["uhr"], mt["zifferblatt"]])


def handtasche(m, f, ctx):
    """Kleine Handtasche aus Lack mit Henkel in der hängenden Hand, goldener Verschluss."""
    mt, W = ctx["mats"], ctx["W"]
    k = f["hand"]
    cx, cy, zt = W.x + 0.010, W.y - 0.012, W.z - 0.150 * k
    t, b, h = 0.040, 0.120, 0.165
    m.quader((cx - t, cy - b, zt - h), (cx + t, cy + b, zt), mt["tasche"], fase=0.014, kanten="x")
    gp = [(cx, cy - 0.060, zt - 0.002), (cx, cy - 0.040, zt + 0.080), (cx, cy + 0.040, zt + 0.080),
          (cx, cy + 0.060, zt - 0.002)]
    m.sweep(gp, bau.rechteck(-0.006, -0.004, 0.006, 0.004), mt["tasche"], normale=(1.0, 0.0, 0.0))
    for s, x in (("+x", cx + t + 0.001), ("-x", cx - t - 0.001)):
        m.rf(s, x, (cy - 0.022, cy + 0.022), (zt - 0.045, zt - 0.025), mt["gold"])


# ==============================================================================
# Hund (Rahmen "hund")
# ==============================================================================

HUND_FARBEN = dict(fell=("stoff", "#a8703f"), hell=("stoff", "#e3d0ae"), nase=("plastik", "#221b17"),
                   halsband=("stoff", "#2f5c8a"), marke=("gold", "#d4a937"))
HUND_KOERPER = [  # y, halbe Breite, z Mitte, halbe Höhe (kräftiger Mischling, Schulterhöhe 0,52 m)
    (-0.300, 0.082, 0.378, 0.086), (-0.250, 0.122, 0.362, 0.126), (-0.145, 0.130, 0.364, 0.124),
    (-0.018, 0.118, 0.378, 0.102), (0.123, 0.118, 0.388, 0.094), (0.233, 0.124, 0.390, 0.098),
    (0.300, 0.090, 0.396, 0.076)]
HUND_HALS = [V((0.0, -0.195, 0.395)), V((0.0, -0.300, 0.490)), V((0.0, -0.345, 0.528))]
HUND_HALS_R = (0.098, 0.080, 0.066)
HUND_KOPF = [  # y, halbe Breite, z Mitte, halbe Höhe
    (-0.305, 0.058, 0.545, 0.052), (-0.350, 0.076, 0.550, 0.066), (-0.403, 0.072, 0.544, 0.060),
    (-0.443, 0.050, 0.522, 0.042), (-0.490, 0.042, 0.514, 0.034), (-0.527, 0.036, 0.510, 0.029)]
HUND_HALSBAND = (0.058, 0.080)               # Bogenlänge am Hals: Anfang und Ende des Halsbands
HUND_SCHULTER = (0.080, -0.220, 0.370)
HUND_HUEFTE = (0.084, 0.230, 0.375)
HUND_PLATZ = (-0.45, -0.55, 0.0)             # wo der Hund neben dem Rentner läuft (Raum des Rentners)


def _hm():
    return {k: mf.M(*v) for k, v in HUND_FARBEN.items()}


def _ring_y(y, a, zc, b, n=8):
    return [(a * math.cos(w), y, zc + b * math.sin(w)) for w in (2 * math.pi * (k + 0.5) / n for k in range(n))]


def _hals(s):
    """Punkt, Richtung und Radius des Halses bei Bogenlänge s."""
    p, t = mf.pfad_punkt(HUND_HALS, s)
    ls = pfad_laengen(HUND_HALS)
    r = HUND_HALS_R[0]
    for i in range(len(ls) - 1):
        if ls[i] <= s <= ls[i + 1]:
            r = lerp(HUND_HALS_R[i], HUND_HALS_R[i + 1], (s - ls[i]) / (ls[i + 1] - ls[i]))
    return p, t, r


def hund_leinenpunkt():
    """Öse oben am Halsband (Raum des Hundes)."""
    s = sum(HUND_HALSBAND) / 2
    p, t, r = _hals(s)
    oben = V((0.0, -t.z, t.y)) if t.y > 0 else V((0.0, t.z, -t.y))
    if oben.z < 0:
        oben = -oben
    return p + oben.normalized() * (r + 0.010)


@modell("hund_rumpf")
def hund_rumpf(m):
    mt = _hm()
    ringe = [_ring_y(*r) for r in HUND_KOERPER]

    def mat_fn(c, j, k):
        return mt["hell"] if c[2] < 0.300 or (c[1] < -0.27 and c[2] < 0.37) else mt["fell"]
    huelle(m, ringe, mat_fn, oben=(0.0, 0.330, 0.398), unten=(0.0, -0.325, 0.376), glatt=60)
    # Rute: dick am Ansatz, waagrecht nach hinten, leicht hängend
    pfad = [(0.0, 0.285, 0.422), (0.0, 0.380, 0.448), (0.0, 0.470, 0.432), (0.0, 0.535, 0.390)]
    teile.schlauch(m, pfad, [0.036, 0.028, 0.020, 0.013], 5, mt["fell"], spitze=(None, (0.0, 0.552, 0.368)),
                   mats=[mt["fell"], mt["fell"], mt["fell"], mt["hell"]], glatt=50)
    m.gelenk("hund", (0.0, 0.0, 0.380))


@modell("hund_kopf")
def hund_kopf(m):
    mt = _hm()
    ls = pfad_laengen(HUND_HALS)
    ringe = rohr_ringe(HUND_HALS, [(s, r) for s, r in zip(ls, HUND_HALS_R)], 8)
    huelle(m, ringe, lambda c, j, k: mt["hell"] if c[2] < 0.43 and c[1] < -0.27 else mt["fell"], glatt=55)
    ringe = [_ring_y(*r) for r in HUND_KOPF]

    def mat_fn(c, j, k):
        if c[1] < -0.433 and c[2] < 0.522:
            return mt["hell"]
        return mt["fell"]
    huelle(m, ringe, mat_fn, oben=(0.0, -0.545, 0.508), unten=(0.0, -0.283, 0.550), glatt=55)
    m.kugel((0.0, -0.540, 0.520), 0.019, 6, 3, mt["nase"], rz=0.015)
    for sx in (-1, 1):
        m.kugel((sx * 0.048, -0.421, 0.562), 0.009, 4, 2, mt["nase"])
        # Schlappohren
        bau.platte3d(m, [(sx * 0.058, -0.373, 0.598), (sx * 0.070, -0.320, 0.594), (sx * 0.092, -0.325, 0.478),
                         (sx * 0.084, -0.383, 0.470)], 0.014, mt["fell"], oben=(sx, 0.0, 0.0))
    # Halsband mit Marke
    s0, s1 = HUND_HALSBAND
    p0, t0, r0 = _hals(s0)
    p1, t1, r1 = _hals(s1)
    rg = rohr_ringe(HUND_HALS, [(s0, r0 + 0.006), (s1, r1 + 0.006)], 8)
    huelle(m, rg, lambda *a: mt["halsband"], glatt=50)
    pm = (p0 + p1) / 2
    unten = V((0.0, -abs(t0.z), -abs(t0.y))).normalized()
    pt = pm + unten * ((r0 + r1) / 2 + 0.012)
    m.quader(tuple(pt - V((0.012, 0.004, 0.014))), tuple(pt + V((0.012, 0.004, 0.010))), mt["marke"])
    m.gelenk("hund", (0.0, -0.220, 0.410))


def hund_bein(m, seite, vorne):
    mt = _hm()
    # der erste Ring liegt im Körper (oberhalb des Gelenks), so bleibt die Kappe oben verdeckt
    if vorne:
        J = HUND_SCHULTER
        pfad = [V((0.060, -0.225, 0.425)), V(J), V((0.090, -0.202, 0.230)), V((0.092, -0.216, 0.085)),
                V((0.092, -0.232, 0.038))]
        radien = [0.030, 0.054, 0.040, 0.031, 0.030]
        pfote = (0.092, -0.252, 0.026)
    else:
        J = HUND_HUEFTE
        pfad = [V((0.060, 0.238, 0.430)), V(J), V((0.100, 0.176, 0.245)), V((0.098, 0.275, 0.128)),
                V((0.096, 0.262, 0.038))]
        radien = [0.034, 0.064, 0.048, 0.032, 0.030]
        pfote = (0.096, 0.248, 0.026)
    ls = pfad_laengen(pfad)
    ringe = rohr_ringe(pfad, [(s, r) for s, r in zip(ls, radien)], 6)
    with (nullcontext() if seite > 0 else m.gespiegelt()):
        huelle(m, ringe, lambda c, j, k: mt["hell"] if c[2] < 0.12 else mt["fell"], oben=True, unten=True, glatt=50)
        m.kugel(pfote, 0.040, 6, 3, mt["hell"], rz=0.026)
    m.gelenk("hund", (seite * J[0], J[1], J[2]))


modell("hund_bein_vl")(lambda m: hund_bein(m, 1, True))
modell("hund_bein_vr")(lambda m: hund_bein(m, -1, True))
modell("hund_bein_hl")(lambda m: hund_bein(m, 1, False))
modell("hund_bein_hr")(lambda m: hund_bein(m, -1, False))


def leine(m, f, ctx):
    """Hundeleine aus der Faust (Arm für +X gebaut, rechts gespiegelt) in einem Bogen bis zur Öse am Halsband
    des Hundes, Karabiner am Ende."""
    mt, W, d = ctx["mats"], ctx["W"], ctx["t"]
    k = f["hand"]
    p0 = W + d * 0.085 * k
    ziel = hund_leinenpunkt() + V((-HUND_PLATZ[0], HUND_PLATZ[1], HUND_PLATZ[2]))   # rechts → hier +X
    e = ziel + V((0.0, 0.0, 0.030))
    c = (p0 + e) / 2 - V((0.0, 0.0, 0.20))
    pts = [p0 - d * 0.025] + [p0 * ((1 - u) ** 2) + c * (2 * (1 - u) * u) + e * (u * u) for u in (0.0, 0.3, 0.6, 1.0)]
    m.rohr([tuple(p) for p in pts], 0.0065, 4, mt["leine"], deckel=(True, True), glatt=None)
    m.quader(tuple(ziel + V((-0.007, -0.007, 0.0))), tuple(ziel + V((0.007, 0.007, 0.032))), mt["clip"])


# ==============================================================================
# Figuren
# ==============================================================================

GESICHT_SPIELER = dict(haut=("plastik", "#c99a75"), lippen=("plastik", "#a5705f"), augen=("plastik", "#2a211b"),
                       augenweiss=("plastik", "#ebe5da"), haar=("stoff", "#3b2a1f"))

SPIELER2 = figur2(dict(
    fig="spieler2", typ="mann", H=1.76,
    farben=dict(GESICHT_SPIELER,
                oben=("stoff", "#2f5c63"), oben2=("stoff", "#264b51"), logo=("stoff", "#e4d9c4"),
                hose=("stoff", "#3e5677"), hose2=("stoff", "#55709a"),
                schuh=("stoff", "#ebe8e1"), sohle=("plastik", "#b9b4aa")),
    haar="kurz", haar_dicke=(0.008, 0.020, 0.012), haar_wirr=0.10,
    oben=dict(art="tshirt", dicke=0.009, band=0.012, band_h=0.025, saum=0.065, arm=0.007, aermel="kurz"),
    hose=dict(art="jeans", dicke=0.006, saum=0.03),
    schuh="sneaker",
    rumpf_extra=tshirt_extra,
))

SPIELER3 = figur2(dict(
    fig="spieler3", typ="mann", H=1.76,
    farben=dict(GESICHT_SPIELER,
                oben=("stoff", "#3d4a5c"), hemd=("stoff", "#eceae4"), rueck=("stoff", "#8a8d93"),
                knopf=("plastik", "#24221f"), gold=("gold", "#c9a24c"),
                hose=("stoff", "#bfb196"),
                schuh=("lack", "#6b4a31"), sohle=("plastik", "#3f2d21")),
    haar="kurz", haar_dicke=(0.008, 0.018, 0.011), haar_wirr=0.04,
    oben=dict(art="weste", dicke=0.013, saum=0.025, arm=0.006, aermel="gekrempelt", arm_key="hemd",
              kragen="hemd"),
    hose=dict(art="anzug", dicke=0.008),
    zonen=zonen(("huefte", 0.025, 0.008, "hose"), (None, 0.0, 0.013, "oben")),
    schuh="leder",
    rumpf_extra=weste_extra,
))

SPIELER4 = figur2(dict(
    fig="spieler4", typ="mann", H=1.76,
    farben=dict(GESICHT_SPIELER,
                oben=("stoff", "#26282d"), revers=("stoff", "#1c1e22"), hemd=("stoff", "#f0eee9"),
                krawatte=("stoff", "#5e1f2a"), knopf=("plastik", "#121212"), tuch=("stoff", "#c9a24c"),
                hose=("stoff", "#26282d"),
                schuh=("lack", "#151516"), sohle=("plastik", "#2b2522"),
                uhr=("gold", "#d4a937"), zifferblatt=("keramik", "#efeae0"),
                brille=("lack", "#151617")),
    haar="kurz", haar_dicke=(0.008, 0.018, 0.011), haar_wirr=0.0,
    oben=dict(art="sakko", dicke=0.013, saum=-0.075, arm=0.009, manschette="hemd", kragen="hemd",
              aermel="manschette"),
    hose=dict(art="anzug", dicke=0.007),
    schuh="leder",
    rumpf_extra=mf.sakko_extra, kopf_extra=sonnenbrille, arm_extra={"l": uhr},
))

KUNDE_VIP = figur2(dict(
    fig="kunde_vip", typ="frau", H=1.74, kinn=0.92, mund=(0.020, 0.0045, 0.0050), nase=0.85, braue=0.6,
    ohren=False,
    farben=dict(haut=("plastik", "#e8c0a3"), lippen=("plastik", "#9e3a3c"), augen=("plastik", "#2f2621"),
                augenweiss=("plastik", "#ebe5da"), haar=("stoff", "#2a1e1a"),
                oben=("stoff", "#c4ad8e"), pelz2=("stoff", "#e6dccb"), kleid=("stoff", "#1e1d1c"),
                gold=("gold", "#d4a937"), tasche=("lack", "#1e1d1c"),
                hose=("stoff", "#2c2725"), schuh=("lack", "#7a1f24"), sohle=("plastik", "#2a1d1b")),
    haar="lang", haar_dicke=(0.012, 0.017, 0.016),
    oben=dict(art="pelz", dicke=0.024, saum=0.0, arm=0.020, aermel="pelz", manschette="pelz2", kragen="pelz2"),
    hose=dict(art="strumpf", dicke=0.002),
    zonen=zonen((None, 0.0, 0.024, "oben")),
    rock=dict(z=0.600, weit=1.22, saum="pelz2", saum_h=0.07),
    schuh="leder",
    rumpf_extra=pelz_extra, kopf_extra=langhaar, arm_extra={"l": handtasche},
))

KUNDE_KRITIKER = figur2(dict(
    fig="kunde_kritiker", typ="mann", H=1.78, breit=0.96, kinn=1.03, braue=1.2,
    farben=dict(haut=("plastik", "#e2b897"), lippen=("plastik", "#a8735f"), augen=("plastik", "#2a211b"),
                augenweiss=("plastik", "#ebe5da"), haar=("stoff", "#8f8a84"), brille=("metall", "#2f2b28"),
                oben=("stoff", "#7b6a4e"), revers=("stoff", "#695a41"), rolli=("stoff", "#262426"),
                knopf=("plastik", "#3a2c22"), hose=("stoff", "#4a4436"),
                schuh=("lack", "#5a3d2a"), sohle=("plastik", "#2e231b"),
                block=("lack", "#7a2e33"), papier=("schild", "#ede7da"), spirale=("metall", "#9a9da0"),
                stift=("plastik", "#1f2a44")),
    haar="kurz", haar_dicke=(0.006, 0.010, 0.008), haar_wirr=0.15,
    oben=dict(art="sakko", dicke=0.013, saum=-0.075, arm=0.009, manschette="rolli", kragen="rolli",
              aermel="manschette"),
    hose=dict(art="anzug", dicke=0.007),
    zonen=zonen(("huefte", -0.075, 0.007, "hose"), ("hals", -0.032, 0.013, "oben"), (None, 0.0, 0.017, "rolli")),
    schuh="leder",
    pose_l="vorne", unterarm_l=(-0.35, -0.88, 0.32), pose_r="vorne", unterarm_r=(-0.42, -0.86, 0.28),
    rumpf_extra=kritiker_extra, kopf_extra=kritiker_kopf, arm_extra={"l": notizblock, "r": stift},
))

KUNDE_KIND = figur2(dict(
    fig="kunde_kind", typ="mann", H=1.30, breit=0.90, tief=0.95, kopf_mass=0.92, kinn=0.90, nase=0.70, braue=0.5,
    mund=(0.018, 0.0035, 0.004),
    z_huefte=0.600, z_knie=0.340, z_knoechel=0.060, z_schulter=0.968, x_schulter=0.120,
    farben=dict(haut=("plastik", "#e0b28f"), lippen=("plastik", "#b97a68"), augen=("plastik", "#3b2d22"),
                augenweiss=("plastik", "#ebe5da"), haar=("stoff", "#7a5634"),
                oben=("stoff", "#d6a23a"), hose=("stoff", "#4c6a8c"),
                ranzen=("plastik", "#b3392f"), deckel=("plastik", "#2b4c7e"), gurt=("stoff", "#2a2c30"),
                reflektor=("plastik", "#dcc23c"),
                socke=("stoff", "#ebe7df"), schuh=("stoff", "#b3392f"), sohle=("plastik", "#ebe7df")),
    haar="kurz", haar_dicke=(0.008, 0.018, 0.012), haar_wirr=0.30,
    oben=dict(art="tshirt", dicke=0.007, band=0.010, band_h=0.022, saum=0.050, arm=0.006, aermel="kurz"),
    hose=dict(art="kurz", dicke=0.010, laenge=0.74, socke=0.10),
    schuh="sneaker",
    rumpf_extra=ranzen_extra,
))

KUNDE_RENTNER = figur2(dict(
    fig="kunde_rentner", typ="mann", H=1.70, breit=1.04, tief=1.08, kinn=0.96, braue=1.1, kopf_aufsatz=0.020,
    farben=dict(haut=("plastik", "#e3b99a"), lippen=("plastik", "#a8735f"), augen=("plastik", "#3a2f27"),
                augenweiss=("plastik", "#e8e2d6"), haar=("stoff", "#c9c5bf"), muetze=("stoff", "#6d6250"),
                oben=("stoff", "#8a7558"), oben2=("stoff", "#76634a"), hemd=("stoff", "#d5dde3"),
                knopf=("plastik", "#4a3a2c"), hose=("stoff", "#6e6c66"),
                schuh=("lack", "#4b3324"), sohle=("plastik", "#2b211a"),
                leine=("stoff", "#8e2f2f"), clip=("metall", "#9a9da0")),
    haar="kurz", haar_dicke=(0.006, 0.006, 0.008),
    oben=dict(art="strickjacke", dicke=0.014, saum=0.075, arm=0.011, kragen="hemd"),
    hose=dict(art="anzug", dicke=0.009),
    zonen=zonen(("huefte", 0.075, 0.009, "hose"), ("huefte", 0.120, 0.017, "oben2"), (None, 0.0, 0.014, "oben")),
    schuh="leder",
    pose_r="leine",
    rumpf_extra=strickjacke_extra, kopf_extra=rentner_kopf, arm_extra={"r": leine},
))
