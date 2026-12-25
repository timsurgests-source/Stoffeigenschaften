// Reaktionslabor: die zwoelf Versuche und zwei Magnet-Tests als Aufbau auf dem Tisch.
// Jeder Aufbau haengt nur vom Fortschritt p (0…1) ab, die Zeitpunkte sind dieselben wie im 2D-Spiel (EXPS3).
// Koordinaten: x nach rechts, y hoch (0 = Tischplatte), z zum Betrachter; Meter
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,uv,fract,abs,smoothstep,max,min,positionLocal,length,mix,fwidth,uniform,texture,attribute,varying,pow,exp,dot,normalize,normalWorldGeometry,positionWorld,cameraPosition,faceDirection} from 'three/tsl';
import {W,U,klemm,sanft,zufall} from './welt.js';
import {raum,raumFarben as L,raumDimmen} from './laborraum.js';
import {S} from './schichten.js';
import {V,FARBE,korn,dreh,Bau,Glasbau,glas,Gefaess,Koerner,Strahl,Tropfen,Dampf,flamme,Fuellung,mitMasse,masseSetzen,kerzenflamme,Blasen,Glimmer,stahlwolle} from './stoffe.js';
const PI=Math.PI,lin=(a,b,p)=>klemm((p-a)/(b-a),0,1),weich=t=>t*t*(3-2*t),misch=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
// Werte zwischen Stuetzstellen [[p,Wert],…], Wert = Zahl oder Farbe
const spur=(l,p)=>{let i=1;while(i<l.length-1&&p>l[i][0])i++;const [a,x]=l[i-1],[b,y]=l[i],t=lin(a,b,p);return Array.isArray(x)?misch(x,y,t):x+(y-x)*t};
const STAHL=[.56,.57,.59],LACK=[.045,.05,.055],MESSING=[.66,.45,.17],GUMMI=[.30,.055,.035],KORK=[.42,.26,.13],WEISS=[.46,.46,.44],KUPFER=[.74,.33,.17],HOLZ=[.36,.20,.09],SCHWARZ=[.018,.018,.02];
const ZUCKER=[.66,.65,.62];
class Aufbau{
 constructor(rahmen,blick,nah=rahmen){Object.assign(this,{rahmen,blick,nah,   // nah = Rahmen, solange der Versuch laeuft
  gruppe:new T.Group(),b:new Bau(),gl:new Glasbau(),teile:[],klang:[],innen:1,tag:1})}
 dazu(...o){this.gruppe.add(...o.map(x=>x.m||x));return this}
 gef(art,x,y=0,o){const q=new Gefaess(art,{ohneFuss:y>.003,...o});q.g.position.set(x,y,0);this.gruppe.add(q.g);return q}
 fertig(takt){if(this.b.g.length)this.gruppe.add(this.b.netz());if(this.gl.g.length)this.gruppe.add(this.gl.netz());this.takt=p=>{raum.flammen.forEach(l=>{l.intensity=0});takt(p);raumDimmen(this.innen,this.tag)};return this}
 welt(x,y,z){return this.gruppe.localToWorld(V(x,y,z))}
 licht(x,y,z,f,st,i=0){const l=raum.flammen[i];if(st<l.intensity)return;l.position.copy(this.welt(x,y,z));l.color.setRGB(...f);l.intensity=st}
 weg(){this.gruppe.removeFromParent();this.gruppe.traverse(o=>{if(o.isInstancedMesh)o.dispose();else if(o.geometry)o.geometry.dispose();o.userData.ab?.()});raum.flammen.forEach(l=>{l.intensity=0});raumDimmen(1,1)}
}
// Materialien mit eigenem Shader nur einmal bauen: sonst ruckelt es bei jeder Auswahl
const M={},einmal=(n,f)=>M[n]||=f();
// ---------- Bausteine ----------
function stativ(b,x,z,h){b.add(new T.CylinderGeometry(.062,.066,.010,40),LACK,.35,.3,new T.Matrix4().makeTranslation(x,.005,z));b.stab(V(x,.01,z),V(x,h,z),.0048,STAHL,.20,1);b.stab(V(x,h,z),V(x,h+.004,z),.0048,STAHL,.2,1,.002)}
// Klemme an der Stange: Muffe bei (x,y,z), Backen um (zx,y,0)
function halter(b,x,y,z,zx,R){const d=V(zx-x,0,-z),l=d.length();d.divideScalar(l);b.kiste(.020,.026,.020,V(x,y,z),LACK,.38,.5);b.stab(V(x,y,z).addScaledVector(d,-.020),V(x,y,z).addScaledVector(d,-.032),.0042,MESSING,.3,1);b.stab(V(x,y,z),V(x,y,z).addScaledVector(d,l-R),.0034,STAHL,.22,1);
 const w=Math.atan2(d.x,d.z);for(const s of [-1,1]){const g=new T.TorusGeometry(R+.0012,.0032,8,18,PI*.62);g.rotateX(PI/2);g.rotateY(w+(s>0?PI*.5+.1:PI*.88));b.add(g,LACK,.6,.2,new T.Matrix4().makeTranslation(zx,y,0))}}
function dreifuss(b,x,y,R,Rf){b.ring(R,.0038,V(x,y,0),LACK,.42,.6);for(let i=0;i<3;i++){const a=i/3*PI*2+PI/6;b.stab(V(x+R*Math.sin(a),y,R*Math.cos(a)),V(x+Rf*Math.sin(a),.002,Rf*Math.cos(a)),.0036,LACK,.42,.6)}}
let netzM=null;function drahtplatte(A,x,y=.2024){
 if(!netzM){const m_=.0034,d=.0010,m=netzM=new T.MeshStandardNodeMaterial({transparent:true,side:T.DoubleSide,depthWrite:false}),q=positionLocal.xz.div(m_),f=fwidth(q),a=abs(fract(q).sub(.5)).mul(2),dr=d/m_,k=smoothstep(float(1-dr).sub(f.mul(2)),float(1-dr).add(f.mul(2)),a);m.opacityNode=mix(max(k.x,k.y),float(dr*2-dr*dr),smoothstep(.4,1.1,max(f.x,f.y)));m.color.setRGB(.060,.058,.056);m.roughness=.78;m.metalness=.35}
 const n=new T.Mesh(new T.PlaneGeometry(.140,.140).rotateX(-PI/2),netzM);n.position.set(x,y,0);n.renderOrder=23;n.castShadow=true;A.dazu(n);for(const s of [-1,1]){A.b.stab(V(x-.07,y,s*.07),V(x+.07,y,s*.07),.0013,STAHL,.4,1);A.b.stab(V(x+s*.07,y,-.07),V(x+s*.07,y,.07),.0013,STAHL,.4,1)}A.b.dreh([[0,-.0010],[.044,-.0010],[.046,0],[.044,.0012],[0,.0012]],V(x,y,0),WEISS,.9,0)}
// Gasbrenner als eigene Gruppe: setze(Staerke, x). Er kann also weggezogen werden
function brenner(A,x0){
 const b=new Bau(),g=new T.Group();b.dreh([[0,0],[.044,0],[.045,.005],[.034,.010],[.014,.017],[.0110,.026],[.0110,.034],[0,.034]],V(0,0,0),LACK,.32,.6);b.dreh([[.0115,.034],[.0122,.036],[.0122,.052],[.0115,.054],[.0080,.0545]],V(0,0,0),MESSING,.25,1);b.dreh([[.0080,.05],[.0080,.121],[.0092,.122],[.0092,.126],[.0066,.126],[.0066,.112]],V(0,0,0),STAHL,.24,1);b.stab(V(0,.026,0),V(-.032,.026,-.020),.0042,MESSING,.3,1);
 b.rohr([V(-.030,.026,-.019),V(-.075,.024,-.05),V(-.13,.0075,-.12),V(-.12,.0065,-.22),V(-.15,.0065,-.38),V(-.15,-.02,-.468),V(-.15,-.14,-.478)],.0060,GUMMI,.55,0,40);const f=flamme();f.position.y=.125;g.add(b.netz(),f);g.position.x=x0;A.dazu(g);
 return(st,x=x0)=>{g.position.x=x;f.staerke.value=st;f.visible=st>.01;if(st>.01)A.licht(x,.17,.03,[.42,.60,1],st*.045*(1+.10*Math.sin(W.t*31)+.08*Math.sin(W.t*19)))}}
