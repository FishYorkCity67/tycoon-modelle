"""Schön-Modus (Punkt 4): Materialtausch, Fasen an harten Kanten, weiche Normalen und Umgebungsverdeckung (AO).

Läuft beim Bauen automatisch für jedes Modell. Ids, Größen, Ursprünge und Ausrichtung bleiben, wie sie sind.

1. Materialtausch (MAT_TAUSCH): Ganze Teile bekommen ein passenderes Material, die Farbe bleibt gleich.
   Beispiele: Straßenbelag → asphalt, Reifen → gummi. Böden, die nur zum Teil ein anderes Material bekommen
   (Fliese, Marmor), stehen direkt im Bauplan.
2. Fasen: An harten Kanten (Knick ab FASE_AB Grad) wird eine schmale Fase eingesetzt, ein Segment breit.
   - Breite nach Modellgröße, siehe fasenbreite().
   - Nur sichtbare Kanten: nicht auf dem Boden, nicht an Glas, Licht, Schildern, Wasser, Pflanzen, Essen.
   - Nie an den Außenkanten, die allein die Größe bestimmen (Spitzen, Firste): Größe und Mitte bleiben exakt.
   - Die längsten Kanten kommen zuerst dran, bis höchstens 30 % mehr Dreiecke entstehen; die Obergrenze des
     Modells gilt weiter.
   - Menschen und Tiere (Art gelenk) bleiben ohne Fasen.
3. Normalen wie Auto-Smooth mit GLATT_WINKEL Grad.
   - Was im Bauplan schon weich war, bleibt so.
   - Flache Flächen werden weich, wenn sie flacher als GLATT_WINKEL aneinanderstoßen; sonst wird die Kante
     scharf markiert.
   - Fasen bekommen „gehärtete“ Normalen: Jede Fasenecke übernimmt die Normale der großen Nachbarfläche. Die
     großen Flächen bleiben dadurch ganz flach, und die Fase wirkt wie eine Rundung.
4. AO: Cycles backt die Umgebungsverdeckung in das POINT-Farbattribut „ao“, mit AO_SAMPLES Samples.
   - Reichweite 0,5 m; Gebäude und Räume 1,5 m.
   - Alle Teile eines Modells werden zusammen gebacken, allein in einer eigenen Szene. Wer auf dem Boden steht,
     bekommt eine Bodenplatte als Verdecker dazu.
   - Glas und Spiegelglas verdecken nicht und bleiben hell.
   - Leuchtende Flächen bleiben hell.
   - Auf großen Flächen wird die Verdunklung auf die Reichweite begrenzt, siehe ao_backen().
   - Bodenplatten (Art raster außer pool) bekommen kein AO.
   Der Export schreibt den Wert als „ao“ (0–255) in jedes Teil. Fürs Vorschaubild liegt zusätzlich „hohl“ =
   1 − ao am Netz; die Materialien dunkeln damit ab.
"""

import math
from collections import defaultdict

import bmesh
import bpy
from mathutils import Vector

import spez

GLATT_WINKEL = 35.0
FASE_AB = 60.0
FASE_KAPPE = 80.0
MEHR_DREIECKE = 0.30
OHNE_FASE = {"glas", "leuchtend", "schild", "spiegel", "wasser", "pflanze", "essen", "haut", "haare"}
AO_SAMPLES = 64
AO_NAH, AO_WEIT = 0.5, 1.5
AO_AN = True                      # run.py schaltet es mit "ao": false im Auftrag ab (schnelle Probebauten)

# Gebäude und Räume, die nicht als Geschoss (Art stock) gebaut sind: AO mit 1,5 m Reichweite
GEBAEUDE = {"startzimmer", "kiosk", "garage", "fabrikhalle", "wohnung_raum", "loft_raum", "villa_raum",
            "villa_garage", "kleines_haus", "kleiner_laden", "laderampe", "bushaltestelle", "foodtruck"}

