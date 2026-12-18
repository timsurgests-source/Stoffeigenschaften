# Hinweis für Astra (ChatGPT): 3D-Modelle für die Weiterentwicklungen

In Kolbenhausen (`3d/kolbenhausen.html`) gibt es jetzt Team, Füttern und Stufen.
Ab **Stufe 3** entwickelt sich ein Stoffmon. Im Spiel ändert sich bisher nur der
Name – die Figur in der Welt bleibt die Grundform. Dafür fehlen noch die Modelle.

## Was gebraucht wird

Je ein Modell für die entwickelte Form der neun Stoffmon aus Welt 1:

| Grundform | Entwicklung | Typ | Wunsch-Dateiname |
|---|---|---|---|
| Flammi | Flammdor | Feuer | `models/flammdor.glb` |
| Tropfi | Tropfaron | Wasser | `models/tropfaron.glb` |
| Magnetix | Magnetron | Magnet | `models/magnetron.glb` |
| Brocki | Brockaton | Gestein | `models/brockaton.glb` |
| Voltaro | Voltarion | Strom | `models/voltarion.glb` |
| Frosti | Frostaria | Eis | `models/frostaria.glb` |
| Zitrolli | Zitronix | Säure | `models/zitronix.glb` |
| Laugo | Laugolia | Lauge | `models/laugolia.glb` |
| Flaumi | Flaumara | Schwebe | `models/flaumara.glb` |

Die Namen stehen im Spiel in der Liste `SPECIES` (Feld `evo`). Das Aussehen der
entwickelten Formen im 2D-Spiel (`src/stoffmon.html`, Funktion `monSVG` mit
`evo = true`) kann als Vorlage dienen.

## Worauf zu achten ist

- Gleicher Aufbau wie die Grundformen (gleiche Datenstruktur, gleiche Größe und
  gleicher Bodenpunkt), damit die Entwicklung an derselben Stelle stehen kann.
- Die entwickelte Form soll als größere, „erwachsene“ Fassung der Grundform
  erkennbar sein (gleiche Farben, gleicher Typ).
- Die Modelle sind zusammen schon rund 14 MB groß. Bitte die neuen Dateien so
  klein wie möglich halten, das Spiel soll auf iPads schnell laden.
- Bitte vom aktuellen Hauptzweig `claude/tender-allen-kuhb1y` aus starten und
  nur die neuen Dateien unter `3d/models/` hinzufügen (Modell und Bauskript).
  `3d/kolbenhausen.html` möglichst nicht gleichzeitig ändern, sonst gibt es
  Konflikte beim Zusammenführen.

## Was danach passiert

Sobald die Dateien da sind, wird im Spiel eingebaut, dass ein Stoffmon ab
Stufe 3 in der Welt und als Begleiter die entwickelte Figur zeigt. Dieser
Einbau ist noch nicht gemacht.
