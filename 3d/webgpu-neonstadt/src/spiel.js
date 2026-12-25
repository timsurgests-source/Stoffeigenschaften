// Spielbarer Teil: Figur steuern, Verfolgerkamera, Leute und Dinge zum Antippen, Kamerafahrten, Tageszeit, Foto-Modus. Aufgaben und Gespraeche liefert das 2D-Spiel (anschluss.js)
import * as T from 'three/webgpu';
import {W,U,lade,klemm,misch,sanft} from './welt.js';
import {hoehe} from './gelaende.js';
import {frei,steh,sicht,karteLaden} from './karte.js';
import {Figur,figurenLaden,figurenTakt} from './figuren.js';
import {O,ort,blende} from './oberflaeche.js';
import {ZEITEN} from './licht.js';
import {zeitSetzen} from './himmel.js';
import {B} from './bild.js';
import {weg} from './weg.js';
import {K,kernLaden,kernTakt,merke,gemerkt} from './anschluss.js';
import {A,ziel,stand} from './ablauf.js';
import {monBau,monTakt} from './stoffmon.js';
import {tiereBau,tiereTakt} from './tiere.js';
import {gondelBau,gondelTakt} from './gondel.js';
import {Ton} from './ton.js';
export const spiel={an:false,fahrt:null,foto:false,kapitel:0,zeit:gemerkt.zeit};
const V=(x,y,z)=>new T.Vector3(x,y,z),tasten=new Set(),joy={x:0,y:0},leute=[],dinge=[];
const S={gier:Math.PI/2,nick:.12,weit:4.5,ist:4.5,ruhe:0,redet:null,tempo:0,zeig:0,geh:null};let letzt=null,held,nah=null;
const winkel=a=>Math.atan2(Math.sin(a),Math.cos(a)),blick2=g=>{const a=g*Math.PI/180;return Math.atan2(-Math.cos(a),Math.sin(a))};   // Grad im Lageplan -> Drehung der Figur
export const orte={};
export async function spielBau(szene){
 const mitKern=!W.q.has('test')||W.q.has('spiel'),[,,o]=await Promise.all([karteLaden(),figurenLaden(szene),lade('orte.json','json',.1),mitKern?kernLaden():null]);Object.assign(orte,o);
 const m=gemerkt.ort,s=m&&frei(m[0],m[1])?m:[o.start[0],o.start[1],blick2(o.start[2])];spiel.neu=!m;
 held=spiel.held=new Figur('forscher',{s:1,dreh:s[2],fern:200,ph:0});held.nah=60;held.pos.set(s[0],steh(s[0],s[1]),s[1]);held.schnell=11;S.gier=held.dreh+Math.PI;
 const kn=K.da?K.karte.N:[];
 for(const id in o.leute){const [x,z,g]=o.leute[id],n=kn.find(q=>q.id===id),f=new Figur(id==='bus6'?'bodo_hafen':id,{s:1,dreh:blick2(g)});f.pos.set(x,steh(x,z),z);f.grund=f.dreh;f.id=id;leute.push(f);dinge.push({id,art:'leute',f,pos:f.pos,hoehe:f.hoehe,r:2.9,name:n?.name||id,feld:n&&[n.x,n.y],tun:'Sprechen'});if(!frei(x,z))console.warn('Platz gesperrt:',id)}
 A.dinge(dinge);if(K.da)A.hoeren();monBau(szene,dinge);tiereBau(held);gondelBau();eingabe();stand();spiel.kapitel=A.kapitel();W.takt.unshift(takt);
}
// ---------- Eingabe ----------
const halt=()=>{S.geh=null};
const besetzt=()=>K.busy||O.offen();
function eingabe(){
 const pad=O.pad;let pid=null;const lenk=e=>{const r=pad.getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2,m=Math.max(Math.hypot(x,y),r.width*.36);joy.x=x/m;joy.y=y/m;O.knauf.style.transform=`translate(${joy.x*r.width*.29}px,${joy.y*r.width*.29}px)`},los=()=>{pid=null;joy.x=joy.y=0;O.knauf.style.transform=''};spiel.los=los;
 pad.onpointerdown=e=>{halt();pid=e.pointerId;pad.setPointerCapture(pid);lenk(e)};pad.onpointermove=e=>{if(e.pointerId===pid)lenk(e)};pad.onlostpointercapture=pad.onpointercancel=los;
 const c=W.R.domElement,zeig=new Map();let kneif=0,tipp=null;
 c.addEventListener('pointerdown',e=>{if(spiel.fahrt){spiel.fahrt.ende();return}zeig.set(e.pointerId,[e.clientX,e.clientY]);tipp=zeig.size===1?{x:e.clientX,y:e.clientY,t:performance.now()}:null;c.setPointerCapture(e.pointerId);kneif=0});
 c.addEventListener('pointermove',e=>{const p=zeig.get(e.pointerId);if(!p||O.fremd())return;const dx=e.clientX-p[0],dy=e.clientY-p[1];if(tipp&&Math.hypot(e.clientX-tipp.x,e.clientY-tipp.y)<9)return;tipp=null;p[0]=e.clientX;p[1]=e.clientY;if(zeig.size===1){const k=e.pointerType==='touch'?.0056:.0042;S.gier-=dx*k;S.nick=klemm(S.nick+dy*k*.72,-.42,1.25);S.ruhe=1.4}else{const [a,b]=[...zeig.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(kneif)S.weit=klemm(S.weit*kneif/d,2.1,spiel.foto?16:8);kneif=d}});
 c.addEventListener('pointerup',e=>{if(tipp&&performance.now()-tipp.t<350&&!besetzt()&&!spiel.foto&&!blick)antippen(e.clientX,e.clientY);tipp=null});
 for(const n of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(n,e=>{zeig.delete(e.pointerId);kneif=0});
 c.addEventListener('wheel',e=>{e.preventDefault();if(!O.fremd())S.weit=klemm(S.weit*(1+Math.sign(e.deltaY)*.09),2.1,spiel.foto?16:8)},{passive:false});
 addEventListener('keydown',e=>{if(spiel.fahrt){spiel.fahrt.ende();return}const k=e.key.toLowerCase();if(K.busy){if(['e','enter',' '].includes(k)&&!e.repeat){e.preventDefault();K.B.a()}return}if(k==='escape'){O.schliessen();return}if(O.offen())return;if(k==='e'||k===' '||k==='enter'){if(!e.repeat&&document.activeElement?.tagName!=='BUTTON'){e.preventDefault();tat()}}else{tasten.add(k);if(/^(w|a|s|d|arrow)/.test(k))halt()}});
 addEventListener('keyup',e=>tasten.delete(e.key.toLowerCase()));addEventListener('blur',()=>{tasten.clear();los()});
 O.tat.onclick=tat;O.foto.onclick=()=>foto(false);O.zeichen.onclick=()=>{const z=ziel();if(z)hin(z)};O.name.onclick=()=>{if(nah)tu(nah)};A.knoepfe();
 addEventListener('pagehide',merken);document.addEventListener('visibilitychange',()=>{if(document.hidden)merken()});
}
export function foto(an){spiel.foto=an;halt();document.body.classList.toggle('foto',an);O.foto.hidden=!an;if(!an)S.weit=Math.min(S.weit,5)}
const merken=()=>{if(held&&!spiel.fahrt&&!spiel.drin)merke({ort:[+held.pos.x.toFixed(2),+held.pos.z.toFixed(2),+winkel(held.dreh).toFixed(2)]})};
let wechselt=false;export async function zeitWechsel(n){if(wechselt||n===W.zeit)return;wechselt=true;try{await blende(async()=>{await zeitSetzen(n,W.szene);await new Promise(r=>setTimeout(r,300))});merke({zeit:n});ort(ZEITEN[n].name,2600)}finally{wechselt=false}}
// ---------- Antippen und Hinlaufen ----------
function antippen(x,y){let b=null,bl=64;for(const d of dinge){if(d.weg)continue;const l=held.pos.distanceTo(d.pos);if(l>(d.weit||70))continue;const q=bildort(_w.copy(d.pos).setY(d.pos.y+d.hoehe*.55));if(q.hinter)continue;const r=Math.hypot(q.x-x,q.y-y)-Math.min(60,innerHeight*.5*d.hoehe/Math.max(1,W.kamera.position.distanceTo(d.pos)));if(r<bl&&r<26){bl=r;b=d}}if(b)hin(b)}
export function hin(d){
 if(held.pos.distanceTo(_w.copy(d.pos).setY(held.pos.y))<d.r-.2){tu(d);return}
 const p=weg(held.pos.x,held.pos.z,d.pos.x,d.pos.z,Math.max(.6,d.r-.9),leute.filter(f=>f!==d.f).map(f=>[f.pos.x,f.pos.z,.85]));
 if(p&&p.length>1){S.geh={p,i:1,d,fest:0};Ton.spiel('tick')}
}
function tat(){if(besetzt()||!nah||spiel.foto)return;tu(nah)}
async function tu(d){halt();joy.x=joy.y=0;if(S.redet)return;try{await A.tu(d)}finally{S.redet=null;d.f?.spiele('Idle');stand();merken()}}
// ---------- Kamerafahrt am Anfang ----------
export function titel(){ort(ZEITEN[W.zeit].name,6200);setTimeout(()=>{if(spiel.fahrt)O.tippen.classList.add('an')},1800)}
export function fahrt(){
 const P_=[V(-66,9.5,3),V(-46,8.6,3),V(-25,9.6,5),V(-8,12.5,13),V(0,11.5,31),V(.6,8.4,54),V(1.4,6.6,76)],Z=[V(0,14,1),V(4,14,-8),V(4,15,-24),V(0,14,-24),V(0,13.5,-24),V(0,12,-24),V(0,10.5,-24)],a=new T.CatmullRomCurve3(P_,false,'centripetal'),b=new T.CatmullRomCurve3(Z,false,'centripetal'),D=16;let t=0,w0=0;
 spiel.fahrt={ende(){if(!w0)w0=1e-4},takt(dt){if(!w0)t+=dt;const u=Math.min(1,t/D);if(u>.82&&!w0)w0=1e-4;const e=u*u*(3-2*u)*.35+u*.65,k=W.kamera,p=a.getPoint(e),z=b.getPoint(e);
  if(w0){w0=Math.min(1,w0+dt/2.6);const w=sanft(0,1,w0),q=kameraZiel(dt);p.lerp(q.p,w);z.lerp(q.z,w);O.tippen.classList.remove('an');if(w0>=1){spiel.fahrt=null;O.hud.classList.add('an');A.begruessung()}}
  k.position.copy(p);k.lookAt(z)}};
}
// Eigene Kameraeinstellung (kurze Szenen, Dinge aus der Naehe): {p,z,fov}; hart = Schnitt statt Fahrt
let blick=null,bw=0;const _bp=V(0,0,0),_bz=V(0,0,0);
export function schau(b,hart=false){if(b){if(!blick||hart){_bp.copy(b.p);_bz.copy(b.z)}blick=b;if(hart){bw=1;B.neustart?.()}}else{blick=null;if(hart){bw=0;augeDa=false;B.neustart?.()}}}
// ---------- Takt ----------
const auge=V(0,0,0);let augeDa=false;
function kameraZiel(dt){
 const k=1-Math.exp(-dt*13),h=held.pos,s=S.redet;if(!augeDa){auge.copy(h);augeDa=true}auge.x+=(h.x-auge.x)*k;auge.z+=(h.z-auge.z)*k;auge.y+=(h.y-auge.y)*(1-Math.exp(-dt*7));
 const r=V(Math.cos(S.gier),0,-Math.sin(S.gier)),hoch=misch(1.42,1.62,sanft(2,5,S.ist)),z=auge.clone();z.y+=hoch;if(s){z.lerp(s.pos.clone().setY(s.pos.y+s.hoehe*.8),.5*S.zeig);z.y-=.42*S.zeig}z.addScaledVector(r,.30*(1-(S.zeig||0)));
 const d=V(Math.sin(S.gier)*Math.cos(S.nick),Math.sin(S.nick),Math.cos(S.gier)*Math.cos(S.nick)),w=misch(S.weit,3.1,S.zeig||0),l=sicht(z,d,w);S.ist+=(l-S.ist)*(1-Math.exp(-dt*(l<S.ist?18:3.2)));const p=z.clone().addScaledVector(d,S.ist);p.y=Math.max(p.y,hoehe(p.x,p.z)+.28,1.85);return {p,z};
}
let fuss=-1,merkZeit=0;
function takt(dt){
 if(spiel.drin){merkZeit=0;return}                                                                // im Elementlabor steht die Welt draussen still
 kernTakt(dt);
 // laufen
 let x=joy.x,y=joy.y;if(tasten.size){x+=(tasten.has('d')||tasten.has('arrowright')?1:0)-(tasten.has('a')||tasten.has('arrowleft')?1:0);y+=(tasten.has('s')||tasten.has('arrowdown')?1:0)-(tasten.has('w')||tasten.has('arrowup')?1:0)}
 const still=besetzt()||spiel.fahrt||spiel.foto||S.redet||blick;if(still)x=y=0;let m=Math.min(1,Math.hypot(x,y));if(m<.12)m=0;S.ruhe=Math.max(0,S.ruhe-dt);if(m)halt();
 let zielw=null;const g=S.geh;if(g&&!still){const p=held.pos,q=g.p[g.i];let dx=q[0]-p.x,dz=q[1]-p.z,l=Math.hypot(dx,dz);if(l<.45&&g.i<g.p.length-1){g.i++;dx=g.p[g.i][0]-p.x;dz=g.p[g.i][1]-p.z;l=Math.hypot(dx,dz)}
  const d=g.d,da=d&&Math.hypot(d.pos.x-p.x,d.pos.z-p.z)<d.r-.35;if(da||g.i===g.p.length-1&&l<.4){halt();if(d&&Math.hypot(d.pos.x-p.x,d.pos.z-p.z)<d.r+.3)tu(d)}
  else{zielw=Math.atan2(dx,dz);m=1;g.fest=S.tempo<.8?g.fest+dt:0;if(g.fest>1.6)halt()}}
 const soll=m?misch(1.5,5.6,sanft(.15,.95,m)):0;S.tempo+=(soll-S.tempo)*(1-Math.exp(-dt*(soll>S.tempo?7:12)));
 if(m){const w=zielw??S.gier+Math.atan2(x,y);const dr=winkel(w-held.dreh);held.dreh+=dr*(1-Math.exp(-dt*11));if(zielw!==null){if(!S.ruhe){S.gier+=winkel(held.dreh+Math.PI-S.gier)*(1-Math.exp(-dt*1.5));S.nick+=(.17-S.nick)*(1-Math.exp(-dt*.8))}}else if(!S.ruhe&&y<.35)S.gier+=Math.sin(winkel(held.dreh+Math.PI-S.gier))*dt*.95*Math.abs(x)}
 if(S.tempo>.05){const w=S.tempo*dt,p=held.pos;let ok=false;for(const a of [0,.35,-.35,.75,-.75,1.15,-1.15]){const c=Math.cos(a),nx=p.x+Math.sin(held.dreh+a)*w*c,nz=p.z+Math.cos(held.dreh+a)*w*c;if(frei(nx,nz)&&!voll(nx,nz)&&steh(nx,nz)-p.y<.62){p.x=nx;p.z=nz;ok=true;break}}if(!ok)S.tempo*=.5}
 const hh=steh(held.pos.x,held.pos.z);held.pos.y+=(hh-held.pos.y)*(1-Math.exp(-dt*16));held.spiele(S.tempo>.45?'Run':'Idle');held.tempo=S.tempo>.45?klemm(S.tempo/5.0,.45,1.15):1;
 {const r=held.akt.Run,n=S.tempo>.45?r.time/r.getClip().duration*2|0:-1;if(n!==fuss){fuss=n;if(n>=0)Ton.schritt(held.pos.x,held.pos.z,S.tempo,n?-1:1)}}   // Schritt genau dann, wenn ein Fuss aufsetzt
 U.held.value.copy(held.pos);held.neig=0;if((merkZeit+=dt)>6&&S.tempo<.1&&!still){merkZeit=0;merken()}
 // Leute
 nah=null;let best=9;for(const f of leute){const dx=held.pos.x-f.pos.x,dz=held.pos.z-f.pos.z,d=Math.hypot(dx,dz);
  const z=f.schaut?Math.atan2(f.schaut.x-f.pos.x,f.schaut.z-f.pos.z):d<5.5||S.redet===f?Math.atan2(dx,dz):f.grund;f.dreh+=klemm(winkel(z-f.dreh)*4,-2.4,2.4)*dt;if(d<5&&!f.gruss&&!S.redet&&!spiel.fahrt&&!blick&&f.sicht){f.gruss=2.25;f.spiele('Greet')}if(f.gruss>0){f.gruss-=dt;if(f.gruss<=0){f.gruss=-1;if(S.redet!==f)f.spiele('Idle')}}if(d>16)f.gruss=0}
 if(!spiel.fahrt)for(const e of dinge){if(e.weg)continue;const d=Math.hypot(held.pos.x-e.pos.x,held.pos.z-e.pos.z)/e.r;if(d<1&&d<best&&Math.abs(held.pos.y-e.pos.y)<3){best=d;nah=e}}
 S.zeig=(S.zeig||0)+((S.redet?1:0)-(S.zeig||0))*(1-Math.exp(-dt*3.4));if(S.redet){const f=S.redet,a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z);held.dreh+=winkel(a-held.dreh)*(1-Math.exp(-dt*7));if(!S.ruhe){const q=winkel(a+Math.PI+.62-S.gier);S.gier+=q*(1-Math.exp(-dt*2.2));S.nick+=(.10-S.nick)*(1-Math.exp(-dt*2))}}
 monTakt(dt,held,S);tiereTakt(dt,S.tempo);gondelTakt(dt,held,S);A.takt?.(dt,held,S);
 // Kamera
 let fz=(innerWidth<innerHeight?66:52)+sanft(3,5.6,S.tempo)*4;
 if(spiel.fahrt)spiel.fahrt.takt(dt);else if(!spiel.frei){const q=kameraZiel(dt);bw+=((blick?1:0)-bw)*(1-Math.exp(-dt*3.2));if(bw<.002&&!blick)bw=0;if(blick){const k=1-Math.exp(-dt*4);_bp.lerp(blick.p,k);_bz.lerp(blick.z,k)}if(bw){const w=sanft(0,1,bw);q.p.lerp(_bp,w);q.z.lerp(_bz,w);if(blick?.fov)fz=misch(fz,blick.fov*(innerWidth<innerHeight?1.25:1),w)}W.kamera.position.copy(q.p);W.kamera.lookAt(q.z);W.kamera.fov+=(fz-W.kamera.fov)*(blick&&bw===1?1:1-Math.exp(-dt*3));W.kamera.updateProjectionMatrix()}
 {const f=S.redet||letzt,z=S.redet||f?S.zeig:0;if(S.redet)letzt=S.redet;const t=Math.max(z<.02?0:z,blick?.tief?bw:0);B.g.tief.value=t;if(blick?.tief)B.g.fokus.value=blick.tief;else if(f)B.g.fokus.value=W.kamera.position.distanceTo(_v.copy(f.pos).setY(f.pos.y+f.hoehe*.7))}
 held.sicht=S.ist>.8&&!(blick&&blick.ohneHeld);U.loch.value+=((spiel.fahrt||spiel.frei||!held.sicht?0:1)-U.loch.value)*(1-Math.exp(-dt*6));W.kamera.updateMatrixWorld();figurenTakt(dt);anzeige();
}
const voll=(x,z)=>{for(const f of leute)if(f.sicht&&(f.pos.x-x)**2+(f.pos.z-z)**2<.34&&(f.pos.x-x)**2+(f.pos.z-z)**2<(f.pos.x-held.pos.x)**2+(f.pos.z-held.pos.z)**2)return true;return false};
// Schilder in der Welt
const _v=V(0,0,0),_w=V(0,0,0);export function bildort(p){_v.copy(p).project(W.kamera);const hinter=_v.clone().set(p.x,p.y,p.z).applyMatrix4(W.kamera.matrixWorldInverse).z>0;return{x:(_v.x*.5+.5)*innerWidth,y:(.5-_v.y*.5)*innerHeight,hinter}}
const marken=[];let tafelT=0,tafelR=0,tafelB=0;                                                             // rechter und unterer Rand der Auftragstafel: dort sollen keine Zeichen liegen
function anzeige(){
 if(!O.hud.classList.contains('an'))return;const zu=K.busy||!!blick;O.hud.classList.toggle('still',zu);if(zu)return;
 O.tat.hidden=!nah;if(nah){if(O.tat.textContent!==nah.tun)O.tat.textContent=nah.tun;const q=bildort(_w.copy(nah.pos).setY(nah.pos.y+nah.hoehe+.22));if(O.name.dataset.n!==nah.id){O.name.dataset.n=nah.id;O.name.innerHTML='<b></b>';O.name.firstChild.textContent=nah.name}O.name.style.transform=`translate(-50%,-100%) translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`;O.name.style.opacity=1}else O.name.style.opacity=0;
 if(W.t>tafelT){tafelT=W.t+.7;const b=O.hud.firstChild.getBoundingClientRect();tafelR=b.right;tafelB=b.bottom}
 const z=ziel();O.zeichen.style.display=z?'':'none';if(z){const d=Math.hypot(z.pos.x-held.pos.x,z.pos.z-held.pos.z),q=bildort(_w.copy(z.pos).setY(z.pos.y+z.hoehe+.65));let {x,y}=q;const r=70;if(q.hinter){x=innerWidth-x;y=innerHeight*.5;x=x<innerWidth/2?-1e4:1e4}x=klemm(x,r,innerWidth-r);y=klemm(y,150,innerHeight-190);if(x<tafelR+34&&y<tafelB+66)y=tafelB+66;O.zeichen.style.transform=`translate(-50%,-100%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;O.zeichen.lastChild.textContent=d>4?Math.round(d)+' m':'';O.zeichen.style.opacity=nah&&d<4?0:1}
 // kleine Zeichen: Ausrufezeichen ueber Leuten mit offener Aufgabe, Licht an Alltagsfunden
 let n=0;for(const e of dinge){if(e===z||e===nah||e.weg)continue;const art=A.marke(e);if(!art)continue;const d=held.pos.distanceTo(e.pos),w=42;if(d>w)continue;const q=bildort(_w.copy(e.pos).setY(e.pos.y+e.hoehe+.35));if(q.hinter||q.x<-20||q.x>innerWidth+20||q.x<tafelR+14&&q.y<tafelB+34)continue;const m=marken[n]||(marken[n]=O.marke());n++;m.ding=e;if(m.dataset.a!==art){m.dataset.a=art;O.markeArt(m,art)}m.onclick=()=>hin(m.ding);m.style.display='';m.style.opacity=klemm((w-d)/8,0,1)*.95;m.style.transform=`translate(-50%,-100%) translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px) scale(${klemm(1.25-d/60,.7,1.15).toFixed(2)})`}
 for(;n<marken.length;n++)marken[n].style.display='none';
}
Object.assign(spiel,{S,leute,dinge,joy,tat,tu,hin,takt,merken,frei_:frei,steh});
