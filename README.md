# Stoffmon – das Forscher-Abenteuer

Browser-Spiel für Chemie Klasse 7 (NRW, Inhaltsfeld „Stoffe und Stoffeigenschaften“).
Die Lernenden bestimmen im Labor Stoffeigenschaften und brauchen dieses Wissen, um Stoffmon zu fangen, zu füttern und in der Arena zu bestehen.
Am Ende erzeugen sie einen Ergebnis-Code für Microsoft Forms.

## Dateien

- `index.html` – das fertige Spiel als eine Datei (zum Öffnen im Browser oder Hosten, z. B. über GitHub Pages)
- `src/stoffmon.html` – Quelle ohne `<html>`-Gerüst (für die Veröffentlichung als Claude-Artifact)
- `tools/wrap.py` – baut `index.html` aus der Quelle: `python3 tools/wrap.py src/stoffmon.html index.html`
- `peerjs.min.js` – PeerJS 1.5.4 (MIT-Lizenz) für den Mehrspieler-Modus; muss beim Hosten neben `index.html` liegen
- `docs/SCHRIFTEN_LIZENZ.txt` – Lizenz der Schriften Nunito und Pixelify Sans; sie stecken direkt im Spiel, beim Spielen wird nichts von Google geladen

## Inhalt

- **Labor:** 7 Versuche an 12 Stoffen: Temperaturkurve (Schmelz- und Siedetemperatur aus dem Diagramm ablesen), Löslichkeit, Dichte (aus m und V berechnen), Leitfähigkeit, Magnetismus, Brennprobe, Universalindikator (sauer/neutral/alkalisch). Rückmeldungen gehen auf typische Fehler ein, z. B. vertauschte Plateaus, V : m statt m : V, „alle Metalle sind magnetisch“.
- **Beobachtung vor Deutung:** Bei den Ja/Nein-Versuchen wählen die Lernenden erst, was sie beobachtet haben, dann die Deutung. Nach einer falschen Antwort muss der Versuch erneut angesehen werden – Raten lohnt sich nicht.
- **Rätselproben:** Unbekannte Probe aus einer Gruppe ähnlich aussehender Stoffe (weiße Feststoffe, farblose Flüssigkeiten, silbrige Metalle). Nur 4 Portionen pro Probe, Benennen erst möglich, wenn die Ergebnisse eindeutig sind; falsches Benennen kostet einen Rätselpunkt. Belohnung: Stufenaufstieg, bei 3 Punkten das seltene Kristallo, bei 5 das legendäre Atomion.
- **Forscherbuch:** 95 Einträge, die nur durch richtig ausgewertete Versuche gefüllt werden.
- **Stoffmon:** 9 Arten in der Wildnis plus 2 Belohnungs-Stoffmon, jede mag Stoffe mit bestimmten Eigenschaften (z. B. „schmilzt unter 0 °C“, „Dichte kleiner als Wasser“). Anbieten geht nur, wenn die Eigenschaft im Forscherbuch steht.
- **Begleiter:** Im Menü unter „Team“ lässt sich ein Stoffmon mit „Mitnehmen“ auswählen; es läuft dann auf der Karte hinter der Spielfigur her (in allen Welten). Die Wahl wird auf dem Gerät gespeichert, aber nicht im Fortsetzungs-Code.
- **Arena:** Quizkampf mit gemischten Fragen (Aggregatzustand bei gegebener Temperatur, Dichte-Rechnung, passender Versuch zum Unterscheiden zweier Stoffe …).

## Erweiterung „Salzhafen“: Gemische und Trennverfahren

Eigene Karte mit eigenem Trennlabor, wird nach dem Arena-Sieg freigeschaltet (Bus am östlichen Ende der Hauptstraße). Inhalt:

- Gemische einordnen: Gemenge, Suspension, Emulsion (heterogen), Lösung (homogen)
- 8 Trennverfahren: Sieben, Magnettrennung, In Wasser lösen, Absetzen & Dekantieren, Filtrieren, Eindampfen, Destillieren, Scheidetrichter – jeweils mit der genutzten Stoffeigenschaft
- 7 Aufträge der Leute im Hafen (u. a. Salz aus Meerwasser, Trinkwasser durch Destillieren, Öl vom Wasser, Streusalz in drei Schritten) und als Abschluss der „Hafenschlamm“ (Eisen, Sand, Salz zurückgewinnen) mit der Trennmeister-Medaille
- 4 Küsten-Stoffmon, die nur Reinstoffe fressen – Gemische werden abgelehnt
- Ein falsch gewähltes Verfahren wird trotzdem vorgeführt („Alles läuft durch den Filter“) und als Fehler gezählt.

**Direktstart:** Auf dem Titelbild „Erweiterung ‚Salzhafen‘ direkt starten“ mit dem Erweiterungs-Code (Standard: `SALZHAFEN`, änderbar in `CONFIG.dlcCode`; er steht auch in der Lehrkraft-Ansicht).

## Erweiterung „Funkenstadt“: Chemische Reaktion (Inhaltsfeld 2, Jg. 7)

Eigene Karte mit Reaktionslabor, Bus ab Salzhafen (nach der Trennmeister-Prüfung) oder per Direktstart. Konzept und Lehrplanbezug: `docs/PLAN_Erweiterung_Chemische_Reaktion.md`. Fünf Kapitel mit 20 Aufträgen (etwa 3–5 Stunden):

1. **Der Funke ist weg:** Chemische Reaktion oder physikalischer Vorgang? Reaktionslabor (Sicherheit → Vermutung → Beobachtung → Protokoll), Sortier-Rush, Spurensuche
2. **Neu aus Alt:** Reaktionsschemata in Worten (Schema-Werkstatt), Duell mit Schmiedemeisterin Ferda
3. **Energie im Spiel:** Energieumwandlungen (Energiewandler-Werkstatt), Prüfung bei Volta
4. **Der Anstoß:** Aktivierungsenergie im Anstoß-Minispiel und im Berg-Diagramm, Prüfung bei Flora
5. **Das Ewige Licht:** Reaktionen im Alltag erkennen (Foto-Modus), Stadtrat (begründet bewerten), Meisterprüfung, Finale gegen Prof. Inert

Dazu 8 wilde Stoffmon, die nur bestimmte *Reaktionen* aus dem Reaktionsbuch fressen, das seltene Fenix (nach 3 Rätselfällen) und das legendäre Energeon (Finale). Sauerstoff und Verbrennung als Reaktion mit Sauerstoff sind dort bewusst ausgeklammert; sie folgen in Glutheim.

