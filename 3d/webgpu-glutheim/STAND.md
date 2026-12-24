# Stand: Glutheim (Welt 4) als neue WebGPU-Welt

**Zweig:** `claude/eager-einstein-71w871` · **Ordner:** `3d/webgpu-glutheim/` · Auftrag: `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_GLUTHEIM.md`

## Fertig
- Gerüst kopiert, Arbeitsordner eingerichtet, Seite startet.
- Lageplan (`bau/plan.py`), Gelände (`bau/gelaende.py`), Bergbach mit Wasserfall (`bau/bach.py`, `src/wasser.js`), Glutberg am Horizont (in `fern.bin`), eigene Oberflächen (`bau/schichten.json`).

## Als Nächstes
- Häuser, Wahrzeichen und Kleinkram (`bau/stadt.py`). Bis dahin stehen in der Seite noch die Häuser des Salzhafens; zum Ansehen `?ohne=stadt,scan,baum,effekte,spiel` anhängen.

## Fehler im Gerüst, hier behoben
- `bau/pruefung/stueck.js`: Neuere Chromium-Fassungen (159) zeigen WebGPU auf Bildschirmfotos schwarz. Das Bild wird jetzt direkt aus der Zeichenfläche geholt (`abzug`).

## Arbeitsordner neu anlegen
`bash 3d/webgpu-glutheim/bau/einrichten.sh /ein/leerer/ordner`, danach im Ordner `PY=./bl/bin/python bau/neu.sh "$PWD" seite`. `inventar.mjs`, `vergleich.mjs` und `durch.js` liegen nur in `3d/webgpu/bau/`.

## Prüfen
- `node bau/pruefung/blick.js 900 560 'name:x,y,z,zielx,ziely,zielz' ...` im Arbeitsordner: freie Kamera, mehrere Blicke in einem Ladevorgang.
