# Auftrag: eine Stadt als WebGPU-Welt bauen

Für einen neuen Claude-Chat. Ein Chat baut **eine** Stadt, vollständig spielbar, so gut wie der neue Salzhafen
(https://timsurgests-source.github.io/Stoffeigenschaften/3d/webgpu/). Zu diesem gemeinsamen Teil gehört je Stadt ein eigenes Blatt:

| Stadt | Welt | Blatt | Ordner (nur hier arbeiten) | baut auf |
|---|---|---|---|---|
| Funkenstadt | 3 | `3d/webgpu/AUFTRAG_FUNKENSTADT.md` | `3d/webgpu-funkenstadt/` | neuem Salzhafen |
| Glutheim | 4 | `3d/webgpu/AUFTRAG_GLUTHEIM.md` | `3d/webgpu-glutheim/` | neuem Salzhafen |
| Erzberg | 5 | `3d/webgpu/AUFTRAG_ERZBERG.md` | `3d/webgpu-erzberg/` | **fertigem Glutheim** |
| Neonstadt | 6 | `3d/webgpu/AUFTRAG_NEONSTADT.md` | `3d/webgpu-neonstadt/` | **fertigem Funkenstadt** |
| Kristalltal | 7 | `3d/webgpu/AUFTRAG_KRISTALLTAL.md` | `3d/webgpu-kristalltal/` | **fertigem Erzberg** |
| Kolbenhausen | 1 | `3d/webgpu/AUFTRAG_KOLBENHAUSEN.md` | `3d/webgpu-kolbenhausen/` | **fertigem Erzberg**, Regeln aus `3d/kolbenhausen.html` |

Fertig sind Salzhafen, Funkenstadt, Glutheim, Erzberg und Neonstadt (Stand 28.12.2026). Als Nächstes kommen **Kristalltal** und **Kolbenhausen**.

**Gibt es den Ordner der Stadt schon** (auf dem Hauptzweig oder auf einem Zweig, den der Nutzer nennt)? Dann hat ein früherer Chat begonnen:
`STAND.md` darin lesen und dort weitermachen, nichts neu anfangen.

## 1. Regeln

- **Es wird nichts ersetzt.** Die bisherige Stadt (`3d/welt.html?w=3`, `w=4` und so weiter, bei Welt 1 `3d/kolbenhausen.html`) bleibt und läuft daneben weiter. Die neue wird im Spiel
  nicht verlinkt, solange der Nutzer das nicht möchte.
- **Nur im eigenen Ordner arbeiten.** Andere Chats bauen zur selben Zeit andere Städte. Nicht ändern: `index.html`, `src/`, `3d/webgpu/`,
  `3d/welt.html`, `3d/kolbenhausen.html`, `3d/salzhafen.html`, `3d/outfit.js`, `3d/build_welt.py`, `3d/README.md`, die Ordner der anderen Städte. Fehler im Gerüst in der eigenen Kopie beheben und in `STAND.md` notieren.
- **Zweig:** der Zweig, den die Sitzung vorgibt, sonst `claude/webgpu-<stadt>`. Er beginnt beim Hauptzweig `claude/tender-allen-kuhb1y` (ein `main` gibt es nicht).
  Nach jedem Schritt sichern und hochladen (commit, push), denn der Rechner des Chats ist nur geliehen. Dem Nutzer den Namen des Zweigs nennen,
  damit ein neuer Chat weitermachen kann, falls dieser voll wird.
- **Pull Request** (die Änderungen ins Projekt übernehmen) erst anlegen und zusammenführen, wenn der Nutzer dazu ausdrücklich Ja sagt.
- **Kosten:** Stimmen, Klänge und Bilder über ElevenLabs verbrauchen Guthaben. Nur benutzen, wenn der Nutzer es ausdrücklich möchte.
- **Fremde Dateien** nur frei verwendbar (CC0) und mit Eintrag in `LIZENZEN.md` des eigenen Ordners. Oberflächen, Modelle, Himmel: Poly Haven (`bau/hole.py`).
  Klänge: CC0-Aufnahmen von archive.org (`bau/klang.py`). In Anfragen an fremde Dienste nie Namen, Projekt oder Adressen nennen (neutrale Kennung `asset-fetch/1.0`).
- **Mit dem Nutzer reden:** Deutsch, einfache Sprache, Fachwörter kurz erklären, Links ganz ausschreiben. Zwischendurch kurz sagen, was gerade passiert, und Bilder zeigen.
  Gestaltung selbst entscheiden, nur bei echten Weichenstellungen fragen. Ehrlich sagen, was nicht geprüft werden konnte.

## 2. Start

```
git fetch origin claude/tender-allen-kuhb1y          # und den eigenen Zweig davon anlegen
python3 3d/webgpu/bau/neue_stadt.py funkenstadt Funkenstadt 3     # bzw.  glutheim Glutheim 4  ·  erzberg Erzberg 5 glutheim  ·  neonstadt Neonstadt 6 funkenstadt
                                                                  # ·  kristalltal Kristalltal 7 erzberg  ·  kolbenhausen Kolbenhausen 1 erzberg
3d/webgpu-funkenstadt/bau/einrichten.sh <Arbeitsordner>           # außerhalb des Projekts, z. B. im Scratchpad (etwa 2 GB)
cd <Arbeitsordner> && PY=./bl/bin/python bau/neu.sh "$PWD" seite  # bündelt src/ zu probe.js
```

- **Alle Städte ab Erzberg bauen auf einer fertigen Stadt auf** (vierter Wert im Befehl). Dann ist alles schon da, was dort gebaut wurde: Verbindung zum 2D-Spiel, Fenster, Kapitelwechsel, Alltagsfunde, Labor, eigene Bilder.
  Die Kopie läuft sofort, noch mit dem Inhalt der alten Stadt; die Liste am Ende zeigt, wo deren Weltnummer steht. Reihenfolge: zuerst die Weltnummer umstellen, zusammen mit der Liste `LEUTE` in `src/orte.js` (dann läuft der richtige Kern), danach Lageplan, Gelände, Stadt und so weiter.
  Was zur alten Stadt gehört und nicht mehr gebraucht wird, am Ende löschen (Bilder, Bauteile, Texte).
  `STAND.md` und `README.md` der Vorlage werden nicht mitkopiert. **`STAND.md` im Ordner der Vorlage vorher ganz lesen:** Dort steht, wie alles zusammenhängt und wie man die Prüfungen aufruft.
- **Fehlt der Ordner der Vorlage im Hauptzweig oder ist sie laut ihrem `STAND.md` noch nicht fertig,** den Nutzer kurz fragen, ob er warten oder trotzdem anfangen möchte. Zum Anfangen den Zwischenstand vom Zweig der Vorlage holen
  (`git fetch origin <zweig>`, `git checkout origin/<zweig> -- 3d/webgpu-<vorlage>`), `neue_stadt.py` laufen lassen und die Vorlage mit `git rm -rfq 3d/webgpu-<vorlage>` wieder herausnehmen, damit sie nicht mitgesichert wird.
- Ohne vierten Wert legt `neue_stadt.py` eine **lauffähige Kopie des neuen Salzhafens** im eigenen Ordner an. Danach wird Stück für Stück umgebaut; so gibt es immer etwas, das läuft.
  Bilder und Netze kommen aus `../webgpu/assets/`, bis die Stadt eigene hat. `bau/uebernehmen.sh` legt nur ab, was anders ist als dort.
- **Internet prüfen:** `python3 -I 3d/webgpu/bau/hole.py suche copper metal` muss Namen zeigen. Ist die Adresse gesperrt, dem Nutzer mit dem Werkzeug für die Cloud-Umgebung vorschlagen,
  `api.polyhaven.com`, `dl.polyhaven.org`, `cdn.polyhaven.com` und für Klänge `archive.org` freizugeben (er muss nur zustimmen). Klänge von archive.org kommen über wechselnde Server `ia….us.archive.org`.
- `einrichten.sh` holt Python mit Blender (`bpy`), three.js r188 und die übrigen Werkzeuge und füllt den Arbeitsordner mit den fertigen Dateien,
  damit jeder Bauschritt für sich allein läuft. Es dauert etwa eine Minute und lässt sich gefahrlos wiederholen.
- Vorlagen des Salzhafens nur laden, wenn ein Schritt sie braucht: `python3 -I bau/hole.py schichten scans` (340 MB), danach `node scans.mjs`. Eigene suchen: `hole.py suche copper metal`.
- Zuerst lesen: `3d/webgpu/bau/LIESMICH.md` (Bauschritte, Prüfungen, Zusätze in der Adresse), dann das Blatt der Stadt, dann `src/start.js` und `bau/plan.py`.

## 3. Wer macht was: neues Bild, alter Kern

Aufträge, Gespräche, Quizfragen, Labor, Fangen, Team, Abgabe und Spielstand liefert weiter das **unveränderte 2D-Spiel**, genau wie in `3d/welt.html`.
Es läuft unsichtbar in einem Rahmen („Kern“) und zeigt seine Fenster über dem neuen Bild. So bleiben alle Inhalte fachlich gleich, und der Spielstand ist derselbe
wie in der bisherigen Stadt (`stoffmon3d-kern`). `src/kern.js` ist dafür schon da (Test mit dem Gerüst: Gespräch, Auftragszeile und Laborfenster erscheinen richtig).
**Ausnahme Kolbenhausen:** Welt 1 gibt es nicht im Kern. Statt dieses Abschnitts gilt dort Teil D des Blatts.

```js
import {loadCore} from './kern.js';
const {B,core}=await loadCore(3,zusatz,css);        // 3 = Funkenstadt, 4 = Glutheim, 5 = Erzberg, 6 = Neonstadt, 7 = Kristalltal. Gleichzeitig mit dem Laden der Welt starten
const {N,B:H,SG,chests,hots}=B.map();               // Leute, Häuser, Schilder, Truhen, Foto-Orte mit ihren Feldern im 2D-Spiel
B.interact(n.x,n.y);                                // Person ansprechen, Schild lesen, Foto-Ort ansehen; Tür: B.interact(h.door.x,h.door.y)
B.chest(c.i); B.chestOpen(c.i);                     // Truhe öffnen / schon offen?
core.style.pointerEvents=B.busy()?'auto':'none';    // jedes Bild: solange B.busy() wahr ist, gehört der Bildschirm dem Kern, die 3D-Steuerung ruht
```

- **Wo es weitergeht:** `B.marks()` nennt die Felder der Leute und Türen, bei denen der nächste Schritt wartet (goldenes Zeichen), `B.next()` den Auftragstext für die Anzeige oben.
  Dazu `B.hud()`, `B.beutel()`, `B.menu()`, `B.lab()`, `B.labLabel()`, `B.mons()`, `B.inTeam(art)`. Alles steht in `3d/build_welt.py` unter `BRIDGE`, die Benutzung im Abschnitt „Spielablauf“.
- **Hohes Gras:** Läuft der Forscher durch hohes Gras, alle 1,5 m `B.step(x,y)` mit einem Feld derselben Grasart (`B.map().enc`, `B.encSp()`) aufrufen, dann entstehen Begegnungen.
  Außerhalb steht er auf einem ruhigen Platzfeld. Vorbild: `calm`, `neutral`, `to2D` in `3d/karten.js`.
- **Alltagsgegenstände** sind nicht im Kern. Texte und Fragen holt `node 3d/webgpu/bau/inventar.mjs 3 daten.json`, die Regeln (10 oder 5 Punkte, Futterbeutel-Urne, Bonus,
  Speicher `stoffmon3d-alltag`) stehen im Abschnitt „Alltagsorte“ von `build_welt.py` und werden genau so übernommen. Dann funktionieren auch die Alltagsproben im Labor.
- **Bus:** `B.onTravel=w=>…` führt zu den bisherigen Fassungen der anderen Welten (`../kolbenhausen.html`, `../salzhafen.html`, `../welt.html?w=…`), vorher `syncBack()` wie in `build_welt.py`.
- **Name:** Der Kern fragt mit `prompt()`, wenn er keinen kennt. Schöner: selbst fragen und `window.prompt=()=>name` setzen.
- **Platz des Forschers** unter eigenem Namen merken (z. B. `stoffmon3d-ort-webgpu-3`), die bisherige Welt hat andere Koordinaten.
- **Ton:** Der Kern spielt Stimmen und Klänge selbst. Der Ton-Knopf muss beides schalten, und Musik oder Geräusche der 3D-Seite werden leiser, solange jemand spricht.
- **Aussehen der Kern-Fenster** mit dem dritten Wert `css` an die neue Oberfläche angleichen (dunkles Glas, runde Knöpfe, gleiche Schrift), Texte und Ablauf nicht ändern.
- `zusatz` ist eigener Code, der im Namensraum des 2D-Spiels läuft (dort sind `S`, `UI`, `ACT`, `EXPS3` … sichtbar). Damit braucht es keine Änderung am 2D-Spiel.
- Aus dem Salzhafen entfallen dadurch `regeln.js`, `texte.js`, `stand.js`, `fang.js`, `buch.js` und der größte Teil von `ablauf.js`.

## 4. Labor: echte Versuche in 3D

Das Labor ist das Herzstück. Wie im Salzhafen betritt man einen Laborraum und sieht den Versuch auf dem Tisch wirklich ablaufen.
Schritte und Wertung (Sicherheit, Vermutung, Versuch, Beobachtung, Protokoll oder Deutung) bleiben im Kern.

- **Ablauf der Versuche** steht im 2D-Spiel (`src/stoffmon.html`), der Fortschritt läuft immer von 0 bis 1. Funkenstadt: In `EXPS3` als Zeitverlauf mit Aufbau `v`, Dauer `dur`, Bildtexten `cap`
  und je nach Versuch Farbe `col`, Form `form`, Brenner `burner`, Rauch `smoke`, Blasen `bubbles`, Temperatur `thermo`; der 3D-Aufbau kann diese Werte direkt lesen.
  Glutheim, Erzberg, Neonstadt, Kristalltal: `EXPS4` bis `EXPS7` nennen vor allem Aufbau `sc`, Dauer und Ergebnis, der Verlauf steckt in den Zeichenfunktionen `burnScene(e,p)`, `metScene(e,p)`, `elScene(e,p)`, `saltScene(e,p)`. Dort ablesen, was wann passiert, und in 3D nachbauen.
- Stand des Versuchs: `UI.l3` bis `UI.l7` mit `x` (Versuch), `phase` (`list, safety, pred, ready, run, obs, proto|deut, done`) und `p` (0 bis 1). Mit
  `zusatz="window.B3D.ui=()=>UI;window.B3D.exps=()=>EXPS3;"` ist beides von außen lesbar (ausprobiert).
- Das gezeichnete Bild des Kerns (`#l3-svg` bis `#l7-svg`) per `css` ausblenden und das Fenster schmal an die Seite rücken, damit der Tisch zu sehen ist.
- Raum, Glas, Flüssigkeit, Pulver, Flamme, Dampf und Blasen gibt es schon: `src/laborraum.js`, `src/stoffe.js`, `src/geraete.js`, `bau/labor.py`. Der Raum bekommt das Gesicht der Stadt.
- Die Alltagsproben (`B.screen()` ist dann `aprobe3d`) und das Laborheft (`heft3d`) laufen als Fenster des Kerns vor dem Laborraum.
- Chemie muss stimmen: Farben, Flammenfarbe, Rauch, Niederschläge und Anzeigen wie im echten Versuch und wie im Text des Kerns.

## 5. Arbeitsplan

`STAND.md` schon beim ersten Sichern anlegen. Nach jedem Schritt: ansehen, sichern, hochladen, `STAND.md` ergänzen, dem Nutzer ein bis drei Bilder zeigen und **ohne auf Antwort zu warten weitermachen**.

1. **Lageplan** (`bau/plan.py`, `bau/gelaende.py`): Karte 256 × 256 m mit allen Orten des Blatts, kurze Wege (vom Marktplatz höchstens 90 Sekunden zu Fuß), Blickachsen aufs Wahrzeichen.
2. **Stadt**: Häuser, Wahrzeichen, Straßen, Kulisse am Horizont, Bäume, Wiesen, Laternen, Kleinkram; Tag, Abend und Nacht prüfen.
3. **Spielen**: Kern anschließen, Leute, Türen, Schilder, Truhen, Foto-Orte, Alltagsgegenstände, Trainer, Bus, Auftragsanzeige, Laufkarte.
4. **Geschichte sichtbar machen**: Die Stadt verändert sich mit den Kapiteln (siehe Blatt), Finale mit großem Schlussbild.
5. **Labor**: Raum und alle Versuche in 3D.
6. **Stoffmon**: wilde Arten in zwei Gebieten mit hohem Gras, seltene vor der Labortür, Entwicklungsform ab Teamstufe 3 (`3d/README.md`, „Entwicklung“).
7. **Leben und Ton**: Tiere, Rauch, Funken, Bewegungen, eigene Geräusche der Stadt.
8. **Prüfen, aufräumen, zeigen** (Abschnitt 8), dann fragen, ob ein Pull Request angelegt und zusammengeführt werden soll.

`STAND.md` hält fest: was fertig ist, was als Nächstes kommt, wichtige Entscheidungen, bekannte Mängel, wie man die Prüfungen startet. Ein neuer Chat muss damit allein weiterarbeiten können.

## 6. Gestaltung

- Ziel ist ein Bild wie aus einem großen Spiel: gescannte Oberflächen, weiches Licht, nasse Stellen, Rauch, viele kleine Dinge, nichts Kahles. Jede Stadt hat eine **eigene Stimmung**, nicht „Salzhafen in anderer Farbe“.
- Maßstab in Metern: Tür 2,1 m, Geschoss etwa 3 m. Der Forscher und die Leute sind Astras Figuren im Spielzeugstil, die Umgebung ist realistisch; so hat es dem Nutzer im Salzhafen gefallen.
- Astras Häuser, Wahrzeichen und Kulissen (`3d/models/<stadt>_*.glb`, `3d/models/wahrzeichen/`, `3d/models/alltag/`) sind **Vorlage für Form und Farbe**. Gebaut wird mit `bau/haeuser.py`,
  `anlagen.py` und `ausbau.py` und den gescannten Oberflächen, sonst passt es nicht zusammen. Kleine Gegenstände dürfen direkt übernommen werden, wenn sie gut aussehen.
- 24 Oberflächen liegen in einem Texturstapel (`bau/schichten.json`). Die Stadt braucht eigene: Stapel ersetzen (`schichten.py`, dann `node ktx.mjs bau/auftrag_bilder.json 0/3`, `1/3`, `2/3` gleichzeitig). `dornen.py` braucht nur das Gradierwerk im Salzhafen.
- Ohne Meer: `wasser.js` und `wellen.js` aus `start.js` nehmen. Das macht viel Rechenzeit frei für Dampf, Funken, Glut oder mehr Pflanzen.

## 7. Module im Gerüst (`src/`)

| bleibt fast gleich | anpassen | neu schreiben |
|---|---|---|
| `welt, netze, schichten, figuren, karte, weg, bild, guete, himmel, licht, oberflaeche` | `start` (Ablauf, Texte), `gelaende, gras, baeume, pfuetzen, scan, effekte, tiere, ton` (Orte, Listen), `stadt` (Bauteile, Schaltzustände) | `spiel` (Dinge zum Antippen, Kamerafahrt), `ablauf` (Kern), `labor, laborraum, geraete`; aus `stoffe` wiederverwenden |

Orte kommen nicht als Zahlen in den Code, sondern aus `bau/plan.py` und `bau/stadt.py` nach `assets/stadt.json` (Liste `INFO`). Leute und Stoffmon: Liste `L` und Aufrufe in `bau/neu.sh` (`figuren`).

**Grenzen für ein iPad (A16) und gute Handys:** höchstens 1 bis 1,5 Millionen Dreiecke je Bild, etwa 250 Zeichenaufrufe, 350 MB Grafikspeicher, 40 bis 50 MB Download je Stadt.
Vier Grafikstufen wie im Salzhafen (`guete.js`), Stufe 0 muss auf dem Handy im Hochformat (390 × 720) gut bedienbar sein.

## 8. Prüfen: Wann ist die Stadt fertig?

- [ ] Alle Aufträge des Blatts lassen sich vom ersten Gespräch bis zum Abzeichen spielen (automatisch einmal ganz durch, mit denselben Schritten wie in der bisherigen Stadt; Vorbild `3d/webgpu/bau/pruefung/durch.js`).
- [ ] Jede Person, Tür, jedes Schild, jede Truhe, jeder Foto-Ort und Alltagsgegenstand: Weg vorhanden (`bau/pruefung/weg_test.mjs`), richtiges Fenster öffnet sich.
- [ ] Alle Laborversuche laufen in 3D, jede Phase einmal angesehen, Farben und Texte passen zusammen.
- [ ] Stoffmon erscheinen, lassen sich fangen und füttern; Spielstand bleibt nach Neuladen und beim Wechsel zur bisherigen Stadt erhalten.
- [ ] Bilder bei Tag, Abend und Nacht, in Stufe 0 und 2, im Hoch- und Querformat, von allen wichtigen Orten; nichts schwebt, flimmert, steckt im Boden oder ist schwarz.
- [ ] Echter Start ohne Testzusatz ohne Fehlermeldung (`node bau/pruefung/echt.js 390 720 '?stufe=0' 45000`).
- [ ] Dreiecke, Zeichenaufrufe, Speicher und Download innerhalb der Grenzen.
- [ ] `README.md`, `LIZENZEN.md` und `STAND.md` im eigenen Ordner sind auf dem neuesten Stand.
- [ ] Dem Nutzer gesagt, was hier nicht geprüft werden kann: echtes iPad mit Safari, echte Geschwindigkeit, wie der Ton klingt.

Nach dem Zusammenführen veröffentlicht GitHub die Seite von selbst (einige Minuten): `https://timsurgests-source.github.io/Stoffeigenschaften/3d/webgpu-<stadt>/`.
Erst wenn die Dateien dort abrufbar sind, dem Nutzer den Link schicken.

## 9. Erfahrungen aus dem Salzhafen (spart viel Zeit)

**Testen ohne Grafikkarte**
- Der Testbrowser rechnet richtig, aber langsam (große Bilder 5 bis 20 Sekunden). Klein ansehen (`S=.5`, 900 × 620), groß nur zum Zeigen. Höchstens zwei zeichnende Browser gleichzeitig.
- `bau/pruefung/stueck.js` lädt einen Spielstand und führt Schritte aus; `vor(s)` lässt Zeit ohne Zeichnen vergehen. Nach Kamerasprüngen 8 bis 12 Bilder rechnen lassen, sonst ist es unscharf.
- Die Meldung `Vertex attribute "normal" not found on geometry` ist harmlos.
- Über Geschwindigkeit sagt der Testbrowser nichts. Nur Dreiecke, Zeichenaufrufe und Speicher zählen.

**three.js r188 und TSL**
- `.toVar()` und `.assign()` nur innerhalb von `Fn`. Ein Minus vor einem Knoten ergibt NaN, `.negate()` benutzen.
- Durchgänge der Bildkette rechnen nur einmal je Bildnummer. Wer außer der Reihe zeichnet, ruft vorher `W.R.updateFrame()` auf.
- Nach Schnitten der Kamera oder Sprüngen der Zeit `B.neustart()`, sonst mischt die zeitliche Glättung alte Bilder hinein.
- Lampen im laufenden Spiel hinzufügen oder entfernen übersetzt alle Materialien neu (Ruckler). Deshalb ist Laternenlicht fest eingerechnet (`LAMPEN` in `bau/stadt.py`), Figuren nehmen die nächsten Laternen aus `stadt.json`.
  Licht, das sich im Spiel ändert, als eigenes Bauteil mit eigenem Regler (`uniform`) bauen.
- Materialien einmal anlegen und teilen. Punkte sind gerundet gespeichert: dünne Teile brauchen mindestens 1 bis 2 cm Abstand, sonst flimmern sie.
- Module dürfen sich gegenseitig einbinden, solange beim Laden nichts vom anderen benutzt wird.

**Bauen**
- Bauschritte dauern Sekunden bis Minuten: im Hintergrund starten, Unabhängiges gleichzeitig. Ein kompletter Neubau von Gelände und Stadt braucht hier etwa eine Minute.
- Die Stadt wird bei jedem Lauf minimal anders (zufällige Lichtstrahlen). Neue Netze nur sichern, wenn sich wirklich etwas geändert hat.
- Reihenfolge: `gelaende` → `stadt` → Bäume (`baeume.py`, `node packen.mjs welt_roh/baum fertig/baum.netz`) → `stadt` noch einmal, damit Baumschatten und Laufkarte stimmen.
- Labor: `hole.py labor`, `LISTE=bau/labor_scans.json node scans.mjs`, `labor_tex.py`, dann `neu.sh … labor`. Himmel: `hole.py 8k <name>`, Name in `himmel.py` eintragen, `himmel.py <zeit>`.
- Figuren: Der Wert `info.y` (aus `_FINISH`) bestimmt das Material: 0 Stoff, 1 Haut, 2 glänzend, 3 Leder, 4 Metall, 5 Glas, 6 leuchtend, 7 Auge. Knoten mit Namen `Eye…` blinzeln von selbst.
  Meldet `figuren.js` „zu viele Knochen“, `PLATZ` erhöhen.
- Schatten werfen vereinfachte Netze (`schattennetz.mjs`); in den unteren Grafikstufen werden sie nur jedes zweite Bild neu gerechnet (`W.schattenTakt`).

**iPad und Safari**
- In Safari 26.0 bis 26.3 flackert WebGPU manchmal, ab 26.4 ist das behoben (https://bugs.webkit.org/show_bug.cgi?id=301627). Im Stromsparmodus sind es nur 30 Bilder je Sekunde.
- Fehler zeigt die Seite klein an, damit man sie abfotografieren kann (`start.js`). Das so lassen.

**Ton**
- Eine einzige MP3 mit Tabelle (`assets/klang/`). Lautstärke messen, nicht raten: Einzelgeräusche etwa −34 LUFS.
- Nicht laden von: bigsoundbank.com, kenney.nl, opengameart.org, freesound.org, Wikimedia.

**Aus Funkenstadt und Glutheim** (die Dateien liegen in deren Ordnern)
- Neuere Testbrowser (Chromium 159) zeigen WebGPU auf Bildschirmfotos schwarz. Beide Städte holen das Bild deshalb direkt aus der Zeichenfläche: Glutheim `bau/pruefung/stueck.js` (`abzug`), Funkenstadt `bau/pruefung/foto.js`.
- Schnell nachsehen: Glutheim `node bau/pruefung/blick.js 900 560 'name:x,y,z,zielx,ziely,zielz' …` zeigt mehrere Blicke in einem Ladevorgang.
- Bäume von Poly Haven sind viel zu schwer (`tree_small_02` 2 Millionen Dreiecke, `fir_tree_01` 7 Millionen). Eigene Bäume mit `bau/zweige.py` und `baeume.py` bauen.
- Licht, das im Spiel angeht: Funkenstadt gibt jeder Lampe in `bau/stadt.py` eine Gruppe, `packen.py` rechnet je Gruppe getrennt ein, `src/licht.js` und `geschichte.js` regeln sie. Das kostet beim Spielen fast nichts.
- Treppen, Brücken, Podeste und Gänge: Glutheim schreibt feste Höhen in die Laufkarte, statt sie aus dem Gelände zu nehmen.
- Wegweiser im Kern nennen Richtungen der alten 2D-Karte. Eigene Texte benutzen (Glutheim `src/orte.js`).

**Aus Erzberg und Neonstadt** (in einer Kopie von Erzberg ist das alles schon eingebaut; die Prüfungen liegen in `bau/pruefung/`, die Aufrufe stehen in `3d/webgpu-erzberg/STAND.md`)
- **Kartenrand:** Das grobe ferne Land endet genau an der Grenze der Karte (`ausserhalb` in `bau/gelaende.py`), davor liegt ein 8 m breiter, feiner Randstreifen aus demselben Material wie der Boden (`rand` in `src/gelaende.js`).
  Sonst ragt Fernland durch den Boden. Nach jeder Änderung am Gelände `fernrand.py`.
- **Flimmern:** Nie zwei Flächen genau aufeinanderlegen, mindestens 1 cm Abstand (`packen.mjs` rundet auf 3 mm). Nach jeder Änderung an der Stadt `herkunft.py` und `deckung.py`, im Bild sucht `flimmer.js`.
- **Etwas dazugestellt oder verschoben:** `stehen.py` findet, was ineinandersteckt, schwebt oder im Weg steht. `wandpunkte.py 30` nennt 30 Stellen dicht vor Wänden; dort einmal genau hinsehen lohnt sich.
- **Grafikspeicher:** Nur der Himmel der laufenden Tageszeit bleibt geladen. Stadt und Labor geben ihre großen Bilder füreinander frei (`stadtRuht`, `stadtWacht` in `src/labor.js`, `raumRuht` in `src/laborraum.js`).
  Kommen große Bilder dazu, dort mit eintragen. Messen mit `speicherbild.js` und `zaehlen.js`.
- **Weniger Dreiecke:** grobe Listen für die Ferne (`packen.mjs … .06,.15`, `weitDazu` in `src/netze.js`), eine dritte, ferne Fassung der Bäume, ein einziges Netz für den fernen Schatten (`schattenFertig` in `src/scan.js`).
  Damit hat Erzberg auf Stufe 2 höchstens 1,3 Millionen Dreiecke und 160 bis 260 Zeichenaufrufe.
- **Der Wald der Vorlage kommt mit** (`assets/baum.json`): Beim ersten Bauen der neuen Stadt `NEU=1` vor den Befehl für die Bäume setzen, sonst stehen dort die Bäume von Erzberg. Danach ohne, damit der geprüfte Wald stehen bleibt.
- `SCHNELL=1` vor `stadt.py` baut ohne eingerechnetes Licht, nur zum Ausprobieren. **So nie sichern.**
- **Zwei Böden übereinander** (Stollen, Hallen im Berg): `h.npy` ist der begehbare, `h_bild.npy` der gezeichnete Boden, `loch.npy` sind die Öffnungen.
- **Geschichte:** Was sich mit einem Kapitel ändert, heißt in `bau/stadt.py` `vor_k…` und `nach_k…`. Der Kern sagt das neue Kapitel erst an, wenn die 3D-Szene gelaufen ist (`B.halt` in `src/ablauf.js`).
- **Stoffmon** stehen auf ihren Füßen (`heb` in `src/figuren.js`). Alle Figuren zusammen dürfen höchstens 2048 Knochen haben, `rundum.js` nennt den Stand. Steht der Kamera bei einer Begegnung etwas im Weg, in `IMWEG` (`src/orte.js`) eintragen.
- **Helle, schnelle Teilchen** (Funken, Flammen) mit `funkeln`, weichen Lichtschein mit `schein` aus `src/welt.js` kennzeichnen, sonst ziehen sie beim Gehen Streifen.
- **Versuch im Freien:** Feld `hof` in `src/versuche.js`, das Labor wechselt dann von selbst nach draußen und zurück.
- **Bedienung:** Nach jeder Änderung an Fenstern `tippen.js 390 720` und `tippen.js 1180 820`. In Tabellen darf auf schmalen Handys kein Wort umbrechen.
- **Figuren:** Astras Figuren in `3d/models/` haben seit Pull Request 57 zusätzlich die Bewegungen `Walk` und `Sit`. Noch keine neue Stadt benutzt sie; damit könnten Leute herumgehen oder sitzen.
- **Zum Schluss** alle Prüfungen: `durch.js`, `rundum.js`, `tippen.js`, `echt.js`, `speicher.js`, `weg_test.mjs`, `ton.js`, `begegnung.js`, `labor.js`.

## 10. Starttexte für den Nutzer

Neuen Chat mit diesem Repository öffnen und einen der Texte einfügen, je Chat eine Stadt. Ist ein Chat voll: neuen Chat öffnen, denselben Text einfügen und dazuschreiben, auf welchem Zweig der bisherige Stand liegt.

**Kristalltal** und **Kolbenhausen** können sofort starten, auch gleichzeitig: Ihre Vorlage Erzberg ist fertig und im Hauptzweig.

**Kristalltal**

```
Bitte baue Kristalltal (Welt 7) als neue WebGPU-Welt, so vollständig und so schön wie den neuen Salzhafen.

Lies zuerst ganz: 3d/webgpu/AUFTRAG_NEUE_STADT.md und 3d/webgpu/AUFTRAG_KRISTALLTAL.md
Fehlen diese Dateien, hol sie vom Zweig claude/webgpu-staedte-1-7.

Baue auf dem fertigen Erzberg auf (3d/webgpu-erzberg), wie im Auftrag beschrieben.
Arbeite nur im Ordner 3d/webgpu-kristalltal. In einem anderen Chat entsteht vielleicht gleichzeitig Kolbenhausen.
Gibt es den Ordner schon, lies dort STAND.md und mach an der Stelle weiter.
Das bisherige Kristalltal bleibt und läuft weiter, es wird nichts ersetzt.
Entscheide Gestaltung und Reihenfolge selbst, sichere nach jedem Schritt und zeig mir zwischendurch Bilder.
Frag mich, bevor du einen Pull Request anlegst oder zusammenführst.
Antworte auf Deutsch in einfacher Sprache.
```

**Kolbenhausen**

```
Bitte baue Kolbenhausen (Welt 1) als neue WebGPU-Welt, so vollständig und so schön wie den neuen Salzhafen.

Lies zuerst ganz: 3d/webgpu/AUFTRAG_NEUE_STADT.md und 3d/webgpu/AUFTRAG_KOLBENHAUSEN.md
Fehlen diese Dateien, hol sie vom Zweig claude/webgpu-staedte-1-7.

Baue auf dem fertigen Erzberg auf (3d/webgpu-erzberg), wie im Auftrag beschrieben.
Arbeite nur im Ordner 3d/webgpu-kolbenhausen. In einem anderen Chat entsteht vielleicht gleichzeitig Kristalltal.
Gibt es den Ordner schon, lies dort STAND.md und mach an der Stelle weiter.
Das bisherige Kolbenhausen bleibt und läuft weiter, es wird nichts ersetzt.
Entscheide Gestaltung und Reihenfolge selbst, sichere nach jedem Schritt und zeig mir zwischendurch Bilder.
Frag mich, bevor du einen Pull Request anlegst oder zusammenführst.
Antworte auf Deutsch in einfacher Sprache.
```

**Schon gebaut** (die Texte bleiben als Muster stehen):

**Funkenstadt**

```
Bitte baue Funkenstadt (Welt 3) als neue WebGPU-Welt, so vollständig und so schön wie den neuen Salzhafen.

Lies zuerst ganz: 3d/webgpu/AUFTRAG_NEUE_STADT.md und 3d/webgpu/AUFTRAG_FUNKENSTADT.md
Fehlen diese Dateien, hol sie vom Zweig claude/webgpu-staedte-auftrag.

Arbeite nur im Ordner 3d/webgpu-funkenstadt. In einem zweiten Chat entsteht gleichzeitig Glutheim.
Gibt es den Ordner schon, lies dort STAND.md und mach an der Stelle weiter.
Das bisherige Funkenstadt bleibt und läuft weiter, es wird nichts ersetzt.
Entscheide Gestaltung und Reihenfolge selbst, sichere nach jedem Schritt und zeig mir zwischendurch Bilder.
Frag mich, bevor du einen Pull Request anlegst oder zusammenführst.
Antworte auf Deutsch in einfacher Sprache.
```

**Glutheim**

```
Bitte baue Glutheim (Welt 4) als neue WebGPU-Welt, so vollständig und so schön wie den neuen Salzhafen.

Lies zuerst ganz: 3d/webgpu/AUFTRAG_NEUE_STADT.md und 3d/webgpu/AUFTRAG_GLUTHEIM.md
Fehlen diese Dateien, hol sie vom Zweig claude/webgpu-staedte-auftrag.

Arbeite nur im Ordner 3d/webgpu-glutheim. In einem zweiten Chat entsteht gleichzeitig Funkenstadt.
Gibt es den Ordner schon, lies dort STAND.md und mach an der Stelle weiter.
Das bisherige Glutheim bleibt und läuft weiter, es wird nichts ersetzt.
Entscheide Gestaltung und Reihenfolge selbst, sichere nach jedem Schritt und zeig mir zwischendurch Bilder.
Frag mich, bevor du einen Pull Request anlegst oder zusammenführst.
Antworte auf Deutsch in einfacher Sprache.
```

**Erzberg**

```
Bitte baue Erzberg (Welt 5) als neue WebGPU-Welt, so vollständig und so schön wie den neuen Salzhafen.

Lies zuerst ganz: 3d/webgpu/AUFTRAG_NEUE_STADT.md und 3d/webgpu/AUFTRAG_ERZBERG.md
Fehlen diese Dateien, hol sie vom Zweig claude/webgpu-staedte-5-6.

Baue auf dem fertigen Glutheim auf (3d/webgpu-glutheim), wie im Auftrag beschrieben.
Arbeite nur im Ordner 3d/webgpu-erzberg. In einem anderen Chat entsteht vielleicht gleichzeitig Neonstadt.
Gibt es den Ordner schon, lies dort STAND.md und mach an der Stelle weiter.
Das bisherige Erzberg bleibt und läuft weiter, es wird nichts ersetzt.
Entscheide Gestaltung und Reihenfolge selbst, sichere nach jedem Schritt und zeig mir zwischendurch Bilder.
Frag mich, bevor du einen Pull Request anlegst oder zusammenführst.
Antworte auf Deutsch in einfacher Sprache.
```

**Neonstadt**

```
Bitte baue Neonstadt (Welt 6) als neue WebGPU-Welt, so vollständig und so schön wie den neuen Salzhafen.

Lies zuerst ganz: 3d/webgpu/AUFTRAG_NEUE_STADT.md und 3d/webgpu/AUFTRAG_NEONSTADT.md
Fehlen diese Dateien, hol sie vom Zweig claude/webgpu-staedte-5-6.

Baue auf dem fertigen Funkenstadt auf (3d/webgpu-funkenstadt), wie im Auftrag beschrieben.
Arbeite nur im Ordner 3d/webgpu-neonstadt. In einem anderen Chat entsteht vielleicht gleichzeitig Erzberg.
Gibt es den Ordner schon, lies dort STAND.md und mach an der Stelle weiter.
Das bisherige Neonstadt bleibt und läuft weiter, es wird nichts ersetzt.
Entscheide Gestaltung und Reihenfolge selbst, sichere nach jedem Schritt und zeig mir zwischendurch Bilder.
Frag mich, bevor du einen Pull Request anlegst oder zusammenführst.
Antworte auf Deutsch in einfacher Sprache.
```
