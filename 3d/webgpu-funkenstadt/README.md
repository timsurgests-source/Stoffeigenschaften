# Funkenstadt als WebGPU-Welt

Neue Fassung von Welt 3 („Funkenstadt“, chemische Reaktionen), gebaut wie der neue Salzhafen in `../webgpu/`. Sie steht neben dem bisherigen Funkenstadt (`../welt.html?w=3`) und ersetzt es nicht.

- **Spielen:** `index.html` in einem Browser mit WebGPU öffnen (iPad mit iPadOS 26.4 oder neuer, aktuelles Chrome, Edge oder Safari).
- **Inhalt:** Aufträge, Gespräche, Quizfragen, Laborregeln, Fangen, Team und Spielstand kommen vom unveränderten 2D-Spiel (`../../index.html`), das unsichtbar mitläuft.
  Der Spielstand ist derselbe wie im bisherigen Funkenstadt. Neu sind Stadt, Labor, Figurensteuerung, Licht und Geräusche.
- **Stadt und Geschichte:** Prof. Inert hat die Stadt stillgelegt. Mit jedem geschafften Kapitel wird sie heller: Backofen, Schmiede, Strom, Lichterketten, zuletzt der Funkenturm mit dem Ewigen Licht.

| Ordner oder Datei | Inhalt |
|---|---|
| `index.html`, `probe.js` | die Seite; `probe.js` wird aus `src/` gebündelt, nicht von Hand ändern |
| `src/` | Quelltext (Welt, Licht, Figuren, Labor, Ton, Ablauf) |
| `assets/` | Netze, Bilder, Klänge. Was gleich ist wie im Salzhafen, kommt aus `../webgpu/assets/` |
| `bau/` | Programme, die Gelände, Häuser, Labor, Tiere und Klänge erzeugen, dazu die Prüfungen |
| `STAND.md` | was fertig ist, wichtige Entscheidungen, wie man baut und prüft |
| `LIZENZEN.md` | Herkunft aller Teile |

**Zusätze in der Adresse:** `?zeit=nacht` (mittag, abend, abendrot, nacht), `?stufe=0` bis `3` (feste Grafikstufe), `?kap=0` bis `5` (Stadt so zeigen, als wären so viele Kapitel geschafft; ändert den Spielstand nicht).
