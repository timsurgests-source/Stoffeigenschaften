# Glutheim (Welt 4) – Blatt zum Auftrag

Erst den gemeinsamen Teil lesen: `3d/webgpu/AUFTRAG_NEUE_STADT.md`. Gearbeitet wird nur in `3d/webgpu-glutheim/`.
Teil A sind Vorschläge für das Aussehen, davon darf man für ein besseres Ergebnis abweichen. Teil B ist der Inhalt und muss vollständig sein.

## A. Aussehen und Geschichte

**Geschichte:** Glutheim liegt am Fuß des Glutbergs, eines **erloschenen** Vulkans. Feuer gehört hier zum Alltag, darum braucht Brandmeisterin Feo Leute, die Feuer verstehen.
Dr. Phlogo zieht durch die Stadt und behauptet, beim Brennen entweiche ein geheimnisvoller Stoff namens „Phlogiston“ und alles werde leichter. Mit Messungen wird er widerlegt.

**Bildidee:** Bergdorf aus dunklem Basalt und Holz mit roten Ziegeldächern im **Abendrot**: glühende Kohlen, Fackeln, Laternen, treibende Glutfunken, Dampf aus warmen Spalten, der dunkle Berg über den Dächern.
Achtung, Widerspruch in der bisherigen Welt: Dort fließt Lava, obwohl der Vulkan laut Geschichte erloschen ist. Vorschlag: kein fließendes Magma, dafür Restwärme (Dampfquellen, rötlich glimmende Ritzen am Kraterrand,
alte erstarrte Lavaströme als schwarze Felsen).

**Die Stadt verändert sich mit den Kapiteln** (Fortschritt aus dem Kern lesen; Licht, das sich ändert, als eigene Bauteile mit eigenem Regler):

| Kapitel geschafft | sichtbar in der Stadt |
|---|---|
| am Anfang | Dr. Phlogos Plakate („Phlogiston entweicht!“) an Wänden und Säulen, die große Feuerschale auf dem Marktplatz ist kalt |
| 1 „Was brennt da?“ | Wetterstation: Windrad und Messgeräte laufen, Fahnen wehen |
| 2 „Element oder Verbindung?“ | Apotheke und Brennlabor hell erleuchtet, weißes Aufblitzen (Magnesium) in den Laborfenstern |
| 3 „Unsichtbare Gase“ | Gasprüfstelle: Ballone und Glasröhren an der Fassade, Knallgas-Knall mit Echo vom Berg |
| 4 „Die Waage lügt nicht“ | große Schauwaage vor der Atom-Werkstatt senkt sich, die Plakate verschwinden |
| 5 „Wasser als Oxid“ | Wasserwerk: Wasser läuft in den Brunnen, Feuerschale brennt hoch, Feuerwehr feiert, aus der Flamme der Feuerwache steigt Oxygenia auf |

**Orte:** Marktplatz mit Feuerschale, Kerzenstand und Schauwaage in der Mitte · Feuerwache mit Schlauchturm und Löschwagen · Brennlabor · Apotheke · Wetterstation auf einer Anhöhe · Gasprüfstelle · Atom-Werkstatt ·
Wasserwerk am Bergbach · Mühle · **Feuerwehr-Übungshaus zum Hineingehen** (Küche, Flur, Wohnzimmer) · Köhlerei mit rauchenden Meilern im Wald · Grillplatz · Bushaltestelle (Bodo, Linie 7) ·
Aschefeld und Steinbruch als zwei Gebiete mit hohem Gras für die Stoffmon · Glutberg am Horizont.

**Freie Vorlagen, die es gibt** (Poly Haven, Namen geprüft): Oberflächen `volcanic_rock_tiles`, `volcanic_herringbone_01`, `dark_rock`, `burned_ground_01`, `red_slate_roof_tiles_01`, `roof_slates_02`; Modelle `stone_fire_pit`,
`korean_fire_extinguisher_01`, `fire_alarm`, `fire_hydrant`, `propane_tank`, `barrel_stove`, `scandinavian_masonry_heater`, `wooden_axe_02`, `tree_stump_01`, `dead_tree_trunk`, `rock_07`, `namaqualand_boulder_04`;
Himmel `belfast_sunset_puresky` (schon im Salzhafen benutzt) oder ein eigener. Fremde Schriftzüge und Firmenzeichen auf Modellen (Feuerlöscher, Gasflasche, Feuermelder) übermalen.

