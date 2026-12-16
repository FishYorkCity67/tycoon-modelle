# -*- coding: utf-8 -*-
"""
Byte Tycoon – Vorgaben für alle Modelle (ohne Blender nutzbar).

Pro Modell:
  name     Anzeigename
  block    Gruppe für README und Commits
  datei    JSON-Datei, in der das Modell landet (höchstens 130 Modelle und 3 MB pro Datei)
  art      frei     Ursprung auf dem Boden in der Mitte der Grundfläche, Vorderseite −Y
           hoch     hängt oder sitzt in fester Höhe (Fenster, Wäscheleine, Kronleuchter):
                    Ursprung auf dem Boden darunter, das Ding auf seiner echten Höhe (z0 = Unterkante)
           stock    Gebäude-Stück: Grundfläche genau B × T um den Ursprung, Unterkante 0, Oberkante genau H;
                    vor der Fassade (−Y) darf etwas überstehen (Gesims, Fensterbänke, Markise)
           raster   Bodenstück auf dem 4-m-Raster: genau ±2,00 m in X und Y um den Ursprung
           teil     Andockteil: Ursprung im Dreh- bzw. Gleitpunkt (Scharnier, Achse), in Ruhelage gebaut
           rad      Rad: Ursprung in der Radmitte, Achse entlang X, links und rechts gleich verwendbar
           gelenk   Figurteil: Ursprung im Gelenk (Hals, Schulter, Hüfte), in Ruhelage gebaut
  max      höchstens so viele Dreiecke (bei Figuren gilt zusätzlich die Summe pro Figur)
  groesse  Soll-Größe B × T × H in Metern (X × Y × Z); None = nicht geprüft
  tol      erlaubte Abweichung der Größe (Anteil), Standard 5 %
  z0       bei „hoch“: Unterkante über dem Boden
  emit     Leuchtstärken der Teile mit Material „leuchtend“ (jede muss vorkommen, keine andere)
  figur    bei „gelenk“: Figurtyp (= Rahmen in andockpunkte.json)
  hinweis  Anmerkung für die README
"""
import re

MAX_JSON_BYTES = 3 * 1000 * 1000
MAX_MODELLE_PRO_DATEI = 130
MAX_TEILE = 8
MAX_TEILE_PRO_RAHMEN = 16
MAX_DREIECKE = 2500                 # hart, pro Modell (auch nach Fasen)
POS_MAX = 6000                      # mm, jeder Wert von pos
MAX_ECKEN_PRO_TEIL = 65000
EMIT_MAX = 3.0
ID_MUSTER = re.compile(r"^[a-z0-9_]{1,24}$")
MATERIALIEN = ("holz", "metall", "lack", "plastik", "keramik", "chrom", "stoff", "pflanze", "glas",
               "leuchtend", "schild", "stein", "beton", "essen", "gold",
               # neu (Schön-Modus); im Schnell-Modus nimmt das Spiel ein ähnliches altes Material
               "spiegel", "wasser", "fliese", "marmor", "asphalt", "gummi", "leder", "haut", "haare")
ROLLEN = ("haut", "haare", "oberteil", "hose", "schuhe", "akzent")   # nur bei Menschen: färbt das Spiel pro Person
UV_NULL_EINS = ("glas", "leuchtend", "schild")   # UV 0–1 über jede Fläche bzw. Flächengruppe
RASTER = 4.0
STOCKWERK = 3.0
VORBAU = 1.2                        # so weit darf bei „stock“ etwas vor der Fassade stehen (m)

# Grenzen aus der Vorgabe
FIGUR, GROSS, MOEBEL, KLEIN, GEB, DEKO = 1500, 1500, 1000, 300, 1500, 400

D0 = "models.json"
DF = "models_figuren.json"
D2, D3, D4, D5, D6 = ("models_welt%d.json" % i for i in range(2, 7))
DW = "models_wohnen.json"
DV = "models_fahrzeuge.json"
DS = "models_stadt.json"
DM = "models_menschen.json"
DM2 = "models_menschen_2.json"
DZ = "models_zubereitung.json"
DATEIEN = [D0, DF, D2, D3, D4, D5, D6, DW, DV, DS, DM, DM2, DZ]

B_START = "Figuren: Taube"
B_ZIMMER = "Welt 1: Startzimmer"
B_STRASSE = "Welt 1: Straße"
B_MARKT = "Welt 1: Marktplatz"
B_STAND = "Welt 1: Waffelstände"
B_ZUB = "Welt 1: Zubehör"
B_VERKEHR = "Fahrrad und Verkehr"
B_FIG = "Figuren: Hund"
B_W2 = "Welt 2: Garage mit 3D-Druckern"
B_W3 = "Welt 3: Laden und Foodtruck"
B_W4 = "Welt 4: Büro"
B_W5 = "Welt 5: Casino"
B_W6 = "Welt 6: Fabrik und Wolkenkratzer"
B_WOHNEN = "Wohnen"
B_FAHRZ = "Fahrzeuge"
B_STADT = "Stadt-Baukasten"
B_WETTER = "Wetter und Jahreszeit"
B_MENSCHEN = "Menschen: Spieler, Kunden, Personal"
B_MENSCHEN2 = "Menschen: Personal und Passanten"
B_ZUBEREITUNG = "Zubereitung: Waffelstand, 3D-Druck, Café"

BLOECKE = [B_START, B_ZIMMER, B_STRASSE, B_MARKT, B_STAND, B_ZUB, B_VERKEHR, B_FIG, B_W2, B_W3, B_W4, B_W5,
           B_W6, B_WOHNEN, B_FAHRZ, B_STADT, B_WETTER, B_MENSCHEN, B_MENSCHEN2, B_ZUBEREITUNG]

# ------------------------------------------------------------------------------
# Figuren: Rahmen-id → Teile; jedes Teil ist ein eigenes Modell <figur>_<teil>
# ------------------------------------------------------------------------------

MENSCH = ("kopf", "rumpf", "arm_l", "arm_r", "bein_l", "bein_r")
TEILNAMEN = {"kopf": "Kopf", "rumpf": "Rumpf", "arm_l": "linker Arm", "arm_r": "rechter Arm",
             "bein_l": "linkes Bein", "bein_r": "rechtes Bein", "fluegel_l": "linker Flügel",
             "fluegel_r": "rechter Flügel", "bein_v": "Vorderbein", "bein_h": "Hinterbein",
             "bein_vl": "linkes Vorderbein", "bein_vr": "rechtes Vorderbein", "bein_hl": "linkes Hinterbein",
             "bein_hr": "rechtes Hinterbein"}

# figur: (Name, Block, Datei, Grenze Summe, Höhe in m, Teile)
# Menschen (Prompt 2): Höhe = Körpergröße mit Schuhen bis zum Scheitel (Haare, Hut und Helm kommen dazu)
MENSCH_GRENZE = 3000
MENSCH_TEIL_MAX = {"kopf": 900, "rumpf": 900, "arm_l": 300, "arm_r": 300, "bein_l": 300, "bein_r": 300}
MENSCH_PUNKTE = ("knie_l", "knie_r", "ellbogen_l", "ellbogen_r", "taille", "hand_l", "hand_r", "auge")
FIGUREN = {
    "taube": ("Taube", B_START, D0, DEKO, 0.28, ("rumpf", "kopf", "fluegel_l", "fluegel_r")),
    "hund": ("Hund", B_FIG, DF, FIGUR, 0.62, ("rumpf", "kopf", "bein_vl", "bein_vr", "bein_hl", "bein_hr")),
}
_MENSCHEN = (
    # id, Name, Datei, Größe
    ("spieler1", "Spieler, Stufe 1: Hoodie mit Loch, Jogginghose, alte Turnschuhe", 1, 1.78),
    ("spieler2", "Spieler, Stufe 2: saubere Freizeitkleidung", 1, 1.78),
    ("spieler3", "Spieler, Stufe 3: Hemd mit Weste", 1, 1.78),
    ("spieler4", "Spieler, Stufe 4: Anzug, Uhr, Sonnenbrille", 1, 1.78),
    ("kunde_normal", "Kunde: normal", 1, 1.76),
    ("kunde_eilig", "Kunde: eilig, mit Aktentasche und Handy", 1, 1.80),
    ("kunde_vip", "Kundin: VIP mit Pelzmantel und Goldkette", 1, 1.72),
    ("kunde_kritiker", "Kunde: Restaurantkritiker mit Notizblock und Brille", 1, 1.77),
    ("kunde_kind", "Kunde: Kind", 1, 1.25),
    ("kunde_rentner", "Kunde: Rentner, leicht gebeugt, Strickjacke, Hundeleine", 1, 1.70),
    ("verkaeufer", "Mitarbeiter: Verkäufer mit Schürze und Cap", 1, 1.79),
    ("buero", "Mitarbeiter: Büroangestellter", 1, 1.80),
    ("arbeiter", "Mitarbeiter: Fabrikarbeiter mit Helm und Warnweste", 2, 1.82),
    ("croupier", "Mitarbeiterin: Croupière mit Weste und Fliege", 2, 1.70),
    ("tuersteher", "Türsteher: breit, schwarzer Anzug", 2, 1.92),
    ("kundin", "Kundin: normal", 2, 1.66),
    ("kundin_eilig", "Kundin: Business, mit Handtasche", 2, 1.68),
    ("verkaeuferin", "Mitarbeiterin: Verkäuferin mit Schürze", 2, 1.65),
    ("buero_frau", "Mitarbeiterin: Büroangestellte", 2, 1.67),
    ("jogger", "Passantin: Joggerin in Sportsachen", 2, 1.68),
    ("teenager", "Passant: Teenager mit Kopfhörern und Hoodie", 2, 1.74),
    ("einkaeuferin", "Passantin: Einkäuferin mit Stoffbeutel", 2, 1.64),
    ("herr_hut", "Passant: älterer Herr mit Mantel und Hut", 2, 1.75),
    ("studentin", "Passantin: Studentin mit Rucksack", 2, 1.67),
)
MENSCHEN = tuple(f for f, _, _, _ in _MENSCHEN)
for _f, _name, _d, _h in _MENSCHEN:
    FIGUREN[_f] = (_name, B_MENSCHEN if _d == 1 else B_MENSCHEN2, DM if _d == 1 else DM2, MENSCH_GRENZE, _h, MENSCH)


