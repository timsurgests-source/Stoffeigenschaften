# Kristalltal (Welt 7) – Blatt zum Auftrag

Erst den gemeinsamen Teil lesen: `3d/webgpu/AUFTRAG_NEUE_STADT.md`. Gearbeitet wird nur in `3d/webgpu-kristalltal/`. **Vorlage ist das fertige Erzberg** (`3d/webgpu-erzberg/`).
Teil A sind Vorschläge für das Aussehen, davon darf man für ein besseres Ergebnis abweichen. Teil B ist der Inhalt und muss vollständig sein.
Teil C ist ein geprüfter Lageplan, mit dem man sofort anfangen kann.

![Stimmungsbild Kristalltal](plaene/kristalltal_stimmung.jpg)

Das Bild ist eine schnelle Blender-Skizze nach dem Lageplan. Es zeigt Licht, Farben und Größen; Einzelheiten sollen in der Stadt schöner werden.

## A. Aussehen und Geschichte

**Geschichte:** „Der Bus hält in Kristalltal. Die Felsen glitzern weiß und rosa, und aus dem Siedehaus steigt Dampf auf.“ Salzmeisterin Halina erklärt: Seit Jahrhunderten gewinnt man hier Salz, aus dem Berg und aus der Sole
(Salzwasser). Marktschreier Salvatore verkauft „Wundersalz“ und behauptet, Salz sei ein Gemisch, das mal so und mal so zusammengesetzt ist, und je mehr man davon isst, desto gesünder.
Am Ende widerlegt man ihn mit Fakten, und er verkauft ehrliches Iodsalz in kleinen Tüten.

**Bildidee:** Alte Salzstadt wie Hallstatt an einem **klaren Frostmorgen**, zwischen Bergsee (Süden) und Salzberg (Norden): unten Stein und Putz, oben dunkles Holz mit Balkonen, dicke Schneedächer, Eiszapfen, warme Fenster,
dahinter Fels in weißen, rosa und grauen Bändern. Blau im Schatten, Gold und Rosa in der Sonne. Es ist die einzige Stadt mit Schnee, und die Luft ist klar statt neblig wie in Erzberg.

**Mit jedem Kapitel sinkt die Sonnengrenze ein Stück den Berg herunter, und das Tal erwacht:**

| Kapitel geschafft | sichtbar in der Stadt |
|---|---|
| am Anfang | Nur Gipfel und Turmspitze leuchten rosa, die Stadt liegt im blauen Schatten. Das Siedehaus dampft schon ein wenig, die Gruben sind dunkel, das Gradierwerk ist trocken und vereist, auf dem Markt steht ein leerer Sockel, Salvatore ruft „Wundersalz!“ |
| 1 „Kristalle im Berg“ | Die **Grubenlampen** gehen an, Stollen und Bergwerk glitzern, die erste Lore mit rosa Steinsalz rollt heraus, im Salzlabor brennt Licht |
| 2 „Die Ionenschmiede“ | Die Esse glüht, Funken in Violett und Grün, auf dem Sockel schwebt das erste **Ionenpaar** |
| 3 „Das Ionengitter“ | Das große **Ionengitter** auf dem Markt wächst Schicht für Schicht zum Würfel und dreht sich langsam, im Gitterwerk leuchten die Modelle |
| 4 „Waage und Sole“ | Die **Sole fließt**: Holzleitung, Gradierwerk rieselt, das Solebecken füllt sich und dampft, das Siedehaus steht unter vollem Dampf, die große Waage pendelt ins Gleichgewicht |
| 5 „Salz im Alltag“ | Die Hauptstraße ist geräumt und sparsam gestreut, die **Sonne erreicht den Markt** und der Schnee funkelt, Halitor steigt aus der Salzkaverne auf, Salvatores Stand verkauft Iodsalz. Abends Lichterfest auf dem Eis |

