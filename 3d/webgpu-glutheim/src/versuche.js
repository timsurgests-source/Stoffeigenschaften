// Brennlabor: die zwoelf Versuche als Aufbau auf dem Tisch. Jeder Aufbau haengt nur vom Fortschritt p (0…1) ab; Zeiten und Verlauf sind dieselben wie in der Zeichnung des 2D-Spiels (dort burnScene)
// teile = Schilder vor dem Versuch, ende = Schilder danach (nur, was man sieht), hell = Raumlicht (kleiner = abgedunkelt)
import * as T from 'three/webgpu';
import {W,klemm,zufall} from './welt.js';
import {raumFarben as L} from './laborraum.js';
import {V,dreh,Bau,Glasbau,Koerner,Tropfen,Dampf,glas,fest} from './stoffe.js';
import {Flamme,Schein,Glutfunken,Blasen,flacker} from './feuer.js';
import {lin,weich,auf,bogen,misch,STAHL,LACK,MESSING,GUMMI,KORK,WEISS,HOLZ,ROT,Aufbau,stativ,klemme,brenner,zange,Kerze,anzeige,wolle,brocken,zusammen,mitZeit,Brenngut,einrahmen} from './geraete.js';
export {einrahmen};
import {Ton} from './ton.js';
const PI=Math.PI,WARM=[1,.60,.25];
// Untertasse aus Porzellan
const teller=(b,x,z,r=.05)=>b.dreh([[0,0],[r*.62,0],[r*.66,.003],[r*.97,.0085],[r,.0105],[r*.965,.0105],[r*.62,.0045],[0,.0040]],V(x,0,z),WEISS,.16,0);
export const VERSUCHE={
 // Glas ueber die brennende Kerze stuelpen: die Flamme wird kleiner und geht aus
 kerzeglas(){
  const A=new Aufbau(6.5,[-.17,.29,-.03,.31],[.12,.26]),{b}=A,G=new T.Group(),g=new Glasbau();teller(b,0,0,.052);const K=new Kerze(A,0,.0040,0,.0175,.070),rauch=new Dampf(56);A.dazu(rauch);
  g.dreh([[.0600,.0015],[.0600,.150],[.0570,.170],[.0470,.188],[.0300,.198],[.0120,.2015],[0,.202]]).dreh([[.0600,.0015],[.0612,0],[.0632,.0002],[.0640,.0020],[.0632,.0040],[.0602,.0046]]).dreh([[0,.202],[.0060,.2030],[.0050,.2090],[.0100,.2140],[.0128,.2210],[.0100,.2290],[0,.2325]]);G.add(g.netz());A.dazu(G);
  A.teile=[['Kerze',[-.017,.05,0]],['Glas',[.255,.12,0]]];A.ende=[['Flamme erloschen',[0,.105,0]]];A.klang=[['zuenden',0,.01]];A.knall=[[.31,()=>Ton.probe('klirren',{v:.22,k:.7})]];
  return A.fertig(p=>{const heb=auf(.02,.09,p),hin=auf(.05,.13,p),ab=auf(.14,.30,p);G.position.set(.195*(1-hin),.158*heb*(1-ab)+.0105*ab*0+.0002,0);G.rotation.z=-.10*Math.sin(PI*hin);
   const st=p<.35?1:1-lin(.35,.80,p),f=K.setze(st,(hin-ab)*bogen(.05,.30,p)*.004);K.glimmen(lin(.78,.80,p)*(1-lin(.80,.93,p)));A.hell=.60;A.licht(0,.115,.01,WARM,.13*st*f);
   const [x,y,z]=K.docht,oben=.195;rauch.bahn((t,w)=>{const h=y+(oben-y)*Math.min(1,t*1.25),q=Math.max(0,t-.62)/.38,a=w[2]*6.28;return A.gruppe.localToWorld(V(x+Math.sin(t*9+W.t*1.9)*.0035*t+Math.cos(a)*q*.045,h-q*q*.030,z+Math.cos(t*7+W.t*1.4)*.0030*t+Math.sin(a)*q*.045))},lin(.80,.83,p)*(1-lin(.92,1,p))*.9,.016,.42)});
 },
};
