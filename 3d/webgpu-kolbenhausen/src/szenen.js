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
import {betrieb} from './betrieb.js';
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
export function szenenTakt(dt){}
// Leute fuer eine Szene umstellen: {id:[x,z, schaut nach x, z]}. Danach stehen alle wieder an ihrem Platz
function stelle(orte){
 for(const id in orte){const f=f_(id),[x,z,a,b]=orte[id],p=f.pos.clone(),d=f.dreh;f.pos.set(x,spiel.steh(x,z),z);f.dreh=Math.atan2(a-x,b-z);f.schaut={x:a,z:b};f.neu=true;danach.push(()=>{f.pos.copy(p);f.dreh=d;f.schaut=null;f.neu=true;f.spiele('Idle')})}
}
const alle=(n,l)=>l.forEach(id=>f_(id).spiele(n));
const dazu=g=>{W.szene.add(g);danach.push(()=>W.szene.remove(g));return g};
const SZENE={};
// Szene zum Kapitel n (1 bis 5) zeigen; fertig() stellt danach den endgueltigen Zustand der Stadt her, noch waehrend das Bild dunkel ist
export async function kapitelSzene(n,name,fertig){
 try{await SZENE[n](name)}finally{await blende(async()=>{for(const f of danach.splice(0))await f();spiel.fahrt=null;W.kamera.fov=52;fertig();spiel.auge();B.neustart();await new Promise(r=>setTimeout(r,150))})}
}
