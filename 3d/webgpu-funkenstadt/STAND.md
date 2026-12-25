# Stand: Funkenstadt als WebGPU-Welt

Auftrag: `../webgpu/AUFTRAG_NEUE_STADT.md` und `../webgpu/AUFTRAG_FUNKENSTADT.md`. Gearbeitet wird **nur in diesem Ordner**, auf dem Zweig `claude/gracious-ride-m0em03`.
Das bisherige Funkenstadt (`3d/welt.html?w=3`) bleibt, die neue Stadt ist im Spiel nicht verlinkt. Pull Request nur nach ausdrücklichem Ja des Nutzers.

## Fertig
- **Stadt** (Schritt 1 und 2): Gelände, Kanal, Teich, alle Häuser, Funkenturm, Markt mit Buden, Lehrküche und Schmiede zum Hineingehen, Park, Garten, Sportplatz, Testfeld,
  Viadukt mit Zug, Fabriken, Kraftwerk, Strommasten; vier Tageszeiten; Laufkarte (alles erreichbar) und Kamerastandpunkte für alle Fundorte.
- **Kern** (Schritt 3): Das 2D-Spiel läuft unsichtbar mit. Leute, Türen, Schilder, Truhen, Fotos, Alltagsfunde, Trainer, Bus, Auftragsanzeige, alle Fenster im neuen Aussehen (quer und Handy hoch).
- **Labor** (Schritt 5): eigener Raum, 12 Versuche, 2 Magnet-Tests, alle Phasen durchgespielt.
- **Ton**: Stadt-, Tier- und Laborgeräusche (`bau/klang.py`, `src/ton.js`). Stimmen spricht der Kern.
- **Tiere**: Tauben, Enten, zwei Katzen, Igel, Hasen, Fledermäuse, Motten.

## Geprüft
- `node bau/pruefung/durch.js 1 5` spielt die ganze Geschichte mit echten Klicks durch: alle 20 Aufträge, alle Prüfungen, vier Kapitelszenen, Finale, Abzeichen. `durch.js 6 6` spielt den Rest:
  übrige Versuche, 21 Fotos, 10 Alltagsfunde, 4 Alltagsproben mit Laborheft, Rätselfälle, Türen, Schilder, 3 Truhen, 8 Stoffmon fangen und weglaufen lassen, füttern bis zur Entwicklung, Kampf, Bus.
  Beide Läufe zuletzt ohne einen einzigen Fehler (71 und 45 Sekunden).
- `node bau/pruefung/echt.js 390 720 '?stufe=0' 45000`: echter Start ohne Testzusatz, keine Fehlermeldung.
- Rundgänge mit Bildern von 20 Orten: Mittag, Abend und Nacht, Stufe 0 (Handy hochkant) und Stufe 2 (quer), dazu Menü, Buch, Begegnung, Labor und alle drei Finalszenen auch hochkant.
- `node bau/pruefung/weg_test.mjs`: 3782 Wege zwischen allen Zielen, alle erreichbar.
- `node bau/pruefung/ton.js`: Geräusche laden nach dem ersten Tippen, alle Klänge hörbar.
- `node bau/pruefung/speicher.js`: Spielstand bleibt nach Neuladen, in der bisherigen 3D-Stadt und wieder zurück gleich.
- `node bau/pruefung/grenzen.js [stufe] [B H]`: Download, Grafikspeicher, Dreiecke und Zeichenaufrufe an acht Orten. Gemessen nach Kapitel 5 (alles eingeschaltet): Download 43,1 MB, Grafikspeicher höchstens 301 MB,
  0,96 bis 1,45 Mio. Dreiecke, 203 bis 261 Aufrufe (Stufe 1, 1180 × 820); auf Stufe 0 hochkant höchstens 1,39 Mio. Dreiecke.
- `bl/bin/python bau/pruefung/flimmer.py -g`: findet Flächen, die fast genau aufeinander liegen und deshalb flimmern könnten. Reste nur in Hausecken, die ein Nachbarhaus verdeckt.
- Als Vorlage für Neonstadt ausprobiert (`neue_stadt.py neonstadt Neonstadt 6 funkenstadt`): Die Kopie wird angelegt und startet sofort ohne Fehlermeldung.

## Offen
- Die Prüfliste aus Abschnitt 8 des Auftrags ist abgearbeitet. Am 25.12.2026 mit dem Ja des Nutzers ins Hauptprojekt übernommen, im Spiel noch nicht verlinkt.
- Nicht hier prüfbar: echtes iPad oder Handy mit Safari, echtes Tempo (Bilder pro Sekunde), wie der Ton klingt

## Gefunden im 2D-Spiel (dort nicht geändert)
- **Voltas Energie-Prüfung ist im 2D-Spiel und im bisherigen 3D-Funkenstadt nicht erreichbar:** Nichts ruft `startQ3('bossV')` auf, deshalb lässt sich Kapitel 3 dort nicht abschließen.
  Hier ergänzt `src/anschluss.js` in Voltas Fenster den Knopf „Energie-Prüfung“ (wie bei Flora). Er erscheint nur, wenn das 2D-Spiel keinen eigenen hat.
  Eine Reparatur für das 2D-Spiel liegt auf dem Zweig `claude/reparatur-volta-gras` (dort auch die Gras-Zeile des Salzhafens). Beide zusammen ausprobiert: genau ein Knopf, Kapitel 3 läuft durch.

