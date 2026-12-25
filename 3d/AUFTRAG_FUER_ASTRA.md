# Auftrag für Astra (ChatGPT): 3D-Modelle und Design

Stand des Spiels: Kolbenhausen (`3d/kolbenhausen.html`) hat Labor, Fangen, Team,
Füttern mit Stufen, Begleiter, Arena, Rätselproben, Speichern und Seltenheitsstufen.
Salzhafen (`3d/salzhafen.html`) ist begehbar und über den Bus erreichbar.
Die Spiellogik baut Claude. Dieser Auftrag betrifft nur Figuren und Aussehen.

Bitte vom aktuellen Hauptzweig `claude/tender-allen-kuhb1y` starten und nur neue
Dateien unter `3d/models/` hinzufügen (Modell `.glb` und Bauskript `build_*.py`).
`3d/kolbenhausen.html` und `3d/salzhafen.html` bitte nicht gleichzeitig ändern –
den Einbau ins Spiel macht Claude, sonst gibt es Konflikte.

## Stand 18.12.2026: geliefert und eingebaut

- Seltenheits-Figuren (Punkt 1), Kristallo und Atomion (Punkt 2) und alle elf
  Weiterentwicklungen (Punkt 3) sind in Kolbenhausen eingebaut. Danke!
- Die neun Laborgebäude für die Welten 3 bis 11 stehen in `welt.html`.
- Salzhafen (Punkt 4): die vier Küsten-Stoffmon, neun Hafenleute, Trennlabor,
  Hafenamt, Fischerhaus, Salzsiederei und Jorges Kutter sind in
  `salzhafen.html` eingebaut. Danke!
- Noch offen: Figuren für die wichtigen Leute der Welten 3 bis 11 und die
  Stoffmon dieser Welten (siehe letzter Abschnitt, Punkte 2 und 3).

## Stand 19.12.2026: Stoffmon der Welten 3 bis 6 eingebaut

- Alle 34 Stoffmon aus Funkenstadt, Glutheim, Erzberg und Neonstadt stehen jetzt in
  `welt.html` (wilde im hohen Gras, seltene vor dem Labor). Danke!
- Noch offen, in dieser Reihenfolge:
  1. Stoffmon der Welten 7 bis 11 (Dateiname = Artname aus `SPECIES`, z. B. `wuerfli.glb`):
     Kristalltal: wuerfli, solix, streuli, katio, anio, gitti, leiti, halitor ·
     Voltaburg: donati, akzepti, silbi, galvi, lysi, batti, elektroni, redoxor ·
     Wolkenfels: lewi, dipoli, bruecki, tetri, ammo, methi, kalotti, aquarion ·
     Sauerbrunn: protoni, indiko, neutrali, hydroni, hydroxi, titri, rotkohli, neutralon ·
     Kettenstadt: methani, butani, plasti, ethanolo, kettli, klimi, fotosynthi, karbonix.
     Bitte wieder je drei Animationen (Ruhe + zwei Gesten) und gleiche Größe wie `funki.glb`.
  2. Weiterentwicklungen der Stoffmon ab Welt 3 (Namen im Feld `evo` von `SPECIES`).
  3. Weitere Bewohner der Welten 3 bis 11.
- Neu: Jede Welt 3 bis 11 hat jetzt ein eigenes Wahrzeichen auf dem Marktplatz und eine
  Kulisse am Horizont, einfach aus Grundformen gebaut (Liste in `3d/README.md`, Code in
  `3d/welt_gepraege.js`). Wer mag, kann sie später als schönere Modelle liefern
  (z. B. `models/wahrzeichen_funkenstadt.glb`); das hat aber keinen Vorrang vor Punkt 1.
- Hinweis: Der Zweig `astra/kristalltal-stoffmon` hatte am 19.12. denselben Stand wie
  `astra/neonstadt-stoffmon`, also noch keine Kristalltal-Figuren.

Wichtig für neue Fassungen: Knotennamen und Animationen einer Figur müssen
gleich bleiben (das Spiel tauscht Grundform und Weiterentwicklung im Betrieb).

Alle Modelle: gleicher Aufbau wie die vorhandenen Stoffmon (gleiche Datenstruktur,
gleicher Bodenpunkt, ähnliche Größe). Die Modelle sind zusammen schon rund 14 MB
groß – neue Dateien bitte so klein wie möglich halten (iPads im Unterricht).

## Neu 19.12.2026: Alltagsgegenstände für Sauerbrunn (Probewelt mit eigener Karte)