def _m(mid, name, block, datei, art, mx, groesse, emit=(), tol=0.05, z0=None, figur=None, hinweis="",
       h_genau=True, wie=None):
    return mid, {"name": name, "block": block, "datei": datei, "art": art, "max": mx, "groesse": groesse,
                 "emit": tuple(emit), "tol": tol, "z0": z0, "figur": figur, "hinweis": hinweis,
                 "h_genau": h_genau, "wie": wie}


def _figur_teile(fig):
    name, block, datei, grenze, _, teile = FIGUREN[fig]
    return [_m("%s_%s" % (fig, t), "%s – %s" % (name.split(":")[0], TEILNAMEN[t]), block, datei, "gelenk",
               MENSCH_TEIL_MAX[t] if fig in MENSCHEN else grenze, None, figur=fig) for t in teile]


N = None

# Reihenfolge = Bau-Reihenfolge
_LISTE = (
    _figur_teile("taube")
    + [
        # --- Welt 1: Startzimmer ------------------------------------------------------------------
        _m("startzimmer", "Startzimmer (Raum, vorne offen)", B_ZIMMER, D0, "frei", GEB, (3.84, 3.32, 2.82),
           emit=(1.2,), hinweis="Tür und Fenster sitzen über andockpunkte.json in ihren Öffnungen"),
        _m("startzimmer_tuer", "Zimmertür (alt)", B_ZIMMER, D0, "teil", KLEIN, (0.86, 0.17, 2.04), tol=0.1,
           hinweis="Ursprung in der Scharnierachse unten; dreht um Z ins Zimmer"),
        _m("fenster_klebeband", "Fenster mit Klebeband", B_ZIMMER, D0, "hoch", DEKO, (1.14, 0.20, 1.40), z0=0.85),
        _m("matratze", "Matratze am Boden", B_ZIMMER, D0, "frei", MOEBEL, (0.95, 2.05, 0.28), tol=0.1),
        _m("campingkocher", "Campingkocher mit Topf", B_ZIMMER, D0, "frei", MOEBEL, (0.26, 0.19, 0.24), emit=(1.5,),
           tol=0.12),
        _m("roehrenfernseher", "Kaputter Röhrenfernseher", B_ZIMMER, D0, "frei", MOEBEL, (0.60, 0.48, 0.80),
           emit=(0.6,), tol=0.12),
        _m("waescheleine", "Wäscheleine mit Wäsche", B_ZIMMER, D0, "hoch", DEKO, (2.40, 0.06, 0.85), z0=1.12,
           tol=0.12),
        _m("pizzakarton", "Offener Pizzakarton", B_ZIMMER, D0, "frei", KLEIN, (0.33, 0.36, 0.37), tol=0.1),
        # --- Welt 1: Straße -------------------------------------------------------------------------
        _m("altbau_eg", "Altbau, Erdgeschoss", B_STRASSE, D0, "stock", GEB, (8.0, 8.0, 3.0), emit=(0.8,)),
        _m("altbau_og", "Altbau, Obergeschoss", B_STRASSE, D0, "stock", GEB, (8.0, 8.0, 3.0), emit=(0.8,)),
        _m("altbau_dach", "Altbau, Dach", B_STRASSE, D0, "stock", GEB, (8.0, 8.0, 4.6), emit=(0.8,), h_genau=False,
           tol=0.1),
        _m("plattenbau_eg", "Plattenbau, Erdgeschoss", B_STRASSE, D0, "stock", GEB, (10.8, 10.0, 3.0), emit=(0.8,)),
        _m("plattenbau_og", "Plattenbau, Obergeschoss", B_STRASSE, D0, "stock", GEB, (10.8, 10.0, 3.0), emit=(0.8,)),
        _m("plattenbau_dach", "Plattenbau, Dachkante", B_STRASSE, D0, "stock", GEB, (10.8, 10.0, 1.6), h_genau=False,
           tol=0.2),
        _m("kiosk", "Kiosk", B_STRASSE, D0, "frei", GROSS, (2.80, 2.40, 2.95), emit=(1.4,), tol=0.1),
        _m("bushaltestelle", "Bushaltestelle", B_STRASSE, D0, "frei", MOEBEL, (4.30, 1.60, 2.70), emit=(1.2,), tol=0.1),
        _m("laterne", "Straßenlaterne", B_STRASSE, D0, "frei", DEKO, (0.40, 1.10, 5.00), emit=(2.0,), tol=0.1),
        _m("muelltonne", "Mülltonne", B_STRASSE, D0, "frei", DEKO, (0.58, 0.74, 1.07), tol=0.1),
        _m("fahrradstaender", "Fahrradständer", B_STRASSE, D0, "frei", DEKO, (2.40, 0.08, 0.80), tol=0.15),
        _m("gully", "Gully", B_STRASSE, D0, "frei", DEKO, (0.50, 0.50, 0.02), tol=0.25),
        _m("hydrant", "Hydrant", B_STRASSE, D0, "frei", DEKO, (0.42, 0.30, 0.95), tol=0.15),
        _m("bauzaun", "Bauzaun", B_STRASSE, D0, "frei", DEKO, (3.50, 0.70, 2.05), tol=0.08),
        # --- Welt 1: Marktplatz -----------------------------------------------------------------------
        _m("pflaster", "Pflaster-Bodenplatte", B_MARKT, D0, "raster", 700, (4.0, 4.0, 0.01), tol=0.6),
        _m("brunnen", "Marktbrunnen", B_MARKT, D0, "frei", GEB, (3.60, 3.60, 2.20), tol=0.1),
        _m("bank", "Parkbank", B_MARKT, D0, "frei", DEKO, (1.80, 0.66, 0.84), tol=0.08),
        _m("marktstand_obst", "Marktstand Obst und Gemüse", B_MARKT, D0, "frei", GROSS, (2.50, 1.80, 2.50), tol=0.1),
        _m("marktstand_blumen", "Marktstand Blumen", B_MARKT, D0, "frei", GROSS, (2.50, 1.80, 2.50), tol=0.1),
        _m("marktstand_fisch", "Marktstand Fisch", B_MARKT, D0, "frei", GROSS, (2.50, 1.80, 2.50), tol=0.1),
        _m("marktschirm", "Marktschirm", B_MARKT, D0, "frei", DEKO, (3.00, 3.00, 2.60), tol=0.08),
        # --- Welt 1: Waffelstände ----------------------------------------------------------------------
        _m("waffelstand_1", "Waffelstand 1: Klapptisch und Sonnenschirm", B_STAND, D0, "frei", GROSS,
           (2.00, 2.00, 2.20), emit=(1.0,), tol=0.12,
           hinweis="Theke 0,74 m hoch; Deckel dockt an. Verkäufer steht hinter dem Eisen (+Y)"),
        _m("waffelstand_2", "Waffelstand 2: Holzstand mit Dach", B_STAND, D0, "frei", GROSS, (2.50, 1.80, 2.75),
           emit=(1.0,), tol=0.1,
           hinweis="Theke 0,99 m hoch; zwei Deckel und die Kassen-Schublade docken an. Verkäufer steht zwischen "
                   "Theke und Rückwand"),
        _m("waffelstand_3", "Waffelstand 3: Verkaufswagen mit Leuchtschrift", B_STAND, D0, "frei", GROSS,
           (5.00, 2.72, 3.10), emit=(1.6,), tol=0.05,
           hinweis="Klappe offen (oben Vordach, unten Ablage); innen Boden auf 0,60 m, Theke 1,45 m. Zwei Deckel "
                   "und die Kassen-Schublade docken an"),
        # --- Welt 1: Zubehör --------------------------------------------------------------------------
        _m("waffeleisen", "Waffeleisen", B_ZUB, D0, "frei", 600, (0.30, 0.46, 0.09), emit=(1.0,), tol=0.15,
           hinweis="steht wie im Stand: Scharnier zur Kundenseite (−Y), Griffe und Lampe zur Bedienseite (+Y)"),
        _m("waffeleisen_deckel", "Waffeleisen-Deckel", B_ZUB, D0, "teil", 400, (0.28, 0.34, 0.07), tol=0.2,
           hinweis="Ursprung in der Scharnierachse; dreht um X nach oben auf"),
        _m("waffel", "Waffel", B_ZUB, D0, "frei", KLEIN, (0.11, 0.17, 0.025), tol=0.15),
        _m("waffel_puderzucker", "Waffel mit Puderzucker", B_ZUB, D0, "frei", KLEIN, (0.11, 0.17, 0.03), tol=0.2),
        _m("waffel_schoko", "Waffel mit Schokolade", B_ZUB, D0, "frei", KLEIN, (0.11, 0.17, 0.03), tol=0.2),
        _m("waffel_erdbeeren", "Waffel mit Erdbeeren", B_ZUB, D0, "frei", KLEIN, (0.11, 0.17, 0.05), tol=0.25),
        _m("waffel_sahne", "Waffel mit Sahne", B_ZUB, D0, "frei", KLEIN, (0.11, 0.17, 0.07), tol=0.25),
        _m("teller", "Teller", B_ZUB, D0, "frei", KLEIN, (0.24, 0.24, 0.025), tol=0.15),
        _m("becher", "Becher (to go)", B_ZUB, D0, "frei", KLEIN, (0.09, 0.09, 0.12), tol=0.15),
        _m("getraenkekuehlschrank", "Getränkekühlschrank", B_ZUB, D0, "frei", MOEBEL, (0.60, 0.68, 1.70),
           emit=(1.2,), tol=0.08),
        _m("kaffeemaschine", "Kakao- und Kaffeemaschine", B_ZUB, D0, "frei", MOEBEL, (0.34, 0.46, 0.56), emit=(0.8,),
           tol=0.12),
        _m("kasse", "Kasse", B_ZUB, D0, "frei", 700, (0.40, 0.42, 0.30), emit=(0.8,), tol=0.15,
           hinweis="Kundenanzeige nach −Y, Tasten und Schublade zur Bedienseite (+Y)"),
        _m("kasse_schublade", "Kassen-Schublade", B_ZUB, D0, "teil", KLEIN, (0.36, 0.36, 0.08), tol=0.15,
           hinweis="Ursprung unten an der Vorderkante; fährt nach +Y heraus"),
        _m("geldschein", "Geldschein", B_ZUB, D0, "frei", KLEIN, (0.14, 0.07, 0.003), tol=0.5),
        _m("muenze", "Münze", B_ZUB, D0, "frei", KLEIN, (0.026, 0.026, 0.002), tol=0.5),
        _m("muenzstapel", "Münzstapel", B_ZUB, D0, "frei", KLEIN, (0.03, 0.03, 0.022), tol=0.25),
        _m("kauf_feld", "Kauf-Feld", B_ZUB, D0, "frei", KLEIN, (1.60, 1.60, 0.02), emit=(1.5,), tol=0.5),
        # --- Fahrrad und Verkehr -----------------------------------------------------------------------
        _m("fahrrad", "Altes Fahrrad (ohne Räder)", B_VERKEHR, D0, "frei", GROSS, (0.59, 1.85, 0.88), tol=0.03,
           hinweis="Maße des Rahmens allein (Kette bis Lenkergriff); er schwebt 0,17 m über dem Boden, Sattel "
                   "0,97 m, Griffe 1,05 m hoch. fahrrad_rad vorne, fahrrad_rad_2 hinten"),
        _m("fahrrad_rad", "Fahrrad-Rad", B_VERKEHR, D0, "rad", KLEIN, (0.05, 0.69, 0.69), tol=0.03),
        _m("taxi", "Taxi (ohne Räder)", B_VERKEHR, D0, "frei", GROSS, (2.00, 4.95, 1.35), emit=(1.5, 1.0), tol=0.03,
           hinweis="Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,24 m über dem Boden, mit "
                   "Rädern 1,59 m hoch. Räder: pkw_rad vorne links (+X), _2 vorne rechts, _3 hinten links, "
                   "_4 hinten rechts"),
        _m("kombi", "Kombi (ohne Räder)", B_VERKEHR, D0, "frei", GROSS, (2.00, 4.85, 1.25), emit=(1.5, 1.0),
           tol=0.03, hinweis="Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,24 m über dem "
                             "Boden, mit Rädern 1,49 m hoch. Räder wie beim Taxi"),
        _m("bus", "Stadtbus (ohne Räder)", B_VERKEHR, D0, "frei", GROSS, (2.88, 11.98, 2.90), emit=(1.5, 1.0),
           tol=0.03, hinweis="Maße der Karosserie allein, Breite über die Spiegel (Wagen 2,55 m). Sie schwebt "
                             "0,30 m über dem Boden, mit Rädern 3,20 m hoch. Türen rechts (−X). Räder: bus_rad "
                             "vorne links, _2 vorne rechts, hinten Zwillingsreifen _3/_5 links, _4/_6 rechts"),
        _m("pkw_rad", "Auto-Rad", B_VERKEHR, D0, "rad", KLEIN, (0.21, 0.63, 0.63), tol=0.03),
        _m("bus_rad", "Bus-Rad", B_VERKEHR, D0, "rad", KLEIN, (0.30, 0.98, 0.98), tol=0.03,
           hinweis="vorne einfach, hinten als Zwillingsreifen zweimal nebeneinander"),
    ]
    # --- Figuren (weitere) ------------------------------------------------------------------------------
    + _figur_teile("hund")
    + [
        # --- Welt 2: Garage mit 3D-Druckern ------------------------------------------------------------
        _m("garage", "Garage (Werkstatt)", B_W2, D2, "frei", GEB, (6.44, 6.64, 3.20), emit=(1.0,), tol=0.03,
           hinweis="innen 6,0 × 6,0 m, 2,80 m hoch, Toröffnung 4,80 × 2,45 m; das Rolltor dockt mit seiner "
                   "Oberkante im Spalt vor dem Rollkasten an"),
        _m("garage_rolltor", "Rolltor", B_W2, D2, "teil", DEKO, (5.00, 0.118, 2.50), tol=0.03,
           hinweis="Ursprung = Oberkante. Öffnen: in Z zum Ursprung hin stauchen (Maßstab 1 → 0,02), dann "
                   "steckt es im Rollkasten"),
        _m("werkbank", "Werkbank mit Lochwand", B_W2, D2, "frei", MOEBEL, (1.80, 0.887, 1.90), tol=0.03,
           hinweis="Arbeitsplatte 0,90 m hoch; der Schraubstock steht 14 cm vor der Platte"),
        _m("regal", "Schwerlastregal", B_W2, D2, "frei", MOEBEL, (1.20, 0.50, 2.00), tol=0.03),
        _m("neonroehre", "Neonröhre", B_W2, D2, "frei", DEKO, (1.50, 0.16, 0.12), emit=(2.0,), tol=0.03,
           hinweis="Ursprung unten Mitte: unter eine Decke in Höhe h bei z = h − 0,12 setzen"),
        _m("laptop", "Laptop", B_W2, D2, "frei", MOEBEL, (0.34, 0.289, 0.239), emit=(1.0,), tol=0.03,
           hinweis="Deckel 105° offen, auf dem Bildschirm ein Slicer mit Rakete"),
        _m("drucker_1", "3D-Drucker 1 (offen)", B_W2, D2, "frei", MOEBEL, (0.499, 0.485, 0.692), emit=(1.0,),
           tol=0.03, hinweis="Filamentrolle oben. Kopf gleitet auf der festen X-Brücke (±0,11 m), das Bett fährt "
                             "in Y (±0,08 m); ein gedrucktes Teil steht im Andockpunkt des Betts"),
        _m("drucker_1_kopf", "3D-Drucker 1: Druckkopf", B_W2, D2, "teil", KLEIN, N, hinweis="Ursprung = Düsenspitze"),
        _m("drucker_1_bett", "3D-Drucker 1: Druckbett", B_W2, D2, "teil", KLEIN, N,
           hinweis="Ursprung = Mitte der Druckfläche"),
        _m("drucker_2", "3D-Drucker 2 (geschlossen)", B_W2, D2, "frei", MOEBEL, (0.543, 0.622, 0.632), emit=(1.0,),
           tol=0.03, hinweis="Glastür offen, liegt flach an der linken Seite. Kopf ±0,16 m in X, das Bett fährt "
                             "beim Drucken bis 0,18 m nach unten"),
        _m("drucker_2_kopf", "3D-Drucker 2: Druckkopf", B_W2, D2, "teil", KLEIN, N, hinweis="Ursprung = Düsenspitze"),
        _m("drucker_2_bett", "3D-Drucker 2: Druckbett", B_W2, D2, "teil", KLEIN, N,
           hinweis="Ursprung = Mitte der Druckfläche"),
        _m("drucker_3", "3D-Drucker 3 (Industrie)", B_W2, D2, "frei", GROSS, (1.202, 0.93, 1.80), emit=(1.0,),
           tol=0.03, hinweis="offener Bauraum mit gelbem Rahmen. Kopf ±0,34 m in X, das Bett fährt bis 0,16 m "
                             "nach unten"),
        _m("drucker_3_kopf", "3D-Drucker 3: Druckkopf", B_W2, D2, "teil", KLEIN, N, hinweis="Ursprung = Düsenspitze"),
        _m("drucker_3_bett", "3D-Drucker 3: Druckbett", B_W2, D2, "teil", KLEIN, N,
           hinweis="Ursprung = Mitte der Druckfläche"),
        _m("druck_figur", "Gedruckt: Figur", B_W2, D2, "frei", KLEIN, (0.054, 0.056, 0.121), tol=0.03),
        _m("druck_handyhalter", "Gedruckt: Handyhalter", B_W2, D2, "frei", KLEIN, (0.08, 0.10, 0.115), tol=0.03),
        _m("druck_vase", "Gedruckt: Vase", B_W2, D2, "frei", KLEIN, (0.116, 0.116, 0.22), tol=0.03),
        _m("druck_rakete", "Gedruckt: Rakete", B_W2, D2, "frei", KLEIN, (0.084, 0.084, 0.25), tol=0.03),
        _m("druck_schachfigur", "Gedruckt: Schachfigur", B_W2, D2, "frei", KLEIN, (0.046, 0.048, 0.096), tol=0.03),
        _m("druck_helm", "Gedruckt: Helm", B_W2, D2, "frei", KLEIN, (0.232, 0.301, 0.298), tol=0.03),
        _m("paket", "Paket", B_W2, D2, "frei", KLEIN, (0.40, 0.30, 0.25), tol=0.03),
        _m("paketstapel", "Paketstapel", B_W2, D2, "frei", MOEBEL, (1.20, 0.80, 1.30), tol=0.03),
        # --- Welt 3: Laden und Foodtruck ---------------------------------------------------------------
        _m("laden_1", "Laden 1: leer", B_W3, D3, "stock", GEB, (8.0, 8.0, 3.0)),
        _m("laden_2", "Laden 2: eingerichtet", B_W3, D3, "stock", GEB, (8.0, 8.0, 3.0), emit=(1.2,)),
        _m("laden_3", "Laden 3: edel", B_W3, D3, "stock", GEB, (8.0, 8.0, 3.0), emit=(1.5,)),
        _m("theke", "Ladentheke", B_W3, D3, "frei", MOEBEL, (2.06, 0.79, 1.25), emit=(0.8,), tol=0.05,
           hinweis="Kundenseite −Y, Verkäufer steht dahinter (+Y); Arbeitsplatte 0,96 m hoch. Die Kassen-Schublade "
                   "dockt an (fährt nach +Y heraus)"),
        _m("tisch", "Bistrotisch", B_W3, D3, "frei", MOEBEL, (0.70, 0.70, 0.98), tol=0.05,
           hinweis="Platte 0,75 m hoch (mit Vase und Blume 0,98 m)"),
        _m("stuhl", "Bistrostuhl", B_W3, D3, "frei", MOEBEL, (0.42, 0.51, 0.89), tol=0.05,
           hinweis="Sitzhöhe 0,46 m, Vorderseite −Y"),
        _m("ampel", "Ampel", B_W3, D3, "frei", DEKO, (0.41, 0.43, 3.37), emit=(2.0,), tol=0.05,
           hinweis="Autoampel schaut nach −Y, Fußgängerampel nach +X. Rot, Gelb und Grün sind eigene Teile "
                   "(Farbe #d8352a, #e8a52a, #3fbf6a): das Spiel schaltet die Phasen über die Farbe"),
        _m("zebrastreifen", "Zebrastreifen-Stück", B_W3, D3, "raster", 400, (4.0, 4.0, 0.15), tol=0.05,
           hinweis="Fahrstreifen entlang Y, Asphalt-Oberkante z = 0, Rinne am Rand −X, Straßenmitte am Rand +X; "
                   "zweite Spur = dasselbe Stück um 180° gedreht"),
        _m("foodtruck", "Foodtruck (ohne Räder)", B_W3, D3, "frei", GROSS, (2.34, 6.13, 2.76), emit=(1.6, 1.0),
           tol=0.03, hinweis="Maße der Karosserie allein, Breite über Spiegel und Ablage. Sie schwebt 0,34 m über "
                             "dem Boden, mit Rädern 3,10 m hoch. Räder wie beim Taxi (pkw_rad vorne links … _4 hinten "
                             "rechts). Verkaufsluke rechts (−X), 2,40 × 1,05 m, innen Theke auf 1,25 m, Boden 0,55 m"),
        _m("foodtruck_klappe", "Foodtruck-Seitenklappe", B_W3, D3, "teil", KLEIN, N,
           hinweis="Ursprung in der Scharnierlinie (Oberkante), geschlossen gebaut. Öffnen: um +Y drehen, bei 90° "
                   "steht sie waagrecht als Vordach nach −X"),
        # --- Welt 4: Büro -------------------------------------------------------------------------------
        _m("glasfassade", "Glasfassaden-Stück", B_W4, D4, "stock", GEB, (8.0, 0.40, 3.0), emit=(1.0,),
           hinweis="fünf Felder zu 1,60 m, an den Rändern halbe Pfosten; Sonnenschutz-Lamelle steht 0,42 m vor, "
                   "zwei Felder leuchten nachts; stapelbar"),
        _m("empfangstresen", "Empfangstresen", B_W4, D4, "frei", MOEBEL, (2.66, 1.03, 1.25), emit=(1.2,), tol=0.05,
           hinweis="hohe Theke 1,10 m für Besucher (−Y), Arbeitsplatte 0,75 m auf der +Y-Seite; Prospekte "
                   "stehen bis 1,25 m"),
        _m("schreibtisch", "Schreibtisch", B_W4, D4, "frei", MOEBEL, (1.60, 0.80, 0.90), tol=0.05,
           hinweis="Platte 0,75 m hoch, Bedienseite −Y; der Monitor steht hinten auf der Platte"),
        _m("buerostuhl", "Bürostuhl", B_W4, D4, "frei", MOEBEL, (0.66, 0.66, 1.10), tol=0.1,
           hinweis="Sitzfläche 0,55 m hoch, Rückenlehne hinten (+Y)"),
        _m("monitor", "Monitor", B_W4, D4, "frei", MOEBEL, (0.62, 0.22, 0.46), emit=(1.0,), tol=0.12,
           hinweis="Bildschirm nach −Y: eine leuchtende Fläche mit UV 0–1 für den Inhalt"),
        _m("bueropflanze", "Büropflanze", B_W4, D4, "frei", 600, (0.64, 0.62, 1.59), tol=0.1),
        _m("kaffeekueche", "Kaffeeküche", B_W4, D4, "frei", MOEBEL, (2.40, 0.65, 2.20), emit=(0.8,), tol=0.1,
           hinweis="Arbeitsplatte 0,91 m hoch; steht mit der Rückseite (+Y) an der Wand"),
        _m("besprechungstisch", "Besprechungstisch", B_W4, D4, "frei", MOEBEL, (3.00, 1.20, 1.015), tol=0.05,
           hinweis="Platte 0,76 m hoch, Platz für sechs (Bürostühle daneben stellen); Flaschen bis 1,02 m"),
        _m("chefschreibtisch", "Chef-Schreibtisch", B_W4, D4, "frei", MOEBEL, (2.20, 1.00, 1.145), emit=(0.8,),
           tol=0.05, hinweis="Platte 0,78 m hoch; Schubladen zur Bedienseite −Y, Kassettenfront und Namensschild "
                             "zu den Besuchern (+Y); die Lampe leuchtet nach unten"),
        _m("aufzugtuer", "Aufzugtür (Rahmen)", B_W4, D4, "frei", MOEBEL, (2.20, 0.30, 2.70), emit=(1.0,), tol=0.1,
           hinweis="Türöffnung 1,10 × 2,10 m, dahinter eine flache Kabine; aufzugtuer_fluegel (links) und _2 "
                   "(rechts) docken an"),
        _m("aufzugtuer_fluegel", "Aufzugtür-Flügel", B_W4, D4, "teil", KLEIN, (0.55, 0.033, 2.10), tol=0.1,
           hinweis="Ursprung = Mitte der Unterkante, links und rechts gleich. Öffnen: linken Flügel 0,55 m nach "
                   "−X, rechten 0,55 m nach +X schieben (hinter die Verkleidung)"),
        # --- Welt 5: Casino -----------------------------------------------------------------------------
        _m("spielautomat", "Spielautomat", B_W5, D5, "frei", GROSS, (0.75, 0.70, 1.93), emit=(1.4,), tol=0.12,
           hinweis="Walzenfenster offen (ohne Glas); die drei Walzen docken von links nach rechts an "
                   "(spielautomat_walze, _2, _3). Hebel rechts (+X), Tasten auf dem schrägen Pult"),
        _m("spielautomat_walze", "Spielautomat-Walze", B_W5, D5, "teil", KLEIN, N,
           hinweis="Ursprung in der Walzenmitte, Achse entlang X; dreht um X. Zwölf Symbole zu je 30°, in "
                   "Ruhelage zeigt die rote 7 nach vorne (−Y)"),
        _m("roulette_tisch", "Roulette-Tisch", B_W5, D5, "frei", GROSS, (2.60, 1.40, 0.95), tol=0.1,
           hinweis="Filz auf 0,84 m; der Kessel dockt links in der Mulde an (Boden 0,89 m). Spieler stehen "
                   "auf der Seite −Y"),
        _m("roulette_kessel", "Roulette-Kessel", B_W5, D5, "teil", 500, N,
           hinweis="Ursprung unten in der Mitte; dreht um Z. 37 Fächer in europäischer Folge, in Ruhelage "
                   "liegt die grüne 0 bei −Y"),
        _m("blackjack_tisch", "Blackjack-Tisch", B_W5, D5, "frei", MOEBEL, (2.10, 1.20, 0.89), tol=0.1,
           hinweis="Filz auf 0,78 m; sieben Spielfelder an der runden Seite (−Y), Croupier an der geraden "
                   "Seite (+Y)"),
        _m("poker_tisch", "Poker-Tisch", B_W5, D5, "frei", MOEBEL, (2.60, 1.40, 0.80), tol=0.1,
           hinweis="Filz auf 0,74 m; sieben Plätze, Croupier in der Mitte der Seite +Y"),
        _m("videopoker", "Video-Poker-Automat", B_W5, D5, "frei", MOEBEL, (0.65, 0.65, 1.55), emit=(1.2,), tol=0.12),
        _m("plinko_wand", "Plinko-Wand", B_W5, D5, "frei", GROSS, (1.80, 0.50, 2.60), emit=(1.4,), tol=0.12,
           hinweis="Spielfläche vorne bei y = −0,02 (nach dem Zentrieren), Stifte bis 5,5 cm davor; neun "
                   "Fächer unten mit Wertschildern (schild, UV 0–1)"),
        _m("gluecksrad", "Glücksrad (Gestell)", B_W5, D5, "frei", GROSS, (2.40, 0.80, 3.00), emit=(1.4,), tol=0.12,
           hinweis="die Scheibe dockt in der Nabe (1,70 m) an; Zeiger oben"),
        _m("gluecksrad_scheibe", "Glücksrad-Scheibe", B_W5, D5, "teil", MOEBEL, N,
           hinweis="Ursprung in der Nabe; dreht um Y. 24 Felder zu je 15° mit Wertschildern (schild, UV 0–1), "
                   "in Ruhelage steht ein goldenes Jackpot-Feld oben unter dem Zeiger"),
        _m("wuerfeltisch", "Würfeltisch", B_W5, D5, "frei", MOEBEL, (3.20, 1.60, 0.95), tol=0.1,
           hinweis="Wanne mit Filzboden auf 0,78 m, Rand 0,95 m"),
        _m("keno_bildschirm", "Keno-Bildschirm", B_W5, D5, "frei", MOEBEL, (1.80, 0.40, 2.40), emit=(1.2,), tol=0.12,
           hinweis="80 Zahlenfelder (8 × 10), jedes eine eigene leuchtende Fläche mit UV 0–1"),
        _m("rubbellos_automat", "Rubbellos-Automat", B_W5, D5, "frei", MOEBEL, (0.65, 0.55, 1.75), emit=(1.2,),
           tol=0.12),
        _m("crash_monitor", "Crash-Monitor", B_W5, D5, "frei", MOEBEL, (1.80, 0.50, 2.30), emit=(1.2,), tol=0.12),
        _m("kisten_station", "Kisten-Station", B_W5, D5, "frei", MOEBEL, (1.20, 1.20, 1.12), emit=(1.4,), tol=0.15,
           hinweis="Schatzkiste auf dem Sockel, innen leuchtet der Schatz; der Deckel dockt hinten oben an, mit "
                   "Deckel 1,35 m hoch"),
        _m("kisten_deckel", "Kisten-Deckel", B_W5, D5, "teil", KLEIN, N,
           hinweis="Ursprung in der Scharnierachse hinten oben; dreht um X, die Vorderkante hebt sich (bis −110°)"),
        _m("chip_kasse", "Chip-Kasse", B_W5, D5, "frei", GROSS, (2.60, 1.40, 2.60), emit=(1.4,), tol=0.12,
           hinweis="Theke 1,10 m hoch, zwei Schalter im Gitter; innen zwei Kurstafeln (schild, UV 0–1)"),
        _m("bar", "Bar", B_W5, D5, "frei", GROSS, (3.40, 2.20, 2.50), emit=(1.2,), tol=0.12,
           hinweis="Theke 1,07 m hoch, Gäste auf der Seite −Y, Barkeeper zwischen Theke und Buffet"),
        _m("kronleuchter", "Kronleuchter", B_W5, D5, "hoch", MOEBEL, (1.30, 1.30, 1.20), emit=(1.6,), z0=2.8, tol=0.15,
           hinweis="hängt an einer Decke in 4,00 m Höhe"),
        _m("roter_teppich", "Roter Teppich mit Absperrung", B_W5, D5, "frei", MOEBEL, (1.80, 6.00, 1.00), tol=0.1,
           hinweis="Teppich 1,2 × 6 m entlang Y, links und rechts je vier Pfosten mit Kordeln"),
        _m("casino_schild", "Leuchtreklame CASINO", B_W5, D5, "frei", GROSS, (6.00, 0.50, 2.20), emit=(2.0,), tol=0.15,
           hinweis="zum Aufstellen auf Dach oder Vordach, Füße nach hinten (+Y)"),
        # --- Welt 6: Fabrik und Wolkenkratzer -------------------------------------------------------------
        _m("fabrikhalle", "Fabrikhallen-Stück", B_W6, D6, "frei", GEB, (11.60, 6.46, 5.90), emit=(1.0,), tol=0.03,
           hinweis="Sheddach, Oberlichter nach +Y; Stirnseiten offen: Stücke im Abstand 11,60 m in X aneinander"
                   "reihen. Toröffnung 3,60 × 3,60 m, Gehtür vorne, Notausgang hinten"),
        _m("fliessband_gerade", "Fließband gerade", B_W6, D6, "frei", MOEBEL, (0.95, 2.00, 0.95), tol=0.03,
           hinweis="Bandoberkante 0,865 m, Band 0,60 m breit; Ein- und Auslauf an den Kanten y = ±1,00 bei x = 0"),
        _m("fliessband_kurve", "Fließband Kurve", B_W6, D6, "frei", MOEBEL, (2.00, 2.00, 1.00), tol=0.03,
           hinweis="füllt ein 2 × 2-m-Feld: Einlauf an der Kante −Y bei x = 0, Auslauf an der Kante +X bei y = 0 "
                   "(Mittellinie Radius 1 m um die Ecke +X/−Y); Bedienpult in der Ecke −X/+Y"),
        _m("roboterarm", "Roboterarm: Sockel", B_W6, D6, "frei", 400, (0.90, 0.90, 0.45), tol=0.05,
           hinweis="Rahmen für die Kette Drehteil (dreht um Z) → Oberarm (Schulter, um X) → Unterarm (Ellbogen, "
                   "um X) → Greifer (Handgelenk, um X); alle Punkte in Ruhelage, zusammen 1,73 m hoch"),
        _m("roboterarm_drehteil", "Roboterarm: Drehteil", B_W6, D6, "teil", 400, N,
           hinweis="Ursprung Mitte Drehteller (0,45 m über dem Boden); dreht um Z und trägt die übrigen Teile"),
        _m("roboterarm_oberarm", "Roboterarm: Oberarm", B_W6, D6, "teil", 400, N,
           hinweis="Ursprung im Schultergelenk; dreht um X; in Ruhe senkrecht, Ellbogen 0,75 m darüber"),
        _m("roboterarm_unterarm", "Roboterarm: Unterarm", B_W6, D6, "teil", 400, N,
           hinweis="Ursprung im Ellbogen; dreht um X; in Ruhe waagrecht nach vorne (−Y), Handgelenk 0,72 m davor"),
        _m("roboterarm_greifer", "Roboterarm: Greifer", B_W6, D6, "teil", 300, N,
           hinweis="Ursprung im Handgelenk; dreht um X; zeigt in Ruhe nach unten, Fingerspitzen 0,36 m tiefer"),
        _m("gabelstapler", "Gabelstapler", B_W6, D6, "frei", GROSS, (1.07, 2.44, 2.24), emit=(1.2,), tol=0.03,
           hinweis="Maße ohne Gabel (mit Gabel 3,46 m lang); steht auf eigenen Rädern, Gabel vorne (−Y)"),
        _m("gabelstapler_gabel", "Gabelstapler-Gabel", B_W6, D6, "teil", KLEIN, N,
           hinweis="Ursprung Mitte Gabelrücken an der Unterkante (Gabeln liegen auf dem Boden); gleitet am Mast in "
                   "Z, 0 … 1,90 m"),
        _m("palette", "Europalette", B_W6, D6, "frei", DEKO, (1.20, 0.80, 0.144), tol=0.03),
        _m("lkw", "Lkw (ohne Räder)", B_W6, D6, "frei", GROSS, (2.96, 10.12, 3.50), emit=(1.5, 1.0), tol=0.03,
           hinweis="Maße der Karosserie allein, Breite über die Spiegel (Koffer 2,55 m). Sie schwebt 0,30 m über "
                   "dem Boden, mit Rädern 3,80 m hoch. Räder: lkw_rad vorne links (+X), _2 vorne rechts, hinten "
                   "Zwillingsreifen _3/_5 links, _4/_6 rechts. Kofferseiten sind Schild-Flächen (UV 0–1)"),
        _m("lkw_rad", "Lkw-Rad", B_W6, D6, "rad", KLEIN, (0.32, 1.02, 1.02), tol=0.03,
           hinweis="vorne einfach, hinten als Zwillingsreifen zweimal nebeneinander"),
        _m("laderampe", "Laderampe", B_W6, D6, "frei", GEB, (6.00, 3.77, 1.26), emit=(1.0,), tol=0.03,
           hinweis="Rampe 1,25 m hoch (Ladeboden); Lkw setzen von −Y an die Puffer zurück; Treppe rechts (+X)"),
        _m("hochhaus_eingang", "Hochhaus: Eingang", B_W6, D6, "stock", GEB, (11.6, 11.6, 3.0), emit=(1.2,),
           hinweis="Erdgeschoss; Eingangsnische 5,80 m breit und 2 m tief in der Mitte der Vorderseite"),
        _m("hochhaus_etage", "Hochhaus: Etage", B_W6, D6, "stock", GEB, (11.6, 11.6, 3.0), emit=(1.0,),
           hinweis="beliebig oft stapeln (je 3 m)"),
        _m("hochhaus_dach", "Hochhaus: Dach mit Landeplatz", B_W6, D6, "stock", GEB, (11.6, 11.6, 4.0),
           emit=(1.5,), h_genau=False, tol=0.25,
           hinweis="Landeplatz 7,60 × 7,60 m auf 1,65 m Höhe; leeres Namensschild 8,40 × 1,20 m (schild, UV 0–1) an "
                   "der Vorderkante, 1,75 … 2,95 m hoch"),
        # --- Wohnen ---------------------------------------------------------------------------------------
        _m("wohnung_raum", "Wohnung: Raum", B_WOHNEN, DW, "frei", GEB, (5.24, 4.12, 2.82), emit=(1.2,), tol=0.08,
           hinweis="vorne offen; innen 5,00 × 4,00 m, 2,70 m hoch, Boden auf z = 0"),
        _m("wohnung_fassade", "Wohnung: Fassade", B_WOHNEN, DW, "stock", GEB, (8.0, 8.0, 3.0), emit=(1.0,),
           hinweis="Geschoss zum Stapeln; Balkon steht 1,15 m vor"),
        _m("loft_raum", "Loft: Raum", B_WOHNEN, DW, "frei", GEB, (8.24, 6.12, 4.12), emit=(1.5,), tol=0.08,
           hinweis="vorne offen; innen 8,00 × 6,00 m, 4,00 m hoch, Boden auf z = 0"),
        _m("loft_fassade", "Loft: Fassade", B_WOHNEN, DW, "stock", GEB, (8.0, 8.0, 4.0), emit=(1.0,),
           hinweis="Geschoss 4 m zum Stapeln"),
        _m("villa_raum", "Villa: Raum", B_WOHNEN, DW, "frei", GEB, (8.24, 6.12, 3.12), emit=(1.5,), tol=0.08,
           hinweis="vorne offen; innen 8,00 × 6,00 m, 3,00 m hoch, Boden auf z = 0"),
        _m("villa_fassade", "Villa: Fassade", B_WOHNEN, DW, "stock", GEB, (11.6, 8.0, 5.8), emit=(1.0,), h_genau=False,
           tol=0.05, hinweis="ganzes Haus: Erdgeschoss, Obergeschoss (links 0,8 m auskragend) und Flachdach"),
        _m("sofa", "Sofa", B_WOHNEN, DW, "frei", MOEBEL, (2.20, 0.95, 0.85), tol=0.1),
        _m("bett", "Bett", B_WOHNEN, DW, "frei", MOEBEL, (1.80, 2.10, 1.00), tol=0.1),
        _m("fernseher", "Flachbildfernseher", B_WOHNEN, DW, "frei", MOEBEL, (1.45, 0.30, 0.90), emit=(1.0,), tol=0.12),
        _m("kueche", "Küchenzeile", B_WOHNEN, DW, "frei", MOEBEL, (3.00, 0.65, 2.20), emit=(1.0,), tol=0.1,
           hinweis="Rückseite (+Y) an die Wand; Arbeitsplatte 0,90 m hoch"),
        _m("pool", "Pool-Stück", B_WOHNEN, DW, "raster", GEB, (4.0, 4.0, 2.22), tol=0.05,
           hinweis="Rand auf z = 0,03, Wasser bei −0,12, Beckenboden bei −1,40; die Leiter reicht bis 0,82 hoch"),
        _m("gartenzaun", "Gartenzaun", B_WOHNEN, DW, "frei", DEKO, (4.00, 0.10, 1.00), tol=0.1,
           hinweis="alle 4 m aneinanderreihen; Pfosten links und in der Mitte"),
        _m("villa_garage", "Villa-Garage", B_WOHNEN, DW, "frei", GEB, (6.40, 6.50, 3.00), emit=(1.0,), tol=0.1,
           hinweis="innen 6,00 × 6,10 m, 2,65 m hoch, Toröffnung 5,10 × 2,30 m; das Tor dockt mit seiner Oberkante "
                   "hinter dem Sturz an"),
        _m("villa_garagentor", "Villa-Garagentor", B_WOHNEN, DW, "teil", DEKO, N,
           hinweis="Ursprung = Oberkante, Mitte. Öffnen: um X um +90° drehen (unten schwenkt nach innen, +Y), dann "
                   "liegt es waagrecht unter der Decke"),
        _m("vitrine", "Vitrine", B_WOHNEN, DW, "frei", MOEBEL, (1.20, 0.50, 1.90), emit=(1.2,), tol=0.1,
           hinweis="drei Fächer für die Sammelobjekte: Böden (Oberkante) bei z = 0,30 / 0,81 / 1,32 m, lichte Höhe "
                   "je 0,48 m, innen 1,12 × 0,40 m; Glastüren fest"),
        _m("sammel_waffeleisen", "Sammelobjekt: goldenes Waffeleisen", B_WOHNEN, DW, "frei", KLEIN,
           (0.20, 0.28, 0.09), tol=0.3),
        _m("sammel_pokal", "Sammelobjekt: Pokal", B_WOHNEN, DW, "frei", KLEIN, (0.18, 0.12, 0.32), tol=0.3),
        _m("sammel_statue", "Sammelobjekt: Statue", B_WOHNEN, DW, "frei", KLEIN, (0.12, 0.12, 0.30), tol=0.3),
        _m("sammel_modellauto", "Sammelobjekt: Modellauto", B_WOHNEN, DW, "frei", KLEIN, (0.09, 0.22, 0.07), tol=0.3),
        _m("sammel_drucker", "Sammelobjekt: goldener 3D-Drucker", B_WOHNEN, DW, "frei", KLEIN, (0.20, 0.20, 0.22),
           tol=0.3),
        # --- Fahrzeuge -------------------------------------------------------------------------------------
        _m("e_roller", "E-Roller (ohne Räder)", B_FAHRZ, DV, "frei", GROSS, (0.49, 1.09, 1.11), emit=(1.5, 1.0),
           tol=0.04, hinweis="Maße ohne Räder (Lenker bis Rücklicht); Trittbrett 0,14 m hoch, Lenker 1,16 m. "
                             "roller_rad vorne, roller_rad_2 hinten; Lenker fest"),
        _m("roller_rad", "Roller-Rad", B_FAHRZ, DV, "rad", KLEIN, (0.05, 0.216, 0.216), tol=0.03),
        _m("kleinwagen", "Kleinwagen (ohne Räder)", B_FAHRZ, DV, "frei", GROSS, (1.72, 3.93, 1.39), emit=(1.5, 1.0),
           tol=0.03, hinweis="Maße der Karosserie allein, Breite über die Spiegel, Höhe mit Antenne. Sie schwebt "
                             "0,24 m über dem Boden, mit Rädern 1,46 m hoch (Dach). Räder: pkw_rad vorne links (+X), "
                             "_2 vorne rechts, _3 hinten links, _4 hinten rechts"),
        _m("lieferwagen", "Lieferwagen (ohne Räder)", B_FAHRZ, DV, "frei", GROSS, (2.12, 5.39, 2.20), emit=(1.5, 1.0),
           tol=0.03, hinweis="Maße des Aufbaus allein, Breite über die Spiegel (Wagen 1,90 m). Er schwebt 0,26 m über "
                             "dem Boden, mit Rädern 2,46 m hoch. Schiebetür rechts (−X). Räder wie beim Kleinwagen "
                             "(pkw_rad … pkw_rad_4)"),
        _m("sportwagen", "Sportwagen (ohne Räder)", B_FAHRZ, DV, "frei", GROSS, (2.00, 4.61, 1.04), emit=(1.5, 1.0),
           tol=0.03, hinweis="Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,15 m über dem Boden, "
                             "mit Rädern 1,19 m hoch. Räder: sportwagen_rad vorne links (+X), _2 vorne rechts, "
                             "_3 hinten links, _4 hinten rechts"),
        _m("sportwagen_rad", "Sportwagen-Rad", B_FAHRZ, DV, "rad", KLEIN, (0.26, 0.667, 0.667), tol=0.03),
        _m("limousine", "Limousine (ohne Räder)", B_FAHRZ, DV, "frei", GROSS, (2.06, 5.43, 1.29), emit=(1.5, 1.0),
           tol=0.03, hinweis="Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,24 m über dem Boden, "
                             "mit Rädern 1,48 m hoch (Dach). Räder wie beim Kleinwagen (pkw_rad … pkw_rad_4)"),
        # --- Stadt-Baukasten (4-m-Raster) ------------------------------------------------------------------
        _m("strasse_gerade", "Straße gerade", B_STADT, DS, "raster", 600, (4.0, 4.0, 0.15), tol=0.6,
           hinweis="ein Fahrstreifen entlang Y, Asphalt bei z = 0, Rinne am Rand −X, halbe Mittellinie am Rand +X; "
                   "zweispurig: zweites Stück um 180° gedreht daneben"),
        _m("strasse_kurve", "Straße Kurve", B_STADT, DS, "raster", 600, (4.0, 4.0, 0.30), tol=0.2,
           hinweis="Außenecke einer zweispurigen Kurve (Feld 2 × 2): Bordstein im Viertelkreis um die Ecke +X+Y, "
                   "außen Gehweg bis 0,15; innen strasse_kreuzung um 180° gedreht, daneben zwei strasse_gerade"),
        _m("strasse_kreuzung", "Straße Kreuzung", B_STADT, DS, "raster", 600, (4.0, 4.0, 0.15), tol=0.6,
           hinweis="Asphaltfeld mit halber Mittellinie an +X und +Y; Kreuzung = 2 × 2 Stücke, Kanten +X/+Y zur "
                   "Mitte; auch Innenecke der Kurve"),
        _m("gehweg", "Gehweg", B_STADT, DS, "raster", 600, (4.0, 4.0, 0.15), tol=0.6,
           hinweis="Oberkante 0,15; Bordstein am Rand +X (zur Rinne der Straße)"),
        _m("rasen", "Rasen", B_STADT, DS, "raster", 600, (4.0, 4.0, 0.15), tol=0.6, hinweis="Oberkante 0,15 wie der Gehweg"),
        _m("baum_linde", "Baum: Linde", B_STADT, DS, "frei", DEKO, (3.80, 3.80, 5.80), tol=0.12),
        _m("baum_tanne", "Baum: Tanne", B_STADT, DS, "frei", DEKO, (2.80, 2.80, 5.80), tol=0.12),
        _m("baum_birke", "Baum: Birke", B_STADT, DS, "frei", DEKO, (2.60, 2.60, 5.80), tol=0.12),
        _m("hecke", "Hecke", B_STADT, DS, "frei", DEKO, (4.00, 0.80, 1.30), tol=0.1),
        _m("blumenbeet", "Blumenbeet", B_STADT, DS, "frei", DEKO, (3.60, 3.60, 0.50), tol=0.2),
        _m("statue", "Statue", B_STADT, DS, "frei", MOEBEL, (1.60, 1.60, 4.20), tol=0.15),
        _m("kleines_haus", "Kleines Haus", B_STADT, DS, "frei", GEB, (8.00, 8.00, 5.80), emit=(1.0,), tol=0.1),
        _m("kleiner_laden", "Kleiner Laden", B_STADT, DS, "frei", GEB, (8.00, 8.00, 4.50), emit=(1.2,), tol=0.12),
        # --- Wetter und Jahreszeit ----------------------------------------------------------------------------
        _m("pfuetze", "Pfütze", B_WETTER, DS, "frei", KLEIN, (1.60, 1.10, 0.004), tol=0.5,
           hinweis="liegt flach auf dem Boden (Rand bei z = 0, Wasser 3 mm darüber)"),
        _m("regenschirm", "Regenschirm", B_WETTER, DS, "frei", KLEIN, (1.00, 1.00, 0.95), tol=0.12,
           hinweis="aufgespannt, Griff unten (Haken bei z 0 … 0,13); zum Halten die Hand bei z ≈ 0,15 an den Stock"),
        _m("lichterkette", "Lichterkette", B_WETTER, DS, "frei", DEKO, (4.00, 0.06, 0.50), emit=(1.8,), tol=0.25,
           hinweis="zwei Bögen, Aufhängepunkte oben bei x = −2, 0, +2; Ursprung am tiefsten Punkt (das Spiel hängt "
                   "sie in die gewünschte Höhe)"),
        _m("weihnachtsbaum", "Weihnachtsbaum", B_WETTER, DS, "frei", GROSS, (3.20, 3.20, 5.80), emit=(1.8,), tol=0.1),
        _m("schnee_waffelstand_1", "Schneehaube Waffelstand 1", B_WETTER, DS, "teil", DEKO, N,
           hinweis="Schnee auf dem Sonnenschirm; dockt an waffelstand_1 an, im Winter einblenden"),
        _m("schnee_waffelstand_2", "Schneehaube Waffelstand 2", B_WETTER, DS, "teil", DEKO, N,
           hinweis="Schnee auf Satteldach und Schild, Eiszapfen; dockt an waffelstand_2 an"),
        _m("schnee_waffelstand_3", "Schneehaube Waffelstand 3", B_WETTER, DS, "teil", DEKO, N,
           hinweis="Schnee auf Dach, Leuchtschrift und Vordach, Eiszapfen; dockt an waffelstand_3 an"),
        _m("schnee_marktstand", "Schneehaube Marktstand", B_WETTER, DS, "teil", DEKO, N,
           hinweis="passt auf alle drei Deko-Stände (gleiches Gestell); dockt an marktstand_obst, _blumen, _fisch an"),
        _m("schnee_kiosk", "Schneehaube Kiosk", B_WETTER, DS, "teil", DEKO, N,
           hinweis="Schnee auf Dach und Schild, Eiszapfen; dockt an kiosk an"),
        _m("schnee_bushaltestelle", "Schneehaube Bushaltestelle", B_WETTER, DS, "teil", DEKO, N,
           hinweis="Schnee auf dem Dach und dem H-Schild, Eiszapfen; dockt an bushaltestelle an"),
        _m("schnee_altbau", "Schneehaube Altbau-Dach", B_WETTER, DS, "teil", DEKO, N,
           hinweis="Schnee auf beiden Dachflächen, First, Gauben und Schornstein, Eiszapfen an der Rinne; dockt an "
                   "altbau_dach an"),
        _m("schnee_plattenbau", "Schneehaube Plattenbau-Dach", B_WETTER, DS, "teil", DEKO, N,
           hinweis="Schnee auf Dachfläche (an der Attika angeweht), Attika, Aufbau und Luke; dockt an "
                   "plattenbau_dach an"),
    ]
)

