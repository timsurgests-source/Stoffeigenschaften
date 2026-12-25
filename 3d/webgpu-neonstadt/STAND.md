# Stand: Neonstadt (Welt 6) als neue WebGPU-Welt

Auftrag: `../webgpu/AUFTRAG_NEUE_STADT.md` und `../webgpu/AUFTRAG_NEONSTADT.md` (zuerst lesen, dort stehen alle Regeln). Gearbeitet wird **nur in diesem Ordner**, auf dem Zweig `claude/great-gauss-p3om4z`.
Das bisherige Neonstadt (`3d/welt.html?w=6`) bleibt, die neue Stadt ist im Spiel nicht verlinkt.
Am 25.12.2026 auf das Ja des Nutzers ins Hauptprojekt übernommen. Weitere Änderungen: neuer Zweig vom Hauptzweig, neuer Pull Request, wieder nur nach seinem ausdrücklichen Ja.

## Fertig
1. **Gerüst:** Kopie des fertigen Funkenstadt, Kern auf Welt 6 umgestellt (Aufträge, Gespräche, Kapitel, Elementkartei, Alltagsfunde, Bus, eigener Merkplatz `stoffmon3d-ort-webgpu-6`).
2. **Stadt:** Großstadt bei Nacht nach dem Regen, 256 × 256 m. Platz mit Wasserbecken und Elementarium, Lichterstraße, Hochhäuser mit eingerichteten Zimmern und Läden, neun besondere Gebäude
   (Elementarium, Elementlabor, Archiv, Leuchtwerk, Elektrochemie, Atomschmiede, Kernlabor, Rohstoffamt, Saline), Schwimmbad, Neonfeld mit Glasröhren, Salzberg mit Salzhöhle, Haltestelle.
   Der nasse Asphalt spiegelt die Leuchtschilder. Vier Tageszeiten, Start in der Nacht.
3. **Große Tafel** am Elementarium mit allen 118 Kacheln (`src/tafel.js`): hängt am Anfang schief und durcheinander, wird mit den Kapiteln geordnet. **Atommodell** über der Atomschmiede (`src/atom.js`): zeigt auch das Atom, das man gerade baut.
4. **Spiel:** Das unveränderte 2D-Spiel läuft unsichtbar mit. Alle Aufträge, Leute, Türen, Schilder, Truhen, Alltagsfunde, Trainer, Menüs, Bus; alle Fenster im Aussehen der Stadt, quer und auf dem Handy hochkant.
5. **Geschichte:** Vier Kapitelszenen und das Finale (`src/szenen.js`, `src/geschichte.js`). Danach poliert Baron Wirrwarr in einer Fensterputzer-Gondel die Spalte der Edelgase (`src/gondel.js`); kommt man näher, fährt er zum Reden herunter.
6. **Elementlabor** als Raum mit neun Versuchen in 3D (`src/labor.js`, `laborraum.js`, `geraete.js`, `stoffe.js`). Die vier Alltagsproben laufen in den Fenstern des 2D-Spiels.
7. **Stoffmon:** acht Arten mit Entwicklungsform, wild im Neonfeld und in der Salzhöhle, Begegnung in 3D (`src/stoffmon.js`).
8. **Leben und Ton:** Fuchs, Tauben, drei Katzen, Igel, Fledermäuse, Nachtfalter (`bau/tiere.py`, `src/tiere.js`, `src/effekte.js`). Geräusche aus CC0-Aufnahmen und eine eigene, im Browser gerechnete Melodie (`bau/klang.py`, `src/ton.js`).
9. **Geprüft und aufgeräumt**, siehe unten.

## Offen
- Auf einem echten iPad mit Safari ansehen: Bedienung, Tempo, Klang. Das ging hier nicht (der Prüfrechner hat keine Grafikkarte und keinen Lautsprecher).
- Entscheidung des Nutzers: Bekommt die neue Stadt im Spiel einen Knopf?

