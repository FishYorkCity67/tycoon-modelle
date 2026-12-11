# -*- coding: utf-8 -*-
"""
Byte Tycoon – Stadt-Baukasten (wenn man durch ist und die Stadt selbst gestaltet): Straße gerade, Kurve und
Kreuzung, Gehweg und Rasen auf dem 4-m-Raster, drei Baumarten, Hecke, Blumenbeet, Statue, kleines Haus, kleiner Laden.

Raster-Stücke (Maße STR_* aus modelle_welt3.py, Zebrastreifen dort): jedes Stück ist genau 4 × 4 m um seinen
Ursprung. Ein Straßenstück ist ein Fahrstreifen: gefahren wird entlang Y, Asphalt-Oberkante z = 0, die Stücke
reichen bis z = −0,15. Am Rand −X liegt die Rinne (0,25 m), dort schließt der Gehweg an; am Rand +X liegt die halbe
Mittellinie (Strich y −1 … +1, zusammen mit dem Nachbarn 12 cm breit). Gehweg und Rasen liegen auf z 0 … 0,15; der
Bordstein gehört zum Gehweg (Kante +X).

  Zweispurige Straße (8 m): zwei strasse_gerade nebeneinander, das rechte um 180° gedreht (Mittellinien
  aneinander). Gehwege links und rechts davon, so gedreht, dass ihr Bordstein (+X) zur Fahrbahn zeigt.

  Kurve (die zweispurige Straße biegt um 90°): ein Feld aus 2 × 2 Stücken. Beispiel, Feld x 0 … 8, y 0 … 8: die
  Straße kommt von +Y in den Spalten x 0 … 4 (Rinne bei x = 0) und x 4 … 8 und biegt nach +X ab, weiter in den
  Zeilen y 0 … 4 (Rinne bei y = 0) und y 4 … 8. Dann liegen
    (0 … 4, 4 … 8)  strasse_gerade, nicht gedreht,
    (4 … 8, 0 … 4)  strasse_gerade, um +90° gedreht (gegen den Uhrzeigersinn von oben),
    (0 … 4, 0 … 4)  strasse_kurve, nicht gedreht: Rinne und Bordstein laufen im Viertelkreis (Radius 4 m um die
                    Ecke +X+Y des Stücks) von der Rinne oben zur Rinne rechts, außen liegt Gehweg,
    (4 … 8, 4 … 8)  strasse_kreuzung, um 180° gedreht (ihre halben Mittellinien an +X und +Y kommen so an die
                    Kanten zu den beiden geraden Stücken).
  Für die anderen drei Richtungen wird das ganze Feld gedreht.

  Kreuzung zweier zweispuriger Straßen: 2 × 2 strasse_kreuzung, jede so gedreht, dass ihre Kanten +X und +Y zur
  Mitte der Kreuzung zeigen (die Mittellinien laufen dann gestrichelt durch). Einmündung (T): die zwei Stücke an der
  Einmündung sind strasse_kreuzung, die zwei gegenüber strasse_gerade. An den Ecken einer Kreuzung stoßen die
  Gehwege eckig aneinander (Gehweg-Stücke haben an allen Rändern eine Kante bis z = 0).
"""
import math

import bau
import teile
from bau import modell
from modelle_figuren import huelle, netz_aussen, se_ring
from modelle_welt3 import STR_ASPHALT, STR_BORD, STR_DICKE, STR_LINIE, STR_MARKE, STR_RINNE


def M(typ, farbe, emit=None):
    return bau.material(typ, farbe, emit=emit)


R = 2.0                 # halbe Kantenlänge eines Raster-Stücks
B_BORD = 0.15           # Breite des Bordsteins oben
F_BORD = 0.02           # Fase an der Straßenkante des Bordsteins
DECAL = 0.001


# ------------------------------------------------------------------------------
# Hilfen
# ------------------------------------------------------------------------------

def _vieleck(m, pts, mat, richtung):
    """Fläche aus pts (3D); doppelte Ecken (gekappte Bögen) fallen weg, unter drei Ecken nichts."""
    aus = []
    for p in pts:
        if not aus or max(abs(p[i] - aus[-1][i]) for i in range(3)) > 1e-6:
            aus.append(p)
    while len(aus) > 2 and max(abs(aus[0][i] - aus[-1][i]) for i in range(3)) <= 1e-6:
        aus.pop()
    if len(aus) >= 3:
        m.poly(aus, mat, richtung)


def _seiten(m, mat, z0, z1, seiten="-x +x -y +y"):
    """Seitenflächen des Raster-Stücks (sichtbar nur am Rand der Stadt)."""
    for s in seiten.split():
        m.rf(s, R if s[0] == "+" else -R, (-R, R), (z0, z1), mat)


def strassen_mats():
    return {"asphalt": M("beton", STR_ASPHALT), "dunkel": M("beton", "#424244"), "rinne": M("stein", "#8e8a83"),
            "marke": M("lack", STR_MARKE), "unten": M("beton", "#57554f"), "deckel": M("metall", "#3a3836")}


def kanaldeckel(m, x, y, deckel, rand, r=0.31):
    """Runder Schachtdeckel mit Rand und Rippen, flach auf dem Asphalt."""
    teile.ebene(m, bau.kreis(r + 0.04, 10, mitte=(x, y)), rand, "z", 0.0025, 1)
    teile.ebene(m, bau.kreis(r, 10, mitte=(x, y)), deckel, "z", 0.004, 1)
    for d in (-0.14, -0.07, 0.0, 0.07, 0.14):
        h = math.sqrt(max(r * r - d * d, 0.0)) - 0.06
        m.rf("+z", 0.005, (x - h, x + h), (y + d - 0.011, y + d + 0.011), rand)


def reifenspuren(m, mat, z):
    for a, b in ((-1.05, -0.72), (0.52, 0.86)):
        m.rf("+z", z, (a, b), (-R, R), mat)


def klumpen(m, mitte, r, rz, seg, ringe, mat, seed=1.0, zack=0.12):
    """Unregelmäßige Kugel aus Dreiecken (Baumkrone, Busch): Radien leicht verrauscht, flach schattiert."""
    cx, cy, cz = mitte
    pts = [(cx, cy, cz - rz)]
    for i in range(1, ringe):
        a = -0.5 * math.pi + math.pi * i / ringe
        for k in range(seg):
            w = 2 * math.pi * (k + 0.5 * (i % 2)) / seg + seed
            f = 1.0 + zack * math.sin(seed * 12.9898 + i * 78.233 + k * 37.719)
            pts.append((cx + r * f * math.cos(a) * math.cos(w), cy + r * f * math.cos(a) * math.sin(w),
                        cz + rz * f * math.sin(a)))
    pts.append((cx, cy, cz + rz))
    oben = len(pts) - 1

    def ix(i, k):
        return 1 + (i - 1) * seg + (k % seg)
    flaechen = []
    for k in range(seg):
        flaechen.append([0, ix(1, k), ix(1, k + 1)])
        flaechen.append([oben, ix(ringe - 1, k), ix(ringe - 1, k + 1)])
    for i in range(1, ringe - 1):
        for k in range(seg):
            # Ring i+1 ist gegen Ring i um einen halben Schritt versetzt: Zickzack aus Dreiecken
            if i % 2:
                flaechen.append([ix(i, k), ix(i, k + 1), ix(i + 1, k)])
                flaechen.append([ix(i, k + 1), ix(i + 1, k + 1), ix(i + 1, k)])
            else:
                flaechen.append([ix(i, k), ix(i, k + 1), ix(i + 1, k + 1)])
                flaechen.append([ix(i, k), ix(i + 1, k + 1), ix(i + 1, k)])
    netz_aussen(m, pts, flaechen, mat, innen=mitte)


