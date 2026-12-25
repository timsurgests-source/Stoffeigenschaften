// Tiere in Neonstadt: Tauben auf Reklamen und Platz, drei Katzen auf Fensterbaenken, ein Stadtfuchs, Igel in der Gruenanlage (Netze und Bewegungen: bau/tiere.py). Fledermaeuse und Motten: effekte.js
import * as T from 'three/webgpu';
import {W,klemm,sanft} from './welt.js';
import {hoehe} from './gelaende.js';
import {frei,steh} from './karte.js';
import {weg} from './weg.js';
import {Figur} from './figuren.js';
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
// ---------- Tauben: ruhen in einer Reihe auf einer Reklame oder einem Sims; am Tag picken sie auch auf dem Pflaster. Kommt jemand angerannt oder wird es ihnen langweilig, fliegen sie weiter ----------
// Reihen [x, y, z, bis x, Blickrichtung (0 = Sueden, 90 = Osten), bis z]: Unterkante der grossen Tafel (2), Dach der Drogerie, Elektroladen, Reklame an der Platzecke, drei Gesimse der Lichterstrasse
const REIHEN=[[-9.4,7.44,-23.1,-5,0],[4,7.44,-23.1,8.6,0],[11.7,5.587,10.3,14.3,0],[-25.85,7.5,13,-25.85,90,15.8],[22.7,9.54,23.03,24.7,180],[6.7,7.65,52.4,6.7,270,53.9],[6.85,7.52,72.9,6.85,270,74.4],[-6.93,7.568,62,-6.93,90,65]]
 .map(([x,y,z,x1,g,z1=z])=>({a:V(x,y,z),b:V(x1,y,z1),g:g*Math.PI/180,m:V((x+x1)/2,y,(z+z1)/2)}));
const PFLASTER=[[4,9.5],[-9,3.5],[13,-4],[-3,16.5],[1,58],[-1,81],[0,33]].map(([x,z])=>({m:V(x,0,z)}));
function schwarm(n,erste,treu=false){                    // treu: bleibt immer auf derselben Reklame
 let ort=erste,ruhe=zuf(30,70);const F=[],sitzt=i=>{const {a,b}=ort,p=a.clone().lerp(b,(i+.5)/n);p.addScaledVector(b.clone().sub(a).normalize(),zuf(-.07,.07));return p};
 const punkt=r=>{for(let i=0;i<20;i++){const a=zuf(0,6.28),l=Math.sqrt(Math.random())*r,x=ort.m.x+Math.cos(a)*l,z=ort.m.z+Math.sin(a)*l;if(frei(x,z)&&F.every(f=>Math.hypot((f.flug?.b||f.pos).x-x,(f.flug?.b||f.pos).z-z)>.34))return V(x,steh(x,z),z)}return V(ort.m.x,steh(ort.m.x,ort.m.z),ort.m.z)};
 for(let i=0;i<n;i++){const p=sitzt(i);F.push(tier('taube',p.x,p.y,p.z,{fern:52,nah:9,schnell:14,dreh:ort.g+zuf(-.5,.5)}))}
 const auf=()=>{
  const l=(W.zeit==='nacht'||Math.random()<.4?REIHEN:PFLASTER).filter(o=>o!==ort&&!schwaerme.some(s=>s()===o)),d=o=>Math.hypot(o.m.x-held.pos.x,o.m.z-held.pos.z),w=l.filter(o=>d(o)>(o.a?5:13)&&d(o)<48);ort=w.length?eins(w):l.sort((a,b)=>d(a)-d(b))[0];ruhe=zuf(40,95);
  F.forEach((f,i)=>{f.weg=null;f.tempo=1;starte(f,ort.a?sitzt(i):punkt(1.9),{hoch:zuf(2.4,4.6),dx:zuf(-5,5),dz:zuf(-3,3),tempo:zuf(8,10),warte:Math.min(.6,Math.max(0,weit(f)-1.2)*.16)+zuf(0,.18)})})};
 schwaerme.push(()=>ort);
 lebt.push(dt=>{
  const oben=!!ort.a;if(Math.random()<dt*.05&&weit(F[0])<16)Ton.tier('gurren',F[0].pos.x,F[0].pos.z);
  if(!F.some(f=>f.flug)){if(!treu)ruhe-=dt;if(!oben&&F.some(f=>weit(f)<(rennt>2.2?2.4:.75))||ruhe<0||!oben&&W.zeit==='nacht')auf()}
  for(const f of F){if(f.flug){if(fliege(f,dt,false)&&ort.a)f.soll=ort.g+zuf(-.45,.45);continue}
   gerade(f,dt);f.z-=dt;
   if(oben){f.spiele('Idle');f.fussY=undefined;if(f.soll!==undefined)wende(f,f.soll,dt,3);if(f.z<0){f.z=zuf(5,16);f.soll=ort.g+zuf(-.6,.6)}continue}
   const d=weit(f),scheu=d<1.9;
   if(scheu&&!f.weg){const a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z)+zuf(-.5,.5);f.weg=V(f.pos.x+Math.sin(a)*1.3,0,f.pos.z+Math.cos(a)*1.3);f.eilig=true;f.z=2.4}
   if(f.weg){const x=f.weg.x-f.pos.x,z=f.weg.z-f.pos.z,l=Math.hypot(x,z);wende(f,Math.atan2(x,z),dt,7);const v=(f.eilig?.66:.33)*dt,nx=f.pos.x+Math.sin(f.dreh)*v,nz=f.pos.z+Math.cos(f.dreh)*v;f.spiele('Walk');f.tempo=f.eilig?1.8:1;if(l<.08||f.z<0||!frei(nx,nz)){f.weg=null;f.eilig=false;f.tempo=1;f.spiele('Idle');f.z=zuf(.4,1.6)}else{f.pos.x=nx;f.pos.z=nz;f.pos.y=steh(nx,nz)}}
   else if(f.z<0){const r=Math.random();if(r<.42){f.weg=punkt(1.9);f.z=7}else if(r<.8){f.spiele('Pick');f.z=1.9*(1+(Math.random()*2.6|0))-.05}else{f.spiele('Idle');f.z=zuf(1,3.4)}}}});
}
const schwaerme=[];
// Kopf, der einem Tier unabhaengig von seiner Bewegung nachschauen laesst: zusaetzliches Gelenk zwischen Hals und Kopf
function schauKopf(f){const k=f.kn.find(b=>b.name==='Kopf'),h=new T.Object3D();h.position.copy(k.position);h.rotation.order='YXZ';k.parent.add(h);h.add(k);k.position.set(0,0,0);
 return(dt,da,auge)=>{const d=weit(f),s=1-Math.exp(-dt*3.2);h.rotation.y+=((da?klemm(winkel(Math.atan2(held.pos.x-f.pos.x,held.pos.z-f.pos.z)-f.dreh),-1.35,1.35):0)-h.rotation.y)*s;h.rotation.x+=((da?klemm(-Math.atan2(held.pos.y+1.1-f.pos.y-auge,Math.max(d,.5))*.75,-.6,.55):0)-h.rotation.x)*s}}
