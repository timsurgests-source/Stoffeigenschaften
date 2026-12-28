# So wird der neue Salzhafen gebaut

Nur nötig, wenn an Gelände, Häusern, Labor, Bildern oder Klängen etwas geändert wird. Zum Spielen reichen `index.html`, `probe.js`, `lib/` und `assets/`.
Wer nur Texte, Abläufe oder die Bedienung ändert (Ordner `src/`), braucht nur den letzten Schritt (`neu.sh … seite`).

**Arbeitsordner** (außerhalb des Projekts, etwa 2 GB): `bau/einrichten.sh <Arbeitsordner>` legt ihn an, mit Python 3.13 samt Blender (`bpy`), three.js r188 und den übrigen Werkzeugen in `node_modules`,
den Verknüpfungen `bau/` und `src/` und einer Startfüllung aus den fertigen Dateien. So läuft jeder Bauschritt für sich allein. Vorlagen von Poly Haven kommen mit `bau/hole.py` nach `ph/` (Aufruf steht oben in der Datei).
Alle Befehle laufen im Arbeitsordner. Die `.mjs`-Dateien dafür dorthin kopieren (`neu.sh` macht das selbst).

## Einmalig: Bilder und Vorlagen
Vorlagen vorher laden: `python3 -I bau/hole.py schichten scans labor himmel baeume` (oder nur, was gebraucht wird; zusammen etwa 2 GB).
1. Bilder: `python bau/schichten.py`, `python bau/dornen.py`, `python bau/scan_tex.py`, `python bau/labor_tex.py`, `python bau/zweige.py tafel`, `python bau/baeume.py bilder`,
   dann `node ktx.mjs` mit `bau/auftrag_bilder.json`, `auftrag_scan.json`, `auftrag_labor.json` und `auftrag_baum.json`; Himmel: `python bau/himmel.py`; Schaum: `python bau/schaum.py`
2. Scans vereinfachen: `node scans.mjs` (Taue der Schiffe kommen als Mittellinien in eigene Dateien, `scan.js` zeichnet sie als Bänder), fürs Labor `LISTE=bau/labor_scans.json node scans.mjs`
3. Bäume: `python bau/baeume.py`, `node packen.mjs welt_roh/baum fertig/baum.netz`
4. Klänge: `python3 -I bau/klang.py hol ROH`, `python bau/klang.py bau ROH ZIEL`, die zwei Dateien aus ZIEL nach `../assets/klang/`

## Nach Änderungen
`PY=<Python des Arbeitsordners> bau/neu.sh <Arbeitsordner> …` baut den Teil neu, übernimmt ihn nach `../assets` und bündelt `../probe.js`:

| Teil | wofür | Programme |
|---|---|---|
| `gelaende` | Höhen, Wege, Wiese, Strand | `plan.py`, `gelaende.py` (danach läuft die Stadt mit) |
| `stadt` | Häuser, Schiffe, Laternen, Brunnen, Bus, Tafeln, Kleinkram, Laufkarte | `stadt.py`, `haeuser.py`, `anlagen.py`, `ausbau.py`, `karte.py` |
| `labor` | Raum und Möbel des Trennlabors (vorher einmal `labor_tex.py` und die Labor-Scans, siehe oben) | `labor.py` |
| `figuren` | Forscher, Leute, Stoffmon aus `3d/models/` | `figuren.mjs`, `figuren.py` |
| `tiere` | Möwe, Taube, Enten, Katzen, Hase, Fisch (Form, Farbe, Bewegungen) | `tiere.py`, `figuren.mjs`, `figuren.py` |
| `seite` | nur `src/` neu bündeln | `buendeln.mjs` |