# ------------------------------------------------------------------------------
# Straße gerade, Kreuzung, Kurve
# ------------------------------------------------------------------------------

@modell("strasse_gerade")
def strasse_gerade(m):
    """Ein Fahrstreifen: Rinne aus Steinplatten am Rand −X, halbe Mittellinie am Rand +X, Reifenspuren, ein
    Flicken, ein Riss, ein Ölfleck (Schachtdeckel liegen nur in den Kreuzungsfeldern)."""
    mt = strassen_mats()
    xr = -R + STR_RINNE
    m.rf("+z", 0.0, (xr, R), (-R, R), mt["asphalt"])
    m.rf("+z", 0.0, (-R, xr), (-R, R), mt["rinne"])
    for k in range(9):                                   # Fugen der Rinnenplatten, an den Rändern halb
        y = -R + 0.5 * k
        m.rf("+z", DECAL, (-R, xr), (max(y - 0.006, -R), min(y + 0.006, R)), mt["unten"])
    m.rf("+z", DECAL, (xr - 0.012, xr), (-R, R), mt["unten"])
    reifenspuren(m, mt["dunkel"], DECAL)
    # ein Flicken, Riss, Ölfleck
    m.poly([(-0.55, 0.95, 0.002), (0.05, 0.88, 0.002), (0.12, 1.42, 0.002), (-0.48, 1.50, 0.002)], mt["unten"],
           (0.0, 0.0, 1.0))
    teile.riss(m, [(0.20, -0.62), (0.36, -0.28), (0.30, 0.02), (0.47, 0.36)], 0.022, mt["dunkel"], "z", 0.0025, 1)
    teile.ebene(m, teile.fleck((-0.12, 0.20), 0.15, n=7, seed=4, zack=0.35, streck=(1.0, 1.7)), mt["dunkel"],
                "z", 0.0018, 1)
    hb, hl = STR_LINIE
    m.rf("+z", 0.003, (R - hb, R), (-hl, hl), mt["marke"])
    _seiten(m, mt["unten"], -STR_DICKE, 0.0)


@modell("strasse_kreuzung")
def strasse_kreuzung(m):
    """Asphaltfeld einer Kreuzung oder Innenecke einer Kurve: halbe Mittellinie an den Rändern +X und +Y,
    Bremsspur, Flicken, Riss, Schachtdeckel."""
    mt = strassen_mats()
    m.rf("+z", 0.0, (-R, R), (-R, R), mt["asphalt"])
    m.poly([(-1.70, -1.60, 0.002), (-0.70, -1.72, 0.002), (-0.62, -0.95, 0.002), (-1.62, -0.88, 0.002)],
           mt["unten"], (0.0, 0.0, 1.0))
    for d in (0.0, 0.42):                                # Bremsspur, schräg
        a, b = (-0.10 + d, 1.55), (0.55 + d, 0.10)
        teile.riss(m, [a, ((a[0] + b[0]) / 2 + 0.05, (a[1] + b[1]) / 2), b], 0.05, mt["dunkel"], "z", 0.0026, 1)
    teile.riss(m, [(1.30, -1.70), (1.18, -1.30), (1.34, -0.95), (1.22, -0.55)], 0.02, mt["dunkel"], "z", 0.0025, 1)
    kanaldeckel(m, -0.25, -0.20, mt["deckel"], mt["dunkel"])
    hb, hl = STR_LINIE
    m.rf("+z", 0.003, (R - hb, R), (-hl, hl), mt["marke"])
    m.rf("+z", 0.003, (-hl, hl), (R - hb, R), mt["marke"])
    _seiten(m, mt["unten"], -STR_DICKE, 0.0)


def _strahl(C, r, w):
    """Punkt im Abstand r von C unter dem Winkel w, an den Rändern x = −R und y = −R des Stücks gekappt."""
    c, s = math.cos(w), math.sin(w)
    t = r
    if c < -1e-9:
        t = min(t, (-R - C[0]) / c)
    if s < -1e-9:
        t = min(t, (-R - C[1]) / s)
    return (C[0] + t * c, C[1] + t * s)


