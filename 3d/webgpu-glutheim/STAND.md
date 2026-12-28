# Stand: Glutheim (Welt 4) als neue WebGPU-Welt

**Zweig:** `claude/eager-einstein-71w871`, am 25.12.2026 auf das Ja des Nutzers ins Hauptprojekt übernommen · **Ordner:** `3d/webgpu-glutheim/` · **Auftrag:** `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_GLUTHEIM.md` (zuerst lesen, dort stehen alle Regeln)

## Fertig
1. **Gerüst** kopiert, Arbeitsordner, Seite startet.
2. **Gelände**: Lageplan (`bau/plan.py`), Höhen, Bergbach mit Wasserfall (fließt hinter der Karte weiter, `BACH_FERN`), Glutberg am Horizont, eigene Oberflächen (`bau/schichten.json`).
3. **Stadt**: alle Häuser und Wahrzeichen, Straßen, Mauern, Laternen, Kleinkram, Wald, Felsen, eingerechnetes Licht und Schatten (`bau/stadt.py`, `haeuser.py`, `wahrzeichen.py`, `anlagen.py`, `ausbau.py`).
4. **Spiel**: Das unveränderte 2D-Spiel läuft unsichtbar in einem Rahmen (`#core`) und liefert Aufgaben, Gespräche, Quiz, Labor, Team und Spielstand. `src/kern.js` ist die Brücke (wird von `bau/kern.mjs` erzeugt), `src/ablauf.js` verbindet beides, `src/fenster.js` gibt den Fenstern des 2D-Spiels das Aussehen der Stadt.
5. **Geschichte**: fünf Kapitel-Szenen und Finale (`src/szenen.js`).
6. **Brennlabor** als Raum (`bau/labor.py`, `src/laborraum.js`, `src/labor.js`) mit allen 12 Versuchen auf dem Tisch (`src/versuche.js`, Geräte `src/geraete.js`, Flammen, Funken, Rauch, Glut `src/feuer.js`). Schritte und Wertung bleiben im 2D-Spiel. Während ein Versuch läuft, ist das Fenster des 2D-Spiels nur durchsichtig, nicht verschoben (sonst bremst Safari es aus).
7. **Stoffmon**: sechs wilde Arten im Aschefeld und im Steinbruch, zwei seltene am Brennlabor (nur wenn sie im Team sind), ab Teamstufe 3 die entwickelte Form. Begegnung in 3D (`src/fang.js`): Futter fliegt, Stoffmon schüttelt den Kopf, hüpft ins Forscherglas oder läuft weg. Ob eins kommt und welches Futter passt, entscheidet weiter das 2D-Spiel (`UI.enc`). Man kann ein sichtbares Stoffmon auch antippen und Futter anbieten.

8. **Leben und Ton**: Dohlen am Schlauchturm, Hund an der Feuerwache (begrüßt, läuft mit, setzt sich), Katze am Ofen, Feuersalamander am Bach, Hase, Fledermäuse am Abend, Falter (`bau/tiere.py`, `src/tiere.js`, `src/effekte.js`). Geräusche aus CC0-Aufnahmen (`bau/klang.py`, `src/ton.js`, Orte und Lautstärken in `src/orte.js`, `GERAEUSCHE`).

9. **Geprüft und aufgeräumt** (Liste unten bei „Geprüft“).

## Als Nächstes
- Auf einem echten iPad ansehen: Tempo, Klang, Bedienung. Das ging hier nicht (der Prüfrechner hat keine Grafikkarte).
- Entscheidung des Nutzers: Bekommt die neue Welt im Spiel einen Knopf?
- Erzberg (Welt 5) kann jetzt auf Glutheim aufbauen (Starttext in `3d/webgpu/AUFTRAG_NEUE_STADT.md`).
- Weitere Änderungen: neuer Zweig vom Hauptzweig, neuer Pull Request, wieder nur auf sein ausdrückliches Ja.

