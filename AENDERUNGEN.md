# Änderungen

Neueste Einträge oben. Jeder Eintrag nennt die Dateien und die neuen bzw. geänderten ids.
Vor jedem Push meldet `python3 pruefen.py` „alles in Ordnung“.

## 2026-12-17 – Punkt 6: Faust- und Ich-Arme

**Neue ids** (52 Modelle, Art `gelenk`)

- `<figur>_faust_l` und `<figur>_faust_r` für alle 24 Menschen, je 212–272 Dreiecke (Grenze 300). Sie
  stehen in derselben Datei wie die Figur.
- `spieler1_ich_l`, `spieler1_ich_r`, `spieler1_ich_faust_l`, `spieler1_ich_faust_r` mit 772 bzw. 792
  Dreiecken (Grenze 1.200), in `models_menschen.json`.

**Geänderte Dateien**

- `models_menschen.json` hat jetzt 100 Modelle, `models_menschen_2.json` 96. Die bestehenden Teile sind
  unverändert.
- `scripts/mensch_geo.py`: `hand_fein()`, `finger_kette()`, `finger_punkte()`. Das sind Finger mit drei
  Gliedern, die sich als Faust einzeln um einen 3-cm-Griff legen.
- `scripts/mensch_figuren.py`:
  - `arm_teil(..., fein=True)`: 16 Ecken pro Ring und ein gerippter Ärmelbund (Bündchen).
  - `arm_variante()`: baut den gestreckten Arm ohne Requisiten.
- `scripts/modelle_menschen.py`: baut die Varianten.
- `scripts/spez.py`: `ARM_VARIANTEN`, `ICH_VARIANTEN` und das neue Feld `wie`.
- `scripts/bau.py` und `scripts/check_models.py`: Arm-Varianten brauchen keinen eigenen Andockpunkt; geprüft
  wird, dass der Punkt des normalen Arms existiert.
- `README.md`: Absatz „Faust- und Ich-Arme“ mit der Griffmitte jeder Figur; Modelllisten neu erzeugt.
- `andockpunkte_menschen.json` und `animationen.json` sind unverändert.

**Was das Spiel wissen muss**

- **Austauschen statt andocken:** Die Varianten ersetzen `arm_l`/`arm_r` am selben Punkt
  `<figur>_arm_l/_r`. Ursprung, Ruhehaltung und Kleidung sind gleich, also funktionieren die Animationen
  unverändert.
- **Griff:** Die Faust umschließt einen 3-cm-Griff entlang Y. Die Griffmitte relativ zum Schultergelenk
  steht pro Figur in der README; ein Werkzeug (Art `werkzeug`) kommt mit seinem Ursprung dorthin.
- **Gestreckt:** Die Varianten sind immer gestreckt, auch bei den drei Figuren, deren normaler Arm etwas
  gebeugt hält (`kunde_eilig` links, `kunde_kritiker` links, `kunde_rentner` rechts).
- **Ohne Requisiten:** Handy, Aktentasche, Notizblock, Handtasche, Stoffbeutel und Leine fehlen an den
  Varianten; Uhr und Manschetten bleiben.
- **Ich-Perspektive:** Die `spieler1_ich_*`-Arme sind für die Kamera aus Kopfhöhe gedacht. Sie haben dieselbe
  Ruhehaltung wie die normalen Arme; das Spiel bewegt sie selbst ins Bild.

## 2026-12-17 – Punkt 5: Texturen

**Neue Dateien**

- `texturen/`: 30 Bilder, für jedes der zehn Materialien `<mat>_farbe.jpg`, `<mat>_normal.jpg` und
  `<mat>_rau.jpg`.
  - Die Materialien: `holz, stein, beton, asphalt, stoff, fliese, marmor, metall, leder, pflanze`.
  - Jedes Bild hat 512 × 512 Pixel, JPG mit Qualität 85, ist nahtlos kachelbar und 4–111 KB groß.
- `texturen/texturen.json`: `meter` und `staerke` pro Material.
- `scripts/texturen.py`: macht aus den ambientCG-Paketen die Spielbilder (reines Python mit Pillow und
  numpy).

