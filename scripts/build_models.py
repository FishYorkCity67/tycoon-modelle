# -*- coding: utf-8 -*-
"""
Byte Tycoon – baut die Modelle in Blender (neu).

In Blender (Python-Konsole oder über den Blender-MCP):
    import build_models
    build_models.bauen()                                  # alle, für die es einen Bauplan gibt
    build_models.bauen(["waffelstand_1", "waffel"])       # nur diese

Kommandozeile: siehe run.py.

Jedes Modell liegt in einer eigenen Collection mit dem Namen der id (unter „Tycoon“ → Block).
Der Ursprung des Modells ist der Ursprung seines Objekts und zugleich der Instancing-Offset der
Collection; in der .blend stehen die Modelle in einem Raster nebeneinander. Angefasst werden nur
eigene Objekte (Eigenschaft „tycoon“) in Collections mit der Eigenschaft „tycoon_id“.
"""
import importlib
import os
import sys

import bpy
from mathutils import Vector


def _skripte():
    f = globals().get("__file__")
    if f and os.path.isfile(f):
        return os.path.dirname(os.path.abspath(f))
    return os.path.join(os.path.expanduser("~"), "tycoon-modelle", "scripts")


SKRIPTE = _skripte()
if SKRIPTE not in sys.path:
    sys.path.insert(0, SKRIPTE)

MODULE = ["modelle_figuren", "modelle_zimmer", "modelle_strasse", "modelle_markt", "modelle_stand",
          "modelle_zubehoer", "modelle_verkehr", "modelle_figuren2", "modelle_figuren3", "modelle_welt2", "modelle_welt3",
          "modelle_welt4", "modelle_welt5", "modelle_welt6", "modelle_wohnen", "modelle_fahrzeuge",
          "modelle_stadt", "modelle_wetter", "mensch_geo", "mensch_figuren", "modelle_menschen",
          "modelle_zubereitung"]

ABSTAND = 14.0


def laden():
    """spez, bau, Hilfsmodule und alle Modell-Dateien (neu) laden; gibt das Verzeichnis id → Funktion zurück."""
    import spez
    import bau
    importlib.reload(spez)
    importlib.reload(bau)
    for name in ["teile"] + MODULE:
        if not os.path.exists(os.path.join(SKRIPTE, name + ".py")):
            continue
        if name in sys.modules:
            importlib.reload(sys.modules[name])
        else:
            importlib.import_module(name)
    return bau.MODELLE


def _collection(name, eltern):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
    if c.name not in eltern.children:
        eltern.children.link(c)
    return c


def platz(mid):
    import spez
    block = spez.SPEZ[mid]["block"]
    reihe = spez.BLOECKE.index(block)
    ids = [m for m in spez.REIHENFOLGE if spez.SPEZ[m]["block"] == block]
    return Vector((ids.index(mid) * ABSTAND, -reihe * ABSTAND, 0.0))


def bauen(ids=None):
    modelle = laden()
    import spez
    import bau
    import schoen
    sc = bpy.context.scene
    wurzel = _collection("Tycoon", sc.collection)
    if ids is None:
        ids = [m for m in spez.REIHENFOLGE if m in modelle]
    bericht = []
    for mid in ids:
        if mid not in modelle:
            bericht.append({"id": mid, "fehler": "kein Bauplan"})
            continue
        info = spez.SPEZ[mid]
        coll = _collection(mid, _collection(info["block"], wurzel))
        coll["tycoon_id"] = mid
        for o in list(coll.objects):
            if o.get("tycoon"):
                me = o.data
                bpy.data.objects.remove(o, do_unlink=True)
                if me is not None and me.users == 0:
                    bpy.data.meshes.remove(me)
        m = bau.Modell(mid)
        try:
            modelle[mid](m)
            obj = m.fertig(coll)
        except Exception as e:  # noqa: BLE001 – Bericht statt Abbruch, damit die anderen Modelle weiterlaufen
            import traceback
            try:
                m.bm.free()
            except Exception:  # noqa: BLE001
                pass
            bericht.append({"id": mid, "fehler": "%s: %s" % (type(e).__name__, e),
                            "wo": traceback.format_exc().strip().split("\n")[-3:]})
            continue
        off = platz(mid)
        obj.location = off
        coll.instance_offset = off
        try:
            schoen.ao_backen(obj, mid)
        except Exception as e:  # noqa: BLE001
            bericht.append({"id": mid, "fehler": "AO: %s: %s" % (type(e).__name__, e)})
            continue
        for schl in ("punkte", "anker", "rahmen_punkte"):
            if schl in coll:
                del coll[schl]
        if m.punkte:
            coll["punkte"] = {k: list(v) for k, v in m.punkte.items()}
        if m.anker:
            coll["anker"] = {"rahmen": m.anker[0], "punkt": list(m.anker[1])}
        if m.rahmen_punkte:
            coll["rahmen_punkte"] = {"rahmen": m.rahmen_punkte[0],
                                     "punkte": {k: [round(float(c), 4) for c in v]
                                                for k, v in m.rahmen_punkte[1].items()}}
        me = obj.data
        me.calc_loop_triangles()
        tris = len(me.loop_triangles)
        bericht.append({"id": mid, "dreiecke": tris, "max": info["max"], "zu_viel": tris > info["max"]})
    return bericht
