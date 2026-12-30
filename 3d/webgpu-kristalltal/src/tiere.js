// Tiere in Kristalltal: Dohlen auf dem Salinenturm, auf Daechern und am Markt, Gaemsen an den Haengen, Kuehe am Leckstein, Schneehasen, Enten in der offenen Rinne am Steg, eine Katze im Warmen (Netze und Bewegungen: bau/tiere.py). Dazu drei Kinder, die auf dem See Schlittschuh laufen
import * as T from 'three/webgpu';
import {W,klemm,sanft} from './welt.js';
import {hoehe} from './gelaende.js';
import {frei,steh} from './karte.js';
import {Figur} from './figuren.js';
import {stadt} from './stadt.js';
import {Ton} from './ton.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),zuf=(a,b)=>a+Math.random()*(b-a),winkel=a=>Math.atan2(Math.sin(a),Math.cos(a)),eins=l=>l[Math.random()*l.length|0];
let held,rennt=0;const lebt=[];
export const tierwelt={figuren:[],kinder:[]};
const tier=(name,x,y,z,o={})=>{const f=new Figur(name,{fern:o.fern||42,dreh:o.dreh??zuf(0,6.28),s:o.s});f.nah=o.nah||9;f.wurf=o.wurf||16;f.schnell=o.schnell||8;f.schatten=o.schatten??.9;f.pos.set(x,y,z);f.wurzel.rotation.order='YXZ';f.z=zuf(0,3);tierwelt.figuren.push(f);return f};
const weit=f=>Math.hypot(held.pos.x-f.pos.x,held.pos.z-f.pos.z),wende=(f,w,dt,k=5)=>{f.dreh+=winkel(w-f.dreh)*(1-Math.exp(-dt*k))},gerade=(f,dt)=>{const r=f.wurzel.rotation,k=Math.exp(-dt*9);r.x*=k;r.z*=k};
// am Hang: Koerper nach dem Boden neigen (e = halbe Koerperlaenge)
const neige=(f,dt,e,quer=0)=>{const {x,z}=f.pos,nx=steh(x-e,z)-steh(x+e,z),nz=steh(x,z-e)-steh(x,z+e),s=Math.sin(f.dreh),c=Math.cos(f.dreh),r=f.wurzel.rotation,k=1-Math.exp(-dt*8);r.x+=(Math.atan((nx*s+nz*c)/(2*e))-r.x)*k;if(quer)r.z+=(-Math.atan((nx*c-nz*s)/(2*e))-r.z)*k};
// geht auf (x,z) zu und weicht Hindernissen aus; wahr = angekommen oder kein Weg
const lauf=(f,x,z,v,dt,{clip='Walk',takt=1,nah=.4,gut=frei,dreht=3}={})=>{
 const dx=x-f.pos.x,dz=z-f.pos.z,l=Math.hypot(dx,dz);if(l<nah)return true;const w=Math.atan2(dx,dz);let g=null;for(const b of [0,.45,-.45,.9,-.9,1.5,-1.5])if([.5,1.1].every(q=>gut(f.pos.x+Math.sin(w+b)*q,f.pos.z+Math.cos(w+b)*q))){g=w+b;break}
 if(g===null)return true;wende(f,g,dt,dreht);const nx=f.pos.x+Math.sin(f.dreh)*v*dt,nz=f.pos.z+Math.cos(f.dreh)*v*dt;if(gut(nx,nz)){f.pos.x=nx;f.pos.z=nz}f.spiele(clip);f.tempo=takt;return false};
// ---------- Flug: Bogen von hier nach b. hoch = Meter ueber dem hoeheren Ende, dx/dz = Umweg zur Seite ----------
function starte(f,b,{hoch=3,dx=0,dz=0,tempo=7,warte=0}){
 const a=f.pos.clone(),l=a.distanceTo(b);f.flug={a,b,c:a.clone().lerp(b,.12).add(V(dx,hoch+Math.max(0,b.y-a.y),dz)),d:a.clone().lerp(b,.88).add(V(dx,hoch*.8+Math.max(0,a.y-b.y),dz)),t:-warte,dauer:Math.max(1.4,(l+hoch*1.6+Math.hypot(dx,dz))/tempo),laut:false}}