**Geänderte Dateien**

- `QUELLEN.md`: Quelle und Lizenz jeder Textur (ambientCG, CC0 1.0).
- `README.md`: neuer Abschnitt „Texturen“ mit Formeln für das Spiel; `texturen/` in der Dateiliste.
- Keine Modelle, ids oder Andockpunkte geändert.

**Was das Spiel wissen muss**

- **Farbe:** `<mat>_farbe.jpg` ist reine Struktur in Graustufen mit Mittelwert 128. Die Farbe selbst kommt
  weiter aus `farbe`. Vorschlag: `farbe × (1 + staerke × (2 × t − 1))`, dann bleibt die Farbe im Mittel
  unverändert.
- **Normal-Map:** `<mat>_normal.jpg` ist im OpenGL-Format (Grün = +v), im Tangentenraum der Box-Projektion.
- **Rauheit:** `<mat>_rau.jpg`, Weiß = rau.
- **Maßstab:** Die UV der texturierten Materialien sind in Metern, also gilt Bildkoordinate = `uv / meter`.
  Die Fliese hat 4 × 4 Platten pro Kachel; bei `meter` 1,2 ist jede Platte 30 cm groß.

## 2026-12-17 – Punkt 4: Schön-Modus

**Neue Dateien**

- `scripts/schoen.py`: der Schön-Modus. Er läuft bei jedem Bau automatisch mit und macht vier Dinge:
  Materialtausch, Fasen, Normalen und AO-Bake.

**Geänderte Dateien**

- Alle 383 Modelle in allen 13 Dateien sind neu gebaut.
  - Unverändert: ids, Größen (Bounding Box auf den mm genau), Ursprünge, Ausrichtung, `andockpunkte.json`
    und `animationen.json`.
  - Dreiecke: zusammen +6,7 % (166.536 → 177.766). Pro Modell sind es höchstens 30 % mehr, und alle
    bleiben unter ihrer Grenze.
- `scripts/bau.py`: `fertig()` ruft Materialtausch, Fasen und Normalen auf. Die Vorschau-Materialien dunkeln
  mit AO ab (nur in Blender).
- `scripts/build_models.py`: backt nach dem Bauen das AO.
- `scripts/run.py`: kennt `"ao": false` im Auftrag für schnelle Probebauten.
- `scripts/modelle_welt3.py`: Die Böden von `laden_1` und `laden_2` (Café, Terrakotta) sind `fliese`, der von
  `laden_3` ist `marmor`.
- `scripts/modelle_welt6.py`: Der Lobby-Boden von `hochhaus_eingang` ist `marmor`.
- `README.md`: neuer Abschnitt „Schön-Modus“; Dreiecke und Materialien der Modelllisten sind neu erzeugt.
- `previews/`: alle Vorschaubilder, jetzt mit Fasen und AO.
- `blender/tycoon_modelle.blend`.

**Was das Spiel wissen muss**

- **Neue Materialtypen in bestehenden Modellen.** Sie stehen seit Punkt 1 in der Liste und kommen jetzt
  wirklich vor:

  | Material | Modelle |
  |---|---|
  | `asphalt` | `strasse_gerade`, `strasse_kurve`, `strasse_kreuzung`, `zebrastreifen` |
  | `wasser` | `pfuetze`, `brunnen`, `pool` |
  | `gummi` | `fahrrad_rad`, `pkw_rad`, `bus_rad`, `roller_rad`, `sportwagen_rad`, `lkw_rad` |
  | `spiegel` | `glasfassade`, `hochhaus_eingang`, `hochhaus_etage` |
  | `leder` | `buerostuhl`, Sattel am `fahrrad`, `sofa`, Hocker an der `bar`, Unterlage am `chefschreibtisch`, Polsterränder an `roulette_tisch`, `blackjack_tisch`, `poker_tisch` und `wuerfeltisch` |
  | `fliese` | Boden von `laden_1` und `laden_2` |
  | `marmor` | Boden von `laden_3` und der Lobby von `hochhaus_eingang` |

  `laden_1`, `laden_2`, `laden_3` und `hochhaus_eingang` haben dadurch je ein Teil mehr.