_ASPHALT = {("beton", "#4a4a4c"): "asphalt", ("beton", "#424244"): "asphalt", ("beton", "#3b3b3d"): "asphalt"}
_REIFEN = {("plastik", None): "gummi"}
_SITZ = {("stoff", None): "leder"}
# id: {(alter Typ, Farbe oder None für jede Farbe): neuer Typ}
MAT_TAUSCH = {
    "strasse_gerade": _ASPHALT, "strasse_kurve": _ASPHALT, "strasse_kreuzung": _ASPHALT, "zebrastreifen": _ASPHALT,
    "pfuetze": {("glas", None): "wasser"},
    "brunnen": {("glas", None): "wasser"},
    "pool": {("glas", None): "wasser"},
    "fahrrad_rad": _REIFEN, "pkw_rad": _REIFEN, "bus_rad": _REIFEN, "roller_rad": _REIFEN,
    "sportwagen_rad": _REIFEN, "lkw_rad": _REIFEN,
    "glasfassade": {("glas", None): "spiegel"},
    "hochhaus_eingang": {("glas", None): "spiegel"},
    "hochhaus_etage": {("glas", None): "spiegel"},
    "buerostuhl": _SITZ,
    "fahrrad": _SITZ,
    "sofa": {("stoff", "#4a586a"): "leder", ("stoff", "#5f7186"): "leder"},
    "bar": _SITZ,
    "chefschreibtisch": _SITZ,
    "roulette_tisch": {("stoff", "#2a1b15"): "leder"},
    "blackjack_tisch": {("stoff", "#2a1b15"): "leder"},
    "poker_tisch": {("stoff", "#1f1a17"): "leder"},
    "wuerfeltisch": {("stoff", "#2a1b15"): "leder"},
}


def _typ(mat):
    return mat.name.split(".")[0] if mat is not None else ""


def ist_figur(mid):
    return spez.SPEZ.get(mid, {}).get("art") == "gelenk"


# ------------------------------------------------------------------------------
# 1. Materialtausch
# ------------------------------------------------------------------------------


def material_tausch(mid, mats):
    """Ersetzt in der Materialliste des Modells (Reihenfolge = material_index) die Einträge aus MAT_TAUSCH."""
    regeln = MAT_TAUSCH.get(mid)
    if not regeln:
        return mats
    import bau
    neu = []
    for mt in mats:
        ziel = regeln.get((mt["typ"], mt["farbe"])) or regeln.get((mt["typ"], None))
        if ziel:
            mt = bau.material(ziel, mt["farbe"], emit=mt.get("emit"), alpha=mt.get("alpha"), rolle=mt.get("rolle"))
        neu.append(mt)
    return neu


# ------------------------------------------------------------------------------
# 2. Fasen
# ------------------------------------------------------------------------------


def fasenbreite(groesse):
    """Möbel, Stände, Autos, Gebäude 0,5–2 cm; Kleinteile 3–5 mm (gröbere Fasen wären im mm-Raster unsauber)."""
    d = max(groesse)
    if d >= 3.0:
        return 0.02
    if d >= 1.0:
        return 0.012
    if d >= 0.4:
        return 0.006
    if d >= 0.15:
        return 0.004
    return 0.003


def _ausdehnung(f, a, richtung):
    """Wie weit die Fläche f quer zur Kante (Punkt a, Richtung) reicht."""
    quer = f.normal.cross(richtung)
    if quer.length < 1e-9:
        return 0.0
    quer.normalize()
    return max(abs((v.co - a).dot(quer)) for v in f.verts)


def _aussenpunkte(bm):
    """Punkte auf einer Seite der Bounding Box, die nur von Kanten oder Spitzen erreicht wird (keine flache
    Fläche liegt dort). Fasen an diesen Punkten würden das Modell kleiner machen oder seine Mitte verschieben."""
    schutz = set()
    for ax in range(3):
        werte = [v.co[ax] for v in bm.verts]
        for wert, sg in ((min(werte), -1), (max(werte), 1)):
            flach = any(f.normal[ax] * sg > 0.99 and all(abs(v.co[ax] - wert) < 0.0003 for v in f.verts)
                        for f in bm.faces)
            if not flach:
                schutz.update(v for v in bm.verts if abs(v.co[ax] - wert) < 0.0006)
    return schutz


