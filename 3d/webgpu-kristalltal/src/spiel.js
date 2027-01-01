// Spielbarer Teil: Figur steuern, Verfolgerkamera, Leute, Stoffmon und Dinge zum Antippen, Rutsche, Schlittern auf dem Eis, Kamerafahrten, Tageszeit, Foto-Modus
import * as T from 'three/webgpu';
import {vec3} from 'three/tsl';
import {W,U,klemm,misch,sanft} from './welt.js';
import {hoehe} from './gelaende.js';
import {frei,steh,sicht,karteLaden} from './karte.js';
import {Figur,figurenLaden,grosseLaden,figurenTakt,figuren} from './figuren.js';
import {START,LEUTE,HAEUSER,SCHILDER,TRUHEN,MON,GROSS,ALLTAG,RUTSCHE,EIS,DRINNEN,MODELL} from './orte.js';
import {O,ort,blende,redeWeiter} from './oberflaeche.js';
import {ZEITEN} from './licht.js';
import {zeitSetzen} from './himmel.js';
import {B} from './bild.js';
import {weg} from './weg.js';
import {N,sichern,funde} from './stand.js';
import {stadt} from './stadt.js';
import {betrieb} from './betrieb.js';
import {A,stand,ziel} from './ablauf.js';
import {Ton} from './ton.js';
import {knoepfe} from './buch.js';
import {tiereBau,tiereTakt,tierwelt} from './tiere.js';
import {effekte} from './effekte.js';
export const spiel={an:false,fahrt:null,foto:false};
const V=(x,y,z)=>new T.Vector3(x,y,z),tasten=new Set(),joy={x:0,y:0},leute=[],tiere=[],dinge=[];
const S={gier:.06,nick:.15,weit:4.5,ist:4.5,ruhe:0,redet:null,tempo:0,zeig:0,geh:null};let letzt=null;let held,nah=null;
const winkel=a=>Math.atan2(Math.sin(a),Math.cos(a));
// Ab Teamstufe 3 steht ein Stoffmon in seiner entwickelten Form in der Stadt
const gross=sp=>A.B.S().team.some(m=>m.sp===sp&&m.lvl>=3),monFigur=m=>{const g=gross(m.sp);return Object.assign(new Figur(g?GROSS[m.sp]:m.sp,{s:m.s*(g?.82:1)}),{m,t:Math.random()*4,schatten:m.art==='schweb'?.7:.9})};
export async function formen(){
 const L=()=>dinge.filter(d=>d.art==='mon'&&d.f.name===d.id&&gross(d.id));if(!L().length)return;await grosseLaden();
 for(const d of L()){const a=d.f,f=monFigur(a.m);f.pos.copy(a.pos);f.dreh=f.grund=a.dreh;f.sicht=a.sicht;a.sicht=false;tiere[tiere.indexOf(a)]=f;Object.assign(d,{f,pos:f.pos,hoehe:f.hoehe,name:d.mon.evo})}
}
export async function spielBau(szene,kern){
 await Promise.all([kern,karteLaden(),figurenLaden(szene)]);const K=A.B.map();if(MON.some(m=>gross(m.sp)))await grosseLaden();
 const o=N.ort&&frei(N.ort[0],N.ort[1])?N.ort:START,auf=(x,z)=>V(x,steh(x,z),z),dazu=d=>{dinge.push(d);return d},pruef=(n,x,z)=>{if(!frei(x,z))console.warn('Platz gesperrt:',n)};
 held=spiel.held=new Figur('forscher',{s:1,dreh:o[2]??Math.PI,fern:200,ph:0});held.nah=60;held.pos.copy(auf(o[0],o[1]));held.schnell=11;S.gier=held.dreh+Math.PI;
 for(const l of LEUTE){const n=K.N.find(n=>n.id===l.id),f=new Figur(l.figur||l.id,{s:1,dreh:Math.atan2(l.d[0],l.d[1])});f.pos.copy(auf(l.x,l.z)).y+=l.hoch||0;f.grund=f.dreh;leute.push(f);dazu({id:l.id,art:'leute',f,pos:f.pos,hoehe:f.hoehe,r:2.9,name:n.name,tun:'Sprechen',fx:n.x,fy:n.y});pruef(l.id,l.x,l.z)}
 for(const h of K.B){const t=stadt.info.tueren[h.id];if(!t)continue;const s=[t[0]+t[3]*1.1,t[2]+t[4]*1.1];pruef('Tür '+h.id,...s);dazu({id:h.id,art:'tuer',pos:V(t[0]+t[3]*.35,t[1],t[2]+t[4]*.35),hoehe:2.3,r:2,stand:s,name:HAEUSER[h.id],tun:h.id==='salzlabor'?'Eintreten':'Ansehen',fx:h.door.x,fy:h.door.y})}
 SCHILDER.forEach((h,i)=>{const s=[h.x+h.d[0]*1.5,h.z+h.d[1]*1.5],q=K.SG[i];pruef('Schild '+h.n,...s);dazu({id:'schild'+i,art:'schild',pos:auf(h.x,h.z),hoehe:h.h,r:2.4,stand:s,name:h.n,text:h.t,weit:h.weit&&h.weit*(innerWidth<innerHeight?1.3:1),tun:'Lesen',fx:q.x,fy:q.y})});
 TRUHEN.forEach((h,i)=>{const c=K.chests[i],w=Math.atan2(h.d[0],h.d[1]),g=new T.Group(),deckel=new T.Group();g.position.copy(auf(h.x,h.z));g.rotation.y=w;deckel.position.set(0,.505,-.26);g.add(stadt.mesh('truhe_unten'),deckel);deckel.add(stadt.mesh('truhe_deckel'));szene.add(g);const s=[h.x+Math.sin(w)*1.2,h.z+Math.cos(w)*1.2];pruef('Truhe '+i,...s);
  const d=dazu({id:'truhe'+i,art:'truhe',nr:c.i,pos:g.position,hoehe:.8,r:2,stand:s,name:'Alte Truhe',tun:'Öffnen',auge:.9,offen:0,soll:0,oeffnen(){this.soll=1}});d.deckel=deckel;if(A.B.chestOpen(c.i)){d.weg=true;d.offen=d.soll=1}});
 for(const m of MON){const i=A.B.mons().find(q=>q.sp===m.sp),f=monFigur(m);f.pos.copy(auf(m.x,m.z));f.dreh=f.grund=Math.random()*6.28;tiere.push(f);dazu({id:m.sp,art:'mon',f,mon:i,selten:m.selten,pos:f.pos,hoehe:f.hoehe,r:m.selten?1.7:3.2,name:f.name===m.sp?i.n:i.evo,tun:'Ansehen'});pruef(m.sp,m.x,m.z)}
 for(const it of ALLTAG){const p=it.p(stadt.info);dazu({id:'fund_'+it.id,art:'alltag',it,pos:V(...p),hoehe:.55,r:it.r||2.2,name:it.n,tun:'Ansehen',auge:.45,kugel:!funde()[it.id]})}
 dazu({id:'rutsche',art:'rutsche',pos:auf(...RUTSCHE.oben),hoehe:1.5,r:2.1,name:'Bergmannsrutsche',tun:'Rutschen'});
 dazu({id:'modell',art:'modell',it:MODELL,pos:V(...stadt.info.modell),hoehe:.75,r:2,name:MODELL.n,tun:'Drehen',dreh:betrieb.modell?.dreh});
 kugelnBau(szene);tiereBau(held);eingabe();stand();W.takt.unshift(takt);
 effekte.leute=()=>[held,...leute,...tierwelt.kinder,...tierwelt.figuren.filter(f=>f.mund)];effekte.drinnen=p=>DRINNEN.some(([a,b,c,d])=>p.x>a&&p.x<b&&p.z>c&&p.z<d);
}
// Goldene Kugeln ueber Alltagsdingen, die noch nicht gefunden sind
let kugeln,ringe;const _k=new T.Matrix4(),_e=new T.Euler(),_s=new T.Vector3();
function kugelnBau(szene){const m=new T.MeshStandardNodeMaterial({color:0xd99a2b,metalness:.85,roughness:.28});m.emissiveNode=vec3(1,.50,.10).mul(figuren.leucht).mul(1.3);kugeln=new T.InstancedMesh(new T.IcosahedronGeometry(1,3),m,ALLTAG.length);kugeln.frustumCulled=false;kugeln.name='Goldene Kugeln';szene.add(kugeln);
 // heller Ring, der um die Kugel kreist: vor hellem Schnee waere Gold allein kaum zu sehen
 const h=new T.MeshStandardNodeMaterial({color:0xffffff,roughness:.5,metalness:0});h.emissiveNode=vec3(.80,.95,1).mul(figuren.leucht).mul(1.1);ringe=new T.InstancedMesh(new T.TorusGeometry(1.85,.10,6,36),h,ALLTAG.length);ringe.frustumCulled=false;ringe.name='Ringe';szene.add(ringe)}
