# Byte Tycoon – Modelle

3D-Modelle für ein Tycoon-Browserspiel mit eigener kleiner WebGL-Engine: vom Zimmer mit Matratze über den
Waffelstand auf dem Marktplatz bis zu Garage, Laden, Büro, Casino, Fabrik und Wolkenkratzer, dazu Figuren,
Fahrzeuge, ein Stadt-Baukasten und Wetter-Kleinkram.

Stil: realistisches Low-Poly. Echte Proportionen, flache Flächen, gedeckte natürliche Farben, aber viele
Details (Schilder, Kabel, Blumentöpfe, Mülleimer, Risse, Graffiti, Pappkartons, Preistafeln). Details entstehen
aus wenigen Dreiecken: Fasen, eigene Teile, Farben. Keine Fototexturen.

Gebaut mit Blender 5.2 + Claude Code. Jedes Modell entsteht per Skript aus einfachen Formen (bmesh/bpy),
ohne Bilddateien und ohne fremde Modelle.

## Dateien

<!-- DATEIEN -->
| Datei | Inhalt | Modelle | Dreiecke | Größe |
|---|---|---:|---:|---:|
| `models.json` | Figuren: Spieler, erste Kunden, Taube; Welt 1: Startzimmer; Welt 1: Straße; Welt 1: Marktplatz; Welt 1: Waffelstände; Welt 1: Zubehör; Fahrrad und Verkehr | 78 | 31.662 | 2,05 MB |
| `models_figuren.json` | Figuren: weitere Stufen, Kunden, Mitarbeiter, Hund | – | – | noch nicht gebaut |
| `models_welt2.json` | Welt 2: Garage mit 3D-Druckern | 23 | 6.403 | 0,43 MB |
| `models_welt3.json` | Welt 3: Laden und Foodtruck | – | – | noch nicht gebaut |
| `models_welt4.json` | Welt 4: Büro | – | – | noch nicht gebaut |
| `models_welt5.json` | Welt 5: Casino | – | – | noch nicht gebaut |
| `models_welt6.json` | Welt 6: Fabrik und Wolkenkratzer | – | – | noch nicht gebaut |
| `models_wohnen.json` | Wohnen | – | – | noch nicht gebaut |
| `models_fahrzeuge.json` | Fahrzeuge | – | – | noch nicht gebaut |
| `models_stadt.json` | Stadt-Baukasten; Wetter und Jahreszeit | – | – | noch nicht gebaut |
<!-- /DATEIEN -->

Außerdem:

| Datei | Inhalt |
|---|---|
| `andockpunkte.json` | wo bewegliche und wechselbare Teile an ihrem Rahmen sitzen (Türen, Deckel, Räder, Figurgelenke) |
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
- **`teile`:** 1 bis 6 pro Modell; ein Teil = ein Material + eine Farbe.
- **`mat`:** eins von `holz, metall, lack, plastik, keramik, chrom, stoff, pflanze, glas, leuchtend, schild,
  stein, beton, essen, gold`.
- **`farbe`:** `#rrggbb` (sRGB).
- **`emit`:** Leuchtstärke 0 … 3, nur bei `leuchtend` größer als 0. Alles, was nachts leuchtet (Fenster,
  Lampen, Bildschirme, Leuchtschrift), ist ein eigenes Teil mit `leuchtend`.
- **`pos`:** Millimeter als ganze Zahlen, Blender-Koordinaten (Z oben), jeder Wert zwischen −6000 und 6000.
- **`nor`:** Normale pro Ecke, ganze Zahlen −127 … 127.
- **`uv`:** × 1000 als ganze Zahlen.
- **`idx`:** Dreiecke, Ecken gegen den Uhrzeigersinn von außen gesehen.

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

UV 0–1: jede Fläche (bzw. jede zusammenhängende Flächengruppe in einer Blickrichtung) geht über das ganze
Bild, u nach rechts, v nach oben, wie ein Betrachter vor der Fläche sie sieht. So kann das Spiel Text oder
einen Bildschirminhalt darauf zeichnen.

## Andockpunkte

`andockpunkte.json`: `{"rahmen_id": {"teil_id": [x, y, z]}}` in Metern, im Raum des Rahmens. Das Spiel setzt
den Ursprung des Teils auf diesen Punkt; Drehungen gibt es keine, jedes Teil ist in Ruhelage gebaut und wird
vom Spiel um seinen Ursprung gedreht oder verschoben. Höchstens 6 Teile pro Rahmen.

- **Kopien:** kommt dasselbe Modell mehrmals vor, heißen die Schlüssel `<id>`, `<id>_2`, `<id>_3`, …
  (z. B. vier Räder `pkw_rad` … `pkw_rad_4`).
- **Fahrzeuge:** die Karosserie schwebt ohne Räder; erst mit den Rädern an ihren Punkten steht alles auf Z = 0.
- **Figuren:** der Rahmen ist der Figurtyp (z. B. `spieler1`), ohne eigenes Modell. Die Teile heißen
  `<figur>_<teil>`: `kopf` (Hals), `rumpf` (Hüfte), `arm_l`/`arm_r` (Schulter), `bein_l`/`bein_r` (Hüfte).
  `_l` ist die eigene linke Seite der Figur; sie schaut nach −Y, also liegt links bei +X. Zusammengesetzt
  steht die Figur auf Z = 0, mittig, Arme hängend, Beine gerade. Arme und Beine sind am Gelenk geschlossen
  und reichen in den Rumpf hinein, damit beim Drehen keine Lücke aufgeht.
