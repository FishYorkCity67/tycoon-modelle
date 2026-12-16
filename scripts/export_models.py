# -*- coding: utf-8 -*-
"""
Byte Tycoon – Export der Modelle aus Blender.

Kommandozeile (aus dem Repo-Ordner):
    blender -b blender/tycoon_modelle.blend --python scripts/export_models.py -- [Optionen]

Optionen (alles nach „--“):
    --ohne-vorschau   keine Vorschaubilder
    --nur id,id,...   Vorschaubilder nur für diese Modelle (JSON wird immer komplett geschrieben)

Pro Modell-Collection (Eigenschaft „tycoon_id“, Name = id):
  * alle Mesh-Objekte, Modifier angewendet (evaluated mesh), trianguliert (loop_triangles)
  * Objekt-Transformation eingerechnet; Ursprung = Instancing-Offset der Collection
    (in der .blend stehen die Modelle in einem Raster nebeneinander)
  * Dreiecke nach (Material, Farbe, emit) gruppiert → „teile“; mat = Materialname vor dem Punkt
    (Blender erlaubt jeden Namen nur einmal, darum heißen die Varianten z. B. „holz.eiche“),
    farbe = Base Color (sRGB als #rrggbb), emit = Custom Property „emit“ am Material
  * Normalen pro Ecke so, wie Blender sie zeigt (corner_normals: Smooth/Flat und scharfe Kanten)
  * pos in Millimetern, nor −127…127, uv × 1000 – alles ganze Zahlen; idx gegen den Uhrzeigersinn
  * Ecken mit gleichen gerundeten Werten werden zusammengelegt; Dreiecke, die beim Runden
    auf mm zu einer Linie werden, fallen weg
  * ein Modell-Eintrag ist genau {"teile": [...]} (so verlangt es das Spiel)
  * Grenzen (Dreiecke, Teile, Maße, Lage, Dateigröße, Andockpunkte) prüft check_models.py

Schreibt models.json und models_*.json (laut spez.py), models/<id>.json, andockpunkte.json und previews/<id>.png.
"""
import contextlib
import io
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector


def _skripte():
    f = globals().get("__file__")
    if f and os.path.isfile(f):
        return os.path.dirname(os.path.abspath(f))
    return os.path.join(os.path.expanduser("~"), "tycoon-modelle", "scripts")


SKRIPTE = _skripte()
if SKRIPTE not in sys.path:
    sys.path.insert(0, SKRIPTE)

import check_models  # noqa: E402
import spez  # noqa: E402

FORMAT_VERSION = 1


def repo_ordner():
    return os.environ.get("TYCOON_REPO") or os.path.dirname(SKRIPTE)


def modell_collections(ids=None):
    out = [c for c in bpy.data.collections if c.get("tycoon_id")]
    if ids:
        out = [c for c in out if c.name in ids]
    reihe = {mid: i for i, mid in enumerate(spez.REIHENFOLGE)}
    out.sort(key=lambda c: reihe.get(c.name, 10 ** 6))
    return out


# ------------------------------------------------------------------------------
# Lesen
# ------------------------------------------------------------------------------


