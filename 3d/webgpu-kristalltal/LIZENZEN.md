# Herkunft und Lizenzen – neues Kristalltal (WebGPU)

## Eigene Teile
Gelände, Salzberg mit Stollen, Bergwerk, Salzkaverne und Bergmannsrutsche, der See mit Eisbahn, alle Häuser, Salinenturm, Salzlabor, Ionenschmiede, Siedehaus, Waagehaus, Gitterwerk und Salzladen,
Gradierwerk mit Solebecken und Holzleitung, das Ionengitter, Bernds Hof, Bootshäuser, Aussichtskanzel, Grubenbahn, Streufahrzeug, Krankenwagen, Bus, Laternen, Wegweiser und Tafeln,
Schnee, Eiszapfen und Salzkristalle, das Labor mit allen Geräten, Flammen, Dampf und Funken, die Birkenzweige mit Raureif, Dohlen, Gämsen, Kühe, Schneehasen, Enten und die Katze sind für diese Welt selbst gebaut
(Bauprogramme in `bau/`, Geräte und Versuche in `src/geraete.js`, `src/versuche.js`, `src/stoffe.js` und `src/feuer.js`).
Die Figuren und Stoffmon stammen aus `3d/models/`, die Stimmen und die Klänge der Knöpfe aus dem bisherigen Spiel. Die ruhige Wintermelodie entsteht im Browser (`src/ton.js`).

## Vorlagen von Poly Haven (https://polyhaven.com), Lizenz CC0 (gemeinfrei)
- Himmel am Morgen: rosendal_park_sunset_puresky
- Himmel aus dem neuen Salzhafen mitbenutzt: kloofendal_48d_partly_cloudy_puresky (Mittag), kloppenheim_06_puresky (Abend), kloppenheim_02_puresky (Nacht)
- Oberflächen: castle_wall_slates, cobblestone_floor_04, grey_roof_01, marble_cliff_05, rock_face_03, roof_slates_03, rusty_metal_02, sakura_bark, snow_02, snow_03,
  snow_04, snow_floor, wood_trunk_wall (Eis und Reisig sind gerechnet)
- Oberflächen aus dem neuen Salzhafen mitbenutzt: blue_painted_planks, ganges_river_pebbles, green_metal_rust, large_sandstone_blocks_01, painted_plaster_wall,
  red_bricks_04, rough_wood, rust_coarse_01, weathered_planks, white_rough_plaster, wood_planks_grey
- Modelle draußen: barrel_03, boulder_01, coast_land_rocks_03, coast_rocks_05, dead_tree_trunk_02, fire_hydrant, namaqualand_boulder_02, planter_box_01, rock_07, rock_09,
  tree_stump_01, wooden_crate_01, wooden_crate_02
- Zweige der Fichten und Latschenkiefern, Tannengrün, Rinde: aus der Bildtafel von Glutheim (fern_02, fir_sapling_medium, island_tree_02, periwinkle_plant, pine_tree_01, tree_small_02),
  hier mit Schnee, Reif und Beeren neu gerechnet
- Salzlabor, Oberflächen: wood_cabinet_worn_long, wood_floor_worn, wood_table_worn
- Salzlabor, Modelle: binder_notebook, book_encyclopedia_set_01, brass_pot_01, bunsen_burner, ceramic_pot, industrial_pipe_lamp,
  korean_fire_extinguisher_01 (fremde Aufschrift übermalt), magnifying_glass_01, painted_wooden_cabinet_02, potted_plant_04, vintage_microscope,
  vintage_wooden_drawer_01, wooden_bookshelf_worn, wooden_ladder_02, wooden_stool_01
- In den Bildbögen des Labors, die aus dem Salzhafen mitbenutzt werden, stecken außerdem bronze_whale_statue, fancy_picture_frame_01, hanging_industrial_lamp,
  lambis_shell, potted_plant_02, seadogs_compass und vintage_grandfather_clock_01. In Kristalltal sind sie nicht zu sehen.

