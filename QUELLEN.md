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

Folgt mit Punkt 5. Erlaubt sind nur CC0 (ambientCG, Poly Haven) oder selbst gebacken; jede Datei wird hier
mit Quelle und Lizenz eingetragen.