## Entscheidungen
- Tageszeit am Anfang ist der frühe Abend. Der Lageplan folgt dem Auftrag, nicht der 2D-Karte. Darum haben die Wegweiser eigene Texte (`src/orte.js`).
- Dateien, die mit dem Salzhafen gleich sind, werden nicht kopiert: `woher()` in `src/welt.js` lädt sie aus `../webgpu/assets/`. `bau/uebernehmen.sh` kopiert nur, was sich unterscheidet.
- „Neues Kapitel“ wird zurückgehalten, bis die Szene in der Stadt gelaufen ist (`B.halt()`), auch wenn das Kapitel im Labor geschafft wurde.
- Die neue Welt ist im Spiel nirgends verlinkt. Das entscheidet der Nutzer.
- Schatten: Die Sonne hat zwei Schattenkarten. Die nahe (bis 40 m) sieht die Ebenen 0 und 2, die ferne nur Ebene 3 (`src/start.js`). Vereinfachte Schattennetze heißen `name` (nah) und `name~` (fern, `bau/schattennetz.mjs`). Das halbiert die Dreiecke im Schatten.
- Körbe, Fässer, Eimer und Obst sind selbst gebaut (`bau/orte.py`), weil die eingescannten Modelle beim Vereinfachen Löcher bekamen. `LAGE` in `bau/scan_tex.py` und `BILDER` in `src/scan.js` lassen deren Bilder aus.
- Flächen, die aufeinanderliegen, brauchen im Bauprogramm mindestens 5 mm Abstand, in Teilen über die ganze Stadt (`klein`, `laternen`, `mauern`, `vor_k4`) lieber 8 bis 12 mm, weil `packen.mjs` die Punkte rundet (Raster bis 3 mm). Teile an gemeinsamen Ecken (Ecksteine, Zaunpfosten, Pfeiler) baut nur, wer zuerst kommt: `M.neu(ort)` in `bau/netz.py`.
- Kartenrand (seit 27.12.2026): Das grobe ferne Land beginnt erst 8 m hinter der Karte. Dazwischen liegt ein feiner Randstreifen mit demselben Material wie der Boden (`bau/gelaende.py`, `src/gelaende.js`). Wege, Pflaster und Fels laufen darin in Wiese aus, die übrigen Bodenfarben gehen nach außen weich in die Fernfarben über (`aus`, `rand`, `weich`).
- Nach jedem Kameraschnitt vergisst die Kantenglättung das alte Bild zweimal (`B.neustart()`, `B.takt()` in `src/bild.js`), sonst verschmieren Vögel und feine Kanten.

## Bekannte Mängel
- Der eingescannte Hydrant ist aus der Nähe etwas eckig.

