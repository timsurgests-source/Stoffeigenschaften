// Elementlabor: die neun Versuche als Aufbau auf dem Tisch.
// Jeder Aufbau haengt nur vom Fortschritt p (0…1) ab, die Zeitpunkte sind dieselben wie im 2D-Spiel (EXPS6, elScene).
// Koordinaten: x nach rechts, y hoch (0 = Tischplatte), z zum Betrachter; Meter
import * as T from 'three/webgpu';
import {uv,fract,abs,smoothstep,max,dot,normalize,positionLocal,positionWorld,normalWorldGeometry,cameraPosition,mix,fwidth,float,texture,vec2,vec3} from 'three/tsl';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {W,klemm,sanft,zufall} from './welt.js';
import {raum,raumDimmen} from './laborraum.js';
import {S} from './schichten.js';
import {V,dreh,Bau,Glasbau,Gefaess,Dampf,flamme,farbflamme,Gas,leuchtfeld,leuchtgas,natriumStueck,perle,Blaettchen,Fuellung,Blasen,Glimmer} from './stoffe.js';
const PI=Math.PI,lin=(a,b,p)=>klemm((p-a)/(b-a),0,1),weich=t=>t*t*(3-2*t),misch=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
// Werte zwischen Stuetzstellen [[p,Wert],…], Wert = Zahl oder Liste; weich an den Stuetzstellen
const spur=(l,p)=>{let i=1;while(i<l.length-1&&p>l[i][0])i++;const [a,x]=l[i-1],[b,y]=l[i],t=weich(lin(a,b,p));return Array.isArray(x)?misch(x,y,t):x+(y-x)*t};
const STAHL=[.56,.57,.59],LACK=[.045,.05,.055],MESSING=[.66,.45,.17],GUMMI=[.30,.055,.035],WEISS=[.46,.46,.44],KACHEL=[.60,.61,.60],HOLZ=[.42,.25,.11],SCHWARZ=[.018,.018,.02],ALU=[.60,.62,.65],BLAUGRUEN=[.03,.10,.13];
// Farben: Flammen der Alkalimetalle, Leuchten der Edelgase, Schluckvermoegen je Meter von Halogenen und Indikator
const LI=[1,.045,.13],NA=[1,.52,.035],KA=[.60,.30,1],HE=[1,.52,.52],NE=[1,.105,.022],AR=[.34,.15,1];
const CHLOR=[5.5,2.3,27],BROM=[9,32,62],BROM_FL=[170,1500,3000],IOD=[10,24,5.2],KLAR=[1.3,.45,.22],PINK=[1.4,34,8.5];
const HAEHNE=[-.86,-.36,.36,.86];                                                                             // Gashaehne in der Medienleiste (labor.json: gas)
class Aufbau{
 constructor(rahmen,blick,nah=rahmen){Object.assign(this,{rahmen,blick,nah,   // nah = Rahmen, solange der Versuch laeuft
  gruppe:new T.Group(),b:new Bau(),gl:new Glasbau(),teile:[],klang:[],innen:1,tag:1})}
 dazu(...o){this.gruppe.add(...o.map(x=>x.m||x));return this}
 gef(art,x,y=0,z=0,o){const q=new Gefaess(art,{ohneFuss:y>.02,...o});q.g.position.set(x,y,z);this.gruppe.add(q.g);return q}
 fertig(takt){if(this.b.g.length)this.gruppe.add(this.b.netz());if(this.gl.g.length)this.gruppe.add(this.gl.netz());this.takt=p=>{raum.flammen.forEach(l=>{l.intensity=0});takt(p);raumDimmen(this.innen,this.tag)};return this}
 welt(x,y,z){return this.gruppe.localToWorld(V(x,y,z))}
 licht(x,y,z,f,st,i=0){const l=raum.flammen[i];if(st<l.intensity)return;l.position.copy(this.welt(x,y,z));l.color.setRGB(...f);l.intensity=st}   // drei Lichter: i = 0…2
 weg(){this.gruppe.removeFromParent();this.gruppe.traverse(o=>{if(o.isInstancedMesh)o.dispose();else if(o.geometry)o.geometry.dispose()});raum.flammen.forEach(l=>{l.intensity=0});raumDimmen(1,1)}
}
// Materialien mit eigenem Shader nur einmal bauen: sonst ruckelt es bei jeder Auswahl
const M={},einmal=(n,f)=>M[n]||=f();
const an=(a,b,p,e=.035)=>sanft(a,a+e,p)*(1-sanft(b-e,b,p));                                                // ein bei a, aus bei b
const _d=V(0,0,0),_o=V(0,1,0),leg=(m,a,b)=>{m.position.copy(a);_d.subVectors(b,a).normalize();m.quaternion.setFromUnitVectors(_o,_d)};   // Stab von a in Richtung b legen
// ---------- Bausteine ----------
function dreifuss(b,x,y,R,Rf){b.ring(R,.0038,V(x,y,0),LACK,.42,.6);for(let i=0;i<3;i++){const a=i/3*PI*2+PI/6;b.stab(V(x+R*Math.sin(a),y,R*Math.cos(a)),V(x+Rf*Math.sin(a),.002,Rf*Math.cos(a)),.0036,LACK,.42,.6)}}
function drahtplatte(A,x,y=.2024){
 const n=new T.Mesh(new T.PlaneGeometry(.140,.140).rotateX(-PI/2),einmal('draht',()=>{const m_=.0034,d=.0010,m=new T.MeshStandardNodeMaterial({transparent:true,side:T.DoubleSide,depthWrite:false}),q=positionLocal.xz.div(m_),f=fwidth(q),a=abs(fract(q).sub(.5)).mul(2),dr=d/m_,k=smoothstep(float(1-dr).sub(f.mul(2)),float(1-dr).add(f.mul(2)),a);m.opacityNode=mix(max(k.x,k.y),float(dr*2-dr*dr),smoothstep(.4,1.1,max(f.x,f.y)));m.color.setRGB(.20,.20,.205);m.roughness=.55;m.metalness=.6;return m}));
 n.position.set(x,y,0);n.renderOrder=23;n.castShadow=true;A.dazu(n);for(const s of [-1,1]){A.b.stab(V(x-.07,y,s*.07),V(x+.07,y,s*.07),.0013,STAHL,.4,1);A.b.stab(V(x+s*.07,y,-.07),V(x+s*.07,y,.07),.0013,STAHL,.4,1)}A.b.dreh([[0,-.0010],[.044,-.0010],[.046,0],[.044,.0012],[0,.0012]],V(x,y,0),WEISS,.9,0)}
// Gasbrenner mit Schlauch zum Gashahn hx. setze(Staerke, Farbe eines Salzes in der Flamme, Anteil)
function brenner(A,x0,hx=HAEHNE[2]){
 const {b}=A,h=hx-x0,s=Math.sign(h),o=V(x0,0,0),P=(x,y,z)=>V(x0+x,y,z);b.dreh([[0,0],[.044,0],[.045,.005],[.034,.010],[.014,.017],[.0110,.026],[.0110,.034],[0,.034]],o,LACK,.32,.6);b.dreh([[.0115,.034],[.0122,.036],[.0122,.052],[.0115,.054],[.0080,.0545]],o,MESSING,.25,1);b.dreh([[.0080,.05],[.0080,.121],[.0092,.122],[.0092,.126],[.0066,.126],[.0066,.112]],o,STAHL,.24,1);b.stab(P(0,.026,0),P(s*.032,.026,-.020),.0042,MESSING,.3,1);
 b.rohr([P(s*.030,.026,-.019),P(s*.070,.022,-.052),P(s*.10+h*.12,.0070,-.115),P(h*.52,.0066,-.205),P(h*.90,.012,-.285),P(h,.058,-.335),P(h,.097,-.350),P(h,.100,-.385)],.0060,GUMMI,.55,0,52);const f=flamme();f.position.set(x0,.125,0);A.dazu(f);
 return(st,farbe,k=0)=>{f.userData.st=st;if(farbe)f.userData.fa.set(...farbe,k);f.visible=st>.01;if(st>.01&&k<.5)A.licht(x0,.17,.03,[.42,.60,1],st*.045*(1+.10*Math.sin(W.t*31)+.08*Math.sin(W.t*19)))}}