## Geprüft
Alles am 25.12.2026 mit der fertigen Fassung, im Testbrowser ohne Grafikkarte:
- **Durchspielen** (`durch.js`, alle vier Teile): die ganze Geschichte mit echten Klicks, alle Aufträge, Prüfungen, vier Kapitelszenen, Finale, Gondel; dazu alle neun Versuche, vier Alltagsproben, Funde, Türen, Schilder,
  Truhen, Fangen, Füttern bis zur Entwicklung, drei Kämpfe, Bus. 0 Fehler.
- **Fingertipps** (`tippen.js`): 390 × 720 und 1180 × 820, je 63 echte Tipps, 0 Fehler. Vorher auch 360 × 640 und 820 × 1180.
- **Echter Start** (`echt.js`) ohne Fehlermeldung. **Spielstand** (`speicher.js`) nach Neuladen, im bisherigen Neonstadt und zurück gleich.
- **Wege** (`weg_test.mjs`): 1722 Wege zwischen allen Zielen, alle erreichbar.
- **Leistung** (`grenzen.js`), alles eingeschaltet:

| | Dreiecke je Bild | Zeichenaufrufe | Grafikspeicher | Download |
|---|---|---|---|---|
| Stadt, iPad quer, Stufe 2 | 0,16 bis 0,80 Mio. | 56 bis 269 | höchstens 305 MB | 31,4 MB |
| Stadt, Handy hochkant, Stufe 0 | 0,12 bis 0,63 Mio. | 53 bis 239 | höchstens 286 MB | 31,4 MB |
| Labor, Stufe 2 | 0,36 bis 0,41 Mio. | 31 bis 81 | höchstens 350 MB | 33,0 MB |

- **Flimmern** (`flimmer.js`, `deckung.py`): keine sichtbaren Stellen. **Ton** (`ton.js`): alle Orte zwischen −35 und −28 dB, nichts stumm. Das ist nur gemessen, gehört hat es noch niemand.
- **Bilder** von allen Orten, Szenen, Versuchen und Fenstern angesehen: vier Tageszeiten, Stufe 0 und 2, quer und hochkant.

## Entscheidungen
- **Jede Lichtfarbe gehört zu einem echten Element** (Farben oben in `bau/neon.py`): Neon rot-orange, Helium rosa bis gelblich, Argon violett, Xenon bläulich, Natriumdampf orange-gelb. Zusätzlich zum Auftrag: Quecksilberdampf bläulich-weiß für neutrales Licht.
- **Farbiges Licht ist eingerechnet**, in sechs Gruppen je Punkt der Häuser und je Bildpunkt des Bodens (`licht0…5.webp`): 0 leuchtet immer, 1 bis 4 gehen mit dem
  Kapitel an, 5 sind die Dachschilder mit den Ordnungszahlen im Finale. `KREIS` in `src/licht.js` ist der Regler je Gruppe, `src/geschichte.js` stellt ihn. Es kommt nie zur Laufzeit eine Lampe dazu (sonst baut three.js alle Oberflächen neu).
- `WELLE` (Natriumlaternen gehen nacheinander an), `HAUS` (bis zu dieser Ordnungszahl leuchten die Dachschilder) und
  `BLITZ` (im Finale leuchten auch die Fenster des Hauses auf, das gerade dran ist) laufen ebenfalls über einen festen Wert je Leuchte.
- **Lichtschein** um Röhren und Schilder ist kein Nachleuchten der ganzen Kette, sondern ein Bild mit weichen Formen (`schein.ktx2`), das hinter der Leuchte an der Wand liegt.
- **Zimmer und Läden** hinter den Scheiben sind gerechnet, nicht gebaut (`src/raeume.js`). Gescannte Gegenstände stehen nur im Labor.
- Dinge, die vor oder nach einem Kapitel da sind, heißen im Bauprogramm `vor_k…` und `nach_k…` (Truhen `vor_t…`, `nach_t…`). Bewegliche Teile (Tafelrahmen, Gondel) sind eigene Teile; `src/` verschiebt sie samt Schatten und Spiegelbild.
- Dateien, die gleich sind wie im Salzhafen, liegen nicht doppelt hier, sondern kommen aus `../webgpu/assets/` (`bau/uebernehmen.sh`, Liste `EIGENE` in `probe.js`).
- Alle Namen auf Schildern sind erfunden.

