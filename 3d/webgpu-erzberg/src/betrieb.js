// Der Betrieb: alles, was sich in Erzberg bewegt. Foerderung mit Seilscheiben und Trommel, Turmuhr und Schichtglocke, Wetterhahn, Erzbahn, Hammerwerk, Schraegaufzug, Magnetkran und der Abstich am Hochofen
// Was laeuft, haengt am Kapitel (stadt.info.kap, ablauf.js): 2 = Foerderung und Erzbahn, 3 = goldener Hahn, 4 = Hammerwerk, 5 = Bahn faehrt ueber die Bruecke, Abstiche, 6 = Kran raeumt auf
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,attribute,varying,uniform,mix,smoothstep,sin,abs,positionWorld,positionLocal,texture,normalize,cross,dFdx,dFdy,cameraViewMatrix,step,max} from 'three/tsl';
import {W,U,klemm,misch,sanft} from './welt.js';
import {S} from './schichten.js';
import {stadt} from './stadt.js';
import {puff,spritzer} from './effekte.js';
export const betrieb={klang:null,zug:{s:1.6,v:0,ziel:1.6,halt:5,voll:true,da:false}};
const Z=betrieb.zug,V=(x,y,z)=>new T.Vector3(x,y,z),HOCH=V(0,1,0),kap=()=>stadt.info.kap||1,ton=(n,p,v=1)=>betrieb.klang?.(n,p,v);   // ton.js haengt sich an klang(Name, Ort, Staerke)
// ---------- Erzbahn: Lok „Eisenhilde“ und fuenf Wagen fahren rueckwaerts in den Kessel und vorwaerts zur Huette ----------
let bahn,L;const ABST=[0,3.02,5.38,7.74,10.10,12.46],A_=V(),B_=V(),C_=V(),X_=V(),Y_=V(),M_=new T.Matrix4();
export function gleis(s,p){let a=0,b=L.length-1;s=klemm(s,0,L[b]);while(b-a>1){const m=a+b>>1;L[m]<=s?a=m:b=m}const t=(s-L[a])/(L[b]-L[a]),P=bahn[a],Q=bahn[b];return p.set(misch(P[0],Q[0],t),misch(P[1],Q[1],t)+.14,misch(P[2],Q[2],t))}
betrieb.gleis=gleis;const wagenOrt=(g,s)=>{gleis(s-.6,A_);gleis(s+.6,B_);X_.subVectors(B_,A_).normalize();C_.crossVectors(X_,HOCH).normalize();Y_.crossVectors(C_,X_);g.position.lerpVectors(A_,B_,.5);g.quaternion.setFromRotationMatrix(M_.makeBasis(X_,Y_,C_))};
const LADEN=14;let ENDE=[0,0];                                                                       // Halt im Kessel (Lok im Stollen), Halt vor der Luecke und am Erzbunker
const imWeg=r=>{const h=U.held.value,s0=r>0?Z.s+2.2:Z.s-ABST[5]-1.5;for(let q=0;q<6.5;q+=1){gleis(s0+r*q,A_);if(Math.hypot(h.x-A_.x,h.z-A_.z)<1.35&&Math.abs(h.y-A_.y)<2.2)return true}return false};
// Steht an dieser Stelle gerade ein Fahrzeug? (spiel.js: niemand laeuft durch den Zug)
betrieb.belegt=(x,z,r=.32)=>{if(!betrieb.fahrzeuge)return false;for(let i=0;i<6;i++){const g=betrieb.fahrzeuge[i],dx=x-g.position.x,dz=z-g.position.z;if(dx*dx+dz*dz>9)continue;X_.set(1,0,0).applyQuaternion(g.quaternion);const l=Math.abs(dx*X_.x+dz*X_.z),q=Math.abs(dx*X_.z-dz*X_.x);if(l<(i?1.12:1.85)+r&&q<.68+r)return true}return false};
// Begegnung mit einem Stoffmon: Der Zug wartet so lange. Steht er zu nah, wartet er auf dem Bahndamm (umgesetzt, waehrend das Bild hell aufleuchtet)
betrieb.warte=P=>{Z.steht=!!P;if(P&&kap()>1&&betrieb.fahrzeuge.some(g=>g.position.distanceTo(P)<11)){Object.assign(Z,{s:95,v:0,ziel:LADEN,halt:0,voll:false});zug(0)}};
function zug(dt){
 const k=kap(),v=betrieb.fahrzeuge,l=betrieb.leer,ende=ENDE[k>4?1:0];
 if(Z.steht)Z.v=0;else if(k<2){Z.s=Z.ziel=LADEN;Z.v=0;Z.halt=4;Z.voll=true}
 else if(Z.halt>0){const m=Z.halt;Z.halt-=dt;const t=6;if(m>t&&Z.halt<=t){const heim=Z.s<LADEN+1;Z.voll=heim;for(let i=1;i<6;i++){v[i].getWorldPosition(C_);C_.y+=heim?1.5:.3;puff(C_,{s:.55,art:3,d:3.2})}ton(heim?'laden':'kippen',C_)}
  if(Z.halt<=0){Z.ziel=Z.s<LADEN+1?ende:LADEN;v[0].getWorldPosition(C_);C_.y+=2.3;puff(C_,{s:.7,art:1,d:3});ton('pfiff',C_)}}
 else{const d=Z.ziel-Z.s,r=Math.sign(d)||1,w=Math.abs(d);let soll=Math.min(3.3,Math.sqrt(.62*w)+.05);
  if(imWeg(r)){soll=0;if(!(Z.warte>W.t)){Z.warte=W.t+7;if(Math.abs(Z.v)>.3){v[0].getWorldPosition(C_);ton('pfiff',C_)}}}
  Z.v+=klemm(r*soll-Z.v,-1.5*dt,1.5*dt);Z.s+=Z.v*dt;if(w<.06&&Math.abs(Z.v)<.35){Z.s=Z.ziel;Z.v=0;Z.halt=14}
  Z.dampf=(Z.dampf||0)-dt*(Math.abs(Z.v)+.4);if(Z.dampf<0){Z.dampf=1.15;C_.set(1.05,2.36,0).applyQuaternion(v[0].quaternion).add(v[0].position);puff(C_,{s:.62,art:1,d:3.6});ton('tschuff',C_,klemm(Math.abs(Z.v)/3,.25,1))}}
 for(let i=0;i<6;i++)wagenOrt(v[i],Z.s-ABST[i]);
 for(let i=0;i<5;i++){const g=l[i],h=v[i+1];g.position.copy(h.position);g.quaternion.copy(h.quaternion);g.visible=!Z.voll;h.visible=Z.voll}
 const p=v[0].position;stadt.info.lok=[p.x,p.y+1,p.z,Math.abs(Z.v)/3.3];
}
// ---------- Foerderung: Trommel zieht den einen Korb hoch und laesst den anderen hinunter ----------
const HUB={t:22,w:0,v:0};
// ---------- Schichtglocke: laeutet in den Szenen und danach alle paar Minuten von allein ----------
let glockeBis=-1,glockeA=-9,glockeN=0,schicht=150;export const bimmeln=(s=9)=>{glockeA=W.t;glockeBis=W.t+s;glockeN=0};
// ---------- Abstich: das Eisen laeuft durch die Rinne in die Masselformen; vorn = wie weit (m), hell = Glut. Dazwischen glueht der letzte Guss dunkelrot weiter (REST) ----------
const REST=.17,vorn=uniform(0),hell=uniform(REST),AB={t:-1,dauer:46,pause:70};
export const abstich=(dauer=46)=>{AB.t=0;AB.dauer=dauer};betrieb.abstich=abstich;
function gussBau(szene){
 const R=stadt.info.rinne,P=[],E=[],I=[],q=(a,b,br,s0,s1,quer)=>{const n=P.length/3;for(const [p,s] of [[a,s0],[b,s1]])for(const k of [-1,1]){P.push(p[0]+(quer?k*br:0),p[1],p[2]+(quer?0:k*br));E.push(s,k,quer?1:0)}I.push(n,n+1,n+2,n+1,n+3,n+2)};let s=0;
 for(let i=1;i<R.length;i++){const a=R[i-1],b=R[i],l=Math.hypot(b[0]-a[0],b[1]-a[1]);q([a[0],a[1]-.06,a[2]],[b[0],b[1]-.06,b[2]],.27,s,s+l);s+=l}
 for(const [x,y,z] of stadt.info.formen||[]){const s0=1.6+(81.6-x);for(const k of [-1,1]){const lang=(k<0&&x>70)||k>0?7.4:4.4,y0=y+.02;q([x,y0,z+k*.42],[x,y0,z+k*lang],.13,s0,s0+lang*1.15,true);for(let j=0;j<9;j++){const u=1.35+j*.68+.34;if(u+.3<lang)for(const e of [-1,1])q([x+e*.32,y0-.01,z+k*u],[x+e*1.30,y0-.01,z+k*u],.21,s0+u*1.15+.3,s0+u*1.15+1.6)}}}
 for(let i=0;i<I.length;i+=3){const a=I[i]*3,b=I[i+1]*3,c=I[i+2]*3,n=(P[b+2]-P[a+2])*(P[c]-P[a])-(P[b]-P[a])*(P[c+2]-P[a+2]);if(n<0){const t=I[i+1];I[i+1]=I[i+2];I[i+2]=t}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('guss',new T.Float32BufferAttribute(E,3));g.setIndex(I);
 const m=new T.MeshBasicNodeMaterial({fog:false}),e=varying(attribute('guss','vec3'),'vGuss');
 m.colorNode=Fn(()=>{const hell_=mix(float(REST),hell,step(e.x,vorn)).toVar(),t=U.zeit,p=positionWorld.xz,n=S.r.sample(vec2(p.x.mul(.45).add(t.mul(.42)),p.y.mul(.9))).r.mul(.6).add(S.r.sample(p.mul(1.7).add(vec2(t.mul(.25),0))).g.mul(.4)).toVar(),kante=smoothstep(1,.55,abs(e.y)),kr=smoothstep(.34,.62,n.add(hell_.mul(.35)).sub(.18)).toVar(),spitze=smoothstep(1.3,0,vorn.sub(e.x));
  return mix(vec3(.05,.012,.006),mix(vec3(1.5,.20,.015),vec3(3.6,1.75,.55),kr.mul(kante)),smoothstep(0,.35,hell_.mul(kr.mul(.6).add(.55)))).mul(hell_.mul(.9).add(.1)).add(vec3(2,.8,.2).mul(spitze).mul(step(e.x,vorn)).mul(max(hell.sub(REST),0))).mul(U.fensterHell.mul(1.5).add(.2))})();
 const x=new T.Mesh(g,m);x.name='Guss';szene.add(x);return x;
}
// Bergmannsfahne auf dem Foerderturm: Schwarz ueber Gruen, darauf golden Schlaegel und Eisen. Im dichten Nebel haengt sie fast schlaff
function fahne(szene,o){
 const c=document.createElement('canvas');c.width=384;c.height=240;const g=c.getContext('2d');g.fillStyle='#17150f';g.fillRect(0,0,384,120);g.fillStyle='#0e6a33';g.fillRect(0,120,384,120);g.fillStyle='#e6b033';
 for(const q of [-1,1]){g.save();g.translate(192,124);g.rotate(q*Math.PI/4);g.fillRect(-6,-74,12,156);g.beginPath();for(const [x,y] of q>0?[[-31,-92],[31,-92],[31,-60],[-31,-60]]:[[-26,-90],[12,-92],[46,-74],[12,-60],[-26,-62]])g.lineTo(x,y);g.fill();g.restore()}
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;const nx=16,ny=6,L=2.9,H=1.8,p=[],u=[],ix=[];
 for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){p.push(...o);u.push(i/nx,1-j/ny)}for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=j*(nx+1)+i;ix.push(a,a+nx+1,a+1,a+1,a+nx+1,a+nx+2)}
 const ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(p,3));ge.setAttribute('uv',new T.Float32BufferAttribute(u,2));ge.setIndex(ix);const m=new T.MeshStandardNodeMaterial({side:T.DoubleSide,roughness:.85,metalness:0}),e=attribute('uv','vec2');
 m.positionNode=Fn(()=>{const s=e.x.toVar(),h=float(1).sub(e.y),t=U.zeit,w=normalize(vec3(U.wind.x,0,U.wind.z)),q=vec3(w.z.negate(),0,w.x),a=sin(s.mul(8.5).sub(t.mul(6.4)).add(h.mul(.9))).mul(s.mul(.20).add(.015)).add(sin(s.mul(17).sub(t.mul(10))).mul(s).mul(.045));
  const weht=w.mul(s.mul(L*.965)).add(q.mul(a)).add(vec3(0,h.mul(H).negate().sub(s.mul(s).mul(.24)).add(sin(t.mul(2.1).add(s.mul(3))).mul(s).mul(.08)),0)),matt=w.mul(s.mul(L*.24)).add(q.mul(sin(s.mul(15).add(h.mul(2)).add(t.mul(.6))).mul(.08).mul(s.add(.2)))).add(vec3(0,h.mul(H*.94).negate().sub(s.mul(L*.60)),0));return positionLocal.add(mix(weht,matt,smoothstep(.5,1.,U.dunst)))})();
 m.colorNode=texture(tx).rgb;const P=positionWorld;m.normalNode=normalize(cameraViewMatrix.mul(vec4(normalize(cross(dFdx(P),dFdy(P))),0)).xyz);const x=new T.Mesh(ge,m);x.name='Fahne';x.castShadow=true;x.frustumCulled=false;szene.add(x);
}
export function betriebBau(szene){
 const i=stadt.info,lose=stadt.lose;bahn=i.bahn;L=[0];for(let k=1;k<bahn.length;k++)L.push(L[k-1]+Math.hypot(...[0,1,2].map(j=>bahn[k][j]-bahn[k-1][j])));ENDE=[i.luecke[0]-3.4,L.at(-1)-2.6];i.kap||=1;
 betrieb.fahrzeuge=[lose('lok'),...ABST.slice(1).map(()=>lose('wagen'))];betrieb.leer=ABST.slice(1).map(()=>lose('wagen_leer'));Z.s=Z.ziel=LADEN;
 fahne(szene,i.fahne);
 // Foerderung
 const s0=lose('seilscheibe',i.scheiben[0]),s1=lose('seilscheibe',i.scheiben[1]),tr=lose('trommel',i.trommel);
 W.takt.push(dt=>{const an=U.k1.value;{const v=HUB.t%28;HUB.t=(HUB.t+dt)%56;if(an>.5&&v<26.4&&HUB.t%28>=26.4)ton('signal',V(...i.trommel))}const h=HUB.t%28,r=HUB.t<28?1:-1;HUB.v=h<20?Math.sin(h/20*Math.PI)**.6*5.2*r*an:0;HUB.w+=HUB.v*dt;s0.rotation.z=HUB.w/2.5;s1.rotation.z=-HUB.w/2.5;tr.rotation.z=HUB.w/1.25;i.hub=[i.scheiben[0][0],i.scheiben[0][1],i.scheiben[0][2],Math.abs(HUB.v)/5.2]});
 // Turmuhr geht richtig: Morgen 7:10 Uhr, Mittag 12:05 Uhr, Abend 18:40 Uhr, Nacht 23:20 Uhr, von da an laeuft sie weiter
 const UHR={morgen:7.167,mittag:12.083,abend:18.667,nacht:23.333},vorn_=w=>[i.uhr[0],i.uhr[1],i.uhr[2]+w],ug=lose('uhr_gross',vorn_(.10)),uk=lose('uhr_klein',vorn_(.082)),gl=lose('glocke',i.glocke);
 W.takt.push(dt=>{if(kap()>1&&(schicht-=dt)<0){schicht=200+Math.random()*160;if(W.t>glockeBis+3)bimmeln(8)}const h=(UHR[W.zeit]??7)+W.t/3600;ug.rotation.z=-(h%1)*Math.PI*2;uk.rotation.z=-(h%12)/12*Math.PI*2;
  const an=W.t<glockeBis+3,a=W.t-glockeA;if(an){const k=sanft(0,1.5,a)*(1-sanft(glockeBis,glockeBis+3,W.t));gl.rotation.x=Math.sin(a*3.1)*.75*k;const n=Math.floor((a*3.1+1.3)/Math.PI);if(n>glockeN){glockeN=n;if(k>.35)ton('glocke',V(...i.glocke),k)}}else gl.rotation.x=0});
 // Wetterhahn: neu vergoldet nach Kapitel 2, schaut in den Wind
 const ha=lose('wetterhahn',i.hahn);betrieb.hahn=ha;W.takt.push(()=>{ha.visible=U.k2.value>.5;ha.rotation.y=-2.79+Math.sin(W.t*.31)*.22+Math.sin(W.t*1.3)*.05});
 W.takt.push(zug);
 // Hammerwerk: das Wasserrad hebt den Hammer, dann faellt er
 const ra=lose('muehlrad',i.muehlrad),ho=lose('hammer',i.hammer.lager),hm=ho.children[0],hi=new T.Group();ho.rotation.y=-Math.PI/2;ho.add(hi);for(const c of [...ho.children])if(c!==hi)hi.add(c);const amb=V(...i.hammer.funke);let hp=0,ha_=0;
 W.takt.push(dt=>{const k=(ha_+=klemm(+(kap()>3)-ha_,-.5*dt,.5*dt));ra.rotation.x-=dt*.9*k;const v=hp;hp=(hp+dt*k/1.75)%1;const a=hp<.58?sanft(0,.58,hp)*.27:hp<.70?.27*(1-((hp-.58)/.12)**2):hp<.80?.02*Math.sin((hp-.70)/.10*Math.PI):0;hi.rotation.x=-a;if(k>.4&&v<.70&&hp>=.70){spritzer(amb,{weit:.75,n:.8});ton('hammer',amb)}i.hammerAn=k});
 // Schraegaufzug: Kuebel mit Erz, Koks und Kalk faehrt zur Gicht, kippt und faehrt leer zurueck
 const kb=lose('kuebel'),ka=V(...i.kuebel[0]),ke=V(...i.kuebel[1]),nei=-Math.atan2(ke.y-ka.y,ke.z-ka.z);let kt=10;
 W.takt.push(dt=>{const v=kt;kt=(kt+dt)%62;const s=kt<27?sanft(2,27,kt):kt<33?1:1-sanft(33,55,kt);kb.position.lerpVectors(ka,ke,s);kb.rotation.x=nei+.85*sanft(27,28.4,kt)*(1-sanft(31,32.6,kt));i.kuebelOrt=[kb.position.x,kb.position.y,kb.position.z,kt>2&&kt<27||kt>33&&kt<55?1:0];if(v<28.6&&kt>=28.6){C_.copy(ke);C_.y+=1.4;puff(C_,{s:1.1,art:3,d:4});puff(C_,{s:1.5,art:2,d:5});ton('kippen',C_,.7)}});
 // Magnetkran
 const ar=lose('kranarm',i.kran),mg=lose('magnet'),la=lose('last'),se=new T.Mesh(new T.CylinderGeometry(.028,.028,1,6),new T.MeshStandardNodeMaterial({color:0x1b1b1d,roughness:.5}));se.castShadow=true;szene.add(se);
 const HOL=Math.atan2(8.2,-8.1),AB_=Math.atan2(-9.4,5.6),K=[[0,HOL,4.6,0],[4,HOL,10.5,0],[5.5,HOL,10.5,1],[10,HOL,4.4,1],[21,AB_,4.4,1],[25,AB_,9.0,1],[26,AB_,9.0,0],[30,AB_,4.4,0],[41,HOL,4.6,0]],f=betrieb.kran={t:0,winkel:1.75,seil:7.6,ort:mg.position,last:false,frei:false};
 W.takt.push(dt=>{if(!f.frei){if(kap()>5){const v=f.t;f.t=(f.t+dt)%41;let j=0;while(K[j+1][0]<=f.t)j++;const a=K[j],b=K[j+1],u=sanft(a[0],b[0],f.t);f.winkel=misch(a[1],b[1],u);f.seil=misch(a[2],b[2],u);const l=!!a[3];if(l!==f.last){ton(l?'magnet':'schrott',mg.position);if(!l)puff(C_.copy(mg.position).setY(mg.position.y-1.6),{s:.7,art:3,d:3})}f.last=l;i.kranAn=1}else{f.winkel=1.75+Math.sin(W.t*.05)*.02;f.seil=7.6;f.last=true;i.kranAn=0}}
  const c=Math.cos(f.winkel),s=Math.sin(f.winkel),px=i.kran[0]+c*11.2+s*.45,pz=i.kran[2]+s*11.2-c*.45,py=i.kran[1]+3.05,w=Math.sin(W.t*1.1)*.012*f.seil/5;ar.rotation.y=-f.winkel;mg.position.set(px+w,py-f.seil,pz+w*.6);la.position.copy(mg.position);la.position.y-=1.36;la.rotation.y=mg.rotation.y=-f.winkel;la.visible=f.last;se.position.set(px+w/2,py-f.seil/2,pz+w*.3);se.scale.y=f.seil});
 // Abstich: alle paar Minuten, sobald Kapitel 4 geschafft ist
 gussBau(szene);const tap=V(...i.abstich),lang=1.6+81.6-66;let sp=0;
 W.takt.push(dt=>{i.guss=U.abstich.value;if(AB.t<0){if(kap()>4&&(AB.pause-=dt)<0){abstich();AB.pause=95}else{hell.value=Math.max(REST,hell.value-dt*.05);U.schale.value=hell.value*.55;U.abstich.value=0;return}}
  AB.t+=dt;const t=AB.t,d=AB.dauer;vorn.value=t<1?0:(t-1)*1.35+2;if(t<=d)hell.value=Math.max(REST,sanft(.4,2.5,t));U.abstich.value=sanft(0,2,t)*(1-sanft(d-5,d,t));U.schale.value=hell.value*1.35;
  if((sp-=dt)<0&&t<d-3){sp=.30;spritzer(tap,{weit:1.5,richt:[-1.5,.4,0],n:1});if(Math.random()<.35)puff(C_.copy(tap).add(V(-1,.8,0)),{s:1.4,art:2,d:6})}
  if(t>d){AB.t=-1}});
}
