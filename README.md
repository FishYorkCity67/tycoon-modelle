# Byte Tycoon – Modelle

3D-Modelle für ein Tycoon-Browserspiel mit eigener kleiner WebGL-Engine: vom Zimmer mit Matratze über den
Waffelstand auf dem Marktplatz bis zu Garage, Laden, Büro, Casino, Fabrik und Wolkenkratzer, dazu Figuren,
Fahrzeuge, ein Stadt-Baukasten und Wetter-Kleinkram.

Stil: realistisches Low-Poly. Echte Proportionen, flache Flächen, gedeckte natürliche Farben, aber viele
Details (Schilder, Kabel, Blumentöpfe, Mülleimer, Risse, Graffiti, Pappkartons, Preistafeln). Details entstehen
aus wenigen Dreiecken: Fasen, eigene Teile, Farben. Die Farbe kommt immer aus `farbe`; für zehn Materialien
gibt es zusätzlich kachelbare Strukturtexturen (Maserung, Fugen, Körnung), die das Spiel darüberlegen kann.

Gebaut mit Blender 5.2 + Claude Code. Jedes Modell entsteht per Skript aus einfachen Formen (bmesh/bpy),
ohne Bilddateien und ohne fremde Modelle. Die Texturen stammen von ambientCG (CC0).

## Dateien

<!-- DATEIEN -->
| Datei | Inhalt | Modelle | Dreiecke | Größe |
|---|---|---:|---:|---:|
| `models.json` | Figuren: Taube; Welt 1: Startzimmer; Welt 1: Straße; Welt 1: Marktplatz; Welt 1: Waffelstände; Welt 1: Zubehör; Fahrrad und Verkehr | 60 | 30.318 | 2,15 MB |
| `models_figuren.json` | Figuren: Hund | 6 | 687 | 0,04 MB |
| `models_welt2.json` | Welt 2: Garage mit 3D-Druckern | 23 | 7.514 | 0,53 MB |
| `models_welt3.json` | Welt 3: Laden und Foodtruck | 10 | 8.200 | 0,62 MB |
| `models_welt4.json` | Welt 4: Büro | 11 | 6.469 | 0,45 MB |
| `models_welt5.json` | Welt 5: Casino | 21 | 14.237 | 1,00 MB |
| `models_welt6.json` | Welt 6: Fabrik und Wolkenkratzer | 17 | 11.351 | 0,83 MB |
| `models_wohnen.json` | Wohnen | 20 | 11.593 | 0,82 MB |
| `models_fahrzeuge.json` | Fahrzeuge | 7 | 5.296 | 0,42 MB |
| `models_stadt.json` | Stadt-Baukasten; Wetter und Jahreszeit | 25 | 8.781 | 0,70 MB |
| `models_menschen.json` | Menschen: Spieler, Kunden, Personal | 100 | 39.831 | 1,75 MB |
| `models_menschen_2.json` | Menschen: Personal und Passanten | 96 | 36.855 | 1,63 MB |
| `models_zubereitung.json` | Zubereitung: Waffelstand, 3D-Druck, Café | 39 | 10.474 | 0,50 MB |
<!-- /DATEIEN -->

Außerdem:

| Datei | Inhalt |
|---|---|
| `andockpunkte.json` | wo bewegliche und wechselbare Teile an ihrem Rahmen sitzen (Türen, Deckel, Räder, Tiergelenke) |
| `andockpunkte_menschen.json` | Gelenke und Punkte der Menschen (14 pro Figur, siehe unten) |
| `animationen.json` | 19 Animationen für alle Menschen, nur Gelenkdrehungen (siehe „Animationen“) |
| `texturen/` | 30 Texturen (je Farbe, Normal, Rauheit für zehn Materialien) und `texturen.json` (siehe „Texturen“) |
| `QUELLEN.md` | Herkunft und Lizenz von allem, was nicht Modell für Modell hier gebaut ist |
| `pruefen.py` | prüft alle Dateien gegen alle Regeln, ohne Blender: `python3 pruefen.py` |
| `AENDERUNGEN.md` | was sich wann geändert hat (Dateien, neue und geänderte ids) |
| `models/<id>.json` | jedes Modell einzeln, gleiches Format wie die großen Dateien |
| `previews/<id>.png` | Vorschaubild 512 × 512 bei Tageslicht |
| `blender/tycoon_modelle.blend` | die Blender-Datei, jedes Modell in einer Collection mit dem Namen der id |
| `scripts/` | Bau-, Export- und Prüfskripte (siehe unten) |

Höchstens 130 Modelle und 3 MB pro Datei; darum sind die Modelle auf mehrere Dateien verteilt. Alle haben
denselben Aufbau und können einfach nacheinander geladen werden.

## Format

```json
{"version": 1, "spiel": "tycoon", "models": {
  "waffel": {"teile": [
    {"mat": "essen", "farbe": "#d39a52", "emit": 0,
     "pos": [x, y, z, ...], "nor": [nx, ny, nz, ...], "uv": [u, v, ...], "idx": [a, b, c, ...]}]}}}
```

- **id:** `a–z`, `0–9`, `_`, höchstens 24 Zeichen.
- **`teile`:** 1 bis 8 pro Modell; ein Teil = ein Material + eine Farbe.
- **`mat`:** eins von `holz, metall, lack, plastik, keramik, chrom, stoff, pflanze, glas, leuchtend, schild,
  stein, beton, essen, gold` und neu `spiegel, wasser, fliese, marmor, asphalt, gummi, leder, haut, haare`
  (im Schnell-Modus nimmt das Spiel dafür ein ähnliches altes Material).
- **`farbe`:** `#rrggbb` (sRGB).
- **`emit`:** Leuchtstärke 0 … 3, nur bei `leuchtend` größer als 0. Alles, was nachts leuchtet (Fenster,
  Lampen, Bildschirme, Leuchtschrift), ist ein eigenes Teil mit `leuchtend`.
- **`pos`:** Millimeter als ganze Zahlen, Blender-Koordinaten (Z oben), jeder Wert zwischen −6000 und 6000.
- **`nor`:** Normale pro Ecke, ganze Zahlen −127 … 127.
- **`uv`:** × 1000 als ganze Zahlen.
- **`idx`:** Dreiecke, Ecken gegen den Uhrzeigersinn von außen gesehen; höchstens 65.000 Ecken pro Teil.
- **`rolle`** (optional, nur Menschen): `haut, haare, oberteil, hose, schuhe, akzent`. Das Spiel färbt
  diese Teile pro Person um; `farbe` ist die Vorgabe. Teile ohne `rolle` (Sohlen, Taschen, Brillen,
  Schmuck, Augen) behalten ihre Farbe.
- **`ao`** (optional): Umgebungsverdeckung pro Ecke, ganze Zahlen 0 … 255 (255 = volles Licht), gleiche
  Reihenfolge wie `pos`.

### Achsen, Maßstab, Ursprung

Z zeigt nach oben, der Boden ist Z = 0, die Vorderseite zeigt nach −Y. Maßstab 1 : 1 in echten Maßen:
Figur 1,75 m, Tür 2,10 m, Stockwerk 3 m, Marktstand 2,5 m breit.

| Art | Ursprung | Beispiele |
|---|---|---|
| frei | auf dem Boden in der Mitte der Grundfläche | Stand, Bank, Kühlschrank, Waffel |
| hoch | auf dem Boden unter dem Ding; das Ding sitzt auf seiner echten Höhe | Fenster, Wäscheleine, Kronleuchter |
| stock | Gebäude-Stück: Grundfläche genau B × T um den Ursprung, Unterkante 0, Oberkante genau H. Stücke werden gestapelt (Erdgeschoss bei 0, nächstes Stück bei 3 m, …). Vor der Fassade (−Y) darf bis 1,2 m etwas überstehen (Gesims, Markise, Vordach). | Altbau, Plattenbau, Hochhaus |
| raster | Bodenstück auf dem 4-m-Raster, genau ±2,00 m in X und Y | Pflaster, Straße, Kreuzung |
| teil | Andockteil: Ursprung im Dreh- oder Gleitpunkt, in Ruhelage (geschlossen) gebaut | Tür, Deckel, Klappe, Rolltor |
| rad | Radmitte, Achse entlang X, links und rechts gleich verwendbar | Autoräder |
| gelenk | Figurteil: Ursprung im Gelenk (Hals, Schulter, Hüfte) | `spieler1_arm_l` |
| werkzeug | Handwerkzeug: Ursprung im Griffpunkt (Mitte des Griffs, wo die Faust sitzt), so liegend oder stehend wie auf dem Tisch; das Arbeitsende zeigt nach −Y | `schneebesen`, `kelle`, `siebtraeger` |

Wegen der ±6-m-Grenze sind hohe Gebäude Stockwerk-Stücke, die das Spiel stapelt (z. B. `hochhaus_eingang`,
beliebig viele `hochhaus_etage`, `hochhaus_dach`).

### Materialien

| Material | wofür | UV |
|---|---|---|
| `holz` | Stände, Möbel, Kisten, Paletten | Meter (Box-Projektion, 1 UV = 1 m) |
| `metall` | Gestelle, Geräte, Laternen, Rohre | Meter |
| `lack` | lackierte Flächen: Autos, Kühlschrank, Tische | Meter |
| `plastik` | Kunststoff: Tonnen, Becher, Gehäuse | Meter |
| `keramik` | Teller, Tassen, Fliesen, Waschbecken | Meter |
| `chrom` | Griffe, Felgen, Zierleisten | Meter |
| `stoff` | Kleidung, Polster, Markisen, Wäsche | Meter |
| `pflanze` | Blätter, Blumen, Hecken | Meter |
| `glas` | Fensterscheiben, Vitrinen | 0–1 |
| `leuchtend` | alles, was nachts leuchtet | 0–1 |
| `schild` | Schilder, Preistafeln, Plakate (Text malt das Spiel darauf) | 0–1 |
| `stein` | Pflaster, Bordsteine, Mauern, Brunnen | Meter |
| `beton` | Wände, Sockel, Treppen, Fahrbahn | Meter |
| `essen` | Waffeln, Obst, Getränke | Meter |
| `gold` | Münzen, Ketten, Pokale, Casino-Zierde | Meter |
| `spiegel` | verspiegelte Glasfassaden, Spiegel | Meter |
| `wasser` | Pfützen, Brunnen, Pool | Meter |
| `fliese` | Fliesenböden (Casino, Café, Büro) | Meter |
| `marmor` | Marmorböden und -platten | Meter |
| `asphalt` | Straßen | Meter |
| `gummi` | Reifen, Schuhsohlen | Meter |
| `leder` | Sitze, Taschen, Lederschuhe | Meter |
| `haut` | Haut der Menschen (immer mit `rolle: "haut"`) | Meter |
| `haare` | Haare und Bärte der Menschen (immer mit `rolle: "haare"`) | Meter |

UV 0–1: jede Fläche (bzw. jede zusammenhängende Flächengruppe in einer Blickrichtung) geht über das ganze
Bild, u nach rechts, v nach oben, wie ein Betrachter vor der Fläche sie sieht. So kann das Spiel Text oder
einen Bildschirminhalt darauf zeichnen.

## Andockpunkte

`andockpunkte.json`: `{"rahmen_id": {"teil_id": [x, y, z]}}` in Metern, im Raum des Rahmens. Das Spiel setzt
den Ursprung des Teils auf diesen Punkt; Drehungen gibt es keine, jedes Teil ist in Ruhelage gebaut und wird
vom Spiel um seinen Ursprung gedreht oder verschoben. Höchstens 16 Punkte pro Rahmen, Schlüssel bis 32
Zeichen.

- **Kopien:** kommt dasselbe Modell mehrmals vor, heißen die Schlüssel `<id>`, `<id>_2`, `<id>_3`, …
  (z. B. vier Räder `pkw_rad` … `pkw_rad_4`).
- **Fahrzeuge:** die Karosserie schwebt ohne Räder; erst mit den Rädern an ihren Punkten steht alles auf Z = 0.
- **Menschen** (`models_menschen.json`, `models_menschen_2.json`, Punkte in `andockpunkte_menschen.json`):
  der Rahmen ist der Figurtyp (z. B. `spieler1`), ohne eigenes Modell; Ursprung zwischen den Füßen am Boden.
  Die Teile heißen `<figur>_<teil>`, ihr Ursprung ist das Gelenk: `kopf` am Halsansatz (der Hals gehört zum
  Kopf), `rumpf` in der Beckenmitte zwischen den Hüftgelenken, `arm_l`/`arm_r` im Schultergelenk,
  `bein_l`/`bein_r` im Hüftgelenk. Dazu Punkte ohne Modell: `_knie_l/_r`, `_ellbogen_l/_r`, `_taille`,
  `_hand_l/_r` (Griffpunkt in der Faustmitte) und `_auge` (zwischen den Augen) – 14 pro Figur.
  `_l` ist die eigene linke Seite der Figur; sie schaut nach −Y, also liegt links bei +X. Ruhehaltung:
  gerade stehend, Füße hüftbreit, Arme ~5° abgespreizt, Handflächen zum Körper. Arme und Beine reichen
  2–3 cm in den Rumpf hinein, damit beim Drehen keine Lücke aufgeht. Um Knie, Ellbogen und Taille liegen
  mindestens 4 Ringe für saubere Biegung. Wer etwas trägt (Handy, Aktentasche, Notizblock, Leine), hat es im
  Arm, der es hält; dieser Arm ist gebeugt, der `_hand`-Punkt sitzt an der gebeugten Hand.
- **Faust- und Ich-Arme** (Punkt 6): zum Austauschen gegen `arm_l`/`arm_r`.
  - Jede Figur hat `<figur>_faust_l` und `<figur>_faust_r`: der Arm mit geschlossener Faust um einen
    3-cm-Griff entlang Y.
  - `spieler1` hat dazu die Ich-Arme `spieler1_ich_l`, `_ich_r`, `_ich_faust_l` und `_ich_faust_r` (höchstens
    1.200 Dreiecke): einzelne Finger mit drei Gliedern, ein Bündchen am Ärmel, offen oder als Faust.
  - Gleicher Ursprung im Schultergelenk, gleiche Ruhehaltung, gleiche Kleidung (Uhr und Manschette inklusive)
    wie der Arm der Figur.
  - Sie sind immer gestreckt und tragen keine Requisiten.
  - Sie haben **keinen eigenen Andockpunkt**: Das Spiel setzt sie an den Punkt `<figur>_arm_l/_r`, und die
    Animationen drehen sie genauso wie den Arm.
  - Die Griffmitte liegt relativ zum Schultergelenk bei (x, y, z in m; rechts x negativ). Ein Werkzeug (Art
    `werkzeug`) kommt mit seinem Ursprung genau dorthin.
  - Bei den meisten Figuren ist das derselbe Punkt wie `_hand_l/_r` minus `_arm_l/_r`. Nur bei `kunde_eilig`
    (links), `kunde_kritiker` (links) und `kunde_rentner` (rechts) hält der normale Arm etwas mit gebeugtem
    Ellbogen; dort sitzt `_hand` an der gebeugten Hand.

  | Figur | Griff links − Schulter links |
  |---|---|
  | `spieler1` | 0,043, 0,000, -0,628 |
  | `spieler2` | 0,043, 0,000, -0,627 |
  | `spieler3` | 0,043, 0,000, -0,631 |
  | `spieler4` | 0,043, 0,000, -0,631 |
  | `kunde_normal` | 0,042, 0,000, -0,621 |
  | `kunde_eilig` | 0,043, 0,000, -0,638 |
  | `kunde_vip` | 0,040, 0,000, -0,593 |
  | `kunde_kritiker` | 0,043, 0,000, -0,627 |
  | `kunde_kind` | 0,026, 0,000, -0,437 |
  | `kunde_rentner` | 0,041, 0,000, -0,607 |
  | `verkaeufer` | 0,043, 0,000, -0,632 |
  | `buero` | 0,043, 0,000, -0,638 |
  | `arbeiter` | 0,044, 0,000, -0,641 |
  | `croupier` | 0,040, 0,000, -0,593 |
  | `tuersteher` | 0,046, 0,000, -0,680 |
  | `kundin` | 0,039, 0,000, -0,580 |
  | `kundin_eilig` | 0,039, 0,000, -0,581 |
  | `verkaeuferin` | 0,038, 0,000, -0,577 |
  | `buero_frau` | 0,039, 0,000, -0,583 |
  | `jogger` | 0,039, 0,000, -0,585 |
  | `teenager` | 0,042, 0,000, -0,613 |
  | `einkaeuferin` | 0,038, 0,000, -0,576 |
  | `herr_hut` | 0,042, 0,000, -0,620 |
  | `studentin` | 0,039, 0,000, -0,584 |
- **Dreiecke:** bei Figuren gilt die Grenze für die Summe aller Teile (Menschen: 3.000, Kopf mit Haaren
  und Rumpf je 900, jeder Arm und jedes Bein 300).
- **Hund:** `hund_rumpf`, `hund_kopf` und vier Beine `hund_bein_vl`, `hund_bein_vr`, `hund_bein_hl`,
  `hund_bein_hr` (jedes Bein hat ein eigenes Gelenk, darum vier Modelle).
- **Schneehauben:** `schnee_*` sind Andockteile ihrer Dächer; das Spiel blendet sie bei Schnee ein. Die drei
  Marktstände teilen sich `schnee_marktstand`.

### Straßen-Raster

Straßen-Stücke liegen im 4-m-Raster, gefahren wird entlang Y. Die Asphalt-Oberkante ist z = 0 (dort stehen die
Räder), Gehweg und Rasen haben ihre Oberkante bei 0,15 m. Ein Stück ist ein Fahrstreifen: am Rand −X die Rinne
vor dem Bordstein (der Bordstein gehört zum Gehweg-Stück), am Rand +X die halbe Mittellinie. Eine zweispurige
Straße sind zwei Stücke nebeneinander, das zweite um 180° gedreht. Kurve und Kreuzung sind Felder aus 2 × 2
Stücken; wie sie gedreht werden, steht in den Hinweisen der Modelle und in `scripts/modelle_stadt.py`.

### Waffelstände: wo Kunde und Verkäufer stehen

Alle drei Stände ersetzen einander am selben Platz. Die Kunden kommen von −Y, der Verkäufer steht auf der
+Y-Seite der Theke. Waffeleisen und Kasse sind im Stand fest eingebaut und stehen genauso wie die
Einzelmodelle: Scharnier und Kundenanzeige nach −Y, Griffe, Tasten und Schublade nach +Y. Werte im Raum des
Stands (nach dem Zentrieren), in Metern:

| Stand | Thekenkante vorne (Y) | Thekenhöhe | Verkäufer steht (X, Y, Z) | Kunde steht (X, Y) |
|---|---|---|---|---|
| `waffelstand_1` | −0,70 | 0,74 | 0,45, 0,05, 0 | 0,45, −1,05 |
| `waffelstand_2` | −0,73 | 0,99 | −0,30, 0,20, 0 | −0,30, −1,10 |
| `waffelstand_3` | −1,06 (Ablage außen) | 1,45 | 0,50, 0,25, 0,60 (Wagenboden) | 0,40, −1,30 |

Im Verkaufswagen ist über dem Boden 2,15 m Platz, die Verkaufsluke reicht bis 1,75 m über den Boden.

