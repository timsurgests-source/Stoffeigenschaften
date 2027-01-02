# Stand: Kolbenhausen (Welt 1) als neue WebGPU-Welt

**Zweig:** `claude/epic-darwin-03yw7b` · **Ordner:** `3d/webgpu-kolbenhausen/` · **Auftrag:** `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_KOLBENHAUSEN.md` (zuerst lesen, dort stehen alle Regeln; fehlen sie, liegen sie auf dem Zweig `claude/webgpu-staedte-1-7`)

Diese Datei reicht, um in einem neuen Chat weiterzumachen. Gearbeitet wird nur in diesem Ordner. Das bisherige Kolbenhausen (`3d/kolbenhausen.html`) bleibt und läuft weiter, die neue Welt ist im Spiel nirgends verlinkt.

## Fertig
1. **Gerüst**: Kopie des fertigen Erzberg (`python3 3d/webgpu/bau/neue_stadt.py kolbenhausen Kolbenhausen 1 erzberg`). Häuser, Gelände und Spiel sind noch die von Erzberg.
2. **Spielregeln**: `src/kern1.js` ist aus `3d/kolbenhausen.html` herausgelöst (`node bau/kern1.mjs src/kern1.js`). Kolbenhausen hat keinen 2D-Kern.
3. **Lageplan**: `bau/plan.py` mit allen Orten, Wegen und Höhen.

## In Arbeit
- Gelände (`bau/gelaende.py`), Oberflächen, Himmel.

## Als Nächstes
Stadt, Spielen ohne Kern, Geschichte, Labor, Stoffmon, Leben und Ton, Prüfen.

## Entscheidungen
- Der Lageplan folgt Teil C des Auftrags. Vulkan und Schneeberge stehen weiter weg und sind größer als dort, vom Platz aus sieht man sie gleich groß, aber natürlicher.
- Pull Request nur auf ausdrückliches Ja des Nutzers. ElevenLabs kostet Guthaben und wird nur auf seinen Wunsch benutzt.
