#!/usr/bin/env python3
"""Erzeugt 3d/welt.html: eine allgemeine 3D-Welt für die Welten 3 bis 11.

Die 3D-Technik (Gelände, Licht, Forscher, Kamera) stammt aus der ersten,
nur begehbaren Fassung von Salzhafen (Git-Stand 74591c3). Alles Inhaltliche
(Karte, Leute, Gespräche, Labore, Aufgaben, Team, Speichern) kommt zur
Laufzeit aus dem unveränderten 2D-Spiel (../index.html), das unsichtbar in
einem Rahmen mitläuft. Aufruf:  python3 3d/build_welt.py
"""
import subprocess, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UMG = open(os.path.join(R, '3d', 'umgebung.js'), encoding='utf8').read().split('//---TEIL 2---\n')
LEB = open(os.path.join(R, '3d', 'leben.js'), encoding='utf8').read().split('//---TEIL 2---\n')  # Wahrzeichen, Tiere, Effekte
WIND = open(os.path.join(R, '3d', 'wind.js'), encoding='utf8').read()  # Bäume wiegen sich im Wind
GFX = open(os.path.join(R, '3d', 'grafik.js'), encoding='utf8').read()  # Grafik-Stufen, Leuchten, Farbstimmung, Gras
h = subprocess.check_output(['git', 'show', '74591c3:3d/salzhafen.html'], cwd=R).decode()

def rep(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:90])
    h = h.replace(a, b)
def cut(a, b, new, keep_b=True):
    """Ersetzt alles von a (einschließlich) bis b (ausschließlich) durch new."""
    global h
    assert h.count(a) == 1, (h.count(a), a[:90])
    i = h.index(a); j = h.index(b, i)
    h = h[:i] + new + h[j:]

# ---------- Brücke: wird in das 2D-Spiel eingesetzt (läuft in dessen Namensraum) ----------
BRIDGE = r"""
/* ===== Brücke zur 3D-Welt (wird von 3d/welt.html eingesetzt) ===== */
(function () {
  const ARR = { 2: c2Arrive, 3: c3Arrive, 4: c4Arrive, 5: c5Arrive, 6: c6Arrive, 7: c7Arrive, 8: c8Arrive, 9: c9Arrive, 10: c10Arrive, 11: c11Arrive };
  const STARTER = { 3: 'funki', 4: 'glimmi', 5: 'kupfi', 6: 'natri', 7: 'wuerfli', 8: 'donati', 9: 'lewi', 10: 'protoni', 11: 'methani' };
  window.B3D = {
    S: () => S, busy, world: () => WORLD, save,
    screen: () => UI.screen,
    map: () => ({ M, MW, MH, B: BUILDINGS, N: NPCS, SG: SIGNS, walk: Array.from(WALK), enc: Object.keys(ENC), hots: WORLD === 3 ? HOTSP : [],
      chests: CHESTS.map((c, i) => ({ x: c.x, y: c.y, w: c.w, i })).filter(c => c.w === WORLD) }),
    chestOpen: i => hasBit(S.chest, i),
    // Stoffmon dieser Welt (für die 3D-Figuren): wilde stehen im hohen Gras ihrer Tabelle, seltene beim Labor
    mons: () => Object.keys(SPECIES).filter(sp => SPECIES[sp]['c' + WORLD]).map(sp => ({ sp, n: SPECIES[sp].n, evo: SPECIES[sp].evo, typ: SPECIES[sp].typ, rare: SPECIES[sp].rare || '', hab: SPECIES[sp].hab || '' })),
    encSp: () => ENC,
    inTeam: sp => S.team.some(m => m.sp === sp),
    chest(i) { if (!hasBit(S.chest, i)) openChest(i); },
    tileColor(ch) {
      try {
        const c = tileImg(ch, 0, 0, 0), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let r = 0, g = 0, b = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 128) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
        return n ? [r / n, g / n, b / n] : null;
      } catch (e) { return null; }
    },
    pal: p => PALS[p] || PALS.player,
    step(x, y) { PL.x = PL.tx = x; PL.y = PL.ty = y; PL.moving = false; afterStep(); },
    interact(x, y) { PL.dir = y < PL.y ? 'up' : y > PL.y ? 'down' : x < PL.x ? 'left' : 'right'; interactAt(x, y); },
    a: pressA,
    menu() { ACT.openMenu(); }, lab() { ACT.openLab(); },
    labLabel: () => ($('#btn-lab').hidden ? '' : $('#btn-lab').textContent),
    hud: () => Array.from($('#hud-card').children).map(e => e.textContent.replace(/\s+/g, ' ').trim()).filter(Boolean).join(' · '),
    onTravel: null,
    // Wegweiser: Felder der Leute/Türen, bei denen es gerade weitergeht, und der erste offene Auftrag des Kapitels
    marks: () => { try { return questMarks(); } catch (e) { return []; } },
    next() {
      try {
        const T = { 3: [TASKS3, c3Done, c3Ch], 4: [TASKS4, c4Done, c4Ch], 5: [TASKS5, c5Done, c5Ch], 6: [TASKS6, c6Done, c6Ch], 7: [TASKS7, c7Done, c7Ch], 8: [TASKS8, c8Done, c8Ch], 9: [TASKS9, c9Done, c9Ch], 10: [TASKS10, c10Done, c10Ch], 11: [TASKS11, c11Done, c11Ch] }[WORLD];
        const ch = T[2](), t = T[0].find(t => t.ch === ch && !T[1](t.id));
        return t ? t.t : '';
      } catch (e) { return ''; }
    },
    boot(w, name, imp) {
      if (!S.started) {
        S = fresh(); S.name = name || 'Forscher'; S.started = true;
        S.flags = { starter: 1, firstExp: 1, caughtHint: 1 };
        S.world = w; S.x = ARRIVE[w].x; S.y = ARRIVE[w].y; S.dir = 'left';
      }
      S['c' + w].direct = 1;
      if (imp) {
        (imp.team || []).forEach(t => { if (!SPECIES[t.sp]) return; const o = S.team.find(m => m.sp === t.sp); if (o) o.lvl = Math.max(o.lvl, t.lvl || 1); else { const m = addMon(t.sp); m.lvl = t.lvl || 1; } });
        Object.assign(S.caught, imp.caught || {});
        Object.keys(imp.dex || {}).forEach(id => { if (STOFFE[id]) Object.assign(S.dex[id] || (S.dex[id] = {}), imp.dex[id]); });
        (imp.stoffe || []).forEach(id => { if (STOFFE[id] && S.stoffe.indexOf(id) < 0) S.stoffe.push(id); });
        if (imp.arenaWon) { S.arena.won = true; S.c2.unlocked = 1; }
        if (imp.c2medal) S.c2.medal = 1;
      }
      if (!S.team.length) { const m = addMon(STARTER[w]); m.lvl = 2; }
      if (S.world !== w) { S.world = w; S.x = ARRIVE[w].x; S.y = ARRIVE[w].y; S.dir = 'left'; }
      setWorld(w); save(); UI.screen = null; renderScreen(); placePlayer(); updateHUD(); applyLook();
      if (!S['c' + w].arrived) ARR[w]();
    }
  };
  // Busfahrten übernimmt die 3D-Seite (jede Welt ist eine eigene Seite)
  ACT.travelTo = w => { closeScreen(); if (window.B3D.onTravel) window.B3D.onTravel(+w); return 'keep'; };
})();
"""

