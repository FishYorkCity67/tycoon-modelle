# -*- coding: utf-8 -*-
"""
Byte Tycoon – Menschen (Prompt 2): Geometrie, ohne Blender nutzbar.

Alles in Metern, Blender-Achsen (Z oben, Figur schaut nach −Y, links = +X), Ursprung zwischen den Füßen.
Jedes Teil entsteht dort, wo es an der stehenden Figur sitzt; modelle_menschen.py legt den Ursprung danach ins
Gelenk (Arm: Schulter, Bein: Hüfte, Kopf: Halsansatz, Rumpf: Beckenmitte).

Aufbau: Körper aus Ringen (Lofts). Die Ringe liegen dort, wo das Spiel biegt: mindestens 4 im Bereich ±6 cm um
Knie und Ellbogen und 4 im Bereich ±8 cm um die Taille. Kopf aus einem Gitter (Zeilen × Spalten) mit Gesicht,
Augen (Weiß + Iris, leicht eingesetzt), Brauen, Ohren; Haare als eigene Schale mit Volumen und Strähnen-Kanten.

Netz: Ecken + Flächen (gegen den Uhrzeigersinn von außen) + ein Material-Schlüssel pro Fläche (z. B. „haut“,
„oberteil“); welche Farbe und Rolle ein Schlüssel hat, legt die Figur fest (mensch_figuren.py).
"""
import math

# ==============================================================================
# Vektoren
# ==============================================================================


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def laenge(a):
    return math.sqrt(dot(a, a))


def norm(a):
    n = laenge(a)
    return mul(a, 1.0 / n) if n > 1e-12 else (0.0, 0.0, 0.0)


def mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def lerp(a, b, t):
    return a + (b - a) * t


def klemm(t, a=0.0, b=1.0):
    return max(a, min(b, t))


def weich(t):
    t = klemm(t)
    return t * t * (3 - 2 * t)


def drehen(p, achse, w, um=(0.0, 0.0, 0.0)):
    """Punkt p um die Achse (Einheitsvektor) durch um drehen, w in Bogenmaß (rechte Hand)."""
    k = norm(achse)
    v = sub(p, um)
    c, s = math.cos(w), math.sin(w)
    r = add(add(mul(v, c), mul(cross(k, v), s)), mul(k, dot(k, v) * (1 - c)))
    return add(r, um)


def rad(g):
    return math.radians(g)


def gauss(x, m, s):
    return math.exp(-0.5 * ((x - m) / s) ** 2)


# ==============================================================================
# Netz
# ==============================================================================


class Netz:
    """Ecken, Flächen und ein Material-Schlüssel pro Fläche. glatt: Winkel (Grad), ab dem Kanten hart werden
    (None = alles flach)."""

    def __init__(self, glatt=65):
        self.pts = []
        self.faces = []
        self.mats = []
        self.glatt = glatt

    def p(self, q):
        self.pts.append((float(q[0]), float(q[1]), float(q[2])))
        return len(self.pts) - 1

    def ring(self, qs):
        return [self.p(q) for q in qs]

    def f(self, idx, mat):
        out = []
        for i in idx:
            if not out or out[-1] != i:
                out.append(i)
        if len(out) > 1 and out[0] == out[-1]:
            out.pop()
        if len(out) >= 3 and len(set(out)) == len(out):
            self.faces.append(out)
            self.mats.append(mat)

    def band(self, A, B, mat, zu=True):
        n = len(A)
        assert len(B) == n, (len(A), len(B))
        for k in range(n if zu else n - 1):
            k2 = (k + 1) % n
            self.f([A[k], A[k2], B[k2], B[k]], mat(k) if callable(mat) else mat)

    def spitze(self, A, q, mat, oben=True, zu=True):
        """Fächer vom Ring A zur Ecke q (Index). oben: q liegt in Laufrichtung hinter dem Ring."""
        n = len(A)
        for k in range(n if zu else n - 1):
            k2 = (k + 1) % n
            self.f([A[k], A[k2], q] if oben else [A[k2], A[k], q], mat)

    def f_nach(self, idx, mat, ref):
        """Fläche so herum anlegen, dass ihre Normale in Richtung ref zeigt."""
        a, b, c = (self.pts[i] for i in idx[:3])
        if dot(cross(sub(b, a), sub(c, a)), ref) < 0:
            idx = list(reversed(idx))
        self.f(idx, mat)

    def deckel(self, A, mat, oben=True):
        self.f(list(A) if oben else list(reversed(A)), mat)

    def loft(self, ringe, mats, zu=True):
        """Ringe (gleich viele Punkte) verbinden. Laufen die Ringe in Richtung w und liegen ihre Punkte gegen den
        Uhrzeigersinn von w aus gesehen, zeigen die Flächen nach außen. mats: Schlüssel, Liste pro Band oder
        fn(j, k, mitte)."""
        idx = [self.ring(r) for r in ringe]
        for j in range(len(idx) - 1):
            A, B = idx[j], idx[j + 1]
            if callable(mats):
                n = len(A)
                for k in range(n if zu else n - 1):
                    k2 = (k + 1) % n
                    q = [A[k], A[k2], B[k2], B[k]]
                    mitte = mul(add(add(self.pts[q[0]], self.pts[q[1]]), add(self.pts[q[2]], self.pts[q[3]])), 0.25)
                    self.f(q, mats(j, k, mitte))
            else:
                self.band(A, B, mats[j] if isinstance(mats, (list, tuple)) else mats, zu)
        return idx

    def tris(self):
        return sum(len(f) - 2 for f in self.faces)

    def gespiegelt(self):
        """An der YZ-Ebene gespiegelt (X → −X), Flächen umgedreht."""
        n = Netz(self.glatt)
        n.pts = [(-x, y, z) for x, y, z in self.pts]
        n.faces = [list(reversed(f)) for f in self.faces]
        n.mats = list(self.mats)
        return n

    def abgebildet(self, fn):
        n = Netz(self.glatt)
        n.pts = [tuple(fn(p)) for p in self.pts]
        n.faces = [list(f) for f in self.faces]
        n.mats = list(self.mats)
        return n

    def dazu(self, other):
        off = len(self.pts)
        self.pts += other.pts
        self.faces += [[i + off for i in f] for f in other.faces]
        self.mats += other.mats
        return self

    def box(self):
        xs = [p[0] for p in self.pts]
        ys = [p[1] for p in self.pts]
        zs = [p[2] for p in self.pts]
        return (min(xs), min(ys), min(zs), max(xs), max(ys), max(zs))

    def volumen(self):
        """Vorzeichenbehaftetes Volumen (nur für geschlossene Hüllen sinnvoll: > 0 = nach außen)."""
        v = 0.0
        for f in self.faces:
            a = self.pts[f[0]]
            for i in range(1, len(f) - 1):
                v += dot(a, cross(self.pts[f[i]], self.pts[f[i + 1]])) / 6.0
        return v


def tris_summe(netze):
    return sum(n.tris() for n in netze)


# ==============================================================================
# Querschnitte
# ==============================================================================


def se_xy(phi, a_aus, a_in, f, b, p):
    """Superellipse: phi ab vorne (−y) zur Außenseite (+x); a_aus/a_in halbe Breite außen/innen, f/b Tiefe
    vorne/hinten, p = 2 Ellipse, größer = eckiger."""
    s, c = math.sin(phi), math.cos(phi)
    e = 2.0 / p
    x = (a_aus if s >= 0 else a_in) * math.copysign(abs(s) ** e, s)
    y = -(f if c >= 0 else b) * math.copysign(abs(c) ** e, c)
    return x, y


def ring_rahmen(c, u, v, n, a_aus, a_in, f, b, p=2.0, versatz=0.0, mod=None):
    """Ring um c in der Ebene (u, v): u = Außenseite, v = hinten (vorne = −v). Punkte gegen den Uhrzeigersinn
    von u × v aus. mod(phi, x, y) → (x, y) verändert einzelne Punkte (Falten, Kniescheibe …)."""
    pts = []
    for k in range(n):
        phi = 2 * math.pi * (k + versatz) / n
        x, y = se_xy(phi, a_aus, a_in, f, b, p)
        if mod is not None:
            x, y = mod(phi, x, y)
        pts.append(add(c, add(mul(u, x), mul(v, y))))
    return pts


def tab(tabelle, t):
    """Lineare Interpolation in [(t, w1, w2, …)] (nach t sortiert), Ränder konstant."""
    if t <= tabelle[0][0]:
        return tuple(tabelle[0][1:])
    for r0, r1 in zip(tabelle, tabelle[1:]):
        if t <= r1[0]:
            s = (t - r0[0]) / (r1[0] - r0[0]) if r1[0] > r0[0] else 0.0
            return tuple(lerp(a, b, s) for a, b in zip(r0[1:], r1[1:]))
    return tuple(tabelle[-1][1:])


# ==============================================================================
# Körpermaße
# ==============================================================================

REF = {"m": 1.735, "w": 1.63, "k": 1.23}       # Körpergröße ohne Schuhe, für die die Tabellen gelten
ABSPREIZ = rad(5.0)                             # Arme hängen 5° vom Körper weg