## Geprüft
- Alle 48 Orte sind zu Fuß erreichbar (330 Wege, `weg_test.mjs`).
- Alle 19 Aufträge vom neuen Spiel bis zum Abzeichen, mit den fünf Kapitelszenen (`durch.js`), dazu alle Leute, Türen, Schilder, Truhen, Alltagsfunde, Liga-Kämpfe, Fang aller Arten, Menüs, Alltagsproben (`rundum.js`): 0 Fehler.
- Echte Fingertipps statt Klicks aus dem Programm, Handy hochkant (390 × 720 und 360 × 640) und iPad quer (`tippen.js`): 0 Fehler. Die anderen Tests merken nicht, wenn etwas Unsichtbares über den Knöpfen liegt, darum nach Änderungen an Fenstern immer auch `tippen.js` laufen lassen.
- Spielstand: neu laden, Wechsel ins bisherige Glutheim und zurück, Bus (`speicher.js`): gut.
- Flimmern: Zwei Flächen genau aufeinander flimmern, sobald sich die Kamera bewegt. Das Suchprogramm `deckung.py` fand davon 94 m² (Fensterbänke, Ecksteine, Balken, Bustür), jetzt sind es 0,04 m² an Stellen, die man nicht sieht. Dazu flimmerten die Markisen, weil ihnen die Koordinaten für das Muster fehlten.
- Leistung im Bild mit allen Schatten: 0,7 bis 1,5 Mio. Dreiecke, 132 bis 255 Zeichenbefehle (nur im Anflug kurz etwas mehr). Reserve, falls ein Gerät ruckelt: Funkenstadts sparsame Fassung für ferne Stadtteile (`packen.mjs`, `netze.js`), hier brächte sie etwa ein Zehntel weniger.
- Größe: 42 MB zum Laden, mit Labor und allen Tageszeiten 51 MB. Grafikspeicher auf dem iPad (Stufe 2): Stadt 342 MB, im Labor etwa 330 MB, nach einem Besuch im Labor etwa 365 MB (die beiden letzten aus einem kleineren Bild hochgerechnet; Ziel im Auftrag: 350 MB). Handy (Stufe 0): Stadt rund 260 MB.
- Probeweise mit dem Hauptzweig (Stand 25.12.2026, mit Funkenstadt) zusammengeführt: keine Konflikte, das ganze Spiel läuft auch dort fehlerfrei durch. Als Vorlage ausprobiert (`neue_stadt.py erzberg Erzberg 5 glutheim`): Die Kopie wird angelegt und startet ohne Fehlermeldung.
- Neubau aus einem leeren Arbeitsordner: Stadt, Bäume und Labor entstehen wieder, nur das eingerechnete Licht rauscht minimal anders.

- Kartenrand am 27.12.2026: Fernes Land ragt nirgends mehr durch den Boden (vorher 1990 m²). Rundgang am Rand mit 36 Blicken nach draußen, dazu Mittag, Abend und Nacht am Bach: keine Kante, kein Flimmern.
- Stoffmon am 27.12.2026: Die Füße sind bei allen Arten auf 1 cm genau am Boden, Kugeli hüpft, Knalli, Lufti und Oxygenia schweben.
- Kleinere Fehler am 28.12.2026: ganzes Spiel, alle Leute und Versuche, 61 echte Tipps, 330 Wege, Spielstand und Bus noch einmal ohne Fehler. Bilder vorher und nachher verglichen, Dreiecke und Zeichenbefehle unverändert, doppelte Flächen weiter 0,04 m². Zweimal ins Labor und wieder hinaus: Bild jedes Mal vollständig.

## Fehler im Gerüst, hier behoben
- Am 28.12.2026 aus Erzberg übernommen (dort gefunden, Ursachen in `../webgpu-erzberg/STAND.md`):
  - `bau/netz.py`, `rohr`: Der Querschnitt verdrehte sich an Knicken. Die Brezel über der Bäckerei hatte zwei Kerben, der orange Feuerwehrschlauch war in der Mitte eingeschnürt. 195 verdrehte Stellen in der Stadt, jetzt noch 11 in den haarfeinen Drähten der Stahlwolle.
  - `bau/packen.py`, `innen`: Lichtpunkte, die in einem Stein oder Balken steckten, waren schwarz. Sie werden jetzt herausgesetzt.
  - `bau/neu.sh`: bricht beim ersten Fehler ab (`set -eo pipefail`).
  - `src/himmel.js`, `src/start.js`, `src/labor.js`, `src/laborraum.js`: Grafikspeicher. Nur der Himmel der laufenden Tageszeit bleibt geladen, die Zeichenfläche hat keinen unbenutzten Tiefenpuffer mehr, und im Labor gibt die Stadt Himmel, Bodenkarten und Schattenkarten frei (`stadtRuht`), draußen das Labor seine Bilder (`raumRuht`).
  - `src/baeume.js`, `bau/baeume.py`: ferne Bäume mit 512 statt 256 Punkten und schärferer Bildstufe.
  - `src/stadt.js`: Die feinen Wellen im Fensterglas flimmerten aus der Ferne.
  - `src/oberflaeche.js`, `src/fenster.js`: „Tippen zum Überspringen“ steht oben (lag quer gehalten auf dem Szenentext), Meldungen nutzen die ganze Breite, in Tabellen zerreißt auf schmalen Handys kein Wort mehr.
  - `src/spiel.js`: Der Forscher bleibt bei Begegnungen sichtbar, auch wenn die Folgekamera ganz nah steht.
