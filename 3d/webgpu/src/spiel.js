// Spielbarer Teil: Figur steuern, Verfolgerkamera, Leute, Stoffmon und Dinge zum Antippen, Kamerafahrten, Tageszeit, Foto-Modus
import * as T from 'three/webgpu';
import {W,U,klemm,misch,sanft} from './welt.js';
import {hoehe} from './gelaende.js';
import {frei,steh,sicht,karteLaden} from './karte.js';
import {Figur,figurenLaden,grosseLaden,figurenTakt} from './figuren.js';
import {LEUTE,STATIONEN,FOLGE,STOFFMON} from './texte.js';
import {O,ort,blende,redeWeiter} from './oberflaeche.js';
import {ZEITEN} from './licht.js';
import {zeitSetzen} from './himmel.js';
import {B} from './bild.js';
import {weg} from './weg.js';
import {S as SP,N,laden,sichern,team} from './stand.js';
import {MISS} from './regeln.js';
import {wechselSetzen} from './stadt.js';
import {wasser} from './wasser.js';
import {A,stand,ziel} from './ablauf.js';
import {Ton} from './ton.js';
import {knoepfe} from './buch.js';
import {tiereBau,tiereTakt} from './tiere.js';
export const spiel={an:false,fahrt:null,foto:false};
const V=(x,y,z)=>new T.Vector3(x,y,z),tasten=new Set(),joy={x:0,y:0},leute=[],tiere=[],dinge=[];
const S={gier:.06,nick:.15,weit:4.5,ist:4.5,ruhe:0,redet:null,tempo:0,zeig:0,geh:null};let letzt=null;let held,nah=null;
const winkel=a=>Math.atan2(Math.sin(a),Math.cos(a));
export const TRUHE=V(15.8,2.6,-42.2),TUER=V(16.75,1.8,3.2),LABORTUER=[15.4,3.2];
const START=[5.3,20.2];
export async function spielBau(szene){
 laden();const gross=Object.keys(STOFFMON).filter(k=>team().some(m=>m.sp===k&&m.lvl>=3));
 await Promise.all([karteLaden(),figurenLaden(szene),gross.length?grosseLaden():null]);
 const o=N.ort&&frei(N.ort[0],N.ort[1])?N.ort:START;spiel.neu=!N.ort;
 held=spiel.held=new Figur('forscher',{s:1,dreh:N.ort?.[2]??Math.PI,fern:200,ph:0});held.nah=60;held.pos.set(o[0],steh(o[0],o[1]),o[1]);held.schnell=11;if(N.ort)S.gier=held.dreh+Math.PI;
 for(const l of LEUTE){const f=new Figur(l.figur||l.id,{s:1,dreh:Math.atan2(l.d[0],l.d[1])});f.pos.set(l.x,steh(l.x,l.z),l.z);f.l=l;f.grund=f.dreh;leute.push(f);dinge.push({id:l.id,art:'leute',f,pos:f.pos,hoehe:f.hoehe,r:2.9,name:l.n,tun:'Sprechen'});if(!frei(l.x,l.z))console.warn('Platz gesperrt:',l.id)}
 const tier=(n,x,z,s,o)=>{const [name,,evo]=STOFFMON[n]||[n],g=gross.includes(n),f=new Figur(g?{salzling:'salzkristor',destillo:'destillaris',sandkrab:'duenkrab',ferrox:'ferrodon'}[n]:n,{s});f.pos.set(x,steh(x,z),z);Object.assign(f,{x0:x,z0:z,t:Math.random()*9,sp:n},o);f.grund=f.dreh;tiere.push(f);if(STOFFMON[n])dinge.push({id:n,art:'mon',f,pos:f.pos,hoehe:f.hoehe,r:3.3,name:g?evo:name,tun:'Anfüttern'});return f};
 tier('salzling',47.6,66.3,.85,{art:'huepf',r:1.6});tier('salzling',34.9,79.0,.7,{art:'huepf',r:1.1});tier('destillo',23.6,57.6,.9,{art:'steht',dreh:-1.2});tier('sandkrab',-2.6,61.6,.8,{art:'seit',r:-1.9,dreh:-2.3});tier('ferrox',13.2,84.1,.95,{art:'sucht',dreh:-2.2});tier('tropfi',-9.5,17.5,.8,{art:'schwimmt',r:3.4,schatten:0});
 for(const k of FOLGE){const s=STATIONEN[k];dinge.push({id:k,art:'tafel',pos:V(s.x,steh(s.x+s.d[0]*1.4,s.z+s.d[1]*1.4),s.z),hoehe:1.75,r:2.9,name:'Schautafel: '+s.n,tun:'Lesen',s})}
 dinge.push({id:'truhe',art:'truhe',pos:V(TRUHE.x,1.8,TRUHE.z),hoehe:1.1,r:2.3,name:'Alte Salztruhe',tun:'Öffnen'},{id:'labor',art:'tuer',pos:TUER,hoehe:2.5,r:2.3,name:'Trennlabor',tun:'Eintreten'});
 for(const m of MISS)wechselSetzen(m.id,SP.c2.m[m.id]===2);wasser.oel.value=SP.c2.m.m5===2?0:1;
 tiereBau(held);eingabe();stand();W.takt.unshift(takt);
}
export const ding=id=>dinge.find(d=>d.id===id);
// ---------- Eingabe ----------
const halt=()=>{S.geh=null};
function eingabe(){
 const pad=O.pad;let pid=null;const lenk=e=>{const r=pad.getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2,m=Math.max(Math.hypot(x,y),r.width*.36);joy.x=x/m;joy.y=y/m;O.knauf.style.transform=`translate(${joy.x*r.width*.29}px,${joy.y*r.width*.29}px)`},los=()=>{pid=null;joy.x=joy.y=0;O.knauf.style.transform=''};
 pad.onpointerdown=e=>{halt();pid=e.pointerId;pad.setPointerCapture(pid);lenk(e)};pad.onpointermove=e=>{if(e.pointerId===pid)lenk(e)};pad.onlostpointercapture=pad.onpointercancel=los;
 const c=W.R.domElement,zeig=new Map();let kneif=0,tipp=null;
 c.addEventListener('pointerdown',e=>{if(spiel.fahrt){spiel.fahrt.ende();return}zeig.set(e.pointerId,[e.clientX,e.clientY]);tipp=zeig.size===1?{x:e.clientX,y:e.clientY,t:performance.now()}:null;c.setPointerCapture(e.pointerId);kneif=0});
 c.addEventListener('pointermove',e=>{const p=zeig.get(e.pointerId);if(!p||O.fremd())return;const dx=e.clientX-p[0],dy=e.clientY-p[1];if(tipp&&Math.hypot(e.clientX-tipp.x,e.clientY-tipp.y)<9)return;tipp=null;p[0]=e.clientX;p[1]=e.clientY;if(zeig.size===1){const k=e.pointerType==='touch'?.0056:.0042;S.gier-=dx*k;S.nick=klemm(S.nick+dy*k*.72,-.42,1.25);S.ruhe=1.4}else{const [a,b]=[...zeig.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(kneif)S.weit=klemm(S.weit*kneif/d,2.1,spiel.foto?16:8);kneif=d}});
 c.addEventListener('pointerup',e=>{if(tipp&&performance.now()-tipp.t<350){if(O.rede.classList.contains('an'))redeWeiter();else if(!O.offen()&&!spiel.foto&&!blick)antippen(e.clientX,e.clientY)}tipp=null});
 for(const n of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(n,e=>{zeig.delete(e.pointerId);kneif=0});
 c.addEventListener('wheel',e=>{e.preventDefault();if(!O.fremd())S.weit=klemm(S.weit*(1+Math.sign(e.deltaY)*.09),2.1,spiel.foto?16:8)},{passive:false});
 addEventListener('keydown',e=>{if(spiel.fahrt){spiel.fahrt.ende();return}const k=e.key.toLowerCase();if(k==='escape'){O.schliessen();return}if(O.rede.classList.contains('an')){if([' ','enter','e'].includes(k)&&!document.activeElement?.closest?.('.wahl'))redeWeiter();return}if(O.offen())return;if(k==='e'||k===' '||k==='enter'){if(!e.repeat&&document.activeElement?.tagName!=='BUTTON'){e.preventDefault();tat()}}else{tasten.add(k);if(/^(w|a|s|d|arrow)/.test(k))halt()}});
 addEventListener('keyup',e=>tasten.delete(e.key.toLowerCase()));addEventListener('blur',()=>{tasten.clear();los()});
 O.tat.onclick=tat;O.foto.onclick=()=>foto(false);knoepfe();
 O.zeichen.onclick=()=>{const z=ziel();if(z)hin(z)};O.name.onclick=()=>{if(nah)tu(nah)};
 addEventListener('pagehide',merken);document.addEventListener('visibilitychange',()=>{if(document.hidden)merken()});
}
export function foto(an){spiel.foto=an;halt();document.body.classList.toggle('foto',an);O.foto.hidden=!an;if(!an)S.weit=Math.min(S.weit,5)}
const merken=()=>{if(held&&!spiel.fahrt&&!spiel.drin){N.ort=[+held.pos.x.toFixed(2),+held.pos.z.toFixed(2),+winkel(held.dreh).toFixed(2)];sichern()}};
let wechselt=false;export async function zeitWechsel(n){if(wechselt||n===W.zeit)return;wechselt=true;try{await blende(async()=>{await zeitSetzen(n,W.szene);await new Promise(r=>setTimeout(r,300))});N.zeit=n;sichern();ort(ZEITEN[n].name,2600)}finally{wechselt=false}}
// ---------- Antippen und Hinlaufen ----------
function antippen(x,y){let b=null,bl=64;for(const d of dinge){const l=held.pos.distanceTo(d.pos);if(l>70)continue;const q=bildort(_w.copy(d.pos).setY(d.pos.y+d.hoehe*.55));if(q.hinter)continue;const r=Math.hypot(q.x-x,q.y-y)-Math.min(60,innerHeight*.5*d.hoehe/Math.max(1,W.kamera.position.distanceTo(d.pos)));if(r<bl&&r<26){bl=r;b=d}}if(b)hin(b)}
export function hin(d){
 if(held.pos.distanceTo(_w.copy(d.pos).setY(held.pos.y))<d.r-.2){tu(d);return}
 const z=d.art==='tafel'?[d.pos.x+d.s.d[0]*1.5,d.pos.z+d.s.d[1]*1.5]:d.id==='labor'?LABORTUER:[d.pos.x,d.pos.z],p=weg(held.pos.x,held.pos.z,z[0],z[1],d.art==='tafel'?.7:d.id==='labor'?1:d.r-.9,leute.filter(f=>f!==d.f).map(f=>[f.pos.x,f.pos.z,.85]));
 if(p&&p.length>1){S.geh={p,i:1,d,fest:0};Ton.spiel('tick')}
}
// ---------- Aufgabe ----------
function tat(){if(O.offen()||!nah||spiel.foto)return;tu(nah)}
async function tu(d){halt();joy.x=joy.y=0;if(S.redet)return;try{await A.tu(d)}finally{S.redet=null;d.f?.spiele('Idle');stand();merken()}}
// ---------- Kamerafahrt am Anfang ----------
export function titel(){ort(ZEITEN[W.zeit].name,6200);setTimeout(()=>{if(spiel.fahrt)O.tippen.classList.add('an')},1800)}
export function fahrt(){
 const P_=[V(-92,7,44),V(-62,5.2,27),V(-43,8.5,19.5),V(-20,7.6,18.6),V(-4,5.0,20.5)],Z=[V(-24,9,2),V(-20,8,2),V(-6,8,-4),V(12,7,-12),V(9,4.0,-8)],a=new T.CatmullRomCurve3(P_,false,'centripetal'),b=new T.CatmullRomCurve3(Z,false,'centripetal'),D=13;let t=0,w0=0;
 spiel.fahrt={ende(){if(!w0)w0=1e-4},takt(dt){if(!w0)t+=dt;const u=Math.min(1,t/D);if(u>.80&&!w0)w0=1e-4;const e=u*u*(3-2*u)*.35+u*.65,k=W.kamera,p=a.getPoint(e),z=b.getPoint(e);
  if(w0){w0=Math.min(1,w0+dt/2.6);const w=sanft(0,1,w0),q=kameraZiel(dt);p.lerp(q.p,w);z.lerp(q.z,w);O.tippen.classList.remove('an');if(w0>=1){spiel.fahrt=null;O.hud.classList.add('an');A.begruessung()}}
  k.position.copy(p);k.lookAt(z)}};
}
// Eigene Kameraeinstellung (Schautafel, Stoffmon, kurze Szenen): {p,z,fov}; hart = Schnitt statt Fahrt
let blick=null,bw=0;const _bp=V(0,0,0),_bz=V(0,0,0);
export function schau(b,hart=false){if(b){if(!blick||hart){_bp.copy(b.p);_bz.copy(b.z)}blick=b;if(hart){bw=1;B.neustart?.()}}else{blick=null;if(hart){bw=0;augeDa=false;B.neustart?.()}}}
// ---------- Takt ----------
const auge=V(0,0,0);let augeDa=false;
function kameraZiel(dt){
 const k=1-Math.exp(-dt*13),h=held.pos,s=S.redet;if(!augeDa){auge.copy(h);augeDa=true}auge.x+=(h.x-auge.x)*k;auge.z+=(h.z-auge.z)*k;auge.y+=(h.y-auge.y)*(1-Math.exp(-dt*7));
 const r=V(Math.cos(S.gier),0,-Math.sin(S.gier)),hoch=misch(1.42,1.62,sanft(2,5,S.ist)),z=auge.clone();z.y+=hoch;if(s){z.lerp(s.pos.clone().setY(s.pos.y+s.hoehe*.8),.5*S.zeig);z.y-=.42*S.zeig}z.addScaledVector(r,.30*(1-(S.zeig||0)));
 const d=V(Math.sin(S.gier)*Math.cos(S.nick),Math.sin(S.nick),Math.cos(S.gier)*Math.cos(S.nick)),w=misch(S.weit,3.1,S.zeig||0),l=sicht(z,d,w);S.ist+=(l-S.ist)*(1-Math.exp(-dt*(l<S.ist?18:3.2)));const p=z.clone().addScaledVector(d,S.ist);p.y=Math.max(p.y,hoehe(p.x,p.z)+.28,.32);return {p,z};
}
let fuss=-1,merkZeit=0;
function takt(dt){
 if(spiel.drin){merkZeit=0;return}                                                                // im Trennlabor steht die Welt draussen still
 // laufen
 let x=joy.x,y=joy.y;if(tasten.size){x+=(tasten.has('d')||tasten.has('arrowright')?1:0)-(tasten.has('a')||tasten.has('arrowleft')?1:0);y+=(tasten.has('s')||tasten.has('arrowdown')?1:0)-(tasten.has('w')||tasten.has('arrowup')?1:0)}
 const still=O.offen()||spiel.fahrt||spiel.foto||S.redet||blick;if(still)x=y=0;let m=Math.min(1,Math.hypot(x,y));if(m<.12)m=0;S.ruhe=Math.max(0,S.ruhe-dt);if(m)halt();
 let zielw=null;const g=S.geh;if(g&&!still){const p=held.pos,q=g.p[g.i];let dx=q[0]-p.x,dz=q[1]-p.z,l=Math.hypot(dx,dz);if(l<.45&&g.i<g.p.length-1){g.i++;dx=g.p[g.i][0]-p.x;dz=g.p[g.i][1]-p.z;l=Math.hypot(dx,dz)}
  const d=g.d,da=d&&Math.hypot(d.pos.x-p.x,d.pos.z-p.z)<d.r-.35&&(d.art!=='tafel'||g.i===g.p.length-1);if(da||g.i===g.p.length-1&&l<.4){halt();if(d&&Math.hypot(d.pos.x-p.x,d.pos.z-p.z)<d.r+.3)tu(d)}
  else{zielw=Math.atan2(dx,dz);m=1;g.fest=S.tempo<.8?g.fest+dt:0;if(g.fest>1.6)halt()}}
 const soll=m?misch(1.5,5.6,sanft(.15,.95,m)):0;S.tempo+=(soll-S.tempo)*(1-Math.exp(-dt*(soll>S.tempo?7:12)));
 if(m){const w=zielw??S.gier+Math.atan2(x,y);const dr=winkel(w-held.dreh);held.dreh+=dr*(1-Math.exp(-dt*11));if(zielw!==null){if(!S.ruhe){S.gier+=winkel(held.dreh+Math.PI-S.gier)*(1-Math.exp(-dt*1.5));S.nick+=(.17-S.nick)*(1-Math.exp(-dt*.8))}}else if(!S.ruhe&&y<.35)S.gier+=Math.sin(winkel(held.dreh+Math.PI-S.gier))*dt*.95*Math.abs(x)}
 if(S.tempo>.05){const w=S.tempo*dt,p=held.pos;let ok=false;for(const a of [0,.35,-.35,.75,-.75,1.15,-1.15]){const c=Math.cos(a),nx=p.x+Math.sin(held.dreh+a)*w*c,nz=p.z+Math.cos(held.dreh+a)*w*c;if(frei(nx,nz)&&!voll(nx,nz)&&steh(nx,nz)-p.y<.62){p.x=nx;p.z=nz;ok=true;break}}if(!ok)S.tempo*=.5}
 const hh=steh(held.pos.x,held.pos.z);held.pos.y+=(hh-held.pos.y)*(1-Math.exp(-dt*16));held.spiele(S.tempo>.45?'Run':'Idle');held.tempo=S.tempo>.45?klemm(S.tempo/5.0,.45,1.15):1;
 {const r=held.akt.Run,n=S.tempo>.45?r.time/r.getClip().duration*2|0:-1;if(n!==fuss){fuss=n;if(n>=0)Ton.schritt(held.pos.x,held.pos.z,S.tempo,n?-1:1)}}   // Schritt genau dann, wenn ein Fuss aufsetzt
 U.held.value.copy(held.pos);held.neig=0;if((merkZeit+=dt)>6&&S.tempo<.1&&!still){merkZeit=0;merken()}
 // Leute
 nah=null;let best=9;for(const f of leute){const dx=held.pos.x-f.pos.x,dz=held.pos.z-f.pos.z,d=Math.hypot(dx,dz);
  const z=f.schaut?Math.atan2(f.schaut.x-f.pos.x,f.schaut.z-f.pos.z):d<5.5||S.redet===f?Math.atan2(dx,dz):f.grund;f.dreh+=klemm(winkel(z-f.dreh)*4,-2.4,2.4)*dt;if(d<5&&!f.gruss&&!S.redet&&!spiel.fahrt&&!blick){f.gruss=2.25;f.spiele('Greet')}if(f.gruss>0){f.gruss-=dt;if(f.gruss<=0){f.gruss=-1;if(S.redet!==f)f.spiele('Idle')}}if(d>16)f.gruss=0}
 if(!spiel.fahrt)for(const e of dinge){const d=Math.hypot(held.pos.x-e.pos.x,held.pos.z-e.pos.z)/e.r;if(d<1&&d<best&&Math.abs(held.pos.y-e.pos.y)<2.2){best=d;nah=e}}
 S.zeig=(S.zeig||0)+((S.redet?1:0)-(S.zeig||0))*(1-Math.exp(-dt*3.4));if(S.redet){const f=S.redet,a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z);held.dreh+=winkel(a-held.dreh)*(1-Math.exp(-dt*7));if(!S.ruhe){const q=winkel(a+Math.PI+.62-S.gier);S.gier+=q*(1-Math.exp(-dt*2.2));S.nick+=(.10-S.nick)*(1-Math.exp(-dt*2))}}
 // Stoffmon
 for(const f of tiere){if(f.rest){f.pos.x-=f.rest.x;f.pos.z-=f.rest.z}   // nach einer Flucht laeuft es in seine Bahn zurueck
  if(!f.fest)f.t+=dt;if(f.fest){const s=f.schaut||held.pos,a=Math.atan2(s.x-f.pos.x,s.z-f.pos.z);f.dreh+=winkel(a-f.dreh)*(1-Math.exp(-dt*5));f.pos.y=steh(f.pos.x,f.pos.z)+(f.hopp?Math.abs(Math.sin(W.t*7))*.22:0);continue}
  if(f.art==='huepf'){const a=Math.floor(f.t/3.6),u=f.t%3.6,zi=q=>{const w=Math.sin(q*127.1+f.x0)*43758.5,v=Math.sin(q*311.7+f.z0)*24634.6;return[f.x0+(w-Math.floor(w)-.5)*2*f.r,f.z0+(v-Math.floor(v)-.5)*2*f.r]},p=zi(a),q=zi(a+1),h=u<1.8;f.spiele(h?'Hop':a%3===0?'Sparkle':'Idle');const w=sanft(0,1,klemm(u/1.8,0,1)),nx=misch(p[0],q[0],w),nz=misch(p[1],q[1],w);if(frei(nx,nz)){f.pos.x=nx;f.pos.z=nz}if(h)f.dreh+=winkel(Math.atan2(q[0]-p[0],q[1]-p[1])-f.dreh)*(1-Math.exp(-dt*6));f.pos.y=steh(f.pos.x,f.pos.z)}
  else if(f.art==='seit'){const u=f.t%7,s=u<1.8?sanft(0,1,u/1.8):u<3.5?1:u<5.3?1-sanft(0,1,(u-3.5)/1.8):0,w=f.dreh+Math.PI/2;f.pos.x=f.x0+Math.sin(w)*s*f.r;f.pos.z=f.z0+Math.cos(w)*s*f.r;f.pos.y=steh(f.pos.x,f.pos.z);f.spiele(u<1.8||u>3.5&&u<5.3?'Sidestep':u>5.3?'Snap':'Idle')}
  else if(f.art==='steht'){const u=f.t%11;f.spiele(u<2.1?'Swirl':u>6&&u<7.8?'Condense':'Idle')}
  else if(f.art==='sucht'){const u=f.t%12.4,k=Math.floor(f.t/12.4),r=q=>{const w=Math.sin(q*91.7+3)*31415.9;return(w-Math.floor(w)-.5)*2.4};f.spiele(u<4.2?'Sniff':u>7.4&&u<9.2?'Bristle':'Idle');const nx=misch(f.x0+r(k),f.x0+r(k+1),sanft(9.6,12.2,u)),nz=misch(f.z0+r(k+50),f.z0+r(k+51),sanft(9.6,12.2,u));if(frei(nx,nz)){if(u>9.6)f.dreh+=winkel(Math.atan2(nx-f.pos.x||1e-6,nz-f.pos.z)-f.dreh)*(1-Math.exp(-dt*4))*(Math.hypot(nx-f.pos.x,nz-f.pos.z)>.0005?1:0);f.pos.x=nx;f.pos.z=nz}f.pos.y=steh(f.pos.x,f.pos.z)}
  else if(f.art==='schwimmt'){const a=f.t*.42;f.pos.set(f.x0+Math.cos(a)*f.r,-.27+Math.sin(f.t*1.7)*.05,f.z0+Math.sin(a)*f.r*.6);f.dreh=Math.atan2(-Math.sin(a),Math.cos(a)*.6);f.spiele(Math.sin(f.t*.23)>.86?'Joy':'Swim')}
  if(f.rest){const k=Math.exp(-dt*1.5);f.rest.x*=k;f.rest.z*=k;f.pos.x+=f.rest.x;f.pos.z+=f.rest.z;if(Math.hypot(f.rest.x,f.rest.z)<.01)f.rest=null}}
 tiereTakt(dt,S.tempo);
 // Kamera
 let fz=(innerWidth<innerHeight?66:52)+sanft(3,5.6,S.tempo)*4;
 if(spiel.fahrt)spiel.fahrt.takt(dt);else if(!spiel.frei){const q=kameraZiel(dt);bw+=((blick?1:0)-bw)*(1-Math.exp(-dt*3.2));if(bw<.002&&!blick)bw=0;if(blick){const k=1-Math.exp(-dt*4);_bp.lerp(blick.p,k);_bz.lerp(blick.z,k)}if(bw){const w=sanft(0,1,bw);q.p.lerp(_bp,w);q.z.lerp(_bz,w);if(blick?.fov)fz=misch(fz,blick.fov*(innerWidth<innerHeight?1.25:1),w)}W.kamera.position.copy(q.p);W.kamera.lookAt(q.z);W.kamera.fov+=(fz-W.kamera.fov)*(blick&&bw===1?1:1-Math.exp(-dt*3));W.kamera.updateProjectionMatrix()}
 {const f=S.redet||letzt,z=S.redet||f?S.zeig:0;if(S.redet)letzt=S.redet;const t=Math.max(z<.02?0:z,blick?.tief?bw:0);B.g.tief.value=t;if(blick?.tief)B.g.fokus.value=blick.tief;else if(f)B.g.fokus.value=W.kamera.position.distanceTo(_v.copy(f.pos).setY(f.pos.y+f.hoehe*.7))}
 held.sicht=(S.ist>.8||bw>.5)&&!(blick&&blick.ohneHeld);W.kamera.updateMatrixWorld();figurenTakt(dt);anzeige();
}
const voll=(x,z)=>{for(const f of leute)if((f.pos.x-x)**2+(f.pos.z-z)**2<.34&&(f.pos.x-x)**2+(f.pos.z-z)**2<(f.pos.x-held.pos.x)**2+(f.pos.z-held.pos.z)**2)return true;return false};
// Schilder in der Welt
const _v=V(0,0,0),_w=V(0,0,0);export function bildort(p){_v.copy(p).project(W.kamera);const hinter=_v.clone().set(p.x,p.y,p.z).applyMatrix4(W.kamera.matrixWorldInverse).z>0;return{x:(_v.x*.5+.5)*innerWidth,y:(.5-_v.y*.5)*innerHeight,hinter}}
const marken=[];
function anzeige(){
 if(!O.hud.classList.contains('an'))return;
 O.tat.hidden=!nah;if(nah){if(O.tat.textContent!==nah.tun)O.tat.textContent=nah.tun;const q=bildort(_w.copy(nah.pos).setY(nah.pos.y+nah.hoehe+.22));if(O.name.dataset.n!==nah.id){O.name.dataset.n=nah.id;O.name.innerHTML='<b></b>';O.name.firstChild.textContent=nah.name}O.name.style.transform=`translate(-50%,-100%) translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`;O.name.style.opacity=1}else O.name.style.opacity=0;
 const z=ziel();O.zeichen.style.display=z?'':'none';if(z){const d=Math.hypot(z.pos.x-held.pos.x,z.pos.z-held.pos.z),q=bildort(_w.copy(z.pos).setY(z.pos.y+z.hoehe+.65));let {x,y}=q;const r=70;if(q.hinter){x=innerWidth-x;y=innerHeight*.5;x=x<innerWidth/2?-1e4:1e4}x=klemm(x,r,innerWidth-r);y=klemm(y,150,innerHeight-190);O.zeichen.style.transform=`translate(-50%,-100%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;O.zeichen.lastChild.textContent=d>4?Math.round(d)+' m':'';O.zeichen.style.opacity=nah&&d<4?0:1}
 // kleine Ausrufezeichen ueber Leuten, die noch Hilfe brauchen
 let n=0;for(const e of dinge){if(e===z||e===nah||!A.wartet(e))continue;const d=held.pos.distanceTo(e.pos);if(d>42)continue;const q=bildort(_w.copy(e.pos).setY(e.pos.y+e.hoehe+.35));if(q.hinter||q.x<-20||q.x>innerWidth+20)continue;const m=marken[n]||(marken[n]=O.marke());n++;m.ding=e;m.onclick=()=>hin(m.ding);m.style.display='';m.style.opacity=klemm((42-d)/8,0,1)*.95;m.style.transform=`translate(-50%,-100%) translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px) scale(${klemm(1.25-d/60,.7,1.15).toFixed(2)})`}
 for(;n<marken.length;n++)marken[n].style.display='none';
}
Object.assign(spiel,{S,leute,tiere,dinge,joy,tat,tu,hin,takt,merken,frei_:frei,steh});