- **Dreiecke:** bei Figuren gilt die Grenze für die Summe aller Teile.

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
| `spieler1` | `spieler1_arm_l` | 0,180, 0,000, 1,395 | Gelenk |
| `spieler1` | `spieler1_arm_r` | -0,180, 0,000, 1,395 | Gelenk |
| `spieler1` | `spieler1_bein_l` | 0,094, 0,000, 0,915 | Gelenk |
| `spieler1` | `spieler1_bein_r` | -0,094, 0,000, 0,915 | Gelenk |
| `spieler1` | `spieler1_kopf` | 0,000, 0,000, 1,452 | Gelenk |
| `spieler1` | `spieler1_rumpf` | 0,000, 0,000, 0,915 | Gelenk |
| `kunde_normal` | `kunde_normal_arm_l` | 0,165, 0,000, 1,325 | Gelenk |
| `kunde_normal` | `kunde_normal_arm_r` | -0,165, 0,000, 1,325 | Gelenk |
| `kunde_normal` | `kunde_normal_bein_l` | 0,090, 0,000, 0,875 | Gelenk |
| `kunde_normal` | `kunde_normal_bein_r` | -0,090, 0,000, 0,875 | Gelenk |
| `kunde_normal` | `kunde_normal_kopf` | 0,000, 0,000, 1,389 | Gelenk |
| `kunde_normal` | `kunde_normal_rumpf` | 0,000, 0,000, 0,875 | Gelenk |
| `kunde_eilig` | `kunde_eilig_arm_l` | 0,185, 0,000, 1,435 | Gelenk |
| `kunde_eilig` | `kunde_eilig_arm_r` | -0,185, 0,000, 1,435 | Gelenk |
| `kunde_eilig` | `kunde_eilig_bein_l` | 0,097, 0,000, 0,941 | Gelenk |
| `kunde_eilig` | `kunde_eilig_bein_r` | -0,097, 0,000, 0,941 | Gelenk |
| `kunde_eilig` | `kunde_eilig_kopf` | 0,000, 0,000, 1,510 | Gelenk |
| `kunde_eilig` | `kunde_eilig_rumpf` | 0,000, 0,000, 0,941 | Gelenk |
| `taube` | `taube_fluegel_l` | 0,050, -0,050, 0,172 | Gelenk |
| `taube` | `taube_fluegel_r` | -0,050, -0,050, 0,172 | Gelenk |
| `taube` | `taube_kopf` | 0,000, -0,066, 0,172 | Gelenk |
| `taube` | `taube_rumpf` | 0,000, 0,010, 0,100 | Gelenk |
| `startzimmer` | `fenster_klebeband` | -0,760, 1,600, 0,000 | wechselbar |
| `startzimmer` | `startzimmer_tuer` | 0,620, 1,545, 0,000 | beweglich |
| `waffelstand_1` | `waffeleisen_deckel` | 0,475, -0,610, 0,820 | beweglich |
| `waffelstand_2` | `kasse_schublade` | 0,620, -0,213, 1,002 | beweglich |
| `waffelstand_2` | `waffeleisen_deckel` | -0,550, -0,603, 1,070 | beweglich |
| `waffelstand_2` | `waffeleisen_deckel_2` (= `waffeleisen_deckel`) | -0,120, -0,603, 1,070 | beweglich |
| `waffelstand_3` | `kasse_schublade` | 1,090, -0,258, 1,462 | beweglich |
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
<!-- /PUNKTE -->

## Modelle

<!-- MODELLE -->
101 von 288 Modellen gebaut, zusammen 38.065 Dreiecke.

