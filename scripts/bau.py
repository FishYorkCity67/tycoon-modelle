# -*- coding: utf-8 -*-
"""
Byte Tycoon – Bau-Bibliothek für die Low-Poly-Modelle (Blender 5.2, bmesh).

Maße in Metern, Blender-Achsen: X rechts, −Y vorne, Z oben, Boden Z = 0.
Ein Modell entsteht in einem einzigen bmesh. Bausteine:

  quader   Kasten, Fase (1 Segment) nur an gewählten Kanten, Seiten weglassbar
  sweep    2D-Profil entlang eines Pfads mit Gehrung – Rohre, Rahmen, Leisten
  dreh     Drehkörper aus einem (r, z)-Profil – Töpfe, Becher, Lampen, Räder
  loft     Ringe verbinden – weiche Formen (Kleidung, Köpfe, Tiere)
  flaeche  einzelnes Polygon
  netz     freies Netz aus Ecken und Flächen

Jeder Baustein landet in einer UV-Gruppe. Am Ende bekommt jede Fläche UVs:
  Meter     Box-Projektion, 1 UV = 1 m (alle Materialien außer den dreien unten)
  0–1       pro Gruppe und Blickrichtung auf 0–1 gestreckt (glas, leuchtend, schild)
u läuft immer nach rechts, wie ein Betrachter vor der Fläche es sieht, v nach oben.

Ursprung: frei/hoch werden in XY auf die Mitte der Grundfläche geschoben. Andockteile, Räder und Figurteile
werden dort gebaut, wo sie im zusammengesetzten Ding sitzen; m.drehpunkt(p) bzw. m.gelenk(figur, p) legt den
Ursprung danach in diesen Punkt (das Teil wird um −p verschoben).
"""
import math
from contextlib import contextmanager

import bmesh
import bpy
from mathutils import Matrix, Vector

import spez

V = Vector

# Verzeichnis aller Baupläne: id → Funktion(modell)
MODELLE = {}


def modell(mid):
    """Dekorator: @modell("stuhl_kueche") meldet eine Bau-Funktion an."""
    if mid not in spez.SPEZ:
        raise ValueError("id %r steht nicht in spez.py" % mid)

    def deko(fn):
        MODELLE[mid] = fn
        return fn
    return deko

# ------------------------------------------------------------------------------
# Farben und Materialien (warm und gedeckt)
# ------------------------------------------------------------------------------

FARBEN = {
    # neutrale Töne
    "reinweiss": "#f3f1eb", "weiss": "#e9e5dc", "creme": "#e4d9c4", "hellgrau": "#c8c4bc",
    "grau": "#98948c", "mittelgrau": "#75716a", "dunkelgrau": "#494642", "anthrazit": "#32302d",
    "schwarz": "#1e1d1c", "tiefschwarz": "#121110",
    # Metalle
    "alu": "#b8bbbd", "edelstahl": "#c3c6c8", "chrom": "#d5d8da", "messing": "#c19e55",
    "kupfer": "#b5744d", "gusseisen": "#3a3836", "rost": "#86492d", "stahl": "#7e8286",
    # Holz
    "buche": "#d4b088", "eiche": "#b98c5c", "eiche_hell": "#cfab7c", "nuss": "#6b4a31",
    "kiefer": "#d8b67a", "kirsche": "#99593b", "altholz": "#5a4331", "dunkelholz": "#3f2d21",
    "kork": "#b98d5c",
    # Stoffe und Farben
    "senf": "#c49b3d", "terrakotta": "#b5603f", "salbei": "#8ca386", "petrol": "#2f5c63",
    "taubenblau": "#6a84a0", "dunkelblau": "#2b3c58", "weinrot": "#7a2e33", "rostrot": "#9e402e",
    "moos": "#5b6a3b", "ocker": "#bd893f", "sand": "#cbb995", "beige": "#d6c6a8", "altrosa": "#c99894",
    "flieder": "#968aac", "rot": "#b3392f", "gruen": "#3f7a4d", "dunkelgruen": "#23472f",
    "blau": "#3565a3", "hellblau": "#8db3d6", "gelb": "#dcb43c", "orange": "#d27935",
    "tannengruen": "#2c4a3b", "lederbraun": "#7b5034", "cognac": "#9a5b2e",
    # Besonderes
    "pappe": "#b08a5a", "papier": "#ede7da", "wachs": "#ece2cc", "flamme": "#ffb54a",
    "glasblau": "#2b3a47", "lcd": "#9fb5a0", "erde": "#3b2a1e", "blatt": "#4f7a3d", "blatt_dunkel": "#355a2f",
    # Haut und Haare (natürliche Töne)
    "haut_hell": "#e2b897", "haut_mittel": "#c99a75", "haut_dunkel": "#8d5d3f", "haut_rosig": "#e8bba0",
    "haar_braun": "#4a3324", "haar_dunkel": "#24201d", "haar_blond": "#b8925a", "haar_grau": "#a8a49e",
    "haar_rot": "#8e4a2a",
    # Stadt
    "asphalt": "#4a4a4c", "putz_ocker": "#c9a978", "putz_grau": "#a9a49a", "beton_hell": "#b4b1aa",
    "beton_dunkel": "#7d7a74", "ziegel": "#9a5a42", "dachziegel": "#7b4636", "zink": "#8d9397",
    "fenster_licht": "#ffd9a0", "laterne_licht": "#ffe2b0",
    # Waffeln
    "waffel": "#d39a52", "waffel_dunkel": "#b57a38", "schoko": "#4a2a1a", "puderzucker": "#f4f1ec",
    "sahne": "#f6f1e4", "erdbeere": "#c42f2f", "gold": "#d4a937",
}

