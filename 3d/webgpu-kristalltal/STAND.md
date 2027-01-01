# Stand: Kristalltal (Welt 7) als neue WebGPU-Welt

**Zweig:** `claude/compassionate-bardeen-ccb3qm` · **Ordner:** `3d/webgpu-kristalltal/` · **Auftrag:** `3d/webgpu/AUFTRAG_NEUE_STADT.md` und `3d/webgpu/AUFTRAG_KRISTALLTAL.md` (zuerst lesen, dort stehen alle Regeln; fehlen sie, liegen sie auf dem Zweig `claude/webgpu-staedte-1-7`)

Diese Datei reicht, um in einem neuen Chat weiterzumachen. Gearbeitet wird nur in diesem Ordner. Das bisherige Kristalltal (`3d/welt.html?w=7`) bleibt und läuft weiter, die neue Welt ist im Spiel nirgends verlinkt.

## Fertig
1. **Gerüst**: Kopie des fertigen Erzberg (`python3 3d/webgpu/bau/neue_stadt.py kristalltal Kristalltal 7 erzberg`), auf Welt 7 umgestellt.
2. **Lageplan, Gelände, Himmel** (`bau/plan.py`, `gelaende.py`, `schichten.json`, `src/gelaende.js`, `himmel.js`, `licht.js`, `wasser.js`): Salzberg in weißen, rosa und grauen Bändern mit zwei Hallen übereinander, halb zugefrorener See, vier Tageszeiten (Frostmorgen, Glitzermittag, Alpenglühen, Winternacht). **Sonnengrenze:** Morgens liegt die Stadt im Schatten, mit jedem Kapitel sinkt die Grenze (`GRENZE` in `src/licht.js`, `U.grenze`), nach Kapitel 5 erreicht die Sonne den Markt.
3. **Stadt** (`bau/stadt.py` ruft alles auf): `markt.py` (Salinenturm, Salzlabor, Salzamt, Ionenschmiede, Siedehaus, Waagehaus, Gitterwerk, Salzladen zum Hineingehen, Ionengitter, Marktstand), `saline.py` (Gradierwerk, Solebecken, Holzleitung), `berg.py` (Portale, Stollen, Bergwerk, Kaverne, Rutsche, Grubenbahn, Kanzel), `dorf.py` (Praxis mit Krankenwagen, Streufahrzeug, Wohnhäuser, Bernds Hof, Bootshäuser, Steg, Eisbahn), `schnee.py` (Schneedecken, Wehen, Eiszapfen, Salzkristalle). Bausteine: `netz.py haeuser.py wahrzeichen.py ausbau.py anlagen.py orte.py dinge.py`. Fotogescannte Dinge in `kulisse.py`, Bäume in `zweige.py` und `baeume.py` (verschneite Fichten, Birken mit Raureif, Latschen).
4. **Betrieb** (`src/betrieb.js`): Loren am Seil, Turmuhr und Glocke, große Balkenwaage, Ionenpaar und Ionengitter auf dem Markt, Sole im Becken, Boot auf dem Solesee.
5. **Spielen** (`src/orte.js spiel.js ablauf.js stand.js`): 12 Leute, 3 Gegner, Busfahrer Bodo, 8 Türen, 4 Schilder, 3 Truhen, 10 Alltagsfunde mit Nahansicht, Bergmannsrutsche, Schlittern auf dem Eis, eigener Anflug. Im Gitterwerk steht ein Kochsalz-Gitter zum Drehen (`MODELL` in `src/orte.js`, `betrieb.modell`): Ziehen dreht es, ein Knopf trennt die drei Schichten, dann sieht man die 6 Nachbarn des Na⁺ in der Mitte.
6. **Geschichte** (`src/szenen.js`): fünf Szenen (Licht im Stollen und erste Lore · Esse und Ionenpaar · das Ionengitter wächst · Sole, Dampf und Waage · geräumte Straße, Iodsalz, Halitor und Lichterfest auf dem Eis). Danach steht die alte Tageszeit wieder ein.
7. **Salzlabor** (`src/laborraum.js labor.js versuche.js geraete.js stoffe.js feuer.js`, `bau/labor.py labor_tex.py labor_scans.json`): Raum mit Kachelofen, Abzug und Blick auf den Markt. Alle acht Versuche in 3D: Kristalle unter der Lupe, Leitfähigkeit, Salzschmelze, Natrium und Chlor, Hammer-Test, Magnesium auf der Waage, Meerwasser eindampfen, Salz auf Eis. Eindampfen läuft im Siedehaus bei Sola, Salz auf Eis auf Bernds Hof.
8. **Stoffmon** (`MON` in `src/orte.js`, `src/fang.js`, `src/figuren.js`): Würfli, Solix, Streuli in der Kaverne, Katio, Anio, Gitti im Bergwerk, Leiti am Gitterwerk, Halitor am Turm, dazu alle acht Entwicklungen. Um ihre Plätze stehen keine großen Kristalle (`LICHTUNG` in `bau/plan.py`). Während einer Begegnung warten die Loren.
9. **Leben und Ton**: Tiere (`src/tiere.js`, `bau/tiere.py`: Dohlen, Gämsen, Kühe, Schneehasen, Enten, Katze, dazu drei Kinder auf Schlittschuhen), Atemwolken, Eisglitzer, Schnee rutscht vom Dach, Tropfen (`src/effekte.js`). Ton (`src/ton.js`, `GERAEUSCHE` in `src/orte.js`, Schnittliste `bau/klang.py`): Gradierwerk, Siedepfanne, Dampf, Loren, Feuer, Wind, Schritte je nach Boden (Schnee, Eis, Stein, Holz, Kies), Hall im Berg, Turmuhr, singendes Eis, Eule, eigene Wintermelodie. **Nur gemessen, nicht gehört.**
10. **Aufgeräumt**: Alles, was nur zu Erzberg gehörte, ist entfernt. Doppelt liegende Flächen sind getrennt, nichts steht mehr im Weg, Kartenrand ohne Stufen. In den Hallen und Stollen gibt es keine Löcher mehr (`bau/pruefung/loecher.py`: 8,8 Millionen Strahlen, keiner geht hindurch).