Technisch ist die Sonnengrenze **ein** Regler wie der Nebel (`DUNST`) in Erzberg: eine Höhe, über der das Sonnenlicht zählt, nach Westen und Norden leicht fallend, mit weichem Rand. Ab der Höhe färbt auch das Himmelslicht wärmer.

**Der Salzberg als Rundweg** (das Besondere dieser Stadt): Markt → Treppe zwischen Turm und Salzlabor → oberer Stollen → **Bergwerk** (rosa Steinsalz, Loren, Grubenlampen; Katio, Anio, Gitti) →
**Bergmannsrutsche** aus Holz, 5 m hinab → **Salzkaverne** (mannshohe Würfelkristalle, unterirdischer Solesee; Würfli, Solix, Streuli) → unterer Stollen → zurück zum Markt. Beide Hallen sind auch einzeln zu Fuß erreichbar.

**Die Kette der Sole** (man kann ihr nachlaufen): Salzkaverne → hölzerne Soleleitung am Hang → Gradierwerk (50 m lang, Durchgang in der Mitte) → Solebecken und Siedehaus → Salzladen.

**Orte:** Marktplatz mit Ionengitter und Salvatores Stand · Salinenturm mit Uhr, Glocke und Salzkristall auf der Spitze · Salzlabor · Ionenschmiede mit offener Esse · Siedehaus mit großer Pfanne und Dampffirst · Waagehaus mit großer Balkenwaage ·
Gitterwerk mit Gittermodellen · **Salzladen zum Hineingehen** (Mineralwasser, Salzkristalle, Kochecke) · Praxis mit Rettungswagen · Kurpark mit Gradierwerk und Solebecken · Bernds Hof mit Silo, Kühen und Leckstein, verschneites Feld ·
Hauptstraße hinunter zur Seestraße, Bushaltestelle (Bodo, Linie 7), Steg, Bootshäuser, Eisbahn mit Schild „Eisfläche freigegeben“ · Soleleitungsweg am Hang · Aussichtskanzel mit Truhe und Blick über Dächer und See.
Gebiete der Stoffmon: Salzkaverne (im Kern `z`: Würfli, Solix, Streuli) und Bergwerk (`k`: Katio, Anio, Gitti). Leiti springt aus Gittas Ionengitter, sobald alle 6 Formel-Puzzles gelöst sind, Halitor kommt im Finale „aus der tiefsten Salzkaverne“.

**Das bringt Erzberg mit:** Bergland mit Höhen und Fernsicht (`bau/gelaende.py`, `kulisse.py`), Stollen und Kessel mit zwei Böden übereinander (`h.npy`, `h_bild.npy`, `loch.npy`), Loren und Grubenlampen, Wasserfall und Wasser, Wald, begehbarer Laden,
Licht und Bauteile, die je Kapitel umschalten (`vor_k…`, `nach_k…`), ein Regler für die ganze Stadt je Kapitel, Versuch im Freien (`hof` in `src/versuche.js`), Kern, Fenster, Alltagsfunde, Labor, alle Prüfungen.
Dazu gibt es in Neonstadt schon eine **Salzhöhle zum Hineingehen** (`3d/webgpu-neonstadt/bau/plan.py`: `SALZBERG`, `HOEHLE`; Salzkristalle statt Gras, Oberfläche „salz“ aus `snow_02`), davon darf man abschauen.
**Neu zu bauen:** Schnee auf Dächern, Ästen und Wegen, Eiszapfen, Salzkristalle, Kaverne mit Solesee, Rutsche, Gradierwerk mit rieselndem Wasser, Ionengitter, halb zugefrorener See mit Eisbahn, Sonnengrenze, Atemwolken, Glitzern in der Luft.

**Freie Vorlagen, die es gibt** (Poly Haven, Namen geprüft und angesehen):
- Schnee: `snow_02` (glatte Decke), `snow_01` (Decke mit Riefen), `snow_03` (Schnee auf Gras, fleckig), `snow_04` (verschneite Ackerfurchen, für Bernds Feld), `snow_05` (Reifenspuren), `snow_floor` (festgetreten), `snow_field_aerial` (Fernsicht), `asphalt_snow`.
  Auf dem Markt sah in der Skizze Schnee ohne Bild am saubersten aus: fast weiß, weiche Wellen, feines Korn.
