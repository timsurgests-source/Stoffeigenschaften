# Funkenstadt (Welt 3) – Blatt zum Auftrag

Erst den gemeinsamen Teil lesen: `3d/webgpu/AUFTRAG_NEUE_STADT.md`. Gearbeitet wird nur in `3d/webgpu-funkenstadt/`.
Teil A sind Vorschläge für das Aussehen, davon darf man für ein besseres Ergebnis abweichen. Teil B ist der Inhalt und muss vollständig sein.

## A. Aussehen und Geschichte

**Geschichte:** Heute Abend sollte das Ewige Licht entzündet werden, das Wahrzeichen der Stadt. Aber Prof. Inert hat die Stadt stillgelegt.
„Der Ofen bleibt kalt, die Batterien sind leer, und kein Funke zündet.“ Mit jedem Kapitel kommt ein Stück Leben zurück.

**Bildidee:** Industriestadt aus der Zeit der ersten elektrischen Lampen zur **blauen Stunde**: Backstein, Gusseisen, grüne Kupferdächer, nasses Pflaster, Freileitungen.
Kühler blauer Himmel gegen warmes Lampenlicht. Damit unterscheidet sie sich deutlich vom goldenen Abend in Salzhafen.

**Die Stadt wird mit jedem Kapitel heller** (Fortschritt aus dem Kern lesen; Licht, das sich ändert, als eigene Bauteile mit eigenem Regler):

| Kapitel geschafft | sichtbar in der Stadt |
|---|---|
| am Anfang | Dämmerung, nur wenige Notlampen, Schornsteine ohne Rauch, stiller Turm |
| 1 „Der Funke ist weg“ | Ofen der Bäckerei glüht, Schaufenster hell, Rauch und Duft aus dem Schornstein |
| 2 „Neu aus Alt“ | Schmiede: Esse, Hammer, Funkenflug |
| 3 „Energie im Spiel“ | Batteriewerkstatt: Straßenlampen, Freileitungen und Leuchtreklame gehen an, Kraftwerk dampft |
| 4 „Der Anstoß“ | Feuerwerkerei: Lichterketten und erste Raketen über dem Testfeld |
| 5 „Das Ewige Licht“ | Funkenturm mit Blitzen und dem Ewigen Licht, großes Feuerwerk, Energeon tritt aus dem Licht |

**Orte:** Marktplatz mit Funkenturm (Kupferspule, Isolatoren, Kugel oben) in der Mitte, von überall zu sehen · Rathaus mit Kupferdach · Bäckerei mit Holzofen · Schmiede · Eisdiele ·
Batteriewerkstatt · Feuerwerkerei mit Testfeld am Stadtrand · Reaktionslabor · **Lehrküche zum Hineingehen** · Grillplatz · Sportplatz · Parkplatz mit Auto und Fahrradständer ·
Gemeinschaftsgarten mit Kompost · Bushaltestelle (Bodo, Linie 7) · zwei Gebiete mit hohem Gras für die Stoffmon · am Horizont Kraftwerk mit dampfenden Kühltürmen und Strommasten.
Die 21 Foto-Orte gehören an passende Stellen (Teil B); manche sind Buden und Stände auf dem Marktplatz.

**Freie Vorlagen, die es gibt** (Poly Haven, Namen geprüft): Modelle `street_lamp_01`, `street_lamp_02`, `modular_electricity_poles`, `modular_electric_cables`, `power_box_01`, `utility_box_01`, `utility_box_02`,
`electric_stove`, `fire_hydrant`, `portable_generator`; Oberflächen `factory_brick`, `square_pavers`, `cobblestone_04`, `herringbone_brick_02`, `roof_slates_02`, `metal_plate`, `corrugated_iron`, `asphalt_02`;
Himmel `qwantani_dusk_2_puresky`, `kloppenheim_07_puresky`, `qwantani_night_puresky`. Kupfer ist als Oberfläche nicht dabei: aus einer Metall-Oberfläche einfärben (neu rötlich, alt grün).