# --- Zubereitung (Prompt 2, Punkt 3) ---------------------------------------------------------------
# werkzeug: Ursprung im Griffpunkt, liegend/stehend wie auf dem Tisch, Arbeitsende nach −Y
BZ, ZK, ZG = B_ZUBEREITUNG, 400, 1500
_LISTE += [
    # Waffelstand
    _m("schneebesen", "Schneebesen", BZ, DZ, "werkzeug", ZK, (0.064, 0.30, 0.064), tol=0.1,
       hinweis="liegt längs Y, Drähte nach −Y; Griffpunkt Mitte Griff"),
    _m("kelle", "Schöpfkelle", BZ, DZ, "werkzeug", ZK, (0.08, 0.32, 0.09), tol=0.12,
       hinweis="Kopf Ø 8 cm vorne (−Y) auf dem Tisch, Stiel steigt nach hinten an; Griffpunkt im Stiel"),
    _m("puderzucker_streuer", "Puderzucker-Streuer", BZ, DZ, "werkzeug", ZK, (0.065, 0.065, 0.12), tol=0.1,
       hinweis="steht; Griffpunkt Mitte Dose"),
    _m("schoko_flasche", "Schokosoße (Quetschflasche)", BZ, DZ, "werkzeug", ZK, (0.06, 0.06, 0.20), tol=0.1,
       hinweis="steht, Tülle oben; Griffpunkt Mitte Flasche"),
    _m("sahne_dose", "Sprühsahne", BZ, DZ, "werkzeug", ZK, (0.065, 0.065, 0.22), tol=0.1,
       hinweis="steht, Sterntülle oben; Griffpunkt Mitte Dose"),
    _m("teigschuessel", "Teigschüssel (Edelstahl)", BZ, DZ, "frei", ZK, (0.28, 0.28, 0.13), tol=0.05,
       hinweis="Innenboden bei z 0,002; teig_1/2/3 haben denselben Ursprung"),
    _m("teig_1", "Teig, Stufe 1: Zutaten", BZ, DZ, "hoch", ZK, N, z0=0.003,
       hinweis="Milch, Mehlhaufen, zwei Eigelb; Ursprung wie teigschuessel"),
    _m("teig_2", "Teig, Stufe 2: halb verrührt", BZ, DZ, "hoch", ZK, N, z0=0.003,
       hinweis="klumpig mit Mehlschlieren; Ursprung wie teigschuessel"),
    _m("teig_3", "Teig, Stufe 3: glatt", BZ, DZ, "hoch", ZK, N, z0=0.003,
       hinweis="glatt mit Rührspur; Ursprung wie teigschuessel"),
    _m("mehltuete", "Mehltüte 1 kg", BZ, DZ, "frei", ZK, (0.11, 0.07, 0.17), tol=0.08),
    _m("ei", "Ei", BZ, DZ, "frei", ZK, (0.044, 0.058, 0.044), tol=0.1, hinweis="liegt längs Y"),
    _m("eierkarton", "Eierkarton, offen, 6 Eier", BZ, DZ, "frei", ZK, (0.155, 0.21, 0.072), tol=0.08,
       hinweis="Deckel liegt aufgeklappt hinten (+Y)"),
    _m("milchtuete", "Milchtüte 1 l", BZ, DZ, "frei", ZK, (0.07, 0.07, 0.245), tol=0.08),
    _m("zuckertuete", "Zuckertüte 1 kg", BZ, DZ, "frei", ZK, (0.095, 0.06, 0.165), tol=0.08),
    _m("waffel_teig", "Waffelteig (roh, Waffelform)", BZ, DZ, "frei", ZK, (0.11, 0.17, 0.012), tol=0.25,
       hinweis="gleiche Grundfläche wie waffel"),
    _m("waffel_verbrannt", "Waffel, verbrannt", BZ, DZ, "frei", ZK, (0.11, 0.17, 0.025), tol=0.15,
       hinweis="gleiche Form wie waffel"),
    _m("erdbeerschale", "Erdbeerschale 500 g", BZ, DZ, "frei", ZK, (0.16, 0.11, 0.085), tol=0.12),
    _m("erdbeere", "Erdbeere", BZ, DZ, "frei", ZK, (0.026, 0.036, 0.026), tol=0.2, hinweis="liegt, Spitze nach −Y"),
    _m("pappschale", "Pappschale für Waffeln", BZ, DZ, "frei", ZK, (0.13, 0.19, 0.03), tol=0.08),
    _m("limo_flasche", "Limonade 0,33 l", BZ, DZ, "frei", ZK, (0.062, 0.062, 0.215), tol=0.06,
       hinweis="Etikett als schild mit UV 0–1 einmal rundherum (u ab hinten, gegen den Uhrzeigersinn von oben)"),
    _m("treteimer", "Treteimer", BZ, DZ, "frei", ZK, (0.26, 0.32, 0.40), tol=0.08,
       hinweis="Pedal vorne (−Y), Deckel-Scharnier hinten"),
    # 3D-Druck
    _m("spachtel", "Spachtel", BZ, DZ, "werkzeug", ZK, (0.05, 0.20, 0.022), tol=0.15,
       hinweis="liegt, Klinge nach −Y; Griffpunkt Mitte Griff"),
    _m("klebeband_roller", "Klebeband-Abroller", BZ, DZ, "werkzeug", ZK, (0.10, 0.15, 0.06), tol=0.12,
       hinweis="liegt auf der Seite, Rolle vorne, Griff nach +Y; Griffpunkt im Griff"),
    _m("stuetzen", "Stützstrukturen (abgelöst)", BZ, DZ, "frei", ZK, (0.06, 0.06, 0.04), tol=0.05),
    _m("karton_offen", "Versandkarton, offen", BZ, DZ, "frei", ZK, N,
       hinweis="Kasten 30 × 20 × 15 cm, Klappen nach außen offen"),
    _m("karton_zu", "Versandkarton, zugeklebt", BZ, DZ, "frei", ZK, (0.30, 0.20, 0.15), tol=0.03),
    _m("versandetikett", "Versandetikett 10 × 15 cm", BZ, DZ, "frei", ZK, (0.10, 0.15, 0.001), tol=0.03,
       hinweis="Oberseite schild mit UV 0–1 (u nach +X, v nach +Y; oben im Bild = hinten); passt auf karton_zu "
               "(z 0,15)"),
    _m("filamentrolle", "Filamentrolle", BZ, DZ, "frei", ZK, (0.065, 0.20, 0.20), tol=0.05,
       hinweis="steht auf dem Rand, Achse längs X"),
    _m("packtisch", "Packtisch mit Waage und Kartons", BZ, DZ, "frei", ZG, (1.50, 0.75, 0.95), tol=0.05,
       emit=(0.8,), hinweis="Arbeitsfläche bei z 0,90; Waage links, Kartons auf dem Boden darunter"),
    # Café
    _m("siebtraeger", "Siebträger", BZ, DZ, "werkzeug", ZK, (0.092, 0.25, 0.052), tol=0.12,
       hinweis="liegt, Sieb nach −Y; Griffpunkt Mitte Griff"),
    _m("milchkaennchen", "Milchkännchen", BZ, DZ, "werkzeug", ZK, (0.08, 0.125, 0.12), tol=0.12,
       hinweis="steht, Ausguss nach −Y, Henkel +Y; Griffpunkt im Henkel"),
    _m("espressomaschine", "Espressomaschine (2 Gruppen, Hebel)", BZ, DZ, "frei", ZG, (0.60, 0.55, 0.45), tol=0.06,
       emit=(1.0,), hinweis="Bedienseite −Y; zwei Hebel docken an (espressomaschine_hebel, _hebel_2); "
                            "Dampflanze rechts (+X)"),
    _m("espressomaschine_hebel", "Hebel der Espressomaschine", BZ, DZ, "teil", ZK, N,
       hinweis="Ursprung in der Drehachse (längs X); Ruhelage oben (25° nach vorn geneigt). Zum Ziehen positiv um "
               "+X drehen (kippt nach vorn-unten), bis etwa 110°"),
    _m("kaffeemuehle", "Kaffeemühle", BZ, DZ, "frei", 800, (0.20, 0.28, 0.56), tol=0.08, emit=(0.8,)),
    _m("kuchenvitrine", "Kuchenvitrine mit 3 Kuchen", BZ, DZ, "frei", ZG, (0.80, 0.50, 0.50), tol=0.05,
       emit=(1.2,)),
    _m("tasse", "Tasse mit Untertasse", BZ, DZ, "frei", ZK, (0.14, 0.14, 0.075), tol=0.08, hinweis="Henkel rechts (+X)"),
    _m("tasse_kaffee", "Cappuccino mit Latte-Art-Herz", BZ, DZ, "frei", ZK, (0.14, 0.14, 0.075), tol=0.08,
       hinweis="wie tasse, Herz zeigt mit der Spitze nach −Y"),
    _m("kuchenstueck", "Kuchenstück auf Teller", BZ, DZ, "frei", ZK, (0.16, 0.16, 0.09), tol=0.12),
    _m("tablett", "Tablett", BZ, DZ, "frei", ZK, (0.45, 0.33, 0.02), tol=0.08),
]