@modell("strasse_kurve")
def strasse_kurve(m):
    """Außenecke einer zweispurigen Kurve: Asphalt im Viertelkreis um die Ecke +X+Y, Rinne und Bordstein im Bogen
    (Radius 4 m), außen Gehweg mit Plattenfugen, ein Straßenablauf in der Rinne."""
    asphalt = M("beton", STR_ASPHALT)
    rinne = M("stein", "#8e8a83")
    bord = M("stein", "#b3afa6")
    platte = M("beton", "#a39f96")
    unten = M("beton", "#6f6b64")
    metall = M("metall", "#3a3836")
    C = (R, R)
    zb = STR_BORD
    r_a, r_b = 2 * R - STR_RINNE, 2 * R
    r_f, r_o = r_b + F_BORD, r_b + B_BORD
    w1 = math.pi + math.acos(2 * R / r_o)            # Hinterkante des Bordsteins trifft den Rand x = −R
    w2 = 1.5 * math.pi - math.acos(2 * R / r_o)      # … und den Rand y = −R
    n = 12
    ws = sorted({math.pi + 0.5 * math.pi * k / n for k in range(n + 1)} | {w1, w2})

    def bogen(r, z):
        return [(*_strahl(C, r, w), z) for w in ws]
    A, I, P, Pz = bogen(r_a, 0.0), bogen(r_a, 0.0), bogen(r_b, 0.0), bogen(r_b, zb - F_BORD)
    F, O = bogen(r_f, zb), bogen(r_o, zb)
    hoch = (0.0, 0.0, 1.0)
    # Asphalt: Fächer um die Ecke; Rinne als Band
    m.netz([(C[0], C[1], 0.0)] + A, [[0, i + 1, i + 2] for i in range(len(A) - 1)], asphalt)
    for i in range(len(ws) - 1):
        j = i + 1
        _vieleck(m, [I[i], P[i], P[j], I[j]], rinne, hoch)
        innen = (C[0] - (P[i][0] + P[j][0]) / 2, C[1] - (P[i][1] + P[j][1]) / 2)
        _vieleck(m, [P[i], P[j], Pz[j], Pz[i]], bord, (innen[0], innen[1], 0.0))
        _vieleck(m, [Pz[i], Pz[j], F[j], F[i]], bord, (innen[0], innen[1], 1.0))
        _vieleck(m, [F[i], O[i], O[j], F[j]], bord, hoch)
    # Gehweg außerhalb des Bordsteins: Fächer von der Ecke −X−Y
    K = (-R, -R, zb)
    S = [O[i] for i, w in enumerate(ws) if w1 - 1e-9 <= w <= w2 + 1e-9]
    for a, b in zip(S, S[1:]):
        _vieleck(m, [K, a, b], platte, hoch)

    def x_bogen(y):
        return C[0] - math.sqrt(max(r_o * r_o - (y - C[1]) ** 2, 0.0))

    def y_bogen(x):
        return C[1] - math.sqrt(max(r_o * r_o - (x - C[0]) ** 2, 0.0))
    # Plattenfugen wie beim Gehweg (35 × 40 cm), bis kurz vor den Bordstein
    for k in range(1, 9):
        x = -R + 0.35 * k
        ye = y_bogen(x) - 0.03
        if ye > -R + 0.05:
            m.rf("+z", zb + DECAL, (x - 0.005, x + 0.005), (-R, ye), unten)
    for k in range(1, 8):
        y = -R + 0.40 * k
        xe = x_bogen(y) - 0.03
        if xe > -R + 0.05:
            m.rf("+z", zb + DECAL, (-R, xe), (y - 0.005, y + 0.005), unten)
    # Straßenablauf (Gitter) in der Rinne
    wm = 1.25 * math.pi
    g = (C[0] + (r_a + STR_RINNE / 2) * math.cos(wm), C[1] + (r_a + STR_RINNE / 2) * math.sin(wm))
    with m.trafo(bau.T(g[0], g[1], 0.0) @ bau.R(math.degrees(wm), 'Z')):
        m.rf("+z", 0.002, (-0.11, 0.11), (-0.24, 0.24), metall)
        for k in range(5):
            y = -0.18 + 0.09 * k
            m.rf("+z", 0.003, (-0.07, 0.07), (y - 0.015, y + 0.015), unten)
    # Seiten: unten der Straßenkörper, an den Rändern −X und −Y darüber der Gehweg
    _seiten(m, unten, -STR_DICKE, 0.0)
    m.rf("-x", -R, (-R, R), (0.0, zb), unten)
    m.rf("-y", -R, (-R, R), (0.0, zb), unten)


# ------------------------------------------------------------------------------
# Gehweg, Rasen
# ------------------------------------------------------------------------------

@modell("gehweg")
def gehweg(m):
    """Gehwegplatten 35 × 40 cm, Kleinpflasterstreifen und Bordstein (Kante +X, zur Rinne der Straße),
    eine ausgetauschte Platte, eine gesprungene, Kaugummiflecken, eine Schieberkappe."""
    platte = M("beton", "#a39f96")
    fuge = M("beton", "#7c786f")
    bord = M("stein", "#b3afa6")
    dunkel = M("beton", "#8f8b83")
    deckel = M("metall", "#4a4845")
    zb = STR_BORD
    xb = R - B_BORD                  # Hinterkante des Bordsteins
    xp = xb - 0.35                   # Ende der Platten, dazwischen Kleinpflaster
    m.rf("+z", zb, (-R, xp), (-R, R), platte)
    m.rf("+z", zb, (xp, xb), (-R, R), dunkel)
    # Bordstein: Oberseite, Fase und Stirn zur Straße, Stoßfugen alle 1 m
    m.rf("+z", zb, (xb, R - F_BORD), (-R, R), bord)
    m.poly([(R - F_BORD, -R, zb), (R, -R, zb - F_BORD), (R, R, zb - F_BORD), (R - F_BORD, R, zb)], bord,
           (1.0, 0.0, 1.0))
    m.rf("+x", R, (-R, R), (0.0, zb - F_BORD), bord)
    for k in range(5):
        y = -R + 1.0 * k
        a, b = max(y - 0.004, -R), min(y + 0.004, R)
        m.rf("+z", zb + DECAL, (xb, R - F_BORD), (a, b), fuge)
    # Plattenfugen (an den Rändern halb, so passen Stücke aneinander), Fugen im Pflasterstreifen
    for k in range(11):
        x = -R + 0.35 * k
        m.rf("+z", zb + DECAL, (max(x - 0.005, -R), x + 0.005), (-R, R), fuge)
    for k in range(11):
        y = -R + 0.40 * k
        m.rf("+z", zb + DECAL, (-R, xp), (max(y - 0.005, -R), min(y + 0.005, R)), fuge)
    for x in (xp + 0.12, xp + 0.24):
        m.rf("+z", zb + DECAL, (x - 0.003, x + 0.003), (-R, R), fuge)
    m.rf("+z", zb + DECAL, (xb - 0.006, xb), (-R, R), fuge)
    # ausgetauschte Platte, gesprungene Platte, Kaugummi, Schieberkappe
    m.rf("+z", zb + 0.0015, (-0.945, -0.605), (0.405, 0.795), dunkel)
    teile.riss(m, [(0.42, -1.18), (0.55, -1.02), (0.50, -0.90), (0.66, -0.82)], 0.01, fuge, "z", zb + 0.0015, 1)
    for (x, y), r, s in (((-1.30, -0.55), 0.018, 1), ((-0.20, 1.10), 0.015, 3), ((0.80, 0.35), 0.02, 6),
                         ((-1.60, 1.55), 0.014, 8)):
        teile.ebene(m, teile.fleck((x, y), r, n=6, seed=s, zack=0.3), fuge, "z", zb + 0.0015, 1)
    m.rf("+z", zb + 0.002, (0.92, 1.10), (-0.42, -0.24), deckel)
    m.rf("+z", zb + 0.003, (0.95, 1.07), (-0.34, -0.32), fuge)
    _seiten(m, fuge, 0.0, zb, "-x -y +y")