- **`ao`:** Jedes Teil hat jetzt `ao` (0–255 pro Ecke), außer in den Bodenplatten `pflaster`, `strasse_*`,
  `zebrastreifen`, `gehweg` und `rasen`.
  - Glas, Spiegelglas und leuchtende Flächen haben 255.
  - Empfehlung: `ao / 255` aufs indirekte Licht, oder einfach Farbe × (0,35 + 0,65 × ao / 255).
- **Normalen:** `nor` enthält die geglätteten Normalen (Auto-Smooth 35°) und die gehärteten Normalen der
  Fasen. Das Spiel nimmt sie unverändert.
- **Spiegelnde Böden** (`fliese`, `marmor`, `wasser`) liegen exakt waagerecht; `pruefen.py` prüft das.

## 2026-12-17 – Punkt 3: Zubereitung

**Neue Dateien**

- `models_zubereitung.json`: 39 Modelle mit zusammen 10.022 Dreiecken (0,44 MB).
- `models/<id>.json` und `previews/<id>.png` für alle 39 Modelle.
- `scripts/modelle_zubereitung.py`: die Bau-Funktionen.

**Geänderte Dateien**

- `scripts/spez.py`: enthält die 39 Einträge.
- `scripts/bau.py` und `scripts/check_models.py`: kennen die neue Art `werkzeug` (Ursprung im Griffpunkt).
  Die Prüfung verlangt dafür, dass der Griffpunkt im Werkzeug liegt.
- `scripts/modelle_zubehoer.py`: `waffel_basis` nimmt jetzt optional Farben an; `waffel` und die belegten
  Waffeln sind unverändert.
- `andockpunkte.json`: neuer Rahmen `espressomaschine`.
- `README.md`: Liste, Andockteile und die Art `werkzeug` in der Ursprungstabelle.
- `blender/tycoon_modelle.blend`.
- Alle bestehenden Modelle sind unverändert.

**Neue ids**

- Waffelstand: `schneebesen`, `kelle`, `puderzucker_streuer`, `schoko_flasche`, `sahne_dose`,
  `teigschuessel`, `teig_1`, `teig_2`, `teig_3`, `mehltuete`, `ei`, `eierkarton`, `milchtuete`,
  `zuckertuete`, `waffel_teig`, `waffel_verbrannt`, `erdbeerschale`, `erdbeere`, `pappschale`,
  `limo_flasche`, `treteimer`.
- 3D-Druck: `spachtel`, `klebeband_roller`, `stuetzen`, `karton_offen`, `karton_zu`, `versandetikett`,
  `filamentrolle`, `packtisch`.
- Café: `siebtraeger`, `milchkaennchen`, `espressomaschine`, `espressomaschine_hebel`, `kaffeemuehle`,
  `kuchenvitrine`, `tasse`, `tasse_kaffee`, `kuchenstueck`, `tablett`.

**Was das Spiel wissen muss**

- **Handwerkzeuge (Art `werkzeug`):** Das sind `schneebesen`, `kelle`, `puderzucker_streuer`,
  `schoko_flasche`, `sahne_dose`, `spachtel`, `klebeband_roller`, `siebtraeger` und `milchkaennchen`.
  - Der Ursprung liegt im Griffpunkt, der Mitte des Griffs, wo die Faust sitzt. Man hängt sie also direkt an
    `<figur>_hand_l/_r`.
  - Sie liegen oder stehen wie auf dem Tisch. Liegende zeigen mit dem Arbeitsende nach −Y; stehende (Streuer,
    Flaschen, Dose, Kännchen) stehen aufrecht.
  - Zum Ablegen auf einen Tisch schiebt man sie um ihre Unterkante (negatives z) nach oben.