- Fels und Pflaster: `rock_face_03`, `rock_wall_10`, `cobblestone_floor_04`. Die weißen und rosa Bänder kommen als Farbe nach der Höhe dazu, mit etwas Rauschen.
- Häuser: `wood_trunk_wall` (dunkle Balken), `beam_wall_01` (helle Rundbalken), `weathered_plank_siding`, `roof_planks`, `grey_roof_01` (Holzschindeln), `wood_shutter`, `white_rough_plaster`. Reisig am Gradierwerk: `reed_roof_03` oder `dry_branches_medium_01`.
- Bäume als Vorbild: `fir_tree_01`, `pine_tree_01`, `fir_sapling_medium` (viel zu schwer, nur für die Zweigbilder), `dead_tree_trunk_02`. Kleinkram: `wooden_bucket_02`, `wooden_barrels_01`, `wooden_crate_01`.
- Himmel: `stierberg_sunrise` (tiefe Sonne über Schnee), `horn-koppe_snow` und `snowy_field` (klar blau über Schnee), `winter_lake_01`, `qwantani_sunrise_puresky`, `snow_field_puresky` (grau).
- Eiszapfen, Salzkristalle und verschneite Bäume gibt es nicht, die baut man in Blender. Verschneiter Baum: Zweige nach oben hin weiß färben.
- Astras Modelle als Vorlage für Form und Farbe: `3d/models/kristalltal_*.glb`, `salzlabor.glb`, `3d/models/wahrzeichen/kristalltal_*.glb`, `3d/models/umgebung/kristallfelsen_kristalltal.glb`, `nadelbaum_schnee.glb`,
  `3d/models/tiere/schneehase.glb`, `kuh.glb`, `3d/models/alltag/` (`etikett`, `kristall`, `schmelz`, `streu`, `stollen`, `gradier`, `infusion`, `leckstein`, `leitet`, `duenger`, `tropfstein`).

**Labor:** 8 Versuche mit 8 Aufbauten. Der Verlauf steckt in der Zeichenfunktion `saltScene(e,p)`. So sieht es wirklich aus:
- Lupe (`lupe`): Kochsalz und Kaliumchlorid sind kleine **Würfel** mit glatten Flächen. Zerbrochene Kristalle ergeben wieder kleine Würfel und Quader.
- Leitfähigkeit (`leit`): vier Bechergläser mit zwei Stäben und Lampe. Festes Salz: aus. Destilliertes Wasser: aus. **Salzlösung: an.** Zuckerlösung: aus.
- Salzschmelze (`schmelze`): Tiegel glüht bei 801 °C orange, die Schmelze ist klar wie Wasser, erst dann leuchtet die Lampe. Lehrerversuch, unter dem Abzug.
- Natrium und Chlor (`nacl`): gelbgrünes Chlor im Standzylinder, Natrium brennt grell gelb, weißer Rauch und ein weißer Belag aus Kochsalz am Glas. Nur als Video.
- Hammer-Test (`hammer`): Der Salzkristall splittert in glatte Stücke, das Kupferblech wird nur flach. Danach schiebt sich im Modell eine Schicht um einen Platz weiter: gleiche Ladungen liegen übereinander und stoßen sich ab.
- Magnesium auf der Waage (`mgwaage`): brennt grell weiß, übrig bleibt weißes Pulver. Anzeige 0,24 g → 0,40 g.
- Meerwasser eindampfen (`eindampf`): 100 g in der Schale, das Wasser verdampft, zum Schluss spritzt es, übrig bleiben 3,5 g weiße Kruste.
- Salz auf Eis (`eis`): zwei Eiswürfel bei −5 °C. Der mit Salz wird nass und schmilzt, der andere bleibt.

