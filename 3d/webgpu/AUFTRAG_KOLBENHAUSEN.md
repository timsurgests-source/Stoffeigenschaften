# Kolbenhausen (Welt 1) – Blatt zum Auftrag

Erst den gemeinsamen Teil lesen: `3d/webgpu/AUFTRAG_NEUE_STADT.md`. Gearbeitet wird nur in `3d/webgpu-kolbenhausen/`. **Vorlage ist das fertige Erzberg** (`3d/webgpu-erzberg/`).
Teil A sind Vorschläge für das Aussehen, davon darf man für ein besseres Ergebnis abweichen. Teil B ist der Inhalt und muss vollständig sein.
Teil C ist ein geprüfter Lageplan, mit dem man sofort anfangen kann.

**Achtung, eine Besonderheit:** Kolbenhausen ist keine Welt im „Kern“ wie die Städte 3 bis 11. Seine Regeln stehen vollständig in `3d/kolbenhausen.html`. Abschnitt 3 des gemeinsamen Teils gilt hier deshalb nicht.
**Teil D erklärt, wie es stattdessen geht.** Das Schwierigste (Labor, Fangen, Team, Arena, Ausrüstung am Forscher, Finale) ist schon ausprobiert und liegt als Werkzeug bereit.

![Stimmungsbild Kolbenhausen](plaene/kolbenhausen_stimmung.jpg)

Das Bild ist eine schnelle Blender-Skizze nach dem Lageplan. Es zeigt Licht, Farben und Größen; Einzelheiten sollen in der Stadt schöner werden.

## A. Aussehen und Geschichte

**Geschichte:** Hier beginnt das ganze Spiel. „Hallo! Ich bin Prof. Kolbe, der Chemiker von Kolbenhausen. In unserer Gegend leben Stoffmon. Sie fressen Stoffe – aber jedes Stoffmon mag nur Stoffe mit ganz bestimmten Eigenschaften.“
Man sammelt Stoffproben in der Umgebung, bestimmt ihre Eigenschaften im Labor, lockt damit Stoffmon an und besteht in der Arena gegen Marie. Mit dem Orden fährt der Bus nach Salzhafen.

**Bildidee:** Ein **heller Frühlingsmorgen** in einem Dorf, in dem alle Landschaften zusammenkommen, wie auf Sizilien am Ätna: warmer Putz, runde Dachziegel, schwarzes Lavapflaster mit hellen Bändern, Blumen auf den Balkonen.
Vom Startpunkt aus sieht man alles auf einmal: links den Schneeberg, davor die Arena im Hang, in der Mitte den **Großen Kolben**, rechts das Labor mit Kupferkuppel und darüber den rauchenden Vulkan mit Lavafäden.
Im Süden liegt das Meer mit Salzhafen im Dunst. Die Stadt soll einladen: freundlich, bunt, übersichtlich. Sie ist für viele Kinder der erste Eindruck.

**Statt Kapiteln gibt es vier Etappen:**

| Etappe | sichtbar in der Stadt |
|---|---|
| am Anfang | Der Große Kolben ist leer, das Labor dunkel, die Arena verschlossen, Bodos Bus wartet an der Haltestelle |
| 1 erster Versuch im Labor (`Labor.first()`) | Im Labor geht das Licht an, der Schornstein pufft bunten Dampf, durch die Kupferrohre läuft die erste Flüssigkeit in den Großen Kolben und blubbert |
| 2 vier Stoffmon gefangen (`caughtCount()>=4`) | In der Arena lodern die Feuerschalen, Fahnen gehen hoch, das Tor öffnet sich |
| 3 Arena-Orden (`arenaWon()`) | Dorffest mit Wimpeln, Lampions und Musik, der goldene Kolben steht auf einem Sockel vor der Arena, der Bus ist geschmückt und fährt |
| 4 alles erkundet (42/42) | Der Große Kolben ist voll, leuchtet und schäumt über |
| ★ Gipfeltreffen gewonnen | Omnion schwebt neben dem Labor |

**Der Große Kolben zeigt den Fortschritt:** Er füllt sich mit `n/42`. Man sieht also schon von weitem, wie weit man ist. Kommt eine saure oder alkalische Probe dazu, färbt er sich kurz rot oder violett wie Universalindikator.

**Jedes Gebiet bekommt seine eigene kleine Veränderung**, sobald sein Stoffmon gefangen oder seine Probe gefunden ist. Vorschläge: Tropfi → Seerosen blühen, der Brunnen auf dem Platz springt an · Laugo → die Kalkterrassen füllen sich türkis ·
Magnetix → der Magnetkran der Mine hebt Eisenteile · Brocki → ein Felsblock rollt beiseite, der Stollen wird hell · Flammi → Feuerschalen am Weg zum Vulkan brennen · Zitrolli → die Zitronenbäume tragen Früchte ·
Voltaro → Lampenkette auf der Blitzwiese · Frosti → Eisblumen an der Hütte · Flaumi → Drachen und Ballons steigen über der Blumenwiese.