# Arm-Varianten (Punkt 6): gleiches Schultergelenk und gleiche Ruhehaltung wie <figur>_arm_l/_r, aber ohne
# eigenen Andockpunkt – das Spiel tauscht nur das Modell am Punkt <figur>_<wie> aus.
# teil: (wie, Name, höchstens Dreiecke, faust, fein)
ARM_VARIANTEN = {
    "faust_l": ("arm_l", "linker Faustarm", 300, True, False),
    "faust_r": ("arm_r", "rechter Faustarm", 300, True, False),
}
ICH_FIGUR = "spieler1"
ICH_VARIANTEN = {
    "ich_l": ("arm_l", "linker Ich-Arm", 1200, False, True),
    "ich_r": ("arm_r", "rechter Ich-Arm", 1200, False, True),
    "ich_faust_l": ("arm_l", "linker Ich-Arm, Faust", 1200, True, True),
    "ich_faust_r": ("arm_r", "rechter Ich-Arm, Faust", 1200, True, True),
}


def _arm_varianten(fig):
    name, block, datei = FIGUREN[fig][:3]
    tabelle = dict(ARM_VARIANTEN)
    if fig == ICH_FIGUR:
        tabelle.update(ICH_VARIANTEN)
    out = []
    for teil, (wie, tname, mx, faust, fein) in tabelle.items():
        if fein:
            h = ("Ich-Perspektive: einzelne Finger mit drei Gliedern, Bündchen am Ärmel; " +
                 ("Faust um einen 3-cm-Griff entlang Y, " if faust else "offene Hand, ") +
                 "gestreckt in Ruhehaltung, dockt am Punkt %s_%s an" % (fig, wie))
        else:
            h = ("Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in "
                 "Ruhehaltung, ohne Requisiten; dockt am Punkt %s_%s an" % (fig, wie))
        out.append(_m("%s_%s" % (fig, teil), "%s – %s" % (name.split(":")[0], tname), block, datei, "gelenk", mx,
                      None, figur=fig, hinweis=h, wie=wie))
    return out