**Labor:** 12 Versuche mit 7 Aufbauten: Reagenzglas im Halter über dem Brenner (`tube`), Becherglas (`beaker`), Kerze (`candle`), Wärmekissen (`pad`), Leuchtstab (`stick`), Batterie mit Lampe (`circuit`), Eisenwolle (`wool`).
Wichtig: „Eisen + Schwefel“ glüht von selbst durch das Gemisch weiter, wenn der Brenner schon weg ist. Beim Leuchtstab wird der Raum dunkler. Rosten läuft als Zeitraffer.

**Leben und Ton:** Tauben auf den Dächern, Katze an der Bäckerei, Igel im Garten, Falter um die Lampen; Surren der Leitungen, Knistern des Turms, Hammerschläge, Backstube, Dampf, Abendvögel.

## B. Inhalt (muss vollständig sein)

Aus dem bisherigen Spiel ausgelesen mit `node 3d/webgpu/bau/inventar.mjs 3`. Mit einem Dateinamen dahinter gibt es alle Texte und Felder als JSON. In Klammern stehen die Kennungen im Kern.

**Thema:** chemische Reaktionen · **Karte bisher:** 64 × 46 Felder · **Truhen:** 3

**Aufträge**
1. „Der Funke ist weg“: Sprich auf dem Marktplatz mit Bürgermeisterin Fanny. (`k1_buerg`) · Besteh den Sortier-Rush Stufe 1 bei Bäckerin Berta. (`k1_sort1`) · Führe im Reaktionslabor „Zucker erhitzen“ und „Zucker in Wasser lösen“ durch. (`k1_zucker`) · Untersuche im Labor „Wachs schmelzen“ und „Kerze brennt“. (`k1_kerze`) · Löse 3 Fälle bei Inspektor Krümel (Spurensuche). (`k1_spur`)
2. „Neu aus Alt“: Führe im Labor das Experiment „Eisen + Schwefel“ durch. (`k2_eisen`) · Besteh den Sortier-Rush Stufe 2. (`k2_sort2`) · Schaff Stufe 1 und 2 der Schema-Werkstatt bei Ferda. (`k2_schema`) · Besiege Ferda im Schema-Duell (Stufe 3). (`k2_boss`)
3. „Energie im Spiel“: Führe im Labor vier Versuche durch: Brausetablette, Handwärmer, Leuchtstab, Batterie. (`k3_exp`) · Schaff die Energiewandler-Werkstatt bei Volta. (`k3_energie`) · Besteh Voltas Energie-Prüfung. (`k3_boss`)
4. „Der Anstoß“: Untersuche im Labor das Rosten (Zeitraffer). (`k4_rost`) · Löse alle 5 Anstoß-Szenen bei Flora. (`k4_anstoss`) · Schaff die Berg-Diagramm-Aufgaben bei Flora. (`k4_berg`) · Besteh Floras Feuerwerks-Prüfung. (`k4_boss`)
5. „Das Ewige Licht“: Entdecke 10 Reaktionen im Alltag (Foto-Modus an den Kamera-Markierungen). (`k5_fotos`) · Triff im Stadtrat bei Ratsfrau Rita 4 begründete Entscheidungen. (`k5_rat`) · Besteh die Meisterprüfung bei Bürgermeisterin Fanny. (`k5_exam`) · Besiege Prof. Inert mit Argumenten. (`k5_finale`)

**Freiwillig:** ★ Sammle alle Reaktionen der Chemie-Reihe im Reaktionsbuch · ★ Löse 3 Rätselfälle bei Inspektor Krümel · ★ Entdecke alle Alltags-Hotspots · ★ Fang alle 8 wilden Stoffmon von Funkenstadt

