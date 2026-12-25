# Herkunft und Lizenzen – neues Neonstadt (WebGPU)

## Eigene Teile
Gelände, Straßen, alle Hochhäuser und Häuser, Elementarium mit Turm, die große Tafel mit 118 Kacheln, das Atommodell, Leuchtröhren, Leuchtschriften, Bilder und Texte
der Reklamen und Plakate, Flammenschalen, Laternen, Marktstände, Möbel und Waren in den Läden, Bus, Autos, Haltestelle, Schwimmbad, Neonfeld, Saline, Salzberg mit Salzhöhle,
das Elementlabor mit allen neun Versuchen und die Tiere (Fuchs, Tauben, drei Katzen, Igel, Fledermäuse, Nachtfalter) sind für diese Welt selbst gebaut
(Bauprogramme in `bau/`, Versuche in `src/geraete.js`).
Die Figuren und Stoffmon stammen aus `3d/models/`, die Stimmen aus dem bisherigen Spiel. Die leise Melodie ist selbst komponiert; sie und die Klänge der Knöpfe werden beim Spielen im Browser berechnet.
Dateien, die mit denen des neuen Salzhafens gleich sind, liegen nur einmal in `3d/webgpu/assets/` und werden von dort geladen.
Alle Namen auf Schildern und Plakaten sind erfunden.

## Vorlagen von Poly Haven (https://polyhaven.com), Lizenz CC0 (gemeinfrei)
- Himmel: qwantani_moonrise_puresky (Nacht), qwantani_dusk_2_puresky (blaue Stunde). Vom neuen Salzhafen mitbenutzt: kloofendal_48d_partly_cloudy_puresky (Tag), belfast_sunset_puresky (Abendrot)
- Oberflächen: granite_tile, leafy_grass, concrete_tiles_02, asphalt_02, hexagonal_concrete_paving, gravel_floor_02, snow_02, brown_mud_leaves_01, dark_brick_wall,
  exterior_wall_cladding_02, concrete_slab_wall, painted_plaster_wall, concrete_tile_facade, rectangular_facade_tiles, rectangular_facade_tiles_02, corrugated_iron,
  weathered_planks, rounded_square_tiled_wall, blue_metal_plate, large_sandstone_blocks_01, marble_cliff_05, rust_coarse_01, long_white_tiles, metal_plate
- Elementlabor, Modelle: industrial_microscope, classic_laptop, bunsen_burner, wall_clock, clipboard, chemistry_set, potted_plant_02, potted_plant_04
- Vom neuen Salzhafen mitbenutzt: Zweige und Rinde der Bäume (tree_small_02, island_tree_02, pine_tree_01, periwinkle_plant)

## Schriften
Die Buchstaben auf Schildern, Kacheln und Plakaten sind aus den Umrissen der Schriften Inter 4.0 und Liberation 2.1 geformt oder als Bild gezeichnet.
Beide stehen unter der SIL Open Font License 1.1. Die Schriftdateien selbst sind nicht enthalten.

## Geräusche (`assets/klang`), Lizenz CC0 1.0 (gemeinfrei)
Alle Aufnahmen stammen aus Sammlungen auf https://archive.org, die dort ausdrücklich unter CC0 1.0
(https://creativecommons.org/publicdomain/zero/1.0/) stehen (am 25.12.2026 für jede Sammlung nachgesehen). `bau/klang.py` lädt sie und schneidet sie zu; dort steht auch jede einzelne Datei.
- „The Designer's Choice UCS Collection“ von Nicholas A. Judy: Designers-Choice-Collection-Ambiences, -Animals, -Clocks, -Doors, -Electricity,
  -Fire, -Fireworks, -Mechanical, -Water, -Wings
- „Red Library“ und „Gold Tape“ (USC Cinema / Sunset Editorial): GOLD_TAPE_32_Electricity, GOLD_TAPE_47_48_49_Trains, GOLD_TAPE_53_54_Water,
  Red_Library_Air_Industry, Red_Library_Ambience_2, Red_Library_Animals_Birds, Red_Library_Fire, Red_Library_Foley_Props_1, Red_Library_Footsteps_2, Red_Library_Footsteps_4
- Selbst berechnet: Klicken, das Zünden der Leuchtröhren und das Netzbrummen (mit Stücken der Aufnahmen oben)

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
