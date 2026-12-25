# Stand: Glutheim (Welt 4) als neue WebGPU-Welt

**Zweig:** `claude/eager-einstein-71w871` · **Ordner:** `3d/webgpu-glutheim/` · **Auftrag:** `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_GLUTHEIM.md` (zuerst lesen, dort stehen alle Regeln)

## Fertig
1. **Gerüst** kopiert, Arbeitsordner, Seite startet.
2. **Gelände**: Lageplan (`bau/plan.py`), Höhen, Bergbach mit Wasserfall, Glutberg am Horizont, eigene Oberflächen (`bau/schichten.json`).
3. **Stadt**: alle Häuser und Wahrzeichen, Straßen, Mauern, Laternen, Kleinkram, Wald, Felsen, eingerechnetes Licht und Schatten (`bau/stadt.py`, `haeuser.py`, `wahrzeichen.py`, `anlagen.py`, `ausbau.py`).
4. **Spiel**: Das unveränderte 2D-Spiel läuft unsichtbar in einem Rahmen (`#core`) und liefert Aufgaben, Gespräche, Quiz, Labor, Team und Spielstand. `src/kern.js` ist die Brücke (wird von `bau/kern.mjs` erzeugt), `src/ablauf.js` verbindet beides, `src/fenster.js` gibt den Fenstern des 2D-Spiels das Aussehen der Stadt.
5. **Geschichte**: fünf Kapitel-Szenen und Finale (`src/szenen.js`).
6. **Brennlabor** als Raum (`bau/labor.py`, `src/laborraum.js`, `src/labor.js`) mit allen 12 Versuchen auf dem Tisch (`src/versuche.js`, Geräte `src/geraete.js`, Flammen, Funken, Rauch, Glut `src/feuer.js`). Schritte und Wertung bleiben im 2D-Spiel. Während ein Versuch läuft, ist das Fenster des 2D-Spiels nur durchsichtig, nicht verschoben (sonst bremst Safari es aus).
7. **Stoffmon**: sechs wilde Arten im Aschefeld und im Steinbruch, zwei seltene am Brennlabor (nur wenn sie im Team sind), ab Teamstufe 3 die entwickelte Form. Begegnung in 3D (`src/fang.js`): Futter fliegt, Stoffmon schüttelt den Kopf, hüpft ins Forscherglas oder läuft weg. Ob eins kommt und welches Futter passt, entscheidet weiter das 2D-Spiel (`UI.enc`). Man kann ein sichtbares Stoffmon auch antippen und Futter anbieten.

## Als Nächstes
- **Schritt 8 Leben und Ton**: Tiere (Krähen am Schlauchturm, Feuersalamander am Bach, Hund an der Feuerwache, Fledermäuse am Abend, Glühwürmchen im Wald), Geräusche. In `src/tiere.js` und `bau/tiere.py` steht noch der Salzhafen.
- **Schritt 9 Prüfen**: Checkliste in `AUFTRAG_NEUE_STADT.md`, Abschnitt 8. Danach den Nutzer fragen, ob ein Pull Request angelegt werden soll.

## Entscheidungen
- Tageszeit am Anfang ist der frühe Abend. Der Lageplan folgt dem Auftrag, nicht der 2D-Karte. Darum haben die Wegweiser eigene Texte (`src/orte.js`).
- Dateien, die mit dem Salzhafen gleich sind, werden nicht kopiert: `woher()` in `src/welt.js` lädt sie aus `../webgpu/assets/`. `bau/uebernehmen.sh` kopiert nur, was sich unterscheidet.
- „Neues Kapitel“ wird zurückgehalten, bis die Szene in der Stadt gelaufen ist (`B.halt()`), auch wenn das Kapitel im Labor geschafft wurde.
- Die neue Welt ist im Spiel nirgends verlinkt. Das entscheidet der Nutzer.

## Bekannte Mängel
- Zu viel auf einmal im Bild: 1,9 bis 2,3 Mio. Dreiecke und 306 bis 378 Zeichenbefehle am Markt und an der Feuerwache. Ziel sind 1,5 Mio. und etwa 250.
- Kleinigkeiten: Windrad der Wetterstation und Lampions sind schlicht, an den Stufen der Feuerschale schmale Lichtspalten, die Tafel „Wasserwerk“ berührt Fensterbögen.

## Fehler im Gerüst, hier behoben
- `bau/pruefung/stueck.js`: Neuere Chromium-Fassungen (159) zeigen WebGPU auf Bildschirmfotos schwarz. Das Bild wird jetzt direkt aus der Zeichenfläche geholt (`abzug`). `echt.js` hat den Fehler noch: Die Meldungen stimmen, das Bild ist schwarz.

## Arbeitsordner neu anlegen
`bash 3d/webgpu-glutheim/bau/einrichten.sh /ein/leerer/ordner`, dann in diesem Ordner:
- `PY=./bl/bin/python bau/neu.sh "$PWD" seite` bündelt `src/` neu (10 s). Statt `seite` auch `stadt`, `labor`, `gelaende`, `baum`, `figuren` (nach `baum` noch einmal `stadt`).
- Vorlagen von Poly Haven braucht nur, wer Bilder oder Modelle ändert: `./bl/bin/python -I bau/hole.py …` (Namen stehen in `LIZENZEN.md`).

## Prüfen (im Arbeitsordner, ohne Grafikkarte dauert jedes Bild einige Sekunden)
- Stadt ansehen: `N=4 Q='&ohne=effekte,spiel&zeit=abend' S=.75 node bau/pruefung/blick.js 760 470 'name:x,y,z,zielx,ziely,zielz' …` → `bl_name.png`
- Versuche ansehen, ohne Stadt und Spiel: `FREI=.02,.98,.05,.95 S=.6 N=5 T_=12 node bau/pruefung/labor.js 760 480 'name|magnesium|.5|abend|' …` → `la_name.png` (Versuch, Fortschritt 0 bis 1, Tageszeit)
- Spielen: `S=.7 node bau/pruefung/stueck.js Breite Höhe Kapitel 'name|bilder|js' …` → `st_name.png`. Kapitel 0 = neues Spiel, 6 = alles geschafft. Helfer: `geh(id)`, `zu()`, `kern(css)`, `klick(css)`, `vor(s)`, `warteAuf(f,ms)`, `szene(k,s)`. Schneller mit `Q='&ohne=wasser,scan,baum,gras,pfuetzen,effekte'`.
- Fenster des 2D-Spiels einzeln: `node bau/pruefung/kernbild.mjs 1180 820 hintergrund.png 'name|js' …` → `kb_name.png`
- Echter Start: `node bau/pruefung/echt.js 390 720 '?stufe=0' 45000`
- `inventar.mjs`, `vergleich.mjs` und `durch.js` liegen nur in `3d/webgpu/bau/`. Die Ortsliste in `weg_test.mjs` ist noch die des Salzhafens.
