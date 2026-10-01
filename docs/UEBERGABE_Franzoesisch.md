# Übergabe: „Stoffmon“ als Vorlage für ein Französisch-Spiel

Diese Datei ist für einen **neuen Chat mit Claude** gedacht. Ziel: aus dem fertigen Chemie-Spiel „Stoffmon“ ein Spiel im selben Stil für den **Französischunterricht** bauen, ohne bei null anzufangen.

---

## 1. Startprompt für den neuen Chat (zum Kopieren)

> Ich möchte das Browser-Spiel „Stoffmon“ aus dem Repository `timsurgests-source/Stoffeigenschaften` als Vorlage für ein Französisch-Spiel nutzen, für einen Kollegen. Lies bitte zuerst `docs/UEBERGABE_Franzoesisch.md` und `README.md`, dann `src/stoffmon.html`. Arbeite in einem **neuen Ordner `fr/`** (bzw. neuer Datei `fr/src/…`), das Chemie-Spiel bleibt unverändert. Bevor du Code schreibst, stell mir die offenen Fragen aus Abschnitt 5 der Übergabe-Datei (gesammelt, mit Vorschlägen), schlag mir ein Konzept vor und warte auf mein Okay.

Hinweis für Tim: Im neuen Chat das Repository `timsurgests-source/Stoffeigenschaften` als Quelle auswählen (oder die Dateien `src/stoffmon.html`, `README.md` und diese Datei hochladen).

---

## 2. Wer, wofür, wie

- **Auftraggeber:** Tim, Lehrkraft in NRW (Chemie). Das neue Spiel ist für einen **Französisch-Kollegen**.
- **Zielgeräte:** Schul-iPads (Safari), oft geteilt. Muss auch mit Maus/Tastatur am Laptop gehen.
- **Abgabe:** Am Ende ein **Ergebnis-Code**, den die Schüler in **Microsoft Forms** abgeben. Die Lehrkraft wertet die Codes in einer **Lehrkraft-Ansicht** im Spiel aus (Excel/CSV aus Forms hineinziehen).
- **Arbeitsweise, die Tim mag:** Vor dem Bauen bei echten Unklarheiten kurz fragen, sonst Annahmen ausdrücklich nennen. Einfachste Lösung zuerst. Nichts anfassen, was nicht zur Aufgabe gehört. Unsicherheit offen sagen. Antworten auf Deutsch, knapp.
- **Veröffentlichung:** Als Claude-Artifact (Link für die iPads) **und** als eigenständige HTML-Datei im Repository (`index.html`, z. B. für GitHub Pages).

---

## 3. Was es schon gibt (Chemie-Spiel)

| Datei | Zweck |
|---|---|
| `src/stoffmon.html` | Quelle, ca. 3100 Zeilen, **ohne** `<html>/<head>/<body>` (Format für Claude-Artifacts) |
| `index.html` | daraus gebaut, eigenständig lauffähig: `python3 tools/wrap.py src/stoffmon.html index.html` |
| `tools/wrap.py` | setzt `<!DOCTYPE>`, `<head>`, `<body>` drumherum |
| `README.md` | Funktionsbeschreibung für Lehrkräfte |

Ein einziges HTML mit CSS und Vanilla-JavaScript, **keine Bibliotheken, keine Bilddateien, keine Audiodateien**. Grafik: Pixel-Canvas (Oberwelt) + inline SVG (Figuren, Versuche). Läuft offline, sobald geladen.

### Spielablauf Chemie (zum Verständnis der Mechanik)

1. Pokémon-artige Oberwelt (Kolbenhausen), Steuerung per Pfeiltasten/WASD oder Touch-Steuerkreuz + A-Taste.
2. **Labor:** Stoff wählen → Versuch (Animation) → erst **Beobachtung**, dann **Deutung** wählen → Ergebnis kommt ins **Forscherbuch**.
3. **Stoffmon** im hohen Gras: Jedes will einen Stoff mit bestimmter Eigenschaft („brennbar“, „Dichte < 1 g/cm³“). Anbieten geht nur, wenn die Eigenschaft im Forscherbuch steht → Wissen ist die Spielwährung.
4. **Rätselproben:** unbekannte Probe durch gezielte Versuche bestimmen; Raten kostet Punkte; Belohnung seltene Stoffmon.
5. **Arena:** Quizkampf, richtige Antworten = Angriff.
6. **Erweiterung „Salzhafen“** (nach dem Arena-Sieg, eigene Karte, per Bus): neues Thema (Gemische/Trennverfahren), eigenes Labor, eigene Aufträge, Abschlussprüfung, auch per **Erweiterungs-Code** direkt startbar.
7. **Speicher-Code** (Fortsetzen auf anderem iPad), **Ergebnis-Code** für Forms, **Lehrkraft-Ansicht**, **Töne** (Web Audio, abschaltbar).