class Koerper:
    """Proportionen und Gelenke einer stehenden Figur. groesse: mit Schuhen bis zum Scheitel (ohne Haare)."""

    def __init__(self, groesse, art="m", breite=1.0, bauch=0.0, gebeugt=0.0, sohle=0.025, arm=1.0, bein=1.0,
                 kopf=1.0, hals=1.0, brust=1.0, huefte=1.0):
        self.art = art
        self.kind = art == "k"
        self.sohle = sohle
        S = groesse - sohle
        self.S = S
        self.sc = S / REF[art]
        self.breite = breite
        self.bauch = bauch
        self.gebeugt = gebeugt
        self.arm_f = arm
        self.bein_f = bein
        self.hals_f = hals
        self.brust = brust
        self.huefte_f = huefte
        self.hk = S / (5.6 if self.kind else 7.5) * kopf          # Kopfhöhe Kinn–Scheitel
        F = {"m": dict(schritt=0.470, huefte=0.522, taille=0.605, brust=0.720, schulter=0.800, hals=0.835,
                       ell=0.630, hg=0.485, knie=0.285, fuss=0.046),
             "w": dict(schritt=0.468, huefte=0.524, taille=0.618, brust=0.715, schulter=0.798, hals=0.834,
                       ell=0.630, hg=0.486, knie=0.285, fuss=0.046),
             "k": dict(schritt=0.440, huefte=0.492, taille=0.575, brust=0.680, schulter=0.763, hals=0.800,
                       ell=0.588, hg=0.452, knie=0.268, fuss=0.048)}[art]
        z = {k: sohle + v * S for k, v in F.items()}
        z["kinn"] = sohle + S - self.hk
        z["scheitel"] = sohle + S
        self.z = z
        sc = self.sc
        xh = {"m": 0.087, "w": 0.090, "k": 0.060}[art] * sc * huefte ** 0.6
        xs = {"m": 0.178, "w": 0.159, "k": 0.124}[art] * sc * breite
        self.x_huefte = xh
        self.huefte = (xh, 0.0, z["huefte"])
        self.fuss = (xh + 0.012 * sc, 0.0, z["fuss"])
        t = (z["huefte"] - z["knie"]) / (z["huefte"] - z["fuss"])
        self.knie = mix(self.huefte, self.fuss, t)
        self.becken = (0.0, 0.0, z["huefte"])
        self.taille = (0.0, 0.02 * sc, z["taille"])
        # Schulter, Hals: mit Haltung (gebeugt) verschoben
        self.schulter = self.haltung((xs, 0.004 * sc, z["schulter"]))
        self.hals = self.haltung((0.0, 0.016 * sc, z["hals"]))
        d = self.arm_richtung(1)
        Lo = (z["schulter"] - z["ell"]) / math.cos(ABSPREIZ)
        Lu = (z["ell"] - z["hg"]) / math.cos(ABSPREIZ)
        self.Lo, self.Lu = Lo, Lu
        self.ellbogen = add(self.schulter, mul(d, Lo))
        self.handgelenk = add(self.ellbogen, mul(d, Lu))
        self.hand_l = 0.108 * S / (0.95 if self.kind else 1.0)    # Handlänge
        # Kopf: Mitte der Ohren über dem Halsansatz, etwas weiter vorne
        self.kopf_y = self.hals[1] - 0.018 * sc
        self.kopf_dz = self.hals[2] - z["hals"]                   # Haltung: Kopf sinkt mit dem Hals
        self.augen_z = z["kinn"] + self.kopf_dz + 0.50 * self.hk

    # --- Haltung ------------------------------------------------------------------------------

    def haltung_winkel(self, zz):
        if self.gebeugt <= 0 or zz <= self.z["taille"]:
            return 0.0
        t = (zz - self.z["taille"]) / (self.z["hals"] - self.z["taille"])
        return self.gebeugt * (rad(5.0) * t + rad(13.0) * t * t)

    def haltung(self, p):
        """Oberkörper nach vorn gebeugt (Rundrücken): Punkte über der Taille um X drehen."""
        w = self.haltung_winkel(p[2])
        if w == 0.0:
            return p
        return drehen(p, (1.0, 0.0, 0.0), w, (0.0, self.taille[1], self.z["taille"]))

    # --- Arme ---------------------------------------------------------------------------------

    def arm_richtung(self, seite=1):
        return (seite * math.sin(ABSPREIZ), 0.0, -math.cos(ABSPREIZ))

    def arm_rahmen(self):
        """Linker Arm: d nach unten (Hand), u nach außen, v nach hinten. u × v = −d."""
        d = self.arm_richtung(1)
        u = (math.cos(ABSPREIZ), 0.0, math.sin(ABSPREIZ))
        return d, u, (0.0, 1.0, 0.0)

    def griffpunkt(self):
        """Linke Hand: Mitte der Faust (dort sitzt ein gehaltener Gegenstand)."""
        d, u, v = self.arm_rahmen()
        return add(add(self.handgelenk, mul(d, 0.074 * self.hand_l / 0.187)), mul(u, -0.012 * self.sc))


# ==============================================================================
# Rumpf
# ==============================================================================

# (Bezug, dz, a, vorne, hinten, p, cy) – a = halbe Breite, Maße für die Bezugsgröße
RUMPF = {
    "m": [("schritt", 0.000, 0.150, 0.074, 0.090, 2.4, 0.010),
          ("huefte", -0.045, 0.166, 0.090, 0.112, 2.5, 0.012),
          ("huefte", 0.000, 0.164, 0.096, 0.104, 2.6, 0.006),
          ("huefte", 0.060, 0.154, 0.099, 0.092, 2.6, 0.002),
          ("taille", 0.000, 0.145, 0.098, 0.086, 2.5, 0.000),
          ("brust", -0.060, 0.149, 0.104, 0.092, 2.4, 0.000),
          ("brust", 0.000, 0.155, 0.112, 0.100, 2.4, 0.000),
          ("schulter", -0.045, 0.158, 0.106, 0.104, 2.6, 0.004),
          ("schulter", 0.038, 0.163, 0.082, 0.088, 3.2, 0.010),
          ("hals", 0.012, 0.108, 0.064, 0.070, 2.6, 0.014),
          ("hals", 0.020, 0.060, 0.054, 0.056, 2.0, 0.016)],
    "w": [("schritt", 0.000, 0.152, 0.070, 0.094, 2.4, 0.012),
          ("huefte", -0.040, 0.176, 0.084, 0.118, 2.5, 0.014),
          ("huefte", 0.000, 0.172, 0.090, 0.106, 2.6, 0.008),
          ("huefte", 0.060, 0.150, 0.090, 0.090, 2.6, 0.002),
          ("taille", 0.000, 0.124, 0.085, 0.077, 2.4, 0.000),
          ("brust", -0.055, 0.128, 0.092, 0.080, 2.3, 0.000),
          ("brust", 0.000, 0.135, 0.100, 0.086, 2.3, 0.000),
          ("schulter", -0.040, 0.139, 0.092, 0.094, 2.5, 0.004),
          ("schulter", 0.034, 0.146, 0.074, 0.080, 3.1, 0.010),
          ("hals", 0.011, 0.096, 0.058, 0.062, 2.6, 0.012),
          ("hals", 0.018, 0.052, 0.048, 0.050, 2.0, 0.014)],
    "k": [("schritt", 0.000, 0.110, 0.058, 0.066, 2.4, 0.006),
          ("huefte", -0.030, 0.122, 0.068, 0.080, 2.5, 0.008),
          ("huefte", 0.000, 0.120, 0.073, 0.075, 2.5, 0.004),
          ("huefte", 0.045, 0.115, 0.077, 0.068, 2.5, 0.000),
          ("taille", 0.000, 0.112, 0.079, 0.065, 2.3, 0.000),
          ("brust", -0.040, 0.112, 0.078, 0.068, 2.3, 0.000),
          ("brust", 0.000, 0.115, 0.078, 0.072, 2.3, 0.000),
          ("schulter", -0.032, 0.117, 0.072, 0.073, 2.5, 0.003),
          ("schulter", 0.028, 0.121, 0.060, 0.064, 3.0, 0.008),
          ("hals", 0.010, 0.078, 0.048, 0.050, 2.5, 0.010),
          ("hals", 0.016, 0.044, 0.042, 0.044, 2.0, 0.012)],
}

RUMPF_SEG = 20


class RumpfRing:
    def __init__(self, z, zugabe=0.0, mat="oberteil", art="", form=None):
        self.z = z               # Höhe (Mitte); Ringe oben am Hals sind geneigt
        self.zugabe = zugabe     # Kleidung trägt so viel auf
        self.mat = mat           # Material des Bands über diesem Ring
        self.art = art
        self.form = form         # fn(phi, x, y, z) → (x, y, z) für Sonderformen (Kragen, Bauch, Falten)


def rumpf_tabelle(K):
    sc = K.sc
    out = []
    for bezug, dz, a, f, b, p, cy in RUMPF[K.art]:
        zz = K.z[bezug] + dz * sc
        ww = K.breite if bezug in ("schulter", "brust", "hals") else (K.breite ** 0.5)
        if bezug in ("huefte", "schritt"):
            ww *= K.huefte_f
        out.append((zz, a * sc * ww, f * sc, b * sc, p, cy * sc))
    return out


def rumpf_quer(K, zz):
    """(a, vorne, hinten, p, cy) bei Höhe zz (vor der Haltung), mit Bauch und Brust."""
    a, f, b, p, cy = tab(rumpf_tabelle(K), zz)
    if K.bauch:
        t = gauss(zz, K.z["taille"] - 0.02 * K.sc, 0.11 * K.sc)
        f += K.bauch * 0.05 * K.sc * t
        a += K.bauch * 0.018 * K.sc * t
    return a, f, b, p, cy


def brust_form(K, zz, phi, x, y):
    """Frauen: Brust als zwei Wölbungen (nur vorne)."""
    if K.art != "w" or y >= 0:
        return y
    zb = K.z["brust"]
    h = gauss(zz, zb + 0.008 * K.sc, 0.042 * K.sc)
    if h < 0.02:
        return y
    xb = 0.062 * K.sc
    w = gauss(abs(x), xb, 0.034 * K.sc)
    return y - K.brust * 0.026 * K.sc * h * w * min(1.0, -y / (0.05 * K.sc))


def rumpf_ringe(K, extra_hoehen, zugabe_fn, mat_fn, seg=RUMPF_SEG, form_fn=None):
    """Ringe des Rumpfs von unten (Schritt) bis zum Hals.
    extra_hoehen: [(z, art)] – zusätzliche Ringe (Saum, Gürtel …); zugabe_fn(z, art) → Zugabe;
    mat_fn(z, art) → Material des Bands darüber; form_fn(z, art, phi, x, y) → (x, y, dz).
    Gibt [(Punkte, mat, z, art)] zurück."""
    sc = K.sc
    zt = K.z["taille"]
    basis = [(K.z["schritt"], "boden"), (K.z["huefte"] - 0.045 * sc, ""), (K.z["huefte"], ""),
             (K.z["huefte"] + 0.060 * sc, ""),
             (zt - 0.070 * sc, "taille"), (zt - 0.024 * sc, "taille"), (zt + 0.024 * sc, "taille"),
             (zt + 0.070 * sc, "taille"),
             (K.z["brust"] - 0.060 * sc, ""), (K.z["brust"], ""), (K.z["schulter"] - 0.045 * sc, ""),
             (K.z["schulter"] + 0.036 * sc, "schulter"), (K.z["hals"] + 0.010 * sc, "trapez"),
             (K.z["hals"] + 0.018 * sc, "hals")]
    hoehen = list(basis)
    for zz, art in extra_hoehen:
        hoehen = [(h, a) for h, a in hoehen if a in ("taille", "boden", "hals", "schulter", "trapez")
                  or abs(h - zz) > 0.014 * sc]
        hoehen.append((zz, art))
    hoehen.sort(key=lambda x: x[0])
    # Ringe auf (fast) gleicher Höhe zusammenlegen – sonst entstehen Bänder ohne Fläche
    schutz = ("taille", "boden", "hals", "schulter", "trapez")
    rein = []
    for zz, art in hoehen:
        if rein and abs(zz - rein[-1][0]) < 0.003 * sc:
            if rein[-1][1] not in schutz:
                rein[-1] = (rein[-1][0], art if art else rein[-1][1])
            continue
        rein.append((zz, art))
    hoehen = rein
    ringe = []
    for zz, art in hoehen:
        a, f, b, p, cy = rumpf_quer(K, zz)
        zg = zugabe_fn(zz, art)
        pts = []
        for k in range(seg):
            phi = 2 * math.pi * k / seg
            x, y = se_xy(phi, a + zg, a + zg, f + zg, b + zg, p)
            y = brust_form(K, zz, phi, x, y) if zg < 0.03 * sc else y
            dz = 0.0
            if art == "boden":
                # Beinausschnitt: an den Seiten höher (wie eine Unterhose)
                dz = 0.55 * (K.z["huefte"] - 0.05 * sc - zz) * (abs(x) / (a + zg)) ** 2
            elif art in ("trapez", "hals"):
                # Halsring hinten höher als vorne (Halsansatz ist geneigt)
                dz = 0.30 * y + (0.0 if art == "hals" else -0.10 * abs(x))
            elif art == "schulter":
                dz = 0.010 * sc * (abs(x) / (a + zg)) ** 2
            if form_fn is not None:
                x, y, ddz = form_fn(zz, art, phi, x, y)
                dz += ddz
            q = (x, y + cy, zz + dz)
            pts.append(K.haltung(q))
        ringe.append((pts, mat_fn(zz, art), zz, art))
    return ringe