- `src/figuren.js`: Stoffmon steckten zur Hälfte im Boden, weil ihr Nullpunkt in der Körpermitte liegt. `heb` stellt sie auf die Füße; bei schwebenden (`src/orte.js`, `h`) ist die Höhe jetzt der Abstand der Füße vom Boden.
- `bau/gelaende.py`: Das grobe Fernland überlappte die Karte und ragte an vielen Stellen durch den Boden, siehe Entscheidungen, Kartenrand.
- `bau/neu.sh`: In einem frischen Arbeitsordner brach der Bau von Stadt und Labor ab, weil die vereinfachten Modelle fehlten. Jetzt holt sich das Skript, was fehlt, und baut in der richtigen Reihenfolge.
- `bau/pruefung/stueck.js`: Neuere Chromium-Fassungen (159) zeigen WebGPU auf Bildschirmfotos schwarz. Das Bild wird jetzt direkt aus der Zeichenfläche geholt (`abzug`). `echt.js` hat den Fehler noch: Die Meldungen stimmen, das Bild ist schwarz.
- Aus Funkenstadt übernommen (dort gefunden, Liste in deren `STAND.md`):
  - `src/gras.js`, Zeile 58: Ein Kommentar verschluckte `m.normalNode`. Alle Halme bekamen das falsche Licht: mittags zu dunkel, in der Ferne dunkle Tupfen. In der laufenden Welt nachgeprüft, alle Gras-Stufen nutzen die Zeile jetzt.
  - `src/welt.js` (`funkeln`, `schein`), `src/bild.js`, `bau/buendeln.mjs`: Die Glättung über mehrere Bilder zerlegte schnelle Funken und Flammen, die Nachschärfung machte schwarze Ränder daraus. Schnelles Licht trägt jetzt ein Merkmal und wird frisch gezeigt. Lichtscheine und Rauch schreiben keine Bewegungsdaten mehr (`ohneBewegung`). Beim Bündeln werden dafür zwei Stellen in three.js geändert; passt eine neue Fassung nicht mehr, bricht das Bündeln mit einer Meldung ab.
  - `src/baeume.js`: Stamm und Laub genau zwischen Kamera und Figur werden durchsichtig (`U.loch`).
  - `bau/gelaende_netz.mjs`: Der Boden besteht aus gleichmäßigen Dreiecken, ohne hauchdünne Splitter an den Plattenrändern.
  - `bau/netz.py`: Kästen mit breiter Fase hatten an den acht Ecken kleine Löcher.
  - `bau/packen.py`, `src/baeume.js`: Lampenlicht ganz nah an der Lampe weicher, sonst waren Wände und Laub daneben überbelichtet.
  - `src/stadt.js`: Am Tag fällt Himmelslicht in die Zimmer hinter den Fenstern.
  - `src/oberflaeche.js`, `src/spiel.js`: Auf Handys im Hochformat steht der Labor-Knopf neben den runden Knöpfen und der Auftrag darunter (vorher lag der Auftrag auf 360 Punkten Breite unter dem Buch-Knopf). Der Zielstern weicht der Auftragstafel aus.