**Kompetenz-Ampel:** Jede Aufgabe wird einem Bereich des Kernlehrplans zugeordnet. Kolbenhausen (IF 1): E2/E5 Beobachten und deuten, E4/E5/K1 Messbare Eigenschaften ermitteln, UF2/UF3 Stoffe nach Eigenschaften ordnen, UF1/UF2 Reinstoffe identifizieren, UF1 Fachwissen. Salzhafen (IF 1): UF2/UF3 Gemische einordnen, E1–E4 Trennverfahren planen, UF2 genutzte Stoffeigenschaft, UF2/UF3 Reinstoffe erkennen. Funkenstadt (IF 2): UF2/UF3, UF1/K1, UF1, UF1, E4/E5/K1, E2/UF4, B1/K4. Gezählt wird jeweils der erste Versuch einer Aufgabe. Lernende sehen ihre Ampel im Menü unter „Kompetenzen“, die Lehrkraft je Welt als eigene Tabelle unter der Auswertung (grün ab 75 %, gelb ab 50 %, ab 3 Aufgaben je Bereich) und als Spalten im Excel-Export.

**Direktstart:** Erweiterungs-Code `FUNKEN` (änderbar in `CONFIG.dlcCode3`), auf dem Titelbild unter „Erweiterung direkt starten“, gemeinsam mit dem Salzhafen-Code.

## Erweiterung „Glutheim“: Verbrennung (Inhaltsfeld 3)

Eigene Karte mit Brennlabor, Bus ab Funkenstadt (nach der Funkenstadt-Medaille) oder per Direktstart. Fünf Kapitel mit 19 Aufträgen:

1. **Was brennt da?** Luftbestandteile (Luft-Rätsel bei Wetterforscherin Lu), Verbrennung als Reaktion mit Sauerstoff, Zündtemperatur und Zerteilungsgrad im Brennlabor
2. **Element oder Verbindung?** Elemente/Verbindungen sortieren (Apothekerin Elementa), Oxidbildung in Wortgleichungen (Oxid-Schmiede)
3. **Unsichtbare Gase:** Nachweisreaktionen für Sauerstoff (Glimmspan), Wasserstoff (Knallgasprobe), Kohlenstoffdioxid (Kalkwasser) und Wasser (Watesmo-Papier), danach unbekannte Proben bestimmen (Nachweis-Station)
4. **Die Waage lügt nicht:** Erhaltung der Masse (offene und geschlossene Waage), einfaches Atommodell nach Dalton mit Kugeln und Wortgleichungen, ohne Formeln (Atom-Werkstatt)
5. **Wasser als Oxid:** Analyse (Wasserzerlegung) und Synthese (Knallgas), Umkehrbarkeit; Feuerwehr-Einsätze mit Branddreieck (B2/B3/K4: richtig handeln *und* begründen, Fakt/Meinung unterscheiden), Energie-Rat zu Wasserstoff als Energiespeicher (B1); Brandmeister-Prüfung und Finale gegen Dr. Phlogo und seine Phlogiston-Behauptungen

Das Brennlabor hat 12 Versuche (Sicherheit → Vermutung → Beobachtung → Deutung), u. a. Kerze unter dem Glas, Eisenwolle vs. Eisennagel, Magnesium, Holzkohle, Wasserzerlegung. Statt des Reaktionsbuchs gibt es die **Stoffkartei** (15 Stoffe: Element/Verbindung, Zustand, brennbar, Oxid …). 8 neue Stoffmon fressen Stoffe mit bestimmten Eigenschaften aus der Kartei, dazu das seltene Kugeli (Atom-Werkstatt fehlerfrei) und das legendäre Oxygenia (Finale). Zündtemperaturen sind als Richtwerte („ca.“) angegeben.

**Kompetenz-Ampel Glutheim (IF 3):** UF1/UF4 Luftbestandteile, UF2/UF3 Elemente und Verbindungen, UF3 Oxidbildung, UF1 Zündtemperatur/Zerteilungsgrad, E4 Nachweisreaktionen, E4/E5 Versuche auswerten, E3/E5–E7/K3 Masse und Atommodell, UF1 Analyse/Synthese, B2/B3/K4 Brandschutz, B1 Wasserstoff.

**Liga:** drei neue Trainer in Glutheim (Fiona, Köhler Kurt, Chemikerin Chiara). Der Champion-Kampf bei Prof. Kolbe verlangt jetzt 12 Siege; wer den Champion schon besiegt hat, behält den Titel.

**Direktstart:** Erweiterungs-Code `GLUT` (änderbar in `CONFIG.dlcCode4`).

## Erweiterung „Erzberg“: Metalle und Metallgewinnung (Inhaltsfeld 4)

Bergbau- und Hüttenstadt mit Hüttenlabor, Bus ab Glutheim (nach der Glutheim-Medaille) oder per Direktstart. Fünf Kapitel mit 21 Aufträgen:

1. **Glanz aus dem Stein:** Silberoxid zerfällt beim Erhitzen (Glimmspanprobe), Kupferoxid nicht. Im Reaktions-Sortierer bei Probiererin Sina ordnet man Reaktionen als Oxidbildung oder Zerlegung ein (UF3).
2. **Edel oder unedel?** Vier Metalle in der Flamme (Magnesium, Eisenwolle, Kupfer, Gold), dazu Zinkpulver als Zusatz. Bei Goldschmied Jasper legt man die Metall-Reihe von unedel nach edel und ordnet jedes Metall als edel oder unedel ein (UF2/UF3).
3. **Wer nimmt den Sauerstoff?** Kupferoxid mit Kohlenstoff und mit Eisen, dazu Kupferoxid mit Silber als Gegenprobe ohne Reaktion. Im Versuchsplaner bei Hugo wählt man für ein Metalloxid den Partner, stellt eine Hypothese auf und schreibt die Wortgleichung (E3/E4). In Adas Modell-Werkstatt erklärt man die Sauerstoffübertragung im Kugelmodell mit Donator und Akzeptor, ohne Formeln (E6).
4. **Feuer, Erz und Eisen:** Hochofen beschicken und abstechen, Thermitverfahren als Lehrerversuch. Bei Museumsleiterin Hedda ordnet man den Zeitstrahl von der Kupferzeit bis zum Aluminium-Zeitalter und erklärt, warum unedle Metalle erst später genutzt wurden (E7).
5. **Schrott ist Schatz:**
   - Versuch „Magnesium in Kohlenstoffdioxid“.
   - Vier Metallbrand-Einsätze: richtig löschen und mit Fakten begründen (B3).
   - Recycling-Rat zu Ressourcen und Energie, dazu „Mein Konsum“ mit Handy, Getränkedose und Pausenbrot (B1/B4/K4).
   - Bergmeister-Prüfung und Finale gegen Alchemist Aurelius.

Statt Stoffkartei gibt es die **Metallkartei** (16 Stoffe: Element/Verbindung, edel/unedel, Metalloxid). Dazu kommen 8 neue Stoffmon:
- 6 wilde Stoffmon, die Stoffe mit bestimmten Eigenschaften aus der Kartei fressen,
- das seltene Thermi (alle 6 Versuche geplant),
- das legendäre Aurix (Finale).

Kupfer zählt im Spiel zu den edlen Metallen (mit dem Hinweis „Halbedelmetall“).