# Menschen (eigene Dateien, Bau in modelle_menschen.py)
for _f in MENSCHEN:
    _LISTE += _figur_teile(_f)
    _LISTE += _arm_varianten(_f)

SPEZ = dict(_LISTE)
REIHENFOLGE = [mid for mid, _ in _LISTE]

# Figurteile mit leuchtendem Teil (Handybildschirm usw.)
FIGUR_EMIT = {"kunde_eilig_arm_l": (0.8,)}
for _mid, _e in FIGUR_EMIT.items():
    SPEZ[_mid]["emit"] = tuple(_e)

# Hinweise zu einzelnen Figurteilen (README)
FIGUR_HINWEIS = {
    "hund_kopf": "mit Halsband; dessen Öse (für die Leine des Rentners) liegt bei (0, −0,18, 0,51) m im Raum des "
                 "Hundes",
}
for _mid, _h in FIGUR_HINWEIS.items():
    SPEZ[_mid]["hinweis"] = _h


def ids_im_block(*bloecke):
    return [mid for mid in REIHENFOLGE if SPEZ[mid]["block"] in bloecke]


def ids_in_datei(datei):
    return [mid for mid in REIHENFOLGE if SPEZ[mid]["datei"] == datei]


def figur_teile(fig):
    return ["%s_%s" % (fig, t) for t in FIGUREN[fig][5]]


assert len(SPEZ) == len(_LISTE), "doppelte id"
for _mid, _s in _LISTE:
    assert ID_MUSTER.match(_mid), "id %r: nur a–z, 0–9, _ und höchstens 24 Zeichen" % _mid
    assert _s["block"] in BLOECKE and _s["datei"] in DATEIEN, _mid
for _d in DATEIEN:
    assert len(ids_in_datei(_d)) <= MAX_MODELLE_PRO_DATEI, "%s: zu viele Modelle" % _d
