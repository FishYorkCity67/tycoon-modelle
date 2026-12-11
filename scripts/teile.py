# -*- coding: utf-8 -*-
"""
Byte Tycoon – gemeinsame Hilfen für mehrere Modell-Dateien (ohne eigene Modelle).

  ellipse_ring   Ring auf Höhe z (vorne und hinten verschieden tief), Ecke 0 vorne
  schlauch       Ringe entlang eines Pfads (Arme, Beine, Kabel, Schläuche)
  flaeche_fn     y = f(x, z) der Vorder- oder Rückseite eines Ring-Lofts, mit seinen Facetten
  aufkleber      flaches Vieleck, das genau auf der Oberfläche eines Ring-Lofts liegt (Löcher, Gesicht)
  platte_auf     erhabene Platte mit Seitenwänden (Taschen, Revers)
  band_auf       Band entlang eines Pfads (Gurte, Kordeln)
  relief         weiche Beule (Kapuze)
  schrift        Großbuchstaben aus Rechtecken (Schilder, Leuchtschrift)

Aufkleber, Platten und Bänder werden an den Kanten der Facetten des Lofts geteilt; jedes Stück liegt
parallel zu seiner Facette (in Y versetzt). So sinkt nichts an den Knicken zwischen den Facetten ein.
"""
import math

from mathutils import Vector

import bau

V = Vector

MIN_KANTE = 0.0008      # kürzere Kanten in Aufklebern werden zusammengelegt
MIN_HOEHE = 0.0008      # dünnere Dreiecke fallen weg (sie würden beim Runden auf mm kippen)


def ellipse_ring(z, a, bv, bh=None, yc=0.0, n=12, xc=0.0, versatz=0.5):
    """Ring auf Höhe z: halbe Breite a, Tiefe nach vorne bv und nach hinten bh (Mitte yc).
    versatz = 0: Ecke 0 genau vorne (−Y); 0,5: vorne liegt eine Fläche."""
    bh = bv if bh is None else bh
    pts = []
    for k in range(n):
        w = math.radians(-90.0 + 360.0 * (k + versatz) / n)
        c, s = math.cos(w), math.sin(w)
        pts.append((xc + a * c, yc + (bv if s < 0 else bh) * s, z))
    return pts


def schlauch(m, pfad, radien, seg, mat, deckel=(False, False), glatt=None, ref=(1.0, 0.0, 0.0), mats=None,
             flach=1.0, spitze=(None, None), versatz=0.5):
    """Rohr mit veränderlichem Radius entlang pfad, Ringe senkrecht zum Pfad.
    flach: Ringe in ref-Richtung gestaucht (<1) oder gestreckt; spitze: (Punkt vor dem ersten Ring,
    Punkt nach dem letzten) für runde Enden; mats: Material pro Abschnitt."""
    P = [V(p) for p in pfad]
    ringe = []
    if spitze[0] is not None:
        ringe.append([tuple(spitze[0])])
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = V(ref).cross(t)
        if n.length < 1e-6:
            n = V((0.0, 1.0, 0.0)).cross(t)
        n.normalize()
        b = t.cross(n)
        r = radien[i]
        ringe.append([tuple(p + r * (b * flach * math.cos(2 * math.pi * (k + versatz) / seg)
                                     + n * math.sin(2 * math.pi * (k + versatz) / seg)))
                      for k in range(seg)])
    if spitze[1] is not None:
        ringe.append([tuple(spitze[1])])
    if mats and spitze[0] is not None:
        mats = [mats[0]] + list(mats)
    m.loft(ringe, mat, deckel=deckel, glatt=glatt, mats=mats)
    return ringe


# ------------------------------------------------------------------------------
# Oberfläche eines Lofts aus waagrechten Ringen
# ------------------------------------------------------------------------------

def _ring_y(pts, x, seite):
    best = None
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        if (a[0] - x) * (b[0] - x) <= 0 and abs(a[0] - b[0]) > 1e-9:
            t = (x - a[0]) / (b[0] - a[0])
            y = a[1] + t * (b[1] - a[1])
            if best is None or (y < best if seite < 0 else y > best):
                best = y
    if best is None:                       # x liegt außerhalb: nächste Ecke
        p = min(pts, key=lambda q: abs(q[0] - x))
        best = p[1]
    return best


def _mittel(pts):
    n = len(pts)
    return V((sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n))


def _loft_dreiecke(ringe, deckel=True):
    """Dreiecke eines Lofts aus waagrechten Ringen, so geteilt wie Blender die Vierecke von huelle teilt
    (Diagonale Ecke 0–2), Normalen nach außen. deckel: die Enden als Fächer dazu (nur für den Strahltest)."""
    rs = sorted([r for r in ringe if len(r) > 2], key=lambda r: _mittel(r).z)
    tris = []
    for r0, r1 in zip(rs, rs[1:]):
        if len(r0) != len(r1):
            continue
        n = len(r0)
        achse = (_mittel(r0) + _mittel(r1)) / 2
        for k in range(n):
            a, b, c, d = r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]
            for t in ((a, b, c), (a, c, d)):
                nrm = (V(t[1]) - V(t[0])).cross(V(t[2]) - V(t[0]))
                if nrm.dot(_mittel(t) - achse) < 0:
                    t = (t[0], t[2], t[1])
                tris.append(t)
    if deckel:
        for r in (rs[0], rs[-1]):
            n = len(r)
            m_ = tuple(_mittel(r))
            for k in range(n):
                tris.append((r[k], r[(k + 1) % n], m_))
    return tris


