// Verbindung zum 2D-Spiel ("Kern"): Es laeuft unsichtbar mit und liefert Gespraeche, Aufgaben, Labor, Fangen und den Spielstand. Hier: laden, Fenster anpassen, Busfahrt, eigenen Platz merken
import {loadCore} from './kern.js';
import {fensterCss} from './fenster.js';
export const K={da:false,busy:false,B:null,rahmen:null,karte:null,fertig:[],fx:{},laut:null};
// ---------- Platz und Tageszeit merken: die bisherige Welt hat andere Koordinaten, deshalb ein eigener Name ----------
const ORT='stoffmon3d-ort-webgpu-6';
export const gemerkt=(()=>{try{const o=JSON.parse(localStorage.getItem(ORT));return o&&typeof o==='object'?o:{}}catch{return{}}})();
export const merke=o=>{Object.assign(gemerkt,o);try{localStorage.setItem(ORT,JSON.stringify(gemerkt))}catch{}};
// Eigener Code im Namensraum des 2D-Spiels: Labor, Kapitel und Auftraege lesen, das erste Gespraech bis nach der Kamerafahrt zurueckhalten, ein bestimmtes Stoffmon treffen
const ZUSATZ=`
{const B=window.B3D,say0=say,spaet=[];let halt=true;
say=function(){if(halt){spaet.push(arguments);return}return say0.apply(null,arguments)};
Object.assign(B,{los(){halt=false;const l=spaet.shift();spaet.length=0;if(l)say0.apply(null,l)},ui:()=>UI,exps:()=>EXPS6,akt:ACT,kap:()=>c6Ch(),kapName:n=>CH6[Math.min(n,5)].n,offen:()=>TASKS6.filter(t=>t.ch===c6Ch()&&!c6Done(t.id)).map(t=>t.id),
wer:id=>(TASKS6.find(t=>t.id===id)||{}).npc||'',buch:()=>[kart6Count(),KART6.length],wild:()=>[SP6_WILD.filter(sp=>S.caught[sp]).length,SP6_WILD.length],kachel:(x,y)=>M[y]&&M[y][x],erledigt:id=>!!S.c6.ex[id],atom:()=>UI.screen==='bau6'&&UI.ba&&UI.ba.i!==null?UI.ba:null,bauplan:()=>BAU6,
mag:sp=>Object.keys(ENC).some(c=>encTable(c).some(e=>e[0]===sp)),triff(sp){const ch=Object.keys(ENC).find(c=>ENC[c].some(e=>e[0]===sp));if(ch)startEncounter(ch,[[sp,1]])},ton(an){if(SFX.on!==an){SFX.toggle();updateSndBtn()}}});
const zeig0=renderScreen;renderScreen=function(){const d=document.body.dataset,s=UI.screen||'',p=s==='lab6'&&UI.l6?UI.l6.phase:s==='enc'&&UI.enc?UI.enc.phase:'';d.neu=s!==d.s||s==='lab6'&&p!==d.p?1:0;d.s=s;d.p=p;return zeig0.apply(null,arguments)};
let gefeiert=false;const auf0=openScreen;openScreen=function(n){if(n==='c6end'&&B.onFinale&&!gefeiert){gefeiert=true;UI.screen=null;renderScreen();B.onFinale(()=>auf0(n));return}auf0(n);if(B.onScreen)B.onScreen(n)};
const neu0=c6Flush;c6Flush=function(){if(WORLD!==6||DLG||UI.screen||!S.c6.news.length||!B.onNeu)return neu0();B.onNeu(neu0)};
const tts0=TTS.speak,aus0=TTS.stop;TTS.speak=t=>{if(B.onRede)B.onRede(true);return tts0(t)};TTS.stop=()=>{if(B.onRede)B.onRede(false);return aus0()};}
`;
const spielstand=k=>{try{return JSON.parse(localStorage.getItem(k))}catch{return null}};
export async function kernLaden(){
 const alt=spielstand('stoffmon3d-kern'),kolb=spielstand('stoffmon3d-kolbenhausen');K.neu=!(alt&&alt.started)&&!(kolb&&kolb.lab&&kolb.name);window.prompt=()=>'';           // Nach dem Namen fragt die Seite selbst, schoener und spaeter
 const {B,core}=await loadCore(6,ZUSATZ,fensterCss);K.B=B;K.rahmen=core;core.style.visibility='hidden';K.karte=B.map();K.da=true;
 B.onFx=k=>K.fx[k]?.();B.onTravel=w=>{zurueckschreiben();K.reise?.(w===1?'../kolbenhausen.html':w===2?'../salzhafen.html':'../welt.html?w='+w)};B.onRede=an=>K.laut?.(an);
}
// Stufen der Stoffmon in den Spielstand von Kolbenhausen schreiben (nur Arten, die es dort gibt), wie in der bisherigen Welt
export function zurueckschreiben(){const o=spielstand('stoffmon3d-kolbenhausen');if(!K.da||!o||!o.lab||!o.lab.team)return;for(const m of K.B.S().team){const t=o.lab.team.find(t=>t.sp===m.sp);if(t&&m.lvl>t.lvl)t.lvl=m.lvl}try{localStorage.setItem('stoffmon3d-kolbenhausen',JSON.stringify(o))}catch{}}
// Der Kern darf sprechen: ab jetzt sind seine Fenster zu sehen
export const kernZeigen=()=>{if(K.da){K.rahmen.style.visibility='';K.B.los()}};
export function kernTakt(){
 if(!K.da)return;const b=K.B.busy();if(b===K.busy)return;K.busy=b;K.rahmen.style.pointerEvents=b?'auto':'none';document.body.classList.toggle('kern',b);
 if(!b){window.focus();zurueckschreiben();for(const f of K.fertig.splice(0))f()}
}
// Warten, bis alle Fenster und Gespraeche des Kerns zu sind
export const kernFrei=()=>new Promise(r=>{if(!K.da||!K.B.busy())r();else{K.fertig.push(r)}});