@modell("rasen")
def rasen(m):
    """Rasenstück: hellere und dunklere Flecken, Grasbüschel, Gänseblümchen und Löwenzahn, ein Maulwurfshügel."""
    gras = M("pflanze", "#5f7f3b")
    dunkel = M("pflanze", "#4b6a2f")
    hell = M("pflanze", "#7a9447")
    erde = M("stein", "#5a4532")
    weiss = M("pflanze", "#ebe8dc")
    gelb = M("pflanze", "#d9b93d")
    zb = STR_BORD
    m.rf("+z", zb, (-R, R), (-R, R), gras)
    for (x, y), r, s, mat in (((-1.1, 0.9), 0.55, 2, hell), ((0.9, -1.0), 0.48, 5, hell), ((0.6, 1.2), 0.40, 7, dunkel),
                              ((-1.2, -1.1), 0.36, 3, dunkel), ((0.0, 0.0), 0.30, 9, hell)):
        teile.ebene(m, teile.fleck((x, y), r, n=8, seed=s, zack=0.35, streck=(1.3, 0.9)), mat, "z", zb + 0.002, 1)
    # Grasbüschel: dreiseitige Spitzen, leicht schief
    for k in range(18):
        x = -1.8 + ((k * 0.618034) % 1.0) * 3.6
        y = -1.8 + ((k * 0.414214 + 0.3) % 1.0) * 3.6
        h = 0.045 + 0.02 * ((k * 7) % 3) / 2
        r = 0.05
        pts = [(x + r * math.cos(w), y + r * math.sin(w), zb) for w in (0.3 + k, 2.4 + k, 4.5 + k)]
        pts.append((x + 0.012, y - 0.01, zb + h))
        netz_aussen(m, pts, [[0, 1, 3], [1, 2, 3], [2, 0, 3]], dunkel, innen=(x, y, zb + 0.01))
    # Blümchen: kleine Rauten mit Mitte
    for k in range(14):
        x = -1.85 + ((k * 0.754877) % 1.0) * 3.7
        y = -1.85 + ((k * 0.569840 + 0.5) % 1.0) * 3.7
        mat = weiss if k % 3 else gelb
        s = 0.022
        m.poly([(x - s, y, zb + 0.004), (x, y - s, zb + 0.004), (x + s, y, zb + 0.004), (x, y + s, zb + 0.004)], mat,
               (0.0, 0.0, 1.0))
        if mat is weiss:
            m.rf("+z", zb + 0.005, (x - 0.006, x + 0.006), (y - 0.006, y + 0.006), gelb)
    # Maulwurfshügel
    m.dreh([(0.24, 0.0), (0.14, 0.05), (0.0, 0.075)], 6, erde, M=bau.T(1.15, 0.55, zb), glatt=None)
    _seiten(m, erde, 0.0, zb)


# ------------------------------------------------------------------------------
# Bäume, Hecke, Blumenbeet
# ------------------------------------------------------------------------------

@modell("baum_linde")
def baum_linde(m):
    """Linde: kräftiger, unten verdickter Stamm, drei Äste, breite runde Krone aus fünf Laubballen."""
    rinde = M("holz", "#5c4f43")
    laub = M("pflanze", "#4b6b34")
    laub2 = M("pflanze", "#5c7f3d")
    m.dreh([(0.24, 0.0), (0.17, 0.28), (0.15, 1.6), (0.12, 2.9)], 7, rinde, glatt=None)
    for a, b in (((0.0, 0.0, 2.3), (0.95, 0.35, 3.45)), ((0.0, 0.0, 2.5), (-0.85, 0.45, 3.55)),
                 ((0.0, 0.0, 2.7), (0.15, -0.90, 3.6))):
        m.zyl(a, b, 0.065, 4, rinde, deckel=(False, False), glatt=None)
    klumpen(m, (0.0, 0.0, 3.95), 1.55, 1.40, 9, 5, laub, seed=0.3)
    for (x, y, z), r, s in (((1.02, 0.30, 3.55), 0.88, 1.1), ((-1.00, 0.25, 3.65), 0.90, 2.3),
                            ((0.15, -1.0, 3.70), 0.85, 3.7), ((0.05, 0.95, 3.75), 0.80, 4.9)):
        klumpen(m, (x, y, z), r, r * 0.85, 7, 4, laub2, seed=s)
    klumpen(m, (0.20, -0.10, 4.98), 0.82, 0.80, 7, 4, laub2, seed=6.1)


def _tannen_stufe(m, z0, z1, r, n, mat, dreh=0.0):
    """Stufe einer Tanne: Spitze oben, unten ein Stern aus hängenden Zweigspitzen, darunter hohl nach oben."""
    pts = [(0.0, 0.0, z1)]
    for k in range(2 * n):
        w = math.pi * k / n + dreh
        rr = r if k % 2 == 0 else r * 0.70
        z = z0 if k % 2 == 0 else z0 + 0.12 * r
        pts.append((rr * math.cos(w), rr * math.sin(w), z))
    pts.append((0.0, 0.0, z0 + 0.32 * r))
    b = len(pts) - 1
    flaechen = []
    for k in range(2 * n):
        a, c = 1 + k, 1 + (k + 1) % (2 * n)
        flaechen.append([0, a, c])
        flaechen.append([b, c, a])
    netz_aussen(m, pts, flaechen, mat, innen=(0.0, 0.0, (z0 + z1) / 2))
    return pts


@modell("baum_tanne")
def baum_tanne(m):
    """Fichte/Tanne: sechs Stufen mit hängenden Zweigspitzen, unten schaut der Stamm heraus."""
    rinde = M("holz", "#4e3b2c")
    gruen = M("pflanze", "#2c4a3b")
    gruen2 = M("pflanze", "#35573f")
    m.dreh([(0.17, 0.0), (0.12, 0.25), (0.08, 1.5)], 6, rinde, glatt=None)
    stufen = [(0.55, 2.25, 1.40), (1.35, 3.00, 1.20), (2.10, 3.70, 0.99), (2.85, 4.40, 0.78), (3.55, 5.05, 0.57),
              (4.25, 5.80, 0.36)]
    for i, (z0, z1, r) in enumerate(stufen):
        _tannen_stufe(m, z0, z1, r, 7, gruen if i % 2 == 0 else gruen2, dreh=0.21 * i)