def _treffer_y(tris, x, z, seite):
    """Strahl entlang Y durch (x, z): vorderster (seite −1) bzw. hinterster (+1) Treffer, sonst None."""
    best = None
    for a, b, c in tris:
        if x < min(a[0], b[0], c[0]) - 1e-9 or x > max(a[0], b[0], c[0]) + 1e-9:
            continue
        if z < min(a[2], b[2], c[2]) - 1e-9 or z > max(a[2], b[2], c[2]) + 1e-9:
            continue
        d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(d) < 1e-14:
            continue
        u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d
        v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d
        if u < -1e-9 or v < -1e-9 or u + v > 1 + 1e-9:
            continue
        y = a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1])
        if best is None or (y < best if seite < 0 else y > best):
            best = y
    return best


def flaeche_y(ringe, x, z, seite=-1, tris=None):
    """Y der Oberfläche eines Lofts aus waagrechten Ringen bei (x, z); seite −1 = vorne, +1 = hinten.
    Genau über einen Strahltest gegen die Dreiecke; außerhalb Näherung über die Ringe."""
    y = _treffer_y(tris if tris is not None else _loft_dreiecke(ringe), x, z, seite)
    if y is not None:
        return y
    rs = [r for r in ringe if len(r) > 2]
    rs.sort(key=lambda r: r[0][2])
    if z <= rs[0][0][2]:
        return _ring_y(rs[0], x, seite)
    for r0, r1 in zip(rs, rs[1:]):
        z0, z1 = r0[0][2], r1[0][2]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0) if z1 > z0 else 0.0
            return _ring_y(r0, x, seite) * (1 - t) + _ring_y(r1, x, seite) * t
    return _ring_y(rs[-1], x, seite)


def _flaeche2(p):
    """Vorzeichenbehaftete Fläche eines Vielecks in (x, z); > 0 = gegen den Uhrzeigersinn (von −Y gesehen)."""
    n = len(p)
    return 0.5 * sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n))


def _sichtbar(tris, seite):
    """Facetten, deren Außenseite nach seite·Y zeigt: [(Dreieck in (x, z) gegen den Uhrzeigersinn, Box)]."""
    aus = []
    for a, b, c in tris:
        nrm = (V(b) - V(a)).cross(V(c) - V(a))
        if nrm.length < 1e-12 or nrm.y * seite / nrm.length <= 0.02:
            continue
        t2 = [(a[0], a[2]), (b[0], b[2]), (c[0], c[2])]
        fl = _flaeche2(t2)
        if abs(fl) < 1e-10:
            continue
        if fl < 0:
            t2.reverse()
        box = (min(p[0] for p in t2), min(p[1] for p in t2), max(p[0] for p in t2), max(p[1] for p in t2))
        aus.append((t2, box))
    return aus


def _loft_facetten(ringe, seite):
    """Sichtbare Facetten eines Lofts für Aufkleber: ein fast ebenes Viereck als Ganzes (spart Stücke),
    sonst seine sichtbaren Dreiecke. [(Vieleck in (x, z) gegen den Uhrzeigersinn, Box)]"""
    rs = sorted([r for r in ringe if len(r) > 2], key=lambda r: _mittel(r).z)
    aus = []
    for r0, r1 in zip(rs, rs[1:]):
        if len(r0) != len(r1):
            continue
        n = len(r0)
        achse = (_mittel(r0) + _mittel(r1)) / 2
        for k in range(n):
            a, b, c, d = r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]
            dreiecke = []
            for t in ((a, b, c), (a, c, d)):
                nrm = (V(t[1]) - V(t[0])).cross(V(t[2]) - V(t[0]))
                if nrm.dot(_mittel(t) - achse) < 0:
                    t, nrm = (t[0], t[2], t[1]), -nrm
                dreiecke.append((t, nrm))
            n1, n2 = dreiecke[0][1], dreiecke[1][1]
            q2 = [(p[0], p[2]) for p in (a, b, c, d)]
            fl = _flaeche2(q2)
            if (n1.length > 1e-12 and n2.length > 1e-12 and n1.y * seite / n1.length > 0.02
                    and n2.y * seite / n2.length > 0.02 and n1.angle(n2) < math.radians(8.0)
                    and abs(fl) > 1e-10 and _ist_konvex(q2)):
                if fl < 0:
                    q2.reverse()
                aus.append((q2, (min(p[0] for p in q2), min(p[1] for p in q2),
                                 max(p[0] for p in q2), max(p[1] for p in q2))))
            else:
                aus += _sichtbar([t for t, _ in dreiecke], seite)
    return aus


def flaeche_fn(ringe, seite=-1):
    """y = f(x, z) der Vorder- (seite −1) oder Rückseite (+1) eines Lofts aus waagrechten Ringen.
    Die Funktion trägt ihre sichtbaren Facetten (f.facetten) und die Seite (f.seite) mit sich."""
    tris = _loft_dreiecke(ringe)

    def f(x, z):
        return flaeche_y(ringe, x, z, seite, tris)
    f.facetten = _loft_facetten(ringe, seite)
    f.seite = seite
    return f


# ------------------------------------------------------------------------------
# Vielecke in (x, z) zerlegen
# ------------------------------------------------------------------------------

def _ist_konvex(p):
    n, sg = len(p), 0
    for i in range(n):
        a, b, c = p[i], p[(i + 1) % n], p[(i + 2) % n]
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(cr) < 1e-14:
            continue
        s = 1 if cr > 0 else -1
        if sg == 0:
            sg = s
        elif s != sg:
            return False
    return True


