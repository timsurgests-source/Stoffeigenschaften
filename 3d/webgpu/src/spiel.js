// Spielbarer Teil: Figur steuern, Verfolgerkamera, Leute, Aufgabe, Kamerafahrt, Tageszeit, Foto-Modus
import * as T from 'three/webgpu';
import {W,U,klemm,misch,sanft} from './welt.js';
import {hoehe} from './gelaende.js';
import {frei,steh,sicht,karteLaden} from './karte.js';
import {Figur,figuren,figurenLaden,figurenTakt} from './figuren.js';
import {LEUTE,STATIONEN,FOLGE,HANNE} from './texte.js';
import {O,zeichen,auftrag,ort,blende,tafel,tafelZu,rede,redeWeiter} from './oberflaeche.js';
import {ZEITEN,REIHE} from './licht.js';
import {zeitSetzen} from './himmel.js';
import {funken} from './effekte.js';
import {gueteTafel} from './guete.js';
import {B} from './bild.js';
export const spiel={an:false,fahrt:null,foto:false};
const V=(x,y,z)=>new T.Vector3(x,y,z),tasten=new Set(),joy={x:0,y:0},leute=[],tiere=[];
const S={gier:.06,nick:.15,weit:4.5,ist:4.5,ruhe:0,siegel:new Set(),schritt:0,redet:null,tempo:0};let letzt=null;let held,truhe=V(15.8,2.6,-42.2),nah=null;
const winkel=a=>Math.atan2(Math.sin(a),Math.cos(a));
export async function spielBau(szene){
 await Promise.all([karteLaden(),figurenLaden(szene)]);
 held=spiel.held=new Figur('forscher',{s:1,dreh:Math.PI,fern:200,ph:0});held.nah=60;held.pos.set(5.3,steh(5.3,20.2),20.2);held.schnell=11;
 for(const l of LEUTE){const f=new Figur(l.id,{s:1,dreh:Math.atan2(l.d[0],l.d[1])});f.pos.set(l.x,steh(l.x,l.z),l.z);f.l=l;f.grund=f.dreh;leute.push(f);if(!frei(l.x,l.z))console.warn('Platz gesperrt:',l.id)}
 const tier=(n,x,z,s,o)=>{const f=new Figur(n,{s});f.pos.set(x,steh(x,z),z);Object.assign(f,{x0:x,z0:z,t:Math.random()*9},o);tiere.push(f);return f};
 tier('salzling',47.6,66.3,.85,{art:'huepf',r:1.6});tier('salzling',34.9,79.0,.7,{art:'huepf',r:1.1});tier('destillo',23.6,57.6,.9,{art:'steht',dreh:-1.2});tier('sandkrab',-2.6,61.6,.8,{art:'seit',r:2.6,dreh:-2.3});tier('tropfi',-9.5,17.5,.8,{art:'schwimmt',r:3.4,schatten:0});
 eingabe();stand();W.takt.unshift(takt);
}
// ---------- Eingabe ----------
function eingabe(){
 const pad=O.pad;let pid=null;const lenk=e=>{const r=pad.getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2,m=Math.max(Math.hypot(x,y),r.width*.36);joy.x=x/m;joy.y=y/m;O.knauf.style.transform=`translate(${joy.x*r.width*.29}px,${joy.y*r.width*.29}px)`},los=()=>{pid=null;joy.x=joy.y=0;O.knauf.style.transform=''};
 pad.onpointerdown=e=>{pid=e.pointerId;pad.setPointerCapture(pid);lenk(e)};pad.onpointermove=e=>{if(e.pointerId===pid)lenk(e)};pad.onlostpointercapture=pad.onpointercancel=los;
 const c=W.R.domElement,zeig=new Map();let kneif=0;
 c.addEventListener('pointerdown',e=>{if(spiel.fahrt){spiel.fahrt.ende();return}zeig.set(e.pointerId,[e.clientX,e.clientY]);c.setPointerCapture(e.pointerId);kneif=0});
 c.addEventListener('pointermove',e=>{const p=zeig.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];p[0]=e.clientX;p[1]=e.clientY;if(zeig.size===1){const k=e.pointerType==='touch'?.0056:.0042;S.gier-=dx*k;S.nick=klemm(S.nick+dy*k*.72,-.42,1.25);S.ruhe=1.4}else{const [a,b]=[...zeig.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(kneif)S.weit=klemm(S.weit*kneif/d,2.1,spiel.foto?16:8);kneif=d}});
 for(const n of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(n,e=>{zeig.delete(e.pointerId);kneif=0});
 c.addEventListener('wheel',e=>{e.preventDefault();S.weit=klemm(S.weit*(1+Math.sign(e.deltaY)*.09),2.1,spiel.foto?16:8)},{passive:false});
 addEventListener('keydown',e=>{if(spiel.fahrt){spiel.fahrt.ende();return}if(O.rede.classList.contains('an')){if([' ','Enter','e','E'].includes(e.key)&&document.activeElement?.closest?.('.wahl')===null)redeWeiter();return}const k=e.key.toLowerCase();if(k==='e'||k===' '||k==='enter'){if(!e.repeat&&document.activeElement?.tagName!=='BUTTON'){e.preventDefault();tat()}}else tasten.add(k)});
 addEventListener('keyup',e=>tasten.delete(e.key.toLowerCase()));addEventListener('blur',()=>{tasten.clear();los()});
 O.tat.onclick=tat;O.zeit.onclick=zeitWechsel;O.regler.onclick=gueteTafel;O.foto.onclick=()=>{spiel.foto=!spiel.foto;document.body.classList.toggle('foto',spiel.foto);O.foto.innerHTML=zeichen(spiel.foto?'zu':'foto');if(!spiel.foto)S.weit=Math.min(S.weit,5)};
}
let wechselt=false;export async function zeitWechsel(){if(wechselt)return;wechselt=true;try{const n=REIHE[(REIHE.indexOf(W.zeit)+1)%REIHE.length];await blende(async()=>{await zeitSetzen(n,W.szene);await new Promise(r=>setTimeout(r,300))});O.zeit.innerHTML=zeichen(n);ort(ZEITEN[n].name,2600)}finally{wechselt=false}}
// ---------- Aufgabe ----------
const offen=()=>FOLGE.find(k=>!S.siegel.has(k));
function ziel(){if(S.schritt===0||S.schritt===2)return V(14.2,4.35,-40.2);if(S.schritt===1){const l=LEUTE.find(l=>l.station===offen());return V(l.x,steh(l.x,l.z)+2.45,l.z)}return null}
function stand(){
 const k=offen();if(S.schritt===0)auftrag('Weg des Salzes','Sprich mit Hanne am Hafenamt.');else if(S.schritt===1)auftrag('Weg des Salzes',{saline:'Geh zur Saline zu Lotte.',gradier:'Geh zum Gradierwerk zu Mia.',siede:'Geh zum Siedehaus zu Sami.'}[k]);else if(S.schritt===2)auftrag('Weg des Salzes','Geh zurück zu Hanne und öffne die Truhe.');else auftrag('Geschafft!','Schau dich in Ruhe um.');
 O.siegel.innerHTML=FOLGE.map(k=>`<i class="${S.siegel.has(k)?'da':''}" title="${STATIONEN[k].siegel}">${zeichen(k)}</i>`).join('');O.siegel.style.display=S.schritt===0?'none':'flex';
}
async function sprich(f){
 const l=f.l;S.redet=f;joy.x=joy.y=0;f.spiele(f.akt.Explain?'Explain':'Idle');
 try{
  if(l.id==='hanne'){
   if(S.schritt===0){await rede(l.n,l.rolle,HANNE.start);S.schritt=1}
   else if(S.schritt===1)await rede(l.n,l.rolle,HANNE.unterwegs);
   else if(S.schritt===2){await rede(l.n,l.rolle,HANNE.fertig);await oeffnen()}else await rede(l.n,l.rolle,HANNE.danach);
  }else if(l.station){const s=STATIONEN[l.station];if(S.schritt===0)await rede(l.n,l.rolle,['Schön, dass du da bist! Sprich zuerst mit Hanne am Hafenamt. Sie hat eine Aufgabe für dich.']);
   else if(S.siegel.has(l.station))await rede(l.n,l.rolle,[s.a[0][1]]);
   else{await rede(l.n,l.rolle,s.t,{f:s.f,a:s.a});S.siegel.add(l.station);funken(f.pos.clone().setY(f.pos.y+1.2));if(!offen())S.schritt=2}}
  else await rede(l.n,l.rolle,l.t);
 }finally{f.spiele('Idle');S.redet=null;stand()}
}
async function oeffnen(){
 S.schritt=3;for(let i=0;i<3;i++)setTimeout(()=>funken(truhe,i?1.5:1),i*420);await new Promise(r=>setTimeout(r,1500));
 const t=tafel(`<h2 class="titelschrift">Salzmeister</h2><div>Die Truhe ist offen. Du hast den Weg des Salzes geschafft!</div><ol><li><i>${zeichen('saline')}</i><span><b>Verdunsten</b>Sonne und Wind nehmen das Wasser mit.</span></li><li><i>${zeichen('gradier')}</i><span><b>Konzentrieren</b>Im Gradierwerk wird die Sole immer salziger.</span></li><li><i>${zeichen('siede')}</i><span><b>Eindampfen</b>In der Pfanne bleibt festes Salz zurück.</span></li></ol><button class="voll">Weiter erkunden</button>`);
 await new Promise(r=>{t.querySelector('button').onclick=r});tafelZu();stand();
}
function tat(){if(O.offen()||!nah||spiel.foto)return;sprich(nah)}
// ---------- Kamerafahrt ----------
export function titel(){ort(ZEITEN[W.zeit].name,6200);setTimeout(()=>{if(spiel.fahrt)O.tippen.classList.add('an')},1800)}
export function fahrt(){
 const P=[V(-92,7,44),V(-62,5.2,27),V(-43,8.5,19.5),V(-20,7.6,18.6),V(-4,5.0,20.5)],Z=[V(-24,9,2),V(-20,8,2),V(-6,8,-4),V(12,7,-12),V(9,4.0,-8)],a=new T.CatmullRomCurve3(P,false,'centripetal'),b=new T.CatmullRomCurve3(Z,false,'centripetal'),D=13;let t=0,weg=0;
 spiel.fahrt={ende(){if(!weg)weg=1e-4},takt(dt){if(!weg)t+=dt;const u=Math.min(1,t/D);if(u>.80&&!weg)weg=1e-4;const e=u*u*(3-2*u)*.35+u*.65,k=W.kamera,p=a.getPoint(e),z=b.getPoint(e);
  if(weg){weg=Math.min(1,weg+dt/2.6);const w=sanft(0,1,weg),q=kameraZiel(dt);p.lerp(q.p,w);z.lerp(q.z,w);O.tippen.classList.remove('an');if(weg>=1){spiel.fahrt=null;O.hud.classList.add('an')}}
  k.position.copy(p);k.lookAt(z)}};
}
// ---------- Takt ----------
const auge=V(0,0,0);let augeDa=false;
function kameraZiel(dt){
 const k=1-Math.exp(-dt*13),h=held.pos,s=S.redet;if(!augeDa){auge.copy(h);augeDa=true}auge.x+=(h.x-auge.x)*k;auge.z+=(h.z-auge.z)*k;auge.y+=(h.y-auge.y)*(1-Math.exp(-dt*7));
 const r=V(Math.cos(S.gier),0,-Math.sin(S.gier)),hoch=misch(1.42,1.62,sanft(2,5,S.ist)),z=auge.clone();z.y+=hoch;if(s){z.lerp(s.pos.clone().setY(s.pos.y+s.hoehe*.8),.5*S.zeig);z.y-=.42*S.zeig}z.addScaledVector(r,.30*(1-(S.zeig||0)));
 const d=V(Math.sin(S.gier)*Math.cos(S.nick),Math.sin(S.nick),Math.cos(S.gier)*Math.cos(S.nick)),w=misch(S.weit,3.1,S.zeig||0),l=sicht(z,d,w);S.ist+=(l-S.ist)*(1-Math.exp(-dt*(l<S.ist?18:3.2)));const p=z.clone().addScaledVector(d,S.ist);p.y=Math.max(p.y,hoehe(p.x,p.z)+.28,.32);return {p,z};
}
function takt(dt){
 // laufen
 let x=joy.x,y=joy.y;if(tasten.size){x+=(tasten.has('d')||tasten.has('arrowright')?1:0)-(tasten.has('a')||tasten.has('arrowleft')?1:0);y+=(tasten.has('s')||tasten.has('arrowdown')?1:0)-(tasten.has('w')||tasten.has('arrowup')?1:0)}
 if(O.offen()||spiel.fahrt||spiel.foto)x=y=0;let m=Math.min(1,Math.hypot(x,y));if(m<.12)m=0;S.ruhe=Math.max(0,S.ruhe-dt);
 const soll=m?misch(1.5,5.6,sanft(.15,.95,m)):0;S.tempo+=(soll-S.tempo)*(1-Math.exp(-dt*(soll>S.tempo?7:12)));
 if(m){const w=S.gier+Math.atan2(x,y);const dr=winkel(w-held.dreh);held.dreh+=dr*(1-Math.exp(-dt*11));if(!S.ruhe&&y<.35)S.gier+=Math.sin(winkel(held.dreh+Math.PI-S.gier))*dt*.95*Math.abs(x)}
 if(S.tempo>.05){const w=S.tempo*dt,p=held.pos;let ok=false;for(const a of [0,.35,-.35,.75,-.75,1.15,-1.15]){const c=Math.cos(a),nx=p.x+Math.sin(held.dreh+a)*w*c,nz=p.z+Math.cos(held.dreh+a)*w*c;if(frei(nx,nz)&&!voll(nx,nz)&&steh(nx,nz)-p.y<.62){p.x=nx;p.z=nz;ok=true;break}}if(!ok)S.tempo*=.5}
 const hh=steh(held.pos.x,held.pos.z);held.pos.y+=(hh-held.pos.y)*(1-Math.exp(-dt*16));held.spiele(S.tempo>.45?'Run':'Idle');held.tempo=S.tempo>.45?klemm(S.tempo/5.0,.45,1.15):1;
 U.held.value.copy(held.pos);held.neig=0;
 // Leute
 nah=null;let best=2.9;for(const f of leute){const dx=held.pos.x-f.pos.x,dz=held.pos.z-f.pos.z,d=Math.hypot(dx,dz);if(d<best&&!spiel.fahrt){best=d;nah=f}
  const z=d<5.5||S.redet===f?Math.atan2(dx,dz):f.grund;f.dreh+=klemm(winkel(z-f.dreh)*4,-2.4,2.4)*dt;if(d<5&&!f.gruss&&!S.redet&&!spiel.fahrt){f.gruss=2.25;f.spiele('Greet')}if(f.gruss>0){f.gruss-=dt;if(f.gruss<=0){f.gruss=-1;if(S.redet!==f)f.spiele('Idle')}}if(d>16)f.gruss=0}
 S.zeig=(S.zeig||0)+((S.redet?1:0)-(S.zeig||0))*(1-Math.exp(-dt*3.4));if(S.redet){const f=S.redet,a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z);held.dreh+=winkel(a-held.dreh)*(1-Math.exp(-dt*7));if(!S.ruhe){const q=winkel(a+Math.PI+.62-S.gier);S.gier+=q*(1-Math.exp(-dt*2.2));S.nick+=(.10-S.nick)*(1-Math.exp(-dt*2))}}
 // Stoffmon
 for(const f of tiere){f.t+=dt;if(f.art==='huepf'){const a=Math.floor(f.t/3.6),u=f.t%3.6,zi=q=>{const w=Math.sin(q*127.1+f.x0)*43758.5,v=Math.sin(q*311.7+f.z0)*24634.6;return[f.x0+(w-Math.floor(w)-.5)*2*f.r,f.z0+(v-Math.floor(v)-.5)*2*f.r]},p=zi(a),q=zi(a+1),h=u<1.8;f.spiele(h?'Hop':a%3===0?'Sparkle':'Idle');const w=sanft(0,1,klemm(u/1.8,0,1)),nx=misch(p[0],q[0],w),nz=misch(p[1],q[1],w);if(frei(nx,nz)){f.pos.x=nx;f.pos.z=nz}if(h)f.dreh+=winkel(Math.atan2(q[0]-p[0],q[1]-p[1])-f.dreh)*(1-Math.exp(-dt*6));f.pos.y=steh(f.pos.x,f.pos.z)}
  else if(f.art==='seit'){const u=f.t%7,s=u<1.8?sanft(0,1,u/1.8):u<3.5?1:u<5.3?1-sanft(0,1,(u-3.5)/1.8):0,w=f.dreh+Math.PI/2;f.pos.x=f.x0+Math.sin(w)*s*f.r;f.pos.z=f.z0+Math.cos(w)*s*f.r;f.pos.y=steh(f.pos.x,f.pos.z);f.spiele(u<1.8||u>3.5&&u<5.3?'Sidestep':u>5.3?'Snap':'Idle')}
  else if(f.art==='schwimmt'){const a=f.t*.42;f.pos.set(f.x0+Math.cos(a)*f.r,-.42+Math.sin(f.t*1.7)*.05,f.z0+Math.sin(a)*f.r*.6);f.dreh=Math.atan2(-Math.sin(a),Math.cos(a)*.6);f.spiele(Math.sin(f.t*.23)>.86?'Joy':'Swim')}}
 // Kamera
 if(spiel.fahrt)spiel.fahrt.takt(dt);else if(!spiel.frei){const q=kameraZiel(dt);W.kamera.position.copy(q.p);W.kamera.lookAt(q.z);const f=(innerWidth<innerHeight?66:52)+sanft(3,5.6,S.tempo)*4;W.kamera.fov+=(f-W.kamera.fov)*(1-Math.exp(-dt*3));W.kamera.updateProjectionMatrix()}
 {const f=S.redet||letzt,z=S.redet||f?S.zeig:0;if(S.redet)letzt=S.redet;B.g.tief.value=z<.02?0:z;if(f)B.g.fokus.value=W.kamera.position.distanceTo(_v.copy(f.pos).setY(f.pos.y+f.hoehe*.7))}
 held.sicht=S.ist>.8;W.kamera.updateMatrixWorld();figurenTakt(dt);anzeige();
}
const voll=(x,z)=>{for(const f of leute)if((f.pos.x-x)**2+(f.pos.z-z)**2<.34&&(f.pos.x-x)**2+(f.pos.z-z)**2<(f.pos.x-held.pos.x)**2+(f.pos.z-held.pos.z)**2)return true;return false};
// Schilder in der Welt
const _v=V(0,0,0);function bildort(p){_v.copy(p).project(W.kamera);const hinter=_v.clone().set(p.x,p.y,p.z).applyMatrix4(W.kamera.matrixWorldInverse).z>0;return{x:(_v.x*.5+.5)*innerWidth,y:(.5-_v.y*.5)*innerHeight,hinter}}
function anzeige(){
 if(!O.hud.classList.contains('an'))return;
 O.tat.hidden=!nah;if(nah){if(O.tat.textContent!=='Sprechen')O.tat.textContent='Sprechen';const q=bildort(nah.pos.clone().setY(nah.pos.y+nah.hoehe+.22));if(O.name.dataset.n!==nah.l.id){O.name.dataset.n=nah.l.id;O.name.innerHTML=`<b>${nah.l.n}</b><span>${nah.l.rolle}</span>`}O.name.style.transform=`translate(-50%,-100%) translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`;O.name.style.opacity=1}else O.name.style.opacity=0;
 const z=ziel();O.zeichen.style.display=z?'':'none';if(z){const d=Math.hypot(z.x-held.pos.x,z.z-held.pos.z),q=bildort(z);let {x,y}=q;const r=70;if(q.hinter){x=innerWidth-x;y=innerHeight*.5;x=x<innerWidth/2?-1e4:1e4}x=klemm(x,r,innerWidth-r);y=klemm(y,150,innerHeight-190);O.zeichen.style.transform=`translate(-50%,-100%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;O.zeichen.lastChild.textContent=d>4?Math.round(d)+' m':'';O.zeichen.style.opacity=nah&&d<4?0:1}
}
Object.assign(spiel,{S,leute,tiere,sprich,joy,tat,takt,frei_:frei,steh});
