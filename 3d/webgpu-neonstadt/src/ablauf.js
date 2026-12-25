// Was beim Antippen passiert (Leute, Tueren, Schilder, Truhen, Alltagsfunde), wohin der Stern zeigt, Knoepfe und Menue. Inhalte und Wertung kommen aus dem 2D-Spiel
import * as T from 'three/webgpu';
import ALLTAG from './alltag.json';
import {W,U,sanft} from './welt.js';
import {steh,frei} from './karte.js';
import {ZEITEN,REIHE} from './licht.js';
import {K,kernFrei,kernZeigen,merke} from './anschluss.js';
import {O,zeichen,auftrag,fortschrittZeigen,tafel,tafelZu,melden,rede,warte} from './oberflaeche.js';
import {spiel,orte,schau,foto,zeitWechsel} from './spiel.js';
import {gueteTafel} from './guete.js';
import {wechselSetzen} from './stadt.js';
import {funken} from './effekte.js';
import {kapitelSzene,finale} from './szenen.js';
import {treffen,monStand} from './stoffmon.js';
import {labor} from './labor.js';
import {Ton,tonWechsel,tonZeigen} from './ton.js';
export const A={kapitelSzene,finale};
const V=(x,y,z)=>new T.Vector3(x,y,z),esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
A.kapitel=()=>K.da?K.B.kap()-1:0;                                                                   // geschaffte Kapitel 0 bis 5
// ---------- Alltagsfunde: gleiche Regeln und gleicher Speicher wie in der bisherigen Welt ----------
const AK='stoffmon3d-alltag',altAll=()=>{let o=null;try{o=JSON.parse(localStorage.getItem(AK))}catch{}return o&&typeof o==='object'?o:{}},altW=()=>altAll().w6||{},altSichern=o=>{try{localStorage.setItem(AK,JSON.stringify(o))}catch{}};
const altPunkte=()=>Object.values(altW()).reduce((s,p)=>s+(+p||0),0),altZahl=()=>ALLTAG.filter(q=>altW()[q.id]).length;
// Futterbeutel wie aus einer Urne ohne Zuruecklegen: 12 Kugeln, davon 4 Treffer; leer wird sie neu gefuellt
function ziehen(){const o=altAll();let u=o.u6;if(!Array.isArray(u)||!(u[0]>0))u=[12,4];const treffer=Math.random()*u[0]<u[1];u=[u[0]-1,u[1]-(treffer?1:0)];o.u6=u[0]<=0?[12,4]:u;altSichern(o);return treffer}
const versuche={};
function fund(d){return new Promise(fertig=>{
 const q=d.q,zu=()=>{tafelZu();fertig()},los=(h,k)=>{const t=tafel(h,{zu:1,seite:1});O.zuMachen=zu;t.querySelectorAll('[data-k]').forEach(b=>b.onclick=()=>k(b.dataset.k));t.querySelector('button:not(.x)')?.focus({preventScroll:true})};
 const frage=()=>{const da=altW()[q.id];if(da)return los(`<h2>${esc(q.n)}</h2><p class="leise">${esc(q.ort)}</p><p><b>Gesammelt</b> (${da} Punkte)</p><p>${esc(q.why)}</p><button class="voll" data-k="zu">Schließen</button>`,zu);
  const r=[0,1,2].sort(()=>Math.random()-.5);los(`<h2>${esc(q.n)}</h2><p class="leise">${esc(q.ort)}</p><p>${esc(q.text)}</p><p><b>${esc(q.q)}</b></p><div class="antworten">${r.map(i=>`<button data-k="${i}">${esc(q.a[i])}</button>`).join('')}</div>`,k=>antwort(+k))};
 const antwort=k=>{
  if(k!==0){versuche[q.id]=1;Ton.spiel('bad');return los('<h2>Nicht ganz</h2><p>Das stimmt leider nicht. Lies dir die Frage noch einmal genau durch. Tipp: Denk an das Periodensystem und die Elementfamilien.</p><p>Wenn du’s jetzt richtig hast, gibt es noch 5 Punkte.</p><div class="antworten"><button class="voll" data-k="n">Noch einmal</button><button data-k="s">Später</button></div>',w=>w==='n'?frage():zu())}
  const p=versuche[q.id]?5:10,o=altAll();(o.w6||(o.w6={}))[q.id]=p;altSichern(o);d.da=true;Ton.spiel('item');funken(d.pos.clone().setY(d.pos.y+d.hoehe));const n=altZahl();let mehr='';
  if(ziehen()){K.B?.gift(1);mehr='<p><b>Glück gehabt: 1 Futterbeutel!</b></p>'}if(n===ALLTAG.length){K.B?.gift(1);mehr+='<p><b>Bonus: 1 Futterbeutel!</b> Du hast alle Alltagsgegenstände dieser Welt gefunden. Stark!</p>'}
  los(`<h2>Richtig! +${p} Punkte</h2><p>${esc(q.why)}</p><p>${esc(q.n)} ist jetzt in deinen Funden (${n} von ${ALLTAG.length}, ${altPunkte()} Punkte).</p>${mehr}<div class="antworten"><button class="voll" data-k="zu">Weiter</button><button data-k="l">Alle Funde</button></div>`,k=>{if(k==='l'){fertig();funde()}else zu()})};
 frage()})}