<!-- PUNKTE -->
| Rahmen | Andockteil (Modell) | Punkt X, Y, Z (m) | Art |
|---|---|---|---|
| `taube` | `taube_fluegel_l` | 0,050, -0,050, 0,172 | Gelenk |
| `taube` | `taube_fluegel_r` | -0,050, -0,050, 0,172 | Gelenk |
| `taube` | `taube_kopf` | 0,000, -0,066, 0,172 | Gelenk |
| `taube` | `taube_rumpf` | 0,000, 0,010, 0,100 | Gelenk |
| `hund` | `hund_bein_hl` | 0,084, 0,230, 0,375 | Gelenk |
| `hund` | `hund_bein_hr` | -0,084, 0,230, 0,375 | Gelenk |
| `hund` | `hund_bein_vl` | 0,080, -0,220, 0,370 | Gelenk |
| `hund` | `hund_bein_vr` | -0,080, -0,220, 0,370 | Gelenk |
| `hund` | `hund_kopf` | 0,000, -0,220, 0,410 | Gelenk |
| `hund` | `hund_rumpf` | 0,000, 0,000, 0,380 | Gelenk |
| `startzimmer` | `fenster_klebeband` | -0,760, 1,600, 0,000 | wechselbar |
| `startzimmer` | `startzimmer_tuer` | 0,620, 1,545, 0,000 | beweglich |
| `altbau_dach` | `schnee_altbau` | 0,000, 0,000, 0,000 | ein-/ausblendbar |
| `plattenbau_dach` | `schnee_plattenbau` | 0,000, 0,000, 0,000 | ein-/ausblendbar |
| `kiosk` | `schnee_kiosk` | -0,120, 0,176, 0,000 | ein-/ausblendbar |
| `bushaltestelle` | `schnee_bushaltestelle` | -0,220, 0,070, 0,000 | ein-/ausblendbar |
| `marktstand_obst` | `schnee_marktstand` | 0,000, 0,007, 0,000 | ein-/ausblendbar |
| `marktstand_blumen` | `schnee_marktstand` | 0,000, 0,007, 0,000 | ein-/ausblendbar |
| `marktstand_fisch` | `schnee_marktstand` | 0,000, 0,007, 0,000 | ein-/ausblendbar |
| `waffelstand_1` | `schnee_waffelstand_1` | 0,275, -0,400, 0,000 | ein-/ausblendbar |
| `waffelstand_1` | `waffeleisen_deckel` | 0,475, -0,610, 0,820 | beweglich |
| `waffelstand_2` | `kasse_schublade` | 0,620, -0,213, 1,002 | beweglich |
| `waffelstand_2` | `schnee_waffelstand_2` | 0,000, 0,007, 0,000 | ein-/ausblendbar |
| `waffelstand_2` | `waffeleisen_deckel` | -0,550, -0,603, 1,070 | beweglich |
| `waffelstand_2` | `waffeleisen_deckel_2` (= `waffeleisen_deckel`) | -0,120, -0,603, 1,070 | beweglich |
| `waffelstand_3` | `kasse_schublade` | 1,090, -0,258, 1,462 | beweglich |
| `waffelstand_3` | `schnee_waffelstand_3` | 0,140, 0,292, 0,000 | ein-/ausblendbar |
| `waffelstand_3` | `waffeleisen_deckel` | 0,190, -0,648, 1,530 | beweglich |
| `waffelstand_3` | `waffeleisen_deckel_2` (= `waffeleisen_deckel`) | 0,560, -0,648, 1,530 | beweglich |
| `waffeleisen` | `waffeleisen_deckel` | 0,000, -0,199, 0,080 | beweglich |
| `kasse` | `kasse_schublade` | 0,000, 0,200, 0,012 | beweglich |
| `fahrrad` | `fahrrad_rad` | 0,000, -0,541, 0,343 | Rad |
| `fahrrad` | `fahrrad_rad_2` (= `fahrrad_rad`) | 0,000, 0,539, 0,343 | Rad |
| `taxi` | `pkw_rad` | 0,785, -1,468, 0,314 | Rad |
| `taxi` | `pkw_rad_2` (= `pkw_rad`) | -0,785, -1,468, 0,314 | Rad |
| `taxi` | `pkw_rad_3` (= `pkw_rad`) | 0,785, 1,382, 0,314 | Rad |
| `taxi` | `pkw_rad_4` (= `pkw_rad`) | -0,785, 1,382, 0,314 | Rad |
| `kombi` | `pkw_rad` | 0,785, -1,448, 0,314 | Rad |
| `kombi` | `pkw_rad_2` (= `pkw_rad`) | -0,785, -1,448, 0,314 | Rad |
| `kombi` | `pkw_rad_3` (= `pkw_rad`) | 0,785, 1,352, 0,314 | Rad |
| `kombi` | `pkw_rad_4` (= `pkw_rad`) | -0,785, 1,352, 0,314 | Rad |
| `bus` | `bus_rad` | 1,100, -3,097, 0,490 | Rad |
| `bus` | `bus_rad_2` (= `bus_rad`) | -1,100, -3,097, 0,490 | Rad |
| `bus` | `bus_rad_3` (= `bus_rad`) | 1,100, 2,653, 0,490 | Rad |
| `bus` | `bus_rad_4` (= `bus_rad`) | -1,100, 2,653, 0,490 | Rad |
| `bus` | `bus_rad_5` (= `bus_rad`) | 0,780, 2,653, 0,490 | Rad |
| `bus` | `bus_rad_6` (= `bus_rad`) | -0,780, 2,653, 0,490 | Rad |
| `garage` | `garage_rolltor` | 0,000, -2,991, 2,500 | beweglich |
| `drucker_1` | `drucker_1_bett` | 0,010, -0,007, 0,112 | beweglich |
| `drucker_1` | `drucker_1_kopf` | 0,010, -0,007, 0,114 | beweglich |
| `drucker_2` | `drucker_2_bett` | 0,010, -0,059, 0,298 | beweglich |
| `drucker_2` | `drucker_2_kopf` | 0,010, -0,059, 0,300 | beweglich |
| `drucker_3` | `drucker_3_bett` | -0,131, -0,005, 0,840 | beweglich |
| `drucker_3` | `drucker_3_kopf` | -0,131, -0,005, 0,842 | beweglich |
| `theke` | `kasse_schublade` | 0,550, 0,223, 0,972 | beweglich |
| `foodtruck` | `foodtruck_klappe` | -1,085, 0,358, 2,330 | beweglich |
| `foodtruck` | `pkw_rad` | 0,900, -1,742, 0,314 | Rad |
| `foodtruck` | `pkw_rad_2` (= `pkw_rad`) | -0,900, -1,742, 0,314 | Rad |
| `foodtruck` | `pkw_rad_3` (= `pkw_rad`) | 0,900, 1,808, 0,314 | Rad |
| `foodtruck` | `pkw_rad_4` (= `pkw_rad`) | -0,900, 1,808, 0,314 | Rad |
| `aufzugtuer` | `aufzugtuer_fluegel` | -0,275, -0,030, 0,010 | beweglich |
| `aufzugtuer` | `aufzugtuer_fluegel_2` (= `aufzugtuer_fluegel`) | 0,275, -0,030, 0,010 | beweglich |
| `spielautomat` | `spielautomat_walze` | -0,180, -0,088, 1,160 | beweglich |
| `spielautomat` | `spielautomat_walze_2` (= `spielautomat_walze`) | -0,040, -0,088, 1,160 | beweglich |
| `spielautomat` | `spielautomat_walze_3` (= `spielautomat_walze`) | 0,100, -0,088, 1,160 | beweglich |
| `roulette_tisch` | `roulette_kessel` | -0,800, 0,000, 0,890 | beweglich |
| `gluecksrad` | `gluecksrad_scheibe` | 0,000, -0,049, 1,700 | beweglich |
| `kisten_station` | `kisten_deckel` | 0,000, 0,230, 1,120 | beweglich |
| `roboterarm` | `roboterarm_drehteil` | 0,000, 0,000, 0,450 | beweglich |
| `roboterarm` | `roboterarm_greifer` | 0,000, -0,720, 1,600 | beweglich |
| `roboterarm` | `roboterarm_oberarm` | 0,000, 0,000, 0,850 | beweglich |
| `roboterarm` | `roboterarm_unterarm` | 0,000, 0,000, 1,600 | beweglich |
| `gabelstapler` | `gabelstapler_gabel` | 0,000, -1,260, 0,000 | beweglich |
| `lkw` | `lkw_rad` | 1,060, -3,668, 0,510 | Rad |
| `lkw` | `lkw_rad_2` (= `lkw_rad`) | -1,060, -3,668, 0,510 | Rad |
| `lkw` | `lkw_rad_3` (= `lkw_rad`) | 1,060, 1,932, 0,510 | Rad |
| `lkw` | `lkw_rad_4` (= `lkw_rad`) | -1,060, 1,932, 0,510 | Rad |
| `lkw` | `lkw_rad_5` (= `lkw_rad`) | 0,730, 1,932, 0,510 | Rad |
| `lkw` | `lkw_rad_6` (= `lkw_rad`) | -0,730, 1,932, 0,510 | Rad |
| `villa_garage` | `villa_garagentor` | 0,010, -2,954, 2,330 | beweglich |
| `e_roller` | `roller_rad` | 0,000, -0,430, 0,108 | Rad |
| `e_roller` | `roller_rad_2` (= `roller_rad`) | 0,000, 0,410, 0,108 | Rad |
| `kleinwagen` | `pkw_rad` | 0,700, -1,198, 0,314 | Rad |
| `kleinwagen` | `pkw_rad_2` (= `pkw_rad`) | -0,700, -1,198, 0,314 | Rad |
| `kleinwagen` | `pkw_rad_3` (= `pkw_rad`) | 0,700, 1,222, 0,314 | Rad |
| `kleinwagen` | `pkw_rad_4` (= `pkw_rad`) | -0,700, 1,222, 0,314 | Rad |
| `lieferwagen` | `pkw_rad` | 0,800, -1,723, 0,314 | Rad |
| `lieferwagen` | `pkw_rad_2` (= `pkw_rad`) | -0,800, -1,723, 0,314 | Rad |
| `lieferwagen` | `pkw_rad_3` (= `pkw_rad`) | 0,800, 1,557, 0,314 | Rad |
| `lieferwagen` | `pkw_rad_4` (= `pkw_rad`) | -0,800, 1,557, 0,314 | Rad |
| `sportwagen` | `sportwagen_rad` | 0,800, -1,375, 0,334 | Rad |
| `sportwagen` | `sportwagen_rad_2` (= `sportwagen_rad`) | -0,800, -1,375, 0,334 | Rad |
| `sportwagen` | `sportwagen_rad_3` (= `sportwagen_rad`) | 0,800, 1,305, 0,334 | Rad |
| `sportwagen` | `sportwagen_rad_4` (= `sportwagen_rad`) | -0,800, 1,305, 0,334 | Rad |
| `limousine` | `pkw_rad` | 0,810, -1,617, 0,314 | Rad |
| `limousine` | `pkw_rad_2` (= `pkw_rad`) | -0,810, -1,617, 0,314 | Rad |
| `limousine` | `pkw_rad_3` (= `pkw_rad`) | 0,810, 1,603, 0,314 | Rad |
| `limousine` | `pkw_rad_4` (= `pkw_rad`) | -0,810, 1,603, 0,314 | Rad |
| `espressomaschine` | `espressomaschine_hebel` | 0,140, -0,246, 0,355 | beweglich |
| `espressomaschine` | `espressomaschine_hebel_2` (= `espressomaschine_hebel`) | -0,140, -0,246, 0,355 | beweglich |
| `spieler1` | `spieler1_arm_l` | 0,180, 0,004, 1,429 | Gelenk |
| `spieler1` | `spieler1_arm_r` | -0,180, 0,004, 1,429 | Gelenk |
| `spieler1` | `spieler1_auge` (= `?`) | 0,000, -0,097, 1,663 | wechselbar |
| `spieler1` | `spieler1_bein_l` | 0,088, 0,000, 0,942 | Gelenk |
| `spieler1` | `spieler1_bein_r` | -0,088, 0,000, 0,942 | Gelenk |
| `spieler1` | `spieler1_ellbogen_l` (= `?`) | 0,206, 0,004, 1,131 | wechselbar |
| `spieler1` | `spieler1_ellbogen_r` (= `?`) | -0,206, 0,004, 1,131 | wechselbar |
| `spieler1` | `spieler1_hand_l` (= `?`) | 0,223, 0,004, 0,801 | wechselbar |
| `spieler1` | `spieler1_hand_r` (= `?`) | -0,223, 0,004, 0,801 | wechselbar |
| `spieler1` | `spieler1_knie_l` (= `?`) | 0,094, 0,000, 0,526 | wechselbar |
| `spieler1` | `spieler1_knie_r` (= `?`) | -0,094, 0,000, 0,526 | wechselbar |
| `spieler1` | `spieler1_kopf` | 0,000, 0,016, 1,491 | Gelenk |
| `spieler1` | `spieler1_rumpf` | 0,000, 0,000, 0,942 | Gelenk |
| `spieler1` | `spieler1_taille` (= `?`) | 0,000, 0,020, 1,087 | wechselbar |
| `spieler2` | `spieler2_arm_l` | 0,180, 0,004, 1,430 | Gelenk |
| `spieler2` | `spieler2_arm_r` | -0,180, 0,004, 1,430 | Gelenk |
| `spieler2` | `spieler2_auge` (= `?`) | 0,000, -0,097, 1,663 | wechselbar |
| `spieler2` | `spieler2_bein_l` | 0,088, 0,000, 0,943 | Gelenk |
| `spieler2` | `spieler2_bein_r` | -0,088, 0,000, 0,943 | Gelenk |
| `spieler2` | `spieler2_ellbogen_l` (= `?`) | 0,206, 0,004, 1,132 | wechselbar |
| `spieler2` | `spieler2_ellbogen_r` (= `?`) | -0,206, 0,004, 1,132 | wechselbar |
| `spieler2` | `spieler2_hand_l` (= `?`) | 0,223, 0,004, 0,802 | wechselbar |
| `spieler2` | `spieler2_hand_r` (= `?`) | -0,223, 0,004, 0,802 | wechselbar |
| `spieler2` | `spieler2_knie_l` (= `?`) | 0,094, 0,000, 0,527 | wechselbar |
| `spieler2` | `spieler2_knie_r` (= `?`) | -0,094, 0,000, 0,527 | wechselbar |
| `spieler2` | `spieler2_kopf` | 0,000, 0,016, 1,491 | Gelenk |
| `spieler2` | `spieler2_rumpf` | 0,000, 0,000, 0,943 | Gelenk |
| `spieler2` | `spieler2_taille` (= `?`) | 0,000, 0,020, 1,088 | wechselbar |
| `spieler3` | `spieler3_arm_l` | 0,181, 0,004, 1,428 | Gelenk |
| `spieler3` | `spieler3_arm_r` | -0,181, 0,004, 1,428 | Gelenk |
| `spieler3` | `spieler3_auge` (= `?`) | 0,000, -0,098, 1,663 | wechselbar |
| `spieler3` | `spieler3_bein_l` | 0,088, 0,000, 0,938 | Gelenk |
| `spieler3` | `spieler3_bein_r` | -0,088, 0,000, 0,938 | Gelenk |
| `spieler3` | `spieler3_ellbogen_l` (= `?`) | 0,207, 0,004, 1,128 | wechselbar |
| `spieler3` | `spieler3_ellbogen_r` (= `?`) | -0,207, 0,004, 1,128 | wechselbar |
| `spieler3` | `spieler3_hand_l` (= `?`) | 0,224, 0,004, 0,796 | wechselbar |
| `spieler3` | `spieler3_hand_r` (= `?`) | -0,224, 0,004, 0,796 | wechselbar |
| `spieler3` | `spieler3_knie_l` (= `?`) | 0,094, 0,000, 0,520 | wechselbar |
| `spieler3` | `spieler3_knie_r` (= `?`) | -0,094, 0,000, 0,520 | wechselbar |
| `spieler3` | `spieler3_kopf` | 0,000, 0,016, 1,489 | Gelenk |
| `spieler3` | `spieler3_rumpf` | 0,000, 0,000, 0,938 | Gelenk |
| `spieler3` | `spieler3_taille` (= `?`) | 0,000, 0,020, 1,084 | wechselbar |
| `spieler4` | `spieler4_arm_l` | 0,184, 0,004, 1,428 | Gelenk |
| `spieler4` | `spieler4_arm_r` | -0,184, 0,004, 1,428 | Gelenk |
| `spieler4` | `spieler4_auge` (= `?`) | 0,000, -0,098, 1,663 | wechselbar |
| `spieler4` | `spieler4_bein_l` | 0,088, 0,000, 0,938 | Gelenk |
| `spieler4` | `spieler4_bein_r` | -0,088, 0,000, 0,938 | Gelenk |
| `spieler4` | `spieler4_ellbogen_l` (= `?`) | 0,211, 0,004, 1,128 | wechselbar |
| `spieler4` | `spieler4_ellbogen_r` (= `?`) | -0,211, 0,004, 1,128 | wechselbar |
| `spieler4` | `spieler4_hand_l` (= `?`) | 0,227, 0,004, 0,796 | wechselbar |
| `spieler4` | `spieler4_hand_r` (= `?`) | -0,227, 0,004, 0,796 | wechselbar |
| `spieler4` | `spieler4_knie_l` (= `?`) | 0,094, 0,000, 0,520 | wechselbar |
| `spieler4` | `spieler4_knie_r` (= `?`) | -0,094, 0,000, 0,520 | wechselbar |
| `spieler4` | `spieler4_kopf` | 0,000, 0,016, 1,489 | Gelenk |
| `spieler4` | `spieler4_rumpf` | 0,000, 0,000, 0,938 | Gelenk |
| `spieler4` | `spieler4_taille` (= `?`) | 0,000, 0,020, 1,084 | wechselbar |
| `kunde_normal` | `kunde_normal_arm_l` | 0,178, 0,004, 1,413 | Gelenk |
| `kunde_normal` | `kunde_normal_arm_r` | -0,178, 0,004, 1,413 | Gelenk |
| `kunde_normal` | `kunde_normal_auge` (= `?`) | 0,000, -0,096, 1,644 | wechselbar |
| `kunde_normal` | `kunde_normal_bein_l` | 0,087, 0,000, 0,931 | Gelenk |
| `kunde_normal` | `kunde_normal_bein_r` | -0,087, 0,000, 0,931 | Gelenk |
| `kunde_normal` | `kunde_normal_ellbogen_l` (= `?`) | 0,204, 0,004, 1,118 | wechselbar |
| `kunde_normal` | `kunde_normal_ellbogen_r` (= `?`) | -0,204, 0,004, 1,118 | wechselbar |
| `kunde_normal` | `kunde_normal_hand_l` (= `?`) | 0,220, 0,004, 0,792 | wechselbar |
| `kunde_normal` | `kunde_normal_hand_r` (= `?`) | -0,220, 0,004, 0,792 | wechselbar |
| `kunde_normal` | `kunde_normal_knie_l` (= `?`) | 0,093, 0,000, 0,519 | wechselbar |
| `kunde_normal` | `kunde_normal_knie_r` (= `?`) | -0,093, 0,000, 0,519 | wechselbar |
| `kunde_normal` | `kunde_normal_kopf` | 0,000, 0,016, 1,474 | Gelenk |
| `kunde_normal` | `kunde_normal_rumpf` | 0,000, 0,000, 0,931 | Gelenk |
| `kunde_normal` | `kunde_normal_taille` (= `?`) | 0,000, 0,020, 1,075 | wechselbar |
| `kunde_eilig` | `kunde_eilig_arm_l` | 0,183, 0,004, 1,444 | Gelenk |
| `kunde_eilig` | `kunde_eilig_arm_r` | -0,183, 0,004, 1,444 | Gelenk |
| `kunde_eilig` | `kunde_eilig_auge` (= `?`) | 0,000, -0,099, 1,681 | wechselbar |
| `kunde_eilig` | `kunde_eilig_bein_l` | 0,089, 0,000, 0,948 | Gelenk |
| `kunde_eilig` | `kunde_eilig_bein_r` | -0,089, 0,000, 0,948 | Gelenk |
| `kunde_eilig` | `kunde_eilig_ellbogen_l` (= `?`) | 0,209, 0,004, 1,141 | wechselbar |
| `kunde_eilig` | `kunde_eilig_ellbogen_r` (= `?`) | -0,209, 0,004, 1,141 | wechselbar |
| `kunde_eilig` | `kunde_eilig_hand_l` (= `?`) | 0,203, -0,324, 1,070 | wechselbar |
| `kunde_eilig` | `kunde_eilig_hand_r` (= `?`) | -0,226, 0,004, 0,805 | wechselbar |
| `kunde_eilig` | `kunde_eilig_knie_l` (= `?`) | 0,096, 0,000, 0,526 | wechselbar |
| `kunde_eilig` | `kunde_eilig_knie_r` (= `?`) | -0,096, 0,000, 0,526 | wechselbar |
| `kunde_eilig` | `kunde_eilig_kopf` | 0,000, 0,016, 1,506 | Gelenk |
| `kunde_eilig` | `kunde_eilig_rumpf` | 0,000, 0,000, 0,948 | Gelenk |
| `kunde_eilig` | `kunde_eilig_taille` (= `?`) | 0,000, 0,021, 1,096 | wechselbar |
| `kunde_vip` | `kunde_vip_arm_l` | 0,163, 0,004, 1,383 | Gelenk |
| `kunde_vip` | `kunde_vip_arm_r` | -0,163, 0,004, 1,383 | Gelenk |
| `kunde_vip` | `kunde_vip_auge` (= `?`) | 0,000, -0,091, 1,609 | wechselbar |
| `kunde_vip` | `kunde_vip_bein_l` | 0,092, 0,000, 0,925 | Gelenk |
| `kunde_vip` | `kunde_vip_bein_r` | -0,092, 0,000, 0,925 | Gelenk |
| `kunde_vip` | `kunde_vip_ellbogen_l` (= `?`) | 0,187, 0,004, 1,102 | wechselbar |
| `kunde_vip` | `kunde_vip_ellbogen_r` (= `?`) | -0,187, 0,004, 1,102 | wechselbar |
| `kunde_vip` | `kunde_vip_hand_l` (= `?`) | 0,203, 0,004, 0,789 | wechselbar |
| `kunde_vip` | `kunde_vip_hand_r` (= `?`) | -0,203, 0,004, 0,789 | wechselbar |
| `kunde_vip` | `kunde_vip_knie_l` (= `?`) | 0,098, 0,000, 0,526 | wechselbar |
| `kunde_vip` | `kunde_vip_knie_r` (= `?`) | -0,098, 0,000, 0,526 | wechselbar |
| `kunde_vip` | `kunde_vip_kopf` | 0,000, 0,016, 1,443 | Gelenk |
| `kunde_vip` | `kunde_vip_rumpf` | 0,000, 0,000, 0,925 | Gelenk |
| `kunde_vip` | `kunde_vip_taille` (= `?`) | 0,000, 0,021, 1,082 | wechselbar |
| `kunde_kritiker` | `kunde_kritiker_arm_l` | 0,180, 0,004, 1,420 | Gelenk |
| `kunde_kritiker` | `kunde_kritiker_arm_r` | -0,180, 0,004, 1,420 | Gelenk |
| `kunde_kritiker` | `kunde_kritiker_auge` (= `?`) | 0,000, -0,097, 1,653 | wechselbar |
| `kunde_kritiker` | `kunde_kritiker_bein_l` | 0,088, 0,000, 0,932 | Gelenk |
| `kunde_kritiker` | `kunde_kritiker_bein_r` | -0,088, 0,000, 0,932 | Gelenk |
| `kunde_kritiker` | `kunde_kritiker_ellbogen_l` (= `?`) | 0,206, 0,004, 1,122 | wechselbar |
| `kunde_kritiker` | `kunde_kritiker_ellbogen_r` (= `?`) | -0,206, 0,004, 1,122 | wechselbar |
| `kunde_kritiker` | `kunde_kritiker_hand_l` (= `?`) | 0,203, -0,310, 1,019 | wechselbar |
| `kunde_kritiker` | `kunde_kritiker_hand_r` (= `?`) | -0,223, 0,004, 0,792 | wechselbar |
| `kunde_kritiker` | `kunde_kritiker_knie_l` (= `?`) | 0,094, 0,000, 0,517 | wechselbar |
| `kunde_kritiker` | `kunde_kritiker_knie_r` (= `?`) | -0,094, 0,000, 0,517 | wechselbar |
| `kunde_kritiker` | `kunde_kritiker_kopf` | 0,000, 0,016, 1,481 | Gelenk |
| `kunde_kritiker` | `kunde_kritiker_rumpf` | 0,000, 0,000, 0,932 | Gelenk |
| `kunde_kritiker` | `kunde_kritiker_taille` (= `?`) | 0,000, 0,020, 1,078 | wechselbar |
| `kunde_kind` | `kunde_kind_arm_l` | 0,124, 0,004, 0,959 | Gelenk |
| `kunde_kind` | `kunde_kind_arm_r` | -0,124, 0,004, 0,959 | Gelenk |
| `kunde_kind` | `kunde_kind_auge` (= `?`) | 0,000, -0,092, 1,141 | wechselbar |
| `kunde_kind` | `kunde_kind_bein_l` | 0,060, 0,000, 0,627 | Gelenk |
| `kunde_kind` | `kunde_kind_bein_r` | -0,060, 0,000, 0,627 | Gelenk |
| `kunde_kind` | `kunde_kind_ellbogen_l` (= `?`) | 0,142, 0,004, 0,745 | wechselbar |
| `kunde_kind` | `kunde_kind_ellbogen_r` (= `?`) | -0,142, 0,004, 0,745 | wechselbar |
| `kunde_kind` | `kunde_kind_hand_l` (= `?`) | 0,150, 0,004, 0,522 | wechselbar |
| `kunde_kind` | `kunde_kind_hand_r` (= `?`) | -0,150, 0,004, 0,522 | wechselbar |
| `kunde_kind` | `kunde_kind_knie_l` (= `?`) | 0,066, 0,000, 0,353 | wechselbar |
| `kunde_kind` | `kunde_kind_knie_r` (= `?`) | -0,066, 0,000, 0,353 | wechselbar |
| `kunde_kind` | `kunde_kind_kopf` | 0,000, 0,016, 1,005 | Gelenk |
| `kunde_kind` | `kunde_kind_rumpf` | 0,000, 0,000, 0,627 | Gelenk |
| `kunde_kind` | `kunde_kind_taille` (= `?`) | 0,000, 0,020, 0,729 | wechselbar |
| `kunde_rentner` | `kunde_rentner_arm_l` | 0,174, -0,058, 1,366 | Gelenk |
| `kunde_rentner` | `kunde_rentner_arm_r` | -0,174, -0,058, 1,366 | Gelenk |
| `kunde_rentner` | `kunde_rentner_auge` (= `?`) | 0,000, -0,191, 1,588 | wechselbar |
| `kunde_rentner` | `kunde_rentner_bein_l` | 0,085, 0,000, 0,904 | Gelenk |
| `kunde_rentner` | `kunde_rentner_bein_r` | -0,085, 0,000, 0,904 | Gelenk |
| `kunde_rentner` | `kunde_rentner_ellbogen_l` (= `?`) | 0,199, -0,058, 1,078 | wechselbar |
| `kunde_rentner` | `kunde_rentner_ellbogen_r` (= `?`) | -0,199, -0,058, 1,078 | wechselbar |
| `kunde_rentner` | `kunde_rentner_hand_l` (= `?`) | 0,215, -0,058, 0,760 | wechselbar |
| `kunde_rentner` | `kunde_rentner_hand_r` (= `?`) | -0,212, -0,208, 0,797 | wechselbar |
| `kunde_rentner` | `kunde_rentner_knie_l` (= `?`) | 0,091, 0,000, 0,503 | wechselbar |
| `kunde_rentner` | `kunde_rentner_knie_r` (= `?`) | -0,091, 0,000, 0,503 | wechselbar |
| `kunde_rentner` | `kunde_rentner_kopf` | 0,000, -0,081, 1,421 | Gelenk |
| `kunde_rentner` | `kunde_rentner_rumpf` | 0,000, 0,000, 0,904 | Gelenk |
| `kunde_rentner` | `kunde_rentner_taille` (= `?`) | 0,000, 0,019, 1,045 | wechselbar |
| `verkaeufer` | `verkaeufer_arm_l` | 0,181, 0,004, 1,437 | Gelenk |
| `verkaeufer` | `verkaeufer_arm_r` | -0,181, 0,004, 1,437 | Gelenk |
| `verkaeufer` | `verkaeufer_auge` (= `?`) | 0,000, -0,098, 1,672 | wechselbar |
| `verkaeufer` | `verkaeufer_bein_l` | 0,088, 0,000, 0,947 | Gelenk |
| `verkaeufer` | `verkaeufer_bein_r` | -0,088, 0,000, 0,947 | Gelenk |
| `verkaeufer` | `verkaeufer_ellbogen_l` (= `?`) | 0,207, 0,004, 1,137 | wechselbar |
| `verkaeufer` | `verkaeufer_ellbogen_r` (= `?`) | -0,207, 0,004, 1,137 | wechselbar |
| `verkaeufer` | `verkaeufer_hand_l` (= `?`) | 0,224, 0,004, 0,805 | wechselbar |
| `verkaeufer` | `verkaeufer_hand_r` (= `?`) | -0,224, 0,004, 0,805 | wechselbar |
| `verkaeufer` | `verkaeufer_knie_l` (= `?`) | 0,095, 0,000, 0,529 | wechselbar |
| `verkaeufer` | `verkaeufer_knie_r` (= `?`) | -0,095, 0,000, 0,529 | wechselbar |
| `verkaeufer` | `verkaeufer_kopf` | 0,000, 0,016, 1,499 | Gelenk |
| `verkaeufer` | `verkaeufer_rumpf` | 0,000, 0,000, 0,947 | Gelenk |
| `verkaeufer` | `verkaeufer_taille` (= `?`) | 0,000, 0,020, 1,093 | wechselbar |
| `buero` | `buero_arm_l` | 0,183, 0,004, 1,444 | Gelenk |
| `buero` | `buero_arm_r` | -0,183, 0,004, 1,444 | Gelenk |
| `buero` | `buero_auge` (= `?`) | 0,000, -0,099, 1,681 | wechselbar |
| `buero` | `buero_bein_l` | 0,089, 0,000, 0,948 | Gelenk |
| `buero` | `buero_bein_r` | -0,089, 0,000, 0,948 | Gelenk |
| `buero` | `buero_ellbogen_l` (= `?`) | 0,209, 0,004, 1,141 | wechselbar |
| `buero` | `buero_ellbogen_r` (= `?`) | -0,209, 0,004, 1,141 | wechselbar |
| `buero` | `buero_hand_l` (= `?`) | 0,226, 0,004, 0,805 | wechselbar |
| `buero` | `buero_hand_r` (= `?`) | -0,226, 0,004, 0,805 | wechselbar |
| `buero` | `buero_knie_l` (= `?`) | 0,096, 0,000, 0,526 | wechselbar |
| `buero` | `buero_knie_r` (= `?`) | -0,096, 0,000, 0,526 | wechselbar |
| `buero` | `buero_kopf` | 0,000, 0,016, 1,506 | Gelenk |
| `buero` | `buero_rumpf` | 0,000, 0,000, 0,948 | Gelenk |
| `buero` | `buero_taille` (= `?`) | 0,000, 0,021, 1,096 | wechselbar |
| `arbeiter` | `arbeiter_arm_l` | 0,195, 0,004, 1,462 | Gelenk |
| `arbeiter` | `arbeiter_arm_r` | -0,195, 0,004, 1,462 | Gelenk |
| `arbeiter` | `arbeiter_auge` (= `?`) | 0,000, -0,099, 1,701 | wechselbar |
| `arbeiter` | `arbeiter_bein_l` | 0,090, 0,000, 0,964 | Gelenk |
| `arbeiter` | `arbeiter_bein_r` | -0,090, 0,000, 0,964 | Gelenk |
| `arbeiter` | `arbeiter_ellbogen_l` (= `?`) | 0,221, 0,004, 1,158 | wechselbar |
| `arbeiter` | `arbeiter_ellbogen_r` (= `?`) | -0,221, 0,004, 1,158 | wechselbar |
| `arbeiter` | `arbeiter_hand_l` (= `?`) | 0,238, 0,004, 0,821 | wechselbar |
| `arbeiter` | `arbeiter_hand_r` (= `?`) | -0,238, 0,004, 0,821 | wechselbar |
| `arbeiter` | `arbeiter_knie_l` (= `?`) | 0,096, 0,000, 0,540 | wechselbar |
| `arbeiter` | `arbeiter_knie_r` (= `?`) | -0,096, 0,000, 0,540 | wechselbar |
| `arbeiter` | `arbeiter_kopf` | 0,000, 0,017, 1,525 | Gelenk |
| `arbeiter` | `arbeiter_rumpf` | 0,000, 0,000, 0,964 | Gelenk |
| `arbeiter` | `arbeiter_taille` (= `?`) | 0,000, 0,021, 1,113 | wechselbar |
| `croupier` | `croupier_arm_l` | 0,163, 0,004, 1,363 | Gelenk |
| `croupier` | `croupier_arm_r` | -0,163, 0,004, 1,363 | Gelenk |
| `croupier` | `croupier_auge` (= `?`) | 0,000, -0,091, 1,589 | wechselbar |
| `croupier` | `croupier_bein_l` | 0,092, 0,000, 0,905 | Gelenk |
| `croupier` | `croupier_bein_r` | -0,092, 0,000, 0,905 | Gelenk |
| `croupier` | `croupier_ellbogen_l` (= `?`) | 0,187, 0,004, 1,082 | wechselbar |
| `croupier` | `croupier_ellbogen_r` (= `?`) | -0,187, 0,004, 1,082 | wechselbar |
| `croupier` | `croupier_hand_l` (= `?`) | 0,203, 0,004, 0,769 | wechselbar |
| `croupier` | `croupier_hand_r` (= `?`) | -0,203, 0,004, 0,769 | wechselbar |
| `croupier` | `croupier_knie_l` (= `?`) | 0,098, 0,000, 0,506 | wechselbar |
| `croupier` | `croupier_knie_r` (= `?`) | -0,098, 0,000, 0,506 | wechselbar |
| `croupier` | `croupier_kopf` | 0,000, 0,016, 1,423 | Gelenk |
| `croupier` | `croupier_rumpf` | 0,000, 0,000, 0,905 | Gelenk |
| `croupier` | `croupier_taille` (= `?`) | 0,000, 0,021, 1,062 | wechselbar |
| `tuersteher` | `tuersteher_arm_l` | 0,226, 0,004, 1,540 | Gelenk |
| `tuersteher` | `tuersteher_arm_r` | -0,226, 0,004, 1,540 | Gelenk |
| `tuersteher` | `tuersteher_auge` (= `?`) | 0,000, -0,105, 1,793 | wechselbar |
| `tuersteher` | `tuersteher_bein_l` | 0,095, 0,000, 1,012 | Gelenk |
| `tuersteher` | `tuersteher_bein_r` | -0,095, 0,000, 1,012 | Gelenk |
| `tuersteher` | `tuersteher_ellbogen_l` (= `?`) | 0,254, 0,004, 1,217 | wechselbar |
| `tuersteher` | `tuersteher_ellbogen_r` (= `?`) | -0,254, 0,004, 1,217 | wechselbar |
| `tuersteher` | `tuersteher_hand_l` (= `?`) | 0,273, 0,004, 0,860 | wechselbar |
| `tuersteher` | `tuersteher_hand_r` (= `?`) | -0,273, 0,004, 0,860 | wechselbar |
| `tuersteher` | `tuersteher_knie_l` (= `?`) | 0,102, 0,000, 0,561 | wechselbar |
| `tuersteher` | `tuersteher_knie_r` (= `?`) | -0,102, 0,000, 0,561 | wechselbar |
| `tuersteher` | `tuersteher_kopf` | 0,000, 0,018, 1,607 | Gelenk |
| `tuersteher` | `tuersteher_rumpf` | 0,000, 0,000, 1,012 | Gelenk |
| `tuersteher` | `tuersteher_taille` (= `?`) | 0,000, 0,022, 1,169 | wechselbar |
| `kundin` | `kundin_arm_l` | 0,159, 0,004, 1,330 | Gelenk |
| `kundin` | `kundin_arm_r` | -0,159, 0,004, 1,330 | Gelenk |
| `kundin` | `kundin_auge` (= `?`) | 0,000, -0,089, 1,551 | wechselbar |
| `kundin` | `kundin_bein_l` | 0,090, 0,000, 0,882 | Gelenk |
| `kundin` | `kundin_bein_r` | -0,090, 0,000, 0,882 | Gelenk |
| `kundin` | `kundin_ellbogen_l` (= `?`) | 0,183, 0,004, 1,055 | wechselbar |
| `kundin` | `kundin_ellbogen_r` (= `?`) | -0,183, 0,004, 1,055 | wechselbar |
| `kundin` | `kundin_hand_l` (= `?`) | 0,198, 0,004, 0,750 | wechselbar |
| `kundin` | `kundin_hand_r` (= `?`) | -0,198, 0,004, 0,750 | wechselbar |
| `kundin` | `kundin_knie_l` (= `?`) | 0,096, 0,000, 0,492 | wechselbar |
| `kundin` | `kundin_knie_r` (= `?`) | -0,096, 0,000, 0,492 | wechselbar |
| `kundin` | `kundin_kopf` | 0,000, 0,016, 1,389 | Gelenk |
| `kundin` | `kundin_rumpf` | 0,000, 0,000, 0,882 | Gelenk |
| `kundin` | `kundin_taille` (= `?`) | 0,000, 0,020, 1,036 | wechselbar |
| `kundin_eilig` | `kundin_eilig_arm_l` | 0,160, 0,004, 1,350 | Gelenk |
| `kundin_eilig` | `kundin_eilig_arm_r` | -0,160, 0,004, 1,350 | Gelenk |
| `kundin_eilig` | `kundin_eilig_auge` (= `?`) | 0,000, -0,089, 1,571 | wechselbar |
| `kundin_eilig` | `kundin_eilig_bein_l` | 0,090, 0,000, 0,902 | Gelenk |
| `kundin_eilig` | `kundin_eilig_bein_r` | -0,090, 0,000, 0,902 | Gelenk |
| `kundin_eilig` | `kundin_eilig_ellbogen_l` (= `?`) | 0,183, 0,004, 1,075 | wechselbar |
| `kundin_eilig` | `kundin_eilig_ellbogen_r` (= `?`) | -0,183, 0,004, 1,075 | wechselbar |
| `kundin_eilig` | `kundin_eilig_hand_l` (= `?`) | 0,198, 0,004, 0,769 | wechselbar |
| `kundin_eilig` | `kundin_eilig_hand_r` (= `?`) | -0,198, 0,004, 0,769 | wechselbar |
| `kundin_eilig` | `kundin_eilig_knie_l` (= `?`) | 0,096, 0,000, 0,511 | wechselbar |
| `kundin_eilig` | `kundin_eilig_knie_r` (= `?`) | -0,096, 0,000, 0,511 | wechselbar |
| `kundin_eilig` | `kundin_eilig_kopf` | 0,000, 0,016, 1,409 | Gelenk |
| `kundin_eilig` | `kundin_eilig_rumpf` | 0,000, 0,000, 0,902 | Gelenk |
| `kundin_eilig` | `kundin_eilig_taille` (= `?`) | 0,000, 0,020, 1,055 | wechselbar |
| `verkaeuferin` | `verkaeuferin_arm_l` | 0,158, 0,004, 1,322 | Gelenk |
| `verkaeuferin` | `verkaeuferin_arm_r` | -0,158, 0,004, 1,322 | Gelenk |
| `verkaeuferin` | `verkaeuferin_auge` (= `?`) | 0,000, -0,089, 1,542 | wechselbar |
| `verkaeuferin` | `verkaeuferin_bein_l` | 0,090, 0,000, 0,877 | Gelenk |
| `verkaeuferin` | `verkaeuferin_bein_r` | -0,090, 0,000, 0,877 | Gelenk |
| `verkaeuferin` | `verkaeuferin_ellbogen_l` (= `?`) | 0,182, 0,004, 1,049 | wechselbar |
| `verkaeuferin` | `verkaeuferin_ellbogen_r` (= `?`) | -0,182, 0,004, 1,049 | wechselbar |
| `verkaeuferin` | `verkaeuferin_hand_l` (= `?`) | 0,197, 0,004, 0,745 | wechselbar |
| `verkaeuferin` | `verkaeuferin_hand_r` (= `?`) | -0,197, 0,004, 0,745 | wechselbar |
| `verkaeuferin` | `verkaeuferin_knie_l` (= `?`) | 0,096, 0,000, 0,489 | wechselbar |
| `verkaeuferin` | `verkaeuferin_knie_r` (= `?`) | -0,096, 0,000, 0,489 | wechselbar |
| `verkaeuferin` | `verkaeuferin_kopf` | 0,000, 0,016, 1,380 | Gelenk |
| `verkaeuferin` | `verkaeuferin_rumpf` | 0,000, 0,000, 0,877 | Gelenk |
| `verkaeuferin` | `verkaeuferin_taille` (= `?`) | 0,000, 0,020, 1,030 | wechselbar |
| `buero_frau` | `buero_frau_arm_l` | 0,160, 0,004, 1,339 | Gelenk |
| `buero_frau` | `buero_frau_arm_r` | -0,160, 0,004, 1,339 | Gelenk |
| `buero_frau` | `buero_frau_auge` (= `?`) | 0,000, -0,090, 1,561 | wechselbar |
| `buero_frau` | `buero_frau_bein_l` | 0,091, 0,000, 0,889 | Gelenk |
| `buero_frau` | `buero_frau_bein_r` | -0,091, 0,000, 0,889 | Gelenk |
| `buero_frau` | `buero_frau_ellbogen_l` (= `?`) | 0,184, 0,004, 1,063 | wechselbar |
| `buero_frau` | `buero_frau_ellbogen_r` (= `?`) | -0,184, 0,004, 1,063 | wechselbar |
| `buero_frau` | `buero_frau_hand_l` (= `?`) | 0,199, 0,004, 0,756 | wechselbar |
| `buero_frau` | `buero_frau_hand_r` (= `?`) | -0,199, 0,004, 0,756 | wechselbar |
| `buero_frau` | `buero_frau_knie_l` (= `?`) | 0,097, 0,000, 0,497 | wechselbar |
| `buero_frau` | `buero_frau_knie_r` (= `?`) | -0,097, 0,000, 0,497 | wechselbar |
| `buero_frau` | `buero_frau_kopf` | 0,000, 0,016, 1,398 | Gelenk |
| `buero_frau` | `buero_frau_rumpf` | 0,000, 0,000, 0,889 | Gelenk |
| `buero_frau` | `buero_frau_taille` (= `?`) | 0,000, 0,020, 1,044 | wechselbar |
| `jogger` | `jogger_arm_l` | 0,161, 0,004, 1,347 | Gelenk |
| `jogger` | `jogger_arm_r` | -0,161, 0,004, 1,347 | Gelenk |
| `jogger` | `jogger_auge` (= `?`) | 0,000, -0,090, 1,570 | wechselbar |
| `jogger` | `jogger_bein_l` | 0,091, 0,000, 0,896 | Gelenk |
| `jogger` | `jogger_bein_r` | -0,091, 0,000, 0,896 | Gelenk |
| `jogger` | `jogger_ellbogen_l` (= `?`) | 0,185, 0,004, 1,070 | wechselbar |
| `jogger` | `jogger_ellbogen_r` (= `?`) | -0,185, 0,004, 1,070 | wechselbar |
| `jogger` | `jogger_hand_l` (= `?`) | 0,200, 0,004, 0,762 | wechselbar |
| `jogger` | `jogger_hand_r` (= `?`) | -0,200, 0,004, 0,762 | wechselbar |
| `jogger` | `jogger_knie_l` (= `?`) | 0,097, 0,000, 0,502 | wechselbar |
| `jogger` | `jogger_knie_r` (= `?`) | -0,097, 0,000, 0,502 | wechselbar |
| `jogger` | `jogger_kopf` | 0,000, 0,016, 1,406 | Gelenk |
| `jogger` | `jogger_rumpf` | 0,000, 0,000, 0,896 | Gelenk |
| `jogger` | `jogger_taille` (= `?`) | 0,000, 0,020, 1,050 | wechselbar |
| `teenager` | `teenager_arm_l` | 0,167, 0,004, 1,398 | Gelenk |
| `teenager` | `teenager_arm_r` | -0,167, 0,004, 1,398 | Gelenk |
| `teenager` | `teenager_auge` (= `?`) | 0,000, -0,095, 1,626 | wechselbar |
| `teenager` | `teenager_bein_l` | 0,086, 0,000, 0,922 | Gelenk |
| `teenager` | `teenager_bein_r` | -0,086, 0,000, 0,922 | Gelenk |
| `teenager` | `teenager_ellbogen_l` (= `?`) | 0,192, 0,004, 1,107 | wechselbar |
| `teenager` | `teenager_ellbogen_r` (= `?`) | -0,192, 0,004, 1,107 | wechselbar |
| `teenager` | `teenager_hand_l` (= `?`) | 0,209, 0,004, 0,784 | wechselbar |
| `teenager` | `teenager_hand_r` (= `?`) | -0,209, 0,004, 0,784 | wechselbar |
| `teenager` | `teenager_knie_l` (= `?`) | 0,092, 0,000, 0,516 | wechselbar |
| `teenager` | `teenager_knie_r` (= `?`) | -0,092, 0,000, 0,516 | wechselbar |
| `teenager` | `teenager_kopf` | 0,000, 0,016, 1,458 | Gelenk |
| `teenager` | `teenager_rumpf` | 0,000, 0,000, 0,922 | Gelenk |
| `teenager` | `teenager_taille` (= `?`) | 0,000, 0,020, 1,064 | wechselbar |
| `einkaeuferin` | `einkaeuferin_arm_l` | 0,158, 0,004, 1,313 | Gelenk |
| `einkaeuferin` | `einkaeuferin_arm_r` | -0,158, 0,004, 1,313 | Gelenk |
| `einkaeuferin` | `einkaeuferin_auge` (= `?`) | 0,000, -0,088, 1,532 | wechselbar |
| `einkaeuferin` | `einkaeuferin_bein_l` | 0,089, 0,000, 0,869 | Gelenk |
| `einkaeuferin` | `einkaeuferin_bein_r` | -0,089, 0,000, 0,869 | Gelenk |
| `einkaeuferin` | `einkaeuferin_ellbogen_l` (= `?`) | 0,182, 0,004, 1,041 | wechselbar |
| `einkaeuferin` | `einkaeuferin_ellbogen_r` (= `?`) | -0,182, 0,004, 1,041 | wechselbar |
| `einkaeuferin` | `einkaeuferin_hand_l` (= `?`) | 0,196, 0,004, 0,737 | wechselbar |
| `einkaeuferin` | `einkaeuferin_hand_r` (= `?`) | -0,196, 0,004, 0,737 | wechselbar |
| `einkaeuferin` | `einkaeuferin_knie_l` (= `?`) | 0,095, 0,000, 0,482 | wechselbar |
| `einkaeuferin` | `einkaeuferin_knie_r` (= `?`) | -0,095, 0,000, 0,482 | wechselbar |
| `einkaeuferin` | `einkaeuferin_kopf` | 0,000, 0,016, 1,371 | Gelenk |
| `einkaeuferin` | `einkaeuferin_rumpf` | 0,000, 0,000, 0,869 | Gelenk |
| `einkaeuferin` | `einkaeuferin_taille` (= `?`) | 0,000, 0,020, 1,021 | wechselbar |
| `herr_hut` | `herr_hut_arm_l` | 0,178, -0,020, 1,402 | Gelenk |
| `herr_hut` | `herr_hut_arm_r` | -0,178, -0,020, 1,402 | Gelenk |
| `herr_hut` | `herr_hut_auge` (= `?`) | 0,000, -0,134, 1,632 | wechselbar |
| `herr_hut` | `herr_hut_bein_l` | 0,087, 0,000, 0,922 | Gelenk |
| `herr_hut` | `herr_hut_bein_r` | -0,087, 0,000, 0,922 | Gelenk |
| `herr_hut` | `herr_hut_ellbogen_l` (= `?`) | 0,203, -0,020, 1,107 | wechselbar |
| `herr_hut` | `herr_hut_ellbogen_r` (= `?`) | -0,203, -0,020, 1,107 | wechselbar |
| `herr_hut` | `herr_hut_hand_l` (= `?`) | 0,220, -0,020, 0,781 | wechselbar |
| `herr_hut` | `herr_hut_hand_r` (= `?`) | -0,220, -0,020, 0,781 | wechselbar |
| `herr_hut` | `herr_hut_knie_l` (= `?`) | 0,093, 0,000, 0,512 | wechselbar |
| `herr_hut` | `herr_hut_knie_r` (= `?`) | -0,093, 0,000, 0,512 | wechselbar |
| `herr_hut` | `herr_hut_kopf` | 0,000, -0,021, 1,462 | Gelenk |
| `herr_hut` | `herr_hut_rumpf` | 0,000, 0,000, 0,922 | Gelenk |
| `herr_hut` | `herr_hut_taille` (= `?`) | 0,000, 0,020, 1,066 | wechselbar |
| `studentin` | `studentin_arm_l` | 0,160, 0,004, 1,338 | Gelenk |
| `studentin` | `studentin_arm_r` | -0,160, 0,004, 1,338 | Gelenk |
| `studentin` | `studentin_auge` (= `?`) | 0,000, -0,090, 1,560 | wechselbar |
| `studentin` | `studentin_bein_l` | 0,091, 0,000, 0,887 | Gelenk |
| `studentin` | `studentin_bein_r` | -0,091, 0,000, 0,887 | Gelenk |
| `studentin` | `studentin_ellbogen_l` (= `?`) | 0,184, 0,004, 1,062 | wechselbar |
| `studentin` | `studentin_ellbogen_r` (= `?`) | -0,184, 0,004, 1,062 | wechselbar |
| `studentin` | `studentin_hand_l` (= `?`) | 0,199, 0,004, 0,754 | wechselbar |
| `studentin` | `studentin_hand_r` (= `?`) | -0,199, 0,004, 0,754 | wechselbar |
| `studentin` | `studentin_knie_l` (= `?`) | 0,097, 0,000, 0,494 | wechselbar |
| `studentin` | `studentin_knie_r` (= `?`) | -0,097, 0,000, 0,494 | wechselbar |
| `studentin` | `studentin_kopf` | 0,000, 0,016, 1,397 | Gelenk |
| `studentin` | `studentin_rumpf` | 0,000, 0,000, 0,887 | Gelenk |
| `studentin` | `studentin_taille` (= `?`) | 0,000, 0,020, 1,042 | wechselbar |
<!-- /PUNKTE -->