# (Rauheit, Metall, Klarlack) – nur fürs Aussehen in Blender und in den Vorschaubildern
LOOK = {
    "holz": (0.55, 0.0, 0.0), "metall": (0.35, 0.7, 0.0), "lack": (0.2, 0.0, 0.5),
    "plastik": (0.45, 0.0, 0.0), "keramik": (0.08, 0.0, 0.6), "chrom": (0.15, 0.85, 0.0),
    "stoff": (0.95, 0.0, 0.0), "pflanze": (0.6, 0.0, 0.0), "glas": (0.04, 0.0, 0.0),
    "leuchtend": (0.35, 0.0, 0.0), "schild": (0.4, 0.0, 0.0), "stein": (0.85, 0.0, 0.0),
    "beton": (0.9, 0.0, 0.0), "essen": (0.5, 0.0, 0.15), "gold": (0.22, 1.0, 0.0),
    # neu (Schön-Modus)
    "spiegel": (0.03, 1.0, 0.0), "wasser": (0.05, 0.0, 0.3), "fliese": (0.15, 0.0, 0.4),
    "marmor": (0.12, 0.0, 0.5), "asphalt": (0.92, 0.0, 0.0), "gummi": (0.85, 0.0, 0.0),
    "leder": (0.45, 0.0, 0.1), "haut": (0.5, 0.0, 0.0), "haare": (0.55, 0.0, 0.0),
}
VORSCHAU_EMIT = 2.5          # Leuchtstärke in den Vorschaubildern = emit × diesem Wert


def hex_norm(farbe):
    farbe = FARBEN.get(farbe, farbe)
    h = farbe.lower().lstrip("#")
    if len(h) != 6:
        raise ValueError("Farbe %r ist kein #rrggbb" % farbe)
    int(h, 16)
    return "#" + h


def hex_lin(farbe):
    h = hex_norm(farbe)[1:]
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def material(typ, farbe, name=None, emit=None, alpha=None, rolle=None):
    """Material „typ.name“. Blender erlaubt jeden Namen nur einmal, darum hängt hinter dem Punkt die
    Variante (meist die Farbe); exportiert wird nur „typ“. alpha < 1 macht das Material nur in Blender
    (Vorschau) durchsichtig; in models.json steht es nicht. rolle (nur Menschen): haut, haare, oberteil, hose,
    schuhe, akzent – das Spiel färbt solche Teile pro Person um; steht als „rolle“ im Teil."""
    if typ not in spez.MATERIALIEN:
        raise ValueError("unbekannter Materialtyp %r" % typ)
    if rolle is not None and rolle not in spez.ROLLEN:
        raise ValueError("unbekannte Rolle %r" % rolle)
    hx = hex_norm(farbe)
    if name is None:
        name = farbe if farbe in FARBEN else hx[1:]
        if rolle:
            name = "%s_%s" % (rolle, name)
    mname = "%s.%s" % (typ, name)
    if emit is None:
        emit = 1.0 if typ == "leuchtend" else 0.0
    if (typ == "leuchtend") != (emit > 0) or emit > spez.EMIT_MAX:
        raise ValueError("Material %s: leuchtend braucht emit 0 < emit ≤ 3, alle anderen emit 0" % mname)
    mat = bpy.data.materials.get(mname)
    if mat is not None and mat.get("farbe") not in (None, hx):
        raise ValueError("Material %s gibt es schon mit Farbe %s (neu: %s)" % (mname, mat.get("farbe"), hx))
    if mat is not None and abs(float(mat.get("emit", 0.0)) - float(emit)) > 1e-6:
        raise ValueError("Material %s gibt es schon mit emit %s" % (mname, mat.get("emit")))
    if mat is not None and (mat.get("rolle") or None) != rolle:
        raise ValueError("Material %s gibt es schon mit Rolle %s" % (mname, mat.get("rolle")))
    if mat is None:
        mat = bpy.data.materials.new(mname)
    mat["typ"] = typ
    mat["farbe"] = hx
    if rolle:
        mat["rolle"] = rolle
    if typ == "leuchtend" or emit:
        mat["emit"] = float(emit)
    if alpha is not None:
        mat["alpha"] = float(alpha)
    _material_einrichten(mat, typ, hx, float(emit), float(mat.get("alpha", 1.0)))
    return mat


def _material_einrichten(mat, typ, hx, emit, alpha=1.0):
    lin = hex_lin(hx)
    rau, metall, lack = LOOK[typ]
    try:
        mat.use_nodes = True
    except (AttributeError, TypeError):
        pass
    if alpha < 1.0:
        for attr, wert in (("surface_render_method", 'BLENDED'), ("blend_method", 'BLEND')):
            try:
                setattr(mat, attr, wert)
            except (AttributeError, TypeError):
                pass
    mat.diffuse_color = (*lin, alpha)
    mat.roughness = rau
    mat.metallic = metall
    mat.use_backface_culling = True          # verdrehte Flächen fallen in den Vorschauen auf
    nt = mat.node_tree
    if nt is None:
        return
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is None:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs[0], out.inputs[0])
    inp = bsdf.inputs
    inp["Base Color"].default_value = (*lin, 1.0)
    inp["Roughness"].default_value = rau
    inp["Metallic"].default_value = metall
    if "Coat Weight" in inp:
        inp["Coat Weight"].default_value = lack
    if typ == "haut" and "Subsurface Weight" in inp:
        inp["Subsurface Weight"].default_value = 0.25
        if "Subsurface Scale" in inp:
            inp["Subsurface Scale"].default_value = 0.008
    if typ in ("stoff", "haare") and "Sheen Weight" in inp:
        inp["Sheen Weight"].default_value = 0.4
        if "Sheen Tint" in inp:
            # Glanz in der Stofffarbe, sonst wirken dunkle Stoffe in den Vorschauen grau
            inp["Sheen Tint"].default_value = (*lin, 1.0)
    if "Emission Color" in inp:
        inp["Emission Color"].default_value = (*lin, 1.0)
        inp["Emission Strength"].default_value = emit * VORSCHAU_EMIT if emit > 0 else 0.0
    if "Alpha" in inp:
        inp["Alpha"].default_value = alpha
    _ao_knoten(nt, bsdf, lin)


