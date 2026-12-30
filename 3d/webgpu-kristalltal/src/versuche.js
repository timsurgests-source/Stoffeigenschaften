// Salzlabor: die acht Versuche als Aufbau. Jeder Aufbau haengt nur vom Fortschritt p (0…1) ab; Zeiten und Verlauf sind dieselben wie in der Zeichnung des 2D-Spiels (dort saltScene)
// teile = Schilder vor dem Versuch, ende = Schilder danach (nur, was man sieht), hell = Raumlicht (kleiner = abgedunkelt), hof = Versuch an seinem Ort in der Stadt (labor.js geht dafuer dorthin)
import * as T from 'three/webgpu';
import {vec2,vec3,vec4,float,abs,step,max,mix,pow,dot,clamp,length,normalize,smoothstep,cameraViewMatrix,cameraPosition,positionLocal,positionWorld,normalWorldGeometry,uniform,uv} from 'three/tsl';
import {W,U,klemm,zufall} from './welt.js';
import {puff} from './effekte.js';
import {stadt} from './stadt.js';
import {S} from './schichten.js';
import {V,dreh,Bau,Dampf,flamme,kristall,lupenGrund,lupenStahl,Wuerfelchen} from './stoffe.js';
import {Flamme,Schein,Glutfunken,Brenngut,mitZeit,flacker} from './feuer.js';
import {lin,auf,bogen,misch,STAHL,LACK,MESSING,HOLZ,ROT,BLAU,KOHLE,PORZELLAN,Aufbau,stativ,klemme,brenner,punkt,kasten,einrahmen,karte,anzeige,waage,netzgeraet,gluehlampe,abzug,dreifuss,gluehtiegel,saeule,gasglas,feuerzeug,zange} from './geraete.js';
export {einrahmen};
import {Ton} from './ton.js';
const PI=Math.PI,WARM=[1,.60,.25],GELB=[1,.60,.10],KUPFER=[.93,.40,.21],MGO=[.84,.84,.82],NA=[.24,.085,.62],CL=[.045,.42,.10];
// ---------- kleiner Haufen Pulver, z. B. im Tiegel ----------
function haufen(R,h,saat=5){const n=40,m=12,P=[0,h,0],I=[],q=zufall(saat),w=[...Array(5)].map(()=>[q()*6.3,(q()-.5)*620,(q()-.5)*620]);for(let j=1;j<=m;j++)for(let i=0;i<n;i++){const a=i/n*PI*2,r=R*j/m,x=Math.cos(a)*r,z=Math.sin(a)*r;let y=h*(1-(j/m)**1.7);for(const [b,c,d] of w)y+=Math.sin(x*c+z*d+b)*R*.018*(1-(j/m)**4);P.push(x,y,z)}for(let i=0;i<n;i++)I.push(0,1+(i+1)%n,1+i);for(let j=0;j<m-1;j++)for(let i=0;i<n;i++){const a=1+j*n+i,b=1+j*n+(i+1)%n;I.push(a,b,a+n,b,b+n,a+n)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();return g}
const pulver=(R,h,saat,c=MGO)=>new Brenngut(mitZeit(haufen(R,h,saat),()=>0),{c0:c,c1:c,rm:[.90,0,.90,0],koern:46,band:.2});
// Weg eines Koernchens: faellt von a nach z und bleibt liegen; t = 0…1
const fall=(a,z,t)=>[misch(a[0],z[0],t),misch(a[1],z[1],t*t),misch(a[2],z[2],t)];
// ---------- Kugelmodell vom Ionengitter: + und - stehen immer zum Betrachter hin ----------
function ionen(n,r,farbe,plus){const m=new T.MeshStandardNodeMaterial({roughness:.30}),q=abs(cameraViewMatrix.mul(vec4(normalWorldGeometry,0)).xy),b=step(q.x,.42).mul(step(q.y,.105)),z=plus?max(b,step(q.y,.42).mul(step(q.x,.105))):b;m.colorNode=mix(vec3(...farbe),vec3(.92),z);const x=new T.InstancedMesh(new T.SphereGeometry(r,28,20),m,n);x.castShadow=x.receiveShadow=true;x.frustumCulled=false;return x}
// bewegliches Teil der Stadt (Eisblock, Wasser …), gehoert solange zum Versuch
const ausStadt=(A,n)=>{const g=stadt.lose(n);g.traverse(o=>{if(o.geometry)o.geometry.geteilt=true});A.gruppe.add(g);return g};
// klares Wasser in der Stadt: flache Scheibe mit Radius 1; pfuetze = unregelmaessiger, weicher Rand
const _was={};function wasser(pfuetze){const m=_was[+pfuetze]||=(()=>{const m=new T.MeshStandardNodeMaterial({transparent:true,depthWrite:false,roughness:.06}),q=positionLocal.xz,w=S.r.sample(positionWorld.xz.mul(2.3).add(U.zeit.mul(.02))).rg.sub(.5).mul(.16),f=pow(float(1).sub(clamp(normalize(cameraPosition.sub(positionWorld)).y,0,1)),3),a=mix(.30,.80,f);m.colorNode=vec3(.26,.40,.45);m.normalNode=normalize(cameraViewMatrix.mul(vec4(normalize(vec3(w.x,1,w.y)),0)).xyz);m.opacityNode=pfuetze?a.mul(smoothstep(1,.88,length(q).add(S.r.sample(q.mul(.27)).r.sub(.5).mul(.55)).add(.10))):a;return m})(),g=new T.CircleGeometry(1,56);g.rotateX(-PI/2);const x=new T.Mesh(g,m);x.receiveShadow=true;x.renderOrder=3;return x}
const _m=new T.Matrix4(),_q=new T.Quaternion(),_eins=V(1,1,1);
export const VERSUCHE={
 // ---------- Kapitel 1 ----------
 // Salz rieselt auf schwarze Schalen. Durch die Stativlupe sieht man: lauter kleine Wuerfel. Unter der Nadel bricht einer in kleinere Wuerfel
 kristalle(){
  const A=new Aufbau(6.5,[-.234,.234,-.052,.290],[0,.50]),{b,gl}=A,R=.082,LY=.205,LZ=.020,NI=.50,BY=.116,X=[-.116,.116],n=V(0,Math.sin(NI),Math.cos(NI)),hoch=V(0,Math.cos(NI),-Math.sin(NI)),quer=new T.Quaternion().setFromUnitVectors(V(0,0,1),n),steh=new T.Quaternion().setFromUnitVectors(V(0,1,0),n),lm=[];
  stativ(b,0,-.125,.300);b.kiste(.022,.026,.022,V(0,LY+.034,-.125),LACK,.38,.5);
  const u=m=>{m.castShadow=false;lm.push(m);A.dazu(m);return m},sk=[],kr=[];
  X.forEach((x,k)=>{const s=Math.sign(x),c=V(x,LY,LZ);
   b.add(new T.TorusGeometry(R+.0030,.0048,14,72),MESSING,.26,1,new T.Matrix4().compose(c,quer,_eins));b.rohr([V(0,LY+.034,-.125),V(s*.010,LY+.034,-.090),V(s*.022,LY+.016,-.035),V(x-s*(R+.005),LY,LZ)],.0042,STAHL,.24,1,26);b.add(new T.SphereGeometry(.0072,16,12),MESSING,.3,1,new T.Matrix4().makeTranslation(x-s*(R+.006),LY,LZ));
   gl.add(dreh([[0,-.0110],[R*.35,-.0097],[R*.60,-.0070],[R*.80,-.0040],[R,-.0010],[R,.0010],[R*.80,.0040],[R*.60,.0070],[R*.35,.0097],[0,.0110]],64),undefined,new T.Matrix4().compose(c,steh,_eins));
   b.dreh([[0,0],[.040,0],[.0420,.0012],[.0420,.0060],[.0400,.0066],[.0385,.0040],[0,.0040]],V(x,0,.048),[.020,.022,.025],.50,0,undefined,44);
   // was man durch die Linse sieht: schwarzer Grund und Kristalle, so gross wie Spielwuerfel
   const g=lupenGrund(.34,.90);g.position.set(x,BY,-.360);u(g);
   [[250,120,26],[320,100,20],[380,140,30],[260,200,22],[330,180,34],[400,220,18],[290,250,16],[210,160,14],[360,260,20]].forEach(([a,o,g_],i)=>{const r=zufall(i*7+k*131+5),U=(a-320)/120*(k?-1:1)*R*.90,H=-(o-170)/120*R*.90,q=c.clone().addScaledVector(V(1,0,0),U).addScaledVector(hoch,H),s=g_/120*R*(k?1.20:1.32),h=s*(k?.80+r()*.32:.94+r()*.12);q.addScaledVector(n,-(q.y-BY-h/2)/n.y);
    const m=u(kristall(s,h,s*(k?.82+r()*.36:.95+r()*.10),{trueb:k?.34+r()*.18:.10+r()*.10}));kr.push({m,o:q,gier:(r()-.5)*1.5+.4,t0:.10+.6*(i+k*.5)/9.5,r:[r(),r(),r()],gross:!k&&i===4})})});
  // der grosse Kristall links zerbricht in vier kleinere Quader
  const G=kr.find(q=>q.gross),sg=G.m.scale.clone(),st=[[-1,-1],[1,-1],[-1,1],[1,1]].map(([i,j])=>({m:u(kristall(sg.x*(i<0?1.12:.86),sg.y*(j<0?1.98:1.92),sg.z*(j<0?1.06:.92),{trueb:.12})),i,j}));
  // Nadel: in der Lupe riesig, darunter die echte
  const nk=new T.CylinderGeometry(.0105,.0009,.150,20);nk.translate(0,.075,0);const nm=lupenStahl(nk),ri=V(.52,.80,.02).normalize();nm.quaternion.setFromUnitVectors(V(0,1,0),ri);u(nm);
  const nd=new T.Group(),nb=new Bau(),nr=V(.62,.55,.42).normalize();nb.stab(V(0,0,0),nr.clone().multiplyScalar(.050),.0002,STAHL,.25,1,.0008);nb.stab(nr.clone().multiplyScalar(.050),nr.clone().multiplyScalar(.165),.0034,HOLZ,.55,0,.0044,18);nd.add(nb.netz());A.dazu(nd);
  // zwei Loeffelspatel streuen Salz, auf den Schalen liegen echte Koernchen
  for(const s of [-1,1]){const q=new T.Group(),k=new Bau();k.stab(V(s*.020,.0015,0),V(s*.150,.012,.012),.0022,STAHL,.25,1);const g=new T.SphereGeometry(.0125,20,10,0,PI*2,PI*.62,PI*.38);g.scale(1.5,.55,1);k.add(g,STAHL,.25,1,new T.Matrix4().makeTranslation(0,.0070,0));q.add(k.netz());q.userData.s=s;A.dazu(q);sk.push(q)}
  const ko=new Wuerfelchen(330);A.dazu(ko);
  A.teile=[['Kochsalz',[X[0],LY-.02,LZ]],['Kaliumchlorid',[X[1],LY-.02,LZ]]];A.ende=[['kleine Würfel mit glatten Flächen',[X[0]-.02,LY+.095,LZ]],['ebenfalls Würfel',[X[1],LY+.095,LZ]],['in kleinere Würfel zerbrochen',[X[0]+.02,LY-.090,LZ+.03]]];A.klang=[['rieseln',.08,.68]];A.knall=[[.845,()=>Ton.probe('klirren',{v:.05,k:2.6})]];const w=V(0,0,0),wn=V(0,0,0);
  return A.fertig(p=>{wn.copy(n).transformDirection(A.gruppe.matrixWorld);const bo=A.gruppe.localToWorld(w.set(0,BY,0)).y;for(const m of lm){A.gruppe.localToWorld(w.set(m.position.x<0||m===nm?X[0]:X[1],LY,LZ));m.userData.linse.set(w.x,w.y,w.z,R-.001);m.userData.achse.set(wn.x,wn.y,wn.z,bo)}
   const an=auf(.0,.08,p)*(1-auf(.70,.76,p));sk.forEach((q,i)=>{const x=X[i],s=q.userData.s,ruck=p>.08&&p<.70?Math.max(0,Math.sin(W.t*23))*.0016:0;q.position.set(misch(x+s*.20,x+s*.004,an),.058+ruck+.02*(1-an),.052);q.rotation.x=.35*an});
   ko.setze((i,r)=>{const x=X[i%2],t0=.09+.60*((i>>1)/165),t=klemm((p-t0)/.045,0,1);if(!t)return null;const a=r[1]*6.28,q=.030*Math.sqrt(r[2]);return[...fall([x+(r[3]-.5)*.012,.060,.052],[x+Math.cos(a)*q,.0046,.048+Math.sin(a)*q],t),.00065+r[0]*.00075,(1-t)*5,r[3]*6,(1-t)*4]});
   for(const q of kr){const t=klemm((p-q.t0)/.075,0,1),f=1-(1-t)**2,h=.115*(1-t)**2+(t<1?.006*Math.abs(Math.sin(t*9)):0);q.m.visible=t>0&&!(q.gross&&p>.845);q.m.position.set(q.o.x,q.o.y+h,q.o.z);q.m.rotation.set((1-f)*(2+q.r[0]*3),q.gier+(1-f)*2*(q.r[1]-.5),(1-f)*(q.r[2]-.5)*5)}
   const d=auf(.76,.845,p),e=auf(.845,.92,p),c=Math.cos(G.gier),s=Math.sin(G.gier);for(const {m,i,j} of st){m.visible=p>.845;const ox=i*sg.x*(.50+.62*e),oz=j*sg.z*(.50+.70*e);m.position.set(G.o.x+ox*c+oz*s,G.o.y,G.o.z-ox*s+oz*c);m.rotation.y=G.gier+e*(i*.22+j*.12)}
   const weg=auf(.93,.99,p);nm.visible=p>.70;nm.position.set(G.o.x,G.o.y+sg.y-.006*bogen(.835,.90,p),G.o.z).addScaledVector(ri,.060*(1-d)+.075*weg);nd.visible=p>.70;const z=auf(.70,.78,p)*(1-weg);nd.position.set(misch(X[0]+.10,X[0]+.002,z),misch(.09,.0050,z),misch(.10,.050,z));A.hell=.92});
 },
 // Vier Proben, vier Stromkreise: Nur in der Salzloesung leuchtet die Lampe
 leitfest(){
  const A=new Aufbau(7.5,[-.290,.290,-.012,.395],[.0,.13]),{b}=A,X=[-.210,-.070,.070,.210],N=['festes Kochsalz','dest. Wasser','Salzlösung','Zuckerlösung'],K=X.map(x=>A.gef('becher',x)),za=-.100,yb=.302;
  for(const s of [-1,1]){stativ(b,s*.296,za,.345);b.kiste(.022,.026,.026,V(s*.296,yb,za),LACK,.38,.5)}b.stab(V(-.315,yb,za),V(.315,yb,za),.0048,STAHL,.20,1);
  const L=X.map((x,i)=>{b.kiste(.018,.022,.020,V(x,yb,za),LACK,.38,.5);b.stab(V(x,yb,za),V(x,yb,-.046),.0040,STAHL,.24,1);b.kiste(.015,.018,.015,V(x,yb,-.043),LACK,.38,.5);
   const G=new T.Group(),k=new Bau();for(const s of [-1,1]){k.stab(V(s*.0135,0,0),V(s*.0135,.158,0),.0040,KOHLE,.55,.1);k.stab(V(s*.0135,.152,0),V(s*.0135,.163,0),.0052,MESSING,.3,1)}kasten(k,.062,.020,.030,.003,V(0,.172,0),[.055,.10,.17],.42,0);
   kasten(k,.027,.046,.018,.002,V(0,.190,-.026),[.08,.085,.09],.45,.2);kasten(k,.0272,.016,.0182,.0015,V(0,.206,-.026),[.62,.36,.05],.45,.2);k.stab(V(0,.176,-.043),V(0,.345,-.043),.0036,STAHL,.24,1);k.stab(V(0,.176,-.043),V(0,.176,-.030),.0036,STAHL,.24,1);
   k.rohr([V(-.0135,.160,.004),V(-.030,.165,.020),V(-.034,.185,.012),V(-.014,.189,.006)],.0014,ROT,.45,0,22);k.rohr([V(.0135,.160,.004),V(.030,.165,.020),V(.034,.192,-.004),V(.0135,.206,-.020)],.0014,BLAU,.45,0,22);G.add(k.netz());A.dazu(G);G.position.x=x;karte(A,x,0,.078,N[i],.104,.026);return{G,an:gluehlampe(A,G,0,.182,0)}});
  A.teile=N.map((t,i)=>[t,[X[i],.075,.03]]);A.ende=[['bleibt dunkel',[X[0],.262,0]],['bleibt dunkel',[X[1],.262,0]],['leuchtet',[X[2],.262,0]],['bleibt dunkel',[X[3],.262,0]]];A.knall=[[.50,()=>Ton.probe('schalter',{v:.4,k:1.2})]];for(const i of [0,1,2,3])A.knall.push([.095+.2*i,()=>Ton.probe('klirren',{v:.06,k:1.7+.1*i})]);
  return A.fertig(p=>{K[0].setze({salz:3.0});for(const i of [1,2,3]){const t=.10+.2*i;K[i].setze({wasser:4.5,schlieren:i>1?.05:0,wirbel:.06+.34*bogen(t-.05,t+.07,p)})}
   const an=auf(.500,.520,p);L.forEach((l,i)=>{l.G.position.y=.0120+(i?0:.0035)+.080*(1-auf(.045+.2*i,.10+.2*i,p));l.an(i===2?an:0)});A.hell=1-.36*auf(.49,.54,p);A.licht(X[2],.32,.07,WARM,.10*an)});
 },
 // Lehrerversuch unter dem Abzug: Salz schmilzt bei 801 °C. Erst die Schmelze leitet
 schmelze(){
  const A=new Aufbau(7.5,[-.262,.272,.0,.385],[.0,.40]),{b}=A,Y=.200,Z=-.030;abzug(A,.66,.560,-.17,.125,.06);
  const fl=brenner(A,0,.544,Z);dreifuss(b,0,Y,Z);
  const tg=gluehtiegel([[0,-.0150],[.0125,-.0150],[.0155,-.0128],[.0262,.0100],[.0326,.0330],[.0342,.0346],[.0326,.0362],[.0304,.0336],[.0244,.0112],[.0136,-.0104],[0,-.0120]]);tg.m.position.set(0,Y,Z);A.dazu(tg);
  const s=saeule(A,0,Y,Z,[[0,-.0117],[.0134,-.0101],[.0241,.0114],[.0300,.0334]]),sz=pulver(.0262,.0085,7,[.82,.82,.82]),wu=new Wuerfelchen(90),s1=new Schein(),s2=new Schein(),ra=new Dampf(20);sz.setze(-9,0);A.dazu(sz,wu,s1,s2,ra);
  // zwei Graphitstaebe im Halter
  stativ(b,-.120,-.125,.400);const H=V(0,Y+.150,Z);klemme(b,V(-.120,Y+.150,-.125),H.clone().add(V(-.016,0,0)),.010);kasten(b,.040,.022,.022,.003,H,[.05,.055,.06],.45,.1);for(const i of [-1,1]){b.stab(V(i*.0088,Y-.0045,Z),V(i*.0088,Y+.172,Z),.0030,KOHLE,.55,.1);b.stab(V(i*.0088,Y+.170,Z),V(i*.0088,Y+.182,Z),.0042,MESSING,.3,1)}
  // Stromkreis: Netzgeraet, Lampe auf dem Holzbrett, Kabel
  const N=netzgeraet(A,.185,-.040),lx=-.185,lz=.045;N.d.text('12,0 V');kasten(b,.105,.014,.070,.003,V(lx,.016,lz),HOLZ,.55,0);const an=gluehlampe(A,A.gruppe,lx,.023,lz);for(const i of [-1,1]){b.stab(V(lx+i*.038,.022,lz),V(lx+i*.038,.036,lz),.0050,MESSING,.3,1);b.stab(V(lx+i*.038,.036,lz),V(lx+i*.038,.040,lz),.0062,i<0?BLAU:ROT,.4,0)}
  const o=i=>V(i*.0088,Y+.180,Z);b.rohr([o(1),V(.020,Y+.200,Z+.006),V(.075,Y+.150,Z+.02),V(.150,.150,.035),V(.214,.070,.070),N.plus],.0024,ROT,.45,0,46);b.rohr([o(-1),V(-.022,Y+.200,Z+.008),V(-.070,Y+.130,Z+.03),V(-.110,.120,.045),V(-.135,.060,.050),V(lx+.038,.038,lz)],.0024,ROT,.45,0,46);b.rohr([V(lx-.038,.038,lz),V(lx-.050,.030,lz+.035),V(lx-.010,.0105,.105),V(-.02,.0105,.108),V(.100,.0105,.104),V(.145,.022,.080),N.minus],.0024,BLAU,.45,0,50);
  A.teile=[['Kochsalz im Tiegel',[.030,Y+.020,Z]],['Graphitstäbe',[.010,Y+.110,Z]],['Lampe',[lx,.080,lz]],['Netzgerät',[.225,.115,0]]];A.ende=[['klare, glühende Schmelze',[.030,Y+.020,Z]],['leuchtet',[lx,.080,lz]]];A.klang=[['zuenden',.0,.015],['flamme',.015,1]];A.knall=[[.60,()=>Ton.probe('schalter',{v:.4,k:1.2})]];
  return A.fertig(p=>{fl(auf(.0,.02,p));const h=auf(.03,.40,p),m=lin(.20,.55,p),q=1-m,l=auf(.600,.620,p);tg.setze(h*(1+.03*Math.sin(W.t*2.3)),[1.35,.27,.030]);s.m.visible=m>.02;s.pegel(-.0112+.0245*auf(0,.9,m));
   sz.m.visible=q>.02;sz.m.scale.set(.30+.70*q**.5,.10+.90*q,.30+.70*q**.5);sz.m.position.set(0,Y+.0060+.0105*q,Z);
   wu.setze((i,r)=>{const g=.0024+r[0]*.0022,k=klemm(q*1.5-r[1]*.5,0,1);if(k<=0)return null;const a=r[2]*6.28+m*1.4,d=.0225*Math.sqrt(r[3])*(1-.25*m),y=Y+.0145+.0085*(1-(d/.026)**1.7);return[Math.cos(a)*d,misch(Y+.0120,y,q),Z+Math.sin(a)*d,g*k**.6,r[0]*3+m,r[1]*6,r[2]*3]});
   const f=flacker(1,.6);s1.setze(0,Y+.018,Z,.120,[1,.40,.09],.20*h*h*f);s2.setze(0,Y+.014,Z,.034,[1,.55,.18],.30*m*f);A.licht(0,Y+.085,Z+.045,[1,.46,.15],.085*h*h*f+.03*l);an(l);A.hell=1-.52*auf(.06,.36,p);
   ra.bahn((t,w)=>A.gruppe.localToWorld(V((w[2]-.5)*.04+Math.sin(t*5+w[0]*6)*.010*t,Y+.038+t*.16,Z+(w[0]-.5)*.04)),.34*auf(.35,.6,p),.030,.30)});
 },
 // ---------- Kapitel 2 ----------
 // Natrium brennt in Chlor: grelles gelbes Licht, das gruene Gas verschwindet, weisses Salz bleibt
 nacl7(){
  const A=new Aufbau(7.5,[-.190,.190,.010,.440],[.06,.09]),{b}=A,H=.455,y=.0085,Z=-.035,gr=1.5;abzug(A,.40,H,-.17,.105);const C=gasglas(A,0,y,Z,gr);
  // Verbrennungsloeffel mit Deckscheibe, Fuehrung oben im Abzug
  const L=new T.Group(),k=new Bau();k.stab(V(0,.004,-.0150),V(0,.330,-.0150),.0022,STAHL,.22,1);k.add(new T.SphereGeometry(.0068,16,12),LACK,.4,.1,new T.Matrix4().makeTranslation(0,.334,-.0150));k.dreh([[0,-.0088],[.0075,-.0080],[.0125,-.0040],[.0148,.0010],[.0136,.0014],[.0113,-.0032],[.0070,-.0066],[0,-.0074]],V(0,0,0),[.42,.42,.44],.35,1);L.add(k.netz());
  const na=new T.Mesh(new T.SphereGeometry(1,28,20),new T.MeshStandardNodeMaterial({color:0xf4f3ee,metalness:.62,roughness:.14}));na.castShadow=true;na.position.y=-.0012;L.add(na);L.position.z=Z;const D=new Bau().dreh([[.0034,0],[.068,0],[.069,.001],[.069,.003],[.0034,.003]],V(0,0,0),[.42,.44,.46],.3,1).netz();A.dazu(L,D);b.dreh([[.0034,0],[.010,0],[.010,.022],[.0034,.022]],V(0,H+.008,Z-.0150),MESSING,.3,1);
  // weisser Belag innen am Glas, weisses Salz am Boden
  const st=uniform(0),bm=new T.MeshStandardNodeMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,roughness:.9}),bq=S.r.sample(vec2(uv().x.mul(2.2),uv().y.mul(1.4))),bn=S.r.sample(uv().mul(vec2(9,7)));bm.colorNode=vec3(.84);bm.opacityNode=bq.r.mul(.75).add(bn.g.mul(.45)).sub(.12).mul(uv().y.oneMinus().add(.25)).clamp(0,1).mul(st);const wand=new T.Mesh(new T.CylinderGeometry(.0333,.0333,.186,40,1,true),bm);wand.position.y=.1005;wand.renderOrder=25.6;C.g.add(wand);
  const f=[0,1].map(()=>new Flamme('natrium')),g1=new Schein(),g2=new Schein(),fu=new Glutfunken(30,[1,.66,.16]),fk=new Wuerfelchen(150);A.dazu(...f,g1,g2,fu,fk);
  A.teile=[['Chlorgas',[-.052,.17,Z]],['Natrium',[.018,.400,Z]]];A.ende=[['weißes Salz',[.030,.040,Z]],['Chlor fast verbraucht',[-.050,.20,Z]]];A.klang=[['zuenden',.19,.21],['zischen',.20,.70],['flamme',.20,.70]];A.knall=[[.205,()=>Ton.zisch(0,2.2,2300,.6,.24,1500)]];
  return A.fertig(p=>{const yl=.402-.222*auf(.05,.20,p),br=auf(.195,.225,p)*(1-auf(.66,.71,p)),weiss=lin(.45,.95,p),ch=1-.80*lin(.30,.90,p),fl=flacker(1,1.3);L.position.y=yl;D.position.set(0,Math.max(y+.2003*gr,yl+.105),Z-.0150);na.visible=p<.70;na.scale.set(.0112,.0056,.0112).multiplyScalar(1-.6*lin(.2,.7,p));
   f[0].setze(0,yl-.004,Z,br,.105*fl,.0200,Math.sin(W.t*2.7)*.006,0);f[1].setze(.004,yl-.004,Z+.003,br*.8,.070*flacker(5,2),.0145,.004,.003);g1.setze(0,yl+.036,Z,.300,[1,.58,.08],.20*br*fl);g2.setze(0,yl+.026,Z,.065,[1,.70,.20],.62*br*fl);if(br>.01)A.licht(0,yl+.04,Z+.075,GELB,.20*br*fl);A.hell=1-.56*auf(.185,.23,p)*(1-auf(.68,.78,p));
   const rauch=auf(.24,.55,p)*(1-.72*auf(.72,1,p)),c=[misch(1,1.15,br),misch(1,.72,br),misch(1,.16,br)];C.gas.setze([4.0*ch,1.7*ch,20*ch],30*rauch,c.map(q=>q*.95),{oben:.65+.6*auf(.35,.6,p),ungleich:.95,zug:.09});st.value=weiss*.62;wand.visible=weiss>.01;C.setze({salz:.62*weiss});
   fu.setze((i,r)=>{const t=(W.t*(1.6+r[0])+r[1])%1,a=r[2]*6.28;return i/30<br?[Math.cos(a)*.044*Math.min(1,t*1.4),yl+.012+.16*t*r[3]-.16*t*t,Z+Math.sin(a)*.044*Math.min(1,t*1.4),.0034,12*(1-t)]:null},br>.05);
   fk.setze((i,r)=>{const t0=.46+.46*i/150,t=klemm((p-t0)/.10,0,1);if(!t||t>=1)return null;const a=r[1]*6.28,d=.044*Math.sqrt(r[2]);return[Math.cos(a)*d,misch(yl+.03,y+.014,t),Z+Math.sin(a)*d,.0009+r[3]*.0010,t*7,r[0]*6,t*5]})});
 },
 // ---------- Kapitel 3 ----------
 // Hammer-Test: Der Kristall springt in glatte Stuecke, das Kupferblech wird nur flach. Im Modell rutscht eine Schicht um einen Platz weiter
 hammer(){
  const A=new Aufbau(7.5,[-.268,.262,-.040,.265],[.08,.26]),{b}=A,PX=-.138,PY=.0360,KX=-.196,K=.0170,CX=-.086;
  kasten(b,.226,.034,.120,.0035,V(PX,.0190,0),[.30,.31,.33],.34,1);kasten(b,.244,.006,.138,.002,V(PX,.0030,0),[.05,.05,.052],.7,0);
  const ga=kristall(2*K,2*K,2*K,{trueb:.10});ga.position.set(KX,PY+K,0);ga.rotation.y=.42;A.dazu(ga);
  // Bruchstuecke fuellen vorher genau den Wuerfel (Grenzen in Wuerfelhaelften) und haben wieder glatte Flaechen
  const r=zufall(21),stueck=[[-1,-.1,-1,1,-1,.2],[-1,-.1,-1,.3,.2,1],[-1,-.1,.3,1,.2,1],[-.1,1,-1,-.05,-1,1],[-.1,.55,-.05,1,-1,.1],[.55,1,-.05,1,-1,.1],[-.1,.4,-.05,1,.1,1],[.4,1,-.05,1,.1,1]].map(([x0,x1,y0,y1,z0,z1])=>{const m=kristall((x1-x0)*K,(y1-y0)*K,(z1-z0)*K,{trueb:.08+r()*.10}),o=V((x0+x1)/2*K,(y0+y1)/2*K,(z0+z1)/2*K);A.dazu(m);const w=Math.atan2(o.z,o.x),d=(.030+r()*.022)*(y0>-.5?1:.35);return{m,o,h:(y1-y0)*K/2,x:o.x*1.5+Math.cos(w)*d,z:o.z*1.5+Math.sin(w)*d,g:(r()-.5)*2.2,hoch:.010+r()*.030}});
  const sp=new Wuerfelchen(130);A.dazu(sp);
  // Kupferblech: gewoelbt, danach flach mit einer Delle
  const cg=new T.BoxGeometry(.062,.0020,.034,28,1,10),cp=cg.attributes.position,c0=cp.array.slice(),cu=new T.Mesh(cg,new T.MeshStandardNodeMaterial({roughness:.28,metalness:1}));cu.material.color.setRGB(...KUPFER);cu.castShadow=cu.receiveShadow=true;cu.position.set(CX,PY+.0012,.004);cu.rotation.y=-.20;A.dazu(cu);let alt=-1;
  const biege=q=>{if(Math.abs(q-alt)<1e-4)return;alt=q;for(let i=0;i<cp.count;i++){const x=c0[i*3]*(1+.10*q),z=c0[i*3+2]*(1+.08*q),t=c0[i*3]/.031;cp.setXYZ(i,x,c0[i*3+1]+(1-q)*.0150*(1-t*t)+q*(.0010*Math.sin(x*150+z*90)**2+.0006*Math.sin(z*260)-.0008*Math.exp(-(x*x+z*z)/.00012)+.0008),z)}cp.needsUpdate=true;cg.computeVertexNormals()};
  // Hammer: Drehpunkt = Hand, Kopf am Ende des Stiels
  const HG=new T.Group(),hb=new Bau(),SL=.235;hb.stab(V(0,0,0),V(0,.002,-SL+.006),.0075,HOLZ,.5,0,.0060,20);hb.stab(V(0,0,0),V(0,-.001,.055),.0088,HOLZ,.5,0,.0076,20);kasten(hb,.0235,.046,.0235,.003,V(0,.001,-SL),[.20,.21,.225],.32,1);hb.dreh([[0,0],[.0135,0],[.0145,.0015],[.0145,.0130],[.0110,.0170],[0,.0170]],V(0,-.0385,-SL),[.45,.46,.48],.22,1,undefined,30);hb.kiste(.0200,.020,.0120,V(0,.031,-SL),[.20,.21,.225],.32,1,[.35,0,0]);HG.add(hb.netz());HG.rotation.order='YXZ';A.dazu(HG);
  // Gittermodell auf einem Holzsockel: Natrium-Ionen klein und violett, Chlorid-Ionen gross und gruen
  const MX=.140,MZ=-.030,a=.0312,MY=.040,I=[];kasten(b,.186,.016,.096,.003,V(MX,.0085,MZ),HOLZ,.5,0);for(const i of [-1,1])b.stab(V(MX+i*a*2,.014,MZ),V(MX+i*a*2,MY-.006,MZ),.0024,STAHL,.25,1);for(let j=0;j<4;j++)for(let i=0;i<5;i++)for(let k=0;k<2;k++)I.push([i-2,j,k-.5,(i+j+k)%2]);const nk=ionen(20,.0117,NA,true),nc=ionen(20,.0181,CL,false);A.dazu(nk,nc);
  const pf=new T.Group(),pb=new Bau();for(const x of [-1,0,1]){pb.stab(V(x*a*1.5,-.006,.042),V(x*a*1.5,.006,.042),.0024,[.95,.10,.04],.5,0);for(const s of [-1,1])pb.stab(V(x*a*1.5,s*.006,.042),V(x*a*1.5,s*.0155,.042),.0062,[.95,.10,.04],.5,0,.0002,16)}pf.add(pb.netz());A.dazu(pf);const sr=[0,1,2].map(()=>new Schein());A.dazu(...sr);
  A.teile=[['Salzkristall',[KX,.085,0]],['Kupferblech',[CX,.062,.01]],['Modell vom Ionengitter',[MX,.170,MZ]]];A.ende=[['glatte Bruchstücke',[KX,.070,.02]],['nur flach und verbogen',[CX,.052,.01]],['eine Schicht ist verschoben',[MX,.190,MZ]]];A.knall=[[.350,()=>{Ton.probe('hammer',{v:.7,k:1.5});Ton.probe('klirren',{v:.22,k:1.5})}],[.530,()=>Ton.probe('hammer',{v:.6,k:1.25})]];
  return A.fertig(p=>{const br=p>=.35,e=lin(.35,.46,p),f=1-(1-e)**2,c=Math.cos(.42),s=Math.sin(.42);ga.visible=!br;for(const t of stueck){t.m.visible=br;const x=misch(t.o.x,t.x,f),z=misch(t.o.z,t.z,f),y=misch(PY+K+t.o.y,PY+t.h+.0002,Math.min(1,e*1.6)**2)+t.hoch*4*e*(1-e)*(t.o.y>0?1:.2);t.m.position.set(KX+x*c+z*s,y,-x*s+z*c);t.m.rotation.set(e<1?Math.sin(e*PI)*t.g*.5:0,.42+t.g*f,e<1?Math.sin(e*PI)*t.g*.4:0)}
   sp.setze((i,q)=>{if(!br)return null;const t=klemm((p-.35)/(.07+.06*q[0]),0,1),w=q[1]*6.28,d=.018+.075*q[2]**1.5,x=KX+Math.cos(w)*d*t,z=Math.sin(w)*d*t*.8,g=.0011+q[3]**2*.0030,oben=Math.abs(x-PX)<.110&&Math.abs(z)<.058;return[x,misch(PY+K,(oben?PY:0)+g/2,t*t)+(.03+.05*q[0])*2.4*t*(1-t),z,g,t<1?t*9:0,q[0]*6,t<1?t*7:0]});biege(auf(.522,.545,p));
   // erst das Salz, dann das Kupfer, dann liegt der Hammer vorn auf dem Tisch
   const h2=auf(.40,.485,p),weg=auf(.57,.70,p),hoch=.86,wi=p<.25?misch(.34,hoch,auf(.02,.25,p)):p<.355?hoch*(1-lin(.25,.35,p)**2):p<.40?.24*auf(.355,.40,p):p<.49?misch(.24,.80,h2):p<.532?.80*(1-lin(.49,.53,p)**2):misch(.20*auf(.532,.57,p),0,weg),gi=.52,ho=misch(PY+2*K+.0385,PY+.0420+.012*(1-auf(.52,.54,p)),h2);
   HG.rotation.set(wi,gi+.86*weg,PI/2*weg);HG.position.set(misch(misch(KX,CX,h2)+SL*Math.sin(gi),.145,weg),misch(ho,.0120,weg)+.05*Math.sin(PI*weg),misch(SL*Math.cos(gi)+.002,.158,weg));
   // Modell: obere zwei Schichten rutschen um einen Platz, dann stossen sie sich ab
   const sh=auf(.55,.78,p),ab=auf(.80,.90,p);let iN=0,iC=0;for(const [i,j,k,q] of I){const o=j>1;_m.compose(V(MX+i*a+(o?sh*a:0)-sh*a*.5,MY+j*a+(o?ab*.0200:0),MZ+k*a),_q.identity(),_eins);q?nk.setMatrixAt(iN++,_m):nc.setMatrixAt(iC++,_m)}nk.instanceMatrix.needsUpdate=nc.instanceMatrix.needsUpdate=true;
   pf.visible=ab>.05;pf.position.set(MX,MY+a*1.5+.0100,MZ);pf.scale.setScalar(Math.max(.01,ab)*(1+.06*Math.sin(W.t*6)));sr.forEach((q,i)=>q.setze(MX+(i-1)*a*1.5,MY+a*1.5+.010*ab,MZ+.042,.030,[1,.16,.06],.55*ab*(1+.25*Math.sin(W.t*6))));A.hell=.96});
 },
 // ---------- Kapitel 4 ----------
 // Magnesium verbrennt im Tiegel auf der Waage: 0,24 g werden zu 0,40 g weissem Pulver
 mgwaage(){
  const A=new Aufbau(7.5,[-.165,.190,.0,.250],[.10,.44]),{b}=A,Z=-.02,Y=.0640,d=waage(A,0,Z);b.dreh([[0,.0462],[.0480,.0462],[.0490,.0472],[.0490,.0520],[.0480,.0530],[0,.0530]],V(0,0,Z),[.62,.36,.25],.85,0,undefined,48);
  const tg=gluehtiegel([[0,-.0106],[.0150,-.0106],[.0165,-.0090],[.0165,-.0070],[.0190,-.0050],[.0285,.0140],[.0335,.0360],[.0350,.0374],[.0335,.0390],[.0312,.0364],[.0264,.0150],[.0165,-.0030],[0,-.0045]]);tg.m.position.set(0,Y,Z);
  // Deckel liegt schief auf: ein Spalt bleibt offen
  const DG=new T.Group();DG.add(new Bau().dreh([[0,-.0006],[.0300,-.0012],[.0345,-.0030],[.0362,-.0024],[.0362,.0004],[.0320,.0024],[.0120,.0056],[.0050,.0064],[.0042,.0110],[.0058,.0142],[.0040,.0168],[0,.0174]],V(0,0,0),PORZELLAN,.40,0,undefined,48).netz());
  // Magnesiumband als Spirale
  const sg=new T.BufferGeometry(),n=150;{const P=[],I=[];for(let i=0;i<=n;i++){const t=i/n,w=t*PI*2*3.3,r=.0195-.0125*t;for(const s of [0,1])P.push(Math.cos(w)*r,.0010+t*.0035+s*.0062,Math.sin(w)*r);if(i<n){const k=i*2;I.push(k,k+1,k+2,k+1,k+3,k+2)}}sg.setAttribute('position',new T.Float32BufferAttribute(P,3));sg.setIndex(I);sg.computeVertexNormals()}
  const mg=new Brenngut(mitZeit(sg,(x,y,z,i)=>(i>>1)/n),{c0:[.66,.67,.69],c1:MGO,rm:[.34,.6,.95,0],glut:[1,.97,.90],nach:1.6,koern:34,band:.10,weg:2.2});mg.m.position.set(0,Y+.0030,Z);
  const pu=pulver(.0212,.0075,9),F=new Flamme('magnesium'),s1=new Schein(),s2=new Schein(),s3=new Schein(),ra=new Dampf(40),fu=new Glutfunken(20,[1,.96,.88]),FZ=feuerzeug(),ff=flamme(.045),fg=new Schein(),ZG=zange();ff.rotation.z=.95;FZ.add(ff);pu.setze(-9,0);A.dazu(tg,DG,mg,pu,F,s1,s2,s3,ra,fu,FZ,fg,ZG);
  const SP=V(-.026,Y+.0400,Z+.020),li=V(.140,.0060,.045),auflage=V(.0085,Y+.0410,Z-.0065);
  A.teile=[['Magnesiumband im Tiegel',[-.020,Y+.045,Z]],['Deckel mit Spalt',[.030,Y+.055,Z]],['Waage',[-.05,.020,.07]]];A.ende=[['weißes Pulver',[-.012,Y+.040,Z]],['0,40 g',[-.03,.030,.08]]];A.klang=[['zuenden',.105,.125],['zischen',.25,.64]];A.knall=[[.245,()=>Ton.zisch(0,2.8,2600,.6,.26,3200)],[.700,()=>Ton.probe('klirren',{v:.10,k:1.5})],[.775,()=>Ton.probe('klirren',{v:.12,k:1.2})]];
  return A.fertig(p=>{const br=auf(.24,.275,p)*(1-auf(.61,.655,p)),e=br*(1+.12*Math.sin(W.t*31)*Math.sin(W.t*19)+.06*Math.sin(W.t*47)),q=lin(.24,.63,p);mg.m.visible=p<.80;mg.setze(p<.235?-9:q*1.25+2.6*auf(.60,.68,p),26*Math.max(e,.02));pu.m.visible=q>.15;pu.m.position.set(0,Y+.0002+.0042*auf(.15,1,q),Z);pu.m.scale.setScalar(.55+.45*auf(.15,1,q));
   // Feuerzeug kommt von links, zuendet durch den Spalt und geht wieder
   const fz=auf(.06,.17,p)*(1-auf(.285,.38,p));FZ.visible=p<.40;FZ.rotation.set(0,PI-.75,-.35);FZ.position.set(misch(-.235,SP.x-.010,fz),misch(.230,SP.y+.020,fz),misch(.170,SP.z+.012,fz));ff.userData.staerke=auf(.105,.13,p)*(1-auf(.30,.33,p));ff.visible=ff.userData.staerke>.01;const o=punkt(FZ,0,.004,0);fg.setze(o.x+.006,o.y+.008,o.z-.005,.050,[.55,.62,1],.16*ff.userData.staerke);
   // grelles Licht aus dem Spalt, der Tiegel leuchtet durch
   F.setze(SP.x+.012,Y+.012,SP.z-.010,e,.062*flacker(2,2.4),.0165,-.016,.012);s1.setze(SP.x+.004,SP.y+.004,SP.z,.36,[.88,.94,1],.20*e);s2.setze(SP.x+.004,SP.y+.002,SP.z,.062,[1,1,1],2.2*e);s3.setze(0,Y+.02,Z,.090,[1,.96,.90],.10*e);tg.setze(Math.min(1,.95*br+.30*auf(.58,.62,p)*(1-auf(.66,.80,p))),br>.3?[1.25,1.15,.98]:[1.2,.28,.04]);A.licht(SP.x-.02,SP.y+.055,SP.z+.055,[.90,.96,1],.36*e);A.hell=1-.66*auf(.235,.275,p)*(1-auf(.63,.72,p));
   ra.bahn((t,w)=>A.gruppe.localToWorld(V(SP.x-.02*t+(w[2]-.5)*.03*t+Math.sin(t*5+W.t+w[0]*6)*.012*t,SP.y+.006+t*(.13+w[3]*.06),SP.z+.01*t+(w[0]-.5)*.03*t)),Math.max(e*.7,auf(.60,.64,p)*(1-lin(.68,.84,p))*.8),.034,.5);
   fu.setze((i,r)=>{const u=(W.t*(1.3+r[0])+r[1])%1,a=2.2+r[2]*1.9;return i/20<br?[SP.x+Math.cos(a)*.060*u,SP.y+(r[3]-.1)*.075*u-.06*u*u,SP.z+Math.sin(a)*.060*u,.0036,15*(1-u)]:null},br>.05);
   // Zange nimmt den Deckel ab und legt ihn auf den Tisch
   const ko=auf(.655,.700,p),tr=auf(.705,.775,p),zu=auf(.785,.850,p),x=misch(auflage.x,li.x,tr),y=misch(auflage.y,li.y,tr)+.050*Math.sin(tr*PI),z=misch(auflage.z,li.z,tr);DG.position.set(x,y,z);DG.rotation.set(.10*(1-tr),0,-.10*(1-tr));ZG.visible=p>.64&&p<.86;ZG.rotation.set(0,-.35,.28);ZG.position.set(x+.10*(1-ko)+.13*zu,y+.0135+.07*(1-ko)+.08*zu,z+.05*(1-ko)+.05*zu);
   d.text((.24+.16*lin(.65,.90,p)).toFixed(2).replace('.',',')+' g')});
 },
 // Meerwasser eindampfen, im Siedehaus: Schale, Brenner und Tisch stehen dort schon. Ursprung = Mitte der Schale
 eindampf(){
  const A=new Aufbau(7.5,[-.48,.64,-.255,.47],[.05,.25]);A.weit=1.12;
  const tief=[[0,-.0148],[.05,-.0125],[.095,.0095],[.145,.055]],weg=(x,a,b)=>{for(let i=1;i<tief.length;i++)if(x<=tief[i][a])return misch(tief[i-1][b],tief[i][b],klemm((x-tief[i-1][a])/(tief[i][a]-tief[i-1][a]),0,1));return tief[3][b]},rad=y=>weg(y,1,0),hoehe=r=>weg(r,0,1);
  const wa=wasser(false),sa=ausStadt(A,'koch_salz'),fl=flamme(.092),f2=new Schein();fl.position.set(0,-.120,0);A.dazu(wa,fl,f2);
  // Notiztafel neben der Waage
  kasten(A.b,.330,.270,.012,.003,V(.440,-.118,-.230),HOLZ,.6,0,[-.10,0,0]);kasten(A.b,.310,.250,.004,.001,V(.440,-.1172,-.2235),[.022,.034,.030],.85,0,[-.10,0,0]);const ta=anzeige(.296,.160,{farbe:'#f3f0e6',grund:'#1d2a26',px:768,schrift:'"Chalkboard SE","Bradley Hand","Segoe Print","Comic Sans MS",cursive',leucht:false});ta.m.position.set(.440,-.0790,-.2248);ta.m.rotation.x=-.10;
  const ko=new Wuerfelchen(260),hu=new Wuerfelchen(46),d=anzeige(.152,.0285);d.m.position.set(.41,-.2250,.0965);A.dazu(ta,ko,hu,d);let zp=0,vor=0;
  A.teile=[['100 g Meerwasser',[-.05,.040,.06]],['Brenner',[-.03,-.170,.05]]];A.ende=[['weiße Salzkruste',[-.05,.030,.06]]];A.klang=[['zuenden',.0,.02],['flamme',.02,.96],['kochen',.14,.84]];A.knall=[[.70,()=>Ton.zisch(0,1.4,3300,.5,.10,2400)],[.80,()=>Ton.probe('prasseln',{v:.18,k:1.7})]];const w=(x,y,z)=>A.gruppe.localToWorld(V(x,y,z));
  return A.fertig(p=>{const lauf=p!==vor;vor=p;fl.userData.staerke=auf(.0,.03,p)*(1-auf(.96,.99,p));fl.visible=fl.userData.staerke>.01;f2.setze(0,-.09,0,.11,[.30,.50,1],.22*fl.userData.staerke);
   const v=1-lin(.15,.80,p),y=misch(-.0145,.0300,v**.55),da=auf(.14,.22,p)*(1-auf(.76,.82,p)),r=rad(y)*1.01;wa.visible=v>.015;wa.position.set(0,y+.0007*Math.sin(W.t*17)*da,0);wa.scale.set(r,1,r);
   const kr=lin(.60,.95,p);sa.visible=kr>.01;sa.position.y=-.0065*(1-kr)-.004;sa.scale.set(.55+.45*kr**.5,Math.max(.02,kr),.55+.45*kr**.5);
   ko.setze((i,q)=>{const d=.118*Math.sqrt(q[1]),h=hoehe(d),t=klemm((kr*1.25-(1-d/.118)*.45-q[0]*.45)*6,0,1);if(!t||h<y&&v>.02)return null;const a=q[2]*6.28;return[Math.cos(a)*d,Math.max(h,sa.position.y+.016*kr)+.0012,Math.sin(a)*d,(.0030+q[3]**2*.0070)*t,q[0]*.5,q[1]*6,q[3]*.5]});
   // gegen Ende spritzt es
   const spr=auf(.62,.70,p)*(1-auf(.88,.95,p));hu.setze((i,q)=>{const f=W.t*(1.5+q[0])+q[1],t=f%1,a=q[2]*6.28+Math.floor(f)*2.4,g=.10+.12*q[3];return i/46<spr?[Math.cos(a)*(.03+g*t),.012+(.35+.53*q[3])*t*(1-t),Math.sin(a)*(.03+g*t),.0022+q[0]*.0020,t*9,a,t*5]:null});
   if(lauf&&A.gruppe.parent){if(W.t<zp-3)zp=0;if(da>.05&&W.t>zp){zp=W.t+.16;puff(w((Math.random()-.5)*.12,.055,(Math.random()-.5)*.10),{s:.16+.14*da,art:1,d:2.4})}}
   d.text(p<.96?'150,0 g':'53,5 g');ta.text('Schale leer:  50,0 g','mit Meerwasser:  150,0 g','danach:  '+(p<.96?'…':'53,5 g'))});
 },
 // ---------- Kapitel 5 ----------
 // Salz auf Eis, auf Bernds Hof: zwei Eisbloecke bei -5 °C, einer bekommt Streusalz. Ursprung = zwischen den beiden Blechen
 streusalz(){
  const A=new Aufbau(7,[-.88,.88,-.16,.92],[.10,.30]);A.weit=2.6;const X=[-.45,.45],e0=ausStadt(A,'eis_block'),e1=ausStadt(A,'eis_block'),pf=wasser(true);e0.position.set(X[0],0,0);e0.rotation.y=.18;
  // Handschaufel mit Streusalz
  const SG=new T.Group(),s=new Bau(),f=[.58,.60,.62];s.kiste(.150,.004,.120,V(0,0,0),f,.35,1);for(const z of [-1,1])s.kiste(.150,.044,.004,V(0,.020,z*.060),f,.35,1,[z*.12,0,0]);s.kiste(.004,.050,.122,V(.074,.022,0),f,.35,1);s.stab(V(.074,.024,0),V(.235,.050,0),.0135,HOLZ,.55,0,.0165,18);const sh=pulver(.052,.030,11);sh.setze(-9,0);sh.m.position.set(.012,.002,0);SG.add(s.netz(),sh.m);
  const ko=new Wuerfelchen(300,[.80,.79,.76],.4);A.dazu(pf,SG,ko);
  A.teile=[['Eis ohne Salz',[X[0],.29,0]],['Eis, bekommt Streusalz',[X[1],.29,0]],['−5 °C',[.02,.60,-.27]]];A.ende=[['bleibt fest',[X[0],.29,0]],['geschmolzen: Salzwasser',[X[1],.13,.05]],['immer noch −5 °C',[.02,.60,-.27]]];A.klang=[['rieseln',.09,.27]];A.knall=[[.34,()=>Ton.probe('klirren',{v:.05,k:.9})]];
  return A.fertig(p=>{const m=lin(.25,.90,p),q=1-m,an=auf(.0,.085,p)*(1-auf(.27,.36,p)),x1=X[1],br=.20+.80*q**.55,h=.26*(.06+.94*q**.80);e1.visible=m<.985;e1.position.set(x1,0,0);e1.rotation.y=-.12;e1.scale.set(br,h/.26,br);pf.visible=m>.01;pf.position.set(x1,.0030+.005*m,0);pf.scale.set(.17+.105*m**.6,1,.145+.085*m**.6);
   SG.visible=p<.38;SG.position.set(misch(x1+.62,x1+.045,an),misch(.62,.415,an),misch(.10,0,an));SG.rotation.set(0,0,.72*auf(.075,.115,p)*(1-auf(.255,.30,p))-.06+(p>.10&&p<.26?.03*Math.sin(W.t*21):0));sh.m.scale.setScalar(Math.max(.01,1-.95*lin(.10,.25,p)));
   ko.setze((i,r)=>{const t0=.10+.14*i/300,t=klemm((p-t0)/.038,0,1);if(!t)return null;const a=r[1]*6.28,d=Math.sqrt(r[2]),neben=i%7===0,ox=Math.cos(a)*(neben?.20+.05*r[3]:d*.145*br),oz=Math.sin(a)*(neben?.165+.04*r[3]:d*.115*br),o=fall([x1-.03+(r[3]-.5)*.05,.400,(r[0]-.5)*.09],[x1+ox,neben?.004:h+.001,oz],t),g=(.0042+r[3]*.0045)*(1-lin(.30+.5*r[0],.55+.45*r[0],p));return g>.0003?[...o,g,(1-t)*8,r[0]*6,(1-t)*6]:null})});
 },
};
// Plaetze in der Stadt: ort = Mitte des Versuchs (x, y, z), dreh = Drehung (die Kamera steht im Osten), anflug = so weit weg beginnt sie, wer = Mensch, der dabei ist, leute = Plaetze im Mass des Versuchs, wo = Text beim Ueberblenden
VERSUCHE.eindampf.hof={ort:()=>stadt.info.eindampf,dreh:PI/2,anflug:1.30,wer:'sola',leute:{held:[-.62,-1.35],wer:[.24,-1.25]},wo:'Dieser Versuch findet im Siedehaus statt …'};
VERSUCHE.streusalz.hof={ort:()=>{const [a,b]=stadt.info.eisprobe;return[a[0],a[1],(a[2]+b[2])/2]},dreh:PI/2,anflug:5,wer:'bernd',leute:{held:[-1.15,-1.30],wer:[1.05,-1.15]},wo:'Dieser Versuch findet auf Bernds Hof statt …'};
