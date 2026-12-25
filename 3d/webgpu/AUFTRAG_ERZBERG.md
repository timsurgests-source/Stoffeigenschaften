# Erzberg (Welt 5) – Blatt zum Auftrag

Erst den gemeinsamen Teil lesen: `3d/webgpu/AUFTRAG_NEUE_STADT.md`. Gearbeitet wird nur in `3d/webgpu-erzberg/`. **Vorlage ist das fertige Glutheim** (`3d/webgpu-glutheim/`).
Teil A sind Vorschläge für das Aussehen, davon darf man für ein besseres Ergebnis abweichen. Teil B ist der Inhalt und muss vollständig sein.
Teil C ist ein geprüfter Lageplan, mit dem man sofort anfangen kann.

![Stimmungsbild Erzberg](plaene/erzberg_stimmung.jpg)

Das Bild ist eine schnelle Blender-Skizze nach dem Lageplan. Es zeigt Licht, Farben und Größen; Einzelheiten sollen in der Stadt schöner werden.

## A. Aussehen und Geschichte

**Geschichte:** „Der Bus hält am Fuß des Erzbergs. Fördertürme ragen in den Himmel, aus dem Hochofen steigt Rauch.“ Bergmeisterin Mira erklärt: Erz ist noch kein Metall, darin ist das Metall an Sauerstoff
gebunden. Alchemist Aurelius verspricht auf dem Markt Gold aus Kupfer und Eisen aus Rost, mit einem geheimen Pulver. Am Ende widerlegt man ihn mit Fakten, und er hilft Rudi beim Sortieren.

**Bildidee:** Bergbautal an einem **nebligen Herbstmorgen**: tiefe goldene Sonne im Osten hinter dem Dampf der Hütte, gelbe Birken, Bergmannshäuser mit Schiefer, rostrote Erde, grauer Stahl, grüne Kupferdächer, nasses Pflaster.
Der Berg ist in großen Stufen abgebaut, wie der echte Erzberg in der Steiermark. Das unterscheidet die Stadt deutlich von Glutheim am Abend.

**Mit jedem Kapitel hebt sich der Nebel ein Stück, und ein Metall glänzt mehr:**

| Kapitel geschafft | sichtbar in der Stadt |
|---|---|
| am Anfang | Schichtbeginn im dichten Nebel, das Förderrad steht, im Gleis der Erzbahn fehlt ein Stück, der Schrotthaufen ist riesig, Aurelius verkauft „Goldpulver“. Der Hochofen raucht schon („Mein Hochofen läuft Tag und Nacht“) |
| 1 „Glanz aus dem Stein“ | Die Seilscheiben am Förderturm drehen sich, die ersten Loren kommen aus dem Stollen, **Silber** im Fenster der Probierstube |
| 2 „Edel oder unedel?“ | Die Goldschmiede leuchtet, ein **goldener** Wetterhahn taucht aus dem Nebel auf |
| 3 „Wer nimmt den Sauerstoff?“ | Vor dem Hüttenlabor werden **Kupferbarren** gegossen, am Fluss läuft das Hammerwerk mit seinem Wasserrad |
| 4 „Feuer, Erz und Eisen“ | Großer Abstich am Hochofen: flüssiges **Eisen** und Funken. Thermit schweißt die Gleislücke zu, die Erzbahn fährt über die Brücke |
| 5 „Schrott ist Schatz“ | Der Magnetkran räumt den Schrott auf, daraus steht Neues auf dem Markt. Der Nebel ist weg, tief im Berg leuchtet die Goldader, und Aurix steigt auf |