def _ao_knoten(nt, bsdf, lin):
    """Nur für die Vorschau: Grundfarbe × (0,35 + 0,65 · ao), so wie das README es dem Spiel empfiehlt.
    „hohl“ = 1 − ao legt schoen.ao_backen ans Netz; fehlt es
    (Bodenplatten), liefert der Attribut-Knoten 0 und nichts wird dunkler. Der Export liest weiter den
    default_value der Grundfarbe."""
    try:
        att = nt.nodes.get("AO hohl") or nt.nodes.new("ShaderNodeAttribute")
        att.name = "AO hohl"
        att.attribute_type = 'GEOMETRY'
        att.attribute_name = "hohl"
        mul = nt.nodes.get("AO mal") or nt.nodes.new("ShaderNodeMix")
        mul.name = "AO mal"
        mul.data_type = 'RGBA'
        mul.blend_type = 'MULTIPLY'
        mul.inputs["Factor"].default_value = 1.0
        a_in = next(i for i in mul.inputs if i.type == 'RGBA' and i.name == "A")
        b_in = next(i for i in mul.inputs if i.type == 'RGBA' and i.name == "B")
        alt = nt.nodes.get("AO eins minus")
        if alt is not None:
            nt.nodes.remove(alt)
        inv = nt.nodes.get("AO faktor") or nt.nodes.new("ShaderNodeMath")
        inv.name = "AO faktor"
        inv.operation = 'MULTIPLY_ADD'                     # 1 − 0,65 · hohl = 0,35 + 0,65 · ao (wie im README)
        inv.inputs[1].default_value = -0.65
        inv.inputs[2].default_value = 1.0
        nt.links.new(att.outputs["Fac"], inv.inputs[0])
        a_in.default_value = (*lin, 1.0)
        nt.links.new(inv.outputs[0], b_in)
        rgb = next(o for o in mul.outputs if o.type == 'RGBA')
        nt.links.new(rgb, bsdf.inputs["Base Color"])
    except (AttributeError, KeyError, StopIteration, TypeError) as e:
        print("AO-Knoten:", e)


# ------------------------------------------------------------------------------
# Profile (2D, gegen den Uhrzeigersinn)
# ------------------------------------------------------------------------------


def kreis(r, seg, w0=None, mitte=(0.0, 0.0), rx=None):
    """Kreis/Ellipse als Polygon. w0=None: halber Schritt (Flächen liegen auf den Achsen);
    w0=0: Ecken auf den Achsen (dann ist der Umriss genau 2r breit, wenn seg durch 4 teilbar ist)."""
    if w0 is None:
        w0 = math.pi / seg
    rx = r if rx is None else rx
    return [(mitte[0] + rx * math.cos(w0 + 2 * math.pi * k / seg),
             mitte[1] + r * math.sin(w0 + 2 * math.pi * k / seg)) for k in range(seg)]


def rechteck(x0, y0, x1, y1, fase=0.0, ecken=(1, 1, 1, 1)):
    """Rechteck mit optional abgeschrägten Ecken; ecken = (unten links, unten rechts, oben rechts, oben links)."""
    f = fase
    pts = []
    ecke = [((x0, y0), (1, 0), (0, 1)), ((x1, y0), (0, 1), (-1, 0)),
            ((x1, y1), (-1, 0), (0, -1)), ((x0, y1), (0, -1), (1, 0))]
    for i, ((x, y), (ax, ay), (bx, by)) in enumerate(ecke):
        if f > 0 and ecken[i]:
            pts.append((x + bx * f, y + by * f))
            pts.append((x + ax * f, y + ay * f))
        else:
            pts.append((x, y))
    return pts


def rund_rechteck(x0, y0, x1, y1, r, seg=3):
    """Rechteck mit runden Ecken (seg Kanten pro Viertelkreis)."""
    pts = []
    mitten = [(x0 + r, y0 + r, math.pi), (x1 - r, y0 + r, 1.5 * math.pi),
              (x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, 0.5 * math.pi)]
    for cx, cy, a0 in mitten:
        for k in range(seg + 1):
            a = a0 + 0.5 * math.pi * k / seg
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ring(x0, y0, x1, y1, r, z, seg=3, einzug=0.0):
    """Abgerundetes Rechteck als 3D-Ring auf Höhe z (gegen den Uhrzeigersinn von oben), optional eingezogen."""
    e = einzug
    return [(x, y, z) for x, y in rund_rechteck(x0 + e, y0 + e, x1 - e, y1 - e, max(r - e, 0.0005), seg)]


def flaeche_2d(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                     for i in range(len(pts)))


# ------------------------------------------------------------------------------
# Matrizen
# ------------------------------------------------------------------------------


def T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def R(grad, achse):
    return Matrix.Rotation(math.radians(grad), 4, achse)


def S(sx, sy, sz):
    m = Matrix.Identity(4)
    m[0][0], m[1][1], m[2][2] = sx, sy, sz
    return m


def richtung(p0, p1):
    """Matrix: lokale Z-Achse von p0 nach p1, Ursprung in p0."""
    d = V(p1) - V(p0)
    rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return Matrix.Translation(V(p0)) @ rot, d.length


SPIEGEL_X = S(-1, 1, 1)


# ------------------------------------------------------------------------------
# Modell
# ------------------------------------------------------------------------------