def _kandidaten(bm, typen, w):
    zmin = min(v.co.z for v in bm.verts)
    grenze = math.radians(FASE_AB)
    schutz = _aussenpunkte(bm)
    liste = []
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        if e.verts[0] in schutz or e.verts[1] in schutz:
            continue
        f1, f2 = e.link_faces
        if f1.smooth and f2.smooth and e.smooth:
            continue
        if typen[f1.material_index] in OHNE_FASE or typen[f2.material_index] in OHNE_FASE:
            continue
        try:
            knick = f1.normal.angle(f2.normal)
        except ValueError:
            continue
        if knick < grenze:
            continue
        a, b = e.verts[0].co, e.verts[1].co
        laenge = (b - a).length
        if laenge < 4 * w:
            continue
        r = (b - a) / laenge
        if min(_ausdehnung(f1, a, r), _ausdehnung(f2, a, r)) < 3 * w:
            continue
        unten = min(f1.normal.z, f2.normal.z)
        if unten < -0.9 and abs(a.z - zmin) < 0.002 and abs(b.z - zmin) < 0.002:
            continue                                   # steht auf dem Boden: unsichtbar
        wert = laenge * (1.0 if e.is_convex else 0.35) * (0.4 if unten < -0.7 else 1.0)
        liste.append((wert, e.index))
    liste.sort(key=lambda t: -t[0])
    return [i for _, i in liste]


def _dreiecke(bm):
    return sum(len(f.verts) - 2 for f in bm.faces)


def _fasen_setzen(bm, kanten, w):
    geom = list(kanten) + list({v for e in kanten for v in e.verts})
    return bmesh.ops.bevel(bm, geom=geom, offset=w, offset_type='OFFSET', segments=1, profile=0.5,
                           affect='EDGES', clamp_overlap=True)


def fasen(mid, bm, mats):
    """Setzt Fasen in bm (vor dem Übertragen ins Netz). Gibt die Menge der neuen Fasenflächen zurück."""
    info = spez.SPEZ.get(mid, {})
    if ist_figur(mid) or not bm.faces:
        return set()
    typen = [_typ(m) for m in mats]
    mn = Vector((min(v.co[i] for v in bm.verts) for i in range(3)))
    mx = Vector((max(v.co[i] for v in bm.verts) for i in range(3)))
    w = fasenbreite(mx - mn)
    bm.normal_update()
    bm.edges.index_update()
    kand = _kandidaten(bm, typen, w)
    if not kand:
        return set()
    t0 = _dreiecke(bm)
    erlaubt = min(int(t0 * (1.0 + MEHR_DREIECKE)), info.get("max", 10 ** 9))

    def probe(k):
        b2 = bm.copy()
        b2.edges.ensure_lookup_table()
        try:
            _fasen_setzen(b2, [b2.edges[i] for i in kand[:k]], w)
            return _dreiecke(b2)
        finally:
            b2.free()

    lo, hi = 0, len(kand)
    if probe(hi) > erlaubt:
        while hi - lo > 1:                             # größtes k mit probe(k) <= erlaubt
            mitte = (lo + hi) // 2
            if probe(mitte) <= erlaubt:
                lo = mitte
            else:
                hi = mitte
        k = lo
    else:
        k = hi
    if k == 0:
        return set()
    bm.edges.ensure_lookup_table()
    erg = _fasen_setzen(bm, [bm.edges[i] for i in kand[:k]], w)
    return set(erg["faces"])


# ------------------------------------------------------------------------------
# 3. Normalen
# ------------------------------------------------------------------------------