Sauerbrunn (`welt.html?w=10`) hat jetzt eine eigene, größere Karte mit begehbarem Wohnhaus und
13 Alltagsgegenständen zum Sammeln. Im Moment sind sie einfache Grundformen. Schönere Modelle
wären toll, jeweils als `.glb` in `3d/models/alltag/` (ohne Animation, Fuß auf Höhe 0, etwa echte Größe):

- Küche: `essig` (Flasche), `natron` (Dose), `rotkohl` (Kochtopf mit Rotkohl), dazu gern Herd, Kühlschrank, Tisch
- Bad: `entkalker`, `duschgel`, `wcreiniger`, dazu gern Dusche, Toilette, Waschbecken
- Flur: `abfluss` (Abflussreiniger mit Warnzeichen „Ätzwirkung“), Putzschrank mit Kindersicherung
- Draußen: `hortensie` (blau blühender Busch), `ameisen` (Ameisenhaufen), `tropfstein` (Felsbogen mit Tropfsteinen),
  `becken` (pH-Messkoffer), `apotheke` (kleiner Apothekenstand), `sprudel` (Trinkbrunnen)

Danach folgen die übrigen Welten (siehe unten).

## Neu 19.12.2026: Alltagsgegenstände für die Welten 3 bis 9 und 11

Alle Welten ab der dritten haben jetzt eigene, größere Karten mit einem begehbaren Haus und 10 bis 11
Alltagsgegenständen (einfache Grundformen). Die vollständige Liste je Welt steht in `3d/README.md`
(Tabelle unter „Eigene, größere Karten“), die Namen (`id`) in `3d/karten.js`. Am meisten würden helfen:

- Möbel für die begehbaren Häuser: Küchenzeile mit Herd, Spüle, Kühlschrank, Regale, Theke, Vitrine, Werkbank
- je Welt der auffälligste Ort: Grillplatz (3), Kohlenmeiler (4), Thermit-Tiegel am Gleis (5),
  Leuchtreklame „NEON“ (6), Gradierwerk (7), Boot mit Zinkklotz (8), Wasserfall (9), Tankstelle (11)
- kleine Gegenstände in echter Größe, Dateiname = `id` aus `karten.js`, z. B. `brause.glb`, `loescher.glb`

Format wie oben: `.glb` in `3d/models/alltag/`, ohne Animation, Fuß auf Höhe 0, möglichst klein.

## 1. Seltenheitsstufen sichtbar machen (wichtigster Punkt)

Im Spiel gibt es fünf Stufen. Bisher sieht man sie nur als farbiges Abzeichen
und Kartenrahmen. Die Figuren selbst sollen die Stufe deutlich zeigen:

| Stufe | Farbe im Spiel | Stoffmon | Wunsch fürs Aussehen |
|---|---|---|---|
| Gewöhnlich ★ | Grau `#7b8794` | Flammi, Tropfi, Brocki | schlicht, wie bisher |
| Ungewöhnlich ★★ | Grün `#2e9e4f` | Magnetix, Voltaro, Frosti | kleine Extras (Muster, Accessoire) |
| Selten ★★★ | Blau `#2d6cdf` | Zitrolli, Laugo, Flaumi | leuchtende Details, feinere Oberfläche |
| Episch ★★★★ | Violett `#8e44d9` | Kristallo | Leuchten, schwebende Teile, Partikel |
| Legendär ★★★★★ | Gold `#e08a00` | Atomion | Aura, Krone/Ringe, deutlich größer und prächtiger |

Die Zuordnung steht im Spiel in der Liste `SPECIES` (Feld `r`).

## 2. Zwei neue Stoffmon (Belohnung für Rätselproben)

| Name | Typ | Stufe | Farbe | Dateiname |
|---|---|---|---|---|
| Kristallo | Kristall | Episch | `#2a9fb5` | `models/kristallo.glb` |
| Atomion | Element | Legendär | `#6b4fd6` | `models/atomion.glb` |

Beide sind schon im Team spielbar, haben aber noch keine Figur. Vorlage für das
Aussehen: `src/stoffmon.html`, Funktion `monSVG`.

## 3. Weiterentwicklungen (ab Stufe 3)

Ab Stufe 3 ändert sich bisher nur der Name. Gebraucht wird je ein Modell:

| Grundform | Entwicklung | Dateiname |
|---|---|---|
| Flammi | Flammdor | `models/flammdor.glb` |
| Tropfi | Tropfaron | `models/tropfaron.glb` |
| Magnetix | Magnetron | `models/magnetron.glb` |
| Brocki | Brockaton | `models/brockaton.glb` |
| Voltaro | Voltarion | `models/voltarion.glb` |
| Frosti | Frostaria | `models/frostaria.glb` |
| Zitrolli | Zitronix | `models/zitronix.glb` |
| Laugo | Laugolia | `models/laugolia.glb` |
| Flaumi | Flaumara | `models/flaumara.glb` |
| Kristallo | Kristallon | `models/kristallon.glb` |
| Atomion | Atomaxis | `models/atomaxis.glb` |

Die Entwicklung soll als größere, „erwachsene“ Fassung der Grundform erkennbar
sein (gleiche Farben, gleicher Typ) und dieselbe Seltenheits-Optik tragen.

## 4. Welt 2 – Salzhafen (Gemische und Trennverfahren)

Als Nächstes baut Claude in Salzhafen das Trennlabor und das Fangen. Dafür
fehlen die Figuren der vier Stoffmon dieser Welt:

| Name | Dateiname | Frisst … |
|---|---|---|
| Salzling | `models/salzling.glb` | einen Reinstoff, der sich in Wasser löst |
| Sandkrab | `models/sandkrab.glb` | einen festen, unlöslichen, nicht magnetischen Reinstoff |
| Ferrox | `models/ferrox.glb` | einen magnetischen Reinstoff |
| Destillo | `models/destillo.glb` | eine reine Flüssigkeit |

Namen, Typen und Farben stehen in `src/stoffmon.html` in der Liste `SPECIES`,
das Aussehen in `monSVG`. Außerdem wären für Salzhafen schön: die neuen Figuren
für die Leute dort (wie Prof. Kolbe in Welt 1) und ein Gebäude „Trennlabor“.

## 5. Ausblick Welt 3 – Funkenstadt (chemische Reaktionen)

Noch nicht gebaut, nur zur Planung. Stoffmon dieser Welt im 2D-Spiel:
Funki, Glühli, Kühli, Bläschi, Rostel, Zündel, Akkuli, dazu die seltenen
Fenix und Energeon. Hier bitte erst anfangen, wenn Welt 2 fertig ist.

## Reihenfolge

1. Seltenheits-Optik für die vorhandenen neun Figuren
2. Kristallo und Atomion
3. Die vier Stoffmon für Salzhafen
4. Weiterentwicklungen

## Neu: Die Welten 3 bis 11 sind begehbar (allgemeine Landschaft)

Funkenstadt, Glutheim, Erzberg, Neonstadt, Kristalltal, Voltaburg, Wolkenfels,
Sauerbrunn und Kettenstadt laufen jetzt über `3d/welt.html?w=3` bis `?w=11`.
Die Landschaft wird dort automatisch aus der Karte des 2D-Spiels gebaut, die
Leute sind einfache Figuren in den Farben des 2D-Spiels. Wilde Stoffmon
erscheinen im Fenster des 2D-Spiels, nicht als 3D-Figur.

Was hier am meisten hilft (Reihenfolge nach Nutzen):

1. Ein eigenes Gebäude-Modell je Welt für das Labor (Reaktionslabor, Brennlabor,
   Hüttenlabor, Elementlabor, Salzlabor, Redoxlabor, Molekül-Labor, Säure-Labor,
   Kettenlabor) als `.glb` in `3d/models/`.
2. Figuren für die wichtigsten Leute je Welt (Bürgermeisterin Fanny, Laborleiterin
   Lena, Prof. Inert …). Die Namen stehen im 2D-Spiel in den Listen `N3` bis `N11`.
3. Stoffmon der Welten als `.glb` (Funkenstadt: funki, gluehli, kuehli, blaeschi,
   rostel, zuendel, akkuli, karamello, fenix, energeon).

Bitte weiterhin nur Dateien unter `3d/models/` ergänzen. `welt.html` wird aus
`build_welt.py` erzeugt und sollte nicht von Hand geändert werden.

## Neu: Laborraum von innen (Welten 3 bis 11)

Ist ein Laborfenster offen, steht man jetzt in einem 3D-Laborraum statt vor dem Haus
(`3d/labor_raum.js`, einfache Grundformen von Claude). Schöner wäre ein Modell
`3d/models/laborraum.glb`: ein Raum von etwa 12 × 10 m, 3,4 m hoch, mit Laborbank in der
Mitte (Brenner, Becherglas, Kolben, Reagenzglasständer, Waage), Abzug hinten rechts,
Chemikalienregal links, Sicherheitsecke rechts (Feuerlöscher, Augendusche, Erste Hilfe)
und Tafel an der Rückwand (bleibt frei, Claude schreibt den Laborname darauf).
Blick von der Tür aus auf die Rückwand. Die Weltfarbe setzt Claude per Code.

