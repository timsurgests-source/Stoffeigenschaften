# Stand: Kristalltal (Welt 7) als neue WebGPU-Welt

**Zweig:** `claude/compassionate-bardeen-ccb3qm` · **Ordner:** `3d/webgpu-kristalltal/` · **Auftrag:** `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_KRISTALLTAL.md` (zuerst lesen, dort stehen alle Regeln; fehlen sie, liegen sie auf dem Zweig `claude/webgpu-staedte-1-7`)

Diese Datei reicht, um in einem neuen Chat weiterzumachen. Gearbeitet wird nur in diesem Ordner. Das bisherige Kristalltal (`3d/welt.html?w=7`) bleibt und läuft weiter, die neue Welt ist im Spiel nirgends verlinkt.

## Fertig
1. **Gerüst**: Kopie des fertigen Erzberg (`python3 3d/webgpu/bau/neue_stadt.py kristalltal Kristalltal 7 erzberg`), auf Welt 7 umgestellt (Namen im Kern, Leute, Schilder, Alltagsfunde). Startet mit „Kapitel 1 · Kristalle im Berg“. Gelände, Häuser, Figuren und Labor sind an dieser Stelle noch die von Erzberg.

## Als Nächstes
Lageplan und Gelände (Teil C im Auftrag), dann Stadt, Geschichte, Labor, Stoffmon, Leben und Ton, Prüfen.

## Entscheidungen
- `src/modellofen.js` und `bau/modellofen.py` (Schnittmodell vom Hochofen) sind entfernt, im Kern von Welt 7 gibt es dazu nichts.
- Pull Request nur auf ausdrückliches Ja des Nutzers. ElevenLabs kostet Guthaben und wird nur auf seinen Wunsch benutzt.