**Rechenlast** (gemessen an 16 Orten): Stufe 0 höchstens 1,19 Millionen Dreiecke und 239 Zeichenbefehle, Stufe 3 höchstens 1,60 Millionen und 257. Grafikspeicher in iPad-Größe auf Stufe 2: Stadt 348 MB, Labor 332 MB (Grenze 350). Beim Start werden 128 Dateien mit zusammen 49 MB geladen (Grenze 50).

## Als Nächstes
- Die Welt ist mit Pull Request 62 (1.1.2027, auf das Ja des Nutzers) ins Hauptprojekt gekommen. Online: https://timsurgests-source.github.io/Stoffeigenschaften/3d/webgpu-kristalltal/ · Für jeden weiteren Pull Request wieder fragen.
- Auf einem echten iPad ansehen und anhören: Tempo, Klang, Bedienung. Das ging hier nicht (der Prüfrechner hat keine Grafikkarte).
- Entscheidung des Nutzers: Bekommt die neue Welt im Spiel einen Knopf?
- Ideen für später (im Auftrag unter „Wenn Zeit bleibt“): Punktzahl für Tempo auf der Bergmannsrutsche. Die anderen zwei (Eisbahn, Gittermodell) gibt es.

## Entscheidungen
- Der Lageplan folgt Teil C des Auftrags, nicht der 2D-Karte. Darum haben die Wegweiser eigene Texte (`SCHILDER` in `src/orte.js`).
- Was sich nach Kapitel k ändert, heißt in `bau/stadt.py` `vor_k…` und `nach_k…`; `wechselSetzen` schaltet es um. Stufenlose Regler sind `U.k1` bis `U.k4`, `U.frei` (Straße geräumt) und `U.grenze`.
- Im Ionengitter ist Na⁺ klein und violett, Cl⁻ groß und grün, überall in der Stadt und im Labor gleich.
- Auf der Hauptstraße liegt vor allem Splitt, das Streufahrzeug streut sparsam (Streusalz schadet Bäumen und Boden). Der See friert zu, Solebecken und Gradierwerk nicht.
- Natrium und Chlor gibt es wie im 2D-Spiel nur als Video hinter Glas, die Salzschmelze als Lehrerversuch unter dem Abzug.
- `src/modellofen.js` und `bau/modellofen.py` (Schnittmodell vom Hochofen) sind entfernt, im Kern von Welt 7 gibt es dazu nichts.
- **Der geprüfte Wald bleibt stehen:** `bau/baeume.py` übernimmt die Bäume aus `assets/baum.json` und lässt nur weg, was inzwischen zugebaut ist. Mit `NEU=1` davor entsteht ein neuer Wald, danach alle Orte, Szenen und Begegnungen ansehen.
- Pull Request nur auf ausdrückliches Ja des Nutzers. ElevenLabs kostet Guthaben und wird nur auf seinen Wunsch benutzt.