BRIDGE += r"""
/* ===== Effekte in der 3D-Welt (3d/leben.js): Fangen, Weiterentwicklung, Abzeichen, Füttern, Truhe ===== */
(function () {
  const fx = k => { try { if (window.B3D.onFx) window.B3D.onFx(k); } catch (e) { /* ohne Effekt weiter */ } };
  const play0 = SFX.play; SFX.play = function (n) { if (n === 'catch') fx('fang'); return play0.apply(this, arguments); };
  const toast0 = toast; toast = function (t) { const s = String(t); if (/^Neues Abzeichen/.test(s)) fx('abzeichen'); else if (/: Stufe 3$/.test(s)) fx('evo'); else if (/: Stufe \d$|Meister-Stern/.test(s)) fx('futter'); return toast0.apply(this, arguments); };
  const chest0 = openChest; openChest = function (i) { fx('glitzer'); return chest0.apply(this, arguments); };
})();
"""
BRIDGE += r"""
/* ===== Extras der 3D-Welten (wie in Kolbenhausen und Salzhafen): Seltenheitsstufen und Füttern als vier Aufgaben ===== */
(function () {
  try {
    // ---------- Seltenheitsstufen: rein optisch, ohne Einfluss auf Kampf oder Fangen ----------
    const RAR = { gewoehnlich: ['Gewöhnlich', 1], ungewoehnlich: ['Ungewöhnlich', 2], selten: ['Selten', 3], episch: ['Episch', 4], legendaer: ['Legendär', 5] };
    const R1 = { magnetix: 'ungewoehnlich', voltaro: 'ungewoehnlich', frosti: 'ungewoehnlich', zitrolli: 'selten', laugo: 'selten', flaumi: 'selten', kristallo: 'episch', atomion: 'legendaer', salzling: 'ungewoehnlich', ferrox: 'selten', destillo: 'ungewoehnlich' };
    // In den Welten 3 bis 11: Sonder-Stoffmon sind selten oder legendär; je Lebensraum ist das am schwersten zu findende ungewöhnlich.
    const UNC = {};
    [ENC3, ENC4, ENC5, ENC6, ENC7, ENC8, ENC9, ENC10, ENC11].forEach(E => Object.keys(E).forEach(ch => { const l = E[ch], min = Math.min.apply(null, l.map(e => e[1])); UNC[l.filter(e => e[1] === min).pop()[0]] = 1; }));
    const rarOf = sp => { const d = SPECIES[sp] || {}; return d.rare === 'legendär' ? 'legendaer' : d.rare ? 'selten' : R1[sp] || (UNC[sp] ? 'ungewoehnlich' : 'gewoehnlich'); };
    window.rar3d = sp => { const k = rarOf(sp); return ' <span class="rar r-' + k + '">' + '★'.repeat(RAR[k][1]) + ' ' + RAR[k][0] + '</span>'; };

    // ---------- Futterbeutel, Meister-Sterne, Pfleger-Rang ----------
    // Gilt in allen 3D-Welten gleich; der Stand liegt in einem gemeinsamen Speicher (auch Kolbenhausen und Salzhafen lesen ihn):
    //   b = Futterbeutel, st = Meister-Sterne je Art (0–3), lv = höchste erreichte Stufe je Art (für den Rang).
    // Regel: Belohnungen geben Futterbeutel statt Stufen. Eine Stufe (oder ein Stern) entsteht nur durch eine gelöste Fütter-Aufgabe und kostet dann einen Beutel.
    const PK = 'stoffmon3d-pflege';
    const pf = () => { let o = null; try { o = JSON.parse(localStorage.getItem(PK)); } catch (e) {} if (!o || typeof o !== 'object') o = { b: 1 }; o.b = Math.max(0, o.b | 0); o.st = o.st || {}; o.lv = o.lv || {}; return o; };
    const pfSave = o => { S.team.forEach(m => { o.lv[m.sp] = Math.max(o.lv[m.sp] || 0, m.lvl); }); try { localStorage.setItem(PK, JSON.stringify(o)); } catch (e) {} return o; };
    const beutel = n => { const o = pf(); o.b = Math.max(0, o.b + (n || 0)); return pfSave(o).b; };
    const stars = sp => pf().st[sp] || 0;
    const bText = n => n + ' Futterbeutel';
    const RANKS = [[0, 'Futter-Lehrling'], [10, 'Stoffmon-Pfleger'], [25, 'Stoffmon-Kenner'], [45, 'Futter-Profi'], [70, 'Meisterpfleger'], [100, 'Stoffmon-Flüsterer'], [140, 'Stoffmon-Meister']];
    const rank = () => { const o = pfSave(pf()), sum = v => Object.keys(v).reduce((a, k) => a + (+v[k] || 0), 0), p = sum(o.lv) + sum(o.st); let i = 0; RANKS.forEach((r, k) => { if (p >= r[0]) i = k; }); return { p: p, n: RANKS[i][1], next: RANKS[i + 1] || null }; };
    window.B3D.beutel = () => beutel(0);
    const gain = n => { const b = beutel(n); toast('+' + bText(n) + ' (jetzt ' + b + ')'); return b; };
    window.B3D.gift = n => { const b = gain(n); save(); updateHUD(); return b; }; // Belohnung für gesammelte Alltagsgegenstände
    c3Reward = () => { sfx('fanfare'); const b = gain(1); return [['info', 'Belohnung: 1 Futterbeutel! Damit fütterst du im Menü unter „Team“ ein Stoffmon deiner Wahl. Du hast jetzt ' + b + '.']]; };
    let ownFeed = false;
    // Die Texte des 2D-Spiels zu diesen Fällen werden beim Zeichnen ersetzt.
    const FB_TEXT = [
      [/Belohnung: .+? steigt auf Stufe \d\.( Es entwickelt sich zu .+?!)?/, 'Belohnung: 1 Futterbeutel! Füttere damit im Menü unter „Team“.'],
      [/Deine Kämpfer sind schon auf Stufe 5\..*/, 'Belohnung: 1 Futterbeutel! Füttere damit im Menü unter „Team“.'],
      [/Dein (.+?) bekommt Verstärkung und steigt auf Stufe \d!( Es entwickelt sich zu .+?!)?/, 'Du hast schon ein $1. Das wilde $1 schenkt dir 1 Futterbeutel.'],
      [/Dein (.+?) ist schon auf der höchsten Stufe\./, 'Du hast $1 schon. Das wilde Stoffmon schenkt dir 1 Futterbeutel.'],
      [/Alle deine Stoffmon sind schon auf Stufe 5\..*/, 'Belohnung: 1 Futterbeutel!']
    ];
    const fbText = () => { try { document.querySelectorAll('#screen .msg').forEach(e => { FB_TEXT.forEach(p => { if (p[0].test(e.textContent)) e.textContent = e.textContent.replace(p[0], p[1]); }); }); } catch (e) {} };

    // ---------- Füttern: 1 Leckerbissen, 2 Doppelwunsch, 3 Buffet, 4 Meisterrätsel ----------
    const TASK_N = { 1: 'Leckerbissen', 2: 'Doppelwunsch', 3: 'Buffet', 4: 'Meisterrätsel' };
    const kart = (K, BY, c, C, attr, buch) => ({ by: id => BY[id], known: () => K.filter(k => S[c].kart[k.id]), C, ok: (cd, k) => !!cd.f(k), why: k => k.n + ': ' + attr(k) + '.', der: 'ein Stoff, der', einen: 'einen Stoff, der', alle: 'alle Stoffe', buch });
    const FW = {
      c3: { by: id => REAK_BY[id], known: () => REAK.filter(r => S.c3.book[r.id]), C: COND3, ok: (cd, r) => !!(r.chem && cd.f(r)), why: r => r.chem ? '„' + r.n + '“: ' + attrText(r) + '.' : '„' + r.n + '“ ist gar keine chemische Reaktion.', der: 'eine Reaktion, die', einen: 'eine Reaktion, die', alle: 'alle Reaktionen', buch: 'Reaktionsbuch' },
      c4: kart(KART4, KART4_BY, 'c4', COND4, kartAttr, 'in der Stoffkartei'), c5: kart(KART5, KART5_BY, 'c5', COND5, kart5Attr, 'in der Metallkartei'),
      c6: kart(KART6, KART6_BY, 'c6', COND6, kart6Attr, 'in der Elementkartei'), c7: kart(KART7, KART7_BY, 'c7', COND7, kart7Attr, 'in der Salzkartei'),
      c8: kart(KART8, KART8_BY, 'c8', COND8, kart8Attr, 'in der Redoxkartei'), c9: kart(KART9, KART9_BY, 'c9', COND9, kart9Attr, 'in der Molekülkartei'),
      c10: kart(KART10, KART10_BY, 'c10', COND10, kart10Attr, 'in der pH-Kartei'), c11: kart(KART11, KART11_BY, 'c11', COND11, kart11Attr, 'in der Kohlenstoffkartei')
    };
    FW.c3.buch = 'im Reaktionsbuch';
    const fw = sp => { for (const k in FW) if (SPECIES[sp][k]) return FW[k]; return null; };
    function setup(F) {
      const m = S.team[F.i], W = fw(m.sp); F.kind = 0; F.c2 = null; F.sel = []; F.show = null; F.clue = null; F.star = false;
      // Nach Stufe 5 gibt es Meister-Sterne (höchstens drei): immer ein Meisterrätsel.
      if (m.lvl >= 5) { if (!W || stars(m.sp) >= 3) return; F.star = true; }
      else if (!W || !W.C[m.wish]) return;
      const own = W.known(), c = W.C[m.wish], ok = it => W.ok(c, it);
      if (!F.star) F.kind = 1;
      if (F.star) m4();
      else if (m.lvl === 2) {
        // zweiter Wunsch: Es muss etwas geben, das beides erfüllt – und etwas, das nur den ersten Wunsch erfüllt
        const fits = k => k !== m.wish && own.some(it => ok(it) && W.ok(W.C[k], it)) && own.some(it => ok(it) && !W.ok(W.C[k], it));
        const both = k => k !== m.wish && own.some(it => ok(it) && W.ok(W.C[k], it));
        const a = [feedPool(m.sp).filter(k => W.C[k] && fits(k)), Object.keys(W.C).filter(fits), Object.keys(W.C).filter(both)].find(l => l.length);
        if (a) { F.kind = 2; F.c2 = rnd(a); }
      } else if (m.lvl === 3) {
        const yes = shuffle(own.filter(ok)).slice(0, 3), no = shuffle(own.filter(it => !ok(it)));
        if (yes.length && no.length) { F.kind = 3; F.show = shuffle(yes.concat(no.slice(0, 6 - yes.length))).map(it => it.id); }
      } else if (m.lvl === 4) m4();
      function m4() {
        if (own.length < 3) return;
        // gesucht wird etwas, auf das mindestens ein Wunsch zutrifft; Hinweise, die zutreffen, kommen zuerst
        const hit = it => Object.keys(W.C).some(k => W.ok(W.C[k], it)), cand = own.filter(hit);
        // Alle möglichen Ziele werden durchprobiert, bis ein Steckbrief mit mindestens zwei Hinweisen entsteht.
        // So hängt es nicht vom Zufall ab, ob das Meisterrätsel kommt (die Team-Karte kündigt dieselbe Aufgabe an).
        // Erster Durchgang: nur Steckbriefe, die auf genau einen Stoff passen. Gibt es keinen, zählt im zweiten jeder passende.
        for (let pass = 0; pass < 2 && F.kind !== 4; pass++) for (const target of shuffle((cand.length ? cand : own).slice())) {
          for (let n = 0; n < 4 && F.kind !== 4; n++) {
            const clue = []; let rest = own.filter(it => it !== target);
            for (const k of shuffle(Object.keys(W.C)).sort((a, b) => W.ok(W.C[b], target) - W.ok(W.C[a], target))) {
              if (clue.length >= 4 || !rest.length) break;
              const v = W.ok(W.C[k], target); if (!rest.some(it => W.ok(W.C[k], it) !== v)) continue;
              clue.push([k, v]); rest = rest.filter(it => W.ok(W.C[k], it) === v);
            }
            if (clue.length >= 2 && (pass || !rest.length)) { F.kind = 4; F.clue = clue; }
          }
          if (F.kind === 4) break;
        }
      }
    }
    function done(F, m, text) {
      S.selR++; sfx('fanfare'); const old = monName(m);
      if (F.star) {
        const o = pf(); o.st[m.sp] = Math.min(3, (o.st[m.sp] || 0) + 1); o.b = Math.max(0, o.b - 1); pfSave(o);
        F.msgs = [['ok', 'Mjam! ' + text + ' ' + old + ' bekommt einen Meister-Stern (' + o.st[m.sp] + ' von 3).'], ['info', 'Noch ' + bText(o.b) + '.']];
        toast(old + ': Meister-Stern ' + '★'.repeat(o.st[m.sp]));
      } else {
        m.lvl = Math.min(5, m.lvl + 1); const b = beutel(-1);
        F.msgs = [['ok', 'Mjam! ' + text + ' ' + old + ' steigt auf Stufe ' + m.lvl + '.' + (m.lvl === 3 ? ' Es entwickelt sich zu ' + SPECIES[m.sp].evo + '!' : '')], ['info', 'Noch ' + bText(b) + '.']];
        m.wish = pickCond(feedPool(m.sp), m.wish); toast(monName(m) + ': Stufe ' + m.lvl);
      }
      setup(F); save(); updateHUD();
    }
    const feedOpen0 = ACT.feedOpen, feed0 = ACT.feed;
    const LEER = 'Du hast gerade keinen Futterbeutel. Futterbeutel bekommst du als Belohnung für Aufträge und Prüfungen, für Trainer-Siege und für neue Stoffmon.';
    ACT.feedOpen = i => { const r = feedOpen0(i); setup(UI.feed); if (!beutel(0)) UI.feed.msgs = [['info', LEER]]; return r; };
    ACT.feed = id => {
      const F = UI.feed, m = S.team[F.i], W = fw(m.sp); ownFeed = true;
      if (m.lvl >= 5 && !(F.star && F.kind === 4)) return; // satt
      if (!beutel(0)) { F.msgs = [['info', LEER]]; return; }
      if (!F.star && (!W || !F.kind || F.kind === 1)) { const l = m.lvl, r = feed0(id); if (m.lvl !== l) { F.msgs.push(['info', 'Noch ' + bText(beutel(-1)) + '.']); setup(F); save(); } return r; }
      const it = W.by(id); if (!it || !W.known().includes(it)) return;
      if (F.kind === 3) { const k = F.sel.indexOf(id); if (k >= 0) F.sel.splice(k, 1); else F.sel.push(id); return; }
      const ok = F.kind === 4 ? F.clue.every(q => W.ok(W.C[q[0]], it) === q[1]) : W.ok(W.C[m.wish], it) && W.ok(W.C[F.c2], it);
      if (ok) done(F, m, (F.kind === 4 ? 'Genau das meinte es! ' : '') + esc(W.why(it)));
      else { S.selW++; sfx('bad'); F.msgs = [['bad', (F.kind === 4 ? 'Nein, das ist nicht das Gesuchte. ' : 'Bäh! Das mag ' + monName(m) + ' nicht. ') + esc(W.why(it)) + (F.kind === 2 ? ' Beide Wünsche müssen passen.' : '')]]; save(); }
    };
    ACT.feedServe = () => {
      const F = UI.feed, m = S.team[F.i], W = fw(m.sp); ownFeed = true; if (!W || F.kind !== 3) return;
      if (!beutel(0)) { F.msgs = [['info', LEER]]; return; }
      if (!F.sel.length) { F.msgs = [['info', 'Tippe zuerst alles an, was passt.']]; return; }
      const c = W.C[m.wish], wrong = F.show.filter(id => W.ok(c, W.by(id)) !== (F.sel.indexOf(id) >= 0));
      if (!wrong.length) done(F, m, 'Genau richtig ausgesucht: ' + F.show.filter(id => W.ok(c, W.by(id))).map(id => esc(W.by(id).n)).join(', ') + '.');
      else { S.selW++; sfx('bad'); F.msgs = [['bad', 'Nicht ganz: Bei ' + (wrong.length === 1 ? 'einer Karte' : wrong.length + ' Karten') + ' liegst du falsch. Vergleiche ' + W.buch + '.']]; save(); }
    };
    // Beim Antippen einer Futterkarte wird das Fenster neu gezeichnet. Die Scroll-Stelle bleibt dabei erhalten.
    // Das gilt auch für das Anbieten bei einer Begegnung (Fenster und Kartenliste).
    const stay = f => a => { const Q = ['#screen .win', '#screen .scrollbox'], y = Q.map(q => { const e = document.querySelector(q); return e ? e.scrollTop : 0; }), r = f(a); queueMicrotask(() => Q.forEach((q, i) => { const e = document.querySelector(q); if (e) e.scrollTop = y[i]; })); return r; };
    ACT.feed = stay(ACT.feed); ACT.feedServe = stay(ACT.feedServe); ACT.offer = stay(ACT.offer);
    // Wächter um alle Aktionen (ganz außen, nach allen anderen Hüllen): Hebt das 2D-Spiel an anderer Stelle eine Stufe an (Trainer-Sieg, Verstärkung durch ein doppeltes Stoffmon),
    // wird das zurückgenommen und als Futterbeutel gutgeschrieben. Auch ein neues Stoffmon im Team bringt einen Beutel.
    Object.keys(ACT).forEach(k => {
      const f = ACT[k]; if (typeof f !== 'function') return;
      ACT[k] = function () {
        const T = S.team, before = T.map(m => [m, m.lvl]), n0 = T.length, l0 = S.liga;
        ownFeed = false; const r = f.apply(this, arguments);
        try {
          if (!ownFeed && S.team === T) {
            let g = 0;
            let up = null; before.forEach(a => { if (a[0].lvl > a[1]) { g += a[0].lvl - a[1]; a[0].lvl = a[1]; up = a[0]; } });
            if (S.liga !== l0 && !g) g = 1;
            if (T.length > n0) g += T.length - n0;
            // Doppelt getroffenes wildes Stoffmon: nur beim ersten Mal je Art ein Beutel (sonst ließen sich Beutel endlos sammeln).
            const E = UI.enc, D = /Dein (.+?) (bekommt Verstärkung und steigt auf Stufe \d!( Es entwickelt sich zu .+?!)?|ist schon auf der höchsten Stufe\.)/;
            const dm = E && !E.fb3d && (E.msgs || []).find(m => D.test(m[1]));
            if (dm) {
              E.fb3d = 1; const nm = D.exec(dm[1])[1], own = up || T.find(m => monName(m) === nm), sp = own ? own.sp : nm, o = pf(); o.d = o.d || {};
              if (o.d[sp]) { g = 0; dm[1] = dm[1].replace(D, 'Du hast ' + nm + ' schon. Das wilde Stoffmon winkt dir zum Abschied.'); }
              else { o.d[sp] = 1; pfSave(o); g = 1; dm[1] = dm[1].replace(D, 'Du hast ' + nm + ' schon. Das wilde Stoffmon schenkt dir 1 Futterbeutel. Das gibt es bei jeder Art nur einmal.'); }
              save(); updateHUD(); renderScreen();
            }
            if (g) { gain(g); save(); updateHUD(); }
          }
        } catch (e) {}
        ownFeed = false; return r;
      };
    });
    // Bewegte Bilder: Der erste Zeitstempel kann knapp vor dem Start liegen (Anteil < 0); dann fand z. B. der Trickfilm kein Bild.
    const runAnim0 = runAnim; runAnim = (dur, draw, done) => runAnim0(dur, q => draw(Math.max(0, q)), done);
    // Allgemein: Zeichnet ein Antippen das Fenster neu und steht über dem angetippten Knopf noch derselbe Text,
    // bleibt die Scroll-Stelle (lange Fenster wie Deutung, Rollenkarten, Schalen-Werkstatt). Ändert sich der Text darüber
    // (neue Frage), springt das Fenster wie bisher an den Anfang.
    const SQ = ['#screen .win', '#screen .scrollbox']; let tapped = null;
    const above = el => { const w = document.querySelector('#screen'), r = document.createRange(); r.setStart(w, 0); r.setEndBefore(el); return r.toString(); };
    const key = el => el.id ? '#' + CSS.escape(el.id) : '[data-act="' + el.dataset.act + '"]' + (el.dataset.arg !== undefined ? '[data-arg="' + CSS.escape(el.dataset.arg) + '"]' : '');
    document.addEventListener('click', e => {
      tapped = null;
      const el = e.target.closest && e.target.closest('#screen [data-act]'); if (!el) return;
      try { tapped = { key: key(el), pre: above(el), scr: UI.screen, msgs: Array.from(document.querySelectorAll('#screen .msg')).map(m => m.textContent), y: SQ.map(q => { const b = document.querySelector(q); return b ? b.scrollTop : 0; }) }; } catch (x) { tapped = null; }
      setTimeout(() => { tapped = null; }, 0);
    }, true);
    const render0 = renderScreen;
    renderScreen = function () {
      const t = tapped, r = render0.apply(this, arguments); fbText();
      try {
        if (t && UI.screen === t.scr) { const el = document.querySelector('#screen ' + t.key); if (el && above(el) === t.pre) SQ.forEach((q, i) => { const b = document.querySelector(q); if (b) b.scrollTop = t.y[i]; });
          // Eine neue Rückmeldung (richtig/falsch, „Mjam!“) soll immer zu sehen sein, auch wenn sie unter dem Rand entsteht –
          // möglichst zusammen mit dem angetippten Knopf (für den nächsten Versuch).
          queueMicrotask(() => { try { const neu = Array.from(document.querySelectorAll('#screen .msg')).filter(m => t.msgs.indexOf(m.textContent) < 0); if (neu.length) { const b = document.querySelector('#screen ' + t.key); if (b) b.scrollIntoView({ block: 'nearest' }); neu[neu.length - 1].scrollIntoView({ block: 'nearest' }); neu[0].scrollIntoView({ block: 'nearest' }); } } catch (x) {} });
        }
      } catch (x) {}
      return r;
    };
    // Das Team-Fenster des 2D-Spiels wird nachträglich ergänzt (Seltenheit am Kartenrahmen, Aufgabe statt Wunsch).
    const team0 = menuTeam;
    menuTeam = function () {
      const html = team0();
      try {
        const t = document.createElement('template'); t.innerHTML = html;
        const lead = t.content.querySelector('.lead');
        if (lead && t.content.querySelector('.tcard')) {
          const R = rank(), b = beutel(0);
          lead.append(' Jede Stufe ist eine andere Aufgabe: erst ein Leckerbissen, dann ein Doppelwunsch, dann ein Buffet und zum Schluss das Meisterrätsel. Jede gelöste Aufgabe kostet einen Futterbeutel. Nach Stufe 5 gibt es bis zu drei Meister-Sterne.');
          lead.insertAdjacentHTML('beforebegin', '<div class="data pflege"><span>Futterbeutel: <b>' + b + '</b></span><span>Pfleger-Rang: <b>' + R.n + '</b></span><span>' + R.p + ' Punkte' + (R.next ? ' · nächster Rang „' + R.next[1] + '“ ab ' + R.next[0] : '') + '</span></div>');
        }
        t.content.querySelectorAll('.tcard').forEach((card, i) => {
          const m = S.team[i]; if (!m) return;
          card.classList.add('r-' + rarOf(m.sp));
          card.querySelectorAll('.pill.ok').forEach(e => { if (e.textContent === SPECIES[m.sp].rare) e.remove(); });
          const w = card.querySelector('.wish'), st = stars(m.sp);
          if (w && fw(m.sp) && m.lvl < 5) { const P = { i: i }; setup(P); if (P.kind) w.innerHTML = 'Nächste Aufgabe: <b>' + TASK_N[P.kind] + '</b>'; }
          if (m.lvl >= 5 && fw(m.sp)) {
            // Meister-Sterne: Anzeige und Knopf für das nächste Meisterrätsel
            const lv = card.querySelector('.lvl'); if (lv) lv.insertAdjacentHTML('beforeend', '<span class="stern" aria-label="' + st + ' von 3 Meister-Sternen">' + '★'.repeat(st) + '☆'.repeat(3 - st) + '</span>');
            if (w) w.innerHTML = st >= 3 ? 'Höchste Stufe und alle Meister-Sterne!' : 'Höchste Stufe erreicht! Nächste Aufgabe: <b>Meisterrätsel für einen Meister-Stern</b>';
            const row = card.querySelector('.row'); if (row && st < 3) row.insertAdjacentHTML('afterbegin', '<button type="button" class="gbtn sm" id="feed-' + i + '" data-act="feedOpen" data-arg="' + i + '">Füttern</button>');
          }
        });
        const F = UI.feed, box = t.content.querySelector('#feedbox'), m = F && S.team[F.i], W = m && fw(m.sp);
        if (box && m && !beutel(0) && !(F.msgs || []).some(x => x[0] === 'ok')) { const it = box.querySelector('.stoffs'), n = box.querySelector('.note'); if (it) it.remove(); if (n) n.remove(); box.querySelector('h3').textContent = 'Kein Futterbeutel'; }
        else if (box && m && F.star && !F.kind) { const it = box.querySelector('.stoffs'), n = box.querySelector('.note'); if (it) it.remove(); if (n) n.textContent = 'Für ein Meisterrätsel braucht ' + monName(m) + ' mehr Karten in der Kartei. Forsche weiter!'; box.querySelector('h3').textContent = 'Meister-Stern'; }
        else if (box && m && m.lvl >= 5 && !F.star) {
          // Nach der letzten Stufe bleibt nur die Rückmeldung stehen, die Futterkarten verschwinden.
          const it = box.querySelector('.stoffs'), n = box.querySelector('.note');
          if (it) it.remove(); if (n) n.textContent = monName(m) + ' hat die höchste Stufe erreicht und ist satt.';
          box.querySelector('h3').textContent = 'Geschafft!';
        }
        if (box && W && F.kind && box.querySelector('.stoffs')) {
          const c = W.C[m.wish] ? '<b>' + W.C[m.wish].t + '</b>' : '', items = box.querySelector('.stoffs');
          if (F.star) items.querySelectorAll('button[disabled]').forEach(b => b.removeAttribute('disabled'));
          let task;
          if (F.kind === 3) task = '<b>Buffet:</b> Tippe <b>alles</b> an, was zu diesem Wunsch passt: ' + W.der + ' ' + c + '. Dann auf „Servieren“.';
          else if (F.kind === 4) task = '<b>Meisterrätsel:</b> ' + monName(m) + ' wünscht sich etwas ganz Bestimmtes. Sein Steckbrief:</p><ul class="clue">' + F.clue.map(q => '<li>' + (q[1] ? 'Trifft zu: ' : 'Trifft <u>nicht</u> zu: ') + W.der + ' ' + W.C[q[0]].t + '</li>').join('') + '</ul><p class="note">Was ist gemeint? Vergleiche ' + W.buch + '.';
          else if (F.kind === 2) task = '<b>Doppelwunsch:</b> Gib ' + W.einen + ' ' + c + ' <b>und</b> gleichzeitig <b>' + W.C[F.c2].t + '</b>.';
          else task = '<b>Leckerbissen:</b> Gib ' + W.einen + ' ' + c + '.';
          box.querySelector('h3').textContent = TASK_N[F.kind] + ' für ' + monName(m) + (F.star ? ' (Meister-Stern)' : '');
          box.querySelector('.note').outerHTML = '<p class="note">' + task + '</p>';
          if (F.kind === 3 && items) {
            items.querySelectorAll('button').forEach(b => { const id = b.dataset.arg; if (F.show.indexOf(id) < 0) b.remove(); else b.setAttribute('aria-pressed', F.sel.indexOf(id) >= 0); });
            items.classList.remove('scrollbox');
            items.insertAdjacentHTML('afterend', '<div class="row"><button type="button" class="gbtn" id="fd-serve" data-act="feedServe">Servieren</button></div>');
          }
        }
        return t.innerHTML;
      } catch (e) { return html; }
    };
  } catch (e) { console.warn('3D-Extras nicht geladen', e); }
})();
"""