## Modelle

<!-- MODELLE -->
435 von 435 Modellen gebaut, zusammen 191.606 Dreiecke.

### Figuren: Taube (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/taube_rumpf.png" width="110" alt="taube_rumpf"> | **Taube – Rumpf**<br>`taube_rumpf` | 164 / 400 | 0,10 × 0,30 × 0,20 | plastik, stoff |
| <img src="previews/taube_kopf.png" width="110" alt="taube_kopf"> | **Taube – Kopf**<br>`taube_kopf` | 112 / 400 | 0,060 × 0,104 × 0,123 | plastik, stoff |
| <img src="previews/taube_fluegel_l.png" width="110" alt="taube_fluegel_l"> | **Taube – linker Flügel**<br>`taube_fluegel_l` | 44 / 400 | 0,050 × 0,251 × 0,078 | stoff |
| <img src="previews/taube_fluegel_r.png" width="110" alt="taube_fluegel_r"> | **Taube – rechter Flügel**<br>`taube_fluegel_r` | 44 / 400 | 0,050 × 0,251 × 0,078 | stoff |

Figuren zusammen (Summe der Teile, Grenze 400):

- `taube` – Taube: 364 Dreiecke (Grenze 400)

### Welt 1: Startzimmer (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/startzimmer.png" width="110" alt="startzimmer"> | **Startzimmer (Raum, vorne offen)**<br>`startzimmer` | 448 / 1500 | 3,84 × 3,32 × 2,82<br>(Tür und Fenster sitzen über andockpunkte.json in ihren Öffnungen) | beton, holz, leuchtend, plastik, schild |
| <img src="previews/startzimmer_tuer.png" width="110" alt="startzimmer_tuer"> | **Zimmertür (alt)**<br>`startzimmer_tuer` | 275 / 300 | 0,86 × 0,18 × 2,04<br>(Ursprung in der Scharnierachse unten; dreht um Z ins Zimmer) | holz, lack, metall |
| <img src="previews/fenster_klebeband.png" width="110" alt="fenster_klebeband"> | **Fenster mit Klebeband**<br>`fenster_klebeband` | 178 / 400 | 1,14 × 0,20 × 1,40 | glas, lack, metall, plastik, stein |
| <img src="previews/matratze.png" width="110" alt="matratze"> | **Matratze am Boden**<br>`matratze` | 479 / 1000 | 1,01 × 2,02 × 0,30 | stoff |
| <img src="previews/campingkocher.png" width="110" alt="campingkocher"> | **Campingkocher mit Topf**<br>`campingkocher` | 628 / 1000 | 0,26 × 0,18 × 0,24 | lack, leuchtend, metall, plastik |
| <img src="previews/roehrenfernseher.png" width="110" alt="roehrenfernseher"> | **Kaputter Röhrenfernseher**<br>`roehrenfernseher` | 308 / 1000 | 0,56 × 0,50 × 0,78 | leuchtend, metall, plastik, stoff |
| <img src="previews/waescheleine.png" width="110" alt="waescheleine"> | **Wäscheleine mit Wäsche**<br>`waescheleine` | 352 / 400 | 2,400 × 0,060 × 0,849 | metall, plastik, stoff |
| <img src="previews/pizzakarton.png" width="110" alt="pizzakarton"> | **Offener Pizzakarton**<br>`pizzakarton` | 216 / 300 | 0,33 × 0,36 × 0,37 | essen, holz, lack |

### Welt 1: Straße (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/altbau_eg.png" width="110" alt="altbau_eg"> | **Altbau, Erdgeschoss**<br>`altbau_eg` | 740 / 1500 | 8,00 × 8,34 × 3,00 | beton, glas, lack, leuchtend, metall, stein |
| <img src="previews/altbau_og.png" width="110" alt="altbau_og"> | **Altbau, Obergeschoss**<br>`altbau_og` | 813 / 1500 | 8,00 × 8,73 × 3,00 | beton, glas, leuchtend, metall, pflanze, stein |
| <img src="previews/altbau_dach.png" width="110" alt="altbau_dach"> | **Altbau, Dach**<br>`altbau_dach` | 755 / 1500 | 8,00 × 8,28 × 5,02 | beton, glas, keramik, leuchtend, metall, stein |
| <img src="previews/plattenbau_eg.png" width="110" alt="plattenbau_eg"> | **Plattenbau, Erdgeschoss**<br>`plattenbau_eg` | 675 / 1500 | 10,80 × 10,96 × 3,00 | beton, glas, lack, leuchtend, metall |
| <img src="previews/plattenbau_og.png" width="110" alt="plattenbau_og"> | **Plattenbau, Obergeschoss**<br>`plattenbau_og` | 690 / 1500 | 10,80 × 10,99 × 3,00 | beton, glas, lack, leuchtend, metall |
| <img src="previews/plattenbau_dach.png" width="110" alt="plattenbau_dach"> | **Plattenbau, Dachkante**<br>`plattenbau_dach` | 649 / 1500 | 10,80 × 10,03 × 1,90 | beton, lack, metall |
| <img src="previews/kiosk.png" width="110" alt="kiosk"> | **Kiosk**<br>`kiosk` | 885 / 1500 | 2,94 × 2,55 × 2,92 | glas, lack, leuchtend, metall, plastik, schild |
| <img src="previews/bushaltestelle.png" width="110" alt="bushaltestelle"> | **Bushaltestelle**<br>`bushaltestelle` | 662 / 1000 | 4,40 × 1,52 × 2,70 | glas, lack, leuchtend, metall, schild |
| <img src="previews/laterne.png" width="110" alt="laterne"> | **Straßenlaterne**<br>`laterne` | 272 / 400 | 0,39 × 1,10 × 4,99 | lack, leuchtend, metall, schild |
| <img src="previews/muelltonne.png" width="110" alt="muelltonne"> | **Mülltonne**<br>`muelltonne` | 388 / 400 | 0,60 × 0,75 × 1,14 | holz, plastik, schild |
| <img src="previews/fahrradstaender.png" width="110" alt="fahrradstaender"> | **Fahrradständer**<br>`fahrradstaender` | 362 / 400 | 2,380 × 0,087 × 0,824 | lack, metall, schild |
| <img src="previews/gully.png" width="110" alt="gully"> | **Gully**<br>`gully` | 129 / 400 | 0,500 × 0,500 × 0,024 | beton, metall, pflanze |
| <img src="previews/hydrant.png" width="110" alt="hydrant"> | **Hydrant**<br>`hydrant` | 400 / 400 | 0,42 × 0,32 × 0,95 | lack, metall |
| <img src="previews/bauzaun.png" width="110" alt="bauzaun"> | **Bauzaun**<br>`bauzaun` | 194 / 400 | 3,68 × 0,70 × 2,03 | beton, lack, metall, pflanze, plastik, schild |

### Welt 1: Marktplatz (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/pflaster.png" width="110" alt="pflaster"> | **Pflaster-Bodenplatte**<br>`pflaster` | 285 / 700 | 4,000 × 4,000 × 0,010 | pflanze, stein |
| <img src="previews/brunnen.png" width="110" alt="brunnen"> | **Marktbrunnen**<br>`brunnen` | 1056 / 1500 | 3,60 × 3,60 × 2,20 | gold, metall, pflanze, stein, wasser |
| <img src="previews/bank.png" width="110" alt="bank"> | **Parkbank**<br>`bank` | 399 / 400 | 1,80 × 0,64 × 0,85 | gold, holz, lack, metall |
| <img src="previews/marktstand_obst.png" width="110" alt="marktstand_obst"> | **Marktstand Obst und Gemüse**<br>`marktstand_obst` | 1498 / 1500 | 2,50 × 1,82 × 2,47 | essen, holz, pflanze, schild, stoff |
| <img src="previews/marktstand_blumen.png" width="110" alt="marktstand_blumen"> | **Marktstand Blumen**<br>`marktstand_blumen` | 1498 / 1500 | 2,50 × 1,82 × 2,47 | holz, metall, pflanze, stoff |
| <img src="previews/marktstand_fisch.png" width="110" alt="marktstand_fisch"> | **Marktstand Fisch**<br>`marktstand_fisch` | 1220 / 1500 | 2,50 × 1,82 × 2,47 | essen, holz, keramik, schild, stoff |
| <img src="previews/marktschirm.png" width="110" alt="marktschirm"> | **Marktschirm**<br>`marktschirm` | 288 / 400 | 3,01 × 3,01 × 2,60 | beton, holz, metall, stoff |

### Welt 1: Waffelstände (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/waffelstand_1.png" width="110" alt="waffelstand_1"> | **Waffelstand 1: Klapptisch und Sonnenschirm**<br>`waffelstand_1` | 1080 / 1500 | 2,05 × 2,00 × 2,21<br>(Theke 0,74 m hoch; Deckel dockt an. Verkäufer steht hinter dem Eisen (+Y)) | holz, leuchtend, metall, plastik, stoff |
| <img src="previews/waffelstand_2.png" width="110" alt="waffelstand_2"> | **Waffelstand 2: Holzstand mit Dach**<br>`waffelstand_2` | 1488 / 1500 | 2,56 × 1,86 × 2,81<br>(Theke 0,99 m hoch; zwei Deckel und die Kassen-Schublade docken an. Verkäufer steht zwischen Theke und Rückwand) | holz, lack, leuchtend, metall, plastik |
| <img src="previews/waffelstand_3.png" width="110" alt="waffelstand_3"> | **Waffelstand 3: Verkaufswagen mit Leuchtschrift**<br>`waffelstand_3` | 1428 / 1500 | 5,00 × 2,72 × 3,10<br>(Klappe offen (oben Vordach, unten Ablage); innen Boden auf 0,60 m, Theke 1,45 m. Zwei Deckel und die Kassen-Schublade docken an) | glas, lack, leuchtend, metall, plastik |

### Welt 1: Zubehör (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/waffeleisen.png" width="110" alt="waffeleisen"> | **Waffeleisen**<br>`waffeleisen` | 300 / 600 | 0,300 × 0,468 × 0,090<br>(steht wie im Stand: Scharnier zur Kundenseite (−Y), Griffe und Lampe zur Bedienseite (+Y)) | leuchtend, metall, plastik |
| <img src="previews/waffeleisen_deckel.png" width="110" alt="waffeleisen_deckel"> | **Waffeleisen-Deckel**<br>`waffeleisen_deckel` | 154 / 400 | 0,280 × 0,343 × 0,073<br>(Ursprung in der Scharnierachse; dreht um X nach oben auf) | holz, metall, plastik |
| <img src="previews/waffel.png" width="110" alt="waffel"> | **Waffel**<br>`waffel` | 130 / 300 | 0,110 × 0,170 × 0,025 | essen |
| <img src="previews/waffel_puderzucker.png" width="110" alt="waffel_puderzucker"> | **Waffel mit Puderzucker**<br>`waffel_puderzucker` | 166 / 300 | 0,110 × 0,170 × 0,026 | essen |
| <img src="previews/waffel_schoko.png" width="110" alt="waffel_schoko"> | **Waffel mit Schokolade**<br>`waffel_schoko` | 208 / 300 | 0,110 × 0,170 × 0,029 | essen |
| <img src="previews/waffel_erdbeeren.png" width="110" alt="waffel_erdbeeren"> | **Waffel mit Erdbeeren**<br>`waffel_erdbeeren` | 250 / 300 | 0,110 × 0,170 × 0,050 | essen, pflanze |
| <img src="previews/waffel_sahne.png" width="110" alt="waffel_sahne"> | **Waffel mit Sahne**<br>`waffel_sahne` | 270 / 300 | 0,110 × 0,170 × 0,068 | essen |
| <img src="previews/teller.png" width="110" alt="teller"> | **Teller**<br>`teller` | 252 / 300 | 0,234 × 0,240 × 0,024 | keramik |
| <img src="previews/becher.png" width="110" alt="becher"> | **Becher (to go)**<br>`becher` | 202 / 300 | 0,084 × 0,084 × 0,121 | holz, plastik |
| <img src="previews/getraenkekuehlschrank.png" width="110" alt="getraenkekuehlschrank"> | **Getränkekühlschrank**<br>`getraenkekuehlschrank` | 880 / 1000 | 0,60 × 0,69 × 1,70 | glas, lack, leuchtend, metall, plastik |
| <img src="previews/kaffeemaschine.png" width="110" alt="kaffeemaschine"> | **Kakao- und Kaffeemaschine**<br>`kaffeemaschine` | 248 / 1000 | 0,34 × 0,46 × 0,56 | chrom, essen, glas, lack, leuchtend, plastik |
| <img src="previews/kasse.png" width="110" alt="kasse"> | **Kasse**<br>`kasse` | 198 / 700 | 0,40 × 0,40 × 0,29<br>(Kundenanzeige nach −Y, Tasten und Schublade zur Bedienseite (+Y)) | leuchtend, plastik |
| <img src="previews/kasse_schublade.png" width="110" alt="kasse_schublade"> | **Kassen-Schublade**<br>`kasse_schublade` | 298 / 300 | 0,366 × 0,364 × 0,076<br>(Ursprung unten an der Vorderkante; fährt nach +Y heraus) | chrom, gold, lack, plastik |
| <img src="previews/geldschein.png" width="110" alt="geldschein"> | **Geldschein**<br>`geldschein` | 26 / 300 | 0,140 × 0,070 × 0,002 | lack |
| <img src="previews/muenze.png" width="110" alt="muenze"> | **Münze**<br>`muenze` | 72 / 300 | 0,026 × 0,026 × 0,002 | chrom, gold |
| <img src="previews/muenzstapel.png" width="110" alt="muenzstapel"> | **Münzstapel**<br>`muenzstapel` | 270 / 300 | 0,027 × 0,029 × 0,022 | chrom, gold |
| <img src="previews/kauf_feld.png" width="110" alt="kauf_feld"> | **Kauf-Feld**<br>`kauf_feld` | 178 / 300 | 1,586 × 1,586 × 0,020 | lack, leuchtend |

