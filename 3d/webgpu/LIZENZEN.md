# Herkunft und Lizenzen – neuer Salzhafen (WebGPU)

## Eigene Teile
Gelände, Häuser, Kirche, Kran, Pier, Leuchtturm, Siedehaus, Saline, Gradierwerk, Boote, Marktstände, Laternen, Brunnen, Bus,
Sandburg, das Trennlabor mit allen Glasgeräten und die Tiere (Möwe, Taube, Enten, Katzen, Hase, Fisch, Schmetterlinge) sind für diese Welt
selbst gebaut (Bauprogramme in `bau/`, Geräte in `src/geraete.js`).
Die Figuren und Stoffmon stammen aus `3d/models/`, die Stimmen, die Melodie und die Klänge der Knöpfe aus dem bisherigen Spiel.

## Vorlagen von Poly Haven (https://polyhaven.com), Lizenz CC0 (gemeinfrei)
- Himmel: kloppenheim_06_puresky, belfast_sunset_puresky, kloofendal_48d_partly_cloudy_puresky, kloppenheim_02_puresky
- Oberflächen: aerial_beach_01, blue_painted_planks, castle_wall_varriation, church_bricks_02, coast_sand_01, cobblestone_floor_08,
  ganges_river_pebbles, grass_path_3, green_metal_rust, large_sandstone_blocks_01, leafy_grass, mud_cracked_dry_03,
  painted_plaster_wall, red_bricks_04, rock_face_03, roof_09, roof_tiles_14, rough_wood, rust_coarse_01, thatch_roof_angled,
  weathered_planks, white_rough_plaster, wood_planks_grey
- Modelle: dutch_ship_large_01, dutch_ship_medium, coastal_cliff_02, coast_land_rocks_02, coast_land_rocks_03, coast_rocks_05,
  wooden_barrels_01, wooden_crate_01, wooden_crate_02, wooden_bucket_01, treasure_chest, ocean_buoy, lifebuoy, cannon_01
- Zweige und Rinde der Bäume: tree_small_02, island_tree_02, pine_tree_01, periwinkle_plant
- Trennlabor, Oberflächen: wood_table_worn, wood_floor_worn, wood_cabinet_worn_long
- Trennlabor, Modelle: painted_wooden_cabinet_02, wooden_bookshelf_worn, vintage_wooden_drawer_01, vintage_grandfather_clock_01,
  book_encyclopedia_set_01, vintage_microscope, hanging_industrial_lamp, industrial_pipe_lamp, potted_plant_02, potted_plant_04,
  wooden_stool_01, bunsen_burner, brass_pot_01, lambis_shell, fancy_picture_frame_01, binder_notebook, bronze_whale_statue,
  wooden_ladder_02, ceramic_pot, magnifying_glass_01, seadogs_compass

## Geräusche (`assets/klang`), Lizenz CC0 1.0 (gemeinfrei)
Alle Aufnahmen stammen aus Sammlungen auf https://archive.org, die dort ausdrücklich unter CC0 1.0
(https://creativecommons.org/publicdomain/zero/1.0/) stehen. `bau/klang.py` lädt sie und schneidet sie zu; dort steht auch jede einzelne Datei.
- „The Designer's Choice UCS Collection“ von Nicholas A. Judy: Designers-Choice-Collection-Water, -Bells, -Clocks, -Metal, -Doors, -Wood, -Ambiences
- „Red Library“ und „Gold Tape“ (USC Cinema / Sunset Editorial): GOLD_TAPE_53_54_Water, Red_Library_Animals_Birds, Red_Library_Footsteps_2,
  Red_Library_Footsteps_4, Red_Library_Foley_Props_1, Red_Library_Fire
- Selbst berechnet: Schütteln, Rieseln, Klicken, Rühren, Feuerwerk (teils mit Stücken der Aufnahmen oben)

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
