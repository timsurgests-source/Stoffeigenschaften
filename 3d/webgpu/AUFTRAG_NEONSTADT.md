# Neonstadt (Welt 6) – Blatt zum Auftrag

Erst den gemeinsamen Teil lesen: `3d/webgpu/AUFTRAG_NEUE_STADT.md`. Gearbeitet wird nur in `3d/webgpu-neonstadt/`. **Vorlage ist das fertige Funkenstadt** (`3d/webgpu-funkenstadt/`).
Teil A sind Vorschläge für das Aussehen, davon darf man für ein besseres Ergebnis abweichen. Teil B ist der Inhalt und muss vollständig sein.
Teil C ist ein geprüfter Lageplan, mit dem man sofort anfangen kann.

![Stimmungsbild Neonstadt](plaene/neonstadt_stimmung.jpg)

Das Bild ist eine schnelle Blender-Skizze nach dem Lageplan. Es zeigt Licht, Farben und Größen; Einzelheiten sollen in der Stadt schöner werden.

## A. Aussehen und Geschichte

**Geschichte:** „Überall leuchten Röhren in Rot, Violett und Rosa – aber die große Tafel auf dem Platz hängt schief.“ Baron Wirrwarr hat das Periodensystem durcheinandergehängt und behauptet, es gebe keine Ordnung.
Am Ende heißt es: „Neonstadt leuchtet wieder – und das Periodensystem hängt richtig!“ Danach poliert der Baron die Spalte der Edelgase.

**Bildidee:** Großstadt in der **Nacht nach dem Regen**: hohe Häuser aus Stein, Ziegeln und Glas, Leuchtröhren, nasser Asphalt, in dem sich alles spiegelt. **Jede Lichtfarbe gehört zu einem echten Element**, die Stadt ist selbst ein Lehrbuch:

| Licht | Farbe | wo |
|---|---|---|
| Neon | rot-orange | Leuchtwerk, Schild „NEON“ |
| Helium | rosa bis gelblich | Archiv, Ballonstand |
| Argon | violett | Turm des Elementariums, Schild „ARGON“ |
| Xenon | bläulich | Café, Elementlabor |
| Natriumdampf | orange-gelb | Laternen der Lichterstraße |
| Lithium, Natrium, Kalium in der Flamme | karminrot, gelb-orange, violett | drei Flammenschalen vor dem Elementlabor |

**Röhren leuchten von Anfang an. Mit jedem Kapitel kommt Licht dazu, das zum Thema passt:**

| Kapitel geschafft | sichtbar in der Stadt |
|---|---|
| am Anfang | Die große Tafel ist dunkel, hängt schief, die Kacheln stecken falsch. Die Lichterstraße ist finster |
| 1 „Die wilden Metalle“ | Natriumlaternen in der ganzen Lichterstraße, farbige Flammenschalen am Elementlabor, die Spalte der Alkalimetalle leuchtet auf der Tafel |
| 2 „Gefährliche Schönheiten“ | Große Reklamen am Leuchtwerk, Saline, Salzberg und Schwimmbad beleuchtet, die Spalten der Halogene und Edelgase leuchten |
| 3 „Ordnung ins Chaos“ | Die Kacheln fliegen an ihren richtigen Platz, die Tafel hängt gerade und strahlt über den Platz |
| 4 „Blick ins Atom“ | Riesiges Atommodell über der Atomschmiede, seine Schalen sind Lichtringe; im Kernlabor blitzt der Leuchtschirm |
| 5 „Schalen und Schätze“ | Die Häuser leuchten in der Reihenfolge des Periodensystems auf, die Handy-Sammelbox am Rohstoffamt leuchtet, Periodix steigt aus der Tafel |

**Orte:** Platz mit Elementarium, großer Tafel und Spiegelbecken · Elementlabor · Archiv · Leuchtwerk · **Elektroladen zum Hineingehen** (Handy-Akku, Glühbirne, Bleistift) · Ballonstand und Drogerie-Stand ·
Lichterstraße mit Läden und Rohstoffamt · Atomschmiede mit Atommodell · Kernlabor (runde Halle mit grünem Leuchtschirm) · Saline und weißer Salzberg mit **Salzhöhle zum Hineingehen** · Schwimmbad · Bushaltestelle (Bodo, Linie 7).
Gebiete der Stoffmon: Neonfeld (im Kern `u`: Neoni, Argoni, Chlori; „Nachts leuchtet hier der Boden“) und Salzhöhle (`k`: Natri, Kali, Bromi). Heli schwebt nach allen 6 gebauten Atomen aus der Atomschmiede, Periodix kommt im Finale aus der Tafel.