# ==============================================================================
# Beine
# ==============================================================================

# (Bezug, dt, a_aus, a_in, vorne, hinten, cx, cy) – dt nach unten positiv; Haut, Bezugsgröße
BEIN = {
    "m": [("huefte", -0.045, 0.056, 0.048, 0.056, 0.056, 0.010, 0.000),
          ("huefte", 0.000, 0.082, 0.066, 0.078, 0.082, 0.012, 0.004),
          ("schritt", 0.000, 0.081, 0.068, 0.078, 0.080, 0.010, 0.004),
          ("schritt", 0.140, 0.070, 0.060, 0.066, 0.066, 0.005, 0.000),
          ("knie", -0.130, 0.060, 0.053, 0.058, 0.056, 0.002, 0.000),
          ("knie", -0.055, 0.052, 0.048, 0.054, 0.050, 0.000, 0.000),
          ("knie", -0.018, 0.050, 0.047, 0.056, 0.046, 0.000, 0.000),
          ("knie", 0.018, 0.049, 0.046, 0.052, 0.048, 0.000, 0.000),
          ("knie", 0.055, 0.050, 0.046, 0.047, 0.056, 0.000, 0.004),
          ("knie", 0.130, 0.050, 0.046, 0.044, 0.062, 0.000, 0.006),
          ("fuss", -0.180, 0.037, 0.035, 0.037, 0.044, 0.000, 0.004),
          ("fuss", -0.050, 0.029, 0.029, 0.031, 0.033, 0.000, 0.004),
          ("fuss", 0.000, 0.031, 0.033, 0.035, 0.034, 0.000, 0.004)],
    "w": [("huefte", -0.042, 0.054, 0.046, 0.054, 0.054, 0.012, 0.000),
          ("huefte", 0.000, 0.082, 0.066, 0.074, 0.082, 0.014, 0.006),
          ("schritt", 0.000, 0.080, 0.066, 0.074, 0.080, 0.010, 0.006),
          ("schritt", 0.130, 0.066, 0.058, 0.062, 0.064, 0.004, 0.002),
          ("knie", -0.120, 0.056, 0.051, 0.054, 0.054, 0.001, 0.000),
          ("knie", -0.055, 0.048, 0.046, 0.050, 0.048, 0.000, 0.000),
          ("knie", -0.018, 0.046, 0.044, 0.052, 0.044, 0.000, 0.000),
          ("knie", 0.018, 0.045, 0.043, 0.048, 0.046, 0.000, 0.000),
          ("knie", 0.055, 0.046, 0.043, 0.044, 0.053, 0.000, 0.004),
          ("knie", 0.125, 0.046, 0.043, 0.041, 0.057, 0.000, 0.006),
          ("fuss", -0.170, 0.034, 0.032, 0.034, 0.040, 0.000, 0.004),
          ("fuss", -0.050, 0.026, 0.026, 0.028, 0.030, 0.000, 0.004),
          ("fuss", 0.000, 0.028, 0.030, 0.032, 0.031, 0.000, 0.004)],
    "k": [("huefte", -0.032, 0.040, 0.034, 0.040, 0.040, 0.006, 0.000),
          ("huefte", 0.000, 0.058, 0.048, 0.056, 0.058, 0.008, 0.002),
          ("schritt", 0.000, 0.057, 0.048, 0.055, 0.057, 0.006, 0.002),
          ("schritt", 0.090, 0.050, 0.043, 0.048, 0.048, 0.003, 0.000),
          ("knie", -0.090, 0.044, 0.040, 0.043, 0.042, 0.001, 0.000),
          ("knie", -0.045, 0.039, 0.037, 0.040, 0.038, 0.000, 0.000),
          ("knie", -0.015, 0.038, 0.036, 0.042, 0.036, 0.000, 0.000),
          ("knie", 0.015, 0.037, 0.035, 0.039, 0.037, 0.000, 0.000),
          ("knie", 0.045, 0.038, 0.035, 0.036, 0.042, 0.000, 0.003),
          ("knie", 0.095, 0.038, 0.035, 0.034, 0.046, 0.000, 0.004),
          ("fuss", -0.130, 0.028, 0.027, 0.028, 0.032, 0.000, 0.003),
          ("fuss", -0.040, 0.022, 0.022, 0.024, 0.025, 0.000, 0.003),
          ("fuss", 0.000, 0.024, 0.025, 0.027, 0.026, 0.000, 0.003)],
}

BEIN_SEG = 8


def bein_t(K, bezug, dt):
    """Abstand unter dem Hüftgelenk (entlang der Beinachse, ~ senkrecht)."""
    sc = K.sc
    z0 = K.z["huefte"]
    zz = {"huefte": z0, "schritt": K.z["schritt"], "knie": K.z["knie"], "fuss": K.z["fuss"]}[bezug]
    return z0 - zz + dt * sc


def bein_tabelle(K):
    sc = K.sc * K.bein_f
    return [(bein_t(K, bez, dt), ao * sc, ai * sc, f * sc, b * sc, cx * K.sc, cy * K.sc)
            for bez, dt, ao, ai, f, b, cx, cy in BEIN[K.art]]


def bein_achse(K, t):
    """Punkt auf der Beinachse (linkes Bein) t Meter unter dem Hüftgelenk."""
    L = K.z["huefte"] - K.z["fuss"]
    return mix(K.huefte, K.fuss, t / L)


def bein_ring(K, t, zug_aus=0.0, zug_in=None, zug_v=None, zug_h=None, mod=None, seg=BEIN_SEG, p=2.2,
              min_r=0.0, versatz=0.0):
    """Ring um das linke Bein bei t (Haut + Zugabe; min_r: Hosenbein fällt gerade)."""
    ao, ai, f, b, cx, cy = tab(bein_tabelle(K), t)
    zi = zug_aus if zug_in is None else zug_in
    zv = zug_aus if zug_v is None else zug_v
    zh = zug_aus if zug_h is None else zug_h
    ao, ai, f, b = max(ao + zug_aus, min_r), max(ai + zi, min_r * 0.92), max(f + zv, min_r), max(b + zh, min_r)
    c = add(bein_achse(K, t), (cx, cy, 0.0))
    return ring_rahmen(c, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), seg, ao, ai, f, b, p, versatz, mod)


# ==============================================================================
# Arme
# ==============================================================================

# (Bezug, dt, a_aus, a_in, vorne, hinten) – dt entlang der Armachse nach unten; Haut
ARM = {
    "m": [("schulter", -0.030, 0.034, 0.030, 0.036, 0.036),
          ("schulter", 0.000, 0.050, 0.044, 0.050, 0.050),
          ("schulter", 0.050, 0.051, 0.043, 0.047, 0.049),
          ("schulter", 0.140, 0.043, 0.039, 0.045, 0.043),
          ("ell", -0.055, 0.039, 0.037, 0.040, 0.039),
          ("ell", -0.018, 0.038, 0.036, 0.039, 0.041),
          ("ell", 0.018, 0.039, 0.037, 0.041, 0.039),
          ("ell", 0.055, 0.040, 0.037, 0.042, 0.037),
          ("ell", 0.120, 0.035, 0.032, 0.039, 0.034),
          ("hg", -0.060, 0.027, 0.025, 0.031, 0.028),
          ("hg", 0.000, 0.021, 0.019, 0.027, 0.024)],
    "w": [("schulter", -0.028, 0.030, 0.027, 0.032, 0.032),
          ("schulter", 0.000, 0.043, 0.038, 0.043, 0.043),
          ("schulter", 0.050, 0.043, 0.037, 0.040, 0.042),
          ("schulter", 0.130, 0.037, 0.034, 0.038, 0.037),
          ("ell", -0.055, 0.033, 0.032, 0.034, 0.033),
          ("ell", -0.018, 0.032, 0.031, 0.033, 0.034),
          ("ell", 0.018, 0.033, 0.031, 0.035, 0.033),
          ("ell", 0.055, 0.034, 0.031, 0.036, 0.031),
          ("ell", 0.115, 0.030, 0.027, 0.033, 0.029),
          ("hg", -0.055, 0.023, 0.021, 0.027, 0.024),
          ("hg", 0.000, 0.018, 0.016, 0.023, 0.020)],
    "k": [("schulter", -0.022, 0.024, 0.021, 0.025, 0.025),
          ("schulter", 0.000, 0.033, 0.029, 0.033, 0.033),
          ("schulter", 0.040, 0.033, 0.029, 0.031, 0.032),
          ("schulter", 0.100, 0.029, 0.027, 0.030, 0.029),
          ("ell", -0.045, 0.027, 0.026, 0.028, 0.027),
          ("ell", -0.015, 0.026, 0.025, 0.027, 0.028),
          ("ell", 0.015, 0.027, 0.025, 0.028, 0.027),
          ("ell", 0.045, 0.027, 0.025, 0.029, 0.026),
          ("ell", 0.090, 0.024, 0.022, 0.027, 0.024),
          ("hg", -0.045, 0.019, 0.018, 0.022, 0.020),
          ("hg", 0.000, 0.015, 0.014, 0.019, 0.017)],
}

ARM_SEG = 8


def arm_t(K, bezug, dt):
    return {"schulter": 0.0, "ell": K.Lo, "hg": K.Lo + K.Lu}[bezug] + dt * K.sc


def arm_tabelle(K):
    s = K.sc * K.arm_f
    return [(arm_t(K, bez, dt), ao * s, ai * s, f * s, b * s) for bez, dt, ao, ai, f, b in ARM[K.art]]


def arm_ring(K, t, zug=0.0, zug_in=None, mod=None, seg=ARM_SEG, p=2.2, min_r=0.0, versatz=0.0, zug_v=None):
    """Ring um den linken Arm bei t (entlang der Armachse ab dem Schultergelenk)."""
    d, u, v = K.arm_rahmen()
    ao, ai, f, b = tab(arm_tabelle(K), t)
    zi = zug if zug_in is None else zug_in
    zv = zug if zug_v is None else zug_v
    ao, ai, f, b = max(ao + zug, min_r), max(ai + zi, min_r), max(f + zv, min_r), max(b + zug, min_r)
    c = add(K.schulter, mul(d, t))
    return ring_rahmen(c, u, v, seg, ao, ai, f, b, p, versatz, mod)


def arm_achse(K, t):
    d, _, _ = K.arm_rahmen()
    return add(K.schulter, mul(d, t))


# ==============================================================================
# Hand
# ==============================================================================


