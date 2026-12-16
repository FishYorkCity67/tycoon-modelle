# Quellen

Herkunft und Lizenz von allem in diesem Repo. Rohdaten fremder Quellen (BVH, FBX, Bilder in voller Größe)
liegen nicht im Repo.

## Modelle

Alle Modelle in `models*.json` sind per Skript in Blender gebaut (`scripts/`). Es wurden keine fremden
Netze, Scans oder Vorlagen eingebunden.

## Animationen (`animationen.json`)

- **Quelle:** selbst animiert, per Skript in Blender (`scripts/anim_geo.py`, `scripts/animationen.py`).
  Die Bewegungen werden prozedural aus Schlüsselposen und Gelenkrechnung erzeugt: Becken- und Rumpfbewegung,
  Bodenkontakt mit Abrollen über Ferse und Ballen, 2-Gelenk-IK für Beine und Arme.
- **Gangarten:** Die Parameter (Geschwindigkeit, Schrittdauer, Anteil der Standphase, Beckenhub und
  -drehung, Armpendel) stammen aus allgemeinem Wissen der Ganganalyse. Daten wurden keine übernommen.
- **Keine** Motion-Capture-Daten, **kein** Mixamo, keine fremden Animationen.
- **Lizenz:** wie das übrige Repo.

## Texturen (`texturen/`)

Alle zehn Materialien stammen von **ambientCG** (https://ambientcg.com). Lizenz: **CC0 1.0 Universal**
(gemeinfrei, keine Namensnennung nötig; Hinweis: https://docs.ambientcg.com/license/).

- **Verwendet:** jeweils das 1K-JPG-Paket, daraus `Color`, `NormalGL` und `Roughness`.
- **Verarbeitung:** `scripts/texturen.py` verkleinert auf 512 × 512, so dass die Bilder kachelbar bleiben.
  - Die Farbe wird zu reiner Struktur: Graustufen, großflächige Helligkeitsunterschiede herausgefiltert,
    Mittelwert 128.
  - Die Normal-Map wird neu normiert.
- **Nicht im Repo:** die Pakete in voller Größe.

| Material | ambientCG-Id | Seite |
|---|---|---|
| `holz` | Wood066 | https://ambientcg.com/view?id=Wood066 |
| `stein` | Granite002B | https://ambientcg.com/view?id=Granite002B |
| `beton` | Concrete034 | https://ambientcg.com/view?id=Concrete034 |
| `asphalt` | Asphalt031 | https://ambientcg.com/view?id=Asphalt031 |
| `stoff` | Fabric030 | https://ambientcg.com/view?id=Fabric030 |
| `fliese` | Tiles002 | https://ambientcg.com/view?id=Tiles002 |
| `marmor` | Marble012 | https://ambientcg.com/view?id=Marble012 |
| `metall` | Metal009 | https://ambientcg.com/view?id=Metal009 |
| `leder` | Leather037 | https://ambientcg.com/view?id=Leather037 |
| `pflanze` | Grass004 | https://ambientcg.com/view?id=Grass004 |