**Orte:** Dorfplatz mit Großem Kolben (etwa 9 m), Brunnen und Karls Marktstand · Labor · **Zuhause zum Hineingehen** (Sammlung der Stoffproben im Regal, Spiegel zum Umziehen der Ausrüstung) · Omas Haus mit Garten · Karls Küche mit Olivenöl ·
**Arena** als halbrundes Theater im Hang, Treppe vom Platz hinauf · See mit Steg und Tropfi · **Kalkterrassen** am Westufer (weißer Kalksinter mit türkisen Becken, wie Pamukkale: Zuhause von Laugo, Fundort des Kalkwassers) ·
Gletscherbach mit kleiner Steinbrücke · Schneefeld mit Forscherhütte · **Alte Mine** (Magneteisen, grüner Malachit, Kupfer) · **Vulkanfeld** mit gelben Schwefelquellen und Lavasee, Rand mit Geländer ·
**Zitronenhain** auf fünf Terrassen mit Trockenmauern, daneben die Zitronenpresse mit Essigfässern · **Blitzwiese** (gespaltener Baum, Kupferstangen, die Blitze fangen) · Blumenwiese mit Wetterstation (Mast aus Aluminium) · Bushaltestelle (Bodo, Linie 1).

**Das bringt Erzberg mit:** Bergland mit Höhen und Fernsicht, Wasserfall und Bach, Stollen zum Hineingehen, Glut und flüssiges Metall (für die Lava), Felsen, Wald, begehbarer Laden (für Zuhause), Reden im eigenen Fenster (`rede()` in `src/oberflaeche.js`),
Laborraum mit Glas, Flammen, Dampf, Fangen in 3D, alle Prüfungen. Vom neuen Salzhafen (`3d/webgpu/`) darf man sich See und Meer holen (`src/wasser.js`) und das Muster für eine Stadt **ohne** Kern (`src/regeln.js`, `stand.js`, `ablauf.js`).
**Neu zu bauen:** Großer Kolben mit Füllstand, Labor mit Kuppel, Arena, Vulkan mit Lava und Rauchfahne, Schneeberg, Kalkterrassen, Zitronenterrassen, Ausrüstung am Forscher, der Begleiter, der dem Forscher folgt.

**Freie Vorlagen, die es gibt** (Poly Haven, Namen geprüft und angesehen):
- Boden: `volcanic_rock_tiles` (schwarzes Lavapflaster), `volcanic_herringbone_01`, `cobblestone_floor_04`, `large_sandstone_blocks_01`, `leafy_grass`, `grass_path_2`, `burned_ground_01`, `moon_01` (Asche). Fels: `dark_rock_02`, `dark_rock` (Lava), `gray_rocks`, `rock_face_03`, `rock_boulder_dry`.
- Häuser: `yellow_plaster` (ocker), `red_plaster_weathered`, `beige_wall_001`, `white_rough_plaster`, `clay_roof_tiles_02` (orange Rundziegel), `ceramic_roof_01`, `roof_tiles_14`, `stacked_stone_wall` (Trockenmauer), `rustic_stone_wall`. Schnee: `snow_02`, `snow_01`.
- Modelle: `lemon`, `food_lime_01`, `planter_pot_clay`, `planter_box_01`, `flower_ursinia`, `flower_gazania`, `flower_heliophila`, `flower_empodium`, `dandelion_01`, `celandine_01`, `shrub_03`, `shrub_04`, `shrub_sorrel_01`, `moon_rock_01`, `moon_rock_04`, `moon_rock_07`, `boulder_01`,
  `chemistry_set`, `bunsen_burner`, `vintage_microscope`. Bäume als Vorbild: `island_tree_01`, `island_tree_02` (wie Oliven), `jacaranda_tree`, `tree_small_02` (alle viel zu schwer, nur für die Zweigbilder).
- Himmel: `kloofendal_38d_partly_cloudy_puresky` (blau mit weißen Wolken), `kloofendal_43d_clear_puresky`, `table_mountain_1_puresky`, `qwantani_mid_morning_puresky`, `syferfontein_18d_clear_puresky`.
- Lava, Vulkan und Zitronenbäume gibt es nicht, die baut man in Blender. In der Skizze sahen Lavafäden als schmale Bänder auf dem Hang (dunkle Kruste am Rand, helle Mitte) am besten aus.
- Astras Modelle als Vorlage für Form und Farbe: `3d/models/wahrzeichen/kolbenhausen_wahrzeichen.glb` (Erlenmeyerkolben mit türkiser Flüssigkeit auf blau-goldenem Sockel), `kolbenhausen_kulisse.glb`, `3d/models/laborraum.glb`.