// flaches Blech, entlang y nach f(t) gebogen (Pinzette)
function blech(b,l,br,d,f,farbe=STAHL){const g=new T.BoxGeometry(d,l,br,1,30,1),q=g.attributes.position;for(let i=0;i<q.count;i++){const y=q.getY(i)+l/2,t=y/l;q.setXYZ(i,q.getX(i)+f(t),y,q.getZ(i)*(1-.55*(1-t)**3))}g.computeVertexNormals();b.add(g,farbe,.22,1)}
function pinzette(){const b=new Bau();for(const s of [-1,1])blech(b,.125,.0075,.0010,t=>s*(.0014+.0068*Math.sin(Math.min(1,t*1.02)*PI)**.8));return b.netz()}
// ---------- Beschriftete Flaechen ----------
const SCHRIFT='ui-rounded,-apple-system,"Segoe UI",system-ui,sans-serif',HELL='#f1efe8',DUNKEL='#16202c';
function bildstoff(name,px,py,male,leucht){return einmal(name,()=>{const c=document.createElement('canvas');c.width=px;c.height=py;const x=c.getContext('2d'),t=new T.CanvasTexture(c),m=new T.MeshStandardNodeMaterial({roughness:.55});t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;x.textAlign='center';x.fillStyle=HELL;x.fillRect(0,0,px,py);male(x,px,py);m.colorNode=texture(t).rgb.mul(.86);if(leucht)m.emissiveNode=texture(t).rgb.mul(leucht);return m})}
const bild=(name,b,h,px,py,male,leucht)=>{const m=new T.Mesh(new T.PlaneGeometry(b,h),bildstoff(name,px,py,male,leucht));m.receiveShadow=true;return m};
// Namenskaertchen zum Aufstellen: Symbol und Name in der Farbe der Elementfamilie
function karte(A,x,z,sym,name,farbe,gier=0,g=1){
 const b=.066,h=.036,G=new T.Group(),q=new Bau(),f=bild('karte-'+name,b,h,528,288,(c,w,k)=>{c.fillStyle=farbe;c.fillRect(0,0,190,k);c.fillStyle='#fff';c.font=`800 ${sym.length>1?122:150}px ${SCHRIFT}`;c.fillText(sym,95,k*.67,170);c.fillStyle=DUNKEL;c.font=`700 72px ${SCHRIFT}`;c.fillText(name,360,k*.59,310)});
 q.kiste(b,h,.0012,V(0,h/2,-.0009),KACHEL,.6,0);q.kiste(b,.0012,.020,V(0,.0006,-.010),KACHEL,.6,0);f.position.set(0,h/2,0);const k=new T.Group();k.add(f,q.netz());k.rotation.x=-.30;G.add(k);G.position.set(x,.0004,z);G.rotation.y=gier;G.scale.setScalar(g);A.dazu(G);return G}
// Etikett rund um eine Flasche
function etikett(A,x,y,z,r,h,w,name,male){const m=bild(name,1,1,Math.round(w*r*9000),Math.round(h*9000),male);m.geometry.dispose();m.geometry=new T.CylinderGeometry(r,r,h,24,1,true,-w/2,w);m.position.set(x,y,z);A.dazu(m)}
const warnung=(c,x,y,r)=>{c.fillStyle='#ffc400';c.strokeStyle='#111';c.lineWidth=r*.13;c.lineJoin='round';c.beginPath();c.moveTo(x,y-r);c.lineTo(x+r*1.02,y+r*.75);c.lineTo(x-r*1.02,y+r*.75);c.closePath();c.fill();c.stroke();c.fillStyle='#111';c.beginPath();for(const [i,q] of [[.12,-.52],[-.30,.18],[-.02,.12],[-.16,.60],[.30,-.10],[.03,-.05]].entries())c[i?'lineTo':'moveTo'](x+q[0]*r,y+q[1]*r);c.closePath();c.fill()};
// Kleiner Tischabzug: Wanne, Glasseiten, hochgeschobene Scheibe, Deckel mit Abluftrohr; Rueckwand aus Leuchtfeldern
function haube(A,B,H,felder=1,z0=-.19,z1=.10){
 const {b,gl}=A,t=z1-z0,zm=(z0+z1)/2;b.kiste(B+.04,.010,t+.05,V(0,.005,zm),KACHEL,.25,0);b.kiste(B+.04,.016,.008,V(0,.011,z1+.022),KACHEL,.25,0);for(const x of [-B/2,B/2])for(const z of [z0,z1])b.kiste(.012,H,.012,V(x,.010+H/2,z),ALU,.35,1);
 b.kiste(B+.05,.030,t+.05,V(0,H+.025,zm),[.30,.32,.34],.4,.1);b.kiste(B-.01,.010,.010,V(0,H*.86,z1),ALU,.3,1);b.kiste(B+.012,H+.02,.012,V(0,.010+H/2,z0-.012),LACK,.5,.2);
 const r=.040,pr=[];for(let i=0;i<=26;i++)pr.push([r+(i%2?.0035:0),i*.014]);b.dreh(pr,V(0,H+.04,zm-.02),[.42,.44,.46],.45,.6,undefined,28);
 for(const x of [-B/2,B/2])gl.add(new T.BoxGeometry(.003,H-.01,t-.014),0,new T.Matrix4().makeTranslation(x,.012+H/2,zm));gl.add(new T.BoxGeometry(B-.014,H*.13,.003),0,new T.Matrix4().makeTranslation(0,H*.93,z1));
 const f=[],w=(B-.016)/felder;for(let i=0;i<felder;i++){const m=leuchtfeld(w-.008,H-.008);m.position.set(-B/2+.008+(i+.5)*w,.010+H/2,z0-.0055);A.dazu(m);f.push(m)}return f}
// Standzylinder mit Glasdeckel und Gas darin
function gasglas(A,x,y,z,gr=1,deckel=true){
 const q=A.gef('zylinder',x,y,z),g=new Gas(.0335,.0075,.198);q.g.scale.setScalar(gr);q.g.add(g.m);if(deckel){const d=new Glasbau().dreh([[0,.2003],[.0455,.2003],[.0470,.2012],[.0470,.2036],[.0460,.2046],[0,.2046]]).netz();q.g.add(d)}q.gas=g;return q}
