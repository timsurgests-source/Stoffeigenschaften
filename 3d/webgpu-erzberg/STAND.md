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

9. **Leben und Ton**
   - Tiere (`src/tiere.js`, `bau/tiere.py`): sechs Dohlen mit 26 Sitzplätzen und ein Schwarm am Markt, zwei Gruppen Rehe (merken auf ab 21 m, flüchten ab 8 m), Ziegen auf der Weide und der Terrasse (kommen zum Forscher), fünf Fledermäuse im Stollen und nachts drei draußen, zwei Hasen, die schlafende Katze auf der Bank vor der Goldschmiede.
   - Ton (`src/ton.js`, Orte in `src/orte.js` `GERAEUSCHE FLUSS HOLZ`, Schnittliste `bau/klang.py`): zehn Dauerklänge an festen Orten (Hochofen, Loren, Seil, Kran, Fluss, Wasserrad, Dampf …), Einzelklänge aus dem Betrieb (`WERK`, mit Schall-Laufzeit), Schritte je nach Boden (Stein, Gras, Kies, Holz), im Stollen Hall und gedämpfte Stadt, aus der Ferne Turmuhr, Zug und Eule, Schichtglocke, eine ruhige eigene Melodie. Tagsüber singen Vögel in 14 Bäumen (`SINGEN` in `src/orte.js`), jeder Baum in seiner Tonhöhe. **Nur gemessen, nicht gehört.**
10. **Weniger Rechenlast**: Häuser und Felsen haben zusätzliche grobe Dreieckslisten für die Ferne (`packen.mjs … .06,.15`, Auswahl in `src/netze.js` `weitDazu`), Bäume eine dritte, ferne Fassung und eigene Listen für den Schatten, der ferne Schatten der Stadt ist ein einziges Netz (`schattenFertig` in `src/scan.js`). Auf Stufe 2 sind es jetzt höchstens 1,3 Millionen Dreiecke (vorher 2,1) und 160 bis 260 Zeichenbefehle. Beim Start werden 129 Dateien mit zusammen 46,7 MB geladen (Grenze 50).

11. **Aufgeräumt und nachgebessert**: Nicht mehr benutzte Teile aus Glutheim und Salzhafen sind entfernt (gut 900 Zeilen, vier Bauskripte, `src/wellen.js`). Doppelt liegende Flächen haben jetzt mindestens 1 cm Abstand (sichtbar überlappend 32 → 5 m²). Fuß der Kesselwand ist ein weicher Schuttfuß ohne Zacken, die Goldader ist weißer Quarz mit Gold, das Erz glitzert fein und rund. Goldene Kugeln schweben dicht über ihrem Ding (`k` in `ALLTAG`). Kein Gegenstand steckt mehr in einem anderen, nichts steht mitten auf einem Weg, und der Erzzug fährt überall frei durch (gefunden mit `bau/pruefung/stehen.py`: eine Birke im Gleis, Blumenkästen in Bänken, Fässer in Mulde und Lore, Schilder und Hydranten auf dem Weg).

12. **Weniger Grafikspeicher**: Vom Himmel bleibt nur das Bild der aktuellen Tageszeit im Speicher (`src/himmel.js`). Im Labor gibt die Stadt Schattenkarte, Himmelsbild und Bodenkarten frei, draußen gibt der Raum Oberflächen, Schattenkarten und Fensterblick frei (`stadtRuht`, `stadtWacht` in `src/labor.js`, `raumRuht` in `src/laborraum.js`). Alles entsteht beim nächsten Bild von selbst neu. Schattenkarten haben 16 statt 24 Bit Tiefe (`flicken` in `bau/buendeln.mjs`), im Bild ist kein Unterschied zu sehen. Gemessen in iPad-Größe auf Stufe 2: Stadt 343 MB, Labor 338 MB (Grenze 350, anfangs waren es bis zu 480 und 445).

