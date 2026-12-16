"""Texturen (Punkt 5): macht aus CC0-Materialien von ambientCG die Spielbilder in texturen/.

Aufruf (reines Python mit Pillow und numpy, kein Blender):

    python3 -I scripts/texturen.py <ordner> [zielordner]

<ordner> enthält pro Material einen Unterordner mit den entpackten ambientCG-Dateien des 1K-JPG-Pakets
(z. B. holz/Wood066_1K-JPG_Color.jpg, …_NormalGL.jpg, …_Roughness.jpg). Welches Paket zu welchem Material
gehört, steht in QUELLEN unten und in QUELLEN.md.

Pro Material entstehen drei 512×512-JPGs (Qualität 85, nahtlos kachelbar, je höchstens 150 KB):

- <mat>_farbe.jpg: nur die Struktur als Graustufen, Mittelwert 128. Das Spiel rechnet farbe × Bild / 128.
  Großflächige Helligkeitsunterschiede sind herausgefiltert, damit die Kachelung nicht auffällt.
- <mat>_normal.jpg: Normal-Map im OpenGL-Format (grün = +v), nach dem Verkleinern neu normiert.
- <mat>_rau.jpg: Rauheit, weiß = rau.

Dazu kommt texturen/texturen.json mit „meter“ (wie viele Meter eine Kachel abdeckt) und „staerke“ (0–1, wie
stark das Spiel Struktur und Normal-Map einsetzt).
"""

import json
import os
import sys

import numpy as np
from PIL import Image

GROESSE = 512
QUALITAET = 85
MAX_BYTES = 150 * 1024

# Material: (ambientCG-Id, meter, staerke, Kontrast der Struktur (Standardabweichung in Grauwerten),
#            Anteil der großflächigen Unterschiede, der herausgefiltert wird)
QUELLEN = {
    "holz": ("Wood066", 0.8, 0.7, 30, 0.8),
    "stein": ("Granite002B", 0.5, 0.5, 26, 0.9),
    "beton": ("Concrete034", 2.0, 0.6, 18, 0.95),
    "asphalt": ("Asphalt031", 1.5, 0.7, 24, 0.9),
    "stoff": ("Fabric030", 0.15, 0.6, 22, 0.9),
    "fliese": ("Tiles002", 1.2, 0.8, 26, 0.5),
    "marmor": ("Marble012", 1.2, 0.5, 22, 0.6),
    "metall": ("Metal009", 0.5, 0.4, 14, 0.9),
    "leder": ("Leather037", 0.25, 0.6, 18, 0.9),
    "pflanze": ("Grass004", 0.6, 0.8, 30, 0.9),
}


def _datei(ordner, art):
    for n in sorted(os.listdir(ordner)):
        if n.endswith("_%s.jpg" % art) or n.endswith("_%s.png" % art):
            return os.path.join(ordner, n)
    raise FileNotFoundError("%s: kein *_%s" % (ordner, art))


def _kachel_verkleinern(img, groesse=GROESSE):
    """Verkleinert ein kachelbares Bild so, dass es kachelbar bleibt: 3×3 nebeneinander legen, verkleinern,
    die Mitte ausschneiden (sonst ziehen die Filter am Rand fremde Werte herein)."""
    w, h = img.size
    gross = Image.new(img.mode, (3 * w, 3 * h))
    for i in range(3):
        for j in range(3):
            gross.paste(img, (i * w, j * h))
    klein = gross.resize((3 * groesse, 3 * groesse), Image.LANCZOS)
    return klein.crop((groesse, groesse, 2 * groesse, 2 * groesse))


def _weich_kachel(a, sigma):
    """Gauß-Weichzeichnung mit Umlauf (kachelbar) über FFT."""
    h, w = a.shape
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    filt = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(a) * filt))


