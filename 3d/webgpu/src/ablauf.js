// Spielablauf draussen: wer braucht was, wohin zeigt der Stern, Gespraeche, Schautafeln, Truhe, Bodos Linie 7, kurze Szenen nach geloesten Auftraegen
import * as T from 'three/webgpu';
import {W,U} from './welt.js';
import {steh} from './karte.js';
import {S as SP,P,N,sichern,beutel,weiteste} from './stand.js';
import {MISS,MISS_BY,C2_MAIN,FINAL_AT,C2_SP,COND2,c2Done,caughtC2,c2Items,gespraech} from './regeln.js';
import {HANNE_START,BODO,WELTEN,STATIONEN,FOLGE} from './texte.js';
import {O,zeichen,auftrag,fortschrittZeigen,blende,tafel,tafelZu,rede,melden} from './oberflaeche.js';
import {hilfe} from './buch.js';
import {spiel,ding,schau,TRUHE} from './spiel.js';
import {wechselSetzen} from './stadt.js';
import {wasser} from './wasser.js';
import {funken,feuerwerk} from './effekte.js';
import {begegnung} from './fang.js';
import {labor} from './labor.js';
import {Ton} from './ton.js';
export const A={};const V=(x,y,z)=>new T.Vector3(x,y,z),auf=(x,z,h)=>V(x,steh(x,z)+h,z);
const st=id=>{const m=MISS_BY['npc:'+id];return m?SP.c2.m[m.id]||0:0},pruefung=()=>c2Done()>=FINAL_AT&&!SP.c2.m.fin,futter=sp=>c2Items().some(COND2[sp].f);
// Wer hat ein Ausrufezeichen?
A.wartet=d=>P.metHanne&&(d.art==='leute'&&(d.id==='hanne'?pruefung():d.id!=='bus'&&!st(d.id))||d.art==='mon'&&!SP.caught[d.id]&&futter(d.id));
// ---------- Wohin zeigt der goldene Stern? ----------
let z=null,zt=0;
const weitWeg=d=>{const p=spiel.held.pos;return Math.hypot(d.pos.x-p.x,d.pos.z-p.z)},naechstes=l=>l.sort((a,b)=>weitWeg(a)-weitWeg(b))[0];
function plan(){
 if(!P.metHanne)return{d:ding('hanne'),t:'Willkommen!',x:'Sprich mit Hafenmeisterin Hanne.'};
 const o=MISS.find(m=>SP.c2.m[m.id]===1);if(o)return{d:ding('labor'),t:o.id==='fin'?'Große Prüfung':'Auftrag für '+ding(o.npc).f.l.k,x:`Trenne „${o.g}“ im Trennlabor.`,lab:1};
 if(pruefung())return{d:ding('hanne'),t:'Große Prüfung',x:'Geh zu Hafenmeisterin Hanne am Hafenamt.'};
 const mon=spiel.dinge.filter(d=>d.art==='mon'&&!SP.caught[d.id]&&futter(d.id)),leute=C2_MAIN.filter(m=>!SP.c2.m[m.id]).map(m=>ding(m.npc)),d=SP.c2.medal&&mon.length?naechstes(mon):naechstes([...mon,...leute]);
 if(d)return d.art==='mon'?{d,t:'Hungriges Stoffmon',x:`Biete ${d.name} den passenden Reinstoff an.`}:{d,t:'Hilf im Hafen',x:`Sprich mit ${d.name}.`};
 const s=FOLGE.find(k=>!N.siegel.includes(k));if(s)return{d:ding(s),t:'Weg des Salzes',x:{saline:'Lies die Schautafel an der Saline.',gradier:'Lies die Schautafel am Gradierwerk.',siede:'Lies die Schautafel am Siedehaus.'}[s]};
 if(!N.truhe)return{d:ding('truhe'),t:'Weg des Salzes',x:'Öffne die alte Salztruhe am Hafenamt.'};
 return{d:ding('bus'),t:'Geschafft!',x:'Fahr mit Bodo weiter oder erkunde den Hafen.'};
}
export function stand(){
 z=plan();zt=W.t;auftrag(z.t,z.x);O.labor.classList.toggle('neu',!!z.lab);O.labor.hidden=!MISS.some(m=>SP.c2.m[m.id]);
 fortschrittZeigen([['auftrag',c2Done()+'/7','Aufträge erledigt'],['mon',caughtC2()+'/4','Stoffmon gefangen'],['beutel',beutel(0),'Futterbeutel']],N.siegel.length&&!N.truhe?FOLGE.map(k=>[k,N.siegel.includes(k),STATIONEN[k].siegel]):null);
}
export function ziel(){if(!z)return null;if(W.t-zt>4&&!O.offen()){zt=W.t;const n=plan();if(n.d!==z.d&&weitWeg(n.d)<weitWeg(z.d)*.45)stand()}return z.d}
// ---------- Etwas ansprechen ----------
A.tu=async d=>{
 if(d.art==='leute')return sprich(d);if(d.art==='mon')return begegnung(d);if(d.art==='tafel')return lies(d);if(d.art==='truhe')return truhe(d);
 P.done.add('d_lab');sichern();return A.insLabor();
};
async function sprich(d){
 const f=d.f,l=f.l;spiel.S.redet=f;f.spiele('Explain');P.leute.add(d.id);P.done.add(d.id);sichern();
 if(d.id==='bus'){
  const mit=!!SP.c2.medal,w=weiteste(),k=await rede(l.n,[mit?BODO.mit:BODO.ohne],{wahl:[['Nach Kolbenhausen fahren','../kolbenhausen.html'],...(mit?[['Nach Funkenstadt fahren','../welt.html?w=3']]:[]),...(mit&&w>3?[['Nach '+WELTEN[w]+' fahren','../welt.html?w='+w]]:[]),['Hierbleiben','']]});
  if(k){Ton.spiel('travel');spiel.merken();O.blende.style.opacity=1;setTimeout(()=>{location.href=k},500);await new Promise(()=>{})}
  return}
 if(d.id==='hanne'&&!P.metHanne){await rede(l.n,HANNE_START);P.metHanne=true;sichern();return}
 const war=st(d.id),L=gespraech(d.id);if(war===2&&l.wissen)L.push(...l.wissen);await rede(l.n,L);
}
async function lies(d){
 const s=d.s,[a,b]=s.d,q=-b,r=a;schau({p:V(d.pos.x+a*2.35+q*.5,d.pos.y+1.5,d.pos.z+b*2.35+r*.5),z:V(d.pos.x,d.pos.y+1.02,d.pos.z),fov:48,ohneHeld:1});P.done.add(d.id);
 try{const da=N.siegel.includes(d.id);if(da)await rede(s.n,[...s.t,s.a[0][1]]);else{await rede(s.n,s.t,{frage:{f:s.f,a:s.a}});N.siegel.push(d.id);sichern();funken(V(d.pos.x+a*.5,d.pos.y+1.3,d.pos.z+b*.5));Ton.spiel('item');melden(N.siegel.length<3?`${s.siegel} erhalten (${N.siegel.length} von 3)`:'Alle drei Siegel! Öffne die alte Salztruhe am Hafenamt.',s.siegel&&d.id)}}
 finally{schau(null)}
}
async function truhe(d){
 schau({p:V(TRUHE.x-2.5,3.35,TRUHE.z+1.5),z:V(TRUHE.x,2.0,TRUHE.z-.05),fov:46,ohneHeld:1});
 try{
  if(N.truhe)return void await rede('Alte Salztruhe',['Die Truhe ist offen. Du kennst den Weg des Salzes: verdunsten, konzentrieren, eindampfen.']);
  if(N.siegel.length<3)return void await rede('Alte Salztruhe',['Die Truhe ist mit drei Siegeln verschlossen: Sonne, Wind und Feuer.','Du bekommst sie auf dem „Weg des Salzes“. Lies dafür die Schautafeln an der Saline, am Gradierwerk und am Siedehaus.']);
  N.truhe=1;const n=beutel(1);sichern();Ton.spiel('fanfare');for(let i=0;i<3;i++)setTimeout(()=>funken(TRUHE,i?1.5:1),i*420);await new Promise(r=>setTimeout(r,1500));
  const t=tafel(`<h2 class="titelschrift">Salzmeister</h2><div>Die Truhe ist offen. Du hast den Weg des Salzes geschafft!</div><ol><li><i>${zeichen('saline')}</i><span><b>Verdunsten</b>Sonne und Wind nehmen das Wasser mit.</span></li><li><i>${zeichen('gradier')}</i><span><b>Konzentrieren</b>Im Gradierwerk wird die Sole immer salziger.</span></li><li><i>${zeichen('siede')}</i><span><b>Eindampfen</b>In der Pfanne bleibt festes Salz zurück.</span></li></ol><div>In der Truhe liegt 1 Futterbeutel für dich. Du hast jetzt ${n}.</div><button class="voll">Weiter erkunden</button>`);
  await new Promise(r=>{t.querySelector('.voll').onclick=r;O.zuMachen=r});tafelZu();
 }finally{schau(null)}
}
// ---------- Trennlabor betreten und danach zeigen, was sich im Hafen veraendert hat ----------
const geloest=()=>MISS.filter(m=>SP.c2.m[m.id]===2).map(m=>m.id);
A.insLabor=async()=>{const vor=geloest();spiel.merken();await labor.betreten();const neu=geloest().filter(k=>!vor.includes(k));for(const k of neu)await zeigen(k);stand();spiel.merken()};
const BILD={ // Kamera, Blickpunkt, Ort der Funken
 m1:()=>[V(7.9,3.5,-8.6),V(12.1,2.45,-11.7),V(12.7,2.6,-12.6)],m2:()=>[auf(.4,50.7,1.9),auf(3.2,54.0,.75),auf(3.9,53.5,1.3)],m3:()=>[V(7.6,3.5,11.0),V(11.3,2.55,12.8),V(11.4,3.3,12.2)],
 m4:()=>[V(-17.0,3.6,11.0),V(-12.7,2.35,10.2),V(-11.8,2.7,11.1)],m5:()=>[V(-41.3,4.4,12.5),V(-48.2,1.0,9.4),V(-46.3,2.6,8.7)],m6:()=>[auf(37.3,-3.2,1.95),auf(33.2,-5.7,.9),auf(32.4,-6.2,1.3)],
 m7:()=>[V(15.2,steh(15.2,56.6)+1.8,56.6),auf(19.2,54.0,.8),auf(18.1,53.4,1.2)],fin:()=>[V(8.9,3.7,-37.6),V(13.7,2.75,-41.0),V(12.6,3.0,-41.7)],
};
async function zeigen(id){
 const m=MISS_BY[id],f=ding(m.npc).f,[p,b,o]=BILD[id]();
 await blende(async()=>{wechselSetzen(id,true);if(id==='m5')wasser.oel.value=0;schau({p,z:b,fov:50,ohneHeld:1},true);O.hud.classList.remove('an');f.spiele('Greet');await new Promise(r=>setTimeout(r,250))});
 funken(o,1.3);setTimeout(()=>f.spiele('Explain'),2300);
 if(id==='fin'){feuerwerk();await rede(f.l.n,[m.thanks,'Heute Abend feiern wir das Hafenfest! Die Farben im Feuerwerk kommen übrigens von Salzen: Natriumsalze leuchten gelb, Kupfersalze grün bis blau.'])}
 else await rede(f.l.n,[m.thanks,...(f.l.wissen||[]).slice(0,1)]);
 await blende(async()=>{f.spiele('Idle');schau(null,true)});
}
// Beim ersten Mal nach dem Anflug: kurze Hilfe
A.begruessung=()=>{if(spiel.neu){spiel.neu=false;hilfe(true)}};