13. **Schnittmodell vom Hochofen** (`bau/modellofen.py` baut, was fest ist, `src/modellofen.js` bewegt den Rest): Es steht neben Otto an der Gießhalle. Während Ottos Aufgabe (Fenster `ofen5` im 2D-Spiel) steht die Kamera davor. Die fünf Felder hängen als Schilder an den Anschlüssen und lassen sich dort antippen. Zu jeder Frage fährt die Kamera an die passende Stelle: Koks vor den Düsen, Erz im Schacht, Schlacke auf dem Eisen. Vor der Aufgabe ist das Modell kalt und verweist auf Otto. Danach arbeitet es für immer: Erz und Koks sinken, unten glüht es, die Schlacke schwimmt auf dem Eisen, beide laufen in ihre Pfannen, der Kübel fährt. „Ansehen“ erklärt es auf drei Seiten mit Beschriftung.

14. **Nahrunde**: An allen Häusern, Hallen und Wegen aus der Nähe nachgesehen (`bau/pruefung/wandpunkte.py` sucht 30 Stellen dicht vor Wänden). Stahl sieht jetzt aus wie Stahl (vorher Holzbretter): glatter Lack mit abgeplatzten Roststellen an Förderturm, Hallen, Kran, Brücke und Treppen, die gepflegte Lok und das Schnittmodell sind frisch lackiert. Die untere Brücke ist wirklich rostig. Brennholz besteht aus gespaltenen Scheiten und liegt nur bis unter die Fensterbänke, am Stollen liegen runde Grubenhölzer. Die Ufermauer hat einen durchgehenden Randstein unter dem Geländer. Warntafeln sind gelb beschriftet. In den Containern liegt der Schrott bis an die Wände und steckt nicht mehr hindurch, der Kran heißt gut lesbar „MAGDA“. Um die goldenen Kugeln kreist ein heller Ring, damit man sie auch vor gelben Birken sieht (`kugelnBau` in `src/spiel.js`).

15. **Kartenrand**: Das grobe Fernland ragte an vielen Stellen durch den Boden der Karte (1200 m²), hatte Stufen an der Grenze und glänzte wie eine Straße. Jetzt ist es genau an der Grenze abgeschnitten (`ausserhalb` in `bau/gelaende.py`). Dazwischen liegt ein 8 m breiter, feiner Randstreifen mit demselben Material wie der Boden der Karte. Das Fernland übernimmt am Rand die Bodenfarben der Karte und wird nach außen langsam zu Wiese und Wald (`rand` in `src/gelaende.js`). Die beiden Feldwege laufen in Bögen weiter ins Tal (`wegMitte`), der Bach fließt sichtbar aus der Karte hinaus. Die fernen Bäume haben doppelt so feine Bilder (512 statt 256 Punkte je Baum).

## Als Nächstes
Alles aus dem Auftrag ist fertig und geprüft. Am 27.12.2026 hat der Nutzer Ja zum Zusammenführen gesagt. Danach liegt die Welt hier: https://timsurgests-source.github.io/Stoffeigenschaften/3d/webgpu-erzberg/ (im Spiel nicht verlinkt).
- Auf einem echten iPad ansehen und anhören: Tempo, Klang, Bedienung. Das ging hier nicht (der Prüfrechner hat keine Grafikkarte).
- Entscheidung des Nutzers: Bekommt die neue Welt im Spiel einen Knopf?
- Kartenrand (Punkt 15) und halb im Boden steckende Stoffmon: am 27.12.2026 auf Wunsch des Nutzers auch in Salzhafen und Glutheim behoben, die kleineren Fehler des Gerüsts (Liste unten) am 28.12.2026.
- Weitere Änderungen: neuer Zweig vom Hauptzweig, neuer Pull Request, wieder nur auf sein ausdrückliches Ja.

Ideen für später, nicht verlangt: Leute, die herumgehen (gibt es in keiner der neuen Welten).