def normalen(bm, fasenflaechen):
    """Legt die Kanten weich/scharf fest und rechnet die Normale jeder Ecke (Reihenfolge wie die Loops im Netz
    nach bm.to_mesh). Setzt alle Flächen weich; der Rest kommt über normals_split_custom_set."""
    bm.normal_update()
    grenze, kappe = math.radians(GLATT_WINKEL), math.radians(FASE_KAPPE)
    weich = {}
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) != 2:
            weich[e] = False
            continue
        a, b = lf
        try:
            w = a.normal.angle(b.normal)
        except ValueError:
            w = 0.0
        if a in fasenflaechen or b in fasenflaechen:
            weich[e] = w < kappe
        elif a.smooth and b.smooth:
            weich[e] = e.smooth
        else:
            weich[e] = w < grenze
    ecken = {}
    for v in bm.verts:
        loops = list(v.link_loops)
        if not loops:
            continue
        eltern = {l.face: l.face for l in loops}

        def wurzel(f):
            while eltern[f] is not f:
                eltern[f] = eltern[eltern[f]]
                f = eltern[f]
            return f

        for e in v.link_edges:
            if weich[e]:
                a, b = e.link_faces
                if a in eltern and b in eltern:
                    ra, rb = wurzel(a), wurzel(b)
                    if ra is not rb:
                        eltern[ra] = rb
        faecher = defaultdict(list)
        for l in loops:
            faecher[wurzel(l.face)].append(l)
        for fach in faecher.values():
            hart = [l for l in fach if l.face not in fasenflaechen]
            n = Vector()
            for l in (hart or fach):
                n += l.face.normal * max(l.calc_angle(), 1e-6)
            if n.length < 1e-12:
                n = Vector(fach[0].face.normal)
            n.normalize()
            for l in fach:
                ecken[l] = n
    liste = []
    for f in bm.faces:
        for l in f.loops:
            n = ecken.get(l)
            liste.append(tuple(n) if n is not None and n.length > 0.5 else tuple(f.normal))
    for e in bm.edges:
        e.smooth = weich[e]
    for f in bm.faces:
        f.smooth = True
    return liste


def geometrie(mid, bm, mats):
    """Fasen + Normalen. Gibt die Ecken-Normalen für normals_split_custom_set zurück (None: nichts ändern)."""
    if ist_figur(mid):
        return None
    ff = fasen(mid, bm, mats)
    return normalen(bm, ff)


# ------------------------------------------------------------------------------
# 4. AO
# ------------------------------------------------------------------------------


def ao_reichweite(mid):
    info = spez.SPEZ.get(mid, {})
    return AO_WEIT if (info.get("art") == "stock" or mid in GEBAEUDE) else AO_NAH


def ohne_ao(mid):
    info = spez.SPEZ.get(mid, {})
    return info.get("art") == "raster" and mid != "pool"


def _szene():
    sc = bpy.data.scenes.get("_AO") or bpy.data.scenes.new("_AO")
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = AO_SAMPLES
    try:
        sc.cycles.device = 'CPU'
    except (AttributeError, TypeError):
        pass
    welt = bpy.data.worlds.get("_AO_Welt") or bpy.data.worlds.new("_AO_Welt")
    sc.world = welt
    for o in list(sc.collection.objects):
        sc.collection.objects.unlink(o)
    return sc


def _boden(groesse):
    me = bpy.data.meshes.get("_ao_boden")
    if me is None:
        me = bpy.data.meshes.new("_ao_boden")
        b = bmesh.new()
        bmesh.ops.create_grid(b, x_segments=1, y_segments=1, size=0.5)
        b.to_mesh(me)
        b.free()
    ob = bpy.data.objects.get("_ao_boden") or bpy.data.objects.new("_ao_boden", me)
    s = 3 * max(groesse[0], groesse[1]) + 4.0
    ob.scale = (s, s, 1.0)
    return ob