- **Teig:** `teig_1/2/3` haben denselben Ursprung wie `teigschuessel` und liegen genau in der Schüssel. Man
  stellt sie also an dieselbe Stelle.
  - `teig_1`: Zutaten (Milch, Mehlhaufen, zwei Eigelb).
  - `teig_2`: halb verrührt.
  - `teig_3`: glatt.
- **Waffeln:** `waffel_teig` hat die Grundfläche der `waffel` (11 × 17 cm) und ist 12 mm hoch.
  `waffel_verbrannt` hat dieselbe Form wie `waffel`.
- **Espressomaschine:** zwei Hebel docken an, `espressomaschine_hebel` (rechte Gruppe, +X) und
  `espressomaschine_hebel_2` (links).
  - Der Ursprung jedes Hebels liegt in seiner Drehachse (längs X).
  - In Ruhelage steht der Hebel oben, 25° nach vorn geneigt. Zum Ziehen dreht man positiv um +X, bis etwa
    110°.
  - Die Dampflanze sitzt rechts (+X), Heißwasser links. Bedienseite ist −Y.
- **Etiketten:**
  - `limo_flasche`: Das Etikett ist `schild` mit UV 0–1 einmal rundherum. u beginnt hinten (+Y) und läuft
    gegen den Uhrzeigersinn von oben; die Mitte vorne ist u = 0,5. v läuft von unten nach oben.
  - `versandetikett`: Die Oberseite ist `schild` mit u nach +X und v nach +Y. Es passt flach auf `karton_zu`
    (z 0,15).
- **Glas:** Vitrine, Mühlentrichter, Flasche und das Manometerglas sind `glas`. In den Vorschaubildern sind
  sie durchsichtig (nur in Blender).
- **Dreiecke:** höchstens 400 pro Teil. Größere Geräte: `espressomaschine` 841, `kuchenvitrine` 998,
  `kaffeemuehle` 444, `packtisch` 340.

## 2026-12-16 – Punkt 2: Animationen

**Neue Dateien**

- `animationen.json`: 19 Animationen mit 230 KB, nur Gelenkdrehungen. Das Format steht in der README unter
  „Animationen“.
- `QUELLEN.md`: Herkunft und Lizenz. Die Animationen sind selbst animiert, ohne Mocap und ohne Mixamo.
- `scripts/anim_geo.py`: Gelenkrechnung in reinem Python. Es enthält das Rig aus den Punkten von
  `kunde_normal`, Vorwärtskinematik, 2-Gelenk-IK, Bodenkontakt mit Abrollen, Gangarten und alle 19
  Bewegungen.
- `scripts/animationen.py`: baut in Blender das Rig `rig_menschen` (Collection „Animationen“) und eine
  Aktion `anim_<name>` pro Animation. Danach liest es jede Aktion Bild für Bild nach der Formel der Vorgabe
  aus und schreibt `animationen.json`. Die Abweichung zur Python-Rechnung liegt unter 0,2° (Rundung auf 4
  Stellen); mit `-- vorschau` rendert es Kontrollbilder.

**Geänderte Dateien**

- `README.md`: neue Abschnitte „Animationen“ und „Neu bauen“; die Tabelle „Außerdem“ ist erweitert.
- `pruefen.py`: hat sich nicht geändert und prüft `animationen.json` jetzt mit.
- `blender/tycoon_modelle.blend`: enthält jetzt das Rig und 19 Aktionen.
- Modelle, ids und Andockpunkte sind unverändert.

**Animationen** (S = Schleife, E = einmal)

- Ganzkörper:
  - `stehen` (S), `warten` (S)
  - `gehen` (S, 1,40 m/s), `gehen_langsam` (S, 0,95 m/s), `gehen_eilig` (S, 1,90 m/s), `rennen` (S, 3,80 m/s)
  - `springen` (E), `sitzen` (S), `tippen` (S), `jubeln` (E)
- Nur Oberkörper:
  - `winken`, `telefonieren`, `ruehren`, `streuen` (S)
  - `giessen`, `reichen`, `nehmen`, `bezahlen` (E)
- Nur Arme: `tragen` (S)

**Was das Spiel wissen muss**