def _speichern(img, pfad, mittel=None):
    """JPG mit Qualität 85; bei mittel=128 wird so lange nachgestellt, bis das gespeicherte Bild den Mittelwert
    trifft. Ist die Datei zu groß, wird das Bild ganz leicht weichgezeichnet (Qualität bleibt 85)."""
    a = np.asarray(img, dtype=np.float64)
    weich = 0.0
    for _ in range(12):
        b = a
        if weich > 0:
            if b.ndim == 2:
                b = _weich_kachel(b, weich)
            else:
                b = np.stack([_weich_kachel(b[..., k], weich) for k in range(b.shape[2])], axis=-1)
        versatz = 0.0
        # festes Zittern unter einer Graustufe: sonst bewegt ein Versatz unter 0,5 große einfarbige Flächen
        # (Fliesen) beim Runden gar nicht, und der Mittelwert bleibt daneben
        zittern = np.random.default_rng(1).uniform(-0.5, 0.5, b.shape) if mittel is not None else 0.0
        for _ in range(6):
            out = Image.fromarray(np.clip(np.round(b + versatz + zittern), 0, 255).astype(np.uint8), img.mode)
            out.save(pfad, "JPEG", quality=QUALITAET, optimize=True, progressive=False, subsampling=0
                     if img.mode == "RGB" else -1)
            if mittel is None:
                break
            m = np.asarray(Image.open(pfad), dtype=np.float64).mean()
            if abs(m - mittel) < 0.25:
                break
            versatz += mittel - m
        if os.path.getsize(pfad) <= MAX_BYTES:
            return weich
        weich += 0.35
    raise RuntimeError("%s bleibt über %d Bytes" % (pfad, MAX_BYTES))


def farbe(ordner, kontrast, filter_anteil):
    img = Image.open(_datei(ordner, "Color")).convert("RGB")
    img = _kachel_verkleinern(img)
    a = np.asarray(img, dtype=np.float64)
    lum = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    grob = _weich_kachel(lum, GROESSE / 8)
    lum = lum - filter_anteil * (grob - grob.mean())
    s = lum.std()
    if s > 1e-6:
        lum = (lum - lum.mean()) * (kontrast / s)
    lum = np.clip(lum + 128.0, 0, 255)
    return Image.fromarray(np.round(lum).astype(np.uint8), "L")


def normal(ordner):
    img = Image.open(_datei(ordner, "NormalGL")).convert("RGB")
    img = _kachel_verkleinern(img)
    n = np.asarray(img, dtype=np.float64) / 127.5 - 1.0
    n[..., 2] = np.maximum(n[..., 2], 0.05)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return Image.fromarray(np.round((n + 1.0) * 127.5).clip(0, 255).astype(np.uint8), "RGB")


def rau(ordner):
    img = Image.open(_datei(ordner, "Roughness")).convert("L")
    return _kachel_verkleinern(img)


def naht(pfad):
    """Sprung über die Kachelkante im Verhältnis zum Sprung zwischen Nachbarpixeln (≈ 1 = nahtlos)."""
    a = np.asarray(Image.open(pfad).convert("L"), dtype=np.float64)
    innen = (np.abs(np.diff(a, axis=1)).mean() + np.abs(np.diff(a, axis=0)).mean()) / 2
    kante = (np.abs(a[:, 0] - a[:, -1]).mean() + np.abs(a[0, :] - a[-1, :]).mean()) / 2
    return kante / innen if innen > 0 else 0.0


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    quelle = sys.argv[1]
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ziel = sys.argv[2] if len(sys.argv) > 2 else os.path.join(repo, "texturen")
    os.makedirs(ziel, exist_ok=True)
    meta = {"version": 1, "texturen": {}}
    for mat, (aid, meter, staerke, kontrast, filt) in QUELLEN.items():
        ordner = os.path.join(quelle, mat)
        bilder = {"farbe": (farbe(ordner, kontrast, filt), 128), "normal": (normal(ordner), None),
                  "rau": (rau(ordner), None)}
        zeile = [mat, aid]
        for art, (img, mittel) in bilder.items():
            pfad = os.path.join(ziel, "%s_%s.jpg" % (mat, art))
            weich = _speichern(img, pfad, mittel)
            m = np.asarray(Image.open(pfad), dtype=np.float64).mean()
            zeile.append("%s %d KB Mittel %.1f Naht %.2f%s" % (art, (os.path.getsize(pfad) + 1023) // 1024, m,
                                                             naht(pfad), " weich %.2f" % weich if weich else ""))
        meta["texturen"][mat] = {"meter": meter, "staerke": staerke}
        print(" | ".join(zeile))
    with open(os.path.join(ziel, "texturen.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