### Fahrrad und Verkehr (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/fahrrad.png" width="110" alt="fahrrad"> | **Altes Fahrrad (ohne Räder)**<br>`fahrrad` | 1184 / 1500 | 0,59 × 1,85 × 0,88<br>(Maße des Rahmens allein (Kette bis Lenkergriff); er schwebt 0,17 m über dem Boden, Sattel 0,97 m, Griffe 1,05 m hoch. fahrrad_rad vorne, fahrrad_rad_2 hinten) | chrom, holz, lack, leder, metall, plastik |
| <img src="previews/fahrrad_rad.png" width="110" alt="fahrrad_rad"> | **Fahrrad-Rad**<br>`fahrrad_rad` | 300 / 300 | 0,050 × 0,686 × 0,686 | chrom, gummi, metall |
| <img src="previews/taxi.png" width="110" alt="taxi"> | **Taxi (ohne Räder)**<br>`taxi` | 988 / 1500 | 2,00 × 4,95 × 1,35<br>(Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,24 m über dem Boden, mit Rädern 1,59 m hoch. Räder: pkw_rad vorne links (+X), _2 vorne rechts, _3 hinten links, _4 hinten rechts) | glas, lack, leuchtend, plastik, schild |
| <img src="previews/kombi.png" width="110" alt="kombi"> | **Kombi (ohne Räder)**<br>`kombi` | 998 / 1500 | 2,00 × 4,85 × 1,25<br>(Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,24 m über dem Boden, mit Rädern 1,49 m hoch. Räder wie beim Taxi) | glas, lack, leuchtend, plastik, schild |
| <img src="previews/bus.png" width="110" alt="bus"> | **Stadtbus (ohne Räder)**<br>`bus` | 1070 / 1500 | 2,88 × 11,97 × 2,90<br>(Maße der Karosserie allein, Breite über die Spiegel (Wagen 2,55 m). Sie schwebt 0,30 m über dem Boden, mit Rädern 3,20 m hoch. Türen rechts (−X). Räder: bus_rad vorne links, _2 vorne rechts, hinten Zwillingsreifen _3/_5 links, _4/_6 rechts) | glas, lack, leuchtend, plastik |
| <img src="previews/pkw_rad.png" width="110" alt="pkw_rad"> | **Auto-Rad**<br>`pkw_rad` | 286 / 300 | 0,21 × 0,63 × 0,63 | chrom, gummi, metall |
| <img src="previews/bus_rad.png" width="110" alt="bus_rad"> | **Bus-Rad**<br>`bus_rad` | 288 / 300 | 0,30 × 0,98 × 0,98<br>(vorne einfach, hinten als Zwillingsreifen zweimal nebeneinander) | chrom, gummi, metall |

### Figuren: Hund (`models_figuren.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/hund_rumpf.png" width="110" alt="hund_rumpf"> | **Hund – Rumpf**<br>`hund_rumpf` | 147 / 1500 | 0,24 × 0,88 × 0,23 | stoff |
| <img src="previews/hund_kopf.png" width="110" alt="hund_kopf"> | **Hund – Kopf**<br>`hund_kopf` | 220 / 1500 | 0,20 × 0,42 × 0,28<br>(mit Halsband; dessen Öse (für die Leine des Rentners) liegt bei (0, −0,18, 0,51) m im Raum des Hundes) | gold, plastik, stoff |
| <img src="previews/hund_bein_vl.png" width="110" alt="hund_bein_vl"> | **Hund – linkes Vorderbein**<br>`hund_bein_vl` | 80 / 1500 | 0,092 × 0,125 × 0,435 | stoff |
| <img src="previews/hund_bein_vr.png" width="110" alt="hund_bein_vr"> | **Hund – rechtes Vorderbein**<br>`hund_bein_vr` | 80 / 1500 | 0,092 × 0,125 × 0,435 | stoff |
| <img src="previews/hund_bein_hl.png" width="110" alt="hund_bein_hl"> | **Hund – linkes Hinterbein**<br>`hund_bein_hl` | 80 / 1500 | 0,11 × 0,18 × 0,44 | stoff |
| <img src="previews/hund_bein_hr.png" width="110" alt="hund_bein_hr"> | **Hund – rechtes Hinterbein**<br>`hund_bein_hr` | 80 / 1500 | 0,11 × 0,18 × 0,44 | stoff |

Figuren zusammen (Summe der Teile, Grenze 1.500):

- `hund` – Hund: 687 Dreiecke (Grenze 1.500)

### Welt 2: Garage mit 3D-Druckern (`models_welt2.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/garage.png" width="110" alt="garage"> | **Garage (Werkstatt)**<br>`garage` | 874 / 1500 | 6,44 × 6,64 × 3,20<br>(innen 6,0 × 6,0 m, 2,80 m hoch, Toröffnung 4,80 × 2,45 m; das Rolltor dockt mit seiner Oberkante im Spalt vor dem Rollkasten an) | beton, leuchtend, metall, plastik, schild |
| <img src="previews/garage_rolltor.png" width="110" alt="garage_rolltor"> | **Rolltor**<br>`garage_rolltor` | 310 / 400 | 5,00 × 0,12 × 2,50<br>(Ursprung = Oberkante. Öffnen: in Z zum Ursprung hin stauchen (Maßstab 1 → 0,02), dann steckt es im Rollkasten) | lack, metall, plastik |
| <img src="previews/werkbank.png" width="110" alt="werkbank"> | **Werkbank mit Lochwand**<br>`werkbank` | 998 / 1000 | 1,80 × 0,89 × 1,90<br>(Arbeitsplatte 0,90 m hoch; der Schraubstock steht 14 cm vor der Platte) | holz, lack, metall, plastik |
| <img src="previews/regal.png" width="110" alt="regal"> | **Schwerlastregal**<br>`regal` | 878 / 1000 | 1,20 × 0,50 × 2,00 | holz, lack, metall, plastik |
| <img src="previews/neonroehre.png" width="110" alt="neonroehre"> | **Neonröhre**<br>`neonroehre` | 92 / 400 | 1,50 × 0,16 × 0,12<br>(Ursprung unten Mitte: unter eine Decke in Höhe h bei z = h − 0,12 setzen) | lack, leuchtend, plastik |
| <img src="previews/laptop.png" width="110" alt="laptop"> | **Laptop**<br>`laptop` | 207 / 1000 | 0,34 × 0,29 × 0,24<br>(Deckel 105° offen, auf dem Bildschirm ein Slicer mit Rakete) | leuchtend, metall, plastik, schild |
| <img src="previews/drucker_1.png" width="110" alt="drucker_1"> | **3D-Drucker 1 (offen)**<br>`drucker_1` | 600 / 1000 | 0,50 × 0,48 × 0,69<br>(Filamentrolle oben. Kopf gleitet auf der festen X-Brücke (±0,11 m), das Bett fährt in Y (±0,08 m); ein gedrucktes Teil steht im Andockpunkt des Betts) | chrom, leuchtend, metall, plastik |
| <img src="previews/drucker_1_kopf.png" width="110" alt="drucker_1_kopf"> | **3D-Drucker 1: Druckkopf**<br>`drucker_1_kopf` | 168 / 300 | 0,070 × 0,045 × 0,091<br>(Ursprung = Düsenspitze) | gold, metall, plastik |
| <img src="previews/drucker_1_bett.png" width="110" alt="drucker_1_bett"> | **3D-Drucker 1: Druckbett**<br>`drucker_1_bett` | 196 / 300 | 0,236 × 0,236 × 0,040<br>(Ursprung = Mitte der Druckfläche) | metall, plastik |
| <img src="previews/drucker_2.png" width="110" alt="drucker_2"> | **3D-Drucker 2 (geschlossen)**<br>`drucker_2` | 614 / 1000 | 0,54 × 0,62 × 0,63<br>(Glastür offen, liegt flach an der linken Seite. Kopf ±0,16 m in X, das Bett fährt beim Drucken bis 0,18 m nach unten) | chrom, glas, lack, leuchtend, plastik |
| <img src="previews/drucker_2_kopf.png" width="110" alt="drucker_2_kopf"> | **3D-Drucker 2: Druckkopf**<br>`drucker_2_kopf` | 118 / 300 | 0,064 × 0,070 × 0,120<br>(Ursprung = Düsenspitze) | gold, lack, plastik |
| <img src="previews/drucker_2_bett.png" width="110" alt="drucker_2_bett"> | **3D-Drucker 2: Druckbett**<br>`drucker_2_bett` | 76 / 300 | 0,430 × 0,420 × 0,030<br>(Ursprung = Mitte der Druckfläche) | metall, plastik |
| <img src="previews/drucker_3.png" width="110" alt="drucker_3"> | **3D-Drucker 3 (Industrie)**<br>`drucker_3` | 400 / 1500 | 1,20 × 0,93 × 1,80<br>(offener Bauraum mit gelbem Rahmen. Kopf ±0,34 m in X, das Bett fährt bis 0,16 m nach unten) | lack, leuchtend, metall, plastik |
| <img src="previews/drucker_3_kopf.png" width="110" alt="drucker_3_kopf"> | **3D-Drucker 3: Druckkopf**<br>`drucker_3_kopf` | 202 / 300 | 0,14 × 0,14 × 0,16<br>(Ursprung = Düsenspitze) | gold, lack, metall, plastik |
| <img src="previews/drucker_3_bett.png" width="110" alt="drucker_3_bett"> | **3D-Drucker 3: Druckbett**<br>`drucker_3_bett` | 111 / 300 | 0,760 × 0,740 × 0,056<br>(Ursprung = Mitte der Druckfläche) | metall, plastik |
| <img src="previews/druck_figur.png" width="110" alt="druck_figur"> | **Gedruckt: Figur**<br>`druck_figur` | 212 / 300 | 0,054 × 0,056 × 0,121 | plastik |
| <img src="previews/druck_handyhalter.png" width="110" alt="druck_handyhalter"> | **Gedruckt: Handyhalter**<br>`druck_handyhalter` | 72 / 300 | 0,080 × 0,100 × 0,115 | plastik |
| <img src="previews/druck_vase.png" width="110" alt="druck_vase"> | **Gedruckt: Vase**<br>`druck_vase` | 146 / 300 | 0,12 × 0,12 × 0,22 | plastik |
| <img src="previews/druck_rakete.png" width="110" alt="druck_rakete"> | **Gedruckt: Rakete**<br>`druck_rakete` | 278 / 300 | 0,084 × 0,084 × 0,250 | plastik |
| <img src="previews/druck_schachfigur.png" width="110" alt="druck_schachfigur"> | **Gedruckt: Schachfigur**<br>`druck_schachfigur` | 244 / 300 | 0,046 × 0,048 × 0,096 | plastik |
| <img src="previews/druck_helm.png" width="110" alt="druck_helm"> | **Gedruckt: Helm**<br>`druck_helm` | 210 / 300 | 0,23 × 0,30 × 0,30 | plastik |
| <img src="previews/paket.png" width="110" alt="paket"> | **Paket**<br>`paket` | 64 / 300 | 0,40 × 0,30 × 0,25 | holz, plastik, schild |
| <img src="previews/paketstapel.png" width="110" alt="paketstapel"> | **Paketstapel**<br>`paketstapel` | 444 / 1000 | 1,20 × 0,80 × 1,30 | holz, plastik, schild |

