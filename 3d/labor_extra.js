/* ===== Laborheft und Alltagsproben (nur in den 3D-Welten 3 bis 11) =====
   Wird von 3d/build_welt.py beim Laden in das 2D-Spiel eingesetzt; das 2D-Spiel selbst bleibt unverändert.
   - Laborheft: Jeder richtig ausgewertete Laborversuch wird als Protokollseite gespeichert
     (Vermutung, Beobachtung, Deutung, Ergebnis). Ansehen im Labor, drucken oder als PDF sichern.
   - Alltagsproben: Gefundene Alltagsgegenstände werden im Labor zu kurzen Versuchen
     (Vermutung → Versuch → Beobachtung → Deutung). Sind alle Proben einer Welt geschafft, gibt es 1 Futterbeutel.
   Speicher: „stoffmon3d-laborheft“ (Seiten je Welt), Funde aus „stoffmon3d-alltag“. */
(function () {
  try {
    const HK = 'stoffmon3d-laborheft', AK = 'stoffmon3d-alltag';
    const WN = { 3: 'Funkenstadt', 4: 'Glutheim', 5: 'Erzberg', 6: 'Neonstadt', 7: 'Kristalltal', 8: 'Voltaburg', 9: 'Wolkenfels', 10: 'Sauerbrunn', 11: 'Kettenstadt' };
    const EXPBY = { 3: EXP3_BY, 4: EXP4_BY, 5: EXP5_BY, 6: EXP6_BY, 7: EXP7_BY, 8: EXP8_BY, 9: EXP9_BY, 10: EXP10_BY, 11: EXP11_BY };
    const load = k => { try { const o = JSON.parse(localStorage.getItem(k)); return o && typeof o === 'object' ? o : {}; } catch (e) { return {}; } };
    const heft = () => (load(HK)['w' + WORLD] || {});
    function heftPut(key, page) {
      const o = load(HK), w = o['w' + WORLD] || (o['w' + WORLD] = {});
      page.t = Date.now(); w[key] = page;
      try { localStorage.setItem(HK, JSON.stringify(o)); } catch (e) {}
    }
    const found = () => (load(AK)['w' + WORLD] || {});

    /* ---------- Laborheft: Seiten aus den Laborversuchen ---------- */
    function pageFromLab(n, L) {
      const e = EXPBY[n][L.x]; if (!e) return null;
      const pg = { art: 'Versuch', n: e.n, verm: e.pred ? e.pred[L.pred] : '', vok: L.pred === e.predOk, beob: e.eig || [], deut: [], erg: '' };
      if (n === 3) {
        const r = REAK_BY[e.reak];
        pg.deut.push(['Ist ein neuer Stoff entstanden?', r.chem ? 'Ja' : 'Nein']);
        pg.deut.push(['Was geschieht mit der Energie?', (r.en.length ? r.en : ['keine']).map(k => EF[k]).join(', ')]);
        if (r.chem) pg.deut.push(['Wie kam die Reaktion in Gang?', START_OPT[r.start]]);
        if (r.chem && SCHEMA3[e.reak] && typeof schemaText === 'function') pg.deut.push(['Reaktionsschema', schemaText(e.reak)]);
        pg.erg = r.why;
      } else {
        (e.deut || []).forEach(d => pg.deut.push([d[0], d[1][0]]));
        pg.erg = e.why || '';
      }
      return pg;
    }
    for (let n = 3; n <= 11; n++) {
      const k = 'l' + n + 'Check', orig = ACT[k]; if (!orig) continue;
      ACT[k] = function (a) {
        const L = UI['l' + n], was = L && L.phase, r = orig.call(this, a);
        try { if (L && L === UI['l' + n] && L.phase === 'done' && was !== 'done' && WORLD === n) { const pg = pageFromLab(n, L); if (pg) heftPut('x:' + L.x, pg); } } catch (e) { console.warn('Laborheft', e); }
        return r;
      };
    }

    /* ---------- Alltagsproben: Inhalte je Welt ----------
       item = Alltagsgegenstand (id in karten.js), pred/deut: erste Antwort ist richtig (wird gemischt angezeigt).
       sc = Versuchsbild: st = Stationen (Gefäße), meter = Messgerät, cap = Bildunterschriften, fx = eigenes Bild. */
    const W0 = '#d6ecff', AP = {
      3: [
        { id: 'apfel', item: 'apfel', n: 'Apfelstücke mit und ohne Zitronensaft', safe: 'Im Labor wird nichts gegessen, auch kein Apfel.',
          pred: ['Das Stück ohne Zitronensaft wird braun, das andere bleibt fast hell.', 'Beide Stücke bleiben hell.', 'Beide werden gleich schnell braun.'],
          eig: [['Apfel ohne Saft', 'hellgelb', 'braun'], ['Apfel mit Zitronensaft', 'hellgelb', 'fast hellgelb']],
          deut: [['Warum wird die Schnittfläche braun?', ['Stoffe aus dem Apfel reagieren mit dem Sauerstoff der Luft zu braunen Stoffen.', 'Der Apfel trocknet nur aus, dabei wird er dunkel.', 'Das Licht im Raum färbt den Apfel braun.']],
            ['Was bewirkt der Zitronensaft?', ['Er bremst die Reaktion mit dem Sauerstoff.', 'Er färbt den Apfel hell.', 'Er macht den Apfel wieder frisch.']]],
          why: 'Beim Schneiden kommen Stoffe aus den Apfelzellen an die Luft und reagieren mit Sauerstoff. Es entstehen neue, braune Stoffe: eine chemische Reaktion. Zitronensaft bremst diese Reaktion.',
          sc: { dur: 5200, st: [{ v: 'teller', lab: 'ohne Saft', obj: { k: 'apfel', col: [[0, '#fff3c4'], [1, '#a8743c']] } }, { v: 'teller', lab: 'mit Zitronensaft', obj: { k: 'apfel', col: [[0, '#fff3c4'], [1, '#f1dc9a']] }, drop: [0, .12, '#fff27a'] }],
            meter: { n: 'Zeit', u: 'min', kf: [[0, 0], [1, 60]] }, cap: [[0, 'Zwei frisch geschnittene Apfelstücke'], [.15, 'Eines bekommt Zitronensaft …'], [.4, '… dann warten (Zeitraffer)'], [.85, 'Nach einer Stunde']] } },
        { id: 'backpulver', item: 'backpulver', n: 'Backpulver und Essig', safe: 'Schutzbrille auf. Den Kolben nicht verschließen, nur der Ballon kommt drauf.',
          pred: ['Es schäumt, und der Luftballon wird aufgeblasen.', 'Es passiert nichts, das Pulver sinkt nur nach unten.', 'Die Flüssigkeit wird rot.'],
          eig: [['Kolben', 'Essig, klar', 'schäumt, Gasbläschen'], ['Luftballon', 'schlaff', 'aufgeblasen']],
          deut: [['Woran erkennst du, dass eine chemische Reaktion abläuft?', ['Es entsteht ein neuer Stoff: ein Gas, das den Ballon füllt.', 'Das Backpulver wird nass.', 'Der Ballon bewegt sich.']],
            ['Welches Gas entsteht?', ['Kohlenstoffdioxid', 'Sauerstoff', 'Wasserdampf']]],
          why: 'Backpulver enthält Natron. Mit der Säure im Essig reagiert es zu neuen Stoffen. Eines davon ist das Gas Kohlenstoffdioxid. Es bläst den Ballon auf und lässt im Ofen den Kuchen aufgehen.',
          sc: { dur: 5600, st: [{ v: 'kolben', lab: 'Essig + Backpulver', liq: [[0, '#f3ecd2']], lvl: [[0, .32]], bub: [.25, 1, 14], schaum: [[0, 0], [.3, .5], [.6, .35], [1, .1]], ballon: [[0, 0], [.25, .05], [.8, 1]] }],
            cap: [[0, 'Im Kolben ist Essig, im Ballon Backpulver'], [.2, 'Ballon aufrichten: Pulver fällt hinein'], [.4, 'Es schäumt …'], [.75, 'Der Ballon füllt sich mit Gas']] } },
        { id: 'toast', item: 'toast', n: 'Brot im Toaster', safe: 'Nicht mit Metall in den Toaster greifen.',
          pred: ['Das Brot wird braun und riecht anders. Das bleibt auch nach dem Abkühlen so.', 'Das Brot wird nur warm und ist nach dem Abkühlen wieder wie vorher.', 'Das Brot schmilzt.'],
          eig: [['Farbe', 'hell', 'goldbraun'], ['Geruch', 'nach Brot', 'geröstet'], ['nach dem Abkühlen', '–', 'bleibt braun']],
          deut: [['Ist Toasten eine chemische Reaktion?', ['Ja: Es entstehen neue Stoffe mit neuer Farbe, neuem Geruch und Geschmack.', 'Nein: Das Brot wird nur warm.', 'Nein: Das Brot trocknet nur aus.']]],
          why: 'Beim Erhitzen reagieren Zucker und Eiweiß im Brot zu neuen braunen Stoffen mit Röstgeruch. Weil neue Stoffe entstehen, ist das eine chemische Reaktion. Man kann sie nicht rückgängig machen.',
          sc: { dur: 5000, st: [{ v: 'toaster', obj: { k: 'brot', col: [[0, '#f6e3b4'], [.85, '#b9732f']] }, glow: [.1, .85, '#ff6a3d'] }], meter: { n: 'Temperatur', u: '°C', kf: [[0, 20], [.6, 180], [1, 180]] },
            cap: [[0, 'Eine Scheibe Brot im Toaster'], [.1, 'Die Heizdrähte glühen'], [.6, 'Es riecht geröstet …'], [.88, 'Fertig: braun und knusprig']] } },
        { id: 'schoko', item: 'schoko', n: 'Schokolade schmelzen und abkühlen', safe: 'Wasserbad nicht kochen lassen. Vorsicht, heiß!',
          pred: ['Sie wird flüssig und beim Abkühlen wieder fest. Es bleibt Schokolade.', 'Sie wird flüssig und bleibt dann für immer flüssig.', 'Es entsteht ein neuer Stoff.'],
          eig: [['Zustand', 'fest', 'flüssig, dann wieder fest'], ['Geschmack', 'Schokolade', 'Schokolade']],
          deut: [['Ist das Schmelzen eine chemische Reaktion?', ['Nein: Nur der Aggregatzustand ändert sich, es entsteht kein neuer Stoff.', 'Ja: Es wird Wärme gebraucht.', 'Ja: Die Form ändert sich.']]],
          why: 'Beim Schmelzen wird fest zu flüssig. Es ist aber derselbe Stoff, deshalb kann er beim Abkühlen wieder fest werden. Das ist ein physikalischer Vorgang, keine chemische Reaktion.',
          sc: { dur: 6000, st: [{ v: 'schale', heat: [.05, .5], obj: { k: 'schoko', melt: [[0, 0], [.45, 1], [.7, 1], [1, .05]] } }], meter: { n: 'Temperatur', u: '°C', kf: [[0, 20], [.45, 45], [.6, 40], [1, 20]] },
            cap: [[0, 'Schokolade über dem warmen Wasserbad'], [.25, 'Sie schmilzt …'], [.55, 'Jetzt abkühlen lassen'], [.9, 'Wieder fest: immer noch Schokolade']] } }
      ],
      4: [
        { id: 'kerze', item: 'kerze', n: 'Kaltes Glas über der Kerze', safe: 'Haare zusammenbinden, Glas nur kurz halten.',
          pred: ['Das Glas beschlägt innen, das Teststäbchen färbt sich blau: Wasser ist entstanden.', 'Das Glas bleibt klar und trocken.', 'Das Glas wird innen rot.'],
          eig: [['Glas innen', 'klar, trocken', 'beschlagen'], ['Wassertest-Papier', 'weiß', 'blau']],
          deut: [['Woher kommt das Wasser am Glas?', ['Es entsteht neu bei der Verbrennung des Wachses mit Sauerstoff.', 'Es war schon vorher im Glas.', 'Das Wachs schmilzt und spritzt ans Glas.']]],
          why: 'Kerzenwachs enthält Wasserstoff und Kohlenstoff. Beim Verbrennen reagieren sie mit Sauerstoff. Aus dem Wasserstoff wird Wasser, aus dem Kohlenstoff Kohlenstoffdioxid. Das Wasser beschlägt das kalte Glas.',
          sc: { dur: 5000, st: [{ v: 'kerze', flame: [[0, 1]], glas: [.12, '#cfe8ff'], beschlag: [[0, 0], [.2, 0], [.7, 1]], papier: [[0, '#ffffff'], [.75, '#ffffff'], [.95, '#4a7cff']] }],
            cap: [[0, 'Eine Kerze brennt'], [.15, 'Ein kaltes Glas darüber'], [.45, 'Das Glas beschlägt innen'], [.75, 'Wassertest-Papier: blau = Wasser']] } },
        { id: 'loescher', item: 'loescher', n: 'Kohlenstoffdioxid „ausgießen“', safe: 'Teelichter mit Abstand, Ärmel weg von der Flamme.',
          pred: ['Die Flammen gehen nacheinander aus, obwohl man nichts sieht.', 'Nichts passiert, man gießt ja nur Luft.', 'Die Flammen werden größer.'],
          eig: [['Flammen', 'brennen', 'erloschen (von unten nach oben)'], ['Glas', 'mit Kohlenstoffdioxid gefüllt', 'leer gegossen']],
          deut: [['Warum gehen die Flammen aus?', ['Kohlenstoffdioxid ist schwerer als Luft und verdrängt den Sauerstoff.', 'Kohlenstoffdioxid ist eiskalt und kühlt die Flammen.', 'Der Luftzug pustet die Flammen aus.']]],
          why: 'Kohlenstoffdioxid brennt nicht und ist schwerer als Luft. Es fließt wie eine unsichtbare Flüssigkeit über die Flammen und verdrängt den Sauerstoff. Ohne Sauerstoff keine Verbrennung.',
          sc: { dur: 5600, fx: 'treppe', cap: [[0, 'Drei Teelichter auf einer Treppe'], [.2, 'Kohlenstoffdioxid wird darüber gegossen'], [.5, 'Die Flammen erlöschen nacheinander'], [.9, 'Alle aus']] } },
        { id: 'fettbrand', item: 'fettbrand', n: 'Fettbrand richtig löschen (Lehrerversuch)', safe: 'Nur als Lehrerversuch. Niemals Wasser auf brennendes Fett!',
          pred: ['Mit dem Deckel geht die Flamme aus.', 'Die Flamme brennt unter dem Deckel weiter.', 'Der Deckel fängt an zu brennen.'],
          eig: [['Fett in der Pfanne', 'brennt', 'Flamme erloschen'], ['Deckel', 'neben der Pfanne', 'auf der Pfanne']],
          deut: [['Warum geht die Flamme unter dem Deckel aus?', ['Es kommt kein Sauerstoff mehr an das Feuer.', 'Der Deckel kühlt das Fett sofort ab.', 'Der Deckel drückt die Flamme platt.']],
            ['Warum darf man nie Wasser nehmen?', ['Wasser verdampft im heißen Fett schlagartig und reißt brennendes Fett mit: Stichflamme.', 'Wasser brennt selbst.', 'Wasser macht nur Flecken.']]],
          why: 'Für eine Verbrennung braucht man Brennstoff, Sauerstoff und genug Wärme. Der Deckel nimmt den Sauerstoff weg. Wasser wäre gefährlich: Es verdampft sofort und schleudert brennendes Fett heraus.',
          sc: { dur: 5000, st: [{ v: 'pfanne', heat: [0, 1], flame: [[0, 1], [.55, 1], [.62, 0]], deckel: .5 }],
            cap: [[0, 'Das Fett in der Pfanne brennt'], [.4, 'Deckel drauf …'], [.65, '… die Flamme ist aus'], [.85, 'Herd aus und abkühlen lassen']] } },
        { id: 'grill', item: 'grill', n: 'Holzkohle mit und ohne Luftzug', safe: 'Abstand zur Glut halten, nichts Brennbares in der Nähe.',
          pred: ['Mit Luftzug glüht die Kohle heller und heißer.', 'Mit Luftzug geht die Glut aus.', 'Es gibt keinen Unterschied.'],
          eig: [['Glut ohne Luftzug', 'dunkelrot', 'dunkelrot'], ['Glut mit Luftzug', 'dunkelrot', 'hell orange, heißer']],
          deut: [['Warum glüht die Kohle mit Luftzug heller?', ['Es kommt mehr Sauerstoff an die Kohle, sie verbrennt schneller.', 'Der Wind ist warm.', 'Der Wind bringt neue Kohle mit.']]],
          why: 'Holzkohle ist fast reiner Kohlenstoff. Er verbrennt mit Sauerstoff zu Kohlenstoffdioxid. Mit mehr Luft kommt mehr Sauerstoff heran: Die Verbrennung wird heftiger und heißer.',
          sc: { dur: 5000, st: [{ v: 'kohle', lab: 'ohne Luftzug', glut: [[0, .35], [1, .35]] }, { v: 'kohle', lab: 'mit Luftzug', glut: [[0, .35], [.25, .35], [.6, 1], [1, 1]], foehn: .2 }],
            meter: { n: 'Temperatur rechts', u: '°C', kf: [[0, 500], [.25, 500], [.7, 900], [1, 900]] }, cap: [[0, 'Zwei gleiche Haufen glühender Holzkohle'], [.22, 'Rechts bläst ein Föhn Luft hinein'], [.6, 'Rechts glüht es viel heller']] } }
      ],
      5: [
        { id: 'bruecke', item: 'bruecke', n: 'Rost-Test mit drei Nägeln', safe: 'Gläser beschriften, nichts trinken.',
          pred: ['Nur der Nagel im Wasser mit Luft rostet.', 'Alle drei Nägel rosten gleich.', 'Nur der Nagel an trockener Luft rostet.'],
          eig: [['Nagel in trockener Luft', 'grau', 'grau'], ['Nagel in Wasser mit Luft', 'grau', 'rostbraun'], ['Nagel in abgekochtem Wasser mit Öl darüber', 'grau', 'grau']],
          deut: [['Was braucht Eisen zum Rosten?', ['Wasser und Sauerstoff zusammen.', 'Nur Wasser.', 'Nur Luft.']]],
          why: 'Eisen rostet nur, wenn Wasser und Sauerstoff gleichzeitig da sind. Im abgekochten Wasser ist kaum Sauerstoff, und das Öl hält neue Luft fern. Farbe auf einer Brücke wirkt genauso: Sie hält beides fern.',
          sc: { dur: 5200, st: [{ v: 'rg', lab: 'trockene Luft', obj: { k: 'nagel', col: [[0, '#8a96a8']] } }, { v: 'rg', lab: 'Wasser + Luft', liq: [[0, W0], [1, '#e9c9a0']], lvl: [[0, .55]], obj: { k: 'nagel', col: [[0, '#8a96a8'], [1, '#a8501e']] } }, { v: 'rg', lab: 'Wasser + Öl', liq: [[0, W0]], lvl: [[0, .55]], oel: .1, obj: { k: 'nagel', col: [[0, '#8a96a8']] } }],
            meter: { n: 'Zeit', u: 'Tage', kf: [[0, 0], [1, 7]] }, cap: [[0, 'Drei Eisennägel, drei Bedingungen'], [.3, 'Eine Woche warten (Zeitraffer)'], [.85, 'Nur einer ist rostig']] } },
        { id: 'gold', item: 'gold', n: 'Gold und Eisen im Salzwasser', safe: 'Salzwasser nicht trinken. Den Ring gibt es danach zurück.',
          pred: ['Das Eisen rostet, das Gold bleibt glänzend.', 'Beide rosten.', 'Das Gold wird schwarz, das Eisen bleibt blank.'],
          eig: [['Eisennagel', 'grau, glänzend', 'rostbraun'], ['Goldring', 'gelb, glänzend', 'gelb, glänzend']],
          deut: [['Warum bleibt der Goldring unverändert?', ['Gold ist ein Edelmetall und reagiert kaum mit Sauerstoff und Wasser.', 'Gold ist härter als Eisen.', 'Der Ring ist nur besser geputzt.']]],
          why: 'Edelmetalle wie Gold reagieren fast gar nicht mit Sauerstoff, Wasser oder Salz. Unedle Metalle wie Eisen reagieren leicht. Darum glänzt Gold noch nach 2000 Jahren.',
          sc: { dur: 5000, st: [{ v: 'becher', lab: 'Eisennagel', liq: [[0, W0], [1, '#ecd3ad']], lvl: [[0, .5]], obj: { k: 'nagel', col: [[0, '#8a96a8'], [1, '#a8501e']] } }, { v: 'becher', lab: 'Goldring', liq: [[0, W0]], lvl: [[0, .5]], obj: { k: 'ring', col: [[0, '#f2c230']] } }],
            meter: { n: 'Zeit', u: 'Tage', kf: [[0, 0], [1, 5]] }, cap: [[0, 'Beide liegen in Salzwasser'], [.3, 'Ein paar Tage später …'], [.85, 'Eisen rostet, Gold nicht']] } },
        { id: 'silber', item: 'silber', n: 'Silberlöffel im gekochten Ei', safe: 'Das Ei danach nicht mehr essen.',
          pred: ['Der Löffel läuft dort schwarz an, wo er im Eigelb steckt.', 'Der Löffel glänzt danach mehr.', 'Das Ei wird silbern.'],
          eig: [['Löffel im Eigelb', 'silbern', 'schwarz angelaufen'], ['Löffelstiel', 'silbern', 'silbern']],
          deut: [['Was ist der schwarze Belag?', ['Silbersulfid: Silber hat mit Schwefelverbindungen aus dem Ei reagiert.', 'Schmutz aus dem Ei.', 'Rost.']]],
          why: 'Eigelb enthält Schwefelverbindungen. Silber reagiert damit zu schwarzem Silbersulfid. Silber ist edel, aber nicht so edel wie Gold.',
          sc: { dur: 5000, fx: 'ei', meter: { n: 'Zeit', u: 'h', kf: [[0, 0], [1, 12]] }, cap: [[0, 'Ein Silberlöffel steckt im gekochten Eigelb'], [.3, 'Über Nacht (Zeitraffer)'], [.85, 'Schwarz angelaufen']] } },
        { id: 'kupferdach', item: 'kupferdach', n: 'Kupferblech an feuchter Luft (Zeitraffer)', safe: 'Kupferstücke danach in den Sammelbehälter.',
          pred: ['Das Kupfer wird erst braun, nach Jahren grün.', 'Das Kupfer bleibt immer rotglänzend.', 'Das Kupfer rostet rotbraun wie Eisen und zerfällt.'],
          eig: [['Farbe', 'rötlich glänzend', 'erst braun, dann grün'], ['Oberfläche', 'blank', 'dünne grüne Schicht (Patina)']],
          deut: [['Wie entsteht die grüne Schicht?', ['Kupfer reagiert langsam mit Sauerstoff, Wasser und Kohlenstoffdioxid aus der Luft.', 'Moos wächst auf dem Dach.', 'Grüne Farbe aus dem Regen.']],
            ['Was bewirkt die Patina?', ['Sie schützt das Kupfer darunter.', 'Sie frisst das Dach auf.', 'Sie macht das Dach schwerer, bis es einbricht.']]],
          why: 'Kupfer reagiert sehr langsam mit Bestandteilen der Luft. Es bildet sich eine grüne Schicht, die Patina. Sie ist dicht und schützt das Kupfer darunter.',
          sc: { dur: 5200, st: [{ v: 'teller', obj: { k: 'blech', col: [[0, '#d9824a'], [.4, '#7a4a2a'], [1, '#5fb59a']] } }], meter: { n: 'Zeit', u: 'Jahre', kf: [[0, 0], [1, 25]] },
            cap: [[0, 'Ein neues Kupferblech'], [.35, 'Nach ein paar Jahren: braun'], [.8, 'Nach vielen Jahren: grün']] } }
      ],
      6: [
        { id: 'bleistift', item: 'bleistift', n: 'Leitet eine Bleistiftmine?', safe: 'Nur Batterie (4,5 V) verwenden, nie die Steckdose.',
          pred: ['Die Lampe leuchtet: Die Mine leitet Strom.', 'Die Lampe bleibt aus, weil die Mine kein Metall ist.', 'Die Mine fängt an zu brennen.'],
          eig: [['Lampe', 'aus', 'leuchtet'], ['Mine', 'grau', 'grau, wird leicht warm']],
          deut: [['Woraus besteht die Mine?', ['Aus Graphit (Kohlenstoff) und Ton, nicht aus Blei.', 'Aus Blei.', 'Aus Eisen.']],
            ['Was ist besonders an Graphit?', ['Es leitet Strom, obwohl es kein Metall ist.', 'Es ist ein Metall.', 'Es ist ein Edelgas.']]],
          why: 'Die Mine besteht aus Graphit und Ton. Graphit ist reiner Kohlenstoff, ein Nichtmetall. Trotzdem leitet es Strom, weil sich in seinen Schichten Elektronen frei bewegen können.',
          sc: { dur: 4200, fx: 'mine', cap: [[0, 'Bleistiftmine zwischen zwei Klemmen'], [.3, 'Schalter zu …'], [.55, 'Die Lampe leuchtet!']] } },
        { id: 'helium', item: 'helium', n: 'Ballons mit Helium und mit Luft', safe: 'Helium nie einatmen.',
          pred: ['Der Heliumballon steigt, der Luftballon sinkt.', 'Beide steigen.', 'Beide sinken.'],
          eig: [['Ballon mit Helium', 'am Boden festgehalten', 'steigt nach oben'], ['Ballon mit Luft', 'am Boden festgehalten', 'sinkt langsam']],
          deut: [['Warum nimmt man für Ballons Helium und nicht Wasserstoff?', ['Helium ist ein Edelgas: Es brennt nicht und reagiert praktisch nicht.', 'Helium ist schwerer als Luft.', 'Wasserstoff gibt es nicht zu kaufen.']]],
          why: 'Helium ist leichter als Luft, darum steigt der Ballon. Wasserstoff ist noch leichter, brennt aber und kann mit Luft explodieren. Helium gehört zu den Edelgasen und reagiert praktisch nicht.',
          sc: { dur: 4500, fx: 'ballons', cap: [[0, 'Zwei Ballons: Helium (gelb) und Luft (blau)'], [.2, 'Loslassen!'], [.7, 'Helium steigt, Luft sinkt']] } },
        { id: 'zahnpasta', item: 'zahnpasta', n: 'Eierschale mit Fluorid-Zahnpasta in Essig', safe: 'Schutzbrille auf.',
          pred: ['An der eingecremten Schale sprudelt es viel weniger.', 'Beide sprudeln gleich stark.', 'Die Zahnpasta macht die Schale weich.'],
          eig: [['Schale ohne Zahnpasta', 'fest, weiß', 'viele Bläschen, wird angegriffen'], ['Schale mit Zahnpasta', 'fest, weiß', 'kaum Bläschen']],
          deut: [['Was schützt die Eierschale?', ['Das Fluorid bildet eine Schicht, die Säure schlechter angreifen kann.', 'Die Zahnpasta ist klebrig.', 'Die Zahnpasta macht den Essig süß.']]],
          why: 'Eierschale und Zahnschmelz enthalten Calcium-Verbindungen, die von Säuren angegriffen werden. Fluorid baut sich in die Oberfläche ein und macht sie widerstandsfähiger gegen Säure.',
          sc: { dur: 5000, st: [{ v: 'becher', lab: 'ohne Zahnpasta', liq: [[0, '#f3ecd2']], lvl: [[0, .55]], obj: { k: 'schale', col: [[0, '#fbf6ea']] }, bub: [.1, 1, 16] }, { v: 'becher', lab: 'mit Zahnpasta', liq: [[0, '#f3ecd2']], lvl: [[0, .55]], obj: { k: 'schale', col: [[0, '#e9f6ff']] }, bub: [.3, 1, 3] }],
            cap: [[0, 'Zwei Eierschalen in Essig'], [.15, 'Es sprudelt: Gas entsteht'], [.6, 'Rechts kaum Bläschen']] } },
        { id: 'chlor', item: 'chlor', n: 'Chlorwasser und blaue Tinte (Lehrerversuch)', safe: 'Lehrerversuch im Abzug. Chlor ist giftig.',
          pred: ['Die blaue Farbe verschwindet.', 'Die Tinte wird dunkler.', 'Es passiert nichts.'],
          eig: [['Flüssigkeit', 'blau (Tinte)', 'fast farblos']],
          deut: [['Warum verschwindet die Farbe?', ['Chlor ist sehr reaktionsfreudig und zerstört den Farbstoff.', 'Die Tinte verdunstet.', 'Chlor ist weiß und überdeckt das Blau.']],
            ['Wozu nutzt man das im Schwimmbad?', ['Chlor zerstört auch Keime.', 'Damit das Wasser blau aussieht.', 'Damit das Wasser wärmer wird.']]],
          why: 'Chlor ist ein Halogen und sehr reaktionsfreudig. Es greift Farbstoffe und Keime an. Im Schwimmbad reicht eine winzige Menge, um das Wasser keimfrei zu halten.',
          sc: { dur: 4600, st: [{ v: 'becher', liq: [[0, '#3f6fe0'], [.25, '#3f6fe0'], [.85, '#eef6e0']], lvl: [[0, .6]], tropf: [.1, .3, '#e8f59a'] }], abzug: 1,
            cap: [[0, 'Wasser mit blauer Tinte'], [.12, 'Etwas Chlorwasser dazu'], [.5, 'Die Farbe verschwindet']] } }
      ],
      7: [
        { id: 'etikett', item: 'etikett', n: 'Mineralwasser und destilliertes Wasser eindampfen', safe: 'Heiße Schalen nur mit Zange anfassen.',
          pred: ['Beim Mineralwasser bleibt ein weißer Rand zurück, beim destillierten Wasser nicht.', 'Bei beiden bleibt nichts zurück.', 'Bei beiden bleibt gleich viel zurück.'],
          eig: [['Mineralwasser', 'klar', 'weißer Rückstand'], ['destilliertes Wasser', 'klar', 'kein Rückstand']],
          deut: [['Was ist der weiße Rückstand?', ['Salze, die im Mineralwasser gelöst waren (Ionen wie Calcium und Natrium).', 'Kalk aus der Schale.', 'Eingetrocknete Luft.']]],
          why: 'Auf dem Etikett stehen die gelösten Mineralstoffe: Das sind Ionen. Beim Eindampfen verdunstet nur das Wasser, die Salze bleiben zurück. Destilliertes Wasser enthält keine Salze.',
          sc: { dur: 5200, st: [{ v: 'schale', lab: 'Mineralwasser', heat: [0, 1], liq: [[0, '#bfe0ff']], lvl: [[0, .9], [.8, 0]], rest: [.75, '#ffffff'], steam: [.1, .8] }, { v: 'schale', lab: 'destilliert', heat: [0, 1], liq: [[0, '#bfe0ff']], lvl: [[0, .9], [.8, 0]], steam: [.1, .8] }],
            cap: [[0, 'Zwei Schalen auf der Heizplatte'], [.3, 'Das Wasser verdampft …'], [.85, 'Nur links bleibt etwas zurück']] } },
        { id: 'kristall', item: 'kristall', n: 'Salzkristalle züchten', safe: 'Heiße Lösung vorsichtig umfüllen.',
          pred: ['Am Faden wachsen kleine Würfel.', 'Es wachsen runde Kugeln.', 'Es passiert gar nichts.'],
          eig: [['Lösung', 'klar, viel Salz gelöst', 'weniger Wasser'], ['Faden', 'leer', 'mit Würfel-Kristallen']],
          deut: [['Warum sind die Kristalle Würfel?', ['Die Ionen ordnen sich in einem würfelförmigen Ionengitter an.', 'Das Glas ist eckig.', 'Der Faden formt sie.']]],
          why: 'Wenn Wasser verdunstet, ist für das gelöste Salz zu wenig Wasser da. Die Natrium- und Chlorid-Ionen lagern sich regelmäßig aneinander: Es wächst ein würfelförmiges Ionengitter.',
          sc: { dur: 5600, st: [{ v: 'becher', liq: [[0, '#e6f3ff']], lvl: [[0, .7], [1, .45]], faden: 1, kristalle: [[0, 0], [.2, 0], [1, 1]] }], meter: { n: 'Zeit', u: 'Tage', kf: [[0, 0], [1, 6]] },
            cap: [[0, 'Gesättigte Salzlösung, darin ein Faden'], [.3, 'Ein paar Tage warten …'], [.8, 'Würfel-Kristalle!']] } },
        { id: 'infusion', item: 'infusion', n: 'Leitfähigkeit: drei Wasserproben', safe: 'Nur Batterie verwenden. Geräte nicht nass anfassen.',
          pred: ['Die Kochsalzlösung leitet am besten, destilliertes Wasser fast gar nicht.', 'Alle drei leiten gleich gut.', 'Destilliertes Wasser leitet am besten.'],
          eig: [['destilliertes Wasser', 'Lampe aus', 'Lampe aus'], ['Leitungswasser', 'Lampe aus', 'Lampe glimmt schwach'], ['Kochsalzlösung 0,9 %', 'Lampe aus', 'Lampe leuchtet hell']],
          deut: [['Warum leitet die Kochsalzlösung?', ['Sie enthält frei bewegliche Ionen, die Ladung transportieren.', 'Salz ist ein Metall.', 'Wasser leitet immer gleich gut.']]],
          why: 'Strom fließt, wenn sich geladene Teilchen bewegen können. In der Kochsalzlösung schwimmen Natrium- und Chlorid-Ionen. Eine Infusion ist so eine Lösung: Sie hat genau so viele Ionen wie unser Blut.',
          sc: { dur: 4200, st: [{ v: 'becher', lab: 'destilliert', liq: [[0, W0]], lvl: [[0, .6]], leit: [[0, 0]] }, { v: 'becher', lab: 'Leitungswasser', liq: [[0, W0]], lvl: [[0, .6]], leit: [[0, 0], [.3, 0], [.4, .25]] }, { v: 'becher', lab: 'Kochsalz 0,9 %', liq: [[0, '#e8f4ff']], lvl: [[0, .6]], leit: [[0, 0], [.3, 0], [.4, 1]] }],
            cap: [[0, 'Drei Proben, drei Lampen'], [.3, 'Strom einschalten'], [.5, 'Je mehr Ionen, desto heller']] } },
        { id: 'duenger', item: 'duenger', n: 'Dünger in der Flamme', safe: 'Schutzbrille auf, Haare zusammenbinden.',
          pred: ['Die Flamme färbt sich blassviolett.', 'Die Flamme färbt sich grün.', 'Die Flamme geht aus.'],
          eig: [['Flamme', 'blau, kaum sichtbar', 'blassviolett']],
          deut: [['Welches Element zeigt die violette Farbe?', ['Kalium: Dünger enthält Kaliumsalze.', 'Natrium: Es färbt die Flamme violett.', 'Stickstoff: Er leuchtet violett.']]],
          why: 'Pflanzen brauchen Kalium. Viele Dünger enthalten deshalb Kaliumsalze. In der Flamme geben Kalium-Ionen typisches blassviolettes Licht ab. So kann man Kalium nachweisen.',
          sc: { dur: 4200, st: [{ v: 'brenner', fcol: [[0, '#6a8cff'], [.3, '#6a8cff'], [.45, '#c58cff']], stab: .25 }],
            cap: [[0, 'Brennerflamme'], [.25, 'Ein Stäbchen mit Dünger in die Flamme'], [.5, 'Blassviolett: Kalium!']] } }
      ],
      8: [
        { id: 'silber', item: 'silber', n: 'Silber putzen mit Alufolie', safe: 'Heißes Salzwasser: Vorsicht beim Eingießen.',
          pred: ['Der schwarze Belag verschwindet, der Löffel glänzt wieder.', 'Der Löffel wird noch schwärzer.', 'Die Alufolie wird silbern und der Löffel grau.'],
          eig: [['Löffel', 'schwarz angelaufen', 'silbern glänzend'], ['Alufolie', 'glänzend', 'matt, angegriffen']],
          deut: [['Was passiert dabei?', ['Aluminium gibt Elektronen an die Silber-Ionen im Belag ab, es entsteht wieder Silber.', 'Das Salz schrubbt den Belag ab.', 'Das heiße Wasser löst den Belag nur auf.']],
            ['Wie heißt so eine Reaktion?', ['Redoxreaktion', 'Neutralisation', 'Schmelzen']]],
          why: 'Der Belag ist Silbersulfid, darin steckt Silber als Ionen. Aluminium ist unedler und gibt Elektronen ab (Oxidation). Die Silber-Ionen nehmen sie auf (Reduktion). Es entsteht wieder Silber.',
          sc: { dur: 5200, st: [{ v: 'schale', liq: [[0, W0]], lvl: [[0, .7]], folie: 1, obj: { k: 'loeffel', col: [[0, '#2d2d33'], [.25, '#2d2d33'], [.9, '#d9dde6']] }, bub: [.2, .8, 5], steam: [0, .5] }],
            cap: [[0, 'Heißes Salzwasser, Alufolie, schwarzer Löffel'], [.3, 'Ein paar Minuten warten …'], [.8, 'Der Löffel glänzt wieder']] } },
        { id: 'boot', item: 'boot', n: 'Eisennagel mit und ohne Zink', safe: 'Salzwasser nicht trinken.',
          pred: ['Der Nagel mit Zink bleibt blank, das Zink wird angegriffen.', 'Beide Nägel rosten gleich.', 'Der Nagel mit Zink rostet schneller.'],
          eig: [['Nagel allein', 'grau', 'rostig'], ['Nagel mit Zinkstück', 'grau', 'grau, kein Rost'], ['Zinkstück', 'glänzend', 'grau, angefressen']],
          deut: [['Warum rostet der Nagel mit Zink nicht?', ['Zink ist unedler und gibt seine Elektronen zuerst ab: Es opfert sich für das Eisen.', 'Zink ist ein Schutzlack.', 'Zink macht das Wasser süß.']]],
          why: 'Das Zinkstück ist eine Opferanode. Zink gibt leichter Elektronen ab als Eisen. Solange Zink da ist, löst sich Zink auf und nicht das Eisen. Darum schraubt man Zinkklötze an Schiffe.',
          sc: { dur: 5200, st: [{ v: 'becher', lab: 'Nagel allein', liq: [[0, W0], [1, '#ecd3ad']], lvl: [[0, .55]], obj: { k: 'nagel', col: [[0, '#8a96a8'], [1, '#a8501e']] } }, { v: 'becher', lab: 'Nagel + Zink', liq: [[0, W0]], lvl: [[0, .55]], obj: { k: 'nagel', col: [[0, '#8a96a8']] }, zink: [[0, '#c9d3dc'], [1, '#7f8790']] }],
            meter: { n: 'Zeit', u: 'Tage', kf: [[0, 0], [1, 5]] }, cap: [[0, 'Zwei Nägel in Salzwasser, rechts mit Zink'], [.3, 'Ein paar Tage später …'], [.85, 'Das Zink hat das Eisen geschützt']] } },
        { id: 'zahn', item: 'zahn', n: 'Alufolie und Kupfermünze mit Salzwasser', safe: 'Nur Spannung messen, nichts in den Mund nehmen.',
          pred: ['Das Messgerät zeigt eine kleine Spannung.', 'Es zeigt nichts an.', 'Es gibt einen Funken.'],
          eig: [['Spannung', '0 V', 'etwa 0,5 V']],
          deut: [['Was braucht man für so eine Batterie?', ['Zwei verschiedene Metalle und eine Lösung mit Ionen.', 'Zwei gleiche Metalle.', 'Nur Salzwasser.']],
            ['Warum zwickt es, wenn Alufolie eine Zahnfüllung aus Metall berührt?', ['Folie, Füllung und Speichel bilden eine kleine Batterie: Ein Strom reizt den Nerv.', 'Die Folie ist zu kalt.', 'Die Folie ist scharfkantig.']]],
          why: 'Zwei verschiedene Metalle in einer Ionenlösung bilden eine Batterie: Das unedlere Metall gibt Elektronen ab. Im Mund ist Speichel die Lösung. Darum zwickt Alufolie auf einer Metallfüllung.',
          sc: { dur: 4200, fx: 'muenze', cap: [[0, 'Alufolie, Papier mit Salzwasser, Kupfermünze'], [.35, 'Messgerät anschließen'], [.6, 'Eine kleine Spannung!']] } },
        { id: 'galvanik', item: 'galvanik', n: 'Einen Schlüssel verkupfern', safe: 'Schutzbrille und Handschuhe. Kupfersulfatlösung ist giftig.',
          pred: ['Der Schlüssel am Minuspol bekommt einen Kupferüberzug.', 'Der Schlüssel löst sich auf.', 'Es passiert nichts.'],
          eig: [['Schlüssel (Minuspol)', 'silbergrau', 'kupferrot überzogen'], ['Lösung', 'blau', 'blau'], ['Kupferblech (Pluspol)', 'kupferrot', 'etwas dünner']],
          deut: [['Wie kommt das Kupfer auf den Schlüssel?', ['Kupfer-Ionen aus der Lösung nehmen am Minuspol Elektronen auf und werden zu Kupfer.', 'Das Kupfer spritzt hinüber.', 'Der Schlüssel färbt sich nur.']]],
          why: 'Am Minuspol gibt es viele Elektronen. Die positiven Kupfer-Ionen nehmen dort Elektronen auf und werden zu Kupfer-Atomen: Sie setzen sich als Schicht ab. So vergoldet man auch Schmuck.',
          sc: { dur: 5200, st: [{ v: 'becher', liq: [[0, '#5aa8f0']], lvl: [[0, .65]], galv: [[0, '#b9c2cc'], [.2, '#b9c2cc'], [.9, '#c8743c']] }],
            cap: [[0, 'Schlüssel und Kupferblech in Kupfersulfatlösung'], [.2, 'Strom an'], [.7, 'Der Schlüssel wird kupferrot']] } }
      ],
      9: [
        { id: 'spuelmittel', item: 'spuelmittel', n: 'Pfeffer und Spülmittel', safe: 'Nichts trinken, Hände danach waschen.',
          pred: ['Der Pfeffer flüchtet schlagartig zum Rand.', 'Der Pfeffer sinkt sofort.', 'Es passiert nichts.'],
          eig: [['Pfeffer', 'gleichmäßig verteilt auf dem Wasser', 'am Rand'], ['Wasseroberfläche', 'glatt, gespannt', 'Spannung zerstört']],
          deut: [['Was bewirkt das Spülmittel?', ['Es zerstört die Oberflächenspannung des Wassers.', 'Pfeffer mag kein Spülmittel.', 'Es macht das Wasser schwerer.']]],
          why: 'Wassermoleküle ziehen sich gegenseitig an, an der Oberfläche entsteht eine Art Haut: die Oberflächenspannung. Spülmittel-Teilchen schieben sich dazwischen und zerstören sie. Das Wasser zieht den Pfeffer nach außen.',
          sc: { dur: 4200, fx: 'pfeffer', cap: [[0, 'Pfeffer auf Wasser'], [.25, 'Ein Tropfen Spülmittel in die Mitte'], [.45, 'Der Pfeffer flüchtet!']] } },
        { id: 'oel', item: 'oel', n: 'Öl und Wasser schütteln', safe: 'Gut verschließen, nicht trinken.',
          pred: ['Nach dem Schütteln trennt sich alles wieder: Öl oben, Wasser unten.', 'Öl und Wasser mischen sich für immer.', 'Das Öl sinkt nach unten.'],
          eig: [['direkt nach dem Schütteln', '–', 'trüb, Tröpfchen'], ['nach einer Minute', '–', 'zwei Schichten: Öl oben']],
          deut: [['Warum mischen sich Öl und Wasser nicht?', ['Wasser ist polar, Öl unpolar: Ölmoleküle passen nicht zwischen die Wassermoleküle.', 'Öl ist schwerer als Wasser.', 'Öl ist fest.']],
            ['Warum schwimmt das Öl oben?', ['Öl hat eine geringere Dichte als Wasser.', 'Öl ist warm.', 'Öl ist voller Luft.']]],
          why: 'Wassermoleküle sind Dipole und halten über Wasserstoffbrücken zusammen. Ölmoleküle sind unpolar und können da nicht mitmachen. Weil Öl leichter ist, schwimmt es oben.',
          sc: { dur: 5000, st: [{ v: 'rg', liq: [[0, W0]], lvl: [[0, .72]], oel: .28, schuett: [.15, .4] }],
            cap: [[0, 'Wasser und Öl im Reagenzglas'], [.15, 'Kräftig schütteln …'], [.45, 'Trüb: lauter Tröpfchen'], [.8, 'Wieder getrennt: Öl oben']] } },
        { id: 'wasserlaeufer', item: 'wasserlaeufer', n: 'Eine Büroklammer schwimmt', safe: 'Ruhig arbeiten, Wasser nicht verschütten.',
          pred: ['Die Büroklammer liegt auf dem Wasser und geht erst mit Spülmittel unter.', 'Die Büroklammer geht sofort unter.', 'Die Büroklammer schwimmt auch mit Spülmittel.'],
          eig: [['Büroklammer', 'vorsichtig aufgelegt', 'liegt auf der Wasseroberfläche'], ['nach 1 Tropfen Spülmittel', '–', 'sinkt']],
          deut: [['Was trägt die Büroklammer?', ['Die Oberflächenspannung: Die Wassermoleküle halten an der Oberfläche fest zusammen.', 'Luft unter der Klammer.', 'Die Klammer ist leichter als Wasser.']]],
          why: 'Stahl ist schwerer als Wasser und müsste untergehen. Aber die Wassermoleküle bilden durch ihre Anziehung eine Art Haut. Wasserläufer nutzen das. Spülmittel zerstört die Haut, und die Klammer sinkt.',
          sc: { dur: 5000, st: [{ v: 'becher', liq: [[0, W0]], lvl: [[0, .7]], klammer: .55, tropf: [.45, .55, '#9be37a'] }],
            cap: [[0, 'Büroklammer vorsichtig aufs Wasser legen'], [.2, 'Sie liegt oben!'], [.45, 'Ein Tropfen Spülmittel …'], [.7, '… und sie sinkt']] } },
        { id: 'flasche', item: 'flasche', n: 'Wasser gefriert im Becher', safe: 'Keine Glasflaschen einfrieren!',
          pred: ['Das Eis steht über den Rand: Es braucht mehr Platz als das Wasser.', 'Das Eis nimmt weniger Platz ein.', 'Es bleibt genau gleich viel.'],
          eig: [['Füllhöhe', 'bis zum Rand (Wasser)', 'Eis wölbt sich über den Rand']],
          deut: [['Warum braucht Eis mehr Platz?', ['Im Eis halten Wasserstoffbrücken die Moleküle in einem lockeren Gitter mit Lücken.', 'Eis enthält Luft aus dem Gefrierfach.', 'Kälte macht alle Stoffe größer.']]],
          why: 'Beim Gefrieren ordnen sich die Wassermoleküle über Wasserstoffbrücken zu einem lockeren Gitter. Eis braucht etwa 9 Prozent mehr Platz. Darum platzen volle Glasflaschen im Gefrierfach.',
          sc: { dur: 5200, st: [{ v: 'becher', liq: [[0, '#bfe0ff'], [.4, '#bfe0ff'], [.8, '#e6f4ff']], lvl: [[0, .98], [.4, .98], [.85, 1.08]], eis: [[0, 0], [.4, 0], [.85, 1]] }], meter: { n: 'Temperatur', u: '°C', kf: [[0, 20], [.4, 0], [.7, 0], [1, -18]] },
            cap: [[0, 'Becher randvoll mit Wasser'], [.3, 'Ab ins Gefrierfach (Zeitraffer)'], [.8, 'Das Eis wölbt sich über den Rand']] } }
      ],
      10: [
        { id: 'apotheke', item: 'apotheke', n: 'Tablette gegen Sodbrennen in Salzsäure', safe: 'Schutzbrille auf. Verdünnte Salzsäure nur mit Pipette.',
          pred: ['Die Tablette sprudelt, der pH-Wert steigt in Richtung 7.', 'Der pH-Wert sinkt weiter.', 'Nichts ändert sich.'],
          eig: [['Indikatorfarbe', 'rot (sauer)', 'grün (neutral)'], ['pH-Wert', 'etwa 1', 'etwa 7'], ['Tablette', 'fest', 'sprudelt, löst sich auf']],
          deut: [['Was passiert mit der Säure?', ['Die Base in der Tablette neutralisiert die Säure: Es entstehen Wasser und ein Salz.', 'Die Säure wird nur verdünnt.', 'Die Säure verdampft.']]],
          why: 'Mittel gegen Sodbrennen enthalten Basen wie Calciumcarbonat. Sie reagieren mit der Salzsäure. Dabei entstehen Wasser und ein Salz (und hier etwas Kohlenstoffdioxid). Das nennt man Neutralisation.',
          sc: { dur: 5600, st: [{ v: 'becher', liq: [[0, '#ff6a5a'], [.2, '#ff6a5a'], [.55, '#ffb44a'], [.9, '#5ad16a']], lvl: [[0, .55]], obj: { k: 'tab', size: [[0, 1], [.15, 1], [.85, 0]] }, bub: [.15, .8, 12] }],
            meter: { n: 'pH-Wert', u: '', d: 1, kf: [[0, 1], [.15, 1], [.9, 7], [1, 7]] }, cap: [[0, 'Salzsäure mit Universalindikator: rot'], [.15, 'Die Tablette kommt hinein'], [.55, 'Es sprudelt, die Farbe wechselt'], [.9, 'Grün: neutral']] } },
        { id: 'natron', item: 'natron', n: 'Natronlösung mit Indikator', safe: 'Schutzbrille auf.',
          pred: ['Der Indikator wird blaugrün: Die Lösung ist schwach alkalisch.', 'Der Indikator wird rot: Die Lösung ist sauer.', 'Der Indikator bleibt farblos.'],
          eig: [['Farbe mit Universalindikator', 'gelbgrün (Wasser)', 'blaugrün'], ['pH-Wert', 'etwa 7', 'etwa 8']],
          deut: [['Was zeigt der pH-Wert 8?', ['Die Lösung ist schwach alkalisch.', 'Die Lösung ist stark sauer.', 'Die Lösung ist genau neutral.']]],
          why: 'Natron (Natriumhydrogencarbonat) reagiert in Wasser schwach alkalisch. Darum hilft es gegen zu viel Säure, zum Beispiel beim Backen oder bei Sodbrennen.',
          sc: { dur: 4200, st: [{ v: 'becher', liq: [[0, '#c8e65a'], [.25, '#c8e65a'], [.7, '#3fb5a0']], lvl: [[0, .55]], obj: { k: 'pulver', col: [[0, '#ffffff']], size: [[0, 1], [.25, 1], [.6, 0]] } }],
            meter: { n: 'pH-Wert', u: '', d: 1, kf: [[0, 7], [.25, 7], [.7, 8.3], [1, 8.3]] }, cap: [[0, 'Wasser mit Universalindikator'], [.2, 'Ein Löffel Natron'], [.6, 'Blaugrün: schwach alkalisch']] } },
        { id: 'duschgel', item: 'duschgel', n: 'Seife und Duschgel im Vergleich', safe: 'Schutzbrille auf, nichts in die Augen.',
          pred: ['Seife ist alkalisch, Duschgel leicht sauer.', 'Beide sind stark sauer.', 'Beide sind genau neutral.'],
          eig: [['Seifenlösung', 'farblos', 'blau, pH etwa 10'], ['Duschgel-Lösung', 'farblos', 'gelborange, pH etwa 5,5']],
          deut: [['Warum steht auf Duschgel oft „pH-hautneutral 5,5“?', ['Unsere Haut ist leicht sauer, das Duschgel passt dazu.', 'Bei pH 5,5 ist es genau neutral.', 'Weil es dann besser schäumt.']]],
          why: 'Die Haut hat einen leicht sauren Schutzmantel mit pH etwa 5,5. Seife ist alkalisch und stört ihn kurz. Duschgel ist auf den pH-Wert der Haut eingestellt. „Hautneutral“ heißt also nicht pH 7.',
          sc: { dur: 4200, st: [{ v: 'becher', lab: 'Seife', liq: [[0, '#f4f7fb'], [.3, '#f4f7fb'], [.7, '#4a6fe0']], lvl: [[0, .55]], tropf: [.15, .3, '#c8e65a'] }, { v: 'becher', lab: 'Duschgel', liq: [[0, '#f4f7fb'], [.3, '#f4f7fb'], [.7, '#ffb04a']], lvl: [[0, .55]], tropf: [.15, .3, '#c8e65a'] }],
            cap: [[0, 'Seifenlösung und Duschgel-Lösung'], [.15, 'Universalindikator dazu'], [.6, 'Blau: alkalisch · Orange: leicht sauer']] } },
        { id: 'ameisen', item: 'ameisen', n: 'Indikatorpapier am Ameisenhaufen', safe: 'Nicht in den Ameisenhaufen greifen.',
          pred: ['Das Papier färbt sich rot: Ameisen versprühen eine Säure.', 'Das Papier wird blau.', 'Das Papier bleibt gelb.'],
          eig: [['Indikatorpapier', 'gelb', 'rot']],
          deut: [['Welche Säure versprühen Ameisen?', ['Ameisensäure', 'Salzsäure', 'Zitronensäure']]],
          why: 'Viele Ameisen verteidigen sich mit Ameisensäure. Sie versprühen sie, wenn man ihren Haufen stört. Feuchtes Indikatorpapier zeigt die Säure durch Rotfärbung an.',
          sc: { dur: 4600, fx: 'ameisen', cap: [[0, 'Feuchtes Indikatorpapier über dem Ameisenhaufen'], [.3, 'Die Ameisen verteidigen sich …'], [.7, 'Rot: sauer!']] } }
      ],
      11: [
        { id: 'desinfektion', item: 'desinfektion', n: 'Desinfektionsmittel am Thermometer', safe: 'Ethanol ist leicht entzündlich: keine Flamme in der Nähe.',
          pred: ['Das Thermometer zeigt weniger an: Beim Verdunsten wird es kalt.', 'Das Thermometer zeigt mehr an.', 'Die Temperatur bleibt gleich.'],
          eig: [['Temperatur', '22 °C', 'etwa 12 °C'], ['Tuch', 'nass', 'schnell trocken']],
          deut: [['Warum wird es kalt?', ['Ethanol verdunstet schnell und nimmt dabei Wärme aus der Umgebung auf.', 'Ethanol ist im Kühlschrank gelagert.', 'Ethanol reagiert mit dem Thermometer.']]],
          why: 'Ethanol hat eine niedrige Siedetemperatur (78 °C) und verdunstet schon bei Raumtemperatur schnell. Für das Verdunsten braucht es Wärme, die es der Umgebung entzieht. Darum fühlt sich Desinfektionsmittel kalt an.',
          sc: { dur: 5000, fx: 'thermo', meter: { n: 'Temperatur', u: '°C', kf: [[0, 22], [.25, 22], [.85, 12], [1, 12]] }, cap: [[0, 'Thermometer mit einem Tuch umwickelt'], [.2, 'Desinfektionsmittel drauf'], [.6, 'Es verdunstet, die Temperatur sinkt']] } },
        { id: 'destillation', item: 'destillation', n: 'Rotwein destillieren (Lehrerversuch)', safe: 'Lehrerversuch, Siedesteinchen nicht vergessen. Das Destillat wird nicht getrunken.',
          pred: ['Bei etwa 78 °C tropft eine klare Flüssigkeit, die brennt.', 'Es tropft roter Wein heraus.', 'Es tropft erst bei 100 °C etwas.'],
          eig: [['Temperatur am Thermometer', '20 °C', 'etwa 78 °C, dann gleichbleibend'], ['Destillat', '–', 'klar, riecht nach Alkohol, brennbar']],
          deut: [['Warum kann man Alkohol aus dem Wein abtrennen?', ['Ethanol hat eine niedrigere Siedetemperatur als Wasser.', 'Ethanol ist schwerer als Wasser.', 'Der rote Farbstoff verdampft zuerst.']]],
          why: 'Destillieren trennt Stoffe mit verschiedenen Siedetemperaturen. Ethanol siedet bei 78 °C, Wasser bei 100 °C. Zuerst verdampft vor allem Ethanol, kühlt im Kühler ab und tropft heraus. In der Raffinerie trennt man Erdöl genauso.',
          sc: { dur: 6000, fx: 'destille', meter: { n: 'Temperatur', u: '°C', kf: [[0, 20], [.4, 78], [1, 79]] }, cap: [[0, 'Rotwein im Kolben, Heizpilz an'], [.4, 'Bei 78 °C steigt Dampf auf'], [.6, 'Im Kühler wird er wieder flüssig'], [.85, 'Klares Destillat: Ethanol mit wenig Wasser']] } },
        { id: 'moor', item: 'moor', n: 'Sumpfgas auffangen und anzünden (Lehrerversuch)', safe: 'Lehrerversuch im Freien, Abstand halten.',
          pred: ['Das Gas brennt mit blauer Flamme.', 'Das Gas löscht die Flamme.', 'Das Gas riecht nur, brennt aber nicht.'],
          eig: [['Gas aus dem Schlamm', 'farblos', 'brennt mit bläulicher Flamme']],
          deut: [['Welches Gas ist im Sumpfgas vor allem enthalten?', ['Methan, das einfachste Alkan.', 'Sauerstoff.', 'Helium.']]],
          why: 'Im Moor zersetzen Bakterien Pflanzenreste ohne Sauerstoff. Dabei entsteht Methan. Es brennt mit Sauerstoff zu Kohlenstoffdioxid und Wasser. Methan ist auch ein starkes Treibhausgas.',
          sc: { dur: 5200, fx: 'sumpf', cap: [[0, 'Ein Trichter über dem Schlamm'], [.2, 'Gasblasen steigen auf und sammeln sich'], [.65, 'Anzünden: blaue Flamme']] } },
        { id: 'plastik', item: 'plastik', n: 'Apfelrest und Plastiktüte im Kompost', safe: 'Handschuhe tragen.',
          pred: ['Der Apfelrest verschwindet, die Tüte bleibt fast unverändert.', 'Beide verschwinden gleich schnell.', 'Die Tüte verschwindet zuerst.'],
          eig: [['Apfelrest', 'frisch', 'zersetzt'], ['Plastiktüte', 'neu', 'kaum verändert']],
          deut: [['Warum bleibt die Plastiktüte so lange?', ['Ihre langen Kohlenstoffketten können Bakterien kaum zerlegen.', 'Plastik ist ein Metall.', 'Plastik ist zu groß.']]],
          why: 'Kunststoffe bestehen aus sehr langen Molekülketten. Bakterien und Pilze können sie kaum abbauen. Eine Tüte zerfällt nur langsam in kleine Stücke (Mikroplastik). Darum gehört Plastik in den Gelben Sack.',
          sc: { dur: 5200, st: [{ v: 'erde', lab: 'Apfelrest', obj: { k: 'apfelrest', size: [[0, 1], [1, 0]] } }, { v: 'erde', lab: 'Plastiktüte', obj: { k: 'tuete', size: [[0, 1], [1, .92]] } }],
            meter: { n: 'Zeit', u: 'Wochen', kf: [[0, 0], [1, 12]] }, cap: [[0, 'Beides kommt in feuchte Komposterde'], [.3, 'Wochen vergehen (Zeitraffer)'], [.85, 'Der Apfel ist weg, die Tüte nicht']] } }
      ]
    };

    /* ---------- Versuchsbild ---------- */
    const kv = (x, p) => x == null ? null : Array.isArray(x) ? (typeof x[0][1] === 'string' ? kfMix(x, p) : kfLerp(x, p)) : x;
    const F = 'font-family="Nunito,sans-serif" font-weight="800"';
    const txt = (x, y, t, s, c) => `<text x="${x}" y="${y}" text-anchor="middle" font-size="${s || 14}" fill="${c || O}" ${F}>${esc(t)}</text>`;
    const halo = (x, y, r, c, a) => a > 0 ? `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" opacity="${Math.min(1, a).toFixed(2)}"/>` : '';
    const rn = i => { const x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x); };
    const bubbles = (p, x0, x1, y0, y1, n) => { let s = ''; for (let i = 0; i < n; i++) { const q = (p * 5 + i * 0.37) % 1, bx = x0 + rn(i + 1) * (x1 - x0); s += `<circle cx="${bx.toFixed(1)}" cy="${(y1 - q * (y1 - y0)).toFixed(1)}" r="${2.5 + (i % 3)}" fill="#fff" stroke="${O}" stroke-width="1.2" opacity=".9"/>`; } return s; };
    const puffs = (p, x, y0, n, c, spread) => { let s = ''; for (let i = 0; i < n; i++) { const q = (p * 4 + i / n) % 1; s += `<circle cx="${(x + Math.sin(q * 6 + i) * spread).toFixed(1)}" cy="${(y0 - q * 90).toFixed(1)}" r="${(8 + q * 12).toFixed(1)}" fill="${c}" opacity="${(0.7 - q * 0.65).toFixed(2)}"/>`; } return s; };
    const flameP = (x, y, f, c, t) => { const h = f * (38 + Math.sin(t * 90) * 4); return h <= 1 ? '' : `<path d="M${x} ${y} C ${x + 14} ${y - 8}, ${x + 10} ${y - h}, ${x} ${y - h - 12} C ${x - 10} ${y - h}, ${x - 14} ${y - 8}, ${x} ${y}Z" fill="${c || '#ffae2a'}" stroke="${O}" stroke-width="2"/><path d="M${x} ${y - 3} C ${x + 6} ${y - 8}, ${x + 4} ${y - h * .6}, ${x} ${y - h * .7} C ${x - 4} ${y - h * .6}, ${x - 6} ${y - 8}, ${x} ${y - 3}Z" fill="#fff3a0"/>`; };
    const plate = (x, on) => `<rect x="${x - 70}" y="278" width="140" height="20" rx="6" fill="#6b7a8f" stroke="${O}" stroke-width="2.5"/><rect x="${x - 56}" y="274" width="112" height="6" rx="3" fill="${on ? '#ff6a3d' : '#9aa6b6'}"/>` + (on ? halo(x, 274, 40, '#ff8a3d', .25) : '');
    const glass = (d, k) => `<path d="${d}" fill="rgba(255,255,255,.28)" stroke="${O}" stroke-width="3.5" stroke-linejoin="round"/><path d="${k}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".75"/>`;
    let clipN = 0;
    function objSVG(o, x, y, p) {
      const c = kv(o.col, p) || '#ccc', s = o.size ? kv(o.size, p) : 1;
      switch (o.k) {
        case 'tab': return s > .02 ? `<ellipse cx="${x}" cy="${y - 6}" rx="${22 * s}" ry="${7 * s + 1}" fill="#f4f4f4" stroke="${O}" stroke-width="2"/>` : '';
        case 'pulver': return s > .02 ? `<path d="M${x - 26 * s} ${y} Q${x} ${y - 22 * s} ${x + 26 * s} ${y}Z" fill="${c}" stroke="${O}" stroke-width="2"/>` : '';
        case 'nagel': return `<rect x="${x - 4}" y="${y - 96}" width="8" height="86" fill="${c}" stroke="${O}" stroke-width="2"/><rect x="${x - 12}" y="${y - 100}" width="24" height="7" rx="2" fill="${c}" stroke="${O}" stroke-width="2"/><path d="M${x - 4} ${y - 10} L${x} ${y} L${x + 4} ${y - 10}Z" fill="${c}" stroke="${O}" stroke-width="2"/>`;
        case 'ring': return `<ellipse cx="${x}" cy="${y - 10}" rx="20" ry="8" fill="none" stroke="${O}" stroke-width="9"/><ellipse cx="${x}" cy="${y - 10}" rx="20" ry="8" fill="none" stroke="${c}" stroke-width="5"/>`;
        case 'apfel': return `<path d="M${x - 50} ${y - 6} Q${x - 52} ${y - 44} ${x} ${y - 48} Q${x + 52} ${y - 44} ${x + 50} ${y - 6}Z" fill="#d9362b" stroke="${O}" stroke-width="3"/><path d="M${x - 42} ${y - 8} Q${x - 42} ${y - 38} ${x} ${y - 40} Q${x + 42} ${y - 38} ${x + 42} ${y - 8}Z" fill="${c}"/><circle cx="${x - 8}" cy="${y - 20}" r="3" fill="#4a2f1a"/><circle cx="${x + 8}" cy="${y - 20}" r="3" fill="#4a2f1a"/>`;
        case 'brot': return `<path d="M${x - 46} ${y} V${y - 70} Q${x - 50} ${y - 100} ${x - 20} ${y - 100} Q${x} ${y - 112} ${x + 20} ${y - 100} Q${x + 50} ${y - 100} ${x + 46} ${y - 70} V${y}Z" fill="#c8843a" stroke="${O}" stroke-width="3"/><path d="M${x - 38} ${y} V${y - 68} Q${x - 40} ${y - 92} ${x - 16} ${y - 92} Q${x} ${y - 102} ${x + 16} ${y - 92} Q${x + 40} ${y - 92} ${x + 38} ${y - 68} V${y}Z" fill="${c}"/>`;
        case 'schoko': { const m = kv(o.melt, p); return `<path d="M${x - 40} ${y} Q${x - 40} ${y - 10 - 26 * (1 - m)} ${x - 30 + 10 * m} ${y - 14 - 22 * (1 - m)} H${x + 30 - 10 * m} Q${x + 40} ${y - 10 - 26 * (1 - m)} ${x + 40} ${y}Z" fill="#6b3a1e" stroke="${O}" stroke-width="2.5"/>` + (m < .5 ? `<path d="M${x - 10} ${y - 4} V${y - 30 * (1 - m)} M${x + 10} ${y - 4} V${y - 30 * (1 - m)}" stroke="#4a2410" stroke-width="2"/>` : ''); }
        case 'blech': return `<path d="M${x - 60} ${y} L${x - 40} ${y - 30} H${x + 60} L${x + 40} ${y}Z" fill="${c}" stroke="${O}" stroke-width="3"/>`;
        case 'schale': return `<path d="M${x - 30} ${y - 4} Q${x} ${y - 44} ${x + 30} ${y - 4}Z" fill="${c}" stroke="${O}" stroke-width="2.5"/>`;
        case 'loeffel': return `<ellipse cx="${x - 30}" cy="${y - 8}" rx="24" ry="9" fill="${c}" stroke="${O}" stroke-width="2.5"/><rect x="${x - 8}" y="${y - 12}" width="64" height="7" rx="3" fill="${c}" stroke="${O}" stroke-width="2.5"/>`;
        case 'apfelrest': return s > .03 ? `<g transform="translate(${x} ${y - 30 * s}) scale(${s})"><path d="M-14 -28 Q-4 -18 -12 0 Q-4 18 -14 28 H14 Q4 18 12 0 Q4 -18 14 -28Z" fill="#fff3c4" stroke="${O}" stroke-width="3"/><path d="M0 -28 v-10" stroke="#6b4630" stroke-width="3"/></g>` : '';
        case 'tuete': return `<path d="M${x - 34} ${y - 4} L${x - 28} ${y - 48} H${x + 28} L${x + 34} ${y - 4}Z" fill="#ffffff" stroke="${O}" stroke-width="2.5" opacity=".95"/><path d="M${x - 18} ${y - 48} Q${x - 10} ${y - 64} ${x - 2} ${y - 48} M${x + 2} ${y - 48} Q${x + 10} ${y - 64} ${x + 18} ${y - 48}" fill="none" stroke="${O}" stroke-width="2.5"/>`;
      }
      return '';
    }
    function station(s, x, p) {
      let h = '', bot = 296;
      const liq = kv(s.liq, p), lvl = s.lvl ? kv(s.lvl, p) : 0, heat = s.heat && p >= s.heat[0] && p <= s.heat[1];
      const inner = (x0, w, top, b) => {   // Flüssigkeit, Bläschen, Gegenstände in einem Gefäß mit Innenraum x0..x0+w, top..b
        const id = 'apc' + (++clipN), ly = b - lvl * (b - top);
        let g = `<defs><clipPath id="${id}"><rect x="${x0 + 3}" y="${top - 40}" width="${w - 6}" height="${b - top + 37}" rx="8"/></clipPath></defs><g clip-path="url(#${id})">`;
        if (liq && lvl > 0) g += `<rect x="${x0}" y="${ly.toFixed(1)}" width="${w}" height="${(b - ly + 4).toFixed(1)}" fill="${liq}"/>`;
        if (s.oel) { const sh = s.schuett ? Math.max(0, 1 - Math.abs((p - (s.schuett[0] + s.schuett[1]) / 2) / ((s.schuett[1] - s.schuett[0]) / 2))) : 0, mixd = s.schuett ? (p < s.schuett[0] ? 0 : p < s.schuett[1] ? 1 : Math.max(0, 1 - (p - s.schuett[1]) / .35)) : 0;
          const oh = s.oel * (b - top); g += `<rect x="${x0}" y="${(ly - oh * (1 - mixd)).toFixed(1)}" width="${w}" height="${(oh * (1 - mixd)).toFixed(1)}" fill="#f2c84a"/>`;
          if (mixd > 0) { g += `<rect x="${x0}" y="${(ly - oh).toFixed(1)}" width="${w}" height="${(b - ly + oh).toFixed(1)}" fill="#f6e3a0" opacity="${(mixd * .8).toFixed(2)}"/>`; for (let i = 0; i < 14; i++) g += `<circle cx="${x0 + 6 + rn(i) * (w - 12)}" cy="${ly - oh + rn(i + 20) * (b - ly + oh)}" r="3" fill="#f2c84a" opacity="${mixd.toFixed(2)}"/>`; }
          void sh; }
        if (s.schaum) { const sh = kv(s.schaum, p); if (sh > 0) for (let i = 0; i < 9; i++) g += `<circle cx="${x0 + 8 + i * (w - 16) / 8}" cy="${(ly - sh * 30 + (i % 2) * 6).toFixed(1)}" r="${8 + (i % 3) * 3}" fill="#fffdf2" stroke="${O}" stroke-width="1.2"/>`; }
        if (s.bub && p >= s.bub[0] && p <= s.bub[1]) g += bubbles(p, x0 + 10, x0 + w - 10, ly + 4, b - 6, s.bub[2]);
        if (s.obj) g += objSVG(s.obj, x + (s.zink ? -14 : 0), b - 2, p);
        if (s.zink) g += `<rect x="${x + 2}" y="${b - 46}" width="24" height="40" rx="4" fill="${kv(s.zink, p)}" stroke="${O}" stroke-width="2"/>` + txt(x + 14, b - 52, 'Zink', 11);
        if (s.eis) { const e = kv(s.eis, p); if (e > 0) g += `<rect x="${x0}" y="${ly.toFixed(1)}" width="${w}" height="${(b - ly + 4).toFixed(1)}" fill="#ffffff" opacity="${(e * .55).toFixed(2)}"/>` + [0, 1, 2].map(i => `<path d="M${x0 + 20 + i * 30} ${b - 20} l10 -18 l10 18" fill="none" stroke="#9ccbff" stroke-width="2" opacity="${e.toFixed(2)}"/>`).join(''); }
        if (s.folie) g += `<rect x="${x0 + 10}" y="${b - 8}" width="${w - 20}" height="6" fill="#d7dde6" stroke="${O}" stroke-width="1.5"/>`;
        if (s.faden) { const k = kv(s.kristalle, p); g += `<line x1="${x}" y1="${top - 30}" x2="${x}" y2="${b - 30}" stroke="${O}" stroke-width="2"/>`; for (let i = 0; i < 9; i++) { const q = clamp(k * 9 - i, 0, 1); if (q > 0) { const z = 6 + rn(i + 3) * 8; g += `<rect x="${x - z / 2 + (i % 2 ? 6 : -6)}" y="${top + 6 + i * ((b - top - 40) / 9)}" width="${z * q}" height="${z * q}" fill="#ffffff" stroke="${O}" stroke-width="1.5"/>`; } } for (let i = 0; i < 6; i++) { const q = clamp(k * 6 - i, 0, 1); if (q > 0) g += `<rect x="${x0 + 12 + i * (w - 30) / 6}" y="${b - 12}" width="${10 * q}" height="${10 * q}" fill="#fff" stroke="${O}" stroke-width="1.5"/>`; } }
        if (s.klammer) { const sink = p > s.klammer ? Math.min(1, (p - s.klammer) / .2) : 0, ky = ly - 3 + sink * (b - ly - 8); g += `<path d="M${x - 22} ${ky} h40 a4 4 0 0 0 0 -8 h-34 a3 3 0 0 0 0 6 h28" fill="none" stroke="#8a96a8" stroke-width="2.5"/>`; if (!sink) g += `<path d="M${x - 30} ${ly} q8 4 16 0 M${x + 14} ${ly} q8 4 16 0" stroke="${O}" stroke-width="1.2" fill="none"/>`; }
        if (s.galv) { const kc = kv(s.galv, p); g += `<rect x="${x - 40}" y="${top - 20}" width="14" height="${b - top + 6}" fill="#c8743c" stroke="${O}" stroke-width="2"/><path d="M${x + 20} ${top - 20} V${b - 50} h12 a10 10 0 1 1 -12 18 Z" fill="${kc}" stroke="${O}" stroke-width="2"/>` + (p > .2 ? bubbles(p, x - 30, x + 30, ly, b - 10, 0) : ''); }
        if (s.leit) { g += `<rect x="${x - 26}" y="${top - 20}" width="10" height="${b - top - 4}" fill="#8a96a8" stroke="${O}" stroke-width="2"/><rect x="${x + 16}" y="${top - 20}" width="10" height="${b - top - 4}" fill="#8a96a8" stroke="${O}" stroke-width="2"/>`; }
        if (s.rest && p >= s.rest[0]) g += `<ellipse cx="${x}" cy="${b - 4}" rx="${w / 2 - 12}" ry="5" fill="none" stroke="${s.rest[1]}" stroke-width="5" opacity="${clamp((p - s.rest[0]) / .1, 0, 1).toFixed(2)}"/><ellipse cx="${x}" cy="${b - 4}" rx="${w / 2 - 12}" ry="5" fill="none" stroke="${O}" stroke-width="1.5" opacity=".8"/>` + [0, 1, 2, 3, 4, 5].map(i => `<rect x="${x - w / 2 + 18 + i * (w - 36) / 5}" y="${b - 9}" width="7" height="5" fill="#fff" stroke="${O}" stroke-width="1" opacity="${clamp((p - s.rest[0]) / .1, 0, 1).toFixed(2)}"/>`).join('');
        return g + '</g>';
      };
      switch (s.v) {
        case 'becher': { const w = 112, x0 = x - w / 2, top = 156; if (s.heat) { h += plate(x, heat); bot = 276; }
          h += inner(x0, w, top, bot);
          h += glass(`M${x0 - 6} ${top - 4} H${x0} V${bot - 8} Q${x0} ${bot} ${x0 + 8} ${bot} H${x0 + w - 8} Q${x0 + w} ${bot} ${x0 + w} ${bot - 8} V${top - 4} H${x0 + w + 6}`, `M${x0 + 12} ${top + 14} V${bot - 24}`);
          for (let i = 1; i <= 3; i++) h += `<path d="M${x0 + w - 18} ${bot - i * 30} h12" stroke="${O}" stroke-width="1.6"/>`;
          if (s.eis) { const e = kv(s.eis, p); if (e > .3) h += `<path d="M${x0 + 2} ${top} Q${x} ${top - 26 * (e - .3) / .7} ${x0 + w - 2} ${top}Z" fill="#e6f4ff" stroke="${O}" stroke-width="2.5"/>`; }
          if (s.leit) { const g = kv(s.leit, p), ly = 76; h += `<path d="M${x - 21} ${top - 20} V${ly + 18} M${x + 21} ${top - 20} V${ly + 18}" stroke="${O}" stroke-width="2.5" fill="none"/>` + halo(x, ly, 30 + g * 26, '#ffd23f', g * .55) + `<circle cx="${x}" cy="${ly}" r="20" fill="${g > .05 ? mix('#f4f7fb', '#fff1a0', g) : '#f4f7fb'}" stroke="${O}" stroke-width="3"/><path d="M${x - 21} ${ly + 18} H${x - 8} V${ly + 8} M${x + 21} ${ly + 18} H${x + 8} V${ly + 8} M${x - 8} ${ly + 8} Q${x} ${ly - 10} ${x + 8} ${ly + 8}" stroke="${O}" stroke-width="2" fill="none"/>`; }
          if (s.galv) h += `<path d="M${x - 33} ${top - 20} V110 H${x - 20} M${x + 26} ${top - 20} V110 H${x + 10}" stroke="${O}" stroke-width="2.5" fill="none"/><rect x="${x - 24}" y="96" width="38" height="26" rx="4" fill="#ffd23f" stroke="${O}" stroke-width="2.5"/>` + txt(x - 38, 104, '+', 16) + txt(x + 32, 104, '−', 16);
          break; }
        case 'rg': { const w = 44, x0 = x - w / 2, top = 120; bot = 280;
          const sx = s.schuett && p >= s.schuett[0] && p <= s.schuett[1] ? Math.sin(p * 140) * 7 : 0;
          h += `<g transform="translate(${sx.toFixed(1)} 0)">` + inner(x0, w, top, bot);
          h += glass(`M${x0} ${top - 6} V${bot - 16} Q${x0} ${bot} ${x} ${bot} Q${x0 + w} ${bot} ${x0 + w} ${bot - 16} V${top - 6}`, `M${x0 + 9} ${top + 8} V${bot - 30}`) + `<rect x="${x0 - 5}" y="${top - 12}" width="${w + 10}" height="8" rx="3" fill="#fff" stroke="${O}" stroke-width="2.5"/></g>`;
          h += `<rect x="${x - 40}" y="${bot - 2}" width="80" height="16" rx="4" fill="#c89456" stroke="${O}" stroke-width="2.5"/>`; break; }
        case 'schale': { const w = 150, x0 = x - w / 2, top = 236; if (s.heat) { h += plate(x, heat); bot = 274; }
          h += inner(x0, w, top, bot);
          h += glass(`M${x0} ${top} Q${x0} ${bot} ${x0 + 24} ${bot} H${x0 + w - 24} Q${x0 + w} ${bot} ${x0 + w} ${top}`, `M${x0 + 14} ${top + 10} Q${x0 + 16} ${bot - 10} ${x0 + 30} ${bot - 8}`);
          if (s.steam && p >= s.steam[0] && p <= s.steam[1]) h += puffs(p, x, top - 6, 4, '#ffffff', 26);
          break; }
        case 'kolben': { const top = 120, nk = 18, bw = 72; const ly = bot - lvl * (bot - top) * 1.4;
          const id = 'apk' + (++clipN);
          h += `<defs><clipPath id="${id}"><path d="M${x - nk} ${top} V${top + 50} L${x - bw} ${bot - 6} Q${x - bw} ${bot} ${x - bw + 8} ${bot} H${x + bw - 8} Q${x + bw} ${bot} ${x + bw} ${bot - 6} L${x + nk} ${top + 50} V${top}Z"/></clipPath></defs><g clip-path="url(#${id})"><rect x="${x - bw}" y="${ly}" width="${2 * bw}" height="${bot - ly}" fill="${liq}"/>`;
          if (s.schaum) { const sh = kv(s.schaum, p); for (let i = 0; i < 9; i++) h += `<circle cx="${x - 60 + i * 15}" cy="${(ly - sh * 50 + (i % 2) * 6).toFixed(1)}" r="${8 + (i % 3) * 3}" fill="#fffdf2" stroke="${O}" stroke-width="1.2" opacity="${sh > 0 ? 1 : 0}"/>`; }
          if (s.bub && p >= s.bub[0] && p <= s.bub[1]) h += bubbles(p, x - 50, x + 50, ly + 4, bot - 6, s.bub[2]);
          h += '</g>' + glass(`M${x - nk} ${top} V${top + 50} L${x - bw} ${bot - 6} Q${x - bw} ${bot} ${x - bw + 8} ${bot} H${x + bw - 8} Q${x + bw} ${bot} ${x + bw} ${bot - 6} L${x + nk} ${top + 50} V${top}`, `M${x - nk - 12} ${top + 76} L${x - bw + 16} ${bot - 20}`);
          const b = kv(s.ballon, p), r = 16 + b * 46;
          h += `<path d="M${x - nk + 2} ${top + 2} L${x - 8} ${top - 14} M${x + nk - 2} ${top + 2} L${x + 8} ${top - 14}" stroke="${O}" stroke-width="3"/><path d="M${x - nk + 2} ${top + 2} L${x - 8} ${top - 14} H${x + 8} L${x + nk - 2} ${top + 2}Z" fill="#ff7a8a"/><ellipse cx="${x}" cy="${top - 14 - r * .9}" rx="${r * .85}" ry="${r}" fill="#ff7a8a" stroke="${O}" stroke-width="3"/><path d="M${x - r * .4} ${top - 14 - r * 1.3} q${r * .2} -${r * .3} ${r * .45} -${r * .25}" stroke="#fff" stroke-width="3" fill="none" opacity=".7"/><rect x="${x - nk - 4}" y="${top - 2}" width="${2 * nk + 8}" height="10" rx="3" fill="#ff5a6e" stroke="${O}" stroke-width="2.5"/>`;
          break; }
        case 'teller': h += `<ellipse cx="${x}" cy="${bot - 6}" rx="86" ry="12" fill="#ffffff" stroke="${O}" stroke-width="3"/>` + objSVG(s.obj, x, bot - 8, p);
          if (s.drop && p >= s.drop[0] && p <= s.drop[1]) { const q = (p - s.drop[0]) / (s.drop[1] - s.drop[0]); h += `<path d="M${x} ${150 + q * 80} q-6 10 0 14 q6 -4 0 -14z" fill="${s.drop[2]}" stroke="${O}" stroke-width="1.5"/><rect x="${x - 8}" y="110" width="16" height="36" rx="5" fill="#fff27a" stroke="${O}" stroke-width="2.5"/>`; }
          break;
        case 'toaster': { const g = s.glow && p >= s.glow[0] && p <= s.glow[1] ? 1 : 0, up = p > .88 ? Math.min(1, (p - .88) / .06) : 0;
          h += `<g transform="translate(0 ${(-up * 60).toFixed(1)})">` + objSVG(s.obj, x, 232, p) + '</g>';
          h += `<rect x="${x - 90}" y="180" width="180" height="114" rx="26" fill="#c9d3dc" stroke="${O}" stroke-width="3.5"/><rect x="${x - 56}" y="186" width="112" height="10" rx="4" fill="${O}"/>` + halo(x, 192, 50, '#ff6a3d', g * .35) + `<rect x="${x + 70}" y="214" width="18" height="34" rx="5" fill="#8a96a8" stroke="${O}" stroke-width="2.5"/>`;
          break; }
        case 'pfanne': { const f = kv(s.flame, p), lid = p >= s.deckel ? Math.min(1, (p - s.deckel) / .08) : 0;
          h += plate(x, true) + `<path d="M${x - 90} 248 H${x + 90} L${x + 80} 276 H${x - 80}Z" fill="#2d2f38" stroke="${O}" stroke-width="3"/><rect x="${x + 90}" y="246" width="90" height="12" rx="5" fill="#2d2f38" stroke="${O}" stroke-width="2.5"/><rect x="${x - 82}" y="248" width="164" height="6" fill="#f2c84a"/>`;
          if (f > 0) { h += halo(x, 220, 80, '#ffb04a', .3 * f); for (let i = -2; i <= 2; i++) h += flameP(x + i * 30, 250, f * (0.8 + rn(i + 7) * .5), '#ff8a2a', p + i); }
          const mv = p < s.deckel - .15 ? 0 : Math.min(1, (p - s.deckel + .15) / .15), lx = x - 190 + mv * 190, ly = (p < s.deckel ? 120 + (1 - mv) * 168 : 120 + lid * 122);
          h += `<path d="M${lx - 92} ${ly} Q${lx} ${ly - 30} ${lx + 92} ${ly}Z" fill="#c9d3dc" stroke="${O}" stroke-width="3"/><rect x="${lx - 12}" y="${ly - 28}" width="24" height="10" rx="4" fill="${O}"/>`;
          break; }
        case 'kohle': { const g = kv(s.glut, p);
          h += `<rect x="${x - 80}" y="270" width="160" height="24" rx="6" fill="#6b7a8f" stroke="${O}" stroke-width="2.5"/>` + halo(x, 252, 60 + g * 30, '#ff8a3d', g * .45);
          for (let i = 0; i < 9; i++) { const cx = x - 50 + (i % 5) * 25 + (i > 4 ? 12 : 0), cy = 262 - (i > 4 ? 18 : 0); h += `<path d="M${cx - 13} ${cy + 8} l4 -16 l18 -2 l6 14 l-10 10z" fill="${mix('#3a2a2a', i % 2 ? '#ffb04a' : '#ff6a2a', g)}" stroke="${O}" stroke-width="2"/>`; }
          if (s.foehn != null && p >= s.foehn) { h += `<g transform="translate(${x + 150} 196)"><rect x="-10" y="-22" width="70" height="44" rx="18" fill="#7a5ae0" stroke="${O}" stroke-width="3"/><rect x="30" y="18" width="18" height="44" rx="6" fill="#7a5ae0" stroke="${O}" stroke-width="3"/><rect x="-22" y="-14" width="14" height="28" rx="4" fill="#4a3aa0" stroke="${O}" stroke-width="2.5"/></g>`; for (let i = 0; i < 3; i++) { const q = (p * 6 + i / 3) % 1; h += `<path d="M${x + 120 - q * 70} ${186 + i * 12} q-10 -6 -20 0" stroke="#9ab0d0" stroke-width="3" fill="none" opacity="${(1 - q).toFixed(2)}"/>`; } }
          break; }
        case 'kerze': { const f = kv(s.flame, p), gl = s.glas && p >= s.glas[0] ? Math.min(1, (p - s.glas[0]) / .1) : 0, bs = kv(s.beschlag, p);
          h += `<rect x="${x - 22}" y="214" width="44" height="80" fill="#fbf3dc" stroke="${O}" stroke-width="3"/><line x1="${x}" y1="214" x2="${x}" y2="202" stroke="${O}" stroke-width="3"/>` + halo(x, 180, 60, '#ffd98a', .25 * f) + flameP(x, 204, f, '#ffae2a', p);
          const gy = 40 + gl * 50; h += `<g opacity="${gl > 0 ? 1 : 0}"><path d="M${x - 60} ${gy + 110} V${gy + 8} Q${x - 60} ${gy} ${x - 52} ${gy} H${x + 52} Q${x + 60} ${gy} ${x + 60} ${gy + 8} V${gy + 110}" fill="rgba(255,255,255,.3)" stroke="${O}" stroke-width="3.5"/>`;
          for (let i = 0; i < 26; i++) h += `<circle cx="${x - 52 + rn(i) * 104}" cy="${gy + 8 + rn(i + 40) * 60}" r="${2 + rn(i + 9) * 2}" fill="#9ccbff" opacity="${(bs * .9).toFixed(2)}"/>`;
          h += '</g>';
          if (s.papier) { const pc = kv(s.papier, p); h += `<rect x="${x + 110}" y="150" width="30" height="80" rx="3" fill="${pc}" stroke="${O}" stroke-width="2.5"/>` + txt(x + 125, 248, 'Wassertest', 12); }
          break; }
        case 'brenner': { const c = kv(s.fcol, p), st = p >= s.stab;
          h += burner(x, 200, 0, 0) + halo(x, 160, 60, c, st ? .3 : 0);
          const f = 60 + Math.sin(p * 80) * 4; h += `<path d="M${x - 12} 200 Q${x - 16} ${200 - f * .5} ${x} ${200 - f} Q${x + 16} ${200 - f * .5} ${x + 12} 200 Z" fill="${c}" opacity=".85"/><path d="M${x - 5} 200 Q${x - 6} 186 ${x} 176 Q${x + 6} 186 ${x + 5} 200 Z" fill="#b8e3ff"/>`;
          if (st) h += `<line x1="${x + 150}" y1="80" x2="${x + 4}" y2="160" stroke="#8a99ad" stroke-width="6" stroke-linecap="round"/><circle cx="${x + 6}" cy="159" r="7" fill="#ffffff" stroke="${O}" stroke-width="2"/>`;
          break; }
        case 'erde': h += `<path d="M${x - 90} 296 V246 Q${x} 232 ${x + 90} 246 V296Z" fill="#7a5a3a" stroke="${O}" stroke-width="3"/>` + objSVG(s.obj, x, 262, p) + [0, 1, 2, 3].map(i => `<circle cx="${x - 60 + i * 40}" cy="${280 - (i % 2) * 10}" r="3" fill="#5a3f28"/>`).join(''); break;
      }
      if (s.tropf && p >= s.tropf[0] && p <= s.tropf[1]) { const q = (p - s.tropf[0]) / (s.tropf[1] - s.tropf[0]); h += `<rect x="${x + 14}" y="70" width="14" height="40" rx="4" fill="#fff" stroke="${O}" stroke-width="2.5"/><rect x="${x + 12}" y="62" width="18" height="12" rx="5" fill="#ff8a8a" stroke="${O}" stroke-width="2"/><path d="M${x + 21} ${116 + q * 60} q-5 8 0 11 q5 -3 0 -11z" fill="${s.tropf[2]}" stroke="${O}" stroke-width="1.5"/>`; }
      if (s.lab) h += txt(x, 316 - (s.v === 'rg' ? 0 : 0), s.lab, 13);
      return h;
    }
    // eigene Versuchsbilder
    const FX = {
      treppe(p) { let h = `<path d="M150 296 V250 H260 V214 H370 V178 H470 V296Z" fill="#c9d3dc" stroke="${O}" stroke-width="3"/>`; const out = [.62, .5, .38];
        [[205, 250], [315, 214], [420, 178]].forEach(([x, y], i) => { const f = p < out[i] ? 1 : Math.max(0, 1 - (p - out[i]) / .05); h += `<rect x="${x - 16}" y="${y - 14}" width="32" height="14" rx="3" fill="#dfe4ec" stroke="${O}" stroke-width="2.5"/><line x1="${x}" y1="${y - 14}" x2="${x}" y2="${y - 22}" stroke="${O}" stroke-width="2"/>` + halo(x, y - 34, 26, '#ffd98a', .25 * f) + flameP(x, y - 20, f * .7, '#ffae2a', p + i); });
        const tilt = p < .15 ? 0 : Math.min(1, (p - .15) / .1) * 70, gx = 520, gy = 90;
        h += `<g transform="rotate(${-tilt} ${gx} ${gy + 40})"><path d="M${gx - 30} ${gy} V${gy + 70} H${gx + 30} V${gy}" fill="rgba(255,255,255,.35)" stroke="${O}" stroke-width="3.5"/>` + (p < .75 ? `<rect x="${gx - 27}" y="${gy + 10}" width="54" height="58" fill="#e6ecf4" opacity=".7"/>` : '') + txt(gx, gy - 8, 'CO₂', 13) + '</g>';
        if (p > .22 && p < .8) for (let i = 0; i < 7; i++) { const q = (p * 3 + i / 7) % 1; h += `<circle cx="${470 - q * 280}" cy="${150 + q * 90 - Math.sin(q * 3) * 20}" r="${10 + i % 3 * 3}" fill="#cfd8e6" opacity="${(.5 * (1 - q)).toFixed(2)}"/>`; }
        return h; },
      ei(p) { const k = clamp((p - .2) / .6, 0, 1); return `<ellipse cx="300" cy="250" rx="70" ry="46" fill="#ffffff" stroke="${O}" stroke-width="3"/><ellipse cx="300" cy="244" rx="34" ry="22" fill="#ffc83a" stroke="${O}" stroke-width="2"/><path d="M262 246 Q258 214 286 210" stroke="${mix('#d9dde6', '#2d2d33', k)}" stroke-width="16" stroke-linecap="round" fill="none"/><path d="M286 210 L430 110" stroke="#d9dde6" stroke-width="10" stroke-linecap="round"/><path d="M286 210 L430 110" stroke="${O}" stroke-width="1.5" opacity=".3"/><rect x="200" y="294" width="200" height="4" fill="${O}" opacity=".2"/>`; },
      mine(p) { const on = p > .3, g = on ? Math.min(1, (p - .3) / .15) : 0;
        return `<rect x="70" y="220" width="110" height="60" rx="8" fill="#2d6cdf" stroke="${O}" stroke-width="3.5"/>` + txt(125, 256, '4,5 V', 15, '#fff') + `<rect x="250" y="236" width="140" height="10" rx="4" fill="#3a3f4a" stroke="${O}" stroke-width="2"/>` + txt(320, 270, 'Bleistiftmine', 13) +
          `<rect x="236" y="228" width="20" height="26" rx="4" fill="#d9362b" stroke="${O}" stroke-width="2"/><rect x="384" y="228" width="20" height="26" rx="4" fill="#111" stroke="${O}" stroke-width="2"/><path d="M180 240 H236 M404 240 H470 V96 H360 M180 260 H200 V96 H${on ? 300 : 296}" fill="none" stroke="${O}" stroke-width="3"/>` +
          `<circle cx="300" cy="96" r="5" fill="${O}"/><line x1="300" y1="96" x2="${on ? 350 : 340}" y2="${on ? 96 : 70}" stroke="${O}" stroke-width="4"/>` + halo(390, 96, 40 + g * 30, '#ffd23f', g * .5) + `<circle cx="390" cy="96" r="24" fill="${g ? mix('#f4f7fb', '#fff1a0', g) : '#f4f7fb'}" stroke="${O}" stroke-width="3"/>`; },
      ballons(p) { const q = clamp((p - .2) / .7, 0, 1);
        const b = (x, y, c, t) => `<path d="M${x} ${y + 40} C ${x + 6} ${y + 80}, ${x - 6} ${y + 110}, ${x} ${y + 140}" stroke="${O}" stroke-width="2" fill="none"/><ellipse cx="${x}" cy="${y}" rx="34" ry="42" fill="${c}" stroke="${O}" stroke-width="3"/><path d="M${x - 6} ${y + 40} h12 l-6 8z" fill="${c}" stroke="${O}" stroke-width="2"/>` + txt(x, y + 6, t, 14);
        return b(240, 150 - q * 110, '#ffd23f', 'He') + b(400, 150 + q * 70, '#7ab8ff', 'Luft'); },
      muenze(p) { return `<rect x="200" y="262" width="240" height="14" rx="3" fill="#d7dde6" stroke="${O}" stroke-width="2.5"/><rect x="214" y="252" width="212" height="10" fill="#cfe8ff" stroke="${O}" stroke-width="2"/><ellipse cx="320" cy="246" rx="40" ry="9" fill="#c8743c" stroke="${O}" stroke-width="2.5"/>` +
        txt(240, 296, 'Alufolie', 12) + txt(320, 230, 'Kupfermünze', 12) + (p > .35 ? `<path d="M206 268 H150 V130 H262 M352 244 H490 V130 H378" fill="none" stroke="${O}" stroke-width="3"/>` : '') + `<rect x="262" y="104" width="116" height="52" rx="8" fill="#ffd23f" stroke="${O}" stroke-width="3"/><rect x="274" y="114" width="92" height="30" rx="4" fill="#123"/><text x="320" y="136" text-anchor="middle" font-size="18" fill="#7dffb0" font-family="ui-monospace,Menlo,monospace">${(p > .55 ? .5 : p > .35 ? (p - .35) / .2 * .5 : 0).toFixed(2).replace('.', ',')} V</text>`; },
      pfeffer(p) { const q = clamp((p - .3) / .2, 0, 1); let h = `<ellipse cx="320" cy="250" rx="170" ry="34" fill="#cfe8ff" stroke="${O}" stroke-width="3.5"/><path d="M150 250 Q150 292 320 292 Q490 292 490 250" fill="#bfe0ff" stroke="${O}" stroke-width="3.5"/>`;
        for (let i = 0; i < 70; i++) { const a = rn(i) * 6.283, r0 = Math.sqrt(rn(i + 70)) * .85, r = r0 + (0.95 - r0) * q; h += `<circle cx="${(320 + Math.cos(a) * r * 160).toFixed(1)}" cy="${(250 + Math.sin(a) * r * 30).toFixed(1)}" r="2.2" fill="#3a3330"/>`; }
        if (p > .22 && p < .34) { const d = (p - .22) / .12; h += `<path d="M320 ${130 + d * 110} q-5 8 0 11 q5 -3 0 -11z" fill="#9be37a" stroke="${O}" stroke-width="1.5"/>`; }
        if (p > .3) h += `<ellipse cx="320" cy="250" rx="${20 + q * 120}" ry="${4 + q * 22}" fill="none" stroke="#9be37a" stroke-width="2" opacity="${(1 - q).toFixed(2)}"/>`;
        return h; },
      ameisen(p) { const k = clamp((p - .35) / .35, 0, 1); let h = `<path d="M180 296 Q320 120 460 296Z" fill="#8a5a2a" stroke="${O}" stroke-width="3"/>`;
        for (let i = 0; i < 12; i++) { const a = p * 3 + i, x = 220 + rn(i) * 200, y = 290 - rn(i + 9) * 90 * Math.sin((x - 180) / 280 * Math.PI); h += `<g transform="translate(${(x + Math.sin(a * 6) * 6).toFixed(1)} ${y.toFixed(1)})"><circle r="3" fill="#1d1a18"/><circle cx="5" r="2.4" fill="#1d1a18"/><circle cx="-5" r="3.4" fill="#1d1a18"/></g>`; }
        h += `<line x1="470" y1="60" x2="340" y2="150" stroke="#8a99ad" stroke-width="6" stroke-linecap="round"/><rect x="300" y="146" width="50" height="22" rx="3" fill="${mix('#f5e04a', '#ff4a3a', k)}" stroke="${O}" stroke-width="2.5"/>`;
        if (p > .25 && p < .7) for (let i = 0; i < 6; i++) { const q = (p * 4 + i / 6) % 1; h += `<circle cx="${300 + rn(i) * 50}" cy="${250 - q * 90}" r="2" fill="#ffffff" opacity="${(1 - q).toFixed(2)}"/>`; }
        return h; },
      thermo(p) { const T = kfLerp(AP[11][0].sc.meter.kf, p), lv = (T + 10) / 50; let h = `<rect x="306" y="70" width="28" height="200" rx="14" fill="#fff" stroke="${O}" stroke-width="3"/><circle cx="320" cy="270" r="22" fill="#ff5a5a" stroke="${O}" stroke-width="3"/><rect x="314" y="${270 - lv * 190}" width="12" height="${lv * 190}" fill="#ff5a5a"/>`;
        for (let i = 0; i < 8; i++) h += `<path d="M334 ${90 + i * 22} h8" stroke="${O}" stroke-width="2"/>`;
        const wet = p > .2 ? Math.max(0, 1 - (p - .3) / .6) : 0; h += `<path d="M294 230 Q320 214 346 230 V280 Q320 296 294 280Z" fill="${mix('#ffffff', '#cfe8ff', wet)}" stroke="${O}" stroke-width="2.5" opacity=".95"/>`;
        if (p > .2 && p < .4) h += `<rect x="380" y="${120 + (p - .2) * 100}" width="40" height="60" rx="8" fill="#e6f3ff" stroke="${O}" stroke-width="2.5"/>` + txt(400, 150 + (p - .2) * 100, '70 %', 11);
        if (wet > 0) h += puffs(p, 320, 214, 4, '#e6f3ff', 18); return h; },
      destille(p) { const on = p > .02, d = p > .55 ? Math.min(1, (p - .55) / .4) : 0; let h = `<rect x="110" y="250" width="120" height="44" rx="14" fill="#6b7a8f" stroke="${O}" stroke-width="3"/>` + halo(170, 250, 50, '#ff6a3d', on ? .25 : 0);
        h += `<circle cx="170" cy="210" r="52" fill="#8a1f3a" stroke="${O}" stroke-width="3.5"/><rect x="160" y="110" width="20" height="56" fill="rgba(255,255,255,.4)" stroke="${O}" stroke-width="3"/>`;
        if (p > .4) h += bubbles(p, 135, 205, 180, 250, 6);
        h += `<path d="M180 124 L420 196" stroke="${O}" stroke-width="18" stroke-linecap="round"/><path d="M180 124 L420 196" stroke="#cfe8ff" stroke-width="12" stroke-linecap="round"/><path d="M240 130 L410 182" stroke="#7ab8ff" stroke-width="30" stroke-linecap="round" opacity=".55"/>` + txt(300, 126, 'Kühler', 13);
        h += `<rect x="404" y="210" width="46" height="84" rx="6" fill="rgba(255,255,255,.35)" stroke="${O}" stroke-width="3"/><rect x="407" y="${290 - d * 50}" width="40" height="${d * 50}" fill="#f4f7fb"/>`;
        if (p > .6) { const q = (p * 8) % 1; h += `<path d="M426 ${204 + q * 40} q-4 7 0 10 q4 -3 0 -10z" fill="#e6f3ff" stroke="${O}" stroke-width="1.5"/>`; }
        h += `<rect x="166" y="50" width="8" height="70" rx="4" fill="#fff" stroke="${O}" stroke-width="2"/>`; return h; },
      sumpf(p) { let h = `<rect x="120" y="230" width="400" height="66" fill="#4a3a2a" stroke="${O}" stroke-width="3"/><rect x="120" y="200" width="400" height="34" fill="#7a9ab0" opacity=".6"/>`;
        const g = clamp((p - .2) / .4, 0, 1); h += `<path d="M280 210 L300 120 H340 L360 210" fill="rgba(255,255,255,.3)" stroke="${O}" stroke-width="3.5"/><rect x="306" y="70" width="28" height="52" fill="rgba(255,255,255,.4)" stroke="${O}" stroke-width="3"/><rect x="308" y="${120 - g * 46}" width="24" height="${g * 46}" fill="#eef4fb"/>`;
        if (p > .15 && p < .62) h += bubbles(p, 296, 344, 130, 228, 7);
        if (p > .62) { h += `<rect x="310" y="60" width="20" height="12" fill="#8a99ad"/>` + halo(320, 30, 30, '#6a8cff', .3) + flameP(320, 62, .8, '#6a8cff', p); h += `<line x1="420" y1="20" x2="340" y2="56" stroke="#c89456" stroke-width="6" stroke-linecap="round"/>`; }
        return h; }
    };
    function apScene(d, p) {
      const sc = d.sc; let h = BG;
      if (sc.abzug) h += `<rect x="90" y="20" width="460" height="16" rx="4" fill="#c9d3dc" stroke="${O}" stroke-width="2.5"/><path d="M110 36 V120 M530 36 V120" stroke="#c9d3dc" stroke-width="6"/>` + txt(320, 54, 'Abzug', 12, '#6b7a8f');
      if (sc.fx) h += FX[sc.fx](p);
      if (sc.st) { const n = sc.st.length, xs = n === 1 ? [320] : n === 2 ? [220, 420] : [160, 320, 480]; sc.st.forEach((s, i) => { h += station(s, xs[i], p); }); }
      if (sc.meter) { const m = sc.meter, v = kfLerp(m.kf, p), t = (m.d ? v.toFixed(m.d).replace('.', ',') : String(Math.round(v))) + (m.u ? ' ' + m.u : '');
        h += `<rect x="18" y="16" width="176" height="62" rx="10" fill="${O}"/><text x="106" y="34" text-anchor="middle" font-size="11" fill="#9fb3d6" ${F}>${esc(m.n)}</text><rect x="26" y="40" width="160" height="32" rx="6" fill="#123"/><text x="106" y="64" text-anchor="middle" font-size="21" fill="#7dffb0" font-family="ui-monospace,Menlo,monospace">${esc(t)}</text>`; }
      const cap = sc.cap ? kfStep(sc.cap, p) : '';
      if (cap) h += `<rect x="60" y="322" width="520" height="30" rx="10" fill="rgba(29,35,64,.82)"/><text x="320" y="343" text-anchor="middle" font-size="15" fill="#fff" ${F}>${esc(cap)}</text>`;
      return h;
    }

    /* ---------- Alltagsproben: Ablauf ---------- */
    const apList = () => AP[WORLD] || [];
    const apBy = id => apList().find(d => d.id === id);
    const apDone = () => { const h = heft(); return apList().filter(d => h['a:' + d.id]); };
    function apStart(id) {
      const d = apBy(id); if (!d) return;
      UI.ap = { id, ph: 'pred', pO: shuffle([0, 1, 2]), pred: null, dO: d.deut.map(q => shuffle([0, 1, 2])), ans: d.deut.map(() => null), msgs: [], p: 0, tries: 0 };
      openScreen('aprobe3d');
    }
    SCREENS.aprobe3d = () => {
      const A = UI.ap, d = A && apBy(A.id); if (!d) return winHTML('Alltagsprobe', '<p class="lead">Keine Probe gewählt.</p>');
      const title = 'Alltagsprobe: ' + esc(d.n);
      let h = `<div class="row"><p class="note" style="flex:1;margin:0">⚠ ${esc(d.safe)}</p><button type="button" class="gbtn white sm" data-act="apBack">Zurück zum Labor</button></div>`;
      const stage = `<div class="stage"><svg id="ap-svg" viewBox="0 0 640 360" role="img" aria-label="Versuch ${esc(d.n)}"></svg></div>`;
      if (A.ph === 'pred') return winHTML(title, h + stage + `<div class="ask"><p class="lead"><b>Vermutung:</b> Was wird passieren?</p><div class="opts">${A.pO.map(i => pick3('apd-' + i, esc(d.pred[i]), 'apPred', String(i), false)).join('')}</div></div>`);
      if (A.ph === 'ready') return winHTML(title, h + stage + `<div class="ask"><p class="lead">Deine Vermutung: <i>${esc(d.pred[A.pred])}</i></p><div class="row"><button type="button" class="gbtn big blue" id="ap-run" data-act="apRun">Versuch starten</button></div></div>`);
      if (A.ph === 'run') return winHTML(title, h + stage + `<div class="ask"><p class="lead">Der Versuch läuft … beobachte genau!</p></div>`);
      if (A.ph === 'obs') return winHTML(title, h + stage + `<div class="ask"><p class="lead"><b>Beobachtung.</b> Deine Vermutung war: <i>${esc(d.pred[A.pred])}</i> – ${A.pred === 0 ? 'das stimmte.' : 'das stimmte nicht ganz. Genau dafür experimentiert man.'}</p>
        <div class="tbl-wrap"><table class="dex wrap" style="min-width:0"><thead><tr><th>Beobachtung</th><th>vorher</th><th>nachher</th></tr></thead><tbody>${d.eig.map(x => `<tr><td class="nm">${esc(x[0])}</td><td>${esc(x[1])}</td><td>${esc(x[2])}</td></tr>`).join('')}</tbody></table></div>
        <div class="row"><button type="button" class="gbtn white sm" data-act="apRun">Nochmal ansehen</button><button type="button" class="gbtn blue" id="ap-deut" data-act="apDeut">Weiter zur Deutung</button></div></div>`);
      if (A.ph === 'deut') return winHTML(title, h + stage + `<div class="ask"><h3>Deutung</h3>${d.deut.map((q, k) => `<p class="qq">${k + 1}. ${esc(q[0])}</p><div class="opts">${A.dO[k].map(i => pick3('apq-' + k + '-' + i, esc(q[1][i]), 'apSet', k + '|' + i, A.ans[k] === i)).join('')}</div>`).join('')}
        ${msgsHTML(A.msgs)}<div class="row"><button type="button" class="gbtn white sm" data-act="apRun">Nochmal ansehen</button><button type="button" class="gbtn blue" id="ap-check" data-act="apCheck">Deutung prüfen</button></div></div>`);
      return winHTML(title, h + stage + `<div class="ask">${msgsHTML(A.msgs)}<div class="row"><button type="button" class="gbtn white sm" data-act="heftOpen">Im Laborheft ansehen</button><button type="button" class="gbtn blue" id="ap-more" data-act="apBack">Zurück zum Labor</button></div></div>`);
    };
    function apDraw() { const A = UI.ap, svg = $('#ap-svg'); if (!svg || !A) return; const d = apBy(A.id); if (!d) return; svg.innerHTML = apScene(d, A.ph === 'pred' || A.ph === 'ready' ? 0 : A.ph === 'run' ? A.p : 1); }
    AFTER3.aprobe3d = () => apDraw();
    Object.assign(ACT, {
      apStart(id) { apStart(id); return 'keep'; },
      apBack() { cancelAnim(); UI.screen = 'lab' + WORLD; },
      apPred(i) { UI.ap.pred = +i; UI.ap.ph = 'ready'; },
      apRun() {
        const A = UI.ap, d = apBy(A.id), back = A.ph;
        A.ph = 'run'; A.p = 0; renderScreen();
        runAnim(d.sc.dur || 5000, q => { A.p = q; apDraw(); }, () => { A.p = 1; A.ph = (back === 'deut' || back === 'done') ? back : 'obs'; sfx('spark'); renderScreen(); });
        return 'keep';
      },
      apDeut() { UI.ap.ph = 'deut'; UI.ap.msgs = []; },
      apSet(a) { const [k, i] = a.split('|').map(Number); UI.ap.ans[k] = i; },
      apCheck() {
        const A = UI.ap, d = apBy(A.id);
        if (A.ans.some(a => a === null)) { A.msgs = [['info', 'Beantworte erst alle Fragen.']]; return; }
        const ok = A.ans.map(a => a === 0);
        if (!ok.every(Boolean)) { A.tries++; sfx('bad'); A.msgs = ok.map((o, k) => o ? null : ['bad', 'Frage ' + (k + 1) + ': Schau dir die Tabelle und das Bild noch einmal genau an.']).filter(Boolean); return; }
        const first = !heft()['a:' + d.id];
        heftPut('a:' + d.id, { art: 'Alltagsprobe', n: d.n, verm: d.pred[A.pred], vok: A.pred === 0, beob: d.eig, deut: d.deut.map(q => [q[0], q[1][0]]), erg: d.why });
        sfx('ok'); const m = [['ok', '<b>Deutung stimmt!</b> ' + esc(d.why)], ['info', 'Die Seite steht jetzt in deinem Laborheft.']];
        if (first && apDone().length === apList().length) { const b = window.B3D.gift(1); m.push(['info', '<b>Bonus: 1 Futterbeutel!</b> Du hast alle Alltagsproben dieser Welt untersucht. Du hast jetzt ' + b + '.']); }
        A.msgs = m; A.ph = 'done';
      }
    });

    /* ---------- Laborheft ansehen und drucken ---------- */
    const pageHTML = (pg, open) => `<details class="heft"${open ? ' open' : ''}><summary><b>${esc(pg.n)}</b> <small>${pg.art === 'Alltagsprobe' ? '· Alltagsprobe' : '· Laborversuch'}</small></summary>
      <p><b>Vermutung:</b> ${esc(pg.verm || '–')} <i>(${pg.vok ? 'stimmte' : 'stimmte nicht ganz'})</i></p>
      ${pg.beob && pg.beob.length ? `<div class="tbl-wrap"><table class="dex wrap" style="min-width:0"><thead><tr><th>Beobachtung</th><th>vorher</th><th>nachher</th></tr></thead><tbody>${pg.beob.map(x => `<tr><td class="nm">${esc(x[0])}</td><td>${esc(x[1])}</td><td>${esc(x[2])}</td></tr>`).join('')}</tbody></table></div>` : ''}
      <p><b>Deutung:</b></p><ul>${pg.deut.map(q => `<li>${esc(q[0])} – <b>${esc(q[1])}</b></li>`).join('')}</ul>
      <p><b>Ergebnis:</b> ${esc(pg.erg)}</p></details>`;
    const pagesSorted = () => { const h = heft(); return Object.keys(h).map(k => h[k]).sort((a, b) => a.t - b.t); };
    SCREENS.heft3d = () => {
      const ps = pagesSorted();
      const body = `<div class="row"><p class="lead" style="flex:1;margin:0">Hier stehen alle Versuche, die du in ${esc(WN[WORLD])} richtig ausgewertet hast: <b>${ps.length} ${ps.length === 1 ? 'Seite' : 'Seiten'}</b>.</p>
        <button type="button" class="gbtn white sm" data-act="heftPrint"${ps.length ? '' : ' disabled'}>Drucken / als PDF</button><button type="button" class="gbtn white sm" data-act="apBack">Zurück zum Labor</button></div>
        ${ps.length ? ps.map((pg, i) => pageHTML(pg, i === ps.length - 1)).join('') : '<p class="note">Noch leer. Sobald du einen Versuch oder eine Alltagsprobe richtig auswertest, entsteht hier eine Protokollseite.</p>'}`;
      return winHTML('Laborheft', body);
    };
    Object.assign(ACT, {
      heftOpen() { cancelAnim(); openScreen('heft3d'); return 'keep'; },
      heftPrint() {
        const ps = pagesSorted(), w = window.open('', '_blank'); if (!w) { toast('Bitte Pop-ups erlauben, um das Laborheft zu drucken.'); return 'keep'; }
        w.document.write(`<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Laborheft ${esc(WN[WORLD])}</title><style>body{font-family:system-ui,sans-serif;max-width:760px;margin:24px auto;color:#1d2340;line-height:1.45}h1{font-size:22px}section{border:2px solid #1d2340;border-radius:12px;padding:10px 16px;margin:14px 0;page-break-inside:avoid}h2{font-size:17px;margin:4px 0}table{border-collapse:collapse;width:100%}td,th{border:1px solid #9aa6b6;padding:4px 8px;text-align:left;font-size:14px}small{color:#6b7a8f}</style></head><body>
          <h1>Laborheft · ${esc(WN[WORLD])}</h1><p>${esc(S.name || '')} · ${new Date().toLocaleDateString('de-DE')} · ${ps.length} Seiten</p>
          ${ps.map(pg => `<section><h2>${esc(pg.n)} <small>${pg.art === 'Alltagsprobe' ? 'Alltagsprobe' : 'Laborversuch'}</small></h2><p><b>Vermutung:</b> ${esc(pg.verm || '–')} (${pg.vok ? 'stimmte' : 'stimmte nicht ganz'})</p>${pg.beob && pg.beob.length ? `<table><tr><th>Beobachtung</th><th>vorher</th><th>nachher</th></tr>${pg.beob.map(x => `<tr><td>${esc(x[0])}</td><td>${esc(x[1])}</td><td>${esc(x[2])}</td></tr>`).join('')}</table>` : ''}<p><b>Deutung:</b></p><ul>${pg.deut.map(q => `<li>${esc(q[0])} – <b>${esc(q[1])}</b></li>`).join('')}</ul><p><b>Ergebnis:</b> ${esc(pg.erg)}</p></section>`).join('')}
          <script>setTimeout(function(){window.print()},300)<\/script></body></html>`);
        w.document.close(); return 'keep';
      }
    });

    /* ---------- Ins Labor einbauen: Laborheft-Knopf und Alltagsproben ---------- */
    for (let n = 3; n <= 11; n++) {
      const orig = SCREENS['lab' + n]; if (!orig) continue;
      SCREENS['lab' + n] = () => {
        let h = orig(); const L = UI['l' + n];
        if (WORLD !== n || !L || L.phase !== 'list') return h;
        const i = h.indexOf('<div class="stoffs">'); if (i < 0) return h;
        const j = h.indexOf('</div>', i) + 6, hn = Object.keys(heft()).length, f = found(), ds = apList();
        const top = `<div class="row" style="margin:4px 0 10px"><button type="button" class="gbtn blue" id="heft-open" data-act="heftOpen">📓 Laborheft · ${hn} ${hn === 1 ? 'Seite' : 'Seiten'}</button></div>`;
        const ap = ds.length ? `<h3 style="margin:16px 0 4px">Alltagsproben <small>(${apDone().length}/${ds.length})</small></h3><p class="note" style="margin-top:0">Was du draußen findest, untersuchst du hier. Erst den Alltagsgegenstand in der Welt finden, dann ist die Probe frei.</p>
          <div class="stoffs">${ds.map(d => { const ok = !!f[d.item], done = !!heft()['a:' + d.id];
            return `<button type="button" class="sbtn" id="ap-${d.id}" data-act="apStart" data-arg="${d.id}"${ok ? '' : ' disabled'}>${flask(done ? '#9be3b0' : '#ffd23f')}<span>${esc(d.n)}<small>${!ok ? 'erst draußen finden' : done ? '✓ im Laborheft' : 'neu'}</small></span></button>`; }).join('')}</div>` : '';
        return h.slice(0, i) + top + h.slice(i, j) + ap + h.slice(j);
      };
    }
    /* ---------- Laborfenster-Design (vom Nutzer gewählt: A, B, D) ----------
       A: Kopfzeile in der Weltfarbe, Fliesenwand und Holzbank statt Rasterpapier
       B: Schritt-Leiste Sicherheit › Vermutung › Versuch › Beobachtung › Deutung
       D: Vorschaubild des Versuchsaufbaus statt immer desselben Kolbens */
    const WCOL = { 3: '#c2410c', 4: '#b91c1c', 5: '#8a5a2b', 6: '#7e22ce', 7: '#0e7490', 8: '#a16207', 9: '#0369a1', 10: '#15803d', 11: '#475569' };
    const wcol = () => WCOL[WORLD] || '#1d4ed8';
    const WALL = () => `<defs><pattern id="lw-t" width="40" height="40" patternUnits="userSpaceOnUse"><rect width="40" height="40" fill="#f6efe4"/><path d="M0 0H40V40" fill="none" stroke="#e2d6c4" stroke-width="2"/></pattern><linearGradient id="lw-h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c48a52"/><stop offset="1" stop-color="#8f5a30"/></linearGradient></defs>`
      + `<rect width="640" height="300" fill="url(#lw-t)"/><rect y="300" width="640" height="60" fill="url(#lw-h)"/><rect y="300" width="640" height="7" fill="${wcol()}"/>`;
    // Rasterpapier (BG: Rechteck, Linien, Tisch, Tischkante) gegen die Laborwand tauschen
    function deco(svg) {
      const c = svg && svg.firstElementChild; if (!c || c.getAttribute('fill') !== '#eef4fb') return;
      for (let i = 0; i < 4; i++) svg.firstElementChild.remove();
      svg.insertAdjacentHTML('afterbegin', WALL());
    }
    /* ---------- Sicherheit zuerst: nur einmal je Welt (Wunsch des Nutzers) ----------
       Wer die Sicherheitsfragen in dieser Welt schon bestanden hat (oder schon einen Versuch geschafft hat),
       beginnt jeden weiteren Versuch direkt mit der Vermutung. Speicher: „stoffmon3d-sicherheit“. */
    const SK = 'stoffmon3d-sicherheit';
    const safeDone = n => !!load(SK)['w' + n] || Object.keys((S['c' + n] && S['c' + n].ex) || {}).length > 0;
    const skipSafe = n => { const L = UI['l' + n]; if (L && L.phase === 'safety' && safeDone(n)) { L.phase = 'pred'; L.msgs = []; } };
    l3Start = (f => function () { const r = f.apply(this, arguments); skipSafe(3); return r; })(l3Start);
    l4Start = (f => function () { const r = f.apply(this, arguments); skipSafe(4); return r; })(l4Start);
    l5Start = (f => function () { const r = f.apply(this, arguments); skipSafe(5); return r; })(l5Start);
    l6Start = (f => function () { const r = f.apply(this, arguments); skipSafe(6); return r; })(l6Start);
    l7Start = (f => function () { const r = f.apply(this, arguments); skipSafe(7); return r; })(l7Start);
    l8Start = (f => function () { const r = f.apply(this, arguments); skipSafe(8); return r; })(l8Start);
    l9Start = (f => function () { const r = f.apply(this, arguments); skipSafe(9); return r; })(l9Start);
    l10Start = (f => function () { const r = f.apply(this, arguments); skipSafe(10); return r; })(l10Start);
    l11Start = (f => function () { const r = f.apply(this, arguments); skipSafe(11); return r; })(l11Start);
    for (let n = 3; n <= 11; n++) {
      const k = 'l' + n + 'SafeOk', orig = ACT[k]; if (!orig) continue;
      ACT[k] = function () { const r = orig.apply(this, arguments); const L = UI['l' + n];
        if (L && L.phase === 'pred') { try { const o = load(SK); o['w' + n] = 1; localStorage.setItem(SK, JSON.stringify(o)); } catch (e) { /* ohne Speicher: Fragen kommen wieder */ } }
        return r; };
    }

    const wrapDraw = (f, n) => function () { const r = f.apply(this, arguments); deco($('#' + (n === 'ap' ? 'ap' : 'l' + n) + '-svg')); return r; };
    l3Draw = wrapDraw(l3Draw, 3); l4Draw = wrapDraw(l4Draw, 4); l5Draw = wrapDraw(l5Draw, 5); l6Draw = wrapDraw(l6Draw, 6); l7Draw = wrapDraw(l7Draw, 7);
    l8Draw = wrapDraw(l8Draw, 8); l9Draw = wrapDraw(l9Draw, 9); l10Draw = wrapDraw(l10Draw, 10); l11Draw = wrapDraw(l11Draw, 11);
    apDraw = wrapDraw(apDraw, 'ap');
    // A: Kopfzeile färben und Weltname dazuschreiben
    const head = h => h.replace('<div class="win-head"><h2>', `<div class="win-head" style="background:${wcol()}"><h2>`).replace('</h2>', WN[WORLD] ? ` <small class="wname">${esc(WN[WORLD])}</small></h2>` : '</h2>');
    // B: Schritt-Leiste vor Bühne bzw. Fragen
    function steps(h, names, cur) {
      const bar = `<ol class="stp" aria-label="Schritte des Versuchs">${names.map((t, i) => `<li class="${i < cur ? 'ok' : i === cur ? 'cur' : ''}"${i === cur ? ' aria-current="step"' : ''}>${i < cur ? '✓' : i + 1 + '.'} ${t}</li>`).join('')}</ol>`;
      const a = h.indexOf('<div class="stage">'), b = h.indexOf('<div class="ask">');
      const k = a < 0 ? b : b < 0 ? a : Math.min(a, b);
      return k < 0 ? h : h.slice(0, k) + bar + h.slice(k);
    }
    const PH = { safety: 0, pred: 1, ready: 2, run: 2, obs: 3, proto: 4, deut: 4, done: 5 };
    // D: kleines Vorschaubild; ids je Bild eindeutig machen, Bildunterschrift weglassen
    let thN = 0;
    function thumb(scene) {
      const k = 't' + (++thN);
      const s = scene.replace(/<rect[^>]*fill="rgba\(29,35,64,\.82\)"[^>]*\/>\s*<text[^>]*>[^<]*<\/text>/g, '')
        .replace(/id="([^"]+)"/g, `id="$1-${k}"`).replace(/url\(#([^)]+)\)/g, `url(#$1-${k})`).replace(/href="#([^"]+)"/g, `href="#$1-${k}"`);
      return `<svg class="thumb" viewBox="0 0 640 315" width="72" height="36" aria-hidden="true">${s}</svg>`;
    }
    const EXPS = { 3: EXPS3, 4: EXPS4, 5: EXPS5, 6: EXPS6, 7: EXPS7, 8: EXPS8, 9: EXPS9, 10: EXPS10, 11: EXPS11 };
    const SCN = { 3: (e, p) => rxScene(e, p, { noCap: true }), 4: burnScene, 5: metScene, 6: elScene, 7: saltScene, 8: voltScene, 9: wolkeScene, 10: sauerScene, 11: ketteScene };
    const btnThumb = (h, id, svg) => {
      const i = h.indexOf(`id="${id}"`); if (i < 0) return h;
      const a = h.indexOf('<svg', i), b = h.indexOf('</svg>', a); if (a < 0 || b < 0 || a > h.indexOf('</button>', i)) return h;
      return h.slice(0, a) + svg + h.slice(b + 6);
    };
    for (let n = 3; n <= 11; n++) {
      const orig = SCREENS['lab' + n]; if (!orig) continue;
      SCREENS['lab' + n] = () => {
        let h = orig(); const L = UI['l' + n];
        if (!L || L.phase === 'list') {
          for (const e of EXPS[n]) { try { h = btnThumb(h, (n === 3 ? 'x-' : 'x' + n + '-') + e.id, thumb(WALL() + SCN[n](e, 1))); } catch (er) { /* Bild fehlt: Kolben bleibt */ } }
          if (WORLD === n) { const f = found(); for (const d of apList()) if (f[d.item]) { try { h = btnThumb(h, 'ap-' + d.id, thumb(apScene(d, 1).replace(BG, WALL()))); } catch (er) { /* Kolben bleibt */ } } }
        } else h = steps(h, ['Sicherheit', 'Vermutung', 'Versuch', 'Beobachtung', n === 3 ? 'Protokoll' : 'Deutung'], PH[L.phase] == null ? -1 : PH[L.phase]);
        return head(h);
      };
    }
    { const o = SCREENS.aprobe3d; SCREENS.aprobe3d = () => { const A = UI.ap; let h = o(); if (A) h = steps(h, ['Vermutung', 'Versuch', 'Beobachtung', 'Deutung'], { pred: 0, ready: 1, run: 1, obs: 2, deut: 3, done: 4 }[A.ph]); return head(h); }; }
    { const o = SCREENS.heft3d; SCREENS.heft3d = () => head(o()); }

    const css = document.createElement('style');
    css.textContent = '#screen:has(.wname){background:rgba(14,19,40,.18)}.win-head .wname{font-size:14px;font-weight:800;opacity:.9;margin-left:6px;font-family:var(--f-body,inherit)}'
      + 'ol.stp{display:flex;flex-wrap:wrap;gap:6px;list-style:none;margin:4px 0 10px;padding:0}ol.stp li{padding:4px 11px;border-radius:999px;border:2.5px solid var(--ink,#1d2340);font-weight:900;font-size:14px;background:#fff;opacity:.6}ol.stp li.ok{background:#9be3b0;opacity:1}ol.stp li.cur{background:#ffd23f;opacity:1}'
      + '.sbtn svg.thumb{flex:none;border-radius:7px;border:2px solid var(--ink,#1d2340);background:#f6efe4}.sbtn:disabled svg.thumb{opacity:.5}'
      + 'details.heft{border:3px solid var(--ink,#1d2340);border-radius:14px;padding:8px 14px;margin:10px 0;background:#fff}details.heft summary{cursor:pointer;font-size:17px}details.heft summary small{color:#6b7a8f}details.heft ul{margin:4px 0 8px 18px;padding:0}';
    document.head.append(css);
    window.B3D.labX = { AP, apScene, heft: () => load(HK) };   // für Tests
  } catch (e) { console.warn('Laborheft/Alltagsproben nicht geladen', e); }
})();