### Figuren: Spieler, erste Kunden, Taube (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/spieler1_kopf.png" width="110" alt="spieler1_kopf"> | **Spieler, Stufe 1 – Kopf**<br>`spieler1_kopf` | 367 / 1500 | 0,20 × 0,23 × 0,33 | plastik, stoff |
| <img src="previews/spieler1_rumpf.png" width="110" alt="spieler1_rumpf"> | **Spieler, Stufe 1 – Rumpf**<br>`spieler1_rumpf` | 428 / 1500 | 0,39 × 0,29 × 0,65 | plastik, stoff |
| <img src="previews/spieler1_arm_l.png" width="110" alt="spieler1_arm_l"> | **Spieler, Stufe 1 – linker Arm**<br>`spieler1_arm_l` | 149 / 1500 | 0,15 × 0,12 × 0,79 | plastik, stoff |
| <img src="previews/spieler1_arm_r.png" width="110" alt="spieler1_arm_r"> | **Spieler, Stufe 1 – rechter Arm**<br>`spieler1_arm_r` | 149 / 1500 | 0,15 × 0,12 × 0,79 | plastik, stoff |
| <img src="previews/spieler1_bein_l.png" width="110" alt="spieler1_bein_l"> | **Spieler, Stufe 1 – linkes Bein**<br>`spieler1_bein_l` | 174 / 1500 | 0,16 × 0,30 × 0,98 | plastik, stoff |
| <img src="previews/spieler1_bein_r.png" width="110" alt="spieler1_bein_r"> | **Spieler, Stufe 1 – rechtes Bein**<br>`spieler1_bein_r` | 174 / 1500 | 0,16 × 0,30 × 0,98 | plastik, stoff |
| <img src="previews/kunde_normal_kopf.png" width="110" alt="kunde_normal_kopf"> | **Kundin – Kopf**<br>`kunde_normal_kopf` | 377 / 1500 | 0,17 × 0,26 × 0,32 | plastik, stoff |
| <img src="previews/kunde_normal_rumpf.png" width="110" alt="kunde_normal_rumpf"> | **Kundin – Rumpf**<br>`kunde_normal_rumpf` | 472 / 1500 | 0,34 × 0,27 × 0,63 | plastik, stoff |
| <img src="previews/kunde_normal_arm_l.png" width="110" alt="kunde_normal_arm_l"> | **Kundin – linker Arm**<br>`kunde_normal_arm_l` | 149 / 1500 | 0,13 × 0,10 × 0,72 | plastik, stoff |
| <img src="previews/kunde_normal_arm_r.png" width="110" alt="kunde_normal_arm_r"> | **Kundin – rechter Arm**<br>`kunde_normal_arm_r` | 149 / 1500 | 0,13 × 0,10 × 0,72 | plastik, stoff |
| <img src="previews/kunde_normal_bein_l.png" width="110" alt="kunde_normal_bein_l"> | **Kundin – linkes Bein**<br>`kunde_normal_bein_l` | 174 / 1500 | 0,16 × 0,27 × 0,94 | plastik, stoff |
| <img src="previews/kunde_normal_bein_r.png" width="110" alt="kunde_normal_bein_r"> | **Kundin – rechtes Bein**<br>`kunde_normal_bein_r` | 174 / 1500 | 0,16 × 0,27 × 0,94 | plastik, stoff |
| <img src="previews/kunde_eilig_kopf.png" width="110" alt="kunde_eilig_kopf"> | **Kunde – Kopf**<br>`kunde_eilig_kopf` | 369 / 1500 | 0,20 × 0,23 × 0,33 | plastik, stoff |
| <img src="previews/kunde_eilig_rumpf.png" width="110" alt="kunde_eilig_rumpf"> | **Kunde – Rumpf**<br>`kunde_eilig_rumpf` | 414 / 1500 | 0,40 × 0,25 × 0,68 | plastik, stoff |
| <img src="previews/kunde_eilig_arm_l.png" width="110" alt="kunde_eilig_arm_l"> | **Kunde – linker Arm**<br>`kunde_eilig_arm_l` | 179 / 1500 | 0,15 × 0,48 × 0,39 | leuchtend, plastik, stoff |
| <img src="previews/kunde_eilig_arm_r.png" width="110" alt="kunde_eilig_arm_r"> | **Kunde – rechter Arm**<br>`kunde_eilig_arm_r` | 209 / 1500 | 0,16 × 0,41 × 1,11 | metall, plastik, stoff |
| <img src="previews/kunde_eilig_bein_l.png" width="110" alt="kunde_eilig_bein_l"> | **Kunde – linkes Bein**<br>`kunde_eilig_bein_l` | 142 / 1500 | 0,16 × 0,32 × 1,00 | lack, plastik, stoff |
| <img src="previews/kunde_eilig_bein_r.png" width="110" alt="kunde_eilig_bein_r"> | **Kunde – rechtes Bein**<br>`kunde_eilig_bein_r` | 142 / 1500 | 0,16 × 0,32 × 1,00 | lack, plastik, stoff |
| <img src="previews/taube_rumpf.png" width="110" alt="taube_rumpf"> | **Taube – Rumpf**<br>`taube_rumpf` | 164 / 400 | 0,10 × 0,30 × 0,20 | plastik, stoff |
| <img src="previews/taube_kopf.png" width="110" alt="taube_kopf"> | **Taube – Kopf**<br>`taube_kopf` | 112 / 400 | 0,060 × 0,104 × 0,123 | plastik, stoff |
| <img src="previews/taube_fluegel_l.png" width="110" alt="taube_fluegel_l"> | **Taube – linker Flügel**<br>`taube_fluegel_l` | 44 / 400 | 0,050 × 0,251 × 0,078 | stoff |
| <img src="previews/taube_fluegel_r.png" width="110" alt="taube_fluegel_r"> | **Taube – rechter Flügel**<br>`taube_fluegel_r` | 44 / 400 | 0,050 × 0,251 × 0,078 | stoff |

Figuren zusammen (Summe der Teile, Grenze 1.500):

- `spieler1` – Spieler, Stufe 1: Hoodie mit Loch, Jogginghose: 1.441 Dreiecke (Grenze 1.500)
- `kunde_normal` – Kundin: normal: 1.495 Dreiecke (Grenze 1.500)
- `kunde_eilig` – Kunde: eilig, mit Aktentasche und Handy: 1.455 Dreiecke (Grenze 1.500)
- `taube` – Taube: 364 Dreiecke (Grenze 400)

### Welt 1: Startzimmer (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/startzimmer.png" width="110" alt="startzimmer"> | **Startzimmer (Raum, vorne offen)**<br>`startzimmer` | 404 / 1500 | 3,84 × 3,32 × 2,82<br>(Tür und Fenster sitzen über andockpunkte.json in ihren Öffnungen) | beton, holz, leuchtend, plastik, schild |
| <img src="previews/startzimmer_tuer.png" width="110" alt="startzimmer_tuer"> | **Zimmertür (alt)**<br>`startzimmer_tuer` | 259 / 300 | 0,86 × 0,18 × 2,04<br>(Ursprung in der Scharnierachse unten; dreht um Z ins Zimmer) | holz, lack, metall |
| <img src="previews/fenster_klebeband.png" width="110" alt="fenster_klebeband"> | **Fenster mit Klebeband**<br>`fenster_klebeband` | 138 / 400 | 1,14 × 0,20 × 1,40 | glas, lack, metall, plastik, stein |
| <img src="previews/matratze.png" width="110" alt="matratze"> | **Matratze am Boden**<br>`matratze` | 371 / 1000 | 1,01 × 2,02 × 0,30 | stoff |
| <img src="previews/campingkocher.png" width="110" alt="campingkocher"> | **Campingkocher mit Topf**<br>`campingkocher` | 628 / 1000 | 0,26 × 0,18 × 0,24 | lack, leuchtend, metall, plastik |
| <img src="previews/roehrenfernseher.png" width="110" alt="roehrenfernseher"> | **Kaputter Röhrenfernseher**<br>`roehrenfernseher` | 256 / 1000 | 0,56 × 0,50 × 0,78 | leuchtend, metall, plastik, stoff |
| <img src="previews/waescheleine.png" width="110" alt="waescheleine"> | **Wäscheleine mit Wäsche**<br>`waescheleine` | 352 / 400 | 2,400 × 0,060 × 0,849 | metall, plastik, stoff |
| <img src="previews/pizzakarton.png" width="110" alt="pizzakarton"> | **Offener Pizzakarton**<br>`pizzakarton` | 216 / 300 | 0,33 × 0,36 × 0,37 | essen, holz, lack |

