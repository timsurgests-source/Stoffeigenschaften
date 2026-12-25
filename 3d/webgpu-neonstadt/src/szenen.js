// Kurze Szenen: Was sich in der Stadt nach einem geschafften Kapitel aendert, und das Finale, in dem Periodix aus der grossen Tafel steigt
import * as T from 'three/webgpu';
import {W,U,GLUT} from './welt.js';
import {frei,steh} from './karte.js';
import {blende,rede,warte,O} from './oberflaeche.js';
import {spiel,schau} from './spiel.js';
import {mon} from './stoffmon.js';
import {stadtSetzen} from './geschichte.js';
import {tafel} from './tafel.js';
import {zeitSetzen} from './himmel.js';
import {funken,feuerwerk,lichtbahn} from './effekte.js';
import {Ton} from './ton.js';
const V=a=>new T.Vector3(...a);
const BILD={ // je Kapitel: Einstellungen von [Ort, Blickpunkt] nach [Ort, Blickpunkt], Sekunden, Winkel, Text, Wartezeit vor dem Text (ms)
 1:[[[[-1,5.3,95],[0,10,40]],[[-1,5.6,84],[0,11,30]],9,58,'In der Lichterstraße gehen die Natriumlaternen an. Natriumdampf leuchtet orange-gelb.',4200],
  [[[12.5,5.2,-1.5],[23.4,4.9,-10]],[[9,5.6,3],[2,12.5,-24]],11,56,'Vor dem Elementlabor brennen drei Flammenschalen: Lithium karminrot, Natrium gelb-orange, Kalium violett. Auf der Tafel leuchtet jetzt die Spalte der Alkalimetalle.',1500]],
 2:[[[[7,5.2,11],[-26,10,-10]],[[4,6.6,7],[9,13,-24]],12,60,'Am Leuchtwerk strahlen die großen Röhren, jedes Edelgas in seiner Farbe. Auf der Tafel leuchten die Spalten der Halogene und der Edelgase.',1800],
  [[[-41,5.4,3.4],[-98,11,-1]],[[-51,6.2,3],[-98,12,-1]],10,52,'Auch die Saline und der weiße Salzberg sind wieder beleuchtet. Das Salz darin ist Natriumchlorid, unser Kochsalz.',900],
  [[[-24.6,6.2,40.5],[-44,4,57]],[[-28,7.4,46],[-45,4,57]],10,60,'Im Schwimmbad schimmert das Wasser. Ein wenig Chlor tötet darin die Keime ab.',900]],
 3:[[[[-9,4.9,13],[0,12,-24]],[[6,6.2,8],[0,13,-24]],13,64,'Die Kacheln sind an ihren richtigen Platz geflogen. Die Tafel hängt gerade, und jede Spalte ist eine Elementfamilie.',8800]],
 4:[[[[38,5,3.4],[83,19,3]],[[50,5.8,3.2],[83,26,3]],11,60,'Über der Atomschmiede leuchtet ein riesiges Atommodell. In der Mitte sitzt der Kern, auf den Ringen laufen die Elektronen.',3600],
  [[[61,5.4,-19],[62,8.5,-38]],[[62.5,5,-26],[62,8,-38]],9,58,'Im Kernlabor blitzt der Leuchtschirm. Jeder Blitz ist ein Teilchen, das auf den Schirm trifft.',900]]
};
// Schnitt auf den ersten Ort, dann langsam weiter zum zweiten. Gibt eine Funktion zurueck, die die Fahrt beendet
function fahrt([p0,z0],[p1,z1],sek,fov,mitHeld){
 const a=V(p0),b=V(p1),c=V(z0),d=V(z1),k={p:a.clone(),z:c.clone(),fov,ohneHeld:!mitHeld};let t=0;schau(k,true);
 const f=dt=>{t=Math.min(1,t+dt/sek);const w=t*t*(3-2*t);k.p.lerpVectors(a,b,w);k.z.lerpVectors(c,d,w)};W.takt.push(f);return()=>{const i=W.takt.indexOf(f);if(i>=0)W.takt.splice(i,1)};
}
export async function kapitelSzene(k){
 let halt;spiel.szene=true;O.hud.classList.remove('an');
 try{for(const [i,[von,nach,sek,fov,text,ruhe]] of BILD[k].entries()){
  await blende(async()=>{halt?.();halt=fahrt(von,nach,sek,fov);await warte(350)});await warte(i?500:900);
  if(!i){stadtSetzen(k,true);Ton.spiel(k===4?'win':'strom')}
  await warte(ruhe);await rede('Neonstadt',[text])}}
 finally{await blende(async()=>{halt?.();schau(null,true);await warte(200)});spiel.szene=false;O.hud.classList.add('an')}
}
// ---------- Finale ----------
const MITTE=[0,-24],HELD=[.8,-3.4],LICHT=[-3.4,-6.7];                                                    // grosse Tafel, Platz des Forschers, Platz von Periodix am Rand des Spiegelbeckens
const PLATZ=[[-9,-6.6],[-7.2,-4.6],[-5.2,-6.3],[-4.2,-3.2],[-8.6,-2],[-6.2,-.6],[-11,-4.2],[-2.4,-5.6],[4.4,-5.4],[6.2,-3.6],[7.9,-6],[5,-1.2],[9.3,-3.2],[7.8,-.8],[10.9,-5.4],[2.9,-7]];
const freierOrt=([x,z])=>{for(let r=0;r<3;r+=.4)for(let w=0;w<6.28;w+=.8){const a=x+Math.sin(w)*r,b=z+Math.cos(w)*r;if(frei(a,b))return[a,b]}return[x,z]};
function versammeln(){                                                                                // alle Leute im Halbkreis vor die Tafel stellen; Rueckgabe stellt sie wieder zurueck
 const alle=[...spiel.leute,spiel.held],alt=alle.map(f=>[f.pos.clone(),f.dreh,f.hub]),hin=V([MITTE[0],9,MITTE[1]]);
 alle.forEach((f,i)=>{const [x,z]=freierOrt(f===spiel.held?HELD:PLATZ[i%PLATZ.length]);f.pos.set(x,steh(x,z),z);f.dreh=Math.atan2(MITTE[0]-x,MITTE[1]-z);f.schaut=hin;f.neu=true});
 return()=>alle.forEach((f,i)=>{f.pos.copy(alt[i][0]);f.dreh=alt[i][1];f.hub=alt[i][2];f.schaut=null;f.spiele('Idle');f.neu=true});
}
export async function finale(){
 spiel.szene=true;O.hud.classList.remove('an');const vorher=W.zeit,e=mon.liste.find(m=>m.sp==='periodix')?.f,eAlt=e&&[e.pos.clone(),e.sicht,e.dreh],L=GLUT[1];let halt,zurueck,jubel=0;
 const huepf=()=>{if(jubel)spiel.leute.forEach((f,i)=>{f.hub=Math.max(0,Math.sin(W.t*(5.2+i%4*.35)+i*1.7))*.16})};W.takt.push(huepf);
 try{
  // 1. Alle stehen vor der Tafel. Eine Lichtwelle laeuft darueber, dann leuchten die Haeuser auf
  await blende(async()=>{await zeitSetzen('nacht',W.szene);stadtSetzen(4);zurueck=versammeln();halt=fahrt([[-1.2,4.1,8.5],[0,10.4,-24]],[[-.4,4.5,5.6],[0,11.4,-24]],12,68,1);await warte(400)});
  await warte(1400);tafel.puls=W.t;Ton.spiel('strom');jubel=1;for(const f of spiel.leute)f.spiele('Greet');await warte(1500);stadtSetzen(5,true);await warte(1700);await rede('Neonstadt',['Die große Tafel strahlt. Jetzt gehen Haus für Haus die Lichter an: Wasserstoff, Helium, Lithium …']);
  // 2. Von oben: die Haeuser in der Reihenfolge des Periodensystems
  await blende(async()=>{halt();halt=fahrt([[-16,17,42],[2,12,-20]],[[17,38,58],[-2,9,-22]],15,62,1);await warte(300)});
  await warte(2600);await rede('Neonstadt',['Jedes Haus ist ein Element. Sie leuchten in der Reihenfolge des Periodensystems auf.']);
  // 3. Ein Lichtball loest sich aus der Tafel, gleitet herab und wird zu Periodix
  const [x,z]=LICHT,y=steh(x,z),ort=V([x,y+.6,z]);
  await blende(async()=>{halt();{const [a,b]=freierOrt([-5.3,-4.4]),h=spiel.held;h.pos.set(a,steh(a,b),b);h.dreh=Math.atan2(x-a,z-b);h.schaut=ort;h.neu=true}halt=fahrt([[-1.2,4.3,1.6],[-1.8,9.5,-20]],[[-1.7,4.05,-2.5],[-3.5,3.8,-7.6]],3.6,52,1);await warte(300)});
  lichtbahn(ort);await warte(2500);if(e){e.pos.set(x,y,z);e.dreh=Math.atan2(1.6,4);e.sicht=true;e.neu=true;e.spiele('Greet');L.p.value.set(x+.9,y+2.2,z+1.8);L.e.value.set(0,0,99,9);L.f.value.setRGB(34,26,18).multiplyScalar(U.fensterHell.value)}funken(ort,1.8);Ton.spiel('catch');await warte(1100);
  await rede('Neonstadt',['Aus der Tafel steigt Periodix. Es gehört jetzt zu deinem Team.']);
  // 4. Blick ueber die ganze Stadt mit grossem Feuerwerk
  await blende(async()=>{halt();tafel.puls=W.t;halt=fahrt([[24,20,70],[-2,14,-14]],[[40,33,86],[-6,12,-14]],16,58,1);feuerwerk(60,'platz',.42);await warte(500)});
  await warte(900);await rede('Neonstadt',['Neonstadt leuchtet wieder – und das Periodensystem hängt richtig!']);
 }finally{
  await blende(async()=>{feuerwerk(0);halt?.();zurueck?.();if(e){e.pos.copy(eAlt[0]);e.sicht=eAlt[1];e.dreh=eAlt[2];e.spiele('Idle');e.neu=true}L.f.value.setRGB(0,0,0);L.p.value.set(0,-99,0);await zeitSetzen(vorher,W.szene);schau(null,true);await warte(250)});
  W.takt.splice(W.takt.indexOf(huepf),1);spiel.szene=false;O.hud.classList.add('an');
 }
}