import json
_st = os.path.join(R, '3d', 'audio', 'welt_stimmen.json')
BRIDGE += r"""
/* ===== Stimmen der 3D-Welten: Begrüßungen der wichtigen Leute (Aufnahmen in 3d/audio) ===== */
(function () {
  try {
    const HAVE = __STIMMEN__;   // Aufnahme-Name → Zeichenzahl je Satz (passt ein Satz nicht mehr zum Spieltext, bleibt er stumm)
    const INTRO = { 3: INTRO3, 4: INTRO4, 5: INTRO5, 6: INTRO6, 7: INTRO7, 8: INTRO8, 9: INTRO9, 10: INTRO10, 11: INTRO11 };
    const fill = t => t.replace(/\{name\}/g, S.name || 'Forscher');
    // Ein einziges Audio-Element: iPads erlauben das Weiterspielen nur auf einem schon freigeschalteten Element.
    const voice = new Audio(); let map = null, mapW = 0;
    function file(t) {
      if (mapW !== WORLD) { map = {}; mapW = WORLD; const I = INTRO[WORLD] || {}; Object.keys(I).forEach(id => { const h = HAVE['w' + WORLD + '_' + id]; if (h) I[id].forEach((l, i) => { if (h[i] === l.length) map[fill(l)] = 'w' + WORLD + '_' + id + '_' + (i + 1); }); }); }
      return map[t];
    }
    const speak0 = TTS.speak, stop0 = TTS.stop;
    TTS.stop = () => { voice.pause(); stop0(); };
    TTS.speak = t => { voice.pause(); const f = SFX.on && file(t); if (!f) return speak0(t); stop0(); voice.src = './audio/' + f + '.mp3'; voice.play().catch(() => {}); };
  } catch (e) { console.warn('3D-Stimmen nicht geladen', e); }
})();
""".replace('__STIMMEN__', json.dumps(json.load(open(_st, encoding='utf8')) if os.path.exists(_st) else {}, ensure_ascii=False, separators=(',', ':')))

