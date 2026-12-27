// Kurze Szenen nach jedem Kapitel: Kamera, Licht und Ton zeigen, was sich in Glutheim veraendert hat. Tippen ueberspringt sie.
// Dazu kleine Ereignisse im Alltag der Stadt: weisse Blitze im Brennlabor (ab Kapitel 3), Knallgas an der Gaspruefstelle (ab Kapitel 4)
import * as T from 'three/webgpu';
import {W,U,klemm,sanft} from './welt.js';
import {spiel} from './spiel.js';
import {O,ort,blende} from './oberflaeche.js';
import {B} from './bild.js';
import {stadt,wechselSetzen} from './stadt.js';
import {knall,blitzLicht,feuerwerk,funken} from './effekte.js';
import {zeitSetzen} from './himmel.js';
import {Ton} from './ton.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),_z=V(0,0,0),f_=id=>spiel.dinge.find(d=>d.id===id).f;let ab=false,ruck=0;
// Eine Einstellung: d Sekunden, die Kamera faehrt von p[0] nach p[1] und schaut dabei von z[0] nach z[1]; text = [Titel, Zeile]; tun = [[Zeit, Funktion], …]; takt(t) laeuft jedes Bild
function einstellung(e){
 return new Promise(fertig=>{
  const p=e.p.map(q=>V(...q)),z=e.z.map(q=>V(...q)),offen=[...(e.tun||[])],k=W.kamera;let t=0;if(e.text)ort(e.text[1],e.d*1000-700,e.text[0]);
  const stell=()=>{const u=klemm(t/e.d,0,1),w=u*u*(3-2*u)*.6+u*.4,r=ruck*.05;k.position.lerpVectors(p[0],p[1]||p[0],w);_z.lerpVectors(z[0],z[1]||z[0],w);k.position.x+=Math.sin(W.t*71)*r;k.position.y+=Math.sin(W.t*83+1)*r;k.lookAt(_z)};
  k.fov=(e.fov||50)*(innerWidth<innerHeight?1.32:1);k.updateProjectionMatrix();stell();B.neustart();
  spiel.fahrt={ende(){ab=true},takt(dt){t+=dt;ruck*=Math.exp(-dt*5);while(!ab&&offen.length&&offen[0][0]<=t)offen.shift()[1]();if(!ab)e.takt?.(t);stell();if(ab||t>=e.d){spiel.fahrt.takt=()=>stell();fertig()}}};
 });
}
async function film(l,davor){
 ab=false;let erste;O.hud.classList.remove('an');const tipp=setTimeout(()=>{if(spiel.fahrt)O.tippen.classList.add('an')},2200);
 try{
  await blende(async()=>{await davor?.();erste=einstellung(l[0]);await new Promise(r=>setTimeout(r,200))});await erste;
  for(let i=1;i<l.length&&!ab;i++)await einstellung(l[i]);
 }finally{clearTimeout(tipp);O.tippen.classList.remove('an');O.ort.classList.remove('an')}
}
// ---------- Bausteine ----------
const labor=v=>{lb.t=W.t;lb.v=v;blitzLicht(V(17.4,13.4,-5),[.86,.95,1.15],1.5,58*v);Ton.zisch(0,.9,5200,.6,.05*v,2400)},lb={t:-9,v:0};       // Magnesium brennt im Labor: grelles weisses Licht in den Fenstern
let ballon=null;function steigen(v=1){                                                                                    // ein Ballon mit Knallgas steigt auf und knallt
 if(!ballon){const g=ballon=new T.Group(),m=new T.MeshStandardNodeMaterial({color:0xd8201a,roughness:.24}),b=new T.Mesh(new T.SphereGeometry(.27,22,16),m),s=new T.Mesh(new T.CylinderGeometry(.004,.004,1.1,4),new T.MeshStandardNodeMaterial({color:0xe8dcc0,roughness:.9}));b.scale.y=1.2;b.castShadow=true;s.position.y=-.86;g.add(b,s);W.szene.add(g)}
 Object.assign(ballon,{t:0,v,a:V(stadt.info.ballons[0][0]-.5,stadt.info.ballons[0][1]+1.6,stadt.info.ballons[0][2]+1.1)});ballon.visible=true;ballon.position.copy(ballon.a)}