def _lin_zu_srgb(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def material_info(mat):
    """(Typ, Farbe #rrggbb aus dem Base Color, emit, Rolle oder None)."""
    if mat is None:
        return "plastik", "#ff00ff", 0, None
    typ = mat.name.split(".")[0]
    rgb = None
    nt = getattr(mat, "node_tree", None)
    if nt is not None:
        for n in nt.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                rgb = tuple(n.inputs["Base Color"].default_value)[:3]
                break
    if rgb is not None:
        farbe = "#" + "".join("%02x" % int(round(_lin_zu_srgb(c) * 255)) for c in rgb)
    else:
        farbe = mat.get("farbe") or "#" + "".join("%02x" % int(round(_lin_zu_srgb(c) * 255))
                                                   for c in tuple(mat.diffuse_color)[:3])
    emit = round(float(mat.get("emit", 0.0)), 2)
    if emit == int(emit):
        emit = int(emit)
    return typ, farbe, emit, (mat.get("rolle") or None)


def _z(x, lo, hi):
    return max(lo, min(hi, x))


def modell_lesen(coll, dg):
    off = Vector(coll.instance_offset)
    teile = {}
    reihenfolge = []
    weg = 0
    for obj in sorted(coll.all_objects, key=lambda o: o.name):
        if obj.type != 'MESH':
            continue
        ev = obj.evaluated_get(dg)
        me = ev.to_mesh()
        try:
            me.calc_loop_triangles()
            mw = Matrix.Translation(-off) @ obj.matrix_world
            nm = mw.to_3x3().inverted_safe().transposed()
            spiegel = mw.determinant() < 0
            cn = me.corner_normals
            uvl = me.uv_layers.active
            verts, loops = me.vertices, me.loops
            ao = ao_lesen(me)
            infos = [material_info(s.material) for s in obj.material_slots]
            for tri in me.loop_triangles:
                key = infos[tri.material_index] if tri.material_index < len(infos) else material_info(None)
                if key not in teile:
                    typ, farbe, emit, rolle = key
                    teile[key] = {"mat": typ, "farbe": farbe, "emit": emit,
                                  "pos": [], "nor": [], "uv": [], "idx": [], "_map": {}}
                    if rolle:
                        teile[key]["rolle"] = rolle
                    if ao is not None:
                        teile[key]["ao"] = []
                    reihenfolge.append(key)
                t = teile[key]
                schluessel = []
                for li in tri.loops:
                    p = mw @ verts[loops[li].vertex_index].co
                    n = (nm @ Vector(cn[li].vector)).normalized()
                    uv = uvl.data[li].uv if uvl else (0.0, 0.0)
                    schluessel.append((
                        int(round(p.x * 1000)), int(round(p.y * 1000)), int(round(p.z * 1000)),
                        _z(int(round(n.x * 127)), -127, 127), _z(int(round(n.y * 127)), -127, 127),
                        _z(int(round(n.z * 127)), -127, 127),
                        int(round(uv[0] * 1000)), int(round(uv[1] * 1000)),
                        ao[loops[li].vertex_index] if ao is not None else -1))
                if spiegel:
                    schluessel.reverse()
                a, b, c = (s[:3] for s in schluessel)
                if check_models.dreieck_normale(a, b, c) == (0, 0, 0):
                    weg += 1
                    continue
                for s in schluessel:
                    i = t["_map"].get(s)
                    if i is None:
                        i = len(t["_map"])
                        t["_map"][s] = i
                        t["pos"].extend(s[0:3])
                        t["nor"].extend(s[3:6])
                        t["uv"].extend(s[6:8])
                        if "ao" in t:
                            t["ao"].append(s[8] if s[8] >= 0 else 255)
                    t["idx"].append(i)
        finally:
            ev.to_mesh_clear()
    liste = []
    for key in reihenfolge:
        t = teile[key]
        del t["_map"]
        if t["idx"]:
            liste.append(t)
    return {"teile": liste}, weg


def ao_lesen(me):
    """AO pro Ecke (0–255) aus dem Farbattribut „ao“ (Punkt-Domäne, Grauwert), sonst None."""
    a = me.color_attributes.get("ao") if hasattr(me, "color_attributes") else None
    if a is None or a.domain != 'POINT':
        return None
    out = []
    for d in a.data:
        c = d.color          # linear
        v = (c[0] + c[1] + c[2]) / 3.0
        out.append(max(0, min(255, int(round(v * 255)))))
    return out


def punkte_lesen():
    """andockpunkte.json: {Rahmen: {Teil: [x, y, z]}} in Metern. Rahmen-Modelle melden ihre Andockteile
    (Collection-Eigenschaft „punkte“), Figurteile ihr Gelenk unter dem Figurtyp (Eigenschaft „anker“)."""
    out = {}
    for coll in modell_collections():
        p = coll.get("punkte")
        if p:
            out.setdefault(coll.name, {}).update(
                {k: [round(float(c), 4) for c in v] for k, v in p.to_dict().items()})
        a = coll.get("anker")
        if a:
            a = a.to_dict()
            out.setdefault(a["rahmen"], {})[coll.name] = [round(float(c), 4) for c in a["punkt"]]
        rp = coll.get("rahmen_punkte")
        if rp:
            rp = rp.to_dict()
            out.setdefault(rp["rahmen"], {}).update(
                {"%s_%s" % (rp["rahmen"], k): [round(float(c), 4) for c in v] for k, v in rp["punkte"].items()})
    return check_models.punkte_sortiert(out)


# ------------------------------------------------------------------------------
# JSON
# ------------------------------------------------------------------------------


def _dump(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":"))