def ao_backen(obj, mid):
    """Backt AO für obj (alle Teile zusammen) und legt „ao“ (POINT, Farbe) und „hohl“ (POINT, Zahl) ans Netz."""
    me = obj.data
    for name in ("ao", "hohl"):
        a = me.attributes.get(name)
        if a is not None:
            me.attributes.remove(a)
    if not AO_AN or ohne_ao(mid) or not me.vertices:
        return None
    d = ao_reichweite(mid)
    sc = _szene()
    sc.world.light_settings.distance = d
    glas = {i for i, m in enumerate(me.materials) if _typ(m) in ("glas", "spiegel")}
    leucht = {i for i, m in enumerate(me.materials) if _typ(m) == "leuchtend"}

    # Kopie ohne Glas und Spiegelglas (verdecken nicht; AO auf einem Spiegel wäre sinnlos, die Punkte behalten
    # 1,0), mit Rückverweis auf die Punkte des Modells
    kopie = me.copy()
    b = bmesh.new()
    b.from_mesh(kopie)
    oi = b.verts.layers.int.new("oi")
    for v in b.verts:
        v[oi] = v.index
    weg = [f for f in b.faces if f.material_index in glas]
    if weg:
        bmesh.ops.delete(b, geom=weg, context='FACES_ONLY')
    lose = [v for v in b.verts if not v.link_faces]
    if lose:
        bmesh.ops.delete(b, geom=lose, context='VERTS')
    b.to_mesh(kopie)
    b.free()
    werte = [1.0] * len(me.vertices)
    if kopie.vertices:
        for a in list(kopie.color_attributes):
            kopie.color_attributes.remove(a)
        ca = kopie.color_attributes.new("ao", 'FLOAT_COLOR', 'POINT')
        kopie.color_attributes.active_color = ca
        tmp = bpy.data.objects.new("_ao_modell", kopie)          # im Ursprung, wie die Bodenplatte
        sc.collection.objects.link(tmp)
        if spez.SPEZ.get(mid, {}).get("art") in ("frei", "stock", "hoch"):
            xs = [v.co.x for v in me.vertices]
            ys = [v.co.y for v in me.vertices]
            bo = _boden((max(xs) - min(xs), max(ys) - min(ys)))
            bo.location = (0.0, 0.0, 0.0)
            sc.collection.objects.link(bo)
        vl = sc.view_layers[0]
        for o in sc.objects:
            o.select_set(o is tmp, view_layer=vl)
        with bpy.context.temp_override(scene=sc, view_layer=vl, active_object=tmp, object=tmp,
                                       selected_objects=[tmp], selected_editable_objects=[tmp]):
            bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
        ruck = kopie.attributes["oi"].data
        for i, c in enumerate(ca.data):
            werte[ruck[i].value] = max(0.0, min(1.0, c.color[0]))
        bpy.data.objects.remove(tmp, do_unlink=True)
        for o in list(sc.collection.objects):
            sc.collection.objects.unlink(o)
    bpy.data.meshes.remove(kopie)

    # Große Flächen: eine Ecke mit Verdeckung färbt sonst die ganze Fläche ein. Darum die Verdunklung mit
    # Reichweite / Kantenlänge abschwächen (dann stimmt sie im Mittel über die Fläche ungefähr).
    laenge = [0.0] * len(me.vertices)
    for e in me.edges:
        i, j = e.vertices
        L = (me.vertices[i].co - me.vertices[j].co).length
        laenge[i] = max(laenge[i], L)
        laenge[j] = max(laenge[j], L)
    nur_licht = [True] * len(me.vertices)
    hat_flaeche = [False] * len(me.vertices)
    for p in me.polygons:
        licht = p.material_index in leucht
        for i in p.vertices:
            hat_flaeche[i] = True
            if not licht:
                nur_licht[i] = False
    for i in range(len(werte)):
        if not hat_flaeche[i] or nur_licht[i]:
            werte[i] = 1.0
            continue
        f = min(1.0, 1.5 * d / laenge[i]) if laenge[i] > 0 else 1.0
        werte[i] = 1.0 - (1.0 - werte[i]) * f
    ao = me.color_attributes.new("ao", 'FLOAT_COLOR', 'POINT')
    hohl = me.attributes.new("hohl", 'FLOAT', 'POINT')
    for i, w in enumerate(werte):
        ao.data[i].color = (w, w, w, 1.0)
        hohl.data[i].value = 1.0 - w
    return {"min": round(min(werte), 3), "mittel": round(sum(werte) / len(werte), 3)}