# ---------- Kopf und Bedienelemente ----------
rep('<b>Salzhafen</b>', '<b class="wname">Welt</b>', 3)
# Namen erst in der Nähe zeigen: Leute 10 m, Schilder und Türen 7 m (Aufträge ◆ bleiben weit sichtbar)
rep('let v=tagPoint.set(a.x,a.y+a.top+(a.lift||0),a.z).project(camera),hide=', "let v=tagPoint.set(a.x,a.y+a.top+(a.lift||0),a.z).project(camera),hide=d>(a.see>=100?a.see:Math.min(a.see,a.kind==='sign'||a.kind==='door'?7:10))||")
# Steuerkreis und Aktionsknopf auf Touch-Geräten (iPad) größer; auf Handys bleibt er klein
rep('#use{bottom:24px;right:24px}', '#use{bottom:24px;right:24px}@media(pointer:coarse) and (min-width:681px) and (min-height:521px){#pad{width:150px;height:150px;left:20px;bottom:20px}#stick{width:62px;height:62px}#use{width:116px;height:116px;font-size:17px}}')
# Grafik-Stufen (grafik.js): Leuchten nach dem Zeichnen, Größen anpassen, Modul vor der Steuerung einsetzen
rep("R.setRenderTarget(compositor.buffer);R.render(S,camera);R.setRenderTarget(null);", "R.setRenderTarget(compositor.buffer);R.render(S,camera);gfxBloom();R.setRenderTarget(null);")
rep("function paint(){if(reflection)reflection();", "function paint(now){gfxMessen(now);if(reflection)reflection();")
rep("compositor.buffer.setSize(v.x,v.y);", "compositor.buffer.setSize(v.x,v.y);gfxFit();")
rep("$('view').onclick=()=>{", GFX + "$('view').onclick=()=>{")
# Wind: Bäume und Büsche wiegen sich (Malmaterial + Schwinggewicht beim Backen + Takt in animateWorld)
rep('painted.color=new T.Color(0xffffff);', WIND + 'painted.color=new T.Color(0xffffff);')
rep("geo.setAttribute('position',new T.BufferAttribute(p,3));geo.setAttribute('dye',new T.BufferAttribute(col,3));", "geo.setAttribute('position',new T.BufferAttribute(p,3));geo.setAttribute('dye',new T.BufferAttribute(col,3));{const sw=windSway(g,p);if(sw)geo.setAttribute('sway',new T.BufferAttribute(sw,1))}")
rep('<small>SALZHAFEN</small>', '<small class="wname">WELT</small>')
rep('<small>STOFFMON • SALZHAFEN</small>', '<small>STOFFMON</small>')
i = h.index('<button id="book"'); j = h.index('<button id="help"', i)
h = h[:i] + '<button id="menubtn">Menü</button><button id="labbtn" hidden>Labor</button><button id="fundbtn" hidden>Funde</button>' + h[j:]
rep('</style>', '#core{position:fixed;inset:0;width:100%;height:100%;border:0;z-index:60;pointer-events:none;background:transparent}\n@media(max-width:680px){header{display:none}}\n</style>')