const _d=V(0,0,0);
function fliege(f,dt,gleitet){
 const g=f.flug,p=f.pos;g.t+=dt;if(g.t<0)return false;if(!g.laut){g.laut=true;Ton.tier('flattern',p.x,p.z)}
 const x=Math.min(1,g.t/g.dauer),u=x*.55+sanft(0,1,x)*.45,v=1-u,{a,b,c,d}=g;for(const k of ['x','y','z']){_d[k]=(c[k]-a[k])*v*v+2*(d[k]-c[k])*u*v+(b[k]-d[k])*u*u;p[k]=a[k]*v*v*v+3*c[k]*v*v*u+3*d[k]*v*u*u+b[k]*u*u*u}
 const h=Math.hypot(_d.x,_d.z),alt=f.dreh,r=f.wurzel.rotation,k=1-Math.exp(-dt*7),br=sanft(.84,.96,x);if(h>.05)wende(f,Math.atan2(_d.x,_d.z),dt,8);
 r.x+=(klemm(-Math.atan2(_d.y,h)*.7,-.7,.5)*(1-br)-.6*br-r.x)*k;r.z+=(klemm(-winkel(f.dreh-alt)/Math.max(dt,.001)*.16,-.8,.8)*(1-br)-r.z)*k;
 f.fussY=frei(p.x,p.z)?steh(p.x,p.z):hoehe(p.x,p.z);f.spiele(gleitet&&x>.24&&x<.82&&_d.y<h*.22?'Gleit':'Flug');
 if(x<1)return false;f.flug=null;f.fussY=undefined;f.spiele('Idle');f.z=zuf(1,4);return true;
}
// ---------- Dohlen auf Daechern, Laternen und Mauern: schauen sich um, rufen, wechseln ab und zu den Platz ----------
const belegt=new Set;
function dohle(){
 const plaetze=stadt.info.sitze,leer=()=>plaetze.filter(p=>!belegt.has(p));let platz=eins(leer()),blick=zuf(0,6.28),bleibt=zuf(12,70);belegt.add(platz);const f=tier('dohle',...platz,{fern:60,nah:12});
 lebt.push(dt=>{
  if(f.flug){if(fliege(f,dt,true))blick=f.dreh;return}
  gerade(f,dt);f.z-=dt;bleibt-=dt;const nah=weit(f)<2.7&&Math.abs(held.pos.y-f.pos.y)<3;
  if(nah||bleibt<0&&W.zeit!=='nacht'){const w=leer().filter(p=>Math.hypot(p[0]-held.pos.x,p[2]-held.pos.z)>8&&Math.hypot(p[0]-f.pos.x,p[2]-f.pos.z)>5);bleibt=zuf(25,95);if(w.length){belegt.delete(platz);platz=eins(w);belegt.add(platz);if(nah)Ton.tier('dohle',f.pos.x,f.pos.z);starte(f,V(...platz),{hoch:zuf(3,6),dx:zuf(-4,4),dz:zuf(-3,3),tempo:zuf(6.8,8.6)});return}}
  if(f.z<0){const r=Math.random();if(f.ziel!=='Idle'){f.spiele('Idle');f.z=zuf(3,9)}else if(r<.35){f.spiele('Putz');f.z=2.95}else if(r<.55&&W.zeit!=='nacht'){f.spiele('Ruf');f.z=1.45;Ton.tier('dohle',f.pos.x,f.pos.z)}else{blick=f.dreh+zuf(-1.2,1.2);f.z=zuf(2,6)}}
  wende(f,blick,dt,2.2)});
}
// ---------- Schwarm am Markt: pickt und laeuft; rennt jemand hinein, fliegt er zu einem anderen Platz ----------
const PLAETZE=[[-5,-9.5],[9.5,-4],[11,9.5],[-5,12.8],[-14.5,-3]];
function schwarm(n){
 let ort=0;const F=[],punkt=r=>{for(let i=0;i<20;i++){const a=zuf(0,6.28),l=Math.sqrt(Math.random())*r,x=PLAETZE[ort][0]+Math.cos(a)*l,z=PLAETZE[ort][1]+Math.sin(a)*l;if(frei(x,z)&&F.every(f=>Math.hypot((f.flug?.b||f.pos).x-x,(f.flug?.b||f.pos).z-z)>.36))return V(x,steh(x,z),z)}const [x,z]=PLAETZE[ort];return V(x,steh(x,z),z)};
 for(let i=0;i<n;i++){const p=punkt(2);F.push(tier('dohle',p.x,p.y,p.z,{fern:46,nah:9,schnell:14}))}
 const auf=()=>{const w=PLAETZE.map((p,i)=>i).filter(i=>i!==ort&&Math.hypot(PLAETZE[i][0]-held.pos.x,PLAETZE[i][1]-held.pos.z)>10);if(!w.length)return;ort=eins(w);const dx=zuf(-5,5);Ton.tier('dohle',F[0].pos.x,F[0].pos.z);for(const f of F)starte(f,punkt(2),{hoch:zuf(5.5,8),dx:dx+zuf(-1,1),dz:zuf(-1,1),tempo:zuf(8.5,10.5),warte:Math.min(.6,Math.max(0,weit(f)-1.2)*.16)+zuf(0,.12)})};
 lebt.push(dt=>{
  const nacht=W.zeit==='nacht';for(const f of F)f.sicht=!nacht;if(nacht)return;
  if(!F.some(f=>f.flug)&&F.some(f=>weit(f)<(rennt>2.2?2.4:.75)))auf();
  for(const f of F){if(f.flug){fliege(f,dt,false);continue}
   gerade(f,dt);f.z-=dt;const scheu=weit(f)<1.9;
   if(scheu&&!f.weg){const a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z)+zuf(-.5,.5);f.weg=V(f.pos.x+Math.sin(a)*1.3,0,f.pos.z+Math.cos(a)*1.3);f.eilig=true;f.z=2.4}
   if(f.weg){const x=f.weg.x-f.pos.x,z=f.weg.z-f.pos.z,l=Math.hypot(x,z);wende(f,Math.atan2(x,z),dt,7);const v=(f.eilig?.70:.35)*dt,nx=f.pos.x+Math.sin(f.dreh)*v,nz=f.pos.z+Math.cos(f.dreh)*v;f.spiele('Walk');f.tempo=f.eilig?1.8:1;if(l<.08||f.z<0||!frei(nx,nz)){f.weg=null;f.eilig=false;f.tempo=1;f.spiele('Idle');f.z=zuf(.4,1.6)}else{f.pos.x=nx;f.pos.z=nz;f.pos.y=steh(nx,nz)}}
   else if(f.z<0){const r=Math.random();if(r<.42){f.weg=punkt(2);f.z=7}else if(r<.8){f.spiele('Pick');f.z=1.7*(1+(Math.random()*2.6|0))-.05}else if(r<.84){f.spiele('Ruf');f.z=1.45;Ton.tier('dohle',f.pos.x,f.pos.z)}else{f.spiele('Idle');f.z=zuf(1,3.4)}}}});
}
// ---------- Gaemsen: scharren im Schnee nach Gras, heben den Kopf, wenn jemand kommt, und springen in weiten Saetzen zu einem anderen Platz ----------
function rudel(plaetze,arten){
 let ort=0,flieht=0;const punkt=(r=4.5)=>{for(let i=0;i<14;i++){const a=zuf(0,6.28),l=Math.sqrt(Math.random())*r,x=plaetze[ort][0]+Math.cos(a)*l,z=plaetze[ort][1]+Math.sin(a)*l;if(frei(x,z)&&F.every(f=>Math.hypot(f.pos.x-x,f.pos.z-z)>1.5))return[x,z]}return plaetze[ort]},F=[];
 for(const [n,s] of arten){const [x,z]=punkt();F.push(tier(n,x,steh(x,z),z,{s,fern:110,nah:17,wurf:38,schatten:.55,schnell:6}))}
 lebt.push(dt=>{
  const d=Math.min(...F.map(weit));if(d>125)return;
  if(!flieht&&(d<8||d<14&&rennt>3.4)){
   const h=held.pos,w=plaetze.map((p,i)=>i).filter(i=>i!==ort),weg=i=>{const [x,z]=plaetze[i],a=Math.atan2(x-F[0].pos.x,z-F[0].pos.z)-Math.atan2(F[0].pos.x-h.x,F[0].pos.z-h.z);return Math.hypot(x-h.x,z-h.z)*.02-Math.abs(winkel(a))};
   ort=w.reduce((a,b)=>weg(b)>weg(a)?b:a);flieht=22;F.forEach((f,i)=>{f.hin=punkt(3.5);f.warte=i*.16+zuf(0,.12);f.ph=0})}
  flieht=Math.max(0,flieht-dt);let da=true;
  for(const f of F){
   f.z-=dt;f.tempo=1;
   if(flieht&&f.hin){da=false;if((f.warte-=dt)>0){f.spiele('Idle');continue}
    const q=f.akt.Sprung,ph=q.time/q.getClip().duration;if(ph<f.ph)Ton.tier('huf',f.pos.x,f.pos.z);f.ph=ph;
    if(lauf(f,...f.hin,7.2*(ph>.10&&ph<.85?1.12:.6),dt,{clip:'Sprung',takt:1.05,nah:1.2,dreht:7})){f.hin=null;f.weg=null;f.spiele('Idle');f.z=zuf(2,4)}}
   else if(weit(f)<21){f.weg=null;f.spiele('Idle');const a=Math.atan2(held.pos.x-f.pos.x,held.pos.z-f.pos.z),k=winkel(a-f.dreh);if(Math.abs(k)>.7)wende(f,a-Math.sign(k)*.5,dt,1.2)}          // sichern
   else if(f.weg){if(lauf(f,...f.weg,.62*f.wurzel.scale.x,dt,{dreht:1.6})||f.z<0){f.weg=null;f.spiele('Fress');f.z=zuf(4,11)}}
   else if(f.z<0){const r=Math.random();if(r<.55){f.spiele('Fress');f.z=zuf(5,12)}else if(r<.78){f.spiele('Idle');f.z=zuf(3,8)}else{f.weg=punkt();f.z=9}}
   f.pos.y=steh(f.pos.x,f.pos.z);neige(f,dt,.30)}
  if(da)flieht=0});
}
// ---------- Kuehe: jede hat ihren Platz (Leckstein, Heuraufe) und geht ab und zu ein Stueck ueber die Weide ----------
function kuh(name,s,heim){
 const [hx,hz,hd,tut]=heim,f=tier(name,hx,steh(hx,hz),hz,{s,dreh:hd,fern:95,nah:17,wurf:34,schatten:.95,schnell:4}),gut=(x,z)=>x>WEIDE[0]&&x<WEIDE[1]&&z>WEIDE[2]&&z<WEIDE[3]&&frei(x,z);let weg=null,ruft=zuf(8,40),da=true;f.mund=[.78,.86];
 lebt.push(dt=>{
  const d=weit(f);if(d>110)return;f.z-=dt;ruft-=dt;f.tempo=1;
  if(weg){if(lauf(f,...weg,.72*s,dt,{gut:(x,z)=>gut(x,z)||Math.hypot(x-hx,z-hz)<1.2,dreht:1.1,nah:.22})||f.z<0){da=Math.hypot(f.pos.x-hx,f.pos.z-hz)<.6;weg=null;f.spiele('Idle');f.z=zuf(1.5,4)}}
  else{if(da)wende(f,hd,dt,1.6);
   if(f.z<0){const r=Math.random();
    if(ruft<0&&W.zeit!=='nacht'){f.spiele('Muh');f.z=2.55;ruft=zuf(35,90);Ton.tier('kuh',f.pos.x,f.pos.z,0,name==='kuh'?1:.9)}
    else if(!da&&r<.45){weg=[hx,hz];f.z=26}
    else if(r<.12&&W.zeit!=='nacht'){for(let i=0;i<9&&!weg;i++){const p=[zuf(WEIDE[0]+1.6,WEIDE[1]-1.6),zuf(WEIDE[2]+1.6,WEIDE[3]-1.6)];if(gut(...p))weg=p}f.z=18}
    else if(da&&r<.75){f.spiele(tut);f.z=zuf(6,16)}else{f.spiele('Idle');f.z=zuf(4,10)}}}
  if(d<16&&(f.glocke=(f.glocke??zuf(1,6))-dt*(weg?2.6:f.ziel==='Idle'?.35:1))<0){f.glocke=zuf(1.6,4.2);Ton.tier('kuhglocke',f.pos.x,f.pos.z,0,name==='kuh'?1:.86)}
  f.pos.y=steh(f.pos.x,f.pos.z);neige(f,dt,.7)});
}
// ---------- Schneehasen: scharren im Schnee, hoppeln herum und laufen weg, wenn man naeher kommt ----------
function hase(hx,hz){
 const f=tier('schneehase',hx,steh(hx,hz),hz,{fern:52,nah:12});let nach=null,flieht=false;const gut=(x,z)=>frei(x,z)&&Math.hypot(x-hx,z-hz)<17;
 lebt.push(dt=>{
  f.z-=dt;const d=weit(f);
  if(d<4.6&&!flieht){const a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z);for(const b of [0,.5,-.5,1,-1,1.6,-1.6,2.3,-2.3]){const l=zuf(7,10),x=f.pos.x+Math.sin(a+b)*l,z=f.pos.z+Math.cos(a+b)*l;if(gut(x,z)&&gut((x+f.pos.x)/2,(z+f.pos.z)/2)){nach=[x,z];flieht=true;f.z=4;break}}}
  if(nach){const x=nach[0]-f.pos.x,z=nach[1]-f.pos.z,l=Math.hypot(x,z),q=f.akt.Hop,ph=q.time/q.getClip().duration;f.spiele('Hop');f.tempo=flieht?1.55:.95;wende(f,Math.atan2(x,z),dt,flieht?10:5);const v=(flieht?4.9:1.25)*dt*(ph>.10&&ph<.80?1.3:.2),nx=f.pos.x+Math.sin(f.dreh)*v,nz=f.pos.z+Math.cos(f.dreh)*v;
   if(l<.35||f.z<0||!frei(nx,nz)){nach=null;flieht=false;f.tempo=1;f.spiele('Idle');f.z=zuf(1,3)}else{f.pos.x=nx;f.pos.z=nz}}
  else if(f.z<0){const r=Math.random();if(r<.52){f.spiele('Fress');f.z=2.4*(1+(Math.random()*2.4|0))}else if(r<.76){f.spiele('Idle');f.z=zuf(2,6)}else{const a=zuf(0,6.28),l=zuf(.8,2.6),x=hx+Math.sin(a)*l,z=hz+Math.cos(a)*l;if(gut(x,z)){nach=[x,z];f.z=5}else f.z=1}}
  f.pos.y=steh(f.pos.x,f.pos.z);neige(f,dt,.35)});
}
// ---------- Enten: schwimmen hintereinander ihre Runde in der offenen Rinne neben dem Steg, ab und zu gruendelt eine ----------
function enten(){
 const M=[17.5,105],R=[5.2,3.4],ort=s=>[M[0]+Math.cos(s)*R[0]+Math.sin(s*2.3)*.5,M[1]+Math.sin(s)*R[1]],F=['erpel','ente','ente'].map((n,i)=>{const f=tier(n,0,0,0,{fern:60,nah:11,schatten:0});f.s=-i*.17;f.tauch=zuf(6,22);return f});let quak=5;
 lebt.push(dt=>F.forEach((f,i)=>{
  const soll=i?F[i-1].s-.17:null;f.tauch-=dt;let v=.05*(i?klemm(1+(soll-f.s)*7,.15,2.4):F.some(q=>q.ziel==='Tauch')?.35:1);
  if(f.ziel==='Tauch'){v=0;if(f.tauch<0){f.spiele('Swim');f.tauch=zuf(14,36)}}else if(f.tauch<0){f.spiele('Tauch');f.tauch=4.5}else f.spiele(v>.02?'Swim':'Idle');
  f.s+=v*dt;const [x,z]=ort(f.s),[x1,z1]=ort(f.s+.02);f.pos.set(x,2.188,z);wende(f,Math.atan2(x1-x,z1-z),dt,4);
  if(!i&&(quak-=dt)<0){quak=Math.random()<.5?zuf(.35,.7):zuf(7,24);Ton.tier('ente',x,z,0,zuf(.92,1.08))}}));
}
// ---------- Kinder auf dem Eis: laufen Runden, gleiten und legen sich in die Kurve. Kommt der Forscher nah heran, bremsen sie und winken ----------
function eislaeufer(name,a,b,s0,v0,ri){
 const M=[-33,105.4],f=new Figur(name,{fern:95,nah:13,s:1});f.wurf=26;f.schnell=5;f.wurzel.rotation.order='YXZ';f.nah=13;let s=s0,v=v0,phase=zuf(0,4),wink=0,eis=0;tierwelt.kinder.push(f);
 const ort=s=>[M[0]+Math.cos(s)*(a+Math.sin(s*3)*.7),M[1]+Math.sin(s)*(b+Math.cos(s*2)*.5)];
 lebt.push(dt=>{
  const nacht=W.zeit==='nacht'&&!stadt.info.fest;f.sicht=!nacht;if(nacht)return;const d=weit(f);if(d>120)return;phase=(phase+dt)%4.6;wink=d<3.4?Math.min(1,wink+dt*2):Math.max(0,wink-dt*1.2);
  const [x,z]=ort(s),[x1,z1]=ort(s+.05*ri),l=Math.hypot(x1-x,z1-z)/.05,schub=phase<2.2,soll=d<3.4?0:v0*(schub?1.12:.9);v+=(soll-v)*(1-Math.exp(-dt*(soll<v?1.6:1.1)));s+=ri*v/l*dt;
  const zu=Math.atan2(x1-x,z1-z),alt=f.dreh,w=wink>.5&&v<.5?Math.atan2(held.pos.x-f.pos.x,held.pos.z-f.pos.z):zu;wende(f,w,dt,4.5);f.pos.set(x,steh(x,z),z);
  const r=f.wurzel.rotation,k=1-Math.exp(-dt*3),kurve=winkel(f.dreh-alt)/Math.max(dt,.001);r.z+=(klemm(-kurve*v*.10,-.24,.24)+(schub&&v>1?Math.sin(phase*5.7)*.10:0)-r.z)*k;r.x+=((v>1?.12:0)-r.x)*k;
  if(wink>.5&&v<.6){if(f.ziel!=='Greet'&&f.ziel!=='Idle'||!f.gruss){f.gruss=1;f.spiele('Greet');f.z=2.25}else if((f.z-=dt)<0)f.spiele('Idle')}else{f.gruss=wink>.1?f.gruss:0;f.spiele(schub&&v>.8?'Walk':'Idle');f.tempo=.62}
  if((eis-=dt)<0&&v>1&&d<30){eis=zuf(.7,1.3);Ton.tier('schlittschuh',f.pos.x,f.pos.z,0,zuf(.9,1.15))}});
}
const WEIDE=[90.6,103,18.6,37.4];
export function tiereBau(h){
 held=h;tierwelt.kinder=[];for(let i=0;i<6;i++)dohle();schwarm(6);
 rudel([[68,-73],[40,-71],[96,-73],[22,-69]],[['gaemse',1],['gaemse',.95],['gaemse',.62]]);rudel([[-92,-46],[-108,-34],[-78,-52]],[['gaemse',1.04],['gaemse',.96]]);
 kuh('kuh',1,[91.75,27.05,-Math.PI/2,'Leck']);kuh('kuh_grau',.97,[100.6,30.2,Math.PI/2,'Fress']);kuh('kuh',.93,[100.7,33.1,Math.PI/2,'Fress']);
 for(const p of [[42,44],[-38,58],[-98,34],[62,-36]])hase(...p);enten();
 eislaeufer('lea',11.5,5.4,.4,2.5,1);eislaeufer('ida',8.2,3.8,2.6,2.1,1);eislaeufer('emma',9.8,4.7,4.5,2.8,1);
 tier('katze_schlaeft',-26.5,10.79,9.6,{fern:55,nah:9,dreh:1.9,schatten:0});   // im Siedehaus oben auf den Salzsaecken
}
export function tiereTakt(dt,tempo){rennt=tempo;for(const f of lebt)f(dt)}