class Modell:
    def __init__(self, mid):
        self.id = mid
        self.bm = bmesh.new()
        self.g_layer = self.bm.faces.layers.int.new("uvgruppe")
        self.f_layer = self.bm.faces.layers.int.new("uvfest")
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        self.matrix = Matrix.Identity(4)
        self._gruppe = 0
        self.punkte = {}
        self.ursprung = None        # Drehpunkt/Gelenk im Bau-Raum → wird zum Ursprung
        self.anker = None           # (Rahmen, Punkt): Figurteil meldet sein Gelenk selbst
        self.rahmen_punkte = None   # (Rahmen, {Schlüssel: Punkt}): Punkte ohne Modell (Knie, Hand, Auge …)

    def drehpunkt(self, p):
        """Andockteil oder Rad: der Punkt p (im Bau-Raum) wird zum Ursprung des Modells."""
        self.ursprung = V(p)

    def gelenk(self, figur, p):
        """Figurteil: Gelenk p (Hals, Schulter, Hüfte – im Raum der stehenden Figur) wird zum Ursprung und
        landet in andockpunkte.json unter dem Rahmen figur."""
        self.ursprung = V(p)
        self.anker = (figur, [round(float(c), 4) for c in p])

    # --- Verwaltung ---------------------------------------------------------------

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def neue_gruppe(self):
        self._gruppe += 1
        return self._gruppe

    @contextmanager
    def trafo(self, M):
        alt = self.matrix
        self.matrix = alt @ M
        try:
            yield
        finally:
            self.matrix = alt

    def gespiegelt(self):
        """Inhalt an der YZ-Ebene spiegeln (X → −X); Flächen werden richtig herum gedreht."""
        return self.trafo(SPIEGEL_X)

    def beidseitig_x(self, fn):
        """fn() einmal normal und einmal an X = 0 gespiegelt bauen."""
        fn()
        with self.gespiegelt():
            fn()

    def punkt(self, name, p):
        """Andockpunkt (z. B. Scharnier einer Tür) – steht in der README, nicht in models.json."""
        self.punkte[name] = [round(float(c), 4) for c in (self.matrix @ V(p))]

    def _neu(self):
        tb = bmesh.new()
        gl = tb.faces.layers.int.new("g")
        fl = tb.faces.layers.int.new("f")
        uv = tb.loops.layers.uv.new("uv")
        return tb, gl, fl, uv

    def _glaetten(self, tb, glatt):
        """glatt = None: alles flach. Sonst weich, Kanten über glatt Grad werden scharf."""
        tb.normal_update()
        if glatt is None:
            for f in tb.faces:
                f.smooth = False
            return
        grenze = math.radians(glatt)
        for e in tb.edges:
            if len(e.link_faces) != 2:
                e.smooth = False
                continue
            a, b = e.link_faces
            if not (a.smooth and b.smooth):
                e.smooth = False
                continue
            try:
                w = a.normal.angle(b.normal)
            except ValueError:
                w = 0.0
            if w > grenze:
                e.smooth = False

    def _uebernehmen(self, tb, M=None):
        gl, fl, uv = tb.faces.layers.int["g"], tb.faces.layers.int["f"], tb.loops.layers.uv["uv"]
        M = self.matrix @ M if M is not None else self.matrix
        dreh = M.determinant() < 0
        vmap = {v: self.bm.verts.new(M @ v.co) for v in tb.verts}
        for f in tb.faces:
            loops = list(f.loops)
            if dreh:
                loops.reverse()
            try:
                nf = self.bm.faces.new([vmap[l.vert] for l in loops])
            except ValueError:
                continue
            nf.material_index = f.material_index
            nf.smooth = f.smooth
            nf[self.g_layer] = f[gl]
            nf[self.f_layer] = f[fl]
            if f[fl]:
                for l_neu, l_alt in zip(nf.loops, loops):
                    l_neu[self.uv_layer].uv = l_alt[uv].uv
        for e in tb.edges:
            if not e.smooth:
                ne = self.bm.edges.get([vmap[e.verts[0]], vmap[e.verts[1]]])
                if ne is not None:
                    ne.smooth = False
        tb.free()

    def _faces_setzen(self, tb, faces, mat, gruppe, glatt):
        gl = tb.faces.layers.int["g"]
        g = gruppe if gruppe is not None else self.neue_gruppe()
        idx = self.mi(mat) if mat is not None else None
        for f in faces:
            if idx is not None:
                f.material_index = idx
            f.smooth = glatt is not None
            f[gl] = g
        return g

    # --- Bausteine ------------------------------------------------------------------

    def flaeche(self, pts, mat, gruppe=None, beidseitig=False, uv=None, M=None):
        """Polygon, Ecken gegen den Uhrzeigersinn von der sichtbaren Seite aus."""
        tb, gl, fl, uvl = self._neu()
        vs = [tb.verts.new(p) for p in pts]
        fs = [tb.faces.new(vs)]
        if beidseitig:
            vs2 = [tb.verts.new(p) for p in pts]
            fs.append(tb.faces.new(list(reversed(vs2))))
        g = self._faces_setzen(tb, fs, mat, gruppe, None)
        if uv is not None:
            for f, uvs in zip(fs, [uv, list(reversed(uv))]):
                f[fl] = 1
                for l, (u, v) in zip(f.loops, uvs):
                    l[uvl].uv = (u, v)
        self._glaetten(tb, None)
        self._uebernehmen(tb, M)
        return g

    def quader(self, a, b, mat, fase=0.0, kanten=None, ohne="", gruppe=None, M=None, glatt=None):
        """Kasten zwischen den Ecken a und b.
        ohne:   Seiten weglassen, z. B. "+y -z"
        kanten: Fasen nur an diesen Kanten: "+z" = Kanten der Oberseite, "z" = Kanten parallel zu Z,
                "-y&+z" = Kante zwischen Vorder- und Oberseite;
                None = alle Kanten, die nicht an eine weggelassene Seite grenzen."""
        x0, x1 = sorted((a[0], b[0]))
        y0, y1 = sorted((a[1], b[1]))
        z0, z1 = sorted((a[2], b[2]))
        ohne = set(ohne.split())
        tb, gl, fl, uvl = self._neu()
        co = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
              (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        vs = [tb.verts.new(c) for c in co]
        seiten = {"-z": (0, 3, 2, 1), "+z": (4, 5, 6, 7), "-y": (0, 1, 5, 4),
                  "+y": (2, 3, 7, 6), "-x": (3, 0, 4, 7), "+x": (1, 2, 6, 5)}
        name_von = {}
        for name, ix in seiten.items():
            f = tb.faces.new([vs[i] for i in ix])
            name_von[f] = name
        if fase > 0:
            tok = None if kanten is None else set(kanten.split())
            wahl = []
            for e in tb.edges:
                namen = {name_von[f] for f in e.link_faces}
                if namen & ohne:
                    continue
                d = e.verts[1].co - e.verts[0].co
                achse = "xyz"[max(range(3), key=lambda i: abs(d[i]))]
                if tok is None or any(_kante_passt(t, namen, achse) for t in tok):
                    wahl.append(e)
            if wahl:
                bmesh.ops.bevel(tb, geom=wahl, offset=fase, offset_type='OFFSET', segments=1,
                                profile=0.5, affect='EDGES', clamp_overlap=True)
        if ohne:
            tb.normal_update()
            richt = {"-z": V((0, 0, -1)), "+z": V((0, 0, 1)), "-y": V((0, -1, 0)),
                     "+y": V((0, 1, 0)), "-x": V((-1, 0, 0)), "+x": V((1, 0, 0))}
            weg = [f for f in tb.faces if any(f.normal.dot(richt[s]) > 0.999 for s in ohne)]
            bmesh.ops.delete(tb, geom=weg, context='FACES_ONLY')
            bmesh.ops.delete(tb, geom=[e for e in tb.edges if not e.link_faces], context='EDGES')
            bmesh.ops.delete(tb, geom=[v for v in tb.verts if not v.link_faces], context='VERTS')
        self._faces_setzen(tb, list(tb.faces), mat, gruppe, glatt)
        self._glaetten(tb, glatt)
        self._uebernehmen(tb, M)

    def sweep(self, punkte, profil, mat, normale=None, zu=False, deckel=(True, True), glatt=None,
              mats=None, offen=False, gruppe=None, M=None, start_oben=None, deckel_mat=None, schnitt=(None, None)):
        """Profil (2D, im Rahmen n/b) entlang punkte ziehen. Gehrung an inneren Punkten.
        normale: feste b-Richtung für ebene Pfade (z. B. Rahmen in der XZ-Ebene → (0, 1, 0)).
        zu:      geschlossener Pfad (Rahmen); offen: letzte Profilkante (zurück zum Anfang) weglassen.
        mats:    Material pro Profilkante (Kante k = Punkt k → k+1).
        schnitt: Normale der Schnittebene am Anfang/Ende (z. B. (0, 0, 1) für waagrecht abgeschnittene
                 Rohrfüße); None = rechtwinklig zum Pfad."""
        P = [V(p) for p in punkte]
        n = len(P)
        prof = [(float(p[0]), float(p[1])) for p in profil]
        K = len(prof)
        kmats = list(mats) if mats else [mat] * K
        kmats += [mat] * (K - len(kmats))
        if flaeche_2d(prof) < 0:
            prof = prof[::-1]
            kmats = [kmats[K - 2 - j] for j in range(K - 1)] + [kmats[K - 1]]
        nseg = n if zu else n - 1
        Tn = [(P[(i + 1) % n] - P[i]).normalized() for i in range(nseg)]
        rahmen = []
        if normale is not None:
            bfix = V(normale).normalized()
            for t in Tn:
                nn = bfix.cross(t)
                if nn.length < 1e-9:
                    raise ValueError("normale liegt parallel zum Pfad")
                nn.normalize()
                rahmen.append((nn, t.cross(nn)))
        else:
            t0 = Tn[0]
            ref = V(start_oben) if start_oben else (V((0, 0, 1)) if abs(t0.z) < 0.95 else V((0, 1, 0)))
            bb = (ref - t0 * ref.dot(t0)).normalized()
            nn = bb.cross(t0)
            rahmen.append((nn, bb))
            for i in range(1, nseg):
                q = Tn[i - 1].rotation_difference(Tn[i])
                nn, bb = q @ nn, q @ bb
                rahmen.append((nn, bb))
        tb, gl, fl, uvl = self._neu()
        ringe = []
        for i in range(n):
            if zu or 0 < i < n - 1:
                ti = Tn[i - 1]
                to = Tn[i % nseg]
                fn, fb = rahmen[i - 1]
                m = (ti + to)
                if m.length < 1e-9:
                    raise ValueError("Pfad kehrt um")
                m.normalize()
                pts = []
                for px, py in prof:
                    o = fn * px + fb * py
                    s = -o.dot(m) / ti.dot(m)
                    pts.append(P[i] + o + ti * s)
            else:
                fn, fb = rahmen[0] if i == 0 else rahmen[-1]
                pts = [P[i] + fn * px + fb * py for px, py in prof]
                ebene = schnitt[0] if i == 0 else schnitt[1]
                if ebene is not None:
                    ti = Tn[0] if i == 0 else Tn[-1]
                    m = V(ebene).normalized()
                    if abs(ti.dot(m)) < 0.2:
                        raise ValueError("Schnittebene zu flach zum Pfad")
                    pts = [p - ti * ((p - P[i]).dot(m) / ti.dot(m)) for p in pts]
            ringe.append([tb.verts.new(p) for p in pts])
        g = gruppe if gruppe is not None else self.neue_gruppe()
        seiten = []
        kn = range(K - 1) if offen else range(K)
        for i in range(nseg):
            r0, r1 = ringe[i], ringe[(i + 1) % n]
            for k in kn:
                k2 = (k + 1) % K
                f = tb.faces.new((r0[k], r0[k2], r1[k2], r1[k]))
                f.material_index = self.mi(kmats[k])
                seiten.append(f)
        self._faces_setzen(tb, seiten, None, g, glatt)
        kappen = []
        if not zu:
            if deckel[0]:
                kappen.append(tb.faces.new(list(reversed(ringe[0]))))
            if deckel[1]:
                kappen.append(tb.faces.new(ringe[-1]))
        if kappen:
            self._faces_setzen(tb, kappen, deckel_mat or mat, g, None)
        self._glaetten(tb, glatt)
        self._uebernehmen(tb, M)
        return g

    def dreh(self, profil, seg, mat, M=None, glatt=40, mats=None, w0=None, gruppe=None):
        """Drehkörper um die lokale Z-Achse. profil = [(r, z), …], r = 0 erzeugt eine Spitze.
        mats: Material pro Profilabschnitt (Abschnitt j = Punkt j → j+1). w0 = 0: Ecken auf den Achsen."""
        prof = [(float(r), float(z)) for r, z in profil]
        J = len(prof) - 1
        smats = list(mats) if mats else [mat] * J
        smats += [mat] * (J - len(smats))
        zu = prof + [(0.0, prof[-1][1]), (0.0, prof[0][1])]
        if flaeche_2d(zu) < 0:
            prof.reverse()
            smats.reverse()
        if w0 is None:
            w0 = math.pi / seg
        tb, gl, fl, uvl = self._neu()
        ringe = []
        for r, z in prof:
            if r < 1e-7:
                ringe.append([tb.verts.new((0.0, 0.0, z))])
            else:
                ringe.append([tb.verts.new((r * math.cos(w0 + 2 * math.pi * k / seg),
                                            r * math.sin(w0 + 2 * math.pi * k / seg), z)) for k in range(seg)])
        g = gruppe if gruppe is not None else self.neue_gruppe()
        alle = []
        for j in range(J):
            A, B = ringe[j], ringe[j + 1]
            if len(A) == 1 and len(B) == 1:
                continue
            for k in range(seg):
                k2 = (k + 1) % seg
                if len(A) == 1:
                    vs = (A[0], B[k2], B[k])
                elif len(B) == 1:
                    vs = (A[k], A[k2], B[0])
                else:
                    vs = (A[k], A[k2], B[k2], B[k])
                f = tb.faces.new(vs)
                f.material_index = self.mi(smats[j])
                alle.append(f)
        self._faces_setzen(tb, alle, None, g, glatt)
        self._glaetten(tb, glatt)
        self._uebernehmen(tb, M)
        return g

    def loft(self, ringe, mat, zu=True, deckel=(False, False), glatt=None, gruppe=None, M=None,
             mats=None, auto=True):
        """Ringe (gleich viele Punkte, oder 1 Punkt als Spitze) zu einer Hülle verbinden.
        auto: Flächen nach außen drehen (für geschlossene oder schalenförmige Körper)."""
        tb, gl, fl, uvl = self._neu()
        R_ = [[tb.verts.new(p) for p in ring_] for ring_ in ringe]
        g = gruppe if gruppe is not None else self.neue_gruppe()
        alle = []
        for j in range(len(R_) - 1):
            A, B = R_[j], R_[j + 1]
            m_ = mats[j] if mats else mat
            cnt = max(len(A), len(B))
            kn = range(cnt) if zu else range(cnt - 1)
            for k in kn:
                k2 = (k + 1) % cnt
                if len(A) == 1:
                    vs = (A[0], B[k2], B[k])
                elif len(B) == 1:
                    vs = (A[k], A[k2], B[0])
                else:
                    vs = (A[k], A[k2], B[k2], B[k])
                f = tb.faces.new(vs)
                f.material_index = self.mi(m_)
                alle.append(f)
        self._faces_setzen(tb, alle, None, g, glatt)
        kappen = []
        if deckel[0] and len(R_[0]) > 2:
            kappen.append(tb.faces.new(list(reversed(R_[0]))))
        if deckel[1] and len(R_[-1]) > 2:
            kappen.append(tb.faces.new(R_[-1]))
        if kappen:
            self._faces_setzen(tb, kappen, mat, g, None)
        if auto:
            bmesh.ops.recalc_face_normals(tb, faces=tb.faces[:])
        self._glaetten(tb, glatt)
        self._uebernehmen(tb, M)
        return g

    def netz(self, punkte, flaechen, mats, glatt=None, gruppe=None, M=None):
        """Zusammenhängendes Netz aus Ecken und Flächen (Indexlisten, gegen den Uhrzeigersinn von außen).
        Gemeinsame Ecken → weiche Schattierung über Flächen und Materialgrenzen hinweg.
        mats: ein Material für alles oder eine Liste mit einem Material pro Fläche."""
        tb, gl, fl, uvl = self._neu()
        vs = [tb.verts.new(p) for p in punkte]
        alle = []
        for i, idx in enumerate(flaechen):
            f = tb.faces.new([vs[j] for j in idx])
            f.material_index = self.mi(mats[i] if isinstance(mats, (list, tuple)) else mats)
            alle.append(f)
        g = self._faces_setzen(tb, alle, None, gruppe, glatt)
        self._glaetten(tb, glatt)
        self._uebernehmen(tb, M)
        return g

    # --- abgeleitete Bausteine --------------------------------------------------------

    def rf(self, seite, wert, a, b, mat, gruppe=None, M=None, uv=None):
        """Achsparalleles Rechteck auf der Ebene achse = wert, sichtbar von seite ("+z" = von oben).
        a, b: Bereiche der beiden anderen Achsen in der Reihenfolge x, y, z."""
        ax = "xyz".index(seite[1])
        sg = 1 if seite[0] == "+" else -1
        andere = [i for i in range(3) if i != ax]
        pts = []
        for u, v in ((a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1])):
            p = [0.0, 0.0, 0.0]
            p[ax], p[andere[0]], p[andere[1]] = wert, u, v
            pts.append(tuple(p))
        n = (V(pts[1]) - V(pts[0])).cross(V(pts[2]) - V(pts[0]))
        if n[ax] * sg < 0:
            pts.reverse()
        return self.flaeche(pts, mat, gruppe=gruppe, M=M, uv=uv)

    def poly(self, pts, mat, richtung_n, gruppe=None, M=None):
        """Polygon, das zur Richtung richtung_n zeigt (Reihenfolge wird bei Bedarf umgedreht)."""
        P = [V(p) for p in pts]
        n = V((0.0, 0.0, 0.0))
        for i in range(len(P)):
            n += P[i].cross(P[(i + 1) % len(P)])
        if n.dot(V(richtung_n)) < 0:
            pts = list(reversed(pts))
        return self.flaeche(pts, mat, gruppe=gruppe, M=M)

    def zyl(self, p0, p1, r, seg, mat, deckel=(True, True), r1=None, glatt=50, w0=None, gruppe=None, mats=None):
        """Zylinder (Deckel als n-Eck) oder Kegelstumpf (Deckel als Fächer) von p0 nach p1."""
        if (r1 is None or abs(r1 - r) < 1e-9) and not mats:
            ww = math.pi / seg if w0 is None else w0
            d = V(p1) - V(p0)
            oben = V((0, 1, 0)) if abs(d.normalized().z) > 0.95 else V((0, 0, 1))
            return self.sweep([p0, p1], kreis(r, seg, ww), mat, deckel=deckel, glatt=glatt, gruppe=gruppe,
                              start_oben=oben)
        M, h = richtung(p0, p1)
        r1 = r if r1 is None else r1
        prof = [(r, 0.0), (r1, h)]
        sm = [mats[1]] if mats else None
        if deckel[0]:
            prof.insert(0, (0.0, 0.0))
            if mats:
                sm.insert(0, mats[0])
        if deckel[1]:
            prof.append((0.0, h))
            if mats:
                sm.append(mats[2])
        return self.dreh(prof, seg, mat, M=M, glatt=glatt, w0=w0, gruppe=gruppe, mats=sm)

    def rohr(self, punkte, r, seg, mat, deckel=(False, False), glatt=50, normale=None, zu=False, gruppe=None,
             start_oben=None, schnitt=(None, None)):
        return self.sweep(punkte, kreis(r, seg), mat, normale=normale, zu=zu, deckel=deckel, glatt=glatt,
                          gruppe=gruppe, start_oben=start_oben, schnitt=schnitt)

    def kugel(self, mitte, r, seg, ringe, mat, rz=None, glatt=80, gruppe=None, mats=None, w0=None):
        rz = r if rz is None else rz
        prof = [(0.0, -rz)]
        for i in range(1, ringe):
            a = -0.5 * math.pi + math.pi * i / ringe
            prof.append((r * math.cos(a), rz * math.sin(a)))
        prof.append((0.0, rz))
        return self.dreh(prof, seg, mat, M=T(*mitte), glatt=glatt, gruppe=gruppe, mats=mats, w0=w0)

    def stab(self, p0, p1, b, h, mat, fase=0.0, normale=(0, 0, 1), deckel=(True, True), ecken=(1, 1, 1, 1),
             gruppe=None, mats=None, offen=False, schnitt=(None, None)):
        """Rechteckstab b × h (b quer zum Pfad in n-Richtung, h in normale-Richtung), Kanten mit Fase."""
        prof = rechteck(-b / 2, -h / 2, b / 2, h / 2, fase, ecken)
        return self.sweep([p0, p1], prof, mat, normale=normale, deckel=deckel, gruppe=gruppe, mats=mats,
                          offen=offen, schnitt=schnitt)

    def kissen(self, x0, y0, x1, y1, z0, z1, r, mat, seg=1, wulst=0.0, kuppel=0.0, boden=False, glatt=75, M=None,
               mats=None):
        """Weiches Polster: abgerundeter Kasten, in der Mitte um wulst nach außen gewölbt,
        Oberseite um kuppel nach oben gewölbt (Fächer zur Mitte). boden=True: Unterseite schließen."""
        h = z1 - z0
        zm = z0 + h * 0.5
        rr = min(r, (x1 - x0) / 2 - 0.001, (y1 - y0) / 2 - 0.001)
        e_kante = min(rr * 0.75, h * 0.3)
        ringe = [ring(x0, y0, x1, y1, rr, z0, seg, e_kante * 0.8),
                 ring(x0 - wulst, y0 - wulst, x1 + wulst, y1 + wulst, rr + wulst, zm, seg),
                 ring(x0, y0, x1, y1, rr, z1, seg, e_kante)]
        mitte = ((x0 + x1) / 2, (y0 + y1) / 2, z1 + kuppel)
        if kuppel > 0:
            ringe.append([mitte])
            return self.loft(ringe, mat, deckel=(boden, False), glatt=glatt, M=M, mats=mats)
        return self.loft(ringe, mat, deckel=(boden, True), glatt=glatt, M=M, mats=mats)

    def hoehenfeld(self, x0, y0, x1, y1, nx, ny, hoehe, mat, rand=None, glatt=70, M=None):
        """Fläche über einem Raster (nx × ny Felder), z = hoehe(x, y). rand = z-Wert, bis zu dem die vier
        Seiten herunterhängen (None: keine Seiten). Gut für Tücher, Decken und Laken."""
        xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
        ys = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]
        punkte = []
        for j, y in enumerate(ys):
            for i, x in enumerate(xs):
                punkte.append((x, y, hoehe(x, y)))
        k = lambda i, j: j * (nx + 1) + i  # noqa: E731
        flaechen = [[k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)] for j in range(ny) for i in range(nx)]
        if rand is not None:
            basis = len(punkte)
            umlauf = ([k(i, 0) for i in range(nx + 1)] + [k(nx, j) for j in range(1, ny + 1)]
                      + [k(i, ny) for i in range(nx - 1, -1, -1)] + [k(0, j) for j in range(ny - 1, 0, -1)])
            for idx in umlauf:
                x, y, z = punkte[idx]
                punkte.append((x, y, rand(x, y) if callable(rand) else rand))
            n = len(umlauf)
            for a in range(n):
                b = (a + 1) % n
                flaechen.append([umlauf[b], umlauf[a], basis + a, basis + b])
        return self.netz(punkte, flaechen, mat, glatt=glatt, M=M)

    # --- Abschluss ----------------------------------------------------------------------

    def uv_rechnen(self):
        bm = self.bm
        bm.normal_update()
        typen = [m["typ"] for m in self.mats]
        gl, fl, uvl = self.g_layer, self.f_layer, self.uv_layer
        roh = {}
        grenzen = {}
        for f in bm.faces:
            if f[fl]:
                continue
            nrm = f.normal
            ax = max(range(3), key=lambda i: abs(nrm[i]))
            sg = 1 if nrm[ax] >= 0 else -1
            uvs = [_proj(l.vert.co, ax, sg) for l in f.loops]
            roh[f] = (ax, sg, uvs)
            typ = typen[f.material_index]
            if typ in spez.UV_NULL_EINS:
                k = (f[gl], ax, sg)
                us = [u for u, v in uvs]
                vs_ = [v for u, v in uvs]
                if k in grenzen:
                    a = grenzen[k]
                    grenzen[k] = [min(a[0], min(us)), max(a[1], max(us)), min(a[2], min(vs_)), max(a[3], max(vs_))]
                else:
                    grenzen[k] = [min(us), max(us), min(vs_), max(vs_)]
        for f, (ax, sg, uvs) in roh.items():
            typ = typen[f.material_index]
            k = (f[gl], ax, sg)
            for l, (u, v) in zip(f.loops, uvs):
                if typ in spez.UV_NULL_EINS:
                    a = grenzen[k]
                    du, dv = a[1] - a[0], a[3] - a[2]
                    l[uvl].uv = ((u - a[0]) / du if du > 1e-9 else 0.0, (v - a[2]) / dv if dv > 1e-9 else 0.0)
                else:
                    l[uvl].uv = (u, v)

    def zentrieren(self):
        """Grundfläche (Begrenzungsrechteck in XY) mittig um den Ursprung legen."""
        if not self.bm.verts:
            return
        xs = [v.co.x for v in self.bm.verts]
        ys = [v.co.y for v in self.bm.verts]
        # auf ganze Millimeter, damit Maße im mm-Raster beim Export nicht auf x,5 mm landen
        dx = round(-(min(xs) + max(xs)) / 2 * 1000) / 1000
        dy = round(-(min(ys) + max(ys)) / 2 * 1000) / 1000
        for v in self.bm.verts:
            v.co.x += dx
            v.co.y += dy
        for k, p in self.punkte.items():
            self.punkte[k] = [round(p[0] + dx, 4), round(p[1] + dy, 4), p[2]]

    def verschieben(self, d):
        """Alles (Ecken und Andockpunkte) um d verschieben."""
        d = V(d)
        for v in self.bm.verts:
            v.co += d
        for k, p in self.punkte.items():
            self.punkte[k] = [round(p[0] + d.x, 4), round(p[1] + d.y, 4), round(p[2] + d.z, 4)]

    def fertig(self, coll):
        art = spez.SPEZ.get(self.id, {}).get("art")
        if art in ("frei", "hoch"):
            self.zentrieren()
        elif art in ("teil", "rad", "gelenk", "werkzeug"):
            if self.ursprung is None:
                raise ValueError("%s: Andockteil ohne drehpunkt()/gelenk()" % self.id)
            self.verschieben(-self.ursprung)
        if art == "gelenk" and self.anker is None and not spez.SPEZ.get(self.id, {}).get("wie"):
            raise ValueError("%s: Figurteil ohne gelenk()" % self.id)
        import schoen
        self.mats = schoen.material_tausch(self.id, self.mats)
        self.uv_rechnen()
        teile = {(mt["typ"], mt["farbe"], round(float(mt.get("emit", 0.0)), 2), mt.get("rolle")) for mt in self.mats}
        if len(teile) > spez.MAX_TEILE:
            raise ValueError("%s: %d Teile (Material + Farbe), höchstens %d: %s" % (
                self.id, len(teile), spez.MAX_TEILE, sorted(teile)))
        ecken = schoen.geometrie(self.id, self.bm, self.mats)      # Fasen, weiche/harte Kanten, Normalen
        me = bpy.data.meshes.new(self.id)
        self.bm.to_mesh(me)
        self.bm.free()
        for name in ("uvgruppe", "uvfest"):
            a = me.attributes.get(name)
            if a is not None:
                me.attributes.remove(a)
        for mat in self.mats:
            me.materials.append(mat)
        if ecken is not None:
            if len(ecken) != len(me.loops):
                raise ValueError("%s: %d Normalen für %d Ecken" % (self.id, len(ecken), len(me.loops)))
            me.normals_split_custom_set(ecken)
        me.validate(clean_customdata=False)
        obj = bpy.data.objects.new(self.id, me)
        obj["tycoon"] = 1
        coll.objects.link(obj)
        return obj


