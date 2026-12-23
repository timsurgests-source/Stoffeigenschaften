# So wird die Probewelt gebaut

Nur nötig, wenn an Gelände, Häusern oder Bildern etwas geändert wird. Zum Spielen reichen `index.html`, `probe.js`, `lib/` und `assets/`.

**Arbeitsordner** (außerhalb des Projekts, einige GB): enthält `ph/` (Vorlagen von Poly Haven, siehe `../LIZENZEN.md`), `bau/` (Verknüpfung auf diesen Ordner),
ein Python 3.13 mit `bpy numpy scipy opencv-python shapely mapbox_earcut embreex` und ein `node_modules` mit
`three@0.188 @gltf-transform/core @gltf-transform/extensions meshoptimizer esbuild ktx2-encoder sharp`.
Alle Befehle laufen im Arbeitsordner. Die `.mjs`-Dateien dafür dorthin kopieren.

1. Bilder: `python bau/schichten.py`, `python bau/dornen.py`, `python bau/scan_tex.py`, `python bau/zweige.py tafel`, `python bau/baeume.py bilder`,
   dann `node ktx.mjs bau/auftrag_bilder.json` und `node ktx.mjs auftrag_scan.json`; Himmel: `python bau/himmel.py`; Schaum: `python bau/schaum.py`
2. Scans vereinfachen: `node scans.mjs` (Taue der Schiffe kommen als Mittellinien in eigene Dateien, `scan.js` zeichnet sie als Bänder)
3. Gelände: `python bau/gelaende.py`, `node gelaende_netz.mjs`, `python bau/gelaende_webp.py`
4. Bäume: `python bau/baeume.py`, `node packen.mjs welt_roh/baum fertig/baum.netz`
5. Stadt: `python bau/stadt.py`, `node schattennetz.mjs`, dann `packen.mjs` für `stadt`, `scan` und `schatten`
6. Laufkarte: `python bau/karte.py`
7. Figuren: `node figuren.mjs ../3d/models name:dreiecke:dreiecke_fern …`, `python bau/figuren.py name …`, `node packen.mjs welt_roh/figuren fertig/figuren.netz`
8. Übernehmen und bündeln: `bau/uebernehmen.sh <Arbeitsordner>`, dann `NODE_ORT=<Arbeitsordner> node bau/buendeln.mjs`

**Zum Testen** kennt die Seite Zusätze in der Adresse: `?zeit=nacht` (mittag, abend, abendrot, nacht), `?stufe=0` bis `3` (feste Grafikstufe),
`?kam=x,y,z,zx,zy,zz` (feste Kamera), `?test` (Bilder nur auf Befehl `lauf(n)`), `?test&spiel` (dazu die Spielkamera).