### Welt 1: Straße (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/altbau_eg.png" width="110" alt="altbau_eg"> | **Altbau, Erdgeschoss**<br>`altbau_eg` | 662 / 1500 | 8,00 × 8,34 × 3,00 | beton, glas, lack, leuchtend, metall, stein |
| <img src="previews/altbau_og.png" width="110" alt="altbau_og"> | **Altbau, Obergeschoss**<br>`altbau_og` | 693 / 1500 | 8,00 × 8,73 × 3,00 | beton, glas, leuchtend, metall, pflanze, stein |
| <img src="previews/altbau_dach.png" width="110" alt="altbau_dach"> | **Altbau, Dach**<br>`altbau_dach` | 659 / 1500 | 8,00 × 8,28 × 5,02 | beton, glas, keramik, leuchtend, metall, stein |
| <img src="previews/plattenbau_eg.png" width="110" alt="plattenbau_eg"> | **Plattenbau, Erdgeschoss**<br>`plattenbau_eg` | 521 / 1500 | 10,80 × 10,96 × 3,00 | beton, glas, lack, leuchtend, metall |
| <img src="previews/plattenbau_og.png" width="110" alt="plattenbau_og"> | **Plattenbau, Obergeschoss**<br>`plattenbau_og` | 562 / 1500 | 10,80 × 10,99 × 3,00 | beton, glas, lack, leuchtend, metall |
| <img src="previews/plattenbau_dach.png" width="110" alt="plattenbau_dach"> | **Plattenbau, Dachkante**<br>`plattenbau_dach` | 513 / 1500 | 10,80 × 10,03 × 1,90 | beton, lack, metall |
| <img src="previews/kiosk.png" width="110" alt="kiosk"> | **Kiosk**<br>`kiosk` | 686 / 1500 | 2,94 × 2,55 × 2,92 | glas, lack, leuchtend, metall, plastik, schild |
| <img src="previews/bushaltestelle.png" width="110" alt="bushaltestelle"> | **Bushaltestelle**<br>`bushaltestelle` | 510 / 1000 | 4,40 × 1,52 × 2,70 | glas, lack, leuchtend, metall, schild |
| <img src="previews/laterne.png" width="110" alt="laterne"> | **Straßenlaterne**<br>`laterne` | 272 / 400 | 0,39 × 1,10 × 4,99 | lack, leuchtend, metall, schild |
| <img src="previews/muelltonne.png" width="110" alt="muelltonne"> | **Mülltonne**<br>`muelltonne` | 300 / 400 | 0,60 × 0,75 × 1,14 | holz, plastik, schild |
| <img src="previews/fahrradstaender.png" width="110" alt="fahrradstaender"> | **Fahrradständer**<br>`fahrradstaender` | 362 / 400 | 2,380 × 0,087 × 0,824 | lack, metall, schild |
| <img src="previews/gully.png" width="110" alt="gully"> | **Gully**<br>`gully` | 101 / 400 | 0,500 × 0,500 × 0,024 | beton, metall, pflanze |
| <img src="previews/hydrant.png" width="110" alt="hydrant"> | **Hydrant**<br>`hydrant` | 368 / 400 | 0,42 × 0,32 × 0,95 | lack, metall |
| <img src="previews/bauzaun.png" width="110" alt="bauzaun"> | **Bauzaun**<br>`bauzaun` | 194 / 400 | 3,68 × 0,70 × 2,03 | beton, lack, metall, pflanze, plastik, schild |

### Welt 1: Marktplatz (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/pflaster.png" width="110" alt="pflaster"> | **Pflaster-Bodenplatte**<br>`pflaster` | 285 / 700 | 4,000 × 4,000 × 0,010 | pflanze, stein |
| <img src="previews/brunnen.png" width="110" alt="brunnen"> | **Marktbrunnen**<br>`brunnen` | 976 / 1500 | 3,60 × 3,60 × 2,20 | glas, gold, metall, pflanze, stein |
| <img src="previews/bank.png" width="110" alt="bank"> | **Parkbank**<br>`bank` | 331 / 400 | 1,80 × 0,64 × 0,85 | gold, holz, lack, metall |
| <img src="previews/marktstand_obst.png" width="110" alt="marktstand_obst"> | **Marktstand Obst und Gemüse**<br>`marktstand_obst` | 1234 / 1500 | 2,50 × 1,82 × 2,47 | essen, holz, pflanze, schild, stoff |
| <img src="previews/marktstand_blumen.png" width="110" alt="marktstand_blumen"> | **Marktstand Blumen**<br>`marktstand_blumen` | 1406 / 1500 | 2,50 × 1,82 × 2,47 | holz, metall, pflanze, stoff |
| <img src="previews/marktstand_fisch.png" width="110" alt="marktstand_fisch"> | **Marktstand Fisch**<br>`marktstand_fisch` | 940 / 1500 | 2,50 × 1,82 × 2,47 | essen, holz, keramik, schild, stoff |
| <img src="previews/marktschirm.png" width="110" alt="marktschirm"> | **Marktschirm**<br>`marktschirm` | 288 / 400 | 3,01 × 3,01 × 2,60 | beton, holz, metall, stoff |