def _in_dreieck(p, a, b, c):
    def s(u, v, w):
        return (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return s(a, b, p) > 1e-14 and s(b, c, p) > 1e-14 and s(c, a, p) > 1e-14


def _ohren(p):
    """Einfaches Vieleck in Dreiecke zerlegen (Ohrenschneiden)."""
    pts = list(p)
    if _flaeche2(pts) < 0:
        pts.reverse()
    idx = list(range(len(pts)))
    tris = []
    while len(idx) > 3:
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = pts[i0], pts[i1], pts[i2]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-14:
                continue
            if any(_in_dreieck(pts[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append([a, b, c])
            idx.pop(k)
            break
        else:
            break
    if len(idx) == 3:
        tris.append([pts[i] for i in idx])
    return tris


def _konvexe_teile(p):
    return [list(p)] if _ist_konvex(p) else _ohren(p)


def _schneiden(poly, klinge):
    """Konvexes Vieleck poly (x, z) mit dem konvexen Vieleck klinge (gegen den Uhrzeigersinn) schneiden."""
    aus = list(poly)
    for i in range(len(klinge)):
        a, b = klinge[i], klinge[(i + 1) % len(klinge)]
        ein, aus = aus, []
        n = len(ein)
        if n == 0:
            break
        for j in range(n):
            p, q = ein[j], ein[(j + 1) % n]
            sp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
            sq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
            if sp >= 0:
                aus.append(p)
                if sq < 0:
                    t = sp / (sp - sq)
                    aus.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            elif sq >= 0:
                t = sp / (sp - sq)
                aus.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return aus


def _putzen(pts):
    """Fast gleiche und fast gerade liegende Ecken entfernen; zu kleine Stücke → None."""
    aus = []
    for p in pts:
        if not aus or math.hypot(p[0] - aus[-1][0], p[1] - aus[-1][1]) >= MIN_KANTE:
            aus.append(p)
    while len(aus) > 2 and math.hypot(aus[0][0] - aus[-1][0], aus[0][1] - aus[-1][1]) < MIN_KANTE:
        aus.pop()
    weiter = True
    while weiter and len(aus) > 3:
        weiter = False
        for i in range(len(aus)):
            a, b, c = aus[i - 1], aus[i], aus[(i + 1) % len(aus)]
            lg = math.hypot(c[0] - a[0], c[1] - a[1])
            if lg < 1e-12 or abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / lg < 0.0002:
                aus.pop(i)
                weiter = True
                break
    if len(aus) < 3 or abs(_flaeche2(aus)) < 1e-6:
        return None
    return aus


def _hoehe(a, b, c):
    fl = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]))
    lg = max(math.hypot(b[0] - a[0], b[1] - a[1]), math.hypot(c[0] - b[0], c[1] - b[1]),
             math.hypot(a[0] - c[0], a[1] - c[1]))
    return fl / lg if lg > 1e-12 else 0.0


def _faecher(pts):
    """Konvexes Vieleck als Fächer von der Ecke aus, die die dicksten Dreiecke gibt; zu dünne fallen weg."""
    n = len(pts)
    best, bh = None, -1.0
    for s in range(n):
        tris = [(pts[s], pts[(s + i) % n], pts[(s + i + 1) % n]) for i in range(1, n - 1)]
        h = min(_hoehe(*t) for t in tris)
        if h > bh:
            bh, best = h, tris
    return [t for t in best if _hoehe(*t) >= MIN_HOEHE]


def _stuecke(fy, poly):
    """Vieleck poly (x, z) in Stücke zerlegen, die jeweils auf genau einer Facette von fy liegen."""
    aus = []
    for teil in _konvexe_teile(poly):
        if _flaeche2(teil) < 0:
            teil = list(reversed(teil))
        x0, x1 = min(p[0] for p in teil), max(p[0] for p in teil)
        z0, z1 = min(p[1] for p in teil), max(p[1] for p in teil)
        for t2, box in fy.facetten:
            if box[0] > x1 or box[2] < x0 or box[1] > z1 or box[3] < z0:
                continue
            s = _schneiden(teil, t2)
            if len(s) >= 3:
                s = _putzen(s)
                if s:
                    aus.append(s)
    return aus


def _schnitt_t(p, q, a, b):
    """Parameter t auf p→q, wo die Strecke a–b gekreuzt wird, sonst None."""
    rx, rz = q[0] - p[0], q[1] - p[1]
    sx, sz = b[0] - a[0], b[1] - a[1]
    d = rx * sz - rz * sx
    if abs(d) < 1e-14:
        return None
    t = ((a[0] - p[0]) * sz - (a[1] - p[1]) * sx) / d
    u = ((a[0] - p[0]) * rz - (a[1] - p[1]) * rx) / d
    if -1e-9 <= u <= 1 + 1e-9 and 1e-9 < t < 1 - 1e-9:
        return t
    return None


def _umriss_teilen(fy, poly):
    """Umriss an den Kanten der Facetten teilen (Ecken näher als MIN_KANTE zusammengelegt)."""
    aus = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        lg = math.hypot(q[0] - p[0], q[1] - p[1])
        if lg < 1e-12:
            continue
        ts = sorted(t for t2, _ in fy.facetten for k in range(len(t2))
                    for t in [_schnitt_t(p, q, t2[k], t2[(k + 1) % len(t2)])] if t is not None)
        aus.append(p)
        letzt = 0.0
        for t in ts:
            if (t - letzt) * lg >= MIN_KANTE and (1.0 - t) * lg >= MIN_KANTE:
                aus.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                letzt = t
    return aus


# ------------------------------------------------------------------------------
# Aufkleber, Platten, Bänder
# ------------------------------------------------------------------------------

def _deckflaeche(m, fy, stuecke, h, mat, seite, glatt=50):
    """Stücke in der Höhe h vor der Oberfläche als ein Netz (gemeinsame Ecken, weich wie der Körper)."""
    punkte, index, flaechen = [], {}, []

    def ix(p):
        k = (round(p[0] * 1e5), round(p[1] * 1e5))
        if k not in index:
            index[k] = len(punkte)
            punkte.append((p[0], fy(p[0], p[1]) + seite * h, p[1]))
        return index[k]
    for s in stuecke:
        for t in _faecher(s):
            f = [ix(p) for p in t]
            if len(set(f)) == 3:
                flaechen.append(f)
    if flaechen:
        m.netz(punkte, _richten(punkte, flaechen, lambda i, mt: (0.0, seite, 0.0)), mat, glatt=glatt)


def _waende(m, fy, umriss, h0, h1, mat, seite):
    """Seitenwände entlang des Umrisses von h0 bis h1 vor der Oberfläche (zeigen nach außen)."""
    pts = _umriss_teilen(fy, umriss if _flaeche2(umriss) > 0 else list(reversed(umriss)))
    punkte, flaechen, nach = [], [], []
    n = len(pts)
    for i in range(n):
        u, v = pts[i], pts[(i + 1) % n]
        yu, yv = fy(u[0], u[1]), fy(v[0], v[1])
        k = len(punkte)
        punkte += [(u[0], yu + seite * h0, u[1]), (v[0], yv + seite * h0, v[1]),
                   (v[0], yv + seite * h1, v[1]), (u[0], yu + seite * h1, u[1])]
        flaechen.append([k, k + 1, k + 2, k + 3])
        nach.append((v[1] - u[1], 0.0, -(v[0] - u[0])))
    if flaechen:
        m.netz(punkte, _richten(punkte, flaechen, lambda i, mt: nach[i]), mat)


def _rosette(pts2, cx, cz, innen):
    """2D-Netz: äußerer Ring pts2, innen weitere verkleinerte Ringe und die Mitte (Index 0)."""
    k = len(pts2)
    ringe2 = [pts2]
    for i in range(1, innen + 1):
        s = 1.0 - i / (innen + 1)
        ringe2.append([(cx + (x - cx) * s, cz + (z - cz) * s) for x, z in pts2])
    punkte = [(cx, cz)] + [p for r in ringe2 for p in r]
    faces = []
    o = 1 + innen * k
    for i in range(k):
        faces.append([0, o + i, o + (i + 1) % k])
    for r in range(innen):
        a0, b0 = 1 + r * k, 1 + (r + 1) * k
        for i in range(k):
            j = (i + 1) % k
            faces.append([a0 + i, a0 + j, b0 + j, b0 + i])
    return punkte, faces


def aufkleber(m, ringe, umriss, mat, abstand=0.002, seite=-1, teilung=3, innen=0):
    """Vieleck umriss = [(x, z), …] flach auf die Vorder- (seite −1) oder Rückseite (+1) eines Ring-Lofts
    legen, abstand vor der Oberfläche. ringe: die Ringe oder schon eine Funktion aus flaeche_fn.
    teilung/innen gelten nur für Flächen ohne Facetten (Näherung als Rosette)."""
    fy = ringe if callable(ringe) else flaeche_fn(ringe, seite)
    seite = getattr(fy, "seite", seite)
    if getattr(fy, "facetten", None) is not None:
        _deckflaeche(m, fy, _stuecke(fy, umriss), abstand, mat, seite)
        return
    pts2 = _unterteilen(umriss, teilung)
    cx = sum(p[0] for p in umriss) / len(umriss)
    cz = sum(p[1] for p in umriss) / len(umriss)
    p2, faces = _rosette(pts2, cx, cz, innen)
    punkte = [(x, fy(x, z) + seite * abstand, z) for x, z in p2]
    m.netz(punkte, _richten(punkte, faces, lambda i, mt: (0.0, seite, 0.0)), mat)


def streifen_auf(m, ringe, x0, x1, z0, z1, mat, abstand=0.002, seite=-1, nx=4, nz=1):
    """Rechteckiges Raster-Stück auf einem Ring-Loft (folgt der Wölbung in X und Z)."""
    punkte = []
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            punkte.append((x, flaeche_y(ringe, x, z, seite) + seite * abstand, z))
    flaechen = []
    for j in range(nz):
        for i in range(nx):
            a, b, c, d = j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i
            flaechen.append([a, b, c, d] if seite < 0 else [a, d, c, b])
    m.netz(punkte, flaechen, mat)


def _unterteilen(umriss, teilung):
    pts = []
    n = len(umriss)
    for i in range(n):
        a, b = umriss[i], umriss[(i + 1) % n]
        for k in range(teilung):
            t = k / teilung
            pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return pts


def _richten(punkte, flaechen, wunsch):
    """Flächen so drehen, dass ihre Normale zu wunsch(i, mitte) zeigt."""
    aus = []
    for i, f in enumerate(flaechen):
        a, b, c = V(punkte[f[0]]), V(punkte[f[1]]), V(punkte[f[2]])
        nrm = (b - a).cross(c - a)
        mitte = sum((V(punkte[j]) for j in f), V((0.0, 0.0, 0.0))) / len(f)
        aus.append(list(reversed(f)) if nrm.dot(V(wunsch(i, mitte))) < 0 else f)
    return aus


def platte_auf(m, fy, umriss, dicke, mat, seite=-1, abstand=0.001, teilung=2, seiten_mat=None, innen=0):
    """Erhabene Platte (Tasche, Revers, Aufnäher) auf einer Fläche y = fy(x, z): Deckfläche dicke vor der
    Oberfläche, Seitenwände zurück bis abstand. umriss = [(x, z), …] (einfaches Vieleck).
    teilung/innen gelten nur für Flächen ohne Facetten."""
    seite = getattr(fy, "seite", seite)
    if getattr(fy, "facetten", None) is not None:
        _deckflaeche(m, fy, _stuecke(fy, umriss), abstand + dicke, mat, seite)
        _waende(m, fy, umriss, abstand, abstand + dicke, seiten_mat or mat, seite)
        return
    pts2 = _unterteilen(umriss, teilung)
    k = len(pts2)
    cx = sum(p[0] for p in umriss) / len(umriss)
    cz = sum(p[1] for p in umriss) / len(umriss)
    p2, deck = _rosette(pts2, cx, cz, innen)
    punkte = [(x, fy(x, z) + seite * (abstand + dicke), z) for x, z in p2]
    unten0 = len(punkte)
    punkte += [(x, fy(x, z) + seite * abstand, z) for x, z in pts2]
    flaechen = list(deck)
    mats = [mat] * len(deck)
    for i in range(k):
        j = (i + 1) % k
        flaechen.append([1 + i, unten0 + i, unten0 + j, 1 + j])
        mats.append(seiten_mat or mat)
    nd = len(deck)

    def wunsch(i, mitte):
        if i < nd:
            return (0.0, seite, 0.0)
        return (mitte.x - cx, 0.0, mitte.z - cz)
    m.netz(punkte, _richten(punkte, flaechen, wunsch), mats)


def relief(m, fy, mitte, rx, rz, hoehe, mat, seite=-1, ringe=2, seg=10, form=None, rand=0.0015, glatt=60):
    """Weiche Beule auf einer Fläche y = fy(x, z) (Kapuze, Tasche, Muskel): Umriss Ellipse rx × rz um
    mitte = (x, z), optional form(w) → Radiusfaktor je Winkel; in der Mitte hoehe vor der Oberfläche."""
    cx, cz = mitte
    punkte = [(cx, fy(cx, cz) + seite * (rand + hoehe), cz)]
    for i in range(1, ringe + 1):
        r = i / ringe
        for k in range(seg):
            w = 2 * math.pi * k / seg
            f = form(w) if form else 1.0
            x = cx + rx * r * f * math.cos(w)
            z = cz + rz * r * f * math.sin(w)
            punkte.append((x, fy(x, z) + seite * (rand + hoehe * (1 - r * r)), z))
    flaechen = []
    for k in range(seg):
        flaechen.append([0, 1 + k, 1 + (k + 1) % seg])
    for i in range(1, ringe):
        a0, b0 = 1 + (i - 1) * seg, 1 + i * seg
        for k in range(seg):
            k2 = (k + 1) % seg
            flaechen.append([a0 + k, b0 + k, b0 + k2, a0 + k2])
    m.netz(punkte, _richten(punkte, flaechen, lambda i, mt: (0.0, seite, 0.0)), mat, glatt=glatt)


def band_auf(m, fy, pfad, breite, mat, seite=-1, abstand=0.002, dicke=0.0):
    """Band (Gurt, Kordel, Streifen) auf einer Fläche y = fy(x, z) entlang pfad = [(x, z), …];
    dicke > 0 gibt ihm Seitenwände."""
    seite = getattr(fy, "seite", seite)
    facetten = getattr(fy, "facetten", None) is not None
    if not facetten:            # ohne Facetten: alle 4,5 cm teilen, damit das Band der Wölbung folgt
        fein = [pfad[0]]
        for a, b in zip(pfad, pfad[1:]):
            n_ = max(1, int(math.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.045)))
            fein += [(a[0] + (b[0] - a[0]) * i / n_, a[1] + (b[1] - a[1]) * i / n_) for i in range(1, n_ + 1)]
        pfad = fein
    n = len(pfad)
    links, rechts = [], []
    for i, (x, z) in enumerate(pfad):
        a = pfad[max(i - 1, 0)]
        b = pfad[min(i + 1, n - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        lg = math.hypot(dx, dz) or 1.0
        qx, qz = -dz / lg * breite / 2, dx / lg * breite / 2
        links.append((x - qx, z - qz))
        rechts.append((x + qx, z + qz))
    if facetten:
        st = []
        for i in range(n - 1):
            st += _stuecke(fy, [links[i], links[i + 1], rechts[i + 1], rechts[i]])
        _deckflaeche(m, fy, st, abstand + dicke, mat, seite)
        if dicke > 0:
            _waende(m, fy, links + list(reversed(rechts)), abstand, abstand + dicke, mat, seite)
        return
    punkte = []
    for l_, r_ in zip(links, rechts):
        for px, pz in (l_, r_):
            punkte.append((px, fy(px, pz) + seite * (abstand + dicke), pz))
    flaechen = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(n - 1)]
    m.netz(punkte, _richten(punkte, flaechen, lambda i, mt: (0.0, seite, 0.0)), mat)


# ------------------------------------------------------------------------------
# Wände mit Öffnungen, Risse, Flecken
# ------------------------------------------------------------------------------

def wand(m, x0, x1, y0, y1, z0, z1, loecher, mat, oben=True, unten=False, links=True, rechts=True):
    """Wand entlang X (Dicke y0…y1) von z0 bis z1 mit rechteckigen Öffnungen loecher = [(xa, xb, za, zb), …].
    Zerlegt in Säulen und Stücke; verdeckte Flächen fallen weg, die Laibungen bleiben.
    oben/unten/links/rechts: die Stirnflächen der ganzen Wand bauen."""
    xs = sorted({x0, x1} | {x for l_ in loecher for x in (l_[0], l_[1]) if x0 < x < x1})
    spalten = []
    for xa, xb in zip(xs, xs[1:]):
        fest = [(z0, z1)]
        for l_ in loecher:
            if l_[0] <= xa + 1e-9 and l_[1] >= xb - 1e-9:
                neu = []
                for fa, fb in fest:
                    if l_[3] <= fa or l_[2] >= fb:
                        neu.append((fa, fb))
                        continue
                    if l_[2] > fa:
                        neu.append((fa, l_[2]))
                    if l_[3] < fb:
                        neu.append((l_[3], fb))
                fest = neu
        spalten.append((xa, xb, [f for f in fest if f[1] - f[0] > 1e-6]))

    def deckt(stuecke, a, b):
        return any(fa <= a + 1e-9 and fb >= b - 1e-9 for fa, fb in stuecke)
    for i, (xa, xb, fest) in enumerate(spalten):
        for fa, fb in fest:
            ohne = []
            if (i > 0 and deckt(spalten[i - 1][2], fa, fb)) or (i == 0 and not links):
                ohne.append("-x")
            if (i < len(spalten) - 1 and deckt(spalten[i + 1][2], fa, fb)) or (i == len(spalten) - 1 and not rechts):
                ohne.append("+x")
            if fa <= z0 + 1e-9 and not unten:
                ohne.append("-z")
            if fb >= z1 - 1e-9 and not oben:
                ohne.append("+z")
            m.quader((xa, y0, fa), (xb, y1, fb), mat, ohne=" ".join(ohne))


def wand_y(m, y0, y1, x0, x1, z0, z1, loecher, mat, **kw):
    """Wie wand, aber entlang Y (Dicke x0…x1); loecher = [(ya, yb, za, zb), …]. links = Ende bei y0."""
    with m.trafo(bau.R(90, 'Z')):          # lokal x → global y, lokal y → global −x
        wand(m, y0, y1, -x1, -x0, z0, z1, loecher, mat, **kw)


def fenster_vorne(m, xa, xb, za, zb, y0, tiefe, mt, spalten=2, oberlicht=0.0, licht=False, rahmen_b=0.05,
                  bank=0.06, fuellung=0.0):
    """Fenster in einer mit wand() ausgesparten Öffnung (xa…xb, za…zb) einer Fassade bei y0, die nach −Y schaut.
    Hinten in der Laibung (y0 + tiefe) sitzt eine undurchsichtige Rückwand: mt["dunkel"] hinter dem Glas; bei
    licht=True leuchtet die Rückwand selbst (mt["licht"]) und es gibt kein Glas davor (so leuchtet sie auch, wenn
    das Spiel Glas undurchsichtig zeichnet). Rahmen und Sprossen 12 mm vor der Scheibe.
    mt: {"rahmen", "glas", "dunkel", "licht", "bank"}; oberlicht = Höhe des Oberlichts (0 = keins);
    bank = Überstand der Fensterbank vor der Fassade (0 = keine); fuellung = Höhe einer festen Füllung unten
    (Balkon- und Haustüren), in Rahmenfarbe."""
    yr = y0 + tiefe
    zg = za + fuellung
    if licht:
        m.rf("-y", yr, (xa, xb), (zg, zb), mt["licht"])
        if fuellung > 0:
            m.rf("-y", yr, (xa, xb), (za, zg), mt["dunkel"])
    else:
        m.rf("-y", yr, (xa, xb), (za, zb), mt["dunkel"])
        m.rf("-y", yr - 0.010, (xa, xb), (zg, zb), mt["glas"])
    if fuellung > 0:
        m.rf("-y", yr - 0.010, (xa, xb), (za, zg), mt["rahmen"])
    yf = yr - 0.022
    b = rahmen_b
    r = mt["rahmen"]
    m.rf("-y", yf, (xa, xb), (zb - b, zb), r)
    m.rf("-y", yf, (xa, xb), (za, za + b), r)
    m.rf("-y", yf, (xa, xa + b), (za + b, zb - b), r)
    m.rf("-y", yf, (xb - b, xb), (za + b, zb - b), r)
    if fuellung > 0:
        m.rf("-y", yf, (xa + b, xb - b), (zg - b / 2, zg + b / 2), r)
    zk = zb - b
    if oberlicht > 0:
        zm = zb - oberlicht
        m.rf("-y", yf, (xa + b, xb - b), (zm - b / 2, zm + b / 2), r)
        zk = zm - b / 2
    for i in range(1, spalten):
        x = xa + (xb - xa) * i / spalten
        m.rf("-y", yf, (x - b / 2, x + b / 2), (za + b, zk), r)
    if bank > 0:
        m.quader((xa - 0.04, y0 - bank, za - 0.05), (xb + 0.04, yf - 0.002, za + 0.02), mt["bank"], ohne="+y")


def fenster_flach(m, seite, wert, a, b, mt, spalten=2, licht=False, rahmen_b=0.05):
    """Fenster als Aufkleber auf einer glatten Wand (Rück- und Seitenwände, wenig gesehen): Rahmenfarbe 10 mm vor
    der Wand, die Scheiben 20 mm (dunkel oder leuchtend). seite/wert/a/b wie bei rf; geteilt wird entlang a."""
    s = 1.0 if seite[0] == "+" else -1.0
    m.rf(seite, wert + s * 0.010, a, b, mt["rahmen"])
    mat = mt["licht"] if licht else mt["dunkel"]
    rb = rahmen_b
    w = (a[1] - a[0] - rb * (spalten + 1)) / spalten
    for i in range(spalten):
        u0 = a[0] + rb + i * (w + rb)
        m.rf(seite, wert + s * 0.020, (u0, u0 + w), (b[0] + rb, b[1] - rb), mat)


def ebene(m, punkte_uv, mat, achse, wert, richtung):
    """Vieleck in einer achsparallelen Ebene: punkte_uv = [(u, v), …] mit (u, v) = die beiden anderen Achsen in
    der Reihenfolge x, y, z; richtung = +1/−1: zeigt zur positiven/negativen Achse."""
    ax = "xyz".index(achse)
    andere = [i for i in range(3) if i != ax]
    pts = []
    for u, v in punkte_uv:
        p = [0.0, 0.0, 0.0]
        p[ax], p[andere[0]], p[andere[1]] = wert, u, v
        pts.append(tuple(p))
    nrm = [0.0, 0.0, 0.0]
    nrm[ax] = float(richtung)
    if _ist_konvex(punkte_uv):
        m.poly(pts, mat, nrm)
    else:
        for t in _ohren(punkte_uv):
            ebene(m, t, mat, achse, wert, richtung)


def riss(m, punkte_uv, breite, mat, achse, wert, richtung):
    """Riss als Zickzack-Band (breite) in einer achsparallelen Ebene (siehe ebene)."""
    n = len(punkte_uv)
    for i in range(n - 1):
        a, b = punkte_uv[i], punkte_uv[i + 1]
        du, dv = b[0] - a[0], b[1] - a[1]
        lg = math.hypot(du, dv) or 1.0
        w = breite * (1.0 - 0.5 * i / max(n - 1, 1))
        qu, qv = -dv / lg * w / 2, du / lg * w / 2
        ebene(m, [(a[0] - qu, a[1] - qv), (b[0] - qu, b[1] - qv), (b[0] + qu, b[1] + qv), (a[0] + qu, a[1] + qv)],
              mat, achse, wert, richtung)


def fleck(mitte, r, n=7, seed=1, zack=0.35, streck=(1.0, 1.0)):
    """Unregelmäßiger, konvexer Umriss um mitte (für Flecken, Pfützen, Moos)."""
    pts = []
    for k in range(n):
        w = 2 * math.pi * k / n
        f = 1.0 - zack * 0.5 * (1 + math.sin(seed * 12.9898 + k * 78.233))
        pts.append((mitte[0] + r * streck[0] * f * math.cos(w), mitte[1] + r * streck[1] * f * math.sin(w)))
    return pts


# ------------------------------------------------------------------------------
# Schrift aus Rechtecken (Großbuchstaben, Ziffern, ein paar Zeichen)
# Raster 4 breit × 5 hoch; jedes Rechteck (x0, y0, x1, y1) in Rasterfeldern
# ------------------------------------------------------------------------------

_B = {
    "A": [(0, 0, 1, 4), (3, 0, 4, 4), (1, 4, 3, 5), (1, 2, 3, 3), (0.5, 4, 1, 4.6), (3, 4, 3.5, 4.6)],
    "B": [(0, 0, 1, 5), (1, 0, 3, 1), (1, 2, 3, 3), (1, 4, 3, 5), (3, 0.5, 4, 2.2), (3, 2.8, 4, 4.5)],
    "C": [(0, 0.5, 1, 4.5), (0.5, 0, 4, 1), (0.5, 4, 4, 5)],
    "D": [(0, 0, 1, 5), (1, 0, 3, 1), (1, 4, 3, 5), (3, 0.6, 4, 4.4)],
    "E": [(0, 0, 1, 5), (1, 0, 4, 1), (1, 2, 3, 3), (1, 4, 4, 5)],
    "F": [(0, 0, 1, 5), (1, 2, 3, 3), (1, 4, 4, 5)],
    "G": [(0, 0.5, 1, 4.5), (0.5, 0, 4, 1), (0.5, 4, 4, 5), (3, 1, 4, 2.5), (2, 2, 3, 2.5)],
    "H": [(0, 0, 1, 5), (3, 0, 4, 5), (1, 2, 3, 3)],
    "I": [(1.5, 0, 2.5, 5), (0.5, 0, 3.5, 1), (0.5, 4, 3.5, 5)],
    "K": [(0, 0, 1, 5), (1, 2, 2, 3), (2, 3, 3, 4), (3, 4, 4, 5), (2, 1, 3, 2), (3, 0, 4, 1)],
    "L": [(0, 0, 1, 5), (1, 0, 4, 1)],
    "M": [(0, 0, 1, 5), (3, 0, 4, 5), (1, 3, 1.6, 4.5), (2.4, 3, 3, 4.5), (1.6, 2.2, 2.4, 3.6)],
    "N": [(0, 0, 1, 5), (3, 0, 4, 5), (1, 3, 1.7, 4.2), (1.7, 2, 2.3, 3.4), (2.3, 1, 3, 2.4)],
    "O": [(0, 0.5, 1, 4.5), (3, 0.5, 4, 4.5), (0.5, 0, 3.5, 1), (0.5, 4, 3.5, 5)],
    "P": [(0, 0, 1, 5), (1, 2, 3, 3), (1, 4, 3, 5), (3, 2.4, 4, 4.6)],
    "R": [(0, 0, 1, 5), (1, 2, 3, 3), (1, 4, 3, 5), (3, 2.9, 4, 4.6), (2, 1, 3, 2), (3, 0, 4, 1)],
    "S": [(0.5, 0, 3.5, 1), (3, 1, 4, 2.4), (0.5, 2, 3.5, 3), (0, 2.6, 1, 4), (0.5, 4, 4, 5), (0, 0, 0.5, 1)],
    "T": [(1.5, 0, 2.5, 4), (0, 4, 4, 5)],
    "U": [(0, 0.5, 1, 5), (3, 0.5, 4, 5), (0.5, 0, 3.5, 1)],
    "V": [(0, 2, 1, 5), (3, 2, 4, 5), (0.7, 0.8, 1.7, 2.2), (2.3, 0.8, 3.3, 2.2), (1.4, 0, 2.6, 1)],
    "W": [(0, 0.5, 1, 5), (3, 0.5, 4, 5), (0.6, 0, 1.6, 1), (2.4, 0, 3.4, 1), (1.6, 0.6, 2.4, 3)],
    "X": [(0, 0, 1, 1.5), (3, 0, 4, 1.5), (0, 3.5, 1, 5), (3, 3.5, 4, 5), (1, 1.5, 3, 3.5)],
    "Y": [(1.5, 0, 2.5, 2.5), (0, 3, 1, 5), (3, 3, 4, 5), (1, 2.3, 3, 3.2)],
    "Z": [(0, 0, 4, 1), (0, 4, 4, 5), (1, 1, 2, 2.3), (2, 2.3, 3, 3.6), (3, 3.6, 4, 4)],
    "0": [(0, 0.5, 1, 4.5), (3, 0.5, 4, 4.5), (0.5, 0, 3.5, 1), (0.5, 4, 3.5, 5)],
    "1": [(1.5, 0, 2.5, 5), (0.5, 3.5, 1.5, 4.3), (0.5, 0, 3.5, 1)],
    "2": [(0, 0, 4, 1), (0, 1, 1, 2.2), (0.5, 2, 3.5, 3), (3, 2.6, 4, 4.5), (0.5, 4, 3.5, 5)],
    "3": [(0, 0, 3.5, 1), (3, 0.5, 4, 4.5), (1, 2, 3, 3), (0, 4, 3.5, 5)],
    "4": [(0, 2, 1, 5), (1, 2, 3, 3), (3, 0, 4, 5)],
    "5": [(0.5, 0, 3.5, 1), (3, 1, 4, 2.5), (0, 2, 3.5, 3), (0, 3, 1, 5), (1, 4, 4, 5)],
    "6": [(0, 0.5, 1, 4.5), (0.5, 0, 3.5, 1), (3, 1, 4, 2.5), (1, 2, 3.5, 3), (0.5, 4, 3.5, 5)],
    "7": [(0, 4, 4, 5), (3, 2.5, 4, 4), (2, 0, 3, 2.6)],
    "8": [(0, 0.5, 1, 2.2), (3, 0.5, 4, 2.2), (0, 2.8, 1, 4.5), (3, 2.8, 4, 4.5), (0.5, 0, 3.5, 1),
          (0.5, 2, 3.5, 3), (0.5, 4, 3.5, 5)],
    "9": [(0, 2.5, 1, 4.5), (0.5, 4, 3.5, 5), (3, 0.5, 4, 4.5), (0.5, 2, 3, 3), (0.5, 0, 3.5, 1)],
    "€": [(0.5, 0.5, 1.5, 4.5), (1, 0, 4, 1), (1, 4, 4, 5), (0, 1.6, 3, 2.2), (0, 2.8, 3, 3.4)],
    "-": [(0.5, 2, 3.5, 3)],
    ".": [(1.5, 0, 2.5, 1)],
    ",": [(1.5, -0.6, 2.5, 1)],
    " ": [],
}


def schrift(m, text, mitte, hoehe, mat, ebene="xz", normal=(0.0, -1.0, 0.0), dicke=0.0, abstand=0.3):
    """Text (Großbuchstaben) als Rechtecke. ebene "xz": steht senkrecht, liest sich von −Y (normal) aus,
    Zeichen laufen nach +X. "xy": liegt flach, liest sich von oben (normal +Z), Zeichen laufen nach +X.
    mitte = Mitte der Zeile, hoehe = Zeichenhöhe; dicke > 0 macht flache Quader statt Flächen."""
    e = hoehe / 5.0
    breite = len(text) * 4 * e + (len(text) - 1) * abstand * 4 * e
    x = mitte[0] - breite / 2
    for ch in text.upper():
        for (a, b, c, d) in _B.get(ch, []):
            x0, x1 = x + a * e, x + c * e
            v0, v1 = b * e - hoehe / 2, d * e - hoehe / 2
            if ebene == "xz":
                y, z0, z1 = mitte[1], mitte[2] + v0, mitte[2] + v1
                if dicke > 0:
                    m.quader((x0, y, z0), (x1, y + (dicke if normal[1] > 0 else -dicke), z1), mat)
                else:
                    m.rf("-y" if normal[1] < 0 else "+y", y, (x0, x1), (z0, z1), mat)
            else:
                z, y0, y1 = mitte[2], mitte[1] + v0, mitte[1] + v1
                if dicke > 0:
                    m.quader((x0, y0, z), (x1, y1, z + dicke), mat)
                else:
                    m.rf("+z", z, (x0, x1), (y0, y1), mat)
        x += 4 * e * (1 + abstand)
    return breite
