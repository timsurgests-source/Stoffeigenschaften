// Kurze Szenen nach jedem Kapitel: Kamera, Licht und Ton zeigen, was sich in Kristalltal veraendert hat. Tippen ueberspringt sie.
// Dazu im Alltag der Stadt: nach Kapitel 4 brennt im Salzlabor ab und zu Magnesium, dann blitzen die Fenster weiss
import * as T from 'three/webgpu';
import {W,U,klemm,misch,sanft} from './welt.js';
import {spiel} from './spiel.js';
import {O,ort,blende} from './oberflaeche.js';
import {B} from './bild.js';
import {stadt,wechselSetzen} from './stadt.js';
import {blitzLicht,feuerwerk,funken,puff,spritzer} from './effekte.js';
import {betrieb,bimmeln} from './betrieb.js';
import {zeitSetzen,grubeSetzen,sonnenstand} from './himmel.js';
import {grenze,stand} from './licht.js';
import {Ton} from './ton.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),_z=V(0,0,0),f_=id=>spiel.dinge.find(d=>d.id===id).f,danach=[];let ab=false,ruck=0;      // danach: wird im Dunkeln nach der Szene erledigt
// Wer der Kamera auf ihrem Weg im Bild steht (naeher als 2,2 m), ist waehrend der Einstellung unsichtbar
const _s=V(),imBild=p=>[spiel.held,...spiel.dinge.map(d=>d.f)].filter(f=>{if(!f?.sicht||f.regie)return false;for(let i=0;i<=6;i++){_s.lerpVectors(p[0],p[1]||p[0],i/6);if(Math.hypot(f.pos.x-_s.x,f.pos.z-_s.z)<2.2&&Math.abs(_s.y-f.pos.y-1)<2.5)return true}return false}).map(f=>(f.sicht=false,f));
// Eine Einstellung: d Sekunden, die Kamera faehrt von p[0] nach p[1] und schaut dabei von z[0] nach z[1]; text = [Titel, Zeile]; tun = [[Zeit, Funktion], …]; takt(t) laeuft jedes Bild
function einstellung(e){
 return new Promise(fertig=>{
  const p=e.p.map(q=>V(...q)),z=e.z.map(q=>V(...q)),weg=imBild(p),offen=[...(e.tun||[])],k=W.kamera;let t=0;if(e.text)ort(e.text[1],e.d*1000-700,e.text[0]);
  const stell=()=>{const u=klemm(t/e.d,0,1),w=u*u*(3-2*u)*.6+u*.4,r=ruck*.05;k.position.lerpVectors(p[0],p[1]||p[0],w);_z.lerpVectors(z[0],z[1]||z[0],w);k.position.x+=Math.sin(W.t*71)*r;k.position.y+=Math.sin(W.t*83+1)*r;k.lookAt(_z)};
  k.fov=(e.fov||50)*(innerWidth<innerHeight?1.32:1);k.updateProjectionMatrix();e.takt?.(0);stell();B.neustart();
  spiel.fahrt={ende(){ab=true},takt(dt){t+=dt;ruck*=Math.exp(-dt*5);while(!ab&&offen.length&&offen[0][0]<=t)offen.shift()[1]();if(!ab)e.takt?.(t);stell();if(ab||t>=e.d){spiel.fahrt.takt=()=>stell();for(const f of weg)f.sicht=true;fertig()}}};
 });
}
async function film(l,davor){                                                                                             // gibt true zurueck, wenn jemand die Szene uebersprungen hat
 ab=false;let erste;O.hud.classList.remove('an');const tipp=setTimeout(()=>{if(spiel.fahrt)O.tippen.classList.add('an')},2200);
 try{
  await blende(async()=>{await davor?.();erste=einstellung(l[0]);await new Promise(r=>setTimeout(r,200))});await erste;
  for(let i=1;i<l.length&&!ab;i++)await einstellung(l[i]);
 }finally{clearTimeout(tipp);O.tippen.classList.remove('an');O.ort.classList.remove('an')}
 return ab;
}
// ---------- Bausteine ----------
const lb={t:-9,v:0},labor=v=>{lb.t=W.t;lb.v=v;blitzLicht(V(17.5,12.6,-18.6),[.86,.95,1.15],1.5,58*v);Ton.zisch(0,.9,5200,.6,.05*v,2400)};       // Magnesium brennt im Labor: grelles weisses Licht in den Fenstern
let nB=20;
export function szenenTakt(dt){
 {const x=W.t-lb.t;U.laborblitz.value=x<2.2?lb.v*Math.min(1,x*18)*Math.exp(-x*2.1)*(.82+.18*Math.sin(x*57)):0}
 if(spiel.fahrt||W.raum||O.offen())return;const h=spiel.held.pos;
 if(stadt.info.kap>4&&W.t>nB){nB=W.t+24+Math.random()*34;if(Math.hypot(h.x-17,h.z+14)<65)labor(.7)}
}
// Leute fuer eine Szene umstellen: {id:[x,z, schaut nach x, z]}. Danach stehen alle wieder an ihrem Platz
function stelle(orte){
 for(const id in orte){const f=f_(id),[x,z,a,b]=orte[id],p=f.pos.clone(),d=f.dreh;f.pos.set(x,spiel.steh(x,z),z);f.dreh=Math.atan2(a-x,b-z);f.schaut={x:a,z:b};f.neu=true;danach.push(()=>{f.pos.copy(p);f.dreh=d;f.schaut=null;f.neu=true;f.spiele('Idle')})}
}
const alle=(n,l)=>l.forEach(id=>f_(id).spiele(n));
const zug=(s,v)=>Object.assign(betrieb.zug,{s,v,halt:0,voll:true,ziel:1.7});
// Morgens steigt mit jedem Kapitel die Sonne, und die Schattengrenze am Berg sinkt: in der Szene vom Stand des alten zum Stand des neuen Kapitels
const sonne=(k,u)=>{if(W.zeit!=='morgen')return;U.grenze.value=misch(grenze('morgen',k),grenze('morgen',k+1),u);sonnenstand(misch(stand('morgen',k),stand('morgen',k+1),u))};
const grube=v=>{U.k1.value=v;grubeSetzen()};
// ---------- Die fuenf Szenen ----------
const SZENE={
 // Kristalle im Berg: Das Licht laeuft durch den Stollen in die Halle, die erste Lore rollt heraus, im Salzlabor brennt Licht
 1:()=>film([
  {d:5.6,fov:58,p:[[8.15,18.9,-60.4],[8.1,18.8,-65.8]],z:[[8.2,18.5,-72],[9.0,18.5,-80]],text:['Die Grubenlampen','Im Salzberg geht das Licht wieder an'],tun:[[.7,()=>{wechselSetzen('k1',true);grube(1);Ton.probe('schalter',{v:.6,h:.6})}]],takt(t){U.welle.value=misch(-56,-84,klemm((t-.7)/4.4,0,1))}},
  {d:5.4,fov:58,p:[[3.6,21.4,-80.6],[5.4,21.9,-81.8]],z:[[14,18.6,-92],[16,18.4,-92]],text:['Das Bergwerk','Rosa Steinsalz glitzert an den Wänden'],takt(t){grube(1);U.welle.value=misch(-78,-112,sanft(0,2.6,t))}},
  {d:7.2,fov:50,p:[[4.4,18.9,-51.0],[7.6,19.3,-48.4]],z:[[8.6,18.2,-58.2],[16.6,17.6,-53.0]],text:['Die erste Lore','Rosa Steinsalz rollt zur Verladung'],tun:[[0,()=>{stadt.info.kap=2;U.welle.value=-200;zug(17.6,2.2)}],[.5,()=>bimmeln(7)]],takt(t){sonne(1,sanft(.5,6.5,t))}},
  {d:4.8,fov:50,p:[[11.4,11.9,-8.2],[13.0,11.9,-9.8]],z:[[17.2,13.0,-20],[17.4,12.9,-20]],text:['Das Salzlabor','Kris hat das Licht angemacht: Hier kannst du forschen'],tun:[[1.6,()=>alle('Greet',['kris'])]],takt(t){sonne(1,1);U.k1.value=t<.9?0:t<1.5?(Math.sin(t*47)>-.2?.8:.1):1}}],
  ()=>stelle({tr_i1:[12.6,-57.2,10.2,-55.4]})),
 // Die Ionenschmiede: Die Esse glueht, auf dem Sockel schwebt das erste Ionenpaar
 2:()=>film([
  {d:6.0,fov:50,p:[[-17.0,12.2,-6.0],[-19.6,12.0,-7.8]],z:[[-28.6,11.8,-10.4],[-29.2,11.5,-10.4]],text:['Die Ionenschmiede','Die Esse glüht, Funken sprühen in Violett und Grün'],
   tun:[[.8,()=>{wechselSetzen('k2',true);Ton.probe('tuer',{v:.5});Ton.zisch(0,1.6,420,.7,.10,1500)}],...[1.7,2.5,3.2,4.0,4.7].map((t,n)=>[t,()=>{const i=stadt.info.esse,p=V(i[0]+.3,i[1]+.25,i[2]);spritzer(p,{weit:1.0,n:1,farbe:n%2?[.62,.26,1.15]:[.30,1.10,.34],richt:[.9,1.4,0]});Ton.probe('hammer',{v:.34,k:1.1})}])],
   takt(t){U.k2.value=sanft(.8,2.0,t)*(.92+.08*Math.sin(t*23));betrieb.paar=0;sonne(2,sanft(.5,5.5,t))}},
  {d:6.6,fov:44,p:[[4.8,12.0,8.6],[3.2,12.4,7.2]],z:[[0,12.6,2],[0,12.8,2]],text:['Das erste Ionenpaar','Plus und Minus ziehen sich an'],tun:[[.9,()=>Ton.spiel('spark')],[1.6,()=>{funken(V(0,12.8,2),1.4);Ton.spiel('item')}]],takt(t){U.k2.value=1;betrieb.paar=sanft(.8,2.6,t)}}],
  ()=>{danach.push(()=>{betrieb.paar=null});stelle({ina:[-25.9,-11.3,-27.4,-9.9]})}),
 // Das Ionengitter waechst Schicht fuer Schicht, im Gitterwerk leuchten die Modelle
 3:()=>film([
  {d:8.8,fov:48,p:[[7.0,11.9,8.8],[-5.4,13.2,9.2]],z:[[0,12.7,2],[0,13.2,2]],text:['Das Ionengitter','Jedes Ion hat sechs Nachbarn mit der anderen Ladung'],tun:[[1.0,()=>{wechselSetzen('k3',true);Ton.spiel('spark')}],[3.0,()=>Ton.spiel('spark')],[5.0,()=>Ton.spiel('spark')],[7.0,()=>{funken(V(0,13.3,2),2.0);Ton.spiel('item')}]],takt(t){U.k3.value=klemm((t-.9)/6,0,1);sonne(3,sanft(1,8,t))}},
  {d:5.2,fov:50,p:[[14.8,11.9,7.8],[16.8,11.9,9.8]],z:[[24.6,12.0,13.2],[25.4,11.9,13.2]],text:['Das Gitterwerk','In Gittas Werkstatt leuchten die Modelle'],tun:[[1.4,()=>alle('Greet',['gitta'])]],takt(){U.k3.value=1}}]),
 // Waage und Sole: Die Sole rieselt durch das Gradierwerk ins Becken, das Siedehaus steht unter Dampf, die Waage kommt ins Gleichgewicht
 4:()=>film([
  {d:6.4,fov:52,p:[[-51.6,11.6,-3.6],[-53.6,11.4,-4.6]],z:[[-60.2,13.6,-14],[-60.6,12.4,-10]],text:['Die Sole fließt','Am Gradierwerk rieselt Salzwasser über das Reisig, Wasser verdunstet'],tun:[[1.0,()=>{wechselSetzen('k4',true);Ton.probe('knarren',{v:.5})}]],takt(t){U.k4.value=sanft(1.0,3.6,t);betrieb.o2=0;sonne(4,sanft(.5,6,t))}},
  {d:6.4,fov:54,p:[[-72.8,11.5,9.4],[-74.2,12.2,11.2]],z:[[-84.6,9.4,2.8],[-85,9.6,2.6]],text:['Das Solebecken','Warme Sole füllt das Becken und dampft in der Kälte'],takt(t){U.k4.value=misch(.10,1,sanft(.3,4.8,t))}},
  {d:5.6,fov:56,p:[[-9.4,12.1,12.6],[-7.2,12.6,11.4]],z:[[-27,12.6,15.2],[-29.4,17.6,15.4]],text:['Das Siedehaus','Das Wasser verdampft, das Salz bleibt in der Pfanne'],takt(){U.k4.value=1}},
  {d:7.4,fov:46,p:[[11.6,12.6,-3.6],[12.2,12.9,-4.6]],z:[[21,14.2,-9],[21,14.3,-9]],text:['Die große Waage','Magnesium und Sauerstoff wiegen so viel wie Magnesiumoxid'],tun:[[1.6,()=>{betrieb.o2=1;Ton.spiel('spark')}],[4.6,()=>alle('Greet',['konrad'])]]}],
  ()=>{danach.push(()=>{betrieb.o2=null});betrieb.o2=0}),
 // Salz im Alltag: Die Strasse ist geraeumt, die Sonne erreicht den Markt, Salvatore verkauft Iodsalz. Halitor steigt aus der Kaverne auf, und am Abend ist Lichterfest auf dem Eis
 5:async name=>{
  const G=['halina','salvatore','kris','sola','ina','konrad','gitta','bernd','mina','lotta','jonas','bus7'],ha=f_('halitor'),h=spiel.held,zeit0=W.zeit,s=(x,y,z,v=1)=>{ha.pos.set(x,y,z);blitzLicht(ha.pos,[1.15,.72,.62],1,16*v)};let spur=0;
  const funkel=(t,p=.22)=>{if(t>spur){spur=t+p;funken(ha.pos,1.3)}},gross=(q,fern,nah)=>{ha.wurzel.scale.setScalar(1.05*q);ha.netz.boundingSphere.radius=ha.hoehe*.85*q;ha.fern=fern;ha.nah=nah},klein=[ha.fern,ha.nah];   // Halitor zeigt sich hier in voller Groesse
  ha.regie=true;ha.sicht=false;ha.neu=true;danach.push(()=>{ha.regie=false;ha.neu=true;ha.spiele('Idle')});
  if(await film([
   {d:5.6,fov:54,p:[[1.6,11.4,50],[1.0,10.9,44]],z:[[0,9.8,24],[0,12.4,4]],text:['Die Hauptstraße','Geräumt und sparsam gestreut, vor allem mit Splitt'],tun:[[.6,()=>wechselSetzen('k5',true)]],takt(t){U.frei.value=sanft(.3,2.6,t)}},
   {d:7.8,fov:58,p:[[13,25.5,46],[10,23,40]],z:[[-4,13,-14],[-4,13,-12]],text:['Die Sonne erreicht den Markt','Überall funkelt der Schnee'],takt(t){U.frei.value=1;sonne(5,sanft(.4,6.6,t))}},
   {d:5.2,fov:46,p:[[-4.6,12.0,8.2],[-5.8,11.9,7.6]],z:[[-10.4,11.5,5.4],[-10.4,11.45,5.4]],text:['Salvatores neuer Stand','Ehrliches Iodsalz in kleinen Tüten'],tun:[[0,()=>{stadt.info.kap=6}],[1.0,()=>alle('Greet',['salvatore','lotta'])]]}],
   async()=>{if(W.zeit!=='morgen')await zeitSetzen('morgen',W.szene).catch(()=>{});danach.push(async()=>{if(W.zeit!==zeit0)await zeitSetzen(zeit0,W.szene).catch(()=>{})});U.grenze.value=grenze('morgen',5);stelle({lotta:[-8.2,7.6,-9.4,5.4],salvatore:[-9.2,5.4,-6,7.4]})}))return;
  await film([
   {d:7.2,fov:54,p:[[-45.6,14.7,-87.0],[-46.6,14.6,-88.6]],z:[[-52.6,12.6,-97],[-52.4,14.4,-96.4]],text:['Tief in der Salzkaverne','Aus dem Solesee steigt jemand auf'],tun:[[2.0,()=>{ha.sicht=true;ha.spiele('Glide');funken(V(-52.4,12.4,-96.4),1.8);Ton.spiel('catch')}]],
    takt(t){if(t>2){const u=t-2;s(-52.4+1.2*sanft(.4,4.8,u),10.9+3.4*sanft(.0,4.2,u),-96.6+3.2*sanft(.6,4.8,u));ha.dreh=.62+.25*Math.sin(u*1.2);funkel(t)}}},
   {d:7.8,fov:54,p:[[16,26.5,40],[13,26.0,37]],z:[[-22,31,-44],[1.5,25.6,14]],text:['Halitor','Das Steinsalz-Stoffmon fliegt über seine Stadt'],tun:[[.1,()=>{spur=0;ha.spiele('Glide')}],[5.2,()=>ha.spiele('Crown')]],
    takt(t){const e=1-(1-klemm(t/6.4,0,1))**2.3;s(misch(-44,7.4,e)+7*Math.sin(e*3.1),misch(41,24.1,e)+.25*Math.sin(t*2.1),misch(-56,27.2,e),1.6);ha.dreh=misch(.55,.45,e);funkel(t,.16)}},
   {d:10.4,fov:56,p:[[-33,4.3,115.4],[-32.4,5.4,119.4]],z:[[-32,6.0,97],[-29,8.6,90]],text:['Salzmeister:in '+name,'Kristalltal feiert dich beim Lichterfest auf dem Eis'],tun:[[.2,()=>{Ton.spiel('fanfare');alle('Greet',G);feuerwerk(22);spur=0}],[1.4,()=>ha.spiele('Crown')],[5.4,()=>alle('Greet',G)]],
    takt(t){s(-33+2.2*Math.sin(t*.62+.4),8.4+.35*Math.sin(t*1.7)+1.4*(1-sanft(0,2.4,t)),102.0+1.2*Math.cos(t*.62+.4),1.8);ha.dreh=.35*Math.sin(t*.8);funkel(t,.5)}}],
   async()=>{
    for(const f of danach.splice(0))await f();ha.regie=true;ha.sicht=false;gross(2.5,400,70);stadt.info.fest=true;if(W.zeit!=='nacht')await zeitSetzen('nacht',W.szene).catch(()=>{});   // ohne Netz bleibt es bei der Tageszeit, die Szene geht weiter
    danach.push(async()=>{stadt.info.fest=false;gross(1,...klein);ha.regie=false;ha.neu=true;ha.spiele('Idle');if(W.zeit!==zeit0)await zeitSetzen(zeit0,W.szene).catch(()=>{})});
    h.pos.set(-33,spiel.steh(-33,109.6),109.6);h.dreh=Math.PI;spiel.S.gier=0;
    stelle(Object.fromEntries(G.map((id,i)=>{const a=(i%2?-1:1)*(.12+.235*(i>>1)),x=-33+Math.sin(a)*5.9,z=108.4-Math.cos(a)*4.8;return[id,[x,z,-33,110.6]]})));
   });
 },
};
// Szene zum Kapitel n (1 bis 5) zeigen; fertig() stellt danach den endgueltigen Zustand der Stadt her, noch waehrend das Bild dunkel ist
export async function kapitelSzene(n,name,fertig){
 try{await SZENE[n](name)}finally{await blende(async()=>{for(const f of danach.splice(0))await f();spiel.fahrt=null;W.kamera.fov=52;fertig();spiel.auge();B.neustart();await new Promise(r=>setTimeout(r,150))})}
}
