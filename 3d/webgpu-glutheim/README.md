# Neues Glutheim (Welt 4) mit WebGPU

Die Feuerstadt als begehbare 3D-Welt im Browser. Aufgaben, Gespräche, Quiz, Versuche und Spielstand kommen aus dem unveränderten 2D-Spiel (`index.html` im Hauptordner):
Es läuft unsichtbar mit, diese Welt zeigt es in 3D. Deshalb passt der Spielstand auch zum bisherigen Glutheim (`3d/welt.html?w=4`), man kann hin und her wechseln.

**Starten:** `index.html` über einen Webserver öffnen (im Projektordner `python3 -m http.server`, dann http://localhost:8000/3d/webgpu-glutheim/).
Gebraucht wird ein Browser mit WebGPU, zum Beispiel Safari ab iOS 26 oder ein aktuelles Chrome oder Edge. Ohne WebGPU verweist die Seite auf das bisherige Glutheim.

**Ordner**
- `src/` – das Programm. `probe.js` ist daraus gebündelt, also nie von Hand ändern.
- `assets/` – was nur Glutheim hat. Alles Übrige (Himmel, manche Oberflächen und Bilder des Labors) lädt die Seite aus `../webgpu/assets/`, der Ordner `3d/webgpu` muss also danebenliegen.
- `bau/` – Bauprogramme für Gelände, Stadt, Labor und Figuren. Anleitung: `../webgpu/bau/LIESMICH.md`, Kurzfassung in `STAND.md`.
- `STAND.md` – was fertig ist, was fehlt, wie man prüft. `LIZENZEN.md` – woher fremde Teile stammen.

**Zusätze in der Adresse:** `?zeit=mittag`, `abend`, `abendrot`, `nacht` · `?stufe=0` bis `3` (feste Grafikstufe) · `?kam=x,y,z,zx,zy,zz` (feste Kamera)