Fünf Versuche startet das Spiel auch direkt bei den Leuten: `nacl7` bei Ina, `hammer` bei Gitta, `mgwaage` bei Konrad, `eindampf` bei Sola, `streusalz` bei Bernd. Schön wäre, wenn mindestens zwei davon dort ablaufen
(so wie das Thermit in Erzberg im Freien): **Eindampfen im Siedehaus** und **Salz auf Eis auf Bernds Hof**.

**Fachlich aufpassen:**
- Feste Salze leiten den Strom nicht, ihre Schmelze und ihre Lösung schon: Die Ionen müssen sich bewegen können.
- Im Kochsalzgitter ist Na⁺ **kleiner** als Cl⁻, jedes Ion hat 6 Nachbarn der anderen Sorte. Es gibt keine einzelnen „NaCl-Teilchen“. Farben wie im Wahrzeichen: Na⁺ violett und klein, Cl⁻ grün und groß.
- Magnesium wird beim Verbrennen schwerer, weil Sauerstoff dazukommt. Der Tiegel braucht einen Deckel mit Spalt, sonst geht Rauch verloren und die Waage zeigt zu wenig.
- Salz senkt die Schmelztemperatur von Eis. Streusalz schadet Bäumen und Boden, deshalb sparsam: Auf der Hauptstraße liegt vor allem Splitt.
- Der See (Süßwasser) friert zu, das Solebecken nicht. Am Gradierwerk verdampft Wasser im Wind, die Sole wird dadurch stärker; auf dem Reisig setzt sich heller Dornstein ab.
- Rosa Steinsalz ist nicht gesünder. Die Farbe kommt von Spuren aus Eisenverbindungen.

**Wegweiser:** Die Pfeile im Text des Kerns gelten für die alte Karte. Vorschlag für den Markt (vorher am Bau prüfen): „Kristalltal · ↑ Salinenturm, Salzlabor, Bergwerk · ↖ Salzkaverne · ← Ionenschmiede, Siedehaus, Gradierwerk · → Waagehaus, Gitterwerk, Bernds Hof · ↓ Praxis, See und Bus“.
Haltestelle: „Bushaltestelle · Linie 7 nach Kolbenhausen, Salzhafen, Funkenstadt, Glutheim, Erzberg und Neonstadt“. Stollen: „Salzkaverne · Hier glitzern die Wände vor lauter Kristallen. Vorsicht: wilde Stoffmon!“

**Leben und Ton:** Schneehasen, Gämsen am Hang, Dohlen am Turm, Enten auf dem offenen Wasser, Kühe am Leckstein. Atemwolken bei Leuten und Held, Schnee rutscht vom Dach, Eiszapfen tropfen, Kinder auf dem Eis.
Knirschende Schritte im Schnee, Glocke, Rieseln am Gradierwerk, Zischen der Siedepfanne, Hall und Tropfen in der Kaverne, Loren, Knacken im Eis.
**Vier Tageszeiten:** Frostmorgen, Glitzermittag, Alpenglühen, Winternacht mit warmen Fenstern.

**Wenn Zeit bleibt:** Schlittschuhlaufen auf der Eisbahn · im Gitterwerk ein Gittermodell zum Drehen · die Rutsche auch mit Punktzahl für Tempo.

## B. Inhalt (muss vollständig sein)

Aus dem bisherigen Spiel ausgelesen mit `node 3d/webgpu/bau/inventar.mjs 7`. Mit einem Dateinamen dahinter gibt es alle Texte und Felder als JSON. In Klammern stehen die Kennungen im Kern.

**Thema:** Salze und Ionen · **Karte bisher:** 64 × 46 Felder · **Truhen:** 3