@modell("baum_birke")
def baum_birke(m):
    """Birke: schlanker, leicht schiefer weißer Stamm mit schwarzen Flecken, dünne Äste, lockere helle Krone."""
    rinde = M("holz", "#e4e0d6")
    fleck = M("holz", "#2a2826")
    laub = M("pflanze", "#8aa64a")
    laub2 = M("pflanze", "#76963e")
    seg = 6

    def mitte(z):
        return (0.10 * math.sin(z * 0.7), 0.04 * math.sin(z * 1.3), z)

    def radius(z):
        return 0.12 - 0.016 * z
    zs = [0.0, 0.5, 1.6, 2.8, 4.0, 4.7]
    ringe = []
    for z in zs:
        cx, cy, _ = mitte(z)
        r = radius(z)
        ringe.append([(cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg), z)
                      for k in range(seg)])
    m.loft(ringe, rinde, deckel=(False, True))
    # dunkle Flecken (Borkenrisse) auf zwei oder drei Facetten, quer
    for z, k0, nk in ((0.35, 0, 3), (0.80, 3, 2), (1.25, 1, 2), (1.75, 4, 3), (2.30, 2, 2), (2.90, 5, 2),
                      (3.40, 0, 2), (3.90, 3, 2)):
        h = 0.035 if nk == 3 else 0.025
        cx0, cy0, _ = mitte(z)
        cx1, cy1, _ = mitte(z + h)
        r0, r1 = radius(z) * 1.04, radius(z + h) * 1.04
        for k in range(k0, k0 + nk):
            w0, w1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
            pts = [(cx0 + r0 * math.cos(w0), cy0 + r0 * math.sin(w0), z),
                   (cx0 + r0 * math.cos(w1), cy0 + r0 * math.sin(w1), z),
                   (cx1 + r1 * math.cos(w1), cy1 + r1 * math.sin(w1), z + h),
                   (cx1 + r1 * math.cos(w0), cy1 + r1 * math.sin(w0), z + h)]
            wm = (w0 + w1) / 2
            m.poly(pts, fleck, (math.cos(wm), math.sin(wm), 0.0))
    for a, b in (((0.05, 0.0, 2.6), (0.85, 0.25, 3.5)), ((0.0, 0.03, 3.1), (-0.80, 0.30, 4.0)),
                 ((0.0, 0.0, 3.6), (0.30, -0.70, 4.5))):
        m.zyl(a, b, 0.032, 4, rinde, deckel=(False, False), glatt=None)
    klumpen(m, (0.05, 0.0, 4.10), 0.95, 1.50, 8, 5, laub, seed=0.7, zack=0.14)
    for (x, y, z), r, rz, s in (((0.66, 0.15, 3.40), 0.70, 0.62, 1.9), ((-0.60, -0.10, 3.85), 0.72, 0.66, 3.1),
                                ((0.05, 0.70, 4.50), 0.62, 0.60, 4.4), ((-0.10, -0.68, 3.55), 0.62, 0.58, 2.6),
                                ((0.0, -0.05, 5.40), 0.40, 0.40, 5.6)):
        klumpen(m, (x, y, z), r, rz, 6, 4, laub2, seed=s, zack=0.16)


@modell("hecke")
def hecke(m):
    """Geschnittene Hecke (Hainbuche): oben unregelmäßig gewölbt, ein paar Triebe schauen heraus, unten dunkler."""
    gruen = M("pflanze", "#3e5e2f")
    trieb = M("pflanze", "#4f7337")
    holz = M("holz", "#3f3225")
    L, B, H = 2.0, 0.40, 1.24

    def hoehe(x, y):
        rand = abs(abs(y) - B) < 1e-6
        mitte = abs(y) < 1e-6
        z = H + 0.03 * math.sin(3.1 * x + 0.7) + 0.02 * math.sin(7.3 * x)
        if rand:
            return z - 0.10
        if not mitte:
            return z - 0.025
        return z
    m.hoehenfeld(-L, -B, L, B, 12, 4, hoehe, gruen, rand=0.0, glatt=None)
    for s in (-1, 1):
        m.rf("-y" if s < 0 else "+y", s * (B + DECAL), (-L + 0.02, L - 0.02), (0.0, 0.14), holz)
    for (x, y, z), r, sd in (((-1.45, -0.15, 1.24), 0.16, 1.0), ((-0.35, 0.18, 1.27), 0.14, 2.0),
                             ((0.80, -0.05, 1.26), 0.17, 3.0), ((1.65, 0.20, 1.22), 0.13, 4.0),
                             ((0.25, -0.34, 0.75), 0.09, 5.0), ((-1.00, 0.34, 0.55), 0.09, 6.0)):
        klumpen(m, (x, y, z), r, r * 0.75, 5, 3, trieb, seed=sd, zack=0.2)


@modell("blumenbeet")
def blumenbeet(m):
    """Achteckiges Hochbeet mit Natursteinrand: Erde, in der Mitte eine Buchskugel, im Kreis Blattbüschel mit
    roten und gelben Tulpen."""
    stein = M("stein", "#a8a294")
    erde = M("stein", "#4b3626")
    blatt = M("pflanze", "#4f7a3d")
    buchs = M("pflanze", "#355a2f")
    rot = M("pflanze", "#b8383a")
    gelb = M("pflanze", "#dcb43c")
    ro = 1.80 / math.cos(math.pi / 8)
    ri = ro - 0.22
    zr, ze = 0.40, 0.30
    m.dreh([(ro, 0.0), (ro, zr - 0.04), (ro - 0.03, zr), (ri + 0.03, zr), (ri, zr - 0.04), (ri, ze)], 8, stein,
           glatt=None)
    teile.ebene(m, bau.kreis(ri, 8), erde, "z", ze, 1)
    klumpen(m, (0.0, 0.0, ze + 0.08), 0.20, 0.14, 6, 3, buchs, seed=0.5, zack=0.1)
    for k in range(8):
        w = 2 * math.pi * k / 8 + math.pi / 8
        cx, cy = 1.05 * math.cos(w), 1.05 * math.sin(w)
        klumpen(m, (cx, cy, ze + 0.03), 0.24, 0.10, 4, 3, blatt, seed=k + 0.3, zack=0.15)
        for j, d in enumerate((-0.10, 0.10)):
            px, py = cx + d * math.cos(w + 1.57), cy + d * math.sin(w + 1.57)
            m.kugel((px, py, ze + 0.17), 0.045, 4, 2, rot if (k + j) % 2 == 0 else gelb, rz=0.05, glatt=None)


# ------------------------------------------------------------------------------
# Statue
# ------------------------------------------------------------------------------

