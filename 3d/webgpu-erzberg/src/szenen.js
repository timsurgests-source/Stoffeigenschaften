// Kurze Szenen nach jedem Kapitel: Kamera, Licht und Ton zeigen, was sich in Erzberg veraendert hat. Tippen ueberspringt sie.
// Dazu im Alltag der Stadt: ab Kapitel 3 brennt im Huettenlabor ab und zu Magnesium, dann blitzen die Fenster weiss
import * as T from 'three/webgpu';
import {uniform,vec3,mix,smoothstep} from 'three/tsl';
import {W,U,klemm,misch,sanft} from './welt.js';
import {spiel} from './spiel.js';
import {O,ort,blende} from './oberflaeche.js';
import {B} from './bild.js';
import {stadt,wechselSetzen} from './stadt.js';
import {knall,blitzLicht,feuerwerk,funken,puff,spritzer} from './effekte.js';
import {betrieb,bimmeln} from './betrieb.js';
import {zeitSetzen} from './himmel.js';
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
const lb={t:-9,v:0},labor=v=>{lb.t=W.t;lb.v=v;blitzLicht(V(22.2,12.8,-11),[.86,.95,1.15],1.5,58*v);Ton.zisch(0,.9,5200,.6,.05*v,2400)};       // Magnesium brennt im Labor: grelles weisses Licht in den Fenstern
let nB=20;
export function szenenTakt(dt){
 {const x=W.t-lb.t;U.laborblitz.value=x<2.2?lb.v*Math.min(1,x*18)*Math.exp(-x*2.1)*(.82+.18*Math.sin(x*57)):0}
 if(spiel.fahrt||W.raum||O.offen())return;const h=spiel.held.pos;
 if(stadt.info.kap>2&&W.t>nB){nB=W.t+18+Math.random()*28;if(Math.hypot(h.x-22,h.z+11)<65)labor(.7)}
}
// Leute fuer eine Szene umstellen: {id:[x,z, schaut nach x, z]}. Danach stehen alle wieder an ihrem Platz
function stelle(orte){
 for(const id in orte){const f=f_(id),[x,z,a,b]=orte[id],p=f.pos.clone(),d=f.dreh;f.pos.set(x,spiel.steh(x,z),z);f.dreh=Math.atan2(a-x,b-z);f.schaut={x:a,z:b};f.neu=true;danach.push(()=>{f.pos.copy(p);f.dreh=d;f.schaut=null;f.neu=true;f.spiele('Idle')})}
}
const alle=(n,l)=>l.forEach(id=>f_(id).spiele(n));
const zug=(s,v)=>Object.assign(betrieb.zug,{s,v,halt:0,voll:true,ziel:stadt.info.kap>4?stadt.info.luecke[1]+55:stadt.info.luecke[0]-3.4});
const nebel=(von,nach,a,b)=>t=>{U.dunst.value=misch(von,nach,sanft(a,b,t))};
// Etwas glueht und kuehlt ab: Farbe von fast weiss ueber gelb und rot bis dunkel, gesteuert mit einem Regler h (1 = frisch, 0 = kalt)
const glut=(hell=1)=>{const h=uniform(1),m=new T.MeshBasicNodeMaterial({fog:false});m.colorNode=mix(mix(vec3(.02,.006,.004),vec3(1.7,.20,.02),smoothstep(0,.35,h)),vec3(6,3.4,1.25).mul(hell),smoothstep(.30,1,h));return{h,m}};
const dazu=g=>{W.szene.add(g);danach.push(()=>W.szene.remove(g));return g};
// Kapitel 3: das Kupfer in den beiden Formen auf dem Wagen ist noch fluessig
function kupferGuss(){
 const g=dazu(new T.Group()),x=glut(.8);for(const z of [-4.30,-3.68]){const p=new T.Mesh(new T.PlaneGeometry(.155,.295),x.m);p.rotation.x=-Math.PI/2;p.position.set(22.26,10.631,z);g.add(p)}
 return x.h;
}
// Kapitel 4: ueber den beiden Stoessen der neuen Schiene steht je ein Tiegel mit Thermit. Er brennt ab, das fluessige Eisen laeuft unten in die Form
function thermitBau(){
 const g=dazu(new T.Group()),dunkel=new T.MeshStandardNodeMaterial({color:0x2b2826,roughness:.8,metalness:.25}),stein=new T.MeshStandardNodeMaterial({color:0xa08c70,roughness:.95}),l=[];
 const m=(geo,mat,x,y,z,p)=>{const o=new T.Mesh(geo,mat);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
 for(const s of stadt.info.luecke){
  const t=new T.Group(),oben=glut(1.3),strahl=glut(1.1),form=glut(.6);betrieb.gleis(s,t.position);t.position.z-=.38;g.add(t);
  m(new T.CylinderGeometry(.23,.10,.42,18,1,true),dunkel,0,.76,0,t).material.side=T.DoubleSide;m(new T.TorusGeometry(.235,.022,8,22),dunkel,0,.97,0,t).rotation.x=Math.PI/2;m(new T.CylinderGeometry(.10,.05,.10,14),dunkel,0,.50,0,t);
  for(let i=0;i<3;i++){const a=i*2.094+.5,b=m(new T.CylinderGeometry(.013,.016,1.06,6),dunkel,Math.cos(a)*.36,.40,Math.sin(a)*.36,t);b.rotation.set(Math.sin(a)*.26,0,-Math.cos(a)*.26)}
  m(new T.BoxGeometry(.24,.20,.20),stein,0,.02,0,t);const q=m(new T.CircleGeometry(.215,20),oben.m,0,.93,0,t);q.rotation.x=-Math.PI/2;const w=m(new T.CylinderGeometry(.013,.017,.34,8),strahl.m,0,.29,0,t),f=m(new T.CircleGeometry(.055,14),form.m,0,.123,0,t);f.rotation.x=-Math.PI/2;
  const gl=glut(3),b=m(new T.SphereGeometry(.17,16,12),gl.m,0,1.02,0,t);q.castShadow=w.castShadow=f.castShadow=b.castShadow=false;w.visible=f.visible=b.visible=false;oben.h.value=0;l.push({b,o:t.position.clone().add(V(0,.98,0)),u:t.position.clone().add(V(0,.13,0)),oben:oben.h,strahl:strahl.h,form:form.h,w,f,n:0,r:0,q:0});
 }
 return l;
}
function thermitTakt(l,t){
 for(let i=1;i>=0;i--){const k=l[i],x=t-.8-i*.5;if(x<0)continue;                                                          // der vordere Tiegel zuletzt: sein Licht gilt
  if(!k.n){k.n=1;Ton.zisch(0,3.2,3400,.5,.12,1200);Ton.probe('zuenden',{v:.8})}
  k.b.visible=x<3.3;k.b.scale.setScalar(sanft(0,.3,x)*(1-sanft(2.7,3.3,x))*(1+.35*Math.sin(t*53+i)*Math.sin(t*31)));
  if(x<3.3){k.oben.value=Math.min(1,x*4);if(!i)blitzLicht(k.o,[1.25,1.05,.72],.6,95+25*Math.sin(t*47));
   if(x>k.r){k.r=x+.12;knall(_s.copy(k.o).add(V(0,.12+Math.random()*.22,0)),.15+Math.random()*.12,[1,.72,.32],.45,i?0:95);spritzer(k.o,{weit:1.2,n:1,farbe:[1.25,.66,.20],richt:[0,1.6,0]});if(Math.random()<.45)puff(k.o,{s:1.1,art:2,d:4.5})}}
  else k.oben.value=Math.max(.12,1-(x-3.3)*.45);
  const s=x-2.9;k.w.visible=s>0&&s<1.8;k.f.visible=s>.1;k.form.value=s<1.8?Math.min(1,s*2):Math.max(.25,1-(s-1.8)*.3);if(s>0&&s<1.8&&s>k.q){k.q=s+.16;spritzer(k.u,{weit:.55,n:.8,farbe:[1.2,.62,.18]});if(!i)blitzLicht(k.u,[1.2,.72,.30],.5,34)}}
}
// ---------- Die fuenf Szenen ----------
const SZENE={
 1:()=>film([
  {d:5.4,fov:50,p:[[4.0,22.0,-12.0],[6.0,23.4,-12.8]],z:[[14.4,35.2,-28],[14.8,37.0,-28]],text:['Der Förderturm','Schichtbeginn: Die Seilscheiben drehen sich wieder'],tun:[[.4,()=>bimmeln(9)],[1.1,()=>Ton.probe('knarren',{v:.5})]],takt(t){U.k1.value=sanft(.9,3.4,t);nebel(1,.80,0,5)(t)}},
  {d:7.0,fov:52,p:[[-50.2,15.8,-47.6],[-51.4,15.7,-49.4]],z:[[-52.6,16.5,-59.6],[-49.4,15.7,-54.2]],text:['Die Erzbahn','Eisenhilde bringt das erste Erz aus dem Stollen'],tun:[[0,()=>{stadt.info.kap=2;zug(21,2.4)}]],takt(){U.k1.value=1;U.dunst.value=.74}},
  {d:5.0,fov:46,p:[[-18.2,11.5,-9.0],[-19.7,11.45,-10.9]],z:[[-22.2,11.3,-14.4],[-22.3,11.05,-14.9]],text:['Die Probierstube','Im Fenster glänzt Silber, gewonnen aus Silberoxid'],tun:[[1.0,()=>Ton.spiel('spark')]]}],
  ()=>wechselSetzen('k1',true)),
 2:()=>film([
  {d:5.2,fov:54,p:[[-13.0,12.0,4.8],[-14.6,12.1,3.6]],z:[[-22.4,14.4,0],[-22.4,13.5,0]],text:['Die Goldschmiede','Sie ist wieder geöffnet'],tun:[[.9,()=>{wechselSetzen('k2',true);Ton.probe('tuer',{v:.5})}]],takt(t){U.k2.value=t<.9?0:t<1.5?(Math.sin(t*47)>-.2?.8:.1):1}},
  {d:6.2,fov:40,p:[[-15.2,22.4,4.4],[-16.8,22.7,2.6]],z:[[-22.1,23.4,0],[-22.1,23.75,0]],text:['Der goldene Wetterhahn','Gold reagiert nicht mit Sauerstoff und bleibt blank'],tun:[[2.2,()=>Ton.spiel('spark')]],takt(t){U.k2.value=1;U.dunst.value=.52+34*(1-sanft(.2,4.2,t))**3}}],
  ()=>stelle({ben:[-17.4,2.9,-22,.6],lea:[-16.6,1.7,-22,.6]})),
 3:()=>{let h;return film([
  {d:5.6,fov:44,p:[[18.3,11.7,-1.3],[19.7,11.45,-2.3]],z:[[22.4,10.75,-4.0],[22.4,10.70,-4.0]],text:['Kupfer am Hüttenlabor','Kohlenstoff hat dem Kupferoxid den Sauerstoff genommen'],tun:[[.5,()=>Ton.zisch(0,2.4,2600,.5,.05,900)],[1.0,()=>puff(V(22.26,10.7,-4.0),{s:.6,art:1,d:4})]],
   takt(t){h.value=1-sanft(.8,5.2,t)*.72;blitzLicht(V(22.0,11.0,-4.0),[1.2,.55,.18],.5,5*h.value)}},
  {d:5.0,fov:50,p:[[50.4,11.6,39.4],[49.2,11.4,38.2]],z:[[42.4,10.8,33.6],[42.3,10.6,33.6]],text:['Das Hammerwerk','Der Fluss treibt den schweren Hammer an'],tun:[[.2,()=>{stadt.info.kap=4}]],takt(){U.dunst.value=.36}},
  {d:5.4,fov:48,p:[[26.4,11.8,30.6],[27.5,11.6,31.4]],z:[[33.6,10.8,33.7],[33.5,10.75,33.7]]}],
  ()=>{wechselSetzen('k3',true);h=kupferGuss();stelle({sina:[23.0,-5.7,22.3,-4.0],jasper:[23.1,-2.3,22.3,-4.0],hedda:[31.7,35.1,33.4,33.7]})})},
 4:()=>{let l;return film([
  {d:7.6,fov:46,p:[[20.2,13.9,-42.8],[21.3,13.6,-41.8]],z:[[24.6,13.2,-38.2],[24.4,13.2,-38.2]],text:['Thermit schweißt das Gleis','Aluminium nimmt dem Eisenoxid den Sauerstoff: Flüssiges Eisen fließt in die Lücke'],takt(t){thermitTakt(l,t);U.dunst.value=.24}},
  {d:8.2,fov:56,p:[[66.0,12.8,3.2],[71.6,14.2,3.6]],z:[[80.4,11.9,-4.2],[80.6,11.8,-4.2]],text:['Der große Abstich','Aus Eisenerz und Koks ist flüssiges Roheisen geworden'],tun:[[0,()=>{betrieb.abstich(40);Ton.probe('zuenden',{v:.9})}]],takt(){U.dunst.value=.17}},
  {d:4.8,fov:50,p:[[54.4,17.6,-28.6],[53.6,17.0,-29.4]],z:[[42.6,13.2,-38],[45.5,13.2,-38]],text:['Die Erzbrücke','Eisenhilde fährt wieder bis zur Hütte'],tun:[[0,()=>{stadt.info.kap=5;zug(126,3)}]],takt(){U.dunst.value=.17}},
  {d:4.4,fov:46,p:[[59.2,14.5,-40.3],[59.0,14.2,-40.4]],z:[[47,13.8,-38.2],[50,13.7,-38.2]]}],
  ()=>{wechselSetzen('k4',true);l=thermitBau();stelle({frida:[26.3,-35.1,24.6,-38],ada:[27.4,-35.0,24.6,-38],otto:[28.5,-35.2,25,-38]})})},
 5:async name=>{
  const G=['mira','rudi','ada','otto','hugo','sina','jasper','frida','hedda','aurelius','ben','lea'],ax=f_('aurix'),h=spiel.held,k=betrieb.kran,zeit0=W.zeit,s=(x,y,z,v=1)=>{ax.pos.set(x,y,z);blitzLicht(ax.pos,[1.25,.92,.38],1,18*v)};let spur=0;
  const funkel=(t,p=.22)=>{if(t>spur){spur=t+p;funken(ax.pos,1.3)}},gross=(q,fern,nah)=>{ax.wurzel.scale.setScalar(.95*q);ax.netz.boundingSphere.radius=ax.hoehe*.85*q;ax.fern=fern;ax.nah=nah},klein=[ax.fern,ax.nah];   // Aurix zeigt sich hier in voller Groesse
  ax.regie=true;ax.sicht=false;ax.neu=true;danach.push(()=>{ax.regie=false;ax.neu=true;ax.spiele('Idle');k.frei=false});
  if(await film([
   {d:6.0,fov:54,p:[[119.0,12.4,66.4],[118.2,12.3,67.2]],z:[[111.6,13.4,75.6],[110.6,14.6,75.0]],text:['Der Schrottplatz','Magda hebt nur Eisen und Stahl. Kupfer und Aluminium bleiben liegen'],tun:[[1.5,()=>{k.last=true;Ton.probe('klirren',{v:.6,k:.6})}]],
    takt(t){k.frei=true;k.last=t>1.5;k.seil=t<1.5?misch(6.6,8.0,sanft(0,1.4,t)):misch(8.0,4.6,sanft(1.7,4.4,t));k.winkel=1.218+.75*sanft(3.6,6.6,t)}},
   {d:5.2,fov:52,p:[[97.6,12.3,64.8],[98.6,12.1,66.2]],z:[[105.6,10.7,77.6],[106.2,10.6,77.6]],text:['Schrott ist Schatz','Rudi und Aurelius sortieren jetzt nach Metallen'],tun:[[0,()=>{wechselSetzen('k5',true);stadt.info.kap=6;k.frei=false;k.t=21}],[1.2,()=>alle('Greet',['rudi','aurelius'])]]},
   {d:4.6,fov:46,p:[[5.9,11.75,11.3],[6.9,11.65,10.3]],z:[[9.8,11.05,7.2],[9.8,11.0,7.3]],text:['Der neue Marktstand','Aus altem Metall entstehen neue Dinge']},
   {d:7.6,fov:54,p:[[66,40,96],[54,34,87]],z:[[-14,25,-60],[-14,25,-60]],text:['Der Nebel ist weg','Zum ersten Mal siehst du den ganzen Erzberg'],takt(t){U.dunst.value=2.6*(1-sanft(.6,6.2,t))**2;U.gold.value=sanft(4.2,7,t)}}],
   ()=>stelle({rudi:[100.2,70.6,99,66],aurelius:[102.0,70.9,99,66],ben:[10.3,9.5,9.9,7.6],lea:[7.6,6.6,9.6,7.4]})))return;
  await film([
   {d:7.0,fov:56,p:[[-52.4,17.4,-87.4],[-53.4,17.5,-89.0]],z:[[-60.3,19.2,-102],[-60.0,20.6,-101]],text:['Tief im Berg','Die Goldader leuchtet, und jemand wacht auf'],tun:[[2.2,()=>{ax.sicht=true;ax.spiele('Soar');funken(V(-59.6,18.6,-100.4),1.8);Ton.spiel('catch')}]],
    takt(t){U.gold.value=.15+1.5*sanft(.4,2.6,t);if(t>2.2){const u=t-2.2;s(-59.4+1.9*sanft(.4,4.8,u),16.6+3.0*sanft(.2,4.4,u),-100.0+4.4*sanft(.4,4.8,u));ax.dreh=.62+.25*Math.sin(u*1.2);funkel(t)}}},
   {d:7.6,fov:54,p:[[16,26.5,40],[13,26.0,37]],z:[[-22,31,-44],[1.5,25.6,14]],text:['Aurix','Das goldene Stoffmon fliegt über seine Stadt'],tun:[[.1,()=>{spur=0;ax.spiele('Soar')}],[5.2,()=>ax.spiele('Coronation')]],
    takt(t){U.gold.value=1;const e=1-(1-klemm(t/6.4,0,1))**2.3;s(misch(-44,7.4,e)+7*Math.sin(e*3.1),misch(41,24.1,e)+.25*Math.sin(t*2.1),misch(-56,27.2,e),1.6);ax.dreh=misch(.55,.45,e);funkel(t,.16)}},
   {d:9.6,fov:56,p:[[0,11.5,18.2],[.7,12.5,21.6]],z:[[0,13.6,0],[0,15.6,-4]],text:['Bergmeister:in '+name,'Erzberg feiert dich'],tun:[[.2,()=>{Ton.spiel('fanfare');alle('Greet',G);feuerwerk(22);spur=0}],[1.4,()=>ax.spiele('Coronation')],[5.4,()=>alle('Greet',G)]],
    takt(t){s(2.2*Math.sin(t*.62+.4),16.2+.35*Math.sin(t*1.7)+1.4*(1-sanft(0,2.4,t)),5.0+1.2*Math.cos(t*.62+.4),1.8);ax.dreh=.35*Math.sin(t*.8);funkel(t,.5)}}],
   async()=>{
    for(const f of danach.splice(0))await f();ax.regie=true;ax.sicht=false;gross(2.7,400,70);if(W.zeit!=='nacht')await zeitSetzen('nacht',W.szene).catch(()=>{});   // ohne Netz bleibt es bei der Tageszeit, die Szene geht weiter
    danach.push(async()=>{gross(1,...klein);ax.regie=false;ax.neu=true;ax.spiele('Idle');if(W.zeit!==zeit0)await zeitSetzen(zeit0,W.szene).catch(()=>{})});
    h.pos.set(0,spiel.steh(0,12.6),12.6);h.dreh=Math.PI;spiel.S.gier=0;
    stelle(Object.fromEntries(G.map((id,i)=>{const a=(i%2?-1:1)*(.12+.235*(i>>1)),x=Math.sin(a)*5.9,z=11.4-Math.cos(a)*4.8;return[id,[x,z,0,13.6]]})));
   });
 },
};
// Szene zum Kapitel n (1 bis 5) zeigen; fertig() stellt danach den endgueltigen Zustand der Stadt her, noch waehrend das Bild dunkel ist
export async function kapitelSzene(n,name,fertig){
 try{await SZENE[n](name)}finally{await blende(async()=>{for(const f of danach.splice(0))await f();spiel.fahrt=null;W.kamera.fov=52;fertig();spiel.auge();B.neustart();await new Promise(r=>setTimeout(r,150))})}
}