**Aufträge**
1. „Kristalle im Berg“: Sprich am Salinenturm mit Salzmeisterin Halina. (`k1_halina`) · Betrachte im Salzlabor Salzkristalle unter der Lupe. (`k1_kristall`) · Prüfe, wann Salze den Strom leiten (2 Versuche). (`k1_leit`) · Schaff Stufe 1 im Stoff-Sortierer bei Kris. (`k1_sort`) · Besteh Kris’ Salz-Prüfung. (`k1_boss`)
2. „Die Ionenschmiede“: Schmiede bei Ina alle 8 Ionen. (`k2_ionen`) · Sieh dir die Salzbildung aus Natrium und Chlor an. (`k2_nacl`) · Verfolge in Inas Energie-Werkstatt zwei Salzbildungen. (`k2_energie`) · Besteh Inas Ionen-Prüfung. (`k2_boss`)
3. „Das Ionengitter“: Mach mit Gitta den Hammer-Test. (`k3_hammer`) · Löse alle 6 Formel-Puzzles bei Gitta. (`k3_formel`) · Gleiche in der Gleichungs-Werkstatt alle 5 Gleichungen aus. (`k3_gleich`) · Schaff Stufe 2 im Stoff-Sortierer: unbekannte Stoffe. (`k3_sort`) · Besteh Gittas Gitter-Prüfung. (`k3_boss`)
4. „Waage und Sole“: Verbrenne mit Konrad Magnesium auf der Waage. (`k4_waage`) · Leite beim Verhältnis-Detektiv 3 Verhältnisformeln her. (`k4_verh`) · Dampfe mit Sola Meerwasser ein. (`k4_eindampf`) · Bestimme im Gehalts-Labor 4 Salzgehalte. (`k4_gehalt`) · Besteh Solas Siede-Prüfung. (`k4_boss`)
5. „Salz im Alltag“: Mach mit Dr. Mina den Etiketten-Check (3 Produkte). (`k5_etikett`) · Bewerte bei Bernd Salze im Alltag und deine eigenen Entscheidungen. (`k5_rat`) · Besteh die Salzmeister-Prüfung bei Halina. (`k5_exam`) · Widerlege Marktschreier Salvatore mit Fakten. (`k5_finale`)

**Freiwillig:** ★ Fülle die Salzkartei · ★ Führe alle Versuche im Salzlabor durch · ★ Bestimme alle 4 Salzgehalte bei Sola · ★ Fang alle 6 wilden Stoffmon von Kristalltal

**Laborversuche (8):** Salzkristalle unter der Lupe (`kristalle`, Aufbau `lupe`, Kap. 1) · Leiten Salze den Strom? (`leitfest`, Aufbau `leit`, Kap. 1) · Salzschmelze (Lehrerversuch) (`schmelze`, Aufbau `schmelze`, Kap. 1) · Natrium und Chlor: die Salzbildung (Video) (`nacl7`, Aufbau `nacl`, Kap. 2) · Der Hammer-Test (`hammer`, Aufbau `hammer`, Kap. 3) · Magnesium verbrennt auf der Waage (`mgwaage`, Aufbau `mgwaage`, Kap. 4) · Meerwasser eindampfen (`eindampf`, Aufbau `eindampf`, Kap. 4) · Salz auf Eis ★ (`streusalz`, Aufbau `eis`, Kap. 5)

**Alltagsproben im Labor (4):** Mineralwasser und destilliertes Wasser eindampfen · Salzkristalle züchten · Leitfähigkeit: drei Wasserproben · Dünger in der Flamme

**Leute** (Figur `3d/models/<id>.glb`): Salzmeisterin Halina (`halina`) · Kristallforscherin Kris (`kris`) · Ionenschmiedin Ina (`ina`) · Gitterbauerin Gitta (`gitta`) · Wiegemeister Konrad (`konrad`) · Siedemeisterin Sola (`sola`) · Ärztin Dr. Mina (`mina`) · Landwirt Bernd (`bernd`) · Marktschreier Salvatore (`salvatore`) · Lotta (`lotta`) · Jonas (`jonas`) · Busfahrer Bodo (`bus7`, Datei `bodo_hafen.glb`) · Bergfrau Berit (`tr_i1`) · Elektriker Emil (`tr_i2`) · Streumeister Sören (`tr_i3`)