**Labor:** 7 Versuche, jeder mit jedem der 12 Stoffe (Ablauf in Teil B). So sieht es wirklich aus:

| Stoff | erhitzen (Temperaturkurve) | in Wasser | Brennprobe |
|---|---|---|---|
| Wasser | Eis schmilzt bei 0 °C, siedet bei 100 °C | (entfällt) | zischt und verdampft |
| Kochsalz | schmilzt bei 801 °C zu klarer Flüssigkeit | löst sich, klar | knistert, Flamme kurz **gelb**, brennt nicht |
| Eisen | glüht rot, gelb, fast weiß, schmilzt bei 1538 °C | sinkt | glüht nur |
| Kerzenwachs | wird um 55 °C klar und flüssig | schwimmt | schmilzt, brennt hell gelb und rußt |
| Zucker | schmilzt bei 186 °C, wird braun, dann schwarz, qualmt | löst sich, klar | schmilzt, wird braun, brennt zögernd mit kleiner Flamme, schwarze Kohle bleibt |
| Speiseöl | wird bei etwa −17 °C klar, qualmt ab 300 °C | eigene Schicht **oben**, nach dem Schütteln trübe Tröpfchen | brennt erst sehr heiß, gelb und rußig |
| Kupfer | glüht, schmilzt bei 1085 °C | sinkt | glüht rot und läuft dunkel an |
| Aluminium | wird bei 660 °C glänzend flüssig | sinkt | glüht nur schwach und sackt in seiner Oxidhaut zusammen |
| Schwefel | schmilzt bei 115 °C hellgelb, wird dunkel und zäh, siedet bei 445 °C | Pulver schwimmt erst, liegt nach dem Schütteln unten | brennt **blau**, giftiges Gas, nur unter dem Abzug |
| Ethanol | schmilzt bei −114 °C, siedet bei 78 °C | mischt sich, kurz Schlieren | brennt fast unsichtbar **bläulich** |
| Essig | siedet bei etwa 100 °C | mischt sich | zischt und verdampft |
| Kalkwasser | siedet bei etwa 100 °C, weißer Rand bleibt | mischt sich | zischt und verdampft |

- **Leitfähigkeit:** Lampe **hell** bei Eisen, Kupfer, Aluminium; **schwach** bei Essig und Kalkwasser; aus bei allen anderen. **Magnet:** Nur Eisen springt an.
- **Dichte:** Wachs schwimmt, für das Volumen drückt man es mit einer Nadel unter Wasser. Lösliche Feststoffe misst man in Speiseöl statt in Wasser.
- **Indikator:** Essig rot, Kalkwasser violett, alles andere grün. Feste Stoffe und Öl erst mit etwas Wasser schütteln, der Indikator färbt das Wasser.

**Fachlich aufpassen:** Kein Stoff wird probiert oder dicht unter die Nase gehalten. Bei Schwefel läuft der Abzug. Eis schmilzt und Wasser gefriert bei derselben Temperatur. Lava ist flüssiges Gestein, kein Feuer: Sie leuchtet, weil sie heiß ist.
Magnetix zieht nur Eisen, Nickel und Cobalt an, nicht Kupfer oder Aluminium. Glutheims Vulkan ist erloschen, dieser hier darf tätig sein; Leute und Wege bleiben hinter dem Geländer.

**Wegweiser:** Der Text des Dorfschilds stimmt auch im neuen Lageplan: „Kolbenhausen · ↑ Arena und Mine · ← See · → Zitronenhain · ↖ Schneefeld · ↗ Vulkan“.

**Leben und Ton:** Schwalben um die Kuppel, Katzen in der Sonne, Hühner in Omas Garten, Schmetterlinge auf der Blumenwiese, Frösche und Libellen am See, Schneehasen im Schneefeld, Wäsche auf der Leine.
Blubbern im Großen Kolben, fernes Grollen des Vulkans, Vögel, Grillen, Bach, Wind im Schneefeld, Tropfen in der Mine, Jubel in der Arena.
**Vier Tageszeiten:** Frühlingsmorgen, heller Mittag, goldener Abend, Sternennacht mit leuchtender Lava.

**Wenn Zeit bleibt:** Arenakämpfe in 3D auf der Bühne statt nur im Fenster · Boot auf dem See · der Bus fährt wirklich vom Platz.

## B. Inhalt (muss vollständig sein)

Von Hand aus `3d/kolbenhausen.html` ausgelesen (Stand Dezember 2026). In Klammern stehen die Namen im Programm, damit man sie mit der Suche findet. Texte und Zahlen wörtlich übernehmen.