## Geräusche (`assets/klang`), Lizenz CC0 1.0 (gemeinfrei)
Alle Aufnahmen stammen aus Sammlungen auf https://archive.org, die dort ausdrücklich unter CC0 1.0
(https://creativecommons.org/publicdomain/zero/1.0/) stehen. `bau/klang.py` lädt sie und schneidet sie zu. Adresse einer Sammlung: https://archive.org/details/NAME
- Red_Library_Fire: R09-61-Steady Flames.wav
- Red_Library_Air_Industry: R30-16-Gas Flame Hisses and Sputters.wav; R19-37-Steam Hiss.wav
- GOLD_TAPE_39_Miscellaneous: G39-25-Oil Boil.wav
- Red_Library_Carts: R29-10-Large Cart or Ore Car Roll By.wav
- Red_Library_Metal: R27-37-Metal Clanks and Hits.wav
- Red_Library_Tools: R28-57-Dig Tunnel with Pick and Shovel.wav
- Red_Library_Foley_Props_4: R26-22-Hitting Objects on Stone Wall with Breakage.wav
- Red_Library_Bells_Horns_Whistles: R04-35-Brass Bell.wav; R25-19-Foley Cow Bell.wav
- GOLD_TAPE_19_20_Bells_Buzzers: G19-15-Single Clock Tower Hits.wav
- GOLD_TAPE_53_54_Water: G53-17-Water Trickle.wav
- Red_Library_Nature_Wind: R27-28-Big Cold Winter Wind.wav
- GOLD_TAPE_12_Animals: G12-16-Cows Mooing.wav
- Red_Library_Animals_Birds: R30-32-Ducks Quack on Pond.wav; R21-40b-Bird Wings Flapping.wav; R01-27-Great Horned Owl Hoot.wav; R01-24-Birds Chirping Outside.wav
- Designers-Choice-Collection-Birds: BIRDCrow-Samsung Galaxy Smartphone, CU and Distant_American, Cawing, Faint Cicada Hiss_The Designer's Choice_GNRL1.wav
- Red_Library_Footsteps_2: R10-35-Footsteps in Deep Snow.wav; R10-50-Footsteps On Hard Stone.wav
- Red_Library_Footsteps_4: R19-07-Footsteps on wood with Leather.wav; R17-11-Walking on Gravel.wav; R19-19-Slow Footsteps Deep Dirt.wav
- Designers-Choice-Collection-Wood: WOODFric-Blue Snowball Microphone, CU_Ship, Creaking, Sound Design_Nicholas Judy_TDC.wav
- Red_Library_Foley_Props_1: R16-13-Match Being Struck and Lit.wav; R15-86-Clinking and Bottle Down.wav
- Designers-Choice-Collection-Water: WATRBubl-Samsung Galaxy Smartphone, CU_Large Cauldron, Small Bubbles_Nicholas Judy_TDC.wav; WATRDrip_Bathtub Dripping_Nicholas Judy_TDC.wav
- Designers-Choice-Collection-Clocks: CLOCKTick-Samsung Galaxy Smartphone, CU_Grandfather Clock, Looped_Nicholas Judy_TDC.wav
- Designers-Choice-Collection-Doors: DOORWood-Samsung Galaxy Smartphone, CU_Shop, Open, Close, Bells Jingle_Nicholas Judy_TDC.wav
- Selbst berechnet (teils mit Stücken der Aufnahmen oben): Schlittschuhe, das singende Eis auf dem See, Schnee, der vom Dach rutscht, die Bergmannsrutsche, der Lichtschalter, das Rieseln und das Feuerwerk

## Programme im Bündel `probe.js`
- three.js r188 (darin ktx-parse und zstddec) – MIT-Lizenz
- meshoptimizer (Entpacker) – MIT-Lizenz, Copyright © 2016-2026 Arseny Kapoulkine
- qrcode-generator 2.0.4 – MIT-Lizenz, Copyright © 2009 Kazuhiko Arase
- Basis Universal (`lib/basis`) – Apache-Lizenz 2.0, Binomial LLC, https://github.com/BinomialLLC/basis_universal/blob/master/LICENSE

### MIT-Lizenz (three.js, meshoptimizer, qrcode-generator)
Copyright © 2010-2026 three.js authors, © 2016-2026 Arseny Kapoulkine, © 2009 Kazuhiko Arase

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
