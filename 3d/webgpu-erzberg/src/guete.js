// Grafikstufen: Aufloesung, Gras, Sichtweiten. "Automatisch" misst die Bildzeit und waehlt selbst
import {W,U} from './welt.js';
import {B} from './bild.js';
import {gras} from './gras.js';
import {baum} from './baeume.js';
import {pfuetzen} from './pfuetzen.js';
import {weit} from './netze.js';
import {O,tafel,tafelZu} from './oberflaeche.js';
export const STUFEN=[
 {n:'Flüssig',t:'spart am meisten Kraft',px:1,s:.62,gras:.35,baum:20,pf:28,st:2,weit:60,grob:.6},
 {n:'Schön',t:'guter Mittelweg',px:1.3,s:.60,gras:.6,baum:28,pf:45,st:2,weit:85,grob:.8},
 {n:'Sehr schön',t:'für neue iPads',px:1.6,s:.62,gras:.85,baum:36,pf:70,st:1,weit:115,grob:1},
 {n:'Ultra',t:'volle Pracht',px:2,s:.70,gras:1,baum:48,pf:90,st:1,weit:160,grob:1.6},
];
export const guete={stufe:1,auto:true,fps:0,mess:false,grenze:3};
export function gueteSetzen(i){
 const q=STUFEN[i];guete.stufe=i;W.R.setPixelRatio(Math.min(devicePixelRatio||1,q.px));W.R.setSize(innerWidth,innerHeight);B.pass.setResolutionScale(+W.q.get('s')||q.s);
 gras.dichte.value=q.gras;baum.nah=q.baum;pfuetzen.weit.value=q.pf;U.weit.value=q.weit;weit.mal=q.grob;W.schattenTakt=q.st;W.stufe=q.s;ruhe=1.5;
}
let sum=0,n=0,lahm=0,flott=0,ruhe=4,anz=0;
export function gueteTakt(ms){
 sum+=ms;n++;anz+=ms;if(anz>500){guete.fps=Math.round(1000*n/sum);if(guete.mess)O.mess.textContent=`${guete.fps} Bilder/s · ${STUFEN[guete.stufe].n}${guete.auto?' (auto)':''}`;const m=sum/n;sum=n=anz=0;
  if(!guete.auto||document.hidden)return;if(ruhe>0){ruhe-=.5;return}
  if(m>21.5){flott=0;if(++lahm>=4&&guete.stufe>0){guete.grenze=guete.stufe-1;lahm=0;gueteSetzen(guete.stufe-1)}}else{lahm=0;if(m<17.6&&guete.stufe<guete.grenze&&++flott>=16){flott=0;gueteSetzen(guete.stufe+1)}}}
}
export function gueteTafel(){
 const t=tafel(`<h2 class="titelschrift">Grafik</h2><div>Automatisch sucht die beste Stufe für dein Gerät.</div><div class="reihe" style="grid-template-columns:1fr"><button data-i="-1">Automatisch<small>jetzt: ${STUFEN[guete.stufe].n}</small></button></div><div class="reihe">${STUFEN.map((q,i)=>`<button data-i="${i}">${q.n}<small>${q.t}</small></button>`).join('')}</div><div class="reihe" style="grid-template-columns:1fr"><button data-m="1">Bilder pro Sekunde anzeigen</button></div><small style="display:block;margin:.6em 0 1em">${W.R.domElement.width} × ${W.R.domElement.height} Punkte · ${Math.round(W.R.info.memory.total/1048576)} MB Grafikspeicher · ${W.fehler.length} Fehler</small><button class="voll">Fertig</button>`);
 const mal=()=>t.querySelectorAll('[data-i]').forEach(b=>b.classList.toggle('an',+b.dataset.i===(guete.auto?-1:guete.stufe)));mal();const m=t.querySelector('[data-m]');m.classList.toggle('an',guete.mess);
 t.querySelectorAll('[data-i]').forEach(b=>b.onclick=()=>{const i=+b.dataset.i;guete.auto=i<0;if(i>=0)gueteSetzen(i);else{guete.grenze=3;lahm=flott=0}mal()});m.onclick=()=>{guete.mess=!guete.mess;O.mess.hidden=!guete.mess;m.classList.toggle('an',guete.mess)};t.querySelector('.voll').onclick=tafelZu;
}