def finger(n, basis, e, u, v, laenge, breite, dicke, kruemmung, mat="haut", seg=4, glieder=3):
    """Finger von basis in Richtung e (nach unten), u = Handrücken-Seite (außen), v = hinten.
    kruemmung: Grad pro Glied zur Handfläche (−u). Ringe von der Spitze zur Basis (Laufrichtung −e)."""
    # Glieder: Basis → Mittelgelenk → Spitze
    pts = [basis]
    richt = e
    achse = cross(u, e)          # Drehachse: krümmt e zur Handfläche (−u)
    lens = (0.55, 0.45)
    for i, anteil in enumerate(lens):
        richt = norm(drehen(richt, achse, rad(kruemmung * (1.0 if i == 0 else 1.4))))
        pts.append(add(pts[-1], mul(richt, laenge * anteil)))
    ringe = []
    rs = ((1.0, 1.0), (0.92, 0.9), (0.78, 0.72))
    for i in ((2, 1, 0) if glieder == 3 else (2, 0)):
        c = pts[i]
        # Richtung an dieser Stelle
        if i == 0:
            ee = norm(sub(pts[1], pts[0]))
        elif i == 2:
            ee = norm(sub(pts[2], pts[1]))
        else:
            ee = norm(sub(pts[2], pts[0]))
        uu = norm(sub(u, mul(ee, dot(u, ee))))
        vv = cross(ee, uu)       # so, dass uu × vv = −ee
        vv = mul(vv, -1.0) if dot(cross(uu, vv), ee) > 0 else vv
        fb, fd = rs[i]
        ringe.append(ring_rahmen(c, uu, vv, seg, dicke * fd, dicke * fd, breite * fb, breite * fb, 2.0,
                                 versatz=0.5))
    idx = n.loft(ringe, mat)
    if seg == 4:
        n.deckel(idx[0], mat, oben=False)        # Fingerkuppe (2 Dreiecke)
    else:
        spitze = add(pts[2], mul(norm(sub(pts[2], pts[1])), dicke * 0.6))
        q = n.p(spitze)
        n.spitze(idx[0], q, mat, oben=False)
    return pts[2]


def hand(K, seite_netz=None, faust=False, mat="haut", seg=6, finger_seg=4):
    """Linke Hand, Handfläche zum Körper (−u), Daumen vorne. Gibt ein Netz zurück."""
    n = seite_netz or Netz(glatt=70)
    d, u, v = K.arm_rahmen()
    s = K.hand_l / 0.187
    W = K.handgelenk
    if K.art == "w":
        s *= 0.97

    def ring_h(t, a_aus, a_in, f, b, versatz=0.0, dv=0.0, du=0.0, p=2.2):
        c = add(add(add(W, mul(d, t * s)), mul(v, dv * s)), mul(u, du * s))
        return ring_rahmen(c, u, v, seg, a_aus * s, a_in * s, f * s, b * s, p, versatz)

    if not faust:
        ringe = [ring_h(0.096, 0.012, 0.012, 0.041, 0.039, dv=0.001),
                 ring_h(0.045, 0.016, 0.017, 0.042, 0.040, dv=0.0),
                 ring_h(-0.002, 0.017, 0.016, 0.027, 0.024),
                 ring_h(-0.030, 0.019, 0.018, 0.027, 0.025)]
        idx = n.loft(ringe, mat)
        n.deckel(idx[0], mat, oben=False)
        # Finger: Zeigefinger vorne (−v) … kleiner Finger hinten
        fdef = ((-0.029, 0.0955, 0.072, 0.0092), (-0.0095, 0.099, 0.080, 0.0096),
                (0.0095, 0.097, 0.075, 0.0090), (0.0275, 0.091, 0.060, 0.0080))
        for dv, t0, L, br in fdef:
            basis = add(add(W, mul(d, (t0 - 0.010) * s)), mul(v, dv * s))
            finger(n, basis, d, u, v, L * s, br * s, 0.0085 * s, 9.0, mat, seg=finger_seg, glieder=2)
        # Daumen: aus dem Daumenballen nach vorn unten
        db = add(add(add(W, mul(d, 0.030 * s)), mul(v, -0.026 * s)), mul(u, -0.006 * s))
        de = norm(add(add(mul(d, 0.78), mul(v, -0.55)), mul(u, -0.28)))
        finger(n, db, de, u, v, 0.066 * s, 0.0105 * s, 0.0095 * s, 8.0, mat, seg=finger_seg)
    else:
        # Faust um einen Griff entlang Y (Spalte im Inneren); Fingerknöchel vorne unten
        ringe = [ring_h(0.112, 0.020, 0.020, 0.040, 0.038, du=-0.012, p=3.0),
                 ring_h(0.085, 0.026, 0.026, 0.044, 0.041, du=-0.010, p=3.0),
                 ring_h(0.045, 0.020, 0.022, 0.043, 0.040, du=-0.004),
                 ring_h(0.000, 0.017, 0.016, 0.027, 0.024),
                 ring_h(-0.030, 0.019, 0.018, 0.027, 0.025)]
        idx = n.loft(ringe, mat)
        n.deckel(idx[0], mat, oben=False)
        db = add(add(add(W, mul(d, 0.040 * s)), mul(v, -0.032 * s)), mul(u, -0.014 * s))
        de = norm(add(add(mul(d, 0.55), mul(v, -0.35)), mul(u, -0.70)))
        finger(n, db, de, u, v, 0.058 * s, 0.0105 * s, 0.0095 * s, 12.0, mat, seg=finger_seg)
    return n


# Feine Hand für die Ich-Arme (Punkt 6): Finger mit drei Gliedern, als Faust einzeln um den Griff gelegt.
GRIFF_R = 0.015                     # Griff: 3 cm dick, entlang Y (v) durch den Griffpunkt
FINGER_GLIEDER = (0.45, 0.30, 0.25)     # Grund-, Mittel-, Endglied (Anteil der Fingerlänge)
# Zeigefinger vorne (−v) … kleiner Finger hinten: (v-Versatz, Ansatz t, Länge, Breite) in Handmaß
FINGER_DEF = ((-0.029, 0.0955, 0.072, 0.0092), (-0.0095, 0.099, 0.080, 0.0096),
              (0.0095, 0.097, 0.075, 0.0090), (0.0275, 0.091, 0.060, 0.0080))
FINGER_RINGE = ((1.0, 1.0), (1.03, 1.05), (0.96, 0.96), (0.9, 0.88), (0.8, 0.74))   # Basis, Knöchel … Spitze


def finger_punkte(n, pts, ruecken, breite, dicke, mat="haut", seg=6, rs=FINGER_RINGE):
    """Finger als Schlauch durch pts (Basis … Spitze); ruecken[i] = Richtung des Fingerrückens an Punkt i.
    Ringe laufen von der Spitze zur Basis, die Kuppe ist ein Fächer."""
    k = len(pts)
    ringe = []
    for i in reversed(range(k)):
        if i == 0:
            ee = norm(sub(pts[1], pts[0]))
        elif i == k - 1:
            ee = norm(sub(pts[-1], pts[-2]))
        else:
            ee = norm(add(norm(sub(pts[i], pts[i - 1])), norm(sub(pts[i + 1], pts[i]))))
        r = ruecken[i]
        uu = norm(sub(r, mul(ee, dot(r, ee))))
        vv = cross(ee, uu)
        if dot(cross(uu, vv), ee) > 0:
            vv = mul(vv, -1.0)
        fb, fd = rs[i]
        ringe.append(ring_rahmen(pts[i], uu, vv, seg, dicke * fd, dicke * fd, breite * fb, breite * fb, 2.0,
                                 versatz=0.5))
    idx = n.loft(ringe, mat)
    ee = norm(sub(pts[-1], pts[-2]))
    n.spitze(idx[0], n.p(add(pts[-1], mul(ee, dicke * rs[-1][1] * 0.9))), mat, oben=False)
    return idx


def finger_kette(n, basis, e0, u0, laengen, winkel, breite, dicke, mat="haut", seg=6, einbettung=0.012):
    """Finger ab dem Knöchel basis in Richtung e0, Rücken u0. winkel: Krümmung jedes Glieds zur Handfläche
    (−u0), aufsummiert ab e0 in Grad. Der Schlauch beginnt einbettung tiefer in der Mittelhand."""
    achse = norm(cross(u0, e0))
    u0 = norm(sub(u0, mul(e0, dot(u0, e0))))

    def rot(vek, w):
        return norm(drehen(vek, achse, rad(w)))

    pts = [sub(basis, mul(e0, einbettung)), basis]
    p = basis
    for L, w in zip(laengen, winkel):
        p = add(p, mul(rot(e0, w), L))
        pts.append(p)
    w = (0.0,) + tuple(winkel)
    ruecken = [u0, rot(u0, w[1] / 2)] + [rot(u0, (w[i] + w[i + 1]) / 2) for i in range(1, len(winkel))] \
        + [rot(u0, w[-1])]
    return finger_punkte(n, pts, ruecken[:len(pts)], breite, dicke, mat, seg)


def hand_fein(K, faust=False, mat="haut", seg=10, finger_seg=6):
    """Linke Hand für die Ich-Arme: wie hand(), aber jeder Finger mit drei Gliedern. faust=True: Grund-,
    Mittel- und Endglied legen sich um einen 3-cm-Griff entlang Y durch K.griffpunkt(), der Daumen liegt quer
    vor Zeige- und Mittelfinger."""
    n = Netz(glatt=70)
    d, u, v = K.arm_rahmen()
    s = K.hand_l / 0.187
    if K.art == "w":
        s *= 0.97
    W = K.handgelenk

    def ort(t, du, dv):
        """Punkt im Handrahmen: t entlang des Arms (Handmaß), du nach außen (m), dv nach hinten (Handmaß)."""
        return add(add(add(W, mul(d, t * s)), mul(u, du)), mul(v, dv * s))

    def ring_h(t, a_aus, a_in, f, b, du=0.0, p=2.4):
        return ring_rahmen(ort(t, du * s, 0.0), u, v, seg, a_aus * s, a_in * s, f * s, b * s, p)

    dicke = 0.0085 * s
    if not faust:
        ringe = [ring_h(0.096, 0.012, 0.012, 0.041, 0.039),
                 ring_h(0.070, 0.015, 0.015, 0.042, 0.040),
                 ring_h(0.045, 0.016, 0.017, 0.042, 0.040),
                 ring_h(-0.002, 0.017, 0.016, 0.027, 0.024),
                 ring_h(-0.030, 0.019, 0.018, 0.027, 0.025)]
        idx = n.loft(ringe, mat)
        n.deckel(idx[0], mat, oben=False)
        for dv, t0, L, br in FINGER_DEF:
            finger_kette(n, ort(t0 - 0.010, 0.0, dv), d, u, [L * s * a for a in FINGER_GLIEDER], (5.0, 14.0, 22.0),
                         br * s, dicke, mat, finger_seg)
        db = ort(0.030, -0.006 * s, -0.026)
        de = norm(add(add(mul(d, 0.78), mul(v, -0.55)), mul(u, -0.28)))
        finger_kette(n, db, de, u, [0.066 * s * a for a in (0.40, 0.33, 0.27)], (6.0, 14.0, 24.0),
                     0.0105 * s, 0.0095 * s, mat, finger_seg)
        return n
    # Faust: Mittelhand bis zur Knöchellinie, der Griff steckt zum Teil in der Handfläche
    G = K.griffpunkt()
    gt, gu = dot(sub(G, W), d), dot(sub(G, W), u)
    rw = GRIFF_R + dicke                        # Abstand der Fingerachse von der Griffachse
    ringe = [ring_h(0.098, 0.011, 0.010, 0.040, 0.036),
             ring_h(0.088, 0.016, 0.013, 0.043, 0.040),
             ring_h(0.060, 0.017, 0.016, 0.043, 0.040),
             ring_h(0.035, 0.017, 0.019, 0.041, 0.037),
             ring_h(0.000, 0.017, 0.016, 0.027, 0.024),
             ring_h(-0.030, 0.019, 0.018, 0.027, 0.025)]
    idx = n.loft(ringe, mat)
    n.deckel(idx[0], mat, oben=False)
    for dv, _, L, br in FINGER_DEF:
        gl = [L * s * a for a in FINGER_GLIEDER]
        # Grundglied läuft unter dem Griff quer zur Handfläche, Mittelglied an seiner Vorderseite hoch,
        # Endglied zurück zur Handfläche; die Knöchel stehen am Handrücken etwas vor
        knoechel = add(add(add(W, mul(d, gt + rw)), mul(u, gu - rw + gl[0] + 0.007 * s)), mul(v, dv * s))
        finger_kette(n, knoechel, d, u, gl, (90.0, 185.0, 245.0), br * s, dicke, mat, finger_seg)
    daumen = [ort(0.030, -0.008 * s, -0.022), ort(0.052, -0.030 * s, -0.032), ort(0.070, gu - rw - 0.016 * s, -0.026),
              ort(0.077, gu - rw - 0.020 * s, -0.010), ort(0.079, gu - rw - 0.019 * s, 0.004)]
    finger_punkte(n, daumen, [mul(u, -1.0)] * len(daumen), 0.0105 * s, 0.0095 * s, mat, finger_seg)
    return n