// ---------- Katzen auf Fensterbaenken: die schwarze am Elementlabor und die rote im ersten Stock ueber der Lichterstrasse schauen dem Forscher nach, die graue schlaeft an der warmen Saline ----------
export const KATZEN=[['katze_sitzt',30.6,3.8,-.86,.15],['katze_rot',-7.02,7.52,39.4,1.5],['katze_schlaeft',-63.4,4,-2.08,.1]];
function katzen(){
 for(const [n,x,y,z,w] of KATZEN){
  const f=tier(n,x,y,z,{dreh:w,fern:n==='katze_rot'?46:36,nah:11,schatten:.75}),schau=schauKopf(f);f.z=zuf(4,14);
  if(n!=='katze_schlaeft')lebt.push(dt=>{f.z-=dt;const d=weit(f);schau(dt,d<9&&f.ziel==='Idle',.36);if(f.z<0){if(f.ziel==='Idle'&&d>4){f.spiele('Putz');f.z=5.95}else{f.spiele('Idle');f.z=zuf(8,20)}}})}
}
// ---------- Stadtfuchs: schnuert abends und nachts von Ecke zu Ecke, schnueffelt, sitzt, schaut dem Forscher nach. Er haelt sich in dessen Naehe auf, laeuft aber weg, wenn man ihm zu nahe kommt ----------
const ECKEN=[[-22.6,52],[-4.2,53],[4,57.4],[23.6,57.3],[29,66],[30,31],[40,25.6],[40.2,4.6],[21,21],[-22,21.5],[-31,29],[-46,26.5],[-70.5,24],[-49,21.5],[-23.2,78],[-34,-24],[-23,-25.5],[22.6,-26],[33,-28],[45,-20],[57.3,8],[62,26],[-69.6,48],[2.5,88]];
function fuchs(){
 const f=tier('fuchs',-22.6,steh(-22.6,52),52,{fern:62,nah:13,schatten:.85}),schau=schauKopf(f);let pfad=null,i=0,eil=0,gesehen=0;f.z=2;
 const zu=weg_=>{const d=([x,z])=>Math.hypot(x-held.pos.x,z-held.pos.z),da=([x,z])=>Math.hypot(x-f.pos.x,z-f.pos.z),l=ECKEN.filter(e=>da(e)>5&&d(e)>(weg_?14:9)),w=l.filter(e=>d(e)<44&&(!weg_||Math.cos(Math.atan2(e[0]-f.pos.x,e[1]-f.pos.z)-Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z))>.1)),e=w.length?eins(w):l.sort((a,b)=>d(a)-d(b))[0];pfad=e&&weg(f.pos.x,f.pos.z,e[0],e[1],.6);i=1};
 lebt.push(dt=>{
  f.sicht=W.zeit!=='mittag';if(!f.sicht)return;f.z-=dt;eil-=dt;gesehen-=dt;const d=weit(f);
  if(d<(rennt>2.2?5.5:3.2)&&eil<0){zu(true);eil=4;f.halt=false}
  else if(d<10&&pfad&&eil<0&&gesehen<0&&Math.random()<dt*1.5){f.halt=true;f.z=zuf(2.5,4.5);gesehen=22}
  if(f.halt){f.spiele('Idle');f.tempo=1;wende(f,Math.atan2(held.pos.x-f.pos.x,held.pos.z-f.pos.z),dt,1.6);if(f.z<0)f.halt=false}
  else if(pfad){
   const p=pfad[i];if(!p){pfad=null;const r=Math.random();f.spiele(r<.4?'Schnupper':r<.7?'Sitz':'Idle');f.z=r<.4?zuf(3,7):zuf(7,16);f.tempo=1}
   else{const x=p[0]-f.pos.x,z=p[1]-f.pos.z,l=Math.hypot(x,z),v=eil>0?4.2:d>62?3:1.3;f.spiele('Walk');f.tempo=v/1.18;wende(f,Math.atan2(x,z),dt,eil>0?9:5);const s=Math.min(l,v*dt);f.pos.x+=x/(l||1)*s;f.pos.z+=z/(l||1)*s;if(l<.12)i++}}
  else if(f.z<0||d>80)zu(false),f.z=3;
  schau(dt,d<12&&(f.ziel==='Idle'||f.ziel==='Sitz'),.45);const y=steh(f.pos.x,f.pos.z);f.pos.y+=(y-f.pos.y)*(1-Math.exp(-dt*14))});
}
// ---------- Igel: trippelt abends und nachts schnueffelnd durch das Gras und rollt sich ein, wenn man ihm zu nahe kommt ----------
function igel(hx,hz){
 const f=tier('igel',hx,steh(hx,hz),hz,{fern:26,nah:8});let nach=null,schreck=0;const gut=(x,z)=>frei(x,z)&&Math.hypot(x-hx,z-hz)<7;
 lebt.push(dt=>{
  f.sicht=W.zeit!=='mittag';if(!f.sicht)return;f.z-=dt;const d=weit(f);if(d<(rennt>2.2?3.2:1.9))schreck=2.6;schreck-=dt;
  if(schreck>0){nach=null;f.spiele('Roll');f.z=1}
  else if(nach){const x=nach[0]-f.pos.x,z=nach[1]-f.pos.z,l=Math.hypot(x,z);f.spiele('Walk');wende(f,Math.atan2(x,z),dt,3);const nx=f.pos.x+Math.sin(f.dreh)*.26*dt,nz=f.pos.z+Math.cos(f.dreh)*.26*dt;if(l<.12||f.z<0||!frei(nx,nz)){nach=null;f.z=zuf(2,5)}else{f.pos.x=nx;f.pos.z=nz}}
  else{f.spiele('Idle');if(f.z<0){for(let i=0;i<8&&!nach;i++){const a=f.dreh+zuf(-1.6,1.6),l=zuf(.8,2.8),x=f.pos.x+Math.sin(a)*l,z=f.pos.z+Math.cos(a)*l;if(gut(x,z)&&gut((x+f.pos.x)/2,(z+f.pos.z)/2))nach=[x,z]}f.z=nach?14:1}}
  f.pos.y=steh(f.pos.x,f.pos.z)});
}
export function tiereBau(h){held=h;schwarm(6,REIHEN[2]);schwarm(5,REIHEN[7]);schwarm(4,REIHEN[0],true);katzen();fuchs();igel(-46,80);igel(33,63)}
export function tiereTakt(dt,tempo){rennt=tempo;for(const f of lebt)f(dt)}