### Welt 1: Waffelstände (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/waffelstand_1.png" width="110" alt="waffelstand_1"> | **Waffelstand 1: Klapptisch und Sonnenschirm**<br>`waffelstand_1` | 960 / 1500 | 2,05 × 2,00 × 2,21<br>(Theke 0,74 m hoch; Deckel dockt an. Verkäufer steht hinter dem Eisen (+Y)) | holz, leuchtend, metall, plastik, stoff |
| <img src="previews/waffelstand_2.png" width="110" alt="waffelstand_2"> | **Waffelstand 2: Holzstand mit Dach**<br>`waffelstand_2` | 1220 / 1500 | 2,56 × 1,86 × 2,81<br>(Theke 0,99 m hoch; zwei Deckel und die Kassen-Schublade docken an. Verkäufer steht zwischen Theke und Rückwand) | holz, lack, leuchtend, metall, plastik |
| <img src="previews/waffelstand_3.png" width="110" alt="waffelstand_3"> | **Waffelstand 3: Verkaufswagen mit Leuchtschrift**<br>`waffelstand_3` | 1306 / 1500 | 5,00 × 2,72 × 3,10<br>(Klappe offen (oben Vordach, unten Ablage); innen Boden auf 0,60 m, Theke 1,45 m. Zwei Deckel und die Kassen-Schublade docken an) | glas, lack, leuchtend, metall, plastik |

### Welt 1: Zubehör (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/waffeleisen.png" width="110" alt="waffeleisen"> | **Waffeleisen**<br>`waffeleisen` | 232 / 600 | 0,300 × 0,468 × 0,090<br>(steht wie im Stand: Scharnier zur Kundenseite (−Y), Griffe und Lampe zur Bedienseite (+Y)) | leuchtend, metall, plastik |
| <img src="previews/waffeleisen_deckel.png" width="110" alt="waffeleisen_deckel"> | **Waffeleisen-Deckel**<br>`waffeleisen_deckel` | 122 / 400 | 0,280 × 0,343 × 0,073<br>(Ursprung in der Scharnierachse; dreht um X nach oben auf) | holz, metall, plastik |
| <img src="previews/waffel.png" width="110" alt="waffel"> | **Waffel**<br>`waffel` | 130 / 300 | 0,110 × 0,170 × 0,025 | essen |
| <img src="previews/waffel_puderzucker.png" width="110" alt="waffel_puderzucker"> | **Waffel mit Puderzucker**<br>`waffel_puderzucker` | 166 / 300 | 0,110 × 0,170 × 0,026 | essen |
| <img src="previews/waffel_schoko.png" width="110" alt="waffel_schoko"> | **Waffel mit Schokolade**<br>`waffel_schoko` | 208 / 300 | 0,110 × 0,170 × 0,029 | essen |
| <img src="previews/waffel_erdbeeren.png" width="110" alt="waffel_erdbeeren"> | **Waffel mit Erdbeeren**<br>`waffel_erdbeeren` | 250 / 300 | 0,110 × 0,170 × 0,050 | essen, pflanze |
| <img src="previews/waffel_sahne.png" width="110" alt="waffel_sahne"> | **Waffel mit Sahne**<br>`waffel_sahne` | 270 / 300 | 0,110 × 0,170 × 0,068 | essen |
| <img src="previews/teller.png" width="110" alt="teller"> | **Teller**<br>`teller` | 252 / 300 | 0,234 × 0,240 × 0,024 | keramik |
| <img src="previews/becher.png" width="110" alt="becher"> | **Becher (to go)**<br>`becher` | 202 / 300 | 0,084 × 0,084 × 0,121 | holz, plastik |
| <img src="previews/getraenkekuehlschrank.png" width="110" alt="getraenkekuehlschrank"> | **Getränkekühlschrank**<br>`getraenkekuehlschrank` | 854 / 1000 | 0,60 × 0,69 × 1,70 | glas, lack, leuchtend, metall, plastik |
| <img src="previews/kaffeemaschine.png" width="110" alt="kaffeemaschine"> | **Kakao- und Kaffeemaschine**<br>`kaffeemaschine` | 208 / 1000 | 0,34 × 0,46 × 0,56 | chrom, essen, glas, lack, leuchtend, plastik |
| <img src="previews/kasse.png" width="110" alt="kasse"> | **Kasse**<br>`kasse` | 158 / 700 | 0,40 × 0,40 × 0,29<br>(Kundenanzeige nach −Y, Tasten und Schublade zur Bedienseite (+Y)) | leuchtend, plastik |
| <img src="previews/kasse_schublade.png" width="110" alt="kasse_schublade"> | **Kassen-Schublade**<br>`kasse_schublade` | 266 / 300 | 0,366 × 0,364 × 0,076<br>(Ursprung unten an der Vorderkante; fährt nach +Y heraus) | chrom, gold, lack, plastik |
| <img src="previews/geldschein.png" width="110" alt="geldschein"> | **Geldschein**<br>`geldschein` | 26 / 300 | 0,140 × 0,070 × 0,002 | lack |
| <img src="previews/muenze.png" width="110" alt="muenze"> | **Münze**<br>`muenze` | 72 / 300 | 0,026 × 0,026 × 0,002 | chrom, gold |
| <img src="previews/muenzstapel.png" width="110" alt="muenzstapel"> | **Münzstapel**<br>`muenzstapel` | 270 / 300 | 0,027 × 0,029 × 0,022 | chrom, gold |
| <img src="previews/kauf_feld.png" width="110" alt="kauf_feld"> | **Kauf-Feld**<br>`kauf_feld` | 178 / 300 | 1,586 × 1,586 × 0,020 | lack, leuchtend |