## Gut zu wissen
- Maße: x Osten, z Süden, y oben. Hausrichtung g: 0 West, 90 Süd, 180 Ost, 270 Nord. Im Bauteil-Rahmen zeigt u nach rechts, v nach oben, w nach außen. Flächen sieht man nur von vorn: von hinten schaut man hindurch.
- **Im Berg gibt es zwei Böden**: `h.npy` ist der begehbare, `h_bild.npy` der gezeichnete (Berg darüber), `loch.npy` sind die Öffnungen. Wo man im Berg ist, sagt `innen.npy`; dort zählt kein Himmelslicht, nur Grubenlampen und Salzglanz (`src/stadt.js`). Die Lampen brennen erst nach Kapitel 1 hell.
- Der Umriss der Hallen kommt aus `hallenrand` in `bau/plan.py`. Boden, Wände und Laufkarte benutzen dieselbe Funktion. Wo Stollen und Rutsche in die Halle münden, schließt `rahmen_oeffnung` (`bau/berg.py`) den gezackten Rand hinter der Bretterwand.
- Reihenfolge beim Bauen: `gelaende.py`, dann `stadt.py`, dann die Bäume (brauchen `platz.npy`, `stadt.json`, `karte.gz`). Haben sich Baumschatten geändert, `stadt.py` noch einmal.
- `SCHNELL=1` vor `stadt.py` baut ohne eingerechnetes Licht (22 s). **So nie sichern**, erst mit vollem Licht (70 s).
- **Schnee:** Dächer, Mauern, Bänke und Zäune bekommen ihre Decke aus `bau/schnee.py` (`schneesattel schneeplatte leiste gitterhaut`). Mit `M.trocken=1.` bleibt ein Bauteil schneefrei (unter Dach). Eiszapfen: Linie in `ZAPFEN` eintragen, sie werden am Ende an einem Stück gebaut.
- Besondere Stoffe in `bau/netz.py` und `bau/schnee.py`: `FROST` (Eis), `SALZ` (durchscheinendes Salz), `IONE` (Kugeln der Ionen), `RIESEL` (Reisig, das nach Kapitel 4 nass ist), `BLANK` (blankes Metall), `LACK`.
- Orte, Rutsche, Loren, Dampf und Lampen kommen aus `bau/stadt.py` (`INFO`) nach `assets/stadt.json`. Stoffmon-Plätze stehen zweimal: `MON` in `src/orte.js` und `LICHTUNG` in `bau/plan.py`. Schilder ebenso: `bau/stadt.py` und `SCHILDER`.
- Drinnen sieht man keinen Atem (`DRINNEN` in `src/orte.js`), auf dem Eis rutscht man (`EIS`).
- Ein Versuch am Ort in der Stadt hat in `src/versuche.js` ein Feld `hof`. `src/labor.js` wechselt dann von selbst mit einer Blende dorthin und zurück.
- **Labor bauen:** `bash bau/neu.sh "$PWD" labor`. Der Raum schaut in der Stadt nach Süden auf den Markt: Raum-x zeigt nach Norden, Raum-z nach Osten.
- **Tiere bauen:** `bash bau/neu.sh "$PWD" tiere`. Alle Figuren zusammen dürfen höchstens 2048 Knochen haben (`PLATZ` in `src/figuren.js`), `rundum.js` meldet den Stand.
- **Ton bauen:** Aufnahmen holen `python3 -I bau/klang.py hol klang_roh`, schneiden `./bl/bin/python bau/klang.py bau klang_roh fertig/klang`, nach `assets/klang/` kopieren. Fehlt ein Name aus `GERAEUSCHE` in `klang.json`, bleibt nur dieser Klang still.
- **Oberflächen neu:** `NUR=weg ./bl/bin/python bau/schichten.py`, danach `node ktx.mjs bau/auftrag_bilder.json 0/3` (auch `1/3`, `2/3`). Nummern ohne eigene Datei kommen aus dem Salzhafen.
- **Eis auf dem See** ist im Gelände eine Wand bis zum Seegrund. `boden` in `src/gelaende.js` macht sie unter Wasser dunkel und matt (`unten`), sonst leuchtet sie türkis.
- **Nie zwei Flächen genau aufeinander legen**, mindestens 1 cm Abstand, sonst flimmern sie.
- Die Lichtberechnung der Stadt würfelt bei jedem Bau ein wenig. Zwei Bauten sind deshalb nie Byte für Byte gleich.
- In Szenen `danach.push(…)` für alles, was im Dunkeln zurückgesetzt wird. Wer der Kamera im Weg steht, wird für die Einstellung unsichtbar.