**Gebäude im Kern:** `salinenturm`, `salzlabor`, `ionenschmiede`, `gitterwerk`, `waagehaus`, `siedehaus`, `praxis`, `hof`

**Stoffmon (8):** Würfli → Würfelix (Salzkristall, im Gras, `wuerfli`) · Solix → Solimar (Sole, im Gras, `solix`) · Streuli → Streumax (Streusalz, im Gras, `streuli`) · Katio → Kationix (Kation, im Gras, `katio`) · Anio → Anionix (Anion, im Gras, `anio`) · Gitti → Gittaron (Ionengitter, im Gras, `gitti`) · Leiti → Leitron (Leitfähigkeit, selten, `leiti`) · Halitor → Halitron (Steinsalz, selten, `halitor`)

**Alltagsgegenstände (10):** Mineralwasser (Salzladen) · Salzkristalle (Salzladen) · Salz in der Pfanne (Salzladen, Kochecke) · Streufahrzeug (Hauptstraße) · Steinsalz-Stollen (Salzberg) · Gradierwerk (Kurpark) · Infusion (Praxis) · Leckstein (Bernds Hof) · Leitfähigkeits-Versuch (Siedehaus) · Dünger (Bernds Feld)

**Weitere Daten im Kern** (Name, Anzahl): `QS7` 26, `RAT7` 9, `COND7` 9, `KART7` 13, `SORT7` 20

**Stimmen:** 21 Aufnahmen `3d/audio/w7_*.mp3`

**Namen im Kern für die Umstellung von Erzberg** (Weltnummer 5 → 7): `EXPS7`, `UI.l7`, `#l7-svg`, Fenster `lab7`, `c7Flush`, `c7Ch`, `CH7`, `TASKS7`, `c7Done`, `KART7`, `kart7Count`, `SP7`, `caughtC7`, `S.c7.medal`; das Finale endet mit `ACT.svEnd` und öffnet `c7end`.
Hohes Gras: `z` und `k` statt `o` und `k`. Zu `HOFEN5` (Hochofen-Aufgabe) gibt es kein Gegenstück, `src/modellofen.js` entfällt.

**Erster Schritt, schon ausprobiert:** Diese Namen in `src/ablauf.js`, `labor.js` und `stand.js` umstellen und **im selben Zug** in `src/orte.js` die Liste `LEUTE` (Kennungen von oben). Der Kern kennt nur die Leute seiner Welt, sonst bricht das Laden ab.
Solange die eigenen Figuren fehlen, hilft `figur:'mira'` bei den Leuten und `MON=[]`. Danach startet die Kopie sofort mit „Kapitel 1 · Kristalle im Berg“. Die richtigen Figuren baut `bau/neu.sh … figuren` (Listen `L`, `K` und `G` oben in der Datei).

## C. Lageplan

![Lageplan](plaene/kristalltal_plan.jpg)

Die Zahlen im Bild zeigen, in welchem Kapitel sich dort etwas verändert. Meter, x = Osten, z = Süden. Haus: Mitte der Front (`fx`,`fz`), Blickrichtung `g` der Front (0 Westen, 90 Süden, 180 Osten, 270 Norden), Breite `b`, Tiefe `t`, also wie in `bau/plan.py` von Erzberg.

