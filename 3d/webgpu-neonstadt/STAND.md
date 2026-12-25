# Neonstadt (Welt 6) als WebGPU-Welt: Stand der Arbeit

Auftrag: `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_NEONSTADT.md`. Gearbeitet wird **nur** in diesem Ordner, das bisherige Neonstadt (`3d/welt.html?w=6`) bleibt.
Zweig: `claude/great-gauss-p3om4z`. Ein neuer Chat liest zuerst diese Datei und macht unter „Als Nächstes“ weiter.

## Was fertig ist

- **Gerüst:** Kopie des fertigen Funkenstadt (Zweig `claude/gracious-ride-m0em03`, Stand d5c0faf; es ist dort laut seinem `STAND.md` fertig, aber noch nicht im Hauptzweig). Der Kern ist auf Welt 6 umgestellt: Aufträge, Gespräche, Kapitel, Elementkartei, Alltagsfunde (Speicher `w6`, `u6`), Bus, eigener Merkplatz `stoffmon3d-ort-webgpu-6`.
- **Figuren:** 14 Leute und 8 Stoffmon mit Entwicklungsform sind umgerechnet (`neu.sh … figuren`).

## Als Nächstes

1. Lageplan und Gelände (Schritt 1), danach Stadt, Spiel, Geschichte, Labor, Stoffmon, Ton, Prüfen (Reihenfolge wie im Auftrag, Abschnitt 5).

## Arbeiten

```
3d/webgpu-neonstadt/bau/einrichten.sh <Arbeitsordner>                       # einmal je Chat
cd <Arbeitsordner> && PY=./bl/bin/python bau/neu.sh "$PWD" gelaende|stadt|baeume|labor|figuren|tiere|seite
node bau/pruefung/stueck.js 900 560 '{}' 'name|10|js'                       # Bild st_name.png
```
