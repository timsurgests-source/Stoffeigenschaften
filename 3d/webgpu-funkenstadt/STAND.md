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

## Offen
- Kapitelszenen und Finale im Spiel ansehen (`src/szenen.js`, `src/geschichte.js`)
- Stoffmon: Fangen, Füttern, seltene Arten vor dem Labor, Entwicklungsformen im Spiel ansehen
- Prüfliste aus Abschnitt 8 des Auftrags (Durchspielen, Wege, Stufe 0 und 2, echter Start, Speicherstand, Grenzen)
- `README.md`; nicht mehr benutzte Dateien des Salzhafens entfernen

## Entscheidungen
- Die Stadt startet in der **blauen Stunde**, fast dunkel. Jedes geschaffte Kapitel schaltet etwas ein (`src/geschichte.js`): 1 Backofen, 2 Schmiede mit Maschinenhammer,
  3 Strom (Bogenlampen, Leuchtschilder, Fabriken, Kraftwerk), 4 Lichterketten und Raketen, 5 Funkenturm und Ewiges Licht.
- Lampenlicht ist eingerechnet, in zwei Gruppen mit eigenem Regler: Gas- und Notlampen (`U.lampen`), elektrische Lampen ab Kapitel 3 (`U.strom`). Feuer und Turmkugel leuchten über sechs feste Plätze `GLUT`.
- Dinge, die vor oder nach einem Kapitel da sind, heißen in `bau/stadt.py` `vor_k…` und `nach_k…` (Truhen `vor_t…`, `nach_t…`).
- Dateien, die gleich sind wie im Salzhafen, liegen nicht doppelt hier, sondern kommen aus `../webgpu/assets/` (`bau/uebernehmen.sh`, Liste `EIGENE` in `probe.js`).

## Im Gerüst geändert (nur in dieser Kopie)
- `bau/pruefung/foto.js` ist neu: Testbilder eines WebGPU-Bildes waren sonst manchmal schwarz.
- `bau/klang.py`, `bau/tiere.py`, `bau/labor.py`, `bau/karte.py`, `bau/blick.py`: Inhalt für Funkenstadt.

## Bauen und prüfen
Arbeitsordner anlegen wie in `../webgpu/bau/LIESMICH.md` beschrieben, aber mit den Skripten aus **diesem** Ordner (`bau/einrichten.sh <Arbeitsordner>`), dann dort `PY=./bl/bin/python bau/neu.sh "$PWD" stadt` (Teile:
`gelaende stadt baeume labor figuren tiere seite`). `SCHNELL=1` rechnet das Licht der Stadt nur grob (40 Sekunden statt 5 Minuten).
- `node bau/pruefung/stueck.js 900 560 '{}' 'name|bilder|js' …`: Szene laden und Bilder machen. `OHNE=1` ohne 2D-Spiel. Zusätze in `Q`, zum Beispiel `Q='&kap=3&zeit=nacht&dbg=1'`.
  `kapitel(n)` setzt den Spielstand auf „n Kapitel geschafft“, `labor3.…` spielt einen Versuch mit echten Klicks durch, `geh('c6')` stellt den Forscher vor ein Ding.
- `node bau/pruefung/fenster.js 390 720 bild.png 'name|js im Kern' …`: nur die Fenster des 2D-Spiels.
- `node bau/pruefung/echt.js 390 720 '?stufe=0' 45000`: echter Start mit Fehlermeldungen.