# ---------- Start: 2D-Spiel laden ----------
rep("async function openExpedition(){\n", r"""const WORLD_NAMES={3:'Funkenstadt',4:'Glutheim',5:'Erzberg',6:'Neonstadt',7:'Kristalltal',8:'Voltaburg',9:'Wolkenfels',10:'Sauerbrunn',11:'Kettenstadt'};
const BRIDGE=""" + repr(BRIDGE) + r""";
// Laborheft und Alltagsproben (3d/labor_extra.js) laufen im 2D-Spiel mit
const LABX=""" + json.dumps(open(os.path.join(R, '3d', 'labor_extra.js'), encoding='utf8').read(), ensure_ascii=False) + r""";
const RAR_CSS='.stern{margin-left:8px;color:#e08a00;font-size:17px;letter-spacing:1px}.pflege{margin-bottom:8px}.rar{display:inline-block;padding:1px 9px;border-radius:999px;border:2px solid var(--ink);font-size:12px;font-weight:900;color:#fff;background:var(--rc);white-space:nowrap}.r-gewoehnlich{--rc:#7b8794}.r-ungewoehnlich{--rc:#2e9e4f}.r-selten{--rc:#2d6cdf}.r-episch{--rc:#8e44d9}.r-legendaer{--rc:#e08a00}.rar.r-legendaer{background:linear-gradient(110deg,#e08a00,#ffd23f,#e08a00);background-size:200% 100%;color:#3a2500;animation:rarShine 2.4s linear infinite}.tcard[class*=r-]{border-color:var(--rc);box-shadow:0 0 0 2px var(--ink)}.tcard.r-selten{background:linear-gradient(#fff,#eaf2ff)}.tcard.r-legendaer{background:linear-gradient(120deg,#fff8dc,#fff,#ffe9a8,#fff8dc);background-size:220% 100%;box-shadow:0 0 0 2px var(--ink),0 0 18px #ffb300cc;animation:rarShine 3.2s linear infinite}@keyframes rarShine{to{background-position:-200% 0}}@media (prefers-reduced-motion:reduce){.rar.r-legendaer,.tcard.r-legendaer{animation:none}}.clue{margin:0;padding-left:22px;font-weight:800;line-height:1.7}';
// Lädt das 2D-Spiel unsichtbar in einen Rahmen. Es liefert Karte, Gespräche, Labore, Aufgaben und den Spielstand.
async function loadCore(W){
 let html=await (await fetch('../index.html',{cache:'no-cache'})).text();
 const patch=(a,b)=>{if(!html.includes(a))throw Error('Das 2D-Spiel passt nicht mehr zur 3D-Welt ('+a.slice(0,30)+')');html=html.replace(a,b)};
 patch("store: 'stoffmon-v1'","store: 'stoffmon3d-kern'"); // eigener Spielstand, der 2D-Spielstand bleibt unberührt
 patch("if (!busy() || PL.moving) update(dt);","");        // gelaufen wird in 3D
 patch("if (!UI.screen) draw(now);","");                   // die 2D-Karte wird nicht gezeichnet
 // nur mit ?dbg (für automatische Tests): Zugriff auf das Innere des 2D-Spiels
 const DBG=/[?&]dbg/.test(location.search)?"window.B3D.ev=function(s){return eval(s)};\n":"";
 patch("requestAnimationFrame(loop);\n})();",BRIDGE+LABX+DBG+"requestAnimationFrame(loop);\n})();");
 patch('<canvas id="world"','<style>html,body{background:transparent!important}#world,#pad,#abtn,#hud{display:none!important}'+RAR_CSS+'</style><canvas id="world"');
 html=html.replace("${SPECIES[sp].typ}</span>`;","${SPECIES[sp].typ}</span>${window.rar3d?window.rar3d(sp):''}`;"); // Seltenheits-Abzeichen neben dem Typ
 const f=document.createElement('iframe');f.id='core';f.title='Spielfenster';
 const ready=new Promise(r=>f.onload=r);f.srcdoc=html;document.body.append(f);await ready;
 const B=f.contentWindow.B3D;if(!B)throw Error('Das 2D-Spiel konnte nicht gestartet werden');
 // Team und Wissen aus Kolbenhausen und Salzhafen (3D) mitnehmen
 let imp=null,name='';
 try{const k=JSON.parse(localStorage.getItem('stoffmon3d-kolbenhausen')),s=JSON.parse(localStorage.getItem('stoffmon3d-salzhafen'));
  if(k&&k.lab){name=k.name||'';imp={team:k.lab.team,caught:k.lab.caught,dex:k.lab.dex,stoffe:k.proben,arenaWon:!!(k.lab.flags&&k.lab.flags.arenaWon),c2medal:!!(s&&s.lab&&s.lab.c2&&s.lab.c2.medal)}}}catch(e){}
 if(!B.S().started&&!name)name=(prompt('Wie heißt du?','')||'').trim().slice(0,24);
 B.boot(W,name,imp);
 return {B,core:f}}
async function openExpedition(){
 const W=+new URLSearchParams(location.search).get('w')||3;
 if(W===1){location.replace('./kolbenhausen.html');return}
 if(W===2){location.replace('./salzhafen.html');return}
 if(!WORLD_NAMES[W])throw Error('Diese Welt gibt es nicht');
 document.title='Stoffmon 3D – '+WORLD_NAMES[W];for(let e of document.querySelectorAll('.wname'))e.textContent=e.tagName==='SMALL'?WORLD_NAMES[W].toUpperCase():WORLD_NAMES[W];
 const {B,core}=await loadCore(W);
 // Laborgebäude dieser Welt (Modell von Astra). Fehlt die Datei, steht dort ein gewöhnliches Haus.
 const LAB_ID={3:'reaktionslabor',4:'brennlabor',5:'huettenlabor',6:'elementlabor',7:'salzlabor',8:'redoxlabor',9:'molekuellabor',10:'saeurelabor',11:'kettenlabor'}[W];
 const bauBytes=new Map(), weltBauten=[];
 const bauplan={
  3:['funkenstadt',['rathaus','baeckerei','schmiede','eisdiele','batterie','feuerwerk']],
  4:['glutheim',['feuerwache','apotheke','wetter','gasstelle','atomwerk','wasserwerk','muehle']],
  5:['erzberg',['zechenhaus','probierstube','goldschmiede','modellwerk','hochofen','museum','wertstoffhof']],
  6:['neonstadt',['elementarium','archiv','leuchtwerk','kernlabor','atomschmiede','rohstoffamt','saline']],
  7:['kristalltal',['salinenturm','ionenschmiede','gitterwerk','waagehaus','siedehaus','praxis','hof']],
  8:['voltaburg',['umspannwerk','schreibstube','pruefstand','zellenwerk','galvanik','akkuwerk','recyclinghof']],
  9:['wolkenfels',['wetterwarte','bindungshaus','modellwerkstatt','brunnenhaus','sanitaetsstation','fabrik','beratung']],
  10:['sauerbrunn',['kurhaus','gaertnerei','hoehle','schwimmbad','pruefstelle','hausmeisterei','verbraucher']],
  11:['kettenstadt',['rathaus','raffinerie','brennerei','klimastation','biogashof','recyclinghof','buergerforum']]
 }[W];
 if(bauplan)await Promise.all(bauplan[1].map(async id=>{
  try{
   const res=await fetch('./models/'+bauplan[0]+'_'+id+'.glb');
   if(res.ok)bauBytes.set(id,await res.arrayBuffer());
  }catch(err){console.warn('Standardhaus für '+id,err)}
 }));
 const labBytes=await fetch('./models/'+LAB_ID+'.glb').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null);
 // Bewohner dieser Welt als bewegte Figuren von Astra, dazu Busfahrer Bodo. Fehlt eine Datei, steht dort die einfache Figur.
 // Dateiname = Bewohner-Kennung; Mia aus Glutheim heißt mia_glutheim, weil mia.glb die Salzhafen-Mia ist.
 const FIG_FILE={mia:'mia_glutheim'};
 const FIG_IDS={3:'buerg lena inert berta kommissar ferda volta flora rita eddi paula jo',4:'feo oskar phlogo lu elementa gustav dalia wanda fred tim mia',5:'mira hugo aurelius sina jasper ada otto hedda frida rudi ben lea',6:'dima kaya wirrwarr ordo lumi ruth niels greta nils emma',7:'halina kris salvatore ina gitta konrad sola mina bernd lotta jonas',8:'elektra egon kurzschluss tessa reiner gala lysander aki wendel nora fiete',9:'hella mona nimbus lewin raimund undine svea friedo wiebke leo ida',10:'clara agnes basilius iris juna nele tina helga vera lia jan',11:'edda karla konsul paulo ilka ylva rieke svenja jonte thea kosta'}[W].split(' ').concat('bodo_hafen',B.map().N.map(n=>n.id).filter(id=>/^tr_/.test(id))),astra={},figs=[]; // Trainer der Welt (Astra, models/tr_*.glb)
 await Promise.all(FIG_IDS.map(n=>fetch('./models/'+(FIG_FILE[n]||n)+'.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)astra[n]=b}).catch(()=>{})));
 // Stoffmon dieser Welt als bewegte Figuren von Astra (models/<art>.glb). Fehlt eine Datei, steht dort keine Figur.
 const MONS3=B.mons(),monBytes={};
 // Himmel je Welt: [Horizont, Mitte, Zenit, Dunst] und Hauswände (siehe auch welt_gepraege.js)
 const SKY={3:[0xffe6b8,0x7cc8ff,0x2f5fd0,0xbfe0ff],4:[0xffb07a,0xe0785a,0x5a2f5a,0xd9a088],5:[0xe9eef2,0x9cc4e4,0x3c6ea8,0xc6d6e4],6:[0xff9ad5,0x8a6fe0,0x1e1f5a,0xa58ad8],7:[0xf4fbff,0xbfe3ff,0x5a9be0,0xe3f1ff],8:[0xc9c2d8,0x7c86a8,0x2c3354,0xa9b0c6],9:[0xffffff,0x9fdcff,0x2f8ff0,0xe9f6ff],10:[0xf0ffe8,0x9fe0d0,0x2f8fa8,0xcfeee2],11:[0xf3d9a8,0xb9a890,0x5a5f78,0xcbbfa6]}[W]||[0xffefd4,0x67c7ff,0x2340bd,0xafdeff];
 const WALL={4:0xe2c2a8,5:0xcfcac0,6:0xdfe4f5,7:0xf4f7fb,8:0xd49a7a,9:0xfafafa,10:0xf6ead0,11:0xc9c2b6}[W]||0xffe6bb;
 await Promise.all(MONS3.map(m=>fetch('./models/'+m.sp+'.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)monBytes[m.sp]=b}).catch(()=>{})));
""" + UMG[0] + LEB[0])
# Der Modell-Lader kann auch unbewegte Gebäude an eine beliebige Stelle setzen
rep("function makeResearcher(buffer){", "function makeResearcher(buffer,parent,scale=1.216){")
rep(" let speed=0;\n return function animateCharacter(dt,walking,time){\n   speed+=((walking?1:0)-speed)*(1-Math.exp(-dt*17));\n   actions[0].setEffectiveWeight(1-speed); actions[1].setEffectiveWeight(speed);\n",
    " let speed=0,mode=0;const weights=actions.map(()=>0);\n return function animateCharacter(dt,walking,time){\n   if(actions.length>=3){ // Ruhe + Gesten: walking ist 0, 1 oder 2, bei Leuten auch 3 (Gehen) oder 4 (Sitzen)\n     const gesture=actions[Number(walking)]?Number(walking):0;\n     if(gesture!==mode&&gesture)actions[gesture].reset().play();\n     mode=gesture;\n     const k=1-Math.exp(-Math.max(0,dt)*9);let rest=1; // das erste Bild kann eine negative Zeit melden\n     for(let i=1;i<actions.length;i++){weights[i]+=((mode===i?1:0)-weights[i])*k;actions[i].setEffectiveWeight(weights[i]);rest-=weights[i]}\n     actions[0].setEffectiveWeight(Math.max(0,rest));\n   }else if(actions.length){\n   speed+=((walking?1:0)-speed)*(1-Math.exp(-dt*17));\n   actions[0].setEffectiveWeight(1-speed); actions[1].setEffectiveWeight(speed);\n   }\n")
# Bewohner grüßen, wenn man näher kommt, und erklären, solange man bei ihnen steht
rep("animateResearcher(dt,!!len,elapsed);", "animateResearcher(dt,!!len,elapsed);for(const f of figs){if(f.a.gone)continue;const d=dist(f.a);if(d>=38)continue;if(f.mon){f.play(dt,d<3?2:d<7?1:0,elapsed);continue}const within=!f.a.pose&&d<5.4;if(within&&!f.near)f.greet=2.3;f.near=within;f.play(dt,f.a.pose?f.a.pose:f.greet>0?1:within?2:0,elapsed);f.greet=Math.max(0,f.greet-dt)}")
rep("const root=nodes[0];hero.add(root);\n root.scale.setScalar(1.216);", "const root=nodes[0];(parent||hero).add(root);\n root.scale.setScalar(scale);")
rep("const actions=gltf.animations.map(", "const actions=(gltf.animations||[]).map(")