**Thema:** Stoffeigenschaften · **Fortschritt:** `n/42` = 9 Stoffmon + 6 Legenden + 8 Proben + 8 Leute + 11 Truhen (`refresh`). Die Hinweiszeile nennt alle fünf Zahlen, den Arena-Orden und die Futterbeutel.

**Ablauf:** Prof. Kolbe ansprechen (`metProf`) → erst dann geht die Labortür auf → nach dem ersten Versuch schenkt Kolbe das Taschenlabor → Proben sammeln, Eigenschaften bestimmen, Stoffmon anfüttern → ab 4 gefangenen lässt der Wächter in die Arena → mit dem Arena-Orden fährt Bodo nach Salzhafen.

**12 Stoffe** (`STOFFE`): von Anfang an Wasser, Kochsalz, Eisen, Kerzenwachs · geschenkt: **Zucker** von Oma Hilde, **Speiseöl** von Koch Karl · zu finden: **Kupfer** (Mine), **Schwefel** (Vulkan), **Aluminium** (Süden, Wetterstation), **Ethanol** (Schneefeld, an der Hütte), **Essig** (Zitronenhain, an der Presse), **Kalkwasser** (Westufer, Kalkterrassen)

**7 Versuche** (`EXPS`), der Fortschritt läuft von 0 bis 1:
- Temperaturkurve (`kurve`, 7 s): Minute 0 bis 9 mit den Stützpunkten 0 Start · 2 und 3,5 Schmelztemperatur · 6,5 und 8 Siedetemperatur · 9 Ende. Start bei 20 °C oder „Probe vorher tiefgekühlt“, über 1000 °C „Spezialofen (bis 3000 °C)“, sonst Gasbrenner.
  Zucker und Öl enden bei 6,5. Danach liest man beide Werte durch Antippen der Kurve ab: Dafür bleibt das Diagramm sichtbar (rechter Teil der Zeichnung).
- Löslichkeit (`loes`, 4,2 s): hinein bis 0,28 · schütteln 0,30 bis 0,62 · absetzen bis 0,90
- Dichte (`dichte`, 4,2 s): Festes auf die Waage bis 0,35, dann in den Messzylinder 0,45 bis 0,70; Flüssiges in den Zylinder auf der Waage 0,10 bis 0,80. Danach rechnet man selbst mit dem Taschenrechner im Fenster.
- Leitfähigkeit (`leit`, 3,6 s): Kontakte senken bis 0,35 · Schalter bei 0,45
- Magnet (`mag`, 3,8 s): Magnet senkt sich bis 0,50 · Eisen springt bis 0,58 · Magnet hebt sich ab 0,70
- Brennprobe (`brenn`, 5,4 s): Löffel in die Flamme bis 0,30 · darin bis 0,65 · Entzündung bei 0,44 · wieder heraus bis 0,90
- Indikator (`ph`, 4,2 s): drei Tropfen bei 0,08, 0,18, 0,28 · Farbe kommt 0,35 bis 0,75

Zu jedem Versuch gehören Beobachtung, dann Deutung. Wer rät, muss den Versuch später nachholen (`flags.debt`). Dazu die **Rätselproben**: drei Gruppen (weiß, flüssig, Metall), je 4 Portionen, 3 Punkte bringen Kristallo, 5 Punkte Atomion; beide stehen danach neben dem Labor.

**9 wilde Stoffmon** (`MONS`, `SPECIES`, Wünsche `COND`): Flammi → Flammdor (Feuer, Vulkan, `flammi`) · Tropfi → Tropfaron (Wasser, See, `tropfi`) · Magnetix → Magnetron (Magnet, Mine, `magnetix`) · Brocki → Brockaton (Gestein, Mine, `brocki`) ·
Voltaro → Voltarion (Strom, Blitzwiese, `voltaro`) · Flaumi → Flaumara (Schwebe, Blumenwiese, `flaumi`) · Frosti → Frostaria (Eis, Schneefeld, `frosti`) · Zitrolli → Zitronix (Säure, Zitronenhain, `zitrolli`) · Laugo → Laugolia (Lauge, Westufer, `laugo`).
Sie stehen sichtbar an ihrem Platz, es gibt kein hohes Gras. Eigene Färbungen für seltenere Arten liegen als `3d/models/*_ungewoehnlich.glb` und `*_selten.glb`. Ab Stufe 3 erscheint die große Form (`evolve`, `syncForms`).

**6 Legenden** (`legendGifts`): anschauen statt fangen, jede nennt eine Tatsache und schenkt ein Ausrüstungsteil. Atomaxis (nördlich des Labors) · Energeonis (Weg zum Vulkan) · Omniversum (südlicher Dorfrand) · Verdigris (Rand der Mine) · Prismara (südöstliche Wiese) · Kryolith (Schneefeld)