### Welt 3: Laden und Foodtruck (`models_welt3.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/laden_1.png" width="110" alt="laden_1"> | **Laden 1: leer**<br>`laden_1` | 1338 / 1500 | 8,00 × 9,10 × 3,00 | beton, fliese, glas, metall, schild, stein, stoff |
| <img src="previews/laden_2.png" width="110" alt="laden_2"> | **Laden 2: eingerichtet**<br>`laden_2` | 1500 / 1500 | 8,00 × 9,10 × 3,00 | beton, fliese, glas, holz, leuchtend, metall, stoff |
| <img src="previews/laden_3.png" width="110" alt="laden_3"> | **Laden 3: edel**<br>`laden_3` | 1500 / 1500 | 8,00 × 9,11 × 3,00 | glas, gold, leuchtend, marmor, pflanze, stein, stoff |
| <img src="previews/theke.png" width="110" alt="theke"> | **Ladentheke**<br>`theke` | 721 / 1000 | 2,06 × 0,79 × 1,25<br>(Kundenseite −Y, Verkäufer steht dahinter (+Y); Arbeitsplatte 0,96 m hoch. Die Kassen-Schublade dockt an (fährt nach +Y heraus)) | essen, glas, holz, leuchtend, plastik, stein |
| <img src="previews/tisch.png" width="110" alt="tisch"> | **Bistrotisch**<br>`tisch` | 628 / 1000 | 0,70 × 0,70 × 0,98<br>(Platte 0,75 m hoch (mit Vase und Blume 0,98 m)) | keramik, metall, pflanze, schild, stein |
| <img src="previews/stuhl.png" width="110" alt="stuhl"> | **Bistrostuhl**<br>`stuhl` | 540 / 1000 | 0,42 × 0,51 × 0,89<br>(Sitzhöhe 0,46 m, Vorderseite −Y) | holz |
| <img src="previews/ampel.png" width="110" alt="ampel"> | **Ampel**<br>`ampel` | 374 / 400 | 0,41 × 0,43 × 3,37<br>(Autoampel schaut nach −Y, Fußgängerampel nach +X. Rot, Gelb und Grün sind eigene Teile (Farbe #d8352a, #e8a52a, #3fbf6a): das Spiel schaltet die Phasen über die Farbe) | lack, leuchtend, metall |
| <img src="previews/zebrastreifen.png" width="110" alt="zebrastreifen"> | **Zebrastreifen-Stück**<br>`zebrastreifen` | 78 / 400 | 4,00 × 4,00 × 0,16<br>(Fahrstreifen entlang Y, Asphalt-Oberkante z = 0, Rinne am Rand −X, Straßenmitte am Rand +X; zweite Spur = dasselbe Stück um 180° gedreht) | asphalt, lack, metall, stein |
| <img src="previews/foodtruck.png" width="110" alt="foodtruck"> | **Foodtruck (ohne Räder)**<br>`foodtruck` | 1371 / 1500 | 2,34 × 6,13 × 2,76<br>(Maße der Karosserie allein, Breite über Spiegel und Ablage. Sie schwebt 0,34 m über dem Boden, mit Rädern 3,10 m hoch. Räder wie beim Taxi (pkw_rad vorne links … _4 hinten rechts). Verkaufsluke rechts (−X), 2,40 × 1,05 m, innen Theke auf 1,25 m, Boden 0,55 m) | glas, lack, leuchtend, plastik |
| <img src="previews/foodtruck_klappe.png" width="110" alt="foodtruck_klappe"> | **Foodtruck-Seitenklappe**<br>`foodtruck_klappe` | 150 / 300 | 0,10 × 2,46 × 1,13<br>(Ursprung in der Scharnierlinie (Oberkante), geschlossen gebaut. Öffnen: um +Y drehen, bei 90° steht sie waagrecht als Vordach nach −X) | lack, plastik |

### Welt 4: Büro (`models_welt4.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/glasfassade.png" width="110" alt="glasfassade"> | **Glasfassaden-Stück**<br>`glasfassade` | 536 / 1500 | 8,00 × 0,82 × 3,00<br>(fünf Felder zu 1,60 m, an den Rändern halbe Pfosten; Sonnenschutz-Lamelle steht 0,42 m vor, zwei Felder leuchten nachts; stapelbar) | beton, lack, leuchtend, metall, plastik, spiegel |
| <img src="previews/empfangstresen.png" width="110" alt="empfangstresen"> | **Empfangstresen**<br>`empfangstresen` | 718 / 1000 | 2,66 × 1,03 × 1,25<br>(hohe Theke 1,10 m für Besucher (−Y), Arbeitsplatte 0,75 m auf der +Y-Seite; Prospekte stehen bis 1,25 m) | chrom, holz, lack, leuchtend, pflanze, plastik |
| <img src="previews/schreibtisch.png" width="110" alt="schreibtisch"> | **Schreibtisch**<br>`schreibtisch` | 680 / 1000 | 1,60 × 0,80 × 0,90<br>(Platte 0,75 m hoch, Bedienseite −Y; der Monitor steht hinten auf der Platte) | keramik, lack, plastik, stoff |
| <img src="previews/buerostuhl.png" width="110" alt="buerostuhl"> | **Bürostuhl**<br>`buerostuhl` | 820 / 1000 | 0,64 × 0,67 × 1,10<br>(Sitzfläche 0,55 m hoch, Rückenlehne hinten (+Y)) | chrom, leder, metall, plastik |
| <img src="previews/monitor.png" width="110" alt="monitor"> | **Monitor**<br>`monitor` | 142 / 1000 | 0,62 × 0,21 × 0,46<br>(Bildschirm nach −Y: eine leuchtende Fläche mit UV 0–1 für den Inhalt) | leuchtend, metall, plastik |
| <img src="previews/bueropflanze.png" width="110" alt="bueropflanze"> | **Büropflanze**<br>`bueropflanze` | 532 / 600 | 0,64 × 0,62 × 1,59 | holz, keramik, pflanze, stein |
| <img src="previews/kaffeekueche.png" width="110" alt="kaffeekueche"> | **Kaffeeküche**<br>`kaffeekueche` | 999 / 1000 | 2,40 × 0,65 × 2,20<br>(Arbeitsplatte 0,91 m hoch; steht mit der Rückseite (+Y) an der Wand) | chrom, holz, keramik, lack, leuchtend, plastik |
| <img src="previews/besprechungstisch.png" width="110" alt="besprechungstisch"> | **Besprechungstisch**<br>`besprechungstisch` | 628 / 1000 | 3,00 × 1,20 × 1,01<br>(Platte 0,76 m hoch, Platz für sechs (Bürostühle daneben stellen); Flaschen bis 1,02 m) | glas, holz, lack, metall, plastik, schild |
| <img src="previews/chefschreibtisch.png" width="110" alt="chefschreibtisch"> | **Chef-Schreibtisch**<br>`chefschreibtisch` | 982 / 1000 | 2,20 × 1,00 × 1,15<br>(Platte 0,78 m hoch; Schubladen zur Bedienseite −Y, Kassettenfront und Namensschild zu den Besuchern (+Y); die Lampe leuchtet nach unten) | glas, gold, holz, leder, leuchtend, plastik |
| <img src="previews/aufzugtuer.png" width="110" alt="aufzugtuer"> | **Aufzugtür (Rahmen)**<br>`aufzugtuer` | 388 / 1000 | 2,20 × 0,30 × 2,70<br>(Türöffnung 1,10 × 2,10 m, dahinter eine flache Kabine; aufzugtuer_fluegel (links) und _2 (rechts) docken an) | glas, holz, leuchtend, metall, plastik, stein |
| <img src="previews/aufzugtuer_fluegel.png" width="110" alt="aufzugtuer_fluegel"> | **Aufzugtür-Flügel**<br>`aufzugtuer_fluegel` | 44 / 300 | 0,550 × 0,032 × 2,100<br>(Ursprung = Mitte der Unterkante, links und rechts gleich. Öffnen: linken Flügel 0,55 m nach −X, rechten 0,55 m nach +X schieben (hinter die Verkleidung)) | metall, plastik |

### Welt 5: Casino (`models_welt5.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/spielautomat.png" width="110" alt="spielautomat"> | **Spielautomat**<br>`spielautomat` | 480 / 1500 | 0,71 × 0,70 × 1,93<br>(Walzenfenster offen (ohne Glas); die drei Walzen docken von links nach rechts an (spielautomat_walze, _2, _3). Hebel rechts (+X), Tasten auf dem schrägen Pult) | chrom, gold, lack, leuchtend, plastik |
| <img src="previews/spielautomat_walze.png" width="110" alt="spielautomat_walze"> | **Spielautomat-Walze**<br>`spielautomat_walze` | 258 / 300 | 0,12 × 0,19 × 0,19<br>(Ursprung in der Walzenmitte, Achse entlang X; dreht um X. Zwölf Symbole zu je 30°, in Ruhelage zeigt die rote 7 nach vorne (−Y)) | chrom, gold, lack, plastik |
| <img src="previews/roulette_tisch.png" width="110" alt="roulette_tisch"> | **Roulette-Tisch**<br>`roulette_tisch` | 908 / 1500 | 2,60 × 1,40 × 0,95<br>(Filz auf 0,84 m; der Kessel dockt links in der Mulde an (Boden 0,89 m). Spieler stehen auf der Seite −Y) | gold, holz, lack, leder, stoff |
| <img src="previews/roulette_kessel.png" width="110" alt="roulette_kessel"> | **Roulette-Kessel**<br>`roulette_kessel` | 482 / 500 | 0,70 × 0,71 × 0,19<br>(Ursprung unten in der Mitte; dreht um Z. 37 Fächer in europäischer Folge, in Ruhelage liegt die grüne 0 bei −Y) | chrom, gold, holz, lack |
| <img src="previews/blackjack_tisch.png" width="110" alt="blackjack_tisch"> | **Blackjack-Tisch**<br>`blackjack_tisch` | 999 / 1000 | 2,10 × 1,21 × 0,89<br>(Filz auf 0,78 m; sieben Spielfelder an der runden Seite (−Y), Croupier an der geraden Seite (+Y)) | gold, holz, lack, leder, plastik, stoff |
| <img src="previews/poker_tisch.png" width="110" alt="poker_tisch"> | **Poker-Tisch**<br>`poker_tisch` | 756 / 1000 | 2,60 × 1,40 × 0,80<br>(Filz auf 0,74 m; sieben Plätze, Croupier in der Mitte der Seite +Y) | gold, holz, lack, leder, plastik, stoff |
| <img src="previews/videopoker.png" width="110" alt="videopoker"> | **Video-Poker-Automat**<br>`videopoker` | 486 / 1000 | 0,60 × 0,67 × 1,55 | gold, lack, leuchtend, plastik |
| <img src="previews/plinko_wand.png" width="110" alt="plinko_wand"> | **Plinko-Wand**<br>`plinko_wand` | 1368 / 1500 | 1,80 × 0,50 × 2,64<br>(Spielfläche vorne bei y = −0,02 (nach dem Zentrieren), Stifte bis 5,5 cm davor; neun Fächer unten mit Wertschildern (schild, UV 0–1)) | chrom, gold, holz, lack, leuchtend, schild |
| <img src="previews/gluecksrad.png" width="110" alt="gluecksrad"> | **Glücksrad (Gestell)**<br>`gluecksrad` | 742 / 1500 | 2,40 × 0,80 × 2,98<br>(die Scheibe dockt in der Nabe (1,70 m) an; Zeiger oben) | chrom, gold, holz, lack, leuchtend, stoff |
| <img src="previews/gluecksrad_scheibe.png" width="110" alt="gluecksrad_scheibe"> | **Glücksrad-Scheibe**<br>`gluecksrad_scheibe` | 514 / 1000 | 2,02 × 0,13 × 2,02<br>(Ursprung in der Nabe; dreht um Y. 24 Felder zu je 15° mit Wertschildern (schild, UV 0–1), in Ruhelage steht ein goldenes Jackpot-Feld oben unter dem Zeiger) | chrom, gold, lack, schild |
| <img src="previews/wuerfeltisch.png" width="110" alt="wuerfeltisch"> | **Würfeltisch**<br>`wuerfeltisch` | 960 / 1000 | 3,20 × 1,60 × 0,95<br>(Wanne mit Filzboden auf 0,78 m, Rand 0,95 m) | gold, holz, lack, leder, stoff |
| <img src="previews/keno_bildschirm.png" width="110" alt="keno_bildschirm"> | **Keno-Bildschirm**<br>`keno_bildschirm` | 354 / 1000 | 1,80 × 0,40 × 2,40<br>(80 Zahlenfelder (8 × 10), jedes eine eigene leuchtende Fläche mit UV 0–1) | gold, lack, leuchtend, metall |
| <img src="previews/rubbellos_automat.png" width="110" alt="rubbellos_automat"> | **Rubbellos-Automat**<br>`rubbellos_automat` | 306 / 1000 | 0,64 × 0,58 × 1,75 | chrom, gold, lack, leuchtend, plastik, schild |
| <img src="previews/crash_monitor.png" width="110" alt="crash_monitor"> | **Crash-Monitor**<br>`crash_monitor` | 238 / 1000 | 1,80 × 0,50 × 2,30 | gold, lack, leuchtend, metall |
| <img src="previews/kisten_station.png" width="110" alt="kisten_station"> | **Kisten-Station**<br>`kisten_station` | 380 / 1000 | 1,20 × 1,20 × 1,12<br>(Schatzkiste auf dem Sockel, innen leuchtet der Schatz; der Deckel dockt hinten oben an, mit Deckel 1,35 m hoch) | gold, holz, lack, leuchtend, stoff |
| <img src="previews/kisten_deckel.png" width="110" alt="kisten_deckel"> | **Kisten-Deckel**<br>`kisten_deckel` | 108 / 300 | 0,70 × 0,48 × 0,28<br>(Ursprung in der Scharnierachse hinten oben; dreht um X, die Vorderkante hebt sich (bis −110°)) | gold, holz |
| <img src="previews/chip_kasse.png" width="110" alt="chip_kasse"> | **Chip-Kasse**<br>`chip_kasse` | 888 / 1500 | 2,60 × 1,40 × 2,60<br>(Theke 1,10 m hoch, zwei Schalter im Gitter; innen zwei Kurstafeln (schild, UV 0–1)) | gold, holz, lack, leuchtend, schild, stein |
| <img src="previews/bar.png" width="110" alt="bar"> | **Bar**<br>`bar` | 1220 / 1500 | 3,40 × 2,15 × 2,50<br>(Theke 1,07 m hoch, Gäste auf der Seite −Y, Barkeeper zwischen Theke und Buffet) | glas, gold, holz, leder, leuchtend, stein |
| <img src="previews/kronleuchter.png" width="110" alt="kronleuchter"> | **Kronleuchter**<br>`kronleuchter` | 1000 / 1000 | 1,25 × 1,26 × 1,20<br>(hängt an einer Decke in 4,00 m Höhe) | glas, gold, leuchtend |
| <img src="previews/roter_teppich.png" width="110" alt="roter_teppich"> | **Roter Teppich mit Absperrung**<br>`roter_teppich` | 686 / 1000 | 1,86 × 6,00 × 1,00<br>(Teppich 1,2 × 6 m entlang Y, links und rechts je vier Pfosten mit Kordeln) | gold, stoff |
| <img src="previews/casino_schild.png" width="110" alt="casino_schild"> | **Leuchtreklame CASINO**<br>`casino_schild` | 1104 / 1500 | 5,82 × 0,52 × 2,19<br>(zum Aufstellen auf Dach oder Vordach, Füße nach hinten (+Y)) | gold, lack, leuchtend, metall |

### Welt 6: Fabrik und Wolkenkratzer (`models_welt6.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/fabrikhalle.png" width="110" alt="fabrikhalle"> | **Fabrikhallen-Stück**<br>`fabrikhalle` | 1497 / 1500 | 11,60 × 6,46 × 5,90<br>(Sheddach, Oberlichter nach +Y; Stirnseiten offen: Stücke im Abstand 11,60 m in X aneinanderreihen. Toröffnung 3,60 × 3,60 m, Gehtür vorne, Notausgang hinten) | beton, lack, leuchtend, metall |
| <img src="previews/fliessband_gerade.png" width="110" alt="fliessband_gerade"> | **Fließband gerade**<br>`fliessband_gerade` | 576 / 1000 | 0,95 × 2,00 × 0,95<br>(Bandoberkante 0,865 m, Band 0,60 m breit; Ein- und Auslauf an den Kanten y = ±1,00 bei x = 0) | lack, metall, plastik |
| <img src="previews/fliessband_kurve.png" width="110" alt="fliessband_kurve"> | **Fließband Kurve**<br>`fliessband_kurve` | 794 / 1000 | 2,00 × 2,00 × 1,00<br>(füllt ein 2 × 2-m-Feld: Einlauf an der Kante −Y bei x = 0, Auslauf an der Kante +X bei y = 0 (Mittellinie Radius 1 m um die Ecke +X/−Y); Bedienpult in der Ecke −X/+Y) | lack, metall, plastik |
| <img src="previews/roboterarm.png" width="110" alt="roboterarm"> | **Roboterarm: Sockel**<br>`roboterarm` | 353 / 400 | 0,90 × 0,90 × 0,45<br>(Rahmen für die Kette Drehteil (dreht um Z) → Oberarm (Schulter, um X) → Unterarm (Ellbogen, um X) → Greifer (Handgelenk, um X); alle Punkte in Ruhelage, zusammen 1,73 m hoch) | chrom, lack, metall, plastik |
| <img src="previews/roboterarm_drehteil.png" width="110" alt="roboterarm_drehteil"> | **Roboterarm: Drehteil**<br>`roboterarm_drehteil` | 398 / 400 | 0,65 × 0,54 × 0,55<br>(Ursprung Mitte Drehteller (0,45 m über dem Boden); dreht um Z und trägt die übrigen Teile) | lack, metall, plastik |
| <img src="previews/roboterarm_oberarm.png" width="110" alt="roboterarm_oberarm"> | **Roboterarm: Oberarm**<br>`roboterarm_oberarm` | 352 / 400 | 0,27 × 0,30 × 0,97<br>(Ursprung im Schultergelenk; dreht um X; in Ruhe senkrecht, Ellbogen 0,75 m darüber) | lack, metall, plastik |
| <img src="previews/roboterarm_unterarm.png" width="110" alt="roboterarm_unterarm"> | **Roboterarm: Unterarm**<br>`roboterarm_unterarm` | 330 / 400 | 0,32 × 1,06 × 0,24<br>(Ursprung im Ellbogen; dreht um X; in Ruhe waagrecht nach vorne (−Y), Handgelenk 0,72 m davor) | lack, metall, plastik |
| <img src="previews/roboterarm_greifer.png" width="110" alt="roboterarm_greifer"> | **Roboterarm: Greifer**<br>`roboterarm_greifer` | 262 / 300 | 0,19 × 0,15 × 0,42<br>(Ursprung im Handgelenk; dreht um X; zeigt in Ruhe nach unten, Fingerspitzen 0,36 m tiefer) | chrom, lack, metall, plastik |
| <img src="previews/gabelstapler.png" width="110" alt="gabelstapler"> | **Gabelstapler**<br>`gabelstapler` | 1491 / 1500 | 1,07 × 2,44 × 2,24<br>(Maße ohne Gabel (mit Gabel 3,46 m lang); steht auf eigenen Rädern, Gabel vorne (−Y)) | chrom, lack, leuchtend, metall, plastik |
| <img src="previews/gabelstapler_gabel.png" width="110" alt="gabelstapler_gabel"> | **Gabelstapler-Gabel**<br>`gabelstapler_gabel` | 268 / 300 | 0,96 × 1,01 × 1,25<br>(Ursprung Mitte Gabelrücken an der Unterkante (Gabeln liegen auf dem Boden); gleitet am Mast in Z, 0 … 1,90 m) | lack, metall, plastik |
| <img src="previews/palette.png" width="110" alt="palette"> | **Europalette**<br>`palette` | 314 / 400 | 1,20 × 0,80 × 0,14 | holz |
| <img src="previews/lkw.png" width="110" alt="lkw"> | **Lkw (ohne Räder)**<br>`lkw` | 1498 / 1500 | 2,96 × 10,12 × 3,50<br>(Maße der Karosserie allein, Breite über die Spiegel (Koffer 2,55 m). Sie schwebt 0,30 m über dem Boden, mit Rädern 3,80 m hoch. Räder: lkw_rad vorne links (+X), _2 vorne rechts, hinten Zwillingsreifen _3/_5 links, _4/_6 rechts. Kofferseiten sind Schild-Flächen (UV 0–1)) | glas, lack, leuchtend, plastik, schild |
| <img src="previews/lkw_rad.png" width="110" alt="lkw_rad"> | **Lkw-Rad**<br>`lkw_rad` | 288 / 300 | 0,32 × 1,02 × 1,02<br>(vorne einfach, hinten als Zwillingsreifen zweimal nebeneinander) | chrom, gummi, metall |
| <img src="previews/laderampe.png" width="110" alt="laderampe"> | **Laderampe**<br>`laderampe` | 480 / 1500 | 6,00 × 3,77 × 1,26<br>(Rampe 1,25 m hoch (Ladeboden); Lkw setzen von −Y an die Puffer zurück; Treppe rechts (+X)) | beton, lack, leuchtend, metall, plastik, schild |
| <img src="previews/hochhaus_eingang.png" width="110" alt="hochhaus_eingang"> | **Hochhaus: Eingang**<br>`hochhaus_eingang` | 990 / 1500 | 11,60 × 11,60 × 3,00<br>(Erdgeschoss; Eingangsnische 5,80 m breit und 2 m tief in der Mitte der Vorderseite) | lack, leuchtend, marmor, metall, pflanze, spiegel, stein |
| <img src="previews/hochhaus_etage.png" width="110" alt="hochhaus_etage"> | **Hochhaus: Etage**<br>`hochhaus_etage` | 440 / 1500 | 11,60 × 11,60 × 3,00<br>(beliebig oft stapeln (je 3 m)) | lack, leuchtend, metall, spiegel, stoff |
| <img src="previews/hochhaus_dach.png" width="110" alt="hochhaus_dach"> | **Hochhaus: Dach mit Landeplatz**<br>`hochhaus_dach` | 1020 / 1500 | 11,60 × 11,60 × 3,96<br>(Landeplatz 7,60 × 7,60 m auf 1,65 m Höhe; leeres Namensschild 8,40 × 1,20 m (schild, UV 0–1) an der Vorderkante, 1,75 … 2,95 m hoch) | beton, lack, leuchtend, metall, schild |

### Wohnen (`models_wohnen.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/wohnung_raum.png" width="110" alt="wohnung_raum"> | **Wohnung: Raum**<br>`wohnung_raum` | 1016 / 1500 | 5,24 × 4,12 × 2,82<br>(vorne offen; innen 5,00 × 4,00 m, 2,70 m hoch, Boden auf z = 0) | beton, glas, holz, leuchtend, plastik |
| <img src="previews/wohnung_fassade.png" width="110" alt="wohnung_fassade"> | **Wohnung: Fassade**<br>`wohnung_fassade` | 674 / 1500 | 8,00 × 9,15 × 3,00<br>(Geschoss zum Stapeln; Balkon steht 1,15 m vor) | beton, glas, leuchtend, pflanze, plastik |
| <img src="previews/loft_raum.png" width="110" alt="loft_raum"> | **Loft: Raum**<br>`loft_raum` | 1498 / 1500 | 8,24 × 6,12 × 4,12<br>(vorne offen; innen 8,00 × 6,00 m, 4,00 m hoch, Boden auf z = 0) | beton, glas, leuchtend, metall, stein |
| <img src="previews/loft_fassade.png" width="110" alt="loft_fassade"> | **Loft: Fassade**<br>`loft_fassade` | 604 / 1500 | 8,00 × 8,55 × 4,00<br>(Geschoss 4 m zum Stapeln) | beton, glas, leuchtend, metall, stein |
| <img src="previews/villa_raum.png" width="110" alt="villa_raum"> | **Villa: Raum**<br>`villa_raum` | 1500 / 1500 | 8,24 × 6,12 × 3,12<br>(vorne offen; innen 8,00 × 6,00 m, 3,00 m hoch, Boden auf z = 0) | glas, gold, holz, lack, leuchtend |
| <img src="previews/villa_fassade.png" width="110" alt="villa_fassade"> | **Villa: Fassade**<br>`villa_fassade` | 852 / 1500 | 11,60 × 9,00 × 5,80<br>(ganzes Haus: Erdgeschoss, Obergeschoss (links 0,8 m auskragend) und Flachdach) | beton, glas, holz, leuchtend, metall, pflanze |
| <img src="previews/sofa.png" width="110" alt="sofa"> | **Sofa**<br>`sofa` | 895 / 1000 | 2,21 × 0,96 × 0,87 | holz, leder, stoff |
| <img src="previews/bett.png" width="110" alt="bett"> | **Bett**<br>`bett` | 826 / 1000 | 1,80 × 2,11 × 1,00 | holz, stoff |
| <img src="previews/fernseher.png" width="110" alt="fernseher"> | **Flachbildfernseher**<br>`fernseher` | 122 / 1000 | 1,45 × 0,30 × 0,90 | leuchtend, metall, plastik |
| <img src="previews/kueche.png" width="110" alt="kueche"> | **Küchenzeile**<br>`kueche` | 786 / 1000 | 3,00 × 0,66 × 2,20<br>(Rückseite (+Y) an die Wand; Arbeitsplatte 0,90 m hoch) | holz, keramik, lack, leuchtend, metall, plastik |
| <img src="previews/pool.png" width="110" alt="pool"> | **Pool-Stück**<br>`pool` | 332 / 1500 | 4,00 × 4,00 × 2,23<br>(Rand auf z = 0,03, Wasser bei −0,12, Beckenboden bei −1,40; die Leiter reicht bis 0,82 hoch) | chrom, keramik, stein, wasser |
| <img src="previews/gartenzaun.png" width="110" alt="gartenzaun"> | **Gartenzaun**<br>`gartenzaun` | 160 / 400 | 4,00 × 0,10 × 1,02<br>(alle 4 m aneinanderreihen; Pfosten links und in der Mitte) | holz, metall |
| <img src="previews/villa_garage.png" width="110" alt="villa_garage"> | **Villa-Garage**<br>`villa_garage` | 474 / 1500 | 6,48 × 6,60 × 3,00<br>(innen 6,00 × 6,10 m, 2,65 m hoch, Toröffnung 5,10 × 2,30 m; das Tor dockt mit seiner Oberkante hinter dem Sturz an) | beton, glas, holz, leuchtend, metall |
| <img src="previews/villa_garagentor.png" width="110" alt="villa_garagentor"> | **Villa-Garagentor**<br>`villa_garagentor` | 354 / 400 | 5,32 × 0,12 × 2,33<br>(Ursprung = Oberkante, Mitte. Öffnen: um X um +90° drehen (unten schwenkt nach innen, +Y), dann liegt es waagrecht unter der Decke) | glas, lack, metall, plastik |
| <img src="previews/vitrine.png" width="110" alt="vitrine"> | **Vitrine**<br>`vitrine` | 226 / 1000 | 1,20 × 0,52 × 1,90<br>(drei Fächer für die Sammelobjekte: Böden (Oberkante) bei z = 0,30 / 0,81 / 1,32 m, lichte Höhe je 0,48 m, innen 1,12 × 0,40 m; Glastüren fest) | glas, gold, holz, leuchtend, stoff |
| <img src="previews/sammel_waffeleisen.png" width="110" alt="sammel_waffeleisen"> | **Sammelobjekt: goldenes Waffeleisen**<br>`sammel_waffeleisen` | 194 / 300 | 0,200 × 0,281 × 0,072 | gold, lack |
| <img src="previews/sammel_pokal.png" width="110" alt="sammel_pokal"> | **Sammelobjekt: Pokal**<br>`sammel_pokal` | 294 / 300 | 0,19 × 0,12 × 0,31 | gold, lack |
| <img src="previews/sammel_statue.png" width="110" alt="sammel_statue"> | **Sammelobjekt: Statue**<br>`sammel_statue` | 300 / 300 | 0,11 × 0,12 × 0,32 | gold, lack |
| <img src="previews/sammel_modellauto.png" width="110" alt="sammel_modellauto"> | **Sammelobjekt: Modellauto**<br>`sammel_modellauto` | 198 / 300 | 0,090 × 0,220 × 0,063 | chrom, glas, lack, plastik |
| <img src="previews/sammel_drucker.png" width="110" alt="sammel_drucker"> | **Sammelobjekt: goldener 3D-Drucker**<br>`sammel_drucker` | 288 / 300 | 0,20 × 0,20 × 0,26 | gold, lack |

### Fahrzeuge (`models_fahrzeuge.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/e_roller.png" width="110" alt="e_roller"> | **E-Roller (ohne Räder)**<br>`e_roller` | 706 / 1500 | 0,49 × 1,09 × 1,11<br>(Maße ohne Räder (Lenker bis Rücklicht); Trittbrett 0,14 m hoch, Lenker 1,16 m. roller_rad vorne, roller_rad_2 hinten; Lenker fest) | lack, leuchtend, metall, plastik |
| <img src="previews/roller_rad.png" width="110" alt="roller_rad"> | **Roller-Rad**<br>`roller_rad` | 294 / 300 | 0,050 × 0,216 × 0,216 | chrom, gummi, metall |
| <img src="previews/kleinwagen.png" width="110" alt="kleinwagen"> | **Kleinwagen (ohne Räder)**<br>`kleinwagen` | 980 / 1500 | 1,72 × 3,93 × 1,39<br>(Maße der Karosserie allein, Breite über die Spiegel, Höhe mit Antenne. Sie schwebt 0,24 m über dem Boden, mit Rädern 1,46 m hoch (Dach). Räder: pkw_rad vorne links (+X), _2 vorne rechts, _3 hinten links, _4 hinten rechts) | glas, lack, leuchtend, plastik, schild |
| <img src="previews/lieferwagen.png" width="110" alt="lieferwagen"> | **Lieferwagen (ohne Räder)**<br>`lieferwagen` | 1162 / 1500 | 2,12 × 5,39 × 2,20<br>(Maße des Aufbaus allein, Breite über die Spiegel (Wagen 1,90 m). Er schwebt 0,26 m über dem Boden, mit Rädern 2,46 m hoch. Schiebetür rechts (−X). Räder wie beim Kleinwagen (pkw_rad … pkw_rad_4)) | glas, lack, leuchtend, plastik |
| <img src="previews/sportwagen.png" width="110" alt="sportwagen"> | **Sportwagen (ohne Räder)**<br>`sportwagen` | 810 / 1500 | 2,00 × 4,61 × 1,04<br>(Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,15 m über dem Boden, mit Rädern 1,19 m hoch. Räder: sportwagen_rad vorne links (+X), _2 vorne rechts, _3 hinten links, _4 hinten rechts) | glas, lack, leuchtend, plastik, schild |
| <img src="previews/sportwagen_rad.png" width="110" alt="sportwagen_rad"> | **Sportwagen-Rad**<br>`sportwagen_rad` | 292 / 300 | 0,26 × 0,67 × 0,67 | chrom, gummi, metall |
| <img src="previews/limousine.png" width="110" alt="limousine"> | **Limousine (ohne Räder)**<br>`limousine` | 1052 / 1500 | 2,06 × 5,43 × 1,29<br>(Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,24 m über dem Boden, mit Rädern 1,48 m hoch (Dach). Räder wie beim Kleinwagen (pkw_rad … pkw_rad_4)) | chrom, glas, lack, leuchtend, schild |

### Stadt-Baukasten (`models_stadt.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/strasse_gerade.png" width="110" alt="strasse_gerade"> | **Straße gerade**<br>`strasse_gerade` | 51 / 600 | 4,00 × 4,00 × 0,15<br>(ein Fahrstreifen entlang Y, Asphalt bei z = 0, Rinne am Rand −X, halbe Mittellinie am Rand +X; zweispurig: zweites Stück um 180° gedreht daneben) | asphalt, beton, lack, stein |
| <img src="previews/strasse_kurve.png" width="110" alt="strasse_kurve"> | **Straße Kurve**<br>`strasse_kurve` | 182 / 600 | 4,00 × 4,00 × 0,30<br>(Außenecke einer zweispurigen Kurve (Feld 2 × 2): Bordstein im Viertelkreis um die Ecke +X+Y, außen Gehweg bis 0,15; innen strasse_kreuzung um 180° gedreht, daneben zwei strasse_gerade) | asphalt, beton, metall, stein |
| <img src="previews/strasse_kreuzung.png" width="110" alt="strasse_kreuzung"> | **Straße Kreuzung**<br>`strasse_kreuzung` | 56 / 600 | 4,00 × 4,00 × 0,15<br>(Asphaltfeld mit halber Mittellinie an +X und +Y; Kreuzung = 2 × 2 Stücke, Kanten +X/+Y zur Mitte; auch Innenecke der Kurve) | asphalt, beton, lack, metall |
| <img src="previews/gehweg.png" width="110" alt="gehweg"> | **Gehweg**<br>`gehweg` | 104 / 600 | 4,00 × 4,00 × 0,15<br>(Oberkante 0,15; Bordstein am Rand +X (zur Rinne der Straße)) | beton, metall, stein |
| <img src="previews/rasen.png" width="110" alt="rasen"> | **Rasen**<br>`rasen` | 158 / 600 | 4,00 × 4,00 × 0,23<br>(Oberkante 0,15 wie der Gehweg) | pflanze, stein |
| <img src="previews/baum_linde.png" width="110" alt="baum_linde"> | **Baum: Linde**<br>`baum_linde` | 372 / 400 | 3,79 × 3,56 × 5,78 | holz, pflanze |
| <img src="previews/baum_tanne.png" width="110" alt="baum_tanne"> | **Baum: Tanne**<br>`baum_tanne` | 192 / 400 | 2,66 × 2,73 × 5,80 | holz, pflanze |
| <img src="previews/baum_birke.png" width="110" alt="baum_birke"> | **Baum: Birke**<br>`baum_birke` | 400 / 400 | 2,68 × 2,69 × 5,80 | holz, pflanze |
| <img src="previews/hecke.png" width="110" alt="hecke"> | **Hecke**<br>`hecke` | 284 / 400 | 4,00 × 0,85 × 1,39 | holz, pflanze |
| <img src="previews/blumenbeet.png" width="110" alt="blumenbeet"> | **Blumenbeet**<br>`blumenbeet` | 366 / 400 | 3,60 × 3,60 × 0,52 | pflanze, stein |
| <img src="previews/statue.png" width="110" alt="statue"> | **Statue**<br>`statue` | 850 / 1000 | 1,60 × 1,60 × 4,42 | gold, lack, metall, stein |
| <img src="previews/kleines_haus.png" width="110" alt="kleines_haus"> | **Kleines Haus**<br>`kleines_haus` | 844 / 1500 | 7,28 × 7,51 × 5,80 | beton, glas, holz, keramik, lack, leuchtend |
| <img src="previews/kleiner_laden.png" width="110" alt="kleiner_laden"> | **Kleiner Laden**<br>`kleiner_laden` | 1312 / 1500 | 7,72 × 7,93 × 4,50 | beton, glas, holz, leuchtend, metall, stoff |

### Wetter und Jahreszeit (`models_stadt.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/pfuetze.png" width="110" alt="pfuetze"> | **Pfütze**<br>`pfuetze` | 94 / 300 | 1,559 × 1,071 × 0,004<br>(liegt flach auf dem Boden (Rand bei z = 0, Wasser 3 mm darüber)) | stein, wasser |
| <img src="previews/regenschirm.png" width="110" alt="regenschirm"> | **Regenschirm**<br>`regenschirm` | 222 / 300 | 1,00 × 1,00 × 0,95<br>(aufgespannt, Griff unten (Haken bei z 0 … 0,13); zum Halten die Hand bei z ≈ 0,15 an den Stock) | chrom, holz, metall, stoff |
| <img src="previews/lichterkette.png" width="110" alt="lichterkette"> | **Lichterkette**<br>`lichterkette` | 370 / 400 | 4,006 × 0,052 × 0,493<br>(zwei Bögen, Aufhängepunkte oben bei x = −2, 0, +2; Ursprung am tiefsten Punkt (das Spiel hängt sie in die gewünschte Höhe)) | leuchtend, plastik |
| <img src="previews/weihnachtsbaum.png" width="110" alt="weihnachtsbaum"> | **Weihnachtsbaum**<br>`weihnachtsbaum` | 1500 / 1500 | 3,12 × 3,15 × 5,80 | gold, holz, lack, leuchtend, pflanze |
| <img src="previews/schnee_waffelstand_1.png" width="110" alt="schnee_waffelstand_1"> | **Schneehaube Waffelstand 1**<br>`schnee_waffelstand_1` | 104 / 400 | 2,02 × 2,02 × 0,60<br>(Schnee auf dem Sonnenschirm; dockt an waffelstand_1 an, im Winter einblenden) | glas, stoff |
| <img src="previews/schnee_waffelstand_2.png" width="110" alt="schnee_waffelstand_2"> | **Schneehaube Waffelstand 2**<br>`schnee_waffelstand_2` | 196 / 400 | 2,62 × 1,94 × 0,81<br>(Schnee auf Satteldach und Schild, Eiszapfen; dockt an waffelstand_2 an) | glas, stoff |
| <img src="previews/schnee_waffelstand_3.png" width="110" alt="schnee_waffelstand_3"> | **Schneehaube Waffelstand 3**<br>`schnee_waffelstand_3` | 156 / 400 | 4,07 × 2,76 × 0,74<br>(Schnee auf Dach, Leuchtschrift und Vordach, Eiszapfen; dockt an waffelstand_3 an) | glas, stoff |
| <img src="previews/schnee_marktstand.png" width="110" alt="schnee_marktstand"> | **Schneehaube Marktstand**<br>`schnee_marktstand` | 108 / 400 | 2,56 × 1,88 × 0,53<br>(passt auf alle drei Deko-Stände (gleiches Gestell); dockt an marktstand_obst, _blumen, _fisch an) | glas, stoff |
| <img src="previews/schnee_kiosk.png" width="110" alt="schnee_kiosk"> | **Schneehaube Kiosk**<br>`schnee_kiosk` | 144 / 400 | 2,76 × 2,27 × 0,50<br>(Schnee auf Dach und Schild, Eiszapfen; dockt an kiosk an) | glas, stoff |
| <img src="previews/schnee_bushaltestelle.png" width="110" alt="schnee_bushaltestelle"> | **Schneehaube Bushaltestelle**<br>`schnee_bushaltestelle` | 144 / 400 | 4,28 × 1,57 × 0,33<br>(Schnee auf dem Dach und dem H-Schild, Eiszapfen; dockt an bushaltestelle an) | glas, stoff |
| <img src="previews/schnee_altbau.png" width="110" alt="schnee_altbau"> | **Schneehaube Altbau-Dach**<br>`schnee_altbau` | 344 / 400 | 8,00 × 8,30 × 4,93<br>(Schnee auf beiden Dachflächen, First, Gauben und Schornstein, Eiszapfen an der Rinne; dockt an altbau_dach an) | glas, stoff |
| <img src="previews/schnee_plattenbau.png" width="110" alt="schnee_plattenbau"> | **Schneehaube Plattenbau-Dach**<br>`schnee_plattenbau` | 228 / 400 | 10,86 × 10,09 × 1,48<br>(Schnee auf Dachfläche (an der Attika angeweht), Attika, Aufbau und Luke; dockt an plattenbau_dach an) | glas, stoff |

### Menschen: Spieler, Kunden, Personal (`models_menschen.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/spieler1_kopf.png" width="110" alt="spieler1_kopf"> | **Spieler, Stufe 1 – Kopf**<br>`spieler1_kopf` | 768 / 900 | 0,18 × 0,24 × 0,35 | haare, haut, keramik, plastik |
| <img src="previews/spieler1_rumpf.png" width="110" alt="spieler1_rumpf"> | **Spieler, Stufe 1 – Rumpf**<br>`spieler1_rumpf` | 827 / 900 | 0,36 × 0,28 × 0,72 | plastik, stoff |
| <img src="previews/spieler1_arm_l.png" width="110" alt="spieler1_arm_l"> | **Spieler, Stufe 1 – linker Arm**<br>`spieler1_arm_l` | 240 / 300 | 0,14 × 0,13 × 0,77 | haut, stoff |
| <img src="previews/spieler1_arm_r.png" width="110" alt="spieler1_arm_r"> | **Spieler, Stufe 1 – rechter Arm**<br>`spieler1_arm_r` | 240 / 300 | 0,14 × 0,13 × 0,77 | haut, stoff |
| <img src="previews/spieler1_bein_l.png" width="110" alt="spieler1_bein_l"> | **Spieler, Stufe 1 – linkes Bein**<br>`spieler1_bein_l` | 294 / 300 | 0,18 × 0,31 × 1,01 | gummi, stoff |
| <img src="previews/spieler1_bein_r.png" width="110" alt="spieler1_bein_r"> | **Spieler, Stufe 1 – rechtes Bein**<br>`spieler1_bein_r` | 294 / 300 | 0,18 × 0,31 × 1,01 | gummi, stoff |
| <img src="previews/spieler1_faust_l.png" width="110" alt="spieler1_faust_l"> | **Spieler, Stufe 1 – linker Faustarm**<br>`spieler1_faust_l` | 212 / 300 | 0,14 × 0,12 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt spieler1_arm_l an) | haut, stoff |
| <img src="previews/spieler1_faust_r.png" width="110" alt="spieler1_faust_r"> | **Spieler, Stufe 1 – rechter Faustarm**<br>`spieler1_faust_r` | 212 / 300 | 0,14 × 0,12 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt spieler1_arm_r an) | haut, stoff |
| <img src="previews/spieler1_ich_l.png" width="110" alt="spieler1_ich_l"> | **Spieler, Stufe 1 – linker Ich-Arm**<br>`spieler1_ich_l` | 772 / 1200 | 0,15 × 0,13 × 0,78<br>(Ich-Perspektive: einzelne Finger mit drei Gliedern, Bündchen am Ärmel; offene Hand, gestreckt in Ruhehaltung, dockt am Punkt spieler1_arm_l an) | haut, stoff |
| <img src="previews/spieler1_ich_r.png" width="110" alt="spieler1_ich_r"> | **Spieler, Stufe 1 – rechter Ich-Arm**<br>`spieler1_ich_r` | 772 / 1200 | 0,15 × 0,13 × 0,78<br>(Ich-Perspektive: einzelne Finger mit drei Gliedern, Bündchen am Ärmel; offene Hand, gestreckt in Ruhehaltung, dockt am Punkt spieler1_arm_r an) | haut, stoff |
| <img src="previews/spieler1_ich_faust_l.png" width="110" alt="spieler1_ich_faust_l"> | **Spieler, Stufe 1 – linker Ich-Arm, Faust**<br>`spieler1_ich_faust_l` | 792 / 1200 | 0,15 × 0,12 × 0,71<br>(Ich-Perspektive: einzelne Finger mit drei Gliedern, Bündchen am Ärmel; Faust um einen 3-cm-Griff entlang Y, gestreckt in Ruhehaltung, dockt am Punkt spieler1_arm_l an) | haut, stoff |
| <img src="previews/spieler1_ich_faust_r.png" width="110" alt="spieler1_ich_faust_r"> | **Spieler, Stufe 1 – rechter Ich-Arm, Faust**<br>`spieler1_ich_faust_r` | 792 / 1200 | 0,15 × 0,12 × 0,71<br>(Ich-Perspektive: einzelne Finger mit drei Gliedern, Bündchen am Ärmel; Faust um einen 3-cm-Griff entlang Y, gestreckt in Ruhehaltung, dockt am Punkt spieler1_arm_r an) | haut, stoff |
| <img src="previews/spieler2_kopf.png" width="110" alt="spieler2_kopf"> | **Spieler, Stufe 2 – Kopf**<br>`spieler2_kopf` | 768 / 900 | 0,17 × 0,23 × 0,34 | haare, haut, keramik, plastik |
| <img src="previews/spieler2_rumpf.png" width="110" alt="spieler2_rumpf"> | **Spieler, Stufe 2 – Rumpf**<br>`spieler2_rumpf` | 666 / 900 | 0,34 × 0,25 × 0,71 | plastik, stoff |
| <img src="previews/spieler2_arm_l.png" width="110" alt="spieler2_arm_l"> | **Spieler, Stufe 2 – linker Arm**<br>`spieler2_arm_l` | 256 / 300 | 0,12 × 0,12 × 0,77 | haut, stoff |
| <img src="previews/spieler2_arm_r.png" width="110" alt="spieler2_arm_r"> | **Spieler, Stufe 2 – rechter Arm**<br>`spieler2_arm_r` | 256 / 300 | 0,12 × 0,12 × 0,77 | haut, stoff |
| <img src="previews/spieler2_bein_l.png" width="110" alt="spieler2_bein_l"> | **Spieler, Stufe 2 – linkes Bein**<br>`spieler2_bein_l` | 278 / 300 | 0,17 × 0,31 × 1,01 | gummi, stoff |
| <img src="previews/spieler2_bein_r.png" width="110" alt="spieler2_bein_r"> | **Spieler, Stufe 2 – rechtes Bein**<br>`spieler2_bein_r` | 278 / 300 | 0,17 × 0,31 × 1,01 | gummi, stoff |
| <img src="previews/spieler2_faust_l.png" width="110" alt="spieler2_faust_l"> | **Spieler, Stufe 2 – linker Faustarm**<br>`spieler2_faust_l` | 228 / 300 | 0,12 × 0,11 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt spieler2_arm_l an) | haut, stoff |
| <img src="previews/spieler2_faust_r.png" width="110" alt="spieler2_faust_r"> | **Spieler, Stufe 2 – rechter Faustarm**<br>`spieler2_faust_r` | 228 / 300 | 0,12 × 0,11 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt spieler2_arm_r an) | haut, stoff |
| <img src="previews/spieler3_kopf.png" width="110" alt="spieler3_kopf"> | **Spieler, Stufe 3 – Kopf**<br>`spieler3_kopf` | 768 / 900 | 0,18 × 0,24 × 0,35 | haare, haut, keramik, plastik |
| <img src="previews/spieler3_rumpf.png" width="110" alt="spieler3_rumpf"> | **Spieler, Stufe 3 – Rumpf**<br>`spieler3_rumpf` | 737 / 900 | 0,35 × 0,25 × 0,72 | leder, plastik, stoff |
| <img src="previews/spieler3_arm_l.png" width="110" alt="spieler3_arm_l"> | **Spieler, Stufe 3 – linker Arm**<br>`spieler3_arm_l` | 240 / 300 | 0,14 × 0,12 × 0,78 | haut, stoff |
| <img src="previews/spieler3_arm_r.png" width="110" alt="spieler3_arm_r"> | **Spieler, Stufe 3 – rechter Arm**<br>`spieler3_arm_r` | 240 / 300 | 0,14 × 0,12 × 0,78 | haut, stoff |
| <img src="previews/spieler3_bein_l.png" width="110" alt="spieler3_bein_l"> | **Spieler, Stufe 3 – linkes Bein**<br>`spieler3_bein_l` | 278 / 300 | 0,17 × 0,31 × 1,01 | gummi, leder, stoff |
| <img src="previews/spieler3_bein_r.png" width="110" alt="spieler3_bein_r"> | **Spieler, Stufe 3 – rechtes Bein**<br>`spieler3_bein_r` | 278 / 300 | 0,17 × 0,31 × 1,01 | gummi, leder, stoff |
| <img src="previews/spieler3_faust_l.png" width="110" alt="spieler3_faust_l"> | **Spieler, Stufe 3 – linker Faustarm**<br>`spieler3_faust_l` | 212 / 300 | 0,14 × 0,11 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt spieler3_arm_l an) | haut, stoff |
| <img src="previews/spieler3_faust_r.png" width="110" alt="spieler3_faust_r"> | **Spieler, Stufe 3 – rechter Faustarm**<br>`spieler3_faust_r` | 212 / 300 | 0,14 × 0,11 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt spieler3_arm_r an) | haut, stoff |
| <img src="previews/spieler4_kopf.png" width="110" alt="spieler4_kopf"> | **Spieler, Stufe 4 – Kopf**<br>`spieler4_kopf` | 838 / 900 | 0,17 × 0,24 × 0,34 | glas, haare, haut, keramik, plastik |
| <img src="previews/spieler4_rumpf.png" width="110" alt="spieler4_rumpf"> | **Spieler, Stufe 4 – Rumpf**<br>`spieler4_rumpf` | 865 / 900 | 0,37 × 0,27 × 0,72 | plastik, stoff |
| <img src="previews/spieler4_arm_l.png" width="110" alt="spieler4_arm_l"> | **Spieler, Stufe 4 – linker Arm**<br>`spieler4_arm_l` | 300 / 300 | 0,14 × 0,13 × 0,78 | gold, haut, stoff |
| <img src="previews/spieler4_arm_r.png" width="110" alt="spieler4_arm_r"> | **Spieler, Stufe 4 – rechter Arm**<br>`spieler4_arm_r` | 272 / 300 | 0,14 × 0,13 × 0,78 | haut, stoff |
| <img src="previews/spieler4_bein_l.png" width="110" alt="spieler4_bein_l"> | **Spieler, Stufe 4 – linkes Bein**<br>`spieler4_bein_l` | 278 / 300 | 0,17 × 0,31 × 1,01 | gummi, leder, stoff |
| <img src="previews/spieler4_bein_r.png" width="110" alt="spieler4_bein_r"> | **Spieler, Stufe 4 – rechtes Bein**<br>`spieler4_bein_r` | 278 / 300 | 0,17 × 0,31 × 1,01 | gummi, leder, stoff |
| <img src="previews/spieler4_faust_l.png" width="110" alt="spieler4_faust_l"> | **Spieler, Stufe 4 – linker Faustarm**<br>`spieler4_faust_l` | 272 / 300 | 0,14 × 0,12 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt spieler4_arm_l an) | gold, haut, stoff |
| <img src="previews/spieler4_faust_r.png" width="110" alt="spieler4_faust_r"> | **Spieler, Stufe 4 – rechter Faustarm**<br>`spieler4_faust_r` | 244 / 300 | 0,14 × 0,12 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt spieler4_arm_r an) | haut, stoff |
| <img src="previews/kunde_normal_kopf.png" width="110" alt="kunde_normal_kopf"> | **Kunde – Kopf**<br>`kunde_normal_kopf` | 768 / 900 | 0,17 × 0,23 × 0,34 | haare, haut, keramik, plastik |
| <img src="previews/kunde_normal_rumpf.png" width="110" alt="kunde_normal_rumpf"> | **Kunde – Rumpf**<br>`kunde_normal_rumpf` | 600 / 900 | 0,34 × 0,25 × 0,68 | stoff |
| <img src="previews/kunde_normal_arm_l.png" width="110" alt="kunde_normal_arm_l"> | **Kunde – linker Arm**<br>`kunde_normal_arm_l` | 256 / 300 | 0,12 × 0,12 × 0,77 | haut, stoff |
| <img src="previews/kunde_normal_arm_r.png" width="110" alt="kunde_normal_arm_r"> | **Kunde – rechter Arm**<br>`kunde_normal_arm_r` | 256 / 300 | 0,12 × 0,12 × 0,77 | haut, stoff |
| <img src="previews/kunde_normal_bein_l.png" width="110" alt="kunde_normal_bein_l"> | **Kunde – linkes Bein**<br>`kunde_normal_bein_l` | 278 / 300 | 0,17 × 0,31 × 1,00 | gummi, stoff |
| <img src="previews/kunde_normal_bein_r.png" width="110" alt="kunde_normal_bein_r"> | **Kunde – rechtes Bein**<br>`kunde_normal_bein_r` | 278 / 300 | 0,17 × 0,31 × 1,00 | gummi, stoff |
| <img src="previews/kunde_normal_faust_l.png" width="110" alt="kunde_normal_faust_l"> | **Kunde – linker Faustarm**<br>`kunde_normal_faust_l` | 228 / 300 | 0,12 × 0,11 × 0,71<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_normal_arm_l an) | haut, stoff |
| <img src="previews/kunde_normal_faust_r.png" width="110" alt="kunde_normal_faust_r"> | **Kunde – rechter Faustarm**<br>`kunde_normal_faust_r` | 228 / 300 | 0,12 × 0,11 × 0,71<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_normal_arm_r an) | haut, stoff |
| <img src="previews/kunde_eilig_kopf.png" width="110" alt="kunde_eilig_kopf"> | **Kunde – Kopf**<br>`kunde_eilig_kopf` | 768 / 900 | 0,18 × 0,24 × 0,35 | haare, haut, keramik, plastik |
| <img src="previews/kunde_eilig_rumpf.png" width="110" alt="kunde_eilig_rumpf"> | **Kunde – Rumpf**<br>`kunde_eilig_rumpf` | 858 / 900 | 0,37 × 0,27 × 0,73 | stoff |
| <img src="previews/kunde_eilig_arm_l.png" width="110" alt="kunde_eilig_arm_l"> | **Kunde – linker Arm**<br>`kunde_eilig_arm_l` | 226 / 300 | 0,14 × 0,50 × 0,47 | haut, leuchtend, plastik, stoff |
| <img src="previews/kunde_eilig_arm_r.png" width="110" alt="kunde_eilig_arm_r"> | **Kunde – rechter Arm**<br>`kunde_eilig_arm_r` | 298 / 300 | 0,18 × 0,41 × 1,04 | haut, leder, metall, stoff |
| <img src="previews/kunde_eilig_bein_l.png" width="110" alt="kunde_eilig_bein_l"> | **Kunde – linkes Bein**<br>`kunde_eilig_bein_l` | 278 / 300 | 0,17 × 0,32 × 1,02 | gummi, leder, stoff |
| <img src="previews/kunde_eilig_bein_r.png" width="110" alt="kunde_eilig_bein_r"> | **Kunde – rechtes Bein**<br>`kunde_eilig_bein_r` | 278 / 300 | 0,17 × 0,32 × 1,02 | gummi, leder, stoff |
| <img src="previews/kunde_eilig_faust_l.png" width="110" alt="kunde_eilig_faust_l"> | **Kunde – linker Faustarm**<br>`kunde_eilig_faust_l` | 212 / 300 | 0,15 × 0,12 × 0,73<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_eilig_arm_l an) | haut, stoff |
| <img src="previews/kunde_eilig_faust_r.png" width="110" alt="kunde_eilig_faust_r"> | **Kunde – rechter Faustarm**<br>`kunde_eilig_faust_r` | 212 / 300 | 0,15 × 0,12 × 0,73<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_eilig_arm_r an) | haut, stoff |
| <img src="previews/kunde_vip_kopf.png" width="110" alt="kunde_vip_kopf"> | **Kundin – Kopf**<br>`kunde_vip_kopf` | 796 / 900 | 0,18 × 0,24 × 0,36 | haare, haut, keramik, plastik |
| <img src="previews/kunde_vip_rumpf.png" width="110" alt="kunde_vip_rumpf"> | **Kundin – Rumpf**<br>`kunde_vip_rumpf` | 812 / 900 | 0,41 × 0,31 × 0,70 | gold, stoff |
| <img src="previews/kunde_vip_arm_l.png" width="110" alt="kunde_vip_arm_l"> | **Kundin – linker Arm**<br>`kunde_vip_arm_l` | 240 / 300 | 0,15 × 0,13 × 0,73 | haut, stoff |
| <img src="previews/kunde_vip_arm_r.png" width="110" alt="kunde_vip_arm_r"> | **Kundin – rechter Arm**<br>`kunde_vip_arm_r` | 240 / 300 | 0,15 × 0,13 × 0,73 | haut, stoff |
| <img src="previews/kunde_vip_bein_l.png" width="110" alt="kunde_vip_bein_l"> | **Kundin – linkes Bein**<br>`kunde_vip_bein_l` | 278 / 300 | 0,17 × 0,29 × 1,00 | gummi, leder, stoff |
| <img src="previews/kunde_vip_bein_r.png" width="110" alt="kunde_vip_bein_r"> | **Kundin – rechtes Bein**<br>`kunde_vip_bein_r` | 278 / 300 | 0,17 × 0,29 × 1,00 | gummi, leder, stoff |
| <img src="previews/kunde_vip_faust_l.png" width="110" alt="kunde_vip_faust_l"> | **Kundin – linker Faustarm**<br>`kunde_vip_faust_l` | 212 / 300 | 0,15 × 0,13 × 0,68<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_vip_arm_l an) | haut, stoff |
| <img src="previews/kunde_vip_faust_r.png" width="110" alt="kunde_vip_faust_r"> | **Kundin – rechter Faustarm**<br>`kunde_vip_faust_r` | 212 / 300 | 0,15 × 0,13 × 0,68<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_vip_arm_r an) | haut, stoff |
| <img src="previews/kunde_kritiker_kopf.png" width="110" alt="kunde_kritiker_kopf"> | **Kunde – Kopf**<br>`kunde_kritiker_kopf` | 898 / 900 | 0,17 × 0,23 × 0,34 | haare, haut, keramik, plastik |
| <img src="previews/kunde_kritiker_rumpf.png" width="110" alt="kunde_kritiker_rumpf"> | **Kunde – Rumpf**<br>`kunde_kritiker_rumpf` | 824 / 900 | 0,36 × 0,27 × 0,71 | stoff |
| <img src="previews/kunde_kritiker_arm_l.png" width="110" alt="kunde_kritiker_arm_l"> | **Kunde – linker Arm**<br>`kunde_kritiker_arm_l` | 236 / 300 | 0,13 × 0,51 × 0,50 | haut, leder, plastik, stoff |
| <img src="previews/kunde_kritiker_arm_r.png" width="110" alt="kunde_kritiker_arm_r"> | **Kunde – rechter Arm**<br>`kunde_kritiker_arm_r` | 240 / 300 | 0,14 × 0,13 × 0,77 | haut, stoff |
| <img src="previews/kunde_kritiker_bein_l.png" width="110" alt="kunde_kritiker_bein_l"> | **Kunde – linkes Bein**<br>`kunde_kritiker_bein_l` | 278 / 300 | 0,17 × 0,31 × 1,00 | gummi, leder, stoff |
| <img src="previews/kunde_kritiker_bein_r.png" width="110" alt="kunde_kritiker_bein_r"> | **Kunde – rechtes Bein**<br>`kunde_kritiker_bein_r` | 278 / 300 | 0,17 × 0,31 × 1,00 | gummi, leder, stoff |
| <img src="previews/kunde_kritiker_faust_l.png" width="110" alt="kunde_kritiker_faust_l"> | **Kunde – linker Faustarm**<br>`kunde_kritiker_faust_l` | 212 / 300 | 0,14 × 0,12 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_kritiker_arm_l an) | haut, stoff |
| <img src="previews/kunde_kritiker_faust_r.png" width="110" alt="kunde_kritiker_faust_r"> | **Kunde – rechter Faustarm**<br>`kunde_kritiker_faust_r` | 212 / 300 | 0,14 × 0,12 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_kritiker_arm_r an) | haut, stoff |
| <img src="previews/kunde_kind_kopf.png" width="110" alt="kunde_kind_kopf"> | **Kunde – Kopf**<br>`kunde_kind_kopf` | 768 / 900 | 0,17 × 0,22 × 0,30 | haare, haut, keramik, plastik |
| <img src="previews/kunde_kind_rumpf.png" width="110" alt="kunde_kind_rumpf"> | **Kunde – Rumpf**<br>`kunde_kind_rumpf` | 568 / 900 | 0,25 × 0,17 × 0,49 | stoff |
| <img src="previews/kunde_kind_arm_l.png" width="110" alt="kunde_kind_arm_l"> | **Kunde – linker Arm**<br>`kunde_kind_arm_l` | 256 / 300 | 0,083 × 0,088 × 0,557 | haut, stoff |
| <img src="previews/kunde_kind_arm_r.png" width="110" alt="kunde_kind_arm_r"> | **Kunde – rechter Arm**<br>`kunde_kind_arm_r` | 256 / 300 | 0,083 × 0,088 × 0,557 | haut, stoff |
| <img src="previews/kunde_kind_bein_l.png" width="110" alt="kunde_kind_bein_l"> | **Kunde – linkes Bein**<br>`kunde_kind_bein_l` | 290 / 300 | 0,13 × 0,22 × 0,70 | gummi, haut, stoff |
| <img src="previews/kunde_kind_bein_r.png" width="110" alt="kunde_kind_bein_r"> | **Kunde – rechtes Bein**<br>`kunde_kind_bein_r` | 290 / 300 | 0,13 × 0,22 × 0,70 | gummi, haut, stoff |
| <img src="previews/kunde_kind_faust_l.png" width="110" alt="kunde_kind_faust_l"> | **Kunde – linker Faustarm**<br>`kunde_kind_faust_l` | 228 / 300 | 0,083 × 0,079 × 0,516<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_kind_arm_l an) | haut, stoff |
| <img src="previews/kunde_kind_faust_r.png" width="110" alt="kunde_kind_faust_r"> | **Kunde – rechter Faustarm**<br>`kunde_kind_faust_r` | 228 / 300 | 0,083 × 0,079 × 0,516<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_kind_arm_r an) | haut, stoff |
| <img src="previews/kunde_rentner_kopf.png" width="110" alt="kunde_rentner_kopf"> | **Kunde – Kopf**<br>`kunde_rentner_kopf` | 798 / 900 | 0,17 × 0,23 × 0,31 | haare, haut, keramik, metall, plastik |
| <img src="previews/kunde_rentner_rumpf.png" width="110" alt="kunde_rentner_rumpf"> | **Kunde – Rumpf**<br>`kunde_rentner_rumpf` | 685 / 900 | 0,35 × 0,31 × 0,69 | plastik, stoff |
| <img src="previews/kunde_rentner_arm_l.png" width="110" alt="kunde_rentner_arm_l"> | **Kunde – linker Arm**<br>`kunde_rentner_arm_l` | 240 / 300 | 0,14 × 0,12 × 0,75 | haut, stoff |
| <img src="previews/kunde_rentner_arm_r.png" width="110" alt="kunde_rentner_arm_r"> | **Kunde – rechter Arm**<br>`kunde_rentner_arm_r` | 276 / 300 | 0,33 × 0,74 × 0,90 | haut, leder, metall, stoff |
| <img src="previews/kunde_rentner_bein_l.png" width="110" alt="kunde_rentner_bein_l"> | **Kunde – linkes Bein**<br>`kunde_rentner_bein_l` | 278 / 300 | 0,17 × 0,30 × 0,97 | gummi, leder, stoff |
| <img src="previews/kunde_rentner_bein_r.png" width="110" alt="kunde_rentner_bein_r"> | **Kunde – rechtes Bein**<br>`kunde_rentner_bein_r` | 278 / 300 | 0,17 × 0,30 × 0,97 | gummi, leder, stoff |
| <img src="previews/kunde_rentner_faust_l.png" width="110" alt="kunde_rentner_faust_l"> | **Kunde – linker Faustarm**<br>`kunde_rentner_faust_l` | 212 / 300 | 0,14 × 0,11 × 0,69<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_rentner_arm_l an) | haut, stoff |
| <img src="previews/kunde_rentner_faust_r.png" width="110" alt="kunde_rentner_faust_r"> | **Kunde – rechter Faustarm**<br>`kunde_rentner_faust_r` | 212 / 300 | 0,14 × 0,11 × 0,69<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kunde_rentner_arm_r an) | haut, stoff |
| <img src="previews/verkaeufer_kopf.png" width="110" alt="verkaeufer_kopf"> | **Mitarbeiter – Kopf**<br>`verkaeufer_kopf` | 824 / 900 | 0,18 × 0,30 × 0,34 | haare, haut, keramik, plastik, stoff |
| <img src="previews/verkaeufer_rumpf.png" width="110" alt="verkaeufer_rumpf"> | **Mitarbeiter – Rumpf**<br>`verkaeufer_rumpf` | 826 / 900 | 0,35 × 0,26 × 0,89 | stoff |
| <img src="previews/verkaeufer_arm_l.png" width="110" alt="verkaeufer_arm_l"> | **Mitarbeiter – linker Arm**<br>`verkaeufer_arm_l` | 256 / 300 | 0,12 × 0,12 × 0,78 | haut, stoff |
| <img src="previews/verkaeufer_arm_r.png" width="110" alt="verkaeufer_arm_r"> | **Mitarbeiter – rechter Arm**<br>`verkaeufer_arm_r` | 256 / 300 | 0,12 × 0,12 × 0,78 | haut, stoff |
| <img src="previews/verkaeufer_bein_l.png" width="110" alt="verkaeufer_bein_l"> | **Mitarbeiter – linkes Bein**<br>`verkaeufer_bein_l` | 278 / 300 | 0,17 × 0,31 × 1,02 | gummi, stoff |
| <img src="previews/verkaeufer_bein_r.png" width="110" alt="verkaeufer_bein_r"> | **Mitarbeiter – rechtes Bein**<br>`verkaeufer_bein_r` | 278 / 300 | 0,17 × 0,31 × 1,02 | gummi, stoff |
| <img src="previews/verkaeufer_faust_l.png" width="110" alt="verkaeufer_faust_l"> | **Mitarbeiter – linker Faustarm**<br>`verkaeufer_faust_l` | 228 / 300 | 0,12 × 0,11 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt verkaeufer_arm_l an) | haut, stoff |
| <img src="previews/verkaeufer_faust_r.png" width="110" alt="verkaeufer_faust_r"> | **Mitarbeiter – rechter Faustarm**<br>`verkaeufer_faust_r` | 228 / 300 | 0,12 × 0,11 × 0,72<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt verkaeufer_arm_r an) | haut, stoff |
| <img src="previews/buero_kopf.png" width="110" alt="buero_kopf"> | **Mitarbeiter – Kopf**<br>`buero_kopf` | 768 / 900 | 0,18 × 0,24 × 0,35 | haare, haut, keramik, plastik |
| <img src="previews/buero_rumpf.png" width="110" alt="buero_rumpf"> | **Mitarbeiter – Rumpf**<br>`buero_rumpf` | 685 / 900 | 0,35 × 0,25 × 0,73 | leder, stoff |
| <img src="previews/buero_arm_l.png" width="110" alt="buero_arm_l"> | **Mitarbeiter – linker Arm**<br>`buero_arm_l` | 272 / 300 | 0,14 × 0,13 × 0,79 | haut, stoff |
| <img src="previews/buero_arm_r.png" width="110" alt="buero_arm_r"> | **Mitarbeiter – rechter Arm**<br>`buero_arm_r` | 272 / 300 | 0,14 × 0,13 × 0,79 | haut, stoff |
| <img src="previews/buero_bein_l.png" width="110" alt="buero_bein_l"> | **Mitarbeiter – linkes Bein**<br>`buero_bein_l` | 278 / 300 | 0,17 × 0,32 × 1,02 | gummi, leder, stoff |
| <img src="previews/buero_bein_r.png" width="110" alt="buero_bein_r"> | **Mitarbeiter – rechtes Bein**<br>`buero_bein_r` | 278 / 300 | 0,17 × 0,32 × 1,02 | gummi, leder, stoff |
| <img src="previews/buero_faust_l.png" width="110" alt="buero_faust_l"> | **Mitarbeiter – linker Faustarm**<br>`buero_faust_l` | 244 / 300 | 0,14 × 0,12 × 0,73<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt buero_arm_l an) | haut, stoff |
| <img src="previews/buero_faust_r.png" width="110" alt="buero_faust_r"> | **Mitarbeiter – rechter Faustarm**<br>`buero_faust_r` | 244 / 300 | 0,14 × 0,12 × 0,73<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt buero_arm_r an) | haut, stoff |