**Labor:** 12 Versuche mit 9 Aufbauten: Kerze unter dem Glas (`glas`), Holzklotz, Späne, Holzmehl (`zerteil`), Zündtemperatur (`zuend`), Verbrennung mit der Tiegelzange (`tiegel`), Holzkohle mit Kalkwasser (`kohle`),
Balkenwaage mit Eisenwolle (`waage`), Kerze auf der Waage, offen und im Glas (`waage2`), Hofmannscher Zersetzungsapparat (`hofmann`), Wasserstoff verbrennt (`synth`).
Wichtig: Magnesium brennt blendend weiß, Schwefel blau, Kupfer wird nur schwarz (kein Brand), Eisenwolle glüht durch und wird **schwerer**, Kalkwasser wird trüb, beim Wasserzerlegen entsteht doppelt so viel Wasserstoff wie Sauerstoff.

**Leben und Ton:** Krähen und Dohlen am Schlauchturm, Feuersalamander am Bach, Hund an der Feuerwache, Fledermäuse am Abend, Glühwürmchen im Wald; Knistern, Bergbach, Mühlrad, Dampfzischen, ferne Feuerwehrglocke.

## B. Inhalt (muss vollständig sein)

Aus dem bisherigen Spiel ausgelesen mit `node 3d/webgpu/bau/inventar.mjs 4`. Mit einem Dateinamen dahinter gibt es alle Texte und Felder als JSON. In Klammern stehen die Kennungen im Kern.

**Thema:** Verbrennungen · **Karte bisher:** 64 × 46 Felder · **Truhen:** 3

**Aufträge**
1. „Was brennt da?“: Sprich an der Feuerwache mit Brandmeisterin Feo. (`g1_feo`) · Löse das Luft-Rätsel bei Wetterforscherin Lu. (`g1_luft`) · Führe im Brennlabor „Kerze unter dem Glas“ durch. (`g1_kerze`) · Untersuche im Brennlabor Zündtemperatur und Zerteilungsgrad (2 Versuche). (`g1_zuend`)
2. „Element oder Verbindung?“: Schaff Stufe 1 und 2 der Sortier-Werkstatt bei Apothekerin Elementa. (`g2_sort`) · Verbrenne im Brennlabor Magnesium und Eisenwolle. (`g2_exp`) · Schmiede bei Oskar 5 richtige Wortgleichungen (Oxid-Schmiede). (`g2_oxid`)
3. „Unsichtbare Gase“: Lerne bei Gasprüfer Gustav die vier Nachweise kennen. (`g3_lern`) · Verbrenne im Brennlabor Holzkohle und prüfe das Gas. (`g3_kohle`) · Bestimme bei Gustav 3 unbekannte Proben. (`g3_gas`) · Besteh Gustavs Nachweis-Prüfung. (`g3_boss`)
4. „Die Waage lügt nicht“: Untersuche im Brennlabor beide Waage-Versuche. (`g4_waage`) · Löse alle Aufgaben in Dalias Atom-Werkstatt. (`g4_atom`) · Besteh Dalias Atom-Prüfung. (`g4_boss`)
5. „Wasser als Oxid“: Zerlege Wasser und bilde es neu (Brennlabor: Analyse und Synthese). (`g5_wasser`) · Bewältige 5 Feuerwehr-Einsätze bei Einsatzleiter Fred. (`g5_eins`) · Bewerte im Energie-Rat bei Wanda: Wasserstoff als Energiespeicher. (`g5_rat`) · Besteh die Brandmeister-Prüfung bei Feo. (`g5_exam`) · Widerlege Dr. Phlogo mit Fakten. (`g5_finale`)

**Freiwillig:** ★ Fülle die Stoffkartei · ★ Führe alle Versuche im Brennlabor durch · ★ Bestimme 6 unbekannte Proben bei Gustav · ★ Fang alle 6 wilden Stoffmon von Glutheim