**Laborversuche (12):** Zucker erhitzen (`zucker`, Aufbau `tube`, Kap. 1) · Zucker in Wasser lösen (`zuckerloes`, Aufbau `beaker`, Kap. 1) · Wachs schmelzen (`wachsschm`, Aufbau `tube`, Kap. 1) · Kerze brennt (`kerze`, Aufbau `candle`, Kap. 1) · Eisen + Schwefel (`eisschwefel`, Aufbau `tube`, Kap. 2) · Kupfer + Schwefel ★ (`kupferschwefel`, Aufbau `tube`, Kap. 2) · Brausetablette (`brause`, Aufbau `beaker`, Kap. 3) · Eisen-Handwärmer (`handwaermer`, Aufbau `pad`, Kap. 3) · Leuchtstab (`leuchtstab`, Aufbau `stick`, Kap. 3) · Batterie und Lampe (`batterie`, Aufbau `circuit`, Kap. 3) · Rosten (Zeitraffer) (`rost`, Aufbau `wool`, Kap. 4) · Wasser kocht (`wasserkocht`, Aufbau `beaker`, Kap. 1)

**Alltagsproben im Labor (4):** Apfelstücke mit und ohne Zitronensaft · Backpulver und Essig · Brot im Toaster · Schokolade schmelzen und abkühlen

**Leute** (Figur `3d/models/<id>.glb`): Bürgermeisterin Fanny (`buerg`) · Laborleiterin Lena (`lena`) · Bäckerin Berta (`berta`) · Inspektor Krümel (`kommissar`) · Schmiedemeisterin Ferda (`ferda`) · Batteriemeisterin Volta (`volta`) · Feuerwerkerin Flora (`flora`) · Ratsfrau Rita (`rita`) · Eisverkäufer Eddi (`eddi`) · Prof. Inert (`inert`) · Paula (`paula`) · Jo (`jo`) · Busfahrer Bodo (`bus3`, Datei `bodo_hafen.glb`) · Funkenfan Fritz (`tr_f1`) · Elektrikerin Elif (`tr_f2`) · Forscherin Pia (`tr_f3`)

**Gebäude im Kern:** `reaktionslabor`, `rathaus`, `baeckerei`, `schmiede`, `eisdiele`, `batterie`, `feuerwerk`

**Stoffmon (10):** Funki → Funkaro (Funke, im Gras, `funki`) · Glühli → Glüharon (Licht, im Gras, `gluehli`) · Kühli → Kühlaron (Kälte, im Gras, `kuehli`) · Bläschi → Bläschaton (Gas, im Gras, `blaeschi`) · Rostel → Rostodon (Rost, im Gras, `rostel`) · Zündel → Zündaron (Zündung, im Gras, `zuendel`) · Akkuli → Akkuron (Strom, im Gras, `akkuli`) · Karamello → Karamelion (Zucker, im Gras, `karamello`) · Fenix → Feuerfenix (Asche, selten, `fenix`) · Energeon → Energeonis (Energie, selten, `energeon`)

**Alltagsgegenstände (10):** Brausetablette (Lehrküche) · Angeschnittener Apfel (Lehrküche) · Toast (Lehrküche) · Schokolade im Wasserbad (Lehrküche) · Backpulver (Stand vor der Bäckerei) · Streichhölzer (Grillplatz) · Sofort-Kühlpack (Erste-Hilfe-Kasten am Sportplatz) · Rostiges Fahrrad (Fahrradständer) · Auto mit Katalysator (Parkplatz) · Komposthaufen (Gemeinschaftsgarten)

**Foto-Orte (21):** Kerzenstand · Bäckerei-Ofen · Brotregal · Rostiges Geländer · Handwärmer-Automat · Wunderkerzen-Bude · Eisdiele · Wärmekissen-Stand · Batterie-Kiosk · Leuchtstab-Stand · Holzofen-Grill · Imbisswagen mit Spiegelei · Milchkanne · Obstkorb · Kupferdach des Rathauses · Kalk im Waschbecken · Gasherd der Küche · Wiese am Morgen · Geplatzte Flasche · Sportplatz · Feuerwerk-Testfeld

**Weitere Daten im Kern** (Name, Anzahl): `QS3` 30, `RAT3` 4, `INERT3` 6, `CARDS3` 38, `ENERGIE3` 8, `ANST3` 5, `SCHEMA3` 5, `COND3` 13

**Stimmen:** 26 Aufnahmen `3d/audio/w3_*.mp3`