# ==============================================================================
# Schuhe
# ==============================================================================

# Umriss des linken Fußes von oben (u quer: +1 außen, v längs: 0 Ferse … 1 Spitze), gegen den Uhrzeigersinn
FUSS_UMRISS = [(-0.10, 1.00), (0.50, 0.94), (0.90, 0.76), (0.86, 0.52), (0.70, 0.22), (0.45, 0.04),
               (-0.30, 0.02), (-0.66, 0.20), (-0.78, 0.48), (-1.00, 0.74)]


class SchuhArt:
    def __init__(self, sohle=0.025, absatz=0.0, kappe=0.045, rist=0.075, schaft=0.10, laenge=None,
                 breite=None, spitze=0.012, rund=1.0, schaft_hoch=0.0, kante=0.003, schnuerung=False):
        self.sohle, self.absatz, self.kappe, self.rist, self.schaft = sohle, absatz, kappe, rist, schaft
        self.laenge, self.breite, self.spitze, self.rund = laenge, breite, spitze, rund
        self.schaft_hoch = schaft_hoch
        self.kante = kante
        self.schnuerung = schnuerung


def schuh(K, art, n=None, mat="schuhe", sohle_mat="sohle", zunge=None):
    """Linker Schuh: Sohle (eigenes Material) und Oberschuh; der Unterschenkel steckt im Schaft."""
    n = n or Netz(glatt=55)
    sc = K.sc
    fx, fy, fz = K.fuss
    L = art.laenge or {"m": 0.285, "w": 0.255, "k": 0.200}[K.art] * sc
    B = art.breite or {"m": 0.104, "w": 0.090, "k": 0.078}[K.art] * sc
    y_ferse = fy + 0.072 * L / 0.285

    def xy(uu, vv, inset=0.0):
        x = fx + uu * (B / 2 - inset)
        y = y_ferse - vv * L + (-inset if vv < 0.5 else inset) * 0.8      # eingerückt = zur Fußmitte hin
        return x, y

    s0 = art.sohle
    ringe_s = []
    for z_off, ins in ((0.0, 0.0), (s0, 0.0)):
        r = []
        for uu, vv in FUSS_UMRISS:
            x, y = xy(uu, vv, ins)
            zz = z_off + (art.spitze * ((vv - 0.82) / 0.18) ** 2 if vv > 0.82 else 0.0)
            if art.absatz and vv < 0.33:
                zz += art.absatz * (1.0 if z_off > 0 else 0.0)
            r.append((x, y, zz))
        ringe_s.append(r)
    # Absatz: Unterkante bleibt bei 0, die Ferse ist um absatz angehoben (Blockabsatz)
    oben = []
    hz = []
    for (uu, vv), q in zip(FUSS_UMRISS, ringe_s[1]):
        x, y = xy(uu, vv, art.kante)
        oben.append((x, y, q[2]))
        hz.append(q[2])
    # Oberschuh: Kappe/Seiten, dann Schaft um den Knöchel
    mitte = []
    for (uu, vv), q in zip(FUSS_UMRISS, oben):
        x, y = xy(uu * 0.92, vv * 0.97 + 0.012, art.kante + 0.006 * art.rund)
        h = lerp(art.rist * 0.62, art.kappe, weich((vv - 0.35) / 0.65)) if vv > 0.35 else art.rist * 0.62 + 0.004
        if vv < 0.3:
            h = lerp(art.schaft * 0.72, art.rist * 0.62, vv / 0.3)
        mitte.append((x, y, q[2] + h))
    # Schaft: Ellipse um den Knöchel, vorne (Rist) höher
    schaft = []
    ax = 0.044 * sc
    ay = 0.054 * sc
    yc = fy + 0.004 * sc
    for uu, vv in FUSS_UMRISS:
        w = math.atan2(uu * 0.9, (vv - 0.45))       # Richtung vom Knöchel aus
        x = fx + ax * math.sin(w)
        y = yc - ay * math.cos(w)
        front = max(0.0, math.cos(w))
        zz = art.sohle + art.schaft + (art.absatz if art.absatz else 0.0) + 0.012 * front
        schaft.append((x, y, zz))
    ringe = [ringe_s[0], ringe_s[1], oben, mitte, schaft]
    mats = [sohle_mat, sohle_mat, mat, mat]
    if art.schaft_hoch > 0:
        hoch = [(x + (x - fx) * -0.12, y + (y - yc) * -0.12, zz + art.schaft_hoch) for x, y, zz in schaft]
        ringe.append(hoch)
        mats.append(mat)
    idx = n.loft(ringe, mats)
    n.deckel(idx[0], sohle_mat, oben=False)
    if art.schnuerung and zunge is not None:
        # Schnürung: schmaler Streifen auf dem Rist
        a, b = mitte[0], schaft[0]
        st = []
        for t in (0.15, 0.45, 0.75):
            c = mix(a, b, t)
            st.append(c)
        w = 0.013 * sc
        pts = []
        for c in st:
            pts.append((c[0] - w, c[1] - 0.003, c[2] + 0.004))
            pts.append((c[0] + w, c[1] - 0.003, c[2] + 0.004))
        I = [n.p(q) for q in pts]
        for i in range(len(st) - 1):
            n.f([I[2 * i], I[2 * i + 1], I[2 * i + 3], I[2 * i + 2]], zunge)
    return n


# ==============================================================================
# Kopf
# ==============================================================================

# Zeilen: (Name, z/hk ab Kinn, a, vorne, hinten, p, cy) – Maße für Kopfhöhe 0,23 m (Mann)
KOPF_ZEILEN = {
    "m": [("hals0", None, 0.054, 0.054, 0.058, 2.0, 0.010),
          ("hals1", None, 0.051, 0.050, 0.055, 2.0, 0.008),
          ("kiefer", None, 0.058, 0.090, 0.072, 2.4, 0.000),
          ("kinn", 0.018, 0.060, 0.099, 0.080, 2.5, 0.000),
          ("ulippe", 0.034, 0.064, 0.100, 0.086, 2.6, 0.000),
          ("mund", 0.044, 0.066, 0.098, 0.089, 2.7, 0.000),
          ("olippe", 0.054, 0.067, 0.101, 0.091, 2.7, 0.000),
          ("nase0", 0.066, 0.068, 0.101, 0.093, 2.7, 0.000),
          ("nase1", 0.078, 0.070, 0.100, 0.095, 2.6, 0.000),
          ("wange", 0.093, 0.072, 0.098, 0.097, 2.5, 0.000),
          ("lid_u", 0.106, 0.073, 0.098, 0.098, 2.5, 0.000),
          ("lid_o", 0.120, 0.075, 0.100, 0.099, 2.4, 0.000),
          ("braue", 0.134, 0.077, 0.104, 0.099, 2.3, 0.000),
          ("stirn", 0.162, 0.077, 0.101, 0.098, 2.2, 0.000),
          ("haaransatz", 0.190, 0.071, 0.089, 0.090, 2.1, 0.002),
          ("oben", 0.214, 0.054, 0.066, 0.070, 2.0, 0.004)],
}
# Frauen: schmaleres Kinn und Kiefer, etwas kleiner
KOPF_ZEILEN["w"] = [(nm, z, a * (0.95 if nm in ("kiefer", "kinn", "ulippe", "mund", "hals0", "hals1") else 0.975),
                     f * (0.985 if nm not in ("nase1",) else 0.975), b, p, cy)
                    for nm, z, a, f, b, p, cy in KOPF_ZEILEN["m"]]
# Kind: großer Schädel, kleines Gesicht
KOPF_ZEILEN["k"] = [(nm, z, a * (0.92 if nm in ("kiefer", "kinn", "ulippe", "mund") else 1.04),
                     f * (0.96 if nm in ("nase1", "kinn") else 1.0), b * 1.04, p, cy)
                    for nm, z, a, f, b, p, cy in KOPF_ZEILEN["m"]]

# Profil der Mittellinie (Spalte 0): y ab Ohrachse, Mann (negativ = vorne)
KOPF_MITTE = {"kiefer": -0.090, "kinn": -0.102, "ulippe": -0.101, "mund": -0.097, "olippe": -0.104,
              "nase0": -0.106, "nase1": -0.123, "wange": -0.116, "lid_u": -0.110, "lid_o": -0.105,
              "braue": -0.107, "stirn": -0.104, "haaransatz": -0.091, "oben": -0.068}
# Mindestabstand der unteren Zeilen über der Kieferlinie (Anteil Kopfhöhe) und Einzug hinten zum Nacken
KOPF_UNTEN_ABSTAND = {"kinn": 0.007, "ulippe": 0.014, "mund": 0.020, "olippe": 0.025}
KOPF_UNTEN_EIN = {"kinn": 0.12, "ulippe": 0.08, "mund": 0.05, "olippe": 0.025}
# Spalten im Gesicht: x-Lage (Mann), dann Winkel für Seite/Hinterkopf
KOPF_X = (0.0, 0.016, 0.031, 0.047, 0.060)
KOPF_WINKEL = (100.0, 142.0)