@modell("statue")
def statue(m):
    """Bronzestatue des Waffel-Gründers auf einem Steinsockel: Mantel, die rechte Hand hebt eine goldene Waffel,
    links ein Buch. Grünspan läuft den Sockel herunter, Tauben haben ihre Spuren hinterlassen."""
    hell = M("stein", "#bdb6a7")
    dunkel = M("stein", "#8d867a")
    bronze = M("metall", "#5d7a66")
    gold = M("gold", "#c9a24c")
    weiss = M("lack", "#e6e3da")
    # Sockel: Stufe, Fuß mit Profil, Schaft, Gesims
    m.quader((-0.80, -0.80, 0.0), (0.80, 0.80, 0.22), dunkel, fase=0.02, kanten="+z")
    m.quader((-0.64, -0.64, 0.22), (0.64, 0.64, 0.42), hell, fase=0.03, kanten="+z", ohne="-z")
    m.quader((-0.54, -0.54, 0.42), (0.54, 0.54, 1.62), hell, ohne="-z +z")
    m.quader((-0.62, -0.62, 1.62), (0.62, 0.62, 1.78), dunkel, fase=0.035, kanten="+z -z")
    # Tafel mit Jahreszahl, Grünspan-Spuren darunter
    ys = -0.54
    m.quader((-0.30, ys - 0.012, 0.92), (0.30, ys, 1.30), gold, fase=0.006, kanten="-y", ohne="+y")
    teile.schrift(m, "1902", (0.0, ys - 0.014, 1.11), 0.11, bronze)
    for x, z1 in ((-0.18, 0.55), (0.05, 0.70), (0.22, 0.48)):
        teile.riss(m, [(x, 0.92), (x + 0.01, 0.80), (x - 0.008, z1)], 0.022, bronze, "y", ys - 0.002, -1)
    for x, z1 in ((-0.35, 1.25), (0.40, 1.10)):
        teile.riss(m, [(x, 1.62), (x - 0.01, 1.45), (x + 0.01, z1)], 0.02, bronze, "y", ys - 0.002, -1)
    for (x, y), r, s in (((-0.42, -0.50), 0.03, 1), ((0.30, -0.45), 0.025, 2), ((0.48, 0.36), 0.035, 3),
                         ((-0.20, 0.52), 0.02, 4)):
        teile.ebene(m, teile.fleck((x, y), r, n=6, seed=s, zack=0.35), weiss, "z", 1.781, 1)
    # Figur: Bronzeplatte, Schuhe, Beine, Mantel, Kopf
    zf = 1.88
    m.quader((-0.34, -0.34, 1.78), (0.34, 0.34, zf), bronze, fase=0.01, kanten="+z", ohne="-z")
    for sx in (-1, 1):
        x = sx * 0.11
        m.quader((x - 0.06, -0.21, zf), (x + 0.06, 0.06, zf + 0.08), bronze, fase=0.02, kanten="+z")
        teile.schlauch(m, [(x, -0.03, zf + 0.06), (x * 1.1, 0.0, 2.58)], [0.075, 0.095], 6, bronze, glatt=None)
    reihen = [(2.40, 0.30, -0.25, 0.31), (2.80, 0.265, -0.20, 0.23), (3.12, 0.225, -0.155, 0.165),
              (3.45, 0.27, -0.175, 0.165), (3.68, 0.31, -0.15, 0.15), (3.78, 0.15, -0.095, 0.10),
              (3.85, 0.075, -0.065, 0.065)]
    ringe = [se_ring(z, a, yv, yh, 10, 2.2) for z, a, yv, yh in reihen]
    huelle(m, ringe, lambda *a: bronze, oben=True, unten=True, glatt=None)
    m.kugel((0.0, -0.01, 3.99), 0.115, 8, 5, bronze, rz=0.145, glatt=None)
    m.kugel((0.0, -0.13, 3.97), 0.025, 4, 2, bronze, rz=0.035, glatt=None)            # Nase
    m.kugel((0.02, -0.01, 4.128), 0.035, 4, 2, weiss, rz=0.012, glatt=None)           # Taubendreck
    # rechter Arm (−X) gehoben mit der goldenen Waffel, linker Arm hält ein Buch
    teile.schlauch(m, [(-0.27, 0.0, 3.64), (-0.42, -0.12, 3.92), (-0.40, -0.22, 4.24)], [0.085, 0.072, 0.056], 6,
                   bronze, glatt=None)
    m.kugel((-0.40, -0.235, 4.29), 0.05, 5, 3, bronze, glatt=None)
    with m.trafo(bau.T(-0.40, -0.25, 4.36) @ bau.R(-18.0, 'X') @ bau.R(12.0, 'Y')):
        m.quader((-0.11, -0.08, -0.016), (0.11, 0.08, 0.016), gold, fase=0.012, kanten="z")
        for k in (-1, 0, 1):
            m.quader((k * 0.055 - 0.008, -0.075, 0.016), (k * 0.055 + 0.008, 0.075, 0.026), gold, ohne="-z")
        for k in (-1, 1):
            m.quader((-0.105, k * 0.04 - 0.008, 0.016), (0.105, k * 0.04 + 0.008, 0.026), gold, ohne="-z")
    teile.schlauch(m, [(0.27, 0.0, 3.64), (0.36, 0.03, 3.34), (0.29, -0.13, 3.16)], [0.085, 0.072, 0.056], 6,
                   bronze, glatt=None)
    m.kugel((0.27, -0.16, 3.15), 0.05, 5, 3, bronze, glatt=None)
    m.quader((0.20, -0.25, 3.02), (0.33, -0.12, 3.30), bronze, fase=0.01)
    m.rf("-y", -0.252, (0.21, 0.32), (3.04, 3.28), gold)


# ------------------------------------------------------------------------------
# Kleines Haus, kleiner Laden
# ------------------------------------------------------------------------------

