# Herkunft und Lizenzen – neues Glutheim (WebGPU)

## Eigene Teile
Gelände, Glutberg, Bergbach und Wasserfall, alle Häuser, Rathaus, Feuerwache mit Schlauchturm, Apotheke, Brennlabor, Atom-Werkstatt, Wasserwerk, Mühle,
Gasstelle, Wetterstation, Köhlerei, Feuerschale, Schauwaage, Laternen, Wegweiser, Tafeln, Bus, das Labor mit allen Geräten, die Flammen, Funken und der Rauch
sind für diese Welt selbst gebaut (Bauprogramme in `bau/`, Geräte und Versuche in `src/geraete.js`, `src/versuche.js` und `src/feuer.js`).
Die Figuren und Stoffmon stammen aus `3d/models/`, die Stimmen, die Melodie und die Klänge der Knöpfe aus dem bisherigen Spiel.

## Vorlagen von Poly Haven (https://polyhaven.com), Lizenz CC0 (gemeinfrei)
- Himmel (aus dem neuen Salzhafen mitbenutzt): kloppenheim_06_puresky, belfast_sunset_puresky, kloofendal_48d_partly_cloudy_puresky, kloppenheim_02_puresky
- Oberflächen: bark_brown_02, burned_ground_01, clay_roof_tiles_03, cobblestone_floor_03, dark_rock, forest_leaves_02, rock_wall_12, rock_wall_16,
  roof_slates_02, roof_slates_03, stony_dirt_path, volcanic_rock_tiles
- Oberflächen (aus dem neuen Salzhafen mitbenutzt): blue_painted_planks, ganges_river_pebbles, green_metal_rust, large_sandstone_blocks_01, leafy_grass,
  painted_plaster_wall, red_bricks_04, rough_wood, rust_coarse_01, weathered_planks, white_rough_plaster, wood_planks_grey
- Modelle: barrel_stove, coast_land_rocks_02, coast_land_rocks_03, coast_rocks_05, dead_tree_trunk_02, fire_hydrant, namaqualand_boulder_02, planter_box_01,
  rock_07, rock_09, tree_stump_01, wicker_basket_01, wooden_barrels_01, wooden_bucket_01, wooden_crate_01, wooden_crate_02
- Zweige und Rinde der Bäume: fern_02, fir_sapling_medium, island_tree_02, pine_tree_01, tree_small_02
- Brennlabor, Oberflächen: wood_cabinet_worn_long, wood_floor_worn, wood_table_worn
- Brennlabor, Modelle: binder_notebook, book_encyclopedia_set_01, brass_pot_01, bunsen_burner, ceramic_pot, industrial_pipe_lamp,
  korean_fire_extinguisher_01 (fremde Aufschrift übermalt), magnifying_glass_01, painted_wooden_cabinet_02, potted_plant_04, vintage_microscope,
  vintage_wooden_drawer_01, wooden_bookshelf_worn, wooden_ladder_02, wooden_stool_01

## Geräusche, Lizenz CC0 1.0 (gemeinfrei)
Mitbenutzt werden die Aufnahmen des neuen Salzhafens (`../webgpu/assets/klang`). Woher jede einzelne stammt, steht in `../webgpu/LIZENZEN.md`.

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
