// Gondel der Fensterputzer vor der Spalte der Edelgase. Sie steht unten, bis das Periodensystem gerettet ist. Danach poliert Baron Wirrwarr dort eine Kachel nach der anderen; kommt der Forscher naeher, faehrt er zum Reden herunter
import * as T from 'three/webgpu';
import {W,klemm} from './welt.js';
import {stadt} from './stadt.js';
import {spiegel} from './spiegel.js';
import {geschichte} from './geschichte.js';
import {tafel} from './tafel.js';
import {spiel} from './spiel.js';
const REIHE=[2,10,18,36,54,86,118,86,54,36,18,10],HAND=1.35,PUTZEN=7;   // Edelgase der Reihe nach, erst hinunter, dann wieder hinauf; Hoehe der Hand ueber dem Boden der Gondel; Sekunden je Kachel
export const gondel={y:0,v:0,an:false,unten:true};let I,baron,heim,korb,seile,nr=0,uhr=0;
const D=new T.Matrix4(),teile=n=>['Stadt ','Schatten ','Spiegel Stadt '].map(v=>W.szene.getObjectByName(v+n)||spiegel.szene.getObjectByName(v+n)).filter(Boolean).map(m=>[m,m.matrix.clone()]);
const setze=l=>{for(const [m,B] of l){m.matrix.multiplyMatrices(D,B);m.matrixWorldNeedsUpdate=true}};
export function gondelBau(){I=stadt.info.gondel;korb=teile('gondel');seile=teile('gondelseil');baron=spiel.leute.find(f=>f.id==='wirrwarr');heim=[baron.pos.clone(),baron.grund]}
export function gondelTakt(dt,held,S){
 const g=gondel,an=geschichte.n>=5&&!spiel.szene;
 if(an!==g.an){g.an=an;uhr=0;if(an){baron.grund=baron.dreh=Math.PI}else{g.v=0;baron.grund=heim[1];if(!spiel.szene){baron.pos.copy(heim[0]);baron.dreh=heim[1]}}baron.spiele('Idle');baron.neu=true}
 const weit=Math.hypot(held.pos.x-I.x,held.pos.z-I.z),da=S.redet===baron||S.geh?.d?.f===baron||weit<(g.unten?20:16),z=REIHE[nr%REIHE.length]-1,ta=stadt.info.tafel,ziel=an&&!da?ta.y+ta.platz[z][1]-ta.mitte-HAND-I.y:0;
 if(da&&an&&!g.unten&&baron.ziel==='Greet')baron.spiele('Idle');g.unten=da;
 if(!an&&!g.y)return;
 const v=an?klemm((ziel-g.y)*1.5,da?-4.6:-.9,.9):-9;g.v+=(v-g.v)*(1-Math.exp(-dt*(da?5:2.2)));g.y=Math.max(0,g.y+g.v*dt);if(Math.abs(ziel-g.y)<.012&&Math.abs(g.v)<.05){g.y=ziel;g.v=0}
 if(an){                                                                                       // einen Schritt zurueck, damit der Stab nicht durch das Gelaender ragt
  baron.pos.set(I.x-Math.sin(baron.dreh)*.17,I.y+g.y,I.z-Math.cos(baron.dreh)*.17);if(!da){const fest=Math.abs(ziel-g.y)<.12;baron.spiele(fest?'Greet':'Idle');if(fest&&(uhr+=dt)>PUTZEN){uhr=0;nr++;tafel.glanz(z)}}}
 D.makeTranslation(0,g.y,0);setze(korb);const s=(I.oben-I.kopf-g.y)/(I.oben-I.kopf);D.makeScale(1,s,1).setPosition(0,I.oben*(1-s),0);setze(seile);
}
