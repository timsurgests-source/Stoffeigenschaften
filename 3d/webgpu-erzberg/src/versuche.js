// Huettenlabor: die neun Versuche als Aufbau. Jeder Aufbau haengt nur vom Fortschritt p (0…1) ab; Zeiten und Verlauf sind dieselben wie in der Zeichnung des 2D-Spiels (dort metScene)
// teile = Schilder vor dem Versuch, ende = Schilder danach (nur, was man sieht), hell = Raumlicht (kleiner = abgedunkelt), draussen = Lehrerversuch im Freien (labor.js geht dafuer auf den Hof)
import * as T from 'three/webgpu';
import {Fn,attribute,vertexColor,positionWorld,normalWorld,max,dot} from 'three/tsl';
import {W,U,klemm,zufall} from './welt.js';
import {puff,spritzer,knall,blitzLicht} from './effekte.js';
import {raumFarben as L} from './laborraum.js';
import {V,dreh,Bau,Glasbau,Koerner,Dampf} from './stoffe.js';
import {Flamme,Schein,Glutfunken,Blasen,flacker} from './feuer.js';
import {lin,auf,bogen,misch,STAHL,LACK,MESSING,GUMMI,WEISS,HOLZ,ROT,Aufbau,stativ,klemme,brenner,wolle,mitZeit,Brenngut,Perlen,knick,punkt,kasten,einrahmen,glut} from './geraete.js';
export {einrahmen};
import {Ton} from './ton.js';
const PI=Math.PI,WARM=[1,.60,.25],KOHLE=[.022,.018,.016],SPAN=[.56,.37,.19],CUO=[.017,.016,.018],KUPFER=[.93,.40,.21],SILBER=[.86,.86,.86],EISEN=[.40,.41,.43],GOLD=[1.0,.66,.17],MGO=[.84,.84,.82];
// ---------- Reagenzglas: Ursprung = Mitte des runden Bodens, zur Oeffnung geht es nach -x ----------
const RR=.0170,RL=.196;
function reagenz(A,x,y,neig,herum=false){
 const G=new T.Group(),g=new Glasbau(),pr=[];for(let i=0;i<=10;i++){const a=i/10*PI/2;pr.push([RR*Math.sin(a),-RR*Math.cos(a)])}pr.push([RR,RL*.5],[RR,RL]);g.add(dreh(pr,40),0,new T.Matrix4().makeRotationZ(PI/2));
 g.add(new T.TorusGeometry(RR+.0006,.0016,8,40),1,new T.Matrix4().compose(V(-RL,0,0),new T.Quaternion().setFromEuler(new T.Euler(0,PI/2,0)),V(1,1,1)));G.add(g.netz());G.position.set(x,y,0);G.rotation.set(0,herum?PI:0,neig);A.dazu(G);return G}
