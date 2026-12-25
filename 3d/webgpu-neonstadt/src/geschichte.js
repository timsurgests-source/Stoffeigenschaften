// Was sich in Neonstadt mit jedem geschafften Kapitel aendert: 1 Natriumlaternen, Flammenschalen, Spalte der Alkalimetalle · 2 grosse Reklamen, Saline, Salzberg, Schwimmbad, Halogene und Edelgase · 3 die Tafel haengt richtig · 4 Atommodell, Leuchtschirm im Kernlabor · 5 Haus fuer Haus in der Reihenfolge des Periodensystems
import {W,U,GLUT,klemm} from './welt.js';
import {ZEITEN,KREIS,WELLE,HAUS,BLITZ} from './licht.js';
import {wechselSetzen} from './stadt.js';
import {effekte,feuerwerk} from './effekte.js';
export const geschichte={n:-1,lauf:0,fest:false};        // n = geschaffte Kapitel; lauf = Sekunden seit dem letzten weichen Wechsel
const WARTE={3:5.2};                               // Sekunden: der Rahmen der Tafel zuendet erst, wenn die meisten Kacheln sitzen
const ziel=[1,0,0,0,0,0];let welle=2,haus=0,blitz=0,rakete=9;
export function fensterSetzen(){U.fenster.value=ZEITEN[W.zeit].fenster*(.42+.05*Math.max(0,geschichte.n))}
// Stadt auf den Stand "n Kapitel geschafft" bringen. weich = vor den Augen des Spielers (Lampen flackern an, Laternen gehen nacheinander an), sonst sofort
export function stadtSetzen(n,weich=false){
 const neu=n>geschichte.n;geschichte.n=n;for(let k=1;k<=5;k++){wechselSetzen('k'+k,n>=k);effekte.gruppe('k'+k,n>=k?1:0);if(k<5)ziel[k]=n>=k?1:0}effekte.gruppe('-k3',n>=3?0:1);
 geschichte.lauf=0;if(weich&&neu){if(n===1)welle=-.05;if(n===5){haus=0;blitz=1}}else{for(let k=1;k<5;k++)KREIS.array[k]=ziel[k];welle=2;haus=n>=5?120:0;blitz=0}
 for(const f of hoerer)f(n,weich);fensterSetzen();
}
const hoerer=[];export const beiKapitel=f=>hoerer.push(f);   // Tafel und Atommodell melden sich hier an
export function geschichteBau(){
 W.takt.push(dt=>{
  const g=geschichte;g.lauf+=dt;
  for(let k=1;k<5;k++){const v=KREIS.array[k],z=ziel[k],t=g.lauf-(WARTE[k]||0);if(t<0)continue;if(v!==z)KREIS.array[k]=z<v?Math.max(0,v-dt*2):t<1.6&&k>1?(Math.sin(t*31+k)+Math.sin(t*13.7+k*2)>.35-t*.5?.75:.06):Math.min(1,Math.max(v,.2)+dt*1.4)}   // Leuchtroehren zuenden flackernd
  if(welle<2)welle+=dt*.17;WELLE.value=welle;
  if(haus>0||g.n>=5){if(haus<120)haus+=dt*(haus<20?3.2:7.5);else blitz=Math.max(0,blitz-dt*.35)}HAUS.value=haus;BLITZ.value=blitz;
  if(g.n>=5&&W.zeit!=='mittag'&&!g.fest&&(rakete-=dt)<0){rakete=70+Math.random()*80;feuerwerk(2.2+Math.random()*3,'platz',1.2)}
 });
}