**Kompetenz-Ampel Erzberg (IF 4):**
- UF3 Zerlegung von Metalloxiden
- UF2/UF3 edle und unedle Metalle
- E3/E4 Versuche planen
- E6 Sauerstoffübertragung
- E4/E5 Versuche auswerten
- E7 Metallgewinnung und Geschichte
- B1/B4/K4 Recycling und Konsum
- B3 Metallbrände

**Liga:** drei neue Trainer in Erzberg (Steigerin Hanne, Schmied Kalle, Ingenieurin Selma). Der Champion-Kampf verlangt jetzt 15 Siege; wer den Champion schon besiegt hat, behält den Titel.

**Direktstart:** Erweiterungs-Code `ERZ` (änderbar in `CONFIG.dlcCode5`).

## Erweiterung „Neonstadt“: Elemente und ihre Ordnung (Inhaltsfeld 5)

Stadt der Leuchtröhren mit Elementlabor, Bus ab Erzberg (nach der Erzberg-Medaille) oder per Direktstart. Baron Wirrwarr hat die große Tafel des Periodensystems durcheinandergebracht. Fünf Kapitel mit 22 Aufträgen:

1. **Die wilden Metalle:** Natrium schneiden, Natrium in Wasser, Lithium/Natrium/Kalium im Vergleich, Flammenfärbung; Alkali-Prüfung (UF3).
2. **Gefährliche Schönheiten:**
   - Halogene im Vergleich (Fluor nur in der Tabelle), Iod sublimieren als Zusatz, Natrium und Chlor als Lehrerversuch.
   - Edelgase in Leuchtröhren.
   - Familien-Sortierer bei Archivar Ordo (UF3).
   - „Wo steckt’s drin?“: Vorkommen und Nutzen von Elementen im Alltag (UF1).
3. **Ordnung ins Chaos:**
   - Periodensystem bauen: Alkalimetalle, Halogene und Edelgase nach Familie und Atommasse ordnen (UF3/UF4/K3).
   - Prognose-Werkstatt: Eigenschaften von Rubidium, Astat, Xenon, Fluor, Caesium und Krypton aus der Stellung im Periodensystem vorhersagen und begründen (E3).
   - Unbekannte Elemente nur nach ihren Eigenschaften einer Familie zuordnen.
4. **Blick ins Atom:**
   - Rutherfords Streuversuch als Simulation.
   - Modell-Zeitreise: Kugelmodell, Rosinenkuchen-, Kern-Hülle- und Schalenmodell ordnen und ihre Aussagekraft beurteilen (E2/E6/E7).
   - Atomschmiede: Protonen, Neutronen und Elektronen aus Ordnungszahl und Massenzahl.
5. **Schalen und Schätze:**
   - Schalen-Werkstatt: Elektronenkonfiguration aus dem Periodensystem ablesen (vereinfachtes Schalenmodell 2, 8, 8, 2 bis Calcium; Periode = Schalen, Hauptgruppe = Außenelektronen).
   - Rohstoff-Rat zu Helium und Lithium, dazu „Mein Konsum“ (B3).
   - Elementmeister-Prüfung und Finale gegen Baron Wirrwarr.

Statt Stoffkartei gibt es die **Elementkartei** (13 Stoffe mit Familie, Ordnungszahl und Außenelektronen). Dazu kommen 8 neue Stoffmon:
- 6 wilde Stoffmon,
- das seltene Heli (alle 6 Atome in der Atomschmiede gebaut),
- das legendäre Periodix (Finale).

**Kompetenz-Ampel Neonstadt (IF 5):**
- UF3 Elementfamilien
- UF1 Vorkommen und Nutzen
- UF3/UF4/K3 Periodensystem
- E3 Vorhersagen
- E2/E4 Versuche auswerten
- E2/E6/E7 Atommodelle
- UF3/K3 Atombau und Elektronenkonfiguration
- B3 Ressourcen schonen

**Liga:** drei neue Trainer in Neonstadt (Glasbläserin Gesa, Salzsieder Sami, Physiker Pavel). Der Champion-Kampf verlangt jetzt 18 Siege; wer den Champion schon besiegt hat, behält den Titel.

**Direktstart:** Erweiterungs-Code `NEON` (änderbar in `CONFIG.dlcCode6`).

## Erweiterung „Kristalltal“: Salze und Ionen (Inhaltsfeld 6)

Salinen- und Bergwerksort mit Salzlabor, Bus ab Neonstadt (nach der Neonstadt-Medaille) oder per Direktstart. Marktschreier Salvatore verkauft „Wundersalz“: mal mehr, mal weniger Chlor, und je mehr man isst, desto gesünder. Fünf Kapitel mit 23 Aufträgen:

1. **Kristalle im Berg:** Salzkristalle unter der Lupe, Leitfähigkeit von festem Salz, Salzlösung, Zuckerlösung und destilliertem Wasser, Salzschmelze als Lehrerversuch; Stoff-Sortierer (Salz, Metall oder keins von beiden); Salz-Prüfung (UF1).
2. **Die Ionenschmiede:**
   - Ionenschmiede: Elektronen abgeben oder aufnehmen, bis die Außenschale wie bei einem Edelgas besetzt ist; dann das Ion benennen (Na⁺, Mg²⁺, Al³⁺, K⁺, F⁻, Cl⁻, O²⁻, S²⁻).
   - Natrium und Chlor als Video, Energie-Werkstatt: Salzbildung Schritt für Schritt mit Reaktionsgleichung in Ionenschreibweise und Energiebetrachtung (UF2).
3. **Das Ionengitter:**
   - Hammer-Test mit Gittermodell: Warum Salze spröde sind.
   - Formel-Puzzle: Ionen so kombinieren, dass die Ladungen sich ausgleichen, dann die Verhältnisformel wählen (NaCl, MgCl₂, CaO, K₂S, AlCl₃, Al₂O₃).
   - Gleichungs-Werkstatt: Koeffizienten einstellen, bis links und rechts gleich viele Atome stehen (mit Atom-Zähltabelle).
   - Stoff-Sortierer Stufe 2: unbekannte Stoffe nur nach ihren Eigenschaften.
4. **Waage und Sole:**
   - Magnesium verbrennt auf der Waage; Verhältnis-Detektiv: Gesetz der konstanten Massenverhältnisse, aus Messwerten und Atommassen die Verhältnisformel herleiten (MgO, Cu₂S, NaCl; E6/E7/K1).
   - Meerwasser eindampfen; Gehalts-Labor: Massenanteil aus Eindampf-Messwerten (Atlantik, Sole, Ostsee, Mineralwasser; E4).
5. **Salz im Alltag:**
   - Etiketten-Check bei Dr. Mina (Tagesmenge etwa 6 g, Fertiggerichte, Iodsalz).
   - Salz-Rat und „Mein Salz-Alltag“: Nutzen und Risiken von Speisesalz, Streusalz und Dünger (B1); Zusatzversuch Salz auf Eis.
   - Salzmeister-Prüfung und Finale gegen Marktschreier Salvatore.

