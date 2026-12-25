// Stoffmon: wilde Arten auf dem Neonfeld und in der Salzhoehle, dazu Heli an der Atomschmiede und Periodix vor der Tafel (nur wenn sie im Team sind). Begegnung: Nahaufnahme in 3D, Auswahl und Wertung im Fenster des Kerns
import * as T from 'three/webgpu';
import {W,U,klemm} from './welt.js';
import {frei,steh} from './karte.js';
import {Figur,grosseLaden} from './figuren.js';
import {K,kernFrei} from './anschluss.js';
import {O,melden,warte} from './oberflaeche.js';
import {spiel,schau,orte} from './spiel.js';
import {funken,futterFlug} from './effekte.js';
import {Ton} from './ton.js';
import {stadt} from './stadt.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),winkel=a=>Math.atan2(Math.sin(a),Math.cos(a));
// Abstand der Strecke a-b zum naechsten Roehrenbuendel auf dem Neonfeld
const roehrenfrei=(ax,az,bx=ax,bz=az)=>{let k=9;for(const [x,z] of stadt.info.roehren||[]){const u=bx-ax,v=bz-az,t=klemm(((x-ax)*u+(z-az)*v)/(u*u+v*v||1),0,1);k=Math.min(k,Math.hypot(ax+u*t-x,az+v*t-z))}return k};
// Art: Name, Entwicklungsform, Gebiet ('u' Neonfeld, 'k' Salzhoehle, '' = fester Platz in SELTEN), Bewegung
const ART={neoni:['Neoni','neonix','u','huepf'],argoni:['Argoni','argonaut','u','watschelt'],chlori:['Chlori','chlorax','u','huepf'],natri:['Natri','natriax','k','huepf'],kali:['Kali','kalidor','k','huepf'],bromi:['Bromi','bromion','k','watschelt'],
 heli:['Heli','helion','','steht'],periodix:['Periodix','periodor','','steht']};