- **Gleiche Werte für alle Figuren:** Die Quaternionen gelten relativ zur Ruhelage. Das Spiel dreht um die
  Gelenkpunkte der jeweiligen Figur aus `andockpunkte_menschen.json`. `becken_pos` und `schritt_m` werden
  mit Hüfthöhe der Figur / 0,9307 skaliert.
- **Gewichte für Rumpf, Arm und Bein:** Jeder Rumpf, Arm und jedes Bein ist ein einzelnes Modell und wird
  an Taille, Ellbogen bzw. Knie im Shader zwischen zwei Knochen übergeblendet (±7 / ±3,5 / ±4 cm, siehe
  README).
- **Fehlende Kanäle:** Bei Oberkörper- und Arm-Animationen kommen die fehlenden Kanäle aus der laufenden
  Grundanimation.
- **Gang-Schleifen:** Bild 0 ist der Fersenauftritt links, und der Standfuß rutscht höchstens 2 mm. Das
  Spiel bewegt die Figur mit `schritt_m · fps / Bilder` m/s.
- **Sitzen:** Ursprung am Boden unter der Mitte der Hüftgelenke, Stuhl mit 46 cm Sitzhöhe, Hüftgelenke
  8,8 cm über der Sitzfläche. `tippen` sitzt genauso, mit den Händen auf einer Tastatur bei 0,775 m.
- **Telefonieren:** Das Handy ist in der rechten Hand. Im Modell trägt `kunde_eilig` sein Handy links; für
  diese Animation hängt das Spiel ein eigenes Handy an `_hand_r`.

## 2026-12-16 – Punkt 1: Menschen neu gebaut

**Neue Dateien**

- `models_menschen.json` (72 Modelle, 1,26 MB) und `models_menschen_2.json` (72 Modelle, 1,28 MB):
  24 Menschen aus je 6 Teilen.
- `andockpunkte_menschen.json`: 14 Punkte pro Mensch (Meter, vom Ursprung der Figur zwischen den Füßen).
- `pruefen.py`: prüft alle Regeln ohne Blender (Format, rolle, ao, Grenzen, doppelte ids, Andockpunkte,
  Menschen, Animationen, Texturen). Rückgabe 1 bei Fehlern.
- `AENDERUNGEN.md` (diese Datei).
- `scripts/mensch_geo.py`, `scripts/mensch_figuren.py`, `scripts/mensch_extras.py` (Geometrie in reinem
  Python), `scripts/modelle_menschen.py` (baut daraus die Blender-Modelle), `scripts/mensch_vorschau.py`
  (Gruppenbilder zum Prüfen).

**Geänderte Dateien**

- `models.json`: die 18 Menschen-Modelle von `spieler1`, `kunde_normal` und `kunde_eilig` sind nach
  `models_menschen.json` umgezogen. Die Taube bleibt.
- `models_figuren.json`: die 72 Menschen-Modelle sind nach `models_menschen*.json` umgezogen. Der Hund bleibt.
- `andockpunkte.json`: die 15 Menschen-Rahmen sind nach `andockpunkte_menschen.json` umgezogen.
- `models/<id>.json` und `previews/<id>.png` aller 144 Menschen-Modelle, `README.md`, `blender/tycoon_modelle.blend`.
- Alle anderen Modelle sind unverändert.

**ids**

Umgezogen und neu gebaut, gleiche ids (je `<figur>_kopf`, `_rumpf`, `_arm_l`, `_arm_r`, `_bein_l`, `_bein_r`):
`spieler1`, `spieler2`, `spieler3`, `spieler4`, `kunde_normal`, `kunde_eilig`, `kunde_vip`, `kunde_kritiker`,
`kunde_kind`, `kunde_rentner`, `verkaeufer`, `buero`, `arbeiter`, `croupier`, `tuersteher`.

Neu (je dieselben 6 Teile): `kundin`, `kundin_eilig`, `verkaeuferin`, `buero_frau`, `jogger`, `teenager`,
`einkaeuferin`, `herr_hut`, `studentin`.