---

## 4. Aufbau des Codes (`src/stoffmon.html`)

Zeilenangaben ungefähr (Stand: Commit „Lehrkraft: Excel/CSV per Drag & Drop; Soundeffekte“).

| Bereich | ca. Zeile | Wiederverwenden? |
|---|---|---|
| CSS (Design-Tokens, HUD, Fenster, Labor, Begegnung, Arena, Lehrkraft) | 1–270 | **ja**, Farben ggf. anpassen |
| HTML-Grundgerüst (Canvas, HUD, Touch-Pad, Dialog, Screen) | 266–290 | **ja** |
| `CONFIG` (Forms-Link, Code-Präfix, Salz, Speicherschlüssel, `dlcCode`) | 293 | **ändern** (siehe 6.) |
| Hilfsfunktionen (`esc`, `num`, `mix`, …) | 305 | ja |
| **Fachdaten:** `STOFFE`, `PROPS`, `propVal` | 322 | **ersetzen** (Inhalt) |
| **Versuche:** `EXPS`, Icons | 375 | **ersetzen** (Übungstypen) |
| **Wünsche:** `COND`, `SPECIES` | 407 | **ersetzen/umbenennen** |
| Stoffmon-Grafik `monSVG()` (15 Figuren) | 454 | Figuren können bleiben oder umbenannt werden |
| Töne `SFX` | 594 | **ja, unverändert** |
| Spielstand `fresh()/load()/save()` | 641 | ja, Felder anpassen |
| Fortsetzungs-Code (Bit-Packing, Prüfsumme) | 671 | Prinzip ja, Felder neu |
| Welt: Karte 1 (`B1`, `N1`, `I1`, `S1`, `buildMap1`) | 739 | ja, Texte/NPCs anpassen |
| Pixelgrafik (Kacheln, Gebäude, Figuren-Sprites) | 828 | **ja** |
| Canvas, Kamera, Bewegung, Eingabe | 1003 | **ja, unverändert** |
| Dialoge `say()` | 1107 | **ja** |
| Interaktionen, NPC-Gespräche `talk()` | 1134 | Texte ersetzen |
| UI-Grundgerüst `openScreen/renderScreen/winHTML` | 1226 | **ja** |
| Titel & Start | 1268 | ja, Texte |
| Labor + Rätselproben + Versuchs-Animationen | 1317–1955 | **größter Umbau** |
| Begegnung (Fangen) | 1955 | Mechanik ja, Bedingungen neu |
| Forscherbuch & Menü | 2056 | ja, Spalten neu |
| Arena (`QGEN`-Fragengeneratoren) | 2179 | Mechanik ja, Fragen neu |
| Erweiterung Salzhafen (Karte 2, Trennlabor, Aufträge) | 2303–2770 | als Muster für eine eigene Erweiterung |
| Ergebnis-Code (`statsArr`, `encodeArr`, `decode`) | 2772 | Prinzip ja, Werte neu |
| Lehrkraft-Ansicht + Excel/CSV-Import | 2824–2924 | **ja**, Spalten anpassen |
| Ereignisse (Klick-Delegation `data-act`, Tastatur, Touch) | 2924 | **ja** |
| Start, Selbsttest `selfCheck()` | 3038 | ja, Prüfungen anpassen |

**Wichtige Muster im Code:**
- Alle Knöpfe haben `data-act="name"` (+ `data-arg`). Ein zentraler Klick-Handler ruft `ACT[name](arg)` auf und zeichnet danach das aktuelle Fenster neu, außer die Funktion gibt `'keep'` zurück.
- Fenster sind Funktionen in `SCREENS` (`SCREENS.lab`, `SCREENS.menu`, …), die HTML-Strings liefern. `openScreen('name')` öffnet, `closeScreen()` schließt.
- Zwei Welten über `setWorld(1|2)`; `WORLD`, `NPCS`, `BUILDINGS`, `ENC` usw. werden umgeschaltet.
- Dialoge: `say([{ who, t }, …], callback)`; `{name}` im Text wird ersetzt.
- `sfx('ok' | 'bad' | 'item' | 'enc' | 'catch' | 'fanfare' | 'win' | …)` für Töne.
- `selfCheck()` meldet Datenfehler als `console.error` (z. B. NPC auf blockiertem Feld, Bedingung ohne passenden Stoff, Auftrag nicht lösbar).