@modell("kleines_haus")
def kleines_haus(m):
    """Kleines Einfamilienhaus: Putz, rotes Satteldach mit Ziegelreihen, Schornstein, Haustür mit Vordach,
    Lampe und Stufen, Blumenkästen; abends leuchten einzelne Fenster."""
    putz = M("beton", "#dccfb6")
    dach = M("keramik", "#8c4a38")
    rahmen = M("lack", "#eceae4")
    glas = M("glas", "#43525b")
    licht = M("leuchtend", "#ffd9a0", emit=1.0)
    holz = M("holz", "#6b4a31")
    mt = {"rahmen": rahmen, "glas": glas, "dunkel": glas, "licht": licht, "bank": rahmen}
    X, Y, ZB = 3.3, 3.1, 0.32                 # Wände außen, Fußboden innen
    ZF, NEIG, YT, XT, DD = 5.40, 0.775, 3.55, 3.62, 0.14
    cos_n = 1.0 / math.hypot(1.0, NEIG)

    def zm(y):                                # Mittelebene der Dachplatten
        return ZF - NEIG * abs(y)
    zw = zm(Y) - DD / 2 / cos_n + 0.03        # Wandoberkante (steckt etwas im Dach)
    # Wände: vorne mit Tür und zwei Fenstern, Seiten mit Giebel, hinten glatt
    tuer = (-0.50, 0.50, ZB, 2.42)
    f_l, f_r = (-2.35, -1.25, 1.05, 2.30), (1.25, 2.35, 1.05, 2.30)
    teile.wand(m, -X, X, -Y, -Y + 0.25, 0.0, zw, [tuer, f_l, f_r], putz, oben=False, unten=False, links=False,
               rechts=False)
    giebel = [(-Y, 0.0), (Y, 0.0), (Y, zw), (0.0, zm(0.0) - DD / 2 / cos_n + 0.03), (-Y, zw)]
    teile.ebene(m, giebel, putz, "x", -X, -1)
    teile.ebene(m, giebel, putz, "x", X, 1)
    m.rf("+y", Y, (-X, X), (0.0, zw), putz)
    m.rf("-y", -Y - DECAL, (-X, X), (0.0, ZB - 0.02), dach)                      # Sockel
    teile.fenster_vorne(m, *f_l, -Y, 0.12, mt, spalten=2, bank=0.05)
    teile.fenster_vorne(m, *f_r, -Y, 0.12, mt, spalten=2, bank=0.05, licht=True)
    teile.fenster_flach(m, "+y", Y, (-2.35, -1.25), (1.05, 2.30), mt)
    teile.fenster_flach(m, "+y", Y, (1.25, 2.35), (1.05, 2.30), mt, licht=True)
    for s in (-1, 1):
        teile.fenster_flach(m, "+x" if s > 0 else "-x", s * X, (-1.70, -0.60), (1.05, 2.30), mt)
    teile.fenster_flach(m, "+x", X, (-0.40, 0.40), (3.35, 4.05), mt, licht=True)
    teile.fenster_flach(m, "-x", -X, (-0.40, 0.40), (3.35, 4.05), mt)
    # Haustür mit Glasausschnitt, Griff; Stufen; Vordach auf Konsolen; Lampe
    yt = -Y + 0.12
    m.rf("-y", yt, (tuer[0], tuer[1]), (ZB, tuer[3]), holz)
    m.rf("-y", yt - DECAL, (-0.16, 0.16), (1.75, 2.20), glas)
    m.quader((0.30, yt - 0.06, 1.28), (0.40, yt, 1.31), rahmen)
    m.quader((-0.85, -Y - 0.70, 0.0), (0.85, -Y, ZB / 2), dach, ohne="-z +y")
    m.quader((-0.85, -Y - 0.35, ZB / 2), (0.85, -Y, ZB), dach, ohne="-z +y")
    bau.platte3d(m, [(-0.85, -Y, 2.66), (0.85, -Y, 2.66), (0.85, -Y - 0.78, 2.52), (-0.85, -Y - 0.78, 2.52)], 0.06,
                 dach, oben=(0.0, 0.0, 1.0))
    for x in (-0.75, 0.75):
        m.stab((x, -Y, 2.18), (x, -Y - 0.62, 2.50), 0.05, 0.05, holz, normale=(1.0, 0.0, 0.0))
    m.quader((0.68, -Y - 0.10, 1.85), (0.82, -Y, 2.05), rahmen, ohne="+y")
    m.quader((0.70, -Y - 0.12, 1.88), (0.80, -Y - 0.10, 2.02), licht, ohne="+y")
    # Blumenkästen mit roten Geranien unter den vorderen Fenstern
    for xa, xb in ((f_l[0], f_l[1]), (f_r[0], f_r[1])):
        m.quader((xa - 0.02, -Y - 0.20, 0.82), (xb + 0.02, -Y - 0.06, 0.96), holz, ohne="+y")
        for k in range(3):
            x = xa + 0.18 + k * (xb - xa - 0.36) / 2
            klumpen(m, (x, -Y - 0.13, 1.00), 0.12, 0.07, 5, 3, dach, seed=k + xa, zack=0.2)
    # Dach: Platten, Ziegelreihen, First, Rinnen mit Fallrohren
    for s in (-1, 1):
        bau.platte3d(m, [(-XT, s * YT, zm(YT)), (XT, s * YT, zm(YT)), (XT, 0.0, ZF), (-XT, 0.0, ZF)], DD, dach,
                     oben=(0.0, 0.0, 1.0))
        ny, nz = s * NEIG * cos_n, cos_n
        for k in range(5):
            t0, t1 = k * 0.20, k * 0.20 + 0.23
            ya, yb = s * YT * (1 - t0), s * YT * (1 - t1)
            ua, ub = DD / 2 + 0.035, DD / 2 + 0.008
            reihe = [(-XT - 0.01, ya + ny * ua, zm(ya) + nz * ua), (XT + 0.01, ya + ny * ua, zm(ya) + nz * ua),
                     (XT + 0.01, yb + ny * ub, zm(yb) + nz * ub), (-XT - 0.01, yb + ny * ub, zm(yb) + nz * ub)]
            bau.platte3d(m, reihe, 0.015, dach, oben=(0.0, 0.0, 1.0))
        yr = s * (YT + 0.04)
        m.rohr([(-XT, yr, zm(YT) - 0.10), (XT, yr, zm(YT) - 0.10)], 0.05, 5, rahmen, deckel=(True, True), glatt=None)
        xr_ = s * (X + 0.08)
        m.rohr([(xr_, yr, zm(YT) - 0.12), (xr_, s * (Y + 0.08), zm(YT) - 0.35), (xr_, s * (Y + 0.08), 0.0)], 0.04, 5,
               rahmen, glatt=None)
    m.rohr([(-XT - 0.02, 0.0, ZF + 0.06), (XT + 0.02, 0.0, ZF + 0.06)], 0.09, 6, dach, deckel=(True, True), glatt=None)
    m.quader((1.45, 0.75, 4.20), (1.95, 1.25, 5.70), putz, ohne="-z")
    m.quader((1.40, 0.70, 5.70), (2.00, 1.30, 5.80), dach, fase=0.015, kanten="+z")