**8 Leute** (`placeNpc`, Figur `3d/models/<datei>.glb`): Prof. Kolbe (`prof`, `kolbe`) · Oma Hilde (`oma`, `hilde`) · Koch Karl (`koch`, `karl`) · Lina (`lina`) · Bergfrau Bea (`bea`) · Vulkanforscher Vito (`vito`) · Busfahrer Bodo (`bus`, `bodo`) · Arenawächter (`guard`, `waechter`)

**Arena:** Arenaleiterin Marie mit Voltaro (Stufe 3, 80 KP), Flammi (4, 100), Magnetix (5, 120). Eigenes Stoffmon: 70 + 15 · Stufe KP, richtige Antwort −(20 + 6 · Stufe) beim Gegner, falsche −26 bei sich selbst. Fragen aus `QGEN`. Lohn: Orden „Goldener Kolben“ und 2 Futterbeutel.
Für Marie gibt es **keine Figur** (`marie.glb` fehlt). Sie erscheint bisher nur im Fenster; schön wäre eine eigene, aus einer vorhandenen Figur abgeleitet.

**Team:** Futterbeutel, vier Fütter-Aufgaben (Leckerbissen, Doppelwunsch, Buffet, Meisterrätsel), Meister-Sterne, Pfleger-Rang (`stoffmon3d-pflege`), **Begleiter**: Ein Stoffmon aus dem Team läuft dem Forscher hinterher (`setBuddy`, `followBuddy`).

**11 versteckte Truhen** (`routes`, Fragen `CHEST_QUIZ`): Dorfplatz, Seeufer, Westufer, Alte Mine, Schneefeld, Vulkan, Zitronenhain, Labor, Blitzwiese, Arena, Südostweg. Sichtbar erst aus der Nähe, Rätselschloss mit einer Chemie-Frage, je 2 Ausrüstungsteile.

**61 Ausrüstungsteile** (`3d/outfit.js`, 7 Plätze: Kopf, Brille, Kittel, Hände, Schuhe, Rücken, Werkzeug): 22 aus Truhen, 6 von Legenden, 33 als Belohnung (`gearRewards`: je 1 pro Stoffmon, Probe und Person, 3 für den Arena-Sieg, 5 bei 42/42). Gespeichert in `stoffmon.funde.v1` und `stoffmon.outfit.v1`, gilt in allen Welten.

**Schilder (5) und Türen (5):** `signTexts` und die fünf Zeilen `actor('door',…)`: Labor, Arena, Zuhause, Omas Haus, Hütte (Zettel mit Tipp).

**Fenster:** Forscherbuch (`$('book')`), Hilfe, Ergebnis als QR-Code (`showResult`, Wortlaut nicht ändern: die Lehrkraft scannt ihn), „Neu anfangen“ (`resetGame`), Ton.

**Finale „Gipfeltreffen“** (`finaleOpen`, `placeFoes`, `openFinale`, `placeOmnion`): Nach der Medaille der Kettenstadt stehen neun Gegenspieler im Halbkreis vor dem Labor (`inert phlogo aurelius wirrwarr salvatore kurzschluss nimbus basilius konsul`). Lohn: Omnion.

**Stimmen** in `3d/audio/`, Zuordnung `VO`: `prof_` 11, `guard_` 12, `bus_` 5, `oma_` 3, `koch_` 3, `marie_` 3, `lina_`, `bea_`, `vito_` je 1.

## C. Lageplan

![Lageplan](plaene/kolbenhausen_plan.jpg)

Die Zahlen im Bild zeigen, bei welcher Etappe sich dort etwas verändert. Meter, x = Osten, z = Süden. Haus: Mitte der Front (`fx`,`fz`), Blickrichtung `g` der Front (0 Westen, 90 Süden, 180 Osten, 270 Norden), Breite `b`, Tiefe `t`, also wie in `bau/plan.py` von Erzberg.

