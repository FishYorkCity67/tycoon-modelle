# -*- coding: utf-8 -*-
"""
Byte Tycoon – Animationen der Menschen (Prompt 2, Punkt 2), reines Python ohne Blender.

Jede Animation ist eine Funktion der Zeit, die eine Pose beschreibt: Lage und Neigung des Beckens, Neigung von
Rumpf und Kopf, Zielpunkte für Hände und Knöchel (oder direkte Winkel). loesen() macht daraus für jeden Knochen
die Drehung L relativ zur Ruhelage im Raum des Elternknochens (Quaternion [w, x, y, z], Blender-Achsen) und
becken_pos. scripts/animationen.py setzt diese Werte in Blender auf das Rig und liest sie nach der Formel der
Vorgabe wieder aus (D = pb.matrix @ bone.matrix_local⁻¹, L = D_eltern⁻¹ @ D).

Achsen: Z oben, vorne −Y, links (aus Sicht der Figur) +X. Das Rig sitzt auf den Andockpunkten von kunde_normal.

Vorzeichen der Euler-Winkel (Grad, Reihenfolge erst X, dann Y, dann Z, alles um die Achsen der Ruhelage):
  Becken, Rumpf, Kopf:  x > 0 nach vorn neigen, y > 0 zur linken Seite (+X) neigen, z > 0 nach links drehen.
  Arme (direkt):        schulter_vor > 0 hebt den Arm nach vorn, ellbogen > 0 beugt nach vorn.
  Knie / Ellbogen drehen nur um X: Knie positiv (Unterschenkel nach hinten), Ellbogen negativ (nach vorn).
"""
import json
import math
import os

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)

KANAELE = ("becken_pos", "becken", "taille", "hals", "huefte_l", "knie_l", "huefte_r", "knie_r",
           "schulter_l", "ellbogen_l", "schulter_r", "ellbogen_r")
KNOCHEN = ("becken", "taille", "hals", "schulter_l", "ellbogen_l", "schulter_r", "ellbogen_r",
           "huefte_l", "knie_l", "huefte_r", "knie_r")
ELTERN = {"becken": None, "taille": "becken", "hals": "taille", "schulter_l": "taille", "ellbogen_l": "schulter_l",
          "schulter_r": "taille", "ellbogen_r": "schulter_r", "huefte_l": "becken", "knie_l": "huefte_l",
          "huefte_r": "becken", "knie_r": "huefte_r"}
OBERKOERPER = ("taille", "hals", "schulter_l", "ellbogen_l", "schulter_r", "ellbogen_r")


# ==============================================================================
# Vektoren und Quaternionen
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
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def klemm(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def weich(t):
    t = klemm(t)
    return t * t * (3 - 2 * t)


def minruck(t):
    """Min-Jerk-Verlauf 0 → 1."""
    t = klemm(t)
    return t * t * t * (10 - 15 * t + 6 * t * t)


EINS = (1.0, 0.0, 0.0, 0.0)
X, Y, Z = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)


def q_mul(a, b):
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return (w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2)


def q_inv(q):
    return (q[0], -q[1], -q[2], -q[3])


def q_norm(q):
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def q_rot(q, v):
    r = q_mul(q_mul(q, (0.0,) + tuple(v)), q_inv(q))
    return r[1:]


def q_achse(achse, grad):
    a = norm(achse)
    h = math.radians(grad) / 2
    s = math.sin(h)
    return (math.cos(h), a[0] * s, a[1] * s, a[2] * s)


def q_euler(e):
    """(x, y, z) in Grad: erst um X, dann um Y, dann um Z (feste Achsen)."""
    if e is None:
        return EINS
    if len(e) == 4:
        return e
    x, y, z = e
    return q_mul(q_achse(Z, z), q_mul(q_achse(Y, y), q_achse(X, x)))