Figuren zusammen (Summe der Teile, Grenze 3.000):

- `spieler1` – Spieler, Stufe 1: Hoodie mit Loch, Jogginghose, alte Turnschuhe: 2.663 Dreiecke (Grenze 3.000)
- `spieler2` – Spieler, Stufe 2: saubere Freizeitkleidung: 2.502 Dreiecke (Grenze 3.000)
- `spieler3` – Spieler, Stufe 3: Hemd mit Weste: 2.541 Dreiecke (Grenze 3.000)
- `spieler4` – Spieler, Stufe 4: Anzug, Uhr, Sonnenbrille: 2.831 Dreiecke (Grenze 3.000)
- `kunde_normal` – Kunde: normal: 2.436 Dreiecke (Grenze 3.000)
- `kunde_eilig` – Kunde: eilig, mit Aktentasche und Handy: 2.706 Dreiecke (Grenze 3.000)
- `kunde_vip` – Kundin: VIP mit Pelzmantel und Goldkette: 2.644 Dreiecke (Grenze 3.000)
- `kunde_kritiker` – Kunde: Restaurantkritiker mit Notizblock und Brille: 2.754 Dreiecke (Grenze 3.000)
- `kunde_kind` – Kunde: Kind: 2.428 Dreiecke (Grenze 3.000)
- `kunde_rentner` – Kunde: Rentner, leicht gebeugt, Strickjacke, Hundeleine: 2.555 Dreiecke (Grenze 3.000)
- `verkaeufer` – Mitarbeiter: Verkäufer mit Schürze und Cap: 2.718 Dreiecke (Grenze 3.000)
- `buero` – Mitarbeiter: Büroangestellter: 2.553 Dreiecke (Grenze 3.000)