## Stand 20.12.2026: Stoffmon der Welten 7 bis 11 eingebaut

- Alle 40 Stoffmon aus Kristalltal, Voltaburg, Wolkenfels, Sauerbrunn und Kettenstadt
  (Zweig `astra/kettenstadt-stoffmon`) stehen jetzt in `welt.html`. Danke!
- Die Weiterentwicklungen ab Stufe 3 baut Claude als Nächstes ein. Bitte `welt.html`
  nicht direkt ändern: Sie wird aus `build_welt.py` erzeugt. Modelle unter `3d/models/` genügen.
- Nachtrag 20.12.: Die 78 Weiterentwicklungen der Welten 3 bis 11 und die Wechselroutine aus
  `astra/stoffmon-stufe-3-integration` sind eingebaut (Modelle, `salzhafen.html`, `test_forms.cjs`;
  die Änderungen an `build_welt.py` wurden auf den neuen Stand übertragen). Danke!
  Noch offen: Omnion mit Omniversum, schönerer Laborraum (`laborraum.glb`), übrige Bewohner.

## Stand 20.12.2026 abends: Omnion, Laborraum und Bewohner eingebaut

- `laborraum.glb` ersetzt jetzt den Grundformen-Raum in allen Laboren (Akzentleisten in der Weltfarbe,
  Laborname auf der Tafel). Danke!
- Alle 73 Bewohner aus `astra/omnion-laborraum-bewohner` stehen in ihren Welten (`mia_glutheim` als Mia in Glutheim).
- `omnion.glb` liegt bereit; im 3D-Spiel gibt es aber noch keinen Ort, an dem man Omnion bekommt (Finale fehlt).
- Noch einfache Figuren: die drei Trainer je Welt (`tr_f1` bis `tr_c3`, 27 Stück, Namen in der 2D-Karte).
  Wer mag, kann sie als `models/tr_f1.glb` usw. liefern.

## Neu 20.12.2026 spätabends: Boden und Umgebung der Welten 3 bis 11

Der Nutzer findet, dass Boden und Umgebung in einigen Welten noch sehr billig aussehen. Bisher kam von
Claude nur Code: Der Boden ist eine einfarbige Fläche mit den Kachelfarben des 2D-Spiels, ohne Textur.
Bäume, Felsen, hohes Gras, Zäune und die Kulisse am Horizont sind einfache Grundformen
(`build_welt.py`, `welt_gepraege.js`). Claude baut alles ein, was hier geliefert wird.

1. **Bodentexturen** (wichtigster Punkt), als kachelbare Bilder `3d/textures/<name>.jpg`,
   512 × 512 Pixel, hell und ruhig (die Weltfarbe legt Claude per Code darüber):
   `gras`, `weg` (Pflaster), `erde`, `sand`, `fels`, `schnee`, `platz` (Marktplatz-Platten),
   `wasser` (für leichte Bewegung). Gern je Welt eine eigene Variante, z. B. `weg_erzberg` (Schotter),
   `platz_neonstadt` (Metallplatten), `gras_glutheim` (trocken, verbrannt), `boden_kettenstadt` (Asphalt).
2. **Pflanzen und Felsen** als `.glb` in `3d/models/umgebung/` (ohne Animation, Fuß auf Höhe 0,
   je unter 100 KB, weil sie hundertfach stehen): 3 Laubbäume, 2 Nadelbäume, 1 verschneiter Nadelbaum,
   2 Büsche, 3 Felsen (klein, mittel, groß), 1 Grasbüschel für das hohe Gras, Blumen.
3. **Wegrand und Ortsbild** je Welt in `3d/models/umgebung/`: Zaun-Stück, Laterne, Bank, Wegweiser,
   Brunnen, Kisten/Fässer; dazu je Welt ein passendes Stück, z. B. Funkenstadt Grillplatz, Glutheim Holzstapel,
   Erzberg Lore mit Schienen, Neonstadt Leuchtreklame, Kristalltal Kristallfelsen, Voltaburg Strommast,
   Wolkenfels Wolkenfelsen, Sauerbrunn Quelle, Kettenstadt Ölfass und Pipeline.
4. **Uferkanten**: Steg-Stück und Uferstein, damit Wasser nicht mit harter Kante aufhört.

Format wie bisher: nur Dateien unter `3d/models/` und `3d/textures/`, `welt.html` nicht von Hand ändern.
Noch offen sind außerdem die Alltagsgegenstände und Möbel (Abschnitte vom 19.12. oben) und die 27 Trainer.