**Die große Tafel** zeigt das vollständige Periodensystem: 118 Elemente, 18 Spalten, 7 Perioden, darunter 57 bis 71 und 89 bis 103. Farbe nach Familie. Eine Kachel = ein Bauteil mit eigenem Platz „falsch“ und „richtig“, dazu ein Regler je Spalte;
Symbole gehören in eine einzige Textur, sonst werden es zu viele Zeichenaufrufe.

**Das bringt Funkenstadt mit:** Lichtkreise, die sich im Spiel einschalten lassen (Lampen mit Gruppe in `bau/stadt.py`, fest eingerechnet in `packen.py`, Regler in `src/licht.js`), nasses Pflaster mit Spiegelung (`src/pfuetzen.js`), Kabel, Masten und Leuchtschilder,
Läden zum Hineingehen, Kapitelwechsel (`src/geschichte.js`, `szenen.js`), Kern (`anschluss.js`), Fenster, Foto- und Alltagsorte, Labor. **Neu zu bauen:** Hochhäuser, Tafel, Leuchtröhren als eigenes Material, Atommodell, Salzberg mit Höhle, Schwimmbad, leuchtendes Feld.

**Zum Licht (Vorschlag):**
- In Funkenstadt hat jeder Lichtkreis **eine** Farbe. Hier braucht das eingerechnete Licht Farbe: zwei Farbbilder für den Boden und zwei Farben je Punkt der Häuser, eins für „leuchtet immer“, eins für „kommt später dazu“. Weil die Kapitel in verschiedenen Vierteln spielen, reicht für „später“ ein Regler je Viertel.
- Die Spiegelung in den Pfützen zeigt nur, was gerade im Bild ist. Schilder oberhalb des Bildrands fehlen dort; der eingerechnete Farbschein am Boden gleicht das aus.
- Röhren nicht zu hell machen, sonst werden sie im Bild weiß oder gelb statt farbig. Lieber mittlere Helligkeit und ein weicher Schein darum.

**Freie Vorlagen, die es gibt** (Poly Haven, Namen geprüft und angesehen):
- Boden: `asphalt_02`, `clean_asphalt`, `granite_tile`, `granite_tile_03`, `hexagonal_concrete_paving`, `checkered_pavement_tiles`, `terrazzo_tiles`. Salz: `marble_cliff_05`, `marble_rock_01`.
- Fassaden: `concrete_tile_facade`, `rectangular_facade_tiles`, `rectangular_facade_tiles_02`, `rounded_square_tiled_wall`, `long_white_tiles` (Schwimmbad), `concrete_slab_wall`, `dark_brick_wall`, `blue_metal_plate`.
- Modelle: `modular_urban_apartments_facade`, `modular_factory_facade`, `modular_fire_escape`, `exterior_aircon_unit`, `rollershutter_door`, `rollershutter_window_01`, `metal_trash_can`, `modular_street_seating`, `planter_box_01`, `utility_box_01`, `modular_electric_cables`,
  `mounted_fluorescent_lights`, `flood_lights`, `security_camera_01`, `korean_public_payphone_01`, `outdoor_table_chair_set_01`; für Läden und Labore `Television_01`, `classic_laptop`, `boombox`, `lightbulb_01` (Glühbirne), `circuit_board` (Handy, Rohstoffamt), `CashRegister_01`, `industrial_microscope`.
  Fremde Schriftzüge auf Geräten übermalen.
- Himmel: `qwantani_night_puresky`, `qwantani_moonrise_puresky`.
- Astras Modelle als Vorlage für Form und Farbe: `3d/models/neonstadt_*.glb`, `3d/models/wahrzeichen/neonstadt_*.glb`, `3d/models/alltag/` (`neon`, `helium`, `chlor`, `zahnpasta`, `handy`, `gluehbirne`, `bleistift`, `laterne`, `kochsalz`, `atom`). Für das Elementlabor gibt es keins.