def _schreiben(pfad, text):
    json.loads(text)
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", encoding="utf-8", newline="\n") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def sammel_json(paare):
    """paare: [(id, modell)] → Text einer Modell-Datei, ein Modell pro Zeile."""
    zeilen = [_dump(mid) + ":" + _dump(m) for mid, m in paare]
    return ('{"version":%d,"spiel":"tycoon","models":{\n' % FORMAT_VERSION
            + ",\n".join(zeilen) + "\n}}\n")


def export_json(repo=None, warnen=True):
    """Schreibt alle Modell-Dateien laut spez.py (leere Dateien werden nicht angelegt), models/<id>.json und
    andockpunkte.json, prüft alles mit check_models und gibt eine Zusammenfassung zurück."""
    repo = repo or repo_ordner()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    nach_datei, weg = {}, {}
    for coll in modell_collections():
        mid = coll["tycoon_id"]
        m, w = modell_lesen(coll, dg)
        if w:
            weg[mid] = w
        datei = spez.SPEZ[mid]["datei"] if mid in spez.SPEZ else "models_unbekannt.json"
        nach_datei.setdefault(datei, []).append((mid, m))
        _schreiben(os.path.join(repo, "models", mid + ".json"), sammel_json([(mid, m)]))
    for datei, paare in nach_datei.items():
        _schreiben(os.path.join(repo, datei), sammel_json(paare))
    alle = punkte_lesen()
    menschen = {r: t for r, t in alle.items() if r in spez.MENSCHEN}
    rest = {r: t for r, t in alle.items() if r not in spez.MENSCHEN}
    with open(os.path.join(repo, "andockpunkte.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(check_models.punkte_text(rest))
    with open(os.path.join(repo, "andockpunkte_menschen.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(check_models.punkte_text(menschen))
    erg = check_models.repo_pruefen(repo)
    if warnen:
        for mid, f in erg["fehler"].items():
            print("WARNUNG %s: %s" % (mid, "; ".join(f)))
        for g in erg["gesamt"]:
            print("WARNUNG:", g)
    erg["weggefallen"] = weg
    return erg


# ------------------------------------------------------------------------------
# Vorschaubilder: heller Studio-Hintergrund, Sonne schräg von vorne links, weiches Himmelslicht
# ------------------------------------------------------------------------------

VORSCHAU = {
    "aufloesung": 512,
    "welt": "#dfe3e8",          # heller, leicht kühler Himmel
    "welt_kraft": 0.9,
    "boden": "#cdc8bf",
    "sonne_farbe": "#fff1de",
    "sonne_kraft": 3.2,
    "sonne_winkel": 3.0,        # Grad: weiche Schattenkante
    "sichtwinkel": 34.0,        # Grad
}

# Blickwinkel der Vorschau (Grad ab vorne, positiv = von rechts); schmale, lange Modelle eher von der Seite
VORSCHAU_AZ = {"fahrrad": 64, "taxi": 40, "kombi": 40, "bus": 48, "fahrrad_rad": 70, "pkw_rad": 60,
               "bus_rad": 60, "startzimmer": 14, "wohnung_raum": 14, "loft_raum": 14, "villa_raum": 14,
               "foodtruck": -48}
# flacher Blick für Räume und Stände, in die man hineinsehen soll (Grad über dem Horizont)
VORSCHAU_EL = {"startzimmer": 10, "wohnung_raum": 10, "loft_raum": 10, "villa_raum": 10}


def _basis_id(name):
    """Modell-id aus dem Namen einer Vorschau-Collection (auch Prüfbilder: _json_<id>, _m_m_<id>[_hinten])."""
    for vor in ("_m_m_", "_json_"):
        if name.startswith(vor):
            name = name[len(vor):]
    return name[:-7] if name.endswith("_hinten") else name


def _hex_lin(h):
    h = h.lstrip("#")
    return tuple((lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255)
                 for i in (0, 2, 4))


def _studio_material(name, farbe, rau=0.85):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try:
        mat.use_nodes = True
    except (AttributeError, TypeError):
        pass
    mat.use_backface_culling = True
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs["Base Color"].default_value = (*_hex_lin(farbe), 1)
            n.inputs["Roughness"].default_value = rau
    return mat


def _ebene(name, ecken, mat, coll):
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
        me.from_pydata(ecken, [], [(0, 1, 2, 3)])
        me.materials.append(mat)
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, me)
    if ob.name not in coll.objects:
        coll.objects.link(ob)
    return ob


def studio():
    sc = bpy.context.scene
    coll = bpy.data.collections.get("_Studio") or bpy.data.collections.new("_Studio")
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)

    def objekt(name, data):
        ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, data)
        if ob.name not in coll.objects:
            coll.objects.link(ob)
        return ob

    cam_data = bpy.data.cameras.get("_Vorschau-Kamera") or bpy.data.cameras.new("_Vorschau-Kamera")
    cam_data.type = 'PERSP'
    cam_data.angle = math.radians(VORSCHAU["sichtwinkel"])
    cam_data.clip_start = 0.002
    cam_data.clip_end = 300.0
    cam = objekt("_Vorschau-Kamera", cam_data)

    s_data = bpy.data.lights.get("_Sonne") or bpy.data.lights.new("_Sonne", 'SUN')
    s_data.color = _hex_lin(VORSCHAU["sonne_farbe"])
    s_data.energy = VORSCHAU["sonne_kraft"]
    s_data.angle = math.radians(VORSCHAU["sonne_winkel"])
    sonne = objekt("_Sonne", s_data)

    s = 400.0
    boden = _ebene("_Vorschau-Boden", [(-s, -s, -0.0005), (s, -s, -0.0005), (s, s, -0.0005), (-s, s, -0.0005)],
                   _studio_material("_Vorschau-Boden", VORSCHAU["boden"]), coll)
    boden.hide_select = True

    welt = bpy.data.worlds.get("_Vorschau-Welt") or bpy.data.worlds.new("_Vorschau-Welt")
    try:
        welt.use_nodes = True
    except (AttributeError, TypeError):
        pass
    welt.color = _hex_lin(VORSCHAU["welt"])
    if welt.node_tree:
        for n in welt.node_tree.nodes:
            if n.type == 'BACKGROUND':
                n.inputs["Color"].default_value = (*_hex_lin(VORSCHAU["welt"]), 1)
                n.inputs["Strength"].default_value = VORSCHAU["welt_kraft"]
    sc.world = welt

    r = sc.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x = r.resolution_y = VORSCHAU["aufloesung"]
    r.resolution_percentage = 100
    r.film_transparent = False
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    for prop in r.bl_rna.properties:                     # keine Pfade/Rechnernamen in die PNGs
        if prop.identifier.startswith("use_stamp"):
            try:
                setattr(r, prop.identifier, False)
            except (AttributeError, TypeError):
                pass
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = 'None'
    except TypeError:
        sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = 0.0
    try:
        sc.eevee.taa_render_samples = 32
    except AttributeError:
        pass
    sc.camera = cam
    return {"cam": cam, "sonne": sonne, "boden": boden}


def _grenzen(objekte):
    pts = [o.matrix_world @ Vector(c) for o in objekte for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def _blick(az, el):
    """Richtung vom Modell zur Kamera: az = 0 → genau von vorne (−Y), positiv = nach rechts (+X)."""
    az, el = math.radians(az), math.radians(el)
    return Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))