// Pulver im liegenden Glas: vorn (x=-lang) laeuft es flach aus, hinten liegt es im runden Boden. h = Fuellhoehe als Anteil des Durchmessers. hoch(x,z) = Oberflaeche
function bett(lang,h,saat=3){
 const r=RR-.0009,n=84,m=26,M=2*m,P=[],I=[],q=zufall(saat),w=[...Array(9)].map((_,i)=>[q()*6.3,(90+q()*330)*(i>5?2.6:1),(q()-.5)*420*(i>5?3:1),i>5?.6:1]),kreis=x=>x<=0?r:Math.sqrt(Math.max(0,r*r-x*x)),
  hoch=(x,z=0)=>{const t=(x+lang)/(lang+r),R=kreis(x);let y=-r+2*r*h*klemm(t/.34,0,1)**.65;for(const [a,b,c,d] of w)y+=Math.sin(x*b+z*c+a)*r*.036*d*klemm(t*4,0,1);return Math.max(-R*.999,Math.min(y,R*.7))};
 for(let i=0;i<=n;i++){const x=-lang+(lang+r*.99)*i/n,R=kreis(x),y0=hoch(x),c=Math.sqrt(Math.max(0,R*R-y0*y0)),a0=Math.asin(klemm(y0/(R||1),-1,1));for(let j=0;j<=m;j++){const z=-c+2*c*j/m;P.push(x,misch(y0,hoch(x,z),Math.min(1,(1-Math.abs(j/m*2-1))*4)),z)}for(let j=1;j<m;j++){const a=a0-(PI+2*a0)*j/m;P.push(x,Math.sin(a)*R,Math.cos(a)*R)}}
 for(let i=0;i<n;i++)for(let j=0;j<M;j++){const a=i*M+j,b=i*M+(j+1)%M;I.push(a,b,a+M,b,b+M,a+M)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();const zt=(x,y,z)=>Math.hypot(x+lang*.42,(y+r)*.8,z*.4)/(lang*.60);
 return{g:mitZeit(g,zt),zt,hoch,kreis,r,lang,
  // Platz fuer ein Koernchen: oben auf dem Pulver oder vorn am Glas, gr = Groesse
  platz([a,b,c],gr){const x=-lang*.86+a*(lang*.86+r*.62),R=kreis(x);if(b<.55){const y0=hoch(x),z=(c-.5)*1.7*Math.sqrt(Math.max(0,R*R-y0*y0));return[x,hoch(x,z)+gr*.25,z]}const a0=Math.asin(klemm(hoch(x)/R,-1,1)),w_=a0-.12-(c*.9)*(a0+PI/2);return[x,Math.sin(w_)*(R-gr*.45),Math.cos(w_)*(R-gr*.45)]}}}
// Reagenzglas schraeg ueber dem Brenner, am Stativ
function erhitzen(A,x=.078,bx=.052){const G=reagenz(A,x,.2275,.105),k=punkt(G,-.146,0,0);stativ(A.b,k.x,-.115,.32);klemme(A.b,V(k.x,k.y,-.115),V(k.x,k.y,0),RR+.0012);schirm(A.b,x-.030,.236,.150,.112,k.x);return{G,fl:brenner(A,bx,.544)}}
// helle Emailleplatte hinter dem Glas, damit man das Pulver gut sieht; haengt an der Stativstange bei sx
function schirm(b,x,y,br,h,sx){const z=-.088,r=.0024;kasten(b,br,h,.0030,.0012,V(x,y,z),[.40,.44,.45],.42,0);for(const s of [-1,1]){b.stab(V(x-br/2,y+s*h/2,z),V(x+br/2,y+s*h/2,z),r,[.10,.16,.22],.4,0);b.stab(V(x+s*br/2,y-h/2,z),V(x+s*br/2,y+h/2,z),r,[.10,.16,.22],.4,0)}b.kiste(.020,.022,.020,V(sx,y+h/2-.020,-.115),LACK,.38,.5);b.stab(V(sx,y+h/2-.020,-.108),V(Math.max(sx,x-br/2+.014),y+h/2-.020,z-.003),.0034,STAHL,.22,1)}
// ---------- Glimmspan: Spitze im Ursprung, der Stiel zeigt nach links unten ----------
function glimmspan(A){
 const l=.170,g=new T.BoxGeometry(l,.0042,.0021,72,2,2);g.translate(-l/2,0,0);const s=new Brenngut(mitZeit(g,x=>-x/l),{c0:SPAN,c1:KOHLE,glut:[1,.34,.05],nach:.8,koern:30,band:.026}),G=new T.Group();G.add(s.m);G.rotation.set(0,.34,.50);
 const g1=new Schein(),f=new Flamme('span'),f2=new Flamme('span'),g2=new Schein(),ra=new Dampf(16);A.dazu(G,g1,g2,f,f2,ra);
 return{setze(x,y,z,st,ab=.05){G.position.set(x,y,z);const q=.94+.06*Math.sin(W.t*5.3)*Math.sin(W.t*8.1);s.setze(ab,3.4*q);const t=punkt(G,-ab*l*.55,0,0),k=1-st;g1.setze(t.x,t.y+.001,t.z,.020,[1,.30,.05],1.0*q);f.setze(t.x,t.y-.003,t.z,st,.062*st*flacker(2,2),.0088,-.002+Math.sin(W.t*2.6)*.002,.003);f2.setze(t.x-.006,t.y-.005,t.z+.001,st*.8,.036*st*flacker(5,3),.0065,-.004,.002);g2.setze(t.x,t.y+.024,t.z,.13,[1,.62,.22],.42*st*flacker(3));ra.setze(()=>A.gruppe.localToWorld(V(t.x,t.y+.004,t.z)),.20*k,.13,.30);return t}}}
// ---------- kleine Haufen Pulver, z. B. im Tiegel ----------
function haufen(R,h,saat=5){const n=40,m=12,P=[0,h,0],I=[],q=zufall(saat),w=[...Array(5)].map(()=>[q()*6.3,(q()-.5)*620,(q()-.5)*620]);for(let j=1;j<=m;j++)for(let i=0;i<n;i++){const a=i/n*PI*2,r=R*j/m,x=Math.cos(a)*r,z=Math.sin(a)*r;let y=h*(1-(j/m)**1.7);for(const [b,c,d] of w)y+=Math.sin(x*c+z*d+b)*R*.018*(1-(j/m)**4);P.push(x,y,z)}for(let i=0;i<n;i++)I.push(0,1+(i+1)%n,1+i);for(let j=0;j<m-1;j++)for(let i=0;i<n;i++){const a=1+j*n+i,b=1+j*n+(i+1)%n;I.push(a,b,a+n,b,b+n,a+n)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();return g}
// feuerfeste Platte
const platte=(b,x,z,l=.13,t=.10)=>kasten(b,l,.009,t,.0025,V(x,.0045,z),[.52,.50,.46],.85,0);
// Magnesiumband, haengt vom Ursprung nach unten; zt = 0 am unteren Ende. Dazu Flamme und blendendes Licht: brenne(p-Anteil 0…1, Staerke) liefert den Ort der Flamme
function magnesiumband(A,g_,l,b=.0052,{licht=1,rest=0}={}){
 const g=new T.PlaneGeometry(b,l,2,44);g.translate(0,-l/2,0);{const q=g.attributes.position;for(let i=0;i<q.count;i++){const x=q.getX(i),y=q.getY(i),t=-y/l,w=t*2.6+.5;q.setXYZ(i,x*Math.cos(w)+.0030*Math.sin(t*5.2),y,x*Math.sin(w)+.0034*Math.sin(t*4.1))}g.computeVertexNormals()}
 const m=new Brenngut(mitZeit(g,(x,y)=>1+y/l),{c0:[.62,.63,.65],c1:MGO,rm:[.40,.45,.95,0],glut:[1,.96,.88],nach:2.4,koern:40,band:.06,weg:rest});g_.add(m.m);const F=new Flamme('magnesium'),s1=new Schein(),s2=new Schein(),fu=new Glutfunken(18,[1,.95,.85]);A.dazu(F,s1,s2,fu);
 return{m,setze(q,st){const k=1+.12*Math.sin(W.t*31)*Math.sin(W.t*19)+.06*Math.sin(W.t*47),t=klemm(q,0,1),o=punkt(g_,.0030*Math.sin((1-t)*5.2),-l*(1-t),.0034*Math.sin((1-t)*4.1)),{x,y,z}=o;m.setze(q>0?q*1.02:-9,20*st);const e=st*k*licht;F.setze(x,y-.006,z,st*k,.050,.0140,.001,0);s1.setze(x,y+.006,z,.30,[.86,.93,1],.34*e);s2.setze(x,y+.006,z,.070,[1,1,1],3.8*e);A.licht(x,y+.045,z+.06,[.90,.96,1],1.05*e);
  fu.setze((i,r)=>{const u=(W.t*(1.3+r[0])+r[1])%1,a=r[2]*6.28;return i/18<st?[x+Math.cos(a)*.045*u,y+(r[3]-.3)*.055*u-.05*u*u,z+Math.sin(a)*.045*u,.0036,14*(1-u)]:null},st>.05);return o}}}
export const VERSUCHE={
 // ---------- Kapitel 1 ----------
 // Schwarzes Silberoxid zerfaellt schon in der Brennerflamme: Der Glimmspan flammt auf, zurueck bleibt Silber
 silberoxid(){
  const A=new Aufbau(7,[-.215,.150,.085,.315],[.06,.12]),{G,fl}=erhitzen(A),B=bett(.074,.42,3),pu=new Brenngut(B.g,{c0:[.020,.019,.022],c1:[.80,.80,.79],rm:[.95,0,.36,.92],glut:[1,.3,.06],koern:30,band:.30}),pe=new Perlen(70,SILBER,{rau:.16}),sp=glimmspan(A);G.add(pu.m,pe.m);
  A.teile=[['Silberoxid',[.050,.262,0]],['Glimmspan',[-.200,.125,.03]],['Brenner',[.085,.10,0]]];A.ende=[['silbrig glänzend',[.050,.262,0]],['flammt hell auf',[-.120,.290,0]]];A.klang=[['zuenden',.0,.02],['flamme',.02,.97]];A.knall=[[.445,()=>{Ton.zisch(0,.5,900,.8,.30,300);Ton.probe('zuenden',{v:.5,k:1.1})}]];
  return A.fertig(p=>{fl(auf(.0,.02,p)*(1-.0*p));const q=lin(.30,.82,p);pu.setze(-.35+1.65*q,0);pe.setze((i,r)=>{const g=.0009+r[3]*.0013,o=B.platz(r,g);return[...o,g*klemm((q*1.5-B.zt(...o)*.9)*5,0,1)]});
   const an=auf(.0,.10,p),st=auf(.435,.475,p),t=sp.setze(misch(-.200,-.1130,an),misch(.160,.2065,an),misch(.060,.001,an),st,.045+.10*lin(.45,1,p));A.hell=misch(.80,.58,auf(.40,.50,p));A.licht(t.x,t.y+.045,.09,WARM,.080*st*flacker(1))});
 },
 // Schwarzes Kupferoxid: Der Brenner allein reicht nicht, alles bleibt, wie es war
 cuo_heiss(){
  const A=new Aufbau(6.5,[-.215,.150,.085,.315],[.06,.12]),{G,fl}=erhitzen(A),B=bett(.074,.44,8),pu=new Brenngut(B.g,{c0:CUO,c1:CUO,rm:[.92,0,.92,0],koern:30,band:.3}),sp=glimmspan(A);G.add(pu.m);
  A.teile=[['Kupferoxid',[.050,.262,0]],['Glimmspan',[-.200,.125,.03]],['Brenner',[.085,.10,0]]];A.ende=[['immer noch schwarz',[.050,.262,0]],['glimmt nur weiter',[-.150,.240,.02]]];A.klang=[['zuenden',.0,.02],['flamme',.02,.97]];
  return A.fertig(p=>{fl(auf(.0,.02,p));pu.setze(-9,0);const an=auf(.0,.10,p);sp.setze(misch(-.200,-.1130,an),misch(.160,.2065,an),misch(.060,.001,an),0,.045+.03*p);A.hell=.72});
 },
 // ---------- Kapitel 2 ----------
 // Vier Metalle nacheinander in der Flamme: Magnesium blendet, Eisenwolle glueht durch, Kupfer wird schwarz, Gold bleibt Gold
 metalle(){
  const A=new Aufbau(8,[-.262,.262,.020,.330],[.0,.17]),{b}=A,X=[-.198,-.066,.066,.198],Y=.236,fl=X.map((x,i)=>brenner(A,x,[-.656,-.544,.544,.656][i]));kasten(b,.560,.009,.150,.0025,V(0,.0045,.010),[.075,.080,.088],.62,0);
  // Gestell: zwei Stative, eine Querstange, vier Halter mit Klemmen
  for(const s of [-1,1]){stativ(b,s*.285,-.125,.335);b.kiste(.022,.026,.026,V(s*.285,Y+.060,-.112),LACK,.38,.5);b.stab(V(s*.285,Y+.060,-.090),V(s*.285,Y+.060,-.078),.0042,MESSING,.3,1)}b.stab(V(-.312,Y+.060,-.103),V(.312,Y+.060,-.103),.0046,STAHL,.2,1);
  for(const x of X){b.kiste(.014,.018,.018,V(x,Y+.060,-.103),LACK,.38,.5);b.rohr([V(x,Y+.058,-.100),V(x,Y+.058,-.050),V(x,Y+.052,-.014),V(x,Y+.030,-.001),V(x,Y+.010,0)],.0021,STAHL,.24,1,22);b.kiste(.0100,.0160,.0030,V(x,Y+.004,.0022),STAHL,.28,1,[.10,0,0]);b.kiste(.0100,.0160,.0030,V(x,Y+.004,-.0022),STAHL,.28,1,[-.10,0,0])}
  const mg=new T.Group();mg.position.set(X[0],Y,0);A.dazu(mg);const M=magnesiumband(A,mg,.058,.0056,{licht:.9,rest:9}),fk=new Koerner(80,[MGO]),ra=new Dampf(44);
  const fe=wolle(.0205,170,V(.1,-1,.35),5);fe.m.position.set(X[1],Y-.021,0);const s=new Schein(),fu=new Glutfunken(34,[1,.55,.16]);
  const blech=()=>{const g=new T.PlaneGeometry(.036,.048,20,26);g.translate(0,-.024,0);const q=g.attributes.position;for(let i=0;i<q.count;i++)q.setZ(i,.0016*Math.sin(q.getX(i)*90+.6)+.0010*Math.sin(q.getY(i)*120));g.computeVertexNormals();return mitZeit(g,(x,y)=>Math.hypot(x*1.1,y+.048)/.056)};
  const cu=new Brenngut(blech(),{c0:KUPFER,c1:[.022,.020,.022],rm:[.34,.72,.75,.12],glut:[.95,.085,.008],nach:.42,koern:18,band:.30,anlauf:.9}),au=new Brenngut(blech(),{c0:GOLD,c1:GOLD,rm:[.26,.74,.26,.74],koern:18,band:.3});cu.m.position.set(X[2],Y,0);au.m.position.set(X[3],Y,0);cu.m.rotation.set(-.42,.22,0);au.m.rotation.set(-.42,-.22,0);A.dazu(fk,ra,fe,s,fu,cu,au);
  A.teile=[['Magnesium',[X[0],.312,0]],['Eisenwolle',[X[1],.312,0]],['Kupfer',[X[2],.312,0]],['Gold',[X[3],.312,0]]];A.ende=[['weißes Pulver',[X[0],.055,.055]],['schwarzblau',[X[1],.312,0]],['schwarzer Belag',[X[2],.312,0]],['unverändert',[X[3],.312,0]]];
  A.klang=[['zuenden',.0,.015],['zuenden',.18,.195],['zuenden',.38,.395],['zuenden',.58,.595],['flamme',.015,.92],['rieseln',.23,.43]];A.knall=[[.035,()=>Ton.zisch(0,1.4,2600,.6,.22,3400)]];
  return A.fertig(p=>{const an=(a,c)=>auf(a,a+.015,p)*(1-auf(c,c+.02,p));fl[0](an(.0,.20));fl[1](an(.18,.40));fl[2](an(.38,.70));fl[3](an(.58,.90));au.setze(-9,0);
   const q=lin(.035,.22,p),st=auf(.025,.045,p)*(1-auf(.205,.225,p)),h=auf(.42,.52,p)*(1-lin(.66,.80,p));cu.setze(p<.40?-9:-.42+1.75*lin(.40,.68,p),.42*h);
   const g=lin(.225,.44,p),e=bogen(.215,.47,p);fe.setze(p<.215?-9:g*1.18,3.2*(.85+.15*Math.sin(W.t*13)*Math.sin(W.t*7.7))*(1-lin(.42,.50,p)));const c=V(X[1],Y-.021+.0205*(-.75+1.5*g),.006);s.setze(c.x,c.y,c.z,.075,[1,.38,.08],.20*e*flacker(1,2));
   A.licht(...(e>h*.2?[X[1],c.y,.06]:[X[2],.24,.05]),e>h*.2?[1,.46,.13]:[1,.30,.10],Math.max(.15*e*flacker(2,2),.014*h));const o=M.setze(q,st);if(st<.02)A.licht(...(e>.02?[X[1],c.y,.06]:[X[2],.24,.05]),e>.02?[1,.46,.13]:[1,.30,.10],e>.02?.15*e*flacker(2,2):.014*h);
   fu.setze((i,r)=>{const t=(W.t*(1.1+r[0]*.8)+r[1])%1,a=r[2]*6.28;return i/44<e?[c.x+Math.cos(a)*(.010+.050*t*r[3]),c.y+.04*t*(r[3]-.25)-.10*t*t,c.z+Math.sin(a)*(.008+.045*t*r[3]),.0030*(1-t*.4),8*(1-t)**1.5]:null},e>.04);
   fallen(fk,p,[.06,.24],()=>[X[0],o.y-.004,.004],r=>[X[0]+(r[1]-.5)*.070,.0100,.056+(r[3]-.5)*.030],.0016);ra.bahn((t,w)=>A.gruppe.localToWorld(V(o.x+(w[2]-.5)*.04*t+Math.sin(t*5+W.t+w[0]*6)*.014*t,o.y+.012+t*(.15+w[3]*.08),(w[0]-.5)*.04*t)),Math.max(st,auf(.20,.22,p)*(1-lin(.24,.32,p)))*.8,.040,.6);
   A.hell=1-.72*auf(.020,.040,p)*(1-auf(.20,.24,p))-.42*auf(.20,.24,p)*(1-auf(.46,.54,p))-.24*auf(.46,.54,p)*(1-lin(.68,.80,p))});
 },
 // Zinkpulver im Tiegel: glueht hell auf, weisses Zinkoxid bleibt (heiss ist es gelblich)
 zink(){
  const A=new Aufbau(6,[-.105,.105,.130,.330],[.10,.50]),{b}=A,Y=.200,fl=brenner(A,0,.544);b.ring(.054,.0036,V(0,Y,0),LACK,.5,.6);for(let i=0;i<3;i++){const a=i*2.0944+.55,c=Math.cos(a),s=Math.sin(a);b.stab(V(c*.054,Y,s*.054),V(c*.082,0,s*.082),.0036,LACK,.5,.6)}
  // Tondreieck auf dem Dreifuss, darin ein Graphittiegel
  for(let i=0;i<3;i++){const a=i*2.0944,c=Math.cos(a),s=Math.sin(a),k=.0225,l=.036;b.stab(V(c*k-s*l,Y+.004,s*k+c*l),V(c*k+s*l,Y+.004,s*k-c*l),.0044,[.50,.30,.19],.9,0);b.stab(V(c*k-s*.060,Y+.004,s*k+c*.060),V(c*k+s*.060,Y+.004,s*k-c*.060),.0010,STAHL,.4,1)}
  b.dreh([[0,-.0135],[.0100,-.0135],[.0135,-.0110],[.0215,.0080],[.0268,.0300],[.0285,.0318],[.0268,.0330],[.0246,.0300],[.0195,.0085],[.0120,-.0085],[0,-.0100]],V(0,Y+.0040,0),[.085,.085,.092],.52,.25,undefined,52);
  const zn=new Brenngut(mitZeit(haufen(.0240,.0085,4),(x,y,z)=>Math.hypot(x+.014,z-.008)/.040),{c0:[.105,.110,.120],c1:[.82,.82,.79],rm:[.72,.30,.95,0],glut:[.92,1,.90],nach:.7,koern:52,band:.24});zn.m.position.set(0,Y+.0275,0);
  const f=[0,1,2].map(()=>new Flamme('zink')),s=new Schein(),s2=new Schein(),ra=new Dampf(64),fk=new Koerner(40,[[.84,.86,.84]]),fu=new Glutfunken(24,[.80,1,.88]);A.dazu(zn,...f,s,s2,ra,fk,fu);
  A.teile=[['Zinkpulver',[.012,Y+.050,0]],['Tiegel im Tondreieck',[.045,Y+.004,.03]],['Brenner',[.030,.09,.02]]];A.ende=[['weißes Pulver',[.012,Y+.050,0]]];A.klang=[['zuenden',.0,.02],['flamme',.02,.62]];A.knall=[[.262,()=>Ton.zisch(0,2.4,1900,.7,.20,2600)]];
  return A.fertig(p=>{fl(auf(.0,.02,p)*(1-auf(.60,.63,p)));const q=lin(.25,.66,p),e=auf(.25,.30,p)*(1-auf(.62,.71,p)),heiss=auf(.40,.60,p)*(1-lin(.80,.95,p));zn.setze(p<.12?-9:-.40+.30*lin(.12,.25,p)+1.75*q,1.9*Math.max(.35*lin(.12,.25,p),e)*(1-lin(.68,.80,p)));zn.m.userData.c1.set(misch(.82,.90,heiss),misch(.82,.76,heiss),misch(.79,.30,heiss),0);
   const y=Y+.030,k=flacker(1,2.2);f[0].setze(-.007+.006*q,y,.003,e,.095*k,.0175,Math.sin(W.t*2.1)*.008,0);f[1].setze(.008,y,-.004,e*.85,.072*flacker(4,2.6),.0140,.006+Math.sin(W.t*2.9)*.006,0);f[2].setze(-.002,y,.009,e*.7,.050*flacker(8,3),.0110,-.006,.004);s.setze(0,y+.03,0,.24,[.66,1,.82],.30*e*k);s2.setze(0,y+.012,0,.060,[.92,1,.95],1.5*e*k);A.licht(0,y+.09,.05,[.74,1,.84],.42*e*k+.02*heiss);A.hell=1-.66*auf(.22,.29,p)*(1-auf(.66,.76,p));
   ra.bahn((t,w)=>A.gruppe.localToWorld(V((w[2]-.5)*.05*t+Math.sin(t*5+W.t+w[0]*6)*.016*t,y+.04+t*(.17+w[3]*.10),(w[0]-.5)*.05*t)),Math.max(e,lin(.60,.66,p)*(1-lin(.72,.85,p))),.048,.55);
   fk.setze((i,r)=>{const t=(W.t*(.22+r[0]*.16)+r[1])%1,a=r[2]*6.28+t*3;return i/40<e?[Math.cos(a)*(.012+.075*t),y+.05+t*.17-.12*t*t*r[3],Math.sin(a)*(.012+.055*t),.0011+r[3]*.0014]:null});fu.setze((i,r)=>{const t=(W.t*(1+r[0])+r[1])%1,a=r[2]*6.28;return i/24<e?[Math.cos(a)*.055*t,y+.02+.10*t*(.4+r[3])-.08*t*t,Math.sin(a)*.05*t,.0032*(1-t*.5),9*(1-t)]:null},e>.05)});
 },
 // ---------- Kapitel 3 ----------
 // Kupferoxid und Kohlenstoff: glueht auf, auch ohne Brenner weiter; das Gas truebt Kalkwasser, zurueck bleiben Kupferkoernchen
 cuo_c(){
  const A=new Aufbau(7.5,[-.205,.235,.010,.310],[.06,.13]),{b,gl}=A,gx=-.150,G=reagenz(A,gx,.2275,.05,true),k=punkt(G,-.128,0,0),fl=brenner(A,gx+.028,-.544),B=bett(.082,.46,6),bx=.165;stativ(b,k.x,-.115,.30);klemme(b,V(k.x,k.y,-.115),V(k.x,k.y,0),RR+.0012);schirm(b,gx+.030,.236,.150,.112,k.x);
  const pu=new Brenngut(B.g,{c0:[.016,.015,.016],c1:[.085,.036,.024],rm:[.95,0,.80,0],glut:[1,.36,.05],nach:.75,koern:34,band:.22}),pe=new Perlen(120,KUPFER,{rau:.24}),s=new Schein(),s2=new Schein(),bl=new Blasen(34);G.add(pu.m,pe.m);A.dazu(s,s2,bl);
  // Stopfen und Glasrohr hinueber ins Kalkwasser
  const m0=punkt(G,-RL+.012,0,0),m1=punkt(G,-RL-.012,0,0),d=m1.clone().sub(m0).normalize();b.stab(m0,m1,RR-.0008,GUMMI,.6,0,RR+.0026,30);gl.rohr(knick([m0.clone().addScaledVector(d,-.012),m1.clone().addScaledVector(d,.030),V(bx-.030,.228,0),V(bx,.200,0),V(bx,.022,0)],.020),.0036,.6,90);const K=A.gef('becher',bx);
  A.teile=[['Kupferoxid und Kohlenstoff',[gx+.020,.264,0]],['Kalkwasser',[bx+.030,.075,.04]],['Brenner',[gx+.050,.10,0]]];A.ende=[['rötliche Körnchen',[gx+.020,.264,0]],['milchig trüb',[bx+.030,.075,.04]]];A.klang=[['zuenden',.0,.02],['flamme',.02,.42],['kochen',.30,.95]];A.knall=[[.31,()=>Ton.zisch(0,.7,700,.7,.16,300)]];
  return A.fertig(p=>{fl(auf(.0,.02,p)*(1-auf(.40,.43,p)));const q=lin(.28,.74,p),g=bogen(.28,.76,p)**.7,f=.90+.10*Math.sin(W.t*9)*Math.sin(W.t*6.1);pu.setze(p<.16?-9:-.42+.27*lin(.16,.28,p)+1.55*q,3.3*Math.max(.25*lin(.16,.28,p),g)*f*(1-lin(.76,.86,p)));
   pe.setze((i,r)=>{const v=.0010+r[3]*.0016,o=B.platz(r,v);return[...o,v*klemm((lin(.40,.90,p)*1.5-B.zt(...o)*.8)*4,0,1)]});const c=punkt(G,-B.lang*(.42-.30*Math.sin(q*5)*(1-q)),-.003,.004);s.setze(c.x,c.y,c.z,.090,[1,.40,.08],.34*g*f);s2.setze(c.x,c.y-.002,c.z+.004,.032,[1,.55,.16],.9*g*f);A.licht(c.x,c.y+.05,.16,[1,.48,.14],.15*g*f);A.hell=1-.42*auf(.24,.32,p)*(1-auf(.74,.86,p));
   const m=lin(.40,.90,p),an=p>.30&&p<.955;K.setze({wasser:3.9,kalk:2.2*m,sw:1,wirbel:an?.5:.12});bl.setze((i,r)=>{const t=(W.t*(1.25+r[0]*.25)+r[1])%1;return an&&i/34<1-.55*m?[bx+(r[2]-.5)*.020*(.3+t)+Math.sin(t*11+r[3]*6)*.0016,.021+t*.039,(r[3]-.5)*.020*(.3+t)+.012,.0016+r[0]*.0020+t*.0008]:null},L.streu.value)});
 },
 // Kupferoxid und Eisen: glueht hell auf. Ein Magnet zieht vorher die Eisenkoernchen an, nachher fast nichts mehr
 cuo_fe(){
  const A=new Aufbau(7,[-.150,.165,.090,.325],[.06,.12]),{G,fl}=erhitzen(A),B=bett(.076,.46,12),pu=new Brenngut(B.g,{c0:[.026,.025,.028],c1:[.030,.022,.021],rm:[.92,0,.88,0],glut:[1,.52,.14],nach:.62,koern:34,band:.20}),fe=new Perlen(110,EISEN,{rau:.38,saat:4}),cu=new Perlen(120,KUPFER,{rau:.24,saat:9}),s=new Schein(),s2=new Schein(),fu=new Glutfunken(20,[1,.60,.20]);G.add(pu.m,fe.m,cu.m);
  const mb=new Bau(),MG=new T.Group();mb.add(new T.TorusGeometry(.0165,.0052,12,26,PI),ROT,.32,0);for(const i of [-1,1]){mb.stab(V(i*.0165,0,0),V(i*.0165,-.014,0),.0052,ROT,.32,0);mb.stab(V(i*.0165,-.014,0),V(i*.0165,-.024,0),.0053,STAHL,.22,1)}MG.add(mb.netz());A.dazu(s,s2,fu,MG);MG.rotation.set(.62,.25,0);
  A.teile=[['Kupferoxid und Eisen',[.040,.190,.03]],['Magnet',[.030,.300,.02]],['Brenner',[.085,.10,0]]];A.ende=[['rote Körnchen, schwarzes Pulver',[.046,.190,.03]],['zieht kaum etwas an',[.030,.300,.02]]];A.klang=[['zuenden',.13,.15],['flamme',.15,.36]];A.knall=[[.31,()=>Ton.zisch(0,1.1,1200,.7,.24,400)]];
  return A.fertig(p=>{fl(auf(.13,.15,p)*(1-auf(.34,.37,p)));const q=lin(.30,.70,p),g=bogen(.29,.77,p)**.6,f=.92+.08*Math.sin(W.t*13)*Math.sin(W.t*7.3);pu.setze(p<.20?-9:-.42+.25*lin(.20,.30,p)+1.6*q,5.2*Math.max(.18*lin(.20,.30,p),g)*f*(1-lin(.74,.86,p)));
   // Magnet: kommt vor dem Erhitzen und noch einmal danach von oben ans Glas
   const da=1-auf(.075,.135,p)+auf(.84,.94,p),mx=-.022;MG.position.copy(punkt(G,mx,.0400+.075*(1-da),.0190+.03*(1-da)));
   const pl=(r,v,zug)=>{const o=B.platz(r,v);if(zug>0){const n=Math.exp(-(((o[0]-mx)/.021)**2)*1.6)*zug;if(n>.25){const w=.62+(r[2]-.5)*1.5;return[misch(o[0],mx+(r[0]<.5?-1:1)*(.012+(r[1]-.5)*.012),n),misch(o[1],Math.cos(w)*(B.r-v),n),misch(o[2],Math.sin(w)*(B.r-v),n)]}}return o};
   fe.setze((i,r)=>{const v=.0008+r[3]*.0010,o=B.platz(r,v),weg=klemm((q*1.5-B.zt(...o)*.9)*5,0,1);return[...pl(r,v,(1-auf(.085,.130,p))*(p<.2?1:0)),v*(1-weg)]});cu.setze((i,r)=>{const v=.0010+r[3]*.0016,o=B.platz(r,v);return[...o,v*klemm((lin(.42,.80,p)*1.5-B.zt(...o)*.8)*4,0,1)]});
   const c=punkt(G,-B.lang*(.42-.26*Math.sin(q*5)*(1-q)),-.003,.004);s.setze(c.x,c.y,c.z,.110,[1,.50,.14],.42*g*f);s2.setze(c.x,c.y-.002,c.z+.004,.036,[1,.72,.32],1.3*g*f);A.licht(c.x,c.y+.05,.16,[1,.56,.20],.20*g*f);A.hell=1-.46*auf(.26,.33,p)*(1-auf(.72,.84,p));
   fu.setze((i,r)=>{const t=(W.t*(1.3+r[0]*.6)+r[1])%1,o=punkt(G,-.010-.075*t*r[2],-.002+.010*t*(1-t)*r[3],(r[3]-.5)*.014);return i/20<g*.8?[o.x,o.y,o.z,.0026*(1-t*.5),9*(1-t)]:null},g>.05)});
 },
 // Kupferoxid und Silber: Es passiert nichts, denn Silber ist edler als Kupfer
 cuo_ag(){
  const A=new Aufbau(6,[-.150,.165,.090,.315],[.06,.12]),{G,fl}=erhitzen(A),B=bett(.076,.46,15),pu=new Brenngut(B.g,{c0:CUO,c1:CUO,rm:[.92,0,.92,0],koern:32,band:.3}),ag=new Perlen(130,SILBER,{rau:.18});G.add(pu.m,ag.m);
  A.teile=[['Kupferoxid und Silber',[.045,.262,0]],['Brenner',[.085,.10,0]]];A.ende=[['unverändert: schwarz und silbrig',[.045,.262,0]]];A.klang=[['zuenden',.0,.02],['flamme',.02,.97]];
  return A.fertig(p=>{fl(auf(.0,.02,p));pu.setze(-9,0);ag.setze((i,r)=>{const v=.0009+r[3]*.0014;return[...B.platz(r,v),v]});A.hell=.74});
 },
 // ---------- Kapitel 5 ----------
 // Brennendes Magnesium im Kohlenstoffdioxid: brennt weiter, weisses Pulver und schwarze Flocken
 mgco2(){
  const A=new Aufbau(7.5,[-.265,.215,.0,.390],[.05,.14]),{b,gl}=A,bx=-.165,cx=.075,R=.0385,H=.235,fl=brenner(A,bx,-.544),l=.060;
  // Standzylinder mit Fuss, unten etwas Sand; die Glasplatte liegt anfangs obenauf
  gl.dreh([[0,.0005],[.050,.0005],[.0525,.0030],[.0510,.0070],[.0420,.0095],[R+.0010,.0130],[R,.0180],[R,H-.004],[R+.0030,H],[R+.0010,H+.0012],[R-.0022,H-.004],[R-.0022,.0170],[R-.0070,.0120],[0,.0120]],V(cx,0,0),undefined,56);b.dreh([[0,.0124],[R-.0050,.0126],[R-.0026,.0180],[R-.0030,.0215],[R*.5,.0235],[0,.0228]],V(cx,0,0),[.24,.155,.085],.95,0);
  const PG=new T.Group(),pg=new Glasbau();pg.add(new T.BoxGeometry(.094,.0028,.094),.16);PG.add(pg.netz());A.dazu(PG);
  // Halter: Stange mit Klemme, Messingdeckel und Holzgriff; daran haengt das Magnesiumband
  const HG=new T.Group(),hb=new Bau();hb.stab(V(0,.004,0),V(0,.300,0),.0019,STAHL,.24,1);hb.kiste(.0092,.0150,.0028,V(0,.001,.0020),STAHL,.28,1,[.10,0,0]);hb.kiste(.0092,.0150,.0028,V(0,.001,-.0020),STAHL,.28,1,[-.10,0,0]);hb.dreh([[0,0],[R+.0050,0],[R+.0060,.0010],[R+.0050,.0020],[.0060,.0022],[.0050,.0100],[0,.0102]],V(0,.122,0),MESSING,.24,1,undefined,44);hb.stab(V(0,.215,0),V(0,.330,0),.0075,HOLZ,.55,0,.0088,18);HG.add(hb.netz());A.dazu(HG);
  const M=magnesiumband(A,HG,l,.0056,{rest:7}),fw=new Koerner(130,[MGO]),fs=new Koerner(110,[[.012,.011,.012],[.020,.018,.018]]),ra=new Dampf(46);A.dazu(fw,fs,ra);const r_=zufall(19),haft=[...Array(110)].map(()=>[r_(),r_()*PI*2,r_()]);
  A.teile=[['Magnesiumband',[bx+.030,.255,0]],['Kohlenstoffdioxid',[cx+.030,.150,.03]],['Brenner',[bx+.020,.08,0]]];A.ende=[['schwarze Flocken',[cx+.036,.120,.03]],['weißes Pulver',[cx+.036,.040,.03]]];A.klang=[['zuenden',.0,.012],['flamme',.012,.12]];A.knall=[[.055,()=>Ton.zisch(0,2.0,2600,.6,.22,3400)],[.31,()=>Ton.zisch(0,3.6,1700,.7,.24,900)],[.42,()=>Ton.probe('klirren',{v:.05,k:2.2})]];
  return A.fertig(p=>{fl(auf(.0,.012,p)*(1-auf(.11,.13,p)));const zu=auf(.030,.090,p);PG.position.set(cx-.0+.150*zu,H+.0026-(H-.001)*auf(.055,.110,p)+.012*Math.sin(PI*zu),.055*zu);PG.rotation.z=-.10*Math.sin(PI*zu);
   // zur Flamme, hinueber zum Zylinder, hinein (0,1…0,3)
   const u=auf(.0,.045,p),v=auf(.085,.165,p),t=auf(.150,.300,p),oben=H+l+.040;HG.position.set(misch(misch(bx+.055,bx+.004,u),cx,v),misch(misch(.262,.236,u),oben,v),0);HG.position.y=misch(HG.position.y,H+.0014-.122,t)+.020*Math.sin(PI*v);HG.rotation.z=-.06*Math.sin(PI*v)*(1-t);
   const q=lin(.050,.93,p),st=auf(.045,.060,p)*(1-auf(.90,.945,p)),im=auf(.28,.34,p),k=im?.86+.14*Math.sin(W.t*37)*Math.sin(W.t*23):1,o=M.setze(q,st*k);A.hell=1-.78*auf(.045,.075,p)*(1-auf(.90,.97,p));
   ra.bahn((w,z)=>{const h=im?Math.min(H-.012,o.y+.01+w*.16):o.y+.012+w*(.16+z[3]*.08),a=z[2]*6.28+w*4;return A.gruppe.localToWorld(im?V(cx+Math.cos(a)*R*.62*Math.min(1,w*2.2),h-.05*Math.max(0,w-.6),Math.sin(a)*R*.62*Math.min(1,w*2.2)):V(o.x+(z[2]-.5)*.05*w,h,(z[0]-.5)*.05*w))},Math.max(st,lin(.88,.92,p)*(1-lin(.95,1,p))*.7)*(im?.55:.9),im?.026:.045,.45);
   fallen(fw,p,[.36,.93],()=>[cx+(Math.random()-.5)*.004,o.y-.004,0],r=>[cx+(r[1]-.5)*R*1.35,.0236+r[2]*.0010,(r[3]-.5)*R*1.30],.0018);
   // Kohlenstoff: schwarze Flocken wirbeln und bleiben zum Teil am Glas haengen
   fs.setze((i,r)=>{const t0=.38+.55*(i+r[0])/110,s=klemm((p-t0)/.075,0,1);if(!s)return null;const [h,a,g]=haft[i],wand=i%5<3,e=1-(1-s)**2;return wand?[cx+Math.cos(a)*(R-.0030)*e,misch(o.y+.010,.030+h*h*.125,s),Math.sin(a)*(R-.0030)*e,.0010+g*.0016]:[cx+Math.cos(a)*(R-.006)*Math.sqrt(h)*e,misch(o.y,.0242,s*s),Math.sin(a)*(R-.006)*Math.sqrt(h)*e,.0010+g*.0014]})});
 },
 // ---------- Kapitel 4 ----------
 // Thermitverfahren: Lehrerversuch im Freien. Ein Tontopf mit Eisenoxid und Aluminium steht im Dreifuss, darunter eine Form aus Sand. Masse in Metern, Boden = 0
 thermit(){
  const A=new Aufbau(8,[-.80,.80,-.17,1.60],[-.16,.24]),b=new Bau(),YB=.66,YO=.95,YS=.112;A.weit=9;let hl=1;A.licht=(x,y,z,f,st)=>blitzLicht(A.gruppe.localToWorld(V(x,y,z)),f,.6,st*hl);   // hl: nachts ist das Bild heller belichtet, darum brennt es dann schwaecher
  // Dreifuss, Tontopf mit Loch im Boden
  b.ring(.133,.010,V(0,.835,0),LACK,.5,.6);for(let i=0;i<3;i++){const a=i*2.0944+.52,c=Math.cos(a),s=Math.sin(a);b.stab(V(c*.137,.835,s*.137),V(c*.330,.0,s*.330),.0095,LACK,.5,.6);b.stab(V(c*.330,.004,s*.330),V(c*.330,.0,s*.330),.024,LACK,.5,.6)}
  const TON=[.50,.205,.105];b.dreh([[.018,YB],[.080,YB],[.086,YB+.008],[.142,YO-.055],[.160,YO-.055],[.164,YO-.048],[.166,YO+.008],[.160,YO+.014],[.150,YO+.010],[.144,YO-.040],[.074,YB+.020],[.018,YB+.018],[.018,YB]],V(0,0,0),TON,.85,0,undefined,52);
  // Sandform: Holzkasten, Sand, laengliche Vertiefung
  for(const s of [-1,1]){b.kiste(.640,.100,.022,V(0,.050,s*.182),[.33,.215,.12],.8,0);b.kiste(.022,.100,.342,V(s*.309,.050,0),[.33,.215,.12],.8,0)}
  {const g=new T.PlaneGeometry(.598,.344,84,48);g.rotateX(-PI/2);const q=g.attributes.position,r=zufall(5);for(let i=0;i<q.count;i++){const x=q.getX(i),z=q.getZ(i),dx=Math.abs(x)-.185,dz=Math.abs(z)-.036,d=Math.hypot(Math.max(dx,0),Math.max(dz,0))+Math.min(Math.max(dx,dz),0);q.setY(i,YS-.012+.006*Math.sin(x*23+1)*Math.sin(z*31)+(r()-.5)*.003+.010*auf(.045,.014,d)*auf(-.004,.012,d)-.040*(1-auf(-.012,.010,d)))}g.computeVertexNormals();b.add(g,[.40,.285,.165],.96,0)}
  // Absperrung: Pfosten mit rot-weisser Kette. Eimer mit trockenem Sand und Schaufel
  const R=2.35,P=[-16,20,56,92,128,164,200].map(w=>{const a=w*PI/180,x=Math.cos(a)*R,z=-Math.sin(a)*R;b.dreh([[0,0],[.150,0],[.150,.012],[.045,.035],[0,.035]],V(x,0,z),LACK,.6,.2);for(let i=0;i<5;i++)b.stab(V(x,.03+i*.17,z),V(x,.20+i*.17,z),.021,i%2?[.80,.79,.76]:ROT,.45,0);b.stab(V(x,.88,z),V(x,.905,z),.021,ROT,.45,0,.008);return V(x,.80,z)});
  for(let i=0;i<P.length-1;i++){const o=t=>{const p=P[i].clone().lerp(P[i+1],t);p.y-=.24*4*t*(1-t);return p};for(let k=0;k<14;k++)b.stab(o(k/14),o((k+1)/14),.0085,k%2?[.80,.79,.76]:ROT,.5,0,.0085,7)}
  b.dreh([[0,0],[.105,0],[.110,.006],[.142,.250],[.148,.254],[.146,.262],[.138,.258],[.130,.205],[.070,.225],[0,.232]],V(-1.02,0,-.62),ROT,.4,0,undefined,36);b.dreh([[0,.236],[.075,.229],[.131,.208]],V(-1.02,.001,-.62),[.44,.32,.19],.95,0,undefined,36);b.ring(.139,.0035,V(-1.02,.262,-.62),STAHL,.4,.9,[-.5,0,0],PI);b.stab(V(-1.03,.20,-.62),V(-.93,.78,-.78),.013,HOLZ,.6,0);b.kiste(.09,.018,.018,V(-.93,.785,-.78),HOLZ,.6,0,[0,.6,0]);
  const n=b.netz();n.material=hofStoff();A.dazu(n);
  // Gemisch, Zuendband, Feuer
  const po=new Brenngut(mitZeit(haufen(.146,.030,6),(x,y,z)=>Math.hypot(x,z)/.16),{c0:[.200,.062,.036],c1:[.050,.044,.044],rm:[.95,0,.70,.1],glut:[1,.50,.13],nach:.16,koern:9,band:.30});po.m.position.y=YO-.036;const bg=new T.Group();bg.position.set(.012,YO-.010,.02);bg.rotation.set(PI+.16,0,.22);bg.scale.setScalar(1.7);A.dazu(po,bg);const M=magnesiumband(A,bg,.070,.0056,{licht:0,rest:1.2});
  const f=[0,1,2,3].map(()=>new Flamme('thermit')),s=new Schein(),s2=new Schein(),s3=new Schein(),fu=new Glutfunken(110,[1,.66,.26]);A.dazu(...f,s,s2,s3,fu);
  // fluessiges Eisen: Strahl aus dem Topf und Barren in der Form
  const st=glut(1.15),sg=new T.CylinderGeometry(.0095,.0125,1,12,1);sg.translate(0,-.5,0);const strahl=new T.Mesh(sg,st.m);const eg=new T.PlaneGeometry(.420,.104,60,14);eg.rotateX(-PI/2);const ei=new Brenngut(mitZeit(eg,x=>Math.abs(x)/.21*.62),{c0:[.05,.03,.02],c1:[.10,.085,.080],rm:[.4,.6,.55,.5],glut:[1,.50,.12],nach:.045,koern:16,band:.24});A.dazu(strahl,ei);
  A.teile=[['Eisenoxid und Aluminium',[.02,YO+.09,0]],['Sandform',[.34,.11,.12]],['Abstand halten!',[-1.55,.86,-1.7]]];A.ende=[['Schlacke',[.02,YO+.06,0]],['glühendes, flüssiges Eisen',[.02,-.04,.36]]];A.klang=[['flamme',.14,.80],['giessen',.56,.90]];
  A.knall=[[.020,()=>{Ton.probe('zuenden',{v:.7});Ton.zisch(0,1.1,3400,.6,.16,4200)}],[.150,()=>{Ton.probe('knall',{v:.5,k:.8});Ton.zisch(0,4.8,2300,.5,.40,900)}],[.56,()=>Ton.zisch(0,2.9,800,.7,.24,340)]];let z1=0,z2=0,z3=0,vor=0;
  const o=V(0,YO+.05,0),w=(x,y,z)=>A.gruppe.localToWorld(V(x,y,z));
  return A.fertig(p=>{const lauf=p!==vor;vor=p;hl=klemm((.60/W.z.belichtung)**.85,.25,1.15);const zq=lin(.015,.145,p),za=auf(.015,.03,p)*(1-auf(.15,.17,p)),fe=auf(.140,.200,p)*(1-auf(.60,.80,p)),k=flacker(1,2.4),rest=1-lin(.70,1,p);M.setze(zq,za);if(za>.02)A.licht(0,YO+.25,.1,[.95,1.05,1.2],16*za);
   po.setze(p<.13?-9:-.40+2.1*lin(.13,.40,p),misch(3.0,9,Math.max(fe,rest*.35)));
   const ff=fe*(.35+.65*hl);f[0].setze(0,YO-.05,0,ff,(.62+.10*Math.sin(W.t*9))*k*(.35+.65*fe),.150,Math.sin(W.t*2.3)*.06,.03);f[1].setze(-.05,YO-.05,.03,ff*.9,.44*flacker(4,3),.105,-.10+Math.sin(W.t*3.1)*.04,0);f[2].setze(.06,YO-.05,-.02,ff*.9,.50*flacker(7,3),.100,.10+Math.sin(W.t*2.7)*.04,.02);f[3].setze(0,YO-.05,.06,ff*.8,.32*flacker(9,3),.110,.02,.10);
   s.setze(0,YO+.22,0,1.55,[1,.60,.24],.42*fe*k*hl);s2.setze(0,YO+.10,0,.42,[1,.84,.52],2.6*fe*k*hl);
   // das Eisen laeuft unten heraus und fuellt die Form
   const an=lin(.550,.580,p),zu=lin(.865,.900,p),y1=misch(YB+.01,YS-.03,zu*zu),y0=misch(YB+.01,YS-.03,an*an),da=an>0&&zu<1;strahl.visible=da;strahl.position.set(0,y1,0);strahl.scale.set(1+.16*Math.sin(W.t*23),Math.max(.001,y1-y0),1+.16*Math.sin(W.t*19+1));st.h.value=1;const voll=lin(.580,.92,p);ei.m.visible=voll>0;ei.m.position.y=YS-.047+.028*voll;ei.setze(-.3+1.75*lin(.575,.75,p),8.5*(1-.50*lin(.90,1,p)));s3.setze(0,YS+.02,.02,.46,[1,.48,.14],(da?1.0:.42)*voll**.4*hl);
   if(fe>.05)A.licht(0,YO+.35,0,[1.25,1.02,.68],(27+7*Math.sin(W.t*37)*Math.sin(W.t*23))*fe+6);else if(voll>0)A.licht(0,.42,.10,[1.2,.62,.24],misch(12,6,lin(.88,1,p)));
   fu.setze((i,r)=>{const t=(W.t*(.75+r[0]*.6)+r[1])%1,a=r[2]*6.283,v=.35+r[3]*1.05;return i/110<fe?[Math.cos(a)*v*t,YO+.05+(1.0+r[0]*1.7)*t-2.2*t*t,Math.sin(a)*v*t,.022*(1-t*.55),16*(1-t)**1.3]:null},fe>.04);
   if(!lauf||!A.gruppe.parent)return;if(W.t<z1-3){z1=z2=z3=0}                                                    // Funken, Rauch und kleine Feuerbaelle der Stadt
   if(fe>.10&&W.t>z1){z1=W.t+.10;spritzer(w(0,YO+.04,0),{weit:.75+.55*fe,n:1,farbe:[1.3,.72,.24],richt:[0,1.5*fe,0],dick:.42})}if(fe>.12&&W.t>z2){z2=W.t+.17;knall(w((Math.random()-.5)*.16,YO+.12+Math.random()*.34,(Math.random()-.5)*.16),.13+Math.random()*.14,[1,.70,.30],.42,28*fe*hl)}
   if(fe>.10&&W.t>z3){z3=W.t+.34;puff(w(0,YO+.42,0),{s:.95+.5*fe,art:2,d:5.5})}if(da&&W.t>z1){z1=W.t+.20;spritzer(w(0,YS,0),{weit:.32,n:.55,farbe:[1.2,.62,.18],dick:.42})}});
 },
};
// Hof neben der Giesshalle: Mitte des Versuchs, Drehung (die Kamera steht im Westen). leute = Plaetze fuer Forscherin oder Forscher und Hugo, im Mass des Versuchs
VERSUCHE.thermit.hof={x:65.2,z:-22.6,dreh:-PI/2,leute:{held:[1.45,-3.55],hugo:[-1.35,-3.75]}};
// Wie die Geraete im Labor, dazu das Licht vom Feuer (die Stadt rechnet es selbst, siehe schalenLicht in gelaende.js)
let _hof;function hofStoff(){if(_hof)return _hof;const m=_hof=new T.MeshStandardNodeMaterial(),q=attribute('rm','vec2'),c=vertexColor().rgb;m.colorNode=c;m.roughnessNode=q.x;m.metalnessNode=q.y;m.emissiveNode=Fn(()=>{const l=U.blitz.xyz.sub(positionWorld).toVar(),d2=dot(l,l).toVar();return c.mul(U.blitzFarbe).mul(max(dot(normalWorld,l).div(d2.sqrt().add(.01)),0).mul(.9).add(.1)).div(d2.add(.9)).mul(U.blitz.w).mul(.34)})();return m}
// Kruemel, die nacheinander herunterfallen und liegen bleiben. ort(r) = Startpunkt, ziel(r) = Platz unten, z = [von, bis] im Fortschritt
function fallen(k,p,[a,b],ort,ziel,gr){k.setze((i,r)=>{const t0=a+(b-a)*(i+r[0])/k.n,t=klemm((p-t0)/.035,0,1);if(!t)return null;const o=ort(r,t0),q=ziel(r);return[misch(o[0],q[0],t),misch(o[1],q[1],t*t),misch(o[2],q[2],t),gr*(.6+r[2]*.8)]})}
