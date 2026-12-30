// Gemeinsamer Zustand + kleine Helfer
import * as T from 'three/webgpu';
import {uniform,vec4,max,smoothstep} from 'three/tsl';
export const W={fehler:[],q:new URLSearchParams(location.search),takt:[],zeit:'abend',t:0,dt:0};
export const BASIS=new URL('./assets/',document.baseURI||location.href).href;
const GEMEINSAM=new URL('../webgpu/assets/',document.baseURI||location.href).href,woher=n=>new URL(n,EIGENE.includes(n)?BASIS:GEMEINSAM);
export const U={ // Werte, die alle Shader teilen
 sonne:uniform(new T.Vector3(0,1,0)),sonneFarbe:uniform(new T.Color(1,1,1)),drehung:uniform(0),himmel:uniform(new T.Color(1,1,1)),
 nebelDichte:uniform(.002),nebelHoehe:uniform(25),nebelFarbe:uniform(new T.Color()),nebelSonne:uniform(new T.Color()),
 nass:uniform(.5),lampen:uniform(0),grube:uniform(0),fenster:uniform(0),fensterHell:uniform(1),see:uniform(new T.Color()),scheibe:uniform(0),zeit:uniform(0),dt:uniform(.016),
 wind:uniform(new T.Vector3(.86,0,-.32)),windStaerke:uniform(1),held:uniform(new T.Vector3(0,-99,0)),druck:uniform(1),umgebung:uniform(1),glut:uniform(1),loch:uniform(0),
 k1:uniform(0),k2:uniform(0),k3:uniform(0),k4:uniform(0),frei:uniform(0),grenze:uniform(-100),grenzeWeich:uniform(1.6),hang:uniform(new T.Vector2()),dunstDichte:uniform(0),dunstHoehe:uniform(2.5),fernSonne:uniform(new T.Vector3(1,0,0)),sonneTan:uniform(.2),schnee:uniform(0),welle:uniform(-200),schale:uniform(0),schaleOrt:uniform(new T.Vector3(-30,10.6,-8)),weit:uniform(110),brunnen:uniform(1),laborblitz:uniform(0),blitz:uniform(new T.Vector4(0,0,0,0)),blitzFarbe:uniform(new T.Vector3(1,1,1)),   // k1 bis k4: was das Kapitel in Gang gesetzt hat (1 Bergwerk und Salzlabor, 2 Schmiede, 3 Gitterwerk, 4 Sole und Siedehaus), frei: Hauptstrasse geraeumt, grenze: Hoehe der Schattengrenze am Morgen, schnee: es schneit, welle: noerdlich von diesem z brennen die Grubenlampen noch nicht (Szene nach Kapitel 1), schale: Schein der Esse, weit: Sichtweite fuer Kleinkram
};
// Morgens liegt das Tal im Schatten des Berges. Die Grenze zum Sonnenlicht (U.grenze: Hoehe in der Stadtmitte) sinkt mit jedem Kapitel; zur Sonne hin liegt sie hoeher. Das Sonnenlicht selbst rechnet start.js damit aus, wer U.sonneFarbe direkt benutzt, nimmt sonneAuf dazu
export const sonneAuf=P=>smoothstep(-1,1,P.y.sub(U.grenze).sub(P.x.mul(U.hang.x).add(P.z.mul(U.hang.y)).clamp(-26,26)).div(U.grenzeWeich));
// Merkmale fuer die Glaettung ueber mehrere Bilder (bau/buendeln.mjs): das Licht wird so hell wie c, nur die Deckkraft sagt, was es ist. funkeln = kleines, schnelles Licht (Funken, Flammen, Feuerwerk), schein = weicher Lichtschein
const merkmal=(c,k,hoch)=>{const v=c.toVar(),a=max(v.r,v.g,v.b).mul(k).clamp(.01,hoch).toVar();return vec4(v.div(a),a)};
export const funkeln=c=>merkmal(c,200,64),schein=c=>merkmal(c,20,4);
let offen=0,fertig=0;const hoerer=[];
export function fortschritt(f){hoerer.push(f)}
function melde(){for(const f of hoerer)f(fertig,offen)}
export async function lade(name,art='arrayBuffer',gewicht=1){
 offen+=gewicht;melde();
 for(let k=0;;k++){try{const r=await fetch(woher(name));if(!r.ok)throw new Error(name+' '+r.status);const d=await r[art]();fertig+=gewicht;melde();return d}
  catch(e){if(k>2)throw e;await new Promise(r=>setTimeout(r,500*(k+1)))}}
}
export async function entpacke(name,gewicht=1){const b=await lade(name+'.gz','arrayBuffer',gewicht),k=new Uint8Array(b,0,2);if(k[0]!==31||k[1]!==139)return b;   // schon vom Server oder Browser entpackt
 return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}
export async function schritt(p,gewicht=1){offen+=gewicht;melde();const r=await p;fertig+=gewicht;melde();return r}
export const klemm=(v,a,b)=>v<a?a:v>b?b:v;
export const misch=(a,b,t)=>a+(b-a)*t;
export const sanft=(a,b,v)=>{const t=klemm((v-a)/(b-a),0,1);return t*t*(3-2*t)};
export function zufall(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