function funde(){
 const w=altW(),t=tafel(`<h2 class="titelschrift">Alltagsfunde</h2><p>Hier findest du Elemente im Alltag. Goldene Lichter zeigen, wo noch etwas zu entdecken ist. Manchmal gibt es dafür auch einen Futterbeutel.</p><h3>Gefunden <span>${altZahl()} von ${ALLTAG.length} · ${altPunkte()} Punkte</span></h3><ul class="funde">${ALLTAG.map(q=>`<li class="${w[q.id]?'':'zu'}"><i>${zeichen(w[q.id]?'haken':'fund')}</i><span><b>${w[q.id]?esc(q.n):'Noch nicht gefunden'}</b>${esc(q.ort)}${w[q.id]?` · ${w[q.id]} Punkte`:''}</span></li>`).join('')}</ul><button class="voll">Weiter spielen</button>`,{gross:1,zu:1});t.querySelector('.voll').onclick=tafelZu;
}
// ---------- Alle Dinge in der Stadt ----------
const SCHILD={wegweiser:'Wegweiser',bus:'Haltestelle',feld:'Schild am Neonfeld',tafel:'Große Tafel'};
const TUER={elementarium:'Elementarium',elementlabor:'Elementlabor',archiv:'Archiv',leuchtwerk:'Leuchtwerk',kernlabor:'Kernlabor',atomschmiede:'Atomschmiede',rohstoffamt:'Rohstoffamt',saline:'Alte Saline'};
A.dinge=l=>{
 const o=orte,k=K.karte,p=(x,z)=>V(x,steh(x,z),z);
 for(const id in o.tueren){const [x,z]=o.tueren[id],b=k?.B.find(b=>b.id===id);l.push({id:'t_'+id,art:'tuer',haus:id,pos:p(x,z),hoehe:2.3,r:2.4,name:TUER[id],tun:id==='elementlabor'?'Eintreten':'Anklopfen',feld:b&&[b.door.x,b.door.y]})}
 ['wegweiser','bus','feld','tafel'].forEach((id,i)=>{const [x,z]=o.schilder[id],s=k?.SG[i];l.push({id:'s_'+id,art:'schild',pos:p(x,z),hoehe:id==='tafel'?1.5:2.5,r:2.8,name:SCHILD[id],tun:'Lesen',feld:s&&[s.x,s.y]})});
 for(const i in o.truhen){const [x,z,g]=o.truhen[i],da=!!K.da&&K.B.chestOpen(+i);wechselSetzen('t'+i,da);l.push({id:'c'+i,art:'truhe',nr:+i,g,pos:p(x,z),hoehe:.8,r:2.2,name:'Truhe',tun:'Öffnen',weg:da})}
 for(const q of ALLTAG){const [x,y,z]=o.alltag[q.id];l.push({id:'a_'+q.id,art:'alltag',q,pos:V(x,y-1,z),hoehe:1,r:2.3,name:q.n,tun:'Ansehen',da:!!altW()[q.id]})}
};
// ---------- Wohin geht es weiter? ----------
let z=null,marken=[];
const ding=id=>spiel.dinge.find(d=>d.id===id),hier=(d,l)=>!!d.feld&&l.some(m=>m.x===d.feld[0]&&m.y===d.feld[1]);
A.marke=d=>d===z?null:(d.art==='leute'||d.art==='tuer')&&hier(d,marken)?'auf':d.art==='alltag'&&!d.da?'fund':d.art==='mon'&&d.hungrig?'mon':null;
function plan(){
 if(!K.da)return null;const B=K.B,t=B.offen()[0];if(!B.S().c6.arrived||!(B.S().c6.p.met&1))return ding('dima');
 return t?ding(B.wer(t))||null:B.S().c7.arrived?null:ding('bus6');
}
const VERSUCH=new Set(['n1_schneid','n1_wasser','n1_flamme','n2_halogen','n2_salz','n2_edel','n4_ruth']);               // Auftraege, die man im Labor erledigt
export function stand(){
 if(!K.da){z=null;auftrag('Neonstadt','');return}
 const B=K.B,n=A.kapitel(),w=B.wild(),b=B.buch();marken=B.marks();z=plan();auftrag(n>=5?'Geschafft!':`Kapitel ${n+1} · ${B.kapName(n+1)}`,B.next()||'Die Tafel hängt wieder richtig. Fahr mit Bodo weiter oder erkunde die Stadt.');
 fortschrittZeigen([['buch',b[0]+'/'+b[1],'Stoffe in der Elementkartei'],['mon',w[0]+'/'+w[1],'Stoffmon gefangen'],['beutel',B.beutel(),'Futterbeutel'],['fund',altZahl()+'/'+ALLTAG.length,'Alltagsfunde']],n);
 O.labor.hidden=!B.labLabel();O.labor.classList.toggle('neu',VERSUCH.has(B.offen()[0]));for(const d of spiel.dinge)if(d.art==='truhe')d.weg=B.chestOpen(d.nr);monStand();
}
export const ziel=()=>z;
// ---------- Etwas ansprechen ----------
A.tu=async d=>{const f={leute:sprich,tuer,schild,truhe,alltag:ansehen,mon:treffen}[d.art];if(f)await f(d);await neues()};
async function kern(d){if(!K.da)return;K.B.interact(...d.feld);await warte(40);await kernFrei()}
async function sprich(d){spiel.S.redet=d.f;d.f.spiele('Explain');await kern(d)}
async function tuer(d){if(d.haus==='elementlabor')return A.insLabor();Ton.spiel('klopfen');await kern(d)}
// Eigene Texte: die Pfeile im 2D-Spiel gelten fuer die alte Karte. Vom Wegweiser aus gesehen: vorn die Seite, vor der man steht
const TEXT={
 wegweiser:h=>h.z>orte.schilder.wegweiser[1]?['Geradeaus: Elementarium mit der großen Tafel. Rechts: Elementlabor, Archiv, Atomschmiede und Kernlabor. Links: Leuchtwerk, Elektroladen, Saline und Salzhöhle.','Hinter dir liegt die Lichterstraße mit dem Rohstoffamt, dem Schwimmbad, dem Neonfeld und der Bushaltestelle.']
  :['Geradeaus: Lichterstraße mit dem Rohstoffamt, ganz am Ende die Bushaltestelle. Rechts: Schwimmbad. Links: Neonfeld.','Hinter dir liegt der große Platz mit Elementarium, Elementlabor, Archiv und Leuchtwerk.'],
 bus:()=>['Bushaltestelle. Linie 7 nach Kolbenhausen, Salzhafen, Funkenstadt, Glutheim und Erzberg. Busfahrer Bodo nimmt dich mit.'],
 feld:()=>['Neonfeld. Nachts leuchtet hier der Boden. Vorsicht: wilde Stoffmon!'],
 tafel:()=>A.kapitel()<3?['Die große Tafel des Periodensystems. Jemand hat die Elemente wild durcheinandergehängt …']:['Die große Tafel des Periodensystems.','Jede Spalte ist eine Elementfamilie: Diese Elemente reagieren ähnlich. Jede Zeile heißt Periode.']};