Neue Andockpunkte pro Figur (zusätzlich zu den 6 Gelenken): `<figur>_knie_l`, `_knie_r`, `_ellbogen_l`,
`_ellbogen_r`, `_taille`, `_hand_l`, `_hand_r`, `_auge`.

**Was das Spiel wissen muss**

- Ursprung jedes Teils ist sein Gelenk: Kopf am Halsansatz (der Hals gehört zum Kopf), Rumpf in der Beckenmitte
  zwischen den Hüftgelenken, Arm im Schultergelenk, Bein im Hüftgelenk. Die Gelenkpunkte haben sich gegenüber
  den alten Figuren verschoben – immer die Werte aus `andockpunkte_menschen.json` nehmen.
- Ruhehaltung: gerade stehend, Füße hüftbreit, Zehen nach −Y, Arme ~5° abgespreizt, Handflächen zum Körper,
  Blick geradeaus. Links ist +X.
- `rolle` steht an Haut (`mat: "haut"`), Haaren und Bart (`mat: "haare"`), Oberteil, Hose, Schuhen und
  Akzenten (Krawatte, Kappe, Stirnband …). Teile ohne `rolle` (Sohlen aus `gummi`, Augen, Brillen, Taschen,
  Uhren, Schmuck, Handy) behalten ihre Farbe.
- Wer etwas trägt, hat es im haltenden Arm, und dieser Arm ist im Ellbogen gebeugt (schwingt beim Gehen
  nicht): `kunde_eilig` Handy links (78°), Aktentasche rechts (gestreckt); `kunde_kritiker` Notizblock links
  (72°); `kunde_rentner` Hundeleine rechts (28°); `kundin_eilig` Handtasche rechts; `einkaeuferin`
  Stoffbeutel rechts. Der Punkt `_hand_l/_r` liegt immer an der Hand, wie sie im Modell ist (also gebeugt).
  Den Rucksack der `studentin` trägt der Rumpf.
- Hundeleine: das Ende liegt am Halsband des Hundes, wenn `hund` bei (−0,45, −0,55, 0) m vom Rentner steht
  (beide schauen nach −Y).
- Der Handy-Bildschirm von `kunde_eilig` ist ein `leuchtend`-Teil in `kunde_eilig_arm_l` (emit 0,8, UV 0–1).
- Geschlecht und Größe (Scheitel, ohne Haare/Hut; zusammengesetzt mit Haaren gemessen):
  `spieler1`–`spieler4` Mann 1,78 m; `kunde_normal` Mann 1,76; `kunde_eilig` Mann 1,80; `kunde_vip` Frau 1,72;
  `kunde_kritiker` Mann 1,77; `kunde_kind` Junge 1,25; `kunde_rentner` Mann 1,70 (leicht gebeugt);
  `verkaeufer` Mann 1,79; `buero` Mann 1,80; `arbeiter` Mann 1,82; `croupier` Frau 1,70; `tuersteher` Mann 1,92;
  `kundin` 1,66; `kundin_eilig` 1,68; `verkaeuferin` 1,65; `buero_frau` 1,67; `jogger` Frau 1,68;
  `teenager` Junge 1,74; `einkaeuferin` 1,64; `herr_hut` Mann 1,75; `studentin` 1,67.
- Dreiecke pro Figur 2.436 – 2.831 (Grenze 3.000), Kopf mit Haaren höchstens 900, Rumpf höchstens 900,
  jeder Arm und jedes Bein höchstens 300. Um Knie und Ellbogen liegen je 4 Ringe innerhalb ±6 cm, um die
  Taille 4–7 Ringe innerhalb ±8 cm. Arme und Beine reichen 2–3 cm in den Rumpf.
- Frisuren (11): kurz strubbelig, kurz mit Seitenscheitel, nach hinten gekämmt, Haarkranz mit Glatze,
  Glatze mit Vollbart, Bob, lang offen, Pferdeschwanz, Dutt, kurze Dauerwelle, kurz unter Kappe/Helm; dazu
  Bärte, Hut, Stirnband und Kopfhörer.
