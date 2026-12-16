# -*- coding: utf-8 -*-
"""
Byte Tycoon – ein Blender-Lauf nach Auftrag (bauen, exportieren, Vorschauen, Prüfbilder, speichern).

    blender -b blender/tycoon_modelle.blend --python scripts/run.py -- auftrag.json
    blender -b --factory-startup --python scripts/run.py -- auftrag.json        (erster Lauf, neue Datei)

auftrag.json, alles optional:
    {"bauen": ["id", "block:Welt 1: Straße", "datei:models.json", "alle"],
     "export": true,
     "vorschau": ["id", ...] | "gebaut",
     "pruef": {"ordner": "…", "json": [ids], "montage": [rahmen], "blender": [ids], "hinten": false, "name": "…",
               "szene": [[id, x, y, z, grad], …] oder {"name": [[…], …]}, "az": …, "el": …,
               "schnitt": m (nur Szenen: schneidet alles weg, was weiter als m vor der Mitte liegt)},
     "speichern": true}
Am Ende steht eine Zeile „ERGEBNIS {json}“ in der Ausgabe.
"""
import json
import os
import sys
import traceback

import bpy

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import build_models  # noqa: E402
import export_models as ex  # noqa: E402
import spez  # noqa: E402


def _ids(liste):
    out = []
    for x in liste or []:
        if x == "alle":
            out += spez.REIHENFOLGE
        elif x.startswith("block:"):
            out += spez.ids_im_block(x[6:])
        elif x.startswith("datei:"):
            out += spez.ids_in_datei(x[6:])
        elif x in spez.FIGUREN:
            out += spez.figur_teile(x)
        else:
            out.append(x)
    return list(dict.fromkeys(out))


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    with open(args[0], encoding="utf-8-sig") as f:
        auftrag = json.load(f)
    erg = {}
    for name in ("Cube", "Light", "Camera"):
        o = bpy.data.objects.get(name)
        if o is not None and not o.get("tycoon"):
            bpy.data.objects.remove(o, do_unlink=True)
    gebaut = []
    ids = _ids(auftrag.get("bauen"))
    if ids:
        import schoen
        schoen.AO_AN = bool(auftrag.get("ao", True))
        bericht = build_models.bauen(ids)
        gebaut = [b["id"] for b in bericht if "fehler" not in b]
        erg["bau_fehler"] = [b for b in bericht if "fehler" in b]
        erg["zu_viel"] = [(b["id"], b["dreiecke"], b["max"]) for b in bericht if b.get("zu_viel")]
        erg["dreiecke"] = {b["id"]: b["dreiecke"] for b in bericht if "dreiecke" in b}
    if auftrag.get("export"):
        e = ex.export_json(warnen=False)
        erg["export"] = {k: e[k] for k in ("zusammenfassung", "fehler", "gesamt", "hinweise", "weggefallen")}
    v = auftrag.get("vorschau")
    if v:
        job = ex.VorschauJob(ids=set(gebaut if v == "gebaut" else _ids(v)))
        while not job.schritt():
            pass
        erg["vorschauen"] = len(job.fertig)
    if auftrag.get("speichern"):      # vor den Prüfbildern: bricht ein Bild ab, ist der Bau trotzdem gesichert
        erg["speichern"] = ex.blend_speichern(pruef_kopie=os.path.join(ex.repo_ordner(), "_pruef", "kopie.blend"))
    p = auftrag.get("pruef")
    if p:
        import pruefbilder
        ordner = p.get("ordner") or os.path.join(ex.repo_ordner(), "_pruef")
        name = p.get("name", "pruef")
        hinten = p.get("hinten", False)
        bilder = []
        if p.get("json"):
            bilder.append(pruefbilder.json_bogen(_ids(p["json"]), ordner, hinten=hinten, name=name + "_json",
                                                 az=p.get("az")))
        if p.get("blender"):
            bilder.append(pruefbilder.bogen(_ids(p["blender"]), ordner, hinten=hinten, name=name + "_blender",
                                            az=p.get("az")))
        if p.get("montage"):
            bilder.append(pruefbilder.montage(p["montage"], ordner, hinten=hinten, name=name + "_montage",
                                              az=p.get("az")))
        if p.get("bogen"):
            bilder.append(ex.uebersicht(_ids(p["bogen"]), os.path.join(ordner, name + "_vorschau.png"),
                                        spalten=p.get("spalten", 6)))
        szenen = p.get("szene")
        if isinstance(szenen, list):
            szenen = {"szene": szenen}
        for sname, stuecke in (szenen or {}).items():
            bilder.append(pruefbilder.szene(stuecke, ordner, name="%s_%s" % (name, sname), az=p.get("az"),
                                            el=p.get("el"), hinten=hinten, schnitt=p.get("schnitt")))
        erg["bilder"] = bilder
    print("ERGEBNIS " + json.dumps(erg, ensure_ascii=False))


try:
    main()
except Exception:  # noqa: BLE001
    print("ERGEBNIS " + json.dumps({"abbruch": traceback.format_exc()}, ensure_ascii=False))
