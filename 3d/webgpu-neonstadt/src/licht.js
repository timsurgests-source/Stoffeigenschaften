// Stromkreise: jede Lampe gehoert zu einer von 6 Gruppen (0 leuchtet immer, 1-5 ab diesem Kapitel). Ihr Licht auf Waenden und Boden ist vorgerechnet (bau/packen.py farblicht), hier wird nur geregelt, wie hell jeder Kreis gerade ist
import {uniform,uniformArray,attribute,varying,vec3,float,step,abs,smoothstep,mix,select,modelWorldMatrix,positionLocal,vec4,sin} from 'three/tsl';
import {W,U} from './welt.js';
export const STAERKE=30,EMAX=3;                     // Lichtstaerke 1 = 30 x U.lampen; groesster vorgerechneter Wert
export const KREIS=uniformArray([1,0,0,0,0,0],'float'),WELLE=uniform(2),HAUS=uniform(0),BLITZ=uniform(0);   // WELLE: Laternen der Lichterstrasse gehen nacheinander an (0..1.1), HAUS: bis zu dieser Ordnungszahl leuchten die Dachschilder, BLITZ: im Finale leuchten auch die Fenster des Hauses auf, das gerade dran ist
const strasse=(x,z)=>step(abs(x),18).mul(step(22,z)),lauf=f=>smoothstep(0,.07,WELLE.sub(f));
export const kreisLicht=(k,x,z)=>k===1?KREIS.element(1).mul(mix(1,lauf(z.sub(28).div(66)),strasse(x,z))):KREIS.element(k);
export const kreisWert=(g,f)=>{const k=KREIS.array;return g===5?(HAUS.value>f*128-.5?1:0):k[g]*(g===1?Math.max(0,Math.min(1,(WELLE.value-f)/.07)):1)};   // dasselbe fuer Rechnungen ausserhalb der Grafikkarte
// Leuchtkraft eines Dings (Roehre, Schild, Lampe) aus Gruppe g und freiem Wert f; in Gruppe 0: f ab .9 = kaputte Roehre, die flackert, f = 1 = langsam blinkendes Warnlicht
export const leuchtet=(g,f)=>{const t=U.zeit,aus=step(.0,sin(t.mul(2.6).add(attribute('position','vec4').x.mul(9)))).mul(.92).add(.08),fl=mix(.12,1,step(.35,sin(t.mul(31).add(f.mul(900))).add(sin(t.mul(13.7).add(f.mul(500)))).add(sin(t.mul(1.9)).mul(1.2))));
 return select(g.greaterThan(4.5),smoothstep(-.5,.5,HAUS.sub(f.mul(128))),select(g.lessThan(.5),select(f.greaterThan(.985),aus,select(f.greaterThan(.9),fl,float(1))),KREIS.element(g.add(.5).toInt()).mul(select(g.lessThan(1.5),lauf(f),float(1)))))};
// Farbiges Licht aus den Punktdaten (nur im Vertex-Shader rechnen)
export function stadtLicht(){const a=[0,1,2,3,4].map(i=>attribute('li'+i,'vec4')),[p,q,r,s,t]=a,P=modelWorldMatrix.mul(vec4(positionLocal,1)),l=[p.xyz,vec3(p.w,q.x,q.y),vec3(q.z,q.w,r.x),r.yzw,s.xyz,vec3(s.w,t.x,t.y)];
 return varying(l.map((v,k)=>v.mul(v).mul(kreisLicht(k,P.x,P.z))).reduce((a,b)=>a.add(b)).mul(EMAX),'vLicht')}
// Tageszeiten: Sonnenstand (Welt: x Osten, z Sueden), Lichtfarben, Nebel, Belichtung, Farbstimmung
export const ZEITEN={
 abend:{name:'Blaue Stunde',az:187,hoehe:11,sonne:[.80,.45,.40],himmel:.14,himmelTon:[.81,.93,1.19],umgebung:.34,belichtung:1.05,
  nebel:{dichte:.0019,hoehe:26,farbe:[.058,.057,.088],sonne:[.10,.04,.025]},strahlen:.6,nass:.52,lampen:.52,fenster:1,scheibe:0,
  grad:{kontrast:1.10,satt:1.12,warm:[1.03,1.0,.97],schatten:[.95,.985,1.07]}},
 abendrot:{name:'Abendrot',az:190,hoehe:5,sonne:[7.5,2.9,1.0],himmel:.42,himmelTon:[1.09,.78,.64],hub:.45,umgebung:1.05,belichtung:.60,
  nebel:{dichte:.0022,hoehe:24,farbe:[.75,.40,.32],sonne:[.85,.27,.07]},strahlen:.7,nass:.6,lampen:.62,fenster:.9,scheibe:0,
  grad:{kontrast:1.08,satt:1.12,warm:[1.03,.99,.97],schatten:[1.0,.985,1.04]}},
 mittag:{name:'Tag',az:103,hoehe:52,sonne:[10.2,9.4,8.0],himmel:1.4,umgebung:2.4,belichtung:.80,
  nebel:{dichte:.0011,hoehe:40,farbe:[.52,.60,.72],sonne:[.9,.85,.75]},strahlen:.35,nass:.25,lampen:0,fenster:0,scheibe:1,
  grad:{kontrast:1.06,satt:1.18,warm:[1.035,1.0,.955],schatten:[1.02,1.0,.98]}},
 nacht:{name:'Nacht',az:150,hoehe:34,sonne:[.26,.32,.44],himmel:.075,himmelTon:[1.12,.96,.86],umgebung:.11,belichtung:2.1,
  nebel:{dichte:.0026,hoehe:26,farbe:[.036,.025,.038],sonne:[.04,.045,.06]},strahlen:.7,nass:.72,lampen:.46,fenster:1.3,scheibe:0,
  grad:{kontrast:1.06,satt:1.04,warm:[1.0,1.0,1.0],schatten:[.96,.99,1.05]}},
};
export const REIHE=['nacht','abend','mittag','abendrot'];
