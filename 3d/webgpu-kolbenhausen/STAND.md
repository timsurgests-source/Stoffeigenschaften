# Stand: Kolbenhausen (Welt 1) als neue WebGPU-Welt

**Zweig:** `claude/epic-darwin-03yw7b` · **Ordner:** `3d/webgpu-kolbenhausen/` · **Auftrag:** `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_KOLBENHAUSEN.md` (zuerst lesen, dort stehen alle Regeln; fehlen sie, liegen sie auf dem Zweig `claude/webgpu-staedte-1-7`)

Diese Datei reicht, um in einem neuen Chat weiterzumachen. Gearbeitet wird nur in diesem Ordner. Das bisherige Kolbenhausen (`3d/kolbenhausen.html`) bleibt und läuft weiter, die neue Welt ist im Spiel nirgends verlinkt.

## Fertig
1. **Gerüst**: Kopie des fertigen Erzberg (`python3 3d/webgpu/bau/neue_stadt.py kolbenhausen Kolbenhausen 1 erzberg`). Häuser, Gelände und Spiel sind noch die von Erzberg.
2. **Spielregeln**: `src/kern1.js` ist aus `3d/kolbenhausen.html` herausgelöst (`node bau/kern1.mjs src/kern1.js`). Kolbenhausen hat keinen 2D-Kern.
3. **Lageplan**: `bau/plan.py` mit allen Orten, Wegen und Höhen.

4. **Landschaft**: `bau/landform.py` (große Form nah und fern), `bau/gelaende.py` (Karte 256 × 256 m), `bau/fern.py` (Berge, Vulkan, Küste rundum), `bau/bach.py` (Bach, Wasserfall, Lava), `src/gelaende.js` (Boden- und Fernmaterial), `src/wasser.js` (Bach, See mit Spiegelbild, Meer, Lava), `src/himmel.js`, `src/licht.js` (Frühlingsmorgen, heller Mittag, goldener Abend, Sternennacht). 24 Oberflächen in `bau/schichten.json`.

## In Arbeit
- Stadt (`bau/stadt.py` und die Bausatz-Dateien sind noch die von Erzberg). Bis sie steht, läuft die Seite nur mit `?ohne=stadt,scan,baum,gras,pfuetzen,effekte,spiel`.

## Als Nächstes
Stadt, Bäume, Spielen ohne Kern, Geschichte, Labor, Stoffmon, Leben und Ton, Prüfen.

## Entscheidungen
- Der Lageplan folgt Teil C des Auftrags. Vulkan und Schneeberge stehen weiter weg und sind größer als dort, vom Platz aus sieht man sie gleich groß, aber natürlicher.
- Die Oberflächen heißen anders als in Erzberg: `dachziegel lavastein bruch putz_alt kacheln basalt sinter asche schnee` sind neu, `halde platten ziegel blech schiefer schindel rost` gibt es hier nicht.
- Aus Kristalltal übernommen (nur gelesen, dort nichts geändert): Bodenkarten zu viert gepackt (spart Grafikspeicher), See mit Würfelbild, Himmel in Helligkeit und Farbe zerlegt.
- Pull Request nur auf ausdrückliches Ja des Nutzers. ElevenLabs kostet Guthaben und wird nur auf seinen Wunsch benutzt.
