// Was beim Antippen passiert (Leute, Tueren, Schilder, Fotos, Truhen, Alltagsfunde), wohin der Stern zeigt, Knoepfe und Menue. Inhalte und Wertung kommen aus dem 2D-Spiel
import * as T from 'three/webgpu';
import ALLTAG from './alltag.json';
import {W,U,sanft} from './welt.js';
import {steh,frei} from './karte.js';
import {ZEITEN,REIHE} from './licht.js';
import {K,kernFrei,kernZeigen,merke} from './anschluss.js';
import {O,zeichen,auftrag,fortschrittZeigen,tafel,tafelZu,melden,warte} from './oberflaeche.js';
import {spiel,orte,schau,foto,zeitWechsel} from './spiel.js';
import {gueteTafel} from './guete.js';
import {wechselSetzen} from './stadt.js';
import {funken,feuerwerk} from './effekte.js';
import {kapitelSzene,finale} from './szenen.js';
import {treffen,monStand} from './stoffmon.js';
import {labor} from './labor.js';
import {Ton,tonWechsel,tonZeigen} from './ton.js';
export const A={};
const V=(x,y,z)=>new T.Vector3(x,y,z),esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
A.kapitel=()=>K.da?K.B.kap()-1:0;                                                                   // geschaffte Kapitel 0 bis 5
// ---------- Alltagsfunde: gleiche Regeln und gleicher Speicher wie in der bisherigen Welt ----------
const AK='stoffmon3d-alltag',altAll=()=>{let o=null;try{o=JSON.parse(localStorage.getItem(AK))}catch{}return o&&typeof o==='object'?o:{}},altW=()=>altAll().w3||{},altSichern=o=>{try{localStorage.setItem(AK,JSON.stringify(o))}catch{}};
const altPunkte=()=>Object.values(altW()).reduce((s,p)=>s+(+p||0),0),altZahl=()=>ALLTAG.filter(q=>altW()[q.id]).length;
// Futterbeutel wie aus einer Urne ohne Zuruecklegen: 12 Kugeln, davon 4 Treffer; leer wird sie neu gefuellt
function ziehen(){const o=altAll();let u=o.u3;if(!Array.isArray(u)||!(u[0]>0))u=[12,4];const treffer=Math.random()*u[0]<u[1];u=[u[0]-1,u[1]-(treffer?1:0)];o.u3=u[0]<=0?[12,4]:u;altSichern(o);return treffer}
const versuche={};
function fund(d){return new Promise(fertig=>{
 const q=d.q,zu=()=>{tafelZu();fertig()},los=(h,k)=>{const t=tafel(h,{zu:1,seite:1});O.zuMachen=zu;t.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>k(b.dataset.k));t.querySelector('button:not(.x)')?.focus({preventScroll:true})};
 const frage=()=>{const da=altW()[q.id];if(da)return los(`<h2>${esc(q.n)}</h2><p class="leise">${esc(q.ort)}</p><p><b>Gesammelt</b> (${da} Punkte)</p><p>${esc(q.why)}</p><button class="voll" data-k="zu">Schließen</button>`,zu);
  const r=[0,1,2].sort(()=>Math.random()-.5);los(`<h2>${esc(q.n)}</h2><p class="leise">${esc(q.ort)}</p><p>${esc(q.text)}</p><p><b>${esc(q.q)}</b></p><div class="antworten">${r.map(i=>`<button data-k="${i}">${esc(q.a[i])}</button>`).join('')}</div>`,k=>antwort(+k))};
 const antwort=k=>{
  if(k!==0){versuche[q.id]=1;Ton.spiel('bad');return los('<h2>Nicht ganz</h2><p>Das stimmt leider nicht. Lies dir die Frage noch einmal genau durch. Tipp: Denk an neue Stoffe und an Energie.</p><p>Wenn du’s jetzt richtig hast, gibt es noch 5 Punkte.</p><div class="antworten"><button class="voll" data-k="n">Noch einmal</button><button data-k="s">Später</button></div>',w=>w==='n'?frage():zu())}
  const p=versuche[q.id]?5:10,o=altAll();(o.w3||(o.w3={}))[q.id]=p;altSichern(o);d.da=true;Ton.spiel('item');funken(d.pos.clone().setY(d.pos.y+d.hoehe));const n=altZahl();let mehr='';
  if(ziehen()){K.B?.gift(1);mehr='<p><b>Glück gehabt: 1 Futterbeutel!</b></p>'}if(n===ALLTAG.length){K.B?.gift(1);mehr+='<p><b>Bonus: 1 Futterbeutel!</b> Du hast alle Alltagsgegenstände dieser Welt gefunden. Stark!</p>'}
  los(`<h2>Richtig! +${p} Punkte</h2><p>${esc(q.why)}</p><p>${esc(q.n)} ist jetzt in deinen Funden (${n} von ${ALLTAG.length}, ${altPunkte()} Punkte).</p>${mehr}<div class="antworten"><button class="voll" data-k="zu">Weiter</button><button data-k="l">Alle Funde</button></div>`,k=>{if(k==='l'){fertig();funde()}else zu()})};
 frage()})}
