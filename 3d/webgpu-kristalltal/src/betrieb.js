// Der Betrieb: alles, was sich in Kristalltal bewegt. Loren am Seil, Turmuhr und Glocke, die grosse Balkenwaage, Ionenpaar und Ionengitter auf dem Markt, die Sole im Becken und das Boot auf dem Solesee
// Was laeuft, haengt am Kapitel (stadt.info.kap, ablauf.js) und an den Reglern U.k1 bis U.k4: 1 = Loren fahren, 2 = Esse und Ionenpaar, 3 = Ionengitter (U.k3 von 0 bis 1: es waechst Schicht fuer Schicht), 4 = Waage im Gleichgewicht, Sole im Becken
import * as T from 'three/webgpu';
import {W,U,klemm,misch,sanft} from './welt.js';
import {stadt} from './stadt.js';
import {puff,spritzer} from './effekte.js';
export const betrieb={klang:null,paar:null,o2:null,zug:{s:50,v:0,ziel:50,halt:5,voll:true}};
   // paar, o2: Vorgabe der Szenen (szenen.js), wie weit das Ionenpaar da ist und ob der Sauerstoff schon auf der Waage liegt; sonst null
const Z=betrieb.zug,V=(x,y,z)=>new T.Vector3(x,y,z),HOCH=V(0,1,0),kap=()=>stadt.info.kap||1,ton=(n,p,v=1)=>betrieb.klang?.(n,p,v);   // ton.js haengt sich an klang(Name, Ort, Staerke)
// ---------- Loren: drei Wagen fahren voll aus dem Bergwerk zur Rampe und leer zurueck. s = Ort des vordersten Wagens auf dem Gleis (0 = Rampe draussen, am Ende die Halle) ----------
let bahn,L;const ABST=[0,2.36,4.72],TEMPO=2.3,RAMPE=1.7,A_=V(),B_=V(),C_=V(),X_=V(),Y_=V(),M_=new T.Matrix4();let HALLE=50;
export function gleis(s,p){let a=0,b=L.length-1;s=klemm(s,0,L[b]);while(b-a>1){const m=a+b>>1;L[m]<=s?a=m:b=m}const t=(s-L[a])/(L[b]-L[a]),P=bahn[a],Q=bahn[b];return p.set(misch(P[0],Q[0],t),misch(P[1],Q[1],t)+.14,misch(P[2],Q[2],t))}
betrieb.gleis=gleis;const wagenOrt=(g,s)=>{gleis(s-.55,A_);gleis(s+.55,B_);X_.subVectors(B_,A_).normalize();C_.crossVectors(X_,HOCH).normalize();Y_.crossVectors(C_,X_);g.position.lerpVectors(A_,B_,.5);g.quaternion.setFromRotationMatrix(M_.makeBasis(X_,Y_,C_))};
const imWeg=r=>{const h=U.held.value,s0=r>0?Z.s+ABST.at(-1)+1.4:Z.s-1.4;for(let q=0;q<5.5;q+=1){gleis(s0+r*q,A_);if(Math.hypot(h.x-A_.x,h.z-A_.z)<1.3&&Math.abs(h.y-A_.y)<2.2)return true}return false};
// Steht an dieser Stelle gerade ein Wagen? (spiel.js: niemand laeuft durch die Loren)
betrieb.belegt=(x,z,r=.32)=>{for(const g of betrieb.fahrzeuge||[]){const dx=x-g.position.x,dz=z-g.position.z;if(dx*dx+dz*dz>9)continue;X_.set(1,0,0).applyQuaternion(g.quaternion);if(Math.abs(dx*X_.x+dz*X_.z)<1.12+r&&Math.abs(dx*X_.z-dz*X_.x)<.70+r)return true}return false};
// Begegnung mit einem Stoffmon: Die Loren warten so lange. Stehen sie zu nah, warten sie an der Rampe draussen (umgesetzt, waehrend das Bild hell aufleuchtet)
betrieb.warte=P=>{Z.steht=!!P;if(P&&betrieb.fahrzeuge.some(g=>g.position.distanceTo(P)<11)){const da=gleis(RAMPE,C_).distanceTo(P)>16;Object.assign(Z,{s:da?RAMPE:HALLE,v:0,ziel:da?RAMPE:HALLE,halt:9,voll:!da});loren(0)}};
function loren(dt){
 const v=betrieb.fahrzeuge,l=betrieb.leer;
 if(Z.steht)Z.v=0;else if(kap()<2){Z.s=Z.ziel=HALLE;Z.v=0;Z.halt=4;Z.voll=true}
 else if(Z.halt>0){const m=Z.halt;Z.halt-=dt;const t=7;if(m>t&&Z.halt<=t){const drin=Z.s>HALLE-1;Z.voll=drin;for(const g of v){C_.copy(g.position);C_.y+=drin?1.5:.4;puff(C_,{s:.5,art:4,d:2.6})}ton(drin?'laden':'kippen',v[1].position)}
  if(Z.halt<=0){Z.ziel=Z.s>HALLE-1?RAMPE:HALLE;ton('signal',v[0].position)}}
 else{const d=Z.ziel-Z.s,r=Math.sign(d)||1,w=Math.abs(d);let soll=Math.min(TEMPO,Math.sqrt(.55*w)+.05);
  if(imWeg(r)){soll=0;if(!(Z.warte>W.t)){Z.warte=W.t+7;if(Math.abs(Z.v)>.3)ton('signal',v[r>0?2:0].position)}}
  Z.v+=klemm(r*soll-Z.v,-1.4*dt,1.4*dt);Z.s+=Z.v*dt;if(w<.06&&Math.abs(Z.v)<.35){Z.s=Z.ziel;Z.v=0;Z.halt=15}}
 for(let i=0;i<v.length;i++){wagenOrt(v[i],Z.s+ABST[i]);l[i].position.copy(v[i].position);l[i].quaternion.copy(v[i].quaternion);l[i].visible=!Z.voll;v[i].visible=Z.voll}
 const p=v[1].position;stadt.info.loren=[p.x,p.y+.5,p.z,Math.abs(Z.v)/TEMPO];
}
// ---------- Turmglocke: laeutet in den Szenen und danach alle paar Minuten von allein ----------
let glockeBis=-1,glockeA=-9,glockeN=0,pause=150;export const bimmeln=(s=9)=>{glockeA=W.t;glockeBis=W.t+s;glockeN=0};
export function betriebBau(szene){
 const i=stadt.info,lose=stadt.lose;i.kap||=1;bahn=i.bahn;L=[0];for(let k=1;k<bahn.length;k++)L.push(L[k-1]+Math.hypot(...[0,1,2].map(j=>bahn[k][j]-bahn[k-1][j])));HALLE=L.at(-1)-ABST.at(-1)-1.6;Z.s=Z.ziel=HALLE;
 betrieb.fahrzeuge=ABST.map(()=>lose('wagen'));betrieb.leer=ABST.map(()=>lose('wagen_leer'));W.takt.push(loren);
 // Turmuhr geht richtig: Morgen 7:10 Uhr, Mittag 12:05 Uhr, Abend 18:40 Uhr, Nacht 23:20 Uhr, von da an laeuft sie weiter
 const UHR={morgen:7.167,mittag:12.083,abend:18.667,nacht:23.333},vorn=w=>[i.uhr[0],i.uhr[1],i.uhr[2]+w],ug=lose('uhr_gross',vorn(.065)),uk=lose('uhr_klein',vorn(.045)),gl=lose('glocke',i.glocke);
 W.takt.push(dt=>{if(kap()>1&&(pause-=dt)<0){pause=200+Math.random()*160;if(W.t>glockeBis+3)bimmeln(8)}const h=(UHR[W.zeit]??7)+W.t/3600;ug.rotation.z=-(h%1)*Math.PI*2;uk.rotation.z=-(h%12)/12*Math.PI*2;
  const an=W.t<glockeBis+3,a=W.t-glockeA;if(an){const k=sanft(0,1.5,a)*(1-sanft(glockeBis,glockeBis+3,W.t));gl.rotation.x=Math.sin(a*3.1)*.62*k;const n=Math.floor((a*3.1+1.3)/Math.PI);if(n>glockeN){glockeN=n;if(k>.35)ton('glocke',V(...i.glocke),k)}}else gl.rotation.x=0});
 // Balkenwaage am Waagehaus: links (Norden) Magnesium, rechts Magnesiumoxid. Erst mit dem Sauerstoff auf der linken Schale stehen beide gleich. Sie schwingt wie ein Pendel ein, ein Windhauch haelt sie in Bewegung
 const wb=lose('waagebalken',i.waage),sl=lose('schale_l'),sr=lose('schale_r'),so=lose('schale_o'),[wx,wy,wz]=i.waage;let wt=.15,wv=0,wo=0;
 W.takt.push(dt=>{const da=(betrieb.o2??U.k4.value)>.5;if(da&&!wo&&W.t>1)wv-=.10;wo=da;for(let n=0;n<2;n++){const h=dt/2;wv+=(-(wt-(da?0:.15))*2.6-wv*.42+Math.sin(W.t*.9)*.010)*h;wt+=wv*h}wb.rotation.x=wt;
  const y=Math.sin(wt)*2.45,z=Math.cos(wt)*2.45,p=wv*.35;sl.position.set(wx,wy-.03+y,wz-z);sr.position.set(wx,wy-.03-y,wz+z);so.position.copy(sl.position);sl.rotation.x=so.rotation.x=p+Math.sin(W.t*.83)*.008;sr.rotation.x=p+Math.sin(W.t*.77+2)*.008;so.visible=da});
 betrieb.waage=()=>wt;
 // Marktplatz: nach Kapitel 2 schwebt das erste Ionenpaar auf dem Sockel. Nach Kapitel 3 waechst dort das Gitter aus drei Schichten und dreht sich langsam
 const [gx,gy,gz]=i.gitter,ip=lose('ionenpaar',[gx,gy+1.05,gz]),S_=[0,1,2].map(j=>lose('gitter'+j,[gx,gy+1.62,gz]));let gd=.5;
 W.takt.push(dt=>{gd+=dt*.16;const h=Math.sin(W.t*.8)*.05,w=U.k3.value*3;const da=betrieb.paar??U.k2.value;ip.visible=da>.02&&w<.02;if(ip.visible){const s=sanft(0,1,da);ip.scale.setScalar(Math.max(s,.01));ip.position.y=gy+1.05+h;ip.rotation.y=gd*1.6}
  S_.forEach((g,j)=>{const u=sanft(0,1,w-j);g.visible=u>.001;g.position.y=gy+1.62+h+(1-u)*2.6;g.scale.setScalar(misch(.55,1,u));g.rotation.y=gd+(1-u)*1.8})});
 betrieb.gitter=V(gx,gy+1.62,gz);
 // Gittermodell im Gitterwerk: das Gitter vom Markt noch einmal, kleiner. Es dreht sich langsam. Beim Ansehen (an) dreht man es mit dem Finger und trennt die drei Schichten (auf)
 const mo=new T.Group(),MS=[0,1,2].map(j=>{const g=lose('gitter'+j);mo.add(g);return g}),mq=new T.Quaternion(),me=new T.Euler(0,0,0,'YXZ');mo.position.set(...i.modell);mo.scale.setScalar(.38);mo.rotation.y=.5;mo.name='Gittermodell';szene.add(mo);let hand=0,weit=0;
 const md=betrieb.modell={an:false,auf:false,dreh(x,y){hand=3;mo.quaternion.premultiply(mq.setFromAxisAngle(A_.setFromMatrixColumn(W.kamera.matrixWorld,0),y*.009)).premultiply(mq.setFromAxisAngle(HOCH,x*.009))}};
 W.takt.push(dt=>{if(!(mo.visible=W.kamera.position.distanceTo(mo.position)<34))return;if((hand-=dt)<0)mo.quaternion.premultiply(mq.setFromAxisAngle(HOCH,dt*.22));if(!md.an){me.setFromQuaternion(mo.quaternion);const k=Math.exp(-dt*2);me.x*=k;me.z*=k;mo.quaternion.setFromEuler(me)}
  weit+=((md.an&&md.auf)-weit)*(1-Math.exp(-dt*3));MS.forEach((g,j)=>g.position.y=(j-1)*.70*weit)});
 // Solebecken fuellt sich, das Boot liegt auf dem unterirdischen Solesee
 const bw=lose('becken_wasser'),bo=lose('boot',[-53.1,11.74,-96.1]);W.takt.push(()=>{const k=U.k4.value;bw.visible=k>.01;bw.position.y=misch(7.9,i.becken[1],sanft(0,1,k));bo.position.y=11.74+Math.sin(W.t*.9)*.012;bo.rotation.set(Math.sin(W.t*.7)*.018,.16+Math.sin(W.t*.23)*.03,Math.sin(W.t*.55+1)*.008)});
 // Feuerschein (gelaende.js, schalenLicht): Es gibt nur einen Ort, deshalb gilt das Feuer, das der Kamera naeher ist. Dazwischen blendet es weich ueber
 const fe=V(...i.esse),fp=V(i.feuer[1][0]+.5,i.feuer[1][1]+.3,i.feuer[1][2]);fe.y+=.25;W.takt.push(()=>{const p=W.kamera.position,a=p.distanceTo(fe),b=p.distanceTo(fp);U.schaleOrt.value.copy(a<b?fe:fp);U.schale.value=.30*klemm(Math.abs(a-b)/5,0,1)*(a<b?U.k2.value:1)*U.fensterHell.value});
 // Esse: ab Kapitel 2 stieben immer wieder Funken in den Farben der Ionen auf (Natrium violett, Chlorid gruen wie im Gitter)
 const es=V(...i.esse);es.y+=.12;let fu=2,fn=0;W.takt.push(dt=>{if(U.k2.value<.5||(fu-=dt)>0||U.held.value.distanceTo(es)>48)return;fu=.9+Math.random()*2.4;spritzer(es,{weit:.62,n:.55,richt:[.5,1.1,0],farbe:fn++%2?[.62,.26,1.15]:[.30,1.10,.34]});if(Math.random()<.3)ton('hammer',es,.8)});
}