**Labor:** 9 Versuche, jeder mit eigenem Aufbau. So sieht es wirklich aus:
- Natrium schneiden (`messer`): aus dem Petroleum, weich wie kalte Butter, der Schnitt glänzt silbern und wird nach etwa einer Minute matt.
- Natrium in Wasser (`wasser`): schmilzt zur Kugel, flitzt zischend über das Wasser, der Indikator wird pink. Vergleich (`wasser3`): Lithium ruhig, Natrium flitzt, Kalium entzündet sich mit violetter Flamme.
- Flammenfärbung (`flamme`): Lithium karminrot, Natrium gelb-orange, Kalium violett.
- Halogene (`halogen`): im Abzug; Fluor nur als Eintrag in der Tabelle, Chlor gelbgrünes Gas, Brom rotbraune Flüssigkeit mit Dampf, Iod grauschwarze Kristalle. Iod erwärmen (`iod`): violetter Dampf, neue Kristalle am kalten Uhrglas.
- Natrium und Chlor (`nacl`): grell gelbes Leuchten, weißer Rauch, weißes Salz. Edelgase (`roehren`): Hochspannung, jede Röhre in ihrer Farbe; ein Glimmspan erlischt in Argon.
- Rutherford (`gold`): Raum wird dunkel, Strahl auf Goldfolie, Lichtblitze auf dem Schirm. Die meisten Teilchen gehen gerade durch, wenige werden abgelenkt, sehr wenige kommen zurück.

**Wegweiser:** Die Pfeile im Text des Kerns gelten für die alte Karte. Deshalb eigene Texte mit den richtigen Richtungen (so macht es Glutheim in `src/orte.js`).

**Leben und Ton:** Katzen auf den Fensterbänken, Tauben auf den Reklamen, Nachtfalter um die Laternen; leises Surren der Röhren, Tropfen nach dem Regen, ferne Bahn, Plätschern im Schwimmbad.

**Wenn Zeit bleibt:** Das große Atommodell zeigt das Atom, das man gerade in der Atomschmiede baut (Stand im Kern: `UI.ba`).

## B. Inhalt (muss vollständig sein)

Aus dem bisherigen Spiel ausgelesen mit `node 3d/webgpu/bau/inventar.mjs 6`. Mit einem Dateinamen dahinter gibt es alle Texte und Felder als JSON. In Klammern stehen die Kennungen im Kern.

**Thema:** Elemente und das Periodensystem · **Karte bisher:** 64 × 46 Felder · **Truhen:** 3

**Aufträge**
1. „Die wilden Metalle“: Sprich am Elementarium mit Professorin Dima. (`n1_dima`) · Schneide im Elementlabor Natrium. (`n1_schneid`) · Beobachte Alkalimetalle in Wasser (2 Versuche). (`n1_wasser`) · Untersuche die Flammenfärbung. (`n1_flamme`) · Besteh Kayas Alkali-Prüfung. (`n1_boss`)
2. „Gefährliche Schönheiten“: Vergleiche im Elementlabor die Halogene. (`n2_halogen`) · Sieh dir an, wie Natrium und Chlor reagieren. (`n2_salz`) · Bring mit Lichtmeisterin Lumi die Edelgase zum Leuchten. (`n2_edel`) · Schaff Stufe 1 im Familien-Sortierer bei Archivar Ordo. (`n2_sort`) · Ordne bei Lumi zu, wo welches Element im Alltag steckt. (`n2_nutz`)
3. „Ordnung ins Chaos“: Bau mit Ordo das Periodensystem wieder auf. (`n3_pse`) · Sag in Kayas Prognose-Werkstatt 5 Eigenschaften richtig voraus. (`n3_prog`) · Schaff Stufe 2 im Familien-Sortierer: unbekannte Elemente. (`n3_sort`) · Besteh Ordos Periodensystem-Prüfung. (`n3_boss`)
4. „Blick ins Atom“: Wiederhole mit Physikerin Ruth Rutherfords Streuversuch. (`n4_ruth`) · Reise mit Ruth durch die Geschichte der Atommodelle. (`n4_modell`) · Bau in der Atomschmiede alle 6 Atome richtig. (`n4_bau`) · Besteh Niels’ Atom-Prüfung. (`n4_boss`)
5. „Schalen und Schätze“: Verteile in der Schalen-Werkstatt bei Niels die Elektronen von 7 Elementen. (`n5_schalen`) · Bewerte bei Greta knappe Elemente und deinen eigenen Konsum. (`n5_roh`) · Besteh die Elementmeister-Prüfung bei Professorin Dima. (`n5_exam`) · Widerlege Baron Wirrwarr mit Fakten. (`n5_finale`)