## Entscheidungen
- Anfangszeit ist ein Nebelmorgen im Herbst. Der Nebel lichtet sich mit jedem Kapitel (`DUNST` in `src/ablauf.js`, `U.dunst`: 1 = dichter Nebel, 0 = klar).
- Der Lageplan folgt dem Auftrag, nicht der 2D-Karte. Darum haben die Wegweiser eigene Texte.
- Nach dem Finale steht Aurelius beim Wertstoffhof, wie Mira es im Spiel sagt.
- Was sich nach Kapitel k ändert, heißt in `bau/stadt.py` `vor_k…` und `nach_k…`; `wechselSetzen` schaltet es um.
- Der Magnetkran trägt nur Eisen und Stahl, Kupfer und Aluminium liegen getrennt. Thermit brennt im Freien, alle halten Abstand.
- Die Wandtafel im Labor zeigt „Vom Erz zum Metall“. Sie zeigt absichtlich nicht die Redoxreihe und nicht die Zeitleiste, denn das sind Aufgaben im Spiel.
- **Der geprüfte Wald bleibt stehen:** `bau/baeume.py` übernimmt die Bäume aus `assets/baum.json` und lässt nur weg, was inzwischen zugebaut ist. Sonst würde jede kleine Änderung an der Stadt Hunderte Bäume verschieben. Mit `NEU=1` davor entsteht ein neuer Wald, danach alle Orte, Szenen und Begegnungen ansehen.
- Pull Request nur auf ausdrückliches Ja des Nutzers. ElevenLabs kostet Guthaben und wird nur auf seinen Wunsch benutzt.

