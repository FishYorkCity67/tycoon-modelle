# -*- coding: utf-8 -*-
"""
Byte Tycoon – Prüfbilder zum Ansehen beim Bauen (die Bilder gehören nicht ins Repo).

    import pruefbilder
    pruefbilder.json_bogen(["waffel", "taxi"], ordner)          # Nachbau aus den JSON-Dateien (ganze mm)
    pruefbilder.montage(["spieler1", "taxi"], ordner)            # Rahmen + Andockteile an ihren Punkten (aus JSON)
    pruefbilder.bogen(["waffel"], ordner, hinten=True)           # Blender-Modelle selbst, z. B. von hinten
    pruefbilder.szene([["altbau_eg", 0, 0, 0], ["altbau_og", 0, 0, 3]], ordner, "stapel")   # mehrere an festen Orten

Jede Funktion schreibt Einzelbilder in den Ordner und einen Kontaktbogen <name>.png daneben.
Alles, was dafür angelegt wird, liegt in der Collection „_Pruefung“ und wird danach wieder entfernt.
"""
import json
import math
import os

import bpy
from mathutils import Vector

import bau
import check_models
import export_models as ex
import spez

PRUEF = "_Pruefung"
ABSTAND = 14.0


def _coll(name, eltern):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
    if c.name not in eltern.children:
        eltern.children.link(c)
    return c


def _material(typ, farbe, emit):
    name = "_pruef.%s.%s.%g" % (typ, farbe, emit)
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        bau._material_einrichten(mat, typ if typ in bau.LOOK else "plastik", farbe, float(emit))
    return mat


def alle_json(repo=None):
    repo = repo or ex.repo_ordner()
    out = {}
    for datei in spez.DATEIEN:
        p = os.path.join(repo, datei)
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                out.update(json.load(f)["models"])
    return out


def json_objekt(mid, m, coll, ort, name=None):
    """Mesh aus einem Modell der JSON-Dateien: Ecken in ganzen mm, Normalen aus „nor“."""
    verts, faces, fmats, normalen, slots = [], [], [], [], []
    for t in m["teile"]:
        basis = len(verts)
        pos, nor, idx = t["pos"], t["nor"], t["idx"]
        verts += [(pos[i] / 1000.0, pos[i + 1] / 1000.0, pos[i + 2] / 1000.0) for i in range(0, len(pos), 3)]
        slots.append(_material(t["mat"], t["farbe"], t.get("emit", 0)))
        for j in range(0, len(idx), 3):
            faces.append((basis + idx[j], basis + idx[j + 1], basis + idx[j + 2]))
            fmats.append(len(slots) - 1)
            for k in idx[j:j + 3]:
                normalen.append(Vector((nor[3 * k], nor[3 * k + 1], nor[3 * k + 2])).normalized())
    name = name or "_json_" + mid
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.polygons.foreach_set("material_index", fmats)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    me.normals_split_custom_set(normalen)
    for s in slots:
        me.materials.append(s)
    obj = bpy.data.objects.new(name, me)
    obj["pruef"] = 1
    obj.location = ort
    coll.objects.link(obj)
    return obj


def _rendern(eintraege, ordner, hinten=False, az=None):
    """eintraege: [(bildname, collection)] → <ordner>/<bildname>.png"""
    st = ex.studio()
    bpy.context.view_layer.update()
    alle = ex.modell_collections() + [c for _, c in eintraege]
    os.makedirs(ordner, exist_ok=True)
    try:
        for name, coll in eintraege:
            ex.vorschau_rendern(coll, os.path.join(ordner, name + ".png"), st, alle, hinten=hinten, az=az)
    finally:
        for c in alle:
            c.hide_render = False
        bpy.context.scene.render.filepath = "//../previews/"


def aufraeumen():
    wurzel = bpy.data.collections.get(PRUEF)
    if wurzel is not None:
        kinder = list(wurzel.children_recursive)
        for c in kinder + [wurzel]:
            for o in list(c.objects):
                me = o.data if o.get("pruef") else None
                bpy.data.objects.remove(o, do_unlink=True)
                if me is not None and me.users == 0:
                    bpy.data.meshes.remove(me)
        for c in kinder:
            bpy.data.collections.remove(c)
        bpy.data.collections.remove(wurzel)
    for mat in list(bpy.data.materials):
        if mat.name.startswith("_pruef.") and mat.users == 0:
            bpy.data.materials.remove(mat)