**Freiwillig:** ★ Fülle die Elementkartei · ★ Führe alle Versuche im Elementlabor durch · ★ Sag alle 6 Eigenschaften bei Kaya voraus · ★ Fang alle 6 wilden Stoffmon von Neonstadt

**Laborversuche (9):** Natrium schneiden (`schneiden`, Aufbau `messer`, Kap. 1) · Natrium in Wasser (Lehrerversuch) (`natrium_wasser`, Aufbau `wasser`, Kap. 1) · Lithium, Natrium, Kalium im Vergleich (`drei_wasser`, Aufbau `wasser3`, Kap. 1) · Flammenfärbung (`flamme`, Aufbau `flamme`, Kap. 1) · Halogene im Vergleich (im Abzug) (`halogene`, Aufbau `halogen`, Kap. 2) · Iod erwärmen ★ (`iod`, Aufbau `iod`, Kap. 2) · Natrium und Chlor (Lehrerversuch, Video) (`nacl`, Aufbau `nacl`, Kap. 2) · Edelgase in Leuchtröhren (`edelgase`, Aufbau `roehren`, Kap. 2) · Rutherfords Streuversuch (Simulation) (`rutherford`, Aufbau `gold`, Kap. 4)

**Alltagsproben im Labor (4):** Leitet eine Bleistiftmine? · Ballons mit Helium und mit Luft · Eierschale mit Fluorid-Zahnpasta in Essig · Chlorwasser und blaue Tinte (Lehrerversuch)

**Leute** (Figur `3d/models/<id>.glb`): Professorin Dima (`dima`) · Laborchefin Kaya (`kaya`) · Archivar Ordo (`ordo`) · Lichtmeisterin Lumi (`lumi`) · Physikerin Ruth (`ruth`) · Atomschmied Niels (`niels`) · Rohstoffrätin Greta (`greta`) · Baron Wirrwarr (`wirrwarr`) · Nils (`nils`) · Emma (`emma`) · Busfahrer Bodo (`bus6`, Datei `bodo_hafen.glb`) · Glasbläserin Gesa (`tr_n1`) · Salzsieder Sami (`tr_n2`) · Physiker Pavel (`tr_n3`)

**Gebäude im Kern:** `elementarium`, `elementlabor`, `archiv`, `leuchtwerk`, `kernlabor`, `atomschmiede`, `rohstoffamt`, `saline`

**Stoffmon (8):** Natri → Natriax (Alkalimetall, im Gras, `natri`) · Kali → Kalidor (Alkalimetall, im Gras, `kali`) · Bromi → Bromion (Halogen, im Gras, `bromi`) · Chlori → Chlorax (Halogen, im Gras, `chlori`) · Neoni → Neonix (Edelgas, im Gras, `neoni`) · Argoni → Argonaut (Edelgas, im Gras, `argoni`) · Heli → Helion (Edelgas, selten, `heli`) · Periodix → Periodor (Ordnung, selten, `periodix`)

**Alltagsgegenstände (10):** Leuchtreklame (Leuchtwerk) · Heliumballons (Ballonstand auf dem Marktplatz) · Chlor im Schwimmbad (Schwimmbad) · Zahnpasta mit Fluorid (Drogerie-Stand) · Handy-Akku (Elektroladen) · Glühbirne (Elektroladen) · Bleistift (Elektroladen, Schreibwarenecke) · Orange Straßenlaterne (Lichterstraße) · Salzberg an der Saline (Saline) · Periodensystem (Marktplatz)

**Weitere Daten im Kern** (Name, Anzahl): `QS6` 38, `COND6` 12, `KART6` 13, `SORT6` 24

**Stimmen:** 19 Aufnahmen `3d/audio/w6_*.mp3`

## C. Lageplan

![Lageplan](plaene/neonstadt_plan.jpg)

Die Zahlen im Bild zeigen, in welchem Kapitel sich dort etwas verändert. Meter, x = Osten, z = Süden. Haus: Mitte der Front (`cx`,`cz`), Blickrichtung `g` der Front (0 Westen, 90 Süden, 180 Osten, 270 Norden), Breite `b`, Tiefe `t`, also wie in `bau/plan.py` von Funkenstadt.
Vier Achsen gehen vom Platz aus, an jedem Ende steht ein Blickfang: Norden Tafel und Turm, Osten das Atommodell, Westen der weiße Salzberg, Süden die orangen Laternen der Lichterstraße.

