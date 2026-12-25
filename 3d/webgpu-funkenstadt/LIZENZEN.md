# Herkunft und Lizenzen – neues Funkenstadt (WebGPU)

## Eigene Teile
Gelände, Straßen, alle Häuser, Funkenturm, Viadukt mit Zug, Markthalle, Kanal und Brücken, Laternen, Stromleitungen, Leuchtschilder,
Marktstände, Bus, Haltestelle, Sportplatz, Grillplatz, Garten, Testfeld, Kraftwerk, Möbel der Lehrküche, das Reaktionslabor mit allen Versuchen
und die Tiere sind für diese Welt selbst gebaut (Bauprogramme in `bau/`, Versuche in `src/geraete.js`).
Die Figuren und Stoffmon stammen aus `3d/models/`, die Stimmen, die Melodie und die Klänge der Knöpfe aus dem bisherigen Spiel.
Dateien, die mit denen des neuen Salzhafens gleich sind, liegen nur einmal in `3d/webgpu/assets/` und werden von dort geladen.

## Vorlagen von Poly Haven (https://polyhaven.com), Lizenz CC0 (gemeinfrei)
- Himmel: qwantani_dusk_2_puresky, kloppenheim_07_puresky, qwantani_night_puresky
- Oberflächen: factory_brick, square_pavers, cobblestone_04, herringbone_brick_02, roof_slates_02, metal_plate, corrugated_iron, asphalt_02,
  floor_pattern_02, granite_tile_04, cobblestone_pavement, gravel_floor_02, brown_mud_leaves_01, medieval_blocks_03
- Modelle in der Stadt: covered_car, electric_stove, portable_generator, utility_box_01, utility_box_02, fire_hydrant, barrel_stove, compost_bags,
  garden_gnome, Barrel_01, barrel_03, planter_box_01, flood_lights, tool_cart, metal_trash_can, outdoor_table_chair_set_01,
  modular_street_seating, wooden_picnic_table, watering_can_metal_01, hand_truck, plastic_crate_02, medical_box, football,
  strawberry_chocolate_cake, carrot_cake, croissant, food_apple_01, concrete_cat_statue, bench_vice_01, cross_pein_hammer, propane_tank,
  cardboard_box_01, wooden_crate_01, wooden_crate_02, wooden_barrels_01
- Reaktionslabor, Oberflächen: wood_table_worn, wood_floor_worn, wood_cabinet_worn_long
- Reaktionslabor, Modelle: painted_wooden_cabinet_02, wooden_bookshelf_worn, vintage_wooden_drawer_01, vintage_grandfather_clock_01,
  book_encyclopedia_set_01, vintage_microscope, hanging_industrial_lamp, industrial_pipe_lamp, potted_plant_02, potted_plant_04,
  wooden_stool_01, bunsen_burner, brass_pot_01, lambis_shell, fancy_picture_frame_01, binder_notebook, bronze_whale_statue,
  wooden_ladder_02, ceramic_pot, magnifying_glass_01, seadogs_compass
- Vom neuen Salzhafen mitbenutzt (`3d/webgpu/assets/`): die übrigen Oberflächen, Zweige und Rinde der Bäume (tree_small_02, island_tree_02,
  pine_tree_01, periwinkle_plant); die vollständige Liste steht in `3d/webgpu/LIZENZEN.md`

## Geräusche (`assets/klang`), Lizenz CC0 1.0 (gemeinfrei)
Alle Aufnahmen stammen aus Sammlungen auf https://archive.org, die dort ausdrücklich unter CC0 1.0
(https://creativecommons.org/publicdomain/zero/1.0/) stehen. `bau/klang.py` lädt sie und schneidet sie zu; dort steht auch jede einzelne Datei.
- „The Designer's Choice UCS Collection“ von Nicholas A. Judy: Designers-Choice-Collection-Ambiences, -Animals, -Clocks, -Doors, -Electricity,
  -Fire, -Fireworks, -Mechanical, -Metal, -Objects, -Water, -Wings
- „Red Library“ und „Gold Tape“ (USC Cinema / Sunset Editorial): GOLD_TAPE_32_Electricity, GOLD_TAPE_39_Miscellaneous, GOLD_TAPE_47_48_49_Trains, GOLD_TAPE_53_54_Water,
  Red_Library_Air_Industry, Red_Library_Animals_Birds, Red_Library_Fire, Red_Library_Foley_Props_1, Red_Library_Footsteps_2, Red_Library_Footsteps_4,
  Red_Library_Trains
- Selbst berechnet: Rieseln, Klicken, Rühren; Hammerschläge und Feuerwerk mit Stücken der Aufnahmen oben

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