def json_bogen(ids, ordner, hinten=False, name="json", spalten=6, az=None):
    """Modelle so, wie das Spiel sie aus den JSON-Dateien bekommt (ganze mm, exportierte Normalen)."""
    daten = alle_json()
    aufraeumen()
    wurzel = _coll(PRUEF, bpy.context.scene.collection)
    eintraege = []
    ids = [mid for mid in ids if mid in daten]
    try:
        for i, mid in enumerate(ids):
            ort = Vector((i * ABSTAND, 300.0, 0.0))
            c = _coll("_json_" + mid, wurzel)
            c.instance_offset = ort
            json_objekt(mid, daten[mid], c, ort)
            eintraege.append((mid, c))
        _rendern(eintraege, ordner, hinten, az)
    finally:
        aufraeumen()
    return ex.uebersicht(ids, os.path.join(ordner, name + ".png"), spalten=spalten, ordner=ordner)


def bogen(ids, ordner, hinten=False, name="blender", spalten=6, az=None):
    """Die Blender-Modelle selbst, wahlweise von hinten."""
    eintraege = [(c.name, c) for c in ex.modell_collections(ids)]
    _rendern(eintraege, ordner, hinten, az)
    return ex.uebersicht([e[0] for e in eintraege], os.path.join(ordner, name + ".png"), spalten=spalten,
                         ordner=ordner)


def szene(stuecke, ordner, name="szene", az=None, el=None, hinten=False, aufloesung=1024, schnitt=None):
    """Mehrere Modelle aus den JSON-Dateien an festen Orten in einem Bild (Stockwerk-Stapel, Straßenzug):
    stuecke = [[id, x, y, z, drehung_um_z_in_grad], …]; fehlende Werte sind 0.
    schnitt (m): alles weiter als schnitt vor der Bildmitte wird weggeschnitten (Blick in Räume)."""
    daten = alle_json()
    fehlt = [st[0] for st in stuecke if st[0] not in daten]
    if fehlt:
        raise ValueError("Szene %s: nicht in den JSON-Dateien: %s" % (name, ", ".join(sorted(set(fehlt)))))
    aufraeumen()
    wurzel = _coll(PRUEF, bpy.context.scene.collection)
    basis = Vector((0.0, 380.0, 0.0))
    pfad = os.path.join(ordner, name + ".png")
    sc = bpy.context.scene
    try:
        c = _coll("_s_" + name, wurzel)
        c.instance_offset = basis
        for i, st in enumerate(stuecke):
            mid = st[0]
            w = (list(st[1:]) + [0.0] * 4)[:4]
            o = json_objekt(mid, daten[mid], c, basis + Vector(w[:3]), name="_s_%d_%s" % (i, mid))
            o.rotation_euler = (0.0, 0.0, math.radians(w[3]))
        st_ = ex.studio()
        sc.render.resolution_x = sc.render.resolution_y = aufloesung
        bpy.context.view_layer.update()
        alle = ex.modell_collections() + [c]
        os.makedirs(ordner, exist_ok=True)
        try:
            ex.vorschau_rendern(c, pfad, st_, alle, hinten=hinten, az=az, el=el, schnitt=schnitt)
        finally:
            for k in alle:
                k.hide_render = False
            sc.render.filepath = "//../previews/"
            sc.render.resolution_x = sc.render.resolution_y = ex.VORSCHAU["aufloesung"]
    finally:
        aufraeumen()
    return pfad


def montage(rahmen_liste, ordner, name="montage", hinten=False, spalten=4, az=None):
    """Rahmen (Modell oder Figurtyp) mit allen Andockteilen an ihren Punkten – nur aus JSON und
    andockpunkte.json, also genau so, wie das Spiel es zusammensetzt."""
    daten = alle_json()
    with open(os.path.join(ex.repo_ordner(), "andockpunkte.json"), encoding="utf-8") as f:
        punkte = json.load(f)
    aufraeumen()
    wurzel = _coll(PRUEF, bpy.context.scene.collection)
    eintraege, namen = [], []
    try:
        for i, rahmen in enumerate(rahmen_liste):
            if rahmen not in punkte:
                continue
            ort = Vector((i * ABSTAND, 330.0, 0.0))
            bild = "m_%s%s" % (rahmen, "_hinten" if hinten else "")
            c = _coll("_m_" + bild, wurzel)
            c.instance_offset = ort
            if rahmen in daten:
                json_objekt(rahmen, daten[rahmen], c, ort, name="_mr_" + rahmen)
            for schl, p in punkte[rahmen].items():
                mid = check_models.teil_modell(schl, daten)
                if mid:
                    json_objekt(mid, daten[mid], c, ort + Vector(p), name="_mt_%s_%s" % (rahmen, schl))
            eintraege.append((bild, c))
            namen.append(bild)
        _rendern(eintraege, ordner, hinten, az)
    finally:
        aufraeumen()
    return ex.uebersicht(namen, os.path.join(ordner, name + ".png"), spalten=spalten, ordner=ordner)
