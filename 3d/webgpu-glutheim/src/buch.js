// Forscherbuch, Ergebnis als QR-Code, Menue, Hilfe und die Knoepfe am oberen Rand
import qrcode from 'qrcode-generator';
import {W} from './welt.js';
import {ZEITEN,REIHE} from './licht.js';
import {S,P,sichern,vonVorn,beutel,team} from './stand.js';
import {MISS,C2_MAIN,C2_SP,COND2,K2,VERF,VERF_ORDER,VERF_ZEICHEN,EIG,c2Done,caughtC2,c2Items,k2Trait,bilanz} from './regeln.js';
import {LEUTE,STOFFMON} from './texte.js';
import {O,zeichen,tafel,tafelZu,glas} from './oberflaeche.js';
import {gueteTafel} from './guete.js';
import {A} from './ablauf.js';
import {foto,zeitWechsel} from './spiel.js';
import {tonWechsel,tonZeigen} from './ton.js';
qrcode.stringToBytes=s=>Array.from(new TextEncoder().encode(s));   // Umlaute im QR-Code
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),wer=id=>LEUTE.find(l=>l.id===id),punkt=(z,b,t,zu,k='')=>`<li class="${zu?'zu':''}"><i class="${k}">${z}</i><span><b>${b}</b>${t}</span></li>`;
export const verfZeichen=v=>`<svg viewBox="0 0 24 24" aria-hidden="true">${VERF_ZEICHEN[v]}</svg>`;
export function buch(){
 const auf=MISS.filter(m=>S.c2.m[m.id]),offen=C2_MAIN.filter(m=>!S.c2.m[m.id]).length,rein=c2Items().filter(i=>!i.g),gross=sp=>team().find(m=>m.sp===sp&&m.lvl>=3),k=VERF_ORDER.filter(v=>S.c2.pa[v]).length;
 const t=tafel(`<h2 class="titelschrift">Forscherbuch</h2>
 <h3>Aufträge <span>${c2Done()} von 7</span></h3><ol class="zwei">${auf.map(m=>punkt(zeichen(S.c2.m[m.id]===2?'haken':'kolben'),esc(wer(m.npc).n),`„${esc(m.g)}“ → ${m.targets.map(x=>K2[x].n).join(', ')}${S.c2.m[m.id]===2?'':'<small>wartet im Trennlabor</small>'}`)).join('')}</ol>${offen?`<p class="leise">${auf.length?'':'Du hast noch keinen Auftrag angenommen. '}${offen===1?'Noch eine Person im Hafen braucht':`Noch ${offen} Leute im Hafen brauchen`} deine Hilfe.</p>`:''}
 <h3>Küsten-Stoffmon <span>${caughtC2()} von 4</span></h3><ol class="zwei">${C2_SP.map(sp=>{const [n,,evo,wo]=STOFFMON[sp],da=S.caught[sp],ge=P.seen.has(sp);return punkt(da?zeichen('haken'):zeichen('mon'),ge?(gross(sp)?evo:n):'???',(ge?'frisst nur '+COND2[sp].t:'Lebt '+wo+'.')+(da?'<small>gefangen</small>':''),!da)}).join('')}</ol>
 <h3>Reinstoffe im Rucksack <span>${rein.length}</span></h3>${rein.length?`<div class="regal">${rein.map(i=>`<div>${glas([K2[i.k].col])}<span>${esc(i.n)}<small>${k2Trait(i.k).split(': ')[1]}</small></span></div>`).join('')}</div>`:'<p class="leise">Noch keine. Jeder erledigte Auftrag bringt dir Reinstoffe.</p>'}
 <h3>Trennverfahren verstanden <span>${k} von 8</span></h3><ol class="zwei">${VERF_ORDER.map(v=>punkt(verfZeichen(v),VERF[v].n,S.c2.pa[v]?`nutzt: ${EIG[VERF[v].prop]}<small>${VERF[v].how}</small>`:'<small>noch nicht erforscht</small>',!S.c2.pa[v],'vz')).join('')}</ol>
 <h3>Leute <span>${P.leute.size} von 9</span></h3><p>${LEUTE.filter(l=>P.leute.has(l.id)).map(l=>esc(l.n)).join(', ')||'<span class="leise">Du hast noch niemanden getroffen.</span>'}</p>
 <div class="reihe"><button data-q="1">Ergebnis als QR-Code<small>für deine Lehrkraft</small></button><button class="voll">Weiter spielen</button></div>`,{gross:1,zu:1});
 t.querySelector('.voll').onclick=tafelZu;t.querySelector('[data-q]').onclick=ergebnis;
}
function ergebnis(){
 const t=tafel(`<h2 class="titelschrift">Ergebnis</h2><p>Dein Name für die Abgabe:</p><input id="wername" maxlength="40" autocomplete="off" value="${esc(P.name)}"><div class="reihe"><button data-z="1">Zurück</button><button class="voll">Code zeigen</button></div>`),i=t.querySelector('input');
 t.querySelector('[data-z]').onclick=buch;const los=()=>{P.name=i.value.trim().slice(0,40);sichern();
  const text=['Stoffmon 3D – Salzhafen','Name: '+(P.name||'–'),'Datum: '+new Date().toLocaleDateString('de-DE'),...bilanz(),'Leute: '+P.leute.size+'/9'].join('\n'),q=qrcode(0,'M');q.addData(text);q.make();O.qrText=text;
  const u=tafel(`<h2 class="titelschrift">Ergebnis</h2><div class="qr">${q.createSvgTag({cellSize:5,margin:4,scalable:true})}</div><p>Zeig diesen Code deiner Lehrerin oder deinem Lehrer. Mit der Kamera gescannt, erscheint dein Ergebnis als Text.</p><button class="voll">Fertig</button>`);u.querySelector('.voll').onclick=tafelZu};
 t.querySelector('.voll').onclick=los;i.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')los()};
}
export function menue(){
 const t=tafel(`<h2 class="titelschrift">Menü</h2><h3>Tageszeit</h3><div class="reihe zeiten">${REIHE.map(z=>`<button data-z="${z}" class="${W.zeit===z?'an':''}">${zeichen(z,'width="26" height="26"')}<small>${ZEITEN[z].name}</small></button>`).join('')}</div>
 <div class="reihe"><button data-a="foto">Foto-Modus<small>ohne Knöpfe umsehen</small></button><button data-a="grafik">Grafik<small>Schönheit oder Tempo</small></button><button data-a="hilfe">Hilfe<small>So spielst du</small></button><button data-a="neu">Neu anfangen<small>Spielstand löschen</small></button></div><button class="voll">Weiter spielen</button>`,{zu:1});
 t.querySelectorAll('[data-z]').forEach(b=>b.onclick=()=>{tafelZu();zeitWechsel(b.dataset.z)});t.querySelector('.voll').onclick=tafelZu;
 const wahl={foto(){tafelZu();foto(true)},grafik:gueteTafel,hilfe:()=>hilfe(),neu};t.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>wahl[b.dataset.a]());
}
function neu(){const t=tafel(`<h2 class="titelschrift">Neu anfangen</h2><p>Wirklich neu anfangen? Dein Spielstand in Salzhafen wird gelöscht.</p><div class="reihe"><button data-n="1">Nein, weiter spielen</button><button data-j="1">Ja, löschen</button></div>`);t.querySelector('[data-n]').onclick=tafelZu;t.querySelector('[data-j]').onclick=vonVorn}
export function hilfe(erst){
 const t=tafel(`<h2 class="titelschrift">${erst?'Willkommen':'Hilfe'}</h2><ol>${[
  ['laufen','Laufen','Steuerkreis links unten. Am Computer: W A S D oder die Pfeiltasten.'],
  ['schauen','Umsehen','Zieh mit einem Finger über das Bild. Mit zwei Fingern kommst du näher heran.'],
  ['stern','Hinlaufen','Tippe auf den Stern, auf Leute oder auf Stoffmon. Dann läufst du von allein hin.'],
  ['kolben','Trennen','Die Leute geben dir Gemische. Trenne sie im Trennlabor, so bekommst du Reinstoffe.'],
  ['mon','Fangen','Küsten-Stoffmon fressen nur Reinstoffe. Biete das Passende an, dann fängst du sie.']].map(([z,b,x])=>punkt(zeichen(z),b,x)).join('')}</ol><p class="leise">Dein Spielstand wird in diesem Browser gespeichert.</p><button class="voll">Los geht’s!</button>`);
 t.querySelector('.voll').onclick=tafelZu;
}
export function knoepfe(){
 O.buch.onclick=buch;O.menue.onclick=menue;O.ton.onclick=tonWechsel;O.labor.onclick=()=>{if(!O.offen())A.insLabor()};tonZeigen();
}