## Stand 20.12.2026 nachts: Boden und Umgebung eingebaut

- Alle 17 Bodenbilder und alle 32 Umgebungsmodelle aus PR 36 stehen jetzt in den Welten 3 bis 11 (`3d/umgebung.js`). Danke!
- Noch offen: Alltagsgegenstände und Möbel (Abschnitte vom 19.12.) und die 27 Trainer.

## Stand 20.12.2026 spät: Alltag, Möbel und Trainer eingebaut

- Alle 94 Alltagsmodelle, 15 Möbel und 27 Trainer aus PR 38 stehen jetzt in den Welten 3 bis 11. Danke!
- Damit ist von den bisherigen Aufträgen nichts mehr offen.

## Neu 20.12.2026: Wahrzeichen, Tiere und Effekte (Welten 3 bis 11)

Der Nutzer möchte das Spiel noch schöner machen. Was jetzt am meisten auffällt: Die Wahrzeichen auf
den Marktplätzen und die Kulissen am Horizont hat Claude aus Grundformen gebaut (`3d/welt_gepraege.js`).
Außerdem wirken die Welten noch still. Claude baut alles ein, was hier geliefert wird.

Allgemein: nur neue Dateien unter `3d/models/` und `3d/textures/` (dazu das Bauskript `build_*.py`),
`welt.html` und die `.js`-Dateien bitte nicht ändern. Fuß auf Höhe 0, 1 Einheit = 1 Meter,
Farben als Vertex-Farben wie bei den Umgebungsmodellen.

### 1. Wahrzeichen und Kulissen (wichtigster Punkt), in `3d/models/wahrzeichen/`

Je Welt ein **Wahrzeichen** `<welt>_wahrzeichen.glb` für die Mitte des Marktplatzes
(etwa 3–4 m breit, 4–7 m hoch, unter 400 KB) und eine **Kulisse** `<welt>_kulisse.glb` für den
Horizont (darf grob sein, wird nur von weitem gesehen, etwa 40–60 m breit, unter 400 KB).
Was sich bewegt, bitte als Animation `Idle` in derselben Datei (Schleife).

| Welt | Wahrzeichen | Kulisse |
|---|---|---|
| `funkenstadt` (Reaktionen) | Funkenturm mit Kupferspule, Funken oben (Idle: Funkeln) | Kraftwerk mit Kühltürmen, Strommasten |
| `glutheim` (Verbrennung) | Feuerschale auf Sockel (Idle: Flammen) | Vulkan mit Lavaströmen |
| `erzberg` (Metalle) | Förderturm mit Seilrad (Idle: Rad dreht) | Berge mit Stolleneingängen |
| `neonstadt` (Elemente) | leuchtendes Periodensystem als Tafel | Hochhäuser mit Neonstreifen |
| `kristalltal` (Salze) | Kochsalz-Gitter: Na⁺ violett (klein), Cl⁻ grün (groß), abwechselnd | Schneeberge |
| `voltaburg` (Elektrochemie) | Daniell-Element: Zink- und Kupferhalbzelle, Salzbrücke, Lampe | Burg mit Blitzableiter, Windräder (Idle: drehen) |
| `wolkenfels` (Moleküle) | Wassermolekül H₂O mit gewinkelter Form (ca. 104,5°) | schwebende Felsinseln, Heißluftballon |
| `sauerbrunn` (Säuren, Basen) | Brunnen mit Rotkohl-Wasser (Idle: Farbwechsel rot → violett → grün → gelb, oder Wasser als eigenes Teil `wasser`, dann färbt Claude) | Kurhaus, dampfende Quellen |
| `kettenstadt` (Kohlenstoff) | Hexan-Kette als Zickzack mit C-Atomen schwarz/grau und H-Atomen weiß | Raffinerie mit Fackel und Schornsteinen |

Bitte fachlich richtig bleiben (Farben der Atome wie im Spiel, Ionen beschriftet oder durch Größe
unterscheidbar). Claude schreibt die fachlichen Punkte danach in die Prüfliste.

### 2. Tiere und Leben, in `3d/models/tiere/`

Kleine Tiere, die Claude in den Welten herumlaufen, fliegen oder schwimmen lässt.
Je unter 150 KB, Animationen `Idle` und `Move` (Schleife, Bewegung auf der Stelle, Claude bewegt das Tier):