# ------------------------------------------------------------------------------
# Bausteine aus mehreren Teilen
# ------------------------------------------------------------------------------


def platte_mit_ausschnitt(m, a, b, loch, mat, fase=0.004):
    """Platte zwischen den Ecken a und b mit rechteckigem Ausschnitt loch = (x0, y0, x1, y1), z. B. für ein
    Spülbecken. Vier Stücke ohne Flächen zum Ausschnitt hin (die Beckenwände decken ihn); Fase oben außen."""
    x0, y0, z0 = a
    x1, y1, z1 = b
    lx0, ly0, lx1, ly1 = loch
    k = "-x&+z +x&+z -y&+z +y&+z"
    m.quader((x0, y0, z0), (lx0, y1, z1), mat, fase=fase, kanten=k, ohne="+x -z")
    m.quader((lx1, y0, z0), (x1, y1, z1), mat, fase=fase, kanten=k, ohne="-x -z")
    if ly0 > y0:
        m.quader((lx0, y0, z0), (lx1, ly0, z1), mat, fase=fase, kanten=k, ohne="-x +x +y -z")
    if ly1 < y1:
        m.quader((lx0, ly1, z0), (lx1, y1, z1), mat, fase=fase, kanten=k, ohne="-x +x -y -z")


def becken(m, loch, z_oben, z_unten, mat, boden_mat=None):
    """Rechteckiges Becken unter einem Ausschnitt: Boden und vier Wände, alle nach innen sichtbar."""
    lx0, ly0, lx1, ly1 = loch
    m.rf("+z", z_unten, (lx0, lx1), (ly0, ly1), boden_mat or mat)
    m.rf("+x", lx0, (ly0, ly1), (z_unten, z_oben), mat)
    m.rf("-x", lx1, (ly0, ly1), (z_unten, z_oben), mat)
    m.rf("+y", ly0, (lx0, lx1), (z_unten, z_oben), mat)
    m.rf("-y", ly1, (lx0, lx1), (z_unten, z_oben), mat)