**Laborversuche (12):** Kerze unter dem Glas (`kerzeglas`, Aufbau `glas`, Kap. 1) · Holzklotz, Späne, Holzmehl (`zerteil`, Aufbau `zerteil`, Kap. 1) · Zündtemperatur: Papier, Holz, Holzkohle (`zuend`, Aufbau `zuend`, Kap. 1) · Magnesium verbrennt (`magnesium`, Aufbau `tiegel`, Kap. 2) · Eisenwolle verbrennt (`eisenwolle`, Aufbau `tiegel`, Kap. 2) · Kupferblech in der Flamme ★ (`kupfer`, Aufbau `tiegel`, Kap. 2) · Schwefel verbrennt ★ (`schwefel`, Aufbau `tiegel`, Kap. 2) · Holzkohle verbrennt (Kalkwasser) (`kohle`, Aufbau `kohle`, Kap. 3) · Eisenwolle auf der Waage (`waage_eisen`, Aufbau `waage`, Kap. 4) · Kerze auf der Waage: offen und im Glas (`waage_kerze`, Aufbau `waage2`, Kap. 4) · Wasser zerlegen (Analyse) (`analyse`, Aufbau `hofmann`, Kap. 5) · Wasserstoff verbrennt (Synthese) (`synthese`, Aufbau `synth`, Kap. 5)

**Alltagsproben im Labor (4):** Kaltes Glas über der Kerze · Kohlenstoffdioxid „ausgießen“ · Fettbrand richtig löschen (Lehrerversuch) · Holzkohle mit und ohne Luftzug

**Leute** (Figur `3d/models/<id>.glb`): Brandmeisterin Feo (`feo`) · Laborleiter Oskar (`oskar`) · Wetterforscherin Lu (`lu`) · Apothekerin Elementa (`elementa`) · Gasprüfer Gustav (`gustav`) · Atomforscherin Dalia (`dalia`) · Ingenieurin Wanda (`wanda`) · Einsatzleiter Fred (`fred`) · Dr. Phlogo (`phlogo`) · Tim (`tim`) · Mia (`mia`, Datei `mia_glutheim.glb`) · Busfahrer Bodo (`bus4`, Datei `bodo_hafen.glb`) · Feuerwehrfrau Fiona (`tr_g1`) · Köhler Kurt (`tr_g2`) · Chemikerin Chiara (`tr_g3`)

**Gebäude im Kern:** `feuerwache`, `brennlabor`, `apotheke`, `wetter`, `gasstelle`, `atomwerk`, `wasserwerk`, `muehle`

**Stoffmon (8):** Glimmi → Glimmaron (Glut, im Gras, `glimmi`) · Oxi → Oxidon (Oxid, im Gras, `oxi`) · Knalli → Knallaron (Knallgas, im Gras, `knalli`) · Kalki → Kalkaron (Kalkwasser, im Gras, `kalki`) · Lufti → Luftikon (Luft, im Gras, `lufti`) · Brandi → Brandor (Brennstoff, im Gras, `brandi`) · Kugeli → Kugelion (Atom, selten, `kugeli`) · Oxygenia → Oxygenix (Sauerstoff, selten, `oxygenia`)

**Alltagsgegenstände (11):** Gasherd (Feuerwehr-Übungshaus, Küche) · Pfanne mit Fett (Feuerwehr-Übungshaus, Küche) · Löschdecke (Feuerwehr-Übungshaus, Küche) · Rauchmelder (Feuerwehr-Übungshaus, Flur) · Kaminofen (Feuerwehr-Übungshaus, Wohnzimmer) · Kerzenstand (Marktplatz) · Warnschild an der Mühle (Mühle) · Kohlenmeiler (Köhlerei im Wald) · Waage mit Stahlwolle (Marktplatz) · Grill mit Holzkohle (Grillplatz) · Kohlenstoffdioxid-Löscher (Vor der Feuerwache)

**Weitere Daten im Kern** (Name, Anzahl): `QS4` 34, `COND4` 10, `KART4` 15, `SORT4` 22, `OXID4` 6, `LUFT4` 4, `LUFTQ4` 4, `NWDEMO4` 4, `GAS4` 4, `PARTNER4` 4

**Stimmen:** 22 Aufnahmen `3d/audio/w4_*.mp3`