### Menschen: Personal und Passanten (`models_menschen_2.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/arbeiter_kopf.png" width="110" alt="arbeiter_kopf"> | **Mitarbeiter – Kopf**<br>`arbeiter_kopf` | 888 / 900 | 0,29 × 0,35 × 0,39 | haare, haut, keramik, plastik |
| <img src="previews/arbeiter_rumpf.png" width="110" alt="arbeiter_rumpf"> | **Mitarbeiter – Rumpf**<br>`arbeiter_rumpf` | 800 / 900 | 0,38 × 0,26 × 0,73 | leder, plastik, stoff |
| <img src="previews/arbeiter_arm_l.png" width="110" alt="arbeiter_arm_l"> | **Mitarbeiter – linker Arm**<br>`arbeiter_arm_l` | 272 / 300 | 0,15 × 0,13 × 0,79 | haut, stoff |
| <img src="previews/arbeiter_arm_r.png" width="110" alt="arbeiter_arm_r"> | **Mitarbeiter – rechter Arm**<br>`arbeiter_arm_r` | 272 / 300 | 0,15 × 0,13 × 0,79 | haut, stoff |
| <img src="previews/arbeiter_bein_l.png" width="110" alt="arbeiter_bein_l"> | **Mitarbeiter – linkes Bein**<br>`arbeiter_bein_l` | 298 / 300 | 0,18 × 0,32 × 1,04 | gummi, leder, stoff |
| <img src="previews/arbeiter_bein_r.png" width="110" alt="arbeiter_bein_r"> | **Mitarbeiter – rechtes Bein**<br>`arbeiter_bein_r` | 298 / 300 | 0,18 × 0,32 × 1,04 | gummi, leder, stoff |
| <img src="previews/arbeiter_faust_l.png" width="110" alt="arbeiter_faust_l"> | **Mitarbeiter – linker Faustarm**<br>`arbeiter_faust_l` | 244 / 300 | 0,15 × 0,13 × 0,73<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt arbeiter_arm_l an) | haut, stoff |
| <img src="previews/arbeiter_faust_r.png" width="110" alt="arbeiter_faust_r"> | **Mitarbeiter – rechter Faustarm**<br>`arbeiter_faust_r` | 244 / 300 | 0,15 × 0,13 × 0,73<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt arbeiter_arm_r an) | haut, stoff |
| <img src="previews/croupier_kopf.png" width="110" alt="croupier_kopf"> | **Mitarbeiterin – Kopf**<br>`croupier_kopf` | 758 / 900 | 0,16 × 0,25 × 0,35 | haare, haut, keramik, plastik |
| <img src="previews/croupier_rumpf.png" width="110" alt="croupier_rumpf"> | **Mitarbeiterin – Rumpf**<br>`croupier_rumpf` | 737 / 900 | 0,36 × 0,27 × 0,69 | gold, stoff |
| <img src="previews/croupier_arm_l.png" width="110" alt="croupier_arm_l"> | **Mitarbeiterin – linker Arm**<br>`croupier_arm_l` | 240 / 300 | 0,12 × 0,11 × 0,73 | haut, stoff |
| <img src="previews/croupier_arm_r.png" width="110" alt="croupier_arm_r"> | **Mitarbeiterin – rechter Arm**<br>`croupier_arm_r` | 240 / 300 | 0,12 × 0,11 × 0,73 | haut, stoff |
| <img src="previews/croupier_bein_l.png" width="110" alt="croupier_bein_l"> | **Mitarbeiterin – linkes Bein**<br>`croupier_bein_l` | 278 / 300 | 0,17 × 0,29 × 0,98 | gummi, leder, stoff |
| <img src="previews/croupier_bein_r.png" width="110" alt="croupier_bein_r"> | **Mitarbeiterin – rechtes Bein**<br>`croupier_bein_r` | 278 / 300 | 0,17 × 0,29 × 0,98 | gummi, leder, stoff |
| <img src="previews/croupier_faust_l.png" width="110" alt="croupier_faust_l"> | **Mitarbeiterin – linker Faustarm**<br>`croupier_faust_l` | 212 / 300 | 0,123 × 0,098 × 0,679<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt croupier_arm_l an) | haut, stoff |
| <img src="previews/croupier_faust_r.png" width="110" alt="croupier_faust_r"> | **Mitarbeiterin – rechter Faustarm**<br>`croupier_faust_r` | 212 / 300 | 0,123 × 0,098 × 0,679<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt croupier_arm_r an) | haut, stoff |
| <img src="previews/tuersteher_kopf.png" width="110" alt="tuersteher_kopf"> | **Türsteher – Kopf**<br>`tuersteher_kopf` | 632 / 900 | 0,20 × 0,24 × 0,35 | haare, haut, keramik, plastik |
| <img src="previews/tuersteher_rumpf.png" width="110" alt="tuersteher_rumpf"> | **Türsteher – Rumpf**<br>`tuersteher_rumpf` | 861 / 900 | 0,45 × 0,30 × 0,78 | plastik, stoff |
| <img src="previews/tuersteher_arm_l.png" width="110" alt="tuersteher_arm_l"> | **Türsteher – linker Arm**<br>`tuersteher_arm_l` | 272 / 300 | 0,16 × 0,14 × 0,84 | haut, stoff |
| <img src="previews/tuersteher_arm_r.png" width="110" alt="tuersteher_arm_r"> | **Türsteher – rechter Arm**<br>`tuersteher_arm_r` | 272 / 300 | 0,16 × 0,14 × 0,84 | haut, stoff |
| <img src="previews/tuersteher_bein_l.png" width="110" alt="tuersteher_bein_l"> | **Türsteher – linkes Bein**<br>`tuersteher_bein_l` | 278 / 300 | 0,20 × 0,34 × 1,09 | gummi, leder, stoff |
| <img src="previews/tuersteher_bein_r.png" width="110" alt="tuersteher_bein_r"> | **Türsteher – rechtes Bein**<br>`tuersteher_bein_r` | 278 / 300 | 0,20 × 0,34 × 1,09 | gummi, leder, stoff |
| <img src="previews/tuersteher_faust_l.png" width="110" alt="tuersteher_faust_l"> | **Türsteher – linker Faustarm**<br>`tuersteher_faust_l` | 244 / 300 | 0,16 × 0,14 × 0,78<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt tuersteher_arm_l an) | haut, stoff |
| <img src="previews/tuersteher_faust_r.png" width="110" alt="tuersteher_faust_r"> | **Türsteher – rechter Faustarm**<br>`tuersteher_faust_r` | 244 / 300 | 0,16 × 0,14 × 0,78<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt tuersteher_arm_r an) | haut, stoff |
| <img src="previews/kundin_kopf.png" width="110" alt="kundin_kopf"> | **Kundin – Kopf**<br>`kundin_kopf` | 796 / 900 | 0,17 × 0,23 × 0,39 | haare, haut, keramik, plastik |
| <img src="previews/kundin_rumpf.png" width="110" alt="kundin_rumpf"> | **Kundin – Rumpf**<br>`kundin_rumpf` | 600 / 900 | 0,36 × 0,26 × 0,65 | stoff |
| <img src="previews/kundin_arm_l.png" width="110" alt="kundin_arm_l"> | **Kundin – linker Arm**<br>`kundin_arm_l` | 256 / 300 | 0,11 × 0,11 × 0,71 | haut, stoff |
| <img src="previews/kundin_arm_r.png" width="110" alt="kundin_arm_r"> | **Kundin – rechter Arm**<br>`kundin_arm_r` | 256 / 300 | 0,11 × 0,11 × 0,71 | haut, stoff |
| <img src="previews/kundin_bein_l.png" width="110" alt="kundin_bein_l"> | **Kundin – linkes Bein**<br>`kundin_bein_l` | 278 / 300 | 0,17 × 0,29 × 0,95 | gummi, stoff |
| <img src="previews/kundin_bein_r.png" width="110" alt="kundin_bein_r"> | **Kundin – rechtes Bein**<br>`kundin_bein_r` | 278 / 300 | 0,17 × 0,29 × 0,95 | gummi, stoff |
| <img src="previews/kundin_faust_l.png" width="110" alt="kundin_faust_l"> | **Kundin – linker Faustarm**<br>`kundin_faust_l` | 228 / 300 | 0,106 × 0,098 × 0,664<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kundin_arm_l an) | haut, stoff |
| <img src="previews/kundin_faust_r.png" width="110" alt="kundin_faust_r"> | **Kundin – rechter Faustarm**<br>`kundin_faust_r` | 228 / 300 | 0,106 × 0,098 × 0,664<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kundin_arm_r an) | haut, stoff |
| <img src="previews/kundin_eilig_kopf.png" width="110" alt="kundin_eilig_kopf"> | **Kundin – Kopf**<br>`kundin_eilig_kopf` | 796 / 900 | 0,17 × 0,23 × 0,32 | haare, haut, keramik, plastik |
| <img src="previews/kundin_eilig_rumpf.png" width="110" alt="kundin_eilig_rumpf"> | **Kundin – Rumpf**<br>`kundin_eilig_rumpf` | 804 / 900 | 0,37 × 0,27 × 0,66 | stoff |
| <img src="previews/kundin_eilig_arm_l.png" width="110" alt="kundin_eilig_arm_l"> | **Kundin – linker Arm**<br>`kundin_eilig_arm_l` | 240 / 300 | 0,13 × 0,11 × 0,71 | haut, stoff |
| <img src="previews/kundin_eilig_arm_r.png" width="110" alt="kundin_eilig_arm_r"> | **Kundin – rechter Arm**<br>`kundin_eilig_arm_r` | 298 / 300 | 0,15 × 0,27 × 0,89 | haut, leder, stoff |
| <img src="previews/kundin_eilig_bein_l.png" width="110" alt="kundin_eilig_bein_l"> | **Kundin – linkes Bein**<br>`kundin_eilig_bein_l` | 278 / 300 | 0,17 × 0,29 × 0,97 | gummi, leder, stoff |
| <img src="previews/kundin_eilig_bein_r.png" width="110" alt="kundin_eilig_bein_r"> | **Kundin – rechtes Bein**<br>`kundin_eilig_bein_r` | 278 / 300 | 0,17 × 0,29 × 0,97 | gummi, leder, stoff |
| <img src="previews/kundin_eilig_faust_l.png" width="110" alt="kundin_eilig_faust_l"> | **Kundin – linker Faustarm**<br>`kundin_eilig_faust_l` | 212 / 300 | 0,13 × 0,10 × 0,67<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kundin_eilig_arm_l an) | haut, stoff |
| <img src="previews/kundin_eilig_faust_r.png" width="110" alt="kundin_eilig_faust_r"> | **Kundin – rechter Faustarm**<br>`kundin_eilig_faust_r` | 212 / 300 | 0,13 × 0,10 × 0,67<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt kundin_eilig_arm_r an) | haut, stoff |
| <img src="previews/verkaeuferin_kopf.png" width="110" alt="verkaeuferin_kopf"> | **Mitarbeiterin – Kopf**<br>`verkaeuferin_kopf` | 766 / 900 | 0,16 × 0,27 × 0,31 | haare, haut, keramik, plastik |
| <img src="previews/verkaeuferin_rumpf.png" width="110" alt="verkaeuferin_rumpf"> | **Mitarbeiterin – Rumpf**<br>`verkaeuferin_rumpf` | 826 / 900 | 0,35 × 0,26 × 0,83 | stoff |
| <img src="previews/verkaeuferin_arm_l.png" width="110" alt="verkaeuferin_arm_l"> | **Mitarbeiterin – linker Arm**<br>`verkaeuferin_arm_l` | 256 / 300 | 0,11 × 0,11 × 0,71 | haut, stoff |
| <img src="previews/verkaeuferin_arm_r.png" width="110" alt="verkaeuferin_arm_r"> | **Mitarbeiterin – rechter Arm**<br>`verkaeuferin_arm_r` | 256 / 300 | 0,11 × 0,11 × 0,71 | haut, stoff |
| <img src="previews/verkaeuferin_bein_l.png" width="110" alt="verkaeuferin_bein_l"> | **Mitarbeiterin – linkes Bein**<br>`verkaeuferin_bein_l` | 278 / 300 | 0,17 × 0,28 × 0,95 | gummi, stoff |
| <img src="previews/verkaeuferin_bein_r.png" width="110" alt="verkaeuferin_bein_r"> | **Mitarbeiterin – rechtes Bein**<br>`verkaeuferin_bein_r` | 278 / 300 | 0,17 × 0,28 × 0,95 | gummi, stoff |
| <img src="previews/verkaeuferin_faust_l.png" width="110" alt="verkaeuferin_faust_l"> | **Mitarbeiterin – linker Faustarm**<br>`verkaeuferin_faust_l` | 228 / 300 | 0,106 × 0,098 × 0,661<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt verkaeuferin_arm_l an) | haut, stoff |
| <img src="previews/verkaeuferin_faust_r.png" width="110" alt="verkaeuferin_faust_r"> | **Mitarbeiterin – rechter Faustarm**<br>`verkaeuferin_faust_r` | 228 / 300 | 0,106 × 0,098 × 0,661<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt verkaeuferin_arm_r an) | haut, stoff |
| <img src="previews/buero_frau_kopf.png" width="110" alt="buero_frau_kopf"> | **Mitarbeiterin – Kopf**<br>`buero_frau_kopf` | 880 / 900 | 0,17 × 0,23 × 0,33 | haare, haut, keramik, plastik |
| <img src="previews/buero_frau_rumpf.png" width="110" alt="buero_frau_rumpf"> | **Mitarbeiterin – Rumpf**<br>`buero_frau_rumpf` | 660 / 900 | 0,36 × 0,26 × 0,67 | stoff |
| <img src="previews/buero_frau_arm_l.png" width="110" alt="buero_frau_arm_l"> | **Mitarbeiterin – linker Arm**<br>`buero_frau_arm_l` | 240 / 300 | 0,12 × 0,11 × 0,72 | haut, stoff |
| <img src="previews/buero_frau_arm_r.png" width="110" alt="buero_frau_arm_r"> | **Mitarbeiterin – rechter Arm**<br>`buero_frau_arm_r` | 240 / 300 | 0,12 × 0,11 × 0,72 | haut, stoff |
| <img src="previews/buero_frau_bein_l.png" width="110" alt="buero_frau_bein_l"> | **Mitarbeiterin – linkes Bein**<br>`buero_frau_bein_l` | 278 / 300 | 0,17 × 0,29 × 0,96 | gummi, leder, stoff |
| <img src="previews/buero_frau_bein_r.png" width="110" alt="buero_frau_bein_r"> | **Mitarbeiterin – rechtes Bein**<br>`buero_frau_bein_r` | 278 / 300 | 0,17 × 0,29 × 0,96 | gummi, leder, stoff |
| <img src="previews/buero_frau_faust_l.png" width="110" alt="buero_frau_faust_l"> | **Mitarbeiterin – linker Faustarm**<br>`buero_frau_faust_l` | 212 / 300 | 0,119 × 0,094 × 0,667<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt buero_frau_arm_l an) | haut, stoff |
| <img src="previews/buero_frau_faust_r.png" width="110" alt="buero_frau_faust_r"> | **Mitarbeiterin – rechter Faustarm**<br>`buero_frau_faust_r` | 212 / 300 | 0,119 × 0,094 × 0,667<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt buero_frau_arm_r an) | haut, stoff |
| <img src="previews/jogger_kopf.png" width="110" alt="jogger_kopf"> | **Passantin – Kopf**<br>`jogger_kopf` | 838 / 900 | 0,17 × 0,26 × 0,31 | haare, haut, keramik, plastik, stoff |
| <img src="previews/jogger_rumpf.png" width="110" alt="jogger_rumpf"> | **Passantin – Rumpf**<br>`jogger_rumpf` | 600 / 900 | 0,36 × 0,26 × 0,65 | stoff |
| <img src="previews/jogger_arm_l.png" width="110" alt="jogger_arm_l"> | **Passantin – linker Arm**<br>`jogger_arm_l` | 284 / 300 | 0,11 × 0,11 × 0,72 | haut, plastik, stoff |
| <img src="previews/jogger_arm_r.png" width="110" alt="jogger_arm_r"> | **Passantin – rechter Arm**<br>`jogger_arm_r` | 256 / 300 | 0,10 × 0,11 × 0,72 | haut, stoff |
| <img src="previews/jogger_bein_l.png" width="110" alt="jogger_bein_l"> | **Passantin – linkes Bein**<br>`jogger_bein_l` | 278 / 300 | 0,16 × 0,29 × 0,97 | gummi, stoff |
| <img src="previews/jogger_bein_r.png" width="110" alt="jogger_bein_r"> | **Passantin – rechtes Bein**<br>`jogger_bein_r` | 278 / 300 | 0,16 × 0,29 × 0,97 | gummi, stoff |
| <img src="previews/jogger_faust_l.png" width="110" alt="jogger_faust_l"> | **Passantin – linker Faustarm**<br>`jogger_faust_l` | 256 / 300 | 0,111 × 0,096 × 0,670<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt jogger_arm_l an) | haut, plastik, stoff |
| <img src="previews/jogger_faust_r.png" width="110" alt="jogger_faust_r"> | **Passantin – rechter Faustarm**<br>`jogger_faust_r` | 228 / 300 | 0,105 × 0,096 × 0,670<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt jogger_arm_r an) | haut, stoff |
| <img src="previews/teenager_kopf.png" width="110" alt="teenager_kopf"> | **Passant – Kopf**<br>`teenager_kopf` | 884 / 900 | 0,21 × 0,23 × 0,35 | haare, haut, keramik, plastik |
| <img src="previews/teenager_rumpf.png" width="110" alt="teenager_rumpf"> | **Passant – Rumpf**<br>`teenager_rumpf` | 804 / 900 | 0,34 × 0,27 × 0,71 | plastik, stoff |
| <img src="previews/teenager_arm_l.png" width="110" alt="teenager_arm_l"> | **Passant – linker Arm**<br>`teenager_arm_l` | 240 / 300 | 0,14 × 0,12 × 0,76 | haut, stoff |
| <img src="previews/teenager_arm_r.png" width="110" alt="teenager_arm_r"> | **Passant – rechter Arm**<br>`teenager_arm_r` | 240 / 300 | 0,14 × 0,12 × 0,76 | haut, stoff |
| <img src="previews/teenager_bein_l.png" width="110" alt="teenager_bein_l"> | **Passant – linkes Bein**<br>`teenager_bein_l` | 278 / 300 | 0,17 × 0,30 × 0,99 | gummi, stoff |
| <img src="previews/teenager_bein_r.png" width="110" alt="teenager_bein_r"> | **Passant – rechtes Bein**<br>`teenager_bein_r` | 278 / 300 | 0,17 × 0,30 × 0,99 | gummi, stoff |
| <img src="previews/teenager_faust_l.png" width="110" alt="teenager_faust_l"> | **Passant – linker Faustarm**<br>`teenager_faust_l` | 212 / 300 | 0,14 × 0,12 × 0,70<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt teenager_arm_l an) | haut, stoff |
| <img src="previews/teenager_faust_r.png" width="110" alt="teenager_faust_r"> | **Passant – rechter Faustarm**<br>`teenager_faust_r` | 212 / 300 | 0,14 × 0,12 × 0,70<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt teenager_arm_r an) | haut, stoff |
| <img src="previews/einkaeuferin_kopf.png" width="110" alt="einkaeuferin_kopf"> | **Passantin – Kopf**<br>`einkaeuferin_kopf` | 764 / 900 | 0,18 × 0,22 × 0,34 | haare, haut, keramik, plastik |
| <img src="previews/einkaeuferin_rumpf.png" width="110" alt="einkaeuferin_rumpf"> | **Passantin – Rumpf**<br>`einkaeuferin_rumpf` | 653 / 900 | 0,37 × 0,27 × 0,64 | plastik, stoff |
| <img src="previews/einkaeuferin_arm_l.png" width="110" alt="einkaeuferin_arm_l"> | **Passantin – linker Arm**<br>`einkaeuferin_arm_l` | 240 / 300 | 0,13 × 0,11 × 0,71 | haut, stoff |
| <img src="previews/einkaeuferin_arm_r.png" width="110" alt="einkaeuferin_arm_r"> | **Passantin – rechter Arm**<br>`einkaeuferin_arm_r` | 296 / 300 | 0,18 × 0,36 × 1,16 | haut, pflanze, stoff |
| <img src="previews/einkaeuferin_bein_l.png" width="110" alt="einkaeuferin_bein_l"> | **Passantin – linkes Bein**<br>`einkaeuferin_bein_l` | 278 / 300 | 0,17 × 0,29 × 0,94 | gummi, leder, stoff |
| <img src="previews/einkaeuferin_bein_r.png" width="110" alt="einkaeuferin_bein_r"> | **Passantin – rechtes Bein**<br>`einkaeuferin_bein_r` | 278 / 300 | 0,17 × 0,29 × 0,94 | gummi, leder, stoff |
| <img src="previews/einkaeuferin_faust_l.png" width="110" alt="einkaeuferin_faust_l"> | **Passantin – linker Faustarm**<br>`einkaeuferin_faust_l` | 212 / 300 | 0,13 × 0,10 × 0,66<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt einkaeuferin_arm_l an) | haut, stoff |
| <img src="previews/einkaeuferin_faust_r.png" width="110" alt="einkaeuferin_faust_r"> | **Passantin – rechter Faustarm**<br>`einkaeuferin_faust_r` | 212 / 300 | 0,13 × 0,10 × 0,66<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt einkaeuferin_arm_r an) | haut, stoff |
| <img src="previews/herr_hut_kopf.png" width="110" alt="herr_hut_kopf"> | **Passant – Kopf**<br>`herr_hut_kopf` | 900 / 900 | 0,29 × 0,34 × 0,35 | haare, haut, keramik, plastik, stoff |
| <img src="previews/herr_hut_rumpf.png" width="110" alt="herr_hut_rumpf"> | **Passant – Rumpf**<br>`herr_hut_rumpf` | 770 / 900 | 0,37 × 0,29 × 0,71 | plastik, stoff |
| <img src="previews/herr_hut_arm_l.png" width="110" alt="herr_hut_arm_l"> | **Passant – linker Arm**<br>`herr_hut_arm_l` | 240 / 300 | 0,15 × 0,13 × 0,76 | haut, stoff |
| <img src="previews/herr_hut_arm_r.png" width="110" alt="herr_hut_arm_r"> | **Passant – rechter Arm**<br>`herr_hut_arm_r` | 240 / 300 | 0,15 × 0,13 × 0,76 | haut, stoff |
| <img src="previews/herr_hut_bein_l.png" width="110" alt="herr_hut_bein_l"> | **Passant – linkes Bein**<br>`herr_hut_bein_l` | 278 / 300 | 0,17 × 0,31 × 0,99 | gummi, leder, stoff |
| <img src="previews/herr_hut_bein_r.png" width="110" alt="herr_hut_bein_r"> | **Passant – rechtes Bein**<br>`herr_hut_bein_r` | 278 / 300 | 0,17 × 0,31 × 0,99 | gummi, leder, stoff |
| <img src="previews/herr_hut_faust_l.png" width="110" alt="herr_hut_faust_l"> | **Passant – linker Faustarm**<br>`herr_hut_faust_l` | 212 / 300 | 0,15 × 0,13 × 0,71<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt herr_hut_arm_l an) | haut, stoff |
| <img src="previews/herr_hut_faust_r.png" width="110" alt="herr_hut_faust_r"> | **Passant – rechter Faustarm**<br>`herr_hut_faust_r` | 212 / 300 | 0,15 × 0,13 × 0,71<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt herr_hut_arm_r an) | haut, stoff |
| <img src="previews/studentin_kopf.png" width="110" alt="studentin_kopf"> | **Passantin – Kopf**<br>`studentin_kopf` | 796 / 900 | 0,18 × 0,24 × 0,38 | haare, haut, keramik, plastik |
| <img src="previews/studentin_rumpf.png" width="110" alt="studentin_rumpf"> | **Passantin – Rumpf**<br>`studentin_rumpf` | 864 / 900 | 0,36 × 0,41 × 0,65 | stoff |
| <img src="previews/studentin_arm_l.png" width="110" alt="studentin_arm_l"> | **Passantin – linker Arm**<br>`studentin_arm_l` | 240 / 300 | 0,13 × 0,11 × 0,72 | haut, stoff |
| <img src="previews/studentin_arm_r.png" width="110" alt="studentin_arm_r"> | **Passantin – rechter Arm**<br>`studentin_arm_r` | 240 / 300 | 0,13 × 0,11 × 0,72 | haut, stoff |
| <img src="previews/studentin_bein_l.png" width="110" alt="studentin_bein_l"> | **Passantin – linkes Bein**<br>`studentin_bein_l` | 278 / 300 | 0,17 × 0,29 × 0,96 | gummi, stoff |
| <img src="previews/studentin_bein_r.png" width="110" alt="studentin_bein_r"> | **Passantin – rechtes Bein**<br>`studentin_bein_r` | 278 / 300 | 0,17 × 0,29 × 0,96 | gummi, stoff |
| <img src="previews/studentin_faust_l.png" width="110" alt="studentin_faust_l"> | **Passantin – linker Faustarm**<br>`studentin_faust_l` | 212 / 300 | 0,13 × 0,10 × 0,67<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt studentin_arm_l an) | haut, stoff |
| <img src="previews/studentin_faust_r.png" width="110" alt="studentin_faust_r"> | **Passantin – rechter Faustarm**<br>`studentin_faust_r` | 212 / 300 | 0,13 × 0,10 × 0,67<br>(Faust um einen 3-cm-Griff entlang Y (Griffmitte = Griffpunkt der Figur), gestreckt in Ruhehaltung, ohne Requisiten; dockt am Punkt studentin_arm_r an) | haut, stoff |

Figuren zusammen (Summe der Teile, Grenze 3.000):

- `arbeiter` – Mitarbeiter: Fabrikarbeiter mit Helm und Warnweste: 2.828 Dreiecke (Grenze 3.000)
- `croupier` – Mitarbeiterin: Croupière mit Weste und Fliege: 2.531 Dreiecke (Grenze 3.000)
- `tuersteher` – Türsteher: breit, schwarzer Anzug: 2.593 Dreiecke (Grenze 3.000)
- `kundin` – Kundin: normal: 2.464 Dreiecke (Grenze 3.000)
- `kundin_eilig` – Kundin: Business, mit Handtasche: 2.694 Dreiecke (Grenze 3.000)
- `verkaeuferin` – Mitarbeiterin: Verkäuferin mit Schürze: 2.660 Dreiecke (Grenze 3.000)
- `buero_frau` – Mitarbeiterin: Büroangestellte: 2.576 Dreiecke (Grenze 3.000)
- `jogger` – Passantin: Joggerin in Sportsachen: 2.534 Dreiecke (Grenze 3.000)
- `teenager` – Passant: Teenager mit Kopfhörern und Hoodie: 2.724 Dreiecke (Grenze 3.000)
- `einkaeuferin` – Passantin: Einkäuferin mit Stoffbeutel: 2.509 Dreiecke (Grenze 3.000)
- `herr_hut` – Passant: älterer Herr mit Mantel und Hut: 2.706 Dreiecke (Grenze 3.000)
- `studentin` – Passantin: Studentin mit Rucksack: 2.696 Dreiecke (Grenze 3.000)