function kugelTakt(){let n=0;for(const d of dinge)if(d.kugel&&d.pos.distanceTo(W.kamera.position)<60){const r=.095+.012*Math.sin(W.t*3+n),y=d.pos.y+(d.it.k||.85)+.07*Math.sin(W.t*1.9+d.pos.x);ringe.setMatrixAt(n,_k.makeRotationFromEuler(_e.set(1.15,W.t*1.1+d.pos.x,0,'YXZ')).scale(_s.set(r,r,r)).setPosition(d.pos.x,y,d.pos.z));kugeln.setMatrixAt(n++,_k.makeScale(r,r,r).setPosition(d.pos.x,y,d.pos.z))}for(const m of [kugeln,ringe]){m.count=n;m.visible=n>0;m.instanceMatrix.needsUpdate=true}}
export const ding=id=>dinge.find(d=>d.id===id);
// ---------- Eingabe ----------
const halt=()=>{S.geh=null};
function eingabe(){
 const pad=O.pad;let pid=null;const lenk=e=>{const r=pad.getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2,m=Math.max(Math.hypot(x,y),r.width*.36);joy.x=x/m;joy.y=y/m;O.knauf.style.transform=`translate(${joy.x*r.width*.29}px,${joy.y*r.width*.29}px)`},los=()=>{pid=null;joy.x=joy.y=0;O.knauf.style.transform=''};
 pad.onpointerdown=e=>{halt();pid=e.pointerId;pad.setPointerCapture(pid);lenk(e)};pad.onpointermove=e=>{if(e.pointerId===pid)lenk(e)};pad.onlostpointercapture=pad.onpointercancel=los;
 const c=W.R.domElement,zeig=new Map();let kneif=0,tipp=null;
 c.addEventListener('pointerdown',e=>{if(spiel.fahrt){spiel.fahrt.ende();return}zeig.set(e.pointerId,[e.clientX,e.clientY]);tipp=zeig.size===1?{x:e.clientX,y:e.clientY,t:performance.now()}:null;c.setPointerCapture(e.pointerId);kneif=0});
 c.addEventListener('pointermove',e=>{const p=zeig.get(e.pointerId);if(!p||O.fremd())return;const dx=e.clientX-p[0],dy=e.clientY-p[1];if(tipp&&Math.hypot(e.clientX-tipp.x,e.clientY-tipp.y)<9)return;tipp=null;p[0]=e.clientX;p[1]=e.clientY;if(blick?.dreh)blick.dreh(dx,dy);else if(zeig.size===1){const k=e.pointerType==='touch'?.0056:.0042;S.gier-=dx*k;S.nick=klemm(S.nick+dy*k*.72,-.42,1.25);S.ruhe=1.4}else{const [a,b]=[...zeig.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(kneif)S.weit=klemm(S.weit*kneif/d,2.1,spiel.foto?16:8);kneif=d}});
 c.addEventListener('pointerup',e=>{if(tipp&&performance.now()-tipp.t<350){if(O.rede.classList.contains('an'))redeWeiter();else if(!O.offen()&&!spiel.foto&&!blick)antippen(e.clientX,e.clientY)}tipp=null});
 for(const n of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(n,e=>{zeig.delete(e.pointerId);kneif=0});
 c.addEventListener('wheel',e=>{e.preventDefault();if(!O.fremd())S.weit=klemm(S.weit*(1+Math.sign(e.deltaY)*.09),2.1,spiel.foto?16:8)},{passive:false});
 addEventListener('keydown',e=>{if(spiel.fahrt){spiel.fahrt.ende();return}if(O.kern()){A.taste(e);return}const k=e.key.toLowerCase();if(document.activeElement?.tagName==='INPUT')return;if(k==='escape'){O.schliessen();return}if(O.rede.classList.contains('an')){if([' ','enter','e'].includes(k)&&!document.activeElement?.closest?.('.wahl'))redeWeiter();return}if(O.offen())return;if(k==='e'||k===' '||k==='enter'){if(!e.repeat&&document.activeElement?.tagName!=='BUTTON'){e.preventDefault();tat()}}else{tasten.add(k);if(/^(w|a|s|d|arrow)/.test(k))halt()}});
 addEventListener('keyup',e=>tasten.delete(e.key.toLowerCase()));addEventListener('blur',()=>{tasten.clear();los()});
 O.tat.onclick=tat;O.foto.onclick=()=>foto(false);knoepfe();
 O.zeichen.onclick=()=>{const z=ziel();if(z)hin(z)};O.name.onclick=()=>{if(nah)tu(nah)};
 addEventListener('pagehide',merken);document.addEventListener('visibilitychange',()=>{if(document.hidden)merken()});
}
export function foto(an){spiel.foto=an;halt();document.body.classList.toggle('foto',an);O.foto.hidden=!an;if(!an)S.weit=Math.min(S.weit,5)}
const merken=()=>{if(held&&!spiel.fahrt&&!spiel.drin&&!spiel.frei){N.ort=[+held.pos.x.toFixed(2),+held.pos.z.toFixed(2),+winkel(held.dreh).toFixed(2)];sichern()}};
let wechselt=false;export async function zeitWechsel(n){if(wechselt||n===W.zeit)return;wechselt=true;try{await blende(async()=>{await zeitSetzen(n,W.szene);await new Promise(r=>setTimeout(r,300))});N.zeit=n;sichern();ort(ZEITEN[n].name,2600)}finally{wechselt=false}}
// ---------- Antippen und Hinlaufen ----------
function antippen(x,y){let b=null,bl=64;for(const d of dinge){const l=held.pos.distanceTo(d.pos);if(l>70||d.weg)continue;const q=bildort(_w.copy(d.pos).setY(d.pos.y+d.hoehe*.55));if(q.hinter)continue;const r=Math.hypot(q.x-x,q.y-y)-Math.min(60,innerHeight*.5*d.hoehe/Math.max(1,W.kamera.position.distanceTo(d.pos)));if(r<bl&&r<26){bl=r;b=d}}if(b)hin(b)}
export function hin(d){
 if(held.pos.distanceTo(_w.copy(d.pos).setY(held.pos.y))<d.r-.2){tu(d);return}
 const z=d.stand||[d.pos.x,d.pos.z],p=weg(held.pos.x,held.pos.z,z[0],z[1],d.stand?.6:d.r-.9,[...leute,...tiere.filter(f=>f.sicht)].filter(f=>f!==d.f).map(f=>[f.pos.x,f.pos.z,.85]));
 if(p&&p.length>1){S.geh={p,i:1,d,fest:0};Ton.spiel('tick')}
}
// ---------- Aufgabe ----------
function tat(){if(O.offen()||!nah||spiel.foto)return;tu(nah)}
async function tu(d){halt();joy.x=joy.y=0;if(S.redet||rutsch)return;if(d.art==='rutsche'){rutschen();return}try{await A.tu(d)}finally{S.redet=null;d.f?.spiele('Idle');merken()}}
// ---------- Rutsche vom Bergwerk hinunter in die Salzkaverne ----------
let rutsch=null;
export function rutschen(){
 const p=[[RUTSCHE.oben[0],steh(...RUTSCHE.oben)+.12,RUTSCHE.oben[1]],...stadt.info.rutsche],l=[0];for(let i=1;i<p.length;i++)l.push(l[i-1]+Math.hypot(...[0,1,2].map(j=>p[i][j]-p[i-1][j])));
 rutsch={p,l,s:0,v:1};halt();S.tempo=0;S.nick=.22;Ton.spiel('rutsche');
}
function rutschTakt(dt){
 const r=rutsch,L=r.l.at(-1);r.v=klemm(r.v+(r.s<L*.86?3.4:-4.5)*dt,1.4,7.2);r.s+=r.v*dt;let i=1;while(i<r.l.length-1&&r.l[i]<r.s)i++;const a=r.p[i-1],b=r.p[i],u=klemm((r.s-r.l[i-1])/(r.l[i]-r.l[i-1]),0,1),w=Math.atan2(b[0]-a[0],b[2]-a[2]);
 held.pos.set(misch(a[0],b[0],u),misch(a[1],b[1],u)+.03,misch(a[2],b[2],u));held.dreh+=winkel(w-held.dreh)*(1-Math.exp(-dt*10));S.gier+=winkel(w+Math.PI-S.gier)*(1-Math.exp(-dt*5));held.spiele('Rutsch');held.tempo=1.6;S.tempo=r.v;
 if(r.s>=L){rutsch=null;held.pos.set(b[0],steh(b[0],b[2]),b[2]);S.tempo=2.4;S.auslauf=.55}
}
const aufEis=()=>{const p=held.pos;return p.x>EIS[0]&&p.x<EIS[1]&&p.z>EIS[2]&&p.z<EIS[3]&&Math.abs(steh(p.x,p.z)-2.33)<.05};
// ---------- Kamerafahrt am Anfang ----------
export function titel(){ort(ZEITEN[W.zeit].name,6200);setTimeout(()=>{if(spiel.fahrt)O.tippen.classList.add('an')},1800)}
export function fahrt(){
 const y=steh(START[0],START[1]),P_=[V(-70,34,116),V(-46,25,113),V(-22,16,107),V(-5,10.5,99),V(3,y+3.6,88),V(4.4,y+2.2,80.8)],Z=[V(6,27,-74),V(4,25,-66),V(1,23,-50),V(0,20,-24),V(1.4,y+7,30),V(4.3,y+1.7,62)],a=new T.CatmullRomCurve3(P_,false,'centripetal'),b=new T.CatmullRomCurve3(Z,false,'centripetal'),D=14;let t=0,w0=0;
 spiel.fahrt={ende(){if(!w0)w0=1e-4},takt(dt){if(!w0)t+=dt;const u=Math.min(1,t/D);if(u>.80&&!w0)w0=1e-4;const e=u*u*(3-2*u)*.35+u*.65,k=W.kamera,p=a.getPoint(e),z=b.getPoint(e);
  if(w0){w0=Math.min(1,w0+dt/2.6);const w=sanft(0,1,w0),q=kameraZiel(dt);p.lerp(q.p,w);z.lerp(q.z,w);O.tippen.classList.remove('an');if(w0>=1){spiel.fahrt=null;A.begruessung()}}
  k.position.copy(p);k.lookAt(z)}};
}
// Eigene Kameraeinstellung (Schautafel, Stoffmon, kurze Szenen): {p,z,fov}; hart = Schnitt statt Fahrt
let blick=null,bw=0;const _bp=V(0,0,0),_bz=V(0,0,0);
export function nahSehen(d){if(d.it?.blick){const [a,b,fov]=d.it.blick(d.pos,stadt.info,betrieb),p=V(...a),z=V(...b);return schau({p,z,fov,ohneHeld:1,tief:p.distanceTo(z),dreh:d.dreh})}const h=held.pos,p=d.pos,r=d.stand?V(d.stand[0]-p.x,0,d.stand[1]-p.z):V(h.x-p.x,0,h.z-p.z);if(r.lengthSq()<.02)r.set(0,0,1);r.normalize();const m=V(p.x,p.y+(d.art==='schild'?d.hoehe*.62:d.art==='truhe'?.45:.05),p.z),w=Math.max(1.3,sicht(m,r,d.it?.r?6.5:d.art==='schild'?d.weit||2.9:2.4)-.15);schau({p:m.clone().addScaledVector(r,w).add(V(r.z*.25*w*.5,d.auge??.25,-r.x*.25*w*.5)),z:m,fov:50,ohneHeld:1,tief:w})}
export function schau(b,hart=false){if(b){if(!blick||hart){_bp.copy(b.p);_bz.copy(b.z)}blick=b;if(hart){bw=1;B.neustart?.()}}else{blick=null;if(hart){bw=0;augeDa=false;B.neustart?.()}}}
// ---------- Takt ----------
const auge=V(0,0,0);let augeDa=false;
function kameraZiel(dt){
 const k=1-Math.exp(-dt*13),h=held.pos,s=S.redet;if(!augeDa){auge.copy(h);augeDa=true}auge.x+=(h.x-auge.x)*k;auge.z+=(h.z-auge.z)*k;auge.y+=(h.y-auge.y)*(1-Math.exp(-dt*7));
 const r=V(Math.cos(S.gier),0,-Math.sin(S.gier)),hoch=misch(1.42,1.62,sanft(2,5,S.ist)),z=auge.clone();z.y+=hoch;if(s){z.lerp(s.pos.clone().setY(s.pos.y+s.hoehe*.8),.5*S.zeig);z.y-=.42*S.zeig}z.addScaledVector(r,.30*(1-(S.zeig||0)));
 const d=V(Math.sin(S.gier)*Math.cos(S.nick),Math.sin(S.nick),Math.cos(S.gier)*Math.cos(S.nick)),w=misch(S.weit,3.1,S.zeig||0),l=sicht(z,d,w);S.ist+=(l-S.ist)*(1-Math.exp(-dt*(l<S.ist?18:3.2)));const p=z.clone().addScaledVector(d,S.ist);p.y=Math.max(p.y,hoehe(p.x,p.z)+.28,.32);return {p,z};
}
// Stoffmon: huepfen in ihrer Gegend umher oder gleiten durch die Luft, dazwischen zeigen sie ihr Kunststueck. Steht der Forscher dabei, bleiben sie in seiner Reichweite
function monTakt(f,dt){
 const m=f.m,p=f.pos;f.t-=dt;if(!f.sicht||f.regie)return;
 if(f.fest){f.dreh+=winkel(Math.atan2(held.pos.x-p.x,held.pos.z-p.z)-f.dreh)*(1-Math.exp(-dt*5));f.nach=null}
 else if(f.nach){const n=f.nach,u=Math.min(1,(n.u+=dt/n.dauer)),x=misch(n.a[0],n.b[0],u),z=misch(n.a[1],n.b[1],u);if(!frei(x,z)||Math.hypot(held.pos.x-x,held.pos.z-z)<.8)f.nach=null;else{p.x=x;p.z=z;f.hub=Math.abs(Math.sin(u*Math.PI*n.n))*.17}f.dreh+=winkel(Math.atan2(n.b[0]-n.a[0],n.b[1]-n.a[1])-f.dreh)*(1-Math.exp(-dt*6));if(u>=1)f.nach=null;if(!f.nach){f.hub=0;f.t=1+Math.random()*3}}
 else if(f.t<0){const k=Object.keys(f.akt).filter(n=>n!=='Idle');if(f.ziel==='Idle'&&Math.random()<.5){const n=k[Math.random()*k.length|0];f.spiele(n);f.t=f.akt[n].getClip().duration}
  else{f.spiele('Idle');const a=Math.random()*6.283,r=Math.sqrt(Math.random())*m.r,b=[m.x+Math.cos(a)*r,m.z+Math.sin(a)*r],l=Math.hypot(b[0]-p.x,b[1]-p.z),fern=q=>Math.hypot(held.pos.x-q[0],held.pos.z-q[1])>(m.selten?1.4:2.9);if(l>.25&&frei(...b)&&(!fern(b)||fern([p.x,p.z])))f.nach={a:[p.x,p.z],b,u:0,n:Math.max(1,Math.round(l/.55)),dauer:Math.max(.6,l/(m.art==='schweb'?.7:.95))};else f.t=1}}
 const y=steh(p.x,p.z);f.fussY=y;p.y=y+(m.art==='schweb'?m.h+.09*Math.sin(W.t*1.7+m.x):f.hub||0);
}
let fuss=-1,merkZeit=0,lauf=0;
function takt(dt){
 if(spiel.drin){merkZeit=0;return}                                                                // im Labor steht die Welt draussen still
 // laufen
 let x=joy.x,y=joy.y;if(tasten.size){x+=(tasten.has('d')||tasten.has('arrowright')?1:0)-(tasten.has('a')||tasten.has('arrowleft')?1:0);y+=(tasten.has('s')||tasten.has('arrowdown')?1:0)-(tasten.has('w')||tasten.has('arrowup')?1:0)}
 if(rutsch){rutschTakt(dt);x=y=0}S.auslauf=Math.max(0,(S.auslauf||0)-dt);const eis=S.eis=!rutsch&&aufEis(),still=O.offen()||spiel.fahrt||spiel.foto||S.redet||blick||rutsch;if(still)x=y=0;let m=Math.min(1,Math.hypot(x,y));if(m<.12)m=0;S.ruhe=Math.max(0,S.ruhe-dt);if(m)halt();
 let zielw=null;const g=S.geh;if(g&&!still){const p=held.pos,q=g.p[g.i];let dx=q[0]-p.x,dz=q[1]-p.z,l=Math.hypot(dx,dz);if(l<.45&&g.i<g.p.length-1){g.i++;dx=g.p[g.i][0]-p.x;dz=g.p[g.i][1]-p.z;l=Math.hypot(dx,dz)}
  const d=g.d,da=d&&Math.hypot(d.pos.x-p.x,d.pos.z-p.z)<d.r-.35&&(!d.stand||g.i===g.p.length-1);if(da||g.i===g.p.length-1&&l<.4){halt();if(d&&Math.hypot(d.pos.x-p.x,d.pos.z-p.z)<d.r+.3)tu(d)}
  else{zielw=Math.atan2(dx,dz);m=1;g.fest=S.tempo<.8?g.fest+dt:0;if(g.fest>1.6)halt()}}
 const soll=m?misch(1.5,eis?6.6:5.6,sanft(.15,.95,m)):S.auslauf?2.2:0;if(!rutsch)S.tempo+=(soll-S.tempo)*(1-Math.exp(-dt*(soll>S.tempo?(eis?1.5:7):eis?.75:12)));   // auf dem Eis kommt man langsam in Fahrt und rutscht weit
 if(m){const w=zielw??S.gier+Math.atan2(x,y);const dr=winkel(w-held.dreh);held.dreh+=dr*(1-Math.exp(-dt*(eis?3.6:11)));if(zielw!==null){if(!S.ruhe){S.gier+=winkel(held.dreh+Math.PI-S.gier)*(1-Math.exp(-dt*1.5));S.nick+=(.17-S.nick)*(1-Math.exp(-dt*.8))}}else if(!S.ruhe&&y<.35)S.gier+=Math.sin(winkel(held.dreh+Math.PI-S.gier))*dt*.95*Math.abs(x)}
 if(S.tempo>.05&&!rutsch){const w=S.tempo*dt,p=held.pos;let ok=false;for(const a of [0,.35,-.35,.75,-.75,1.15,-1.15]){const c=Math.cos(a),nx=p.x+Math.sin(held.dreh+a)*w*c,nz=p.z+Math.cos(held.dreh+a)*w*c;if(frei(nx,nz)&&!voll(nx,nz)&&steh(nx,nz)-p.y<.62){p.x=nx;p.z=nz;ok=true;break}}if(!ok)S.tempo*=.5}
 const hh=steh(held.pos.x,held.pos.z);const rennt=S.tempo>.45&&!(eis&&!m);if(!rutsch){held.pos.y+=(hh-held.pos.y)*(1-Math.exp(-dt*16));held.spiele(rennt?'Run':'Idle');held.tempo=rennt?klemm(S.tempo/5.0,.45,1.15)*(eis?.72:1):1}held.tempo_=S.tempo;
 {const r=held.akt.Run,n=rennt&&!rutsch?r.time/r.getClip().duration*2|0:-1;if(n!==fuss){fuss=n;if(n>=0)Ton.schritt(held.pos.x,held.pos.z,S.tempo,n?-1:1)}}   // Schritt genau dann, wenn ein Fuss aufsetzt
 U.held.value.copy(held.pos);if((merkZeit+=dt)>6&&S.tempo<.1&&!still){merkZeit=0;merken()}
 // Leute
 nah=null;let best=9;for(const f of leute){const dx=held.pos.x-f.pos.x,dz=held.pos.z-f.pos.z,d=Math.hypot(dx,dz);
  const z=f.schaut?Math.atan2(f.schaut.x-f.pos.x,f.schaut.z-f.pos.z):d<5.5||S.redet===f?Math.atan2(dx,dz):f.grund;f.dreh+=klemm(winkel(z-f.dreh)*4,-2.4,2.4)*dt;if(d<5&&!f.gruss&&!S.redet&&!spiel.fahrt&&!blick){f.gruss=2.25;f.spiele('Greet')}if(f.gruss>0){f.gruss-=dt;if(f.gruss<=0){f.gruss=-1;if(S.redet!==f)f.spiele('Idle')}}if(d>16)f.gruss=0}
 if(!spiel.fahrt)for(const e of dinge){if(e.weg)continue;const d=Math.hypot(held.pos.x-e.pos.x,held.pos.z-e.pos.z)/e.r+(e.art==='alltag'&&!e.kugel?.3:0);if(d<1&&d<best&&Math.abs(held.pos.y-e.pos.y)<3){best=d;nah=e}}
 for(const d of dinge)if(d.deckel&&d.offen!==d.soll){d.offen=Math.min(d.soll,d.offen+dt/.7);d.deckel.rotation.x=-1.85*sanft(0,1,d.offen)}
 S.zeig=(S.zeig||0)+((S.redet?1:0)-(S.zeig||0))*(1-Math.exp(-dt*3.4));if(S.redet){const f=S.redet,a=Math.atan2(f.pos.x-held.pos.x,f.pos.z-held.pos.z);held.dreh+=winkel(a-held.dreh)*(1-Math.exp(-dt*7));if(!S.ruhe){const q=winkel(a+Math.PI+.62-S.gier);S.gier+=q*(1-Math.exp(-dt*2.2));S.nick+=(.10-S.nick)*(1-Math.exp(-dt*2))}}
 for(const f of tiere)monTakt(f,dt);
 if((lauf+=S.tempo*dt)>1.5){lauf=0;A.schritt(held.pos.x,held.pos.z)}
 kugelTakt();A.takt();tiereTakt(dt,S.tempo);
 // Kamera
 let fz=(innerWidth<innerHeight?66:52)+sanft(3,5.6,S.tempo)*4;
 if(spiel.fahrt)spiel.fahrt.takt(dt);else if(!spiel.frei){const q=kameraZiel(dt);bw+=((blick?1:0)-bw)*(1-Math.exp(-dt*3.2));if(bw<.002&&!blick)bw=0;if(blick){const k=1-Math.exp(-dt*4);_bp.lerp(blick.p,k);_bz.lerp(blick.z,k)}if(bw){const w=sanft(0,1,bw);q.p.lerp(_bp,w);q.z.lerp(_bz,w);if(blick?.fov)fz=misch(fz,blick.fov*(innerWidth<innerHeight?1.25:1),w)}W.kamera.position.copy(q.p);W.kamera.lookAt(q.z);W.kamera.fov+=(fz-W.kamera.fov)*(blick&&bw===1?1:1-Math.exp(-dt*3));W.kamera.updateProjectionMatrix()}
 {const f=S.redet||letzt,z=S.redet||f?S.zeig:0;if(S.redet)letzt=S.redet;const t=Math.max(z<.02?0:z,blick?.tief?bw:0);B.g.tief.value=t;if(blick?.tief)B.g.fokus.value=blick.tief;else if(f)B.g.fokus.value=W.kamera.position.distanceTo(_v.copy(f.pos).setY(f.pos.y+f.hoehe*.7))}
 held.sicht=(S.ist>.8||bw>.5)&&!(blick&&blick.ohneHeld&&bw>.35);U.loch.value+=((spiel.fahrt||spiel.frei||blick||!held.sicht?0:1)-U.loch.value)*(1-Math.exp(-dt*6));W.kamera.updateMatrixWorld();figurenTakt(dt);anzeige();
}
const voll=(x,z)=>{for(const l of [leute,tiere])for(const f of l)if(f.sicht&&(f.pos.x-x)**2+(f.pos.z-z)**2<.34&&(f.pos.x-x)**2+(f.pos.z-z)**2<(f.pos.x-held.pos.x)**2+(f.pos.z-held.pos.z)**2)return true;return betrieb.belegt(x,z)&&!betrieb.belegt(held.pos.x,held.pos.z)};
// Schilder in der Welt
const _v=V(0,0,0),_w=V(0,0,0);export function bildort(p){_v.copy(p).project(W.kamera);const hinter=_v.clone().set(p.x,p.y,p.z).applyMatrix4(W.kamera.matrixWorldInverse).z>0;return{x:(_v.x*.5+.5)*innerWidth,y:(.5-_v.y*.5)*innerHeight,hinter}}
const marken=[];let tafelT=0,tafelR=0,tafelB=0;                             // rechter und unterer Rand der Auftragstafel: dort sollen keine Zeichen liegen
function anzeige(){
 if(!O.hud.classList.contains('an'))return;
 if(W.t>tafelT){tafelT=W.t+.7;const b=O.auftrag.parentNode.getBoundingClientRect();tafelR=b.right;tafelB=b.bottom}
 O.tat.hidden=!nah;if(nah){if(O.tat.textContent!==nah.tun)O.tat.textContent=nah.tun;const q=bildort(_w.copy(nah.pos).setY(nah.pos.y+nah.hoehe+.22));if(O.name.dataset.n!==nah.id){O.name.dataset.n=nah.id;O.name.innerHTML='<b></b>';O.name.firstChild.textContent=nah.name}O.name.style.transform=`translate(-50%,-100%) translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px)`;O.name.style.opacity=1}else O.name.style.opacity=0;
 const z=ziel();O.zeichen.style.display=z?'':'none';if(z){const d=Math.hypot(z.pos.x-held.pos.x,z.pos.z-held.pos.z),q=bildort(_w.copy(z.pos).setY(z.pos.y+z.hoehe+.65));let {x,y}=q;const r=70;if(q.hinter){x=innerWidth-x;y=innerHeight*.5;x=x<innerWidth/2?-1e4:1e4}x=klemm(x,r,innerWidth-r);y=klemm(y,150,innerHeight-190);if(x<tafelR+34&&y<tafelB+66)y=tafelB+66;O.zeichen.style.transform=`translate(-50%,-100%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;O.zeichen.lastChild.textContent=d>4?Math.round(d)+' m':'';O.zeichen.style.opacity=nah&&d<4?0:1}
 // kleine Ausrufezeichen ueber Leuten, die noch Hilfe brauchen
 let n=0;for(const e of dinge){if(e===z||e===nah||!A.wartet(e))continue;const d=held.pos.distanceTo(e.pos);if(d>42)continue;const q=bildort(_w.copy(e.pos).setY(e.pos.y+e.hoehe+.35));if(q.hinter||q.x<-20||q.x>innerWidth+20)continue;const m=marken[n]||(marken[n]=O.marke());n++;m.ding=e;m.onclick=()=>hin(m.ding);m.style.display='';m.style.opacity=klemm((42-d)/8,0,1)*.95;m.style.transform=`translate(-50%,-100%) translate(${q.x.toFixed(1)}px,${q.y.toFixed(1)}px) scale(${klemm(1.25-d/60,.7,1.15).toFixed(2)})`}
 for(;n<marken.length;n++)marken[n].style.display='none';
}
spiel.auge=()=>{augeDa=false};Object.assign(spiel,{anflug:fahrt,S,leute,tiere,dinge,joy,tat,tu,hin,takt,merken,rutschen,frei_:frei,steh});
