# Stoffmon – das Forscher-Abenteuer

Browser-Spiel für Chemie Klasse 7 (NRW, Inhaltsfeld „Stoffe und Stoffeigenschaften“).
Die Lernenden bestimmen im Labor Stoffeigenschaften und brauchen dieses Wissen, um Stoffmon zu fangen, zu füttern und in der Arena zu bestehen.
Am Ende erzeugen sie einen Ergebnis-Code für Microsoft Forms.

## Dateien

- `index.html` – das fertige Spiel als eine Datei (zum Öffnen im Browser oder Hosten, z. B. über GitHub Pages)
- `src/stoffmon.html` – Quelle ohne `<html>`-Gerüst (für die Veröffentlichung als Claude-Artifact)
- `tools/wrap.py` – baut `index.html` aus der Quelle: `python3 tools/wrap.py src/stoffmon.html index.html`

## Inhalt

- **Labor:** 7 Versuche an 12 Stoffen: Temperaturkurve (Schmelz- und Siedetemperatur aus dem Diagramm ablesen), Löslichkeit, Dichte (aus m und V berechnen), Leitfähigkeit, Magnetismus, Brennprobe, Universalindikator (sauer/neutral/alkalisch). Rückmeldungen gehen auf typische Fehler ein, z. B. vertauschte Plateaus, V : m statt m : V, „alle Metalle sind magnetisch“.
- **Beobachtung vor Deutung:** Bei den Ja/Nein-Versuchen wählen die Lernenden erst, was sie beobachtet haben, dann die Deutung. Nach einer falschen Antwort muss der Versuch erneut angesehen werden – Raten lohnt sich nicht.
- **Rätselproben:** Unbekannte Probe aus einer Gruppe ähnlich aussehender Stoffe (weiße Feststoffe, farblose Flüssigkeiten, silbrige Metalle). Nur 4 Portionen pro Probe, Benennen erst möglich, wenn die Ergebnisse eindeutig sind; falsches Benennen kostet einen Rätselpunkt. Belohnung: Stufenaufstieg, bei 3 Punkten das seltene Kristallo, bei 5 das legendäre Atomion.
- **Forscherbuch:** 95 Einträge, die nur durch richtig ausgewertete Versuche gefüllt werden.
- **Stoffmon:** 9 Arten in der Wildnis plus 2 Belohnungs-Stoffmon, jede mag Stoffe mit bestimmten Eigenschaften (z. B. „schmilzt unter 0 °C“, „Dichte kleiner als Wasser“). Anbieten geht nur, wenn die Eigenschaft im Forscherbuch steht.
- **Arena:** Quizkampf mit gemischten Fragen (Aggregatzustand bei gegebener Temperatur, Dichte-Rechnung, passender Versuch zum Unterscheiden zweier Stoffe …).

## Erweiterung „Salzhafen“: Gemische und Trennverfahren

Eigene Karte mit eigenem Trennlabor, wird nach dem Arena-Sieg freigeschaltet (Bus am östlichen Ende der Hauptstraße). Inhalt:

- Gemische einordnen: Gemenge, Suspension, Emulsion (heterogen), Lösung (homogen)
- 8 Trennverfahren: Sieben, Magnettrennung, In Wasser lösen, Absetzen & Dekantieren, Filtrieren, Eindampfen, Destillieren, Scheidetrichter – jeweils mit der genutzten Stoffeigenschaft
- 7 Aufträge der Leute im Hafen (u. a. Salz aus Meerwasser, Trinkwasser durch Destillieren, Öl vom Wasser, Streusalz in drei Schritten) und als Abschluss der „Hafenschlamm“ (Eisen, Sand, Salz zurückgewinnen) mit der Trennmeister-Medaille
- 4 Küsten-Stoffmon, die nur Reinstoffe fressen – Gemische werden abgelehnt
- Ein falsch gewähltes Verfahren wird trotzdem vorgeführt („Alles läuft durch den Filter“) und als Fehler gezählt.

**Direktstart:** Auf dem Titelbild „Erweiterung ‚Salzhafen‘ direkt starten“ mit dem Erweiterungs-Code (Standard: `SALZHAFEN`, änderbar in `CONFIG.dlcCode`; er steht auch in der Lehrkraft-Ansicht).

## Abgabe über Microsoft Forms

1. Formular mit einer Textfrage „Ergebnis-Code“ anlegen (optional „Name“, „Kurs“).
2. In Forms „Vorausgefüllte URL abrufen“, in die Code-Frage `CODE` eintragen (optional `NAME`, `KURS`, `SPEICHER`), Link kopieren.
3. Den Link in `src/stoffmon.html` bei `CONFIG.forms` eintragen und `index.html` neu bauen.

Ohne Link zeigt das Spiel nur „Code kopieren“.

## Lehrkraft-Ansicht

Auf dem Titelbild „Für Lehrkräfte“ oder die Adresse mit `#lehrkraft` öffnen. Die Antwort-Datei aus Forms (Excel `.xlsx` oder `.csv`) einfach in das Ablagefeld ziehen oder über „Datei auswählen“ laden – mehrere Dateien gehen auch. Die Datei wird nur im Browser gelesen, nicht hochgeladen. Alternativ Codes einfügen. Danach „Tabelle für Excel kopieren“.
Die Prüfsumme erkennt Tippfehler und einfaches Verändern, schützt aber nicht vor gezielter Manipulation.

Der Spielstand wird pro Gerät im Browser gespeichert (`localStorage`).

## Töne

Einfache Soundeffekte (Dialog, Fund, Begegnung, richtig/falsch, Fangen, Arena, Reise), im Browser erzeugt – keine Audiodateien. Ein- und ausschalten über den Lautsprecher-Knopf oben rechts, im Menü unter „Hilfe“ oder auf dem Titelbild; die Einstellung merkt sich das Gerät. Auf iPads ist nichts zu hören, wenn der Stummschalter aktiv ist.

## Geteilte iPads: Fortsetzungs-Code

Im Menü unter „Speicher-Code“ steht ein 63-stelliger Code (Fünfergruppen, ohne 0/O und 1/I; ältere 50-stellige Codes werden weiter gelesen). Auf einem anderen Gerät: Titelbild → „Mit Fortsetzungs-Code weiterspielen“ → Name und Code eingeben. Gespeichert sind Forscherbuch, Stoffe, Stoffmon mit Stufen, Arena, Rätselpunkte, der Fortschritt in Salzhafen und die Statistik für den Ergebnis-Code; nicht gespeichert werden Position in der Welt und eine angefangene Rätselprobe. Eine Prüfsumme erkennt Tippfehler.

Tipp: Fügt man im Formular eine zweite Textfrage hinzu und trägt beim vorausgefüllten Link dort `SPEICHER` ein, landet der Fortsetzungs-Code automatisch mit im Formular – so kann die Lehrkraft vergessene Codes nachschlagen.