// Bahn eines Metallstuecks auf dem Wasser: s = Sekunden, R = Reichweite, v = Tempo
const lauf=(s,R,v,i=0)=>{const w=2.35*s*v+.9*Math.sin(1.93*s*v+i*2)+i,r=R*(.64+.36*Math.sin(1.37*s*v+2*i))*sanft(0,.6,s*v);return[Math.cos(w)*r,Math.sin(w)*r]};
// Wasser mit Indikator: k = wie pink, wo = Farbwolke am Metall [x,z] oder null
const lauge=(A,B,menge,k,wo,kraft,unruhe)=>{const w=wo&&A.welt(wo[0],0,wo[1]);B.setze({wasser:menge,saft:{a:misch(KLAR,PINK,k),wolke:w?[w.x,w.z,.030,kraft]:[0,0,1,0],wa:[1,30,7],ungleich:unruhe},wirbel:unruhe*.55})};
// ---------- Die Versuche ----------
export const GERAETE={
 // Natrium schneiden: das Messer gleitet hindurch, die Schnittflaeche glaenzt und laeuft an
 schneiden(){
  const A=new Aufbau([-.13,.21,0,.17],[-.16,.42],[-.085,.100,0,.095]),{b}=A,G=new T.Group(),zs=.010,hi=natriumStueck(.034,.026,-.044,zs,1,3),vo=natriumStueck(.034,.026,zs,.027,-1,3),roll=new T.Group();
  b.kiste(.20,.008,.16,V(-.012,.004,.012),KACHEL,.16,0);b.dreh([[0,0],[.066,0],[.066,.0005],[0,.0005]],V(-.012,.0081,.008),[.74,.74,.71],.95,0,undefined,56);
  vo.position.z=-.027;roll.add(vo);G.add(hi,roll);G.position.set(-.016,.0087,0);G.rotation.y=.16;A.dazu(G);
  // Messer: Klinge entlang x, Griff rechts
  const m=new T.Group(),k=new Bau(),f=new T.Shape();f.moveTo(-.062,.0205);f.quadraticCurveTo(-.058,.004,-.036,0);f.lineTo(.058,0);f.lineTo(.058,.0215);f.closePath();{const g=new T.ExtrudeGeometry(f,{depth:.0011,bevelEnabled:false,curveSegments:14});g.translate(0,0,-.00055);k.add(g,[.86,.87,.88],.20,.62)}k.kiste(.010,.017,.0075,V(.061,.0115,0),STAHL,.25,1);k.add(new T.CapsuleGeometry(.0088,.082,6,18).rotateZ(PI/2).scale(1,1.12,.86),BLAUGRUEN,.42,0,new T.Matrix4().makeTranslation(.112,.0115,0));for(const x of [.085,.135])k.add(new T.CylinderGeometry(.0026,.0026,.0162,14).rotateX(PI/2),STAHL,.25,1,new T.Matrix4().makeTranslation(x,.0115,0));m.add(k.netz());G.add(m);
  // Vorrat: Natriumstuecke unter Petroleum
  const F=A.gef('weithals',.140,0,-.050);for(const [x,y,z,g,w] of [[-.009,.0055,.004,.60,.5],[.011,.0055,-.006,.52,2.1],[.002,.0195,.002,.46,1.3]]){const s=natriumStueck(.030,.024,-.020,.018,1,5+w*3|0);s.userData.matt=1;s.scale.setScalar(g);s.position.set(.140+x,y,-.050+z);s.rotation.y=w;A.dazu(s)}
  etikett(A,.140,.040,-.050,.0359,.030,1.5,'etikett-natrium',(c,w,h)=>{c.fillStyle='#d8412a';c.fillRect(0,0,w,h*.20);c.fillStyle=DUNKEL;c.font=`800 ${h*.30}px ${SCHRIFT}`;c.fillText('Natrium',w/2,h*.55,w*.9);c.font=`600 ${h*.19}px ${SCHRIFT}`;c.fillText('in Petroleum',w/2,h*.82,w*.9)});
  b.dreh([[0,0],[.0265,0],[.0275,.001],[.0275,.016],[.0262,.0175],[0,.0175]],V(.180,0,.010),LACK,.4,0);const z=pinzette();z.position.set(-.098,.0045,.072);z.rotation.set(PI/2,0,-1.15,'YXZ');z.rotation.set(-PI/2,0,1.2);A.dazu(z);
  A.teile=[['Natrium',[-.040,.030,-.016]],['Petroleum',[.112,.052,-.03]],['Messer',[.095,.022,.060]]];A.klang=[['klicken',.44,.47]];
  const ruhe=[.040,.0045,.062,-PI/2+.04];
  return A.fertig(p=>{const [x,y,zz,w]=spur([[0,ruhe],[.02,ruhe],[.10,[.012,.075,zs,0]],[.15,[.012,.0265,zs,0]],[.45,[-.006,.0002,zs,0]],[.52,[.030,.070,zs+.004,0]],[.64,ruhe],[1,ruhe]],p);F.setze({wasser:1.62,saft:{a:[.6,2.0,11]}});m.position.set(x,y,zz);m.rotation.x=w;
   const los=sanft(.36,.47,p)*.0022,um=sanft(.47,.60,p);roll.position.set(-.004*um,.0,.027+los+.010*um);roll.rotation.x=um*PI/2;roll.rotation.y=0;hi.userData.matt=lin(.56,.97,p)*.92;vo.userData.matt=lin(.60,1,p)*.92})
 },
 // Natrium auf Wasser: schmilzt zur Kugel, flitzt umher, das Wasser wird pink
 natrium_wasser(){
  const A=new Aufbau([-.17,.17,-.01,.17],[.06,.50],[-.125,.125,-.02,.090]),{b}=A,y0=.0082,MENGE=8.4;b.kiste(.37,.008,.43,V(0,.004,-.065),KACHEL,.22,0);const B=A.gef('wanne',0,y0),pe=y0+B.hoehe(MENGE),st=natriumStueck(.0085,.0070,-.0042,.0042,1,7),k=perle(),d=new Dampf(26),bl=new Blasen(30),z=pinzette(),fu=new Glimmer(8);st.userData.matt=1;A.dazu(st,k,d,bl,z,fu);
  A.teile=[['Natrium',[.004,pe+.006,0]],['Wasser mit Indikator',[-.085,pe-.012,.05]]];A.klang=[['platsch',.085,.11],['zischen',.13,.93]];
  return A.fertig(p=>{const s=Math.max(0,p-.12)*7.5,ab=lin(.15,.95,p),r=.0046*(1-ab)**.42*(1-sanft(.93,.955,p)),[x,z_]=lauf(s,.074,1.25),[vx,vz]=lauf(Math.max(0,s-.30),.074,1.25),on=an(.12,.955,p,.03),fall=sanft(.02,.085,p),pk=lin(.25,.92,p);
   const yS=p<.09?pe+.085*(1-fall)-.0022:pe-.0022;st.visible=p<.165;st.position.set(x,yS,z_);st.scale.setScalar(1-.5*sanft(.12,.165,p));k.visible=p>.13&&r>.0002;k.scale.set(r*1.08,r*.92,r*1.08).multiplyScalar(sanft(.12,.17,p));k.position.set(x,pe+r*.42,z_);
   const auf=sanft(.085,.10,p),weg=sanft(.10,.17,p);z.visible=p<.17;z.position.set(.001+.05*weg,yS+.0036+.10*weg,.0);z.rotation.set(0,0,-.55);z.scale.set(1+.6*auf,1,1);
   lauge(A,B,MENGE,pk*.95,[vx,vz],on*(1.1-.5*pk),(1-sanft(.72,1,p))*sanft(.12,.2,p));
   d.setze(w=>A.welt(x+(w[2]-.5)*.012,pe+.004,z_+(w[3]-.5)*.012),.50*on*(1-.4*ab),.085,.42);bl.setze((i,q)=>{if(q[3]>on)return null;const t=(W.t*(1.6+q[0])+q[1])%1,a=q[2]*6.3+W.t,R=r*1.15+.0035*t;return[x+Math.cos(a)*R,pe-.0002,z_+Math.sin(a)*R,.0009*(1-t)+.0003]});
   fu.setze((i,q)=>{const t=(W.t*2.1+q[1])%1;return on>.5&&q[0]<.35&&p>.35?[A.welt(x+(q[2]-.5)*.02*t,pe+.006+.02*t-.02*t*t,z_+(q[3]-.5)*.02*t),.0022,[2.2*(1-t),1.2*(1-t),.2*(1-t)],0]:null})})
 },
 // Lithium, Natrium und Kalium nebeneinander: von links nach rechts immer heftiger
 drei_wasser(){
  const A=new Aufbau([-.32,.32,-.03,.17],[.04,.48],[-.30,.30,-.03,.125]),{b}=A,X=[-.200,0,.200],y0=.0062,MENGE=6.0,FA=['#e4572e','#e4572e','#e4572e'],N=[['Li','Lithium'],['Na','Natrium'],['K','Kalium']];b.kiste(.64,.006,.355,V(0,.003,-.062),KACHEL,.22,0);
  const B=X.map(x=>A.gef('schale',x,y0)),pe=y0+B[0].hoehe(MENGE),st=X.map((x,i)=>{const s=natriumStueck([.0100,.0085,.0085][i],.0072,-.0046,.0046,1,11+i);s.userData.matt=1;A.dazu(s);return s}),k=[1,2].map(()=>{const m=perle();A.dazu(m);return m}),zange=X.map(()=>{const m=pinzette();A.dazu(m);return m}),d=[new Dampf(14),new Dampf(22),new Dampf(26)],bl=new Blasen(70),f=farbflamme(.060,.021,KA,1.15),fu=new Glimmer(26);A.dazu(...d,bl,f,fu);X.forEach((x,i)=>karte(A,x,.140,N[i][0],N[i][1],FA[i]));
  A.teile=[];A.klang=[['platsch',.075,.10],['sprudeln',.12,1],['zischen',.13,.95],['flamme',.20,.90]];
  return A.fertig(p=>{const s=Math.max(0,p-.10)*8,on=sanft(.10,.14,p),auf=sanft(.085,.10,p),weg=sanft(.10,.17,p),pos=[lauf(s,.030,.35,.6),lauf(s,.062,1.05,1.4),lauf(s,.064,1.75,2.6)],fall=sanft(.02,.085,p),br=an(.20,.90,p,.03);
   for(let i=0;i<3;i++){const ab=lin(.10,.95,p)*(.40+i*.25),[x,z]=pos[i],K=i?k[i-1]:null,r=.0050*(1-ab)**.6,rest=i<2?1:1-sanft(.90,.93,p),pk=lin(.15,.9,p)*(.5+.2*i);
    st[i].visible=!K||p<.155;st[i].position.set(X[i]+x,pe-.0028+.07*(1-fall)+(i?0:.0009),z);st[i].rotation.y=i?0:s*.4;st[i].scale.setScalar(K?1-.5*sanft(.11,.155,p):1-ab*.8);if(K){K.visible=p>.12&&rest>.05;K.scale.set(r*1.08,r*.92,r*1.08).multiplyScalar(sanft(.11,.16,p)*rest);K.position.set(X[i]+x,pe+r*.42,z)}
    const Z=zange[i];Z.visible=p<.17;Z.position.set(X[i]+.001+.05*weg,pe+.0008+.07*(1-fall)+.10*weg,0);Z.rotation.set(0,0,-.55);Z.scale.set(1+.6*auf,1,1);
    const [vx,vz]=lauf(Math.max(0,s-.30),[.030,.062,.064][i],[.35,1.05,1.75][i],[.6,1.4,2.6][i]);lauge(A,B[i],MENGE,pk,[X[i]+vx,vz],on*rest*(.75+.2*i)*(1-.4*pk),on*(1-sanft(.75,1,p)*.8));
    d[i].setze(w=>A.welt(X[i]+x+(w[2]-.5)*.012,pe+.004,z+(w[3]-.5)*.012),on*rest*[.14,.42,.55][i],[.05,.08,.12][i],[.28,.40,.50][i])}
   bl.setze((i,q)=>{if(q[3]>on)return null;const li=i<46,[x,z]=pos[li?0:1],a=q[2]*6.3+i,t=(W.t*(li?.9+q[0]*.7:1.8)+q[1])%1,R=li?.0035+.014*t:.004+.005*t;return[X[li?0:1]+x+Math.cos(a)*R,li&&i%2?pe-.010*(1-t):pe-.0003,z+Math.sin(a)*R,(li?.0013:.0009)*(li&&i%2?1:1-t*.7)]});
   const [x,z]=pos[2],puff=an(.895,.935,p,.018);f.position.set(X[2]+x,pe+.002,z);f.setze(br*(1+.8*puff),1+.7*puff);if(br>.02)A.licht(X[2]+x,pe+.045,z+.02,KA,br*(.05+.10*puff)*(1+.12*Math.sin(W.t*23)),2);
   fu.setze((i,q)=>{if(i===0)return br>.02?[A.welt(X[2]+x,pe+.028,z),.17,KA.map(c=>c*.26*br),1]:null;const v=.25+q[0]*.4,t=(W.t*(1.3+q[1])+q[2])%1,a=q[3]*6.3+Math.floor(W.t*(1.3+q[1])+q[2])*2.4;if(br<.3||q[1]>.35+puff)return null;return[A.welt(X[2]+x+Math.cos(a)*v*t*.12,pe+.012+v*t*.22-.16*t*t,z+Math.sin(a)*v*t*.12),.0030,[2.6*(1-t),1.7*(1-t),2.4*(1-t)],0]})})
 },
 // Flammenfaerbung: drei Brenner, drei Magnesiastaebchen mit Salz
 flamme(){
  const A=new Aufbau([-.30,.32,0,.31],[.04,.14],[-.275,.285,-.020,.295]),X=[-.20,0,.20],F=[LI,NA,KA],feuer=X.map((x,i)=>brenner(A,x,HAEHNE[i+1])),fl=F.map((f,i)=>{const q=farbflamme(.140,.031,f,[1.45,1.10,1.10][i]);q.position.set(X[i],.146,0);A.dazu(q);return q}),gl=new Glimmer(3);A.dazu(gl);
  const N=[['Li','Lithium','Lithiumsalz'],['Na','Natrium','Natriumsalz'],['K','Kalium','Kaliumsalz']],stab=X.map((x,i)=>{const b=new Bau();b.stab(V(0,0,0),V(0,.095,0),.0017,[.70,.70,.68],.85,0);b.add(new T.SphereGeometry(.0030,12,9).scale(1,1.7,1),[.74,.74,.74],.8,0,new T.Matrix4().makeTranslation(0,.003,0));b.stab(V(0,.090,0),V(0,.165,0),.0060,HOLZ,.7,0);b.stab(V(0,.088,0),V(0,.093,0),.0064,MESSING,.3,1);const m=b.netz();A.dazu(m);
   const g=new T.Group(),q=new Gefaess('porzellan',{ohneFuss:true}),s=new Fuellung('porzellan',{stoffe:[[[.68,.68,.69],1]],vor:[.0040,.5,0,.5]});s.setze(.020,{hu:.10});g.add(q.g,s.m);g.scale.setScalar(.40);g.position.set(x-.062,.0005,.098);A.dazu(g);karte(A,x+.020,.118,N[i][0],N[i][1],'#e4572e');return m});
  A.teile=X.map((x,i)=>[N[i][2],[x-.085,.022,.098]]);A.klang=[['zuenden',0,.03],['flamme',.02,1]];
  return A.fertig(p=>{gl.setze(i=>{const s=sanft(.1+i*.25,.15+i*.25,p);return s>.02?[A.welt(X[i],.215,0),.24,F[i].map(c=>c*.26*s),1]:null});
   for(let i=0;i<3;i++){const t0=.1+i*.25,h=weich(lin(t0-.085,t0,p)),s=sanft(t0,t0+.05,p),x=X[i];feuer[i](1,F[i],s);fl[i].setze(s,1+.05*Math.sin(W.t*3+i));if(s>.01)A.licht(x,.225,.05,F[i],s*[.12,.14,.09][i]*(1+.07*Math.sin(W.t*21+i)),i);
    const a=V(x-.062+.066*h,.016+.137*h+.05*Math.sin(h*PI),.098-.094*h),e=a.clone().add(V(.55+.25*h,.55-.45*h,.45+.10*h).normalize());leg(stab[i],a,e)}})
 },
 // Halogene im Abzug: Fluor nur als Tafel, dann Chlor, Brom, Iod
 halogene(){
  const A=new Aufbau([-.33,.33,0,.36],[.05,.09],[-.315,.315,0,.325]),feld=haube(A,.62,.30,4),x=i=>-.2265+i*.151,Z=-.050,y=.0102,[c,br,io]=[1,2,3].map(i=>gasglas(A,x(i),y,Z));
  // Fluor: nur eine Tafel
  const t=bild('fluor',.112,.168,672,1008,(q,w,h)=>{q.fillStyle='#fbf8dc';q.fillRect(0,0,w,h);q.fillStyle='#f0ec9a';q.fillRect(36,36,w-72,h*.56);q.strokeStyle='#8a8a40';q.lineWidth=8;q.setLineDash([34,22]);q.strokeRect(36,36,w-72,h*.56);q.fillStyle=DUNKEL;q.textAlign='left';q.font=`700 76px ${SCHRIFT}`;q.fillText('9',74,130);q.textAlign='center';q.font=`800 300px ${SCHRIFT}`;q.fillText('F',w/2,430);q.font=`700 92px ${SCHRIFT}`;q.fillText('Fluor',w/2,560);q.fillStyle='#b3261e';q.font=`800 74px ${SCHRIFT}`;q.fillText('sehr giftig!',w/2,740);q.fillStyle=DUNKEL;q.font=`600 60px ${SCHRIFT}`;q.fillText('blassgelbes Gas',w/2,838);q.fillText('nur in der Tabelle',w/2,920)},.12);t.position.set(x(0),y+.094,Z+.004);t.rotation.x=-.12;A.dazu(t);A.b.kiste(.116,.172,.004,V(x(0),y+.0935,Z+.0008),ALU,.4,.8,[-.12,0,0]);A.b.kiste(.08,.008,.06,V(x(0),y+.004,Z-.004),LACK,.4,.2);
  const kr=new Blaettchen(120,(r,i)=>{const a=i*2.39996,R=.0305*Math.sqrt((i%60+.5)/60);return{p:V(Math.cos(a)*R,.0085+(i>=60?.0030:0)+r()*.0022,Math.sin(a)*R),d:[(r()-.5)*.9,r()*6,(r()-.5)*.9]}},[.0030,.0040]);io.g.add(kr.m);[['Cl','Chlor'],['Br','Brom'],['I','Iod']].forEach(([s,n],i)=>karte(A,x(i+1),.058,s,n,'#4f9a1e',0,1.05).position.setY(y));
  A.teile=[];A.klang=[['schalter',0,.02],['schalter',.2,.22],['schalter',.4,.42],['schalter',.6,.62]];
  return A.fertig(p=>{A.licht(0,.27,.05,[.92,.96,1],.13,1);for(let i=0;i<4;i++)feld[i].hell(p<=0&&i?0:sanft(i*.2-.001,i*.2+.03,p)*(1+.04*Math.sin(W.t*50)*(1-sanft(i*.2+.03,i*.2+.06,p))));c.gas.setze(CHLOR,0,[1,1,1],{ungleich:.12});br.setze({wasser:.62,saft:{a:BROM_FL}});br.gas.setze(BROM,0,[1,1,1],{oben:.35,ungleich:.55,zug:.03});io.gas.setze(IOD.map(c=>c*.75),0,[1,1,1],{oben:.10,ungleich:.8,zug:.035});kr.setze(1)})
 },
 // Iod erwaermen: violetter Dampf ohne Fluessigkeit, am kalten Uhrglas wachsen neue Kristalle
 iod(){
  const A=new Aufbau([-.17,.17,0,.425],[.10,.08],[-.135,.135,.165,.400]),{b}=A,Y=.2036;dreifuss(b,0,.198,.070,.098);drahtplatte(A,0);const feuer=brenner(A,0),B=A.gef('becher',0,Y),g=new Gas(.0515,.0052,.1395);B.g.add(g.m);
  const kr=new Blaettchen(150,(r,i)=>{const a=i*2.39996,R=.040*Math.sqrt((i%75+.5)/75);return{p:V(Math.cos(a)*R,.0068+(i>=75?.0034:0)+r()*.0024,Math.sin(a)*R),d:[(r()-.5)*1.1,r()*6,(r()-.5)*1.1]}},[.0032,.0050]),cap=R=>-.0125+.0125*(R/.066)**2,ne=new Blaettchen(110,(r,i)=>{const a=i*2.39996,R=.047*Math.sqrt((i+.5)/110);return{p:V(Math.cos(a)*R,.1515+cap(R)-.0012-r()*.0022,Math.sin(a)*R),d:[PI/2+(r()-.5)*1.5,r()*6,(r()-.5)*1.5]}},[.0018,.0036]);B.g.add(kr.m,ne.m);
  // kaltes Uhrglas mit Eis
  const u=new Glasbau();u.dreh([[0,cap(0)],[.02,cap(.02)],[.04,cap(.04)],[.056,cap(.056)],[.066,cap(.066)],[.0665,cap(.066)+.0014],[.056,cap(.056)+.0021],[.04,cap(.04)+.0021],[.02,cap(.02)+.0021],[0,cap(0)+.0021]],V(0,Y+.1515,0));const eis=[];{const r=zufall(6);for(let i=0;i<9;i++){const a=i*2.4,R=i<7?.031*Math.sqrt((i+.4)/7):.010,q=new T.BoxGeometry(.0185,.0165,.0185,3,3,3),n=q.attributes.position;for(let j=0;j<n.count;j++){const v=V(n.getX(j),n.getY(j),n.getZ(j)),l=v.length();v.multiplyScalar(1-.10*Math.max(0,l-.0105)/.005);n.setXYZ(j,v.x,v.y,v.z)}q.computeVertexNormals();q.deleteAttribute('uv');eis.push(q);q.applyMatrix4(new T.Matrix4().compose(V(Math.cos(a)*R,Y+.1515+(i<7?.0015:.0165),Math.sin(a)*R),new T.Quaternion().setFromEuler(new T.Euler(r()*.5,r()*6,r()*.5)),V(1,1,1)))}}A.dazu(u.netz());{const m=new T.Mesh(mergeGeometries(eis),einmal('eis',()=>{const m=new T.MeshStandardNodeMaterial({transparent:true,roughness:.10}),c=abs(dot(normalize(normalWorldGeometry),normalize(positionWorld.sub(cameraPosition)))),n=S.r.sample(positionWorld.xy.mul(27).add(positionWorld.z.mul(19)));m.colorNode=mix(vec3(.55,.74,.86),vec3(.86,.93,.97),n.r);m.opacityNode=mix(float(.88),float(.40),c).add(n.g.sub(.5).mul(.35)).clamp(.2,1);return m}));m.renderOrder=27;m.castShadow=true;A.dazu(m)}
  // helle Wand dahinter: davor sieht man die Farbe des Dampfes gut
  const w=leuchtfeld(.250,.215);w.position.set(0,.292,-.120);A.dazu(w);b.kiste(.262,.227,.010,V(0,.292,-.1258),LACK,.45,.3);for(const s of [-1,1]){b.stab(V(s*.110,.004,-.127),V(s*.110,.20,-.127),.0050,ALU,.3,1);b.kiste(.030,.008,.110,V(s*.110,.004,-.127),LACK,.4,.3)}
  A.teile=[['Iod',[.030,Y+.012,.02]],['kaltes Uhrglas mit Eis',[-.045,Y+.160,.01]],['Brenner',[-.012,.09,.01]]];A.klang=[['zuenden',.02,.05],['flamme',.03,.72]];
  return A.fertig(p=>{const da=lin(.16,.62,p),aus=sanft(.72,1,p),v=da*(1-.45*aus);w.hell(1);feuer(an(.03,.74,p)*.55);kr.setze(1-.62*lin(.18,.75,p));ne.setze(lin(.52,.95,p));g.setze(IOD.map(c=>c*(.04+.96*v)),0,[1,1,1],{oben:mix_(.30,.80,sanft(.35,.6,p)),hoch:.12+1.15*sanft(.14,.42,p),ungleich:.85-.35*sanft(.4,.7,p),zug:.10-.05*aus})})
 },
 // Natrium verbrennt in Chlor: grelle gelbe Flamme, weisser Rauch, weisser Belag
 nacl(){
  const A=new Aufbau([-.21,.21,0,.50],[.06,.08],[-.180,.180,.015,.430]),H=.44,[feld]=haube(A,.36,H),y=.0102,Z=-.035,gr=1.5,C=gasglas(A,0,y,Z,gr,false),{b}=A;
  // Verbrennungsloeffel mit Deckscheibe, Fuehrung oben im Abzug
  const L_=new T.Group(),k=new Bau();k.stab(V(0,.004,-.0135),V(0,.330,-.0135),.0021,STAHL,.22,1);k.add(new T.SphereGeometry(.0065,16,12),LACK,.4,.1,new T.Matrix4().makeTranslation(0,.334,-.0135));k.dreh([[0,-.0085],[.007,-.0078],[.0115,-.0040],[.0135,.0010],[.0125,.0012],[.0105,-.0032],[.0065,-.0066],[0,-.0072]],V(0,0,0),[.42,.42,.44],.35,1);L_.add(k.netz());const na=perle();na.scale.set(.0105,.0052,.0105);na.position.y=-.0012;L_.add(na);L_.position.z=Z;A.dazu(L_);const dk=new Bau();dk.dreh([[.0032,0],[.068,0],[.069,.001],[.069,.003],[.0032,.003]],V(0,0,0),[.42,.44,.46],.3,1);const D=dk.netz();A.dazu(D);b.dreh([[.003,0],[.010,0],[.010,.022],[.003,.022]],V(0,H+.03,Z-.0135),MESSING,.3,1);
  const f=farbflamme(.120,.034,NA,1.9),gl=new Glimmer(26),be=new Fuellung('zylinder',{stoffe:[[[.80,.80,.80],1]],vor:[.0016,.4,0,.9]}),wand=new T.Mesh(new T.CylinderGeometry(.0333,.0333,.186,40,1,true),einmal('belag',()=>{const m=new T.MeshStandardNodeMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,roughness:.9}),q=S.r.sample(vec2(uv().x.mul(2.2),uv().y.mul(1.4))),n=S.r.sample(uv().mul(vec2(9,7)));m.colorNode=vec3(.82);m.opacityNode=q.r.mul(.75).add(n.g.mul(.45)).sub(.12).mul(float(1.25).sub(uv().y)).clamp(0,1).mul(m.userData.st=T.TSL.uniform(0));return m}));wand.position.y=.1005;wand.renderOrder=25.6;C.g.add(be.m,wand);A.dazu(f,gl);
  A.teile=[['Chlorgas',[-.052,.17,Z]],['Natrium',[.016,.392,Z]]];A.klang=[['zuenden',.19,.22],['zischen',.20,.70],['flamme',.20,.70]];
  return A.fertig(p=>{const yl=.395-.220*sanft(.05,.20,p),br=an(.20,.70,p,.025),weiss=lin(.45,.95,p),ch=1-.72*lin(.30,.90,p),fl=1+.07*Math.sin(W.t*27)+.05*Math.sin(W.t*41);L_.position.y=yl;D.position.set(0,Math.max(y+.2002*gr,yl+.105),Z-.0135);na.visible=p<.70;na.scale.setScalar(1).set(.0105,.0052,.0105).multiplyScalar(1-.6*lin(.2,.7,p));
   f.position.set(0,yl-.002,Z);f.setze(br*fl,1);feld.hell(1-.62*br);A.innen=1-.55*br;const rauch=sanft(.24,.55,p)*(1-.35*sanft(.86,1,p)),gelb=misch([1,1,1],[4.2,2.5,.5],br);C.gas.setze(CHLOR.map(c=>c*ch*.72),34*rauch,gelb.map(c=>c*.95),{oben:.65+.6*sanft(.35,.6,p),ungleich:.95,zug:.09});wand.material.userData.st.value=weiss*.62;wand.visible=weiss>.01;A.licht(0,H-.03,.06,[.92,.96,1],.10*(1-br),1);be.setze(.0050*weiss,{hu:.06});
   if(br>.01)A.licht(0,yl+.03,Z+.055,[1,.60,.10],br*.62*fl);gl.setze((i,q)=>{if(i===0)return br>.02?[A.welt(0,yl+.035,Z),.40,[1.05*br*fl,.62*br*fl,.075*br],1]:null;if(i===1)return br>.02?[A.welt(0,yl+.022,Z),.085,[2.6*br,1.75*br,.5*br],1]:null;if(br<.4||q[3]>.7)return null;const Z_=.35+q[0]*.3,t=(W.t/Z_+q[1])%1,a=q[2]*6.3+Math.floor(W.t/Z_+q[1])*2.4,v=.10+.10*q[0];return[A.welt(Math.cos(a)*Math.min(.046,v*t*Z_),yl+.01+.22*t*Z_-1.1*(t*Z_)**2,Z+Math.sin(a)*Math.min(.046,v*t*Z_)),.0034,[5*(1-t),3*(1-t),.6*(1-t)],0]})})
 },
 // Edelgase in Leuchtroehren, dazu ein glimmender Span in Argon
 edelgase(){
  const A=new Aufbau([-.27,.35,0,.34],[.05,.08],[-.265,.345,-.005,.325]),{b,gl}=A,X=[-.17,0,.17],F=[HE,NE,AR],y0=.066,Z=-.030;
  b.kiste(.47,.052,.110,V(0,.029,Z),[.05,.056,.064],.36,.2);for(const s of [-1,1])b.kiste(.03,.006,.09,V(s*.19,.003,Z),SCHWARZ,.7,0);const fr=bild('hochspannung',.452,.040,2260,200,(c,w,h)=>{c.fillStyle='#0f151c';c.fillRect(0,0,w,h);[['He','Helium'],['Ne','Neon'],['Ar','Argon']].forEach(([s,n],i)=>{const x=w/2+(i-1)*850;c.fillStyle='#7a4fd0';c.fillRect(x-250,30,130,140);c.fillStyle='#fff';c.font=`800 92px ${SCHRIFT}`;c.fillText(s,x-185,132);c.textAlign='left';c.font=`700 92px ${SCHRIFT}`;c.fillText(n,x-95,132);c.textAlign='center'});for(const s of [-1,1])warnung(c,w/2+s*425,108,62)});fr.position.set(0,.030,Z+.0553);A.dazu(fr);
  const kn=X.map((x,i)=>{gl.dreh([[0,0],[.0065,.0008],[.0112,.0060],[.0112,.0600],[.0088,.0700],[.0046,.0800],[.0046,.1500],[.0088,.1600],[.0112,.1700],[.0112,.2240],[.0065,.2292],[0,.2300]],V(x,y0,Z),undefined,28);const m=leuchtgas(dreh([[0,.0080],[.0088,.0105],[.0088,.0610],[.0062,.0712],[.0027,.0812],[.0027,.1488],[.0062,.1588],[.0088,.1690],[.0088,.2195],[0,.2220]],28),F[i]);m.position.set(x,y0,Z);A.dazu(m);
   for(const [y,s] of [[y0-.011,1],[y0+.230,-1]]){b.dreh([[0,0],[.0125,0],[.0135,.002],[.0135,.014],[.0120,.018],[0,.018]],V(x,y-(s<0?.006:0),Z),STAHL,.25,1);b.stab(V(x,y0+(s>0?.004:.226),Z),V(x,y0+(s>0?.022:.208),Z),.0022,STAHL,.3,1)}b.kiste(.012,.245,.008,V(x,y0+.112,Z-.030),LACK,.4,.3);b.kiste(.010,.010,.032,V(x,y0+.236,Z-.016),LACK,.4,.3);
   b.rohr([V(x,y0+.243,Z),V(x+.018,y0+.262,Z-.012),V(x+.030,y0+.200,Z-.045),V(x+.030,y0+.02,Z-.050),V(x+.030,.05,Z-.040)],.0026,[.42,.03,.025],.45,0,30);b.dreh([[0,0],[.0052,0],[.0052,.003],[0,.004]],V(x+.052,.0552,Z+.030),[.40,.03,.02],.3,0);return m}),gs=new Glimmer(9);
  // Argon im Glas und ein glimmender Holzspan
  const J=gasglas(A,.285,0,.045,.86,false),G=V(.285,0,.045),sp=new T.Group(),h=new Bau(),koh=new T.Mesh(new T.SphereGeometry(.0032,14,10).scale(.75,2.1,.62),einmal('kohle',()=>{const m=new T.MeshStandardNodeMaterial({roughness:.95});m.colorNode=vec3(.016,.014,.013);m.emissiveNode=vec3(2.6,.42,.045).mul(m.userData.st=T.TSL.uniform(0)).mul(S.r.sample(positionLocal.xy.mul(90)).r.mul(1.5).add(.2));return m}));h.kiste(.0042,.150,.0028,V(0,.078,0),[.52,.35,.17],.8,0);sp.add(h.netz(),koh);const ra=new Dampf(16);A.dazu(sp,gs,ra);karte(A,.285,.118,'Ar','Argon','#7a4fd0',-.10,.92);
  A.teile=[['Helium',[X[0]-.012,.20,Z]],['Neon',[X[1]-.012,.20,Z]],['Argon',[X[2]+.012,.20,Z]]];A.klang=[['schalter',.15,.17],['schalter',.35,.37],['schalter',.55,.57],['summen',.15,1]];
  return A.fertig(p=>{let hell=0;for(let i=0;i<3;i++){const t0=.15+i*.2,s=p<t0?0:p<t0+.05?(Math.sin(p*900+i)>.1?1:.15):1,g=s*(1+.03*Math.sin(W.t*47+i));hell+=s;kn[i].hell(g*[1.25,1.75,1.65][i]);if(s)A.licht(X[i],.19,.045,F[i],g*[.15,.17,.13][i],i)}A.innen=1-.50*Math.min(1,hell);
   const rein=sanft(.62,.74,p),ko=sanft(.56,.60,p)*(1-sanft(.70,.80,p)),x=G.x+.050*(1-rein)*(1-sanft(.56,.63,p)*.8),y=.245-.185*rein+.09*(1-sanft(.55,.62,p));sp.visible=p>.55;sp.position.set(x,y,G.z);sp.rotation.z=-.16*(1-rein)-.10;koh.material.userData.st.value=ko*(1+.25*Math.sin(W.t*5));const q=A.welt(x,y,G.z);ra.m.userData.ton.setScalar(.9);ra.setze(w=>q,sp.visible?.42*sanft(.57,.62,p)*(1-sanft(.88,.99,p)):0,.12,.22);
   gs.setze(i=>{if(i<3){const s=kn[i].userData.le.w;return s>.02?[A.welt(X[i],y0+.115,Z),.30,F[i].map(c=>c*.16*s),1]:null}if(i===3)return ko>.02?[q,.040,[1.7*ko,.42*ko,.05*ko],1]:null;return null})})
 },
 // Rutherford: die meisten Teilchen fliegen gerade durch die Goldfolie, ganz wenige prallen zurueck
 rutherford(){
  const A=new Aufbau([-.31,.27,0,.20],[-.30,.62],[-.300,.262,-.035,.170]),{b}=A,xf=.055,Y=.076,R=.170,x0=-.262;
  const sk=bild('winkel',.40,.40,1024,1024,(c,w)=>{c.fillStyle='#0d1319';c.fillRect(0,0,w,w);c.strokeStyle=c.fillStyle='#8fb7c4';c.lineWidth=3;for(const r of [494,300]){c.beginPath();c.arc(w/2,w/2,r,0,PI*2);c.stroke()}for(let g=0;g<360;g+=10){const a=g*PI/180,l=g%30?16:34;c.beginPath();c.moveTo(w/2+Math.cos(a)*494,w/2+Math.sin(a)*494);c.lineTo(w/2+Math.cos(a)*(494-l),w/2+Math.sin(a)*(494-l));c.stroke();if(g%30===0){c.save();c.translate(w/2+Math.cos(a)*432,w/2+Math.sin(a)*432);c.font=`600 34px ${SCHRIFT}`;c.fillText((g>180?360-g:g)+'°',0,12);c.restore()}}});sk.geometry.dispose();sk.geometry=new T.CircleGeometry(.198,72).rotateX(-PI/2);sk.position.set(xf,.0128,0);A.dazu(sk);b.dreh([[0,0],[.204,0],[.206,.002],[.206,.010],[.204,.012],[0,.012]],V(xf,0,0),LACK,.4,.2,undefined,72);
  // Strahler im Bleiblock, Blende, Goldfolie im Rahmen
  const BLEI=[.13,.135,.15];b.kiste(.075,.012,.075,V(x0,.006,0),LACK,.4,.2);b.kiste(.066,.066,.066,V(x0,.045+.012+.0,0),BLEI,.55,.7);b.dreh([[.0055,0],[.013,0],[.013,.006],[.0055,.006]],V(x0+.033,Y,0),STAHL,.3,1,[0,0,-PI/2]);b.stab(V(x0+.0332,Y,0),V(x0+.0345,Y,0),.0056,SCHWARZ,.9,0);const zn=bild('alpha',.044,.044,352,352,(c,w)=>{c.fillStyle='#ffc400';c.fillRect(0,0,w,w);c.translate(w/2,w*.42);c.fillStyle='#111';for(let i=0;i<3;i++){c.beginPath();c.arc(0,0,104,i*PI*2/3-PI*5/6+PI/2-PI/6+.0,i*PI*2/3-PI*5/6+PI/2+PI/6);c.arc(0,0,30,i*PI*2/3-PI*5/6+PI/2+PI/6,i*PI*2/3-PI*5/6+PI/2-PI/6,true);c.closePath();c.fill()}c.beginPath();c.arc(0,0,20,0,7);c.fill();c.font=`800 46px ${SCHRIFT}`;c.fillText('α-Strahler',0,w*.50,w*.92)});zn.position.set(x0,.057,.0334);A.dazu(zn);
  for(const s of [-1,1])b.kiste(.005,.060,.022,V(xf-.232+.045,.048,s*.0145),BLEI,.55,.7);b.kiste(.012,.018,.052,V(xf-.232+.045,.009,0),LACK,.4,.2);
  for(const s of [-1,1]){b.stab(V(xf,.012,s*.026),V(xf,Y+.027,s*.026),.0020,STAHL,.25,1);b.stab(V(xf,Y+s*.027,-.026),V(xf,Y+s*.027,.026),.0020,STAHL,.25,1)}const fo=new T.Mesh(new T.PlaneGeometry(.050,.052,24,24).rotateY(PI/2),einmal('gold',()=>new T.MeshStandardNodeMaterial({color:0xf0b73a,metalness:1,roughness:.30,side:T.DoubleSide})));{const q=fo.geometry.attributes.position;for(let i=0;i<q.count;i++)q.setX(i,.0005*Math.sin(q.getY(i)*310+q.getZ(i)*140)+.0004*Math.sin(q.getZ(i)*420));fo.geometry.computeVertexNormals()}fo.position.set(xf,Y,0);fo.castShadow=true;A.dazu(fo);
  // Leuchtschirm rund um die Folie, links offen fuer den Strahl
  const lk=.24,ring=new T.Mesh(new T.CylinderGeometry(R,R,.060,96,1,true,-PI/2+lk,PI*2-2*lk),einmal('schirm',()=>{const m=new T.MeshStandardNodeMaterial({side:T.DoubleSide,roughness:.85});m.colorNode=vec3(.40,.50,.33);m.emissiveNode=vec3(.010,.045,.016);return m}));ring.position.set(xf,Y,0);ring.castShadow=ring.receiveShadow=true;A.dazu(ring);for(const y of [Y-.030,Y+.030]){const g=new T.TorusGeometry(R,.0021,8,110,PI*2-2*lk);g.rotateX(PI/2);g.rotateY(PI-lk+.0);b.add(g,ALU,.3,1,new T.Matrix4().makeTranslation(xf,y,0))}for(let i=0;i<7;i++){const a=-PI/2+lk+.02+(PI*2-2*lk-.04)*i/6;b.stab(V(xf+Math.sin(a)*(R+.002),.012,Math.cos(a)*(R+.002)),V(xf+Math.sin(a)*(R+.002),Y+.030,Math.cos(a)*(R+.002)),.0022,ALU,.3,1)}
  // Teilchen: Weg bis zur Folie, dann Ablenkung; Blitz, wo sie den Schirm treffen
  const n=46,te=new Glimmer(n*5),bz=new Glimmer(n*4+1),s0=xf-x0-.034,ZEIT=1.5,weg=s0+R,zu=(i,c,k)=>{const q=Math.sin(i*127.1+c*311.7+k*74.7)*43758.5453;return q-Math.floor(q)},winkel=(i,c)=>{const h=zu(i,c,1),v=zu(i,c,2)<.5?-1:1;return i===0&&c%2===0||h<.006?v*(2.15+.50*zu(i,c,3)):i<5&&h<.5||h<.05?v*(.28+.95*zu(i,c,3)):(zu(i,c,3)-.5)*.10},hoch=(i,c)=>(zu(i,c,4)-.5)*.5;A.dazu(te,bz);
  A.teile=[['Quelle',[x0-.02,.095,0]],['Goldfolie',[xf,Y+.035,0]],['Schirm',[xf+R*.75,Y+.03,R*.6]]];A.klang=[['klicken',.08,1]];
  return A.fertig(p=>{const an_=sanft(.06,.11,p);A.innen=1-.80*sanft(0,.08,p);if(p>0)A.licht(xf+.06,Y+.05,.02,[.35,1,.42],.030*an_);
   const bahn=(i,c,s)=>{const oz=(zu(i,c,5)-.5)*.008,oy=(zu(i,c,6)-.5)*.008;if(s<s0)return[x0+.034+s,Y+oy,oz];const f=s-s0,w=winkel(i,c);return[xf+Math.cos(w)*f,Y+oy+hoch(i,c)*f*.20,oz*(1-f/R)-Math.sin(w)*f]};
   te.setze(k=>{const i=k/5|0,j=k%5,u=W.t/ZEIT+i/n+zu(i,0,9)*.02,c=Math.floor(u),q=u-c;if(an_<.02||p*8/ZEIT<q-.05)return null;const s=q*weg-j*.0052;if(s<0||q>.995)return null;const [x,y,z]=bahn(i,c,s),h=an_*(1-j*.19);return[A.welt(x,y,z),j?.0062:.0092,[2.4*h,1.15*h,.30*h],1]});
   bz.setze(k=>{if(k===n*4)return an_>.02?[A.welt(xf,Y,0),.05,[.30*an_,.16*an_,.03*an_],1]:null;const i=k>>2,j=k&3,u=W.t/ZEIT+i/n+zu(i,0,9)*.02-1-j,c=Math.floor(u),alt=u-c+j;if(an_<.5||(alt+.6)*ZEIT>p*8&&p<1)return null;const [x,y,z]=bahn(i,c,weg-.002),h=Math.exp(-alt*7)*2.6+Math.exp(-alt*.75)*.40;return[A.welt(x,y,z),.012+.016*Math.exp(-alt*5),[.22*h,1.0*h,.30*h],1]})})
 }
};
const mix_=(a,b,t)=>a+(b-a)*t;
export const aufbau=n=>GERAETE[n]();
// Kamera so stellen, dass der Rahmen [x0,x1,y0,y1] genau in den freien Bildteil passt. frei = [links,rechts,oben,unten] als Anteil des Bildes (0…1)
export function einrahmen([x0,x1,y0,y1],[gier,nick],fov,aspekt,frei=[0,1,0,1]){
 const z=V((x0+x1)/2,(y0+y1)/2,0),t=Math.tan(fov*PI/360),fb=(frei[1]-frei[0]),fh=(frei[3]-frei[2]),d=Math.max((x1-x0)/2/(t*aspekt*fb),(y1-y0)/2/(t*fh)*1.02)+.10,p=V(Math.sin(gier)*Math.cos(nick),Math.sin(nick),Math.cos(gier)*Math.cos(nick)).multiplyScalar(d).add(z);
 const mx=(frei[0]+frei[1])-1,my=1-(frei[2]+frei[3]);return{p,z,d,dreh:[Math.atan(mx*t*aspekt),-Math.atan(my*t)]};
}
