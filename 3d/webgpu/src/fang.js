// Kuesten-Stoffmon anfuettern: Nahaufnahme, Geduld (Herzen), Futter aus dem Rucksack anbieten, fangen
import * as T from 'three/webgpu';
import {W} from './welt.js';
import {frei,steh} from './karte.js';
import {K2,COND2,c2Items,Fang} from './regeln.js';
import {S as SP} from './stand.js';
import {O,glas,warte} from './oberflaeche.js';
import {spiel,schau} from './spiel.js';
import {funken,futterFlug} from './effekte.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),esc=t=>String(t).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
export async function begegnung(d){
 const f=d.f,h=spiel.held,e=O.fang;let a=Math.atan2(h.pos.x-f.pos.x,h.pos.z-f.pos.z);if(!isFinite(a))a=0;f.fest=true;f.spiele('Idle');Fang.start(d.id,d.name);O.hud.classList.remove('an');
 // Kamera schraeg neben dem Forscher; das Stoffmon steht im oberen Teil des Bildes, unten ist Platz fuer die Auswahl
 const hoch=innerWidth<innerHeight,w=a+.42,l=hoch?3.6:3.1,p=V(f.pos.x+Math.sin(w)*l,0,f.pos.z+Math.cos(w)*l);p.y=Math.max(steh(p.x,p.z)+.55,f.pos.y+.95);schau({p,z:V(f.pos.x,f.pos.y+f.hoehe*(hoch?.05:.12)-.10,f.pos.z),fov:44,tief:p.distanceTo(f.pos)});
 const futterOrt=()=>V(f.pos.x,f.pos.y+f.hoehe*.45,f.pos.z);let zu=null;
 const mal=()=>{const F=Fang,L=c2Items(),n=esc(d.name);
  e.innerHTML=`<header><b>${F.phase==='caught'?'Gefangen!':F.phase==='fled'?n:(SP.caught[d.id]?'':'Wildes ')+n}</b><span class="herzen" aria-label="Geduld: ${F.hearts} von 3">${[0,1,2].map(i=>`<i class="${i<F.hearts?'':'weg'}">♥</i>`).join('')}</span></header>`+
   (F.phase==='offer'?`<p>${n} schnuppert neugierig. Es frisst nur <b>${COND2[d.id].t}</b>.</p>`:F.phase==='fled'?`<p>${n} ist weggelaufen.</p>`:'')+
   F.msgs.map(m=>`<p class="melde ${m[0]}">${m[1]}</p>`).join('')+
   (F.phase==='fled'?`<p>Kein Problem – ${n} kommt bald zurück. Trenne vorher im Trennlabor ein Gemisch, dann hast du passende Reinstoffe.</p>`:'')+
   (F.phase!=='offer'?'<button class="voll" data-w="1">Weiter</button>':(L.length?`<div class="regal" role="group" aria-label="Was bietest du an?">${L.map(i=>`<button data-i="${i.id}">${glas(i.g?i.m.comps().map(c=>K2[c.k].col):[K2[i.k].col],i.g)}<span>${esc(i.n)}<small>${i.g?'Gemisch':'Reinstoff'}</small></span></button>`).join('')}</div>`:'<p class="melde">Du hast noch nichts dabei. Hol dir Aufträge im Hafen und trenne Gemische im Trennlabor – so bekommst du Reinstoffe.</p>')+'<button class="leise" data-f="1">Weglaufen</button>');
  e.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>biete(b.dataset.i));const w_=e.querySelector('[data-w]'),g=e.querySelector('[data-f]');if(w_){w_.onclick=()=>zu();w_.focus({preventScroll:true})}if(g)g.onclick=()=>{Fang.weg();flucht();mal()}};
 const flucht=()=>{const w=a+Math.PI;for(const o of [0,.7,-.7,1.4,-1.4]){const x=f.pos.x+Math.sin(w+o)*2.6,z=f.pos.z+Math.cos(w+o)*2.6;if(frei(x,z)){f.flucht={x,z,t:0};break}}};
 let sperre=false;const biete=async id=>{if(sperre)return;sperre=true;try{const it=c2Items().find(x=>x.id===id),farbe=it.g?'#b9ab98':K2[it.k].col,y=e.scrollTop;e.classList.add('wartet');futterFlug(V(h.pos.x,h.pos.y+1.15,h.pos.z),futterOrt(),farbe);await warte(850);
   const r=Fang.biete(id);if(r==='ja'){f.hopp=true;funken(futterOrt(),1.2);setTimeout(()=>funken(futterOrt(),1.6),500);setTimeout(()=>{f.hopp=false},2600)}else{f.nein=W.t;if(r==='weg')flucht()}e.classList.remove('wartet');mal();e.scrollTop=y}finally{sperre=false}};
 // Kopfschuetteln und Weglaufen
 const takt=dt=>{if(f.nein){const t=W.t-f.nein;if(t<.9)f.dreh+=Math.cos(t*21)*dt*6*(1-t/.9);else f.nein=0}if(f.flucht){f.flucht.t+=dt;const k=1-Math.exp(-dt*3.2);f.dreh+=Math.atan2(Math.sin(a+Math.PI-f.dreh),Math.cos(a+Math.PI-f.dreh))*(1-Math.exp(-dt*12));f.pos.x+=(f.flucht.x-f.pos.x)*k;f.pos.z+=(f.flucht.z-f.pos.z)*k}};W.takt.push(takt);
 mal();e.classList.add('an');try{await new Promise(r=>{zu=r;O.zuMachen=()=>{if(sperre)return;if(Fang.phase==='offer')Fang.weg();r()}})}
 finally{O.zuMachen=null;e.classList.remove('an');O.hud.classList.add('an');W.takt.splice(W.takt.indexOf(takt),1);f.fest=f.hopp=false;f.flucht=null;f.x0=f.art==='sucht'||f.art==='huepf'?f.x0:f.x0;if(f.art==='steht'){f.pos.set(f.x0,steh(f.x0,f.z0),f.z0)}f.dreh=f.art==='seit'?f.grund:f.dreh;schau(null)}
}