## Fehler des Gerüsts, hier behoben
In den anderen Städten nicht geändert (nur in diesem Ordner gearbeitet). Wer dort weiterarbeitet, kann sie übernehmen:
- `bau/dinge.py`, `gewoelbe`: Die raue Felsverkleidung stach an den Enden durch Mauerwerk und Bretter, dort sah man den Himmel. Die Rauheit läuft jetzt an beiden Enden aus. In Erzberg (`3d/webgpu-erzberg`) vermutlich genauso.
- `bau/anlagen.py`, `laterne`: Der Laternenhut hatte keine Unterseite, von unten sah man hindurch.
- `bau/haeuser.py`, `haus` mit `og1`: lässt den vorderen Giebel weg. Wer `og1` benutzt, baut ihn selbst (`waagehaus` in `bau/markt.py`).
- `src/gelaende.js`: Der Randstreifen der Karte hatte keine Normalen und wurde beleuchtet, als wäre er eben.
- `src/wasser.js`: Die Spiegelung im Bild war gepunktet, jetzt werden nur geprüfte Treffer benutzt. Würfelbilder kleiner.
- `src/himmel.js`, `src/gelaende.js`, `src/scan.js`: zusammen 48 MB weniger Grafikspeicher (Himmel in Helligkeit und Farbe getrennt, Mischkarten zusammengelegt, unbenutzte Bilder nicht geladen).
- `src/netze.js`: Teile ohne grobe Dreieckslisten brachen das Laden ab. `src/geraete.js`: Beim Verlassen eines Versuchs in der Stadt fehlten Prüfungen auf leere Werte.
- `src/ton.js`: Fehlte eine Aufnahme aus `GERAEUSCHE`, blieben alle Aufnahmen stumm.
- `bau/pruefung/echt.js`: Das Bildschirmfoto war immer schwarz, weil der Prüfbrowser die Grafikfläche nicht mit abbildet. Jetzt mit Abzug des Bildes.