## Gut zu wissen
- Maße: x Osten, z Süden, y oben. Hausrichtung g: 0 West, 90 Süd, 180 Ost, 270 Nord. Im Bauteil-Rahmen zeigt u nach rechts, v nach oben, w nach außen.
- Am Stollen gibt es zwei Böden: `h.npy` ist der begehbare, `h_bild.npy` der gezeichnete (Berg über dem Stollen), `loch.npy` sind die Öffnungen.
- Reihenfolge beim Bauen: `gelaende.py`, dann `stadt.py`, dann die Bäume (brauchen `platz.npy`, `stadt.json`, `karte.gz`). Haben sich Baumschatten geändert, `stadt.py` noch einmal.
- `SCHNELL=1` vor `stadt.py` baut ohne eingerechnetes Licht (14 s). **So nie sichern**, erst mit vollem Licht (65 s).
- **Oberflächen für Bauteile:** `stahl` ist gestrichener Stahl in jeder Farbe mit Roststellen, `stahl_neu` derselbe Lack ohne Rost, `lack` sind gestrichene **Holzbretter** (Türen, Läden, Schilder). `rost` ist blankes Blech mit Rost: kühl getönt (Rot kleiner als Blau) bekommt es rötlichen Hüttenstaub, warm getönt sieht es stark verrostet aus. Das Muster steht in `src/stadt.js` (`art` 15 und 16).
- Besondere Stoffe in `netz.py`: `GLUT ERZ ADER` (Glut, Erzbrocken, Goldader), `BLANK` (blankes Metall), `LACK`. Goldenes besser als `putz` mit `LACK`: Die Schicht `kupfer` hat grüne Patina.
- Ein Versuch im Freien bekommt in `src/versuche.js` ein Feld `hof` (Ort, Drehung, Plätze der Leute). `src/labor.js` wechselt dann von selbst mit einer Blende auf den Hof und zurück (`hofWechsel`). Helle Lichter dort nachts abschwächen (`hl` im Thermitversuch), weil die Kamera nachts heller belichtet.
- Laborraum bauen: `labor_tex.py`, `node ktx.mjs auftrag_labor.json`, `labor.py`, `node packen.mjs labor_roh/labor fertig/labor.netz`, `uebernehmen.sh`, `buendeln.mjs`. Der Raum hat eigene Oberflächenarten (`GLANZ MATT LICHT TAFEL LACK STEIN GLUT METALL` in `labor.py`), bei `GLUT` bestimmt der Rotwert die Helligkeit.
- Die Grubenlampen im Stollen brennen auch am Tag (`lampenAn` in `src/gelaende.js`, `U.grube`), alle anderen Laternen nur abends und nachts (`U.lampen`).
- Steht der Begegnungskamera etwas im Weg, das nicht auf der Laufkarte ist: in `IMWEG` (`src/orte.js`) eintragen. Den fahrenden Erzzug beachtet `platz` in `src/fang.js` selbst (`betrieb.belegt`).
- **Tiere bauen:** `bash bau/neu.sh tiere`. Die Körper haben eine durchgehende Haut (`haut=` in `bau/tiere.py`: verschmilzt die Teile und mischt die Knochen weich), darum 14 Zahlen je Punkt statt 11 (`bau/figuren.mjs`) und zwei Knochen je Punkt (`src/figuren.js`). Alle Figuren zusammen dürfen höchstens 2048 Knochen haben (`PLATZ`), `rundum.js` meldet den Stand (zuletzt 1722).
- **Ton bauen:** `./bl/bin/python bau/klang.py bau klang_roh fertig/klang` (25 s). Was es an Aufnahmen gibt, steht in `Q`; einige Klänge sind gerechnet (Magnet, Schichtglocke, Erz verladen).
- **Nur einzelne Oberflächen neu:** `NUR=weg ./bl/bin/python bau/schichten.py`, danach `node ktx.mjs bau/auftrag_bilder.json 0/3` (auch `1/3`, `2/3`).
- Lampenlicht hat eine weiche Obergrenze, die von der Farbe der Fläche abhängt (`lampLicht` in `src/gelaende.js`), sonst brennen helle Wände nachts weiß aus. Unter Dächern und Brücken wirft der Boden Licht zurück (`src/stadt.js`).
- Steile Böschungen neben Straßen- und Bahnbrücke sind Fels statt gedehntes Pflaster (`kopf_` in `bau/gelaende.py`).
- Zweige der Birken luftig lassen (`birkenzweig` in `bau/zweige.py`): Dichte Bündel sehen von weitem aus wie Riesenblätter.
- **Nie zwei Flächen genau aufeinander legen**, mindestens 1 cm Abstand, sonst flimmern sie. Prüfen: erst `stadt.py`, dann `SCHNELL=1 ./bl/bin/python bau/pruefung/herkunft.py` und `ZEILEN=30 ./bl/bin/python bau/pruefung/deckung.py`. Das nennt Ort und Zeile der Ursache. Was übrig ist (Schienenstöße, Wandrippen, Unterseiten), hat auf beiden Flächen dieselbe Farbe und ist nicht zu sehen.
- **Etwas verschoben oder dazugestellt?** `SCHNELL=1 ./bl/bin/python bau/pruefung/stehen.py` (45 s) nennt Dinge, die ineinander stecken, auf Wegen oder im Gleis stehen oder schweben. Mit `BEI='x,z,r'` davor steht da auch, was an einem Ort schon ist. Mit `LEUTE=leute.json` prüft es auch, ob Leute oder Stoffmon in etwas stecken (wie die Liste entsteht, steht in der Datei). Schilder zum Lesen haben ihren Ort zweimal: in `bau/stadt.py` und in `SCHILDER` (`src/orte.js`). Übrig bleiben gewollte Berührungen (Rohre an den Winderhitzern, Laternen und Blumenkästen an Hauswänden, Felsen aneinander).
- **Bilder der Zweige und Rinden neu:** `bash bau/neu.sh "$PWD" laub`. Fichte, Farn und Strauch entstehen aus den Bildern von Glutheim, die Birkenzweige sind gerechnet.
- **Schnittmodell:** Innenmaße (`HOHL`) und Orte der Anschlüsse stehen in `bau/modellofen.py` und noch einmal in `src/modellofen.js` (`weite`, `ANSCHLUSS`), also immer beide ändern. Die Farbe der Glut nach der Höhe steht in `src/stadt.js` (`ofenGlut`). Die Kamera geht nie weiter als 6,2 m zurück, weil dahinter eine Birke hängt.
- Die Lichtberechnung der Stadt würfelt bei jedem Bau ein wenig. Zwei Bauten sind deshalb nie Byte für Byte gleich, auch wenn sich nichts geändert hat.
- In Szenen `danach.push(…)` für alles, was im Dunkeln zurückgesetzt wird. Wer der Kamera im Weg steht, wird für die Einstellung unsichtbar.