**Orte:** Marktplatz mit Terrasse über dem Fluss · Zechenhaus mit Uhr und „Glück auf“ · Förderturm mit Schachthalle und Maschinenhaus, dahinter der Stufenberg · Hüttenlabor · Probierstube · Goldschmiede ·
**Schmuckladen zum Hineingehen** (Goldring, Silberlöffel, Kupfertopf) · Modell-Werkstatt · Bergbaumuseum mit grünem Kupferdach · Hütte mit offener Gießhalle, Hochofen, drei Winderhitzern, Schrägaufzug und Schornstein ·
Werkfeuerwehr · Wertstoffhof und Schrottplatz mit Magnetkran · Hammerwerk am Fluss · obere Brücke (rot gestrichen, Erzbahn) und untere Brücke (rostig, Straße) · Weide mit verzinktem Zaun ·
**Stollen zum Hineingehen** · Bushaltestelle (Bodo, Linie 7). Gebiete der Stoffmon: Erzhalde (im Kern `o`: Rosti, Kupfi, Erzi) und Stollen (`k`: Zinki, Alumi, Schlacki). Thermi springt nach allen 6 geplanten Versuchen
aus Hugos Schmelztiegel, Aurix kommt im Finale „aus der tiefsten Goldader“.

**Das bringt Glutheim mit:** Bergland mit Höhen und Fernsicht (`bau/gelaende.py`, `kulisse.py`), Bach und Wasserfall (`bach.py`, `src/wasser.js`), Wald (`zweige.py`, `baeume.py`), Laufkarte mit festen Höhen für Treppen, Brücken und Böden,
Umschalten der Stadt nach Kapiteln (`src/stadt.js`, `ablauf.js`, `szenen.js`), Kern, Fenster, Alltagsfunde, Labor, Flammen und Funken. **Neu zu bauen:** Stufenberg, Förderturm mit drehenden Rädern, Hütte, Erzbahn, Schrottplatz mit Kran,
Stollen, Museum, Morgenhimmel mit Nebel in Stufen (ein Regler), Herbstlaub.

**Freie Vorlagen, die es gibt** (Poly Haven, Namen geprüft und angesehen):
- Boden: `red_mud_stones`, `red_dirt_mud_01`, `rocky_gravel`, `terrain_red_01`, `cobblestone_floor_04`, `leaf_scattered_gravel`, `forest_leaves_02`. Fels: `rock_face_03`, `cliff_side`, `rock_wall_10`, `quarry_wall_02`, `tiger_rock` (sieht aus wie Erz).
- Häuser: `roof_slates_03`, `grey_roof_01`, `castle_wall_slates`, `rock_wall_08`, `weathered_plank_siding`, `medieval_wood`. Metall: `rusty_metal_02`, `rusty_metal_04`, `rusty_metal_sheet`, `rust_coarse_01`, `corrugated_iron_03`, `green_metal_rust`.
- Modelle: `overhead_crane`, `picke_dirty_01`, `wooden_lantern_01`, `Lantern_01`, `industrial_storage_cart`, `rusted_wheel_rim_01`, `bench_vice_01`, `old_drill_press`, `portable_welding_cart`, `modular_industrial_pipes_01`, `barrel_03`, `covered_car`,
  `caged_hanging_light`, `brass_pot_01` (kupferfarben), `boulder_01`, `mountainside`, `rock_face_01`, `rock_face_02`, `namaqualand_cliff_01`, `namaqualand_cliff_02`.
- Himmel: `kloofendal_misty_morning_puresky` (Nebel), `qwantani_dawn_puresky` (tiefe Sonne). Kohle, Schienen, Loren und Amboss gibt es nicht, die baut man in Blender.
- Astras Modelle als Vorlage für Form und Farbe: `3d/models/erzberg_*.glb`, `3d/models/wahrzeichen/erzberg_*.glb`, `3d/models/alltag/` (`gold`, `silber`, `kupfer`, `bruecke`, `zaun`, `kupferdach`, `thermit`, `alu`, `hochofen`, `magnet`). Für das Hüttenlabor gibt es keins.