---

## 5. Offene Fragen an den Französisch-Kollegen (vor dem Bauen klären)

1. **Lernjahr/Klasse** und **Lehrwerk** (z. B. *Découvertes*, *À plus !*), welche **Unité/Lektion**?
2. **Inhalt:** Wortschatz (welches Wortfeld?), Grammatik (z. B. Artikel/Genus, Plural, Verbkonjugation -er/être/avoir, Possessivbegleiter, *passé composé*), Landeskunde?
3. **Sprache der Spieltexte:** Deutsch mit französischen Inhalten, oder (teilweise) Französisch? Empfehlung: Dialoge/Story einfach auf Französisch mit deutscher Hilfe zum Antippen, Aufgabenanweisungen anfangs zweisprachig.
4. **Aussprache:** Soll es Vorlesen geben? (Browser-Sprachausgabe `speechSynthesis` mit `fr-FR` funktioniert auf iPads offline, Qualität je nach Gerät; Spracherkennung **nicht** einplanen.)
5. **Akzente bei Eingaben:** Tippen (é, è, ç …) verlangen oder Auswahlknöpfe/Akzent-Leiste anbieten? Toleranz bei fehlenden Akzenten?
6. **Zeitrahmen:** 1 oder 2 Stunden, dazu evtl. eine Erweiterung (nächstes Thema) wie „Salzhafen“?
7. **Forms-Link** (vorausgefüllt, Platzhalter `CODE`, optional `NAME`, `KURS`, `SPEICHER`).

---

## 6. Übertragungsidee Chemie → Französisch (Vorschlag, mit dem Kollegen abstimmen)

| Chemie-Spiel | Französisch-Spiel (Vorschlag) |
|---|---|
| Kolbenhausen | ein französischer Ort (z. B. „Petit-Village“), NPCs mit französischen Namen, Bäckerei, Marché, Café |
| Stoffe (12) | **Wörter/Ausdrücke** einer Unité (z. B. 12–20 Nomen/Verben mit Bild-Icon in SVG) |
| Eigenschaften (Schmelztemp., brennbar …) | **Sprachmerkmale**: Genus (le/la), Plural, Wortart, Wortfeld, Verbgruppe, Aussprache (stummes Ende?) |
| Labor-Versuche | **Übungsstationen**: Hören & Zuordnen, Genus bestimmen, Plural bilden, Konjugieren, Lückensatz, Bild ↔ Wort |
| Beobachtung → Deutung | z. B. **Hören → Schreiben**, oder **Bild sehen → Wort wählen → Artikel wählen** (zweistufig gegen Raten) |
| Forscherbuch | **Carnet de vocabulaire**: füllt sich nur durch richtig gelöste Übungen |
| Stoffmon-Wünsche | „Ich will ein **feminines** Wort“, „ein Verb auf **-er**“, „etwas zum **Essen**“, „ein Wort im **Plural**“ → nur anbietbar, wenn im Carnet gelernt |
| Rätselprobe | **Mot mystère**: Wort über gezielte Hinweise erraten (Genus? Wortfeld? erster Buchstabe?), begrenzte Hinweise, falsches Raten kostet Punkte |
| Arena | **Duel de la classe**: gemischte Quizfragen (Übersetzen, Konjugieren, Artikel, Hörverstehen) |
| Erweiterung Salzhafen | **zweite Unité/Reise** (z. B. Paris), freigeschaltet nach dem Arena-Sieg, Direktstart per Code |
| Ergebnis-Code / Lehrkraft-Ansicht | gleich, nur andere Werte und Spaltennamen |

Pädagogische Konventionen, die sich bewährt haben: sofortige, **fehlerspezifische** Rückmeldung (nie nur „falsch“), typische Fehler gezielt abfangen (z. B. *le* statt *la* bei *la maison*, fehlendes *-s* im Plural, *-ent* ausgesprochen), Belohnungen für Lernhandlungen statt fürs Raten.

---

## 7. Was zwingend angepasst werden muss