- überall: `vogel` (fliegt), `schmetterling`, `fisch` (schwimmt), `ente` (schwimmt), `katze`, `hase`, `eichhoernchen`
- je Welt ein passendes Tier, zum Beispiel:
  Funkenstadt `gluehwuermchen` (Schwarm, leuchtet), Glutheim `salamander`, Erzberg `maulwurf`,
  Neonstadt `taube`, Kristalltal `schneehase`, Voltaburg `zitteraal` (im Wasser),
  Wolkenfels `adler` (kreist hoch oben), Sauerbrunn `frosch`, Kettenstadt `kuh` (passt zur Biogasanlage)
- dazu `wolke_1`, `wolke_2`, `wolke_3` (weiche, flache Wolken, ohne Animation; Claude lässt sie ziehen)

### 3. Effekte bei Aktionen, in `3d/textures/effekte/`

Claude baut die Effekte als kleine Teilchen-Animationen (viele kleine Bilder, die aufsteigen,
wirbeln und verblassen). Dafür bitte **Teilchenbilder** als PNG mit durchsichtigem Hintergrund,
128 × 128 Pixel, weiß oder hell (Claude färbt passend zur Welt):

- `funke`, `stern`, `glitzer`, `blase`, `dampf` (weiche Wolke), `flamme`, `tropfen`, `kristall`, `blitz`, `ring` (Kreiswelle)

Diese Bilder sollen zu diesen Momenten passen (Claude baut die Kombination):

| Moment | Idee |
|---|---|
| Stoffmon gefangen | Ring-Welle und Sterne |
| Weiterentwicklung | heller Lichtwirbel, dann Glitzer |
| Truhe geöffnet / Rätsel gelöst | Glitzer, der aufsteigt |
| Abzeichen erhalten | Sterne und Funken wie ein kleines Feuerwerk |
| Alltagsgegenstand gefunden | kurzer Glitzer am Gegenstand |
| Füttern | kleine Blasen oder Tropfen |
| je Welt beim Wahrzeichen (dauerhaft, leise) | Funkenstadt Funken, Glutheim Flammen, Sauerbrunn Dampf, Kristalltal Kristalle, Voltaburg Blitze |

Gern zusätzlich ein Vorschaubild `3d/textures/effekte/vorschau.png`, auf dem alle Teilchen nebeneinander zu sehen sind.

Reihenfolge, falls nicht alles auf einmal geht: erst 1 (Wahrzeichen), dann 3 (Effekte), dann 2 (Tiere).

## Stand 20.12.2026 spät: Wahrzeichen, Tiere und Effekte eingebaut

- Alle 9 Wahrzeichen, 9 Kulissen, 16 Tiere, 3 Wolken und 10 Teilchenbilder stehen jetzt in den Welten 3 bis 11, mit Animationen. Danke!
- Damit ist von den bisherigen Aufträgen nichts mehr offen.

## Neu 20.12.2026: Wahrzeichen und Kulissen für Kolbenhausen und Salzhafen (Welten 1 und 2)

Die Welten 1 und 2 haben jetzt dieselben Bodenbilder, Bäume, Laternen, Tiere, Wolken und Effekte wie die Welten 3 bis 11
(Code `3d/welt12_leben.js`, eingesetzt mit `3d/einbau_welt12.py`). Es fehlen nur noch je ein Wahrzeichen und eine Kulisse.
Format genau wie beim letzten Auftrag: neue Dateien in `3d/models/wahrzeichen/`, Bauskript dazu, Fuß auf Höhe 0,
1 Einheit = 1 Meter, Vertex-Farben, Bewegtes als Animation `Idle` (Schleife). `kolbenhausen.html` und `salzhafen.html` bitte nicht ändern.

| Welt | Wahrzeichen (ca. 3–4 m breit, 4–6 m hoch, unter 400 KB) | Kulisse (ca. 40–60 m breit, grob, unter 400 KB) |
|---|---|---|
| `kolbenhausen` (Stoffeigenschaften) | Großer Erlenmeyerkolben auf einem Sockel; an den vier Seiten kleine Zeichen für Schmelzen (Eiswürfel), Lösen (Zucker im Glas), Leiten (Glühbirne) und Magnetismus (Hufeisenmagnet). Idle: Blubbern im Kolben, Glühbirne flackert leicht | Sanfte Hügel mit Wald, ein Windrad, ein entfernter Kirchturm (das Dorf liegt im Tal; einen Vulkan und Schneeberge gibt es in Kolbenhausen schon) |
| `salzhafen` (Gemische und Trennverfahren) | „Trennbrunnen“: drei Stationen auf einem runden Sockel – Trichter mit Filterpapier (Filtrieren), Kolben mit Kühler und Auffanggefäß (Destillieren), flache Schale mit Salzkristallen (Eindampfen). Idle: Tropfen fallen, Dampf steigt | Im Norden Felsküste mit einem Gradierwerk und Salzbergen; dazu `salzhafen_schiffe.glb`: 2–3 kleine Segelschiffe für das offene Meer im Süden (Idle: leichtes Schaukeln) |