## Bekannte Mängel
- `deckung.py` meldet noch 0,83 m² aufeinanderliegende Flächen an 27 kleinen Stellen (Dachkanten, Hausecken). Im Spiel sind sie nicht zu sehen.
- Aus der Ferne sieht man nicht, dass der Baron eine Fensterputzbewegung macht: Er benutzt die Winkbewegung, eine eigene gibt es für die Figur nicht.

## Im Gerüst geändert (nur in dieser Kopie)
Diese Fehler steckten schon in der Vorlage und können auch in den anderen Städten stecken:
- `bau/netz.py` (`Netz.add`): Manche Flächen hatten keine Musterkoordinaten, ihr Muster bestand dann nur aus einer Farbe. Fehlende werden jetzt aus der Lage berechnet.
- `src/stadt.js`: Salz glitzerte in senkrechten Reihen statt verstreut (`toInt()` macht aus drei Zahlen eine, richtig ist `toIVec3()`).
- `src/stadt.js`: Fensterglas war aus der Ferne fleckig, weil die Wellen feiner als ein Bildpunkt waren (jetzt `.level(4)`).
- `bau/klang.py`: Zwei Dateinamen der Quellen stimmten nicht (`flattern`, `brause`).
- `src/bild.js`: Nach einem Kameraschnitt wird die Bildgeschichte zweimal vergessen, sonst blieben Schleier stehen (wie in Glutheim).
- `src/figuren.js`: Obergrenze für das Licht auf Figuren, sonst waren Stoffmon nahe an den Röhren überbelichtet.
- `src/gras.js` (`U.gasse`): Gras zwischen Forscher und Stoffmon legt sich während der Begegnung flach.
- `src/fenster.js`: In der Vergleichstabelle der Alltagsproben brach auf schmalen Handys das Wort „Beobachtung“ um.
- `bau/packen.py` (`innen`): Messpunkte für das Licht lagen in Mulden manchmal hinter der eigenen Fläche, das gab schwarze Flecken.
- `bau/neu.sh`: bricht jetzt beim ersten Fehler ab (`set -eo pipefail`), vorher lief der Bau mit alten Dateien weiter. Der Teil `baeume` verpackte das neue Baumnetz nicht, im leeren Arbeitsordner fehlten Vorlagen.
- `bau/stadt.py`: baut mit vier Prozessen gleichzeitig. Teile brauchen deshalb eindeutige Namen (bei gleichen Namen gewinnt der letzte).

Neu dazugekommen sind die Prüfungen `herkunft.py`, `deckung.py` und `flimmer.js` (suchen Flächen, die genau aufeinanderliegen und flimmern) und `tippen.js` (echte Fingertipps); `grenzen.js` misst mit `labor` auch das Labor.

## Regeln beim Bauen
- Nie zwei Flächen genau aufeinander. Mindestens 1 cm Abstand, weil `packen.mjs` die Punkte rundet (Raster 3 mm). Nach jeder Änderung am Bauprogramm der Stadt `herkunft.py` und `deckung.py` laufen lassen.
- `stadt.py` schreibt `orte.json` ohne Standpunkte. Danach müssen `karte.py` und `blick.py` laufen (`neu.sh … stadt` macht das).
- Neue Leuchte: im Bauprogramm mit Gruppe und Farbe setzen, dann `stadt`. Nie im Browser eine Lampe hinzufügen.
- Neue Lücke in der Laufkarte oder ein neuer Ort: danach `weg_test.mjs`.