**Labor:** 9 Versuche mit 6 Aufbauten: Reagenzglas (`rg`), Reagenzglas mit Kalkwasser (`rgkalk`), vier Metalle in der Flamme (`vier`), Tiegel (`tiegel`), Thermit im Freien (`thermit`), Magnesium im Standzylinder mit Kohlenstoffdioxid (`mgco2`). So sieht es wirklich aus:
- Silberoxid wird vom schwarzen Pulver zu silbrigem Metall, der Glimmspan flammt auf. Kupferoxid bleibt schwarz, der Span flammt nicht auf.
- Magnesium brennt grell weiß, Eisenwolle glüht und wird schwarzblau, Kupfer bekommt einen schwarzen Belag, Gold bleibt unverändert. Zinkpulver verbrennt hell zu weißem Zinkoxid (heiß ist es gelblich).
- Kupferoxid und Kohlenstoff glüht auch ohne Brenner weiter, rotbraunes Kupfer entsteht, das Kalkwasser wird milchig. Kupferoxid und Eisen glüht hell auf (rotes Kupfer, schwarzes Eisenoxid). Kupferoxid und Silber: nichts.
- Thermit: im Freien mit Abstand, heller Funkenregen, über 2000 °C, flüssiges Eisen läuft unten aus dem Tiegel in die Sandform. Magnesium brennt in Kohlenstoffdioxid weiter: weißes Pulver und schwarze Flocken.

**Fachlich aufpassen:** Schwarz angelaufenes Silber ist Silbersulfid, kein Silberoxid. Der Magnetkran hält nur Eisen und Stahl; Aluminium und Kupfer bleiben liegen. In den Hochofen kommen oben Eisenerz, Koks und Kalk, unten Heißluft;
unten laufen flüssiges Roheisen und darüber die Schlacke heraus.

**Wegweiser:** Die Pfeile im Text des Kerns gelten für die alte Karte. Deshalb eigene Texte mit den richtigen Richtungen (so macht es Glutheim in `src/orte.js`).

**Leben und Ton:** Dohlen am Förderturm, Rehe im Nebel, Ziegen am Hang, Fledermäuse im Stollen; Seilscheiben, Loren auf den Schienen, Hammerschläge, dumpfes Rauschen des Hochofens, Schichtglocke, Fluss, ferner Zug.

**Wenn Zeit bleibt:** ein Hochofen im Schnitt als 3D-Modell neben Ottos Aufbau-Aufgabe (Kern-Fenster `ofen5`).

## B. Inhalt (muss vollständig sein)

Aus dem bisherigen Spiel ausgelesen mit `node 3d/webgpu/bau/inventar.mjs 5`. Mit einem Dateinamen dahinter gibt es alle Texte und Felder als JSON. In Klammern stehen die Kennungen im Kern.

**Thema:** Metalle und Redoxreaktionen · **Karte bisher:** 64 × 46 Felder · **Truhen:** 3

**Aufträge**
1. „Glanz aus dem Stein“: Sprich am Zechenhaus mit Bergmeisterin Mira. (`e1_mira`) · Erhitze im Hüttenlabor Silberoxid. (`e1_silber`) · Erhitze im Hüttenlabor Kupferoxid. (`e1_cuo`) · Schaff Stufe 1 im Reaktions-Sortierer bei Probiererin Sina. (`e1_sort`)
2. „Edel oder unedel?“: Halte im Hüttenlabor vier Metalle in die Flamme. (`e2_metalle`) · Ordne bei Goldschmied Jasper die Metall-Reihe. (`e2_reihe`) · Besteh Jaspers Edelmetall-Prüfung. (`e2_boss`)
3. „Wer nimmt den Sauerstoff?“: Lass im Hüttenlabor Kupferoxid mit Kohlenstoff und mit Eisen reagieren. (`e3_lab`) · Plane bei Hugo 5 Versuche richtig (Versuchsplaner). (`e3_plan`) · Löse alle Aufgaben in Adas Modell-Werkstatt. (`e3_kugel`) · Schaff Stufe 2 im Reaktions-Sortierer bei Sina. (`e3_sort`) · Besteh Adas Modell-Prüfung. (`e3_boss`)
4. „Feuer, Erz und Eisen“: Bau mit Hochöfner Otto den Hochofen richtig auf. (`e4_ofen`) · Sieh dir im Hüttenlabor das Thermitverfahren an. (`e4_thermit`) · Ordne bei Museumsleiterin Hedda den Zeitstrahl der Metalle. (`e4_zeit`) · Besteh Ottos Hütten-Prüfung. (`e4_boss`)
5. „Schrott ist Schatz“: Untersuche mit Frida: Magnesium in Kohlenstoffdioxid. (`e5_mgco2`) · Bewältige alle 4 Metallbrand-Einsätze bei Werkfeuerwehrfrau Frida. (`e5_brand`) · Bewerte bei Rudi das Metallrecycling und deinen eigenen Konsum. (`e5_recy`) · Besteh die Bergmeister-Prüfung bei Mira. (`e5_exam`) · Widerlege Alchemist Aurelius mit Fakten. (`e5_finale`)