Fachlich bitte genau: Beim Destillieren steigt der Dampf in den Kühler und tropft als Flüssigkeit ins Auffanggefäß; beim Filtrieren bleibt der Feststoff im Filter.
Den Platz auf der Karte sucht Claude aus.

## Stand 21.12.2026: Wahrzeichen und Kulissen der Welten 1 und 2 eingebaut

- Alle fünf Modelle aus PR 45 stehen im Spiel: Erlenmeyerkolben und Hügel mit Windrad in Kolbenhausen,
  Trennbrunnen, Felsküste mit Gradierwerk und Segelschiffe in Salzhafen. Das Glas wird durchsichtig gezeichnet. Danke!

## Neu 21.12.2026: Gehen und Sitzen für alle Figuren

**Stand 25.12.2026: geliefert (PR 44) und eingebaut (`3d/leute.js`). Danke!**

Die Welten sollen lebendiger wirken. Bäume wiegen sich jetzt im Wind, Pollen schweben, mehr Tiere laufen an den Wegen.
Code dazu: `3d/wind.js`, `3d/leben.js`, `3d/welt12_leben.js`. Die Leute stehen aber noch immer an einer festen Stelle.
Damit sie über den Platz schlendern und sich auf Bänke setzen können, brauchen alle Figuren zwei neue Animationen.

**Welche Dateien:** Alle 144 Figuren in `3d/models/`, die schon `Idle`, `Greet` und `Explain` haben.
Das sind alle Bewohner, die 27 Trainer `tr_*`, Bodo (`bodo`, `bodo_hafen`) und die Leute aus Kolbenhausen und Salzhafen.
Diese Liste findet sie (Python):
`[f for f in glob('3d/models/*.glb') if {'Greet','Explain'} <= {a['name'] for a in gltf(f)['animations']}]`

**Neue Animationen (zusätzlich, die alten bleiben unverändert):**

| Name | Inhalt | Länge |
|---|---|---|
| `Walk` | Ruhiges Gehen **auf der Stelle**: Die Figur bleibt am Ursprung, das Spiel schiebt sie selbst. Arme schwingen gegengleich, leichtes Auf und Ab der Hüfte. Blick nach +z (wie bisher) | 1,0 s, nahtlose Schleife |
| `Sit` | Sitzen auf einer Bank: Hüfte (`Hips`) auf **0,45 m Höhe** und etwa 0,15 m nach hinten (−z), Oberschenkel waagerecht nach vorn, Unterschenkel senkrecht, Hände auf den Knien. Dazu leichtes Atmen und ab und zu ein Kopfnicken | 4 s, nahtlose Schleife |

Zur Höhe: Die Sitzfläche von `3d/models/umgebung/bank.glb` liegt bei etwa 0,45 m. Wer mag, passt die Bank so an, dass sie genau dazu passt.

**Wichtig für den Einbau:**
- Die Knotennamen bleiben gleich (`Root`, `Hips`, `ThighR` … `Head`), damit der Mischer im Spiel weich zwischen `Idle`, `Walk` und `Sit` wechseln kann.
- Keine Verschiebung des Knotens `Root` in `Walk` (kein „Root Motion“).
- Am besten ein gemeinsames Skript (z. B. `3d/models/build_bewegung.py`), das die beiden Clips an alle 144 Dateien anhängt, statt jede Figur einzeln zu bauen.
  Die Dateien dürfen dabei höchstens 15 % größer werden.
- Bitte einen Branch mit einem PR liefern, wie bisher. `welt.html`, `kolbenhausen.html` und `salzhafen.html` bitte nicht ändern.

Den Rest übernimmt Claude: Wege der Leute (über Plätze, zur Bank, zurück), Ausweichen und Begrüßen.

## Neu 21.12.2026: Schönere Grafik bei gleicher Größe und Geschwindigkeit (Probewelt Funkenstadt)

Das Spiel soll hochwertiger aussehen. Es darf dabei aber nicht größer werden und auf dem iPad nicht langsamer laufen.
Bitte zuerst **nur Funkenstadt** (Welt 3) umbauen. Danach vergleichen wir vorher und nachher und entscheiden über die anderen Welten.