```python
DORFPLATZ=(-22,22,-18,20)          # x0,x1,z0,z1
HAEUSER=[   # zuhause zum Hineingehen, die Tür vom labor führt in den Laborraum; kueche = Karls Küche, presse = Zitronenpresse, alle übrigen mit Buchstabe und Zahl = Wohnhäuser
 dict(n='labor',fx=11,fz=-18,g=90,b=19,t=14),dict(n='zuhause',fx=-22,fz=-6,g=180,b=12,t=10),dict(n='oma',fx=-5,fz=46,g=180,b=12,t=10),dict(n='huette',fx=-68,fz=-97,g=90,b=10,t=8),
 dict(n='kueche',fx=-22,fz=14,g=180,b=11,t=10),dict(n='s1',fx=-21,fz=-18,g=90,b=11,t=10),dict(n='s2',fx=-13,fz=20,g=270,b=12,t=9),dict(n='s3',fx=13,fz=20,g=270,b=12,t=9),
 dict(n='e1',fx=22,fz=-8.6,g=0,b=12,t=10),dict(n='e2',fx=22,fz=12,g=0,b=13,t=10),dict(n='e3',fx=41,fz=-2,g=90,b=11,t=9),dict(n='e4',fx=42,fz=5.8,g=270,b=11,t=9),
 dict(n='w2',fx=-41,fz=1.4,g=90,b=11,t=9),dict(n='w3',fx=-41,fz=8.8,g=270,b=11,t=9),dict(n='n1',fx=5,fz=36.6,g=0,b=11,t=9),dict(n='n2',fx=5,fz=49.4,g=0,b=11,t=9),
 dict(n='presse',fx=70,fz=-6.4,g=90,b=9,t=7),
]
KOLBEN=(0,0,4);BRUNNEN=(-9,9.6,2.2);STAND=(-15.4,9.6)     # Mitte, Halbmesser; der Große Kolben ist 9 m hoch. STAND = Karls Marktstand
ARENA=(-8,-54,19,10.5)          # Mitte, Halbmesser der Ränge, Halbmesser der Bühne; Eingang im Süden am Ende der breiten Treppe
STRASSEN=[   # halbe Breite, Mittellinie. Dorfstraße, Landstraße, Seeweg, Zitronenweg, Treppe zur Arena
 (3,[(0,20),(0,70)]),(3.3,[(-140,90),(-70,82),(-24,72),(0,70),(26,70),(64,60),(104,46),(140,42)]),(2.5,[(-22,5),(-57,5)]),(2.5,[(22,2),(54,2)]),(4,[(-8,-18),(-8,-34)]),
]
WEGE=[
 (1.6,[(21.2,-16.6),(26,-24),(25,-40),(20,-56),(18,-80)]),(1.6,[(25,-38),(40,-45),(56,-56),(70,-66)]),(1.3,[(6,-36),(25,-37)]),
 (1.4,[(-8,-33.6),(-26,-31),(-38,-33),(-57,-39),(-45,-52),(-60,-63),(-57,-77)]),(1.6,[(54,2),(104,2)]),(1.2,[(64,2),(66,16),(84,22),(100,18),(102,2)]),
 (1.5,[(-56,4),(-59,-14),(-64,-30),(-90,-31),(-110,-17),(-117,2),(-117,18)]),(1.5,[(-56,6),(-57,30),(-68,46),(-96,48),(-113,34),(-117,18)]),(1.4,[(-24,73),(-31,84),(-40,96)]),
 (1.4,[(24,71),(38,82),(54,92),(72,90),(90,84)]),(1.3,[(12,72),(11,84),(12,96)]),(1.2,[(-3,56),(-14,62),(-24,60)]),
]
SEE=(-86,8,27,33);STEG=[(-60,5),(-70,5)];BACH=dict(b=2,p=[(-78,-86),(-73,-70),(-78,-52),(-77,-34),(-80,-20)],bruecke=(-77,-31))     # Mitte, Halbachsen; b = halbe Breite
KALKTERRASSEN=(-119,8,8,17);GARTEN=(-34,-17,36,56)     # Mitte, Halbachsen; x0,x1,z0,z1
LAVA=dict(teich=(98,-84,8,6),strom=[(112,-150),(110,-126),(105,-106),(99,-88)])
GEBIETE=dict(vulkan=(78,-72,30,23),mine=(20,-93,22,14),schnee=(-62,-92,27,17),zitronen=(82,4,27,23),blitz=(-38,102,28,16),blumen=(56,98,30,16))     # Mitte, Halbachsen
LEUTE=dict(kolbe=(15.4,-14.6),bodo=(18,75.2),waechter=(-8,-34.4),hilde=(-22,45),karl=(-13.4,8),lina=(-58,8),bea=(15.6,-81.5),vito=(61,-58))
PROBEN=dict(kupfer=(30,-101),schwefel=(88,-68),alu=(12,97),ethanol=(-61,-94),essig=(75.4,-5),kalkwasser=(-117,20))
STOFFMON=dict(flammi=(80,-76),tropfi=(-61.6,24),laugo=(-116,4),magnetix=(10,-94),brocki=(28,-90),voltaro=(-38,102),flaumi=(48,97),frosti=(-52,-92),zitrolli=(86,8))
LEGENDEN=dict(atomaxis=(10,-41),energeonis=(46,-46),omniversum=(-25,60),verdigris=(1,-86),prismara=(68,99),kryolith=(-42,-84))
SCHILDER=dict(dorf=(3.6,18),mine=(20.2,-70),zitronen=(55,4.6),schnee=(-37,-30.6),vulkan=(28,-41))
TRUHEN=dict(dorfplatz=(-18.6,17),seeufer=(-60,38),westufer=(-121,26),alte_mine=(38,-97),schneefeld=(-84,-95),vulkan=(101,-68),zitronenhain=(101,19),labor=(22.6,-29),blitzwiese=(-62,103),
  arena=(-30,-46),suedostweg=(93,87))
HALTESTELLE=(14,75.6);START=(0,15)
HOEHEN=dict(dorf=10,see=7,kalkterrassen=(7,12),arena=13,mine=17,vulkanfeld=(12,18),lavateich=15,schneefeld=25,zitronen=(10,18),wiesen=(8,9))     # (von, bis); der Zitronenhain hat fünf Stufen
```