# ---------- Gelände aus der 2D-Karte ----------
cut("// ================= Salzhafen =================", "// Der Boden besteht aus Kacheln", r"""// ================= Allgemeine Welt aus der Karte des 2D-Spiels =================
// Eine Kachel der 2D-Karte ist 1,5 Einheiten breit. Farben stammen aus den Kachelbildern des 2D-Spiels.
// Hat die Welt eine eigene 3D-Karte (karten.js), gilt diese; t/dt sind dann die Felder im 2D-Spiel.
""" + open(os.path.join(R, '3d', 'karten.js'), encoding='utf8').read() + r"""
const MAP0=B.map(),MAP=KARTEN[W]?KARTEN[W](MAP0):MAP0,MW=MAP.MW,MH=MAP.MH,TS=1.5;
const to2D=MAP.to2D||((i,j)=>[i,j]),T2=o=>o.t||[o.x,o.y],DT=b=>b.dt||[b.door.x,b.door.y];
const WX=t=>(t+.5-MW/2)*TS,WZ=t=>(t+.5-MH/2)*TS,BX=MW*TS/2,BZ=MH*TS/2;
const TXI=x=>Math.floor(x/TS+MW/2),TZI=z=>Math.floor(z/TS+MH/2);
const tile=(i,j)=>i<0||j<0||i>=MW||j>=MH?'T':MAP.M[j][i];
const WALKS=new Set(MAP.walk),ENCS=new Set(MAP.enc),colCache={};
function tileRGB(ch){if(!(ch in colCache)){let c=(MAP.col&&MAP.col[ch])||B.tileColor(ch)||B.tileColor('.')||[108,194,74],f=Math.min(1,205/Math.max(...c));colCache[ch]=c.map(v=>v*f)}return colCache[ch]}
const rgbInt=([r,g,b])=>(r<<16)|(g<<8)|(b|0),hexInt=s=>parseInt(String(s).slice(1),16);
const blocked=ch=>!WALKS.has(ch)&&ch!=='B'&&ch!=='T';
const isWater=ch=>{let [r,g,b]=tileRGB(ch);return blocked(ch)&&b>r*1.25&&b>g*1.02};
const cr=new Float32Array(MW*MH),cg=new Float32Array(MW*MH),cb=new Float32Array(MW*MH),wet=new Float32Array(MW*MH),walkG=new Uint8Array(MW*MH);
for(let j=0;j<MH;j++)for(let i=0;i<MW;i++){
 let ch=tile(i,j),[r,g,b]=tileRGB(ch==='B'?'.':ch),k=j*MW+i;
 cr[k]=r;cg[k]=g;cb[k]=b;wet[k]=isWater(ch)?1:0;walkG[k]=WALKS.has(ch)?1:0}
function samp(a,x,z){
 let u=x/TS+MW/2-.5,v=z/TS+MH/2-.5,i=Math.floor(u),j=Math.floor(v),f=u-i,g=v-j;
 const at=(i,j)=>a[Math.max(0,Math.min(MH-1,j))*MW+Math.max(0,Math.min(MW-1,i))];
 return mix(mix(at(i,j),at(i+1,j),f),mix(at(i,j+1),at(i+1,j+1),f),g)}
const snowAt=()=>0;
// Farbstimmung je Welt: Laubfarben, Bodentönung (Farbe, Stärke), Anteil Nadelbäume, verschneit
const THEMES={3:[null,0xffe9a8,.1,.3,0],4:[[0x8a2f1c,0xc8552a,0xe8902a,0xf2c14a],0xd9783a,.28,.2,0],5:[[0x4d5b4a,0x6f7f5a,0x8f9a6a,0xa9b089],0x9a9aa3,.4,.7,0],6:[[0x2a6f7a,0x3fa7a0,0x7ad1c0,0xb5f0d8],0x8a7fe0,.22,.3,0],7:[[0x9fd0f5,0xcfe6ff,0xffffff,0xb7dcf7],0xe6f2ff,.55,.8,1],8:[[0x8a7a1c,0xb8a52a,0xe0c93a,0xf2e27a],0xf0d24a,.2,.3,0],9:[[0xb73366,0xe04480,0xff85ad,0xffb5cc],0xcfe4ff,.3,.2,0],10:[[0x6f8f24,0xa9c62d,0xd9e24a,0x5c9a2c],0xc8e05a,.2,.2,0],11:[[0x0f4a2a,0x1f6b34,0x3f8a3c,0x6fa84a],0x4a5a3a,.25,.5,0]};
const TH=THEMES[W];
function H(x,z){
 let y=.42+.5*(fb(x*.07+3.1,z*.07+7.7)-.5)+.12*(fb(x*.31,z*.29)-.5);
 y=mix(y,-1,smooth(samp(wet,x,z)*1.7-.35));
 let out=Math.max(Math.abs(x)-BX,Math.abs(z)-BZ);
 if(out>0)y+=smooth(out/9)*(2.2+4.5*fb(x*.11+2,z*.11))+.06*out;
 return y}
function ground(x,z){const f=MAP.floorAt&&MAP.floorAt(x,z);return f!=null?f:Math.max(-.25,H(x,z))}
function landColor(x,z,y){
 if(BODEN_AN)return bodenGrund(x,z,y);
 let n=fb(x*.78,z*.82),c=(samp(cr,x,z)<<16)|(samp(cg,x,z)<<8)|(samp(cb,x,z)|0);
 c=tint(tone(c,.8+.36*n),TH[1],TH[2]*(.6+.6*n));
 c=tint(c,0x2c7c96,smooth(-y*1.3-.1));
 let out=Math.max(Math.abs(x)-BX,Math.abs(z)-BZ);
 if(out>0){c=tint(c,tint(0x2f6b3c,0x4f8a3a,n),.8*smooth(out/5));c=tint(c,0x8a8794,smooth((y-6.3)/2.5))}
 return tone(c,.86+.2*hash(Math.round(x*7.3),Math.round(z*7.3)))}
""" + UMG[1] + LEB[1])
rep("for(let cz=-36;cz<36;cz+=12)for(let cx=-48;cx<48;cx+=12){", "const GX=Math.ceil((BX+15)/12)*12,GZ=Math.ceil((BZ+15)/12)*12;\nfor(let cz=-GZ;cz<GZ;cz+=12)for(let cx=-GX;cx<GX;cx+=12){")
rep("if(y<.02||wayD(x,z)<-.1||occupied(x,z)||Object.values(spots).some(([a,b])=>hypot(x-a,z-b)<1.3))continue;", "if(y<.02||occupied(x,z))continue;")

# ---------- Häuser, Bäume, Felsen, hohes Gras ----------
cut("// ---------- Hafenort ----------", "bake();", r"""// ---------- Landschaft aus der Karte ----------
const ROOFS=[0xc8453a,0x3f7fbf,0xf05528,0x4f9a5b,0x8e5bd9,0xd9a300],labs=[];
MAP.B.forEach((b,k)=>{
 let x=WX(b.x+(b.w-1)/2),z=WZ(b.y+(b.h-1)/2)-.15;
 let w=b.w*TS-.6,d=Math.max(2.4,b.h*TS-1.5);
 if(bauBytes.has(b.id)){
  try{
   const geb=new T.Group();
   makeResearcher(bauBytes.get(b.id),geb,1);
   geb.position.set(x,H(x,z)+.05,z);
   weltBauten.push(geb);
   obstacles.push([x-w*.24,z,d*.56],[x+w*.24,z,d*.56]);
   return;
  }catch(err){console.warn('Standardhaus für '+b.id,err)}
 }
 if(b.id===LAB_ID&&labBytes){labs.push([x,H(x,z)+.05,z]);obstacles.push([x-w*.24,z,d*.56],[x+w*.24,z,d*.56]);return}
 house(x,z,H(x,z)+.05,b.roof?hexInt(b.roof):ROOFS[(k+W)%6],cream,w,d,!!TH[4])});
for(let s of MAP.SG)umgSchild(WX(s.x),WZ(s.y))||signpost(WX(s.x),WZ(s.y));
for(let j=0;j<MH;j++)for(let i=0;i<MW;i++){
 let ch=tile(i,j),x=WX(i),z=WZ(j);
 if(ch==='T'){
  let edge=false;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++)if(tile(i+u,j+v)!=='T')edge=true;
  if(!edge&&hash(i*3+1,j*7+2)>.3)continue;
  let [r,g,b]=tileRGB('T'),X=x+rand()*.4-.2,Z=z+rand()*.4-.2;
  if(umgBaum(X,Z,i,j)){if(edge&&hash(i*11,j*17)<.3)umgBusch(X+(hash(i,j)-.5)*.9,Z+(hash(j,i)-.5)*.9,i,j)}
  else if(TH[4]||hash(i+5,j+9)<TH[3])pine(X,Z,1.7+rand()*.6,!!TH[4]);else tree2(X,Z,1.25+rand()*.5,TH[0]||foliage,4,3,6)}
 else if(blocked(ch)&&!wet[j*MW+i]){
  let c=rgbInt(tileRGB(ch));obstacles.push([x,z,.6]);
  if(!umgFels(x,z,i,j))stone(S,tone(c,.9),x+rand()*.3-.15,H(x,z)+.22,z+rand()*.3-.15,.5+rand()*.2,.4+rand()*.3,.5+rand()*.2)}
 else if(ENCS.has(ch)){let c=rgbInt(tileRGB(ch));if(!umgGras(x,z,c))tuft(x-.7,x+.7,z-.7,z+.7,3,.5,[tone(c,.75),c,tone(c,1.2),tone(c,.9)],.08,9)}
 else if(ch==='f'){if(!umgBlumen(x,z))for(let k=0;k<3;k++)flower(x+rand()-.5,z+rand()-.5,bloom[(i+j+k)%5],.25+rand()*.1)}}
""")
rep(" let x=(u-.5)*132,z=8.5+v*64;\n return [x,-.184,z,tint(0x2ad9e2,0x0a5fa0,sat((z-12.5)/16))]}));", " let x=(u-.5)*(2*BX+30),z=(v-.5)*(2*BZ+30);\n return [x,-.184,z,0x2ab4d2]}));")
cut("const air=group(S,11,8.52,-16);", "function face(g,y,z,s)", r"""for(let i=0;i<40;i++){let x=(rand()*2-1)*BX,z=(rand()*2-1)*BZ;sparkle(x,ground(x,z)+.45+rand()*2.2,z,0xffed92,.006+rand()*.015)}
function animateWorld(t){
 wave(t);
 for(let [o,r,b] of glimmers){
  let q=Math.pow(Math.max(0,cos(t*3+b)),5)*r;
  o.visible=q>.001;o.scale.setScalar(q);o.position.y+=.001*sin(t+b)}}
""")
rep("const hero=group(S,17.6,0,5.25);", "const HS=MAP.start?MAP.start():[B.S().x,B.S().y],hero=group(S,WX(HS[0]),0,WZ(HS[1]));")
rep("const animateResearcher=makeResearcher(modelBytes);", "const animateResearcher=makeResearcher(modelBytes);\nfor(let [x,y,z] of labs)makeResearcher(labBytes,group(S,x,y,z),1);\nfor(const geb of weltBauten)S.add(geb);")

