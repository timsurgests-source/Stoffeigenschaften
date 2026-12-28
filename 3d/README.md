# Stoffmon · Kristallbucht

Die 3D-Fassung läuft unabhängig vom Hauptspiel. Im Ordner `3d` startet
`python3 -m http.server 8000` einen lokalen Webserver. Öffne anschließend
[die Kristallbucht](http://localhost:8000/) oder
[die Modellansicht](http://localhost:8000/#forscher).

Das Personensymbol öffnet den Forscher. Ziehen dreht ihn, Mausrad oder
Zweifingergeste zoomen. **Drehen** wechselt die Seite. **Laufen** und
**Details** schalten Laufanimation und Nahansicht ein und aus. **Zum Spiel**
bringt dich an dieselbe Stelle zurück.

## Offline spielen

Die Webfassung lädt das Modell aus `models/forscher.glb`. Für eine einzelne
HTML-Datei mit eingebettetem Modell kannst du im Ordner `3d` Folgendes ausführen.

```sh
python3 offline.py --forscher
```

Die Datei startet in der Modellansicht. Ohne `--forscher` beginnt sie im Tal.

## Modell bearbeiten

Die GLB enthält 18 bewegliche Meshes unter zwei übergeordneten Knoten und die
Animationen `Idle` und `Run`. Die Augen blinzeln im Spiel. Die Gelenke nutzen
lokale Drehpunkte. Die Farbe steckt in `COLOR_0`, die Oberfläche in
`_FINISH`. Der Shader im Spiel ergänzt Glanz und die leuchtenden Details.

Zum Bearbeiten lässt sich die GLB direkt in Blender importieren. Aus dem
Modellskript entstehen in einem separaten Ausgabeordner die Blender-Datei mit
Grundpose und die GLB mit beiden Bewegungsabläufen.

```sh
blender -b -t 4 --python-exit-code 1 -P models/build_forscher.py -- ./build
```

Getestet mit Blender 4.3.2. Das Skript setzt die Szene zurück und ist für
einen eigenen Blender-Prozess vorgesehen. Kopiere die neu erzeugte GLB nach
Prüfung nach `models/forscher.glb`. Der kleine Loader in `index.html`
erwartet die vom Skript erzeugte Datenstruktur und die beiden Animationen.
Für beliebige andere Modelle ist ein allgemeiner glTF-Loader nötig.

## Die Welten im Überblick

| Welt | Datei | Stand |
|---|---|---|
| 1 Kolbenhausen | `kolbenhausen.html` | eigene 3D-Landschaft, Labor, Fangen, Team, Arena, Stimmen |
| 2 Salzhafen | `salzhafen.html` | eigene 3D-Landschaft, Trennlabor, Aufträge, Fangen |
| 3 Funkenstadt bis 11 Kettenstadt | `welt.html?w=3` … `welt.html?w=11` | allgemeine 3D-Landschaft, Inhalte vollständig aus dem 2D-Spiel |

### Wie `welt.html` funktioniert

`welt.html` lädt das unveränderte 2D-Spiel (`../index.html`) unsichtbar in einen
Rahmen. Von dort kommen Karte, Leute, Gespräche, Labore, Aufgaben, Team, Menü,
Abgabe und der Spielstand. Die 3D-Seite baut aus der Karte eine Landschaft
(Häuser, Bäume, Wege, hohes Gras), stellt die Leute als Figuren hin und meldet
dem 2D-Spiel, wohin der Forscher läuft und wen er anspricht. Gespräche und
Fenster des 2D-Spiels erscheinen dann über der 3D-Ansicht.

- Verbesserungen am 2D-Spiel kommen dadurch automatisch auch in diesen Welten an.
- Der Spielstand liegt getrennt vom echten 2D-Spiel unter `stoffmon3d-kern`.
- Team und Wissen aus Kolbenhausen und Salzhafen (3D) werden beim Start übernommen;
  höhere Stufen werden zurückgeschrieben.
- `welt.html` wird aus der Vorlage erzeugt: `python3 3d/build_welt.py`.
  Änderungen deshalb in `build_welt.py` vornehmen, nicht in `welt.html`.
- Zum Testen lässt sich jede Welt direkt öffnen, z. B. `welt.html?w=5`.
- Das Laborgebäude jeder Welt ist ein eigenes Modell (`models/<gebäude-id>.glb`,
  z. B. `models/reaktionslabor.glb`). Fehlt die Datei, steht dort ein einfaches Haus.
- Seltenheitsstufen und das Füttern als vier Aufgaben (Leckerbissen, Doppelwunsch,
  Buffet, Meisterrätsel) gelten auch hier. Sie werden beim Laden von außen auf das
  2D-Spiel aufgesetzt (Abschnitt „Extras“ in `build_welt.py`); fehlt dort eine
  erwartete Stelle, läuft die Welt ohne das Extra weiter. Die Raten-Regel gibt es
  hier nicht, weil nur fertig untersuchte Karten angeboten werden.
- Stimmen: Die Begrüßungen der wichtigen Leute sind aufgenommen (`audio/w<Welt>_…mp3`,
  Besetzung in `audio/WELT_STIMMEN.md`). Sie laufen, wenn der Ton im Spiel an ist.
- Truhen öffnen sich, wenn man sie antippt oder daneben die Taste unten rechts drückt.
- Wegweiser: Nur die Leute, bei denen es im laufenden Kapitel weitergeht, tragen eine goldene Raute (aus `questMarks()`
  des 2D-Spiels) und sind von überall zu sehen. Die Hinweiszeile unten nennt den ersten offenen Auftrag.
- Lange Fenster: Beim Antippen bleibt die Scroll-Stelle, solange der Text über dem Knopf gleich bleibt. Eine neue
  Rückmeldung (richtig/falsch) wird immer ins Bild geholt. Das gilt allgemein für alle Fenster des 2D-Spiels.
- Wegsuche beim Antippen eines Namens: Das Wegraster hält 0,2 Abstand zu Wänden, damit die Figur nicht an Hauskanten hängt.
- Füttern: Die Team-Karte nennt die Aufgabe, die wirklich kommt. Auf Stufe 5 gibt es keine Futterkarten mehr.
- Durchgespielt bis zum Abzeichen (Dezember 2026): alle Welten 3 bis 11.

### Eigenes Gesicht je Welt (Wahrzeichen, Kulisse, Himmel)

Die Karten der Welten 3 bis 11 haben im 2D-Spiel fast denselben Grundriss (gleiche Häuser, gleicher
Marktplatz, gleiche Haltestelle). Damit die Welten trotzdem verschieden aussehen, bekommt jede in 3D:

| Welt | Wahrzeichen auf dem Marktplatz | Kulisse am Horizont | am Wegrand |
|---|---|---|---|
| 3 Funkenstadt | Funkenturm mit Kupferspule und Blitzen | Kraftwerk mit dampfenden Kühltürmen, Strommasten | Laternen |
| 4 Glutheim | Feuerschale mit Flammen | Vulkan mit Lavaströmen und Rauch | Fackeln, Holzstapel |
| 5 Erzberg | Förderturm mit drehendem Seilrad, Lore | Felsberge, Stolleneingang | Loren, Erzbrocken |
| 6 Neonstadt | leuchtendes Periodensystem | Hochhäuser mit Neonstreifen | Neonlaternen |
| 7 Kristalltal | Kochsalz-Gitter (Na⁺ violett, Cl⁻ grün), dreht sich | Schneeberge, Riesenkristalle | Kristalle |
| 8 Voltaburg | Daniell-Element (Zink/Kupfer) mit leuchtender Lampe | Burg mit Blitzableiter, Windräder | Kupferspulen |
| 9 Wolkenfels | Wassermolekül, dreht sich | schwebende Felsinseln, Wolken, Ballon | Wetterfahnen |
| 10 Sauerbrunn | Brunnen, Wasser wechselt die Rotkohl-Farben (rot bis gelb) | Kurhaus, dampfende Quellen | Flaschen mit Indikatorfarben |
| 11 Kettenstadt | Kohlenstoffkette (Hexan), dreht sich | Raffinerie mit Fackel und Rauch | Fässer |

Dazu hat jede Welt eigene Himmelsfarben, eigenen Dunst und eigene Hauswände (`SKY` und `WALL` in
`build_welt.py`). Der Quelltext für Wahrzeichen, Kulisse und Wegrand steht in `3d/welt_gepraege.js`
und wird beim Erzeugen in `welt.html` eingesetzt. Beim Ankommen schaut die Kamera zum Marktplatz;
steht sie hinter dem Forscher im Wald, rückt sie näher heran.

### Eigene, größere Karten mit Alltagsorten (alle Welten von 3 bis 11)

Eine Welt mit Eintrag in `3d/karten.js` baut sich nicht mehr aus der 2D-Karte, sondern aus einer eigenen,
größeren Karte (Sauerbrunn: 64 × 46 statt 44 × 32 Felder). Das 2D-Spiel bleibt unverändert:

- Jede Person, jede Tür, jedes Schild und jede Truhe des 2D-Spiels hat auf der neuen Karte einen festen
  Platz. Gespräche und Türen laufen über die alten 2D-Felder (`t` bzw. `dt`), Aufträge stimmen deshalb weiter.
- Steht der Forscher im hohen Gras, steht er im 2D-Spiel auf einem Feld derselben Grasart (dort entstehen die
  Begegnungen), sonst auf einem ruhigen Platzfeld.
- Den Platz des Forschers merkt sich die 3D-Seite selbst (`stoffmon3d-ort-10`); wer mit dem Bus abfährt und
  wiederkommt, steht wieder an der Haltestelle.
- **Alltagsorte**: Gegenstände aus dem Alltag mit goldener Kugel. Ansehen, Frage beantworten, sammeln.
  Richtig beim ersten Versuch 10 Punkte, sonst 5. Ein Fund bringt mit 25 % Chance 1 Futterbeutel, gezogen wie
  aus einer Urne ohne Zurücklegen: 12 Kugeln, 4 Treffer; gezogene Kugeln bleiben draußen, ist die Urne leer,
  wird sie neu gefüllt (je Welt, im Spiel nicht sichtbar). Wer alle Gegenstände einer Welt
  gefunden hat, bekommt zusätzlich 1 Bonus-Futterbeutel.
  Übersicht unter „Funde“, Stand im Speicher `stoffmon3d-alltag`.
- Sauerbrunn hat ein **begehbares Wohnhaus** (Küche, Bad, Flur mit Putzschrank). Betritt man es, senken sich
  die Wände und das Dach verschwindet.

Sauerbrunn, 13 Alltagsgegenstände: Essigflasche, Natron, Rotkohl im Topf (Küche); Entkalker, Duschgel
„pH-hautneutral“, WC-Reiniger (Bad); Abflussreiniger (Putzschrank); blaue Hortensien (Gärtnerei);
Ameisenhaufen (Waldrand); Tropfsteine (Höhleneingang); pH-Messkoffer (Schwimmbad); Tabletten gegen
Sodbrennen (Apothekenstand); Trinkquelle (Marktplatz). Texte und Fragen stehen in `karten.js`.

Die Welten 3 bis 9 und 11 nutzen einen gemeinsamen Bauplan (`grossKarte` in `karten.js`): Karte 64 × 46,
je ein begehbares Haus, besondere Orte passend zum Thema und 10 bis 11 Alltagsgegenstände. Die Kulissen hinter
dem Waldrand (`welt_gepraege.js`) rücken bei großen Karten nach außen. Tipp und Thema in den Texten der
Alltagsfunde kommen je Welt aus `karten.js` (`tip`, `topic`).

| Welt | Thema | Begehbares Haus | Besondere Orte | Alltagsgegenstände |
|---|---|---|---|---|
| 3 Funkenstadt | chemische Reaktionen | Lehrküche | Grillplatz, Sportplatz, Parkplatz, Garten, Feuerwerk-Testfeld; die 21 Foto-Orte stehen an passenden Stellen | Brausetablette, Apfel, Toast, Schokolade, Backpulver, Streichhölzer, Kühlpack, rostiges Fahrrad, Katalysator, Kompost |
| 4 Glutheim | Verbrennung | Feuerwehr-Übungshaus | Köhlerei, Mühle, Kerzenstand, Grillplatz, Lavafelsen | Gasherd, Fettbrand, Löschdecke, Rauchmelder, Kaminofen, Kerze, Mehlstaub, Kohlenmeiler, Stahlwolle auf der Waage, Grill, CO₂-Löscher |
| 5 Erzberg | Metalle, Redox | Schmuckladen | Bergwerk, Fluss mit rostiger und gestrichener Brücke, Bahngleis, Schrottplatz, Hochofen | Goldring, Silberlöffel, Kupfertopf, Brücke, verzinkter Zaun, Kupferdach, Thermit, Alu-Recycling, Hochofen, Magnetkran |
| 6 Neonstadt | Periodensystem | Elektroladen | Leuchtreklame, Ballonstand, Schwimmbad, Saline, orange Laternen | Neon, Helium, Chlor, Fluorid, Lithium-Akku, Argon-Glühbirne, Bleistift, Natriumlaterne, Kochsalz, Ordnungszahl |
| 7 Kristalltal | Salze, Ionen | Salzladen | Salzstollen, Gradierwerk, Streufahrzeug, Bauernhof, Praxis | Mineralwasser, Salzkristalle, Salz in der Pfanne, Streusalz, Steinsalz, Gradierwerk, Infusion, Leckstein, Leitfähigkeit, Dünger |
| 8 Voltaburg | Elektrochemie | Tüftelwerkstatt | See mit Bootssteg, Wasserstoff-Tankstelle, Ladesäule, Windrad | Zitronenbatterie, Silber putzen, Taschenlampe, Alufolie und Zahnfüllung, Opferanode, E-Bike laden, Vergolden, Wasserstoffbus, Batterie-Sammelbox, Elektrolyse |
| 9 Wolkenfels | Moleküle, Wasser | Berghütte | Wasserfall, Bergsee mit Eisschollen, Teich mit Wasserläufern, Fabrik am Ufer, Wetterwarte | Geplatzte Flasche, Spülmittel, Regenjacke, Eis schwimmt, Wasserläufer, Öl auf Wasser, runde Tropfen, Wolke, Wasserstrahl und Ballon, Sauerstoff O₂ |
| 11 Kettenstadt | organische Chemie, Klima | Supermarkt | Tankstelle, Strand, Moor, Kuhweide mit Biogasanlage, Raffinerie | Desinfektionsmittel, Pfandautomat, Gaskartusche, Zapfsäule, Plastik am Strand, Gelber Sack, Moor, Kühe und Methan, Biogas, Destillation |

### Laborheft und Alltagsproben (Labore der Welten 3 bis 11)
Steht in `3d/labor_extra.js`. `build_welt.py` setzt die Datei beim Laden in das 2D-Spiel ein, das 2D-Spiel selbst bleibt unverändert.
- **Laborheft**: Jeder richtig ausgewertete Laborversuch wird zu einer Protokollseite (Vermutung, Beobachtung, Deutung, Ergebnis).
  Ebenso jede Alltagsprobe. Der Knopf „Laborheft“ steht oben in der Laborauswahl. Dort kann man das Heft auch drucken oder als PDF sichern.
  Speicher: `stoffmon3d-laborheft` (je Welt). Seiten aus der Zeit vor dieser Neuerung fehlen.
- **Alltagsproben**: vier kurze Versuche je Welt zu Alltagsgegenständen, die man draußen gefunden hat
  (Vermutung → Versuch → Beobachtung → Deutung). Eine Probe ist erst frei, wenn ihr Gegenstand gefunden ist.
  Sind alle vier einer Welt geschafft, gibt es einmal 1 Futterbeutel. Inhalte und Versuchsbilder stehen in `AP` in `labor_extra.js`;
  bei jeder Deutungsfrage ist die erste Antwort die richtige (angezeigt wird gemischt).
- **Aussehen des Laborfensters** (ebenfalls in `labor_extra.js`, Abschnitt „Laborfenster-Design“):
  Kopfzeile in der Weltfarbe mit Weltname (`WCOL`), Fliesenwand und Holzbank statt Rasterpapier (`WALL`, ersetzt `BG` nach jedem Zeichnen),
  eine Schritt-Leiste Sicherheit › Vermutung › Versuch › Beobachtung › Deutung (bzw. Protokoll in Welt 3) und
  in der Auswahl ein kleines Vorschaubild jedes Versuchs statt des Kolbens.
- **Sicherheit zuerst nur einmal je Welt**: Wer die Sicherheitsfragen einer Welt bestanden (oder dort schon einen Versuch geschafft) hat,
  beginnt weitere Versuche direkt mit der Vermutung. Speicher: `stoffmon3d-sicherheit`.
- **Laborraum** (`3d/labor_raum.js`, von `build_welt.py` in die 3D-Seite eingesetzt): Solange Labor, Alltagsprobe
  oder Laborheft offen sind, zeigt der Hintergrund einen 3D-Laborraum (eigene Szene und Kamera) statt der Welt vor dem Haus.
  Der Raum ist Astras Modell `models/laborraum.glb` (Akzentleisten in der Weltfarbe, Tafel mit Laborname und Welt);
  fehlt die Datei, baut der Code einen einfachen Raum aus Grundformen. Beim Schließen steht man wieder draußen.

### Figuren in den Welten 3 bis 11

In jeder Welt stehen 10 bis 12 Bewohner als bewegte Figuren von Astra (alle festen Bewohner des 2D-Spiels),
dazu Busfahrer Bodo mit der Figur aus Salzhafen. Die Dateien liegen in `3d/models/`
und heißen wie die Figur im 2D-Spiel (zum Beispiel `mira.glb`); Ausnahme: Mia aus Glutheim ist `mia_glutheim.glb`
(`mia.glb` ist die Salzhafen-Mia). Die Liste steht in `build_welt.py` unter `FIG_IDS`. Die Figuren grüßen,
wenn man näher kommt, und erklären, solange man bei ihnen steht. Nur die drei Trainer je Welt (`tr_...`) sind
noch einfache Figuren. Fehlt eine Datei, erscheint ebenfalls die einfache Figur.

`models/omnion.glb` (Omnion, Vorstufe von Omniversum) liegt bereit, steht aber noch nirgends: Im 2D-Spiel bekommt
man Omnion erst im großen Finale („Gipfeltreffen“), und das gibt es in 3D noch nicht.

### Stoffmon in den Welten 3 bis 11

Die Stoffmon einer Welt stehen als bewegte Figuren von Astra in der Landschaft (`models/<art>.glb`,
zum Beispiel `funki.glb`). Welche Arten zu einer Welt gehören, liest `welt.html` aus dem 2D-Spiel
(`SPECIES`, Feld `c3` bis `c11`); es gibt also keine eigene Liste in `build_welt.py`.

- **Wilde Arten** (die im hohen Gras vorkommen, Tabelle `ENC3` usw.) stehen je einmal in ihrem Gras,
  möglichst weit auseinander und nicht am Rand des Grases. Gefangen wird weiter über das Fenster des 2D-Spiels.
- **Seltene Arten** (nicht im Gras, z. B. Fenix, Energeon) stehen links und rechts vor der Labortür,
  sobald sie im Team sind.
- Die Figuren zeigen je nach Abstand ihre zwei Bewegungen (wie in Salzhafen). Antippen und „Ansehen“
  öffnet einen kurzen Steckbrief (Typ, Seltenheit, Lebensraum).
- Eingebaut sind alle Welten 3 bis 11 (74 Figuren, Dateiname = Artname, z. B. `wuerfli.glb`).
- Ab Teamstufe 3 zeigt die Figur die Weiterentwicklung (78 Modelle von Astra, siehe nächster Abschnitt).

### Entwicklung auf der Karte in Salzhafen und den Welten 3 bis 11

Die Figur einer Art zeigt ab Teamstufe 3 die Entwicklung. Bis dahin steht dort
die Grundform. In Salzhafen stammt die Stufe aus dem gemeinsamen Kolbenhausen-
Spielstand, in den übrigen Welten aus dem Team des eingebetteten Spiels.
Nach dem Schließen des Teammenüs aktualisiert sich die Karte. Auch beim
Laden eines vorhandenen Spielstands wird die Form geprüft.

Der Modellwechsel behält den Standort, den Schatten und das Interaktionsziel.
Der Dateiname entsteht aus dem Entwicklungsnamen in Kleinbuchstaben mit
Umlautumschreibung, etwa `Dünkrab` → `models/duenkrab.glb`. Schlägt das
Laden fehl, bleibt die Grundform sichtbar. Der nächste Kartenabgleich kann
den Download nach fünf Sekunden erneut versuchen.

Die gemeinsame Routine steht in `salzhafen.html` zwischen den Markierungen
BEGINN STUFE 3 und ENDE STUFE 3. Nach Änderungen `python3 3d/build_welt.py`
im vollständigen Git-Checkout ausführen. Mit `node 3d/test_forms.cjs` lassen
sich die GLBs mit den mitgelieferten Three.js-Ladern ohne Browser testen.

### Futterbeutel, Meister-Sterne und Pfleger-Rang (gilt in allen 3D-Welten)

Ein Stoffmon steigt nur noch auf eine Weise: Das Kind löst im Menü „Team“ eine Fütter-Aufgabe.

- **Futterbeutel verdienen:** Jede Belohnung, die früher sofort eine Stufe gab, gibt jetzt
  einen Futterbeutel (gelöste Aufträge, neue Stoffmon, Siege gegen Trainer, in Kolbenhausen
  der erste Arena-Sieg zwei Stück). Ein doppelt getroffenes wildes Stoffmon gibt nur beim
  ersten Mal je Art einen Beutel, sonst ließen sich Beutel endlos sammeln.
- **Menge (in Erzberg gezählt):** 18 Beutel bis zum Abzeichen, dazu 3 von Trainern und rund
  5 für neue Arten. Drei Stoffmon auf Stufe 5 kosten 11, alle Arten mit allen Sternen 55.
- **Futterbeutel einlösen:** Das Kind wählt selbst, wen es füttert. Der Beutel wird erst
  bei richtiger Lösung verbraucht; ein Fehlversuch kostet nichts.
- **Meister-Sterne:** Nach Stufe 5 gibt es je Stoffmon bis zu drei Sterne, jeder über ein
  Meisterrätsel. Sterne machen nicht stärker, sie zeigen Können.
- **Pfleger-Rang:** Punkte = höchste Stufe jeder Art plus Sterne, über alle Welten.
  Ränge ab 0, 10, 25, 45, 70, 100 und 140 Punkten (Futter-Lehrling bis Stoffmon-Meister).
- **Technik:** Alle 3D-Seiten teilen sich den Speicher-Eintrag `stoffmon3d-pflege`
  (`b` Beutel, `st` Sterne je Art, `lv` höchste Stufe je Art, `d` Arten, deren Doppel-Beutel schon vergeben ist). In `welt.html` steckt das
  im Abschnitt „Futterbeutel, Meister-Sterne, Pfleger-Rang“ von `build_welt.py`: Ein Wächter
  um alle Aktionen des 2D-Spiels nimmt fremde Stufen-Anstiege zurück und schreibt dafür
  Beutel gut. In Salzhafen gibt es kein Team-Fenster; gefüttert wird in Kolbenhausen
  oder in den Welten 3 bis 11.

### Figuren und Gebäude in Salzhafen

- `salzhafen.html` lädt beim Start Astras Modelle: neun Leute (`hanne`, `finn`,
  `kira`, `lotte`, `jorge`, `ole`, `mia`, `sami`, `bodo_hafen`), vier Stoffmon
  (`salzling`, `destillo`, `sandkrab`, `ferrox`), vier Gebäude (`trennlabor`,
  `hafenamt`, `fischerhaus`, `salzsiederei`) und den Kutter (`fischerboot`).
- Fehlt eine Datei (zum Beispiel offline), erscheint dafür die alte einfache Figur.
- Leute grüßen, wenn man näher kommt, und erklären danach; Stoffmon zeigen je
  nach Abstand ihre zwei Bewegungen (Liste `figs`).

### Figuren in Kolbenhausen

- Magnetix, Voltaro, Frosti, Zitrolli, Laugo und Flaumi nutzen die Modelle mit
  Seltenheits-Optik (`models/<name>_ungewoehnlich.glb` bzw. `_selten.glb`).
- Ab Stufe 3 wird die Figur gegen die Weiterentwicklung getauscht
  (`models/flammdor.glb` usw.). Das Modell wird erst dann geladen.
- Kristallo und Atomion stehen beim Labor, sobald sie im Team sind.
- Legenden (Atomaxis, Energeonis, Omniversum, Verdigris, Prismara, Kryolith) werden nur besucht,
  nicht gefangen; jede schenkt ein Ausrüstungsteil (`models/legende_atomaxis.glb` usw.).

### Truhen und Ausrüstung in Kolbenhausen

- Die 11 Truhen sind versteckt: Sie erscheinen erst, wenn man näher als etwa 4,5 m herankommt
  (entdeckte Truhen bleiben sichtbar, Speicher über `seen`). Das Forscherbuch nennt die Gegenden.
- Jede Truhe hat ein Rätselschloss: eine Chemie-Frage zur Gegend (`CHEST_QUIZ`, erste Antwort richtig,
  wird gemischt). Bei falscher Antwort bleibt sie zu, man kann es gleich nochmal versuchen.
- Eine Truhe enthält 2 Teile. Die übrigen 33 Teile (`GEAR_POOL`) gibt es als Belohnung: je 1 für jedes
  gefangene Stoffmon, jede Probe und jede neue Person, 3 für den Arena-Sieg und 5, wenn Kolbenhausen
  ganz erkundet ist. Dazu 6 Teile von den Legenden: zusammen 61.

### Finale „Gipfeltreffen“ in Kolbenhausen

- Sobald im Spielstand der Welten (`stoffmon3d-kern`) die Kettenstadt-Medaille steht, warten die neun
  Gegenspieler (Astras Figuren `inert.glb` bis `konsul.glb`) im Halbkreis vor Prof. Kolbes Labor.
- Prof. Kolbe startet das Gipfeltreffen. Die drei Akte (Reigen, drei Stationen, letzter Streit) laufen im
  2D-Spielkern, der dafür unsichtbar in einen Rahmen geladen wird (wie bei `welt.html`); Fragen und
  Wertung sind also genau die des 2D-Spiels.
- Nach dem Sieg ziehen die Gegenspieler ab und Omnion (`models/omnion.glb`) steht neben dem Labor.
  Omnion ist im Team der Welten (`stoffmon3d-kern`).

## Boden und Umgebung der Welten 3 bis 11 (Astras Lieferung aus PR 36)

`3d/umgebung.js` wird von `build_welt.py` in `welt.html` eingesetzt (Teil 1 lädt, Teil 2 baut ein).

- **Boden:** sechs Bodenbilder aus `3d/textures/` je Welt (Fach 0 Gras, 1 Weg, 2 Platz, 3 Erde, 4 Fels, 5 Sand bzw. Schnee),
  weich gemischt nach den Feldern der Karte. Eigene Bilder: Funkenstadt Weg, Glutheim Gras, Erzberg Schotter, Neonstadt Platz,
  Kristalltal Fels und Schnee, Voltaburg Platz, Wolkenfels Fels, Sauerbrunn Wasser, Kettenstadt Asphalt.
  Licht und Schatten bleiben eingebacken (`bake`, `bodenSplit`); das Wasser bewegt sein Bild langsam (`wasserBild`).
- **Modelle** aus `3d/models/umgebung/`: Bäume und Büsche (Laub in der Weltfarbe), Felsen (Kristalltal: Kristallfelsen,
  Wolkenfels: Wolkenfelsen), Grasbüschel im hohen Gras (in der Grasfarbe der Welt), Blumen, Wegweiser an den Schildern,
  Bänke, Laternen, Brunnen, Kisten und Fässer am Wegrand, Zäune um Gärten und Höfe, Ufersteine und Stege am Wasser,
  dazu je Welt Grillplatz, Holzstapel, Lore, Leuchtreklame, Strommast, Quelle, Ölfass und Rohrleitung.
- Fehlt eine Datei oder gibt es kein WebGL, bleiben dort der alte einfarbige Boden bzw. die alten Grundformen.
- Test: Mit `?dbg` zeigt `window.UMG_GEO`, welche Modelle in der Welt stehen.

## Alltagsgegenstände, Möbel und Trainer (Astras Lieferung aus PR 38)

- **Alltagsorte:** `umgebung.js` lädt je Welt nur die nötigen Modelle aus `3d/models/alltag/` (Dateiname = `id`, in Sauerbrunn `m`;
  Voltaburg-Silber = `silber_voltaburg`). Die alte Grundform wird wie bisher gezeichnet, damit Hindernisse erhalten bleiben,
  dann entfernt; das Modell nimmt ihren Raum ein (`altZeichne`, `altEinpassen`). Alltagsorte ohne eigene Zeichnung `d()`
  ersetzen die Grundformen der Ausstattung im Umkreis von 2,2 m (`altNachDeco`; engere Kreise in `ALT_R`, lange dünne Teile
  wie Zäune und Beckenränder bleiben). Steht dort nichts, steht das Modell in Originalgröße am Ort.
- **Möbel:** `MB.theke`, `MB.regal` und `MB.tisch` (karten.js) merken sich ihren Platz in `MOEBEL_PLAN`; Theken werden aus
  mehreren Theken-Modellen aneinandergereiht, an Tischen stehen zwei Stühle. Weitere Möbel je Welt stehen in `moebel:` der Karte
  (Kühlschrank, Küchenzeile, Sofa, Vitrinen, Werkbank, Spüle) und im Sauerbrunner Wohnhaus (Herd, Dusche, Toilette, Waschbecken, Putzschrank).
- **Trainer:** `build_welt.py` lädt die drei Trainer der aktuellen Welt (`models/tr_<Kürzel><Nummer>.glb`) wie die Bewohner.

## Wahrzeichen, Kulissen, Tiere, Wolken und Effekte (Astras Lieferung vom 20.12.2026)

`3d/leben.js` wird von `build_welt.py` wie `umgebung.js` in zwei Teilen in `welt.html` eingesetzt; `welt_gepraege.js` ruft es auf.

- **Wahrzeichen** (`models/wahrzeichen/<welt>_wahrzeichen.glb`): steht mitten auf dem Marktplatz, Vorderseite zum Startplatz,
  Animation `Idle` läuft. In Sauerbrunn färbt der Code das Teil `wasser` im Rotkohl-Farbwechsel. Fehlt die Datei, bleibt die alte Grundform (`lebWZ()`).
- **Kulisse** (`<welt>_kulisse.glb`): einmal im Norden und gedreht im Süden hinter dem Kartenrand, vergrößert (`lebKul()`).
- **Tiere** (`models/tiere/`, Animationen `Idle`/`Move`): überall Vögel, Schmetterlinge, Katze, Hasen und Eichhörnchen
  (Hasen und Eichhörnchen laufen vor dem Forscher weg), auf dem Wasser Enten, Fische springen ab und zu.
  Je Welt dazu: Funkenstadt Glühwürmchen, Glutheim Salamander, Erzberg Maulwurf, Neonstadt Tauben, Kristalltal Schneehasen,
  Voltaburg Zitteraale, Wolkenfels Adler, Sauerbrunn Frösche, Kettenstadt Kühe. Sehr kleine Tiere werden 2- bis 3-mal vergrößert.
- **Wolken** ziehen in 24–34 m Höhe (Wolkenfels mehr).
- **Effekte** (`textures/effekte/*.png`, nur mit WebGL): Das 2D-Spiel meldet über `B3D.onFx`
  Fangen (Ring und Sterne), Weiterentwicklung (Lichtwirbel), Abzeichen (Feuerwerk), Füttern (Blasen) und Truhe (Glitzer);
  ein gelöster Alltagsfund glitzert am Gegenstand. Am Wahrzeichen steigen dauerhaft Funken, Flammen, Kristalle, Blitze oder Dampf auf.
  Effekte laufen weiter, sobald ein Fenster geschlossen ist (die Welt steht still, solange ein Fenster offen ist).
- Test: `?dbg` gibt `window.LEB` (`lebFx('fang')` usw.).

## Welten 1 und 2: Boden, Bäume, Laternen, Tiere, Wolken und Effekte

Kolbenhausen und Salzhafen werden von Hand gepflegt (kein Bauplan). Deshalb steht der Code in `3d/welt12_leben.js`
(Teil 1 lädt, Teil 2 Boden und Bäume vor dem Einbacken, Teil 3 Tiere, Wolken, Effekte) und wird mit
`python3 3d/einbau_welt12.py` in beide Seiten eingesetzt, zwischen den Marken `/*L12*/ … /*/L12*/`.
Das Skript entfernt vorher alles zwischen diesen Marken und kann daher nach jeder Änderung neu laufen.
Nicht direkt in den markierten Stellen der HTML-Dateien ändern.

- **Boden:** dieselben Bodenbilder wie in den Welten 3–11 (Gras, Weg, Schnee bzw. Salzwiese, Erde, Fels, Sand);
  Lava, Krater und Unterwasser behalten ihre alten Farben. Das Wasser mit Spiegelung bleibt, wie es war.
- **Bäume und Laternen:** `tree2` (Laub- und Blütenbäume, nicht der Zitronenhain), `pine` und `lamp` setzen Astras Modelle.
- **Tiere:** wie in den Welten 3–11; in Kolbenhausen dazu Frösche am See, Schneehasen im Schnee, Salamander an der Lava,
  Maulwürfe in der Mine; in Salzhafen Tauben auf den Wegen, Enten und springende Fische im Hafenbecken.
- **Effekte:** Fangen, Stufe 3 (Weiterentwicklung), Füttern, Meister-Stern, Abzeichen; in Kolbenhausen glitzern Truhen und Stoffproben.
- **Wahrzeichen und Kulissen** (Astras Lieferung, PR 45, `models/wahrzeichen/`): Kolbenhausen: Erlenmeyerkolben auf dem Platz
  zwischen Startplatz und Arena, Hügel mit Windrad und Uhrturm im Osten hinter dem Kartenrand. Salzhafen: Trennbrunnen neben
  dem Trennlabor, Felsküste mit Gradierwerk im Norden, drei Segelschiffe auf dem Meer im Süden. Orte in `WZ12_ORT`.
  Durchsichtige Teile (Material mit `alphaMode: BLEND`, z. B. Glas) werden halb durchsichtig gezeichnet.
- Test: `?dbg` gibt `window.LEB12`.

## Mehr Leben (21.12.2026): Wind, Luft, Tiere an den Wegen, weniger Text

- **Wind** (`3d/wind.js`, eingesetzt von `build_welt.py` und `einbau_welt12.py` in alle drei Seiten): Beim Einbacken
  bekommt jedes Teil der Art `leaf` ein Schwinggewicht (je höher über dem Boden, desto mehr; große Hügel nicht).
  Das Malmaterial `painted` schiebt diese Ecken mit der Zeit sanft hin und her (`windTakt(t)` in `animateWorld`).
- **Luft:** Um den Forscher schweben Pollen; Glutheim Funken, Neonstadt rosa Glitzer, Kristalltal Schneeflocken, Sauerbrunn Blasen.
- **Tiere:** mehr Tiere (12 Schmetterlinge, 7 Vögel, 4 Hasen, 3 Eichhörnchen, 2 Katzen), bevorzugt höchstens 5 Felder von Weg oder Platz.
  Alle Läufer und Schmetterlinge haben einen weichen Schatten.
- **Namen** erscheinen erst in der Nähe: Leute 10 m, Schilder und Türen 7 m. Auftragsziele (◆) bleiben weit sichtbar.
- **Zeile unten** (Welten 3–11): nur noch der nächste Auftrag. Antippen zeigt alles (Fortschritt, Futterbeutel, Alltagsfunde).

## Leute gehen und sitzen (25.12.2026)

`3d/leute.js` gilt in allen Welten. `build_welt.py` und `einbau_welt12.py` setzen es ein; nach Änderungen beide laufen lassen.
Die Bewegungen `Walk` und `Sit` sind von Astra (PR 44, Skript `3d/models/build_bewegung.mjs`).

- Leute schlendern höchstens etwa 5,5 m um ihren Platz und setzen sich auf Bänke (bis zu fünf neue je Welt, Platz wird beim Start gesucht).
- Kommt der Forscher näher als 3,2 m oder ist die Person angetippt, bleibt sie stehen oder sitzen.
- Fest stehen Trainer, Busfahrer, Prof. Kolbe, Hanne und der Arenawächter (`LEUTE_FEST`).
- Die Figurenroutine kennt jetzt 0 Ruhe, 1 Grüßen, 2 Erklären, 3 Gehen, 4 Sitzen (`a.pose`, Blickrichtung `a.blick`).
- Test: `?dbg` gibt `window.LEUTE`.

## Grafik-Stufen in allen Welten (21.12.2026)

`3d/grafik.js` gilt in **allen Welten**:
- In `welt.html` (Welten 3–11) setzt es `build_welt.py` ein.
- In Kolbenhausen und Salzhafen setzt es `einbau_welt12.py` ein, zwischen den L12-Marken. Nach Änderungen an `grafik.js` deshalb beide Skripte laufen lassen.

Die drei Stufen:
- **Stufe 2** (Start): Pixeldichte bis 1,8, Kantenglättung (4× MSAA), Leuchten (Bloom), Farbstimmung je Welt (`GFX_LOOK`), dichtes Gras (etwa 20 000 Halme, ein Zeichenbefehl je 12 × 12 Felder, Wind, weicht dem Forscher aus).
- **Stufe 1:** Pixeldichte bis 1,6, keine Kantenglättung, Leuchten, Farbstimmung, halbes Gras.
- **Stufe 0:** wie vorher.

Wo das Gras wächst:
- Welten 3–11: auf freien Grasfeldern (`'.'`).
- Kolbenhausen und Salzhafen: dort, wo das Bodenbild Gras ist (`boden12W`), auf einem Netz mit 1,5 m Abstand.
- An Wegen und Häusern werden die Halme kürzer.

Läuft das Spiel nach 4 Sekunden im Schnitt unter 45 Bildern pro Sekunde, schaltet es von selbst eine Stufe herunter.
Zum Vergleichen gibt es `?gfx=0`, `gfx=1` und `gfx=2` (feste Stufe).

## Neuer Salzhafen mit WebGPU (`3d/webgpu/`, Dezember 2026)

Die Küstenwelt noch einmal ganz neu, mit der Grafiktechnik WebGPU: https://timsurgests-source.github.io/Stoffeigenschaften/3d/webgpu/
Sie steht **neben** dem bisherigen Salzhafen (`3d/salzhafen.html`) und ist im Spiel noch nicht verlinkt.

- **Inhalt wie bisher:** alle 7 Aufträge, Hannes große Prüfung mit Hafenfest, Trennlabor mit allen 8 Trennverfahren, 4 Küsten-Stoffmon
  zum Füttern und Fangen, Salztruhe, Schautafeln, Forscherbuch, Ergebnis als QR-Code, Bodos Linie 7.
- **Gleicher Spielstand:** Beide Salzhäfen lesen und schreiben `stoffmon3d-salzhafen`. Nur der neue schreibt zusätzlich
  `stoffmon3d-salzhafen-neu` (Truhe, Ort, Tageszeit). Trennregeln und Texte sind Wort für Wort gleich (`src/regeln.js`).
- **Neu:** Das Trennlabor ist ein echter Raum, jeder Versuch läuft als kleine Filmszene. Nach jedem Auftrag ändert sich etwas im Hafen
  (Ölteppich weg, Brunnen klar …). Vier Tageszeiten, eigene Geräusche für Hafen, Schritte und Labor.
- **Tiere:** Möwen auf den Pfählen und Tauben auf dem Kai fliegen auf, wenn man zu nah kommt; dazu Enten, springende Fische, Katzen, Hasen und Schmetterlinge.
- **Voraussetzung:** ein Browser mit WebGPU (Safari ab iOS/iPadOS 26, Chrome, Edge). Sonst zeigt die Seite einen Hinweis mit dem Weg zum bisherigen Salzhafen.
- **Größe:** etwa 49 MB, beim zweiten Besuch meist schon gespeichert. Die Grafikstufe stellt sich von selbst ein (Menü → Grafik).
- Bauen und Prüfen: `3d/webgpu/bau/LIESMICH.md`, Herkunft der Vorlagen: `3d/webgpu/LIZENZEN.md`.
- Weitere Städte in dieser Technik (fertig: Funkenstadt, Glutheim, Erzberg und Neonstadt, als Nächstes Kristalltal und Kolbenhausen, je ein eigener Chat und Ordner): `3d/webgpu/AUFTRAG_NEUE_STADT.md`.