## Bekannte Schwächen
- Download und Grafikspeicher liegen knapp unter der Grenze. Kommt etwas Großes dazu, muss anderes kleiner werden.
- Im Menü des 2D-Spiels sind einige kleine Schildchen kontrastarm (dort so gestaltet, in allen Städten gleich).
- Hier nicht prüfbar: echtes iPad und Safari, echte Geschwindigkeit, wie der Ton klingt.

## Arbeitsordner neu anlegen
```
bash 3d/webgpu-kristalltal/bau/einrichten.sh <Arbeitsordner>             # außerhalb des Projekts
cd <Arbeitsordner> && PY=./bl/bin/python bash bau/neu.sh "$PWD" stadt    # lädt fehlende Vorlagen, baut Gelände, Stadt, Bäume und noch einmal die Stadt
```
Nur einzelne Teile gehen auch, siehe Kopf von `bau/neu.sh` (`seite` bündelt nur `src/` zu `probe.js`).

## Prüfen
Die ganze Liste mit Aufrufen steht im Kopf jeder Datei in `bau/pruefung/`. `P=bau/pruefung`, höchstens zwei bis drei Browser gleichzeitig:
- **Geschichte ganz durch** (23 Aufträge, 8 Versuche, 5 Szenen): `Q='&ohne=wasser,scan,baum,gras,pfuetzen' S=.2 L_=20000 node $P/stueck.js 390 720 0 "durch|0|$(cat $P/durch.js)"`
- **Alles andere ansprechen**: dasselbe mit `6 "rundum|0|$(cat $P/rundum.js)"`
- **Bedienung**: `node $P/tippen.js 390 720` und `node $P/tippen.js 1180 820` · **Spielstand**: `node $P/speicher.js` · **Wege**: `node $P/weg_test.mjs`
- **Echte Seite**: `node $P/echt.js 390 720 '?stufe=0&px=.5' 60000` → `echt.png`
- **Nach Änderungen an der Stadt** (im Arbeitsordner): `stadt.py`, dann `SCHNELL=1 ./bl/bin/python $P/herkunft.py` und gleichzeitig `SCHNELL=1 ./bl/bin/python $P/stehen.py` (steckt etwas ineinander, steht etwas im Weg?), danach `ZEILEN=24 ./bl/bin/python $P/deckung.py` (doppelte Flächen) und `./bl/bin/python $P/loecher.py 4000` (Löcher im Berg; mit `STADT=1` davor Rückseiten in der ganzen Stadt)
- **Kartenrand** nach Änderungen am Gelände: `./bl/bin/python $P/fernrand.py` (soll 0 m² melden)
- **Flimmern im Bild**: `FERTIG=1 node $P/flimmer.js 640 420 'name:x,y,z,zx,zy,zz'` · **Rechenlast**: `zaehlen.js` · **Grafikspeicher**: `node $P/speicherbild.js webgpu-kristalltal 1180 820 2 2` (`LAB=1` davor: im Labor) · **Lautstärke**: `ton.js`
- **Ein Blick**: `node $P/blick.js 900 560 'name:x,y,z,zx,zy,zz'` · **Ein Versuch ohne Stadt**: `node $P/labor.js 560 400 'bild|schmelze|.5|mittag|'` (Eindampfen und Salz auf Eis brauchen die Stadt, also `stueck.js`)
- **Eine Szene**: `node $P/stueck.js 700 430 4 'bild|3|await zu();await szene(5,2.6)'` zeigt die Szene nach Kapitel 4 nach 2,6 s · **Eine Begegnung**: Kopf von `begegnung.js`
- Im echten Spiel hält `labor.fest={an:true,x:'schmelze',ph:'run',p:.4}` einen Versuch an einer Stelle fest