class Kopf:
    """Kopfgitter: Zeilen (unten → oben) × Spalten (vorne, gegen den Uhrzeigersinn von oben)."""

    def __init__(self, K, gesicht=None):
        self.K = K
        g = gesicht or {}
        self.g = g
        art = K.art
        self.s = K.hk / 0.23
        s = self.s
        self.zeilen = KOPF_ZEILEN[art]
        self.zk = K.z["kinn"] + K.kopf_dz
        self.z_scheitel = K.z["scheitel"] + K.kopf_dz
        self.cx = 0.0
        self.cy = K.kopf_y
        self.hals = K.hals
        # Höhe jeder Zeile (Zeilen am Kiefer und Hals sind geneigt, Höhe der Mitte vorne)
        self.zeile_z = {}
        for nm, z, a, f, b, p, cy in self.zeilen:
            if z is not None:
                self.zeile_z[nm] = self.zk + z * s
        self.breite = g.get("breite", 1.0)
        self.nase = g.get("nase", 1.0)
        self.kinn = g.get("kinn", 1.0)
        self.lippen = g.get("lippen", 1.0)
        self.kiefer = g.get("kiefer", 1.0)
        self.wangen = g.get("wangen", 1.0)

    def quer(self, nm):
        for z_, row in ((r[0], r) for r in self.zeilen):
            if z_ == nm:
                _, z, a, f, b, p, cy = row
                s = self.s
                bf = self.breite * (self.kiefer if nm in ("kiefer", "kinn", "ulippe", "mund") else 1.0)
                return a * s * bf, f * s, b * s, p, cy * s
        raise KeyError(nm)

    def spalten(self, a, f, b, p):
        """Spalten-Positionen (x, y) einer Zeile ohne Gesichtsdetails: vorne nach x, hinten nach Winkel."""
        s = self.s
        pts = []
        for x in KOPF_X:
            xx = min(x * s * self.breite, 0.97 * a)
            y = -f * (1 - (xx / a) ** p) ** (1.0 / p)
            pts.append((xx, y))
        for w in KOPF_WINKEL:
            xx, yy = se_xy(rad(w), a, a, f, b, p)
            pts.append((xx, yy))
        # rechte Seite gespiegelt: volle Runde gegen den Uhrzeigersinn von oben: vorne → +x → hinten → −x
        rechts = [(-x, y) for x, y in reversed(pts[1:])]
        hinten = [(0.0, b)]
        return pts + hinten + rechts

    def gesicht_y(self, nm, i, x, y):
        """Gesichtsdetails: Spalte i (0 Mitte … 4 außen) einer Gesichtszeile."""
        s = self.s
        K = self.K
        weib = K.art == "w"
        kind = K.art == "k"
        if i == 0 and nm in KOPF_MITTE:
            ym = KOPF_MITTE[nm] * s
            if nm in ("nase1", "wange", "lid_u"):
                ym = lerp(y, ym, self.nase * (0.82 if weib else 0.7 if kind else 1.0))
            if nm in ("kinn", "kiefer"):
                ym = lerp(y, ym, self.kinn)
            if nm in ("ulippe", "olippe"):
                ym -= (self.lippen - 1.0) * 0.004 * s
            return ym
        dy = 0.0
        if i == 1:
            dy = {"kinn": -0.002, "ulippe": -0.003, "mund": 0.000, "olippe": -0.003, "nase0": -0.005,
                  "nase1": -0.008, "wange": -0.006, "lid_u": -0.003, "lid_o": -0.001, "braue": -0.002,
                  "stirn": -0.001}.get(nm, 0.0)
            if nm in ("nase0", "nase1", "wange"):
                dy *= self.nase * (0.85 if weib or kind else 1.0)
        elif i == 2:
            dy = {"mund": 0.004, "ulippe": 0.002, "olippe": 0.001, "lid_u": 0.005, "lid_o": 0.007,
                  "braue": -0.004, "wange": 0.001, "nase0": 0.001}.get(nm, 0.0)
        elif i == 3:
            dy = {"wange": -0.005 * self.wangen, "lid_u": 0.001, "lid_o": 0.003, "braue": -0.002,
                  "nase1": -0.003 * self.wangen, "mund": 0.001}.get(nm, 0.0)
        elif i == 4:
            dy = {"wange": -0.004 * self.wangen, "nase1": -0.002}.get(nm, 0.0)
        return y + dy * s

    def zeile(self, nm):
        """Punkte einer Zeile (Figurraum)."""
        a, f, b, p, cy = self.quer(nm)
        s = self.s
        K = self.K
        roh = self.spalten(a, f, b, p)
        n = len(roh)
        pts = []
        for k, (x, y) in enumerate(roh):
            i = k if k <= len(KOPF_X) - 1 else (n - k if n - k <= len(KOPF_X) - 1 else 99)
            if i < len(KOPF_X):
                y = self.gesicht_y(nm, i, x, y)
            zz = self.zeile_z.get(nm)
            # Neigung der unteren Zeilen
            w = math.degrees(math.atan2(abs(x), -y)) if (x or y) else 0.0
            if nm == "kiefer":
                # Kieferlinie: vorne am Kinn, steigt zum Kieferwinkel unter dem Ohr, hinten zum Nacken
                zz = self.zk + s * self.kiefer_z(w)
                if w > 60:
                    # hinter dem Kieferwinkel: Hals-Übergang, schmaler
                    x *= lerp(1.0, 0.92, weich((w - 90) / 60))
                    y *= lerp(1.0, 0.94, weich((w - 100) / 60))
            elif nm in KOPF_UNTEN_ABSTAND and zz is not None:
                # untere Gesichtszeilen liegen seitlich/hinten immer über der Kieferlinie (keine Falte)
                zz = max(zz, self.zk + s * (self.kiefer_z(w) + KOPF_UNTEN_ABSTAND[nm]))
                if w > 100:
                    # hinten unten zieht der Kopf zum Nacken ein
                    k = KOPF_UNTEN_EIN[nm] * weich((w - 100) / 70)
                    x *= 1.0 - k * 0.5
                    y *= 1.0 - k
            elif nm == "hals1":
                zz = self.zk + s * lerp(-0.014, 0.012, weich((w - 30) / 120))
                if w < 25:
                    y -= 0.004 * s * (1.0 if K.art == "m" else 0.3)    # Kehlkopf
            elif nm == "hals0":
                zz = self.hals[2] - 0.034 * K.sc + 0.25 * (y + 0.05 * s)
            pts.append((self.cx + x, self.cy + cy + y, zz))
        if nm in ("hals0", "hals1"):
            # Hals sitzt über dem Halsansatz (hinter der Ohrachse)
            dy = self.hals[1] - self.cy + 0.004 * s
            pts = [(x, y + dy, z) for x, y, z in pts]
        return pts

    @staticmethod
    def kiefer_z(w):
        """Höhe der Kieferlinie (Anteil Kopfhöhe über dem Kinn) im Winkel w (0 vorne, 180 hinten)."""
        return 0.036 * weich((w - 10) / 80) - 0.006 * weich((w - 100) / 60)

    def gitter(self):
        reihen = [self.zeile(r[0]) for r in self.zeilen]
        return reihen

    def scheitel(self):
        return (0.0, self.cy + 0.004 * self.s, self.z_scheitel)

    # --- Hilfen für Haare, Augen, Ohren ---------------------------------------------------------

    def basis_r(self, phi, zz):
        """Abstand der Kopfoberfläche (ohne Gesicht) von der Kopfachse in Richtung phi (ab vorne, Grad)
        bei Höhe zz; plus Achsen-y."""
        tabelle = []
        for nm, z, a, f, b, p, cy in self.zeilen:
            if z is None:
                continue
            a2, f2, b2, p2, cy2 = self.quer(nm)
            tabelle.append((self.zeile_z[nm], a2, f2, b2, p2, cy2))
        ztop = self.z_scheitel
        a, f, b, p, cy = tab(tabelle, min(zz, tabelle[-1][0]))
        if zz > tabelle[-1][0]:
            # Kuppe über der obersten Zeile: Ellipsenbogen bis zum Scheitel
            t = (zz - tabelle[-1][0]) / (ztop - tabelle[-1][0])
            k = math.sqrt(max(0.0, 1 - t * t))
            a, f, b = a * k, f * k, b * k
        w = rad(phi)
        sw, cw = abs(math.sin(w)), abs(math.cos(w))
        c = f if math.cos(w) >= 0 else b
        if a < 1e-6 or c < 1e-6:
            return 0.0, cy
        r = ((sw / a) ** p + (cw / c) ** p) ** (-1.0 / p)
        return r, cy

    def oberflaeche(self, phi, zz, dr=0.0):
        r, cy = self.basis_r(phi, zz)
        w = rad(phi)
        return (self.cx + (r + dr) * math.sin(w), self.cy + cy - (r + dr) * math.cos(w), zz)

    def normale(self, phi, zz):
        e = 0.002
        p0 = self.oberflaeche(phi, zz)
        pa = self.oberflaeche(phi + 1.0, zz)
        pz = self.oberflaeche(phi, zz + e)
        pz2 = self.oberflaeche(phi, zz - e)
        t1 = sub(pa, p0)
        t2 = sub(pz, pz2)
        n = norm(cross(t1, t2))
        return n

    def haut_dreiecke(self):
        if getattr(self, "_dreiecke", None) is None:
            reihen = self.gitter()
            tr = []
            for j in range(len(reihen) - 1):
                A, B = reihen[j], reihen[j + 1]
                m = len(A)
                for k in range(m):
                    k2 = (k + 1) % m
                    tr.append((A[k], A[k2], B[k2]))
                    tr.append((A[k], B[k2], B[k]))
            top = self.scheitel()
            R = reihen[-1]
            for k in range(len(R)):
                tr.append((R[k], R[(k + 1) % len(R)], top))
            self._dreiecke = tr
        return self._dreiecke

    def strahl_haut(self, c, d):
        """Abstand des Hautnetzes vom Punkt c (innen) in Richtung d (größter Treffer)."""
        best = 0.0
        for a, b, cc in self.haut_dreiecke():
            e1 = sub(b, a)
            e2 = sub(cc, a)
            pv = cross(d, e2)
            det = dot(e1, pv)
            if abs(det) < 1e-12:
                continue
            inv = 1.0 / det
            tv = sub(c, a)
            u = dot(tv, pv) * inv
            if u < -1e-6 or u > 1 + 1e-6:
                continue
            qv = cross(tv, e1)
            v = dot(d, qv) * inv
            if v < -1e-6 or u + v > 1 + 1e-6:
                continue
            t = dot(e2, qv) * inv
            if t > best:
                best = t
        return best

    def kugel(self, theta, phi):
        """Schädelpunkt in Kugelkoordinaten (theta ab Scheitel, Grad) – Strahl aus der Schädelmitte; liegt
        immer auf oder außerhalb des echten Hautnetzes."""
        zm = self.zeile_z["braue"] - 0.01 * self.s
        c = (self.cx, self.cy, zm)
        th, ph = rad(theta), rad(phi)
        d = (math.sin(th) * math.sin(ph), -math.sin(th) * math.cos(ph), math.cos(th))
        return add(c, mul(d, max(self._kugel_r(c, d), self.strahl_haut(c, d))))

    def _kugel_r(self, c, d):
        lo, hi = 0.0, 0.25 * self.s
        for _ in range(30):
            mid = (lo + hi) / 2
            q = add(c, mul(d, mid))
            if q[2] >= self.z_scheitel:
                hi = mid
                continue
            _, cyr = self.basis_r(0.0, q[2])
            r, _ = self.basis_r(math.degrees(math.atan2(q[0] - self.cx, -(q[1] - self.cy - cyr))), q[2])
            rr = math.hypot(q[0] - self.cx, q[1] - self.cy - cyr)
            if rr < r:
                lo = mid
            else:
                hi = mid
        return lo

    def kugel_glatt(self, theta, phi):
        zm = self.zeile_z["braue"] - 0.01 * self.s
        c = (self.cx, self.cy, zm)
        th, ph = rad(theta), rad(phi)
        d = (math.sin(th) * math.sin(ph), -math.sin(th) * math.cos(ph), math.cos(th))
        return add(c, mul(d, self._kugel_r(c, d)))

    def kugel_normale(self, theta, phi):
        """Normale der glatten (analytischen) Schädelfläche."""
        e = 1.0
        a = self.kugel_glatt(theta, phi)
        b = self.kugel_glatt(theta, phi + e)
        c = self.kugel_glatt(theta + e, phi)
        c2 = self.kugel_glatt(max(0.01, theta - e), phi)
        n = norm(cross(sub(c, c2), sub(b, a)))
        if theta < 1.5:
            n = (0.0, 0.0, 1.0)
        return n