### Fahrrad und Verkehr (`models.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/fahrrad.png" width="110" alt="fahrrad"> | **Altes Fahrrad (ohne Räder)**<br>`fahrrad` | 1164 / 1500 | 0,59 × 1,85 × 0,88<br>(Maße des Rahmens allein (Kette bis Lenkergriff); er schwebt 0,17 m über dem Boden, Sattel 0,97 m, Griffe 1,05 m hoch. fahrrad_rad vorne, fahrrad_rad_2 hinten) | chrom, holz, lack, metall, plastik, stoff |
| <img src="previews/fahrrad_rad.png" width="110" alt="fahrrad_rad"> | **Fahrrad-Rad**<br>`fahrrad_rad` | 276 / 300 | 0,050 × 0,686 × 0,686 | chrom, metall, plastik |
| <img src="previews/taxi.png" width="110" alt="taxi"> | **Taxi (ohne Räder)**<br>`taxi` | 988 / 1500 | 2,00 × 4,95 × 1,35<br>(Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,24 m über dem Boden, mit Rädern 1,59 m hoch. Räder: pkw_rad vorne links (+X), _2 vorne rechts, _3 hinten links, _4 hinten rechts) | glas, lack, leuchtend, plastik, schild |
| <img src="previews/kombi.png" width="110" alt="kombi"> | **Kombi (ohne Räder)**<br>`kombi` | 998 / 1500 | 2,00 × 4,85 × 1,25<br>(Maße der Karosserie allein, Breite über die Spiegel. Sie schwebt 0,24 m über dem Boden, mit Rädern 1,49 m hoch. Räder wie beim Taxi) | glas, lack, leuchtend, plastik, schild |
| <img src="previews/bus.png" width="110" alt="bus"> | **Stadtbus (ohne Räder)**<br>`bus` | 1070 / 1500 | 2,88 × 11,97 × 2,90<br>(Maße der Karosserie allein, Breite über die Spiegel (Wagen 2,55 m). Sie schwebt 0,30 m über dem Boden, mit Rädern 3,20 m hoch. Türen rechts (−X). Räder: bus_rad vorne links, _2 vorne rechts, hinten Zwillingsreifen _3/_5 links, _4/_6 rechts) | glas, lack, leuchtend, plastik |
| <img src="previews/pkw_rad.png" width="110" alt="pkw_rad"> | **Auto-Rad**<br>`pkw_rad` | 286 / 300 | 0,21 × 0,63 × 0,63 | chrom, metall, plastik |
| <img src="previews/bus_rad.png" width="110" alt="bus_rad"> | **Bus-Rad**<br>`bus_rad` | 288 / 300 | 0,30 × 0,98 × 0,98<br>(vorne einfach, hinten als Zwillingsreifen zweimal nebeneinander) | chrom, metall, plastik |

### Welt 2: Garage mit 3D-Druckern (`models_welt2.json`)

