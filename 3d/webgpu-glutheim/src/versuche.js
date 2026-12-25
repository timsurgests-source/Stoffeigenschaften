// Brennlabor: die zwoelf Versuche als Aufbau auf dem Tisch. Jeder Aufbau haengt nur vom Fortschritt p (0…1) ab; Zeiten und Verlauf sind dieselben wie in der Zeichnung des 2D-Spiels (dort burnScene)
// teile = Schilder vor dem Versuch, ende = Schilder danach (nur, was man sieht), hell = Raumlicht (kleiner = abgedunkelt)
import * as T from 'three/webgpu';
import {W,klemm,zufall} from './welt.js';
import {raumFarben as L} from './laborraum.js';
import {V,dreh,Bau,Glasbau,Koerner,Tropfen,Dampf} from './stoffe.js';
import {Flamme,Schein,Glutfunken,Blasen,flacker} from './feuer.js';
import {lin,auf,bogen,misch,STAHL,LACK,MESSING,GUMMI,KORK,WEISS,HOLZ,Aufbau,stativ,klemme,brenner,zange,feuerzeug,ringNetz,Kerze,wolle,brocken,locke,zusammen,mitZeit,Brenngut,knick,punkt,kasten,saeule,wasserRohr,beschlag,waage,anzeige,netzgeraet,einrahmen} from './geraete.js';
export {einrahmen};
import {Ton} from './ton.js';
const PI=Math.PI,WARM=[1,.60,.25],KOHLE=[.022,.018,.016],SPAN=[.56,.37,.19];
// Untertasse aus Porzellan
const teller=(b,x,z,r=.05)=>b.dreh([[0,0],[r*.62,0],[r*.66,.003],[r*.97,.0085],[r,.0105],[r*.965,.0105],[r*.62,.0045],[0,.0040]],V(x,0,z),WEISS,.16,0);
// feuerfeste Platte
const platte=(b,x,z,l=.13,t=.10)=>kasten(b,l,.009,t,.0025,V(x,.0045,z),[.52,.50,.46],.85,0);
// Probe an der Tiegelzange: liegt erst auf dem Tisch (hs = Hoehe der Zangenspitze), kommt in die Flamme, dann ans Ziel. z = [Weg zur Flamme von, bis, Weg zum Ziel von, bis]
function fuehren(g,p,hs,ruhe,flamme,ziel,z){
 const u=auf(z[0],z[1],p),v=auf(z[2],z[3],p),q=g.position.set(ruhe[0],hs,ruhe[1]).lerp(V(...flamme),u).lerp(V(...ziel),v);q.y+=.030*Math.sin(PI*u)*(1-v)+.012*Math.sin(PI*v)+Math.sin(W.t*2.3)*.0006*u;q.x+=Math.sin(W.t*1.7+1)*.0007*u;g.rotation.z=misch(-.212-hs/.215,0,u);
}
// Kruemel, die nacheinander herunterfallen und liegen bleiben. ort(r) = Startpunkt, ziel(r) = Platz unten, z = [von, bis] im Fortschritt
const fallen=(k,p,[a,b],ort,ziel,gr)=>k.setze((i,r)=>{const t0=a+(b-a)*(i+r[0])/k.n,t=klemm((p-t0)/.035,0,1);if(!t)return null;const o=ort(r,t0),q=ziel(r);return[misch(o[0],q[0],t),misch(o[1],q[1],t*t),misch(o[2],q[2],t),gr*(.6+r[2]*.8)]});
export const VERSUCHE={
 // ---------- Kapitel 1 ----------
 // Glas ueber die brennende Kerze stuelpen: die Flamme wird kleiner und geht aus
 kerzeglas(){
  const A=new Aufbau(6.5,[-.17,.29,-.03,.31],[.12,.26]),{b}=A,G=new T.Group(),g=new Glasbau();teller(b,0,0,.052);const K=new Kerze(A,0,.0040,0,.0175,.070),rauch=new Dampf(56);A.dazu(rauch);
  g.dreh([[.0600,.0015],[.0600,.150],[.0570,.170],[.0470,.188],[.0300,.198],[.0120,.2015],[0,.202]]).dreh([[.0600,.0015],[.0612,0],[.0632,.0002],[.0640,.0020],[.0632,.0040],[.0602,.0046]]).dreh([[0,.202],[.0060,.2030],[.0050,.2090],[.0100,.2140],[.0128,.2210],[.0100,.2290],[0,.2325]]);G.add(g.netz());A.dazu(G);
  A.teile=[['Kerze',[-.017,.05,0]],['Glas',[.255,.12,0]]];A.ende=[['Flamme erloschen',[0,.105,0]]];A.klang=[['zuenden',0,.01]];A.knall=[[.31,()=>Ton.probe('klirren',{v:.22,k:.7})]];
  return A.fertig(p=>{const heb=auf(.02,.09,p),hin=auf(.05,.13,p),ab=auf(.14,.30,p);G.position.set(.195*(1-hin),.158*heb*(1-ab)+.0002,0);G.rotation.z=-.10*Math.sin(PI*hin);
   const st=p<.35?1:1-lin(.35,.80,p),f=K.setze(st,(hin-ab)*bogen(.05,.30,p)*.004);K.glimmen(lin(.78,.80,p)*(1-lin(.80,.93,p)));A.hell=.60;A.licht(0,.135,.03,WARM,.060*st*f);
   const [x,y,z]=K.docht,oben=.195;rauch.bahn((t,w)=>{const h=y+(oben-y)*Math.min(1,t*1.25),q=Math.max(0,t-.62)/.38,a=w[2]*6.28;return A.gruppe.localToWorld(V(x+Math.sin(t*9+W.t*1.9)*.0035*t+Math.cos(a)*q*.045,h-q*q*.030,z+Math.cos(t*7+W.t*1.4)*.0030*t+Math.sin(a)*q*.045))},lin(.80,.83,p)*(1-lin(.92,1,p))*.9,.016,.42)});
 },
 // Holzklotz, Spaene, Holzmehl nacheinander in der Brennerflamme
 zerteil(){
  const A=new Aufbau(7,[-.33,.47,.0,.32],[.08,.20]),{b,gl}=A,X=[-.25,.01,.27],y=.205,fl=[brenner(A,X[0],-.656),brenner(A,X[1],-.544),brenner(A,X[2],.544)],r=zufall(12);
  stativ(b,X[0],-.115,.29);klemme(b,V(X[0],y,-.115),V(X[0],y,-.012),.030);stativ(b,X[1],-.115,.29);ringNetz(b,V(X[1],y-.004,-.115),V(X[1],y-.004,0));
  const kl=new Brenngut(mitZeit(new T.BoxGeometry(.060,.040,.040,16,10,10),(x,y,z)=>Math.hypot(x*.62,(y+.022)*.95,z*.7)/.050),{c0:[.43,.27,.135],c1:KOHLE,glut:[1,.30,.05],nach:1.4,koern:12,band:.16});kl.m.position.set(X[0],y,0);
  const l=[];for(let i=0;i<20;i++){const g=locke(.0060+r()*.0045,.007+r()*.006,1.1+r()*.9),a=r()*6.28,q=Math.sqrt(r())*.024;g.rotateX((r()-.5)*1.6);g.rotateY(r()*6.28);g.translate(Math.cos(a)*q,.007+.017*r()*(1-q/.03),Math.sin(a)*q);const s=.05+r()*.55;l.push(mitZeit(g,(x,y,z)=>s+y*9))}
  const sp=new Brenngut(zusammen(l),{c0:SPAN,c1:KOHLE,glut:[1,.42,.08],nach:.9,koern:24,band:.09,weg:3.4});sp.m.position.set(X[1],y,0);
  // Glasrohr mit Gummiball, vorn liegt das Holzmehl
  const t0=V(X[2]+.034,.166,0),t1=V(X[2]+.150,.134,0),ball=V(X[2]+.176,.127,0),d=t0.clone().sub(t1).normalize();stativ(b,X[2]+.098,-.115,.25);klemme(b,V(X[2]+.098,.1483,-.115),V(X[2]+.098,.1483,0),.0050);gl.rohr([t0,t1],.0052,.3,4);
  const M=new Bau();M.stab(t0.clone().addScaledVector(d,-.004),t0.clone().addScaledVector(d,-.034),.0044,[.60,.42,.24],.95,0);const mehl=M.netz(),K=new Bau();K.add(new T.SphereGeometry(.025,28,20),GUMMI,.5,0);K.stab(V(0,0,0),V(-.032,.0088,0),.0075,GUMMI,.5,0);const gu=K.netz();gu.position.copy(ball);
  const f1=new Flamme('holz'),f2=new Flamme('holz'),s1=new Flamme('holz'),s2=new Flamme('holz'),bl=new Flamme('ball'),sch=new Schein(),staub=new Koerner(150,[[.60,.42,.24],[.52,.35,.19]]),rauch=new Dampf(40),fu=new Glutfunken(26);A.dazu(kl,sp,mehl,gu,f1,f2,s1,s2,bl,sch,staub,rauch,fu);
  A.teile=[['Holzklotz',[X[0],.262,0]],['Holzspäne',[X[1],.262,0]],['Holzmehl',[X[2]+.055,.205,0]]];A.ende=[['nur außen schwarz',[X[0],.262,0]],['verbrannt',[X[1],.262,0]],['verpufft',[X[2]+.055,.205,0]]];
  A.klang=[['zuenden',.0,.02],['zuenden',.29,.31],['zuenden',.62,.64],['flamme',.02,.96]];A.knall=[[.690,()=>{Ton.zisch(0,.75,210,.7,.75,70,'lowpass');Ton.probe('knall',{v:.32,k:1.5})}]];
  return A.fertig(p=>{const an=(a,b)=>auf(a,a+.02,p)*(1-auf(b,b+.02,p));fl[0](an(.01,.33));fl[1](an(.30,.60));fl[2](an(.63,.95));
   const q=lin(.02,.33,p);kl.setze(q*.86,.30*(1-lin(.33,.42,p)));const k=q*(1-lin(.31,.35,p))*.8;f1.setze(X[0]-.021,y+.012,.012,k,.030*q*flacker(1,2),.0085,-.004,0);f2.setze(X[0]+.017,y+.015,.004,k*.8,.024*q*flacker(4,2),.0075,.004,0);
   const u=lin(1/3,.633,p),s=u?Math.max(0,Math.sin(Math.min(1,u*1.4)*PI/1.4+.3))*auf(.333,.36,p)*(1-lin(.645,.70,p)):0;sp.setze(u*1.25-.02,1.3*(1-lin(.66,.76,p)));s1.setze(X[1]-.004,y+.004,0,s,.125*s*flacker(2,1.6),.026,Math.sin(W.t*2.1)*.008,0);s2.setze(X[1]+.012,y+.006,.006,s*.8,.085*s*flacker(7,2),.018,.010+Math.sin(W.t*2.7)*.006,0);
   const bw=lin(.668,.682,p),zu=1-lin(.70,.76,p);gu.scale.set(1,1-.38*bw*zu,1);mehl.visible=p<.678;staub.setze((i,r)=>{const t=(p-.670-r[0]*.024)/.030;if(t<=0||t>=1)return null;const w=t*.105,a=r[1]*6.28,e=.022*t*r[2];return[t0.x+d.x*w,t0.y+d.y*w+Math.cos(a)*e+t*.02,Math.sin(a)*e,.0009+r[3]*.0010]});
   const g=lin(.686,.742,p),e=auf(.686,.698,p)*(1-lin(.742,.806,p));bl.setze(X[2]-.012,.150+.060*g,0,e,.075+.170*Math.sqrt(g),.022+.060*Math.sqrt(g),-.012,0);sch.setze(X[2]-.012,.235,0,.30,WARM,.55*e);fu.setze((i,r)=>{const t=(p-.700-r[2]*.03)/.11;if(t<=0||t>=1)return null;const a=r[0]*6.28;return[X[2]+Math.cos(a)*.10*t*(.4+r[1]),.23+(.13*r[3]+.05)*t-.10*t*t,Math.sin(a)*.08*t,.0050*(1-t*.5),7*(1-t)]},p>.70&&p<.86);
   const wo=p<.55?[X[0],y+.03]:p<.74?[X[1],y+.02]:[X[2],.26],r_=p<.55?bogen(.20,.50,p)*.35:p<.74?lin(.62,.66,p)*(1-lin(.70,.74,p))*.5:bogen(.75,.98,p)*.55;rauch.setze(w=>A.gruppe.localToWorld(V(wo[0]+(w[0]-.5)*.02,wo[1],(w[1]-.5)*.02)),r_,.20,.55);
   A.hell=.70;const h=Math.max(s*.17,e*1.0,k*.02);A.licht(...(e>s*.17?[X[2],.27,.09]:p>.33?[X[1],.27,.08]:[X[0],.24,.08]),WARM,h*flacker(3))});
 },
 // Papier, Holz und Holzkohle auf der Heizplatte: jeder Stoff faengt bei seiner eigenen Temperatur an
 zuend(){
  const A=new Aufbau(7.5,[-.175,.175,.0,.185],[.06,.46]),{b}=A,Y=.0722,r=zufall(8);kasten(b,.336,.050,.170,.008,V(0,.034,.005),[.42,.43,.44],.46,0);for(const [i,k] of [[-1,-1],[1,-1],[-1,1],[1,1]])b.stab(V(i*.145,0,k*.064),V(i*.145,.012,k*.064),.010,LACK,.7,0);
  kasten(b,.314,.013,.148,.0035,V(0,.0655,.003),[.040,.040,.044],.62,.35);kasten(b,.236,.034,.004,.0015,V(0,.034,.0900),LACK,.35,0);b.stab(V(.084,.034,.090),V(.084,.034,.104),.0130,[.60,.61,.62],.35,.4,.0118,30);b.stab(V(.084,.0445,.1035),V(.084,.0445,.1050),.0013,[.40,.02,.015],.4,0);const di=anzeige(.100,.0255);di.m.position.set(-.052,.034,.0936);const led=new T.Mesh(new T.SphereGeometry(.0028,12,9),new T.MeshBasicMaterial({color:0xff2a10,fog:false}));led.position.set(.030,.034,.0925);A.dazu(di,led);
  const pg=new T.PlaneGeometry(.066,.060,26,24);pg.rotateX(-PI/2);pg.scale(1.12,1,1.12);{const q=pg.attributes.position;for(let i=0;i<q.count;i++){const x=q.getX(i),z=q.getZ(i);q.setY(i,.0016+.0050*Math.abs(Math.sin(x*70+z*38+.6))+.0040*Math.abs(Math.sin(z*85-x*45))+Math.max(0,Math.hypot(x,z)-.020)*.50)}pg.computeVertexNormals()}
  const pa=new Brenngut(mitZeit(pg,(x,y,z)=>Math.hypot(x+.012,z-.010)/.056),{c0:[.76,.75,.71],c1:[.016,.0145,.014],glut:[1,.34,.05],nach:1.2,koern:16,band:.10}),xs=[-.100,.002,.102];
  const hl=[];[[0,.0045,-.013,.12],[.002,.0045,.004,-.10],[-.002,.0045,.020,.05],[.004,.0128,-.004,1.35],[-.010,.0128,.010,1.75]].forEach(([x,y,z,w],i)=>{const g=new T.BoxGeometry(.056-r()*.008,.0080,.0080,14,3,3);g.rotateY(w);g.translate(x,y,z);const s=r()*.18;hl.push(mitZeit(g,(x,y,z)=>s+Math.hypot(x,z-.004)/.034*.72))});const ho=new Brenngut(zusammen(hl),{c0:[.46,.29,.14],c1:KOHLE,glut:[1,.34,.06],nach:.55,koern:18,band:.14});
  const kl=[];[[0,.0125,0,.0165,3],[-.022,.0085,.012,.0105,9],[.021,.0080,.009,.0100,14],[.004,.0070,.025,.0088,21]].forEach(([x,y,z,q,s])=>{const g=brocken(q,s,.78,q>.012?4:3);g.translate(x,y,z);kl.push(mitZeit(g,(x,y,z)=>y*18+r()*.02))});const ko=new Brenngut(zusammen(kl),{c0:[.024,.023,.025],c1:[.060,.056,.055],rm:[.75,0,.95,0],glut:[1,.20,.022],nach:.10,koern:22,band:.30});
  [pa,ho,ko].forEach((q,i)=>q.m.position.set(xs[i],Y,.002));ho.m.scale.setScalar(1.22);ko.m.scale.setScalar(1.18);const f=[...Array(4)].map(()=>new Flamme('holz')),ra=[new Dampf(22),new Dampf(22)],sch=new Schein();A.dazu(pa,ho,ko,...f,...ra,sch);
  A.teile=[['Papier',[xs[0],.118,0]],['Holz',[xs[1],.118,0]],['Holzkohle',[xs[2],.118,0]]];A.ende=[['Papier: ca. 250 °C',[xs[0],.115,0]],['Holz: ca. 300 °C',[xs[1],.172,0]],['Holzkohle: ca. 360 °C',[xs[2],.122,0]]];A.klang=[['klicken',.03,.05],['flamme',.57,.98]];A.knall=[[.568,()=>Ton.probe('zuenden',{v:.4,k:.8})],[.681,()=>Ton.probe('zuenden',{v:.4,k:.7})]];
  return A.fertig(p=>{const t=Math.round(20+lin(.05,.95,p)*400);di.text(t+' °C');led.visible=p>.03;
   const a=lin(.5675,.7025,p),pf=auf(.566,.585,p)*(1-lin(.690,.745,p));pa.setze(p<.55?-.4+lin(.45,.55,p)*.36:a*1.35,1.6*(1-lin(.72,.80,p)));pa.m.scale.set(1-.10*a,1+.5*a,1-.10*a);f[0].setze(xs[0]-.010+a*.016,Y+.004,.006,pf,.080*(1-.35*a)*flacker(1,2),.0235,Math.sin(W.t*2)*.005,0);f[1].setze(xs[0]+.014,Y+.004,-.006,pf*.8,.056*(1-.3*a)*flacker(5,2),.018,.006,0);
   const h=lin(.68,.95,p),hf=auf(.679,.705,p);ho.setze(p<.66?-.45+lin(.56,.66,p)*.42:h*1.15,1.0);f[2].setze(xs[1]-.009,Y+.014,.006,hf,.070*flacker(2,2),.0200,Math.sin(W.t*1.8+1)*.005,0);f[3].setze(xs[1]+.014,Y+.014,-.004,hf*.85,.050*flacker(8,2),.0155,.005+Math.sin(W.t*2.3)*.004,0);
   const g=lin(.805,.97,p);ko.setze(g*1.5-.35,1.15*(.86+.14*Math.sin(W.t*2.2)*Math.sin(W.t*3.7)));sch.setze(xs[2],Y+.014,0,.060,[1,.30,.05],.12*g);
   ra[0].setze(w=>A.gruppe.localToWorld(V(xs[0]+(w[0]-.5)*.03,Y+.008,(w[1]-.5)*.03)),Math.max(bogen(.42,.60,p)*.45,lin(.70,.74,p)*(1-lin(.82,.92,p))*.55),.17,.5);ra[1].setze(w=>A.gruppe.localToWorld(V(xs[1]+(w[0]-.5)*.03,Y+.014,(w[1]-.5)*.03)),bogen(.54,.70,p)*.45,.17,.5);
   A.hell=.72;const m=Math.max(pf,hf*.85);A.licht(pf>hf?xs[0]:xs[1],Y+.075,.05,WARM,.085*m*flacker(2)+.008*g)});
 },
 // ---------- Kapitel 2 ----------
 // Magnesium brennt blendend weiss, uebrig bleibt weisses Magnesiumoxid
 magnesium(){
  const A=new Aufbau(6.5,[-.17,.27,-.035,.27],[.10,.26]),bx=-.115,sx=.080,fl=brenner(A,bx,-.544),S=A.gef('porzellan',sx),Z=zange(),LB=.064,g=new T.PlaneGeometry(LB,.0066,48,2);g.rotateX(-.75);g.translate(-LB/2,0,0);{const q=g.attributes.position;for(let i=0;i<q.count;i++){const x=q.getX(i),t=-x/LB;q.setXYZ(i,x,q.getY(i)-t*t*.010+.0026*Math.sin(t*5),q.getZ(i)+.0045*Math.sin(t*4.2))}g.computeVertexNormals()}
  const mg=new Brenngut(mitZeit(g,x=>1+x/LB),{c0:[.74,.75,.77],c1:[.84,.84,.82],rm:[.30,1,.95,0],glut:[1,.96,.88],nach:2.6,koern:34,band:.07,weg:7.5});Z.add(mg.m);const F=new Flamme('magnesium'),s1=new Schein(),s2=new Schein(),ra=new Dampf(70),fk=new Koerner(60,[[.86,.86,.84]]),fu=new Glutfunken(20,[1,.95,.85]);A.dazu(Z,F,s1,s2,ra,fk,fu);
  A.teile=[['Magnesiumband',[-.03,.02,.125]],['Porzellanschale',[sx+.06,.05,0]],['Brenner',[bx,.13,0]]];A.ende=[['weißes Pulver',[sx,.020,.02]]];A.klang=[['zuenden',.03,.05],['flamme',.05,.36]];A.knall=[[.285,()=>Ton.zisch(0,2.3,2600,.6,.22,3400)]];
  return A.fertig(p=>{fl(auf(.03,.05,p)*(1-auf(.35,.37,p)));fuehren(Z,p,.0045,[.020,.125],[bx+.058,.190,0],[sx+.034,.132,0],[.05,.17,.31,.41]);
   const s=lin(.27,.745,p),an=auf(.265,.300,p)*(1-auf(.715,.75,p)),fl_=1+.13*Math.sin(W.t*31)*Math.sin(W.t*19)+.07*Math.sin(W.t*47);mg.setze(p<.265?-9:s,20*(1-lin(.735,.80,p)));const t=1-s,[x,y,z]=punkt(Z,-LB*t,-t*t*.010,0).toArray();
   F.setze(x,y-.006,z,an*fl_,.052,.0150,.002,0);s1.setze(x,y+.006,z,.30,[.86,.93,1],.34*an*fl_);s2.setze(x,y+.006,z,.075,[1,1,1],4.0*an*fl_);A.licht(x,y+.05,z+.06,[.90,.96,1],1.05*an*fl_);A.hell=1-.80*auf(.262,.292,p)*(1-auf(.72,.80,p));
   ra.bahn((t,w)=>A.gruppe.localToWorld(V(x+(w[2]-.5)*.05*t+Math.sin(t*5+W.t+w[0]*6)*.018*t,y+.012+t*(.17+w[3]*.10),z+(w[0]-.5)*.05*t)),Math.max(an,lin(.70,.74,p)*(1-lin(.80,.90,p)))*1.0,.050,.55);
   fallen(fk,p,[.40,.79],(r,t)=>[sx+.034-LB*(1-lin(.27,.745,t)),.124,0],r=>[sx+(r[1]-.5)*.040,.0145,(r[3]-.5)*.040],.0011);S.setze({kalk:.17*lin(.42,.80,p)});
   fu.setze((i,r)=>{const t=(W.t*(1.3+r[0])+r[1])%1,a=r[2]*6.28;return i/20<an?[x+Math.cos(a)*.05*t,y+(r[3]-.3)*.06*t-.05*t*t,z+Math.sin(a)*.05*t,.0040,16*(1-t)]:null},an>.05)});
 },
 // Eisenwolle glueht durch, ohne Flamme, und wird schwarzblau und sproede
 eisenwolle(){
  const A=new Aufbau(6.5,[-.17,.27,-.035,.28],[.10,.24]),bx=-.115,sx=.080,fl=brenner(A,bx,-.544),Z=zange(),R=.034,w=wolle(R,330,V(-1,-.75,.35));w.m.position.set(-.027,0,0);Z.add(w.m);platte(A.b,sx,0,.15,.12);const fu=new Glutfunken(46,[1,.55,.16]),s=new Schein(),kr=new Koerner(44,[[.030,.031,.050]]),ra=new Dampf(18);A.dazu(Z,fu,s,kr,ra);
  A.teile=[['Eisenwolle',[-.005,.035,.125]],['Tiegelzange',[.17,.02,.125]],['Brenner',[bx,.13,0]]];A.ende=[['schwarzblau und spröde',[sx-.02,.185,0]]];A.klang=[['zuenden',.03,.05],['flamme',.05,.36],['rieseln',.30,.66]];
  return A.fertig(p=>{fl(auf(.03,.05,p)*(1-auf(.35,.37,p)));fuehren(Z,p,.0262,[.030,.125],[bx+.042,.216,0],[sx+.020,.140,0],[.05,.17,.30,.41]);
   const q=lin(.235,.69,p),an=bogen(.22,.74,p);w.setze(p<.235?-9:q*1.18,3.4*(.85+.15*Math.sin(W.t*13)*Math.sin(W.t*7.7))*(1-lin(.66,.78,p)));const c=punkt(Z,-.027+R*(-.7+1.5*q),R*(-.45+.8*q),R*.2);s.setze(c.x,c.y,c.z,.095,[1,.38,.08],.20*an*flacker(1,2));A.hell=1-.50*auf(.20,.28,p)*(1-auf(.70,.80,p));A.licht(c.x,c.y+.030,c.z+.050,[1,.46,.13],.20*an*flacker(2,2));
   fu.setze((i,r)=>{const t=(W.t*(1.1+r[0]*.8)+r[1])%1,a=r[2]*6.28;return i/60<an?[c.x+Math.cos(a)*(.012+.075*t*r[3]),c.y+.05*t*(r[3]-.25)-.115*t*t,c.z+Math.sin(a)*(.010+.06*t*r[3]),.0034*(1-t*.4),9*(1-t)**1.5]:null},an>.04);
   fallen(kr,p,[.46,.86],r=>[sx-.010+(r[1]-.5)*.035,.118,(r[3]-.5)*.03],r=>[sx-.010+(r[1]-.5)*.070,.0096,(r[3]-.5)*.066],.0011);ra.setze(v=>A.gruppe.localToWorld(V(c.x+(v[0]-.5)*.03,c.y+.015,c.z)),an*.18,.18,.45)});
 },
 // Kupferblech: laeuft in der Hitze an und bekommt einen schwarzen Belag, brennt aber nicht. Unter dem Belag ist noch Kupfer
 kupfer(){
  const A=new Aufbau(6,[-.17,.27,-.035,.28],[.08,.24]),bx=-.115,fl=brenner(A,bx,-.544),Z=zange(),g=new T.PlaneGeometry(.076,.044,46,26);platte(A.b,.085,0,.15,.12);g.rotateX(-.42);g.translate(-.039,.0005,0);{const q=g.attributes.position;for(let i=0;i<q.count;i++)q.setZ(i,q.getZ(i)+.0018*Math.sin(q.getX(i)*70))}g.computeVertexNormals();
  const cu=new Brenngut(mitZeit(g,(x,y,z)=>Math.hypot((x+.046)*.95,y+.008)/.060),{c0:[.86,.36,.17],c1:[.024,.021,.022],rm:[.24,1,.72,.15],glut:[.95,.085,.008],nach:.42,koern:14,band:.30,anlauf:.9});Z.add(cu.m);
  // Kratzer mit dem Spatel: darunter kommt das Kupfer wieder zum Vorschein
  const kb=new Bau();for(let i=0;i<3;i++)kb.kiste(.026,.0016+.0005*i,.0004,V(.013,-.0050+i*.0046,0),[.88,.37,.18],.34,1);const kz=kb.netz(),kg=new T.Group();kz.castShadow=false;kg.add(kz);kg.position.set(-.060,-.0010,.0014);kg.rotation.x=-.42;Z.add(kg);const sb=new Bau();sb.rohr([V(0,0,0),V(.012,.018,.010),V(.055,.060,.044),V(.110,.104,.082)],.0024,STAHL,.24,1,20);sb.kiste(.0075,.0014,.012,V(.001,.002,.001),STAHL,.24,1,[.6,0,.9]);const sp=sb.netz(),SG=new T.Group();SG.add(sp);A.dazu(Z,SG);
  A.teile=[['Kupferblech',[-.015,.02,.125]],['Tiegelzange',[.17,.02,.125]],['Brenner',[bx,.13,0]]];A.ende=[['schwarzer Belag',[.030,.180,.03]],['darunter wieder Kupfer',[.058,.106,.05]]];A.klang=[['zuenden',.03,.05],['flamme',.05,.70]];A.knall=[[.865,()=>Ton.zisch(0,.16,4200,2,.10,3000)],[.905,()=>Ton.zisch(0,.16,4400,2,.10,3100)],[.945,()=>Ton.zisch(0,.16,4100,2,.10,2900)]];
  return A.fertig(p=>{const an=auf(.03,.05,p)*(1-auf(.70,.72,p));fl(an);fuehren(Z,p,.0060,[.015,.125],[bx+.044,.206,0],[.100,.140,.040],[.05,.17,.66,.77]);const h=auf(.18,.40,p)*(1-lin(.62,.76,p));cu.setze(p<.12?-9:-.42+1.75*lin(.12,.64,p),.42*h);A.hell=1-.35*h;A.licht(bx,.235,.05,[1,.30,.10],.016*h);
   const k=[lin(.862,.885,p),lin(.902,.925,p),lin(.942,.965,p)],i=p<.89?0:p<.93?1:2;kz.visible=p>.86;kz.scale.set(1,1,1);const po=kz.geometry.attributes.position;kz.userData.x0??=Float32Array.from(po.array);for(let n=0;n<po.count;n++){const m=Math.floor(n/(po.count/3));po.setX(n,Math.min(kz.userData.x0[n*3],.0002+.026*k[m]))}po.needsUpdate=true;
   const da=auf(.80,.855,p)*(1-auf(.970,1,p)),o=punkt(Z,-.060+.026*k[i],-.0050+i*.0046,.004);SG.visible=da>.01;SG.position.set(o.x+.10*(1-da),o.y+.10*(1-da),o.z+.08*(1-da)+.002)});
 },
 // Schwefel schmilzt und brennt mit kleiner blauer Flamme; das Gas Schwefeldioxid zieht in den Abzug
 schwefel(){
  const A=new Aufbau(6,[-.17,.29,-.03,.27],[.08,.30]),{b}=A,bx=-.115,fl=brenner(A,bx,-.544),G=new T.Group(),B=new Bau();B.dreh([[0,-.0125],[.0110,-.0118],[.0178,-.0062],[.0196,0],[.0184,.0002],[.0166,-.0058],[.0104,-.0106],[0,-.0112]],V(0,0,0),[.40,.40,.41],.42,1);B.rohr(knick([V(.0186,-.0015,0),V(.034,-.001,0),V(.054,.062,0),V(.205,.078,0)],.014),.0022,STAHL,.26,1,40);B.stab(V(.185,.0757,0),V(.285,.0865,0),.0085,HOLZ,.55,0,.0072,18);B.stab(V(.180,.0752,0),V(.190,.0763,0),.0090,MESSING,.3,1);G.add(B.netz());
  // Ablage fuer den Griff, Schale mit Schwefelpulver
  b.kiste(.030,.070,.034,V(.235,.035,.075),HOLZ,.6,0);b.kiste(.012,.012,.036,V(.227,.0755,.075),HOLZ,.6,0);b.kiste(.006,.012,.036,V(.247,.0755,.075),HOLZ,.6,0);const S=A.gef('porzellan',.085,0,-.055);
  const su=new Brenngut(mitZeit(new T.SphereGeometry(.0166,36,12,0,PI*2,0,PI/2),()=>0),{c0:[.80,.58,.040],c1:[.42,.110,.006],rm:[.90,0,.06,0],koern:30,band:1});G.add(su.m);const F=new Flamme('schwefel'),F2=new Flamme('schwefel'),s=new Schein(),ra=new Dampf(46);A.dazu(G,F,F2,s,ra);
  A.teile=[['Schwefel',[-.005,.03,.075]],['Verbrennungslöffel',[.13,.085,.075]],['Brenner',[bx,.13,0]]];A.ende=[['weniger Schwefel',[.040,.150,.02]]];A.klang=[['zuenden',.03,.05],['flamme',.05,.36],['kochen',.22,.30]];
  return A.fertig(p=>{fl(auf(.03,.05,p)*(1-auf(.34,.36,p)));S.setze({schwefel:.12});const u=auf(.05,.17,p),v=auf(.29,.40,p);G.position.set(-.005,.0140,.075).lerp(V(bx,.186,0),u).lerp(V(.030,.140,.020),v);G.position.y+=.020*Math.sin(PI*u)*(1-v);G.position.x+=Math.sin(W.t*1.7)*.0006*u;
   const sm=auf(.15,.27,p),we=lin(.32,.90,p),fest=auf(.90,.98,p);su.setze(-1+1.9*sm-1.25*fest*.75);su.m.scale.set(1-.34*we,misch(.42,.10,sm)*(1-.55*we),1-.34*we);su.m.position.y=-.0046-.0046*we-.0004*sm;
   const an=auf(.285,.33,p)*(1-auf(.85,.905,p)),y=G.position.y-.0050,k=.75+.25*(1-we);F.setze(G.position.x-.003,y,G.position.z,an,.040*k*flacker(1,2.4),.0165*k,Math.sin(W.t*2.2)*.0035,0);F2.setze(G.position.x+.006,y,G.position.z+.002,an*.8,.028*k*flacker(6,3),.0110*k,.003+Math.sin(W.t*3.1)*.003,0);s.setze(G.position.x,y+.016,G.position.z,.085,[.08,.14,1],.11*an*flacker(2));A.licht(G.position.x,y+.050,G.position.z+.035,[.16,.24,1],.050*an*flacker(3));A.hell=1-.72*auf(.27,.36,p)*(1-auf(.88,.97,p));
   ra.bahn((t,w)=>A.gruppe.localToWorld(V(G.position.x+(w[2]-.5)*.070*t+Math.sin(t*6+W.t*.9)*.014*t,y+.034+t*.26,G.position.z+(w[0]-.5)*.060*t)),lin(.38,.46,p)*(1-lin(.93,1,p))*.60,.036,.38)});
 },
 // ---------- Kapitel 3 ----------
 // Holzkohle verbrennt im Sauerstoffstrom; das Gas truebt Kalkwasser
 kohle(){
  const A=new Aufbau(7,[-.30,.235,.0,.29],[.08,.22]),{b,gl}=A,kx=-.135,y=.216,fl=brenner(A,kx,-.544),x0=-.262,x1=-.018,lx=.145,RR=.0215;
  // Verbrennungsrohr mit zwei Stopfen
  gl.add(new T.CylinderGeometry(RR,RR,x1-x0,40,1,true),0,new T.Matrix4().compose(V((x0+x1)/2,y,0),new T.Quaternion().setFromEuler(new T.Euler(0,0,PI/2)),V(1,1,1)));for(const x of [x0,x1])gl.add(new T.TorusGeometry(RR,.0012,8,40),1,new T.Matrix4().compose(V(x,y,0),new T.Quaternion().setFromEuler(new T.Euler(0,PI/2,0)),V(1,1,1)));
  b.stab(V(x0-.006,y,0),V(x0+.018,y,0),RR+.0004,KORK,.9,0,RR-.0010,30);b.stab(V(x1+.006,y,0),V(x1-.018,y,0),RR+.0004,KORK,.9,0,RR-.0010,30);stativ(b,x0+.046,-.105,.28);klemme(b,V(x0+.046,y,-.105),V(x0+.046,y,0),RR+.001);
  {const s=new T.Shape(),f=(q,a)=>[Math.cos(a)*q,Math.sin(a)*q];for(let i=0;i<=16;i++){const [u,v]=f(.0165,PI*(1.24+.52*i/16));i?s.lineTo(u,v):s.moveTo(u,v)}for(let i=16;i>=0;i--){const [u,v]=f(.0150,PI*(1.24+.52*i/16));s.lineTo(u,v)}b.add(new T.ExtrudeGeometry(s,{depth:.062,bevelEnabled:false}),WEISS,.35,0,new T.Matrix4().compose(V(kx-.031,y-.0035,0),new T.Quaternion().setFromEuler(new T.Euler(0,PI/2,0)),V(1,1,1)))}
  // Sauerstoff kommt durch den Schlauch, das Gas geht durch das duenne Rohr ins Kalkwasser
  gl.rohr([V(x0+.030,y,0),V(x0-.034,y,0)],.0040,.8,8);b.rohr([V(x0-.020,y,0),V(x0-.046,y-.004,-.006),V(x0-.070,y-.075,-.075),V(x0-.050,.030,-.170),V(x0+.05,.0065,-.225),V(-.02,.0065,-.262),V(.28,.0065,-.300),V(.47,.0065,-.350),V(.500,.004,-.430),V(.505,-.05,-.475),V(.505,-.16,-.482)],.0062,[.05,.14,.34],.5,0,70);
  gl.rohr([V(x1-.030,y,0),V(x1+.030,y,0)],.0040,.8,8);b.rohr([V(x1+.016,y,0),V(x1+.050,y+.001,0),V(x1+.112,y+.006,0),V(lx-.006,y-.004,0),V(lx,y-.034,0),V(lx,y-.050,0)],.0062,[.50,.46,.38],.5,0,60);gl.rohr([V(lx,y-.036,0),V(lx,.026,0)],.0042,.8,20);const Bk=A.gef('becher',lx);stativ(b,lx+.012,-.115,.26);klemme(b,V(lx+.012,.168,-.115),V(lx,.168,0),.0066);
  const ko=new Brenngut(mitZeit(brocken(.0160,5,.80),(x,y,z)=>.5+x*17),{c0:[.024,.023,.025],c1:[.060,.056,.055],rm:[.75,0,.95,0],glut:[1,.40,.06],nach:.06,koern:26,band:.30}),s=new Schein(),fu=new Glutfunken(26,[1,.62,.20]),bl=new Blasen(34);A.dazu(ko,s,fu,bl);
  A.teile=[['Holzkohle',[kx,y+.030,0]],['Sauerstoff',[x0-.045,y-.02,0]],['Kalkwasser',[lx+.035,.07,.04]]];A.ende=[['fast keine Asche',[kx,y+.030,0]],['Kalkwasser: milchig trüb',[lx+.03,.07,.04]]];A.klang=[['zuenden',.005,.03],['flamme',.03,.18],['kochen',.28,.95]];
  return A.fertig(p=>{fl(auf(.005,.025,p)*(1-auf(.17,.19,p)));const g=p>.06&&p<.88?Math.sin(lin(.08,.86,p)*PI)**.55:0,w=lin(.10,.90,p),k=1-.70*w,f=.90+.10*Math.sin(W.t*9)*Math.sin(W.t*6.1);ko.setze(lin(.055,.20,p)*2.0-.35,3.6*g*f);ko.m.scale.setScalar(k);ko.m.position.set(kx,y-.0182+.0120*k,0);s.setze(kx,y-.004,0,.105,[1,.40,.08],.24*g*f);A.licht(kx,y+.050,.055,[1,.50,.16],.15*g*f);A.hell=.70;
   fu.setze((i,r)=>{const t=(W.t*(1.2+r[0]*.7)+r[1])%1;return i/40<g?[kx+.012*k+t*(.03+.07*r[2]),y-.004+(r[3]-.5)*.016+.012*t*(1-t)-.008*t,(r[0]-.5)*.018,.0028*(1-t*.5),9*(1-t)]:null},g>.05);
   const m=lin(.35,.90,p);Bk.setze({wasser:3.9,kalk:2.2*m,sw:1,wirbel:p>.28&&p<.95?.5:.12});const o=.062,b_=p>.28&&p<.95?1:0;bl.setze((i,r)=>{const t=(W.t*(1.25+r[0]*.25)+r[1])%1;return b_&&i/34<1-.55*m?[lx+(r[2]-.5)*.020*(.3+t)+Math.sin(t*11+r[3]*6)*.0016,.024+t*(o-.026),(r[3]-.5)*.020*(.3+t)+.012,.0016+r[0]*.0020+t*.0008]:null},L.streu.value)});
 },
 // ---------- Kapitel 4 ----------
 // Balkenwaage: Eisenwolle glueht durch, ihre Seite sinkt
 waage_eisen(){
  const A=new Aufbau(7,[-.225,.215,.0,.27],[.06,.18]),{b}=A,Y=.236,LA=.150;kasten(b,.260,.020,.110,.004,V(0,.016,0),HOLZ,.42,0);for(const [i,k] of [[-1,-1],[1,-1],[-1,1],[1,1]])b.stab(V(i*.110,0,k*.040),V(i*.110,.008,k*.040),.008,MESSING,.3,1);
  b.dreh([[0,.026],[.030,.026],[.031,.030],[.020,.035],[.012,.040],[.0075,.050],[.0068,.120],[.0090,.123],[.0090,.128],[.0064,.131],[.0058,.200],[.0080,.204],[.0082,.212],[.0050,.216],[.0050,Y-.012],[.0100,Y-.010],[.0100,Y-.006],[0,Y-.006]],V(0,0,-.006),MESSING,.22,1);
  // Skala mit Zeiger
  kasten(b,.078,.030,.0020,.0008,V(0,.068,.0055),[.66,.62,.50],.5,0);for(let i=-5;i<=5;i++)b.kiste(i?.0010:.0016,i?.0080:.0130,.0005,V(i*.0064,.068+(i?.0050:.0025),.0069),LACK,.5,0);
  const G=new T.Group(),B=new Bau(),sh=new T.Shape();sh.moveTo(-LA-.008,-.0030);sh.lineTo(0,-.0085);sh.lineTo(LA+.008,-.0030);sh.lineTo(LA+.008,.0030);sh.quadraticCurveTo(.05,.0050,.012,.0120);sh.quadraticCurveTo(0,.0150,-.012,.0120);sh.quadraticCurveTo(-.05,.0050,-LA-.008,.0030);const ho=[[-.030,.0245],[.030,.0245]];for(const [m,l] of ho){const h=new T.Path();h.moveTo(m-l*.8,0);h.quadraticCurveTo(m,.0065,m+l*.8,0);h.quadraticCurveTo(m,-.0060,m-l*.8,0);sh.holes.push(h)}
  B.add(new T.ExtrudeGeometry(sh,{depth:.0060,bevelEnabled:true,bevelSize:.0008,bevelThickness:.0008,bevelSegments:2,curveSegments:14}),[.78,.56,.24],.48,.85,new T.Matrix4().makeTranslation(0,0,-.0030));B.stab(V(0,0,-.010),V(0,0,.010),.0045,STAHL,.2,1);B.stab(V(0,-.170,.0095),V(0,-.004,.0095),.0016,[.07,.10,.20],.35,.6,.0006,8);for(const s of [-1,1]){B.stab(V(s*LA,0,-.007),V(s*LA,0,.007),.0024,STAHL,.2,1);B.stab(V(s*(LA+.008),0,0),V(s*(LA+.019),0,0),.0038,MESSING,.25,1)}G.add(B.netz());G.position.set(0,Y,0);
  const schale=()=>{const g=new T.Group(),q=new Bau(),h=-.128;q.ring(.0042,.0008,V(0,-.004,0),STAHL,.25,1,[0,PI/2,0]);for(let i=0;i<3;i++){const a=i/3*PI*2+PI/6;q.stab(V(0,-.008,0),V(Math.sin(a)*.0465,h+.006,Math.cos(a)*.0465),.0006,MESSING,.3,1,.0006,6)}q.dreh([[0,h-.0010],[.036,h-.0008],[.045,h+.0028],[.0490,h+.0068],[.0480,h+.0070],[.0440,h+.0042],[.0355,h+.0006],[0,h+.0004]],V(0,0,0),MESSING,.20,1);g.add(q.netz());return g},li=schale(),re=schale(),wi=new Bau(),h=-.1276;
  for(const [x,z,r,k] of [[-.012,.006,.0125,.022],[.016,.010,.0095,.017],[.004,-.018,.0080,.014]])wi.dreh([[0,0],[r*.96,0],[r,.0008],[r,k],[r*.96,k+.0008],[r*.30,k+.0014],[r*.26,k+.0050],[r*.48,k+.0078],[r*.46,k+.0105],[0,k+.0118]],V(x,h,z),MESSING,.20,1);re.add(wi.netz());const w=wolle(.031,270,V(-1,-.35,.45),11);w.m.position.set(0,h+.0215,0);li.add(w.m);A.dazu(G,li,re);
  const FZ=feuerzeug();FZ.rotation.y=PI;const F=new Flamme('kerze'),s=new Schein(),fu=new Glutfunken(26,[1,.55,.16]);A.dazu(FZ,F,s,fu);
  A.teile=[['Eisenwolle',[-LA-.03,.150,0]],['Gegengewicht',[LA+.03,.150,0]]];A.ende=[['Eisenwolle: sinkt',[-LA-.03,.128,0]],['Gegengewicht',[LA+.03,.168,0]]];A.klang=[['zuenden',.115,.13],['rieseln',.20,.68]];
  return A.fertig(p=>{const a=8*PI/180*auf(.35,.90,p)+.0025*Math.sin(W.t*1.5)*(1-lin(.9,1,p));G.rotation.z=a;li.position.set(-LA*Math.cos(a),Y-LA*Math.sin(a),0);re.position.set(LA*Math.cos(a),Y+LA*Math.sin(a),0);li.rotation.z=.010*Math.sin(W.t*1.9);re.rotation.z=.010*Math.sin(W.t*1.7+1);
   const da=auf(.04,.12,p)*(1-auf(.25,.33,p)),an=auf(.118,.135,p)*(1-auf(.24,.255,p)),x=-LA-.032-.10*(1-da),y=.112-.085*(1-da),z=.022+.090*(1-da);FZ.position.set(x,y,z);FZ.visible=p<.36||p>.99;F.setze(x,y,z,an,.026*flacker(2),.0055,.006,-.004);
   const q=lin(.16,.70,p),g=bogen(.145,.72,p);w.setze(p<.15?-9:q*1.18,3.4*(.86+.14*Math.sin(W.t*12)*Math.sin(W.t*7))*(1-lin(.67,.80,p)));const c=punkt(li,.031*(-.7+1.5*q),h+.0215+.031*(-.25+.5*q),.010);s.setze(c.x,c.y,c.z,.095,[1,.38,.08],.19*g*flacker(1,2));A.licht(c.x,c.y+.035,c.z+.060,[1,.48,.15],.17*g*flacker(2,2)+.02*an);A.hell=1-.45*auf(.13,.22,p)*(1-auf(.70,.80,p));
   fu.setze((i,r)=>{const t=(W.t*(1.1+r[0]*.8)+r[1])%1,b_=r[2]*6.28;return i/44<g?[c.x+Math.cos(b_)*(.012+.055*t*r[3]),Math.max(c.y+.05*t*(r[3]-.2)-.09*t*t,li.position.y+h+.002),c.z+Math.sin(b_)*(.010+.05*t*r[3]),.0032*(1-t*.4),8*(1-t)**1.5]:null},g>.04)});
 },
 // Zwei Kerzen auf zwei Digitalwaagen: offen wird es leichter, im geschlossenen Glas bleibt die Masse gleich
 waage_kerze(){
  const A=new Aufbau(7.5,[-.24,.24,-.03,.25],[.04,.30]),{b,gl}=A,x1=-.140,x2=.140,Y=.0462,d1=waage(A,x1),d2=waage(A,x2),K1=new Kerze(A,x1,Y,0,.0185,.060),K2=new Kerze(A,x2,Y,0,.0185,.060);
  // Glas mit Schraubdeckel; im Deckel sitzt ein kleiner Zuender mit Batterie
  gl.dreh([[0,.0005],[.050,.0005],[.0545,.0030],[.0555,.0080],[.0555,.1330],[.0530,.1430],[.0480,.1500],[.0480,.1660],[.0462,.1660],[.0462,.1505],[.0512,.1420],[.0535,.1325],[.0535,.0085],[.0520,.0045],[.049,.0030],[0,.0030]],V(x2,Y,0));b.dreh([[.0500,.1480],[.0512,.1500],[.0512,.1640],[.0500,.1672],[.0300,.1690],[0,.1690]],V(x2,Y,0),[.48,.49,.50],.30,1);for(let i=0;i<30;i++){const a=i/30*PI*2;b.stab(V(x2+Math.cos(a)*.0513,Y+.1510,Math.sin(a)*.0513),V(x2+Math.cos(a)*.0513,Y+.1625,Math.sin(a)*.0513),.0009,[.48,.49,.50],.3,1,.0009,5)}
  kasten(b,.034,.014,.022,.003,V(x2,Y+.1760,0),LACK,.4,0);b.stab(V(x2-.008,Y+.182,0),V(x2-.008,Y+.1855,0),.0040,[.40,.02,.015],.35,0);const [kx,ky]=[K2.docht[0],K2.docht[1]];for(const s of [-1,1])b.rohr([V(x2+s*.006,Y+.168,0),V(x2+s*.006,Y+.110,0),V(kx+s*.0050,ky+.008,.0015),V(kx+s*.0016,ky-.0005,.0015)],.0005,[.40,.22,.10],.4,.9,20);
  const dr=new Schein(),be=beschlag([[.0532,.0085],[.0532,.1325],[.0508,.1420],[.0460,.1500]]),ra=new Dampf(40);be.m.position.set(x2,Y,0);A.dazu(dr,be,ra);const zz=new Schein();A.dazu(zz);
  A.teile=[['offene Kerze',[x1,.17,0]],['Kerze im geschlossenen Glas',[x2,.245,0]]];A.ende=[['offen: leichter',[x1,.17,0]],['im Glas: gleich schwer',[x2,.245,0]]];A.klang=[['zuenden',.07,.09]];
  return A.fertig(p=>{d1.text((50-.8*lin(.10,.95,p)).toFixed(1).replace('.',',')+' g');d2.text('250,0 g');const an=auf(.075,.105,p),s2=an*(1-lin(.45,.80,p));const f1=K1.setze(an),f2=K2.setze(s2);K2.glimmen(lin(.78,.80,p)*(1-lin(.80,.92,p)));dr.setze(kx,ky,.0015,.012,[1,.35,.08],2.4*bogen(.050,.110,p));zz.setze(...K1.docht,.012,[1,.35,.08],1.4*bogen(.050,.095,p));
   be.setze(.62*lin(.25,.95,p),.050,.145);A.hell=.72;A.licht(misch(x1,(x1+x2)/2,s2),.200,.04,WARM,(.050*f1*an+.035*s2*f2));
   const [x,y,z]=K2.docht;ra.bahn((t,w)=>{const h=y+(Y+.140-y)*Math.min(1,t*1.3),q=Math.max(0,t-.60)/.40,a=w[2]*6.28;return A.gruppe.localToWorld(V(x+Math.sin(t*9+W.t*1.9)*.0030*t+Math.cos(a)*q*.036,h-q*q*.030,z+Math.cos(t*7+W.t*1.4)*.0028*t+Math.sin(a)*q*.036))},lin(.80,.83,p)*(1-lin(.92,1,p))*.8,.015,.42)});
 },
 // ---------- Kapitel 5 ----------
 // Wasser zerlegen im Hofmannschen Apparat: am Minuspol entsteht doppelt so viel Gas wie am Pluspol
 analyse(){
  const A=new Aufbau(7.5,[-.255,.175,.0,.385],[.05,.12]),{b,gl}=A,cx=.060,xs=[cx-.060,cx+.060],y0=.086,yt=.298,ri=.0140,N=netzgeraet(A,-.170,.01);kasten(b,.196,.286,.0040,.0015,V(cx,.170,-.050),[.60,.61,.60],.6,0);
  kasten(b,.200,.014,.120,.004,V(cx,.007,-.030),LACK,.35,.3);b.stab(V(cx,.012,-.062),V(cx,.375,-.062),.0052,STAHL,.2,1);klemme(b,V(cx,.215,-.062),V(cx,.215,0),.0092);
  // zwei Messrohre mit Hahn, unten verbunden, in der Mitte das Steigrohr mit Kugel
  for(const x of xs){gl.dreh([[ri+.0016,y0],[ri+.0016,yt-.006],[.0085,yt+.002],[.0042,yt+.008],[.0042,yt+.036]],V(x,0,0));gl.dreh([[ri+.0016,y0],[ri+.0024,y0-.001],[ri+.0024,y0+.003],[ri+.0016,y0+.004]],V(x,0,0));b.stab(V(x,yt+.019,-.012),V(x,yt+.019,.013),.0056,[.62,.63,.63],.35,0,.0050,20);kasten(b,.022,.0070,.0050,.0015,V(x,yt+.019,.0160),[.62,.63,.63],.35,0);b.stab(V(x,y0-.020,0),V(x,y0+.006,0),.0134,GUMMI,.6,0,.0144,26);b.stab(V(x,y0-.034,0),V(x,y0+.008,0),.0014,STAHL,.25,1);kasten(b,.0105,.030,.0008,.0003,V(x,y0+.021,0),[.42,.42,.43],.32,1);
   for(let i=0;i<=14;i++)b.add(new T.TorusGeometry(ri+.0018,i%5?.00026:.00040,4,i%5?8:14,PI*(i%5?.26:.46)),[.10,.12,.16],.5,0,new T.Matrix4().compose(V(x,yt-.004-i*.0120,0),new T.Quaternion().setFromEuler(new T.Euler(PI/2,0,i%5?PI*.37:PI*.27)),V(1,1,1)))}
  const ym=y0+.040;gl.add(new T.CylinderGeometry(.0062,.0062,.128-2*ri,18,1,true),0,new T.Matrix4().compose(V(cx,ym,0),new T.Quaternion().setFromEuler(new T.Euler(0,0,PI/2)),V(1,1,1)));const yk=.352,Rk=.031,ku=[...Array(17).keys()].map(i=>{const a=.27+(PI-.27-.42)*i/16;return[Rk*Math.sin(a),yk-Rk*Math.cos(a)]});gl.dreh([[0,ym-.012],[.0060,ym-.010],[.0088,ym-.004],[.0088,yk-Rk*.985],...ku,[.0126,yk+.030],[.0126,yk+.040],[.0145,yk+.0425]],V(cx,0,0));
  const wl=xs.map(x=>saeule(A,x,y0,0,[[0,.004],[ri-.0002,.0045],[ri-.0002,yt-y0-.004],[.0080,yt-y0+.001],[.0036,yt-y0+.007]])),wm=saeule(A,cx,0,0,[[0,ym-.010],[.0055,ym-.0085],[.0078,ym-.003],[.0078,yk-Rk*.96],...ku.map(([r,y])=>[r*.955,yk+(y-yk)*.955])]);wasserRohr(A,[V(xs[0]+ri,ym,0),V(cx-.030,ym,0),V(cx,ym,0),V(cx+.030,ym,0),V(xs[1]-ri,ym,0)],.0054);
  // Pole und Kabel
  [[xs[0],[.02,.07,.32],0],[xs[1],[.40,.022,.016],1]].forEach(([x,f,p_])=>{b.stab(V(x+(p_?.028:-.028),y0-.016,.006),V(x+(p_?.028:-.028),y0-.016,.009),.0130,f,.45,0,.0130,30);b.kiste(.0150,.0034,.0008,V(x+(p_?.028:-.028),y0-.016,.0094),WEISS,.5,0);if(p_)b.kiste(.0034,.0150,.0008,V(x+.028,y0-.016,.0094),WEISS,.5,0)});
  b.rohr([N.minus,V(N.minus.x+.004,.026,N.minus.z+.030),V(-.165,.0045,.115),V(-.070,.0045,.085),V(xs[0]-.012,.010,.030),V(xs[0],.030,.002),V(xs[0],y0-.030,0)],.0024,[.02,.07,.32],.5,0,50);b.rohr([N.plus,V(N.plus.x+.006,.024,N.plus.z+.022),V(-.110,.0045,.125),V(.020,.0045,.110),V(xs[1]-.030,.0045,.062),V(xs[1],.022,.004),V(xs[1],y0-.030,0)],.0024,[.40,.022,.016],.5,0,60);
  const b1=new Blasen(44),b2=new Blasen(24);A.dazu(b1,b2);
  A.teile=[['Minuspol',[xs[0]-.024,.060,.01]],['Pluspol',[xs[1]+.024,.060,.01]],['Wasser mit etwas Salz',[cx,.350,.03]],['Netzgerät',[-.170,.13,0]]];A.ende=[['Wasserstoff',[xs[0]-.010,.265,.01]],['Sauerstoff',[xs[1]+.010,.265,.01]]];A.klang=[['klicken',.125,.14],['kochen',.17,.95]];
  return A.fertig(p=>{const g=lin(.15,.95,p),hL=.150*g,hR=.075*g,oL=yt+.002-.010-hL+.010*(1-lin(.15,.18,p)),oR=yt+.002-.005-hR+.005*(1-lin(.15,.18,p));N.d.text(p>.13&&p<.965?'12,0 V':' 0,0 V');wl[0].pegel(oL-y0);wl[1].pegel(oR-y0);wm.pegel(misch(.337,.3605,g));A.hell=1;
   const an=p>.15&&p<.96?1:0,q=(o,x)=>(i,r)=>{if(!an)return null;const t=(W.t*(.55+r[0]*.25)+r[1])%1,h=.018*r[3],u=y0+.010+h+t*(o-y0-.012-h),a=r[2]*6.28,e=.0040+.0055*t;return[x+Math.cos(a+t*3)*e,u,Math.sin(a+t*3)*e+.005,.00080+r[3]*.00100+t*.00050]};b1.setze(q(oL,xs[0]),L.streu.value);b2.setze(q(oR,xs[1]),L.streu.value)});
 },
 // Wasserstoff verbrennt fast farblos; am kalten Glas schlaegt sich Wasser nieder, Watesmo-Papier weist es nach
 synthese(){
  const A=new Aufbau(7,[-.165,.225,.0,.33],[.08,.18]),{b,gl}=A,D=.112;b.dreh([[0,0],[.036,0],[.037,.004],[.030,.009],[.012,.014],[.0085,.020],[.0085,.034],[.0050,.037],[.0044,D-.014],[.0026,D-.004],[.0024,D],[.0012,D],[.0012,D-.006]],V(0,0,0),MESSING,.24,1);b.stab(V(0,.027,0),V(-.026,.027,-.012),.0042,MESSING,.3,1);
  b.rohr([V(-.022,.027,-.010),V(-.060,.024,-.040),V(-.110,.0065,-.140),V(-.020,.0065,-.255),V(.220,.0065,-.300),V(.44,.0065,-.350),V(.480,.004,-.430),V(.485,-.05,-.475),V(.485,-.16,-.482)],.0060,GUMMI,.5,0,64);
  // kaltes Becherglas, Oeffnung nach unten, am Stativ
  const G=A.gef('becher',0,.312,0),be=beschlag([[.0520,.0165],[.0520,.1360]]);G.g.rotation.set(0,0,PI);G.g.add(be.m);stativ(b,-.105,-.090,.33);klemme(b,V(-.105,.262,-.090),V(0,.262,0),.0555);const r=zufall(77),tp=[...Array(74)].map(()=>[r()*6.28,.020+r()*.108,.0012+r()**2.4*.0030,r()]),tr=new Tropfen(74,.0016);A.dazu(tr);
  // Uhrglas mit Pinzette und Papierstreifen
  gl.dreh([[0,.0020],[.020,.0032],[.036,.0072],[.0364,.0086],[.0355,.0084],[.020,.0046],[0,.0034]],V(.165,0,.075));const P=new T.Group(),pb=new Bau();for(const s of [-1,1])pb.rohr([V(.022,0,s*.0010),V(.040,.004,s*.0040),V(.085,.020,s*.0065),V(.128,.036,s*.0012)],.0013,STAHL,.24,1,18);pb.stab(V(.124,.0345,0),V(.134,.0382,0),.0024,STAHL,.24,1);P.add(pb.netz());
  const pg=new T.PlaneGeometry(.070,.0190,56,12);pg.rotateX(-.95);pg.translate(-.008,0,0);const wp=new Brenngut(mitZeit(pg,x=>(x+.043)/.070),{c0:[.72,.72,.68],c1:[.006,.050,.42],rm:[.9,0,.6,0],koern:12,band:.16});P.add(wp.m);A.dazu(P);const F=new Flamme('wasserstoff'),s=new Schein(),FZ=feuerzeug(),F0=new Flamme('kerze');A.dazu(F,s,FZ,F0);
  A.teile=[['kaltes Glas',[.050,.27,.02]],['Wasserstoff-Düse',[.012,.085,0]],['Watesmo-Papier',[.150,.022,.075]]];A.ende=[['beschlagen: Tröpfchen',[.050,.27,.02]],['Papier ist blau',[.120,.128,.085]]];A.klang=[['zuenden',.075,.09],['tropfen',.45,.78]];A.knall=[[.10,()=>{Ton.zisch(0,.22,240,.8,.5,80,'lowpass')}]];
  return A.fertig(p=>{const an=auf(.095,.115,p),da=auf(.02,.085,p)*(1-auf(.12,.19,p)),x=.014+.10*(1-da),y=D+.006-.080*(1-da),z=.010+.075*(1-da);FZ.position.set(x,y,z);FZ.visible=p<.20;F0.setze(x,y,z,auf(.075,.085,p)*(1-auf(.125,.135,p)),.022*flacker(2),.0050,-.004,0);
   const aus=1-auf(.955,.975,p);F.setze(0,D,0,an*aus*flacker(1,.6),.050,.0068,Math.sin(W.t*2)*.0008,0);s.setze(0,D+.026,0,.075,[.42,.52,1],.045*an*aus);A.licht(0,D+.04,.03,[.55,.65,1],.012*an*aus);A.hell=1-.40*auf(.08,.16,p)*(1-auf(.80,.90,p));
   const n=lin(.28,.80,p);be.setze(1.15*n,-.02,.110);tr.setze(i=>{const [a,h,g,w]=tp[i],q=klemm((n*1.5-w*.8)*1.8,0,1);if(q<.05)return null;const lauf=g>.0026?Math.max(0,n-.55)*.10*(.4+w):0,hy=Math.min(.139,h+lauf),R=.0514;return[Math.sin(a)*R,.312-hy,Math.cos(a)*R,g*Math.cbrt(q)]});
   // Papier an den nassen Rand halten, dann nach vorn zeigen
   const u=auf(.66,.785,p),v=auf(.835,.90,p);P.position.set(.150,.0098,.075).lerp(V(.0850,.1735,.012),u).lerp(V(.105,.112,.090),v);P.position.y+=.020*Math.sin(PI*u);P.rotation.z=misch(-.16,0,u);P.rotation.x=.10*v;wp.setze(-.3+1.12*lin(.790,.95,p))});
 },
};