def q_matrix(m):
    """Quaternion aus einer Drehmatrix (Zeilen)."""
    t = m[0][0] + m[1][1] + m[2][2]
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = (0.25 * s, (m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s)
    elif m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        s = math.sqrt(1.0 + m[0][0] - m[1][1] - m[2][2]) * 2
        q = ((m[2][1] - m[1][2]) / s, 0.25 * s, (m[0][1] + m[1][0]) / s, (m[0][2] + m[2][0]) / s)
    elif m[1][1] > m[2][2]:
        s = math.sqrt(1.0 + m[1][1] - m[0][0] - m[2][2]) * 2
        q = ((m[0][2] - m[2][0]) / s, (m[0][1] + m[1][0]) / s, 0.25 * s, (m[1][2] + m[2][1]) / s)
    else:
        s = math.sqrt(1.0 + m[2][2] - m[0][0] - m[1][1]) * 2
        q = ((m[1][0] - m[0][1]) / s, (m[0][2] + m[2][0]) / s, (m[1][2] + m[2][1]) / s, 0.25 * s)
    return q_norm(q)


def _rahmen(a, b):
    e1 = norm(a)
    e2 = norm(sub(b, mul(e1, dot(b, e1))))
    return e1, e2, cross(e1, e2)


def q_rahmen(a0, b0, a1, b1):
    """Drehung, die a0 auf a1 bringt und b0 (senkrecht zu a0 genommen) auf b1 (senkrecht zu a1)."""
    f0 = _rahmen(a0, b0)
    f1 = _rahmen(a1, b1)
    m = [[sum(f1[k][i] * f0[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return q_matrix(m)


def q_slerp(a, b, t):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b = tuple(-c for c in b)
        d = -d
    if d > 0.9995:
        return q_norm(tuple(x + (y - x) * t for x, y in zip(a, b)))
    w = math.acos(d)
    s = math.sin(w)
    fa, fb = math.sin((1 - t) * w) / s, math.sin(t * w) / s
    return tuple(fa * x + fb * y for x, y in zip(a, b))


# Transformationen p ↦ q·p + t
def tf(q=EINS, t=(0.0, 0.0, 0.0)):
    return (q, t)


def tf_mal(a, b):
    return (q_mul(a[0], b[0]), add(q_rot(a[0], b[1]), a[1]))


def tf_auf(a, p):
    return add(q_rot(a[0], p), a[1])


def tf_inv(a):
    qi = q_inv(a[0])
    return (qi, mul(q_rot(qi, a[1]), -1.0))


def tf_um(kopf, q):
    """Drehung q um den Punkt kopf."""
    return (q, sub(kopf, q_rot(q, kopf)))


# ==============================================================================
# Rig
# ==============================================================================

class Rig:
    """Knochen auf den Andockpunkten von kunde_normal; dazu Knöchel und Sohlenpunkte aus dem Modell."""

    def __init__(self):
        with open(os.path.join(REPO, "andockpunkte_menschen.json"), encoding="utf-8") as f:
            p = json.load(f)["kunde_normal"]

        def P(k):
            return tuple(p["kunde_normal_" + k])
        import mensch_figuren as mf
        import mensch_geo as mg
        K = mg.Koerper(**mf.FIGUREN["kunde_normal"]()["koerper"])
        fx, fy, fz = K.fuss
        self.auge = P("auge")
        self.kopf = {"becken": P("rumpf"), "taille": P("taille"), "hals": P("kopf"),
                     "schulter_l": P("arm_l"), "ellbogen_l": P("ellbogen_l"),
                     "schulter_r": P("arm_r"), "ellbogen_r": P("ellbogen_r"),
                     "huefte_l": P("bein_l"), "knie_l": P("knie_l"),
                     "huefte_r": P("bein_r"), "knie_r": P("knie_r")}
        knoechel_l = (round(fx, 4), round(fy, 4), round(fz, 4))
        self.knoechel = {"l": knoechel_l, "r": (-knoechel_l[0], knoechel_l[1], knoechel_l[2])}
        self.hand = {"l": P("hand_l"), "r": P("hand_r")}
        scheitel = K.z["scheitel"]
        self.ende = {"becken": P("taille"), "taille": P("kopf"),
                     "hals": (P("kopf")[0], P("kopf")[1], round(scheitel - 0.02, 4)),
                     "schulter_l": P("ellbogen_l"), "ellbogen_l": P("hand_l"),
                     "schulter_r": P("ellbogen_r"), "ellbogen_r": P("hand_r"),
                     "huefte_l": P("knie_l"), "knie_l": knoechel_l,
                     "huefte_r": P("knie_r"), "knie_r": self.knoechel["r"]}
        self.huefte_hoehe = P("rumpf")[2]
        self.sohle = {"l": self._sohle(), "r": None}
        self.sohle["r"] = [(-x, y, z) for x, y, z in self.sohle["l"]]

    def _sohle(self):
        """Ferse, Ballen innen/außen und Spitze des linken Schuhs (Ruhelage, m) aus models_menschen.json."""
        with open(os.path.join(REPO, "models_menschen.json"), encoding="utf-8") as f:
            m = json.load(f)["models"]["kunde_normal_bein_l"]
        g = self.kopf["huefte_l"]
        pts = []
        for t in m["teile"]:
            P = t["pos"]
            pts += [(P[i] / 1000 + g[0], P[i + 1] / 1000 + g[1], P[i + 2] / 1000 + g[2]) for i in range(0, len(P), 3)]
        unten = [q for q in pts if q[2] < 0.004]
        xm = sum(q[0] for q in unten) / len(unten)
        ferse = max(unten, key=lambda q: q[1])
        innen = min((q for q in unten if q[0] < xm), key=lambda q: q[1])
        aussen = min((q for q in unten if q[0] >= xm), key=lambda q: q[1])
        spitze = min(pts, key=lambda q: q[1])
        return [(ferse[0], ferse[1], 0.0), (innen[0], innen[1], 0.0), (aussen[0], aussen[1], 0.0),
                (spitze[0], spitze[1], spitze[2])]


# ==============================================================================
# Pose lösen
# ==============================================================================

def _ik(rig, D_eltern, wurzel, gelenk, ende, ziel, pol, vorz, richtung, grenze):
    """Zwei-Knochen-IK mit Scharnier um X. ziel/pol im Armature-Raum. vorz: Vorzeichen der Beugung um X
    (+1 Knie, −1 Ellbogen); richtung: +1, wenn das Gelenk beim Beugen nach vorn zeigt (Knie), −1 (Ellbogen).
    Gibt (L der Wurzel, L des Gelenks, Beugung in Grad) zurück."""
    Di = tf_inv(D_eltern)
    z = tf_auf(Di, ziel)
    pol = q_rot(Di[0], pol)
    d = laenge(sub(z, wurzel))

    def spitze(w):
        return add(gelenk, q_rot(q_achse(X, vorz * w), sub(ende, gelenk)))

    def abstand(w):
        return laenge(sub(spitze(w), wurzel))
    if d >= abstand(0.0):
        w = 0.0
    elif d <= abstand(grenze):
        w = grenze
    else:
        lo, hi = 0.0, grenze
        for _ in range(40):
            mi = (lo + hi) / 2
            if abstand(mi) > d:
                lo = mi
            else:
                hi = mi
        w = (lo + hi) / 2
    v0 = sub(spitze(w), wurzel)
    v1 = sub(z, wurzel)
    f0 = mul(cross(norm(v0), X), richtung)
    q = q_rahmen(v0, f0, v1, pol)
    return q, q_achse(X, vorz * w), w


def loesen(rig, pose):
    """pose → ({kanal: Quaternion bzw. becken_pos}, {knochen: Deformation D}).

    pose-Schlüssel:
      becken_pos (x, y, z) m; becken, taille, hals: Euler (Grad) oder Quaternion
      fuss_l/fuss_r: Zielpunkt des Knöchels; knie_pol_l/_r: Richtung, in die das Knie zeigt (Standard vorn)
      huefte_l/_r, knie_l/_r: direkt (Euler bzw. Grad), wenn kein fuss_ angegeben ist
      hand_l/hand_r: Zielpunkt der Faustmitte; hand_raum_l/_r: "welt" (Standard), "taille" oder "hals" –
        dann ist der Punkt in Ruhelage-Koordinaten des Rumpfs bzw. Kopfs angegeben und bewegt sich mit ihm;
        ellbogen_pol_l/_r: Richtung des Ellbogens; arm_gewicht_l/_r: 0 … 1 Mischung mit der Ruhelage
      schulter_l/_r: Euler (Grad, direkt) oder schulter_vor_l/_r (Grad nach vorn); ellbogen_l/_r: Grad Beugung
    """
    L = {}
    bp = tuple(pose.get("becken_pos", (0.0, 0.0, 0.0)))
    L["becken"] = q_euler(pose.get("becken"))
    L["taille"] = q_euler(pose.get("taille"))
    L["hals"] = q_euler(pose.get("hals"))
    D = {}
    D["becken"] = tf_mal(tf(EINS, bp), tf_um(rig.kopf["becken"], L["becken"]))
    D["taille"] = tf_mal(D["becken"], tf_um(rig.kopf["taille"], L["taille"]))
    D["hals"] = tf_mal(D["taille"], tf_um(rig.kopf["hals"], L["hals"]))
    info = {}
    for s in ("l", "r"):
        sg = 1.0 if s == "l" else -1.0
        hu, kn = "huefte_" + s, "knie_" + s
        if pose.get("fuss_" + s) is not None:
            pol = pose.get("knie_pol_" + s, (0.0, -1.0, 0.0))
            L[hu], L[kn], w = _ik(rig, D["becken"], rig.kopf[hu], rig.kopf[kn], rig.ende[kn], pose["fuss_" + s],
                                  pol, 1.0, 1.0, 150.0)
            info["knie_" + s] = w
        else:
            L[hu] = q_euler(pose.get(hu))
            L[kn] = q_achse(X, pose.get(kn, 0.0))
        D[hu] = tf_mal(D["becken"], tf_um(rig.kopf[hu], L[hu]))
        D[kn] = tf_mal(D[hu], tf_um(rig.kopf[kn], L[kn]))
        sch, ell = "schulter_" + s, "ellbogen_" + s
        # direkte Armhaltung (auch Ausgangspunkt, wenn eine Hand-IK mit Gewicht < 1 dazugemischt wird)
        if pose.get("schulter_vor_" + s) is not None:
            qs_d = q_achse(X, -pose["schulter_vor_" + s])
            if pose.get("schulter_seite_" + s):
                qs_d = q_mul(q_achse(Y, -sg * pose["schulter_seite_" + s]), qs_d)
        else:
            qs_d = q_euler(pose.get(sch))
        qe_d = q_achse(X, -pose.get(ell, 0.0))
        if pose.get("hand_" + s) is not None:
            ziel = pose["hand_" + s]
            raum = pose.get("hand_raum_" + s, "welt")
            if raum == "taille":
                ziel = tf_auf(D["taille"], ziel)
            elif raum == "hals":
                ziel = tf_auf(D["hals"], ziel)
            pol = pose.get("ellbogen_pol_" + s, (0.5 * sg, 0.6, -1.0))
            pol = q_rot(D["taille"][0], pol) if raum != "welt" else pol
            qs, qe, w = _ik(rig, D["taille"], rig.kopf[sch], rig.kopf[ell], rig.ende[ell], ziel, pol,
                            -1.0, -1.0, 150.0)
            info["ellbogen_" + s] = w
            gw = pose.get("arm_gewicht_" + s, 1.0)
            if gw < 1.0:
                qs = q_slerp(qs_d, qs, gw)
                qe = q_slerp(qe_d, qe, gw)
        else:
            qs, qe = qs_d, qe_d
        L[sch], L[ell] = qs, qe
        D[sch] = tf_mal(D["taille"], tf_um(rig.kopf[sch], L[sch]))
        D[ell] = tf_mal(D[sch], tf_um(rig.kopf[ell], L[ell]))
    erg = {k: L[k] for k in KNOCHEN}
    erg["becken_pos"] = bp
    return erg, D, info


def sohle_welt(rig, D, s):
    return [tf_auf(D["knie_" + s], p) for p in rig.sohle[s]]


def fuss_stand(rig, pose, s, boden_y, boden_z=0.0, frei=None):
    """Knöchelziel so suchen, dass der Fuß am Boden steht, ohne zu rutschen: der tiefste Sohlenpunkt liegt auf
    boden_z und genau dort, wo er in Ruhelage läge, wenn der Fuß um boden_y verschoben ist (Abrollen über Ferse
    oder Ballen). Der Fuß hängt starr am Unterschenkel, darum wird die Höhe per Intervallsuche bestimmt (eine
    einfache Iteration schaukelt sich auf: Knöchel höher → Knie beugt → Spitze sinkt).
    frei: statt Bodenkontakt nur Mindesthöhe des tiefsten Punkts (Schwungbein, Sprung)."""
    a = list(pose["fuss_" + s])

    def tiefst(y, z):
        pose["fuss_" + s] = (a[0], y, z)
        _, D, _ = loesen(rig, pose)
        pts = sohle_welt(rig, D, s)
        k = min(range(len(pts)), key=lambda i: pts[i][2])
        return pts[k], k

    if frei is not None:
        p, _ = tiefst(a[1], a[2])
        if p[2] < frei:
            lo, hi = a[2], a[2] + 0.30
            for _ in range(30):
                mi = (lo + hi) / 2
                if tiefst(a[1], mi)[0][2] < frei:
                    lo = mi
                else:
                    hi = mi
            a[2] = hi
        pose["fuss_" + s] = tuple(a)
        return pose
    y, z = a[1], a[2]
    for _ in range(4):
        lo, hi = z - 0.06, z + 0.25
        g_lo = tiefst(y, lo)[0][2] - boden_z
        g_hi = tiefst(y, hi)[0][2] - boden_z
        if g_lo >= 0:
            z = lo                      # Bein zu kurz: so tief wie möglich
        elif g_hi <= 0:
            z = hi
        else:
            for _ in range(32):
                mi = (lo + hi) / 2
                if tiefst(y, mi)[0][2] - boden_z < 0:
                    lo = mi
                else:
                    hi = mi
            z = (lo + hi) / 2
        p, k = tiefst(y, z)
        dy = rig.sohle[s][k][1] + boden_y - p[1]
        if abs(dy) < 2e-5:
            break
        y += dy
    pose["fuss_" + s] = (a[0], y, z)
    return pose


# ==============================================================================
# Schlüsselspuren
# ==============================================================================

class Spur:
    """Werte über die Zeit aus Schlüsseln [(t, wert), …]; wert ist eine Zahl oder ein Tupel. Zwischen den
    Schlüsseln Catmull-Rom; mit periode läuft die Spur im Kreis, sonst bleibt sie an den Enden stehen."""

    def __init__(self, schluessel, periode=None):
        self.k = sorted(schluessel, key=lambda x: x[0])
        self.p = periode

    def _wert(self, i):
        n = len(self.k)
        if self.p:
            t, v = self.k[i % n]
            return t + self.p * (i // n), v
        t, v = self.k[klemm(i, 0, n - 1)]
        return t, v

    def __call__(self, t):
        n = len(self.k)
        if n == 1:
            return self.k[0][1]
        if self.p:
            t = t % self.p
            if t < self.k[0][0]:
                t += self.p
            i = max(j for j in range(n) if self.k[j][0] <= t) if t >= self.k[0][0] else -1
        else:
            if t <= self.k[0][0]:
                return self.k[0][1]
            if t >= self.k[-1][0]:
                return self.k[-1][1]
            i = max(j for j in range(n) if self.k[j][0] <= t)
        t0, v0 = self._wert(i)
        t1, v1 = self._wert(i + 1)
        tm, vm = self._wert(i - 1)
        t2, v2 = self._wert(i + 2)
        h = t1 - t0
        u = (t - t0) / h if h > 0 else 0.0
        einzel = isinstance(v0, (int, float))
        a = (v0,) if einzel else v0
        b = (v1,) if einzel else v1
        am = (vm,) if einzel else vm
        b2 = (v2,) if einzel else v2
        offen_a = not self.p and i == 0
        offen_b = not self.p and i + 1 == n - 1
        out = []
        for j in range(len(a)):
            m0 = 0.0 if offen_a or t1 == tm else (b[j] - am[j]) / (t1 - tm) * h
            m1 = 0.0 if offen_b or t2 == t0 else (b2[j] - a[j]) / (t2 - t0) * h
            u2, u3 = u * u, u * u * u
            out.append((2 * u3 - 3 * u2 + 1) * a[j] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * b[j]
                       + (u3 - u2) * m1)
        return out[0] if einzel else tuple(out)


def sinus(t, periode, phase=0.0):
    return math.sin(2 * math.pi * (t / periode + phase))


def kosinus(t, periode, phase=0.0):
    return math.cos(2 * math.pi * (t / periode + phase))


# ==============================================================================
# Gehen und Rennen
# ==============================================================================

GANGARTEN = {
    #             v m/s  Bilder fps  Stand  Becken tief/±  Becken drehen/kippen/seite  Rumpf  Arm ±  Ellbogen  Hub
    "gehen_langsam": dict(v=0.95, n=38, fps=30, stand=0.64, tief=0.022, hub=0.010, dreh=3.0, kipp=3.0, seite=0.022,
                          vor=1.5, arm=11.0, ell=14.0, ell_hub=8.0, fuss_hub=0.07, spur=0.060, kopf_ab=3.0),
    "gehen": dict(v=1.40, n=30, fps=30, stand=0.61, tief=0.030, hub=0.013, dreh=4.5, kipp=4.0, seite=0.020,
                  vor=2.5, arm=16.0, ell=17.0, ell_hub=12.0, fuss_hub=0.085, spur=0.055, kopf_ab=2.0),
    "gehen_eilig": dict(v=1.90, n=26, fps=30, stand=0.59, tief=0.038, hub=0.016, dreh=6.0, kipp=4.5, seite=0.016,
                        vor=5.0, arm=24.0, ell=30.0, ell_hub=18.0, fuss_hub=0.10, spur=0.050, kopf_ab=2.0),
    "rennen": dict(v=3.80, n=21, fps=30, stand=0.37, tief=0.060, hub=0.035, dreh=5.0, kipp=5.0, seite=0.012,
                   vor=9.0, arm=30.0, ell=82.0, ell_hub=12.0, fuss_hub=0.26, spur=0.035, kopf_ab=4.0, lauf=True),
}

# Höhe des Schwungfußes über seiner Grundbahn (0 … 1) über dem Anteil der Schwungphase
FUSS_HUB = Spur([(0.0, 0.0), (0.18, 0.75), (0.32, 1.0), (0.55, 0.45), (0.80, 0.18), (1.0, 0.0)])
FUSS_HUB_LAUF = Spur([(0.0, 0.0), (0.25, 0.80), (0.45, 1.0), (0.70, 0.55), (0.88, 0.15), (1.0, 0.0)])


class Gang:
    """Gang- oder Laufzyklus auf der Stelle. Bild 0 = linker Fersenauftritt."""

    def __init__(self, rig, name):
        self.rig = rig
        self.p = dict(GANGARTEN[name])
        p = self.p
        self.n = p["n"]
        self.fps = p["fps"]
        self.T = self.n / self.fps
        self.schritt = p["v"] * self.T                 # Meter pro Zyklus (zwei Schritte)
        self.lauf = p.get("lauf", False)
        self._berechnen()

    def becken(self, phi):
        p = self.p
        korr = self._korr(phi)
        if self.lauf:
            # tiefster Punkt mitten im Stand (phi ≈ stand/2), höchster in der Flugphase
            z = -p["tief"] - p["hub"] * math.cos(4 * math.pi * (phi - p["stand"] / 2))
        else:
            # tiefster Punkt im Doppelstand (phi = 0 und 0,5), höchster mitten im Einbeinstand
            z = -p["tief"] - p["hub"] * math.cos(4 * math.pi * phi)
        x = p["seite"] * math.sin(2 * math.pi * (phi - 0.02))
        # Drehung: beim linken Auftritt ist die linke Hüfte vorn (+X nach −Y = negative Drehung um Z)
        dreh = -p["dreh"] * math.cos(2 * math.pi * phi)
        # Kippen: das Becken sinkt auf der Seite des Schwungbeins (links im rechten Stand)
        kipp = -p["kipp"] * math.sin(2 * math.pi * (phi - 0.05))
        vor = p["vor"] * 0.5 + 1.2 * math.cos(4 * math.pi * (phi - 0.1))
        return (x, 0.0, z - korr), (vor, kipp, dreh)

    def _korr(self, phi):
        """zusätzliches Absenken des Beckens (aus _berechnen), periodisch zwischen den Bildern interpoliert."""
        k = getattr(self, "korrektur", None)
        if not k:
            return 0.0
        f = phi * self.n
        i = int(math.floor(f)) % self.n
        u = f - math.floor(f)
        return k[i] * (1 - u) + k[(i + 1) % self.n] * u

    def _bahn_stand(self, s, phi):
        """Bodenlage des Fußes (Verschiebung in y) im Stand."""
        p = self.p
        S = self.schritt
        y0 = -S * p["stand"] / 2 + (0.035 if not self.lauf else 0.10)
        return y0 + S * phi

    def _pose_basis(self, phi):
        p = self.p
        bp, be = self.becken(phi)
        pose = {"becken_pos": bp, "becken": be}
        # Rumpf dreht gegen das Becken, Schultern bleiben waagerecht
        pose["taille"] = (p["vor"] * 0.6 + 0.6 * math.cos(4 * math.pi * phi),
                          -be[1] * 0.75,
                          -be[2] * 1.6 + (-2.0 * math.cos(2 * math.pi * phi) if self.lauf else 0.0))
        # Kopf schaut geradeaus
        tz = be[2] + pose["taille"][2]
        pose["hals"] = (-(be[0] + pose["taille"][0]) + p["kopf_ab"], -(be[1] + pose["taille"][1]) * 0.8, -tz * 0.9)
        # Arme pendeln gegen die Beine (linker Arm vorn, wenn das rechte Bein vorn ist)
        for s, ph in (("l", 0.0), ("r", 0.5)):
            c = math.cos(2 * math.pi * (phi + ph - 0.04))
            vor = -p["arm"] * c + (2.0 if not self.lauf else 8.0)
            pose["schulter_vor_" + s] = vor
            pose["schulter_seite_" + s] = 1.5 if not self.lauf else 4.0
            pose["ellbogen_" + s] = p["ell"] + p["ell_hub"] * max(0.0, -c) - 2.0 * min(0.0, -c)
        return pose

    def _phase(self, i, s):
        return (i / self.n - (0.0 if s == "l" else 0.5)) % 1.0

    def _berechnen(self):
        """Standphasen lösen; wo ein Standfuß den Boden nicht erreicht (Bein schon gestreckt), das Becken dort
        weich absenken und neu lösen."""
        n = self.n
        self.korrektur = [0.0] * n
        for _ in range(4):
            luft = self._stand_loesen()
            if max(luft) < 0.0008:
                break
            neu = list(self.korrektur)
            for i in range(n):
                if luft[i] > 0.0:
                    for d in range(-3, 4):
                        w = 0.5 + 0.5 * math.cos(math.pi * d / 4)
                        j = (i + d) % n
                        neu[j] = max(neu[j], self.korrektur[j] + 1.15 * luft[i] * w)
            self.korrektur = neu
        self._schwung()

    def _stand_loesen(self):
        rig, p = self.rig, self.p
        n = self.n
        stand = {"l": [None] * n, "r": [None] * n}
        luft = [0.0] * n
        # 1. Standphase: Knöchel so, dass der Fuß ohne Rutschen über Ferse und Ballen abrollt
        for i in range(n):
            pose = self._pose_basis(i / n)
            for s in ("l", "r"):
                ps = self._phase(i, s)
                if ps < p["stand"]:
                    sg = 1.0 if s == "l" else -1.0
                    by = self._bahn_stand(s, ps)
                    a0 = rig.knoechel[s]
                    pose["fuss_" + s] = (sg * p["spur"], a0[1] + by, a0[2])
                    fuss_stand(rig, pose, s, by)
                    stand[s][i] = pose["fuss_" + s]
                    _, D, _ = loesen(rig, pose)
                    luft[i] = max(luft[i], min(q[2] for q in sohle_welt(rig, D, s)))
        self.stand = stand
        return luft

    def _schwung(self):
        rig, p = self.rig, self.p
        n = self.n
        stand = self.stand
        # 2. Schwungphase: vom letzten Standbild zum ersten, Min-Jerk in y, Hub in z, Mindestabstand zum Boden
        self.bilder = []
        sw = 1.0 - p["stand"]
        for i in range(n):
            pose = self._pose_basis(i / n)
            for s in ("l", "r"):
                if stand[s][i] is not None:
                    pose["fuss_" + s] = stand[s][i]
                    continue
                st = [j for j in range(n) if stand[s][j] is not None]
                i_ab = max(st, key=lambda j: self._phase(j, s))
                i_an = min(st, key=lambda j: self._phase(j, s))
                u = (self._phase(i, s) - p["stand"]) / sw
                u_ab = (self._phase(i_ab, s) - p["stand"]) / sw
                u_an = 1.0 + self._phase(i_an, s) / sw
                t = (u - u_ab) / (u_an - u_ab)
                a_ab, a_an = stand[s][i_ab], stand[s][i_an]
                hub = (FUSS_HUB_LAUF if self.lauf else FUSS_HUB)(u)
                y = mix(a_ab[1], a_an[1], minruck(t))
                z = mix(a_ab[2], a_an[2], weich(t)) + p["fuss_hub"] * hub
                x = mix(a_ab[0], a_an[0], t) + (1.0 if s == "l" else -1.0) * 0.008 * math.sin(math.pi * t)
                pose["fuss_" + s] = (x, y, z)
                fuss_stand(rig, pose, s, 0.0, frei=0.012 if not self.lauf else 0.03)
            self.bilder.append(pose)

    def pose(self, i):
        return dict(self.bilder[i % self.n])


# ==============================================================================
# Stehen, Sitzen und Gesten
# ==============================================================================

def _stehen_fuesse(rig, pose, dz=0.0, kontakt=False):
    """Beide Füße an ihrer Ruhestelle. Ohne kontakt bleibt der Knöchel genau dort (kleine Kniebeugen, der Fuß
    kippt kaum); mit kontakt steht der Fuß auf dem Boden und hebt dafür, wenn nötig, die Ferse (Hocke);
    dz > 0: in der Luft, tiefster Sohlenpunkt mindestens dz über dem Boden."""
    for s in ("l", "r"):
        a = rig.knoechel[s]
        pose["fuss_" + s] = (a[0], a[1], a[2] + dz)
    if dz > 0.0:
        for s in ("l", "r"):
            fuss_stand(rig, pose, s, 0.0, frei=dz)
    elif kontakt:
        for s in ("l", "r"):
            fuss_stand(rig, pose, s, 0.0)
    return pose


SITZ_HOEHE = 0.46
SITZ_HUEFTE = 0.088          # Hüftgelenk über der Sitzfläche


def _sitzen_basis(rig, t, periode):
    dz = SITZ_HOEHE + SITZ_HUEFTE - rig.huefte_hoehe
    pose = {"becken_pos": (0.0, 0.0, dz), "becken": (-9.0, 0.0, 0.0),
            "taille": (9.0 + 0.7 * sinus(t, periode / 2), 0.0, 0.0),
            "hals": (2.0, 0.0, 0.0)}
    for s in ("l", "r"):
        sg = 1.0 if s == "l" else -1.0
        a = rig.knoechel[s]
        pose["fuss_" + s] = (a[0] + sg * 0.012, a[1] - 0.43, a[2])
        pose["knie_pol_" + s] = (sg * 0.10, -1.0, 0.25)
    return pose


def anim_stehen(rig, t):
    P = 5.0
    w = sinus(t, P)
    pose = {"becken_pos": (0.014 * w, 0.0, -0.0012 - 0.0016 * (1 - kosinus(t, P / 2)) / 2),
            "becken": (1.0, -2.0 * w, 1.5 * sinus(t, P, 0.08)),
            "taille": (0.8 + 0.5 * sinus(t, P / 2), 1.4 * w, -1.0 * sinus(t, P, 0.08)),
            "hals": (-1.6 + 1.2 * sinus(t, P / 2, 0.2), 0.5 * w, 4.0 * sinus(t, P, 0.3))}
    for s, ph in (("l", 0.0), ("r", 0.37)):
        pose["schulter_vor_" + s] = 2.0 + 1.5 * sinus(t, P, ph)
        pose["ellbogen_" + s] = 9.0 + 2.0 * sinus(t, P / 2, ph)
    return _stehen_fuesse(rig, pose)


def anim_warten(rig, t):
    P = 6.0
    bx = Spur([(0.0, -0.028), (1.5, -0.034), (3.0, -0.022), (4.5, -0.032)], P)(t)
    hz = Spur([(0.0, 0.0), (1.2, 2.0), (1.8, 32.0), (2.5, 28.0), (3.0, 4.0), (3.9, 2.0), (4.5, -30.0), (5.3, -26.0),
               (5.8, -2.0)], P)(t)
    uhr = Spur([(0.0, 0.0), (2.8, 0.0), (3.25, 1.0), (3.95, 1.0), (4.45, 0.0)], P)(t)
    hx = Spur([(0.0, -1.0), (2.8, -1.0), (3.3, 24.0), (3.9, 24.0), (4.4, -1.0)], P)(t)
    pose = {"becken_pos": (bx, 0.0, -0.008),
            "becken": (1.0, 3.2, -2.0 + 1.0 * sinus(t, P)),
            "taille": (1.5 + 0.6 * sinus(t, P / 3) + 3.0 * uhr, -2.2, 2.0 + 0.3 * hz),
            "hals": (hx, 0.8, 0.7 * hz)}
    for s in ("l", "r"):
        pose["schulter_vor_" + s] = 3.0
        pose["ellbogen_" + s] = 10.0
    if uhr > 0.0:
        pose["hand_l"] = (-0.01, -0.27, 1.23)
        pose["hand_raum_l"] = "taille"
        pose["ellbogen_pol_l"] = (1.0, 0.2, -0.6)
        pose["arm_gewicht_l"] = weich(uhr)
    return _stehen_fuesse(rig, pose)


def anim_sitzen(rig, t):
    P = 4.0
    pose = _sitzen_basis(rig, t, P)
    pose["hals"] = (2.0 + 1.0 * sinus(t, P / 2, 0.3), 0.0, 6.0 * sinus(t, P))
    for s in ("l", "r"):
        sg = 1.0 if s == "l" else -1.0
        pose["hand_" + s] = (sg * 0.135, -0.25, 0.64 + 0.003 * sinus(t, P / 2))
        pose["ellbogen_pol_" + s] = (sg * 0.7, 0.8, -0.4)
    return pose


def anim_tippen(rig, t):
    P = 3.0
    pose = _sitzen_basis(rig, t, P)
    pose["taille"] = (13.0 + 0.5 * sinus(t, P / 2), 0.0, 0.0)
    pose["hals"] = (4.0 + 1.5 * sinus(t, P), 0.0, 2.0 * sinus(t, P, 0.25))
    # Tippen in Schüben: kurze Pause bei 2,1–2,6 s
    aktiv = Spur([(0.0, 1.0), (2.0, 1.0), (2.2, 0.15), (2.55, 0.15), (2.8, 1.0)], P)(t)
    for s, ph in (("l", 0.0), ("r", 0.5)):
        sg = 1.0 if s == "l" else -1.0
        tip = max(0.0, sinus(t, P / 14, ph)) ** 2 * 0.010 * aktiv
        seit = 0.010 * sinus(t, P / 3, ph) * aktiv
        pose["hand_" + s] = (sg * 0.125 + seit, -0.44, 0.775 + tip)
        pose["ellbogen_pol_" + s] = (sg * 0.6, 0.8, -1.0)
    return pose


def anim_winken(rig, t):
    P = 1.2
    w = sinus(t, P / 3)
    pose = {"taille": (-1.0, 2.5, -3.0), "hals": (0.0, 3.0 + 1.0 * w, 2.0 + 0.6 * w)}
    pose["hand_r"] = (-0.36 - 0.085 * w, -0.07, 1.74 - 0.018 * abs(w))
    pose["hand_raum_r"] = "taille"
    pose["ellbogen_pol_r"] = (-1.0, 0.1, -1.3)
    return pose


def anim_telefonieren(rig, t):
    P = 4.0
    nick = Spur([(0.0, 0.0), (0.7, 3.0), (1.0, -1.0), (1.3, 2.5), (1.6, 0.0), (2.6, 0.0), (3.0, 4.0), (3.4, 0.0)], P)(t)
    pose = {"taille": (1.0 + 0.4 * sinus(t, P / 2), -1.5, -3.0 + 1.5 * sinus(t, P)),
            "hals": (2.0 + nick, -7.0 + 1.0 * sinus(t, P / 2), 4.0 * sinus(t, P, 0.1))}
    # Faust mit Handy am rechten Ohr: im Kopfraum, bewegt sich mit dem Kopf
    k = rig.kopf["hals"]
    pose["hand_r"] = (-0.112, k[1] - 0.012, rig.auge[2] - 0.050)
    pose["hand_raum_r"] = "hals"
    pose["ellbogen_pol_r"] = (-0.3, -0.8, -0.8)
    return pose


def anim_tragen(rig, t):
    P = 32 / 30.0
    w = kosinus(t, P / 2)
    pose = {}
    for s in ("l", "r"):
        sg = 1.0 if s == "l" else -1.0
        pose["hand_" + s] = (sg * 0.205, -0.27, 1.09 - 0.008 * w)
        pose["hand_raum_" + s] = "taille"
        pose["ellbogen_pol_" + s] = (sg * 0.5, 1.0, -0.6)
    return pose


def anim_ruehren(rig, t):
    P = 1.0
    pose = {"taille": (6.0, 0.0, 2.0), "hals": (17.0 + 1.0 * sinus(t, P / 2), 0.0, 0.0)}
    pose["hand_l"] = (0.115, -0.32, 1.03)
    pose["ellbogen_pol_l"] = (0.6, 0.6, -1.0)
    c = (-0.025, -0.34, 1.10)
    pose["hand_r"] = (c[0] + 0.055 * kosinus(t, P), c[1] + 0.045 * sinus(t, P), c[2] + 0.008 * sinus(t, P / 2))
    pose["ellbogen_pol_r"] = (-1.0, 0.6, -0.8)
    for s in ("l", "r"):
        pose["hand_raum_" + s] = "taille"
    return pose


def anim_streuen(rig, t):
    P = 40 / 30.0
    schuetteln = max(0.0, sinus(t, P / 4)) ** 1.5
    pose = {"taille": (5.0, 0.0, 1.0), "hals": (20.0, 0.0, 2.0 * sinus(t, P))}
    pose["hand_r"] = (-0.04 + 0.05 * sinus(t, P), -0.40, 1.12 + 0.025 * schuetteln)
    pose["hand_raum_r"] = "taille"
    pose["ellbogen_pol_r"] = (-1.0, 0.4, -0.7)
    return pose


def _arm_einmal(rig, t, schluessel, pol_schluessel=None, s="r", raum="taille"):
    """Ein Arm von der Ruhelage zu Zielpunkten und zurück: schluessel [(t, (x, y, z), gewicht)]."""
    ziel = Spur([(a, p) for a, p, _ in schluessel])(t)
    gw = Spur([(a, g) for a, _, g in schluessel])(t)
    pose = {"hand_" + s: ziel, "hand_raum_" + s: raum, "arm_gewicht_" + s: klemm(gw)}
    if pol_schluessel:
        pose["ellbogen_pol_" + s] = Spur(pol_schluessel)(t)
    else:
        pose["ellbogen_pol_" + s] = ((1.0 if s == "l" else -1.0) * 0.8, 0.7, -0.9)
    return pose


def anim_giessen(rig, t):
    pose = _arm_einmal(rig, t, [(0.0, (-0.21, -0.06, 0.82), 0.0), (0.42, (-0.10, -0.43, 1.12), 1.0),
                                (0.62, (-0.07, -0.46, 1.10), 1.0), (1.00, (-0.03, -0.47, 1.07), 1.0),
                                (1.18, (-0.08, -0.43, 1.12), 1.0), (1.50, (-0.21, -0.06, 0.82), 0.0)],
                       [(0.0, (-0.8, 0.7, -0.9)), (0.42, (-0.9, 0.5, -0.7)), (0.62, (-1.0, 0.1, 0.1)),
                        (1.00, (-1.0, -0.1, 0.5)), (1.18, (-0.9, 0.4, -0.6)), (1.5, (-0.8, 0.7, -0.9))])
    pose["taille"] = Spur([(0.0, (0.0, 0.0, 0.0)), (0.42, (6.0, 0.0, 3.0)), (1.1, (7.0, 0.0, 4.0)),
                           (1.5, (0.0, 0.0, 0.0))])(t)
    pose["hals"] = Spur([(0.0, (0.0, 0.0, 0.0)), (0.42, (14.0, 0.0, -2.0)), (1.1, (16.0, 0.0, -2.0)),
                         (1.5, (0.0, 0.0, 0.0))])(t)
    return pose


def anim_reichen(rig, t):
    pose = _arm_einmal(rig, t, [(0.0, (-0.21, -0.06, 0.82), 0.0), (0.45, (-0.07, -0.46, 1.18), 1.0),
                                (0.78, (-0.07, -0.47, 1.18), 1.0), (1.20, (-0.21, -0.06, 0.82), 0.0)])
    pose["taille"] = Spur([(0.0, (0.0, 0.0, 0.0)), (0.45, (5.0, 0.0, 3.0)), (0.78, (5.0, 0.0, 3.0)),
                           (1.2, (0.0, 0.0, 0.0))])(t)
    pose["hals"] = Spur([(0.0, (0.0, 0.0, 0.0)), (0.4, (7.0, 0.0, -1.0)), (0.8, (4.0, 0.0, 0.0)),
                         (1.2, (0.0, 0.0, 0.0))])(t)
    return pose


def anim_nehmen(rig, t):
    pose = _arm_einmal(rig, t, [(0.0, (-0.21, -0.06, 0.82), 0.0), (0.40, (-0.06, -0.49, 1.12), 1.0),
                                (0.56, (-0.06, -0.48, 1.09), 1.0), (0.88, (-0.15, -0.24, 1.04), 1.0),
                                (1.20, (-0.21, -0.06, 0.82), 0.0)])
    pose["taille"] = Spur([(0.0, (0.0, 0.0, 0.0)), (0.40, (8.0, 0.0, 3.0)), (0.6, (6.0, 0.0, 2.0)),
                           (1.2, (0.0, 0.0, 0.0))])(t)
    pose["hals"] = Spur([(0.0, (0.0, 0.0, 0.0)), (0.35, (12.0, 0.0, -1.0)), (0.7, (8.0, 0.0, 0.0)),
                         (1.2, (0.0, 0.0, 0.0))])(t)
    return pose


def anim_bezahlen(rig, t):
    pose = _arm_einmal(rig, t, [(0.0, (-0.21, -0.06, 0.82), 0.0), (0.45, (-0.145, -0.105, 0.885), 1.0),
                                (0.68, (-0.145, -0.10, 0.895), 1.0), (1.15, (-0.06, -0.44, 1.10), 1.0),
                                (1.60, (-0.06, -0.45, 1.10), 1.0), (2.20, (-0.21, -0.06, 0.82), 0.0)],
                       [(0.0, (-0.8, 0.7, -0.9)), (0.45, (-1.0, 0.9, -0.2)), (0.68, (-1.0, 0.9, -0.2)),
                        (1.15, (-0.8, 0.6, -0.9)), (2.2, (-0.8, 0.7, -0.9))])
    pose["taille"] = Spur([(0.0, (0.0, 0.0, 0.0)), (0.45, (5.0, -3.0, -4.0)), (0.68, (5.0, -3.0, -4.0)),
                           (1.15, (5.0, 0.0, 3.0)), (1.6, (5.0, 0.0, 3.0)), (2.2, (0.0, 0.0, 0.0))])(t)
    pose["hals"] = Spur([(0.0, (0.0, 0.0, 0.0)), (0.45, (22.0, -3.0, -10.0)), (0.7, (20.0, -3.0, -8.0)),
                         (1.15, (6.0, 0.0, 0.0)), (1.6, (6.0, 0.0, 0.0)), (1.8, (9.0, 0.0, 0.0)),
                         (2.2, (0.0, 0.0, 0.0))])(t)
    return pose


def anim_jubeln(rig, t):
    bz = Spur([(0.0, 0.0), (0.22, -0.085), (0.40, -0.01), (0.56, 0.095), (0.72, 0.0), (0.86, -0.065),
               (1.05, -0.015), (1.30, -0.025), (1.50, -0.012), (1.90, 0.0)])(t)
    pose = {"becken_pos": (0.0, 0.0, bz),
            "becken": Spur([(0.0, (0.0, 0.0, 0.0)), (0.22, (14.0, 0.0, 0.0)), (0.45, (-2.0, 0.0, 0.0)),
                            (0.86, (10.0, 0.0, 0.0)), (1.1, (0.0, 0.0, 0.0)), (1.9, (0.0, 0.0, 0.0))])(t),
            "taille": Spur([(0.0, (0.0, 0.0, 0.0)), (0.22, (6.0, 0.0, 0.0)), (0.5, (-7.0, 0.0, 0.0)),
                            (1.2, (-5.0, 0.0, 0.0)), (1.6, (-3.0, 0.0, 0.0)), (1.9, (0.0, 0.0, 0.0))])(t),
            "hals": Spur([(0.0, (0.0, 0.0, 0.0)), (0.22, (-6.0, 0.0, 0.0)), (0.5, (-14.0, 0.0, 0.0)),
                          (1.2, (-10.0, 0.0, 4.0)), (1.6, (-6.0, 0.0, -4.0)), (1.9, (0.0, 0.0, 0.0))])(t)}
    oben = 1.0
    for s in ("l", "r"):
        sg = 1.0 if s == "l" else -1.0
        arm = _arm_einmal(rig, t, [(0.0, (sg * 0.21, -0.06, 0.82), 0.0), (0.22, (sg * 0.23, 0.07, 0.84), 0.5),
                                   (0.50, (sg * 0.25, -0.07, 1.99), oben), (1.00, (sg * 0.23, -0.06, 1.96), oben),
                                   (1.15, (sg * 0.24, -0.10, 1.78), oben), (1.30, (sg * 0.24, -0.06, 1.98), oben),
                                   (1.45, (sg * 0.24, -0.10, 1.80), oben), (1.62, (sg * 0.23, -0.07, 1.93), oben),
                                   (1.90, (sg * 0.21, -0.06, 0.82), 0.0)],
                          [(0.0, (sg * 0.8, 0.7, -0.9)), (0.22, (sg * 0.5, 0.9, -0.6)), (0.5, (sg * 1.0, 0.3, 0.2)),
                           (1.62, (sg * 1.0, 0.3, 0.2)), (1.9, (sg * 0.8, 0.7, -0.9))], s=s)
        pose.update(arm)
    frei = max(0.0, bz - 0.012)
    return _stehen_fuesse(rig, pose, dz=frei, kontakt=True)


def anim_springen(rig, t):
    bz = Spur([(0.0, 0.0), (0.28, -0.16), (0.40, -0.06), (0.47, 0.05), (0.62, 0.27), (0.77, 0.05), (0.86, -0.13),
               (1.10, 0.0)])(t)
    hocke = Spur([(0.0, 0.0), (0.45, 0.0), (0.47, 0.02), (0.62, 0.13), (0.76, 0.03), (0.78, 0.0), (1.1, 0.0)])(t)
    pose = {"becken_pos": (0.0, 0.0, bz),
            "becken": Spur([(0.0, (0.0, 0.0, 0.0)), (0.28, (22.0, 0.0, 0.0)), (0.47, (3.0, 0.0, 0.0)),
                            (0.62, (6.0, 0.0, 0.0)), (0.86, (18.0, 0.0, 0.0)), (1.1, (0.0, 0.0, 0.0))])(t),
            "taille": Spur([(0.0, (0.0, 0.0, 0.0)), (0.28, (10.0, 0.0, 0.0)), (0.47, (-3.0, 0.0, 0.0)),
                            (0.62, (2.0, 0.0, 0.0)), (0.86, (8.0, 0.0, 0.0)), (1.1, (0.0, 0.0, 0.0))])(t),
            "hals": Spur([(0.0, (0.0, 0.0, 0.0)), (0.28, (-14.0, 0.0, 0.0)), (0.47, (-2.0, 0.0, 0.0)),
                          (0.62, (-4.0, 0.0, 0.0)), (0.86, (-12.0, 0.0, 0.0)), (1.1, (0.0, 0.0, 0.0))])(t)}
    vor = Spur([(0.0, 0.0), (0.28, -42.0), (0.40, 10.0), (0.47, 105.0), (0.62, 125.0), (0.78, 60.0),
                (0.86, 25.0), (1.1, 0.0)])(t)
    ell = Spur([(0.0, 0.0), (0.28, 12.0), (0.47, 22.0), (0.62, 28.0), (0.86, 25.0), (1.1, 0.0)])(t)
    for s in ("l", "r"):
        pose["schulter_vor_" + s] = vor
        pose["schulter_seite_" + s] = 4.0
        pose["ellbogen_" + s] = ell
    frei = max(0.0, bz - hocke - 0.01)
    return _stehen_fuesse(rig, pose, dz=frei, kontakt=True)


# ==============================================================================
# Liste
# ==============================================================================

# name: (Funktion, Dauer s, fps, Schleife, Kanäle)
ALLE = ["becken_pos", "becken", "taille", "hals", "huefte_l", "knie_l", "huefte_r", "knie_r",
        "schulter_l", "ellbogen_l", "schulter_r", "ellbogen_r"]
OBEN_R = ["taille", "hals", "schulter_r", "ellbogen_r"]
OBEN = ["taille", "hals", "schulter_l", "ellbogen_l", "schulter_r", "ellbogen_r"]
ARME = ["schulter_l", "ellbogen_l", "schulter_r", "ellbogen_r"]

ANIMATIONEN = {
    "stehen": (anim_stehen, 5.0, 20, True, ALLE),
    "warten": (anim_warten, 6.0, 20, True, ALLE),
    "gehen": ("gang", None, None, True, ALLE),
    "gehen_langsam": ("gang", None, None, True, ALLE),
    "gehen_eilig": ("gang", None, None, True, ALLE),
    "rennen": ("gang", None, None, True, ALLE),
    "springen": (anim_springen, 1.1, 30, False, ALLE),
    "sitzen": (anim_sitzen, 4.0, 20, True, ALLE),
    "tippen": (anim_tippen, 3.0, 20, True, ALLE),
    "winken": (anim_winken, 1.2, 30, True, OBEN_R),
    "telefonieren": (anim_telefonieren, 4.0, 20, True, OBEN_R),
    "tragen": (anim_tragen, 32 / 30.0, 30, True, ARME),
    "ruehren": (anim_ruehren, 1.0, 30, True, OBEN),
    "giessen": (anim_giessen, 1.5, 30, False, OBEN_R),
    "streuen": (anim_streuen, 40 / 30.0, 30, True, OBEN_R),
    "reichen": (anim_reichen, 1.2, 30, False, OBEN_R),
    "nehmen": (anim_nehmen, 1.2, 30, False, OBEN_R),
    "bezahlen": (anim_bezahlen, 2.2, 30, False, OBEN_R),
    "jubeln": (anim_jubeln, 1.9, 30, False, ALLE),
}


def berechnen(rig=None, nur=None):
    """Alle Animationen → {name: {"fps", "schleife", "schritt_m"?, "bilder": [{kanal: wert}], "kanaele", "info"}}."""
    rig = rig or Rig()
    out = {}
    for name, (fn, dauer, fps, schleife, kanaele) in ANIMATIONEN.items():
        if nur and name not in nur:
            continue
        bilder, infos = [], []
        eintrag = {"fps": fps, "schleife": schleife, "kanaele": list(kanaele)}
        if fn == "gang":
            g = Gang(rig, name)
            eintrag["fps"] = g.fps
            eintrag["schritt_m"] = round(g.schritt, 4)
            posen = [g.pose(i) for i in range(g.n)]
        else:
            n = int(round(dauer * fps))
            ts = [i / fps for i in range(n)] if schleife else [i / fps for i in range(n + 1)]
            posen = [fn(rig, t) for t in ts]
        for pose in posen:
            erg, D, info = loesen(rig, pose)
            bilder.append(erg)
            infos.append(info)
        eintrag["bilder"] = bilder
        eintrag["info"] = infos
        out[name] = eintrag
    return out


def stetig(bilder, kanal):
    """Quaternionen ohne Vorzeichensprung (jedes Bild in derselben Halbkugel wie das vorige, Bild 0 mit w ≥ 0)."""
    out = []
    for b in bilder:
        q = q_norm(b[kanal])
        if not out:
            if q[0] < 0:
                q = tuple(-c for c in q)
        elif sum(a * c for a, c in zip(out[-1], q)) < 0:
            q = tuple(-c for c in q)
        out.append(q)
    return out