Statt Stoffkartei gibt es die **Salzkartei** (13 Stoffe und Ionen mit Formel, Art und Löslichkeit). Dazu kommen 8 neue Stoffmon:
- 6 wilde Stoffmon (Salzkaverne und Bergwerk),
- das seltene Leiti (alle 6 Formel-Puzzles gelöst),
- das legendäre Halitor (Finale).

**Kompetenz-Ampel Kristalltal (IF 6):**
- UF1 Eigenschaften von Salzen mit Ionen erklären
- UF1 Ionenbildung, Kationen und Anionen
- UF2 Salzbildung, Energie, Ionenschreibweise
- UF2/K1 Verhältnisformeln und Reaktionsgleichungen
- E6/E7/K1 Gesetz der konstanten Massenverhältnisse
- E4 Salzgehalt durch Eindampfen bestimmen
- E4/E5 Versuche im Salzlabor auswerten
- B1 Salze im Alltag reflektieren

**Liga:** drei neue Trainer in Kristalltal (Bergfrau Berit, Elektriker Emil, Streumeister Sören). Der Champion-Kampf verlangt jetzt 21 Siege; wer den Champion schon besiegt hat, behält den Titel.

**Direktstart:** Erweiterungs-Code `KRISTALL` (änderbar in `CONFIG.dlcCode7`).

## Erweiterung „Voltaburg“: Chemische Reaktionen durch Elektronenübertragung (Inhaltsfeld 7)

Stadt der Batterien und Ladestationen mit Redoxlabor, Bus ab Kristalltal (nach der Kristalltal-Medaille) oder per Direktstart. Graf Kurzschluss hat das Kabel zum Umspannwerk durchgeknipst und behauptet, Oxidation gehe nur mit Sauerstoff und eine Batterie sei ein Tank voller Strom. Fünf Kapitel mit 23 Aufträgen:

1. **Kupfer aus dem Nichts:** Eisennagel in Kupfersulfatlösung, Zinkblech in Kupfersulfatlösung, der Silberbaum; Oxi-Sortierer (Oxidation, Reduktion oder keine Elektronenübertragung); Oxi-Prüfung (UF3).
2. **Wer gibt, wer nimmt?**
   - Teilgleichungs-Werkstatt: Elektronen links oder rechts ergänzen, bis die Ladung auf beiden Seiten stimmt, dann Oxidation oder Reduktion bestimmen (UF1/UF3).
   - Donator-Akzeptor-Werkstatt: Donator, Akzeptor und Gesamtgleichung (E6).
   - Versuchsplaner: Versuch planen, alle Metalle (Zn, Fe, Cu, Ag) in den Lösungen der anderen Metall-Ionen testen und die Ionen nach ihrer Fähigkeit zur Elektronenaufnahme ordnen (E3/E4).
3. **Strom aus Stoffen:** Daniell-Element mit Elektronenfluss, Zitronenbatterie, Element-Werkstatt (Minuspol, Pluspol, Elektronenrichtung, Spannung; UF2/UF4), Oxi-Sortierer Stufe 2 mit Vorgängen in Batterien und bei der Elektrolyse.
4. **Stoffe aus Strom:** Elektrolyse von Zinkiodid, Zinkiodid-Akku laden und entladen, Energie-Werkstatt (freiwillig oder erzwungen, Umkehrbarkeit, Energieerhaltung; UF2/UF4).
5. **Energie für unterwegs:**
   - Quellen-Werkstatt: Aufbau und Funktion von Alkali-Mangan-Batterie, Lithium-Ionen-Akku und Brennstoffzelle (UF1), Zusatzversuch Brennstoffzelle.
   - Energiequellen-Rat und „Meine Energiequelle“: Kriterien für Batterien und Akkus im Alltag (B2/B3/K2).
   - Redoxmeister-Prüfung und Finale gegen Graf Kurzschluss.

Statt Stoffkartei gibt es die **Redoxkartei** (13 Metalle, Ionen und Stoffe mit Formel und Stellung in der Redoxreihe). Dazu kommen 8 neue Stoffmon:
- 6 wilde Stoffmon (Spannungsfeld und Schrottplatz),
- das seltene Elektroni (alle 8 Teilgleichungen aufgestellt),
- das legendäre Redoxor (Finale).

**Kompetenz-Ampel Voltaburg (IF 7):**
- UF3 Oxidation und Reduktion einordnen
- UF1 Metallatome und Metallionen, Teilgleichungen
- E6 Donator-Akzeptor-Prinzip
- E3/E4 Experimente planen und durchführen
- UF2/UF4 Galvanisches Element
- UF2/UF4 Elektrolyse und Akku laden
- UF1 Batterie, Akku, Brennstoffzelle
- B2/B3/K2 Energiequellen im Alltag bewerten

**Liga:** drei neue Trainer in Voltaburg (Batteriesammlerin Jule, Techniker Theo, Zellforscherin Zora). Der Champion-Kampf verlangt jetzt 24 Siege; wer den Champion schon besiegt hat, behält den Titel.

**Direktstart:** Erweiterungs-Code `VOLTA` (änderbar in `CONFIG.dlcCode8`).

## Erweiterung „Wolkenfels“: Molekülverbindungen (Inhaltsfeld 8)

Bergdorf mit Wetterwarte und Molekül-Labor, Bus ab Voltaburg (nach der Voltaburg-Medaille) oder per Direktstart. Nebelfürst Nimbus hat alles in Nebel gehüllt und behauptet, Wasser sei ein Salz, Wassermoleküle seien gerade und Katalysatoren würden verbraucht. Fünf Kapitel mit 24 Aufträgen:

1. **Geteilte Elektronen:** Zucker und Salz erhitzen, Chlorknallgas-Reaktion; Bindungs-Sortierer (Ionenverbindung, Molekülverbindung oder keins von beiden); Lewis-Baukasten: für 9 Moleküle (H₂, Cl₂, HCl, H₂O, NH₃, CH₄, O₂, N₂, CO₂) Valenzelektronen zählen und bindende und freie Elektronenpaare verteilen, bis jedes Atom Edelgaskonfiguration hat; Bindungs-Prüfung (UF1).
2. **Moleküle in 3D:** Luftballon-Modell; Raumform-Werkstatt: Elektronenpaar-Bereiche zählen, Form bestimmen (tetraedrisch, pyramidal, gewinkelt, linear) und das Kugel-Stab-Modell drehen (E6/K1); Modell-Vergleich (Lewis-Formel, Kugel-Stab-, Kalottenmodell, Summenformel; B1/K1/K3); Raumform-Prüfung.
3. **Das besondere Wasser:** abgelenkter Wasserstrahl, schwimmendes Eis; Dipol-Werkstatt (Elektronegativität, Teilladungen) und Wasser-Werkstatt (Wasserstoffbrücken, Siedetemperaturen, „Ähnliches löst sich in Ähnlichem“; E2/E6); Bindungs-Sortierer Stufe 2 mit unbekannten Stoffen; Wasser-Prüfung.
4. **Kalt und warm:** Kältepack (Ammoniumnitrat) und Wärmepack (Calciumchlorid); Energie-Waage: Gitterenergie und Hydratationsenergie vergleichen (E1/E2/E6); Energie-Prüfung.
5. **Die Fabrik am Fluss:**
   - Braunstein als Katalysator, Fabrik-Werkstatt (Ammoniak-Synthese, Energiediagramm mit und ohne Katalysator; UF1/UF2/E6).
   - Verfahrens-Rat und „Meine Kriterien“: Dünger, Power-to-Gas und Katalysatoren bewerten (B2/K2).
   - Molekülmeister-Prüfung und Finale gegen Nebelfürst Nimbus.