**Geprüft:** Alle Gebäude, Leute, Proben, Stoffmon, Legenden, Schilder und Truhen aus Teil B haben einen Platz, nichts überschneidet sich, kein Weg führt durch ein Haus. Vom Dorfplatz läuft man höchstens 30 Sekunden zu jedem Ziel (bei 5 m je Sekunde).
Die Höhen sind ein Vorschlag und noch nicht am Gelände geprüft.
**Blicke:** Vom Start nach Norden: Schneeberg, Arena, Großer Kolben, Labor und Vulkan in einem Bild. Süden: Meer und Salzhafen im Dunst. Der Vulkankrater liegt außerhalb der Karte bei etwa (112,−196), 140 m über dem Dorf, der Schneegipfel bei (−142,−300), 190 m.

## D. Technik: so geht es ohne „Kern“

Was im alten Kolbenhausen **im Fenster** passiert (Labor, Rätselproben, Begegnung, Team, Arena), steckt dort in einem abgeschlossenen Programmteil, `window.Labor`. Er läuft unverändert in einem unsichtbaren Rahmen, so wie der Kern in den anderen Städten.
Was **draußen** passiert (Leute, Proben, Truhen, Türen, Legenden, Fortschritt), sind nur etwa 250 Zeilen: ab `kolbeActor` bis `Labor.host=`. Das schreibt man neu, nach dem Muster des neuen Salzhafens.

**Im Dezember 2026 im Testbrowser ausprobiert, alles ohne Fehlermeldung:** Labor öffnen, Versuch ausführen und auswerten, Kolbes Taschenlabor danach, Voltaro fangen, Team, Arena, Temperaturkurve ablesen, Gipfeltreffen öffnen und schließen,
14 Ausrüstungsteile am Forscher von Erzberg (von vorn und hinten angesehen). Die Fenster sehen dabei schon aus wie in den anderen neuen Städten.

**Anfangen**

```
python3 3d/webgpu/bau/neue_stadt.py kolbenhausen Kolbenhausen 1 erzberg
node 3d/webgpu/bau/kern1.mjs 3d/webgpu-kolbenhausen/src/kern1.js
cp 3d/webgpu/bau/ausruestung.js 3d/webgpu-kolbenhausen/src/
```

Die Kopie läuft zuerst noch als Erzberg. `src/kern.js` und `src/modellofen.js` werden später nicht mehr gebraucht und fliegen am Ende raus.

**1. Labor, Begegnung, Team, Arena**

```js
import {loadLabor,gipfel} from './kern1.js';
const {L,core,qrcode}=await loadLabor({has:id=>proben.has(id),say:(wer,saetze,i,fertig)=>rede(wer,saetze.slice(i||0)).then(fertig),stop,refresh:stand,buddy:begleiter,save:sichern,figure:id=>true},zusatz,FENSTER);
L.load(o.lab);L.state();                                  // Spielstand hinein und heraus
L.open();L.encounter('voltaro');L.arena();core.contentDocument.getElementById('teambtn').onclick();     // die vier Fenster
L.first();L.caught(id);L.caughtCount();L.form(id);L.arenaWon();L.beutel();L.summary();L.book();        // Fragen an den Stand
const {S,UI,EXPS,EXP_ORDER,STOFFE,SPECIES,COND,SFX,finishAnim}=L.innen;   // UI.screen = offenes Fenster: null, lab, enc, team, battle
```

`figure(id)` beantwortet, ob es für dieses Stoffmon eine 3D-Figur gibt (dann darf es Begleiter sein). `S.flags.pocket` heißt: Der Labor-Knopf darf erscheinen. Töne kommen über `SFX.play`, das lässt sich auf die eigenen Klänge umleiten.