const an=(a,b,p,e=.035)=>sanft(a,a+e,p)*(1-sanft(b-e,b,p));                                                // ein bei a, aus bei b
const _d=V(0,0,0),_o=V(0,1,0),_q=new T.Quaternion();
function stabMesh(l,r,mat){const g=new T.CylinderGeometry(r,r,l,14,1);g.translate(0,l/2,0);g.setAttribute('dick',new T.BufferAttribute(new Float32Array(g.attributes.position.count).fill(1),1));g.deleteAttribute('uv');const m=new T.Mesh(g,mat);m.renderOrder=26;return m}
const legStab=(m,a,b)=>{m.position.copy(a);_d.subVectors(b,a).normalize();m.quaternion.setFromUnitVectors(_o,_d)};
// Reagenzglas in der Klemme
function rohrglas(A,x,y,zs=-.075,xs=x+.105){const {b}=A;stativ(b,xs,zs,y+.26);halter(b,xs,y+.150,zs,x,.0191);return A.gef('reagenz',x,y,{teiler:10})}
// ---------- Beschriftete Flaechen ----------
const SCHRIFT='ui-rounded,-apple-system,"Segoe UI",system-ui,sans-serif';
function bildflaeche(name,b,h,px,py,male,leucht){const q=einmal(name,()=>{const c=document.createElement('canvas');c.width=px;c.height=py;const x=c.getContext('2d'),t=new T.CanvasTexture(c),m=new T.MeshStandardNodeMaterial({roughness:.5});t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;male(x,px,py);m.colorNode=texture(t).rgb;if(leucht)m.emissiveNode=texture(t).rgb.mul(leucht);return{x,t,m}}),f=new T.Mesh(new T.PlaneGeometry(b,h),q.m);f.neu=g=>{g(q.x,px,py);q.t.needsUpdate=true};return f}
// Digitalthermometer: Geraet bei (x,z) auf dem Tisch oder in Hoehe y an der Stange, Kabel und Fuehler entlang der Punkte. zeige(Temperatur)
function thermometer(A,x,z,fuehler,gier=0,y=0){
 const g=new T.Group(),b=new Bau();b.kiste(.080,.062,.020,V(0,.034,0),[.52,.20,.03],.42,0);if(y)b.kiste(.022,.030,.026,V(0,.034,-.020),LACK,.45,.3);else b.kiste(.084,.010,.034,V(0,.005,-.004),LACK,.5,.1);b.kiste(.066,.036,.002,V(0,.040,.0102),SCHWARZ,.25,0);for(const s of [-1,0,1])b.add(new T.CylinderGeometry(.0042,.0042,.003,16).rotateX(PI/2),s?[.10,.11,.12]:[.45,.05,.03],.5,0,new T.Matrix4().makeTranslation(s*.018,.013,.0108));
 const zeig=(x,w,h,n)=>{x.fillStyle='#b9d6a4';x.fillRect(0,0,w,h);x.fillStyle='#16251a';x.textAlign='right';x.textBaseline='alphabetic';x.font=`700 104px ui-monospace,Menlo,Consolas,monospace`;x.fillText(String(n),178,102,170);x.font=`700 50px ${SCHRIFT}`;x.textAlign='left';x.fillText('°C',184,66)},s=bildflaeche('thermometer',.060,.030,256,128,(x,w,h)=>zeig(x,w,h,20),L.streu.mul(.10).add(.05));s.position.set(0,.040,.0118);
 g.add(b.netz(),s);g.position.set(x,y,z);g.rotation.set(y?-.06:-.24,gier,0,'YXZ');A.dazu(g);const k=[V(x-.030*Math.cos(gier),y+.058,z-.004),V(x-.034,y+.085,z-.006),...fuehler.slice(0,-1).map(p=>p.clone())];if(fuehler.length>1){const p=fuehler.at(-2),q=fuehler.at(-1),d=p.clone().sub(q).normalize();A.b.rohr([...k.slice(0,-1),p.clone().addScaledVector(d,.045),p.clone().addScaledVector(d,.030)],.0014,SCHWARZ,.5,0,40);A.b.stab(p.clone().addScaledVector(d,.032),p.clone().addScaledVector(d,-.004),.0036,SCHWARZ,.45,0,.0030);A.b.stab(p,q,.0014,STAHL,.2,1)}
 let alt=null;return t=>{const n=Math.round(t);if(n!==alt){alt=n;s.neu((x,w,h)=>zeig(x,w,h,n))}}}