def kopf_haut(Kp, n=None, mat="haut", oben_zu=True):
    """Kopf mit Hals aus dem Gitter, unten (im Rumpf) zu, oben Scheitelpunkt."""
    n = n or Netz(glatt=72)
    reihen = Kp.gitter()
    idx = n.loft(reihen, mat)
    n.deckel(idx[0], mat, oben=False)
    if oben_zu:
        q = n.p(Kp.scheitel())
        n.spitze(idx[-1], q, mat, oben=True)
    return n, idx


def augen(Kp, n_weiss, n_iris, mat_w="auge", mat_i="iris", n_lid=None, mat_lid="haut", blick=0.0):
    """Augen: Augenweiß als flache Mandel leicht hinter den Lidern, Iris davor, Oberlid aus Haut."""
    s = Kp.s
    K = Kp.K
    z0 = Kp.zeile_z["lid_u"]
    z1 = Kp.zeile_z["lid_o"]
    ze = lerp(z0, z1, 0.52)
    out = []
    for seite in (1, -1):
        xc = seite * 0.0315 * s * Kp.breite
        # Tiefe: Oberfläche an dieser Stelle (Augenhöhle) etwas nach vorn
        r, cy = Kp.basis_r(math.degrees(math.atan2(abs(xc), 0.098 * s)), ze)
        yc = Kp.cy + cy - math.sqrt(max(0.0, r * r - xc * xc)) - 0.0005 * s
        yc += 0.0045 * s    # in die Höhle zurück
        bw, bh = 0.0140 * s, 0.0063 * s * (1.08 if K.art == "k" else 1.0)
        rim = []
        nseg = 8
        for k in range(nseg):
            w = 2 * math.pi * k / nseg
            x = bw * math.cos(w)
            z = bh * math.sin(w) * (1.0 if math.sin(w) > 0 else 0.85)
            # Mandelform: außen leicht höher, Rand zur Kopfseite hin zurück
            z += 0.0012 * s * (x * seite) / bw
            yy = yc + 0.0035 * s * (x * seite / bw) ** 2 * (1 if x * seite > 0 else 0.4)
            rim.append((xc + x, yy, ze + z))
        if seite < 0:
            rim = list(reversed(rim))
        # Rand gegen den Uhrzeigersinn von vorne (−y)
        I = n_weiss.ring(rim)
        mitte = n_weiss.p((xc, yc - 0.0018 * s, ze))
        # Flächen zeigen nach −y: Reihenfolge prüfen
        a, b = rim[0], rim[1]
        nn = cross(sub(b, a), sub((xc, yc - 0.0018 * s, ze), a))
        n_weiss.spitze(I, mitte, mat_w, oben=nn[1] < 0)
        # Iris
        ir = 0.0056 * s
        ix = xc + blick * 0.002 * s
        iy = yc - 0.0022 * s
        irim = []
        for k in range(7):
            w = 2 * math.pi * k / 7 + math.pi / 2
            irim.append((ix + ir * math.cos(w), iy + 0.0006 * s * (math.cos(w) ** 2),
                         ze + 0.0003 * s + ir * 0.92 * math.sin(w)))
        J = n_iris.ring(irim)
        m2 = n_iris.p((ix, iy - 0.0008 * s, ze + 0.0003 * s))
        nn = cross(sub(irim[1], irim[0]), sub((ix, iy - 0.0008 * s, ze), irim[0]))
        n_iris.spitze(J, m2, mat_i, oben=nn[1] < 0)
        # Oberlid: Streifen über der Oberkante, leicht vor dem Augapfel
        if n_lid is not None:
            reihe_u, reihe_o = [], []
            for k in range(5):
                t = k / 4.0
                x = -bw * 1.15 + 2.3 * bw * t
                zl = ze + bh * max(0.0, 1 - (x / (bw * 1.2)) ** 2) ** 0.5 * 0.95 + 0.0012 * s * (x * seite) / bw - 0.0012 * s
                yl = yc - 0.0024 * s + 0.003 * s * (x * seite / bw) ** 2
                reihe_u.append((xc + x, yl, zl))
                reihe_o.append((xc + x, yl + 0.0045 * s, zl + 0.0042 * s))
            if seite < 0:
                reihe_u, reihe_o = list(reversed(reihe_u)), list(reversed(reihe_o))
            A = n_lid.ring(reihe_u)
            B = n_lid.ring(reihe_o)
            # sichtbar von vorne: Reihenfolge so, dass die Normale nach −y zeigt
            nn = cross(sub(reihe_u[1], reihe_u[0]), sub(reihe_o[0], reihe_u[0]))
            if nn[1] < 0:
                n_lid.band(A, B, mat_lid, zu=False)
            else:
                n_lid.band(B, A, mat_lid, zu=False)
        out.append((xc, yc, ze))
    return out


def brauen(Kp, n, mat="haare", dicke=1.0, hoehe=0.0, schraeg=0.0):
    s = Kp.s
    zb = Kp.zeile_z["braue"] + (0.001 + hoehe) * s
    for seite in (1, -1):
        unten, oben = [], []
        for k in range(4):
            t = k / 3.0
            x = (0.011 + 0.043 * t) * s * Kp.breite
            r, cy = Kp.basis_r(math.degrees(math.atan2(x, 0.1 * s)), zb)
            y = Kp.cy + cy - math.sqrt(max(0.0, r * r - x * x))
            # Brauenbogen: Mitte höher, außen fällt ab
            zz = zb + 0.004 * s * math.sin(math.pi * min(1.0, t * 1.25)) - 0.003 * s * t * t + schraeg * s * t
            dz = (0.0048 - 0.0018 * t) * s * dicke
            y -= 0.0055 * s if t < 0.7 else 0.0035 * s
            unten.append((seite * x, y, zz - dz / 2))
            oben.append((seite * x, y + 0.0012 * s, zz + dz / 2))
        if seite < 0:
            unten, oben = list(reversed(unten)), list(reversed(oben))
        A = n.ring(unten)
        B = n.ring(oben)
        nn = cross(sub(unten[1], unten[0]), sub(oben[0], unten[0]))
        if nn[1] < 0:
            n.band(A, B, mat, zu=False)
        else:
            n.band(B, A, mat, zu=False)


def mundlinie(Kp, n, mat="iris", breite=1.0, laecheln=0.0):
    s = Kp.s
    zm = Kp.zeile_z["mund"]
    reihe_u, reihe_o = [], []
    for k in range(5):
        t = -1 + 2 * k / 4.0
        x = t * 0.024 * s * breite
        r, cy = Kp.basis_r(math.degrees(math.atan2(abs(x), 0.1 * s)), zm)
        y = Kp.cy + cy - math.sqrt(max(0.0, r * r - x * x))
        if abs(t) < 0.3:
            y = Kp.cy + KOPF_MITTE["mund"] * s
        y -= 0.0012 * s
        y += 0.004 * s * t * t
        zz = zm + (0.0015 + laecheln * 0.002) * s * t * t
        reihe_u.append((x, y, zz - 0.0009 * s))
        reihe_o.append((x, y + 0.0005 * s, zz + 0.0009 * s))
    A = n.ring(reihe_u)
    B = n.ring(reihe_o)
    nn = cross(sub(reihe_u[1], reihe_u[0]), sub(reihe_o[0], reihe_u[0]))
    if nn[1] < 0:
        n.band(A, B, mat, zu=False)
    else:
        n.band(B, A, mat, zu=False)


def ohren(Kp, n, mat="haut", abstand=1.0):
    """Ohren: ovale Muschel am Kopf, hinterer Rand steht etwas ab, Mitte vertieft (je 30 Dreiecke)."""
    s = Kp.s
    z0 = Kp.zeile_z["nase0"]
    z1 = Kp.zeile_z["braue"]
    zc = (z0 + z1) / 2 + 0.001 * s
    h = (z1 - z0) * 0.50
    tiefe = 0.0165 * s
    for seite in (1, -1):
        r, cy = Kp.basis_r(92.0, zc)
        xk = seite * (r - 0.003 * s)
        yc = Kp.cy + cy + 0.010 * s
        rand, ansatz = [], []
        nr = 8
        for k in range(nr):
            w = 2 * math.pi * (k + 0.5) / nr + math.pi / 2  # oben eine Kante, keine Spitze
            yy = -math.cos(w) * tiefe * (0.85 if math.sin(w) < 0 else 1.0)
            zz = math.sin(w) * h
            hinten = max(0.0, (yy + tiefe) / (2 * tiefe))
            ab = (0.005 + 0.011 * abstand * hinten ** 1.3) * s
            rand.append((xk + seite * ab, yc + yy + 0.003 * s * hinten, zc + zz))
            ansatz.append((xk - seite * 0.003 * s, yc + yy * 0.72, zc + zz * 0.8))
        mitte = n.p((xk + seite * 0.002 * s, yc + 0.001 * s, zc - 0.003 * s))
        R = n.ring(rand)
        A = n.ring(ansatz)
        for k in range(nr):
            k2 = (k + 1) % nr
            # Rückseite (zum Kopf hin, nach hinten/außen sichtbar)
            n.f_nach([A[k], A[k2], R[k2], R[k]], mat, (seite * 0.6, 0.8, 0.0))
            # Vorderseite: Muschel
            n.f_nach([R[k], R[k2], mitte], mat, (seite * 1.0, -0.25, 0.0))


# ==============================================================================
# Haare
# ==============================================================================


