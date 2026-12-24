// Regeln des Trennlabors: Stoffe, Gemische, Trennverfahren, Auftraege, Wuensche der Kuesten-Stoffmon.
// Der Teil zwischen WORTGLEICH und ENDE WORTGLEICH stammt unveraendert aus ../../salzhafen.html. "node bau/vergleich.mjs" prueft, dass beide gleich bleiben.
import {S,P,sichern,beutel,teamAdd} from './stand.js';
const O='#1d2340';
// WORTGLEICH
// Reinstoffe der Küste (eigene, einfache Eigenschaftsliste für das Trennen)
const K2 = {
  eisen:    { n: 'Eisenspäne', col: '#4a4f57', korn: 'fein', mag: 1 },
  schwefel: { n: 'Schwefel', col: '#f2d43a', korn: 'fein' },
  kies:     { n: 'Kies', col: '#9c8f80', korn: 'grob' },
  sand:     { n: 'Sand', col: '#e0c48a', korn: 'fein' },
  salz:     { n: 'Kochsalz', col: '#ffffff', korn: 'fein', loes: 1 },
  wasser:   { n: 'reines Wasser', col: '#8fd3ff', liq: 1, misch: 1 },
  oel:      { n: 'Speiseöl', col: '#f2c94c', liq: 1, misch: 0 }
};
const GTYP = {
  gemenge: { n: 'Gemenge', h: 'heterogen', d: 'Feste Stoffe sind miteinander vermischt. Man kann die Bestandteile oft mit bloßem Auge oder der Lupe erkennen.' },
  suspension: { n: 'Suspension', h: 'heterogen', d: 'Ein ungelöster Feststoff schwimmt in einer Flüssigkeit. Das Gemisch ist trüb, mit der Zeit setzt sich der Feststoff ab.' },
  emulsion: { n: 'Emulsion', h: 'heterogen', d: 'Zwei Flüssigkeiten, die sich nicht mischen, sind fein ineinander verteilt (Tröpfchen). Mit der Zeit bilden sich Schichten.' },
  loesung: { n: 'Lösung', h: 'homogen', d: 'Ein Stoff ist in einer Flüssigkeit gelöst. Die Lösung ist klar – man sieht den gelösten Stoff nicht mehr.' }
};
const GT_ORDER = ['gemenge', 'suspension', 'emulsion', 'loesung'];
const VERF = {
  sieben:      { n: 'Sieben', prop: 'korn', how: 'Grobe Teilchen bleiben im Sieb, feine fallen durch.' },
  magnet:      { n: 'Magnettrennung', prop: 'mag', how: 'Der Magnet zieht magnetische Stoffe heraus.' },
  loesen:      { n: 'In Wasser lösen', prop: 'loes', how: 'Lösliche Stoffe lösen sich, unlösliche bleiben fest.' },
  dekantieren: { n: 'Absetzen & Dekantieren', prop: 'dichte', how: 'Der schwerere Feststoff setzt sich ab, die Flüssigkeit wird vorsichtig abgegossen.' },
  filtrieren:  { n: 'Filtrieren', prop: 'korn', how: 'Feste Teilchen bleiben im Filter (Rückstand), Flüssigkeit und Gelöstes laufen durch (Filtrat).' },
  eindampfen:  { n: 'Eindampfen', prop: 'sdp', how: 'Die Flüssigkeit verdampft, der gelöste Feststoff bleibt zurück.' },
  destillieren:{ n: 'Destillieren', prop: 'sdp', how: 'Die Flüssigkeit verdampft, wird im Kühler wieder flüssig und aufgefangen (Destillat).' },
  scheiden:    { n: 'Scheidetrichter', prop: 'dichte', how: 'Zwei Flüssigkeiten, die sich nicht mischen, bilden Schichten. Die untere wird abgelassen.' }
};
const VERF_ORDER = ['sieben', 'magnet', 'loesen', 'dekantieren', 'filtrieren', 'eindampfen', 'destillieren', 'scheiden'];
const EIG = { korn: 'Korngröße (Teilchengröße)', mag: 'Magnetismus', loes: 'Löslichkeit', dichte: 'Dichte', sdp: 'Siedetemperatur' };
const EIG_ORDER = ['korn', 'mag', 'loes', 'dichte', 'sdp'];
const V_ICON = {
  sieben: `<path d="M3 9 h18 l-3 7 h-12z" fill="#c9a869" stroke="${O}" stroke-width="2"/><path d="M7 11 v4 M11 11 v4 M15 11 v4" stroke="${O}" stroke-width="1"/>`,
  magnet: `<path d="M7 4 V12 a5 5 0 0 0 10 0 V4" fill="none" stroke="${O}" stroke-width="6"/><path d="M7 5 V12 a5 5 0 0 0 10 0 V5" fill="none" stroke="#e23b3b" stroke-width="2.6"/>`,
  loesen: `<path d="M5 5 v14 h14 v-14" fill="#e8f6ff" stroke="${O}" stroke-width="2"/><path d="M6 12 h12 v6 h-12z" fill="#8fd3ff"/><path d="M15 3 l-4 13" stroke="${O}" stroke-width="2"/>`,
  dekantieren: `<path d="M3 8 l8 -3 l3 9 l-8 3z" fill="#e8f6ff" stroke="${O}" stroke-width="2"/><path d="M14 12 q4 2 4 8" fill="none" stroke="#8fd3ff" stroke-width="2.5"/>`,
  filtrieren: `<path d="M4 4 h16 l-6 9 v6 h-4 v-6z" fill="#fff" stroke="${O}" stroke-width="2"/><path d="M8 7 h8 l-4 5z" fill="#e0c48a"/>`,
  eindampfen: `<path d="M4 13 q8 7 16 0z" fill="#fff" stroke="${O}" stroke-width="2"/><path d="M8 9 q-2 -3 0 -6 M12 9 q-2 -3 0 -6 M16 9 q-2 -3 0 -6" fill="none" stroke="#8a99ad" stroke-width="1.6"/>`,
  destillieren: `<circle cx="7" cy="15" r="5" fill="#e8f6ff" stroke="${O}" stroke-width="2"/><path d="M10 11 l10 4 v5" fill="none" stroke="${O}" stroke-width="2"/><circle cx="20" cy="21" r="1.8" fill="#8fd3ff"/>`,
  scheiden: `<path d="M6 3 h12 q0 10 -5 13 v5 h-2 v-5 q-5 -3 -5 -13z" fill="#8fd3ff" stroke="${O}" stroke-width="2"/><path d="M6.5 4 h11 q0 3 -0.6 5 h-9.8 q-0.6 -2 -0.6 -5z" fill="#f2c94c"/>`
};
const C = (k, ph) => ({ k: k, ph: ph || (K2[k].liq ? 'flüssig' : 'fest') });
// Aufträge der Leute im Hafen
const MISS = [
  { id: 'm1', npc: 'finn', g: 'Eisen-Schwefel-Gemenge', typ: 'gemenge', comps: () => [C('eisen'), C('schwefel')], targets: ['schwefel'], gives: ['schwefel', 'eisen'],
    ask: ['Ahoi! Beim Sturm ist ein Sack Eisenspäne in meinen Schwefel gekippt.', 'Ich brauche den Schwefel wieder sauber. Kannst du das im Trennlabor trennen?'], thanks: 'Danke! Mit sauberem Schwefel kann ich weiterarbeiten.' },
  { id: 'm2', npc: 'kira', g: 'Kies-Sand-Gemenge', typ: 'gemenge', comps: () => [C('kies'), C('sand')], targets: ['sand'], gives: ['sand', 'kies'],
    ask: ['Ich baue eine Sandburg für das Hafenfest – aber im Sand sind lauter Kieselsteine!', 'Ich brauche feinen Sand ohne Kies.'], thanks: 'Perfekter Sand! Das wird die schönste Sandburg im Hafen.' },
  { id: 'm3', npc: 'lotte', g: 'Meerwasser', typ: 'loesung', comps: () => [C('wasser'), C('salz', 'gelöst')], targets: ['salz'], gives: ['salz'],
    ask: ['Ich koche Fischsuppe, aber das Salz ist ausgegangen.', 'Im Meerwasser ist doch Salz! Kannst du mir daraus Salz gewinnen?'], thanks: 'Hmm, lecker – mit echtem Meersalz!' },
  { id: 'm4', npc: 'jorge', g: 'Meerwasser', typ: 'loesung', comps: () => [C('wasser'), C('salz', 'gelöst')], targets: ['wasser'], gives: ['wasser'],
    ask: ['Mein Trinkwasser ist alle, und ich muss bald auslaufen.', 'Meerwasser kann man nicht trinken – viel zu salzig. Ich brauche reines Wasser daraus!'], thanks: 'Reines Wasser! Jetzt kann ich in See stechen.' },
  { id: 'm5', npc: 'ole', g: 'Öl-Wasser-Gemisch', typ: 'emulsion', comps: () => [C('wasser'), C('oel')], targets: ['oel'], gives: ['oel', 'wasser'],
    ask: ['Aus einem Boot ist Öl ins Hafenbecken gelaufen. Die Wellen haben alles durchgeschüttelt.', 'Hier ist ein Eimer davon. Hol das Öl aus dem Wasser, bevor es den Stoffmon schadet!'], thanks: 'Super, das Öl ist raus! Die Stoffmon im Hafen sind dir dankbar.' },
  { id: 'm6', npc: 'mia', g: 'Schlammwasser', typ: 'suspension', comps: () => [C('wasser'), C('sand')], targets: ['wasser'], gives: ['wasser', 'sand'],
    ask: ['Der Sturm hat Sand in unseren Brunnen gespült. Das Wasser ist ganz trüb!', 'Wie bekomme ich das Wasser wieder klar?'], thanks: 'Klares Wasser! Vielen Dank.' },
  { id: 'm7', npc: 'sami', g: 'Streusalz mit Sand', typ: 'gemenge', comps: () => [C('sand'), C('salz')], targets: ['salz'], gives: ['salz', 'sand'],
    ask: ['Ich bin Salzsieder. In mein Salzlager ist Sand geweht.', 'Salz und Sand sehen ähnlich aus und sind beide fein – Sieben klappt nicht. Kannst du das Salz trotzdem zurückgewinnen? Tipp: Das geht in mehreren Schritten.'], thanks: 'Mein Salz ist wieder rein. Du bist ein echter Trennprofi!' },
  { id: 'fin', npc: 'hanne', g: 'Hafenschlamm', typ: 'suspension', comps: () => [C('wasser'), C('sand'), C('eisen'), C('salz', 'gelöst')], targets: ['eisen', 'sand', 'salz'], gives: ['eisen', 'sand', 'salz'],
    ask: ['Jetzt kommt meine große Prüfung: der Hafenschlamm!', 'Darin stecken Eisenspäne, Sand und gelöstes Salz in Wasser. Gewinne Eisen, Sand und Salz zurück – jeden Stoff rein!'], thanks: 'Hervorragend! Du bist offiziell Trennmeister von Salzhafen!' }
];
const MISS_BY = {}; MISS.forEach(m => { MISS_BY[m.id] = m; MISS_BY['npc:' + m.npc] = m; });
const C2_MAIN = MISS.filter(m => m.id !== 'fin');
const FINAL_AT = 5;
const C2_SP = ['salzling', 'sandkrab', 'ferrox', 'destillo'];
const COND2 = {
  salzling: { t: 'einen Reinstoff, der sich in Wasser löst', f: it => !it.g && K2[it.k].loes },
  sandkrab: { t: 'einen festen Reinstoff, der sich nicht in Wasser löst und nicht magnetisch ist', f: it => !it.g && !K2[it.k].liq && !K2[it.k].loes && !K2[it.k].mag },
  ferrox: { t: 'einen magnetischen Reinstoff', f: it => !it.g && K2[it.k].mag },
  destillo: { t: 'eine reine Flüssigkeit – also einen flüssigen Reinstoff', f: it => !it.g && K2[it.k].liq }
};
const c2Done = () => C2_MAIN.filter(m => S.c2.m[m.id] === 2).length;
const caughtC2 = () => C2_SP.filter(sp => S.caught[sp]).length;
function c2Items() {
  const out = [], seen = {};
  MISS.forEach(m => { if (S.c2.m[m.id] === 2) m.gives.forEach(k => { if (!seen[k]) { seen[k] = 1; out.push({ id: 'r:' + k, k: k, n: K2[k].n, g: false }); } }); });
  MISS.forEach(m => { if (S.c2.m[m.id] >= 1 && !seen['g' + m.g]) { seen['g' + m.g] = 1; out.push({ id: 'g:' + m.id, n: m.g, g: true, m: m }); } });
  return out;
}
const compText = list => list.map(c => K2[c.k].n.replace('reines ', '') + (c.ph === 'gelöst' ? ' (gelöst)' : '')).join(', ');
function k2Trait(k) { const s = K2[k]; return s.n + ': ' + (s.liq ? 'flüssig' : 'fest') + (s.liq ? '' : s.loes ? ', löst sich in Wasser' : ', löst sich nicht in Wasser') + (s.mag ? ', magnetisch' : '') + '.'; }
/* ---------- Trenn-Regeln ---------- */
// v = Liste von Bestandteilen {k, ph: 'fest' | 'gelöst' | 'flüssig'}
function applyVerf(verf, v, mis) {
  const liq = v.filter(c => c.ph === 'flüssig'), fest = v.filter(c => c.ph === 'fest'), gel = v.filter(c => c.ph === 'gelöst');
  const F = (msg, view) => ({ ok: false, msg: msg, view: view || { stay: v, move: [] } });
  const asFest = l => l.map(c => ({ k: c.k, ph: 'fest' }));
  if (v.length === 1) return F('Das ist schon ein Reinstoff – da gibt es nichts mehr zu trennen.');
  switch (verf) {
    case 'sieben': {
      if (liq.length) return F('Die Flüssigkeit läuft mitsamt allem Feinen durchs Sieb. Sieben trennt nur trockene, feste Stoffe mit unterschiedlicher Korngröße.', { stay: [], move: v });
      const grob = fest.filter(c => K2[c.k].korn === 'grob'), fein = fest.filter(c => K2[c.k].korn !== 'grob');
      if (!grob.length) return F('Alle Körner sind fein und fallen gemeinsam durchs Sieb. Sieben klappt nur, wenn die Körner unterschiedlich groß sind.', { stay: [], move: v });
      if (!fein.length) return F('Alle Körner sind grob und bleiben im Sieb.', { stay: v, move: [] });
      return { ok: true, fr: [grob, fein], view: { stay: grob, move: fein }, msg: 'Die groben Teilchen (' + compText(grob) + ') bleiben im Sieb, die feinen (' + compText(fein) + ') fallen durch.' };
    }
    case 'magnet': {
      const mag = fest.filter(c => K2[c.k].mag), rest = v.filter(c => mag.indexOf(c) < 0);
      if (!mag.length) return F('Der Magnet zieht nichts an – keiner der Bestandteile ist magnetisch.');
      return { ok: true, fr: [mag, rest], view: { stay: rest, move: mag }, msg: 'Der Magnet zieht ' + compText(mag) + ' heraus. Zurück bleibt: ' + compText(rest) + '.' };
    }
    case 'loesen': {
      if (liq.length) return F('Hier ist schon Flüssigkeit drin. „In Wasser lösen“ hilft bei trockenen Gemengen.');
      const sol = fest.filter(c => K2[c.k].loes);
      if (!sol.length) return F('Nichts davon löst sich in Wasser. Du hast jetzt nur nasse Feststoffe – das trennt nichts.');
      const nv = fest.map(c => K2[c.k].loes ? { k: c.k, ph: 'gelöst' } : c).concat([{ k: 'wasser', ph: 'flüssig' }]);
      return { ok: true, fr: [nv], view: { stay: nv, move: [] }, msg: compText(sol) + ' löst sich im Wasser, ' + (fest.length > sol.length ? compText(fest.filter(c => !K2[c.k].loes)) + ' bleibt ungelöst. Jetzt ist es eine Suspension.' : 'es entsteht eine Lösung.') };
    }
    case 'filtrieren': case 'dekantieren': {
      const word = verf === 'filtrieren' ? 'filtrieren' : 'abgießen';
      if (!liq.length) return F('Ohne Flüssigkeit kann man nichts ' + word + '.');
      if (!fest.length) return F(verf === 'filtrieren' ? 'Alles läuft durch den Filter! Gelöste Stoffe und Flüssigkeiten sind so klein, dass sie durch die Poren des Filterpapiers passen.' : 'Es setzt sich nichts ab – Gelöstes und Flüssigkeiten bleiben verteilt. Beim Abgießen kommt alles mit.', { stay: [], move: v });
      if (liq.length > 1) return F('Die zwei Flüssigkeiten laufen beide durch – sie werden so nicht getrennt.', { stay: fest, move: liq.concat(gel) });
      const filtrat = liq.concat(gel);
      return { ok: true, fr: [fest, filtrat], view: { stay: fest, move: filtrat }, msg: (verf === 'filtrieren' ? 'Im Filter bleibt der Rückstand: ' : 'Am Boden bleibt der Bodensatz: ') + compText(fest) + '. ' + (verf === 'filtrieren' ? 'Durch läuft das Filtrat: ' : 'Abgegossen wird: ') + compText(filtrat) + '.' };
    }
    case 'eindampfen': {
      if (!liq.length) return F('Da ist keine Flüssigkeit, die verdampfen könnte.');
      if (mis.targets.some(t => liq.some(c => c.k === t))) return F('Halt! Beim Eindampfen verdampft ' + compText(liq) + ' in die Luft – genau das brauchst du doch!', { stay: [], move: liq });
      if (liq.length > 1) return F('Bei zwei Flüssigkeiten verdampft zuerst die eine – das Öl wird dabei gefährlich heiß. Dafür gibt es ein besseres Verfahren.', { stay: [], move: liq });
      if (fest.length) return F('Der ungelöste Feststoff bleibt mit im Rückstand – dann ist wieder alles vermischt. Trenne ihn vorher ab.', { stay: fest.concat(asFest(gel)), move: liq });
      if (!gel.length) return F('Das Wasser verdampft einfach – zurück bleibt nichts.', { stay: [], move: liq });
      return { ok: true, fr: [asFest(gel)], view: { stay: asFest(gel), move: liq }, msg: 'Das Wasser verdampft, zurück bleiben Kristalle: ' + compText(asFest(gel)) + '.' };
    }
    case 'destillieren': {
      if (!liq.length) return F('Destillieren geht nur mit Flüssigkeiten.');
      if (fest.length) return F('Mit ungelöstem Feststoff spritzt und brennt es im Kolben an. Trenne den Feststoff vorher ab – das geht viel einfacher.');
      if (liq.length > 1) return F('Öl und Wasser mischen sich gar nicht. Sie zu destillieren ist umständlich und gefährlich – nimm ein einfacheres Verfahren.');
      return { ok: true, fr: [liq, asFest(gel)], view: { stay: asFest(gel), move: liq }, msg: 'Das Wasser verdampft, wird im Kühler wieder flüssig und tropft als Destillat in die Vorlage. Im Kolben bleibt: ' + compText(asFest(gel)) + '.' };
    }
    case 'scheiden': {
      if (liq.length < 2) return F('Den Scheidetrichter nimmt man für zwei Flüssigkeiten, die sich nicht mischen. Die gibt es hier nicht.', { stay: [], move: v });
      if (fest.length) return F('Erst die Feststoffe abtrennen, sonst verstopft der Hahn.');
      const unten = v.filter(c => c.k !== 'oel'), oben = v.filter(c => c.k === 'oel');
      return { ok: true, fr: [oben, unten], view: { stay: oben, move: unten }, msg: 'Nach kurzer Zeit bilden sich zwei Schichten: Öl oben, Wasser unten. Das Wasser wird unten abgelassen, das Öl bleibt im Trichter.' };
    }
  }
  return F('Das klappt nicht.');
}
function c2Solved(st, mis) { return mis.targets.every(t => st.ves.some(v => v.length === 1 && v[0].k === t && v[0].ph !== 'gelöst')); }
// ENDE WORTGLEICH
export {K2,GTYP,GT_ORDER,VERF,VERF_ORDER,EIG,EIG_ORDER,C,MISS,MISS_BY,C2_MAIN,FINAL_AT,C2_SP,COND2,c2Done,caughtC2,c2Items,compText,k2Trait,applyVerf,c2Solved};
export const VERF_ZEICHEN=V_ICON;
const esc=t=>String(t),grenze=(v,a,b)=>Math.max(a,Math.min(b,v));
export const H={klang(){}};                                                        // Ton wird von ton.js eingehaengt
export const status=npc=>S.c2.m[MISS_BY['npc:'+npc].id]||0;
export const c2State=mid=>S.c2.v[mid]||(S.c2.v[mid]={kl:0,ves:[MISS_BY[mid].comps()]});
const belohnung=()=>'Belohnung: 1 Futterbeutel! Damit fütterst du in Kolbenhausen unter „Team“ ein Stoffmon deiner Wahl. Du hast jetzt '+beutel(1)+'.';
// ---------- Ablauf im Labor: gleiche Schritte und gleiche Zaehlung wie im alten Salzhafen ----------
// phase: pick (Verfahren waehlen) -> run (Versuch laeuft) -> prop (Frage nach der Eigenschaft, nur beim ersten Mal) -> res (Ergebnis)
export const Lab={mid:null,ves:0,verf:null,phase:'pick',res:null,msgs:[],
 auftrag(){return this.mid?MISS_BY[this.mid]:null},stand(){return c2State(this.mid)},fertig(){return S.c2.m[this.mid]===2},eingeordnet(){return !!this.stand().kl},
 oeffne(){if(!this.mid||S.c2.m[this.mid]===undefined||this.fertig()){const o=MISS.find(m=>S.c2.m[m.id]===1);this.nimm(o?o.id:(MISS.find(m=>S.c2.m[m.id])||{}).id||null)}},
 nimm(id){Object.assign(this,{mid:id,ves:0,verf:null,res:null,phase:'pick',msgs:[]})},
 einordnen(g){
  const m=this.auftrag(),st=this.stand();
  if(g===m.typ){st.kl=1;H.klang('ok');this.msgs=[['ok','Richtig: '+GTYP[g].n+' ('+GTYP[g].h+'). '+GTYP[g].d]];sichern();return true}
  S.c2.kf++;sichern();H.klang('bad');this.msgs=[['bad','Nicht ganz. Eine '+GTYP[g].n+' ist so: '+GTYP[g].d+' Passt das zu „'+esc(m.g)+'“? Schau dir die Bestandteile und das Bild genau an.']];return false},
 gefaess(i){if(this.phase==='run'||this.phase==='prop')return;this.ves=+i;this.res=null;this.phase='pick';this.msgs=[]},
 verfahren(v){if(this.phase==='run'||this.phase==='prop')return;this.verf=v;this.res=null;this.phase='pick';this.msgs=[]},
 neu(){delete S.c2.v[this.mid];Object.assign(this,{ves:0,verf:null,res:null,phase:'pick',msgs:[['info','Der Auftrag beginnt von vorn – das Gemisch ist wieder vollständig.']]});sichern()},
 trenne(){const m=this.auftrag(),st=this.stand(),i=grenze(this.ves,0,st.ves.length-1);this.resIdx=i;this.resVes=st.ves[i];this.typ=st.ves.length===1&&i===0&&st.ves[0].length===m.comps().length?m.typ:'';this.res=applyVerf(this.verf,this.resVes,m);this.phase='run';this.msgs=[];return this.res},
 versuchEnde(){ // nach der Bewegung im Bild
  if(!this.res.ok){S.c2.vf++;H.klang('bad');this.msgs=[['bad',this.res.msg],['info','Tipp: '+VERF[this.verf].how]];this.phase='res';sichern()}
  else if(!S.c2.pa[this.verf]){H.klang('tick');this.phase='prop';this.msgs=[['ok',this.res.msg]]}
  else this.uebernimm()},
 eigenschaft(e){
  if(e===VERF[this.verf].prop){const v=this.verf;S.c2.pa[v]=1;this.uebernimm();if(this.phase==='res')this.msgs.push(['info',VERF[v].n+' nutzt die '+EIG[e]+': '+VERF[v].how]);return true}
  S.c2.pf++;sichern();H.klang('bad');this.msgs=[['bad','Nicht ganz. Überlege: '+VERF[this.verf].how+' Worin unterscheiden sich die Stoffe dabei?']];return false},
 uebernimm(){ // getrennte Teile werden zu eigenen Gefaessen
  const m=this.auftrag(),st=this.stand();st.ves.splice(this.resIdx,1,...this.res.fr.filter(f=>f.length));S.c2.steps++;this.ves=grenze(st.ves.findIndex(v=>v.length>1),0,st.ves.length-1);
  if(!c2Solved(st,m)){this.msgs=[['ok',this.res.msg]];this.phase='res';H.klang('ok');sichern();return}
  this.ende=st.ves;S.c2.m[m.id]=2;delete S.c2.v[m.id];
  const a=[['ok','<b>Auftrag erfüllt!</b> '+esc(m.thanks)],['info','Neue Reinstoffe im Rucksack: '+m.gives.map(k=>K2[k].n).join(', ')+'. Damit kannst du Küsten-Stoffmon fangen!'],['info',belohnung()]];
  H.klang(m.id==='fin'?'win':'fanfare');if(m.id==='fin')S.c2.medal=1;else if(c2Done()===FINAL_AT&&!S.c2.m.fin)a.push(['info','Du hast '+FINAL_AT+' Aufträge erledigt! Hafenmeisterin Hanne hat jetzt eine große Prüfung für dich.']);
  this.msgs=a;this.verf=null;this.res=null;this.phase='pick';sichern()},
};
// ---------- Gespraeche: Auftrag annehmen (liefert die Saetze) ----------
export function gespraech(npc){
 const m=MISS_BY['npc:'+npc],st=S.c2.m[m.id]||0;
 if(m.id==='fin'){
  if(st===2)return['Du bist unser Trennmeister! Erkunde gern weiter und fang alle Küsten-Stoffmon.'];
  if(c2Done()<FINAL_AT)return['Hilf zuerst den Leuten im Hafen. Du hast '+c2Done()+' von '+FINAL_AT+' Aufträgen erledigt.','Tipp: Wer etwas braucht, steht draußen – sprich alle an!']}
 if(!st){S.c2.m[m.id]=1;Lab.nimm(m.id);H.klang('item');sichern();return m.ask.concat(['Auftrag: „'+m.g+'“ ist jetzt in deinem Trennlabor. Ziel: '+m.targets.map(k=>K2[k].n).join(', ')+' als Reinstoff. Tippe oben auf „Trennlabor“ oder geh ins Haus mit dem orangen Dach.'])}
 return st===1?['Hast du mein Gemisch schon getrennt? Es wartet im Trennlabor auf dich.']:[m.thanks];
}
// ---------- Kuesten-Stoffmon anfuettern und fangen ----------
export const Fang={
 start(sp,n){Object.assign(this,{sp,n,hearts:3,phase:'offer',msgs:[]});P.seen.add(sp);P.done.add(sp);H.klang('enc');sichern()},
 biete(id){ // liefert: ja, nein, weg
  const it=c2Items().find(x=>x.id===id);if(!it||this.phase!=='offer')return null;
  if(COND2[this.sp].f(it)){const hat=S.caught[this.sp];S.caught[this.sp]=1;this.phase='caught';H.klang('catch');
   this.msgs=[['ok','Richtig! '+k2Trait(it.k)],['info',hat?this.n+' freut sich über das Futter.':this.n+' ist gefangen und jetzt in deinem Team. Es bringt 1 Futterbeutel mit (jetzt '+beutel(1)+'). Füttern kannst du es in Kolbenhausen unter „Team“.']];if(!hat)teamAdd(this.sp);sichern();return'ja'}
  this.hearts--;H.klang('bad');this.msgs=[['bad',it.g?'„'+esc(it.n)+'“ ist ein Gemisch ('+compText(it.m.comps())+'), kein Reinstoff! Trenne es zuerst im Trennlabor.':'Das mag '+this.n+' nicht. '+k2Trait(it.k)]];
  if(this.hearts>0)return'nein';this.phase='fled';this.msgs.push(['info',this.n+' hat keine Geduld mehr.']);H.klang('lose');return'weg'},
 weg(){this.phase='fled';this.msgs=[['info','Du ziehst dich leise zurück.']]},
};
// Zusammenfassung fuer den Ergebnis-QR-Code
export const bilanz=()=>['Stoffmon gefangen: '+caughtC2()+'/4','Aufträge erledigt: '+c2Done()+'/7','Trennmeister: '+(S.c2.medal?'ja':'nein'),'Trennverfahren verstanden: '+VERF_ORDER.filter(v=>S.c2.pa[v]).length+'/8','Trennschritte: '+S.c2.steps,'Fehler: '+S.c2.kf+' beim Einordnen, '+S.c2.vf+' beim Verfahren, '+S.c2.pf+' bei der Eigenschaft'];