| Vorschau | Modell | Dreiecke | Größe B × T × H (m) | Materialien |
|---|---|---:|---|---|
| <img src="previews/garage.png" width="110" alt="garage"> | **Garage (Werkstatt)**<br>`garage` | 770 / 1500 | 6,44 × 6,64 × 3,20<br>(innen 6,0 × 6,0 m, 2,80 m hoch, Toröffnung 4,80 × 2,45 m; das Rolltor dockt mit seiner Oberkante im Spalt vor dem Rollkasten an) | beton, leuchtend, metall, plastik, schild |
| <img src="previews/garage_rolltor.png" width="110" alt="garage_rolltor"> | **Rolltor**<br>`garage_rolltor` | 310 / 400 | 5,00 × 0,12 × 2,50<br>(Ursprung = Oberkante. Öffnen: in Z zum Ursprung hin stauchen (Maßstab 1 → 0,02), dann steckt es im Rollkasten) | lack, metall, plastik |
| <img src="previews/werkbank.png" width="110" alt="werkbank"> | **Werkbank mit Lochwand**<br>`werkbank` | 834 / 1000 | 1,80 × 0,89 × 1,90<br>(Arbeitsplatte 0,90 m hoch; der Schraubstock steht 14 cm vor der Platte) | holz, lack, metall, plastik |
| <img src="previews/regal.png" width="110" alt="regal"> | **Schwerlastregal**<br>`regal` | 678 / 1000 | 1,20 × 0,50 × 2,00 | holz, lack, metall, plastik |
| <img src="previews/neonroehre.png" width="110" alt="neonroehre"> | **Neonröhre**<br>`neonroehre` | 72 / 400 | 1,50 × 0,16 × 0,12<br>(Ursprung unten Mitte: unter eine Decke in Höhe h bei z = h − 0,12 setzen) | lack, leuchtend, plastik |
| <img src="previews/laptop.png" width="110" alt="laptop"> | **Laptop**<br>`laptop` | 207 / 1000 | 0,34 × 0,29 × 0,24<br>(Deckel 105° offen, auf dem Bildschirm ein Slicer mit Rakete) | leuchtend, metall, plastik, schild |
| <img src="previews/drucker_1.png" width="110" alt="drucker_1"> | **3D-Drucker 1 (offen)**<br>`drucker_1` | 464 / 1000 | 0,50 × 0,48 × 0,69<br>(Filamentrolle oben. Kopf gleitet auf der festen X-Brücke (±0,11 m), das Bett fährt in Y (±0,08 m); ein gedrucktes Teil steht im Andockpunkt des Betts) | chrom, leuchtend, metall, plastik |
| <img src="previews/drucker_1_kopf.png" width="110" alt="drucker_1_kopf"> | **3D-Drucker 1: Druckkopf**<br>`drucker_1_kopf` | 132 / 300 | 0,070 × 0,045 × 0,091<br>(Ursprung = Düsenspitze) | gold, metall, plastik |
| <img src="previews/drucker_1_bett.png" width="110" alt="drucker_1_bett"> | **3D-Drucker 1: Druckbett**<br>`drucker_1_bett` | 196 / 300 | 0,236 × 0,236 × 0,040<br>(Ursprung = Mitte der Druckfläche) | metall, plastik |
| <img src="previews/drucker_2.png" width="110" alt="drucker_2"> | **3D-Drucker 2 (geschlossen)**<br>`drucker_2` | 520 / 1000 | 0,54 × 0,62 × 0,63<br>(Glastür offen, liegt flach an der linken Seite. Kopf ±0,16 m in X, das Bett fährt beim Drucken bis 0,18 m nach unten) | chrom, glas, lack, leuchtend, plastik |
| <img src="previews/drucker_2_kopf.png" width="110" alt="drucker_2_kopf"> | **3D-Drucker 2: Druckkopf**<br>`drucker_2_kopf` | 118 / 300 | 0,064 × 0,070 × 0,120<br>(Ursprung = Düsenspitze) | gold, lack, plastik |
| <img src="previews/drucker_2_bett.png" width="110" alt="drucker_2_bett"> | **3D-Drucker 2: Druckbett**<br>`drucker_2_bett` | 60 / 300 | 0,430 × 0,420 × 0,030<br>(Ursprung = Mitte der Druckfläche) | metall, plastik |
| <img src="previews/drucker_3.png" width="110" alt="drucker_3"> | **3D-Drucker 3 (Industrie)**<br>`drucker_3` | 344 / 1500 | 1,20 × 0,93 × 1,80<br>(offener Bauraum mit gelbem Rahmen. Kopf ±0,34 m in X, das Bett fährt bis 0,16 m nach unten) | lack, leuchtend, metall, plastik |
| <img src="previews/drucker_3_kopf.png" width="110" alt="drucker_3_kopf"> | **3D-Drucker 3: Druckkopf**<br>`drucker_3_kopf` | 170 / 300 | 0,14 × 0,14 × 0,16<br>(Ursprung = Düsenspitze) | gold, lack, metall, plastik |
| <img src="previews/drucker_3_bett.png" width="110" alt="drucker_3_bett"> | **3D-Drucker 3: Druckbett**<br>`drucker_3_bett` | 86 / 300 | 0,760 × 0,740 × 0,056<br>(Ursprung = Mitte der Druckfläche) | metall, plastik |
| <img src="previews/druck_figur.png" width="110" alt="druck_figur"> | **Gedruckt: Figur**<br>`druck_figur` | 212 / 300 | 0,054 × 0,056 × 0,121 | plastik |
| <img src="previews/druck_handyhalter.png" width="110" alt="druck_handyhalter"> | **Gedruckt: Handyhalter**<br>`druck_handyhalter` | 60 / 300 | 0,080 × 0,100 × 0,115 | plastik |
| <img src="previews/druck_vase.png" width="110" alt="druck_vase"> | **Gedruckt: Vase**<br>`druck_vase` | 130 / 300 | 0,12 × 0,12 × 0,22 | plastik |
| <img src="previews/druck_rakete.png" width="110" alt="druck_rakete"> | **Gedruckt: Rakete**<br>`druck_rakete` | 278 / 300 | 0,084 × 0,084 × 0,250 | plastik |
| <img src="previews/druck_schachfigur.png" width="110" alt="druck_schachfigur"> | **Gedruckt: Schachfigur**<br>`druck_schachfigur` | 188 / 300 | 0,046 × 0,048 × 0,096 | plastik |
| <img src="previews/druck_helm.png" width="110" alt="druck_helm"> | **Gedruckt: Helm**<br>`druck_helm` | 178 / 300 | 0,23 × 0,30 × 0,30 | plastik |
| <img src="previews/paket.png" width="110" alt="paket"> | **Paket**<br>`paket` | 52 / 300 | 0,40 × 0,30 × 0,25 | holz, plastik, schild |
| <img src="previews/paketstapel.png" width="110" alt="paketstapel"> | **Paketstapel**<br>`paketstapel` | 344 / 1000 | 1,20 × 0,80 × 1,30 | holz, plastik, schild |