- Das Netz des Stufenbergs darf nicht über die Bergmitte hinausreichen (`bau/gelaende.py`, `np.maximum(fuss(p_)-qq,0)`), sonst hängt die oberste Fläche auf der anderen Seite in der Luft.
- `src/kern.js` ist mit dem Hauptzweig vom 26.12.2026 (Pull Request 58) verglichen und unverändert.

## Fehler des Gerüsts, hier behoben
Seit dem 28.12.2026 auch in Salzhafen und Glutheim behoben. Drei davon gab es dort nie: Nebel vor dem Himmel, eckiges Glitzern im Boden, Nähte an Felswänden. Dieselben eckigen Körner hatten aber zwei Haufen im Salzhafen (Schwefel und Eisen, Salz und Sand). Tabellen gibt es im Salzhafen nicht.
- `bau/netz.py`, `rohr`: Der Querschnitt verdrehte sich an Knicken. Die Querachse wird jetzt mitgeführt.
- `src/himmel.js`: Dichter Bodennebel lag nicht vor dem Himmel, Berge standen wie ausgeschnitten davor.
- `src/oberflaeche.js`: „Tippen zum Überspringen“ überlappte auf kleinen Bildschirmen den Szenentext, steht jetzt oben.
- `src/figuren.js`: Stoffmon steckten zur Hälfte im Boden, weil ihr Nullpunkt in der Körpermitte liegt. `heb` stellt sie auf die Füße; bei schwebenden ist `h` jetzt der Abstand der Füße vom Boden.
- `src/stadt.js`: Glitzern funktionierte nur auf der Südhälfte der Karte und war eckig (aus negativen Zahlen wurde immer dieselbe Zufallszahl). Jetzt mit `toIVec3()` und runden Körnern.
- `src/stadt.js`: Die feinen Wellen im Fensterglas flimmerten aus der Ferne, jetzt mit fester Bildstufe (`.level(3)`).
- `src/gelaende.js`: An gebogenen Felswänden gab es senkrechte Nähte, wo das Muster die Richtung wechselt. Die Grenze ist jetzt ausgefranst (`quer`).
- `src/fenster.js`: In der Tabelle im Laborheft brachen auf schmalen Handys „vorher“ und „rostbraun“ mitten im Wort um. Die Meldungen oben (`.toast`, `#meldung`) waren nur halb so breit wie möglich.
- `bau/packen.py`, `innen`: Messpunkte für das Licht lagen in Mulden manchmal hinter der eigenen Fläche (schwarze Flecken).
- `bau/neu.sh`: bricht jetzt beim ersten Fehler ab (`set -eo pipefail`).
- `src/himmel.js`: Jede besuchte Tageszeit blieb mit 37 MB im Grafikspeicher liegen. `src/start.js`: Die Zeichenfläche hatte einen unbenutzten Tiefenpuffer (9 MB auf dem iPad), jetzt `depth:false`.
- `src/labor.js`: Stadt und Labor hielten ihre großen Bilder gleichzeitig im Speicher (siehe Punkt 12 oben).
- `bau/gelaende.py`: Das grobe Fernland überlappte die Karte um 5 m und ragte durch den Boden, siehe Punkt 15 oben. Nachgemessen am 27.12.2026: in Glutheim rund 2000 m², in Salzhafen rund 1700 m².
- `src/baeume.js`: Die fernen Bäume zeigten aus der Nähe grobe Klötzchen (Bildkompression), jetzt feinere Bilder und schärfere Bildstufe.
- `src/spiel.js`: In engen Gängen verschwand der Forscher bei Begegnungen, weil die Folgekamera zu nah war.
- `src/szenen.js` (28.12.2026): Fiel im Finale beim Zurückschalten der Tageszeit das Netz aus, blieb die Kamera hängen. Jetzt geht die Szene weiter und es bleibt bei der Tageszeit, die gerade da ist.