Statt Stoffkartei gibt es die **Molekülkartei** (13 Stoffe mit Formel, Bindungsart, Polarität und Raumform). Dazu kommen 8 neue Stoffmon:
- 6 wilde Stoffmon (Nebelwiese und Felsgrat),
- das seltene Kalotti (alle 6 Raumformen bestimmt),
- das legendäre Aquarion (Finale).

**Kompetenz-Ampel Wolkenfels (IF 8):**
- UF1 Elektronenpaarbindung und Lewis-Schreibweise
- E6/K1 Räumliche Struktur (Elektronenpaarabstoßung)
- B1/K1/K3 Molekülmodelle vergleichen
- E2/E6 Dipol, Wasserstoffbrücken, Wasser
- E1/E2/E6 Temperaturänderung beim Lösen
- UF1/UF2/E6 Synthese und Katalysator
- E4/E5 Versuche im Molekül-Labor auswerten
- B2/K2 Technische Verfahren bewerten

**Liga:** drei neue Trainer in Wolkenfels (Bergsteigerin Olga, Wetterfrosch Piet, Chemikerin Ronja). Der Champion-Kampf verlangt jetzt 27 Siege; wer den Champion schon besiegt hat, behält den Titel.

**Direktstart:** Erweiterungs-Code `WOLKE` (änderbar in `CONFIG.dlcCode9`).

## Erweiterung „Sauerbrunn“: Saure und alkalische Lösungen (Inhaltsfeld 9)

Kurort mit Sauerbrunnen, Tropfsteinhöhle und Schwimmbad, Bus ab Wolkenfels (nach der Wolkenfels-Medaille) oder per Direktstart. Wunderheiler Basilius verkauft „basisches Wunderwasser“ und „Entsäuerungskuren“ und behauptet, Säuren seien immer Gift und natürliche Mittel nie gefährlich. Fünf Kapitel mit 26 Aufträgen:

1. **Sauer, neutral, alkalisch:** Rotkohlsaft als Indikator; pH-Werkstatt: die Farbe des Universalindikators an der Farbskala ablesen und sauer, neutral oder alkalisch zuordnen (8 Lösungen); Verdünnungsreihe: Salzsäure und Natronlauge Schritt für Schritt 1 : 10 verdünnen und den neuen pH-Wert vorhersagen; pH-Sortierer für Alltagsstoffe; pH-Prüfung (E4/E5/K1).
2. **Was Säuren gemeinsam haben:** Leitfähigkeit, Magnesium in Salzsäure mit Knallgasprobe, Säure auf Kalk mit Kalkwasser, Natronlauge und Fett; Ionen-Werkstatt zu H₃O⁺, OH⁻ und hydratisierten Ionen (UF1, E4/E5/E6); Ionen-Prüfung.
3. **Protonen auf Wanderschaft:** Ammoniak-Springbrunnen; Protonen-Werkstatt: bei 6 Reaktionen Säure (Protonendonator) und Base (Protonenakzeptor) antippen und die Produkte wählen (UF1/UF3); Trickfilm-Studio „Chlorwasserstoff in Wasser“; pH-Sortierer Stufe 2 (Säure, Base oder weder noch); Protonen-Prüfung.
4. **Neutralisation:**
   - Titration mit Hypothese: Stoffmenge berechnen (n = c · V), vorhersagen, wie viel Natronlauge man braucht, dann Milliliter für Milliliter titrieren, mit Bromthymolblau und pH-Kurve (E3/E4).
   - Eindampfen (Kochsalz bleibt zurück), Neutralisations-Werkstatt (Salzbildung, Sodbrennen, Neutralisationswärme).
   - Trickfilm-Studio „Neutralisation“: vier Bilder der Teilchenebene ordnen, beschriften und abspielen (E6/K3).
5. **Gefahr im Haushalt:**
   - Video „Erst das Wasser, dann die Säure“, Haushalts-Check mit Gefahrenpiktogrammen und Schutzmaßnahmen (B3).
   - Werbe-Check: stimmt, irreführend oder falsch? „Meine Entscheidung“ zu Rohrreiniger, Entkalker und Wunderwasser (B1/K2).
   - Säure-Base-Prüfung und Finale gegen Wunderheiler Basilius.

Statt Stoffkartei gibt es die **pH-Kartei** (15 Lösungen, Ionen und Feststoffe mit pH-Wert, Gefahr und Leitfähigkeit). Dazu kommen 8 neue Stoffmon:
- 6 wilde Stoffmon (Kurpark und Höhlengang),
- das seltene Rotkohli (alle 8 pH-Werte gemessen),
- das legendäre Neutralon (Finale).

**Kompetenz-Ampel Sauerbrunn (IF 9):**
- E4/E5/K1 pH-Wert bestimmen, pH-Skala und Verdünnung
- E4/E5/E6 Eigenschaften saurer und alkalischer Lösungen
- UF1 Hydratisierte Ionen: H₃O⁺ und OH⁻
- UF1/UF3 Protonenabgabe und -aufnahme (Säure-Base)
- UF1/E3/E4 Neutralisation, Stoffmenge und Titration
- E6/K3 Neutralisation auf Teilchenebene darstellen
- B3 Risiken abwägen, Sicherheitsmaßnahmen begründen
- B1/K2 Aussagen in Medien kritisch prüfen

**Liga:** drei neue Trainer in Sauerbrunn (Kurgast Kuno, Taucherin Smilla, Säureforscher Arvid). Der Champion-Kampf verlangt jetzt 30 Siege; wer den Champion schon besiegt hat, behält den Titel.

**Direktstart:** Erweiterungs-Code `SAUER` (änderbar in `CONFIG.dlcCode10`).

## Erweiterung „Kettenstadt“: Organische Chemie (Inhaltsfeld 10)

Stadt mit Raffinerie, Biogashof, Recyclinghof und Klimastation, Bus ab Sauerbrunn (nach der Sauerbrunn-Medaille) oder per Direktstart. Konsul Konsum will alles verbrennen und wegwerfen: „Plastik ist Plastik, CO₂ ist harmlos, Bio ist immer gut.“ Fünf Kapitel mit 25 Aufträgen:

1. **Ketten aus Kohlenstoff:** Raffineriegase im Kältebad (Video); Molekül-Baukasten: für 6 Alkane die Zahl der C- und H-Atome einstellen, danach Strukturformel und Zickzack-Kette bzw. Tetraeder (UF2, E6/K1); Siede-Diagramm: Siedetemperaturen von Pentan bis Octan vorhersagen, jeder richtige Wert wird ein Messpunkt (E4/E5/E6); Namens-Werkstatt; Alkan-Prüfung.
2. **Alkohol ist kein Alkan:** Alkohole und Wasser, „Wasser oder Benzin?“; Siede-Diagramm der Alkanole im Vergleich zu den Alkanen; Alkanol-Werkstatt (Hydroxygruppe, Wasserstoffbrücken, Löslichkeit); Stoffklassen-Sortierer Stufe 1 (Alkan, Alkanol oder keins, UF3); Alkanol-Prüfung.
3. **Feuer und Klima:** Erdgas verbrennt (Wasser und CO₂ nachweisen), Treibhaus-Modell, Biogas aus Gülle (Video); Datenkarten: Brennstoffe nach CO₂ pro kWh ordnen, daraus entsteht ein Balkendiagramm (gerundete Richtwerte nach Umweltbundesamt, E5/K2); Kohlenstoffkreislauf-Puzzle (UF4); Klima-Werkstatt zu CO₂, CH₄ und N₂O (UF1); Klima-Prüfung.
4. **Plastikwelt:** Kunststoffe erhitzen und dehnen, Schwimm-Sink-Trennung; Kunststoff-Werkstatt mit Struktur-Modellen (Thermoplast, Duroplast, Elastomer), Polymerisation und Recycling-Codes (UF2/E6); Sortierer Stufe 2 (Kunststofftypen); Kunststoff-Prüfung.
5. **Die große Abwägung:**
   - Rollenkarten: Argumente aus dem Bürgerforum als ökologisch, ökonomisch oder ethisch einordnen (B4/K4).
   - Abwägungs-Waage (Trinkflasche, Einkaufstüte): Kriterien selbst gewichten, ein Produkt wählen und mit einem Fakt zum wichtigsten Kriterium begründen. Geprüft wird nicht die Wahl, sondern ob die Begründung ein Fakt ist und zur eigenen Gewichtung passt (B3/B4).
   - Kohlenstoff-Prüfung und Finale gegen Konsul Konsum.

Statt Stoffkartei gibt es die **Kohlenstoffkartei** (13 Alkane, Alkanole, Gase, Energieträger und Kunststoffe mit Stoffklasse und Siedetemperatur). Dazu kommen 8 neue Stoffmon:
- 6 wilde Stoffmon (Ölfeld und Maisfeld),
- das seltene Fotosynthi (Kreislauf-Puzzle gelöst),
- das legendäre Karbonix (Finale).

**Kompetenz-Ampel Kettenstadt (IF 10):**
- UF2/E6/K1 Alkane benennen und räumlich bauen
- UF3 Stoffklassen zuordnen (Alkan, Alkanol)
- E4/E5/E6 Siedetemperatur und Löslichkeit ermitteln und erklären
- UF1 Treibhausgase und ihre Ursprünge
- UF4 Kohlenstoffkreislauf
- E5/K2 Daten zu Energieträgern vergleichen
- UF2/E6 Kunststoffe: Struktur, Eigenschaften, Verwendung
- B3/B4/K4 Energieträger und Produkte abwägen

**Liga:** drei neue Trainer in Kettenstadt (Tankwart Tobi, Landwirt Hannes, Recyclerin Romy). Der Champion-Kampf verlangt jetzt 33 Siege; wer den Champion schon besiegt hat, behält den Titel. Liga-Fortschritt und Truhen werden ab dieser Version ohne JavaScript-Bitoperatoren gespeichert, damit mehr als 31 Einträge möglich sind.

**Direktstart:** Erweiterungs-Code `KETTE` (änderbar in `CONFIG.dlcCode11`).

## Abschluss-Finale „Gipfeltreffen“ (alle Inhaltsfelder)

Nach der Kettenstadt-Medaille kommt Post von Prof. Kolbe: Alle neun Gegenspieler (Prof. Inert bis Konsul Konsum) sind in Kolbenhausen aufgetaucht. Prof. Kolbe öffnet dort das Gipfeltreffen; es gibt keine neue Karte. Ältere Spielstände mit Kettenstadt-Medaille haben es sofort.

1. **Der Reigen der Gegenspieler:** Die neun Gegenspieler kommen nacheinander, jeder mit einer zufälligen Behauptung aus seiner Welt (vorhandene Fakt/Meinung/falsch-Aufgaben). Man hat 3 Herzen. Bei einem Fehler erscheint die Erklärung, und der Gegenspieler kommt später mit einer anderen Behauptung wieder.
2. **Alles hängt zusammen:** drei Sortier-Stationen zu den Basiskonzepten. Die Stoffe und Vorgänge stammen aus allen Welten, jede Karte zeigt die Herkunft.
   - *Stoff-Landkarte* (Struktur der Materie): Metall, Salz oder Molekülverbindung, 9 Karten aus 13, nötig 7.
   - *Wer gibt, wer nimmt?* (Chemische Reaktion, Donator-Akzeptor-Prinzip): Elektronen wandern, Protonen wandern oder keine chemische Reaktion, 9 aus 13, nötig 7.
   - *Energie-Bilanz* (Energie): gibt Energie ab (exotherm) oder braucht dauernd Energie (endotherm), 8 aus 12, nötig 6.
3. **Der letzte Streit:** drei Runden, je eine weltübergreifende Behauptung pro Basiskonzept (aus 12 neuen). Ein Fehler, und man tritt neu an.

Belohnung: Titel „Weltenmeister:in“ und das legendäre Omnion. Das Schlussbild zeigt die elf Welten mit je einem Stern für Arena-Orden bzw. Medaille. Zwei neue Abzeichen: „Weltenmeister:in“ und „Elf Sterne“ (alle zehn Medaillen und der Arena-Orden).

**Kompetenz-Ampel Gipfeltreffen:**
- B1/K4 Fakten von Meinungen und Falschem unterscheiden (Reigen)
- UF3/UF4 Basiskonzept Struktur der Materie
- UF3/UF4 Basiskonzept Chemische Reaktion
- UF3/UF4 Basiskonzept Energie

**Direktstart:** Code `FINALE` (änderbar in `CONFIG.dlcCode12`), etwa für eine Abschlussstunde in Klasse 10. Man startet in Kolbenhausen mit einem Flammi und geht direkt zu Prof. Kolbe.

## Gegen Raten und für die Orientierung

