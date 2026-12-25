// Tiere in Glutheim: Dohlen auf Daechern und am Markt, der Hund der Feuerwache, Feuersalamander am Bach, eine Katze am Ofen, Hasen (Netze und Bewegungen: bau/tiere.py)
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
const SITZE=[[-8.8,24.12,-38.32],[4.4,24.12,-38.32],[0,25.59,-36.72],[6.56,26.36,-43.12],[-14.56,14.2,-13.12],[14.8,14.72,-13.2],[-15.76,14.32,-10.2],[16.16,14.32,-10.2],[17.36,14.32,19.8],[20,22.59,-5],[20,23,12.6],[-19.6,24.49,-6.52],[-21.2,18.99,.44],[10,21.55,25],[18.08,13.81,-17.28],[-16.96,13.81,-17.28],[-20.72,11.2,13.96],[-9.36,11.2,23.48]];
const belegt=new Set;
function dohle(turm){
 const plaetze=[...SITZE,...turm],leer=()=>plaetze.filter(p=>!belegt.has(p));let platz=eins(leer()),blick=zuf(0,6.28),bleibt=zuf(12,70);belegt.add(platz);const f=tier('dohle',...platz,{fern:60,nah:12});
 lebt.push(dt=>{
  if(f.flug){if(fliege(f,dt,true))blick=f.dreh;return}
  gerade(f,dt);f.z-=dt;bleibt-=dt;const nah=weit(f)<2.7&&Math.abs(held.pos.y-f.pos.y)<3;
  if(nah||bleibt<0&&W.zeit!=='nacht'){const w=leer().filter(p=>Math.hypot(p[0]-held.pos.x,p[2]-held.pos.z)>8&&Math.hypot(p[0]-f.pos.x,p[2]-f.pos.z)>5);bleibt=zuf(25,95);if(w.length){belegt.delete(platz);platz=eins(w);belegt.add(platz);if(nah)Ton.tier('dohle',f.pos.x,f.pos.z);starte(f,V(...platz),{hoch:zuf(3,6),dx:zuf(-4,4),dz:zuf(-3,3),tempo:zuf(6.8,8.6)});return}}
  if(f.z<0){const r=Math.random();if(f.ziel!=='Idle'){f.spiele('Idle');f.z=zuf(3,9)}else if(r<.35){f.spiele('Putz');f.z=2.95}else if(r<.55&&W.zeit!=='nacht'){f.spiele('Ruf');f.z=1.45;Ton.tier('dohle',f.pos.x,f.pos.z)}else{blick=f.dreh+zuf(-1.2,1.2);f.z=zuf(2,6)}}
  wende(f,blick,dt,2.2)});
}
// ---------- Schwarm am Markt: pickt und laeuft; rennt jemand hinein, fliegt er zu einem anderen Platz ----------
const PLAETZE=[[-3,-5],[6.4,8.6],[-12.5,1.5],[-6,-24],[9,-25.5]];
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
// ---------- Der Hund der Feuerwache: wacht neben Feo, begruesst den Forscher, begleitet ihn ein Stueck und laeuft wieder heim ----------
const HEIM=[3.5,-21.6,.12],REVIER=15;
function hund(){
 const f=tier('hund',HEIM[0],steh(HEIM[0],HEIM[1]),HEIM[1],{dreh:HEIM[2],fern:62,nah:14,schatten:.95,schnell:7});let art='wacht',t=0,bellt=zuf(9,20),pause=0,steht=0,v=0,dreht=0;f.spiele('Sitz');
 const rumpf=f.kn.find(b=>b.name==='Rumpf'),kopf=f.kn.find(b=>b.name==='Kopf'),hals=new T.Object3D(),_y=new T.Quaternion(),_oben=V(0,1,0);hals.position.copy(kopf.position);rumpf.add(hals);hals.add(kopf);kopf.position.set(0,0,0);
 const ab=(x,z)=>Math.hypot(x-f.pos.x,z-f.pos.z),laut=()=>{f.spiele('Bell');f.z=1.25;Ton.tier('hund',f.pos.x,f.pos.z)};
 // laeuft auf (x,z) zu und weicht Hindernissen aus; wahr = angekommen
 const lauf=(x,z,nah,schnell,dt)=>{
  const l=ab(x,z);if(l<nah){v=0;return true}const w=Math.atan2(x-f.pos.x,z-f.pos.z);let gut=null;for(const b of [0,.45,-.45,.9,-.9,1.4,-1.4,2,-2])if([.35,.75].every(q=>frei(f.pos.x+Math.sin(w+b)*q,f.pos.z+Math.cos(w+b)*q))){gut=w+b;break}
  if(gut===null){v=0;return true}wende(f,gut,dt,7);v+=(Math.min(schnell,.7+(l-nah)*2.2)-v)*(1-Math.exp(-dt*5));const nx=f.pos.x+Math.sin(f.dreh)*v*dt,nz=f.pos.z+Math.cos(f.dreh)*v*dt;if(frei(nx,nz)){f.pos.x=nx;f.pos.z=nz}f.spiele('Walk');f.tempo=klemm(v/1.25,.7,2.6);return false};
 lebt.push(dt=>{
  t+=dt;pause-=dt;bellt-=dt;f.z-=dt;steht=rennt>.3?0:steht+dt;const d=weit(f),fern=Math.hypot(held.pos.x-HEIM[0],held.pos.z-HEIM[1]),hoch=Math.abs(held.pos.y-f.pos.y)<2.2,zu=()=>Math.atan2(held.pos.x-f.pos.x,held.pos.z-f.pos.z);f.tempo=1;
  if(art==='wacht'){
   if(d<6.5&&hoch&&pause<0){art='kommt';t=0}
   else if(f.z<0){if(bellt<0&&d<34&&W.zeit!=='nacht'){laut();bellt=zuf(24,60)}else{f.spiele('Sitz');f.z=zuf(1,3)}}
   wende(f,HEIM[2],dt,3);
  }else if(art==='kommt'){if(lauf(held.pos.x,held.pos.z,1.25,3.4,dt)||t>9){art='freut';t=0;f.spiele('Freu');Ton.tier('hecheln',f.pos.x,f.pos.z)}if(fern>REVIER+3)art='heim'}
  else if(art==='freut'){wende(f,zu(),dt,6);if(t>2.6&&t-dt<=2.6)laut();if(t>4){art='bleibt';t=0;f.z=0}}
  else if(art==='bleibt'){                                   // laeuft mit; bleibt der Forscher stehen, setzt sich der Hund dazu
   if(fern>REVIER||t>75){art='heim';t=0}
   else if(d>(v>0?1.7:2.6)&&hoch)lauf(held.pos.x,held.pos.z,1.5,4.4,dt);
   else{v=0;wende(f,zu(),dt,3);if(f.z<0){f.spiele(steht>2.5?'Sitz':'Idle');f.z=.4}}
  }else if(lauf(HEIM[0],HEIM[1],.25,2.2,dt)||t>25){if(t>25&&ab(HEIM[0],HEIM[1])>.6){f.pos.set(HEIM[0],0,HEIM[1]);f.neu=true}art='wacht';pause=25;f.z=0}
  dreht+=((d<11&&hoch&&f.ziel!=='Walk'?klemm(winkel(zu()-f.dreh),-1.15,1.15):0)-dreht)*(1-Math.exp(-dt*3.5));_y.setFromAxisAngle(_oben,dreht);hals.quaternion.copy(rumpf.quaternion).invert().multiply(_y).multiply(rumpf.quaternion);   // der Kopf schaut dem Forscher nach
  f.pos.y=steh(f.pos.x,f.pos.z);if(f.ziel==='Sitz')gerade(f,dt);else neige(f,dt,.3)});
}
// ---------- Feuersalamander: kriechen langsam am Bachufer, bleiben oft lange sitzen ----------
function salamander(hx,hz){
 const f=tier('salamander',hx,steh(hx,hz),hz,{fern:26,nah:11,schatten:1.1,s:1.45,schnell:5});let nach=null;const gut=(x,z)=>frei(x,z)&&Math.hypot(x-hx,z-hz)<2.4&&Math.abs(steh(x,z)-steh(hx,hz))<1;
 lebt.push(dt=>{
  if(!f.da&&weit(f)>30)return;f.z-=dt;
  if(nach){const x=nach[0]-f.pos.x,z=nach[1]-f.pos.z,l=Math.hypot(x,z),eil=weit(f)<1.4?2:1,v=.105*eil*dt;f.spiele('Kriech');f.tempo=eil;wende(f,Math.atan2(x,z),dt,1.1);const nx=f.pos.x+Math.sin(f.dreh)*v,nz=f.pos.z+Math.cos(f.dreh)*v;if(l<.12||f.z<0||!frei(nx,nz)){nach=null;f.tempo=1;f.spiele('Idle');f.z=zuf(5,16)}else{f.pos.x=nx;f.pos.z=nz}}
  else if(f.z<0||weit(f)<.9&&f.z<20){const a=weit(f)<.9?Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z)+zuf(-.6,.6):zuf(0,6.28),l=zuf(.7,1.8),x=f.pos.x+Math.sin(a)*l,z=f.pos.z+Math.cos(a)*l;if(gut(x,z)){nach=[x,z];f.z=24}else f.z=zuf(.5,2)}
  f.pos.y=steh(f.pos.x,f.pos.z);neige(f,dt,.12,1)});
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
export function tiereBau(h){
 held=h;const t=stadt.info.turm,turm=[t];
 for(let i=0;i<5;i++)dohle(turm);schwarm(6);hund();for(const p of [[-46.6,-14.6],[-44.9,10.1],[-49.1,-45.6]])salamander(...p);
 tier('katze_schlaeft',-5.1,10.33,20.35,{dreh:.9,fern:34,nah:11,schatten:.75});for(const p of [[46,62],[-24,64],[-78,24]])hase(...p);
}
export function tiereTakt(dt,tempo){rennt=tempo;for(const f of lebt)f(dt)}