## Entscheidungen
- Die Stadt startet in der **blauen Stunde**, fast dunkel. Jedes geschaffte Kapitel schaltet etwas ein (`src/geschichte.js`): 1 Backofen, 2 Schmiede mit Maschinenhammer,
  3 Strom (Bogenlampen, Leuchtschilder, Fabriken, Kraftwerk), 4 Lichterketten und Raketen, 5 Funkenturm und Ewiges Licht.
- Lampenlicht ist eingerechnet, in zwei Gruppen mit eigenem Regler: Gas- und Notlampen (`U.lampen`), elektrische Lampen ab Kapitel 3 (`U.strom`). Feuer und Turmkugel leuchten über sechs feste Plätze `GLUT`.
- Dinge, die vor oder nach einem Kapitel da sind, heißen in `bau/stadt.py` `vor_k…` und `nach_k…` (Truhen `vor_t…`, `nach_t…`).
- Dateien, die gleich sind wie im Salzhafen, liegen nicht doppelt hier, sondern kommen aus `../webgpu/assets/` (`bau/uebernehmen.sh`, Liste `EIGENE` in `probe.js`).

## Im Gerüst geändert (nur in dieser Kopie)
- `bau/pruefung/foto.js` ist neu: Testbilder eines WebGPU-Bildes waren sonst manchmal schwarz.
- `bau/klang.py`, `bau/tiere.py`, `bau/labor.py`, `bau/karte.py`, `bau/blick.py`: Inhalt für Funkenstadt.
- `bau/packen.mjs`, `src/netze.js`: Jeder größere Stadtteil hat zusätzlich eine sparsame Fassung (zweiter Abschnitt im selben Index, Abweichung höchstens 4 cm). Ab 35 m Abstand wird nur sie gezeichnet.
  Auch die nahe Fassung ist leicht vereinfacht (Abweichung höchstens 4 mm).
- `bau/gelaende_netz.mjs`: Der Boden besteht nur noch aus gleichmäßigen Dreiecken. Vorher gab es am Rand der 16 Bodenplatten hauchdünne Splitter, einer davon fiel bei manchen Blickwinkeln aus
  (heller Strich im Boden, gesehen im Testbrowser). Im Salzhafen ist das Netz noch wie vorher.
- `src/scan.js`, `bau/schattennetz.mjs`: Auch gescannte Gegenstände werfen Schatten über ein vereinfachtes Netz. Das fast ebene Gelände wirft keinen Schatten (`src/gelaende.js`).
- `src/baeume.js`: Stamm und Laub genau zwischen Kamera und Figur werden durchsichtig (`U.loch`), sonst stünde man oft verdeckt hinter einem Baum.
- `src/gras.js`: Ein Kommentar verschluckte die Zeile mit `m.normalNode` (Richtung der Halme fürs Licht), das Gras war dadurch zu dunkel. **Im Salzhafen (`../webgpu/src/gras.js`, Zeile 58) steht das noch so.**
- `src/bild.js`, `src/welt.js` (`funkeln`, `schein`), `bau/buendeln.mjs`: Die Glättung über mehrere Bilder zerlegte schnelle Funken in Kringel, und die Nachschärfung machte schwarze Löcher daraus.
  Schnelles Licht trägt jetzt ein Merkmal und wird frisch gezeigt, Lichtscheine und Rauch schreiben keine Bewegungsdaten mehr (dahinter wurden Häuser beim Gehen körnig). **Im Salzhafen ist die Bildkette noch wie vorher.**
- `src/figuren.js`: Platz für 1536 statt 1152 Knochen, sonst fehlen Figuren, wenn alle Stoffmon entwickelt sind.
- `src/ablauf.js`: Nach jedem Fenster wird geprüft, ob sich ein Stoffmon entwickelt hat (`monStand`), nicht erst nach dem Neuladen.
- `src/stadt.js`: In die Zimmer hinter den Fenstern fällt am Tag Himmelslicht, vorher waren sie schwarz.
- `bau/packen.py`: Lampenlicht nahe an der Lampe weicher, sonst wurden helle Wände daneben überbelichtet.

## Bauen und prüfen
Arbeitsordner anlegen wie in `../webgpu/bau/LIESMICH.md` beschrieben, aber mit den Skripten aus **diesem** Ordner (`bau/einrichten.sh <Arbeitsordner>`), dann dort `PY=./bl/bin/python bau/neu.sh "$PWD" stadt` (Teile:
`gelaende stadt baeume labor figuren tiere seite`). `SCHNELL=1` rechnet das Licht der Stadt nur grob (40 Sekunden statt 5 Minuten).
- `node bau/pruefung/stueck.js 900 560 '{}' 'name|bilder|js' …`: Szene laden und Bilder machen. `OHNE=1` ohne 2D-Spiel. Zusätze in `Q`, zum Beispiel `Q='&kap=3&zeit=nacht&dbg=1'`.
  `kapitel(n)` setzt den Spielstand auf „n Kapitel geschafft“, `labor3.…` spielt einen Versuch mit echten Klicks durch, `geh('c6')` stellt den Forscher vor ein Ding.
- `node bau/pruefung/fenster.js 390 720 bild.png 'name|js im Kern' …`: nur die Fenster des 2D-Spiels.
- `node bau/pruefung/echt.js 390 720 '?stufe=0' 45000`: echter Start mit Fehlermeldungen.
- `NUR='[["labor",["zucker"]]]' node bau/pruefung/durch.js 2 2`: nur einzelne Schritte des Durchlaufs, hier ab Kapitel 2.