**2. Ein kleines `B` statt des Kerns.** Außerhalb von `src/ablauf.js` benutzen die Module von Erzberg nur wenige Funktionen des Kerns. Gibt `ablauf.js` ein eigenes `B` mit denselben Namen heraus, bleiben `labor.js`, `fang.js`, `spiel.js` und `buch.js` fast gleich:
`busy` (= `L.isOpen`), `fenster` (= `UI.screen`), `ui` (= `UI`), `versuche` (= `EXP_ORDER.map(id=>({id,...EXPS[id]}))`), `ueberspringen` (= `finishAnim`), `S`, `menu`, `chestOpen(i)`,
`map` (eigene Listen in der Form `{N:[{id,name}],B:[{id,door:{}}],SG:[{}],chests:[{i}]}`) und `mons` (je Stoffmon `{sp,n,evo,typ,rare,hab}`). Die Begegnung hat dieselben Schritte wie im 2D-Spiel (`UI.enc` mit `offer, catching, caught, fled`), `fang.js` passt also ohne Umbau.
Hohes Gras (`A.schritt`) entfällt: Die Stoffmon stehen sichtbar an ihrem Platz, Antippen startet `L.encounter(art)`.

**3. Versuche in 3D.** `UI.lab` ist der Stand: `{stoff,exp,phase:'setup'|'run'|'ask'|'done',p}`, `p` läuft in `run` von 0 bis 1. In `src/versuche.js` braucht es deshalb **7 Aufbauten, die den Stoff als Wert bekommen**, dazu eine Liste mit dem Aussehen der 12 Stoffe (Pulver, Stücke, Blech, Block, Flüssigkeit; Farbe; schmilzt, siedet, zersetzt sich).
Die gezeichnete Bühne (`.stage`) ausblenden, nur bei der Temperaturkurve bleibt das Diagramm: `#lab-svg` auf `viewBox="205 8 430 300"` und dasselbe Seitenverhältnis setzen. Das Ablesen durch Antippen stimmt dann weiter.

**4. Spielstand.** Derselbe wie bisher, man kann im alten und im neuen Kolbenhausen abwechselnd spielen: `stoffmon3d-kolbenhausen` = `{v:1,name,lab:L.state(),proben,leute,seen,metProf,done}`. Darum **dieselben Kennungen** benutzen, auch in `done`: Leute und Proben wie oben, Schilder `s0` bis `s4`,
Türen `d_lab d_arena d_home d_oma d_huette`, Truhen `chest-` und ihr erstes Teil (`chest-k_kappe`). Beim Start frisch lesen, denn andere Städte tragen dort gefangene Stoffmon ein. Futterbeutel und Pfleger-Rang verwaltet der herausgeholte Teil selbst.
Standort, Tageszeit und schon gezeigte Etappe gehören unter einen eigenen Namen, zum Beispiel `stoffmon3d-kolbenhausen-neu`.

**5. Texte wortgleich halten.** Gespräche und Listen (`legendGifts`, `routes`, `CHEST_QUIZ`, `signTexts`, `MONS`, `VO`) unverändert in `src/regeln.js` zwischen `// WORTGLEICH` und `// ENDE WORTGLEICH` ablegen. `3d/webgpu/bau/vergleich.mjs` prüft so etwas schon für Salzhafen, eine Kopie davon genügt.

**6. Ausrüstung am Forscher**

```js
import {ausruestung} from './ausruestung.js';             // vorher in index.html:  <div id="studio" hidden></div><script src="../outfit.js"></script>
const schrank=ausruestung(held,platz=>{});                // gleich nach new Figur('forscher',…); platz = gewählter Platz, zum Beispiel um den Forscher zu drehen
schrank.findItems(['k_kappe']);schrank.wearItems(['k_kappe']);schrank.hasItem('k_kappe');schrank.itemCount();
```

`3d/outfit.js` bleibt unverändert. Der Forscher wird bei jedem Wechsel aus Körper und Teilen wieder zu **einem** Netz (hier etwa 40 ms, 26 700 bis rund 28 000 Dreiecke), auch der Schatten stimmt. Das Auswahlfeld `schrank` liegt in `#studio` und gehört an den Spiegel im Zuhause, im Aussehen der neuen Fenster.
Kleine Reste: Zwischen den Streifen des Umhangs sieht man feine helle Linien, beim Zylinder schauen hinten ein paar Haare durch das Hutband.

**7. Finale.** `if(await gipfel(FENSTER))` öffnet das Gipfeltreffen aus dem 2D-Spiel und meldet, ob es gewonnen wurde. Wann die Gegenspieler dastehen, prüfen `finaleOpen` und `finaleWon`.

**8. Prüfen.** Die Prüfungen aus Erzberg setzen Spielstände über den Kern (`kap(k)` in `bau/pruefung/helfer.js`), hier braucht es stattdessen Stände für die vier Etappen. Bester Beweis zum Schluss: altes und neues Kolbenhausen mit denselben Klicks ganz durchspielen und die Spielstände vergleichen,
so wie es `3d/webgpu/bau/pruefung/durch.js` und `durch_vergleich.py` für Salzhafen machen.