### Zubereitung: Waffelstand, 3D-Druck, Café (`models_zubereitung.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/schneebesen.png" width="110" alt="schneebesen"> | **Schneebesen**<br>`schneebesen` | 320 / 400 | 0,059 × 0,304 × 0,059<br>(liegt längs Y, Drähte nach −Y; Griffpunkt Mitte Griff) | metall, plastik |
| <img src="previews/kelle.png" width="110" alt="kelle"> | **Schöpfkelle**<br>`kelle` | 228 / 400 | 0,080 × 0,321 × 0,082<br>(Kopf Ø 8 cm vorne (−Y) auf dem Tisch, Stiel steigt nach hinten an; Griffpunkt im Stiel) | metall |
| <img src="previews/puderzucker_streuer.png" width="110" alt="puderzucker_streuer"> | **Puderzucker-Streuer**<br>`puderzucker_streuer` | 266 / 400 | 0,064 × 0,064 × 0,121<br>(steht; Griffpunkt Mitte Dose) | metall |
| <img src="previews/schoko_flasche.png" width="110" alt="schoko_flasche"> | **Schokosoße (Quetschflasche)**<br>`schoko_flasche` | 288 / 400 | 0,058 × 0,058 × 0,200<br>(steht, Tülle oben; Griffpunkt Mitte Flasche) | plastik |
| <img src="previews/sahne_dose.png" width="110" alt="sahne_dose"> | **Sprühsahne**<br>`sahne_dose` | 312 / 400 | 0,062 × 0,062 × 0,220<br>(steht, Sterntülle oben; Griffpunkt Mitte Dose) | lack, metall, plastik |
| <img src="previews/teigschuessel.png" width="110" alt="teigschuessel"> | **Teigschüssel (Edelstahl)**<br>`teigschuessel` | 352 / 400 | 0,28 × 0,28 × 0,13<br>(Innenboden bei z 0,002; teig_1/2/3 haben denselben Ursprung) | metall |
| <img src="previews/teig_1.png" width="110" alt="teig_1"> | **Teig, Stufe 1: Zutaten**<br>`teig_1` | 262 / 400 | 0,214 × 0,214 × 0,059<br>(Milch, Mehlhaufen, zwei Eigelb; Ursprung wie teigschuessel) | essen |
| <img src="previews/teig_2.png" width="110" alt="teig_2"> | **Teig, Stufe 2: halb verrührt**<br>`teig_2` | 192 / 400 | 0,234 × 0,234 × 0,050<br>(klumpig mit Mehlschlieren; Ursprung wie teigschuessel) | essen |
| <img src="previews/teig_3.png" width="110" alt="teig_3"> | **Teig, Stufe 3: glatt**<br>`teig_3` | 224 / 400 | 0,242 × 0,242 × 0,054<br>(glatt mit Rührspur; Ursprung wie teigschuessel) | essen |
| <img src="previews/mehltuete.png" width="110" alt="mehltuete"> | **Mehltüte 1 kg**<br>`mehltuete` | 94 / 400 | 0,112 × 0,072 × 0,170 | lack, plastik |
| <img src="previews/ei.png" width="110" alt="ei"> | **Ei**<br>`ei` | 120 / 400 | 0,042 × 0,058 × 0,044<br>(liegt längs Y) | essen |
| <img src="previews/eierkarton.png" width="110" alt="eierkarton"> | **Eierkarton, offen, 6 Eier**<br>`eierkarton` | 374 / 400 | 0,156 × 0,209 × 0,072<br>(Deckel liegt aufgeklappt hinten (+Y)) | essen, stoff |
| <img src="previews/milchtuete.png" width="110" alt="milchtuete"> | **Milchtüte 1 l**<br>`milchtuete` | 82 / 400 | 0,072 × 0,072 × 0,245 | lack, plastik |
| <img src="previews/zuckertuete.png" width="110" alt="zuckertuete"> | **Zuckertüte 1 kg**<br>`zuckertuete` | 56 / 400 | 0,098 × 0,062 × 0,165 | lack, plastik |
| <img src="previews/waffel_teig.png" width="110" alt="waffel_teig"> | **Waffelteig (roh, Waffelform)**<br>`waffel_teig` | 150 / 400 | 0,112 × 0,172 × 0,012<br>(gleiche Grundfläche wie waffel) | essen |
| <img src="previews/waffel_verbrannt.png" width="110" alt="waffel_verbrannt"> | **Waffel, verbrannt**<br>`waffel_verbrannt` | 145 / 400 | 0,110 × 0,170 × 0,026<br>(gleiche Form wie waffel) | essen |
| <img src="previews/erdbeerschale.png" width="110" alt="erdbeerschale"> | **Erdbeerschale 500 g**<br>`erdbeerschale` | 314 / 400 | 0,160 × 0,110 × 0,076 | essen, plastik |
| <img src="previews/erdbeere.png" width="110" alt="erdbeere"> | **Erdbeere**<br>`erdbeere` | 102 / 400 | 0,025 × 0,040 × 0,024<br>(liegt, Spitze nach −Y) | essen, pflanze |
| <img src="previews/pappschale.png" width="110" alt="pappschale"> | **Pappschale für Waffeln**<br>`pappschale` | 92 / 400 | 0,130 × 0,190 × 0,030 | holz, lack |
| <img src="previews/limo_flasche.png" width="110" alt="limo_flasche"> | **Limonade 0,33 l**<br>`limo_flasche` | 348 / 400 | 0,062 × 0,064 × 0,215<br>(Etikett als schild mit UV 0–1 einmal rundherum (u ab hinten, gegen den Uhrzeigersinn von oben)) | essen, glas, metall, schild |
| <img src="previews/treteimer.png" width="110" alt="treteimer"> | **Treteimer**<br>`treteimer` | 276 / 400 | 0,26 × 0,32 × 0,40<br>(Pedal vorne (−Y), Deckel-Scharnier hinten) | metall, plastik |
| <img src="previews/spachtel.png" width="110" alt="spachtel"> | **Spachtel**<br>`spachtel` | 76 / 400 | 0,050 × 0,200 × 0,022<br>(liegt, Klinge nach −Y; Griffpunkt Mitte Griff) | metall, plastik |
| <img src="previews/klebeband_roller.png" width="110" alt="klebeband_roller"> | **Klebeband-Abroller**<br>`klebeband_roller` | 286 / 400 | 0,096 × 0,153 × 0,058<br>(liegt auf der Seite, Rolle vorne, Griff nach +Y; Griffpunkt im Griff) | holz, metall, plastik |
| <img src="previews/stuetzen.png" width="110" alt="stuetzen"> | **Stützstrukturen (abgelöst)**<br>`stuetzen` | 200 / 400 | 0,060 × 0,060 × 0,040 | plastik |
| <img src="previews/karton_offen.png" width="110" alt="karton_offen"> | **Versandkarton, offen**<br>`karton_offen` | 102 / 400 | 0,37 × 0,27 × 0,24<br>(Kasten 30 × 20 × 15 cm, Klappen nach außen offen) | holz, lack |
| <img src="previews/karton_zu.png" width="110" alt="karton_zu"> | **Versandkarton, zugeklebt**<br>`karton_zu` | 60 / 400 | 0,30 × 0,20 × 0,15 | holz, lack, plastik |
| <img src="previews/versandetikett.png" width="110" alt="versandetikett"> | **Versandetikett 10 × 15 cm**<br>`versandetikett` | 12 / 400 | 0,100 × 0,150 × 0,001<br>(Oberseite schild mit UV 0–1 (u nach +X, v nach +Y; oben im Bild = hinten); passt auf karton_zu (z 0,15)) | plastik, schild |
| <img src="previews/filamentrolle.png" width="110" alt="filamentrolle"> | **Filamentrolle**<br>`filamentrolle` | 360 / 400 | 0,066 × 0,196 × 0,200<br>(steht auf dem Rand, Achse längs X) | plastik |
| <img src="previews/packtisch.png" width="110" alt="packtisch"> | **Packtisch mit Waage und Kartons**<br>`packtisch` | 440 / 1500 | 1,50 × 0,75 × 0,95<br>(Arbeitsfläche bei z 0,90; Waage links, Kartons auf dem Boden darunter) | holz, lack, leuchtend, metall, plastik |
| <img src="previews/siebtraeger.png" width="110" alt="siebtraeger"> | **Siebträger**<br>`siebtraeger` | 376 / 400 | 0,092 × 0,251 × 0,051<br>(liegt, Sieb nach −Y; Griffpunkt Mitte Griff) | chrom, plastik |
| <img src="previews/milchkaennchen.png" width="110" alt="milchkaennchen"> | **Milchkännchen**<br>`milchkaennchen` | 268 / 400 | 0,080 × 0,121 × 0,127<br>(steht, Ausguss nach −Y, Henkel +Y; Griffpunkt im Henkel) | essen, metall |
| <img src="previews/espressomaschine.png" width="110" alt="espressomaschine"> | **Espressomaschine (2 Gruppen, Hebel)**<br>`espressomaschine` | 909 / 1500 | 0,60 × 0,55 × 0,45<br>(Bedienseite −Y; zwei Hebel docken an (espressomaschine_hebel, _hebel_2); Dampflanze rechts (+X)) | chrom, glas, keramik, lack, leuchtend, metall, plastik |
| <img src="previews/espressomaschine_hebel.png" width="110" alt="espressomaschine_hebel"> | **Hebel der Espressomaschine**<br>`espressomaschine_hebel` | 120 / 400 | 0,044 × 0,160 × 0,304<br>(Ursprung in der Drehachse (längs X); Ruhelage oben (25° nach vorn geneigt). Zum Ziehen positiv um +X drehen (kippt nach vorn-unten), bis etwa 110°) | chrom, plastik |
| <img src="previews/kaffeemuehle.png" width="110" alt="kaffeemuehle"> | **Kaffeemühle**<br>`kaffeemuehle` | 520 / 800 | 0,20 × 0,28 × 0,56 | chrom, essen, glas, lack, leuchtend, plastik |
| <img src="previews/kuchenvitrine.png" width="110" alt="kuchenvitrine"> | **Kuchenvitrine mit 3 Kuchen**<br>`kuchenvitrine` | 1022 / 1500 | 0,80 × 0,50 × 0,50 | chrom, essen, glas, holz, keramik, leuchtend |
| <img src="previews/tasse.png" width="110" alt="tasse"> | **Tasse mit Untertasse**<br>`tasse` | 372 / 400 | 0,140 × 0,140 × 0,075<br>(Henkel rechts (+X)) | keramik |
| <img src="previews/tasse_kaffee.png" width="110" alt="tasse_kaffee"> | **Cappuccino mit Latte-Art-Herz**<br>`tasse_kaffee` | 340 / 400 | 0,140 × 0,140 × 0,075<br>(wie tasse, Herz zeigt mit der Spitze nach −Y) | essen, keramik |
| <img src="previews/kuchenstueck.png" width="110" alt="kuchenstueck"> | **Kuchenstück auf Teller**<br>`kuchenstueck` | 322 / 400 | 0,160 × 0,156 × 0,096 | essen, keramik, pflanze |
| <img src="previews/tablett.png" width="110" alt="tablett"> | **Tablett**<br>`tablett` | 92 / 400 | 0,450 × 0,330 × 0,020 | holz |
<!-- /MODELLE -->

## Animationen

`animationen.json` enthält 19 Animationen, die für alle 24 Menschen gelten. Sie bestehen nur aus
Gelenkdrehungen und wurden per Skript in Blender selbst animiert (`scripts/anim_geo.py` rechnet,
`scripts/animationen.py` baut Rig und Aktionen und exportiert). Mocap-Daten wurden nicht verwendet.

```
{"version": 1, "spiel": "tycoon", "huefte_hoehe_m": 0.9307,
 "animationen": {"gehen": {"fps": 30, "schleife": true, "schritt_m": 1.4,
   "kanaele": {"becken_pos": [[x, y, z], …], "becken": [[w, x, y, z], …], "taille": […], …}}}}
```

**Rig:** `rig_menschen` liegt in der Blender-Datei (Collection „Animationen“), mit einer Aktion
`anim_<name>` pro Animation. Die Armature sitzt im Ursprung, ohne Drehung, Maßstab 1. Die Knochen heißen wie
die Kanäle; ihre Köpfe liegen auf den Punkten von `kunde_normal`:

| Kanal | Eltern | Gelenkpunkt |
|---|---|---|
| `becken` | – | `_rumpf` |
| `taille` | becken | `_taille` |
| `hals` | taille | `_kopf` |
| `schulter_l`, `schulter_r` | taille | `_arm_l`, `_arm_r` |
| `ellbogen_l`, `ellbogen_r` | schulter | `_ellbogen_l`, `_ellbogen_r` |
| `huefte_l`, `huefte_r` | becken | `_bein_l`, `_bein_r` |
| `knie_l`, `knie_r` | huefte | `_knie_l`, `_knie_r` |

**Werte**

- Es gibt einen Eintrag pro Bild, und alle Kanäle einer Animation sind gleich lang.
- Quaternionen sind `[w, x, y, z]` in Blender-Achsen und gelten relativ zur Ruhelage im Raum des Elternknochens:
  `D = pb.matrix @ pb.bone.matrix_local.inverted()`, `L = D_eltern⁻¹ · D` (beim Becken `L = D`),
  `q = L.to_quaternion()`.
- `becken_pos = D_becken · kopf_becken − kopf_becken` ist in Metern angegeben.
- Alle Werte haben 4 Nachkommastellen. Aufeinanderfolgende Quaternionen liegen in derselben Hemisphäre, man
  kann also direkt zwischen ihnen interpolieren.

**Zusammensetzen:** Pro Bild wird die Kette von oben nach unten gerechnet:
`D_becken = T(becken_pos) · R(q_becken um P_rumpf)` und `D_kind = D_eltern · R(q_kind um P_kind)`.
Dabei ist R(q um P) die Drehung um den Gelenkpunkt P der jeweiligen Figur in Ruhelage (aus
`andockpunkte_menschen.json`). Weil q relativ zur Ruhelage gilt, passen dieselben Werte auf alle Figuren.
`becken_pos` und `schritt_m` skaliert man mit Hüfthöhe der Figur / `huefte_hoehe_m`; die Hüfthöhe ist z von
`<figur>_rumpf`, beim Kind also etwa 0,66.

**Welches Teil folgt welchem Knochen** (so ist auch die Vorschau in Blender gewichtet):

- `kopf` folgt `hals`.
- `rumpf` folgt unterhalb von `_taille` dem Becken und darüber der Taille. Zwischen beiden wird über ±7 cm
  in der Höhe weich übergeblendet.
- `arm_l` folgt `schulter_l`, ab `_ellbogen_l` dann `ellbogen_l`. Übergeblendet wird über ±3,5 cm entlang
  der Achse Schulter → Ellbogen.
- `bein_l` folgt `huefte_l`, ab `_knie_l` dann `knie_l`. Übergeblendet wird über ±4 cm entlang der Achse
  Hüfte → Knie.
- Die rechten Arme und Beine gehen genauso. Die Ringe für saubere Biegung sind in den Modellen.
- Die Überblendung ist weich: `w = 3u² − 2u³` mit `u = (Abstand + Breite) / (2 · Breite)`, auf 0–1 begrenzt.

**Regeln**

- **Fortbewegung:** Die Animation bleibt am Ort; das Becken bewegt sich nur auf und ab und zur Seite. Das
  Spiel schiebt die Figur pro Schleifendurchlauf (zwei Schritte) um `schritt_m` vorwärts, also mit
  `schritt_m · fps / Bilder` m/s.
- **Gang-Schleifen:** Sie beginnen mit dem Fersenauftritt links, und das letzte Bild ist keine Kopie des
  ersten. Der Standfuß rollt über Ferse und Ballen ab und rutscht dabei höchstens 2 mm. Das Schwungbein
  bleibt mindestens 12 mm über dem Boden, beim Rennen 30 mm.
- **Knie und Ellbogen** drehen nur um X. Knie beugen nach hinten (x ≥ 0), Ellbogen nach vorn (x ≤ 0).
- **Fehlende Kanäle:** Animationen für den Oberkörper haben nur ihre eigenen Kanäle. Alle übrigen nimmt das
  Spiel aus der laufenden Grundanimation (`stehen`, `gehen` …). `tragen` enthält nur die Arme und passt
  damit auf jede Gangart. Die Handziele der Oberkörper-Animationen hängen an der Taille und wandern mit dem
  Oberkörper mit.

Hand- und Fußpositionen unten gelten in Metern im Raum der Figur (Ursprung zwischen den Füßen, Blick −Y,
links +X) für `kunde_normal`. Für andere Figuren skaliert man sie mit der Größe.

| Name | Art | Bilder × fps | Kanäle | Was passiert |
|---|---|---|---|---|
| `stehen` | Schleife | 100 × 20 (5 s) | alle | ruhiges Stehen: das Gewicht pendelt leicht, der Kopf schaut umher |
| `warten` | Schleife | 120 × 20 (6 s) | alle | Gewicht auf dem rechten Bein, schaut nach links und rechts, Blick auf die Uhr am linken Handgelenk (3,3–3,9 s) |
| `gehen` | Schleife | 30 × 30 | alle | 1,40 m/s, `schritt_m` 1,40 |
| `gehen_langsam` | Schleife | 38 × 30 | alle | 0,95 m/s, `schritt_m` 1,203 |
| `gehen_eilig` | Schleife | 26 × 30 | alle | 1,90 m/s, `schritt_m` 1,647, Oberkörper leicht vorgeneigt |
| `rennen` | Schleife | 21 × 30 | alle | 3,80 m/s, `schritt_m` 2,66, mit Flugphase |
| `springen` | einmal | 34 × 30 (1,1 s) | alle | Sprung aus dem Stand: Ausholen, Absprung bei 0,47 s, höchster Punkt bei 0,62 s (Becken +27 cm), Landung bei 0,77 s |
| `sitzen` | Schleife | 80 × 20 (4 s) | alle | sitzt auf einem Stuhl mit 46 cm Sitzhöhe (Details unten) |
| `tippen` | Schleife | 60 × 20 (3 s) | alle | sitzt wie bei `sitzen` und tippt mit beiden Händen bei (±0,125, −0,44, 0,775), also für einen Schreibtisch mit ~0,75 m Höhe; kurze Pause bei 2,1–2,6 s |
| `winken` | Schleife | 36 × 30 | taille, hals, rechter Arm | winkt mit der rechten Hand über Kopfhöhe |
| `telefonieren` | Schleife | 80 × 20 (4 s) | taille, hals, rechter Arm | Handy in der rechten Hand am rechten Ohr (Handpunkt bei (−0,14, −0,01, 1,575)), Ellbogen vorn-unten |
| `tragen` | Schleife | 32 × 30 | nur Arme | hält eine Kiste vor dem Bauch; die Handpunkte liegen bei (±0,205, −0,27, 1,08), die Kiste ist also etwa 35 cm breit |
| `ruehren` | Schleife | 30 × 30 (1 s pro Runde) | taille, hals, beide Arme | linke Hand hält die Schüssel bei (0,13, −0,31, 1,00), rechte Hand rührt im Kreis (Mitte (−0,01, −0,34, 1,06), Radius ~5 cm) |
| `giessen` | einmal | 46 × 30 (1,5 s) | taille, hals, rechter Arm | hebt mit rechts eine Kanne oder Flasche und gießt bei 0,6–1,0 s, Hand dabei bei (−0,01, −0,47, 1,02) |
| `streuen` | Schleife | 40 × 30 | taille, hals, rechter Arm | schüttelt mit rechts einen Streuer über (−0,03, −0,40, 1,08) |
| `reichen` | einmal | 37 × 30 (1,2 s) | taille, hals, rechter Arm | gibt etwas mit rechts nach vorn; die Hand ist bei 0,45–0,78 s an (−0,02, −0,52, 1,17) |
| `nehmen` | einmal | 37 × 30 (1,2 s) | taille, hals, rechter Arm | greift bei 0,40–0,56 s nach (−0,03, −0,51, 1,05) und zieht die Hand zum Körper |
| `bezahlen` | einmal | 67 × 30 (2,2 s) | taille, hals, rechter Arm | greift bei 0,45–0,68 s in die rechte Hosentasche und reicht bei 1,15–1,6 s Geld oder Karte nach vorn an (−0,02, −0,49, 1,08) |
| `jubeln` | einmal | 58 × 30 (1,9 s) | alle | kleiner Hüpfer (Füße bis 8 cm hoch) mit beiden Armen nach oben, danach zweimal Fäuste hoch |

**Sitzen** (`sitzen` und `tippen`):

- Die Hüftgelenke liegen bei (±0,087, 0, 0,548), also 8,8 cm über der Sitzfläche eines 46 cm hohen Stuhls.
- Die Oberschenkel liegen fast waagerecht; die Knie sind bei y = −0,41.
- Die Füße stehen flach, etwa 0,43 m vor ihrer Ruhestelle.
- Den Stuhl stellt man so, dass seine Sitzfläche unter den Hüftgelenken liegt. Das Gesäß reicht ~12 cm hinter
  y = 0, die Sitzflächenmitte liegt also etwa bei y = −0,08.

## Schön-Modus

Alle Modelle sind „schön“ gebaut. Ids, Größen, Ursprünge und Ausrichtung sind dieselben wie vorher.

- **Materialien:**
  - Straßenbelag (`strasse_*`, `zebrastreifen`) ist `asphalt`.
  - Wasser in `pfuetze`, `brunnen` und `pool` ist `wasser`.
  - Reifen (`*_rad`) sind `gummi`.
  - Sitze und Polster sind `leder`: `buerostuhl`, der Sattel am `fahrrad`, `sofa`, die Barhocker an der `bar`,
    die Schreibunterlage am `chefschreibtisch` und die Polsterränder der Casino-Tische.
  - Spiegelglas haben `glasfassade`, `hochhaus_eingang` und `hochhaus_etage`.
  - Böden: `laden_1` und `laden_2` (das Café, Terrakotta) haben `fliese`; `laden_3` und die Lobby von
    `hochhaus_eingang` haben `marmor`.
  - Spiegelnde Böden (`fliese`, `marmor`, `wasser`) liegen exakt waagerecht.
- **Fasen:** Harte Kanten (ab 60° Knick) haben eine schmale Fase mit einem Segment. Die Breite richtet sich
  nach der Modellgröße:

  | Modellgröße | Fasenbreite |
  |---|---|
  | ab 3 m | 2 cm |
  | ab 1 m | 1,2 cm |
  | ab 0,4 m | 6 mm |
  | ab 0,15 m | 4 mm |
  | kleiner | 3 mm |

  - Nur sichtbare Kanten: nicht auf dem Boden, nicht an Glas, Licht, Schildern, Wasser, Pflanzen und Essen.
  - Die längsten Kanten kommen zuerst dran, bis höchstens 30 % mehr Dreiecke entstehen; die Grenze pro
    Modell gilt weiter.
  - Menschen und Tiere haben keine Fasen.
- **Normalen:** wie Auto-Smooth mit 35°.
  - Was vorher schon weich war, bleibt weich.
  - Flächen, die flacher als 35° aneinanderstoßen, werden weich; steilere Kanten bleiben hart.
  - Fasen haben „gehärtete“ Normalen: Die großen Flächen bleiben ganz flach, die Fase schattiert wie eine
    Rundung.
  - Das Spiel nimmt `nor` so, wie es ist.
- **AO** (`ao`, 0–255 pro Ecke) haben alle Modelle außer den Bodenplatten (`pflaster`, `strasse_*`,
  `zebrastreifen`, `gehweg`, `rasen`).
  - Gebacken mit Cycles: 64 Samples, Reichweite 0,5 m, bei Gebäuden und Räumen 1,5 m.
  - Alle Teile eines Modells werden zusammen gebacken.
  - Was auf dem Boden steht (Art frei, hoch, stock), bekommt eine Bodenplatte als Verdecker dazu und hat
    deshalb unten einen Kontaktschatten.
  - Glas und Spiegelglas verdecken nicht und haben wie leuchtende Flächen 255.
  - Auf großen Flächen ist die Verdunklung auf die Reichweite begrenzt. Sonst würde eine dunkle Ecke eine
    ganze 8-m-Bodenplatte einfärben.
  - Im Spiel gehört `ao / 255` aufs indirekte Licht (Himmel, Umgebung), nicht auf die Sonne. Einfacher geht
    es, wenn man die ganze Farbe mit `0,35 + 0,65 × ao / 255` malnimmt.

## Texturen

`texturen/` enthält für zehn Materialien je drei Bilder: 512 × 512 Pixel, JPG mit Qualität 85, nahtlos
kachelbar, je höchstens 150 KB.

| Datei | Inhalt |
|---|---|
| `<mat>_farbe.jpg` | nur Struktur in Graustufen, Mittelwert 128 (Maserung, Fugen, Körnung; keine eigene Farbe) |
| `<mat>_normal.jpg` | Normal-Map im OpenGL-Format (Grün zeigt nach +v) |
| `<mat>_rau.jpg` | Rauheit, Weiß = rau |

Materialien: `holz, stein, beton, asphalt, stoff, fliese, marmor, metall, leder, pflanze`. Alle anderen
Materialien (`lack`, `glas`, `chrom` …) bleiben einfarbig.

`texturen/texturen.json` gibt pro Material zwei Werte an:

- `meter` (0,1–4): wie viele Meter eine Kachel abdeckt. Alle texturierten Materialien haben UV in Metern
  (Box-Projektion, 1 UV = 1 m), also gilt Bildkoordinate = `uv / meter`.
- `staerke` (0–1): wie stark Struktur und Normal-Map wirken.

| Material | meter | staerke | Quelle (CC0) |
|---|---:|---:|---|
| `holz` | 0,8 | 0,7 | Wood066 |
| `stein` | 0,5 | 0,5 | Granite002B |
| `beton` | 2,0 | 0,6 | Concrete034 |
| `asphalt` | 1,5 | 0,7 | Asphalt031 |
| `stoff` | 0,15 | 0,6 | Fabric030 |
| `fliese` | 1,2 | 0,8 | Tiles002 (4 × 4 Fliesen zu 30 cm) |
| `marmor` | 1,2 | 0,5 | Marble012 |
| `metall` | 0,5 | 0,4 | Metal009 (gebürstet, Strich entlang u) |
| `leder` | 0,25 | 0,6 | Leather037 |
| `pflanze` | 0,6 | 0,8 | Grass004 |

So kann das Spiel sie einsetzen (`s` = `staerke`, `t` = Bildwert 0–1):

- **Farbe:** `farbe × (1 + s × (2 × t_farbe − 1))`. Weil der Mittelwert 128 ist, bleibt die Farbe im Mittel
  genau `farbe`.
- **Normale:** die Normal-Map im Tangentenraum der Box-Projektion (u, v, Flächennormale), mit `s` zur flachen
  Normale hin abgeschwächt.
- **Rauheit:** die Rauheit des Materials mal `(1 + s × (2 × t_rau − 1))`, begrenzt auf 0–1.

Neu erzeugen: `python3 -I scripts/texturen.py <ordner> [zielordner]`. `<ordner>` enthält pro Material die
entpackten 1K-JPG-Pakete von ambientCG (siehe QUELLEN.md). Die Pakete selbst liegen nicht im Repo.

## Annahmen

- **Höhe:** `pos` darf höchstens 6 m vom Ursprung entfernt sein. Gebäude sind darum Stockwerk-Stücke zum
  Stapeln, Bus und Lkw sind höchstens 12 m lang.
- **Figuren** stehen in Ruhehaltung. Requisiten, die eine Figur immer trägt (Aktentasche, Handy,
  Notizblock, Leine, Rucksack), gehören zum Teil, das sie trägt.
- **Menschen:** Haut ist `haut`, Haare und Bärte `haare`, Augäpfel `keramik`, Iris und Brauen `plastik`,
  Sohlen `gummi`. Fell und Federn (Hund, Taube) sind `stoff`.
- **Schrift:** feste Aufschriften (KIOSK, WAFFELN, TAXI …) sind aus Rechtecken gebaut. Wo das Spiel eigenen
  Text braucht (Preistafeln, Namensschild am Hochhaus), gibt es leere `schild`-Flächen mit UV 0–1.
- **Leuchtstärken:** Fenster und Bildschirme 0,6–1,2, Lampen und Leuchtschrift 1,5–2,0, kräftige Reklame
  bis 2,5.
- **Farben** sind sRGB-Grundfarben; Licht und Schatten rechnet das Spiel.

## Neu bauen

Blender 5.2, alles per Skript:

```
blender -b blender/tycoon_modelle.blend --python scripts/run.py -- auftrag.json
python scripts/check_models.py
python scripts/readme.py
blender -b blender/tycoon_modelle.blend --python scripts/animationen.py
python3 pruefen.py
```

`auftrag.json` sagt, was gebaut wird (`{"bauen": ["block:Welt 1: Startzimmer"], "export": true,
"vorschau": "gebaut", "speichern": true}`). `scripts/spez.py` enthält alle Vorgaben (Größe, Dreiecksgrenze,
Art, Leuchtstärken, Zieldatei), `scripts/modelle_*.py` die Bau-Funktionen, `scripts/bau.py` die Bausteine.
`scripts/schoen.py` ist der Schön-Modus: Materialtausch, Fasen, Normalen und AO-Bake; er läuft bei jedem
Bau mit. `"ao": false` im Auftrag lässt das AO-Backen für schnelle Probebauten weg (dann fehlt `ao` im
Export).
`check_models.py` prüft alle Dateien gegen die Vorgaben (Format, Grenzen, Größe, Ursprung, Andockpunkte,
zusammengesetzte Figuren und Fahrzeuge). `pruefen.py` prüft unabhängig davon alle Regeln des Formats, ohne
Blender und ohne `scripts/`; vor jedem Push muss es „alles in Ordnung“ melden. Die Menschen entstehen aus
`scripts/mensch_geo.py` (Körper, Kopf, Hände, Haare), `scripts/mensch_figuren.py` (Kleidung, die 24 Figuren)
und `scripts/mensch_extras.py` (Kragen, Taschen, Brillen, Hüte …), alles reines Python;
`scripts/modelle_menschen.py` baut daraus die Blender-Modelle. `scripts/animationen.py` baut das Rig und die
Aktionen aus `scripts/anim_geo.py` (Gelenkrechnung, Bodenkontakt, Gangarten, alle Bewegungen in reinem
Python) und schreibt `animationen.json`; mit `-- vorschau <ordner> [namen]` rendert es `kunde_normal` in den
Animationen zur Kontrolle.