class Frisur:
    """Haare als Schale über dem Schädel.
    Spalten rund um den Kopf (phi ab vorne, Grad); pro Spalte ein Profil von der Innenkante (an der Haut) über
    die Außenkante (Strähnen-Spitze) bis zum Scheitel. Die Form legen ansatz(phi) (theta des Haaransatzes ab
    Scheitel, Grad), dicke(theta, phi) und spitzen(phi) (wie weit die Strähne über den Ansatz hängt) fest."""

    def __init__(self, ansatz, dicke, spitzen=None, spalten=16, reihen=5, versatz=0.5, glatt=40,
                 haengen=None, offen=None, bis=None):
        self.ansatz = ansatz
        self.dicke = dicke
        self.spitzen = spitzen or (lambda phi: 0.0)
        self.spalten = spalten
        self.reihen = reihen
        self.versatz = versatz
        self.glatt = glatt
        self.haengen = haengen      # fn(phi) → (z_unten, r_extra) für lange Haare (hängt bis z_unten)
        self.offen = offen          # (phi0, phi1): nur dieser Bereich (Haarkranz)
        self.bis = bis              # fn(phi) → theta, bis zu dem die Haare nach oben reichen (Glatze darüber)


def _newell(P):
    n = [0.0, 0.0, 0.0]
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    return tuple(n)


def _flaeche2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _in_dreieck(p, a, b, c):
    return _flaeche2(a, b, p) >= 0 and _flaeche2(b, c, p) >= 0 and _flaeche2(c, a, p) >= 0


def ohren_schneiden(P):
    """Dreiecke (Indizes in P) für ein ebenes oder leicht gewölbtes Vieleck, gegen den Uhrzeigersinn um seine
    Newell-Normale; auch für konkave Vielecke (die Fächer-Zerlegung kippt dort Dreiecke um)."""
    nn = _newell(P)
    ln = laenge(nn)
    if ln < 1e-14:
        return [(0, i, i + 1) for i in range(1, len(P) - 1)]
    nz = mul(nn, 1.0 / ln)
    ux = norm(senk_zu(nz))
    vy = cross(nz, ux)
    Q = [(dot(p, ux), dot(p, vy)) for p in P]
    rest = list(range(len(P)))
    tris = []
    while len(rest) > 3:
        bestes, guete = None, -1.0
        for k in range(len(rest)):
            i0, i1, i2 = rest[k - 1], rest[k], rest[(k + 1) % len(rest)]
            a, b, c = Q[i0], Q[i1], Q[i2]
            fl = _flaeche2(a, b, c)
            if fl <= 1e-14:
                continue
            if any(_in_dreieck(Q[j], a, b, c) for j in rest if j not in (i0, i1, i2)):
                continue
            # gut geformte Ohren zuerst (Fläche im Verhältnis zur längsten Kante)
            kante = max((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2, (c[0] - b[0]) ** 2 + (c[1] - b[1]) ** 2,
                        (a[0] - c[0]) ** 2 + (a[1] - c[1]) ** 2)
            g_ = fl / kante
            if g_ > guete:
                bestes, guete = k, g_
        if bestes is None:
            # kein Ohr (Vieleck überschneidet sich): Rest als Fächer
            tris += [(rest[0], rest[i], rest[i + 1]) for i in range(1, len(rest) - 1)]
            return tris
        k = bestes
        tris.append((rest[k - 1], rest[k], rest[(k + 1) % len(rest)]))
        del rest[k]
    tris.append(tuple(rest))
    return tris


def senk_zu(n):
    a = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 1.0, 0.0)
    return cross(n, a)


def flaechen_sauber(n):
    """Zerlegt Flächen mit mehr als drei Ecken in Dreiecke, wenn die übliche Fächer-Zerlegung ein Dreieck
    gegen die Flächennormale kippen oder zu einer Linie entarten ließe (Blender würde sie genauso zerlegen)."""
    faces, mats = [], []
    for f, m in zip(n.faces, n.mats):
        if len(f) > 3:
            P = [n.pts[i] for i in f]
            nn = _newell(P)
            gut = True
            for k in range(1, len(f) - 1):
                c = cross(sub(P[k], P[0]), sub(P[k + 1], P[0]))
                kante = max(laenge(sub(P[k], P[0])), laenge(sub(P[k + 1], P[k])), laenge(sub(P[k + 1], P[0])))
                # gekippt oder so schmal (Höhe < 1,5 mm), dass es beim Runden auf mm kippen kann
                if dot(c, nn) <= 0.0 or laenge(c) < 0.0015 * kante:
                    gut = False
                    break
            if not gut:
                for t in ohren_schneiden(P):
                    q = [f[i] for i in t]
                    if laenge(cross(sub(n.pts[q[1]], n.pts[q[0]]), sub(n.pts[q[2]], n.pts[q[0]]))) < 2e-7:
                        continue
                    faces.append(q)
                    mats.append(m)
                continue
        faces.append(list(f))
        mats.append(m)
    n.faces, n.mats = faces, mats
    return n


def haare_freilegen(Kp, profile, j0, j1, abstand, zu=True, runden=3):
    """Schiebt Haarpunkte nach außen, bis die Mitten aller Kanten der Kopf-Reihen (j0 … j1−1) mindestens
    abstand über der Kopfhaut liegen (die Haut ist an manchen Stellen gröber als die Haarschale)."""
    c = (Kp.cx, Kp.cy, Kp.zeile_z["braue"] - 0.01 * Kp.s)
    m = len(profile)
    for _ in range(runden):
        bewegt = False
        for j in range(j0, j1):
            for k in range(m):
                paare = []
                if zu or k + 1 < m:
                    paare.append(((k, j), ((k + 1) % m, j)))
                if j + 1 < j1:
                    paare.append(((k, j), (k, j + 1)))
                    if zu or k + 1 < m:
                        k2_ = (k + 1) % m
                        paare.append(((k, j), (k2_, j), (k2_, j + 1), (k, j + 1)))
                for ecken in paare:
                    mitte = (0.0, 0.0, 0.0)
                    for kk, jj in ecken:
                        mitte = add(mitte, profile[kk][jj])
                    mitte = mul(mitte, 1.0 / len(ecken))
                    v = sub(mitte, c)
                    dm = laenge(v)
                    if dm < 1e-9:
                        continue
                    ds = Kp.strahl_haut(c, mul(v, 1.0 / dm))
                    if ds > 0 and dm < ds + abstand:
                        schub = ds + abstand - dm
                        for kk, jj in ecken:
                            p = profile[kk][jj]
                            profile[kk][jj] = add(p, mul(norm(sub(p, c)), schub))
                        bewegt = True
        if not bewegt:
            break


def haare(Kp, fr, n=None, mat="haare"):
    n = n or Netz(glatt=fr.glatt)
    s = Kp.s
    profile = []
    if fr.offen:
        p0, p1 = fr.offen
        phis = [p0 + (p1 - p0) * k / (fr.spalten - 1) for k in range(fr.spalten)]
    else:
        phis = [360.0 * (k + fr.versatz) / fr.spalten for k in range(fr.spalten)]
    for phi in phis:
        th_a = fr.ansatz(phi)
        prof = []
        # Innenkante: am Ansatz in der Haut
        pin = Kp.kugel(th_a, phi)
        nin = Kp.kugel_normale(th_a, phi)
        sp = fr.spitzen(phi)
        hg = fr.haengen(phi) if fr.haengen is not None else None
        prof.append(add(pin, mul(nin, -0.002 * s)))
        if hg is not None:
            z_u, r_x = hg
            # langes Haar: an der Innenseite nach unten, unten die Spitzen, außen senkrecht wieder hoch
            th_w = max(th_a, 96.0)
            pw = Kp.kugel(th_w, phi)
            nw = Kp.kugel_normale(th_w, phi)
            nh = norm((nw[0], nw[1], 0.0))
            d0 = fr.dicke(th_w, phi) + r_x
            aussen_w = add(pw, mul(nh, d0))
            dk = min(0.014 * s, d0 * 0.8)
            prof.append((aussen_w[0] - nh[0] * dk, aussen_w[1] - nh[1] * dk, z_u + 0.010 * s))
            prof.append((aussen_w[0] + nh[0] * 0.002 * s, aussen_w[1] + nh[1] * 0.002 * s, z_u - sp * 0.001))
            prof.append((aussen_w[0], aussen_w[1], lerp(z_u, aussen_w[2], 0.55)))
            ths = [th_w * (1 - k / (fr.reihen - 1)) for k in range(fr.reihen - 1)]
        else:
            # Strähnen-Spitze: etwas unter dem Ansatz, mit Dicke
            th_s = th_a + sp
            ps = Kp.kugel(th_s, phi)
            ns = Kp.kugel_normale(th_s, phi)
            d_s = max(0.002 * s, fr.dicke(th_a, phi) * 0.35)
            spitze = add(ps, mul(ns, d_s))
            ths = [th_a * (1 - k / (fr.reihen - 1)) for k in range(fr.reihen - 1)]
            if fr.haengen is not None:      # gleich viele Punkte wie die langen Spalten
                prof.append(mix(prof[0], spitze, 0.5))
            prof.append(spitze)
            if fr.haengen is not None:
                q0 = Kp.kugel(ths[0], phi)
                n0 = Kp.kugel_normale(ths[0], phi)
                prof.append(mix(spitze, add(q0, mul(n0, fr.dicke(ths[0], phi))), 0.5))
        if fr.bis is not None:
            tb = fr.bis(phi)
            ths = [lerp(ths[0], tb, k / (len(ths) - 1)) for k in range(len(ths))]
        j_kopf = len(prof)
        for th in ths:
            q = Kp.kugel(max(th, 0.6), phi)
            nq = Kp.kugel_normale(max(th, 0.6), phi)
            prof.append(add(q, mul(nq, fr.dicke(th, phi))))
        if fr.bis is not None:
            # oben zurück in die Haut
            prof.append(add(Kp.kugel(ths[-1] - 2.0, phi), mul(Kp.kugel_normale(ths[-1], phi), -0.002 * s)))
        profile.append(prof)
    m = min(len(p) for p in profile)
    assert all(len(p) == m for p in profile)
    profile = [list(p) for p in profile]
    haare_freilegen(Kp, profile, j_kopf, j_kopf + len(ths), 0.0025 * s, zu=not fr.offen)
    ringe = [[profile[k][j] for k in range(len(profile))] for j in range(m)]
    idx = n.loft(ringe, mat, zu=not fr.offen)
    if fr.bis is not None and not fr.offen:
        pass
    elif not fr.offen:
        top = Kp.kugel(0.0, 0.0)
        dtop = fr.dicke(0.0, 0.0)
        q = n.p((top[0], top[1], top[2] + dtop))
        n.spitze(idx[-1], q, mat, oben=True)
    else:
        # offene Enden: Seiten schließen (Dreiecksfächer zur Innenkante)
        for k in (0, len(profile) - 1):
            col = [idx[j][k] for j in range(m)]
            for j in range(1, m - 1):
                f = [col[0], col[j], col[j + 1]]
                pts = [n.pts[i] for i in f]
                nn = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
                # nach außen zur offenen Seite
                if (nn[0] * (1 if k == 0 else -1)) > 0:
                    f.reverse()
                n.f(f, mat)
    return n