let nB=20,nK=45;
export function szenenTakt(dt){
 {const x=W.t-lb.t;U.laborblitz.value=x<2.2?lb.v*Math.min(1,x*18)*Math.exp(-x*2.1)*(.82+.18*Math.sin(x*57)):0}
 if(ballon?.visible){const b=ballon,t=b.t+=dt;b.position.set(b.a.x-.35*Math.sin(t*.9)-t*.12,b.a.y+t*t*.22+t*.75,b.a.z+.25*Math.sin(t*1.3)+t*.1);b.rotation.z=Math.sin(t*2.1)*.12;if(t>2.7){b.visible=false;knall(b.position,1.5,[1,.42,.10],.75,150*b.v);Ton.knall(b.v);ruck=b.v*klemm(14/W.kamera.position.distanceTo(b.position),0,1.4)}}
 if(spiel.fahrt||W.raum||O.offen())return;const h=spiel.held.pos,k=stadt.info.kap;
 if(k>2&&W.t>nB){nB=W.t+16+Math.random()*24;if(Math.hypot(h.x-18,h.z+5)<65)labor(.75)}
 if(k>3&&W.t>nK){nK=W.t+55+Math.random()*60;if(Math.hypot(h.x-63,h.z+17)<48)steigen(.6)}
}
// ---------- Die fuenf Szenen ----------
const alle=(n,l)=>l.forEach(id=>f_(id).spiele(n));
const SZENE={
 1:()=>film([
  {d:5.6,fov:50,p:[[72.0,29.3,-63.6],[69.8,29.0,-65.2]],z:[[60.8,31.2,-73],[61.0,31.5,-73.2]],text:['Wetterstation','Windrad und Messgeräte laufen wieder'],tun:[[.9,()=>Ton.probe('knarren',{v:.5})],[2.2,()=>Ton.probe('knarren',{v:.35,k:1.2})]],takt(t){U.k1.value=sanft(.9,3.4,t)}},
  {d:4.4,fov:50,p:[[72,41,-93],[68.5,39.4,-91]],z:[[30,14,-25],[28,14,-25]],takt(){U.k1.value=1}}]),
 2:()=>film([
  {d:4.6,fov:52,p:[[-9.4,11.9,1.8],[-10.8,11.9,.2]],z:[[-20,13.7,-6.2],[-20,13.6,-6.4]],text:['Apotheke und Brennlabor','Beide sind wieder geöffnet'],tun:[[.9,()=>{wechselSetzen('k2',true);Ton.probe('tuer',{v:.5})}]],takt(t){U.k2.value=t<.9?0:t<1.5?(Math.sin(t*47)>-.2?.8:.1):1}},
  {d:5.8,fov:52,p:[[6.4,11.9,3.2],[7.8,11.9,1.6]],z:[[20,14.3,-5],[20,14.1,-5]],tun:[[.8,()=>labor(1)],[2.5,()=>labor(.8)],[3.9,()=>labor(1.1)]],takt(){U.k2.value=1}}]),
 3:()=>film([
  {d:4.0,fov:52,p:[[56.6,13.5,-8.0],[58.4,13.4,-9.4]],z:[[64.4,14.5,-19],[64.2,14.4,-19]],text:['Gasprüfstelle','Ballone und Glasröhren sind gefüllt'],tun:[[.9,()=>{wechselSetzen('k3',true);for(const b of stadt.ballons)b.visible=true;Ton.spiel('spark')}]]},
  {d:6.4,fov:54,p:[[58.8,12.9,-10.8],[58.2,12.9,-10.2]],z:[[63,14.4,-18],[62.0,18.0,-16.6]],tun:[[.3,()=>steigen(1)],[3.1,()=>ort('Wasserstoff und Sauerstoff reagieren mit lautem Knall',3000,'Knallgas!')]]}]),
 4:()=>film([
  {d:6.6,fov:46,p:[[6.9,11.75,14.4],[7.9,11.75,13.2]],z:[[13.4,12.3,11.0],[13.4,12.2,11.0]],text:['Die Schauwaage','Verbrannte Eisenwolle ist schwerer'],
   tun:[[.7,()=>{const w=stadt.info.schauwaage;knall(V(w[0],w[1]-1.35,w[2]+1.72),.6,[1,.45,.10],1.3,30);funken(V(w[0],w[1]-1.35,w[2]+1.72),.7);Ton.probe('zuenden',{v:.7})}],[1.3,()=>{stadt.waage.verbrannt=true}],[1.9,()=>{stadt.waage.soll=.19;Ton.probe('knarren',{v:.6,k:.8})}]]},
  {d:5.0,fov:44,p:[[1.0,11.75,22.6],[1.7,11.7,22.3]],z:[[4.9,11.5,21.3],[4.9,11.42,21.3]],text:['Dr. Phlogos Plakate','Die Waage lügt nicht'],tun:[[.8,()=>Ton.probe('prasseln',{v:.5})]],takt(t){U.plakat.value=sanft(.8,3.9,t)}}]),
 5:async name=>{
  const G=['feo','tr_g1','fred','oskar','lu','elementa','gustav','dalia','wanda','tim','mia','phlogo'],alt=G.map(id=>{const f=f_(id);return[f,f.pos.clone(),f.dreh]}),ox=f_('oxygenia'),h=spiel.held;
  try{
   await film([
    {d:5.2,fov:46,p:[[-13.5,12.1,17.1],[-12.5,11.9,16.2]],z:[[-9,11.15,12.5],[-9,11.1,12.5]],text:['Der Marktbrunnen','Das Wasserwerk pumpt wieder frisches Wasser'],tun:[[.7,()=>Ton.probe('giessen',{v:.7})]],takt(t){U.brunnen.value=sanft(.7,3.6,t)}},
    {d:6.4,fov:50,p:[[-6.8,11.8,15.6],[-5.4,11.9,14.6]],z:[[0,12.7,3.8],[0,13.0,3.8]],text:['Die große Feuerschale','Die Feuerwehr feiert mit dir'],
     tun:[[1.0,()=>{const s=stadt.info.schale;wechselSetzen('k5',true);knall(V(s[0],s[1]+1,s[2]),2.6,[1,.42,.08],1.2,240);Ton.probe('zuenden',{v:1});Ton.zisch(0,1.4,160,.8,.30,60,'lowpass')}],[1.9,()=>alle('Greet',G)]],takt(t){U.schale.value=t<1?0:sanft(1,2,t)*(1+.35*Math.exp(-(t-1)*1.4))}},
    {d:9.4,fov:54,p:[[-1.8,11.6,16.6],[1.6,11.8,15.4]],z:[[0,12.8,4],[0,14.9,6]],text:['Oxygenia','Aus der Flamme steigt ein legendäres Stoffmon auf'],
     tun:[[.7,()=>{ox.sicht=true;ox.spiele('Soar');funken(V(0,13.2,4),1.6);Ton.spiel('catch')}],[4.6,()=>{ox.spiele('Aurora');feuerwerk(45);funken(V(0,15.4,5),2)}]],takt(t){U.schale.value=1+.15*Math.sin(t*3);ox.pos.set(.8*Math.sin(t*.8),11.84+3.1*sanft(.7,4.4,t)+.12*Math.sin(t*2),4+4.6*sanft(3.4,7.2,t));ox.dreh=Math.sin(t*.5)*.6;if(t>.7)blitzLicht(ox.pos,[.75,.88,1.1],1,16)}},
    {d:7.4,fov:56,p:[[1.3,11.7,20.6],[.5,12.9,23.6]],z:[[0,16.2,0],[0,17.6,0]],text:['Brandmeister:in '+name,'Glutheim feiert dich'],tun:[[.2,()=>Ton.spiel('fanfare')]],takt(t){ox.pos.set(2.4*Math.sin(t*.7+.6),14.94+.3*Math.sin(t*1.7),7+1.6*Math.cos(t*.7+.6));ox.dreh=t*.7;blitzLicht(ox.pos,[.75,.88,1.1],1,16)}}],
   async()=>{
    if(W.zeit!=='nacht')await zeitSetzen('nacht',W.szene);ox.regie=true;ox.sicht=false;h.pos.set(0,spiel.steh(0,11.2),11.2);h.dreh=Math.PI;spiel.S.gier=0;
    G.forEach((id,i)=>{const f=f_(id),a=(i%2?-1:1)*(.78+.27*(i>>1)),x=Math.sin(a)*5.2,z=4+Math.cos(a)*5.2;f.pos.set(x,spiel.steh(x,z),z);f.dreh=Math.atan2(-x*.4,9-z*.6);f.schaut={x:-x*.3,z:13};f.neu=true});
   });
  }finally{for(const [f,p,d] of alt){f.pos.copy(p);f.dreh=d;f.schaut=null;f.neu=true;f.spiele('Idle')}ox.regie=false;ox.neu=true;ox.spiele('Idle')}
 },
};
// Szene zum Kapitel n (1 bis 5) zeigen; fertig() stellt danach den endgueltigen Zustand der Stadt her, noch waehrend das Bild dunkel ist
export async function kapitelSzene(n,name,fertig){
 try{await SZENE[n](name)}finally{await blende(async()=>{spiel.fahrt=null;W.kamera.fov=52;fertig();spiel.auge();B.neustart();await new Promise(r=>setTimeout(r,150))})}
}
