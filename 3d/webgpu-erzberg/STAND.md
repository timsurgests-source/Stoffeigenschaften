# Stand: Erzberg (Welt 5) als neue WebGPU-Welt

**Zweig:** `claude/confident-euler-6a5y74` · **Ordner:** `3d/webgpu-erzberg/` · **Auftrag:** `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_ERZBERG.md` (zuerst lesen, dort stehen alle Regeln)

Diese Datei reicht, um in einem neuen Chat weiterzumachen. Gearbeitet wird nur in diesem Ordner. Das bisherige Erzberg (`3d/welt.html?w=5`) bleibt und läuft weiter, die neue Welt ist im Spiel nirgends verlinkt.

## Fertig
1. **Gerüst**: Kopie des fertigen Glutheim (`python3 3d/webgpu/bau/neue_stadt.py erzberg Erzberg 5 glutheim`), auf Welt 5 umgestellt.
2. **Lageplan, Gelände, Oberflächen, Himmel** (`bau/plan.py`, `gelaende.py`, `bach.py`, `schichten.json`, `src/gelaende.js`, `himmel.js`, `licht.js`): Stufenberg aus einer Formel (nah und fern gleich), Fluss mit Wasserfall, Kessel mit Goldader, Stollen, Halde, Herbstwiese, vier Tageszeiten (Nebelmorgen, Goldener Herbsttag, Abendglut, Mondnacht), Talnebel in Stufen.
3. **Stadt** (`bau/stadt.py` ruft alles auf; Bauteile in `haeuser.py wahrzeichen.py ausbau.py anlagen.py orte.py`, neu für Erzberg `zeche.py huette.py revier.py kleines.py`): Zechenhaus, Förderturm, Hüttenlabor, Hochofen mit Gießhalle, Hammerwerk mit Wasserrad, Erzbahn mit zwei Brücken, Stollen, Schrottplatz mit Magnetkran, Museum, Goldschmiede, begehbarer Schmuckladen, 13 Wohnhäuser. Fotogescannte Dinge in `kulisse.py`. Bäume: `zweige.py erzberg` und `baeume.py` (Birke, Lärche, Fichte, Büsche, Farn).
4. **Betrieb** (`src/betrieb.js`): Seilscheiben, Turmuhr, Glocke, Wetterhahn, Lok „Eisenhilde“ mit fünf Wagen (hält und pfeift, wenn jemand auf dem Gleis steht), Hammer, Schrägaufzug, Kran, Abstich. Der letzte Guss glüht immer dunkelrot weiter (`REST`).
5. **Spielen** (`src/orte.js spiel.js ablauf.js stand.js`): 12 Leute, 3 Gegner, Busfahrer, 7 Türen, 3 Schilder, 3 Truhen, 10 Alltagsfunde mit eigener Nahansicht (`blick` in `orte.js`), eigener Anflug.
6. **Geschichte** (`src/szenen.js`): fünf Szenen (Förderturm, Zug und Silber · Goldschmiede und Wetterhahn · Kupferguss und Hammerwerk · Thermit, Abstich und Brücke · Schrottplatz, Marktstand, klare Sicht, Goldader, Aurix und Fest bei Nacht). Danach steht die alte Tageszeit wieder ein.

7. **Hüttenlabor** (`src/laborraum.js labor.js versuche.js geraete.js feuer.js`, `bau/labor.py labor_tex.py labor_scans.json`): Raum mit Tiegelofen, Abzugshaube, Kettenzug mit Gießpfanne, Amboss, Barren, Koks, Erzproben am Fenster und zwei Wandtafeln. Alle neun Versuche in 3D: Silberoxid, Kupferoxid erhitzen, Metalle in der Flamme, Zinkpulver, Kupferoxid mit Kohlenstoff, mit Eisen, mit Silber, Magnesium in Kohlenstoffdioxid, Thermitverfahren. Das Thermitverfahren läuft draußen auf dem Hof neben der Gießhalle, mit Absperrung und Abstand.
8. **Stoffmon** (`src/orte.js` MON, `src/fang.js`, `src/figuren.js`): sechs wilde (Rosti und Erzi, Kupfi auf der Halde, Zinki im Stollen, Alumi und Schlacki im Kessel), Thermi und Aurix auf dem Markt, alle acht Entwicklungen, Fangen in 3D überall geprüft, auch im engen Stollen. An ihren Plätzen ist das hohe Gras zertreten (`LICHTUNG` in `bau/plan.py`). Während einer Begegnung wartet der Erzzug (`betrieb.warte`).

## Als Nächstes
9. Tiere und Ton (`src/tiere.js ton.js`, `bau/tiere.py klang.py`; `betrieb.klang` ist vorbereitet) · 10. Prüfen, aufräumen (nicht mehr benutzte Teile aus Glutheim), `LIZENZEN.md`

## Entscheidungen
- Anfangszeit ist ein Nebelmorgen im Herbst. Der Nebel lichtet sich mit jedem Kapitel (`DUNST` in `src/ablauf.js`, `U.dunst`: 1 = dichter Nebel, 0 = klar).
- Der Lageplan folgt dem Auftrag, nicht der 2D-Karte. Darum haben die Wegweiser eigene Texte.
- Nach dem Finale steht Aurelius beim Wertstoffhof, wie Mira es im Spiel sagt.
- Was sich nach Kapitel k ändert, heißt in `bau/stadt.py` `vor_k…` und `nach_k…`; `wechselSetzen` schaltet es um.
- Der Magnetkran trägt nur Eisen und Stahl, Kupfer und Aluminium liegen getrennt. Thermit brennt im Freien, alle halten Abstand.
- Die Wandtafel im Labor zeigt „Vom Erz zum Metall“. Sie zeigt absichtlich nicht die Redoxreihe und nicht die Zeitleiste, denn das sind Aufgaben im Spiel.
- Pull Request nur auf ausdrückliches Ja des Nutzers. ElevenLabs kostet Guthaben und wird nur auf seinen Wunsch benutzt.

