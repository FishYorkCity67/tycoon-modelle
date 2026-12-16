# -*- coding: utf-8 -*-
"""
Byte Tycoon – Prüfbilder für Menschen (zum Ansehen beim Bauen, nicht fürs Repo).

    blender -b blender/tycoon_modelle.blend --python scripts/mensch_vorschau.py -- <ordner> fig1,fig2 [ansichten]

Baut die Teile neu, setzt sie an ihren Gelenken zusammen (Collection-Instanzen) und rendert pro Figur
vorne, schräg, Seite, hinten und den Kopf nah; dazu ein Kontaktbogen <ordner>/<fig>.png.
Speichert die .blend nicht.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import build_models  # noqa: E402
import export_models as ex  # noqa: E402
import spez  # noqa: E402

ANSICHTEN = {
    "vorne": (0, 8, None), "schraeg": (35, 14, None), "seite": (90, 6, None), "hinten": (180, 10, None),
    "kopf": (25, 6, "kopf"), "kopf_seite": (80, 4, "kopf"), "oben": (30, 50, None), "kopf_vorne": (0, 3, "kopf"),
    "kopf_hinten": (150, 10, "kopf"), "kopf_seite_r": (-80, 4, "kopf"), "kopf_hinten_r": (-150, 10, "kopf"),
}


def montage(fig, punkte):
    coll = bpy.data.collections.get("_Montage") or bpy.data.collections.new("_Montage")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    objs = []
    for teil in spez.MENSCH:
        mid = "%s_%s" % (fig, teil)
        src = bpy.data.collections.get(mid)
        if src is None:
            continue
        inst = bpy.data.objects.new("_m_" + mid, None)
        inst.instance_type = 'COLLECTION'
        inst.instance_collection = src
        inst.location = Vector(punkte[mid])
        coll.objects.link(inst)
        objs.append(inst)
    return coll, objs


def rendern(fig, ordner, ansichten):
    st = ex.studio()
    alle = ex.modell_collections()
    for c in alle:
        c.hide_render = True
    sc = bpy.context.scene
    sc.render.resolution_x = 640
    sc.render.resolution_y = 800
    pkt = ex.punkte_lesen()[fig]
    coll, objs = montage(fig, pkt)
    for c in alle:
        if c.name.startswith(fig + "_"):
            c.hide_render = False
    # Original-Collections stehen im Raster: dort unsichtbar machen (nur die Instanzen sollen zu sehen sein)
    for c in alle:
        for o in c.objects:
            o.hide_render = True
    bpy.context.view_layer.update()
    h = 1.9
    bilder = []
    cam = st["cam"]
    for name in ansichten:
        az, el, ziel = ANSICHTEN[name]
        for c in alle:
            for o in c.objects:
                o.hide_render = True
        for inst in objs:
            for o in inst.instance_collection.objects:
                o.hide_render = False
        if ziel == "kopf":
            mitte = Vector(pkt[fig + "_kopf"]) + Vector((0, -0.02, 0.15))
            ab = 0.75
            cam.data.angle = math.radians(30)
        else:
            mitte = Vector((0, 0, 0.92))
            ab = 4.1
            cam.data.angle = math.radians(30)
        d = ex._blick(az, el)
        rot = (-d).to_track_quat('-Z', 'Y')
        cam.rotation_euler = rot.to_euler()
        cam.location = mitte + d * ab
        cam.data.clip_start = 0.01
        sd = ex._blick(az - 50, 45)
        st["sonne"].rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
        st["boden"].location = (0, 0, 0)
        pfad = os.path.join(ordner, "%s_%s.png" % (fig, name))
        sc.render.filepath = pfad
        bpy.ops.render.render(write_still=True)
        bilder.append(pfad)
    return bilder


def bogen(bilder, ziel, spalten=4):
    import numpy as np
    tiles = []
    for p in bilder:
        img = bpy.data.images.load(p, check_existing=False)
        w, h = img.size
        px = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        tiles.append(px.reshape(h, w, 4))
    h, w = tiles[0].shape[:2]
    zeilen = (len(tiles) + spalten - 1) // spalten
    out = np.ones((zeilen * h, spalten * w, 4), dtype=np.float32)
    for i, t in enumerate(tiles):
        r, c = divmod(i, spalten)
        y0 = (zeilen - 1 - r) * h
        out[y0:y0 + h, c * w:(c + 1) * w] = t
    img = bpy.data.images.new("_bogen", spalten * w, zeilen * h)
    img.pixels.foreach_set(out.ravel())
    img.filepath_raw = ziel
    img.file_format = 'PNG'
    img.save()


def gruppe(figs, ordner, name, abstand=0.75):
    """Alle Figuren nebeneinander (orthografisch): Ganzkörper vorne/hinten/schräg und Köpfe vorne/schräg."""
    st = ex.studio()
    alle = ex.modell_collections()
    sc = bpy.context.scene
    coll = bpy.data.collections.get("_Montage") or bpy.data.collections.new("_Montage")
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for c in alle:
        for o in c.objects:
            o.hide_render = True
    punkte = ex.punkte_lesen()
    objs = []
    for i, fig in enumerate(figs):
        x0 = (i - (len(figs) - 1) / 2) * abstand
        for teil in spez.MENSCH:
            mid = "%s_%s" % (fig, teil)
            src = bpy.data.collections.get(mid)
            if src is None:
                continue
            inst = bpy.data.objects.new("_m_" + mid, None)
            inst.instance_type = 'COLLECTION'
            inst.instance_collection = src
            inst.location = Vector(punkte[fig][mid]) + Vector((-x0, 0, 0))
            coll.objects.link(inst)
            objs.append(inst)
            for o in src.objects:
                o.hide_render = False
    # Originale im Raster verstecken: Instanzen zeigen dieselben Objekte, darum das Raster wegschieben
    for c in alle:
        if c.name in [i.instance_collection.name for i in objs]:
            c.hide_render = False
    bpy.context.view_layer.update()
    cam = st["cam"]
    cam.data.type = 'ORTHO'
    breite = len(figs) * abstand + 0.3
    bilder = []
    kacheln = []
    for az, el in ((0, 3), (40, 6), (165, 8)):
        sc.render.resolution_x = 420
        sc.render.resolution_y = 480
        cam.data.ortho_scale = 0.40
        for i, fig in enumerate(figs):
            x0 = (i - (len(figs) - 1) / 2) * abstand
            kp = Vector(punkte[fig][fig + "_kopf"]) + Vector((-x0, -0.01, 0.12))
            d = ex._blick(az, el)
            cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            cam.location = kp + d * 3.0
            sd = ex._blick(az - 50, 45)
            st["sonne"].rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
            pfad = os.path.join(ordner, "_k_%s_%d_%d.png" % (name, az, i))
            sc.render.filepath = pfad
            bpy.ops.render.render(write_still=True)
            kacheln.append(pfad)
    bogen(kacheln, os.path.join(ordner, "%s_koepfe.png" % name), spalten=len(figs))
    print("BILD", os.path.join(ordner, "%s_koepfe.png" % name))
    for nm, az, el, zm, hoehe in (("vorne", 0, 4, 0.95, 2.05), ("hinten", 180, 6, 0.95, 2.05),
                                   ("schraeg", 28, 10, 0.95, 2.05)):
        sc.render.resolution_x = int(min(2600, breite / hoehe * 700)) if hoehe > 1 else 2600
        sc.render.resolution_y = 700 if hoehe > 1 else int(2600 * hoehe / breite)
        cam.data.ortho_scale = max(breite, hoehe * sc.render.resolution_x / sc.render.resolution_y)
        d = ex._blick(az, el)
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.location = Vector((0, 0, zm)) + d * 8.0
        cam.data.clip_start = 0.1
        cam.data.clip_end = 30
        sd = ex._blick(az - 50, 45)
        st["sonne"].rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
        pfad = os.path.join(ordner, "%s_%s.png" % (name, nm))
        sc.render.filepath = pfad
        bpy.ops.render.render(write_still=True)
        bilder.append(pfad)
        print("BILD", pfad)
    cam.data.type = 'PERSP'
    return bilder


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    ordner = args[0]
    figs = args[1].split(",")
    ansichten = args[2].split(",") if len(args) > 2 else ["vorne", "schraeg", "seite", "hinten", "kopf_vorne",
                                                          "kopf", "kopf_seite", "kopf_hinten"]
    os.makedirs(ordner, exist_ok=True)
    ids = [m for f in figs for m in spez.figur_teile(f)]
    bericht = build_models.bauen(ids)
    for b in bericht:
        if "fehler" in b:
            print("FEHLER", b)
        else:
            print("TEIL", b["id"], b["dreiecke"], "/", b["max"])
    if ansichten[0].startswith("gruppe"):
        gruppe(figs, ordner, ansichten[0])
        return
    for f in figs:
        bilder = rendern(f, ordner, ansichten)
        bogen(bilder, os.path.join(ordner, f + ".png"), spalten=min(4, len(bilder)))
        print("BILD", os.path.join(ordner, f + ".png"))


try:
    main()
except Exception:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    print("ABBRUCH")