def vorschau_rendern(coll, pfad, st, alle, hinten=False, az=None, el=None, schnitt=None):
    """Ein Vorschaubild von coll: schräg von vorne oben. hinten=True: von hinten.
    schnitt (m): alles, was mehr als schnitt vor der Mitte (zur Kamera hin) liegt, wird weggeschnitten,
    z. B. Dach und Vorderwand, um in Räume zu sehen."""
    for c in alle:
        c.hide_render = (c != coll)
    mid = coll.name
    objekte = [o for o in coll.all_objects if o.type == 'MESH']
    mn, mx = _grenzen(objekte)
    mitte = (mn + mx) / 2
    dreh = 180 if hinten else 0
    if az is None:
        az = VORSCHAU_AZ.get(_basis_id(mid), 32)
    if el is None:
        el = VORSCHAU_EL.get(_basis_id(mid), 22 if (mx.z - mn.z) > 1.2 * max(mx.x - mn.x, mx.y - mn.y) else 30)
    d = _blick(az + dreh, el)
    rot = (-d).to_track_quat('-Z', 'Y')
    Rm = rot.to_matrix()
    rechts, oben, vor = Rm @ Vector((1, 0, 0)), Rm @ Vector((0, 1, 0)), Rm @ Vector((0, 0, -1))
    t = math.tan(math.radians(VORSCHAU["sichtwinkel"]) / 2) * 0.86
    ab = 0.02
    for x in (mn.x, mx.x):
        for y in (mn.y, mx.y):
            for z in (mn.z, mx.z):
                rel = Vector((x, y, z)) - mitte
                tiefe = rel.dot(vor)
                ab = max(ab, abs(rel.dot(rechts)) / t - tiefe, abs(rel.dot(oben)) / t - tiefe)
    cam = st["cam"]
    cam.rotation_euler = rot.to_euler()
    cam.location = mitte + d * ab
    cam.data.clip_start = max(0.001, ab * 0.01) if schnitt is None else max(0.001, ab - schnitt)
    # Sonne von vorne links oben (folgt der Blickrichtung, damit die Vorderseite immer Licht hat)
    sd = _blick(az + dreh - 55, 50)
    st["sonne"].rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler()
    off = Vector(coll.instance_offset)
    st["boden"].location = (mitte.x, mitte.y, min(off.z, mn.z))
    sc = bpy.context.scene
    sc.render.filepath = pfad
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with contextlib.redirect_stdout(io.StringIO()):
        bpy.ops.render.render(write_still=True)