function funde(){
 const w=altW(),t=tafel(`<h2 class="titelschrift">Alltagsfunde</h2><p>Hier findest du chemische Reaktionen im Alltag. Goldene Lichter zeigen, wo noch etwas zu entdecken ist. Manchmal gibt es dafür auch einen Futterbeutel.</p><h3>Gefunden <span>${altZahl()} von ${ALLTAG.length} · ${altPunkte()} Punkte</span></h3><ul class="funde">${ALLTAG.map(q=>`<li class="${w[q.id]?'':'zu'}"><i>${zeichen(w[q.id]?'haken':'fund')}</i><span><b>${w[q.id]?esc(q.n):'Noch nicht gefunden'}</b>${esc(q.ort)}${w[q.id]?` · ${w[q.id]} Punkte`:''}</span></li>`).join('')}</ul><button class="voll">Weiter spielen</button>`,{gross:1,zu:1});t.querySelector('.voll').onclick=tafelZu;
}
// ---------- Alle Dinge in der Stadt ----------
const TUER={reaktionslabor:'Reaktionslabor',rathaus:'Rathaus',baeckerei:'Bäckerei',schmiede:'Schmiede',eisdiele:'Eisdiele',batterie:'Batteriewerkstatt',feuerwerk:'Feuerwerksfabrik'};
A.dinge=l=>{
 const o=orte,k=K.karte,p=(x,z)=>V(x,steh(x,z),z);
 for(const id in o.tueren){const [x,z]=o.tueren[id],b=k?.B.find(b=>b.id===id);l.push({id:'t_'+id,art:'tuer',haus:id,pos:p(x,z),hoehe:2.3,r:2.4,name:TUER[id],tun:id==='reaktionslabor'?'Eintreten':'Anklopfen',feld:b&&[b.door.x,b.door.y]})}
 ['wegweiser','bus'].forEach((id,i)=>{const [x,z]=o.schilder[id],s=k?.SG[i];l.push({id:'s_'+id,art:'schild',pos:p(x,z),hoehe:2.5,r:2.8,name:i?'Haltestelle':'Wegweiser',tun:'Lesen',feld:s&&[s.x,s.y]})});
 for(const i in o.truhen){const [x,z,g]=o.truhen[i],da=!!K.da&&K.B.chestOpen(+i);wechselSetzen('t'+i,da);l.push({id:'c'+i,art:'truhe',nr:+i,g,pos:p(x,z),hoehe:.8,r:2.2,name:'Truhe',tun:'Öffnen',weg:da})}
 for(const id in o.foto){const [x,h,z,r]=o.foto[id],q=k?.hots.find(q=>q.id===id);l.push({id,art:'foto',pos:p(x,z),hoehe:h,r,name:q?.n||id,tun:'Foto',feld:q&&[q.x,q.y]})}
 for(const q of ALLTAG){const [x,y,z]=o.alltag[q.id];l.push({id:'a_'+q.id,art:'alltag',q,pos:V(x,y-1,z),hoehe:1,r:2.3,name:q.n,tun:'Ansehen',da:!!altW()[q.id]})}
};
// ---------- Wohin geht es weiter? ----------
let z=null,zt=0,marken=[];
const weitWeg=d=>{const p=spiel.held.pos;return Math.hypot(d.pos.x-p.x,d.pos.z-p.z)},naechstes=l=>l.sort((a,b)=>weitWeg(a)-weitWeg(b))[0],ding=id=>spiel.dinge.find(d=>d.id===id),hier=(d,l)=>!!d.feld&&l.some(m=>m.x===d.feld[0]&&m.y===d.feld[1]);
const fotoDa=d=>!!K.B?.fotos()[d.id];
A.marke=d=>d===z?null:(d.art==='leute'||d.art==='tuer')&&hier(d,marken)?'auf':d.art==='foto'&&!fotoDa(d)?'foto':d.art==='alltag'&&!d.da?'fund':d.art==='mon'&&d.hungrig?'mon':null;
function plan(){
 if(!K.da)return null;const B=K.B,t=B.offen()[0];if(!B.S().c3.arrived||!(B.S().c3.p.met&1))return ding('buerg');
 if(!t)return B.S().c4.arrived?null:ding('bus3');if(t==='k5_fotos')return naechstes(spiel.dinge.filter(d=>d.art==='foto'&&!fotoDa(d)))||null;return ding(B.wer(t))||null;
}
export function stand(){
 zt=W.t;if(!K.da){z=null;auftrag('Funkenstadt','');return}
 const B=K.B,n=A.kapitel(),w=B.wild(),b=B.buch();marken=B.marks();z=plan();auftrag(n>=5?'Geschafft!':`Kapitel ${n+1} · ${B.kapName(n+1)}`,B.next()||'Das Ewige Licht brennt wieder. Fahr mit Bodo weiter oder erkunde die Stadt.');
 fortschrittZeigen([['buch',b[0]+'/'+b[1],'Reaktionen im Reaktionsbuch'],['mon',w[0]+'/'+w[1],'Stoffmon gefangen'],['beutel',B.beutel(),'Futterbeutel'],['fund',altZahl()+'/'+ALLTAG.length,'Alltagsfunde']],n);
 O.labor.hidden=!B.labLabel();O.labor.classList.toggle('neu',B.wer(B.offen()[0])==='lena');for(const d of spiel.dinge)if(d.art==='truhe')d.weg=B.chestOpen(d.nr);monStand();
}
export function ziel(){if(!z)return null;if(z.art==='foto'&&W.t-zt>4&&!O.offen()){zt=W.t;const n=plan();if(n&&n!==z&&weitWeg(n)<weitWeg(z)*.6)z=n}return z}
// ---------- Etwas ansprechen ----------
A.tu=async d=>{const f={leute:sprich,tuer,schild,foto:fotografiere,truhe,alltag:ansehen,mon:treffen}[d.art];if(f)await f(d);await neues()};
async function kern(d){if(!K.da)return;K.B.interact(...d.feld);await warte(40);await kernFrei()}
async function sprich(d){spiel.S.redet=d.f;d.f.spiele('Explain');await kern(d)}
async function tuer(d){if(d.haus==='reaktionslabor')return A.insLabor();Ton.spiel('klopfen');await kern(d)}
async function schild(d){await kern(d)}
// Nahaufnahme von einem vorher berechneten freien Standpunkt (bau/blick.py); seite: Platz fuer das Fenster lassen (quer rechts, hoch unten)
const ENG={h_flasche:.6,h_sport:.6,h_obst:.62,h_milch:.85};                                                                                        // kleine Motive naeher heranholen
function nahBild(d,seite){
 const q=ENG[d.id]||1,b=orte.blick[d.id],p=V(b[0],b[1],b[2]),m=b.length>3?V(b[3],b[4],b[5]):V(d.pos.x,d.pos.y+(d.art==='truhe'?.45:d.hoehe),d.pos.z),l=p.distanceTo(m),w=Math.atan2(p.x-m.x,p.z-m.z);
 if(seite){if(innerWidth<innerHeight)m.y-=l*.24*q;else{m.x+=Math.cos(w)*l*.24*q;m.z-=Math.sin(w)*l*.24*q}}schau({p,z:m,fov:46*q,ohneHeld:1,tief:l<8&&d.art!=='truhe'?l:0});
}
// Foto-Ort: die Kamera geht an das Motiv heran, es blitzt, dann fragt der Kern
async function fotografiere(d){
 if(d.id==='h_rakete')feuerwerk(14,'foto',.7);nahBild(d);try{await warte(950);if(!fotoDa(d)){Ton.spiel('foto');O.blitz()}await warte(260);nahBild(d,1);await kern(d)}finally{schau(null)}
}
async function ansehen(d){nahBild(d,1);try{await warte(750);await fund(d)}finally{schau(null)}}
async function truhe(d){
 if(!K.da)return;nahBild(d);
 try{await warte(850);wechselSetzen('t'+d.nr,true);d.weg=true;Ton.spiel('item');for(let i=0;i<3;i++)setTimeout(()=>funken(V(d.pos.x,d.pos.y+.6,d.pos.z),i?1.2:.9),i*380);await warte(700);K.B.chest(d.nr);await warte(40);await kernFrei()}finally{schau(null)}
}
A.insLabor=async()=>{if(!K.da)return;spiel.merken();K.B.lab();await kernFrei();await labor.fertig()};
// ---------- Neues Kapitel: erst zeigen, was sich in der Stadt aendert, dann spricht der Kern weiter ----------
let laeuft=false;
async function neues(){if(!K.da||laeuft||K.B.busy())return;const n=A.kapitel();if(n<=spiel.kapitel)return;laeuft=true;try{for(let k=spiel.kapitel+1;k<=n;k++){spiel.kapitel=k;await(k<5?kapitelSzene(k):finale())}}finally{laeuft=false}stand()}
A.hoeren=()=>{
 const B=K.B;B.onNeu=async weiter=>{await neues();weiter()};
 B.onFinale=async weiter=>{laeuft=true;try{spiel.kapitel=5;await finale()}finally{laeuft=false}weiter()};
 B.onScreen=n=>{if(n==='lab3'&&!spiel.drin)labor.betreten();if(n==='enc')treffen(null)};K.reise=async w=>{Ton.spiel('travel');spiel.merken();O.blende.style.opacity=1;await warte(500);location.href=w};
};
// Nach dem Anflug: beim ersten Mal Name und Hilfe, dann duerfen die Fenster des Kerns kommen
A.begruessung=async()=>{if(!K.da)return;if(spiel.neu){spiel.neu=false;if(K.neu)await name();await hilfe(true)}kernZeigen();stand()};
function name(){return new Promise(r=>{
 const t=tafel('<h2 class="titelschrift">Willkommen</h2><p>Du steigst gerade in Funkenstadt aus dem Bus. Wie heißt du?</p><input id="wername" maxlength="24" autocomplete="off" aria-label="Dein Name" placeholder="Dein Name"><button class="voll">Los geht’s</button>'),i=t.querySelector('input'),ok=()=>{const n=i.value.trim().slice(0,24);if(n){K.B.S().name=n;K.B.save()}tafelZu();r()};
 O.zuMachen=ok;t.querySelector('.voll').onclick=ok;i.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')ok()}})}
// ---------- Knoepfe, Menue, Hilfe ----------
const punkt=(z,b,t)=>`<li><i>${zeichen(z)}</i><span><b>${b}</b>${t}</span></li>`;
export function hilfe(erst){return new Promise(r=>{
 const t=tafel(`<h2 class="titelschrift">${erst?'So spielst du':'Hilfe'}</h2><ol>${[
  ['laufen','Laufen','Steuerkreis links unten. Am Computer: W A S D oder die Pfeiltasten.'],
  ['schauen','Umsehen','Zieh mit einem Finger über das Bild. Mit zwei Fingern kommst du näher heran.'],
  ['auftrag','Hinlaufen','Tippe auf das goldene Zeichen, auf Leute oder auf Stoffmon. Dann läufst du von allein hin.'],
  ['kolben','Reaktionslabor','Hier machst du Versuche. Danach stehen die Reaktionen in deinem Reaktionsbuch.'],
  ['kamera','Fotos und Funde','Kameras und goldene Lichter zeigen dir Reaktionen im Alltag.'],
  ['mon','Stoffmon','Sie leben im hohen Gras. Biete ihnen eine Reaktion an, die sie mögen.']].map(([z,b,x])=>punkt(z,b,x)).join('')}</ol><p class="leise">Dein Spielstand wird in diesem Browser gespeichert.</p><button class="voll">Los geht’s!</button>`),zu=()=>{tafelZu();r()};O.zuMachen=zu;t.querySelector('.voll').onclick=zu})}
function menue(){
 const t=tafel(`<h2 class="titelschrift">Menü</h2><h3>Tageszeit</h3><div class="reihe zeiten">${REIHE.map(z=>`<button data-z="${z}" class="${W.zeit===z?'an':''}">${zeichen(z,'width="26" height="26"')}<small>${ZEITEN[z].name}</small></button>`).join('')}</div>
 <div class="reihe"><button data-a="team">Team und Aufträge<small>Reaktionsbuch, Abzeichen, Abgabe</small></button><button data-a="funde">Alltagsfunde<small>${altZahl()} von ${ALLTAG.length} gefunden</small></button><button data-a="foto">Foto-Modus<small>ohne Knöpfe umsehen</small></button><button data-a="grafik">Grafik<small>Schönheit oder Tempo</small></button><button data-a="hilfe">Hilfe<small>So spielst du</small></button><button data-a="alt">Bisheriges Funkenstadt<small>gleicher Spielstand</small></button></div><button class="voll">Weiter spielen</button>`,{zu:1});
 t.querySelectorAll('[data-z]').forEach(b=>b.onclick=()=>{tafelZu();zeitWechsel(b.dataset.z)});t.querySelector('.voll').onclick=tafelZu;
 const wahl={team(){tafelZu();kernMenue()},funde,foto(){tafelZu();foto(true)},grafik:gueteTafel,hilfe:()=>hilfe(),alt(){K.reise?.('../welt.html?w=3')}};t.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>wahl[b.dataset.a]());
}
const kernMenue=async()=>{if(!K.da)return;K.B.menu();await warte(40);await kernFrei();stand();await neues()};
A.knoepfe=()=>{const ok=f=>()=>{if(!O.offen())f()};O.buch.onclick=ok(kernMenue);O.funde.onclick=ok(funde);O.menue.onclick=ok(menue);O.ton.onclick=tonWechsel;O.labor.onclick=ok(async()=>{await A.insLabor();stand();await neues()});tonZeigen()};
// ---------- Hohes Gras: alle 1,5 m ein Schritt im 2D-Spiel, dann entstehen dort Begegnungen ----------
let ruhig={},weg=0,letzt=null;
function feld(art){                                                                               // ruhiges Feld derselben Art wie in 3d/karten.js: rundherum moeglichst viel vom Gleichen, nichts Besonderes darauf
 if(ruhig[art])return ruhig[art];const k=K.karte,voll=(x,y)=>[k.N,k.SG,k.chests,k.hots].some(l=>l.some(n=>n.x===x&&n.y===y));let best=null,bn=-1;
 for(let y=1;y<k.MH-1;y++)for(let x=1;x<k.MW-1;x++){if(k.M[y][x]!==art||voll(x,y))continue;let n=0;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++)if(k.M[y+v][x+u]===art&&!voll(x+u,y+v))n++;if(n>bn){bn=n;best=[x,y]}}
 return ruhig[art]=best||(art==='p'?feld('.'):art==='.'?[k.N[0].x,k.N[0].y+1]:feld('p'))}
export const grasart=(x,z)=>{for(const [a,b,rx,rz,art] of orte.gras||[])if(Math.hypot((x-a)/rx,(z-b)/rz)<.88)return art;return null};
A.takt=(dt,held,S)=>{
 if(!K.da||K.busy||spiel.fahrt)return;if(!letzt)letzt=held.pos.clone();weg+=Math.hypot(held.pos.x-letzt.x,held.pos.z-letzt.z);letzt.copy(held.pos);
 if(weg>1.5){weg=0;if(S.tempo>.5)K.B.step(...feld(grasart(held.pos.x,held.pos.z)||'p'))}
};
