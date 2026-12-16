# -*- coding: utf-8 -*-
"""
Byte Tycoon – Menschen (Prompt 2) in Blender bauen.

Die Geometrie kommt aus mensch_geo.py / mensch_figuren.py (ohne Blender); hier wird jedes Teil als Modell
<figur>_<teil> angemeldet. Ursprung = Gelenk (Kopf: Halsansatz, Rumpf: Beckenmitte, Arm: Schulter, Bein: Hüfte).
Der Rumpf meldet außerdem die Punkte ohne Modell (Knie, Ellbogen, Taille, Hände, Auge) für
andockpunkte_menschen.json.
"""
import bau
import mensch_figuren as mf
import mensch_geo as g
import spez

_CACHE = {}


def _figur(fig):
    if fig not in _CACHE:
        _CACHE[fig] = mf.figur(fig)
    return _CACHE[fig]


def _bauen(m, fig, teil):
    teile, punkte, farben, K = _figur(fig)
    netze, gelenk = teile[teil]
    mats = {}

    def mat(key):
        if key not in mats:
            typ, farbe, rolle = farben[key][:3]
            emit = farben[key][3] if len(farben[key]) > 3 else None
            mats[key] = bau.material(typ, farbe, rolle=rolle, emit=emit)
        return mats[key]

    for n in netze:
        if not n.faces:
            continue
        g.flaechen_sauber(n)
        m.netz(n.pts, n.faces, [mat(k) for k in n.mats], glatt=n.glatt)
    m.gelenk(fig, gelenk)
    if teil == "rumpf":
        m.rahmen_punkte = (fig, {k: [round(c, 4) for c in v] for k, v in punkte.items()})


def _variante(m, fig, teil):
    """Faust- oder Ich-Arm (spez.ARM_VARIANTEN / ICH_VARIANTEN): Ursprung im Schultergelenk wie der Arm,
    aber ohne eigenen Andockpunkt."""
    wie, _, _, faust, fein = {**spez.ARM_VARIANTEN, **spez.ICH_VARIANTEN}[teil]
    netze, gelenk, _, farben = mf.arm_variante(fig, wie[-1], faust=faust, fein=fein)
    mats = {}

    def mat(key):
        if key not in mats:
            typ, farbe, rolle = farben[key][:3]
            emit = farben[key][3] if len(farben[key]) > 3 else None
            mats[key] = bau.material(typ, farbe, rolle=rolle, emit=emit)
        return mats[key]

    for n in netze:
        if not n.faces:
            continue
        g.flaechen_sauber(n)
        m.netz(n.pts, n.faces, [mat(k) for k in n.mats], glatt=n.glatt)
    m.drehpunkt(gelenk)


def anmelden():
    _CACHE.clear()
    for fig in spez.MENSCHEN:
        if fig not in mf.FIGUREN:
            continue
        for teil in spez.MENSCH:
            bau.modell("%s_%s" % (fig, teil))(lambda m, fig=fig, teil=teil: _bauen(m, fig, teil))
        for teil in list(spez.ARM_VARIANTEN) + (list(spez.ICH_VARIANTEN) if fig == spez.ICH_FIGUR else []):
            bau.modell("%s_%s" % (fig, teil))(lambda m, fig=fig, teil=teil: _variante(m, fig, teil))


anmelden()