- Bei den Lernaufgaben ist die richtige Antwort nicht mehr verlässlich die längste. Der Selbsttest beim Laden meldet in der Browser-Konsole, wenn sich das wieder einschleicht.
- Rätselfälle: ein Fehlversuch frei. Spurensuche: Belohnung nur ohne Fehlversuch. Foto-Modus: Eine falsche Antwort verwackelt das Foto, ein neuer Versuch geht erst nach einer Minute.
- Reaktionskarten verraten bei Begegnungen nicht mehr, ob es eine chemische Reaktion ist.
- Ein „!“ über Personen oder Türen zeigt in allen elf Welten, wo der nächste Auftrag wartet.
- **Abzeichen-Album** (Menü → „Abzeichen“): 91 Abzeichen aus allen Welten, davon dreizehn für die Liga und drei für den Mehrspieler-Modus. Neue Abzeichen werden gemeldet; sind alle Stoffmon auf Stufe 5, weisen Belohnungen auf das Album hin.
- **Vorlesen:** auf dem Titelbild oder im Menü unter „Hilfe“ einschalten. Dialoge werden dann vorgelesen; in Fenstern liest der gelbe Lautsprecher-Knopf oben den Inhalt vor (Sprachausgabe des Browsers, Qualität je nach Gerät).

## Stoffmon-Kämpfe und Trainer-Liga

- **Kampftypen:** Jedes Stoffmon hat einen von acht Typen (Feuer, Wasser, Kälte, Säure, Lauge, Metall, Strom, Gestein), zum Beispiel Zitrolli → Säure. Der Typ steht auf den Team-Karten.
- **Typen-Tabelle mit Begründung:** 14 Paarungen wirken besonders gut, schwach oder gar nicht (z. B. Wasser löscht Feuer, Strom wirkt nicht gegen Gestein, weil Gestein den Strom nicht leitet). Einen Volltreffer gibt es nur, wenn die Spielerin oder der Spieler aus zwei Begründungen die richtige wählt. Sonst gibt es nur einen normalen Treffer.
- **Kampfbuch** (Kampf-Fenster und Menü → „Team“): sammelt jede entdeckte Paarung mit ihrer Begründung.
- **Arena-Ereignisse:** Jede dritte Runde ändert ein Ereignis die Lage (Hitze, Frost, Magnet, Regen, Gewitter) und stärkt oder schwächt bestimmte Typen. Wer erkennt, welcher Typ geschwächt wird, bekommt +15 KP.
- **Trainer-Liga:** In jeder Welt warten drei Trainer (mit „!“ markiert, ansprechen wie andere Personen). Jeder setzt auf bestimmte Typen. Man wählt bis zu drei Stoffmon. Der erste Sieg gegen einen Trainer hebt das schwächste beteiligte Stoffmon um eine Stufe. Nach allen 33 Siegen fordert Prof. Kolbe in Kolbenhausen zum Champion-Kampf.
- **Balance** (per Simulation abgestimmt): Wer nur rät, gewinnt die späteren Kämpfe selten. Wer die Typen gezielt einsetzt und richtig begründet, gewinnt fast immer. Verlorene Kämpfe lassen sich sofort wiederholen.
- Antworten im Kampf zählen **nicht** in die Kompetenz-Ampeln und den Ergebnis-Code. Liga-Fortschritt und Kampfbuch stehen im Fortsetzungs-Code.

## Charakter und Ausrüstung

- **Figur erstellen:** Nach dem Namen (neues Spiel oder Direktstart) wählt man Hautton, Frisur (Kurz, Lang, Zopf, Locken, Stirnband), Haarfarbe, Augen, Kittel-, T-Shirt- und Hosenfarbe und eine Brille – oder würfelt. Später: Menü → „Charakter“ → „Aussehen ändern“.
- **Charakter-Fenster** (Menü → „Charakter“) im Stil klassischer Rollenspiele: große Figur zum Drehen, sieben Ausrüstungsplätze (Kopf, Augen, Kittel, Hände, Schuhe, Rücken, Werkzeug) plus Begleiter, Inventar mit 61 Teilen in vier Seltenheiten (Gewöhnlich, Selten, Episch, Legendär). Angetippte Teile zeigen, wofür es sie gibt.
- **Woher:** Jedes Teil gehört zu einem Abzeichen (z. B. Schutzbrille für den ersten Versuch, Hafenmeister-Mütze für die Hafenschlamm-Prüfung, Champion-Krone für den Liga-Champion) oder liegt in einer der 33 versteckten Truhen (3 pro Welt; drüberlaufen öffnet sie).
- **Komfort-Boni (nie im Kampf):** Flitzer-Turnschuhe/Raketen-Sneaker (schneller laufen), Gras-Stiefel (seltener wilde Stoffmon im Gras), Glücks-Handschuhe (ein Herz mehr Geduld beim Fangen), Großer Rucksack (eine Portion mehr pro Rätselprobe), Kompass-Brille (Pfeil zum nächsten „!“), Leuchtstab (Pfeil zur nächsten Truhe).
- **Forscher-Stufe:** 1 + Zahl der Abzeichen, mit Titel von „Laborneuling“ bis „Chemie-Legende“.
- Im Mehrspieler-Raum sehen alle das Aussehen und die Ausrüstung der anderen.

## Mehrspieler (live)

- **Raum:** Menü → „Mehrspieler“ → „Raum öffnen“ zeigt einen Code aus vier Buchstaben. Alle anderen geben ihn unter „Einem Raum beitreten“ ein. Den Raum kann ein Kind oder die Lehrkraft öffnen; bis zu 30 Personen.
- **Gemeinsame Karte:** Alle laufen sichtbar mit Namen (und Begleiter-Stoffmon) durch dieselbe Welt. Den Bus nimmt nur, wer den Raum geöffnet hat; dann fahren alle mit. Es werden nur Welten angeboten, die alle schon freigeschaltet haben, und man kann nur einem Raum beitreten, dessen Welt man freigeschaltet hat.
- **Tauschen:** Zu jemandem laufen und A/Leertaste drücken (oder in der Liste „Tauschen“). Beide wählen ein Stoffmon und bestätigen. Seltene und legendäre Stoffmon sind nicht tauschbar, eine Art, die man schon hat, kann man nicht bekommen, und ein Stoffmon bleibt immer.
- **Duell:** Herausforderung annehmen, je bis zu drei Stoffmon wählen. Beide ziehen gleichzeitig, das Gerät mit dem Raum rechnet die Runde aus. Volltreffer nur mit richtiger Begründung, wie in der Liga.
- **Bosskampf:** Nur wer den Raum geöffnet hat, startet ihn (leicht/normal/schwer). Alle kämpfen 3 Minuten gleichzeitig gegen das Wandelmon, das alle 30 Sekunden den Typ wechselt; jeder Treffer zieht vom gemeinsamen KP-Balken ab. Volltreffer mit richtiger Begründung zählen ×2,5, der Rempler prallt fast ab. Wer alle Stoffmon verliert, erholt sich 20 Sekunden und kämpft weiter.
- **Technik:** Verbindung per WebRTC über PeerJS wie bei der Galvani-Station. Der öffentliche Vermittlungsdienst `0.peerjs.com` muss erreichbar sein; danach laufen die Daten direkt zwischen den Geräten. Das Gerät mit dem Raum ist der Schiedsrichter – schließt es den Raum oder verliert die Verbindung, endet der Raum für alle. Ein eigener PeerJS-Server lässt sich in `CONFIG.peer` eintragen.
- Der Mehrspieler-Modus läuft zuverlässig nur in der gehosteten Version (`index.html` + `peerjs.min.js`, z. B. GitHub Pages). Im Claude-Artifact wird PeerJS aus dem Netz nachgeladen; ob die Verbindung dort zugelassen wird, ist nicht sicher.
- Spielstände bleiben auf jedem Gerät. Getauschte Stoffmon und die Mehrspieler-Erfolge stehen im Fortsetzungs-Code. Mehrspieler-Antworten zählen nicht in Kompetenz-Ampeln und Ergebnis-Code.