const schild=d=>rede(d.name,TEXT[d.id.slice(2)](spiel.held.pos));
// Nahaufnahme von einem vorher berechneten freien Standpunkt (bau/blick.py); seite: Platz fuer das Fenster lassen (quer rechts, hoch unten)
const ENG={};                                                                                                                                       // kleine Motive naeher heranholen
function nahBild(d,seite){
 const q=ENG[d.id]||1,b=orte.blick[d.id],p=V(b[0],b[1],b[2]),m=b.length>3?V(b[3],b[4],b[5]):V(d.pos.x,d.pos.y+(d.art==='truhe'?.45:d.hoehe),d.pos.z),l=p.distanceTo(m),w=Math.atan2(p.x-m.x,p.z-m.z);
 if(seite){if(innerWidth<innerHeight)m.y-=l*.24*q;else{m.x+=Math.cos(w)*l*.24*q;m.z-=Math.sin(w)*l*.24*q}}schau({p,z:m,fov:46*q,ohneHeld:1,tief:l<8&&d.art!=='truhe'?l:0});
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
 B.onScreen=n=>{if(n==='lab6'&&!spiel.drin)labor.betreten();if(n==='enc')treffen(null)};K.reise=async w=>{Ton.spiel('travel');spiel.merken();O.blende.style.opacity=1;await warte(500);location.href=w};
};
// Nach dem Anflug: beim ersten Mal Name und Hilfe, dann duerfen die Fenster des Kerns kommen
A.begruessung=async()=>{if(!K.da)return;if(spiel.neu){spiel.neu=false;if(K.neu)await name();await hilfe(true)}kernZeigen();stand()};
function name(){return new Promise(r=>{
 const t=tafel('<h2 class="titelschrift">Willkommen</h2><p>Du steigst gerade in Neonstadt aus dem Bus. Wie heißt du?</p><input id="wername" maxlength="24" autocomplete="off" aria-label="Dein Name" placeholder="Dein Name"><button class="voll">Los geht’s</button>'),i=t.querySelector('input'),ok=()=>{const n=i.value.trim().slice(0,24);if(n){K.B.S().name=n;K.B.save()}tafelZu();r()};
 O.zuMachen=ok;t.querySelector('.voll').onclick=ok;i.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')ok()}})}
// ---------- Knoepfe, Menue, Hilfe ----------
const punkt=(z,b,t)=>`<li><i>${zeichen(z)}</i><span><b>${b}</b>${t}</span></li>`;
export function hilfe(erst){return new Promise(r=>{
 const t=tafel(`<h2 class="titelschrift">${erst?'So spielst du':'Hilfe'}</h2><ol>${[
  ['laufen','Laufen','Steuerkreis links unten. Am Computer: W A S D oder die Pfeiltasten.'],
  ['schauen','Umsehen','Zieh mit einem Finger über das Bild. Mit zwei Fingern kommst du näher heran.'],
  ['auftrag','Hinlaufen','Tippe auf das goldene Zeichen, auf Leute oder auf Stoffmon. Dann läufst du von allein hin.'],
  ['kolben','Elementlabor','Hier machst du Versuche. Danach stehen die Stoffe in deiner Elementkartei.'],
  ['fund','Alltagsfunde','Goldene Lichter zeigen dir Elemente im Alltag.'],
  ['mon','Stoffmon','Sie leben auf dem Neonfeld und in der Salzhöhle. Biete ihnen einen Stoff an, den sie mögen.']].map(([z,b,x])=>punkt(z,b,x)).join('')}</ol><p class="leise">Dein Spielstand wird in diesem Browser gespeichert.</p><button class="voll">Los geht’s!</button>`),zu=()=>{tafelZu();r()};O.zuMachen=zu;t.querySelector('.voll').onclick=zu})}
function menue(){
 const t=tafel(`<h2 class="titelschrift">Menü</h2><h3>Tageszeit</h3><div class="reihe zeiten">${REIHE.map(z=>`<button data-z="${z}" class="${W.zeit===z?'an':''}">${zeichen(z,'width="26" height="26"')}<small>${ZEITEN[z].name}</small></button>`).join('')}</div>
 <div class="reihe"><button data-a="team">Team und Aufträge<small>Elementkartei, Abzeichen, Abgabe</small></button><button data-a="funde">Alltagsfunde<small>${altZahl()} von ${ALLTAG.length} gefunden</small></button><button data-a="foto">Foto-Modus<small>ohne Knöpfe umsehen</small></button><button data-a="grafik">Grafik<small>Schönheit oder Tempo</small></button><button data-a="hilfe">Hilfe<small>So spielst du</small></button><button data-a="alt">Bisheriges Neonstadt<small>gleicher Spielstand</small></button></div><button class="voll">Weiter spielen</button>`,{zu:1});
 t.querySelectorAll('[data-z]').forEach(b=>b.onclick=()=>{tafelZu();zeitWechsel(b.dataset.z)});t.querySelector('.voll').onclick=tafelZu;
 const wahl={team(){tafelZu();kernMenue()},funde,foto(){tafelZu();foto(true)},grafik:gueteTafel,hilfe:()=>hilfe(),alt(){K.reise?.('../welt.html?w=6')}};t.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>wahl[b.dataset.a]());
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
