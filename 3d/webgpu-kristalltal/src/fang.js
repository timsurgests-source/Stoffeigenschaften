// Begegnung mit einem wilden Stoffmon. Das 2D-Spiel wuerfelt, prueft das Futter und fuehrt das Team (dort das Fenster "enc"). Hier sieht man, was geschieht:
// Das Stoffmon kommt aus dem hohen Gras, frisst, huepft ins Forscherglas und stellt sich danach vor, oder es laeuft weg.
import * as T from 'three/webgpu';
import {W,U,klemm,misch,sanft} from './welt.js';
import {frei,steh,sicht} from './karte.js';
import {Figur} from './figuren.js';
import {MON,IMWEG} from './orte.js';
import {spiel,schau,ding} from './spiel.js';
import {A} from './ablauf.js';
import {funken,futterFlug} from './effekte.js';
import {Ton} from './ton.js';
import {betrieb} from './betrieb.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),winkel=a=>Math.atan2(Math.sin(a),Math.cos(a)),FIG={},S=V(0,0,0),EIN=.2,FRUEHER=75;
let E=null,f=null,m=null,t=0,ph='',pt=0,herz=0,nein=9,da=false,bahn=null,zurSeite=[],kam=null,zuHeld=0,schwung=4,rest=0,gross=1,hub=0,kartei=false;   // E = Begegnung des 2D-Spiels, f = Figur, S = ihr Platz, bahn = Weg, den sie gerade zuruecklegt
export const fang={get an(){return !!E},get f(){return f},get kam(){return kam}};
// Der Teil des Bildes neben (hochkant: ueber) dem Fenster des 2D-Spiels: links, rechts, oben, unten
export const feld=()=>{const w=innerWidth,h=innerHeight;return w>h?[.02,(w-14-Math.min(430,.44*w))/w-.015,.07,.96]:[.03,.97,.06,.49-16/h]};
// Was stoert zwischen Kamera und Ziel? Stark: der Erzzug oder die Laderampe; etwas: Dinge, um die man herumgehen muss (Karren, Kiste, Baum)
const stoert=(p,q)=>{let k=0;for(let i=0;i<=14;i++){const x=misch(q.x,p.x,i/14),z=misch(q.z,p.z,i/14);if(betrieb.belegt(x,z,.3)||IMWEG.some(g=>Math.hypot(g[0]-x,g[1]-z)<g[2]))return 1.5;if(!frei(x,z))k=.5}return k};
// Kamera in Richtung w vom Stoffmon aus: so nah, dass Stoffmon und Forscher zusammen in den freien Teil passen
function blick(s,w){
 const h=spiel.held.pos,hoch=innerWidth<innerHeight,[l,r,o,u]=feld(),fov=hoch?48:40,tan=Math.tan(fov*Math.PI/360),asp=innerWidth/innerHeight,n=.20,sw=Math.sin(w),cw=Math.cos(w);
 const re=V(cw,0,-sw),zu=V(sw*Math.cos(n),Math.sin(n),cw*Math.cos(n)),ob=V(-sw*Math.sin(n),Math.cos(n),-cw*Math.sin(n)),mitte=V(misch(s.x,h.x,.4),s.y+.75,misch(s.z,h.z,.4)),P=[];
 for(const [p,b,y0,y1] of [[s,.55,-.05,f.hoehe+.35],hoch?[h,.24,.8,1.85]:[h,.46,.1,1.95]])for(const a of [-b,b])for(const y of [y0,y1])P.push(V(p.x+re.x*a,p.y+y,p.z+re.z*a));
 let d=2.6,x0,x1,y0,y1;for(;d<9;d+=.12){x0=y0=9;x1=y1=-9;for(const q of P){const v=q.clone().sub(mitte),e=d-v.dot(zu),x=v.dot(re)/e,y=v.dot(ob)/e;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}if(d-P.reduce((a,q)=>Math.max(a,q.clone().sub(mitte).dot(zu)),0)>.8&&x1-x0<2*tan*asp*(r-l)&&y1-y0<2*tan*(u-o))break}
 const p=mitte.clone().addScaledVector(zu,d);p.y=Math.max(p.y,steh(p.x,p.z)+.55);
 const a=w+Math.PI-Math.atan((x0+x1)/2)+Math.atan((l+r-1)*tan*asp),b=-n+Math.atan((y0+y1)/2)-Math.atan((1-o-u)*tan);
 return{p,z:V(p.x+Math.sin(a)*Math.cos(b)*d,p.y+Math.sin(b)*d,p.z+Math.cos(a)*Math.cos(b)*d),fov:hoch?fov/1.25:fov,tief:p.distanceTo(V(s.x,s.y+.4,s.z)),w,frei:Math.min(...[mitte,V(s.x,s.y+.4,s.z),V(h.x,h.y+.5,h.z),V(h.x,h.y+1.6,h.z)].map(q=>{const r=p.clone().sub(q),l=r.length();return sicht(q,r.divideScalar(l),l)/l})),stoer:Math.max(stoert(p,s),stoert(p,h))};
}
// Guten Platz in der Naehe des Forschers suchen: begehbar, freie Sicht fuer die Kamera, moeglichst Licht von vorn. von = dort steht das Stoffmon schon
function platz(von){
 const h=spiel.held,L=[];if(von)L.push([von.x,von.z,.5]);for(const o of [0,.5,-.5,1,-1,1.6,-1.6,2.3,-2.3,3.1])for(const l of [2.1,1.8,2.5])L.push([h.pos.x+Math.sin(h.dreh+o)*l,h.pos.z+Math.cos(h.dreh+o)*l,-Math.abs(o)*.12]);
 let best=null;for(const [x,z,g] of L){const l=Math.hypot(x-h.pos.x,z-h.pos.z);if(!frei(x,z)||l<1.5||l>3||Math.abs(steh(x,z)-h.pos.y)>.6)continue;const s=V(x,steh(x,z),z),zh=Math.atan2(h.pos.x-x,h.pos.z-z),zug=[.25,.5,.75,1].some(q=>betrieb.belegt(misch(h.pos.x,x,q),misch(h.pos.z,z,q),.35))?3:0;   // kein Wagen zwischen Forscher und Stoffmon
  for(const k of innerWidth<innerHeight?[.62,-.62,.45,-.45,.85,-.85,.3,-.3]:[1.15,-1.15,.85,-.85,1.5,-1.5,1.9,-1.9]){const b=blick(s,zh+k),wert=g-zug+Math.min(1,b.frei)*3-(b.frei<.97?1.5:0)-b.stoer-(Math.abs(k)>1.8||Math.abs(k)<.4?.3:0)+.45*(Math.sin(b.w)*U.sonne.value.x+Math.cos(b.w)*U.sonne.value.z);if(!best||wert>best.wert)best={...b,wert,s,zh}}}
 return best||{...blick(V(h.pos.x+Math.sin(h.dreh)*2,h.pos.y,h.pos.z+Math.cos(h.dreh)*2),h.dreh+1.9),s:V(h.pos.x+Math.sin(h.dreh)*2,h.pos.y,h.pos.z+Math.cos(h.dreh)*2),zh:h.dreh+Math.PI};
}
const gehe=(a,b,d,n,h,dann)=>{bahn={a:a.clone(),b:b.clone(),d,n,h,t:0,dann}};
const kunst=i=>Object.keys(f.akt).filter(n=>n!=='Idle')[i]||'Idle',mitteF=()=>V(f.pos.x,f.pos.y+f.hoehe*.5,f.pos.z);
// Das Forscherglas haengt hinten am Rucksack
const glas=()=>{const h=spiel.held;return V(h.pos.x-Math.sin(h.dreh)*.30,h.pos.y+1.02,h.pos.z-Math.cos(h.dreh)*.30)};
function kommt(){
 da=true;spiel.S.geh=null;m=MON.find(q=>q.sp===E.sp);f=FIG[m.sp]||=new Figur(m.sp,{s:m.s});gross=f.gr??=f.wurzel.scale.x;f.wurzel.scale.setScalar(gross);f.schatten=m.art==='schweb'?.7:.9;
 betrieb.warte(spiel.held.pos);const d=ding(m.sp),h=spiel.held.pos,dort=d&&!d.weg&&d.f.sicht&&d.f.name===m.sp&&d.pos.distanceTo(h)<14;kam=platz(dort?d.pos:null);S.copy(kam.s);zuHeld=kam.zh;
 if(dort){d.weg=true;d.wieder=W.t+FRUEHER;d.f.sicht=false}                                                                   // es ist das Stoffmon, das hier schon herumlief
 for(const q of spiel.dinge)if(q.art==='mon'&&q.f.sicht&&q.pos.distanceTo(S)<2.6){q.f.sicht=false;zurSeite.push(q.f)}          // andere treten so lange beiseite
 const von=dort&&d.pos.distanceTo(S)<8?d.pos.clone():V(S.x-Math.sin(kam.w)*1.5+Math.cos(kam.w)*.5,S.y,S.z-Math.cos(kam.w)*1.5-Math.sin(kam.w)*.5),l=von.distanceTo(S);
 f.sicht=true;f.neu=true;f.pos.copy(von);f.dreh=l>.2?Math.atan2(S.x-von.x,S.z-von.z):zuHeld;f.spiele('Idle');if(l>.05)gehe(von,S,Math.max(.75,l/3.2),Math.max(1,Math.round(l/1.1)),.55);schau(kam,true);Ton.zisch(0,.45,2600,.7,.05,900);
}
function wechsel(p){
 const h=spiel.held;ph=p;pt=0;
 if(p==='fled'){const w=[0,.35,-.35,.7,-.7,1.1,-1.1,1.6,-1.6].map(o=>kam.w+Math.PI+o).find(a=>Math.abs(winkel(a-zuHeld))>.9&&[2,4,6,8].every(l=>frei(S.x+Math.sin(a)*l,S.z+Math.cos(a)*l)))??zuHeld+Math.PI;gehe(f.pos,V(S.x+Math.sin(w)*9,0,S.z+Math.cos(w)*9),2.7,8,.32,()=>{f.sicht=false});Ton.zisch(.1,.6,2200,.7,.05,700)}
 if(p==='caught')f.weg||=1;
}
const fuettern=()=>{const h=spiel.held,w=h.dreh;futterFlug(V(h.pos.x+Math.sin(w)*.35,h.pos.y+1.1,h.pos.z+Math.cos(w)*.35),mitteF(),'#d9a86a')};
// im schmalen Fenster zur Meldung oder zur aufgeklappten Kartei rollen
const rolle=k=>{const w=A.core.contentDocument.querySelector('.win'),t=k&&w?.querySelector('table');w?.scrollTo({top:t?t.getBoundingClientRect().top-w.getBoundingClientRect().top+w.scrollTop-72-(w.querySelector('.bubble')?.offsetHeight||0):0,behavior:'smooth'})};
// Zu Ende: Das gefangene Stoffmon huepft zurueck ins Glas, die Kamera geht wieder hinter den Forscher
function schluss(){
 E=null;schau(null);betrieb.warte(null);U.druck.value=1;for(const q of zurSeite.splice(0))q.sicht=true;const c=A.core;c.classList.remove('rand');c.contentDocument.body.classList.remove('rand','fang');if(ph==='caught'&&f.sicht)rest=.5;else if(f)f.sicht=false;bahn=null;
}
export function fangTakt(dt){
 for(const d of spiel.dinge)if(d.wieder&&W.t>d.wieder&&d.pos.distanceTo(spiel.held.pos)>7){d.wieder=0;d.weg=false;d.f.sicht=true}
 if(rest>0){rest-=dt;const u=klemm(1-rest/.5,0,1);fliegt(u);if(rest<=0){f.sicht=false;funken(glas(),.4)}}
 const e=A.B.ui().enc||null;if(e!==E){if(E){if(da)schluss();E=null}if(e){E=e;t=0;da=kartei=false;ph='';herz=e.hearts;nein=9;rest=0;if(f)f.sicht=false}}
 if(!E)return;t+=dt;if(!da){if(t<EIN&&A.B.fenster()!=='enc')return;kommt()}                                                                          // umgeblendet wird, solange das Bild hell aufleuchtet
 if(A.B.fenster()==='enc'){const c=A.core;c.classList.add('rand');c.contentDocument.body.classList.add('rand','fang')}
 if(E.phase!==ph)wechsel(E.phase);pt+=dt;nein+=dt;
 const h=spiel.held;U.held.value.set(misch(S.x,h.pos.x,.45),S.y,misch(S.z,h.pos.z,.45));U.druck.value=2.7;                       // das hohe Gras macht Platz
 if(E.hearts<herz){herz=E.hearts;fuettern();nein=-.75;rolle(0)}if(ph==='catching'&&pt-dt<=0)fuettern();if(!!E.showDex!==kartei){kartei=!kartei;if(kartei)rolle(1)}
 // Weg in Spruengen, sonst stehen
 hub=0;if(bahn){const b=bahn,v=Math.floor(b.t/b.d*b.n);b.t+=dt;const u=klemm(b.t/b.d,0,1);if(m.art!=='schweb'&&Math.floor(u*b.n)>v)Ton.probe(Ton.grund(f.pos.x,f.pos.z),{v:.22,k:1.35});f.pos.x=misch(b.a.x,b.b.x,u);f.pos.z=misch(b.a.z,b.b.z,u);hub=Math.abs(Math.sin(u*Math.PI*b.n))*b.h;if(u>=1){bahn=null;b.dann?.()}}
 const boden=steh(f.pos.x,f.pos.z);f.fussY=boden;f.pos.y=boden+(m.art==='schweb'?m.h+.09*Math.sin(W.t*1.7)+hub*.4:hub);
 let ziel=zuHeld+winkel(kam.w-zuHeld)*.66,sieht=zuHeld+Math.PI;
 if(ph==='fled')ziel=bahn?Math.atan2(bahn.b.x-bahn.a.x,bahn.b.z-bahn.a.z):f.dreh;else if(bahn)ziel=Math.atan2(bahn.b.x-bahn.a.x,bahn.b.z-bahn.a.z);
 if(ph==='offer'&&!bahn){if(nein>0&&nein<.9)ziel+=.55*Math.sin(nein*19)*(1-nein/.9);if((schwung-=dt)<0){f.spiele(kunst(Math.random()*2|0));schwung=4+Math.random()*4;f.bis=W.t+f.akt[f.ziel].getClip().duration}if(f.bis&&W.t>f.bis){f.bis=0;f.spiele('Idle')}}
 if(ph==='catching'){if(pt>.60)f.spiele(kunst(1));if(pt>.60&&pt<.95)f.pos.y+=Math.sin((pt-.60)/.35*Math.PI)*.3;const u=(pt-.95)/.45;if(u>0){fliegt(Math.min(1,u));if(u>=1&&f.sicht){f.sicht=false;f.weg=1;funken(glas(),.45);Ton.spiel('glas')}}}
 // gefangen: es springt noch einmal heraus und stellt sich vor
 if(ph==='caught'){sieht=kam.w+winkel(zuHeld+Math.PI-kam.w)*.45;ziel=kam.w+winkel(zuHeld-kam.w)*.25;if(pt>.35&&f.weg){f.weg=0;f.sicht=f.neu=true;f.spiele(kunst(1));funken(mitteF(),1.3)}const u=klemm((pt-.35)/.55,0,1);f.wurzel.scale.setScalar(gross*Math.max(.02,u<1?Math.sin(u*Math.PI*.62)*1.08:1));f.pos.y+=Math.sin(u*Math.PI)*.35;if(pt>3.4)f.spiele('Idle')}
 f.dreh+=winkel(ziel-f.dreh)*(1-Math.exp(-dt*(nein<.9?22:9)));h.dreh+=winkel(sieht-h.dreh)*(1-Math.exp(-dt*6));
}
// im Bogen ins Forscherglas, dabei wird es immer kleiner
function fliegt(u){const g=glas(),w=sanft(0,1,u),k=(1-w)*w*2;f.pos.set(misch(S.x,g.x,w),misch(S.y+(m.art==='schweb'?m.h:0),g.y,w)+k*1.7,misch(S.z,g.z,w));f.fussY=S.y;f.wurzel.scale.setScalar(gross*misch(1,.08,sanft(.1,1,u)))}