// Porzellan- oder Glasschale mit fester Fuellung
function schaelchen(A,x,z,gr,o){const g=new T.Group(),q=new Gefaess('schale',{ohneFuss:true}),f=new Fuellung('schale',o);g.add(q.g,f.m);g.scale.setScalar(gr);g.position.set(x,.0008,z);A.dazu(g);f.g=g;return f}
// ---------- Die Versuche ----------
export const GERAETE={
 // Zucker schmilzt, wird braun und zuletzt schwarzer Schaum; oben schlaegt sich Wasser nieder
 zucker(){
  const A=new Aufbau([-.16,.16,0,.43],[.10,.10],[-.075,.155,.10,.40]),x=0,Y=.166,feuer=brenner(A,x);rohrglas(A,x,Y);const m=new Fuellung('reagenz',{stoffe:[[ZUCKER,1]],vor:[.0011,.55,0,.42]}),zeig=thermometer(A,.105,-.050,[V(x+.001,Y+.250,.002),V(x,Y+.012,0)],-.10,.185);m.m.position.set(x,Y,0);A.dazu(m);
  const ra=new Dampf(26),tr=new Tropfen(26,.0016),bl=new Blasen(16);ra.m.userData.ton.set(.62,.58,.52);A.dazu(ra,tr,bl);const r=zufall(8),ort=[...Array(26)].map(()=>[r()*6.3,.108+r()*.080,.0010+r()*.0014,r()]);
  A.teile=[['Zucker',[x-.017,Y+.028,0]],['Reagenzglas',[x-.017,Y+.125,0]],['Brenner',[x-.012,.09,.01]]];A.klang=[['zuenden',.04,.07],['flamme',.05,.90],['sprudeln',.40,.78]];
  return A.fertig(p=>{feuer(an(.05,.90,p));const f=lin(.14,.34,p),sch=sanft(.46,.90,p),h=.036*(1-.36*f)+.056*sch,far=spur([[.3,[.52,.30,.10]],[.42,[.34,.13,.028]],[.55,[.14,.042,.010]],[.72,[.030,.013,.007]],[1,[.011,.0095,.009]]],p);
   m.setze(h,{hu:.16*(1-f)+.55*sch,kl:.30*sch});masseSetzen(m.m,{neu:[...far,.07+.62*sanft(.62,.92,p)],nach:[.0050,.12+.80*sanft(.5,.85,p),0,.010*an(.40,.86,p,.08)],front:[p<.12?-9:f<1?-.003+f*.045:9,.0045,.02,1]});
   zeig(spur([[0,20],[.3,190],[1,260]],p));ra.m.userData.ton.setScalar(.95-.5*sanft(.55,.8,p));ra.setze(w=>A.welt(x+(w[2]-.5)*.014,Y+.190,(w[3]-.5)*.014),.95*an(.42,.99,p,.09),.20,.70);
   const nass=lin(.36,.80,p);tr.setze(i=>{const [a,y,g,z]=ort[i],s=klemm(nass*1.6-z*.6,0,1),lauf=z>.72?lin(.6,1,p)*.03*z:0;return s<.05||y-lauf<h+.02?null:[x+Math.sin(a)*.0159,Y+y-lauf,Math.cos(a)*.0159,g*s]});
   const ko=an(.38,.80,p,.05);bl.setze((i,q)=>{if(ko<.05||q[3]>ko)return null;const t=(W.t*(1.1+q[0])+q[1])%1;return[x+Math.sin(q[0]*6.3)*.0125*q[2],Y+h+.0015,Math.cos(q[0]*6.3)*.0125*q[2],.0040*Math.sin(t*PI)]})})
 },
 // Zucker in Wasser: rieseln, umruehren, klar
 zuckerloes(){
  const A=new Aufbau([-.10,.19,0,.265],[.12,.30],[-.085,.115,0,.215]),B=A.gef('becher',0),stab=stabMesh(.215,.0033,glas()),kl=new Koerner(260,[ZUCKER]),L_=new T.Group(),b=new Bau();A.dazu(stab,kl);
  // Loeffel mit Zucker
  {const g=new T.SphereGeometry(1,24,12,0,PI*2,PI/2,PI/2);g.scale(.021,.0085,.0145);const m=new T.Mesh(g,einmal('loeffel',()=>new T.MeshStandardNodeMaterial({color:0xc8cad0,metalness:1,roughness:.2,side:T.DoubleSide})));m.castShadow=true;L_.add(m);b.rohr([V(.019,.0002,0),V(.035,.006,0),V(.075,.016,0),V(.135,.022,0)],.0024,STAHL,.2,1);L_.add(b.netz())}
  const hf=mitMasse(new T.SphereGeometry(1,24,12,0,PI*2,0,PI/2),{stoffe:[[ZUCKER,1]],vor:[.09,.55,0,.42]});L_.add(hf);A.dazu(L_);schaelchen(A,.135,.075,.42,{stoffe:[[ZUCKER,1]],vor:[.0026,.55,0,.42]}).setze(.022,{hu:.16});
  A.teile=[['Wasser',[-.053,.045,.01]],['Zucker',[.165,.030,.075]]];A.klang=[['rieseln',.12,.30],['ruehren',.34,.84]];
  return A.fertig(p=>{const zu=lin(.12,.29,p),lo=sanft(.30,.86,p),r=an(.33,.88,p,.06),ph=W.t*7.5,her=sanft(.01,.10,p)*(1-sanft(.30,.38,p)),kipp=sanft(.105,.15,p)*(1-sanft(.29,.32,p)),x=.135-.113*her,y=.030+.150*her;
   L_.position.set(x,y,.075*(1-her));L_.rotation.set(0,0,.10-.02*Math.sin(W.t*30)*kipp);L_.rotation.x=kipp*1.15;hf.visible=p<.29;hf.scale.set(.019,.0085*(1-zu)+.0004,.0125);L_.visible=p<.45;
   const ze=zu*(1-lo);B.setze({wasser:3.4,salz:.62*ze,gel:.6*zu*lo,schlieren:Math.max(zu>0&&zu<1?.7:0,r)*(1-sanft(.80,.90,p)),wirbel:Math.max(r*.9,zu>0&&zu<1?.25:0)});
   const pe=B.pegel?B.hoehe(B.menge(B.z)):.06;kl.setze((i,q)=>{const t0=.12+q[0]*.165,t=(p-t0)*5.2;if(t<0||t>1.15)return null;const X=x+(q[1]-.5)*.014,Z=.010+(q[2]-.5)*.014,fall=y-4.905*t*t,te=Math.sqrt((y-pe)/4.905);if(t<te)return[X,fall,Z,.0011];const u=pe-(t-te)*.16;return u<.007?null:[X+Math.sin(u*90+i)*.003,u,Z,.0011]});
   const ein=weich(lin(.30,.36,p)),aus=weich(lin(.90,.97,p)),yb=.010+(1-ein)*.26,a=V(Math.cos(ph)*.028*r-.034*aus,yb,Math.sin(ph)*.028*r),c=V(-.022+Math.cos(ph+.5)*.013*r-.050*aus,yb+.20-.02*aus,Math.sin(ph+.5)*.012*r);legStab(stab,a,c);stab.visible=p>.295})
 },
 // Wachs im heissen Wasserbad: schmelzen und wieder fest werden
 wachsschm(){
  const A=new Aufbau([-.16,.19,0,.51],[.10,.12],[-.095,.18,.17,.45]),{b}=A,Y=.2215;dreifuss(b,0,.198,.070,.098);drahtplatte(A,0);const feuer=brenner(A,0),B=A.gef('becher',0,.2036),R=rohrglas(A,0,Y,-.085,.125),zeig=thermometer(A,.125,-.060,[V(-.030,.400,.012),V(-.036,.235,.012)],-.10,.285),wa=new Fuellung('reagenz',{stoffe:[[[.70,.67,.58],1]],vor:[.0030,.10,0,.55],neu:[.50,.335,.105,.07],nach:[.01,0,0,0]}),d=new Dampf(22),bl=new Blasen(34);wa.m.position.y=Y;A.dazu(wa,d,bl);R.wand.renderOrder=27;
  A.teile=[['Wachs',[-.017,Y+.110,0]],['Wasserbad',[-.054,.245,.02]],['Brenner',[-.012,.09,.01]]];A.klang=[['zuenden',.04,.07],['flamme',.05,.55],['kochen',.32,.56]];
  return A.fertig(p=>{feuer(an(.05,.55,p),-.13*sanft(.56,.66,p));B.setze({wasser:3.1,kocht:.35*an(.30,.58,p,.08),wirbel:.4*an(.22,.6,p,.08)});
   const sm=lin(.24,.44,p),er=lin(.68,.90,p);wa.setze(.046-.003*er,{hu:-.10*er});masseSetzen(wa.m,{front:er>0?[er>=1?9:-.004+er*.056,.0060,.02,-1]:[sm<=0?-9:-.004+sm*.056,.0060,.02,1]});zeig(spur([[0,20],[.45,58],[.6,56],[1,24]],p));d.setze(w=>A.welt((w[0]-.5)*.07,.325,(w[3]-.5)*.07),.55*an(.26,.74,p,.12),.17,.8);
   const ko=an(.26,.60,p,.10);bl.setze((i,q)=>{if(q[3]>ko)return null;const t=(W.t*(.5+q[0]*.4)+q[1])%1,w=q[2]*6.3,r=.020+.026*q[0];return[Math.sin(w)*r,.2095+t*t*.085,Math.cos(w)*r,.0010+.0012*q[1]]})})
 },
 // Kerze: mit dem Streichholz anzuenden, dann brennt sie weiter und wird kuerzer
 kerze(){
  const A=new Aufbau([-.10,.15,0,.225],[.10,.12],[-.085,.085,0,.185]),{b}=A,H=.108,R=.0215;b.dreh([[0,.002],[.040,.002],[.052,.006],[.060,.014],[.0625,.0145],[.061,.012],[.053,.003],[.040,0],[0,0]],V(0,0,0),MESSING,.24,1);b.dreh([[.0245,.003],[.0245,.018],[.0228,.0185],[.0228,.004]],V(0,0,0),MESSING,.26,1);
  // Wachs: durchscheinend nahe der Flamme
  const {st,ob,w,wm}=einmal('kerze',()=>{const st=uniform(0),ob=uniform(H),w=new T.MeshStandardNodeMaterial({roughness:.38});w.colorNode=vec3(.72,.66,.54);w.emissiveNode=vec3(1,.42,.10).mul(exp(ob.sub(positionWorld.y).max(0).mul(-52)).mul(1.05).add(exp(ob.sub(positionWorld.y).max(0).mul(-14)).mul(.10))).mul(st);return{st,ob,w,wm:new T.MeshStandardNodeMaterial({color:0xc9b78e,roughness:.05,transparent:true,opacity:.75})}});
  const G=new T.Group(),koerper=new T.Mesh(dreh([[0,0],[R,0],[R,.92],[R,1]],40),w),kopf=new T.Mesh(dreh([[R,-.004],[R,0],[R-.0008,.0016],[R-.0030,.0010],[R-.0060,-.0018],[0,-.0026]],40),w),see=new T.Mesh(new T.CircleGeometry(R-.0042,36).rotateX(-PI/2),wm);koerper.castShadow=kopf.castShadow=koerper.receiveShadow=kopf.receiveShadow=true;see.renderOrder=22;
  const d=new Bau();d.rohr([V(0,-.004,0),V(.0004,.005,0),V(.0018,.0105,.0004)],.0011,[.05,.045,.04],.9,0,8);const docht=d.netz(),F=kerzenflamme(.036,.0135),sch=new Glimmer(1);G.add(kopf,see,docht,F);A.dazu(koerper,G,sch);
  const tr=[[.6,.030,.0026],[-.9,.018,.0021],[2.3,.036,.0024]].map(([a,l,r])=>{const m=new T.Mesh(dreh([[0,-1],[.8,-.93],[1,-.8],[.72,-.55],[.55,0],[0,.02]],14),w);m.position.set(Math.sin(a)*(R-.0004),0,Math.cos(a)*(R-.0004));m.userData.l=[l,r];m.castShadow=true;A.dazu(m);return m});
  // Streichholz
  const h=new Bau();h.kiste(.0022,.046,.0022,V(0,.023,0),[.60,.42,.22],.8,0);h.add(new T.SphereGeometry(.0024,12,8).scale(1,1.35,1),[.34,.03,.02],.7,0,new T.Matrix4().makeTranslation(0,-.0010,0));const holz=new T.Group(),hf=kerzenflamme(.018,.0085);holz.add(h.netz());hf.position.y=-.002;A.dazu(holz,hf);
  A.teile=[['Docht',[.003,H+.010,0]],['Kerzenwachs',[R,.060,0]]];A.klang=[['zuenden',.03,.07],['flamme',.12,1]];
  return A.fertig(p=>{const br=sanft(.115,.17,p),k=H*(1-.17*lin(.14,1,p)),y0=.0035,yo=y0+k,t=an(-.05,.22,p,.05),n=lin(.03,.115,p),z=lin(.15,.235,p);st.value=br*(1+.06*Math.sin(W.t*9)+.05*Math.sin(W.t*14));koerper.position.y=y0;koerper.scale.y=k;G.position.y=yo;ob.value=.90+yo;see.scale.setScalar(.35+.65*sanft(.16,.5,p));see.visible=br>.1;F.position.set(.0016,.0060,.0004);F.setze(br,.82+.18*sanft(.15,.4,p));
   for(const [i,m] of tr.entries()){const [l,r]=m.userData.l,q=sanft(.30+i*.14,.72+i*.13,p);m.visible=q>.02;m.position.y=yo-.0006;m.scale.set(r*(.5+.5*q),l*q,r*.7*(.5+.5*q))}
   const e=weich(n)*(1-weich(z)),X=.13-.1255*e,Y=yo+.012+.075*(1-e);holz.visible=p>.005&&p<.24;holz.position.set(X,Y,.004);holz.rotation.z=-1.05;const hs=sanft(.035,.06,p)*(1-sanft(.19,.225,p));hf.position.set(X,Y-.001,.004);hf.setze(hs);
   const fl=1+.05*Math.sin(W.t*11.3)+.04*Math.sin(W.t*17.9);A.innen=1-.50*br;if(br>.02)A.licht(.002,yo+.034,.012,[1,.56,.20],br*.34*fl);else if(hs>.05)A.licht(X,Y+.02,.01,[1,.56,.20],hs*.12);sch.setze(()=>br>.02?[A.welt(.0016,yo+.026,0),.30,[.55*br*fl,.25*br*fl,.07*br],1]:null)})
 },
 // Eisen und Schwefel: kurz erhitzen, dann laeuft die Glut von allein nach oben
 eisschwefel(){
  const A=new Aufbau([-.16,.16,0,.43],[.10,.10],[-.11,.12,.10,.40]),Y=.166,feuer=brenner(A,0);rohrglas(A,0,Y);const m=new Fuellung('reagenz',{stoffe:[[FARBE.eisen,.66],[FARBE.schwefel,.34]],vor:[.0014,1,.35,.85],neu:[.020,.019,.021,.72],nach:[.0046,.75,.25,0]});m.m.position.y=Y;A.dazu(m);const f=new Glimmer(46),d=new Dampf(20);d.m.userData.ton.set(.80,.76,.58);A.dazu(f,d);
  A.teile=[['Eisen + Schwefel',[-.017,Y+.035,0]],['Brenner',[-.012,.09,.01]]];A.klang=[['zuenden',.04,.07],['flamme',.05,.33],['zischen',.30,.84]];const H=.064;
  return A.fertig(p=>{feuer(an(.05,.33,p),-.14*sanft(.335,.43,p));const g=lin(.27,.84,p),y=-.004+g*(H+.016),st=sanft(.24,.33,p)*(1-sanft(.80,.90,p)),nach=sanft(.80,.84,p)*(1-sanft(.84,1,p));m.setze(H*(1+.05*g),{hu:.12+.2*g,kl:.12*g});masseSetzen(m.m,{front:[p<.22?-9:p>.9?9:y,.0050,.020+.022*st,1],glut:[1,.46,.11,(st+nach*.35)*(1.05+.08*Math.sin(W.t*13))]});
   if(st>.01)A.licht(0,Y+y,.03,[1,.42,.10],st*.24*(1+.12*Math.sin(W.t*17)));A.innen=1-.35*st;d.setze(w=>A.welt((w[2]-.5)*.014,Y+.190,(w[3]-.5)*.014),.55*an(.32,.92,p,.1),.16,.65);
   const fu=an(.34,.64,p,.04);f.setze((i,q)=>{if(i===0)return st>.02?[A.welt(0,Y+Math.max(0,y),0),.16,[.60*st,.22*st,.04*st],1]:null;if(q[3]>fu)return null;const Z=.45+q[0]*.35,t=(W.t/Z+q[1])%1,w=(Math.floor(W.t/Z+q[1])*2.4+i)*1.7,v=.035+.05*q[2],s=t*Z;return[A.welt(Math.sin(w)*v*s*1.1,Y+.17+(.42+.35*q[0])*s-1.9*s*s,Math.cos(w)*v*s),.0042*(1-t*.6),[7*(1-t),3.0*(1-t),.7*(1-t)],0]})})
 },
 // Kupferstreifen im Schwefeldampf
 kupferschwefel(){
  const A=new Aufbau([-.16,.16,0,.43],[.10,.10],[-.11,.12,.10,.40]),Y=.166,feuer=brenner(A,0);rohrglas(A,0,Y);const s=new Fuellung('reagenz',{stoffe:[[FARBE.schwefel,1]],vor:[.0016,.7,0,.85],neu:[.30,.055,.012,.10],nach:[.004,.05,0,0]});s.m.position.y=Y;A.dazu(s);
  const g=new T.BoxGeometry(.0165,.095,.0008,6,48,1);{const q=g.attributes.position;for(let i=0;i<q.count;i++){const y=q.getY(i)+.0475;q.setXYZ(i,q.getX(i),y,q.getZ(i)+.0022*Math.sin(y*62)+.0008*Math.sin(y*151+q.getX(i)*160))}g.computeVertexNormals()}
  const k=mitMasse(g,{stoffe:[[KUPFER,1]],vor:[.003,.06,1,.24],neu:[.020,.023,.043,.62],nach:[.0032,.65,.35,0]});k.position.set(0,Y+.0225,0);k.rotation.set(.05,.35,.05);A.dazu(k);
  // Schwefeldampf im Glas
  const {st,dm}=einmal('dampf',()=>{const st=uniform(0),dm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,premultipliedAlpha:true});dm.outputNode=Fn(()=>{const c=abs(dot(normalize(normalWorldGeometry),normalize(positionWorld.sub(cameraPosition)))),y=positionLocal.y.div(.19),w=S.r.sample(vec2(positionLocal.x.mul(20),positionLocal.y.mul(9).sub(U.zeit.mul(.12)))).r,a=c.mul(smoothstep(1.0,.35,y.add(w.sub(.5).mul(.4)))).mul(st).mul(w.mul(.6).add(.55)).clamp(0,.9);return vec4(L.streu.mul(vec3(.62,.27,.035)).mul(a).mul(.55),a.mul(.62))})();return{st,dm}});
  const dn=new T.Mesh(dreh([[0,.014],[.0157,.017],[.0157,.188],[0,.189]],28),dm);dn.position.y=Y;dn.renderOrder=25;A.dazu(dn);const f=new Glimmer(1);A.dazu(f);
  A.teile=[['Kupfer',[-.010,Y+.095,0]],['Schwefel',[-.016,Y+.012,0]],['Brenner',[-.012,.09,.01]]];A.klang=[['zuenden',.04,.07],['flamme',.05,.60],['zischen',.34,.80]];
  return A.fertig(p=>{feuer(an(.05,.60,p),-.14*sanft(.61,.71,p));const sm=lin(.12,.30,p),weg=lin(.30,.78,p);s.setze(.0165*(1-.25*sm)*(1-.72*weg),{hu:.14*(1-sm)});masseSetzen(s.m,{front:[p<.10?-9:-.003+sm*.028,.003,.02,1]});st.value=sanft(.24,.42,p)*(1-sanft(.74,.95,p));
   const gl=lin(.31,.78,p),y=-.006+gl*.118,h=sanft(.31,.38,p)*(1-sanft(.74,.84,p));masseSetzen(k,{front:[p<.3?-9:p>.86?9:y,.0045,.016+.012*h,1],glut:[1,.55,.16,h*(1.08+.06*Math.sin(W.t*12))]});if(h>.01)A.licht(0,Y+.022+y,.03,[1,.50,.16],h*.20*(1+.1*Math.sin(W.t*16)));A.innen=1-.30*h;f.setze(()=>h>.02?[A.welt(0,Y+.022+y,0),.15,[.55*h,.24*h,.05*h],1]:null)})
 },
 // Brausetablette: faellt, sprudelt, die Loesung wird kaelter
 brause(){
  const A=new Aufbau([-.175,.09,0,.215],[.10,.26],[-.165,.08,0,.165]),B=A.gef('becher',0),zeig=thermometer(A,-.118,.040,[V(-.020,.190,-.015),V(-.036,.022,-.012)],.26),bl=new Blasen(150),sp=new Tropfen(26,.0011),tb=new Bau();tb.dreh([[0,-.0024],[.0112,-.0024],[.0122,-.0014],[.0122,.0014],[.0112,.0024],[0,.0024]],V(0,0,0),[.66,.60,.50],.9,0);const T_=tb.netz();T_.position.set(0,.19,0);
  // Schaumrand aus kleinen Blasen
  const sch=new Blasen(120);sch.m.material=einmal('schaum',()=>new T.MeshStandardNodeMaterial({color:0xf4f6f6,roughness:.18}));A.dazu(T_,bl,sp,sch);A.teile=[['Brausetablette',[.013,.19,0]],['Wasser, 21 °C',[.054,.045,.01]],['Thermometer',[-.118,.075,.040]]];A.klang=[['platsch',.17,.20],['sprudeln',.20,.95]];
  return A.fertig(p=>{const pe=.0725,f=lin(.10,.165,p),s=lin(.165,.235,p),k=1-lin(.25,.90,p),an_=an(.20,.95,p,.05)*(.45+.55*Math.sqrt(k)),y=p<.165?.19-(.19-pe)*f*f:pe-(pe-.0085)*(1-(1-s)**1.6);T_.visible=k>.02;T_.position.set(Math.sin(s*5)*.004,Math.max(y,.0055+.0026*k)+(p>.24?Math.abs(Math.sin(W.t*3))*.0012*an_:0),.004);T_.rotation.set(1.25*(1-f)+Math.sin(s*7)*.5*(1-s),.4,.35*(1-s));T_.scale.set(.35+.65*k,.25+.75*k,.35+.65*k);
   B.setze({wasser:3.6,kocht:.40*an_,wirbel:.7*an_,sw:0,saft:{a:[5.5,1.9,.9],trueb:2.4+16*an_,tr:[.62,.74,.80]}});zeig(spur([[0,21],[.2,21],[.95,17],[1,17]],p));
   bl.setze((i,q)=>{if(q[3]>an_*1.1)return null;const Z=.42+q[0]*.40,t=(W.t/Z+q[1])%1,w=q[2]*6.3+Math.floor(W.t/Z+q[1])*2.4,r=.004+.009*Math.sqrt(q[0])*k+t*.022*q[2];return[Math.sin(w+t*2)*r,.012+t*(pe-.013),.004+Math.cos(w+t*2)*r,(.0007+.0013*q[1])*(.7+.6*t)]});
   sch.setze((i,q)=>{if(q[3]>an_*1.05)return null;const t=(W.t*(.9+q[0])+q[1])%1,rand=i%3,w=q[2]*6.3,r=rand?.0495-.007*q[0]*q[0]:.046*Math.sqrt(q[0]);return[Math.sin(w)*r,pe+.0003,Math.cos(w)*r,(.0009+.0017*q[1])*Math.sin(t*PI)]});
   sp.setze(i=>{if(an_<.15)return null;const Z=.38,u=W.t/Z+i*.383,n=Math.floor(u),t=(u-n)*Z,w=n*2.4+i*1.7,v=.62+.30*((i*7+n*3)%5)/5,r=.036*((i*13+n*5)%7)/7,h=v*t-4.905*t*t;return h<0?null:[Math.sin(w)*(r+t*.03),pe+h,Math.cos(w)*(r+t*.03),.0007+((i+n)%3)*.0003]})})
 },
 // Eisen-Handwaermer: Packung auf, Luft kommt daran, es wird warm
 handwaermer(){
  const A=new Aufbau([-.185,.185,0,.135],[.06,.62]),kissen=(b,t,h,n,fal,saat)=>{const g=new T.PlaneGeometry(b,t,40,28);g.rotateX(-PI/2);const q=g.attributes.position,r=zufall(saat),w=[...Array(6)].map(()=>r()*6.3);for(let i=0;i<q.count;i++){const u=q.getX(i)/b*2,v=q.getZ(i)/t*2,k=Math.max(0,(1-Math.abs(u)**n)*(1-Math.abs(v)**n))**.55;q.setY(i,h*k+fal*k*(Math.sin(u*7+v*4+w[0])*.5+Math.sin(u*3-v*9+w[1])*.4+Math.sin(u*13+w[2])*Math.sin(v*11+w[3])*.35)+.0012)}g.computeVertexNormals();return g};
  const druck=(name,male,rau,met)=>einmal(name,()=>{const c=document.createElement('canvas');c.width=768;c.height=512;const x=c.getContext('2d');male(x);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=6;const m=new T.MeshStandardNodeMaterial({roughness:rau,metalness:met,side:T.DoubleSide});m.colorNode=texture(t).rgb.mul(.60);return m});
  const flammeZeichen=(x,X,Y,s,f)=>{x.save();x.translate(X,Y);x.scale(s,s);x.fillStyle=f;x.beginPath();x.moveTo(0,-50);x.bezierCurveTo(38,-12,34,42,0,46);x.bezierCurveTo(-34,42,-34,8,-14,-12);x.bezierCurveTo(-10,2,-2,2,0,-50);x.fill();x.restore()};
  const pad=new T.Mesh(kissen(.104,.072,.0088,6,.0012,3),druck('kissen',x=>{x.fillStyle='#ece8dd';x.fillRect(0,0,768,512);for(let i=0;i<16000;i++){x.fillStyle=`rgba(${i%2?'255,255,255':'160,150,130'},.10)`;x.fillRect(Math.random()*768,Math.random()*512,5*Math.random(),1.2)}flammeZeichen(x,384,190,1.5,'#d9602e');x.fillStyle='#4b4640';x.textAlign='center';x.font=`700 62px ${SCHRIFT}`;x.fillText('HANDWÄRMER',384,350);x.font=`500 34px ${SCHRIFT}`;x.fillText('mit Eisenpulver',384,404)},.95,0));
  const folie=new T.Mesh(kissen(.128,.092,.0112,9,.0022,9),druck('folie',x=>{const g=x.createLinearGradient(0,0,768,512);g.addColorStop(0,'#23688f');g.addColorStop(1,'#123d63');x.fillStyle=g;x.fillRect(0,0,768,512);x.fillStyle='#dfe7ea';for(const X of [0,722])for(let y=0;y<512;y+=16)x.fillRect(X,y,46,8);flammeZeichen(x,384,170,1.7,'#ffb25a');x.fillStyle='#fff';x.textAlign='center';x.font=`800 74px ${SCHRIFT}`;x.fillText('HANDWÄRMER',384,340);x.font=`600 34px ${SCHRIFT}`;x.fillText('luftdicht verpackt',384,396)},.30,.55));
  for(const m of [pad,folie])m.castShadow=m.receiveShadow=true;A.dazu(pad,folie);const f=schaelchen(A,.122,.056,.50,{stoffe:[[[.075,.090,.120],.8],[[.20,.23,.28],.2]],vor:[.0040,1,.6,.8],saat:6});f.setze(.030,{hu:.22,kl:.05});
  const zeig=thermometer(A,-.128,-.052,[V(-.070,.020,.006),V(-.040,.0125,.010)],.24);
  // Waermebildkamera: zeigt das Kissen in den Farben seiner Temperatur
  const b=new Bau();b.kiste(.104,.078,.014,V(0,0,-.008),LACK,.4,.2);b.kiste(.030,.010,.010,V(0,.044,-.008),[.52,.20,.03],.4,0);b.stab(V(0,-.038,-.008),V(0,-.070,-.030),.0045,LACK,.4,.3);b.stab(V(0,-.038,-.008),V(0,-.074,.006),.0045,LACK,.4,.3);const K=new T.Group();K.add(b.netz());const {w,sm}=einmal('waermebild',()=>{const w=uniform(0),sm=new T.MeshBasicNodeMaterial({fog:false});sm.colorNode=Fn(()=>{const q=uv().sub(.5).mul(vec2(1.36,1)).toVar(),r=length(max(abs(q).sub(vec2(.36,.22)),0)).sub(.06),n=S.r.sample(uv().mul(.8)).r,k=smoothstep(.10,-.07,r).mul(w).mul(mix(.80,1.12,n)).toVar(),t=k.add(n.mul(.10)).add(.05).clamp(0,1).toVar();const c=mix(vec3(.015,.012,.16),vec3(.36,.02,.42),smoothstep(0,.35,t)).toVar();c.assign(mix(c,vec3(1.0,.16,.03),smoothstep(.28,.62,t)));c.assign(mix(c,vec3(1.5,.92,.10),smoothstep(.58,.88,t)));c.assign(mix(c,vec3(1.8,1.7,1.1),smoothstep(.9,1.05,t)));return vec4(c.mul(1.15),1)})();return{w,sm}});
  const sc=new T.Mesh(new T.PlaneGeometry(.092,.066),sm);sc.position.z=.0002;K.add(sc);K.position.set(.118,.078,-.082);K.rotation.set(-.32,-.28,0,'YXZ');A.dazu(K);A.teile=[['Eisenpulver aus dem Pad',[.122,.012,.100]],['Wärmebild',[.118,.128,-.082]],['Thermometer',[-.128,.075,-.052]]];A.klang=[['rieseln',.10,.20]];
  return A.fertig(p=>{const o=sanft(.10,.26,p),z=spur([[0,21],[.12,21],[1,49]],p);folie.position.set(-.105*o,.004+.045*Math.sin(o*PI),.088*o);folie.rotation.set(.25*Math.sin(o*PI),.55*o,-.35*Math.sin(o*PI));folie.scale.y=1-.62*sanft(.2,.3,p);pad.visible=p>.11;zeig(z);w.value=(z-21)/28;const q=sanft(.16,.95,p),g=[.0040+.0035*q,1,.6*(1-q),.8+.15*q];f.setze(.030,{hu:.22+.1*q,kl:.05+.16*q});masseSetzen(f.m,{stoffe:[[misch([.075,.090,.120],[.200,.055,.016],q),.55],[misch([.10,.115,.145],[.12,.034,.012],q),.30],[misch([.20,.23,.28],[.28,.095,.028],q),.15]],vor:g})})
 },
 // Leuchtstab: knicken, dann leuchtet er und bleibt kalt
 leuchtstab(){
  const A=new Aufbau([-.125,.125,0,.120],[.08,.36]),{b}=A,LG=.170,n=48,s=14,g=new T.BufferGeometry(),P=new Float32Array((n+1)*(s+1)*3),N=new Float32Array(P.length),X=new Float32Array((n+1)*(s+1)),I=[];for(let i=0;i<n;i++)for(let j=0;j<s;j++){const a=i*(s+1)+j,c=a+s+1;I.push(a,a+1,c,a+1,c+1,c)}for(let i=0;i<=n;i++)for(let j=0;j<=s;j++)X[i*(s+1)+j]=i/n*2-1;g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,3));g.setAttribute('lage',new T.BufferAttribute(X,1));g.setIndex(I);
  const {hell,lauf,m}=einmal('leuchtstab',()=>{const hell=uniform(0),lauf=uniform(0),m=new T.MeshStandardNodeMaterial({roughness:.22}),la=varying(attribute('lage','float'),'vLage2'),c=abs(dot(normalize(normalWorldGeometry),normalize(cameraPosition.sub(positionWorld)))),fl=S.r.sample(vec2(la.mul(.6).add(U.zeit.mul(.05)),U.zeit.mul(.03))).r,on=smoothstep(lauf.add(.05),lauf.sub(.25),abs(la).add(fl.sub(.5).mul(.3)));m.colorNode=mix(vec3(.34,.44,.26),vec3(.10,.34,.06),on);m.emissiveNode=vec3(.10,1,.075).mul(pow(c,.8).mul(.75).add(.35)).mul(on).mul(hell).mul(mix(.85,1.2,fl));return{hell,lauf,m}});
  const M_=new T.Mesh(g,m);M_.castShadow=true;M_.frustumCulled=false;const kap=new Bau();kap.dreh([[0,-.004],[.0070,-.004],[.0086,-.001],[.0086,.010],[.0076,.0115],[0,.0115]],V(0,0,0),[.60,.62,.60],.35,0);kap.ring(.0060,.0013,V(0,-.0085,0),[.60,.62,.60],.35,0,[0,0,0]);const k1=kap.netz(),kb=new Bau();kb.dreh([[0,-.003],[.0050,-.003],[.0080,0],[.0082,.006],[.0076,.008],[0,.008]],V(0,0,0),[.60,.62,.60],.35,0);const k2=kb.netz();
  // zwei Holzauflagen
  for(const x of [-.062,.062]){b.kiste(.016,.016,.046,V(x,.008,0),HOLZ,.7,0);b.kiste(.016,.010,.008,V(x,.020,.019),HOLZ,.7,0);b.kiste(.016,.010,.008,V(x,.020,-.019),HOLZ,.7,0)}
  const zeig=thermometer(A,-.060,-.085,[V(.030,.062,-.022),V(.022,.030,-.004)],.10),gm=new Glimmer(3);A.dazu(M_,k1,k2,gm);A.teile=[['Leuchtstab',[.03,.034,0]],['Thermometer',[-.060,.075,-.085]]];A.klang=[['knacken',.14,.17]];const a=V(0,0,0),t=V(0,0,0);
  return A.fertig(p=>{const kn=an(.05,.24,p,.09)*.36+.045*sanft(.14,.2,p),zit=p>.13&&p<.17?Math.sin(W.t*60)*.0006:0,ort=u=>{const x=u*LG/2,e=.012;return V(x,.0235+.0085+kn*(LG/2*.72-Math.sqrt(x*x+e*e))*.9+zit,0)};
   for(let i=0;i<=n;i++){const u=i/n*2-1;a.copy(ort(u));t.subVectors(ort(u+.01),ort(u-.01)).normalize();for(let j=0;j<=s;j++){const w=j/s*PI*2,co=Math.cos(w),si=Math.sin(w),q=(i*(s+1)+j)*3,nx=-t.y*co,ny=t.x*co,R=.0074;P[q]=a.x+nx*R;P[q+1]=a.y+ny*R;P[q+2]=si*R;N[q]=nx;N[q+1]=ny;N[q+2]=si}}g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true;
   for(const [k,u] of [[k1,-1],[k2,1]]){const o=ort(u);t.subVectors(ort(u*.99),o).normalize();k.position.copy(o);k.quaternion.setFromUnitVectors(_o,t)}
   lauf.value=lin(.15,.34,p)*1.5;const h=sanft(.15,.36,p);hell.value=h*2.3;A.innen=1-.84*sanft(.16,.40,p);A.tag=1-.5*sanft(.16,.4,p);if(h>.01)A.licht(0,.075,.03,[.20,1,.16],h*.085);gm.setze(i=>h>.02?[A.welt((i-1)*.05,.032,0),.17,[.020*h,.20*h,.016*h],1]:null);zeig(21)})
 },
 // Stromkreis: Flachbatterie, Schalter, Lampe
 batterie(){
  const A=new Aufbau([-.180,.170,0,.150],[.10,.42]),{b}=A,x=-.125;
  // 4,5-Volt-Flachbatterie
  b.kiste(.064,.060,.022,V(x,.030,-.01),[.022,.11,.42],.34,0);b.kiste(.0645,.010,.0225,V(x,.056,-.01),[.70,.50,.10],.35,.2);b.kiste(.060,.004,.019,V(x,.062,-.01),SCHWARZ,.6,0);const e=bildflaeche('batterie',.052,.034,416,272,(c,w,h)=>{c.fillStyle='#0f4694';c.fillRect(0,0,w,h);c.fillStyle='#ffd25a';c.beginPath();c.moveTo(118,20);c.lineTo(44,150);c.lineTo(98,150);c.lineTo(72,252);c.lineTo(166,112);c.lineTo(108,112);c.lineTo(140,20);c.closePath();c.fill();c.fillStyle='#fff';c.font=`800 104px ${SCHRIFT}`;c.fillText('4,5 V',176,132,226);c.font=`600 44px ${SCHRIFT}`;c.fillText('Batterie',180,204)});e.position.set(x,.030,.0012);A.dazu(e);
  b.kiste(.0060,.020,.0006,V(x-.018,.073,-.010),MESSING,.22,1,[0,0,.10]);b.kiste(.0060,.028,.0006,V(x+.016,.077,-.010),MESSING,.22,1,[0,0,-.12]);
  // Messerschalter
  const sx=.0,sz=.055;b.kiste(.078,.010,.034,V(sx,.005,sz),HOLZ,.6,0);b.kiste(.006,.020,.014,V(sx-.026,.020,sz),KUPFER,.25,1);for(const s of [-1,1])b.kiste(.006,.018,.003,V(sx+.026,.019,sz+s*.004),KUPFER,.25,1);const mb=new Bau();mb.kiste(.060,.008,.0032,V(.027,0,0),KUPFER,.22,1);mb.stab(V(.056,0,0),V(.082,0,0),.0060,SCHWARZ,.3,0,.0048);const M_=mb.netz();M_.position.set(sx-.026,.026,sz);A.dazu(M_);
  // Lampe in Fassung
  const lx=.125,lz=-.01;b.dreh([[0,0],[.030,0],[.032,.004],[.030,.012],[.013,.016],[.0115,.020],[.0115,.036],[0,.036]],V(lx,0,lz),[.27,.26,.235],.35,0);for(let i=0;i<4;i++)b.ring(.0098,.0013,V(lx,.0385+i*.0031,lz),MESSING,.25,1);b.dreh([[0,.036],[.0092,.036],[.0096,.050],[.0088,.053],[0,.053]],V(lx,0,lz),MESSING,.28,1);A.gl.dreh([[.0088,.052],[.0092,.058],[.0135,.066],[.0168,.077],[.0168,.086],[.0130,.0965],[.0070,.1020],[0,.1034]],V(lx,0,lz));for(const s of [-1,1])b.stab(V(lx+s*.0022,.053,lz),V(lx+s*.0058,.080,lz),.00045,STAHL,.3,1);
  const {hz,fm}=einmal('faden',()=>{const hz=uniform(0),fm=new T.MeshStandardNodeMaterial({color:0x4a4a4e,metalness:.8,roughness:.4});fm.emissiveNode=mix(vec3(1,.10,.01),vec3(1,.62,.24),hz).mul(hz.mul(hz)).mul(26);return{hz,fm}});const we=[];for(let i=0;i<=60;i++){const t=i/60;we.push(V(lx-.0058+t*.0116,.080+Math.sin(t*PI)*.0040+Math.sin(t*PI*16)*.0009,lz+Math.cos(t*PI*16)*.0009))}const fd=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(we),120,.00042,5),fm);A.dazu(fd);
  // Kabel mit Krokodilklemmen
  const ROT=[.42,.025,.018],BLAU=[.020,.075,.30],klemme=(p,d,f)=>{b.stab(p,p.clone().addScaledVector(d,.018),.0024,f,.45,0,.0046);b.stab(p.clone().addScaledVector(d,-.007),p,.0014,STAHL,.25,1,.0024)};klemme(V(x-.0195,.079,-.010),V(-.30,.85,-.20).normalize(),BLAU);klemme(V(x+.0185,.088,-.010),V(.35,.85,.20).normalize(),ROT);
  b.rohr([V(x+.0250,.103,-.006),V(x+.045,.118,.004),V(x+.072,.050,.045),V(-.052,.0045,.068),V(sx-.040,.012,sz+.002),V(sx-.029,.017,sz)],.0017,ROT,.5,0,46);b.rohr([V(sx+.030,.016,sz),V(sx+.046,.008,sz),V(sx+.075,.0032,.048),V(lx-.02,.0032,.044),V(lx-.006,.010,.026),V(lx-.004,.017,.006)],.0017,ROT,.5,0,46);b.rohr([V(x-.025,.095,-.014),V(x-.036,.108,-.022),V(x-.044,.040,-.060),V(x+.01,.0032,-.080),V(-.02,.0032,-.092),V(.07,.0032,-.080),V(lx-.012,.008,-.050),V(lx+.002,.017,-.024)],.0017,BLAU,.5,0,60);
  const gm=new Glimmer(14);A.dazu(gm);A.teile=[['Batterie',[x-.032,.035,-.01]],['Schalter',[sx,.030,sz]],['Lampe',[lx+.017,.082,lz]]];A.klang=[['schalter',.19,.22]];
  return A.fertig(p=>{const zu=weich(lin(.10,.20,p)),h=sanft(.20,.27,p);M_.rotation.z=.95*(1-zu)+(p>.2&&p<.24?Math.sin(W.t*70)*.008:0);hz.value=h;A.innen=1-.42*h;if(h>.01)A.licht(lx,.098,lz+.03,[1,.66,.32],h*.24);const o=A.welt(lx,.083,lz);gm.setze((i,q)=>{if(i===0)return h>.01?[o,.34,[.62*h,.36*h,.13*h],1]:null;if(i===1)return h>.01?[o,.05,[4.2*h,2.7*h,1.2*h],1]:null;const t=lin(.195,.225,p)*2.2-q[0]*.9;if(t<0||t>1||p>.25)return null;const a=q[1]*6.3;return[A.welt(sx+.026+Math.cos(a)*.022*t,.030+Math.sin(a)*.016*t-.012*t*t,sz+q[2]*.012*t),.0040*(1-t*.6),[5,6,9],0]})})
 },
 // Eisenwolle in Salzwasser, vier Tage im Zeitraffer
 rost(){
  const A=new Aufbau([-.175,.085,0,.165],[.10,.30],[-.165,.075,0,.125]),B=A.gef('becher',0),w=stahlwolle(),zeig=thermometer(A,-.118,.040,[V(-.030,.165,.026),V(-.043,.030,.018)],.26),k=new Koerner(90,[[.26,.075,.018],[.17,.045,.013]]);w.position.y=.0335;A.dazu(w,k);const r=zufall(19),ort=[...Array(90)].map(()=>[r()*6.3,Math.sqrt(r())*.044,r(),r()]);
  A.teile=[['Eisenwolle',[.042,.045,.01]],['Salzwasser',[.054,.018,.01]]];
  return A.fertig(p=>{const q=lin(.04,1,p),t=p*4,hell=p>=1||p<=0?1:.5+.5*Math.cos((t-Math.floor(t))*PI*2);w.userData.rost=q;A.tag=.05+.95*hell;A.innen=.58+.42*hell;const s=sanft(.2,1,p);B.setze({wasser:2.2,saft:{a:[4.5+2*s,2.1+17*s,1.0+34*s],trueb:2.2+15*s,tr:misch([.36,.62,.80],[.50,.20,.055],s)}});zeig(21+p);k.setze(i=>{const [a,R,z,g]=ort[i],u=lin(.25+z*.6,.40+z*.6,p);return u<=0?null:[Math.sin(a)*R,.0068+(.022)*(1-u)**2,Math.cos(a)*R,.0009+g*.0012]})})
 },
 // Wasser zum Sieden bringen
 wasserkocht(){
  const A=new Aufbau([-.16,.18,0,.47],[.10,.14],[-.095,.175,.10,.43]),{b}=A;dreifuss(b,0,.198,.070,.098);drahtplatte(A,0);const feuer=brenner(A,0),B=A.gef('becher',0,.2036),zeig=thermometer(A,.125,-.045,[V(-.030,.405,.004),V(-.037,.238,.004)],-.10,.265),d=new Dampf(34),bl=new Blasen(130);A.dazu(d,bl);stativ(b,.125,-.07,.44);b.kiste(.018,.024,.018,V(.125,.405,-.07),LACK,.38,.5);b.stab(V(.125,.405,-.07),V(-.026,.405,.002),.0030,STAHL,.22,1);
  A.teile=[['Wasser',[-.054,.250,.01]],['Brenner',[-.012,.09,.01]]];A.klang=[['zuenden',.04,.07],['flamme',.05,1],['kochen',.42,1]];
  return A.fertig(p=>{feuer(sanft(.05,.085,p));const ko=sanft(.44,.62,p),v=sanft(.18,.42,p),h=.2036+.0725-.006*lin(.6,1,p);B.setze({wasser:3.6-.3*lin(.6,1,p),kocht:.12*v+.88*ko,wirbel:.2*v+.8*ko});zeig(spur([[0,20],[.55,100],[1,100]],p));d.setze(w=>A.welt((w[0]-.5)*.08,h+.03,(w[3]-.5)*.08),ko*.95+.12*v,.26,1.05);
   bl.setze((i,q)=>{const gr=i<60?v*.9*(1-ko*.4):ko;if(q[3]>gr)return null;if(i<60&&ko<.5){const w=q[2]*6.3,R=.046*Math.sqrt(q[0]);return[Math.sin(w)*R,.2095,Math.cos(w)*R,.0006+.0010*v*q[1]]}const Z=.30+q[0]*.28,t=(W.t/Z+q[1])%1,w=q[2]*6.3+Math.floor(W.t/Z+q[1])*2.4,R=.040*Math.sqrt(q[0]);return[Math.sin(w+t)*R,.2095+t*(h-.2105),Math.cos(w+t)*R,(.0012+.0030*q[1])*(.55+.75*t)]})})
 },
 mag0(){return magnet(true)},mag1(){return magnet(false)},
};
// Magnet-Test: vorher springt das Eisen an den Magneten, nachher bleibt alles liegen
function magnet(zieht){
 const A=new Aufbau([-.15,.15,0,.225],[.12,.36]),M_=new T.Group(),b=new Bau(),f=new T.Shape();f.moveTo(-.043,-.034);f.lineTo(-.043,0);f.absarc(0,0,.043,PI,0,true);f.lineTo(.043,-.034);f.lineTo(.023,-.034);f.lineTo(.023,0);f.absarc(0,0,.023,0,PI,false);f.lineTo(-.023,-.034);f.closePath();
 const u=new T.ExtrudeGeometry(f,{depth:.018,bevelEnabled:true,bevelSize:.0012,bevelThickness:.0012,bevelSegments:2,curveSegments:20});u.translate(0,0,-.009);b.add(u,[.52,.022,.018],.26,.1);for(const s of [-1,1])b.kiste(.0205,.018,.0205,V(s*.033,-.0440,0),STAHL,.20,1);M_.add(b.netz());A.dazu(M_);
 const l=schaelchen(A,0,0,.86,zieht?{stoffe:[[FARBE.eisen,.66],[FARBE.schwefel,.34]],vor:[.0030,1,.35,.85]}:{stoffe:[[[.022,.021,.023],1]],vor:[.0105,1,.3,.7]});l.setze(.0145,{hu:zieht?.10:.13,kl:zieht?.02:.11});
 const bart=[-1,1].map(s=>{const g=new T.IcosahedronGeometry(1,5),q=g.attributes.position,v=V(0,0,0);for(let i=0;i<q.count;i++){v.fromBufferAttribute(q,i);const k=1+.16*Math.sin(v.x*7+s)*Math.sin(v.z*6+2)+.12*Math.sin(v.x*15+v.z*13+s*2);q.setXYZ(i,v.x*k,v.y*(v.y<0?k*1.15:.8),v.z*k)}g.computeVertexNormals();const x=new T.Mesh(g,korn());x.userData={k1:new T.Vector4(...FARBE.eisen,1),k2:new T.Vector4(...FARBE.eisen,1),k3:new T.Vector4(...FARBE.eisen,1),kg:new T.Vector4(.09,0,1,0)};x.castShadow=true;x.position.set(s*.033,-.0535,0);M_.add(x);return x});
 const n=360,kl=new Koerner(n,[FARBE.eisen]),rn=zufall(77),k=[...Array(n)].map(()=>({t:.24+.30*rn(),s:rn()<.5?-1:1,a:rn(),b:rn(),c:rn(),x:rn(),z:rn(),l:rn()}));A.dazu(kl);const yG=.0185,K_=[[0,.0,.165,0],[.22,0,yG+.014,0],[.40,.018,yG+.012,.012],[.55,-.016,yG+.012,-.010],[.62,0,yG+.013,0],[.88,0,.118,.0],[1,0,.118,0]],ort=p=>{let i=1;while(i<K_.length-1&&p>K_[i][0])i++;const a=K_[i-1],c=K_[i],t=weich(lin(a[0],c[0],p));return[1,2,3].map(j=>a[j]+(c[j]-a[j])*t)};
 A.teile=[];A.klang=zieht?[['klicken',.25,.56]]:[];
 return A.fertig(p=>{const [mx,my,mz]=ort(p),ab=zieht?sanft(.24,.58,p):0,ba=Math.cbrt(ab);M_.position.set(mx,my+.053,mz);M_.rotation.y=.30+.14*Math.sin(p*7);for(const x of bart){x.visible=ba>.03;x.scale.set(.0165*ba,.0170*ba,.0155*ba)}
  if(zieht)masseSetzen(l.m,{stoffe:[[FARBE.eisen,.66-.62*ab],[FARBE.schwefel,.34+.62*ab]]});if(zieht)l.setze(.0145-.0035*ab,{hu:.10,kl:.02+.05*ab});
  const c=Math.cos(M_.rotation.y),s=Math.sin(M_.rotation.y);kl.setze(i=>{const q=k[i];if(!zieht||p<q.t)return null;const wi=q.a*PI*2,wr=.010+.012*q.b,ax=q.s*.033+Math.sin(wi)*wr,az=Math.cos(wi)*wr,ay=-.0530-q.c*.026*(1.15-wr*22),X=mx+ax*c+az*s,Y=my+.053+ay,Z=mz-ax*s+az*c,g=.0012+q.l*.0006,t=lin(q.t,q.t+.05,p),e=t*t,[sx,,sz]=ort(q.t),px=sx+(q.x-.5)*.05+q.s*.030,pz=sz+(q.z-.5)*.06;return t<1?[px+(X-px)*e,yG+(Y-yG)*e,pz+(Z-pz)*e,g,1]:[X,Y,Z,g,1]})})
}
export const aufbau=n=>GERAETE[n]();
// Kamera so stellen, dass der Rahmen [x0,x1,y0,y1] genau in den freien Bildteil passt. frei = [links,rechts,oben,unten] als Anteil des Bildes (0…1)
export function einrahmen([x0,x1,y0,y1],[gier,nick],fov,aspekt,frei=[0,1,0,1]){
 const z=V((x0+x1)/2,(y0+y1)/2,0),t=Math.tan(fov*PI/360),fb=(frei[1]-frei[0]),fh=(frei[3]-frei[2]),d=Math.max((x1-x0)/2/(t*aspekt*fb),(y1-y0)/2/(t*fh)*1.02)+.10,p=V(Math.sin(gier)*Math.cos(nick),Math.sin(nick),Math.cos(gier)*Math.cos(nick)).multiplyScalar(d).add(z);
 const mx=(frei[0]+frei[1])-1,my=1-(frei[2]+frei[3]);return{p,z,d,dreh:[Math.atan(mx*t*aspekt),-Math.atan(my*t)]};
}