```python
PLATZ=(-26,26,-24,24);BECKEN=(-13,13,-16.5,-9.5)       # x0,x1,z0,z1; flaches Spiegelbecken vor der großen Tafel
HAEUSER=[   # h = Höhe. Elektroladen zum Hineingehen, die Tür vom Elementlabor führt in den Laborraum
 dict(n='elementarium',typ='elementarium',cx=0,cz=-24,g=90,b=40,t=22,h=26),dict(n='elementlabor',typ='elementlabor',cx=26,cz=-10,g=0,b=18,t=14,h=16),
 dict(n='archiv',typ='archiv',cx=26,cz=15.5,g=0,b=17,t=13,h=18),dict(n='leuchtwerk',typ='leuchtwerk',cx=-26,cz=-10,g=180,b=18,t=15,h=16),
 dict(n='elektroladen',typ='elektroladen',cx=-26,cz=12,g=180,b=10,t=10,h=14),dict(n='atomschmiede',typ='atomschmiede',cx=74,cz=3,g=0,b=22,t=18,h=14),
 dict(n='kernlabor',typ='kernlabor',cx=62,cz=-38,g=90,b=20,t=16,h=12),dict(n='rohstoffamt',typ='rohstoffamt',cx=7,cz=45,g=0,b=18,t=15,h=24),
 dict(n='saline',typ='saline',cx=-60,cz=-2,g=90,b=18,t=13,h=11),dict(n='s1',typ='hochhaus',cx=-17,cz=24,g=270,b=18,t=12,h=30),dict(n='s2',typ='hochhaus',cx=17,cz=24,g=270,b=18,t=12,h=34),
 dict(n='w0',typ='hochhaus',cx=-26,cz=21,g=180,b=8,t=10,h=24),dict(n='l2',typ='hochhaus',cx=-7,cz=42,g=180,b=12,t=12,h=28),dict(n='l4',typ='hochhaus',cx=-7,cz=63,g=180,b=14,t=12,h=36),
 dict(n='l6',typ='hochhaus',cx=-7,cz=78,g=180,b=16,t=12,h=26),dict(n='l3',typ='hochhaus',cx=7,cz=67,g=0,b=15,t=13,h=30),dict(n='l5',typ='hochhaus',cx=7,cz=81,g=0,b=13,t=13,h=38),
 dict(n='e1',typ='hochhaus',cx=49,cz=-1,g=90,b=14,t=12,h=30),dict(n='e2',typ='hochhaus',cx=64,cz=-1,g=90,b=12,t=12,h=22),dict(n='e3',typ='hochhaus',cx=48,cz=7,g=270,b=14,t=12,h=26),
 dict(n='e4',typ='hochhaus',cx=66,cz=7,g=270,b=12,t=12,h=32),dict(n='w1',typ='hochhaus',cx=-46,cz=7,g=270,b=13,t=11,h=24),dict(n='w2',typ='hochhaus',cx=-61,cz=7,g=270,b=12,t=11,h=18),
 dict(n='nw1',typ='hochhaus',cx=-42,cz=-28,g=90,b=14,t=12,h=36),dict(n='ne1',typ='hochhaus',cx=42,cz=-34,g=90,b=12,t=12,h=40),dict(n='nw2',typ='hochhaus',cx=-60,cz=-30,g=90,b=14,t=12,h=26),
]
TAFEL=dict(x=0,z=-24,b=32,y0=7.5,y1=24.5)                  # an der Front des Elementariums über dem Eingang; der Turm dahinter: x -8 bis 8, z -46 bis -32, etwa 60 m hoch
FLAMMEN=[(23.4,-17,'Li'),(23.4,-10,'Na'),(23.4,-3,'K')]    # Flammenschalen vor dem Elementlabor
ATOM=dict(x=83,z=3,r=9,y=24)                             # Atommodell über der Atomschmiede
NEBEN=[   # Nachbarhäuser ohne Aufgabe: x0,x1,z0,z1,Höhe
 (-72,-57,-73,-58,38),(-54,-39,-73,-58,54),(-36,-22,-73,-58,36),(-18,-2,-73,-58,37),(0,15,-73,-58,52),(18,32,-73,-58,50),(36,50,-73,-58,35),(-92,-78,-101,-83,67),(-72,-57,-101,-83,44),
 (-52,-38,-101,-83,45),(-32,-16,-101,-83,67),(-12,2,-101,-83,76),(8,22,-101,-83,54),(28,44,-101,-83,80),(48,64,-101,-83,43),(68,84,-101,-83,77),(88,103,-101,-83,43),(-112,-98,-128,-110,52),
 (-92,-76,-128,-110,58),(-72,-57,-128,-110,76),(-52,-38,-128,-110,84),(-32,-18,-128,-110,86),(-12,3,-128,-110,85),(8,24,-128,-110,61),(28,42,-128,-110,87),(48,64,-128,-110,90),
 (68,82,-128,-110,73),(88,102,-128,-110,85),(108,124,-128,-110,54),(-124,-108,104,118,21),(-106,-90,104,118,26),(-88,-73,104,118,41),(-70,-54,104,118,33),(-52,-37,104,118,34),
 (-34,-18,104,118,34),(-16,-1,104,118,29),(2,16,104,118,25),(20,36,104,118,27),(38,52,104,118,38),(56,71,104,118,36),(74,89,104,118,30),(92,108,104,118,34),(110,125,104,118,39),
 (-124,-110,76,89,17),(-106,-90,76,89,22),(-88,-74,76,89,28),(52,67,76,89,22),(70,85,76,89,31),(88,102,76,89,20),(106,122,76,89,28),(104,120,-74,-59,45),(104,120,-52,-37,46),
 (104,120,-8,7,55),(104,120,10,25,53),(104,120,28,43,28),(104,120,46,61,29),(-122,-108,-64,-49,24),(-104,-90,-64,-49,31),(-86,-72,-64,-49,38),(-122,-108,36,51,37),(-104,-90,36,51,18),
 (-86,-72,30,45,17),(-122,-108,55,70,39),(-104,-90,55,70,38),(-86,-72,52,67,25),
]
STRASSEN=[   # halbe Breite, Mittellinie. Die erste ist die Lichterstraße: Laternen bei x -5.6 und 5.6, alle 9 m
 (7,[(0,24),(0,92)]),(4,[(26,3),(74,3)]),(4,[(-26,3),(-76,3)]),(5.5,[(-140,97),(0,97),(140,97)]),(2.4,[(-23.4,-22),(-23.4,-50),(23.4,-50),(23.4,-22)]),
 (1.9,[(24,-29.5),(52,-29),(69,-25),(72,-17),(72,-1)]),(2.4,[(-24,-24.5),(-46,-23),(-46,0)]),
]
WEGE=[
 (2,[(-7,52),(-27,52)]),(2,[(7,57.2),(22,57),(34,54)]),(1.8,[(57.5,7),(57.5,20),(58,32)]),(1.5,[(-29,66),(-29,92)]),(1.5,[(84,50),(95,32),(96.5,-8),(100,-19)]),(1.6,[(62,-29),(62,-37)]),
 (1.5,[(46,72),(36,84),(30,93)]),
]
GRAS=dict(u=(58,51,27,19),k=(-96,-1,14,10));SALZBERG=dict(x=-98,z=-1,r=24,h=19)   # Gebiete: Mitte, Halbachsen (u = Neonfeld, k = Salzhöhle im Salzberg, Eingang um (-74,2))
SCHWIMMBAD=(-64,-26,43,70);POOL=(-57,-32,50,62)
LEUTE=dict(dima=(0,-21),kaya=(23,-10),ordo=(23,15.5),lumi=(-23,-10),ruth=(62,-35),niels=(71,1),greta=(4,45),wirrwarr=(-8,-6),nils=(5,4),emma=(-28,49),bus=(13,91.5),tr_n1=(-37,-21),tr_n2=(-68,0),tr_n3=(36,49))
ALLTAG=dict(neon=(-22.5,-3),helium=(-13,11),chlor=(-30,57),zahnpasta=(13,11),handy=(-29,9),gluehbirne=(-29,12),bleistift=(-33,15),laterne=(-5.6,57),kochsalz=(-74,8),atom=(0,-7.5))
TRUHEN=[(-70,-44),(100,-20),(-60,74)];HALTESTELLE=(12,90);START=(3,88)
```

**Geprüft:** Alle Gebäude, Leute und Alltagsgegenstände aus Teil B haben einen Platz, nichts überschneidet sich, kein Weg führt durch ein Haus. Vom Platz läuft man höchstens 22 Sekunden zu jedem Ziel (bei 5 m je Sekunde).