**Freiwillig:** ★ Fülle die Metallkartei · ★ Führe alle Versuche im Hüttenlabor durch · ★ Plane alle 6 Versuche bei Hugo · ★ Fang alle 6 wilden Stoffmon von Erzberg

**Laborversuche (9):** Silberoxid erhitzen (`silberoxid`, Aufbau `rg`, Kap. 1) · Kupferoxid erhitzen (`cuo_heiss`, Aufbau `rg`, Kap. 1) · Metalle in der Flamme (`metalle`, Aufbau `vier`, Kap. 2) · Zinkpulver in der Flamme ★ (`zink`, Aufbau `tiegel`, Kap. 2) · Kupferoxid und Kohlenstoff (`cuo_c`, Aufbau `rgkalk`, Kap. 3) · Kupferoxid und Eisen (`cuo_fe`, Aufbau `rg`, Kap. 3) · Kupferoxid und Silber ★ (`cuo_ag`, Aufbau `rg`, Kap. 3) · Thermitverfahren (Lehrerversuch im Freien) (`thermit`, Aufbau `thermit`, Kap. 4) · Magnesium in Kohlenstoffdioxid (`mgco2`, Aufbau `mgco2`, Kap. 5)

**Alltagsproben im Labor (4):** Rost-Test mit drei Nägeln · Gold und Eisen im Salzwasser · Silberlöffel im gekochten Ei · Kupferblech an feuchter Luft (Zeitraffer)

**Leute** (Figur `3d/models/<id>.glb`): Bergmeisterin Mira (`mira`) · Hüttenmeister Hugo (`hugo`) · Probiererin Sina (`sina`) · Goldschmied Jasper (`jasper`) · Modellbauerin Ada (`ada`) · Hochöfner Otto (`otto`) · Museumsleiterin Hedda (`hedda`) · Werkfeuerwehrfrau Frida (`frida`) · Wertstoff-Chef Rudi (`rudi`) · Alchemist Aurelius (`aurelius`) · Ben (`ben`) · Lea (`lea`) · Busfahrer Bodo (`bus5`, Datei `bodo_hafen.glb`) · Steigerin Hanne (`tr_e1`) · Schmied Kalle (`tr_e2`) · Ingenieurin Selma (`tr_e3`)

**Gebäude im Kern:** `zechenhaus`, `huettenlabor`, `probierstube`, `goldschmiede`, `modellwerk`, `hochofen`, `museum`, `wertstoffhof`

**Stoffmon (8):** Rosti → Rostor (Rost, im Gras, `rosti`) · Kupfi → Kupferon (Kupfer, im Gras, `kupfi`) · Erzi → Erzgon (Erz, im Gras, `erzi`) · Zinki → Zinkaron (Zink, im Gras, `zinki`) · Alumi → Alumax (Leichtmetall, im Gras, `alumi`) · Schlacki → Schlackor (Schlacke, im Gras, `schlacki`) · Thermi → Thermion (Thermit, selten, `thermi`) · Aurix → Aurixion (Gold, selten, `aurix`)

**Alltagsgegenstände (10):** Goldring (Schmuckladen) · Silberlöffel (Schmuckladen) · Kupfertopf (Schmuckladen, Haushaltsecke) · Rostige Brücke (Untere Brücke) · Verzinkter Zaun (Weidezaun) · Grünes Kupferdach (Museum) · Thermit-Schweißen (Bahngleis) · Container für Alu-Dosen (Wertstoffhof) · Roheisen aus dem Hochofen (Hütte) · Magnetkran (Schrottplatz)