- Kartenrand: Das grobe ferne Land beginnt erst 8 m hinter der Karte. Dazwischen liegt ein feiner Randstreifen mit demselben Material wie der Boden (`gelaende.py`, `../src/gelaende.js`). Nach Änderungen am Gelände einmal am Rand entlanggehen: Nichts darf durch den Boden ragen.
- Grafikspeicher (seit 28.12.2026): Nur der Himmel der laufenden Tageszeit bleibt geladen (`../src/himmel.js`). Im Trennlabor gibt die Stadt Himmel, Bodenkarten und Schattenkarten frei (`stadtRuht` in `../src/labor.js`), draußen das Labor seine Bilder (`raumRuht` in `../src/laborraum.js`). Kommen große Bilder dazu, dort mit eintragen. Auf dem iPad (Stufe 2): Stadt 370 MB, im Labor etwa 345 MB, nach dem Labor etwa 385 MB (die beiden letzten hochgerechnet).
- Ferne Bäume: `fern512_a` und `fern512_n` (512 Punkte je Baum). `fern_a` und `fern_n` im selben Ordner sind die alten, gröberen Bilder. Nicht löschen: Funkenstadt lädt sie von hier.
- Das Licht der Laternen ist fest eingerechnet. Neue Laterne: in `stadt.py` mit `lampe(…)` setzen, dann `stadt`.
- Werden die Klippen in `stadt.py` anders gesetzt: `stadt`, dann `python bau/kante.py` (misst die Felskante), dann `gelaende`.
- Wie sich die Tiere verhalten (wo sie sitzen, wann sie wegfliegen), steht in `src/tiere.js`. Die Sitzplätze der Möwen legt `stadt` fest (`sitze` in `stadt.json`).
- Die Geräte der acht Trennverfahren stehen in `src/geraete.js`, sie brauchen keinen Bauschritt.

## Weitere Städte
Auftrag für die nächsten Städte: `../AUFTRAG_NEUE_STADT.md`. Dafür gibt es hier `neue_stadt.py` (legt das Gerüst einer neuen Stadt an, auf Wunsch als Kopie einer schon fertigen Stadt), `kern.mjs` (Brücke zum 2D-Spiel als `src/kern.js`) und
`inventar.mjs` (listet Aufträge, Versuche, Leute, Stoffmon und Gegenstände einer Welt aus dem bisherigen Spiel auf).
Nur für Kolbenhausen: `kern1.mjs` (holt Labor, Begegnung, Team und Arena aus `3d/kolbenhausen.html`, dazu das Gipfeltreffen aus dem 2D-Spiel) und `ausruestung.js` (zieht dem Forscher die Teile aus `3d/outfit.js` an).

## Prüfen
- `node bau/vergleich.mjs`: Trennregeln und Texte sind Wort für Wort gleich mit dem bisherigen Salzhafen (`3d/salzhafen.html`).
- `node bau/pruefung/weg_test.mjs`: Findet der Forscher zu jedem Ziel einen Weg?
- `node bau/pruefung/durch.js alt` und `… neu 360 270 0-12` (dann `12-24`, `24-40`), danach `python3 bau/pruefung/durch_vergleich.py`:
  spielt beide Salzhäfen mit denselben Klicks ganz durch und vergleicht nach jedem Schritt den Spielstand.
- `node bau/pruefung/stueck.js …`: einzelne Szenen mit einem Spielstand aus `pruefung/staende/` laden und Bilder machen; Bausteine dafür in `pruefung/helfer.sh`.
  Braucht Playwright mit Chromium. Ohne Grafikkarte dauert ein Bild einige Sekunden.
- `node bau/pruefung/echt.js Breite Höhe '?stufe=0' 45000`: startet die echte Seite ohne Testzusatz und zeigt Fehlermeldungen (Bild `echt.png`).
- `node bau/pruefung/tierschau.mjs …`: Bild der Tiere aus der Nähe, ohne das Spiel zu starten.

**Zusätze in der Adresse:** `?zeit=nacht` (mittag, abend, abendrot, nacht), `?stufe=0` bis `3` (feste Grafikstufe),
`?kam=x,y,z,zx,zy,zz` (feste Kamera), `?test` (Bilder nur auf Befehl `lauf(n)`), `?test&spiel` (dazu die Spielkamera).
