# -*- coding: utf-8 -*-
"""
Byte Tycoon – Animationen in Blender (Prompt 2, Punkt 2).

    blender -b blender/tycoon_modelle.blend --python scripts/animationen.py              # Rig, Aktionen, Export
    blender -b blender/tycoon_modelle.blend --python scripts/animationen.py -- vorschau <ordner> [namen]

1. Baut das Rig „rig_menschen“ (Collection „Animationen“): Armature im Ursprung, ohne Drehung, Maßstab 1,
   Z oben, Blick nach −Y; die Knochen heißen wie die Kanäle, ihre Köpfe sitzen auf den Andockpunkten von
   kunde_normal (becken auf kunde_normal_rumpf, taille auf _taille, hals auf _kopf, schulter auf _arm,
   ellbogen auf _ellbogen, huefte auf _bein, knie auf _knie).
2. Setzt jede Animation aus scripts/anim_geo.py als Aktion „anim_<name>“ auf das Rig (Schlüssel auf jedem Bild).
3. Liest jede Aktion Bild für Bild nach der Formel der Vorgabe aus:
       D = pb.matrix @ pb.bone.matrix_local.inverted();  L = D_eltern.inverted() @ D  (becken: D)
       q = L.to_quaternion();  becken_pos = D_becken @ kopf_becken − kopf_becken
   und schreibt animationen.json (4 Nachkommastellen).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import anim_geo as A  # noqa: E402
import export_models as ex  # noqa: E402

RIG = "rig_menschen"
COLL = "Animationen"


def rig_bauen(rig):
    coll = bpy.data.collections.get(COLL) or bpy.data.collections.new(COLL)
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    alt = bpy.data.objects.get(RIG)
    if alt is not None:
        daten = alt.data
        bpy.data.objects.remove(alt, do_unlink=True)
        if daten is not None and daten.users == 0:
            bpy.data.armatures.remove(daten)
    arm = bpy.data.armatures.new(RIG)
    ob = bpy.data.objects.new(RIG, arm)
    coll.objects.link(ob)
    ob.location = (0, 0, 0)
    ob.rotation_euler = (0, 0, 0)
    ob.scale = (1, 1, 1)
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(False)
    vl.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for name in A.KNOCHEN:
        b = arm.edit_bones.new(name)
        b.head = Vector(rig.kopf[name])
        b.tail = Vector(rig.ende[name])
        b.roll = 0.0
        b.use_connect = False
        b.use_deform = True
        eb[name] = b
    for name in A.KNOCHEN:
        if A.ELTERN[name]:
            eb[name].parent = eb[A.ELTERN[name]]
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ob.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return ob


def _slot_setzen(ob, act):
    ad = ob.animation_data
    ad.action = act
    if hasattr(ad, "action_slot") and getattr(act, "slots", None):
        if ad.action_slot is None and len(act.slots):
            ad.action_slot = act.slots[0]


def aktion_setzen(ob, name, eintrag):
    """Schlüssel für jedes Bild: Basisdrehung = B⁻¹ · L · B (B = Ruhelage des Knochens im Armature-Raum)."""
    act_name = "anim_" + name
    alt = bpy.data.actions.get(act_name)
    if alt is not None:
        bpy.data.actions.remove(alt)
    act = bpy.data.actions.new(act_name)
    act.use_fake_user = True
    if ob.animation_data is None:
        ob.animation_data_create()
    ob.animation_data.action = act
    qB = {pb.name: pb.bone.matrix_local.to_quaternion() for pb in ob.pose.bones}
    for i, bild in enumerate(eintrag["bilder"]):
        for pb in ob.pose.bones:
            L = Quaternion(bild[pb.name])
            pb.rotation_quaternion = qB[pb.name].inverted() @ L @ qB[pb.name]
            pb.keyframe_insert("rotation_quaternion", frame=i)
            if pb.name == "becken":
                pb.location = qB["becken"].inverted() @ Vector(bild["becken_pos"])
                pb.keyframe_insert("location", frame=i)
    act["fps"] = eintrag["fps"]
    act["schleife"] = eintrag["schleife"]
    if "schritt_m" in eintrag:
        act["schritt_m"] = eintrag["schritt_m"]
    act["kanaele"] = ",".join(eintrag["kanaele"])
    act.frame_range = (0, len(eintrag["bilder"]) - 1)
    return act


def aktion_lesen(ob, act, n):
    """Die Formel der Vorgabe, Bild für Bild."""
    _slot_setzen(ob, act)
    sc = bpy.context.scene
    pbs = ob.pose.bones
    kopf_b = pbs["becken"].bone.head_local.copy()
    bilder = []
    for i in range(n):
        sc.frame_set(i)
        D = {pb.name: pb.matrix @ pb.bone.matrix_local.inverted() for pb in pbs}
        b = {}
        for name in A.KNOCHEN:
            el = A.ELTERN[name]
            Lm = D[name] if el is None else D[el].inverted() @ D[name]
            b[name] = tuple(Lm.to_quaternion())
        b["becken_pos"] = tuple(D["becken"] @ kopf_b - kopf_b)
        bilder.append(b)
    return bilder


def _q_abstand(a, b):
    d = abs(sum(x * y for x, y in zip(a, b)))
    return 2 * math.degrees(math.acos(min(1.0, d)))


def exportieren(ob, daten, aktionen):
    rig_h = round(daten["_rig"].huefte_hoehe, 4)
    anims = {}
    abw = 0.0
    abw_pos = 0.0
    for name, e in daten.items():
        if name.startswith("_"):
            continue
        n = len(e["bilder"])
        gelesen = aktionen.get(name)
        gelesen = aktion_lesen(ob, gelesen, n)
        for b_py, b_bl in zip(e["bilder"], gelesen):
            for k in A.KNOCHEN:
                abw = max(abw, _q_abstand(b_py[k], b_bl[k]))
            abw_pos = max(abw_pos, max(abs(x - y) for x, y in zip(b_py["becken_pos"], b_bl["becken_pos"])))
        kan = {}
        for k in e["kanaele"]:
            if k == "becken_pos":
                kan[k] = [[_r(v) for v in b["becken_pos"]] for b in gelesen]
            else:
                kan[k] = [[_r(v) for v in q] for q in A.stetig(gelesen, k)]
        eintrag = {"fps": e["fps"], "schleife": e["schleife"]}
        if "schritt_m" in e:
            eintrag["schritt_m"] = e["schritt_m"]
        eintrag["kanaele"] = kan
        anims[name] = eintrag
    text = json_text(rig_h, anims)
    with open(os.path.join(ex.repo_ordner(), "animationen.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return {"animationen": len(anims), "abweichung_grad": round(abw, 6), "abweichung_pos_m": round(abw_pos, 7),
            "bytes": len(text.encode("utf-8"))}


def _r(x):
    v = round(float(x), 4)
    return 0.0 if v == 0 else v


def json_text(huefte, anims):
    zeilen = ['{"version": 1, "spiel": "tycoon", "huefte_hoehe_m": %s,' % json.dumps(huefte), ' "animationen": {']
    namen = list(anims)
    for i, name in enumerate(namen):
        e = anims[name]
        kopf = {k: v for k, v in e.items() if k != "kanaele"}
        zeilen.append('  %s: {%s, "kanaele": {' % (json.dumps(name), json.dumps(kopf)[1:-1]))
        kn = list(e["kanaele"])
        for j, k in enumerate(kn):
            werte = json.dumps(e["kanaele"][k], separators=(",", ":"))
            zeilen.append('   %s: %s%s' % (json.dumps(k), werte, "," if j < len(kn) - 1 else ""))
        zeilen.append('  }}%s' % ("," if i < len(namen) - 1 else ""))
    zeilen.append(' }}')
    return "\n".join(zeilen) + "\n"


# ------------------------------------------------------------------------------
# Vorschau: kunde_normal an das Rig binden und Bilder rendern
# ------------------------------------------------------------------------------

def _gewichte(ob, gruppen_fn):
    for name in set(g for g, _ in gruppen_fn((0, 0, 0))):
        if ob.vertex_groups.get(name) is None:
            ob.vertex_groups.new(name=name)
    for v in ob.data.vertices:
        p = ob.matrix_world @ v.co
        for g, w in gruppen_fn(tuple(p)):
            if w > 0:
                ob.vertex_groups[g].add([v.index], w, 'REPLACE')


def figur_binden(ob_rig, rig, fig="kunde_normal"):
    import spez
    coll = bpy.data.collections.get("_AnimFigur") or bpy.data.collections.new("_AnimFigur")
    if coll.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(coll)
    for o in list(coll.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    pkt = ex.punkte_lesen()[fig]

    def band(t, breite):
        return A.weich((t + breite) / (2 * breite))

    def achse(a, b):
        return A.norm(A.sub(b, a))

    for teil in spez.MENSCH:
        mid = "%s_%s" % (fig, teil)
        src = bpy.data.collections.get(mid)
        for o in src.all_objects:
            if o.type != 'MESH':
                continue
            neu = o.copy()
            neu.data = o.data.copy()
            neu.animation_data_clear()
            coll.objects.link(neu)
            neu.matrix_world = Matrix.Translation(Vector(pkt[mid]) - Vector(src.instance_offset)) @ o.matrix_world
            neu.hide_render = False
            s = teil[-1]
            if teil == "kopf":
                fn = lambda p: [("hals", 1.0)]
            elif teil == "rumpf":
                zt = rig.kopf["taille"][2]
                fn = lambda p, zt=zt: [("becken", 1 - band(p[2] - zt, 0.07)), ("taille", band(p[2] - zt, 0.07))]
            elif teil.startswith("arm"):
                e, ax = rig.kopf["ellbogen_" + s], achse(rig.kopf["schulter_" + s], rig.kopf["ellbogen_" + s])
                fn = lambda p, e=e, ax=ax, s=s: [("schulter_" + s, 1 - band(A.dot(A.sub(p, e), ax), 0.035)),
                                                 ("ellbogen_" + s, band(A.dot(A.sub(p, e), ax), 0.035))]
            else:
                k, ax = rig.kopf["knie_" + s], achse(rig.kopf["huefte_" + s], rig.kopf["knie_" + s])
                fn = lambda p, k=k, ax=ax, s=s: [("huefte_" + s, 1 - band(A.dot(A.sub(p, k), ax), 0.04)),
                                                 ("knie_" + s, band(A.dot(A.sub(p, k), ax), 0.04))]
            _gewichte(neu, fn)
            mod = neu.modifiers.new("Rig", 'ARMATURE')
            mod.object = ob_rig
    return coll


def vorschau(ob, aktionen, ordner, namen):
    st = ex.studio()
    for c in ex.modell_collections():
        c.hide_render = True
        for o in c.objects:
            o.hide_render = True
    rig = A.Rig()
    figur_binden(ob, rig)
    ob.hide_render = True
    sc = bpy.context.scene
    sc.render.resolution_x = 360
    sc.render.resolution_y = 480
    cam = st["cam"]
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 2.3
    os.makedirs(ordner, exist_ok=True)
    erg = {}
    for name in namen:
        act = aktionen[name]
        _slot_setzen(ob, act)
        n = int(act.frame_range[1]) + 1
        schritte = sorted(set(int(round(i * (n - 1) / 7)) for i in range(8))) if n > 8 else list(range(n))
        bilder = []
        for ansicht, az in (("seite", 90), ("schraeg", 30)):
            d = ex._blick(az, 8)
            cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            cam.location = Vector((0, 0, 0.95)) + d * 6.0
            sd = ex._blick(az - 50, 45)
            st["sonne"].rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
            for i in schritte:
                sc.frame_set(i)
                pfad = os.path.join(ordner, "%s_%s_%03d.png" % (name, ansicht, i))
                sc.render.filepath = pfad
                bpy.ops.render.render(write_still=True)
                bilder.append(pfad)
        erg[name] = bilder
    return erg


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rig = A.Rig()
    daten = A.berechnen(rig)
    ob = rig_bauen(rig)
    aktionen = {name: aktion_setzen(ob, name, e) for name, e in daten.items()}
    daten["_rig"] = rig
    erg = exportieren(ob, daten, aktionen)
    if args and args[0] == "vorschau":
        namen = args[2].split(",") if len(args) > 2 else [n for n in daten if not n.startswith("_")]
        erg["vorschau"] = vorschau(ob, aktionen, args[1], namen)
        print("ERGEBNIS", json.dumps(erg))
        return          # Vorschau-Lauf: .blend nicht speichern (Figur-Kopien)
    ob.animation_data.action = aktionen["stehen"]
    bpy.context.scene.frame_set(0)
    erg["speichern"] = ex.blend_speichern()
    print("ERGEBNIS", json.dumps(erg))


if __name__ == "__main__":
    import traceback
    try:
        main()
    except Exception:
        traceback.print_exc()
        print("ERGEBNIS", json.dumps({"fehler": traceback.format_exc()}))