## Bekannte Schwächen
- Erzbrocken sind ganz aus der Nähe etwas eckig.
- Hier nicht prüfbar: echtes iPad und Safari, echte Geschwindigkeit, wie der Ton klingt.

## Arbeitsordner neu anlegen
```
bash 3d/webgpu-erzberg/bau/einrichten.sh <Arbeitsordner>                 # außerhalb des Projekts, etwa 1 Minute
cd <Arbeitsordner> && PY=./bl/bin/python bash bau/neu.sh "$PWD" stadt    # lädt fehlende Vorlagen, baut Gelände, Stadt, Bäume und noch einmal die Stadt: gut 3 Minuten
```
Am 26.12.2026 in einem leeren Ordner ausprobiert: Es entsteht dieselbe Stadt (gleiche Laufkarte, gleiche Orte). Nur einzelne Teile gehen auch, siehe Kopf von `bau/neu.sh` (`seite` bündelt nur `src/` zu `probe.js`).

## Prüfen
Mehr dazu in `3d/webgpu-glutheim/STAND.md`, Abschnitt „Prüfen“. Schon auf Welt 5 umgestellt und ohne Fehler gelaufen:
- `durch.js` (ganze Geschichte, 21 Aufträge, 25 s) und `rundum.js` (alles andere ansprechen, 40 s), jeweils über `stueck.js`
- `speicher.js` (Spielstand, Wechsel zum bisherigen Erzberg und zurück, Bus) und `tippen.js 390 720` (84 echte Tipps)
- Grafikspeicher in iPad-Größe: `node bau/pruefung/speicherbild.js webgpu-erzberg 1180 820 2 2` (mit `LAB=1` davor im Labor)
- Rechenlast an 16 Orten: Kopf von `bau/pruefung/zaehlen.js` · Lautstärke an 16 Orten und je Klang: Kopf von `bau/pruefung/ton.js`
- Aus der Nähe ansehen: `./bl/bin/python bau/pruefung/wandpunkte.py 30` nennt 30 gleichmäßig verteilte Standpunkte vor Wänden (x, z, Blickrichtung in Grad: 0 Ost, 90 Süd)
- Kartenrand nach Änderungen am Gelände: `./bl/bin/python bau/pruefung/fernrand.py` (soll 0 m² und Stufen unter 0,5 m melden)
- Eine Begegnung ansehen: siehe Kopf von `bau/pruefung/begegnung.js`
- Ottos Aufgabe am Schnittmodell ansehen: `node bau/pruefung/stueck.js 1180 820 4 "auf|2|stell('otto');A.B.ev(\"UI.of=null;openScreen('ofen5')\");for(let i=0;i<25;i++){vor(.1);await pause(4)}"`, das fertige Modell mit Kapitel 5 und `stell('modell')`
- Eine Szene ansehen: `node bau/pruefung/stueck.js 700 430 4 'bild|3|await zu();await szene(5,2.6)'` zeigt die Szene nach Kapitel 4 nach 2,6 s
- Versuche schnell ansehen, ohne Stadt: `FREI=.02,.98,.05,.95 node bau/pruefung/labor.js 560 400 'bild|zink|.5|mittag|'` (Name, Versuch, Fortschritt 0 bis 1, Tageszeit)
- Im echten Spiel hält `labor.fest={an:true,x:'thermit',ph:'run',p:.4}` einen Versuch an einer Stelle fest
