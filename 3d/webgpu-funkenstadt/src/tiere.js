// Tiere im Hafen: Moewen auf Pfaehlen und Pollern, Tauben auf dem Kai, Enten, springende Fische, Katzen, Hasen (Netze und Bewegungen: bau/tiere.py)
import * as T from 'three/webgpu';
import {W,klemm,sanft} from './welt.js';
import {hoehe} from './gelaende.js';
import {frei,steh} from './karte.js';
import {Figur} from './figuren.js';
import {stadt} from './stadt.js';
import {platsch} from './effekte.js';
import {Ton} from './ton.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),zuf=(a,b)=>a+Math.random()*(b-a),winkel=a=>Math.atan2(Math.sin(a),Math.cos(a)),eins=l=>l[Math.random()*l.length|0];
let held,rennt=0;const lebt=[];
export const tierwelt={figuren:[]};
const tier=(name,x,y,z,o={})=>{const f=new Figur(name,{fern:o.fern||42,dreh:o.dreh??zuf(0,6.28)});f.nah=o.nah||9;f.schnell=o.schnell||8;f.schatten=o.schatten??.9;f.pos.set(x,y,z);f.wurzel.rotation.order='YXZ';f.z=zuf(0,3);tierwelt.figuren.push(f);return f};
const weit=f=>Math.hypot(held.pos.x-f.pos.x,held.pos.z-f.pos.z),wende=(f,w,dt,k=5)=>{f.dreh+=winkel(w-f.dreh)*(1-Math.exp(-dt*k))},gerade=(f,dt)=>{const r=f.wurzel.rotation,k=Math.exp(-dt*9);r.x*=k;r.z*=k};
// ---------- Flug: Bogen von hier nach b. hoch = Meter ueber dem hoeheren Ende, dx/dz = Umweg zur Seite (uebers Wasser) ----------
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
// ---------- Moewen: zwei Gruppen, damit niemand durch das Schiff fliegt (Kai im Norden / Pier und Kai im Sueden) ----------
function moewe(plaetze,belegt,umweg){
 const frei_=()=>plaetze.filter(p=>!belegt.has(p));let platz=eins(frei_()),blick=zuf(0,6.28),bleibt=zuf(12,70);belegt.add(platz);const f=tier('moewe',...platz,{fern:75,nah:12});
 lebt.push(dt=>{
  if(f.flug){if(fliege(f,dt,true))blick=f.dreh;return}
  gerade(f,dt);f.z-=dt;bleibt-=dt;const nah=weit(f)<2.7&&Math.abs(held.pos.y-f.pos.y)<3;
  if(nah||bleibt<0){const w=frei_().filter(p=>Math.hypot(p[0]-held.pos.x,p[2]-held.pos.z)>8&&Math.hypot(p[0]-f.pos.x,p[2]-f.pos.z)>5);bleibt=zuf(25,95);if(w.length){belegt.delete(platz);platz=eins(w);belegt.add(platz);if(nah)Ton.tier('moewe',f.pos.x,f.pos.z);starte(f,V(...platz),{hoch:zuf(2.6,6),dx:umweg[0]*zuf(.5,1.3),dz:umweg[1]*zuf(.5,1.3),tempo:zuf(6.4,8.2)});return}}
  if(f.z<0){const r=Math.random();if(f.ziel!=='Idle'){f.spiele('Idle');f.z=zuf(3,9)}else if(r<.35){f.spiele('Putz');f.z=3.15}else if(r<.48&&W.zeit!=='nacht'){f.spiele('Ruf');f.z=2.15;Ton.tier('moewe',f.pos.x,f.pos.z)}else{blick=f.dreh+zuf(-1.2,1.2);f.z=zuf(2,6)}}
  wende(f,blick,dt,2.2)});
}
// ---------- Tauben: ein Schwarm, der pickt und laeuft; rennt jemand hinein, fliegt er im Bogen uebers Wasser zu einem anderen Platz ----------
const PLAETZE=[[6,9.4],[9,-2.5],[9.5,-30],[9.5,30.5],[8,-44]];
function schwarm(n){
 let ort=0;const F=[],punkt=r=>{for(let i=0;i<20;i++){const a=zuf(0,6.28),l=Math.sqrt(Math.random())*r,x=PLAETZE[ort][0]+Math.cos(a)*l,z=PLAETZE[ort][1]+Math.sin(a)*l;if(frei(x,z)&&F.every(f=>Math.hypot((f.flug?.b||f.pos).x-x,(f.flug?.b||f.pos).z-z)>.34))return V(x,steh(x,z),z)}return V(PLAETZE[ort][0],1.8,PLAETZE[ort][1])};
 for(let i=0;i<n;i++){const p=punkt(1.9);F.push(tier('taube',p.x,p.y,p.z,{fern:46,nah:9,schnell:14}))}
 const auf=()=>{const w=PLAETZE.map((p,i)=>i).filter(i=>i!==ort&&Math.hypot(PLAETZE[i][0]-held.pos.x,PLAETZE[i][1]-held.pos.z)>13);if(!w.length)return;ort=eins(w);for(const f of F)starte(f,punkt(1.9),{hoch:zuf(3.2,5.5),dx:-zuf(7,12),tempo:zuf(8.5,10.5),warte:Math.min(.6,Math.max(0,weit(f)-1.2)*.16)+zuf(0,.12)})};
 lebt.push(dt=>{
  const nacht=W.zeit==='nacht';for(const f of F)f.sicht=!nacht;if(nacht)return;
  if(!F.some(f=>f.flug)&&F.some(f=>weit(f)<(rennt>2.2?2.4:.75)))auf();
  for(const f of F){if(f.flug){fliege(f,dt,false);continue}
   gerade(f,dt);f.z-=dt;const d=weit(f),scheu=d<1.9;
   if(scheu&&!f.weg){const a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z)+zuf(-.5,.5);f.weg=V(f.pos.x+Math.sin(a)*1.3,0,f.pos.z+Math.cos(a)*1.3);f.eilig=true;f.z=2.4}
   if(f.weg){const x=f.weg.x-f.pos.x,z=f.weg.z-f.pos.z,l=Math.hypot(x,z);wende(f,Math.atan2(x,z),dt,7);const v=(f.eilig?.66:.33)*dt,nx=f.pos.x+Math.sin(f.dreh)*v,nz=f.pos.z+Math.cos(f.dreh)*v;f.spiele('Walk');f.tempo=f.eilig?1.8:1;if(l<.08||f.z<0||!frei(nx,nz)){f.weg=null;f.eilig=false;f.tempo=1;f.spiele('Idle');f.z=zuf(.4,1.6)}else{f.pos.x=nx;f.pos.z=nz;f.pos.y=steh(nx,nz)}}
   else if(f.z<0){const r=Math.random();if(r<.42){f.weg=punkt(1.9);f.z=7}else if(r<.8){f.spiele('Pick');f.z=1.9*(1+(Math.random()*2.6|0))-.05}else{f.spiele('Idle');f.z=zuf(1,3.4)}}}});
}
// ---------- Enten: schwimmen hintereinander ihre Runde vor der Kaimauer, ab und zu gruendelt eine ----------
function enten(){
 const M=[-6.3,30],R=[2.5,6.6],ort=s=>[M[0]+Math.cos(s)*R[0]+Math.sin(s*2.3)*.5,M[1]+Math.sin(s)*R[1]],F=['erpel','ente','ente'].map((n,i)=>{const f=tier(n,0,0,0,{fern:60,nah:11,schatten:0});f.s=-i*.24;f.see=true;f.tauch=zuf(6,22);return f});
 lebt.push(dt=>F.forEach((f,i)=>{
  const soll=i?F[i-1].s-.24:null;f.tauch-=dt;let v=.055*(i?klemm(1+(soll-f.s)*7,.15,2.4):F.some(q=>q.ziel==='Tauch')?.35:1);
  if(f.ziel==='Tauch'){v=0;if(f.tauch<0){f.spiele('Swim');f.tauch=zuf(14,36)}}else if(f.tauch<0){f.spiele('Tauch');f.tauch=4.5}else f.spiele(v>.02?'Swim':'Idle');
  f.s+=v*dt;const [x,z]=ort(f.s),[x1,z1]=ort(f.s+.02);f.pos.set(x,-.012,z);wende(f,Math.atan2(x1-x,z1-z),dt,4)}));
}
// ---------- Fische: springen in der Naehe des Forschers aus dem Hafenbecken ----------
const wasserFrei=(x,z)=>hoehe(x,z)<-1.2&&!frei(x,z)&&!(z>2&&z<13.6)&&!(x<-6&&z>-6&&z<3)&&!(x>-11&&z>20&&z<39);
function fisch(){
 const f=tier('fisch',0,-9,0,{fern:40,nah:14,schatten:0});f.sicht=false;let t=-zuf(3,8),a=null;
 lebt.push(dt=>{t+=dt;if(t<0)return;
  if(!a){t=-1;const k=W.kamera,vor=k.getWorldDirection(_d),w0=Math.atan2(vor.x,vor.z);for(let i=0;i<14;i++){const w=w0+zuf(-.55,.55),l=zuf(6,22),x=k.position.x+Math.sin(w)*l,z=k.position.z+Math.cos(w)*l;if(wasserFrei(x,z)){a=[x,z,zuf(0,6.28),zuf(.55,.95)];break}}if(!a){t=-zuf(2,5);return}t=0;f.sicht=true;f.neu=true;f.dreh=a[2];platsch(a[0],a[1],.6)}
  const d=.62+a[3]*.42,u=t/d;if(u>=1){platsch(f.pos.x,f.pos.z,1);Ton.tier('platsch',f.pos.x,f.pos.z);f.sicht=false;a=null;t=-(Math.random()<.3?zuf(.5,1.5):zuf(5,15));return}
  f.pos.set(a[0]+Math.sin(a[2])*u*1.25,-.18+4*u*(1-u)*(a[3]+.18),a[1]+Math.cos(a[2])*u*1.25);f.wurzel.rotation.x=-1.05*(1-2*u);f.wurzel.rotation.z=.35*Math.sin(u*9)});
}
// ---------- Katzen: eine sitzt und schaut dem Forscher nach, zwei schlafen ----------
function katzen(){
 for(const [n,x,y,z,w] of [['katze_sitzt',9.3,2.25,23.6,-2.2],['katze_schlaeft',3.09,2.26,28.7,1.57],['katze_schlaeft',19.6,2.27,52.5,-.4]]   // Kiste am Marktstand, Bank, Saecke am Siedehaus
 ){
  const f=tier(n,x,y,z,{dreh:w,fern:34,nah:11,schatten:.75}),k=f.kn.find(b=>b.name==='Kopf'),h=new T.Object3D();h.position.copy(k.position);h.rotation.order='YXZ';k.parent.add(h);h.add(k);k.position.set(0,0,0);f.z=zuf(4,14);
  if(n==='katze_sitzt')lebt.push(dt=>{f.z-=dt;const d=weit(f),da=d<8&&f.ziel==='Idle',s=1-Math.exp(-dt*3.2);h.rotation.y+=((da?klemm(winkel(Math.atan2(held.pos.x-f.pos.x,held.pos.z-f.pos.z)-f.dreh),-1.35,1.35):0)-h.rotation.y)*s;h.rotation.x+=((da?klemm(-Math.atan2(held.pos.y+1.1-f.pos.y-.36,Math.max(d,.5))*.75,-.6,.35):0)-h.rotation.x)*s;if(f.z<0){if(f.ziel==='Idle'&&d>4){f.spiele('Putz');f.z=5.95}else{f.spiele('Idle');f.z=zuf(8,20)}}})}
}
// ---------- Hasen: fressen auf der Wiese, hoppeln herum und laufen weg, wenn man naeher kommt ----------
function hase(hx,hz){
 const f=tier('hase',hx,steh(hx,hz),hz,{fern:52,nah:12});let nach=null,flieht=false;const gut=(x,z)=>frei(x,z)&&hoehe(x,z)>.9&&Math.hypot(x-hx,z-hz)<17;
 lebt.push(dt=>{
  f.z-=dt;const d=weit(f);
  if(d<4.6&&!flieht){const a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z);for(const b of [0,.5,-.5,1,-1,1.6,-1.6,2.3,-2.3]){const l=zuf(7,10),x=f.pos.x+Math.sin(a+b)*l,z=f.pos.z+Math.cos(a+b)*l;if(gut(x,z)&&gut((x+f.pos.x)/2,(z+f.pos.z)/2)){nach=[x,z];flieht=true;f.z=4;break}}}
  if(nach){const x=nach[0]-f.pos.x,z=nach[1]-f.pos.z,l=Math.hypot(x,z),q=f.akt.Hop,ph=q.time/q.getClip().duration;f.spiele('Hop');f.tempo=flieht?1.55:.95;wende(f,Math.atan2(x,z),dt,flieht?10:5);const v=(flieht?4.9:1.25)*dt*(ph>.10&&ph<.80?1.3:.2),nx=f.pos.x+Math.sin(f.dreh)*v,nz=f.pos.z+Math.cos(f.dreh)*v;
   if(l<.35||f.z<0||!frei(nx,nz)){nach=null;flieht=false;f.tempo=1;f.spiele('Idle');f.z=zuf(1,3)}else{f.pos.x=nx;f.pos.z=nz}}
  else if(f.z<0){const r=Math.random();if(r<.52){f.spiele('Fress');f.z=2.4*(1+(Math.random()*2.4|0))}else if(r<.76){f.spiele('Idle');f.z=zuf(2,6)}else{const a=zuf(0,6.28),l=zuf(.8,2.6),x=hx+Math.sin(a)*l,z=hz+Math.cos(a)*l;if(gut(x,z)){nach=[x,z];f.z=5}else f.z=1}}
  f.pos.y=steh(f.pos.x,f.pos.z);const e=.35,nx=hoehe(f.pos.x-e,f.pos.z)-hoehe(f.pos.x+e,f.pos.z),nz=hoehe(f.pos.x,f.pos.z-e)-hoehe(f.pos.x,f.pos.z+e),s=Math.sin(f.dreh),c=Math.cos(f.dreh),r=f.wurzel.rotation,k=1-Math.exp(-dt*8);r.x+=(Math.atan((nx*s+nz*c)/(2*e))-r.x)*k});
}
export function tiereBau(h){
 held=h;const S=stadt.info.sitze||[],N=S.filter(p=>p[0]>0&&p[2]<0),Z=S.filter(p=>p[0]>0&&p[2]>12||p[0]<0&&p[2]>11),bn=new Set,bz=new Set;
 for(let i=0;i<2;i++)moewe(N,bn,[-6,0]);for(let i=0;i<4;i++)moewe(Z,bz,[-2,7]);
 schwarm(6);enten();fisch();katzen();for(const p of HASEN)hase(...p);
}
const HASEN=[[46,45],[60,-8],[-3,-78],[-27,-84]];
export function tiereTakt(dt,tempo){rennt=tempo;for(const f of lebt)f(dt)}