## Arbeitsordner neu anlegen
`bash 3d/webgpu-glutheim/bau/einrichten.sh /ein/leerer/ordner`, dann in diesem Ordner:
- `PY=./bl/bin/python bau/neu.sh "$PWD" seite` bündelt `src/` neu (10 s). Statt `seite` auch `stadt` (2 Minuten), `labor` (1 Minute), `gelaende`, `baum`, `figuren`, `tiere` (nach `baum` noch einmal `stadt`). Beim ersten Mal lädt das Skript die nötigen Vorlagen selbst (Stadt 140 MB, Labor 65 MB) und baut Boden, Stadt und Bäume einmal ganz (etwa 6 Minuten). Ton: `./bl/bin/python bau/klang.py bau <Aufnahmen> <Ziel>`.
- Weitere Vorlagen von Poly Haven braucht nur, wer Bilder ändert: `python3 -I bau/hole.py schichten` (Oberflächen), `baeume` (Zweige, Rinde), `himmel`. Die Namen stehen oben in `hole.py`.

## Prüfen (im Arbeitsordner, ohne Grafikkarte dauert jedes Bild einige Sekunden)
- Stadt ansehen: `N=4 Q='&ohne=effekte,spiel&zeit=abend' S=.75 node bau/pruefung/blick.js 760 470 'name:x,y,z,zielx,ziely,zielz' …` → `bl_name.png`
- Versuche ansehen, ohne Stadt und Spiel: `FREI=.02,.98,.05,.95 S=.6 N=5 T_=12 node bau/pruefung/labor.js 760 480 'name|magnesium|.5|abend|' …` → `la_name.png` (Versuch, Fortschritt 0 bis 1, Tageszeit)
- Spielen: `S=.7 node bau/pruefung/stueck.js Breite Höhe Kapitel 'name|bilder|js' …` → `st_name.png`. Kapitel 0 = neues Spiel, 6 = alles geschafft. Helfer: `geh(id)`, `zu()`, `kern(css)`, `klick(css)`, `vor(s)`, `warteAuf(f,ms)`, `szene(k,s)`. Schneller mit `Q='&ohne=wasser,scan,baum,gras,pfuetzen,effekte'`.
- Fenster des 2D-Spiels einzeln: `node bau/pruefung/kernbild.mjs 1180 820 hintergrund.png 'name|js' …` → `kb_name.png`
- Alles durchspielen (je etwa 40 s, ohne Bilder): `Q='&ohne=wasser,scan,baum,gras,pfuetzen' S=.2 L_=20000 node bau/pruefung/stueck.js 390 720 0 "durch|0|$(cat bau/pruefung/durch.js)"`, ebenso mit Kapitel 6 und `rundum.js`
- Echte Tipps: `node bau/pruefung/tippen.js 390 720` und `… 1180 820` (je 45 s)
- Wege: `node bau/pruefung/weg_test.mjs` · Spielstand: `node bau/pruefung/speicher.js` · echter Start: `node bau/pruefung/echt.js 390 720 '?stufe=0' 45000`
- Doppelte Flächen suchen (nach jeder Änderung am Bauprogramm der Stadt): `SCHNELL=1 ./bl/bin/python bau/pruefung/herkunft.py` (35 s, merkt sich die Bauzeile jedes Dreiecks), dann `./bl/bin/python bau/pruefung/deckung.py` (20 s, listet die Stellen mit ihrer Bauzeile)
- Flimmern messen: `node bau/pruefung/flimmer.js 700 430 'name:x,y,z,zielx,ziely,zielz' …` → `fl_name.png`, unruhige Stellen sind rosa umrandet (höchstens zwei bis drei Blicke in zwei Minuten)
- Dreiecke und Zeichenbefehle an acht Orten: `Q='' S=.2 L_=20000 node bau/pruefung/stueck.js 390 300 1 "z|0|$(cat bau/pruefung/zaehlen.js)"`
- Lautstärke: `VOR=bau/pruefung/tonmesser.js Q='&ohne=wasser,scan,baum,gras,pfuetzen' node bau/pruefung/stueck.js 390 300 1 "t|0|return pegel(3000)"`