**Messung heute in Funkenstadt** (alle sichtbaren Dreiecke der Szene, ungefähr):
- eingebackene Landschaft: 630 000
- Modelle (Leute, Stoffmon, Tiere, Wahrzeichen): 750 000

Den größten Teil der Modelle machen die Figuren aus.

| Gruppe | Dreiecke heute (Mittel / höchstens) | Größe heute | Auf dem Bildschirm |
|---|---|---|---|
| Bewohner und Trainer | 14 300 / 25 400 | ~380 KB | klein, meist weit weg |
| Stoffmon | 12 200 / 14 600 | ~310 KB | klein bis mittel |
| Gebäude | 5 200 / 8 100 | ~210 KB | groß, immer im Bild |
| Wahrzeichen | 3 200 / 4 000 | ~200 KB | groß, Mittelpunkt der Welt |
| Tiere | 1 200 / 1 700 | ~18 KB | klein |

### 1. Packen (Dateien kleiner, gleiches Aussehen)

- Ecken, Normalen und Farben mit **`KHR_mesh_quantization`** speichern:
  - Positionen als `SHORT` (normalisiert, Maßstab über die Knoten-Skalierung)
  - Normalen als `BYTE` (normalisiert)
  - Farben als `UNSIGNED_BYTE` (normalisiert)
  - Zeiten und Werte der Animationen bleiben `FLOAT`.
- **Kein Draco und kein Meshopt.** Das Spiel liest die Dateien mit einem eigenen kleinen Lader. Quantisierung kann Claude leicht einbauen, für Draco und Meshopt bräuchte es zusätzliche Programmteile.
- Ziel: Dateien etwa halb so groß. Man darf keinen Unterschied sehen, auch nicht beim Zittern in Animationen.

### 2. Schöner ohne Mehraufwand fürs iPad (in die Farben einbacken)

- **Weiche Schatten** in Ecken, Falten und unter Dächern (Ambient Occlusion) fest in die Vertexfarben einbacken. Dazu ein leichtes Licht von oben: oben etwas heller, unten etwas dunkler.
- **Sanfte Farbverläufe** statt flacher Einzelfarben, zum Beispiel Dachziegel, Fassaden, Haare und Kleidung.
- **Eine abgestimmte Farbpalette für Funkenstadt** (warm, Funken, Kupfer, Gelb), damit Gebäude, Wahrzeichen und Leute zusammenpassen.
- Das alles steckt nur in den Farben. Es kommen keine Bilddateien und keine zusätzlichen Lichter dazu.

### 3. Bessere Modelle bei gleicher Gesamtmenge (Dreiecke umverteilen)

Was man aus der Spielkamera kaum sieht, wird sparsamer. Was groß im Bild ist, darf feiner werden. Die Summe soll höchstens so groß sein wie heute.

| Gruppe | Neue Obergrenze | Hinweis |
|---|---|---|
| Bewohner und Trainer | **7 000** | Gesicht und Silhouette bleiben gut erkennbar. Gespart wird an Stellen, die man nicht sieht (Fußsohlen, Innenseiten, sehr runde Teile) |
| Stoffmon | **9 000** | dasselbe |
| Gebäude | **12 000** | mehr Details: Fensterrahmen, Dachkanten, Schornsteine, Schilder |
| Wahrzeichen | **20 000** | darf deutlich schöner werden, es ist der Blickfang |
| Tiere, Umgebung | wie heute | |

Die Animationsnamen (`Idle`, `Greet`, `Explain`, bei Stoffmon wie bisher), die Knotennamen, die Maße und die Blickrichtung (+z) bleiben gleich. Dann muss im Spiel nichts angepasst werden.

### Lieferung

- Welche Dateien:
  - alle Funkenstadt-Dateien: Gebäude `funkenstadt_*.glb`, die 12 Bewohner, die Trainer `tr_f1` bis `tr_f3`, die Stoffmon von Funkenstadt mit ihren Stufe-3-Formen sowie `wahrzeichen/funkenstadt_wahrzeichen.glb` und `wahrzeichen/funkenstadt_kulisse.glb`
  - mit **denselben Dateinamen**, damit die alte und die neue Fassung leicht zu vergleichen sind
- Dazu eine kurze Tabelle: Datei, Dreiecke vorher und nachher, KB vorher und nachher.
- Bitte einen Branch mit einem PR, wie bisher. `welt.html`, `kolbenhausen.html` und `salzhafen.html` bitte nicht ändern.

Claude erweitert den Lader um die gepackten Dateien und vergleicht dann Ladezeit, Bildrate und Aussehen vorher und nachher.