## Abgabe über Microsoft Forms

1. Formular mit einer Textfrage „Ergebnis-Code“ anlegen (optional „Name“, „Kurs“).
2. In Forms „Vorausgefüllte URL abrufen“, in die Code-Frage `CODE` eintragen (optional `NAME`, `KURS`, `SPEICHER`), Link kopieren.
3. Den Link in `src/stoffmon.html` bei `CONFIG.forms` eintragen und `index.html` neu bauen.

Ohne Link zeigt das Spiel nur „Code kopieren“.

## Lehrkraft-Ansicht

Auf dem Titelbild „Für Lehrkräfte“ oder die Adresse mit `#lehrkraft` öffnen. Die Antwort-Datei aus Forms (Excel `.xlsx` oder `.csv`) einfach in das Ablagefeld ziehen oder über „Datei auswählen“ laden – mehrere Dateien gehen auch. Die Datei wird nur im Browser gelesen, nicht hochgeladen. Alternativ Codes einfügen. Danach „Tabelle für Excel kopieren“.
Die Prüfsumme erkennt Tippfehler und einfaches Verändern, schützt aber nicht vor gezielter Manipulation.

**QR-Karten zum Weiterspielen:** Enthält die Forms-Datei auch die Speicher-Codes (zweite Textfrage mit `SPEICHER` im vorausgefüllten Link), erscheint unter der Tabelle „QR-Karten zum Ausdrucken“. Die Karten zeigen Name, Kurs, Datum und einen QR-Code mit dem neuesten Spielstand jeder Person (9 Karten pro A4-Seite). Scannen mit der iPad-Kamera öffnet Stoffmon mit eingetragenem Code; die Person gibt nur noch ihren Namen ein. Die Zuordnung Name ↔ Speicher-Code läuft über die Zeile: Ergebnis-Code und Speicher-Code derselben Abgabe stehen in einer Zeile (Excel-Datei, CSV oder aus Excel kopierte Spalten).
Die Spalte „Spielzeit“ zeigt die aktiven Minuten je Welt (K/S/F/G/E/N/Kr/V/W/Sb/Ks; Pausen über 2 Minuten zählen nicht). Ergebnis-Codes beginnen mit `STM14-` (mit Spalten und Ampeln für Glutheim, Erzberg, Neonstadt, Kristalltal, Voltaburg, Wolkenfels, Sauerbrunn, Kettenstadt und das Gipfeltreffen); ältere Codes (`STM2-` bis `STM13-`) werden weiter gelesen, `STM2-` bis `STM4-` haben aber noch keine Spielzeit und keine Ampel für Kolbenhausen und Salzhafen.

Der Spielstand wird pro Gerät im Browser gespeichert (`localStorage`).

## Töne

Einfache Soundeffekte (Dialog, Fund, Begegnung, richtig/falsch, Fangen, Arena, Reise), im Browser erzeugt – keine Audiodateien. Ein- und ausschalten über den Lautsprecher-Knopf oben rechts, im Menü unter „Hilfe“ oder auf dem Titelbild; die Einstellung merkt sich das Gerät. Auf iPads ist nichts zu hören, wenn der Stummschalter aktiv ist.

## Geteilte iPads: Fortsetzungs-Code

Im Menü unter „Speicher-Code“ steht ein 521-stelliger Code (Fünfergruppen, ohne 0/O und 1/I; ältere 50-, 63-, 110-, 138-, 143-, 153-, 202-, 245-, 287-, 331-, 374-, 419-, 464- und 508-stellige Codes werden weiter gelesen). Auf einem anderen Gerät: Titelbild → „Mit Fortsetzungs-Code weiterspielen“ → Name und Code eingeben. Gespeichert sind Forscherbuch, Stoffe, Stoffmon mit Stufen, Arena, Rätselpunkte, der Fortschritt in Salzhafen, Funkenstadt, Glutheim, Erzberg, Neonstadt, Kristalltal, Voltaburg, Wolkenfels, Sauerbrunn und Kettenstadt sowie im Gipfeltreffen (Reaktionsbuch, Stoff-, Metall-, Element-, Salz-, Redox-, Molekül-, pH- und Kohlenstoffkartei, Aufträge), die Kompetenz-Ampeln, die Spielzeit, Liga-Fortschritt und Kampfbuch, Aussehen, angelegte Ausrüstung, geöffnete Truhen und Mehrspieler-Erfolge sowie die Statistik für den Ergebnis-Code; nicht gespeichert werden Position in der Welt und eine angefangene Rätselprobe. Eine Prüfsumme erkennt Tippfehler. Erst ab dem 245-stelligen Code merkt er sich, ob man zuletzt in Glutheim, Erzberg oder Neonstadt war (ab dem 331-stelligen Code auch Kristalltal, ab dem 374-stelligen auch Voltaburg, ab dem 419-stelligen auch Wolkenfels, ab dem 464-stelligen auch Sauerbrunn, ab dem 508-stelligen auch Kettenstadt); mit älteren Codes startet man in diesem Fall in Funkenstadt.

**QR-Code:** Unter dem Code steht derselbe Spielstand als QR-Code. Er enthält einen Link zum Spiel (`CONFIG.home`, Standard: die GitHub-Pages-Adresse) mit dem Code hinter `#weiter=`. Scannt man ihn mit der Kamera eines anderen iPads, öffnet sich Stoffmon mit eingetragenem Code; man gibt nur noch den Namen ein. Der Code steht nach der Raute und wird deshalb nicht an den Server übertragen. Der QR-Code wird im Browser erzeugt (ohne externe Bibliothek) und funktioniert auch offline.

Tipp: Fügt man im Formular eine zweite Textfrage hinzu und trägt beim vorausgefüllten Link dort `SPEICHER` ein, landet der Fortsetzungs-Code automatisch mit im Formular – so kann die Lehrkraft vergessene Codes nachschlagen.