# ---------- Leute, Schilder, Türen, Foto-Orte, Truhen ----------
cut("const MONS={salzling:", "let target=null,near=null", "")
rep("for(let id in spots)placeMon(id,...spots[id],.82,id==='sandkrab'?.08:id==='salzling'?.03:0);\n", "")
cut("placeNpc('hanne','Hafenmeisterin Hanne'", "const heroShadow=", r"""const hx=c=>c?hexInt(c):undefined;
for(let n of MAP.N){
 let x=WX(n.x),z=WZ(n.y),g=group(S,x,ground(x,z),z),p=B.pal(n.pal);
 let bytes=astra[/^bus\d/.test(n.id)?'bodo_hafen':n.id],play;
 if(bytes){const m=new T.Group();m.scale.setScalar(1.075);g.add(m);play=makeResearcher(bytes,m)}
 else{person(g,{skin:hx(p.skin),top:hx(p.coat),legs:hx(p.pants),hair:hx(p.hair)});
 if(p.hat)cyl(g,hx(p.hat),0,1.76,0,.25,.12,.95,12)}
 g.rotation.y=DIR[n.dir]||0;obstacles.push([x,z,.42]);drop(blob(.95,.7),x,z);
 const a=actor('npc',n.id,n.name,x,z,{g,dir:DIR[n.dir]||0,top:2.45,label:n.name.split(' ').pop(),tx:T2(n)[0],ty:T2(n)[1]});if(play)figs.push({a,play,greet:0})}
MAP.SG.forEach((s,i)=>actor('sign','s'+i,'Schild',WX(s.x),WZ(s.y),{top:1.75,see:9,reach:1.9,label:'Schild',tx:T2(s)[0],ty:T2(s)[1]}));
const DN={baeckerei:'Bäckerei',buergerforum:'Bürgerforum',gaertnerei:'Gärtnerei',hoehle:'Höhle',huette:'Hütte',huettenlabor:'Hüttenlabor',molekuellabor:'Moleküllabor',muehle:'Mühle',pruefstand:'Prüfstand',pruefstelle:'Prüfstelle',saeurelabor:'Säurelabor',sanitaetsstation:'Sanitätsstation',home:'Zuhause',lab:'Labor',oma:'Omas Haus',hof:'Bernds Hof',wetter:'Wetterstation',verbraucher:'Verbraucherberatung',batterie:'Batteriewerkstatt',beratung:'Energieberatung',feuerwerk:'Feuerwerksfabrik',fischer:'Fischerhaus'};
for(let b of MAP.B)actor('door','d_'+b.id,DN[b.id]||b.id[0].toUpperCase()+b.id.slice(1),WX(b.door.x),WZ(b.door.y)+.55,{top:2.6,see:12,reach:2.3,label:'Tür',tx:DT(b)[0],ty:DT(b)[1]});
for(let q of MAP.hots){
 let x=WX(q.x),z=WZ(q.y),g=group(S,x,0,z);box(g,0x2a2f4a,0,0,0,.36,.26,.2);orb(g,0x8fd6ff,0,0,.12,.09);box(g,0xffd23f,.1,.16,0,.1,.06,.1);
 obstacles.push([x,z,.4]);actor('hot',q.id,'Foto-Ort',x,z,{g,top:1.2,see:11,label:'Foto',tx:T2(q)[0],ty:T2(q)[1]})}
for(let c of MAP.chests){
 if(B.chestOpen(c.i))continue;
 let x=WX(c.x),z=WZ(c.y),g=group(S,x,0,z);box(g,0x8a5a2b,0,0,0,.46,.34,.34);box(g,0xffd23f,0,.02,.18,.1,.12,.03);box(g,0x6b4630,0,.18,0,.5,.06,.38);
 actor('chest','c'+c.i,'Truhe',x,z,{g,top:1.1,see:10,reach:1.9,ci:c.i})}
// Alltagsorte (nur Welten mit eigener 3D-Karte): Gegenstand ansehen, Frage beantworten, sammeln. Stand im Speicher „stoffmon3d-alltag“.
const AK='stoffmon3d-alltag',ALL=MAP.alltag||[];
const altAll=()=>{let o=null;try{o=JSON.parse(localStorage.getItem(AK))}catch(e){}return o&&typeof o==='object'?o:{}};
const altW=()=>altAll()['w'+W]||{};
const altPts=()=>{const w=altW();return Object.keys(w).reduce((s,k)=>s+(+w[k]||0),0)};
function altSave(id,p){const o=altAll(),w=o['w'+W]||(o['w'+W]={});w[id]=p;try{localStorage.setItem(AK,JSON.stringify(o))}catch(e){}}
for(const it of ALL){
 const x=WX(it.x),z=WZ(it.y),y=ground(x,z)+it.h;
 const mk=live(S,glowBall,0xffd23f,x,y+1.15,z,.1,.1,.1,true),ph=hash(it.x*7|0,it.y*7|0)*TAU;
 const a=actor('alltag',it.id,it.n,x,z,{top:it.h+1.55,see:9,reach:2.2,label:'Ansehen',it,mk});
 movers.push(t=>{mk.visible=!a.found;mk.position.y=y+1.15+.12*sin(t*2.2+ph);mk.scale.setScalar(.1+.02*sin(t*4.4+ph))})}
const esc3=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function altOpen(a){
 const it=a.it,got=altW()[it.id];
 if(got){show('✓ '+esc3(it.n),'<p><b>Gesammelt</b> ('+got+' Punkte) · '+esc3(it.ort)+'</p><p>'+esc3(it.why)+'</p>',[['Schließen',closePanel]]);return}
 const ord=[0,1,2].sort(()=>Math.random()-.5);
 show(esc3(it.n),'<p class="alt-ort">'+esc3(it.ort)+'</p><p>'+esc3(it.text)+'</p><p><b>'+esc3(it.q)+'</b></p>',ord.map(k=>[it.a[k],()=>altAnswer(a,k)]))}
// Futterbeutel nach Art einer Urne ohne Zurücklegen: 12 Kugeln, davon 4 Treffer (also im Schnitt 25 %).
// Jeder Fund zieht eine Kugel, gezogene Kugeln bleiben draußen. Ist die Urne leer, wird sie neu gefüllt.
// Die Urne gilt je Welt und ist im Spiel nicht zu sehen.
function altDraw(){const o=altAll();let u=o['u'+W];if(!Array.isArray(u)||!(u[0]>0))u=[12,4];
 const hit=Math.random()*u[0]<u[1];u=[u[0]-1,u[1]-(hit?1:0)];if(u[0]<=0)u=[12,4];o['u'+W]=u;try{localStorage.setItem(AK,JSON.stringify(o))}catch(e){}return hit}
function altAnswer(a,k){
 const it=a.it;
 if(k!==0){a.tries=(a.tries||0)+1;show('Nicht ganz',"<p>Das stimmt leider nicht. Lies dir die Frage noch einmal genau durch. Tipp: "+esc3(MAP.tip||'Denk an Säuren, Basen und den pH-Wert.')+"</p><p>Wenn du's jetzt richtig hast, gibt es noch 5 Punkte.</p>",[['Noch einmal',()=>altOpen(a)],['Später',closePanel]]);return}
 const p=a.tries?5:10;altSave(it.id,p);a.found=true;lebFx('glitzer',a.x,a.y+1,a.z);
 const n=Object.keys(altW()).length;let extra='';
 if(altDraw()){B.gift(1);extra='<p><b>Glück gehabt: 1 Futterbeutel!</b></p>'}
 if(n===ALL.length){B.gift(1);extra+='<p><b>Bonus: 1 Futterbeutel!</b> Du hast alle Alltagsgegenstände dieser Welt gefunden. Stark!</p>'}
 show('Richtig! +'+p+' Punkte','<p>'+esc3(it.why)+'</p><p>'+esc3(it.n)+' ist jetzt in deinen Funden ('+n+' von '+ALL.length+', '+altPts()+' Punkte).</p>'+extra,[['Weiter',closePanel],['Alle Funde',altList]]);refresh()}
function altList(){
 const w=altW(),n=Object.keys(w).length;
 show('Alltagsfunde','<p>Hier findest du '+esc3(MAP.topic||'Säuren, Basen und den pH-Wert')+' im Alltag. Goldene Kugeln zeigen, wo noch etwas zu entdecken ist. Manchmal gibt es dafür auch einen Futterbeutel.</p><p><b>'+n+' von '+ALL.length+' gefunden · '+altPts()+' Punkte</b></p><ul class="altlist">'+
  ALL.map(it=>w[it.id]?'<li>✓ <b>'+esc3(it.n)+'</b> · '+esc3(it.ort)+' · '+w[it.id]+' P.</li>':'<li>★ <i>noch nicht gefunden</i> · '+esc3(it.ort)+'</li>').join('')+'</ul>',[['Schließen',closePanel]])}
for(const a of actors)if(a.kind==='alltag')a.found=!!altW()[a.id];
if(ALL.length){$('fundbtn').hidden=false;$('fundbtn').onclick=altList}
// Stoffmon: wilde Arten stehen verteilt in ihrem hohen Gras, seltene beim Labor (nur sichtbar, solange sie im Team sind)
const placeMon3=(m,x,z,rot,rare)=>{
 const g=group(S,x,ground(x,z),z);g.scale.setScalar(.82);g.rotation.y=rot;const play=makeResearcher(monBytes[m.sp],g);
 obstacles.push([x,z,.4]);const sh=blob(.98,.77);drop(sh,x,z);
 const a=actor('mon',m.sp,m.n,x,z,{g,sh,s:.82,lift:0,top:1.05,see:15,reach:2.2,label:'Ansehen',m,rare});figs.push({a,play,mon:true,evo:m.evo});return a};
{const ENCT=B.encSp(),done={};
 for(const ch in ENCT){
  let tiles=[];for(let j=0;j<MH;j++)for(let i=0;i<MW;i++)if(tile(i,j)===ch&&walkG[j*MW+i]===1)tiles.push([i,j]);
  const inner=tiles.filter(([i,j])=>{let n=0;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++)if(tile(i+u,j+v)===ch)n++;return n===9});
  if(inner.length>=ENCT[ch].length)tiles=inner; // nicht an den Rand des Grases, damit Wege frei bleiben
  const picked=[];
  for(const [sp] of ENCT[ch]){
   const m=MONS3.find(m=>m.sp===sp);if(!m||!monBytes[sp]||done[sp]||!tiles.length)continue;done[sp]=1;
   let best=tiles[0],bd=-1;
   for(const t of tiles){const d=picked.length?Math.min(...picked.map(p=>hypot(p[0]-t[0],p[1]-t[1]))):-hypot(t[0]-MW/2,t[1]-MH/2);if(d>bd){bd=d;best=t}}
   picked.push(best);placeMon3(m,WX(best[0]),WZ(best[1]),hash(best[0],best[1])*2-1,false)}}
 const lab=MAP.B.find(b=>b.id===LAB_ID);let k=0;
 if(lab)for(const m of MONS3){
  if(done[m.sp]||!monBytes[m.sp])continue;
  const side=k%2?1:-1,row=k>>1;k++;
  placeMon3(m,WX(lab.door.x)+side*(1.9+row*1.3),WZ(lab.door.y)+1.1+row*.4,0,true)}}
""")

# Weiterentwicklung ab Teamstufe 3 (Modelle von Astra): dieselbe Wechselroutine wie in Salzhafen
with open(os.path.join(R, '3d', 'salzhafen.html'), encoding='utf8') as source:
    forms = source.read().split('// BEGINN STUFE 3')[1].split('// ENDE STUFE 3')[0].split('\n', 1)[1]