- `CONFIG.prefix` (z. B. `FRM1`) und `CONFIG.salt` neu wählen → Codes der beiden Spiele vermischen sich nicht. Auch die Regex `CODE_RE`/`decode()` nutzen aktuell fest `STM2|STM3` – auf den neuen Präfix umstellen.
- `CONFIG.store` (z. B. `vokamon-v1`) und den Ton-Schlüssel `stoffmon-ton` → sonst überschreiben sich die Spielstände der beiden Spiele auf demselben iPad.
- `CONFIG.dlcCode` für den Erweiterungs-Direktstart.
- `<title>` und Logo-Text („STOFFMON“) – Namensidee: „Motmon“, „Vocamon“, „Francomon“.
- Speicher-Code: Feldliste in `makeSave()/readSave()` an die neuen Daten anpassen (Version auf 1 zurücksetzen, neues Salz).

---

## 8. Fallstricke, die beim Chemie-Spiel aufgetreten sind (bitte vermeiden)

1. **`say()` mit einzelnem Objekt** stürzte ab (Schilder, Türen). Ist inzwischen behoben (`if (!Array.isArray(lines))`), beim Umbau nicht zurückbauen.
2. **Zweistufige Fragen:** Schritt 2 lag außerhalb des sichtbaren Bereichs, Schüler dachten, sie seien fertig → jetzt automatisches Scrollen (`L.scroll`), Meldung „Schritt 1 von 2 geschafft“ und Warnung beim Schließen. Bei neuen mehrstufigen Übungen genauso machen.
3. **Kurzes Antippen** einer Pfeiltaste wurde verschluckt → `nudge()` beim Tastendruck.
4. **Dialogbox verdeckte Steuerkreuz/A-Taste** auf schmalen Geräten → bei Touch nach oben versetzt.
5. **Titelbild nicht scrollbar** auf kleinen Bildschirmen → `.screen.solid` mit `overflow-y:auto`.
6. **Silbentrennung:** Chromium unter Linux trennt Deutsch nicht; enge Knöpfe brauchen kompakte Schrift (`@media (max-width:520px)`) statt `overflow-wrap:break-word`.
7. **Lösungen nicht verraten:** Bei Rätselproben verrieten „ca.“-Angaben und Hinweistexte den Stoff → bei „Mot mystère“ darauf achten, dass Hinweise/Darstellung die Lösung nicht nebenbei preisgeben.
8. **Artifact-Regeln:** kein `alert/confirm/prompt`, kein `window.open`, keine Downloads, externe Skripte nur von erlaubten CDNs (am besten gar keine), `localStorage` nur in `try/catch`, Ton erst nach Nutzerinteraktion.
9. **Erweiterung getrennt halten:** eigene Karte, eigenes Menü (andere Reiter), damit Schüler nicht durcheinanderkommen.

---

## 9. Testen (so wurde Chemie geprüft)

- Lokaler Server: `python3 -m http.server 8765` im Repo-Ordner, dann `index.html` im Browser.
- Automatisiert mit **Playwright (Node)** im Scratchpad: `npm i playwright`, Chromium liegt unter `/opt/pw-browsers` (nicht `playwright install` ausführen).
- Bewährte Tests: alle Übungen aller Wörter einmal richtig lösen → Carnet voll? Jede Stoffmon-Bedingung mit mindestens einem Wort erfüllbar? Speicher-Code auf zweitem Browserprofil laden → identischer Stand? Ergebnis-Code in der Lehrkraft-Ansicht dekodieren (auch per Excel/CSV-Datei)? Handy-Breite 390 px ohne horizontales Scrollen? Konsolenfehler = 0 (`selfCheck`).
- Nach dem Test: Screenshots ansehen, Layoutfehler beheben, dann `python3 tools/wrap.py …`, committen, Artifact veröffentlichen.

---

## 10. Empfohlener Ablauf im neuen Chat

1. Fragen aus Abschnitt 5 stellen, Konzept (Tabelle wie Abschnitt 6) vorschlagen, Okay abwarten.
2. `src/stoffmon.html` nach `fr/src/<name>.html` kopieren, `CONFIG`/Schlüssel/Titel anpassen (Abschnitt 7).
3. Inhalte austauschen: Daten (`STOFFE` → Wörter), Übungen (`EXPS` + Animationen → Übungsstationen), Bedingungen (`COND`), Arena-Fragen (`QGEN`), Dialoge/NPCs.
4. Erweiterung (Karte 2) erst bauen, wenn das Hauptspiel getestet ist.
5. Testen (Abschnitt 9), veröffentlichen, kurze Lehrkraft-Anleitung (README) für den Kollegen schreiben.
