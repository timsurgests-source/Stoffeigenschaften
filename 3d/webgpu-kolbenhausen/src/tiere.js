// Tiere in Erzberg: Dohlen auf dem Foerderturm, auf Daechern und am Markt, Rehe am Waldrand, Ziegen auf der Weide und am Hang, Fledermaeuse im Stollen, Hasen, eine Katze (Netze und Bewegungen: bau/tiere.py)
import * as T from 'three/webgpu';
import {W,klemm,sanft} from './welt.js';
import {hoehe} from './gelaende.js';
import {frei,steh} from './karte.js';
import {Figur} from './figuren.js';
import {stadt} from './stadt.js';
import {Ton} from './ton.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),zuf=(a,b)=>a+Math.random()*(b-a),winkel=a=>Math.atan2(Math.sin(a),Math.cos(a)),eins=l=>l[Math.random()*l.length|0];
let held,rennt=0;const lebt=[];
export const tierwelt={figuren:[]};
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
const PLAETZE=[[-8,-4.5],[8,7],[-9.5,13],[-26,23],[22,10]];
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
// ---------- Rehe: aesen am Waldrand, heben den Kopf, wenn jemand kommt, und springen in weiten Saetzen zu einem anderen Platz ----------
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
// ---------- Ziegen: grasen, meckern und kommen neugierig naeher. rev = [x0,x1,z0,z1], in dem sie bleiben ----------
function ziege(name,s,rev,x,z){
 const f=tier(name,x,steh(x,z),z,{s,fern:95,nah:15,wurf:34,schatten:.6,schnell:7}),kitz=s<.75,gut=(x,z)=>x>rev[0]&&x<rev[1]&&z>rev[2]&&z<rev[3]&&frei(x,z);let weg=null,ruft=zuf(4,20),neu=0;
 const meck=()=>{f.spiele('Meck');f.z=1.55;ruft=zuf(kitz?9:16,kitz?24:50);Ton.tier('ziege',f.pos.x,f.pos.z,0,kitz?1.42:name==='ziege'?1.02:.9)};
 lebt.push(dt=>{
  const d=weit(f);if(d>110)return;f.z-=dt;ruft-=dt;neu-=dt;f.tempo=1;const da=d<9&&Math.abs(held.pos.y-f.pos.y)<3;
  if(da&&neu<0&&!weg&&f.z<1){neu=zuf(9,18);const a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z)+zuf(-.5,.5),p=[held.pos.x+Math.sin(a)*1.5,held.pos.z+Math.cos(a)*1.5];if(d>2&&gut(...p)){weg=p;f.z=9}else if(gut((f.pos.x+p[0])/2,(f.pos.z+p[1])/2)){weg=[(f.pos.x+p[0])/2,(f.pos.z+p[1])/2];f.z=7}}
  if(weg){if(lauf(f,...weg,(da?1.05:.62)*(.5+.5*f.wurzel.scale.x),dt,{gut,takt:da?1.35:1,dreht:2.4})||f.z<0){weg=null;f.spiele('Idle');f.z=zuf(1,2.5);if(da&&Math.random()<.7)meck()}}
  else if(f.z<0){const r=Math.random();if(ruft<0&&W.zeit!=='nacht')meck();else if(kitz&&r<.34&&W.zeit!=='nacht'){f.spiele('Huepf');f.z=.74*(1+(Math.random()*2.6|0));f.huepft=f.dreh+zuf(-1,1)}else if(r<.62){f.spiele('Fress');f.z=zuf(4,10)}else if(r<.8){f.spiele('Idle');f.z=zuf(2,6)}else{const a=zuf(0,6.28),l=zuf(1.5,5),p=[f.pos.x+Math.sin(a)*l,f.pos.z+Math.cos(a)*l];if(gut(...p)){weg=p;f.z=9}}}
  if(f.ziel==='Huepf'){wende(f,f.huepft,dt,4);const x=f.pos.x+Math.sin(f.dreh)*1.1*dt,z=f.pos.z+Math.cos(f.dreh)*1.1*dt;if(gut(x,z)){f.pos.x=x;f.pos.z=z}}
  else if(!weg&&da&&f.ziel!=='Fress'){const a=Math.atan2(held.pos.x-f.pos.x,held.pos.z-f.pos.z),k=winkel(a-f.dreh);if(Math.abs(k)>.5)wende(f,a-Math.sign(k)*.4,dt,2)}
  if(d<13&&(f.glocke=(f.glocke??zuf(1,5))-dt*(weg||f.ziel==='Huepf'?3.2:f.ziel==='Fress'?1:.4))<0){f.glocke=zuf(1.4,3.6);Ton.tier('ziegenglocke',f.pos.x,f.pos.z,0,kitz?1.35:1)}
  f.pos.y=steh(f.pos.x,f.pos.z);neige(f,dt,.26)});
}
// ---------- Fledermaeuse: haengen unter der Decke des Stollens. Kommt jemand nah heran, schwirren sie eine Weile hin und her; nachts jagen drei von ihnen draussen am Mundloch ----------
const MITTE=z=>{let a=null,b=1e9;for(const p of stadt.info.stollen){const d=Math.abs(p[2]-z);if(d<b){b=d;a=p}}return a};
function fledermaus(x,y,z,i){
 const heim=V(x,y,z),f=tier('fledermaus',x,y,z,{fern:46,nah:9,wurf:9,schatten:0,s:1.75,schnell:18}),a=zuf(0,6.28),q=V(0,0,0),p=V(0,0,0);let t=0,dauer=0,pause=zuf(0,4),u=0,v=1;f.spiele('Haeng');
 const drin=(u,o)=>{const z=-69.4+7.4*Math.cos(u),m=MITTE(z);return o.set(m[0]+.95*Math.sin(u*2+a),m[1]+2.28+.32*Math.sin(u*3.1+a),z)},drau=(u,o)=>o.set(-50+(4.6+i*.8)*Math.cos(u+a),17.6+i*.5+.9*Math.sin(u*1.7+a),-54.2+(2.6+i*.5)*Math.sin(u*1.31+a));
 lebt.push(dt=>{
  const nachts=W.zeit==='nacht'&&i<3;if(!dauer){pause-=dt;f.pos.copy(heim);f.wurzel.rotation.set(0,f.dreh,0);if(nachts||weit(f)<3.8&&pause<0&&held.pos.y>13){dauer=nachts?1e9:zuf(9,16);t=0;v=(Math.random()<.5?-1:1)*zuf(.55,1);u=Math.sign(v)*Math.acos(klemm((heim.z+69.4)/7.4,-1,1));if(!nachts){Ton.tier('fleder',f.pos.x,f.pos.z);if(!i)Ton.tier('schwirren',f.pos.x,f.pos.z)}}else{f.spiele('Haeng');return}}
  if(!nachts&&dauer>1e8)dauer=t+4;t+=dt;u+=dt*(nachts?.95+i*.12:v);const w=nachts?drau:drin,k=sanft(0,1.1,t)*(1-sanft(dauer-1.7,dauer,t));w(u,p);w(u+(nachts?.06:.06*Math.sign(v)),q).sub(p);f.pos.lerpVectors(heim,p,k);
  if(q.lengthSq()>1e-6)wende(f,Math.atan2(q.x,q.z),dt,10);f.wurzel.rotation.set(-Math.atan2(q.y,Math.hypot(q.x,q.z))*.6,f.dreh,.3*Math.sin(u*2+a));f.spiele(k<.12&&t>1?'Haeng':'Flug');f.tempo=nachts?.9:1;if((f.z-=dt)<0){f.z=zuf(1.5,5);Ton.tier('fleder',f.pos.x,f.pos.z)}
  if(t>=dauer){dauer=0;pause=zuf(6,16);f.dreh=zuf(0,6.28)}});
}
// ---------- Hasen: fressen auf der Wiese, hoppeln herum und laufen weg, wenn man naeher kommt ----------
function hase(hx,hz){
 const f=tier('hase',hx,steh(hx,hz),hz,{fern:52,nah:12});let nach=null,flieht=false;const gut=(x,z)=>frei(x,z)&&Math.hypot(x-hx,z-hz)<17;
 lebt.push(dt=>{
  f.z-=dt;const d=weit(f);
  if(d<4.6&&!flieht){const a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z);for(const b of [0,.5,-.5,1,-1,1.6,-1.6,2.3,-2.3]){const l=zuf(7,10),x=f.pos.x+Math.sin(a+b)*l,z=f.pos.z+Math.cos(a+b)*l;if(gut(x,z)&&gut((x+f.pos.x)/2,(z+f.pos.z)/2)){nach=[x,z];flieht=true;f.z=4;break}}}
  if(nach){const x=nach[0]-f.pos.x,z=nach[1]-f.pos.z,l=Math.hypot(x,z),q=f.akt.Hop,ph=q.time/q.getClip().duration;f.spiele('Hop');f.tempo=flieht?1.55:.95;wende(f,Math.atan2(x,z),dt,flieht?10:5);const v=(flieht?4.9:1.25)*dt*(ph>.10&&ph<.80?1.3:.2),nx=f.pos.x+Math.sin(f.dreh)*v,nz=f.pos.z+Math.cos(f.dreh)*v;
   if(l<.35||f.z<0||!frei(nx,nz)){nach=null;flieht=false;f.tempo=1;f.spiele('Idle');f.z=zuf(1,3)}else{f.pos.x=nx;f.pos.z=nz}}
  else if(f.z<0){const r=Math.random();if(r<.52){f.spiele('Fress');f.z=2.4*(1+(Math.random()*2.4|0))}else if(r<.76){f.spiele('Idle');f.z=zuf(2,6)}else{const a=zuf(0,6.28),l=zuf(.8,2.6),x=hx+Math.sin(a)*l,z=hz+Math.cos(a)*l;if(gut(x,z)){nach=[x,z];f.z=5}else f.z=1}}
  f.pos.y=steh(f.pos.x,f.pos.z);neige(f,dt,.35)});
}
const WEIDE=[-107,-68.5,30.5,55.5],STUFE=[-36,26,-79,-72.6];
export function tiereBau(h){
 held=h;for(let i=0;i<6;i++)dohle();schwarm(6);
 rudel([[-20,88],[-62,86],[-22,110],[-100,92]],[['reh',1],['reh',.98],['reh',.70]]);rudel([[-98,-58],[-74,-56],[-114,-24],[-112,-74]],[['rehbock',1.04],['reh',1]]);
 for(const q of [['ziege',1,WEIDE,-80,37],['ziege_braun',.98,WEIDE,-76.5,41],['ziege',.56,WEIDE,-78.6,39.4],['ziege_braun',1.02,STUFE,-9,-74.6],['ziege',.97,STUFE,6,-75]])ziege(...q);
 [[-53.48,17.915,-69.4],[-54.08,17.925,-69.36],[-52.83,17.955,-71.2],[-53.63,17.975,-71.24],[-53.3,19.22,-66.2]].forEach((p,i)=>fledermaus(...p,i));
 for(const p of [[-66,100],[-114,8]])hase(...p);
 tier('katze_schlaeft',-21.12,10.465,6.45,{fern:55,nah:9,dreh:1.9,schatten:0});   // auf der Bank vor der Goldschmiede
}
export function tiereTakt(dt,tempo){rennt=tempo;for(const f of lebt)f(dt)}