# ---------- Spielablauf ----------
cut("// ---------- Spielablauf ----------", "$('use').onclick=action;", r"""// ---------- Spielablauf: Inhalte kommen aus dem 2D-Spiel ----------
""" + forms + r"""
function refresh(){
 syncMonForms(B.S().team);
 let mk=B.marks(),nx=B.next();
 for(let a of actors)if(a.kind==='mon'&&a.rare){a.gone=!B.inTeam(a.id);a.g.visible=a.sh.visible=!a.gone;a.tag.hidden=a.gone}
 for(let a of actors){
  let q=a.kind!=='chest'&&a.kind!=='hot'&&mk.some(m=>m.x===a.tx&&m.y===a.ty);
  a.tag.innerHTML='<i>'+(q?'◆':a.kind==='alltag'?(a.found?'✓':'★'):a.kind==='sign'||a.kind==='door'?'▪':'•')+'</i> '+a.name;a.tag.classList.toggle('quest',q);a.tag.classList.toggle('alltag',a.kind==='alltag'&&!a.found);a.see=q?400:a.see0||(a.see0=a.see)}
 // Kurze Zeile unten: nur der nächste Auftrag. Antippen zeigt alles (Fortschritt, Futterbeutel, Alltagsfunde)
 {const h=$('hint');h.dataset.voll=B.hud()+' · Futterbeutel '+B.beutel()+(ALL.length?' · Alltagsfunde '+Object.keys(altW()).length+'/'+ALL.length:'')+(nx?' · Auftrag: '+nx:'');
  h.dataset.kurz=nx?'◆ '+nx:B.hud();h.textContent=h.classList.contains('voll')?h.dataset.voll:h.dataset.kurz;
  if(!h.onclick){h.style.pointerEvents='auto';h.style.cursor='pointer';h.title='Antippen: alles anzeigen';h.onclick=()=>{h.classList.toggle('voll');h.textContent=h.classList.contains('voll')?h.dataset.voll:h.dataset.kurz}}}
 let l=B.labLabel();$('labbtn').hidden=!l;if(l)$('labbtn').textContent=l}
function stop(){keys={};target=null;joy=[0,0];drag=null;$('stick').style.transform=''}
function show(title,body,actions=[]){stop();let p=$('panel');p.innerHTML='<h2>'+title+'</h2>'+body;for(let [label,fn] of actions){let b=document.createElement('button');b.textContent=label;b.onclick=fn;p.append(b)}if(!$('modal').open)$('modal').showModal()}
const closePanel=()=>$('modal').close();$('close').onclick=closePanel;
$('help').onclick=()=>show(WORLD_NAMES[W],'<p>Laufe mit dem Steuerkreis, WASD oder den Pfeiltasten. Ziehe über die Landschaft, um dich umzusehen. Mit zwei Fingern oder dem Mausrad zoomst du. ◎ richtet die Kamera aus.</p><p>Tippe auf einen Namen, um hinzulaufen. Mit E oder der Taste unten rechts sprichst du Leute an, liest Schilder und gehst durch Türen. Im hohen Gras tauchen wilde Stoffmon auf.</p><p>Unter „Menü“ findest du Team, Aufträge, Abzeichen und die Abgabe. Dein Spielstand wird in diesem Browser gespeichert.</p>',[['Los geht’s',closePanel]]);
$('menubtn').onclick=()=>{stop();B.menu()};$('labbtn').onclick=()=>{stop();B.lab()};
function meet(a){stop();if(a.kind==='mon')return monInfo(a);if(a.kind==='alltag')return altOpen(a);if(a.kind==='chest')B.chest(a.ci);else B.interact(a.tx,a.ty)}
function monInfo(a){const m=a.m,t=B.inTeam(m.sp);show(a.name,'<p><b>Typ:</b> '+m.typ+(m.rare?' · <b>'+m.rare+'</b>':'')+'</p><p>'+(a.rare?a.name+' gehört zu deinem Team und wartet hier beim Labor auf dich.':(m.hab?'Lebensraum: '+m.hab+'. ':'')+(t?'Es ist schon in deinem Team.':'Wenn du durch das hohe Gras läufst, kann es dir begegnen.'))+'</p>',[['Schließen',closePanel]])} // Truhen öffnen sich schon aus der Nähe, nicht erst genau auf dem Feld
function go(a){target=a;aim=true;route(a)}
function action(){if(near)meet(near)}
// Stufen der Stoffmon zurück in den Kolbenhausen-Spielstand schreiben (nur Arten, die es dort gibt)
function syncBack(){
 try{const K='stoffmon3d-kolbenhausen',o=JSON.parse(localStorage.getItem(K));if(!o||!o.lab||!o.lab.team)return;
  for(let m of B.S().team){let t=o.lab.team.find(t=>t.sp===m.sp);if(t&&m.lvl>t.lvl)t.lvl=m.lvl}
  localStorage.setItem(K,JSON.stringify(o))}catch(e){}}
B.onTravel=w=>{syncBack();if(MAP.leave)MAP.leave();location.href=w===1?'./kolbenhausen.html':w===2?'./salzhafen.html':'./welt.html?w='+w};
let shown=0,wasBusy=null,lastTile=[TXI(hero.position.x),TZI(hero.position.z)];

""")
rep("window.onkeydown=e=>{if($('modal').open)return;", "window.onkeydown=e=>{if(B.busy()){if(['e','enter',' '].includes(e.key.toLowerCase())&&!e.repeat)B.a();return}if($('modal').open)return;")
rep("function valid(x,z){return Math.abs(x)<BX&&z>-BZ&&(z<9||onPier(x,z)||H(x,z)>-.1)&&!obstacles.some(([a,b,r])=>hypot(x-a,z-b)<r)}",
    "function valid(x,z){let i=TXI(x),j=TZI(z);return i>=0&&j>=0&&i<MW&&j<MH&&walkG[j*MW+i]===1&&!obstacles.some(([a,b,r])=>r<1.6&&hypot(x-a,z-b)<r)}")
rep("window.K={steer2,field,cells,GW,pos,valid,actors,H,obstacles,biome,wayD,onPier,ground,landColor,go,meet,", "window.K={view:(a,b,c)=>{yaw=a;if(b!=null)pitch=b;if(c!=null)zoom=c},MAP,altW,B,WX,WZ,TXI,TZI,steer2,field,cells,GW,pos,valid,actors,H,obstacles,ground,landColor,go,meet,")
rep("if($('modal').open){requestAnimationFrame(frame);return}", r"""let bz=B.busy();
if(bz!==wasBusy){wasBusy=bz;core.style.pointerEvents=bz?'auto':'none';if(bz)stop();else{window.focus();refresh();syncBack()}}
if(labRaum(bz,dt)){requestAnimationFrame(frame);return}
if((bz||$('modal').open)&&shown>2){requestAnimationFrame(frame);return}
shown++;""")
rep("pos.y=ground(pos.x,pos.z);drop(heroShadow,pos.x,pos.z);", "pos.y=ground(pos.x,pos.z);drop(heroShadow,pos.x,pos.z);\n{let ti=TXI(pos.x),tj=TZI(pos.z);if(ti!==lastTile[0]||tj!==lastTile[1]){lastTile=[ti,tj];B.step(...to2D(ti,tj));if(MAP.keep)MAP.keep(ti,tj)}}")
rep(" if(!a.done&&d<a.reach&&d<best){best=d;near=a}", " if(a.kind==='chest'&&B.chestOpen(a.ci)){a.gone=true;a.g.visible=false;a.tag.hidden=true;return}\n if(d<a.reach&&d<best){best=d;near=a}")
rep("let label=near?near.label:'Suchen';", "let label=near?near.label:'–';")
# Kamera rückt näher an den Forscher, statt hinter ihm im Wald (Kacheln „T“) zu stehen
rep("let cx=pos.x+sin(yaw)*radius,cz=pos.z+cos(yaw)*radius,focus=pos.y+1.342;", "for(let k=0;k<14&&radius>1.6;k++){const qx=pos.x+sin(yaw)*radius,qz=pos.z+cos(yaw)*radius;if(![[0,0],[.8,0],[-.8,0],[0,.8],[0,-.8]].some(([u,v])=>tile(TXI(qx+u),TZI(qz+v))==='T'))break;radius-=.25}\nlet cx=pos.x+sin(yaw)*radius,cz=pos.z+cos(yaw)*radius,focus=pos.y+1.342;")
# Beim Start schaut die Kamera vom Forscher aus zum Wahrzeichen auf dem Marktplatz (nicht in den Wald)
rep("let yaw=Math.PI/2,pitch=.102,zoom=3.03,aim=false;", "let yaw=Math.atan2(hero.position.x-PX,hero.position.z-PZ),pitch=.2,zoom=4,aim=false;")

# Laborraum (3d/labor_raum.js): bei offenem Laborfenster steht man drinnen im Labor statt vor dem Haus
rep("let shown=0,wasBusy=null,", open(os.path.join(R, '3d', 'labor_raum.js'), encoding='utf8').read() + "let shown=0,wasBusy=null,")

# ---------- Gepräge je Welt: Himmel, Dunst, Hauswände, Wahrzeichen, Kulisse, Kleinkram ----------
# Die Karten der Welten 3 bis 11 haben im 2D-Spiel fast denselben Grundriss; das Aussehen kommt deshalb von hier.
rep("S.background=new T.Color(0xa2e1ff);", "S.background=new T.Color(SKY[3]);")
rep("S.fog=new T.Fog(0xafdeff,13,56);", "S.fog=new T.Fog(SKY[3],13,80);")
rep("vec3 fogColor=vec3(.62,.79,1.);", "vec3 fogColor=vec3(${(SKY[3]>>16)/255},${(SKY[3]>>8&255)/255},${(SKY[3]&255)/255});")
rep("max(d-8.,0.)*.028", "max(d-8.,0.)*.021")  # etwas weniger Dunst, damit die Kulisse am Horizont zu sehen ist
rep("let toneSky=tint(0xffefd4,0x67c7ff,smooth((y+.05)/.29));", "let toneSky=tint(SKY[0],SKY[1],smooth((y+.05)/.29));")
rep("toneSky=tint(toneSky,0x2340bd,smooth((y-.08)/.51));", "toneSky=tint(toneSky,SKY[2],smooth((y-.08)/.51));")
rep("b.roof?hexInt(b.roof):ROOFS[(k+W)%6],cream,w,d,!!TH[4])", "b.roof?hexInt(b.roof):ROOFS[(k+W)%6],WALL,w,d,!!TH[4])")
rep("let o=new T.Mesh(geo,key==='sky'?inkSky:painted);o.userData.fixed=true;o.userData.skyPaint=key==='sky';S.add(o);", "let o=new T.Mesh(geo,key==='sky'?inkSky:painted);o.userData.fixed=true;o.userData.skyPaint=key==='sky';S.add(o);if(key!=='sky')bodenSplit(o,g);")
rep("const waterInfo=brook.geometry.attributes;", "const waterInfo=brook.geometry.attributes;wasserBild(brook);")
rep("\nbake();\n", "\n" + open(os.path.join(R, '3d', 'welt_gepraege.js')).read() + "bake();\n")
rep("function animateWorld(t){\n wave(t);", "function animateWorld(t){\n wave(t);windTakt(t);for(const f of movers)f(t);")

# ---------- Leute gehen umher und setzen sich auf Bänke (leute.js, auch in Kolbenhausen und Salzhafen) ----------
rep("function valid(x,z){let i=TXI(x)", open(os.path.join(R, '3d', 'leute.js'), encoding='utf8').read() + "function valid(x,z){let i=TXI(x)")
rep("\nnear=null;let best=", "\nleuteSchritt(dt);near=null;let best=")
rep("else if(a.kind==='npc'){let w=(", "else if(a.kind==='npc'){let w=(a.blick!=null?a.blick:")

# ---------- Wegsuche: nicht an Hauskanten hängen bleiben ----------
# Rasterpunkte lagen genau auf Kachelgrenzen; die Figur rutschte um Bruchteile in die Wand und trat auf der Stelle.
rep("cells[j*GW+i]=valid(i*GS-BX,j*GS-BZ)?1:0;", "{let x=i*GS-BX,z=j*GS-BZ,c=.2;cells[j*GW+i]=valid(x,z)&&valid(x-c,z)&&valid(x+c,z)&&valid(x,z-c)&&valid(x,z+c)?1:0}")
rep("else if(valid(X,pos.z)&&dx)pos.x=X;else if(valid(pos.x,Z)&&dz)pos.z=Z;else continue;", "else if(valid(X,pos.z)&&Math.abs(X-pos.x)>.002)pos.x=X;else if(valid(pos.x,Z)&&Math.abs(Z-pos.z)>.002)pos.z=Z;else continue;")
# ---------- Wegweiser: nur die Leute des nächsten Auftrags tragen die goldene Raute ----------
rep("{header{display:none}}\n</style>", "{header{display:none}}\n#tags button.quest{color:#ffe27a}#tags button.quest i{color:#ffd23f}#tags button:not(.quest) i{opacity:.55}#tags button.alltag i{color:#ffd23f;opacity:1}.alt-ort{margin:0;font-size:13px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;opacity:.7}.altlist{padding-left:4px;list-style:none;line-height:1.75;margin:0}.altlist li{font-weight:600}\n</style>")

open(os.path.join(R, '3d', 'welt.html'), 'w').write(h)
print('welt.html geschrieben:', len(h), 'Zeichen')
