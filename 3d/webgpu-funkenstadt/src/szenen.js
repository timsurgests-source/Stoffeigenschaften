// Kurze Szenen: Was sich in der Stadt nach einem geschafften Kapitel aendert, und das Finale mit dem Ewigen Licht
import * as T from 'three/webgpu';
import {W,GLUT} from './welt.js';
import {frei,steh} from './karte.js';
import {blende,rede,warte,O} from './oberflaeche.js';
import {spiel,schau} from './spiel.js';
import {mon} from './stoffmon.js';
import {stadtSetzen} from './geschichte.js';
import {zeitSetzen} from './himmel.js';
import {funken,feuerwerk,lichtbahn} from './effekte.js';
import {Ton} from './ton.js';
const V=a=>new T.Vector3(...a);
const BILD={ // Ort der Funken; Einstellungen: von [Ort, Blickpunkt] nach [Ort, Blickpunkt], Sekunden, Winkel, Text
 1:[[-45.5,5,-25],[[[-31.8,6.7,-13.2],[-45.5,5.0,-25]],[[-35.6,5.9,-17.4],[-46.5,4.7,-25.5]],9,52,'In der Bäckerei brennt der Holzofen wieder. Rauch steigt aus dem Schornstein, und es duftet nach frischem Brot.']],
 2:[[-50,5,14.5],[[[-38.2,5.6,20.6],[-53,4.2,14.2]],[[-43.2,5.0,17.6],[-54.4,3.9,13.9]],9,48,'In der Schmiede glüht die Esse. Der Maschinenhammer schlägt wieder, und die Funken fliegen.']],
 3:[[21,7.5,1.5],[[[13,9.4,5],[84,8.6,-5]],[[26,7.2,.5],[96,8.6,-6]],10,58,'Volta schaltet den Strom ein. Straßenlampen, Leuchtschilder und Fabriken gehen an, und am Horizont dampft das Kraftwerk.']],
 4:[[40,8,40],[[[30,5.0,27],[84,17,50]],[[34.5,5.4,31],[84,19,50]],10,66,'Flora hat das Feuerwerk vorbereitet. Über dem Testfeld steigen die ersten Raketen auf.'],[[[3,4.7,-14],[62,17,36]],[[7,5.4,-11],[66,17,36]],10,66,'Und über dem Marktplatz leuchten jetzt die Lichterketten.']]
};
// Schnitt auf den ersten Ort, dann langsam weiter zum zweiten. Gibt eine Funktion zurueck, die die Fahrt beendet
function fahrt([p0,z0],[p1,z1],sek,fov,mitHeld){
 const a=V(p0),b=V(p1),c=V(z0),d=V(z1),k={p:a.clone(),z:c.clone(),fov,ohneHeld:!mitHeld};let t=0;schau(k,true);
 const f=dt=>{t=Math.min(1,t+dt/sek);const w=t*t*(3-2*t);k.p.lerpVectors(a,b,w);k.z.lerpVectors(c,d,w)};W.takt.push(f);return()=>{const i=W.takt.indexOf(f);if(i>=0)W.takt.splice(i,1)};
}
export async function kapitelSzene(k){
 const [f,...bilder]=BILD[k];let halt;spiel.szene=true;O.hud.classList.remove('an');
 try{for(const [i,[von,nach,sek,fov,text]] of bilder.entries()){
  await blende(async()=>{halt?.();halt=fahrt(von,nach,sek,fov);await warte(350)});await warte(700);
  if(!i){stadtSetzen(k,true);Ton.spiel(k===3?'strom':'win');funken(V(f),1.6);if(k===4)feuerwerk(24,'feld',.8);await warte(1300)}
  await rede('Funkenstadt',[text])}}
 finally{await blende(async()=>{halt?.();schau(null,true);await warte(200)});spiel.szene=false;O.hud.classList.add('an')}
}
// ---------- Finale ----------
const TURM=[0,1],HELD=[.6,21.2],LICHT=[0,9.8];                                                        // Funkenturm, Platz des Forschers, Platz von Energeon vor den Stufen
const PLATZ=[[-9,17.5],[-7.2,19.2],[-5.4,17.7],[-4.4,20.8],[-8.8,21.8],[-6.2,23.2],[-11,19.6],[-2.6,18.4],[4.4,18.6],[6.2,20.3],[7.9,18],[5,22.8],[9.3,20.8],[7.8,23.2],[10.9,18.6],[2.9,17]];
const freierOrt=([x,z])=>{for(let r=0;r<3;r+=.4)for(let w=0;w<6.28;w+=.8){const a=x+Math.sin(w)*r,b=z+Math.cos(w)*r;if(frei(a,b))return[a,b]}return[x,z]};
function versammeln(){                                                                                // alle Leute im Halbkreis vor den Turm stellen; Rueckgabe stellt sie wieder zurueck
 const alle=[...spiel.leute,spiel.held],alt=alle.map(f=>[f.pos.clone(),f.dreh,f.hub]),turm=V([TURM[0],8,TURM[1]]);
 alle.forEach((f,i)=>{const [x,z]=freierOrt(f===spiel.held?HELD:PLATZ[i%PLATZ.length]);f.pos.set(x,steh(x,z),z);f.dreh=Math.atan2(TURM[0]-x,TURM[1]-z);f.schaut=turm;f.neu=true});
 return()=>alle.forEach((f,i)=>{f.pos.copy(alt[i][0]);f.dreh=alt[i][1];f.hub=alt[i][2];f.schaut=null;f.spiele('Idle');f.neu=true});
}
export async function finale(){
 spiel.szene=true;O.hud.classList.remove('an');const vor=W.zeit,turm=()=>stadtSetzen(5,true),e=mon.liste.find(m=>m.sp==='energeon')?.f,eAlt=e&&[e.pos.clone(),e.sicht,e.dreh],glut=GLUT[2].p.value.clone();let halt,zurueck,jubel=0;
 const huepf=dt=>{if(jubel)spiel.leute.forEach((f,i)=>{f.hub=Math.max(0,Math.sin(W.t*(5.2+i%4*.35)+i*1.7))*.16})};W.takt.push(huepf);
 try{
  // 1. Alle stehen vor dem dunklen Turm, dann erwacht er
  await blende(async()=>{await zeitSetzen('nacht',W.szene);stadtSetzen(4);zurueck=versammeln();halt=fahrt([[-1,3.95,29.5],[0,9,1]],[[-.4,4.3,26.8],[0,10,1]],12,72,1);await warte(400)});
  await warte(1500);turm();Ton.spiel('strom');jubel=1;for(const f of spiel.leute)f.spiele('Greet');await warte(2200);await rede('Funkenstadt',['Der Funkenturm erwacht. Blitze springen über, und hoch oben brennt das Ewige Licht!']);
  // 2. Ein Lichtball loest sich aus der Kugel, gleitet herab und wird zu Energeon
  const [x,z]=LICHT,y=steh(x,z),ort=V([x,y+.6,z]);
  await blende(async()=>{halt();{const [a,b]=freierOrt([-2.3,11.4]),h=spiel.held;h.pos.set(a,steh(a,b),b);h.dreh=Math.atan2(x-a,z-b);h.schaut=ort;h.neu=true}halt=fahrt([[-1.5,4.1,16.6],[0,8.4,8]],[[-.9,3.95,13.6],[.15,2.5,9.6]],3.6,50,1);await warte(300)});
  lichtbahn(ort);await warte(2500);if(e){e.pos.set(x,y,z);e.dreh=Math.atan2(-.9,3.8);e.sicht=true;e.neu=true;e.spiele('Greet');GLUT[2].p.value.set(x-.8,y+2.3,z+1.9)}funken(ort,1.8);Ton.spiel('catch');await warte(1100);
  await rede('Funkenstadt',['Aus dem Licht tritt Energeon hervor. Es gehört jetzt zu deinem Team.']);
  // 3. Blick ueber die ganze Stadt mit grossem Feuerwerk
  await blende(async()=>{halt();halt=fahrt([[-42,16,22],[0,12,0]],[[-54,24,11],[4,9,-2]],16,56,1);feuerwerk(60,'',.42);await warte(500)});
  await warte(900);await rede('Funkenstadt',['Die ganze Stadt feiert: Stoffe verändern sich, Energie wird umgewandelt, und das Leben geht weiter.']);
 }finally{
  await blende(async()=>{feuerwerk(0);halt?.();zurueck?.();if(e){e.pos.copy(eAlt[0]);e.sicht=eAlt[1];e.dreh=eAlt[2];e.spiele('Idle');e.neu=true}GLUT[2].p.value.copy(glut);await zeitSetzen(vor,W.szene);schau(null,true);await warte(250)});
  W.takt.splice(W.takt.indexOf(huepf),1);spiel.szene=false;O.hud.classList.add('an');
 }
}
