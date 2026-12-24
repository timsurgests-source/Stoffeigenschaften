// Kurze Szenen: Was sich in der Stadt nach einem geschafften Kapitel aendert, und das Finale mit dem Ewigen Licht
import * as T from 'three/webgpu';
import {W} from './welt.js';
import {blende,rede,warte,O} from './oberflaeche.js';
import {spiel,schau} from './spiel.js';
import {stadtSetzen} from './geschichte.js';
import {zeitSetzen} from './himmel.js';
import {funken,feuerwerk,effekte} from './effekte.js';
import {Ton} from './ton.js';
const V=(x,y,z)=>new T.Vector3(x,y,z);
const BILD={ // Kamera, Blickpunkt, Ort der Funken, Text
 1:[V(-33.5,6.2,-15.5),V(-46,5.2,-25.5),V(-45.5,5,-25),['In der Bäckerei brennt der Holzofen wieder. Rauch steigt aus dem Schornstein, und es duftet nach frischem Brot.']],
 2:[V(-33.5,5.6,21),V(-47,4.6,14),V(-46,5,14.5),['In der Schmiede glüht die Esse. Ferda schlägt den Hammer, und die Funken fliegen.']],
 3:[V(38,13,24),V(8,6,-8),V(20,8,-2),['Volta schaltet den Strom ein. Straßenlampen, Leuchtschilder und Fabriken gehen an, und am Horizont dampft das Kraftwerk.']],
 4:[V(56,6.5,30),V(84,16,58),V(70,5,51),['Flora hat das Feuerwerk vorbereitet. Lichterketten leuchten über den Straßen, und über dem Testfeld steigen die ersten Raketen auf.']]
};
export async function kapitelSzene(k){
 const [p,z,f,text]=BILD[k];spiel.szene=true;O.hud.classList.remove('an');
 try{await blende(async()=>{schau({p,z,fov:52,ohneHeld:1},true);await warte(350)});await warte(700);stadtSetzen(k,true);Ton.spiel(k===3?'strom':'win');funken(f,1.6);if(k===4)feuerwerk(9,'feld',.9);await warte(1300);await rede('Funkenstadt',text)}
 finally{await blende(async()=>{schau(null,true);await warte(200)});spiel.szene=false;O.hud.classList.add('an')}
}
export async function finale(){
 spiel.szene=true;O.hud.classList.remove('an');const vor=W.zeit;
 try{
  await blende(async()=>{await zeitSetzen('nacht',W.szene);stadtSetzen(4);schau({p:V(21,5.2,25),z:V(0,14,1),fov:58,ohneHeld:1},true);await warte(400)});await warte(900);stadtSetzen(5,true);Ton.spiel('strom');await warte(2600);feuerwerk(60,'',.55);
  await rede('Funkenstadt',['Der Funkenturm erwacht. Blitze springen über, und hoch oben brennt das Ewige Licht!','Aus dem Licht tritt Energeon hervor. Es gehört jetzt zu deinem Team.','Die ganze Stadt feiert: Stoffe verändern sich, Energie wird umgewandelt, und das Leben geht weiter.']);
 }finally{await blende(async()=>{feuerwerk(0);await zeitSetzen(vor,W.szene);schau(null,true);await warte(250)});spiel.szene=false;O.hud.classList.add('an')}
}