**Weitere Daten im Kern** (Name, Anzahl): `QS5` 33, `COND5` 10, `KART5` 16, `SORT5` 17

**Stimmen:** 23 Aufnahmen `3d/audio/w5_*.mp3`

## C. Lageplan

![Lageplan](plaene/erzberg_plan.jpg)

Die Zahlen im Bild zeigen, in welchem Kapitel sich dort etwas verändert. Meter, x = Osten, z = Süden. Haus: Mitte der Front (`fx`,`fz`), Blickrichtung `g` der Front (0 Westen, 90 Süden, 180 Osten, 270 Norden), Breite `b`, Tiefe `t`, also wie in `bau/plan.py` von Glutheim.
Höhen sind frei: Stadt eben, der Berg steigt ab z −62 nach Norden an, das Flussbett liegt etwa 2,5 m tiefer.

```python
MARKT=(-22,22,-20,22);TERRASSE=(22,40,0,23)        # x0,x1,z0,z1; die Terrasse liegt am Fluss, freier Blick auf die Hütte
HAEUSER=[   # schmuckladen zum Hineingehen, die Tür vom huettenlabor führt in den Laborraum; schacht = Halle unter dem Förderturm, foerderhaus = Maschinenhaus daneben; s, k, n = Bergmannshäuser
 dict(n='zechenhaus',fx=-5,fz=-20,g=90,b=20,t=14),dict(n='huettenlabor',fx=24,fz=-11,g=0,b=18,t=13),dict(n='probierstube',fx=-22,fz=-12,g=180,b=12,t=11),
 dict(n='goldschmiede',fx=-22,fz=0,g=180,b=12,t=11),dict(n='schmuckladen',fx=-22,fz=11,g=180,b=10,t=10),dict(n='modellwerk',fx=11,fz=22,g=270,b=14,t=12),
 dict(n='museum',fx=-36,fz=40,g=180,b=24,t=16),dict(n='hochofen',fx=62,fz=-4,g=0,b=20,t=18),dict(n='feuerwehr',fx=60,fz=22,g=0,b=12,t=10),dict(n='wertstoffhof',fx=80,fz=57,g=270,b=18,t=13),
 dict(n='hammerwerk',fx=30,fz=34,g=0,b=12,t=10),dict(n='schacht',fx=13,fz=-22.5,g=90,b=12,t=10),dict(n='foerderhaus',fx=27,fz=-27.5,g=0,b=9,t=10),dict(n='s1',fx=-11,fz=22,g=270,b=12,t=11),
 dict(n='k1',fx=-43,fz=14,g=90,b=10,t=9),dict(n='k2',fx=-55,fz=14,g=90,b=10,t=9),dict(n='k3',fx=-75,fz=13,g=90,b=10,t=9),dict(n='k4',fx=-87,fz=12.5,g=90,b=10,t=9),
 dict(n='k5',fx=-10,fz=-47,g=90,b=10,t=9),dict(n='k6',fx=-28,fz=-50,g=90,b=10,t=9),dict(n='bunker',fx=79,fz=-42,g=90,b=14,t=9),dict(n='n1',fx=-4.5,fz=52,g=180,b=11,t=9),
 dict(n='n2',fx=-4.5,fz=63.5,g=180,b=9,t=9),dict(n='n3',fx=4.5,fz=42,g=0,b=11,t=9),dict(n='n4',fx=4.5,fz=55,g=0,b=11,t=9),dict(n='n5',fx=-28,fz=69,g=90,b=11,t=9),
 dict(n='n6',fx=-43,fz=70,g=90,b=11,t=9),dict(n='n7',fx=-84,fz=72,g=90,b=11,t=9),
]
TURM=(13,-28)                 # Förderturm, 32 m hoch. Das Maschinenhaus steht östlich daneben, damit die Seilscheiben vom Markt aus volle Kreise sind
HUETTE=[('ofen',87,-12,5.6,30),('winderhitzer',98,-6,3,19),('winderhitzer',105,-6,3,19),('winderhitzer',112,-6,3,19),('kamin',104,8,2.2,42)]     # Name, x, z, Halbmesser, Höhe
FLUSS=dict(b=4.5,p=[(80,-140),(72,-104),(60,-78),(50,-58),(45,-38),(45,-10),(46,12),(46,30),(45,46),(40,62),(28,80),(12,98),(0,114),(-8,140)])   # b = halbe Breite; Wasserfall bei (60,-78)
ERZBAHN=[(-52,-60),(-45,-51),(-36,-43),(-26,-38.6),(-14,-38),(88,-38)]      # vom Stollen zur Hütte, Lücke im Gleis bei x 24 bis 30
BRUECKEN=dict(oben=(45,-38),unten=(43,57))                 # oben rot gestrichen: Erzbahn und Fußweg; unten rostig: Straße
STRASSEN=[(3.6,[(-140,80),(-60,77),(0,72),(22,67),(43,57),(62,50),(92,47.5),(140,44)]),(3.5,[(0,20),(0,72)]),(2.4,[(-20,19.2),(-66,18),(-84,17),(-108,10)]),(2.5,[(62,50),(56,36),(55.4,0),(55,-24),(54,-35)])]   # halbe Breite, Mittellinie
WEGE=[
 (1.6,[(-18.6,-18),(-19,-34),(-22,-42),(-36,-50),(-50,-54)]),(1.5,[(21.5,-18),(22,-32),(28,-34.6),(54,-34.6)]),(1.4,[(-65,17),(-67,4),(-76,-10)]),(2,[(-4,40),(-20,40)]),
 (1.3,[(30,3),(38.8,2),(38.9,-20),(38.4,-33)]),(1.5,[(26,22),(26.5,34),(28,46),(36,58)]),(1.3,[(-50,-54),(-66,-46),(-78,-40)]),(1.4,[(54,-38),(56,-50),(66,-62)]),(1.5,[(100,48),(104,56)]),
]
GRAS=dict(o=(-84,-24,27,19),k=(-58,-88,20,14));STOLLEN=(-54,-60)      # Gebiete der Stoffmon: Mitte, Halbachsen (o = Erzhalde, k = Stollen); STOLLEN = Eingang
WEIDE=(-110,-66,28,58);SCHROTTPLATZ=(95,122,53,83)
LEUTE=dict(mira=(-5,-17.5),hugo=(21,-11),sina=(-19.5,-12),jasper=(-19.5,0),ada=(11,19.5),otto=(59,-4),hedda=(-33,40),frida=(57.4,22),rudi=(76,54),aurelius=(14,12),ben=(6,9),lea=(-64,24),bus=(9,75.5),tr_e1=(-49,-55),tr_e2=(26.8,36),tr_e3=(39,-32.6))
ALLTAG=dict(gold=(-25,8.5),silber=(-25,11.5),kupfer=(-29,14),bruecke=(43,57),zaun=(-72,27),kupferdach=(-34,33),thermit=(30,-36.6),alu=(69,60),hochofen=(60.6,2),magnet=(104,66))
TRUHEN=[(-24,-66),(68,-64),(112,88)];HALTESTELLE=(8,77);START=(4,66)
```

**Geprüft:** Alle Gebäude, Leute und Alltagsgegenstände aus Teil B haben einen Platz, nichts überschneidet sich, kein Weg führt durch ein Haus. Vom Markt läuft man höchstens 31 Sekunden zu jedem Ziel (bei 5 m je Sekunde).
**Blicke:** Norden: Förderturm vor dem Stufenberg. Osten: über den Fluss auf Hochofen und tiefe Sonne. Südwesten: grünes Dach des Museums. Süden: Wer mit dem Bus kommt, geht die Dorfstraße hinauf auf den Förderturm zu, der über die Dächer ragt.
