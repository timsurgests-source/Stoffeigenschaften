# Stand: Erzberg (Welt 5) als neue WebGPU-Welt

**Zweig:** `claude/confident-euler-6a5y74` · **Ordner:** `3d/webgpu-erzberg/` · **Auftrag:** `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_ERZBERG.md` (zuerst lesen, dort stehen alle Regeln)

Diese Datei reicht, um in einem neuen Chat weiterzumachen. Gearbeitet wird nur in diesem Ordner. Das bisherige Erzberg (`3d/welt.html?w=5`) bleibt und läuft weiter.

## Fertig
1. **Gerüst**: Kopie des fertigen Glutheim (`python3 3d/webgpu/bau/neue_stadt.py erzberg Erzberg 5 glutheim`), auf Welt 5 umgestellt. Kern, Leute, Stoffmon, Schilder, Truhen, Alltagsfunde, Texte und Speicher sind die von Erzberg (`src/orte.js`, `src/ablauf.js`, `src/stand.js`). Seite startet ohne Fehler. Gelände, Häuser und Szenen sind noch die von Glutheim.

2. **Lageplan, Gelände, Oberflächen, Himmel** (`bau/plan.py`, `gelaende.py`, `bach.py`, `schichten.json`, `src/gelaende.js`, `src/himmel.js`, `src/licht.js`): Stufenberg aus einer Formel (nah und fern gleich), Fluss mit Wasserfall, Kessel und Stollengraben, Erzhalde, Herbstwiese, Laub auf dem Pflaster, vier Tageszeiten (Nebelmorgen, Goldener Herbsttag, Abendglut, Mondnacht), Talnebel in Stufen.

## Als Nächstes
3. Stadt (`bau/erzberg.py` neu, `bau/stadt.py`, `kulisse.py`, `karte.py`, `baeume.py` stehen noch auf Glutheim und laufen erst nach dem Umbau) · 5. Spielen · 6. Geschichte · 7. Hüttenlabor mit 9 Versuchen · 8. Stoffmon · 9. Tiere und Ton · 10. Prüfen, aufräumen, Unterlagen

## Entscheidungen
- Anfangszeit ist ein Nebelmorgen im Herbst. Der Nebel lichtet sich mit jedem Kapitel (`DUNST` in `src/ablauf.js`, `U.dunst` in `src/welt.js`: 1 = dichter Nebel, 0 = klar).
- Der Lageplan folgt dem Auftrag, nicht der 2D-Karte. Darum haben die Wegweiser eigene Texte (`src/orte.js`).
- Nach dem Finale steht Aurelius beim Wertstoffhof, wie Mira es im Spiel sagt.
- Die neue Welt ist im Spiel nirgends verlinkt. Das entscheidet der Nutzer.
- Pull Request nur auf ausdrückliches Ja des Nutzers. ElevenLabs kostet Guthaben und wird nur auf seinen Wunsch benutzt.

## Arbeitsordner neu anlegen und prüfen
Wie bei Glutheim (`3d/webgpu-glutheim/STAND.md`, Abschnitte „Arbeitsordner neu anlegen“ und „Prüfen“), nur mit `3d/webgpu-erzberg/bau/einrichten.sh`.
