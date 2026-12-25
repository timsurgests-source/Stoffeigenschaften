// Was sich in Funkenstadt mit jedem geschafften Kapitel aendert: 1 Backofen, 2 Schmiede, 3 Strom (Bogenlampen, Schilder, Fabriken), 4 Lichterketten und Raketen, 5 Funkenturm und Ewiges Licht
import * as T from 'three/webgpu';
import {W,U,GLUT,klemm,misch} from './welt.js';
import {ZEITEN} from './licht.js';
import {stadt,wechselSetzen} from './stadt.js';
import {effekte,feuerwerk,schlagfunken} from './effekte.js';
export const geschichte={n:-1,strom:0,blitz:0};          // n = geschaffte Kapitel, strom und blitz laufen weich auf ihr Ziel
let zielStrom=0,zielBlitz=0,flacker=0,rakete=6;
export function stromSetzen(){const z=ZEITEN[W.zeit],s=geschichte.strom;U.strom.value=z.strom*s;U.fenster.value=z.fenster*(.34+.66*s);stadt.neon.value=s}
// Stadt auf den Stand "n Kapitel geschafft" bringen. weich = vor den Augen des Spielers (Lampen flackern an), sonst sofort
export function stadtSetzen(n,weich=false){
 geschichte.n=n;for(let k=1;k<=5;k++){wechselSetzen('k'+k,n>=k);effekte.gruppe('k'+k,n>=k?1:0)}effekte.gruppe('-k3',n>=3?0:1);
 zielStrom=n>=3?1:0;zielBlitz=n>=5?1:0;if(weich&&zielStrom>geschichte.strom)flacker=2.4;if(!weich){geschichte.strom=zielStrom;geschichte.blitz=zielBlitz;flacker=0}stromSetzen();
}
// Maschinenhammer in der Schmiede: ab Kapitel 2 dreht das Schwungrad, der Baer schlaegt in Reihen mit Pausen auf das gluehende Eisen
function hammerBau(){
 const h=stadt.info.hammer,ba=stadt.teile.hammer,rad=stadt.teile.hammerrad,x=new T.Vector3(...h.achse),B0=ba.matrix.clone(),R0=rad.matrix.clone(),a=new T.Matrix4(),b=new T.Matrix4(),heb=y=>{ba.matrix.makeTranslation(0,y,0).multiply(B0);ba.matrixWorldNeedsUpdate=true},DAUER=.66,TREFF=.30;let p=0,rest=0,pause=2,nr=0,w=0,tempo=0;
 W.takt.push(dt=>{
  if(W.raum)return;const an=geschichte.n>=2;tempo+=((an?1:0)-tempo)*Math.min(1,dt*.8);if(tempo>.003){w=(w+dt*7.5*tempo)%(2*Math.PI);rad.matrix.makeTranslation(...h.rad).multiply(a.makeRotationAxis(x,w)).multiply(b.makeTranslation(-h.rad[0],-h.rad[1],-h.rad[2])).multiply(R0);rad.matrixWorldNeedsUpdate=true}
  if(rest<=0){if(!an||(pause-=dt)>0)return;rest=7+Math.random()*7|0;p=0}
  const vor=p;p+=dt/DAUER;if(vor<TREFF&&p>=TREFF){schlagfunken();effekte.hammer?.(h.p,nr++)}
  const y=p<TREFF?(p/TREFF)**2.2:p<.92?1-((q)=>q*q*(3-2*q))((p-TREFF)/(.92-TREFF)):0;heb(-h.hub*y);
  if(p>=1){p-=1;if(--rest<=0){pause=3.5+Math.random()*5;heb(0)}}
 });
}
// Orte, die ohne eigenen Schatten leuchten: Ofen, Esse, Grill, Funkenkugel, zwei Feuertonnen
const FEUER=[1,.46,.16],LICHT=[1,.86,.66];
export function geschichteBau(){
 const I=stadt.info,t=I.flammen.filter(f=>f[5]==='-k3'&&f[4]>.8),setz=(i,p,h,e)=>{GLUT[i].p.value.set(p[0],p[1]+h,p[2]);GLUT[i].e.value.set(...e)};
 setz(0,I.ofen,.15,[1,0,.15,8]);setz(1,I.esse,.55,[0,0,99,10]);setz(2,I.glut,.30,[0,0,99,8.5]);setz(3,I.kugel,0,[0,0,99,95]);t.forEach((f,i)=>setz(4+i,f,.75,[0,0,99,12]));
 hammerBau();let a=0;W.takt.push(dt=>{
  a+=dt;const g=geschichte,fl=(s,k=1)=>1+k*(.10*Math.sin(a*9.1+s)+.07*Math.sin(a*17.3+s*2.1)+.06*Math.sin(a*5.3+s*.7)),n=g.n,b=[n>=1?17:0,n>=2?52:0,15,0,n>=3?0:26,n>=3?0:26],nacht=misch(1,.12,klemm((U.sonneFarbe.value.r-2)/5,0,1));
  for(const i of [0,1,2,4,5]){const s=b[i]*fl(i*2.3)*nacht;GLUT[i].f.value.setRGB(FEUER[0]*s,FEUER[1]*s,FEUER[2]*s)}
  if(g.strom!==zielStrom||flacker>0){flacker=Math.max(0,flacker-dt);g.strom=zielStrom?(flacker>0?(Math.sin(a*31)+Math.sin(a*13.7)>.35+flacker*.35?1:.12)*(1-flacker/3.2):1):Math.max(0,g.strom-dt*2);stromSetzen()}
  if(g.blitz!==zielBlitz)g.blitz=klemm(g.blitz+Math.sign(zielBlitz-g.blitz)*dt*.55,0,1);effekte.blitz.value=g.blitz;
  {const s=g.blitz*430*nacht*(1+.05*Math.sin(a*23)+.05*Math.sin(a*37));GLUT[3].f.value.setRGB(LICHT[0]*s,LICHT[1]*s,LICHT[2]*s)}
  if(n>=4&&W.zeit!=='mittag'&&!effekte.fest&&(rakete-=dt)<0){rakete=26+Math.random()*30;feuerwerk(2.2+Math.random()*3,'feld',1.2)}   // Flora probt auf dem Testfeld
 });
}