## Gut zu wissen
- Maße: x Osten, z Süden, y oben. Hausrichtung g: 0 West, 90 Süd, 180 Ost, 270 Nord. Im Bauteil-Rahmen zeigt u nach rechts, v nach oben, w nach außen.
- Am Stollen gibt es zwei Böden: `h.npy` ist der begehbare, `h_bild.npy` der gezeichnete (Berg über dem Stollen), `loch.npy` sind die Öffnungen.
- Reihenfolge beim Bauen: `gelaende.py`, dann `stadt.py`, dann die Bäume (brauchen `platz.npy`, `stadt.json`, `karte.gz`). Haben sich Baumschatten geändert, `stadt.py` noch einmal.
- `SCHNELL=1` vor `stadt.py` baut ohne eingerechnetes Licht (14 s). **So nie sichern**, erst mit vollem Licht (35 s).
- Besondere Stoffe in `netz.py`: `GLUT ERZ ADER` (Glut, Erzbrocken, Goldader), `BLANK` (blankes Metall), `LACK`. Goldenes besser als `putz` mit `LACK`: Die Schicht `kupfer` hat grüne Patina.
- Ein Versuch im Freien bekommt in `src/versuche.js` ein Feld `hof` (Ort, Drehung, Plätze der Leute). `src/labor.js` wechselt dann von selbst mit einer Blende auf den Hof und zurück (`hofWechsel`). Helle Lichter dort nachts abschwächen (`hl` im Thermitversuch), weil die Kamera nachts heller belichtet.
- Laborraum bauen: `labor_tex.py`, `node ktx.mjs auftrag_labor.json`, `labor.py`, `node packen.mjs labor_roh/labor fertig/labor.netz`, `uebernehmen.sh`, `buendeln.mjs`. Der Raum hat eigene Oberflächenarten (`GLANZ MATT LICHT TAFEL LACK STEIN GLUT METALL` in `labor.py`), bei `GLUT` bestimmt der Rotwert die Helligkeit.
- Die Grubenlampen im Stollen brennen auch am Tag (`lampenAn` in `src/gelaende.js`, `U.grube`), alle anderen Laternen nur abends und nachts (`U.lampen`).
- Steht der Begegnungskamera etwas im Weg, das nicht auf der Laufkarte ist: in `IMWEG` (`src/orte.js`) eintragen.
- In Szenen `danach.push(…)` für alles, was im Dunkeln zurückgesetzt wird. Wer der Kamera im Weg steht, wird für die Einstellung unsichtbar.

## Fehler des Gerüsts, hier behoben (in Salzhafen und Glutheim noch da)
- `bau/netz.py`, `rohr`: Der Querschnitt verdrehte sich an Knicken. Die Querachse wird jetzt mitgeführt.
- `src/himmel.js`: Dichter Bodennebel lag nicht vor dem Himmel, Berge standen wie ausgeschnitten davor.
- `src/oberflaeche.js`: „Tippen zum Überspringen“ überlappte auf kleinen Bildschirmen den Szenentext, steht jetzt oben.
- `src/figuren.js`: Stoffmon steckten zur Hälfte im Boden, weil ihr Nullpunkt in der Körpermitte liegt. `heb` stellt sie auf die Füße; bei schwebenden ist `h` jetzt der Abstand der Füße vom Boden.
- `src/spiel.js`: In engen Gängen verschwand der Forscher bei Begegnungen, weil die Folgekamera zu nah war.

## Bekannte Schwächen
- Die Zeiger der Turmuhr sind kaum zu sehen. Wandlampen überstrahlen nachts die hellen Hauswände. Das Stollenschild ist aus der Ferne schlecht lesbar.
- Beim Blick vom Start in die Straße sind es auf Stufe 2 etwa 1,8 Millionen Dreiecke (Ziel 1,5).
- Hier nicht prüfbar: echtes iPad und Safari, echte Geschwindigkeit, wie der Ton klingt.

## Arbeitsordner neu anlegen und prüfen
Wie bei Glutheim (`3d/webgpu-glutheim/STAND.md`, Abschnitte „Arbeitsordner neu anlegen“ und „Prüfen“), nur mit `3d/webgpu-erzberg/bau/einrichten.sh`. Schon auf Welt 5 umgestellt und ohne Fehler gelaufen:
- `durch.js` (ganze Geschichte, 21 Aufträge, 25 s) und `rundum.js` (alles andere ansprechen, 40 s), jeweils über `stueck.js`
- `speicher.js` (Spielstand, Wechsel zum bisherigen Erzberg und zurück, Bus) und `tippen.js 390 720` (63 echte Tipps)
- Eine Begegnung ansehen: siehe Kopf von `bau/pruefung/begegnung.js`
- Eine Szene ansehen: `node bau/pruefung/stueck.js 700 430 4 'bild|3|await zu();await szene(5,2.6)'` zeigt die Szene nach Kapitel 4 nach 2,6 s
- Versuche schnell ansehen, ohne Stadt: `FREI=.02,.98,.05,.95 node bau/pruefung/labor.js 560 400 'bild|zink|.5|mittag|'` (Name, Versuch, Fortschritt 0 bis 1, Tageszeit)
- Im echten Spiel hält `labor.fest={an:true,x:'thermit',ph:'run',p:.4}` einen Versuch an einer Stelle fest
