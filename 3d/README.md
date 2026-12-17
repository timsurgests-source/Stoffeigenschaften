# Stoffmon · Kristallbucht

Die 3D-Fassung läuft unabhängig vom Hauptspiel. Im Ordner `3d` startet
`python3 -m http.server 8000` einen lokalen Webserver. Öffne anschließend
[die Kristallbucht](http://localhost:8000/) oder
[die Modellansicht](http://localhost:8000/#forscher).

Das Personensymbol öffnet den Forscher. Ziehen dreht ihn, Mausrad oder
Zweifingergeste zoomen. **Drehen** wechselt die Seite. **Laufen** und
**Details** schalten Laufanimation und Nahansicht ein und aus. **Zum Spiel**
bringt dich an dieselbe Stelle zurück.

## Offline spielen

Die Webfassung lädt das Modell aus `models/forscher.glb`. Für eine einzelne
HTML-Datei mit eingebettetem Modell kannst du im Ordner `3d` Folgendes ausführen.

```sh
python3 offline.py --forscher
```

Die Datei startet in der Modellansicht. Ohne `--forscher` beginnt sie im Tal.

## Modell bearbeiten

Die GLB enthält 18 bewegliche Meshes unter zwei übergeordneten Knoten und die
Animationen `Idle` und `Run`. Die Augen blinzeln im Spiel. Die Gelenke nutzen
lokale Drehpunkte. Die Farbe steckt in `COLOR_0`, die Oberfläche in
`_FINISH`. Der Shader im Spiel ergänzt Glanz und die leuchtenden Details.

Zum Bearbeiten lässt sich die GLB direkt in Blender importieren. Aus dem
Modellskript entstehen in einem separaten Ausgabeordner die Blender-Datei mit
Grundpose und die GLB mit beiden Bewegungsabläufen.

```sh
blender -b -t 4 --python-exit-code 1 -P models/build_forscher.py -- ./build
```

Getestet mit Blender 4.3.2. Das Skript setzt die Szene zurück und ist für
einen eigenen Blender-Prozess vorgesehen. Kopiere die neu erzeugte GLB nach
Prüfung nach `models/forscher.glb`. Der kleine Loader in `index.html`
erwartet die vom Skript erzeugte Datenstruktur und die beiden Animationen.
Für beliebige andere Modelle ist ein allgemeiner glTF-Loader nötig.