class VorschauJob:
    """Rendert die Vorschaubilder Schritt für Schritt (ein Modell pro Aufruf)."""

    def __init__(self, repo=None, ids=None, ordner=None, hinten=False):
        self.repo = repo or repo_ordner()
        self.ordner = ordner or os.path.join(self.repo, "previews")
        self.hinten = hinten
        self.alle = modell_collections()
        self.liste = modell_collections(ids)
        self.i = 0
        self.st = studio()
        bpy.context.view_layer.update()
        self.fertig = []

    def schritt(self):
        if self.i >= len(self.liste):
            self.aufraeumen()
            return True
        coll = self.liste[self.i]
        vorschau_rendern(coll, os.path.join(self.ordner, coll.name + ".png"), self.st, self.alle,
                         hinten=self.hinten)
        self.fertig.append(coll.name)
        self.i += 1
        return False

    def aufraeumen(self):
        for c in self.alle:
            c.hide_render = False
        bpy.context.scene.render.filepath = "//../previews/"   # kein absoluter Pfad in der .blend


def uebersicht(ids, ziel, spalten=6, kachel=256, ordner=None):
    """Kontaktbogen aus <ordner>/<id>.png, Standard previews/ (zum Ansehen, nicht fürs Repo)."""
    import numpy as np
    ordner = ordner or os.path.join(repo_ordner(), "previews")
    bilder = []
    for mid in ids:
        p = os.path.join(ordner, mid + ".png")
        if not os.path.exists(p):
            continue
        img = bpy.data.images.load(p, check_existing=False)
        w, h = img.size
        px = np.empty(w * h * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        bpy.data.images.remove(img)
        px = px.reshape(h, w, 4)
        f = max(1, w // kachel)
        px = px[:h - h % f, :w - w % f].reshape(h // f, f, w // f, f, 4).mean(axis=(1, 3))
        bilder.append(px)
    if not bilder:
        return None
    spalten = min(spalten, len(bilder))
    zeilen = (len(bilder) + spalten - 1) // spalten
    kh, kw = bilder[0].shape[:2]
    bogen = np.zeros((zeilen * kh, spalten * kw, 4), dtype=np.float32)
    bogen[..., 3] = 1
    for i, b in enumerate(bilder):
        r, c = divmod(i, spalten)
        y0 = (zeilen - 1 - r) * kh                     # Blender-Bilder beginnen unten
        bogen[y0:y0 + kh, c * kw:(c + 1) * kw] = b
    out = bpy.data.images.new("_uebersicht", spalten * kw, zeilen * kh)
    out.pixels.foreach_set(bogen.ravel())
    out.filepath_raw = ziel
    out.file_format = 'PNG'
    out.save()
    bpy.data.images.remove(out)
    return ziel


def _private_woerter():
    """Was nicht in veröffentlichte Dateien gehört: das eigene Home-Verzeichnis, sein Name und der Benutzername
    (erst zur Laufzeit ermittelt, damit nichts davon im Skript steht)."""
    home = os.path.expanduser("~")
    woerter = {home, os.path.basename(home), os.path.dirname(home)}
    for name in ("USERNAME", "USER"):
        if os.environ.get(name):
            woerter.add(os.environ[name])
    # Cloud- und Programmdaten-Ordner: ihr erster Ordner unter dem Home-Verzeichnis
    for name in ("OneDrive", "APPDATA", "LOCALAPPDATA"):
        wert = os.environ.get(name, "").rstrip("\\/")
        if wert and wert.lower().startswith(home.lower() + os.sep.lower()):
            woerter.add(wert)
            woerter.add(os.path.relpath(wert, home).split(os.sep)[0])
    return sorted({w.encode("utf-8") for w in woerter if len(w) >= 3})


def blend_speichern(repo=None, pruef_kopie=None):
    """blender/tycoon_modelle.blend komprimiert speichern. Vorher den Ordner der Dateibrowser leeren (der steht
    sonst als absoluter Pfad in der Datei) und hinterher eine unkomprimierte Kopie nach privaten Pfaden absuchen.
    Gibt die Fundstellen zurück (leer = sauber)."""
    import re
    repo = repo or repo_ordner()
    for scr in bpy.data.screens:
        for area in scr.areas:
            for sp in area.spaces:
                if sp.type == 'FILE_BROWSER' and sp.params is not None:
                    sp.params.directory = ("x" * 700).encode()
                    sp.params.directory = b"//"
                    sp.params.filename = ""
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    # Der Render-Pfad ist ein fester Puffer: hinter dem neuen, kürzeren Pfad stünde sonst der alte (z. B. ein
    # Prüfbild-Ordner) noch in der Datei. Erst mit Füllzeichen überschreiben, dann setzen.
    for sc in bpy.data.scenes:
        sc.render.filepath = "x" * 1000
        sc.render.filepath = "//../previews/"
    ziel = os.path.join(repo, "blender", "tycoon_modelle.blend")
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ziel, compress=True, relative_remap=True)
    funde = []
    if pruef_kopie:
        bpy.ops.wm.save_as_mainfile(filepath=pruef_kopie, compress=False, copy=True, relative_remap=True)
        with open(pruef_kopie, "rb") as f:
            daten = f.read()
        os.remove(pruef_kopie)
        for wort in _private_woerter():
            for mt in re.finditer(re.escape(wort), daten, re.I):
                funde.append(daten[max(0, mt.start() - 30):mt.start() + 50].decode("latin-1").replace("\x00", "."))
    return {"datei": ziel, "mb": round(os.path.getsize(ziel) / 1e6, 2), "funde": funde[:5]}


# ------------------------------------------------------------------------------
# Kommandozeile
# ------------------------------------------------------------------------------


def main(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    ids = None
    if "--nur" in args:
        ids = set(args[args.index("--nur") + 1].split(","))
    repo = repo_ordner()
    erg = export_json(repo)
    print(erg["zusammenfassung"])
    if "--ohne-vorschau" not in args:
        job = VorschauJob(repo, ids)
        while not job.schritt():
            pass
        print("Vorschauen:", len(job.fertig))
    return erg


if __name__ == "__main__":
    main(sys.argv)