```python
MARKT=(-23,23,-20,20)          # x0,x1,z0,z1
HAEUSER=[   # salzladen zum Hineingehen, die Tür vom salzlabor führt in den Laborraum; salzamt = Nachbarhaus am Turm, hofhaus = Bernds Wohnhaus, b1 bis b3 = Bootshäuser, alle übrigen mit Buchstabe und Zahl = Wohnhäuser
 dict(n='salinenturm',fx=0,fz=-20,g=90,b=13,t=13),dict(n='salzlabor',fx=17.5,fz=-20,g=90,b=16,t=13),dict(n='salzamt',fx=-15,fz=-20,g=90,b=13,t=12),
 dict(n='ionenschmiede',fx=-23,fz=-10,g=180,b=15,t=14),dict(n='siedehaus',fx=-23,fz=15,g=180,b=17,t=20),dict(n='waagehaus',fx=23,fz=-9,g=0,b=12,t=11),
 dict(n='gitterwerk',fx=23,fz=13,g=0,b=14,t=13),dict(n='salzladen',fx=12.5,fz=20,g=270,b=11,t=10),dict(n='s1',fx=-12.5,fz=20,g=270,b=12,t=11),dict(n='praxis',fx=8,fz=43,g=0,b=14,t=12),
 dict(n='hof',fx=72,fz=26,g=270,b=20,t=14),dict(n='hofhaus',fx=61,fz=18,g=180,b=12,t=10),dict(n='n1',fx=-4.6,fz=39.5,g=180,b=11,t=9),dict(n='n2',fx=-4.6,fz=52,g=180,b=11,t=9),
 dict(n='n3',fx=-4.6,fz=64.5,g=180,b=10,t=9),dict(n='n4',fx=4.6,fz=58.5,g=0,b=11,t=9),dict(n='n5',fx=4.6,fz=70.1,g=0,b=9,t=9),dict(n='w1',fx=-45,fz=-2.6,g=90,b=11,t=9),
 dict(n='w2',fx=-49.6,fz=6.8,g=270,b=9,t=9),dict(n='e1',fx=42,fz=-2.6,g=90,b=11,t=9),dict(n='e2',fx=55,fz=-2.6,g=90,b=11,t=9),dict(n='e3',fx=68,fz=-2.6,g=90,b=10,t=9),
 dict(n='e4',fx=44,fz=5.8,g=270,b=11,t=9),dict(n='m1',fx=-24,fz=75,g=90,b=11,t=9),dict(n='m2',fx=-38,fz=75.4,g=90,b=11,t=9),dict(n='m3',fx=-62,fz=76,g=90,b=11,t=9),
 dict(n='m4',fx=27,fz=75,g=90,b=11,t=9),dict(n='m5',fx=40.5,fz=75.2,g=90,b=11,t=9),dict(n='b1',fx=34,fz=99,g=90,b=7,t=9),dict(n='b2',fx=43,fz=99,g=90,b=7,t=9),
 dict(n='b3',fx=52,fz=99,g=90,b=7,t=9),
]
GITTER=(0,2,3);STAND=(-11,5.5)      # Sockel mit dem Ionengitter: Mitte, Halbmesser; Salvatores Stand. Der Salinenturm ist 30 m hoch
RUND=[('silo',81.4,20.4,2.4,12),('kamin',-41,27,1.2,17)]     # Name, x, z, Halbmesser, Höhe: Silo auf Bernds Hof, Kamin vom Siedehaus
STRASSEN=[   # halbe Breite, Mittellinie. Hauptstraße, Seestraße, Weststraße, Oststraße
 (3.2,[(0,20),(0,79)]),(3.5,[(-140,84),(-70,81),(0,79),(60,81),(140,87)]),(2.5,[(-23,2),(-58,2)]),(2.6,[(23,1.5),(60,2),(94,5),(108,16),(112,40),(106,66),(93,83)]),
]
WEGE=[   # die ersten vier führen in den Berg: Treppe zum oberen Stollen, Weg zum unteren, Treppe zur Kanzel, Querweg
 (1.2,[(8,-19),(8,-34),(8,-57)]),(1.6,[(-22.4,-19),(-26,-26),(-36,-40),(-46,-50),(-46,-57)]),(1.3,[(24.4,-17.6),(32,-25),(42,-33),(50,-43),(46,-54)]),(1.3,[(8,-50),(-14,-46),(-34,-41)]),
 (1.5,[(-58,2),(-70,2)]),(1.3,[(-70,2),(-76,-9),(-88,-9),(-98,3),(-88,15),(-76,15),(-70,2)]),(1.2,[(-56.6,4),(-56.6,26),(-46,42),(-31,57),(-31,79)]),
 (1.2,[(-56.4,0),(-56,-22),(-46,-48)]),(1.5,[(-12,82),(-18,90),(-25,96.6)]),(1.5,[(20,82),(29,88),(60,88.4)]),(3,[(70,4),(70,22.4)]),(1.2,[(86.6,8),(86.6,30),(85,43)]),
]
SALZBERG=dict(bergwerk=(10,-89,19,13),kaverne=(-46,-92,22,16),oben=[(8,-57),(8,-77)],unten=[(-46,-57),(-46,-77)],rutsche=[(-7,-91),(-26,-93)])
         # Hallen: Mitte, Halbachsen (Bergwerk = Gebiet k, Kaverne = Gebiet z). oben, unten = Stollen von der Bergwand bis in die Halle
KANZEL=(46,-56)
GRADIERWERK=(-65,-58.6,-22,28);BECKEN=(-85,3,9.5,6.5)     # x0,x1,z0,z1 mit Durchgang bei z 2; Solebecken: Mitte, Halbachsen
SOLELEITUNG=[[(-49,-58),(-54,-42),(-61.8,-22)],[(-61.8,28),(-58,32),(-46,32),(-40,23.5)]]     # Kaverne → Gradierwerk → Siedehaus
SEE=dict(ufer=[(-150,99),(-110,96),(-80,100),(-56,95),(-34,97.5),(-14,97),(6,93.5),(26,95.5),(46,94),(66,97),(92,95),(120,99),(150,97)],
         steg=(8,92,112),eisbahn=(-33,105.4,22,10))     # Wasser südlich vom Ufer; Steg: x, z von, z bis; Eisbahn: Mitte, Halbachsen
FELD=(52,98,46,72);WEIDE=(90,104,18,38)
LEUTE=dict(halina=(0,-17),kris=(17.5,-17.4),ina=(-20.4,-10),gitta=(20.4,13),konrad=(20.4,-9),sola=(-20.4,15),mina=(6.6,46),bernd=(66.6,23),salvatore=(-9,5.5),lotta=(6.4,17.2),jonas=(-20.5,92),
  bus=(13.6,83.6),tr_i1=(11,-54),tr_i2=(-53,-27),tr_i3=(88,9.6))
ALLTAG=dict(etikett=(9.4,23.4),kristall=(15.6,23.4),schmelz=(15,27.4),streu=(5.4,32.8),stollen=(4.8,-55.4),gradier=(-57.6,10),infusion=(5.4,38.6),leckstein=(88.8,26),leitet=(-21.8,20.4),
  duenger=(80,45))
TRUHEN=[(-62,-96),(48,-57),(61.5,91.6)];HALTESTELLE=(10,84.6);START=(4.5,76)
HOEHEN=dict(markt=10,hauptstrasse=(10,5),seestrasse=5,see=2.2,weststrasse=(10,9),kurpark=9,oststrasse=(10,9),hof=9,weide=9,feld=(9,6),stollen_oben=17,bergwerk=17,stollen_unten=12,kaverne=12,kanzel=24)     # (Anfang, Ende)
```

**Geprüft:** Alle Gebäude, Leute und Alltagsgegenstände aus Teil B haben einen Platz, nichts überschneidet sich, kein Weg führt durch ein Haus. Vom Markt läuft man höchstens 26 Sekunden zu jedem Ziel (bei 5 m je Sekunde).
Die Höhen sind ein Vorschlag und noch nicht am Gelände geprüft.
**Blicke:** Norden: Salinenturm vor dem Salzberg, morgens von vorn beleuchtet. Westen: Weststraße genau auf das Turmtor in der Mitte des Gradierwerks. Süden: die Hauptstraße hinunter über den See ins Gegenlicht. Wer mit dem Bus kommt, geht auf den Turm zu.