def platte3d(m, ecken, dicke, mat, oben=None, glatt=None):
    """Flache Platte aus einem konvexen Vieleck im Raum, dicke senkrecht dazu (je zur Hälfte nach beiden Seiten).
    oben: Richtung, in die die erste Deckfläche zeigen soll (sonst wie der Umlauf der Ecken)."""
    P = [V(p) for p in ecken]
    n = V((0.0, 0.0, 0.0))
    for i in range(len(P)):
        n += P[i].cross(P[(i + 1) % len(P)])
    if oben is not None and n.dot(V(oben)) < 0:
        P.reverse()
        n = -n
    n.normalize()
    h = n * (dicke / 2)
    k = len(P)
    punkte = [tuple(p + h) for p in P] + [tuple(p - h) for p in P]
    flaechen = [list(range(k)), list(range(2 * k - 1, k - 1, -1))]
    for i in range(k):
        j = (i + 1) % k
        flaechen.append([k + i, k + j, j, i])
    m.netz(punkte, flaechen, mat, glatt=glatt)


def _kante_passt(token, namen, achse):
    """"+z" = Kante der Oberseite, "z" = parallel zu Z, "-y&+z" = Kante zwischen Vorder- und Oberseite."""
    if "&" in token:
        return set(token.split("&")) <= namen
    if token in ("x", "y", "z"):
        return achse == token
    return token in namen


def _proj(co, ax, sg):
    """Blickrichtige Box-Projektion in Metern: u nach rechts, v nach oben."""
    x, y, z = co
    if ax == 0:
        return (y, z) if sg > 0 else (-y, z)
    if ax == 1:
        return (-x, z) if sg > 0 else (x, z)
    return (x, y) if sg > 0 else (x, -y)
