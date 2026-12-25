# Neonstadt als WebGPU-Welt

Neue Fassung von Welt 6 („Neonstadt“, Elemente und Periodensystem), gebaut wie der neue Salzhafen in `../webgpu/`. Sie steht neben dem bisherigen Neonstadt (`../welt.html?w=6`) und ersetzt es nicht.

- **Spielen:** `index.html` in einem Browser mit WebGPU öffnen (iPad mit iPadOS 26.4 oder neuer, aktuelles Chrome, Edge oder Safari).
- **Inhalt:** Aufträge, Gespräche, Quizfragen, Laborregeln, Fangen, Team und Spielstand kommen vom unveränderten 2D-Spiel (`../../index.html`), das unsichtbar mitläuft.
  Der Spielstand ist derselbe wie im bisherigen Neonstadt. Neu sind Stadt, Labor, Figurensteuerung, Licht und Geräusche.
- **Stadt und Geschichte:** Großstadt in der Nacht nach dem Regen. Baron Wirrwarr hat die große Tafel mit dem Periodensystem durcheinandergehängt. Mit jedem geschafften Kapitel kommt Licht dazu,
  das zum Thema passt: Natriumlaternen und Flammenschalen, die Reklamen der Edelgase, die geordnete Tafel, das Atommodell, zuletzt die ganze Stadt in der Reihenfolge des Periodensystems. Danach poliert der Baron jeden Tag die Spalte der Edelgase.
- **Jede Lichtfarbe gehört zu einem echten Element:** Neon rot-orange, Helium rosa bis gelblich, Argon violett, Xenon bläulich, Natriumdampf orange-gelb, Quecksilberdampf bläulich-weiß;
  in den Flammenschalen Lithium karminrot, Natrium gelb-orange, Kalium violett.

| Ordner oder Datei | Inhalt |
|---|---|
| `index.html`, `probe.js` | die Seite; `probe.js` wird aus `src/` gebündelt, nicht von Hand ändern |
| `src/` | Quelltext (Welt, Licht, Tafel, Atommodell, Figuren, Labor, Ton, Ablauf) |
| `assets/` | Netze, Bilder, Klänge. Was gleich ist wie im Salzhafen, kommt aus `../webgpu/assets/` |
| `bau/` | Programme, die Gelände, Häuser, Leuchtröhren, Labor, Tiere und Klänge erzeugen, dazu die Prüfungen |
| `STAND.md` | was fertig ist, wichtige Entscheidungen, wie man baut und prüft |
| `LIZENZEN.md` | Herkunft aller Teile |

**Zusätze in der Adresse:** `?zeit=nacht` (nacht, abend, mittag, abendrot), `?stufe=0` bis `3` (feste Grafikstufe), `?kap=0` bis `5` (Stadt so zeigen, als wären so viele Kapitel geschafft; ändert den Spielstand nicht).