export const mon={liste:[]};let gross=null,held=null,jetzt=null;
const team=()=>K.da?K.B.S().team:[],stufe=sp=>team().find(m=>m.sp===sp)?.lvl||0;
export async function monBau(szene,dinge){
 const namen=K.da?K.B.mons():[],plaetze={};
 for(const [cx,cz,rx,rz,art] of orte.gras||[]){const l=[];for(let i=0;i<4;i++){const w=.7+i*Math.PI/2;let b=null,g=-1;for(let k=0;k<60;k++){const r=.42+.05*(k%7),v=w+(k%2?1:-1)*k*.012,x=cx+Math.cos(v)*rx*r,z=cz+Math.sin(v)*rz*r,a=Math.min(3,roehrenfrei(x,z))-k*.004;if(a>g&&frei(x,z)&&frei(x+.6,z)&&frei(x-.6,z)){g=a;b=[x,z]}}if(b)l.push(b)}plaetze[art]=l}
 for(const sp in ART){const [n,evo,art,weise]=ART[sp],p=art?plaetze[art]?.shift():orte.selten[sp];if(!p)continue;const i=namen.find(m=>m.sp===sp),m={sp,n:i?.n||n,evo,evoName:i?.evo||n,art,weise,x:p[0],z:p[1],weg:0,t:Math.random()*9,f:null,stufe:0};
  m.d={id:'m_'+sp,art:'mon',m,pos:V(p[0],steh(p[0],p[1]),p[1]),hoehe:1,r:3.3,name:m.n,tun:art?'Anlocken':'Streicheln'};mon.liste.push(m);dinge.push(m.d);figur(m,sp)}
 held=()=>spiel.held;monStand();
}
function figur(m,datei){const alt=m.f,f=m.f=new Figur(datei,{s:.86,dreh:alt?alt.dreh:Math.random()*6});f.hub=-f.fuss;f.pos=alt?alt.pos:m.d.pos;m.d.pos=f.pos;m.d.f=null;m.d.hoehe=f.hoehe;f.m=m;m.datei=datei;if(alt)alt.sicht=false}
// Nach jedem Fenster: Wer ist im Team, wer hat sich entwickelt, wer hat Hunger auf etwas, das man schon kennt?
export async function monStand(){
 if(!K.da){for(const m of mon.liste)if(!m.art){m.f.sicht=false;m.d.weg=true}return}
 for(const m of mon.liste){const s=stufe(m.sp),im=s>0,evo=s>=3;if(!m.art){m.f.sicht=im;m.d.weg=!im}m.d.hungrig=!!m.art&&!K.B.S().caught[m.sp]&&K.B.mag(m.sp);
  if(evo&&m.datei===m.sp){await(gross||=grosseLaden());if(m.datei===m.sp){figur(m,m.evo);m.d.name=m.evoName}}m.d.name=evo?m.evoName:m.n}
}
// ---------- Bewegung im Gras ----------
export function monTakt(dt,h){
 for(const m of mon.liste){const f=m.f;if(m.sp==='heli'&&f.sicht)f.pos.y=steh(m.x,m.z)+.42+Math.sin(W.t*1.3)*.09;   // ein Ballon schwebt
  if(!m.art||jetzt?.m===m)continue;
  if(m.weg>0){m.weg-=dt;if(m.weg<=0&&Math.hypot(h.pos.x-m.x,h.pos.z-m.z)<14)m.weg=3;f.sicht=m.d.weg=m.weg>0;f.sicht=!m.d.weg;if(m.d.weg)continue;f.pos.x=m.x;f.pos.z=m.z}
  m.t-=dt;const d=Math.hypot(h.pos.x-f.pos.x,h.pos.z-f.pos.z);if(d>60)continue;
  if(m.nach){const x=m.nach[0]-f.pos.x,z=m.nach[1]-f.pos.z,l=Math.hypot(x,z);f.dreh+=winkel(Math.atan2(x,z)-f.dreh)*(1-Math.exp(-dt*5));const v=Math.min(l,.75*dt);if(l<.1||m.t<0){m.nach=null;m.t=2+Math.random()*4}else{const nx=f.pos.x+x/l*v,nz=f.pos.z+z/l*v;if(frei(nx,nz)){f.pos.x=nx;f.pos.z=nz}else m.nach=null}}
  else if(d<6)f.dreh+=winkel(Math.atan2(h.pos.x-f.pos.x,h.pos.z-f.pos.z)-f.dreh)*(1-Math.exp(-dt*3));
  else if(m.t<0){if(m.weise!=='steht'){const a=Math.random()*6.28,r=Math.random()*1.8;m.nach=[m.x+Math.cos(a)*r,m.z+Math.sin(a)*r];m.t=6}else{f.dreh+=Math.random()-.5;m.t=3+Math.random()*4}}
  const s=m.nach?m.weise==='huepf'?Math.abs(Math.sin(W.t*6.4+m.x))*.16:Math.abs(Math.sin(W.t*8+m.x))*.035:0;f.pos.y=steh(f.pos.x,f.pos.z)+s;f.wurzel.rotation.z=m.nach&&m.weise==='watschelt'?Math.sin(W.t*8+m.x)*.09:0;f.fussY=f.pos.y-s}
}
// ---------- Begegnung ----------
// d = angetipptes Stoffmon; ohne d hat der Kern beim Laufen durch das hohe Gras eine Begegnung gewuerfelt
export async function treffen(d){
 if(!K.da||jetzt)return;
 if(d&&!d.m.art){d.m.f.spiele('Greet');funken(d.pos.clone().setY(d.pos.y+d.hoehe*.7));melden(`${d.name} gehört zu deinem Team und freut sich, dich zu sehen.`,'mon');await warte(1600);d.m.f.spiele('Idle');return}
 if(d&&!K.B.mag(d.m.sp)){d.m.f.spiele('Greet');melden(`${d.name} schnuppert, aber du kennst noch keinen Stoff, den es mag. Forsche weiter im Elementlabor!`,'mon');await warte(1500);d.m.f.spiele('Idle');return}
 const h=spiel.held,sp=d?d.m.sp:K.B.ui().enc?.sp,m=mon.liste.find(m=>m.sp===sp);if(!m)return;const f=m.f;jetzt={m};
 if(!d){let p=null;for(const w of [0,.4,-.4,.8,-.8,1.4,-1.4,2.4]){const x=h.pos.x+Math.sin(h.dreh+w)*2.6,z=h.pos.z+Math.cos(h.dreh+w)*2.6;if(frei(x,z)&&frei(x+.5,z)&&frei(x-.5,z)){p=[x,z];break}}if(p){f.pos.set(p[0],steh(p[0],p[1]),p[1]);f.neu=true}}
 m.weg=0;f.sicht=true;m.nach=null;f.fest=true;f.wurzel.rotation.z=0;f.fussY=undefined;const mitte=V(f.pos.x,f.pos.y,f.pos.z);
 // Kamera seitlich zwischen Forscher und Stoffmon; der freie Teil des Bildes liegt links (quer) oder oben (hoch), dort steht das Stoffmon
 const a=Math.atan2(h.pos.x-f.pos.x,h.pos.z-f.pos.z),hoch=innerWidth<innerHeight;let w=a+.6,gut=-9;for(const o of [.62,-.62,.95,-.95,.3,-.3,1.3,-1.3,1.7,-1.7]){const x=mitte.x+Math.sin(a+o)*3.4,z=mitte.z+Math.cos(a+o)*3.4,g=Math.min(1.5,roehrenfrei(mitte.x,mitte.z,x,z))-Math.abs(o)*.12;if(g>gut&&frei(x,z)){gut=g;w=a+o}}
 const zeigen=()=>{const l=Math.max(hoch?3.9:3.2,f.hoehe*3.4),p=V(mitte.x+Math.sin(w)*l,0,mitte.z+Math.cos(w)*l);p.y=Math.max(steh(p.x,p.z)+.7,mitte.y+f.hoehe*.9);const z=V(mitte.x,mitte.y+f.hoehe*.48,mitte.z);if(hoch)z.y-=l*.24;else{z.x+=Math.cos(w)*l*.24;z.z-=Math.sin(w)*l*.24}schau({p,z,fov:44,tief:p.distanceTo(mitte),ohneHeld:Math.cos(a-w)>.55})};zeigen();f.schautZu=w;
 if(d){await warte(500);K.B.triff(sp)}
 let phase='offer',herzen=K.B.ui().enc?.hearts??3,fertig=false;const ort=()=>V(f.pos.x,f.pos.y+f.hoehe*.45,f.pos.z);
 const takt=dt=>{
  U.held.value.copy(mitte);U.druck.value=2;U.gasse.value.set(Math.sin(w)*3,Math.cos(w)*3);f.dreh+=winkel(w-.25-f.dreh)*(1-Math.exp(-dt*6));h.dreh+=winkel(a+Math.PI-h.dreh)*(1-Math.exp(-dt*7));const E=K.B.ui().enc;
  if(E&&K.B.screen()==='enc'){if(E.hearts<herzen){herzen=E.hearts;m.nein=W.t;futterFlug(V(h.pos.x,h.pos.y+1.1,h.pos.z),ort(),'#d8d2c4')}if(E.phase!==phase){phase=E.phase;if(phase==='catching'){futterFlug(V(h.pos.x,h.pos.y+1.1,h.pos.z),ort(),'#ffd27a');setTimeout(()=>{m.hopp=W.t;funken(ort(),1.4)},650)}else if(phase==='caught'){funken(ort(),1.7);m.fang=W.t}else if(phase==='fled')m.flucht=W.t}}
  const t=W.t,y0=mitte.y;f.pos.y=y0;
  if(m.nein){const q=t-m.nein;if(q<.95)f.dreh+=Math.cos(q*21)*dt*6*(1-q/.95);else m.nein=0}
  if(m.hopp){f.pos.y=y0+Math.abs(Math.sin((t-m.hopp)*7))*.26;if(t-m.hopp>2.4)m.hopp=0}
  if(m.flucht){const q=t-m.flucht,k=Math.min(1,q/1.1);f.dreh+=winkel(w+Math.PI-f.dreh)*(1-Math.exp(-dt*14));f.pos.x=mitte.x-Math.sin(w)*k*4.5;f.pos.z=mitte.z-Math.cos(w)*k*4.5;f.pos.y=steh(f.pos.x,f.pos.z)+Math.abs(Math.sin(q*13))*.1;if(k>=1)f.sicht=false}
 };W.takt.push(takt);
 try{await warte(700);await kernFrei()}finally{W.takt.splice(W.takt.indexOf(takt),1);U.druck.value=1;U.gasse.value.set(0,0);const weg=m.flucht||m.fang;m.nein=m.hopp=m.flucht=m.fang=0;if(weg){m.weg=weg&&phase==='fled'?35:25;f.sicht=false;m.d.weg=true}f.pos.set(m.x,steh(m.x,m.z),m.z);f.neu=true;jetzt=null;schau(null);monStand()}
}
