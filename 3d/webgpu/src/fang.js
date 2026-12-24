// Kuesten-Stoffmon anfuettern: Nahaufnahme, Geduld (Herzen), Futter aus dem Rucksack anbieten, fangen
import * as T from 'three/webgpu';
import {W,U} from './welt.js';
import {frei,steh} from './karte.js';
import {K2,COND2,c2Items,Fang} from './regeln.js';
import {S as SP} from './stand.js';
import {O,glas,warte,trenn} from './oberflaeche.js';
import {spiel,schau} from './spiel.js';
import {funken,futterFlug} from './effekte.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),esc=t=>String(t).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const BLICK={salzling:2.6,sandkrab:1.75,destillo:2.5,ferrox:2.75};   // aus diesen Richtungen steht nichts vor der Kamera
export async function begegnung(d){
 const f=d.f,h=spiel.held,e=O.fang;let a=Math.atan2(h.pos.x-f.pos.x,h.pos.z-f.pos.z);if(!isFinite(a))a=0;f.fest=true;f.spiele('Idle');Fang.start(d.id,d.name);O.hud.classList.remove('an');
 // Feste Kamerarichtung; das Stoffmon dreht sich zur Kamera, der Forscher ist nur zu sehen, wenn er nicht davor steht. Es steht immer mitten im freien Teil des Bildes ueber der Auswahl, egal wie hoch die gerade ist
 const hoch=innerWidth<innerHeight,l=Math.max(hoch?3.6:3.1,f.hoehe*3.7),m=V(f.pos.x,f.pos.y+f.hoehe*.36,f.pos.z),w=(spiel.blickwinkel??BLICK)[d.id],davor=Math.cos(a-w)>.5,alt=f.pos.clone(),p=V(m.x+Math.sin(w)*l,0,m.z+Math.cos(w)*l);p.y=Math.max(steh(p.x,p.z)+.55,f.pos.y+.95);f.schaut=V(m.x+Math.sin(w-.32),0,m.z+Math.cos(w-.32));if(f.rest){alt.x-=f.rest.x;alt.z-=f.rest.z;f.rest=null}
 const zeigen=()=>{const h=innerHeight,mitte=1-(h*.07+e.offsetTop)/h;schau({p,z:V(m.x,p.y+l*Math.tan(Math.atan2(m.y-p.y,l)-Math.atan(mitte*Math.tan((hoch?27.5:22)*Math.PI/180))),m.z),fov:44,tief:p.distanceTo(m),ohneHeld:davor})};
 const futterOrt=()=>V(f.pos.x,f.pos.y+f.hoehe*.45,f.pos.z);let zu=null;
 const mal=()=>{const F=Fang,L=c2Items(),n=esc(d.name);
  e.innerHTML=`<header><b>${F.phase==='caught'?'Gefangen!':F.phase==='fled'?n:(SP.caught[d.id]?'':'Wildes ')+n}</b><span class="herzen" aria-label="Geduld: ${F.hearts} von 3">${[0,1,2].map(i=>`<i class="${i<F.hearts?'':'weg'}">♥</i>`).join('')}</span></header>`+
   (F.phase==='offer'?`<p>${n} schnuppert neugierig. Es frisst nur <b>${COND2[d.id].t}</b>.</p>`:F.phase==='fled'?`<p>${n} ist weggelaufen.</p>`:'')+
   F.msgs.map(m=>`<p class="melde ${m[0]}">${m[1]}</p>`).join('')+
   (F.phase==='fled'?`<p>Kein Problem – ${n} kommt bald zurück. Trenne vorher im Trennlabor ein Gemisch, dann hast du passende Reinstoffe.</p>`:'')+
   (F.phase!=='offer'?'<button class="voll" data-w="1">Weiter</button>':(L.length?`<div class="regal" role="group" aria-label="Was bietest du an?">${L.map(i=>`<button data-i="${i.id}">${glas(i.g?i.m.comps().map(c=>K2[c.k].col):[K2[i.k].col],i.g)}<span>${trenn(esc(i.n))}<small>${i.g?'Gemisch':'Reinstoff'}</small></span></button>`).join('')}</div>`:'<p class="melde">Du hast noch nichts dabei. Hol dir Aufträge im Hafen und trenne Gemische im Trennlabor – so bekommst du Reinstoffe.</p>')+'<button class="leise" data-f="1">Weglaufen</button>');
  e.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>biete(b.dataset.i));const w_=e.querySelector('[data-w]'),g=e.querySelector('[data-f]');if(w_){w_.onclick=()=>zu();w_.focus({preventScroll:true})}if(g)g.onclick=()=>{Fang.weg();flucht();mal()};zeigen()};
 const flucht=()=>{for(const o of [2.5,-2.5,2,-2,3.1,1.5,-1.5]){const x=f.pos.x+Math.sin(w+o)*2.6,z=f.pos.z+Math.cos(w+o)*2.6;if(frei(x,z)){f.flucht={x,z,r:w+o,t:0};break}}};
 let sperre=false;const biete=async id=>{if(sperre)return;sperre=true;try{const it=c2Items().find(x=>x.id===id),farbe=it.g?'#b9ab98':K2[it.k].col,y=e.scrollTop;e.classList.add('wartet');futterFlug(V(h.pos.x,h.pos.y+1.15,h.pos.z),futterOrt(),farbe);await warte(850);
   const r=Fang.biete(id);if(r==='ja'){f.hopp=true;funken(futterOrt(),1.2);setTimeout(()=>funken(futterOrt(),1.6),500);setTimeout(()=>{f.hopp=false},2600)}else{f.nein=W.t;if(r==='weg')flucht()}e.classList.remove('wartet');mal();e.scrollTop=y}finally{sperre=false}};
 // Gras um das Stoffmon beiseite, Kopfschuetteln und Weglaufen
 const takt=dt=>{U.held.value.copy(m);U.druck.value=1.9;const zu=Math.atan2(m.x-h.pos.x,m.z-h.pos.z)-h.dreh;h.dreh+=Math.atan2(Math.sin(zu),Math.cos(zu))*(1-Math.exp(-dt*7));if(f.nein){const t=W.t-f.nein;if(t<.9)f.dreh+=Math.cos(t*21)*dt*6*(1-t/.9);else f.nein=0}if(f.flucht){f.flucht.t+=dt;const k=1-Math.exp(-dt*3.2);f.dreh+=Math.atan2(Math.sin(f.flucht.r-f.dreh),Math.cos(f.flucht.r-f.dreh))*(1-Math.exp(-dt*12));f.pos.x+=(f.flucht.x-f.pos.x)*k;f.pos.z+=(f.flucht.z-f.pos.z)*k}};W.takt.push(takt);
 mal();e.classList.add('an');try{await new Promise(r=>{zu=r;O.zuMachen=()=>{if(sperre)return;if(Fang.phase==='offer')Fang.weg();r()}})}
 finally{O.zuMachen=null;e.classList.remove('an');U.druck.value=1;O.hud.classList.add('an');W.takt.splice(W.takt.indexOf(takt),1);f.fest=f.hopp=false;f.schaut=null;f.flucht=null;f.rest={x:f.pos.x-alt.x,z:f.pos.z-alt.z};f.dreh=f.art==='seit'?f.grund:f.dreh;schau(null)}
}