@modell("kleiner_laden")
def kleiner_laden(m):
    """Kleiner Feinkostladen mit Flachdach: zwei beleuchtete Auslagen mit Regalen, Glastür, Markise, Leuchtschild
    auf dem Dach, Bank und Kisten vor dem Laden, Klimagerät auf dem Dach."""
    wand = M("beton", "#d8d2c4")
    rahmen = M("metall", "#3c3f42")
    glas = M("glas", "#43525b")
    licht = M("leuchtend", "#ffe2b0", emit=1.2)
    stoff = M("stoff", "#2f5c63")
    holz = M("holz", "#8a5a36")
    mt = {"rahmen": rahmen, "glas": glas, "dunkel": glas, "licht": licht, "bank": rahmen}
    X, Y0, Y1, H, ZA, W = 3.8, -2.9, 3.9, 3.60, 3.85, 0.25
    fl, fr = (-3.45, -0.80, 0.45, 2.65), (0.80, 3.45, 0.45, 2.65)
    tuer = (-0.60, 0.60, 0.0, 2.65)
    teile.wand(m, -X, X, Y0, Y0 + W, 0.0, ZA, [fl, tuer, fr], wand, oben=True, unten=False)
    m.quader((-X, Y0 + W, 0.0), (-X + W, Y1, ZA), wand, ohne="-z -y")
    m.quader((X - W, Y0 + W, 0.0), (X, Y1, ZA), wand, ohne="-z -y")
    m.quader((-X + W, Y1 - W, 0.0), (X - W, Y1, ZA), wand, ohne="-z -x +x")
    m.rf("+z", H, (-X + W, X - W), (Y0 + W, Y1 - W), rahmen)
    for xa, xb, ya, yb in ((-X, X, Y0, Y0 + W), (-X, X, Y1 - W, Y1), (-X, -X + W, Y0 + W, Y1 - W),
                           (X - W, X, Y0 + W, Y1 - W)):
        m.quader((xa - 0.02, ya - 0.02 if ya == Y0 else ya, ZA), (xb + 0.02, yb + 0.02 if yb == Y1 else yb, ZA + 0.04),
                 rahmen, ohne="-z")
    m.rf("-y", Y0 - DECAL, (-X, X), (0.0, 0.40), rahmen)                         # Sockelblech
    # Auslagen: Rahmen und Sprossen vorne, dahinter beleuchtete Rückwand mit Regalen und Waren (ohne Glas,
    # damit sie nachts auch leuchten, wenn das Spiel Glas undurchsichtig zeichnet)
    tiefe = 0.55
    for xa, xb, za, zb in (fl, fr):
        yr = Y0 + tiefe
        m.rf("-y", yr, (xa, xb), (za, zb), licht)
        m.rf("+x", xa, (Y0 + W, yr), (za, zb), wand)
        m.rf("-x", xb, (Y0 + W, yr), (za, zb), wand)
        m.rf("-z", zb, (xa, xb), (Y0 + W, yr), wand)
        m.rf("+z", za, (xa, xb), (Y0, yr), holz)
        for z in (1.15, 1.80):
            m.quader((xa, yr - 0.28, z - 0.03), (xb, yr, z), rahmen, ohne="+y -x +x")
            x = xa + 0.08
            k = 0
            while x + 0.14 < xb - 0.05:
                w = 0.12 + 0.05 * (k % 3)
                mat = (holz, stoff, wand)[k % 3]
                m.quader((x, yr - 0.22, z), (x + w, yr - 0.04, z + 0.12 + 0.07 * ((k * 2) % 3) / 2), mat, ohne="-z +y")
                x += w + 0.05
                k += 1
        for x in (xa + (xb - xa) / 3, xa + 2 * (xb - xa) / 3):
            m.quader((x - 0.025, Y0 + 0.06, za), (x + 0.025, Y0 + 0.12, zb), rahmen, ohne="-z +z")
        m.quader((xa, Y0 + 0.04, zb - 0.06), (xb, Y0 + 0.12, zb), rahmen, ohne="-x +x")
        m.quader((xa, Y0 + 0.04, za), (xb, Y0 + 0.12, za + 0.05), rahmen, ohne="-x +x")
    teile.fenster_vorne(m, *tuer, Y0, 0.15, mt, spalten=1, oberlicht=0.40, bank=0, fuellung=0.25)
    m.quader((0.36, Y0 + 0.08, 0.95), (0.42, Y0 + 0.12, 1.45), rahmen)
    m.rf("-y", Y0 + 0.125 - 0.022 - DECAL, (-0.25, 0.25), (1.55, 1.75), licht)       # Schild „offen“
    # Markise mit Fallstange und Armen
    zm_, ye, ze = 2.92, Y0 - 1.10, 2.62
    m.quader((-3.55, Y0 - 0.14, zm_ - 0.03), (3.55, Y0, zm_ + 0.10), rahmen, fase=0.02, kanten="-y&+z", ohne="+y")
    bau.platte3d(m, [(-3.50, Y0 - 0.12, zm_), (3.50, Y0 - 0.12, zm_), (3.50, ye, ze), (-3.50, ye, ze)], 0.02, stoff,
                 oben=(0.0, 0.0, 1.0))
    m.rf("-y", ye - 0.011, (-3.50, 3.50), (ze - 0.20, ze), stoff)
    m.rf("+y", ye + 0.011, (-3.50, 3.50), (ze - 0.20, ze), stoff)
    m.rf("-y", ye - 0.012 - DECAL, (-3.50, 3.50), (ze - 0.17, ze - 0.15), wand)
    for x in (-2.9, 2.9):
        m.stab((x, Y0, 2.45), (x, ye + 0.06, ze - 0.05), 0.05, 0.035, rahmen, normale=(1.0, 0.0, 0.0))
    # Hausnummer, Lampe, Fallrohr, Seitenfenster, Hintertür
    m.quader((3.05, Y0 - 0.02, 3.15), (3.35, Y0, 3.45), rahmen, ohne="+y")
    teile.schrift(m, "7", (3.20, Y0 - 0.022, 3.30), 0.18, licht)
    m.rohr([(X + 0.06, 3.70, ZA + 0.02), (X + 0.06, 3.70, 0.0)], 0.045, 5, rahmen, glatt=None)
    teile.fenster_flach(m, "+x", X, (0.40, 1.90), (1.00, 2.40), mt, spalten=2, licht=True)
    teile.fenster_flach(m, "-x", -X, (0.40, 1.90), (1.00, 2.40), mt, spalten=2)
    m.rf("+y", Y1 + 0.01, (-0.50, 0.50), (0.0, 2.20), rahmen)
    # Dach: Klimagerät, Lüftungsrohre, Leuchtschild auf zwei Pfosten
    m.quader((1.20, 1.60, H), (2.20, 2.40, H + 0.70), wand, fase=0.02, kanten="+z", ohne="-z")
    m.rf("-y", 1.60 - DECAL, (1.30, 2.10), (H + 0.12, H + 0.60), rahmen)
    for x, y in ((-2.2, 2.6), (-1.6, 2.9)):
        m.zyl((x, y, H), (x, y, H + 0.55), 0.08, 6, rahmen, deckel=(False, True), glatt=None)
    for x in (-1.75, 1.75):
        m.quader((x - 0.04, Y0 + 0.08, ZA + 0.04), (x + 0.04, Y0 + 0.16, 4.00), rahmen, ohne="-z")
    m.quader((-2.20, Y0 + 0.06, 4.00), (2.20, Y0 + 0.20, 4.50), rahmen, fase=0.015, kanten="y")
    teile.schrift(m, "FEINKOST", (0.0, Y0 + 0.06 - DECAL, 4.25), 0.24, licht)
    # vor dem Laden: Bank links, Obstkisten rechts, Aufsteller
    m.quader((-3.10, Y0 - 0.62, 0.43), (-1.40, Y0 - 0.26, 0.47), holz, fase=0.01, kanten="+z")
    for x in (-2.95, -1.55):
        m.quader((x - 0.02, Y0 - 0.58, 0.0), (x + 0.02, Y0 - 0.30, 0.43), rahmen, ohne="-z +z")
    for k, (x0, z0) in enumerate(((1.30, 0.0), (1.78, 0.0), (1.54, 0.30))):
        m.quader((x0, Y0 - 0.55, z0), (x0 + 0.44, Y0 - 0.20, z0 + 0.28), holz, ohne="+z")
        m.rf("+z", z0 + 0.22, (x0 + 0.02, x0 + 0.42), (Y0 - 0.53, Y0 - 0.22), stoff if k == 2 else wand)
    for s in (-1, 1):
        y0, y1 = Y0 - 0.90 + s * 0.17, Y0 - 0.90
        bau.platte3d(m, [(2.70, y0, 0.003), (3.20, y0, 0.003), (3.20, y1, 0.90), (2.70, y1, 0.90)], 0.025, holz,
                     oben=(0.0, s, 0.0))