Noch nicht gebaut (187): `spieler2_kopf`, `spieler2_rumpf`, `spieler2_arm_l`, `spieler2_arm_r`, `spieler2_bein_l`, `spieler2_bein_r`, `spieler3_kopf`, `spieler3_rumpf`, `spieler3_arm_l`, `spieler3_arm_r`, `spieler3_bein_l`, `spieler3_bein_r`, `spieler4_kopf`, `spieler4_rumpf`, `spieler4_arm_l`, `spieler4_arm_r`, `spieler4_bein_l`, `spieler4_bein_r`, `kunde_vip_kopf`, `kunde_vip_rumpf`, `kunde_vip_arm_l`, `kunde_vip_arm_r`, `kunde_vip_bein_l`, `kunde_vip_bein_r`, `kunde_kritiker_kopf`, `kunde_kritiker_rumpf`, `kunde_kritiker_arm_l`, `kunde_kritiker_arm_r`, `kunde_kritiker_bein_l`, `kunde_kritiker_bein_r`, `kunde_kind_kopf`, `kunde_kind_rumpf`, `kunde_kind_arm_l`, `kunde_kind_arm_r`, `kunde_kind_bein_l`, `kunde_kind_bein_r`, `kunde_rentner_kopf`, `kunde_rentner_rumpf`, `kunde_rentner_arm_l`, `kunde_rentner_arm_r`, `kunde_rentner_bein_l`, `kunde_rentner_bein_r`, `hund_rumpf`, `hund_kopf`, `hund_bein_v`, `hund_bein_h`, `verkaeufer_kopf`, `verkaeufer_rumpf`, `verkaeufer_arm_l`, `verkaeufer_arm_r`, `verkaeufer_bein_l`, `verkaeufer_bein_r`, `buero_kopf`, `buero_rumpf`, `buero_arm_l`, `buero_arm_r`, `buero_bein_l`, `buero_bein_r`, `arbeiter_kopf`, `arbeiter_rumpf`, `arbeiter_arm_l`, `arbeiter_arm_r`, `arbeiter_bein_l`, `arbeiter_bein_r`, `croupier_kopf`, `croupier_rumpf`, `croupier_arm_l`, `croupier_arm_r`, `croupier_bein_l`, `croupier_bein_r`, `tuersteher_kopf`, `tuersteher_rumpf`, `tuersteher_arm_l`, `tuersteher_arm_r`, `tuersteher_bein_l`, `tuersteher_bein_r`, `laden_1`, `laden_2`, `laden_3`, `theke`, `tisch`, `stuhl`, `ampel`, `zebrastreifen`, `foodtruck`, `foodtruck_klappe`, `glasfassade`, `empfangstresen`, `schreibtisch`, `buerostuhl`, `monitor`, `bueropflanze`, `kaffeekueche`, `besprechungstisch`, `chefschreibtisch`, `aufzugtuer`, `aufzugtuer_fluegel`, `spielautomat`, `spielautomat_walze`, `roulette_tisch`, `roulette_kessel`, `blackjack_tisch`, `poker_tisch`, `videopoker`, `plinko_wand`, `gluecksrad`, `gluecksrad_scheibe`, `wuerfeltisch`, `keno_bildschirm`, `rubbellos_automat`, `crash_monitor`, `kisten_station`, `kisten_deckel`, `chip_kasse`, `bar`, `kronleuchter`, `roter_teppich`, `casino_schild`, `fabrikhalle`, `fliessband_gerade`, `fliessband_kurve`, `roboterarm`, `roboterarm_drehteil`, `roboterarm_oberarm`, `roboterarm_unterarm`, `roboterarm_greifer`, `gabelstapler`, `gabelstapler_gabel`, `palette`, `lkw`, `lkw_rad`, `laderampe`, `hochhaus_eingang`, `hochhaus_etage`, `hochhaus_dach`, `wohnung_raum`, `wohnung_fassade`, `loft_raum`, `loft_fassade`, `villa_raum`, `villa_fassade`, `sofa`, `bett`, `fernseher`, `kueche`, `pool`, `gartenzaun`, `villa_garage`, `villa_garagentor`, `vitrine`, `sammel_waffeleisen`, `sammel_pokal`, `sammel_statue`, `sammel_modellauto`, `sammel_drucker`, `e_roller`, `roller_rad`, `kleinwagen`, `lieferwagen`, `sportwagen`, `sportwagen_rad`, `limousine`, `strasse_gerade`, `strasse_kurve`, `strasse_kreuzung`, `gehweg`, `rasen`, `baum_linde`, `baum_tanne`, `baum_birke`, `hecke`, `blumenbeet`, `statue`, `kleines_haus`, `kleiner_laden`, `pfuetze`, `regenschirm`, `lichterkette`, `weihnachtsbaum`, `schnee_waffelstand_1`, `schnee_waffelstand_2`, `schnee_waffelstand_3`, `schnee_marktstand`, `schnee_kiosk`, `schnee_bushaltestelle`, `schnee_altbau`, `schnee_plattenbau`
<!-- /MODELLE -->

## Annahmen

- **Höhe:** `pos` darf höchstens 6 m vom Ursprung entfernt sein. Gebäude sind darum Stockwerk-Stücke zum
  Stapeln, Bus und Lkw sind höchstens 12 m lang.
- **Figuren** stehen in Ruhehaltung; Animationen macht das Spiel. Requisiten, die eine Figur immer trägt
  (Aktentasche, Handy, Notizblock, Leine), sind Teil des Arms, der sie hält.
- **Haut und Haare:** die Materialliste hat dafür nichts Eigenes. Haut ist `plastik` (glatt, leicht
  glänzend), Haare, Fell und Federn sind `stoff` (matt), Augen `plastik` in Dunkelbraun.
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
```

`auftrag.json` sagt, was gebaut wird (`{"bauen": ["block:Welt 1: Startzimmer"], "export": true,
"vorschau": "gebaut", "speichern": true}`). `scripts/spez.py` enthält alle Vorgaben (Größe, Dreiecksgrenze,
Art, Leuchtstärken, Zieldatei), `scripts/modelle_*.py` die Bau-Funktionen, `scripts/bau.py` die Bausteine.
`check_models.py` prüft alle Dateien gegen die Vorgaben (Format, Grenzen, Größe, Ursprung, Andockpunkte,
zusammengesetzte Figuren und Fahrzeuge).