## Bauen
`3d/webgpu-neonstadt/bau/einrichten.sh <leerer Ordner außerhalb des Projekts>` legt den Arbeitsordner an (einmal je Chat, etwa 2 GB). Dann dort:
```
PY=./bl/bin/python bau/neu.sh "$PWD" gelaende|stadt|baeume|labor|figuren|tiere|seite
```
`seite` bündelt nur `src/` (10 s), `stadt` dauert 1 Minute, mit `SCHNELL=1` (grobes Licht, nur zum Ausprobieren) die Hälfte. Reihenfolge, wenn alles neu soll: `gelaende`, `baeume`, `stadt`, `labor`, `figuren`, `tiere`.
Fehlt etwas, entsteht es beim ersten Mal von selbst: Boden und Bäume vor der Stadt (zusammen 2 Minuten), Vorlagen fürs Labor (18 MB von Poly Haven). Ausprobiert in einem leeren Ordner mit einer frischen Kopie des Projekts:
Stadt, Bäume, Labor, Figuren und Tiere entstehen wieder, das Spiel läuft damit durch. Nur das eingerechnete Licht rauscht minimal anders.
- Weitere Vorlagen braucht nur, wer Bilder ändert: `python3 -I bau/hole.py schichten himmel baeume` (Namen und Größen oben in der Datei). Ton: `./bl/bin/python bau/klang.py bau <Aufnahmen> <Ziel>`.
- Die Figuren in `3d/models/` haben seit Pull Request 57 zusätzlich die Bewegungen `Walk` und `Sit`. Wer `figuren` neu baut, bekommt sie mit; das Spiel läuft damit, benutzt sie hier aber noch nicht.

## Prüfen (im Arbeitsordner; ohne Grafikkarte dauert ein Bild einige Sekunden, höchstens zwei Browser gleichzeitig)
| Befehl | prüft |
|---|---|
| `node bau/pruefung/durch.js 1 5` und `… 6 6` | spielt die ganze Geschichte und alles Übrige mit Klicks durch (ohne Bilder, vier Teile `1 1`, `2 3`, `4 5`, `6 6` gleichzeitig: 1 Minute) |
| `node bau/pruefung/tippen.js 390 720` | echte Fingertipps, nach jeder Änderung an Fenstern (auch `1180 820`) |
| `node bau/pruefung/echt.js 390 720 '?stufe=0' 60000 bild.png` | echter Start ohne Testzusatz, zeigt Fehlermeldungen |
| `node bau/pruefung/speicher.js` | Spielstand nach Neuladen, im bisherigen Neonstadt und zurück |
| `node bau/pruefung/weg_test.mjs` | alle Wege zwischen allen Zielen |
| `node bau/pruefung/grenzen.js [stufe] [B H] [labor]` | Download, Grafikspeicher, Dreiecke, Zeichenaufrufe |
| `./bl/bin/python bau/pruefung/herkunft.py`, dann `… deckung.py` | aufeinanderliegende Flächen mit ihrer Bauzeile |
| `FERTIG=1 node bau/pruefung/flimmer.js 960 540 'name:x,y,z,zielx,ziely,zielz,50'` | flimmernde Stellen → `fl_name.png` |
| `node bau/pruefung/ton.js` | Lautstärke an allen Orten und jedes Einzelklangs |
| `S=1 Q='&dbg=1&kap=5&zeit=nacht&stufe=2' node bau/pruefung/stueck.js 900 560 '{}' 'name\|10\|js'` | ein Bild → `st_name.png` (`OHNE=1` ohne 2D-Spiel) |

Helfer in `stueck.js`: `geh(id)` stellt den Forscher vor ein Ding, `kapitel(n)` setzt den Spielstand, `seh(x,y,z, a,b,c, winkel)` stellt die Kamera, `versuch(id,phase,anteil)` zeigt einen Versuch, `labor6.…` spielt ihn mit Klicks, `await rein()` geht ins Labor.
Im Testmodus steht die Kamera frei; `spiel.frei=false` schaltet die Kamera des Spiels ein, `O.hud.classList.remove('an')` blendet die Knöpfe aus.
Koordinaten: x nach Osten, z nach Süden, y nach oben, in Metern; der Boden liegt bei y = 3.
