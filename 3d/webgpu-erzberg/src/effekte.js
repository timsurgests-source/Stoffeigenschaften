// Lebendige Kleinigkeiten: Flammen und Funkenflug, Rauch und Dampf, gluehende Spritzer, Dohlen, Fledermaeuse, fallende Birkenblaetter, Schmetterlinge, schwebender Staub, Goldfunken, Futter, Feuerwerk
import * as T from 'three/webgpu';
import {Fn,exp as exp_,vec2,vec3,vec4,float,attribute,varying,positionLocal,positionPrevious,positionView,positionWorld,normalLocal,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,screenUV,mix,max,min,abs,sin,cos,fract,floor,smoothstep,pow,length,dot,cross,normalize,clamp,hash,instanceIndex,step,select,uniform,uniformArray,mod,int} from 'three/tsl';
import {W,U,zufall,funkeln} from './welt.js';
import {S} from './schichten.js';
import {TZ,tiefeZu} from './wasser.js';
import {G} from './gelaende.js';
import {himmelGrob,nebelFarbe,nebelMenge} from './himmel.js';
import {stadt} from './stadt.js';
export const effekte={nacht:uniform(0),spritzer:(...a)=>spritzer(...a),puff:(...a)=>puff(...a),knall:(...a)=>knall(...a)};   // die drei Rufe stehen auch hier, zum Ausprobieren in den Pruefungen
const tafel=n=>{const q=new T.InstancedBufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));q.setIndex([0,1,2,0,2,3]);q.instanceCount=n;return q};
const inst=(g,n,a,w)=>g.setAttribute(n,new T.InstancedBufferAttribute(new Float32Array(a),w));
// Tafel, die zur Kamera schaut: Mitte in Welt-, Ecken in Kamera-Koordinaten
const zurKamera=(mitte,ecke)=>{const c=cameraViewMatrix.mul(vec4(mitte,1)).toVar();c.xy.addAssign(ecke);return c};
// Bild einer Rauchwolke: u = Ort auf der Tafel, a = (Alter 0..1, Art, Zufall, Zufall), p = Ort, t = Tiefe. Art 0 = Holzrauch, 1 = Wasserdampf, 2 = Staub und Gichtgas (braun)
const wolke=(vU,vA,vP,vT)=>Fn(()=>{
  const l=vA.x,u=vU,d=dot(u,u),sp=vec2(vA.z,vA.w).mul(3),n1=S.r.sample(u.mul(.17).add(sp).add(vec2(0,l.mul(.20)))),n2=S.r.sample(u.mul(.46).add(sp.mul(1.7)).sub(vec2(0,l.mul(.42)))),nn=n1.r.mul(.5).add(n1.b.mul(.25)).add(n2.g.mul(.25)).toVar(),form=smoothstep(.62,-.25,d.mul(.92).add(nn.sub(.5).mul(2.3)));
  const weich=clamp(vT.sub(tiefeZu(TZ.sample(screenUV).level(0).r)).div(.9),0,1),al=form.mul(smoothstep(1,.55,d)).mul(smoothstep(0,.10,l)).mul(pow(float(1).sub(l),1.35)).mul(mix(.20,.34,vA.y.min(1))).mul(weich);
  const V=normalize(vP.sub(cameraPosition)),gegen=pow(max(dot(V,U.sonne),0),4),li=U.sonneFarbe.mul(u.y.mul(.07).add(nn.sub(.5).mul(.22)).add(.13).add(gegen.mul(.45))).add(himmelGrob(vec3(0,1,0)).mul(1.35)),glut=vec3(1,.30,.06).mul(U.schale).mul(float(26).div(dot(vP.sub(U.schaleOrt),vP.sub(U.schaleOrt)).add(14))),in_=vA.y.sub(1).max(0),far=mix(vec3(.34,.32,.31),vec3(.92,.93,.94),vA.y.min(1)).mul(mix(vec3(1),vec3(.44,.32,.25),in_));
  return vec4(mix(far.mul(li.add(glut)).mul(.62),nebelFarbe(V),nebelMenge(vP,cameraPosition)),al)})().toVar();
const rauchStoff=()=>new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false}),rauchFertig=(m,e)=>{m.colorNode=e.rgb;m.opacityNode=e.a;Object.assign(m,{blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.OneFactor,blendDstAlpha:T.OneFactor})};   // Deckkraft zaehlt nach oben: Merkmal fuer die Glaettung
function rauch(szene){
 const Q=[],r=zufall(3),inf=stadt.info,an=(p,art,s,n=art?16:11)=>{for(let i=0;i<n;i++)Q.push(p[0],p[1],p[2],s,(i+r()*.6)/n,art,r(),r())},[ox,oy,oz]=inf.gicht;
 inf.schlote.forEach((p,i)=>{if(p[3]>.9)an(p,1,p[3]);else if(i%2===0)an(p,0,p[3])});                       // Schornsteine: grosse dampfen, jeder zweite kleine raucht
 for(const [x,y,z,s] of [[ox,oy+1,oz,1.7],[103,21,18,2.4],[104,18,1,2.0],[70,23.5,-4,1.5],[74,23.5,-4,1.3],[96,27,-13,1.4]])an([x,y,z],1,s,14);   // Dampf und Kuehlwasser ueber der Huette: davor steht morgens die tiefe Sonne
 const n=Q.length/8,g=tafel(n),a=[],b=[];for(let i=0;i<n;i++){a.push(...Q.slice(i*8,i*8+4));b.push(...Q.slice(i*8+4,i*8+8))}inst(g,'quelle',a,4);inst(g,'art',b,4);
 const m=rauchStoff(),q=attribute('quelle','vec4'),k=attribute('art','vec4'),vU=varying(vec2(0),'vRauchU'),vA=varying(vec4(0),'vRauchA'),vP=varying(vec3(0),'vRauchP'),vT=varying(float(0),'vRauchT');
 m.vertexNode=Fn(()=>{
  const kd=k.y.min(1),dauer=mix(9,13,kd),l=fract(U.zeit.div(dauer).add(k.x)).toVar(),w=U.wind.xz,h=l.mul(mix(4.2,8.5,kd)).mul(float(1).sub(l.mul(.35))),zug=l.mul(l).mul(mix(6.5,8,kd)).add(l),wb=vec2(sin(l.mul(7).add(k.z.mul(40)).add(U.zeit.mul(.6))),cos(l.mul(6).add(k.w.mul(40)).add(U.zeit.mul(.5)))).mul(l.mul(.75));
  const c=vec3(q.x.add(w.x.mul(zug)).add(wb.x),q.y.add(h),q.z.add(w.y.mul(zug)).add(wb.y)).toVar(),gr=mix(.26,1.95,pow(l,.75)).mul(mix(1,1.7,kd)).mul(q.w.mul(.5).add(.6)),wi=k.z.mul(6.28).add(l.mul(k.w.sub(.5)).mul(2.6)),co=cos(wi),si=sin(wi),e=positionLocal.xy,ec=vec2(e.x.mul(co).sub(e.y.mul(si)),e.x.mul(si).add(e.y.mul(co))).mul(gr),v=zurKamera(c,ec).toVar();
  vU.assign(positionLocal.xy);vA.assign(vec4(l,k.y,k.z,k.w));vP.assign(c);vT.assign(v.z);return cameraProjectionMatrix.mul(v)})();
 rauchFertig(m,wolke(vU,vA,vP,vT));const me=new T.Mesh(g,m);me.name='Rauch';me.frustumCulled=false;me.renderOrder=26;szene.add(me);effekte.rauch=me;
}
// Einzelne Wolken auf Zuruf: puff(Ort, s = Groesse, art 1 = Dampf, 2 = Rauch der Huette, 3 = Staub (sinkt), d = Dauer in s): Lok, Pfiff, Kippen, Abstich
const PN=44,pw={o:uniformArray([...Array(PN)].map(()=>new T.Vector4(0,-500,0,-99)),'vec4'),a:uniformArray([...Array(PN)].map(()=>new T.Vector4(1,1,0,1)),'vec4'),nr:0,an:-99};
export function puff(p,{s=1,art=1,d=5}={}){if(!pw.mesh)return;const i=pw.nr++%PN;pw.o.array[i].set(p.x,p.y,p.z,W.t);pw.a.array[i].set(s,art,Math.random(),d);pw.mesh.visible=true;pw.an=Math.max(pw.an,W.t+d)}
function puffBau(szene){
 const g=tafel(PN),m=rauchStoff(),vU=varying(vec2(0),'vPuffU'),vA=varying(vec4(0),'vPuffA'),vP=varying(vec3(0),'vPuffP'),vT=varying(float(0),'vPuffT');
 m.vertexNode=Fn(()=>{const i=instanceIndex.toInt(),o=pw.o.element(i).toVar(),a=pw.a.element(i).toVar(),staub=step(2.5,a.y),l=U.zeit.sub(o.w).div(a.w).toVar(),da=step(0,l).mul(step(l,1)),h=l.mul(mix(3.4,.9,staub)).mul(float(1).sub(l.mul(.4))).sub(staub.mul(l.mul(l)).mul(.8)).mul(a.x.mul(.5).add(.5)),zug=l.mul(l).mul(3.2).add(l.mul(.6)).mul(mix(1,.4,staub));
  const c=vec3(o.x.add(U.wind.x.mul(zug)),o.y.add(h),o.z.add(U.wind.z.mul(zug))).toVar(),gr=mix(.30,1.9,pow(l.clamp(0,1),.6)).mul(a.x).mul(da),wi=a.z.mul(6.28).add(l.mul(a.z.sub(.5)).mul(3)),co=cos(wi),si=sin(wi),e=positionLocal.xy,v=zurKamera(c,vec2(e.x.mul(co).sub(e.y.mul(si)),e.x.mul(si).add(e.y.mul(co))).mul(gr)).toVar();
  vU.assign(positionLocal.xy);vA.assign(vec4(l.clamp(0,1),a.y.min(2),a.z,fract(a.z.mul(17))));vP.assign(c);vT.assign(v.z);return cameraProjectionMatrix.mul(v)})();
 rauchFertig(m,wolke(vU,vA,vP,vT));const me=pw.mesh=new T.Mesh(g,m);me.name='Wolken';me.frustumCulled=false;me.renderOrder=26;me.visible=false;szene.add(me);W.takt.push(()=>{if(me.visible&&W.t>pw.an)me.visible=false});
}
// Gluehende Spritzer, die im Bogen fliegen: spritzer(Ort, weit = Schwung, n = Anteil, richt = zusaetzliche Richtung, farbe: ueber 1 = heller und dicker, dick = Breite der Funken, fuer nahe Kameras kleiner): Hammerschlag, Abstich, Thermit
const SE=9,SJ=46,sw={o:uniformArray([...Array(SE)].map(()=>new T.Vector4(0,-500,0,-99)),'vec4'),a:uniformArray([...Array(SE)].map(()=>new T.Vector4(0,0,0,1)),'vec4'),b:uniformArray([...Array(SE)].map(()=>new T.Vector4(1,.62,.20,1)),'vec4'),nr:0,an:-99,dick:uniform(1)};
export function spritzer(p,{weit=1,n=1,richt=[0,0,0],farbe=[1,.62,.20],dick=1}={}){if(!sw.mesh)return;sw.dick.value=dick;const i=sw.nr++%SE;sw.o.array[i].set(p.x,p.y,p.z,W.t);sw.a.array[i].set(...richt,weit);sw.b.array[i].set(...farbe,n);sw.mesh.visible=true;sw.an=W.t+2}
function spritzerBau(szene){
 const g=tafel(SE*SJ),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vSpU'),vF=varying(vec4(0),'vSpF');
 m.vertexNode=Fn(()=>{const i=instanceIndex.toInt().toVar(),e=i.div(SJ).toVar(),o=sw.o.element(e).toVar(),a=sw.a.element(e).toVar(),b=sw.b.element(e).toVar(),t=U.zeit.sub(o.w).toVar(),h1=hash(i.add(7).add(int(o.w.mul(31)))),h2=hash(i.add(913).add(int(o.w.mul(17)))),h3=hash(i.add(3301)),w=h1.mul(6.283),le=mix(.35,1.25,h3).mul(a.w.sqrt()).toVar(),l=t.div(le).toVar(),da=step(0,t).mul(step(l,1)).mul(step(h3,b.w));
  const v0=vec3(cos(w).mul(h2.sqrt()).mul(2.1),mix(1.2,4.2,h3),sin(w).mul(h2.sqrt()).mul(2.1)).mul(a.w).add(a.xyz).toVar(),ort=z=>o.xyz.add(v0.mul(z)).sub(vec3(0,z.mul(z).mul(4.3),0)),P=ort(t).toVar(),Q=ort(t.sub(.028)).toVar();
  const c=cameraViewMatrix.mul(vec4(P,1)).toVar(),c0=cameraViewMatrix.mul(vec4(Q,1)).toVar(),ri=normalize(c.xy.sub(c0.xy).add(1e-5)),qr=vec2(ri.y,ri.x.negate()),br=mix(.007,.016,h2).mul(max(b.x,1)).mul(sw.dick),lg=length(c.xy.sub(c0.xy)).mul(.5).add(br);c.xy.assign(c.xy.add(c0.xy).mul(.5).add(ri.mul(positionLocal.y).mul(lg)).add(qr.mul(positionLocal.x).mul(br)).mul(1));c.xy.assign(mix(c0.xy,c.xy,da));
  vU.assign(positionLocal.xy);vF.assign(vec4(mix(b.xyz,vec3(1,.92,.75),exp_(l.mul(-5))),smoothstep(1,.45,l).mul(da)));return cameraProjectionMatrix.mul(c)})();
 m.colorNode=Fn(()=>funkeln(vF.xyz.mul(pow(max(float(1).sub(length(vU)),0),.8)).mul(vF.w).mul(U.fensterHell.mul(2.6).add(1.8))))();
 const me=sw.mesh=new T.Mesh(g,m);me.name='Spritzer';me.frustumCulled=false;me.renderOrder=31;me.visible=false;szene.add(me);W.takt.push(()=>{if(me.visible&&W.t>sw.an)me.visible=false});
}
// Goldene Birkenblaetter taumeln durch die Luft: 70 Stueck in einem Feld um die Kamera
function laub(szene){
 const n=70,K=vec3(34,9,34),g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([0,0,-1,.62,.10,-.25,.50,.06,.45,0,0,1,-.50,.06,.45,-.62,.10,-.25],3));g.setIndex([0,1,5,1,2,5,2,4,5,2,3,4]);g.instanceCount=n;
 const m=new T.MeshStandardNodeMaterial({roughness:.7,metalness:0,side:T.DoubleSide}),vF=varying(vec3(0),'vLaubF');
 const lage=(zeit,merk)=>{const i=instanceIndex,h1=hash(i.add(3)),h2=hash(i.add(1201)),h3=hash(i.add(2417)),t=zeit.mul(mix(.62,1.05,h2)).add(h1.mul(60)).toVar(),y=t.mul(-1),wo=vec3(h1.mul(34).add(zeit.mul(U.wind.x).mul(.9)).add(sin(t.mul(1.9).add(h2.mul(9))).mul(.7)),h2.mul(9).add(y),h3.mul(34).add(zeit.mul(U.wind.z).mul(.9)).add(cos(t.mul(1.6).add(h1.mul(9))).mul(.7))),rel=mod(wo.sub(cameraPosition.mul(vec3(1,0,1))),K).toVar();
  const x=rel.x.sub(17).toVar(),z=rel.z.sub(17).toVar(),d=length(vec2(x,z)),xz=vec2(x,z).add(cameraPosition.xz).toVar(),bo=G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r,da=smoothstep(17,13,d).mul(smoothstep(.8,2.2,d)),gr=mix(.030,.050,h3).mul(da);
  const a=t.mul(mix(2.2,4.1,h3)).add(h1.mul(6)),b=t.mul(mix(1.3,2.9,h1)).add(h2.mul(6)),c=h3.mul(6.28).add(t.mul(.7)),q=positionLocal.mul(gr).toVar(),q1=vec3(q.x.mul(cos(a)).sub(q.y.mul(sin(a))),q.x.mul(sin(a)).add(q.y.mul(cos(a))),q.z),q2=vec3(q1.x,q1.y.mul(cos(b)).sub(q1.z.mul(sin(b))),q1.y.mul(sin(b)).add(q1.z.mul(cos(b)))),q3=vec3(q2.x.mul(cos(c)).sub(q2.z.mul(sin(c))),q2.y,q2.x.mul(sin(c)).add(q2.z.mul(cos(c))));
  if(merk){vF.assign(mix(vec3(.74,.44,.05),mix(vec3(.62,.24,.03),vec3(.80,.58,.10),h1),h2));normalLocal.assign(vec3(0,1,0))}return vec3(xz.x,bo.add(rel.y).add(.03),xz.y).add(q3)};
 m.positionNode=Fn(()=>{positionPrevious.assign(lage(U.zeit.sub(U.dt),false));return lage(U.zeit,true)})();m.colorNode=vF;m.emissiveNode=vF.mul(U.sonneFarbe).mul(.05);
 const me=new T.Mesh(g,m);me.name='Laub in der Luft';me.frustumCulled=false;szene.add(me);effekte.laub=me;
}
// Dohlen kreisen um den Foerderturm, den Hochofen und ueber der Halde
function dohlen(szene){
 // Koerper + Fluegel aus wenigen Dreiecken; x = Spannweite (-1..1), Schlag im Vertex-Shader
 const p=[],f=[],ix=[],t=(l,ff)=>{const o=p.length/3;l.forEach(v=>p.push(...v));f.push(...ff);for(let i=1;i<l.length-1;i++)ix.push(o,o+i,o+i+1)};
 const W_=[.030,.030,.036],G_=[.035,.035,.044],S_=[.018,.018,.022],O=[.05,.05,.05];
 for(const s of [-1,1]){t([[s*.05,.02,-.10],[s*.05,.02,.10],[s*.48,.02,.07],[s*.48,.02,-.13]],[...G_,...G_,...G_,...G_]);t([[s*.48,.02,-.13],[s*.48,.02,.07],[s*.86,.02,.08]],[...G_,...G_,...G_]);t([[s*.48,.02,-.13],[s*.86,.02,.08],[s*1.0,.02,.13]],[...G_,...S_,...S_])}
 const kp=[[0,.0,-.30],[.055,.0,-.16],[.075,-.01,.0],[.04,0,.18],[0,0,.24]];for(const s of [-1,1])for(let i=0;i<4;i++){const a=kp[i],b=kp[i+1];t([[s*a[0],a[1],a[2]],[s*b[0],b[1],b[2]],[0,.055,b[2]],[0,.055,a[2]]],[...W_,...W_,...W_,...W_]);t([[s*a[0],a[1],a[2]],[0,-.075,a[2]],[0,-.075,b[2]],[s*b[0],b[1],b[2]]],[...W_,...W_,...W_,...W_])}
 t([[-.012,0,-.29],[.012,0,-.29],[0,-.008,-.37]],[...O,...O,...O]);t([[-.03,.01,.22],[.03,.01,.22],[.075,.01,.36],[-.075,.01,.36]],[...W_,...W_,...W_,...W_]);
 const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('feder',new T.Float32BufferAttribute(f,3));g.setIndex(ix);
 const r=zufall(12),bahn=[],art=[],O_=[[15,-28,44,12],[8,-20,31,5],[86,-6,50,6],[-84,-30,33,5]];for(const [x,z,h,n] of O_)for(let i=0;i<n;i++){bahn.push(x+(r()-.5)*9,h+(r()-.3)*8,z+(r()-.5)*9,6+r()*15);art.push(r()*6.28,(r()<.35?-1:1)*(5+r()*2.6),r(),.55+r()*.18)}
 inst(g,'bahn',bahn,4);inst(g,'art',art,4);g.instanceCount=bahn.length/4;
 const m=new T.MeshStandardNodeMaterial({roughness:.8,metalness:0,side:T.DoubleSide}),b=attribute('bahn','vec4'),k=attribute('art','vec4');
 const lage=(t,n)=>{
  const w=k.x.add(t.mul(k.y).div(b.w)).toVar(),gl=smoothstep(-.35,.25,sin(t.mul(.62).add(k.z.mul(30)))),s=t.mul(14).add(k.x.mul(9)).toVar(),q=positionLocal.toVar(),sp=abs(q.x),hub=sin(s).mul(gl).mul(.55).add(.10),hub2=sin(s.sub(.9)).mul(gl).mul(.45).sub(.10);
  const y=min(sp,.48).mul(hub).add(max(sp.sub(.48),0).mul(hub.add(hub2)));q.y.addAssign(y.sub(sin(s).mul(gl).mul(.05)));q.mulAssign(k.w.mul(.80));
  const kipp=float(24).div(b.w).mul(.42).min(.75),vz=k.y.sign(),ck=cos(kipp),sk=sin(kipp).mul(vz),q1=vec3(q.x.mul(ck).sub(q.y.mul(sk)),q.x.mul(sk).add(q.y.mul(ck)),q.z);
  const fw=vec2(sin(w).negate(),cos(w)).mul(vz),re=vec2(fw.y,fw.x.negate()).negate(),c=vec3(b.x.add(cos(w).mul(b.w)),b.y.add(sin(t.mul(.37).add(k.x)).mul(1.4)),b.z.add(sin(w).mul(b.w)));
  if(n)normalLocal.assign(normalize(vec3(re.x.mul(sk.negate()),1,re.y.mul(sk.negate()))));return vec3(c.x.add(re.x.mul(q1.x)).sub(fw.x.mul(q1.z)),c.y.add(q1.y),c.z.add(re.y.mul(q1.x)).sub(fw.y.mul(q1.z)))};
 m.positionNode=Fn(()=>{positionPrevious.assign(lage(U.zeit.sub(U.dt),false));return lage(U.zeit,true)})();                 // Lage im vorigen Bild: sonst wischt die Kantenglaettung die Voegel weg
 const fa=varying(attribute('feder','vec3'),'vFeder');m.colorNode=fa.mul(.9);m.emissiveNode=fa.mul(U.sonneFarbe).mul(.035);
 const me=new T.Mesh(g,m);me.name='Dohlen';me.frustumCulled=false;szene.add(me);effekte.dohlen=me;W.takt.push(()=>{me.visible=W.zeit!=='nacht'});
}
// Offene Feuer: je Feuer drei gekreuzte Tafeln, die sich zur Kamera drehen; die Zungen entstehen aus ziehendem Rauschen. Gichtgasfackel auf dem Hochofen, Schmiedefeuer im Hammerwerk
function flammen(szene){
 const inf=stadt.info,Q=[],an=(p,b,h)=>{for(let j=0;j<3;j++)Q.push([p[0],p[1],p[2],b],[h,j,0,p[0]*3.7+p[2]*1.3+j*7.1])};an(inf.gas,.85,3.0);an(inf.hammer.esse,.34,.75);
 const n=Q.length/2,g=tafel(n);inst(g,'quelle',Q.filter((_,i)=>i%2===0).flat(),4);inst(g,'art',Q.filter((_,i)=>i%2).flat(),4);
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending,side:T.DoubleSide}),q=attribute('quelle','vec4'),k=attribute('art','vec4'),vU=varying(vec2(0),'vFlU'),vK=varying(vec4(0),'vFlK'),vT=varying(float(0),'vFlT');
 m.vertexNode=Fn(()=>{
  const st=float(1).toVar(),V=normalize(q.xz.sub(cameraPosition.xz)),a=k.y.sub(1).mul(.75),d=vec2(V.x.mul(cos(a)).sub(V.y.mul(sin(a))),V.x.mul(sin(a)).add(V.y.mul(cos(a)))),re=vec2(d.y.negate(),d.x),y=positionLocal.y.mul(.5).add(.5),h=k.x.mul(st.mul(.75).add(.25)),bo=y.mul(y).mul(h).mul(.16);
  const P=vec3(q.x.add(re.x.mul(positionLocal.x).mul(q.w)).add(U.wind.x.mul(bo)),q.y.add(y.mul(h)).sub(.08),q.z.add(re.y.mul(positionLocal.x).mul(q.w)).add(U.wind.z.mul(bo))),v=cameraViewMatrix.mul(vec4(P,1)).toVar();v.xy.mulAssign(step(.01,st));
  vU.assign(vec2(positionLocal.x,y));vK.assign(vec4(st,q.w,k.w,k.x));vT.assign(v.z);return cameraProjectionMatrix.mul(v)})();
 m.colorNode=Fn(()=>{
  const x=vU.x,y=vU.y,t=U.zeit.mul(mix(1.25,.8,smoothstep(.5,1.5,vK.y))).add(vK.z),f=smoothstep(.5,1.5,vK.y),s=mix(1,1.9,f),n1=S.r.sample(vec2(x.mul(.16).mul(s).add(vK.z.mul(.37)),y.mul(.20).mul(s).sub(t.mul(.34)))).toVar(),n2=S.r.sample(vec2(x.mul(.40).mul(s).add(vK.z.mul(.71)),y.mul(.36).mul(s).sub(t.mul(.72)))).toVar();
  const xx=x.add(n1.r.sub(.5).mul(y.mul(1.5).add(.15))),br=mix(.80,.06,pow(y,1.15)).toVar(),kante=float(1).sub(abs(xx).div(br)),e=kante.mul(1.15).add(n2.g.mul(.65).add(n1.b.mul(.35)).sub(.5).mul(2.6).mul(y.mul(.85).add(.25))).sub(y.mul(.62)).toVar(),da=smoothstep(.02,.42,e).mul(smoothstep(1,.80,y)).mul(smoothstep(0,.05,y)).toVar();
  const w=clamp(e.mul(.95).sub(y.mul(.45)),0,1),far=mix(vec3(.95,.12,.012),mix(vec3(1.35,.48,.07),vec3(1.6,1.05,.38),smoothstep(.55,1,w)),smoothstep(.05,.55,w));
  const weich=clamp(vT.sub(tiefeZu(TZ.sample(screenUV).level(0).r)).div(.25),0,1);
  return funkeln(far.mul(da).mul(weich).mul(.85).mul(vK.x.min(1)).mul(U.fensterHell.mul(.8).add(.75)))})();
 const me=new T.Mesh(g,m);me.name='Flammen';me.frustumCulled=false;me.renderOrder=25;szene.add(me);effekte.flammen=me;
}
// Glutfunken steigen aus jedem Feuer auf und treiben im Wind davon
function glutflug(szene){
 const inf=stadt.info,Q=[],an=(p,n,b,h,art=0)=>{for(let i=0;i<n;i++)Q.push([p[0],p[1],p[2],b],[h,i/n,art,Math.random()])},t=inf.abstich;an(inf.hammer.esse,14,.22,2.4);an(inf.gas,8,.4,5);an([t[0]-1.2,t[1]+.1,t[2]],60,1.0,7,1);an([t[0]-6,t[1]-1.4,t[2]],30,2.2,5,1);
 const n=Q.length/2,g=tafel(n);inst(g,'quelle',Q.filter((_,i)=>i%2===0).flat(),4);inst(g,'art',Q.filter((_,i)=>i%2).flat(),4);
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),q=attribute('quelle','vec4'),k=attribute('art','vec4'),vU=varying(vec2(0),'vGlU'),vA=varying(float(0),'vGlA');
 m.vertexNode=Fn(()=>{const st=mix(float(1),U.abstich,k.z),i=instanceIndex,h1=hash(i.add(31)).mul(6.283),h2=hash(i.add(577)),l=fract(U.zeit.mul(mix(.22,.42,h2)).div(k.x.mul(.16).add(.6)).add(k.y).add(k.w)).toVar(),r=q.w.mul(h2.sqrt()),y=l.mul(k.x),tr=l.mul(l).mul(k.x).mul(.42);
  const P=vec3(q.x.add(cos(h1).mul(r)).add(U.wind.x.mul(tr)).add(sin(l.mul(11).add(h1.mul(3))).mul(.16).mul(l.add(.2)).mul(k.x.mul(.3))),q.y.add(y),q.z.add(sin(h1).mul(r)).add(U.wind.z.mul(tr)).add(cos(l.mul(9).add(h1.mul(5))).mul(.16).mul(l.add(.2)).mul(k.x.mul(.3))));
  vU.assign(positionLocal.xy);vA.assign(smoothstep(0,.06,l).mul(pow(float(1).sub(l),1.4)).mul(sin(U.zeit.mul(mix(9,17,h2)).add(h1.mul(9))).mul(.35).add(.65)).mul(st));return cameraProjectionMatrix.mul(zurKamera(P,positionLocal.xy.mul(mix(.010,.022,h2)).mul(k.z.mul(.8).add(1)).mul(step(.01,st))))})();
 m.colorNode=Fn(()=>funkeln(mix(vec3(1.6,.32,.03),vec3(2.2,1.0,.25),vA).mul(pow(max(float(1).sub(length(vU)),0),1.6)).mul(vA).mul(U.fensterHell.mul(1.6).add(1.2))))();
 const me=new T.Mesh(g,m);me.name='Glutfunken';me.frustumCulled=false;me.renderOrder=30;szene.add(me);effekte.glut=me;
}
function staub(szene){
 const n=260,g=tafel(n),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vStaub'),vH=varying(float(0),'vStaubH');
 m.vertexNode=Fn(()=>{const i=instanceIndex,h1=hash(i),h2=hash(i.add(911)),h3=hash(i.add(3777)),K=vec3(17,6,17),t=U.zeit,tl=t.mul(mix(1,.2,effekte.nacht)),dr=vec3(U.wind.x.mul(tl).mul(.42),sin(tl.mul(.35).add(h1.mul(40))).mul(.5),U.wind.z.mul(tl).mul(.42)).add(vec3(sin(tl.mul(.7).add(h2.mul(30))),0,cos(tl.mul(.6).add(h3.mul(30)))).mul(.35)),q=vec3(h1,h2,h3).mul(K).add(dr),c=mod(q.sub(cameraPosition),K).sub(K.mul(.5)).toVar(),d=length(c),v=zurKamera(cameraPosition.add(c),positionLocal.xy.mul(mix(.006,.013,h2).mul(mix(1,4.2,effekte.nacht)))).toVar();
  vU.assign(positionLocal.xy);const V=normalize(c),gegen=pow(max(dot(V,U.sonne),0),3).mul(1.5).add(.12),blink=smoothstep(.35,1,sin(t.mul(mix(.9,1.7,h3)).add(h1.mul(50))));vH.assign(mix(gegen,step(.62,h3).mul(blink).mul(.0),effekte.nacht).mul(smoothstep(8.5,5.5,d)).mul(smoothstep(.5,1.4,d)));return cameraProjectionMatrix.mul(v)})();
 m.colorNode=Fn(()=>{const l=length(vU),a=mix(smoothstep(1,.1,l),pow(max(float(1).sub(l),0),3),effekte.nacht);const f=mix(U.sonneFarbe.mul(.24),vec3(.85,1.3,.22),effekte.nacht).mul(a).mul(vH);return select(effekte.nacht.greaterThan(.5),funkeln(f),vec4(f,1))})();
 const me=new T.Mesh(g,m);me.name='Staub';me.frustumCulled=false;me.renderOrder=29;szene.add(me);effekte.staub=me;
}
// Schmetterlinge: 18 Stueck in einem Feld von 30 m um die Kamera, sichtbar nur ueber der Wiese und bei Tag
function falter(szene){
 const p=[],f=[],ix=[],t=(l,c)=>{const o=p.length/3;l.forEach(v=>p.push(...v));f.push(...c);for(let i=1;i<l.length-1;i++)ix.push(o,o+i,o+i+1)};
 for(const s of [-1,1]){t([[0,0,.06],[s*.42,0,.66],[s*.86,0,.80],[s*1.0,0,.58],[s*.80,0,.10],[s*.30,0,-.08]],[.15,.75,1,1,.85,.3]);t([[0,0,.0],[s*.62,0,-.02],[s*.82,0,-.30],[s*.70,0,-.66],[s*.40,0,-.76],[s*.08,0,-.38]],[.15,.7,1,1,1,.5])}
 t([[-.05,.03,-.42],[.05,.03,-.42],[.06,.05,.0],[-.06,.05,.0]],[2,2,2,2]);t([[-.06,.05,.0],[.06,.05,.0],[.04,.04,.34],[-.04,.04,.34]],[2,2,2,2]);
 const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('rand',new T.Float32BufferAttribute(f,1));g.setIndex(ix);g.instanceCount=18;
 const m=new T.MeshStandardNodeMaterial({roughness:.75,metalness:0,side:T.DoubleSide}),vR=varying(attribute('rand','float'),'vFalterR'),vF=varying(vec3(0),'vFalterF'),K=30;
 m.positionNode=Fn(()=>{
  const i=instanceIndex,h1=hash(i.add(5)),h2=hash(i.add(311)),h3=hash(i.add(1777)),h4=hash(i.add(4099)),lage=zeit=>{const t=zeit.add(h4.mul(90)).toVar(),a1=t.mul(.34).add(h1.mul(50)),a2=t.mul(.93).add(h2.mul(40)),b1=t.mul(.29).add(h3.mul(60)),b2=t.mul(.81).add(h1.mul(30));
  const wo=vec2(h1,h2).mul(K).add(vec2(sin(a1).mul(1.7).add(sin(a2).mul(.75)),cos(b1).mul(1.7).add(sin(b2).mul(.75)))),rel=mod(wo.sub(cameraPosition.xz),K).sub(K/2).toVar(),xz=cameraPosition.xz.add(rel).toVar(),v=normalize(vec2(cos(a1).mul(.58).add(cos(a2).mul(.70)),sin(b1).mul(-.49).add(cos(b2).mul(.61))).add(1e-4)).toVar();
  const wiese=smoothstep(.22,.5,G.gras.sample(xz.add(128).div(256)).level(0).r),da=wiese.mul(smoothstep(K/2,K/2-3,length(rel))).mul(effekte.nacht.oneMinus()),gr=mix(.050,.078,h4).mul(da).toVar(),y=G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r.add(.42).add(sin(t.mul(.8).add(h3.mul(20))).mul(.28)).add(sin(t.mul(7.3)).mul(.05));
  const schlag=sin(t.mul(mix(36,48,h2))).mul(.5).add(.5).mul(smoothstep(-.75,-.35,sin(t.mul(1.1).add(h2.mul(9))))),w=mix(.12,1.32,schlag).toVar(),q=positionLocal.toVar(),x=q.x.mul(cos(w)),h=q.y.add(abs(q.x).mul(sin(w)));
  return vec3(xz.x.add(v.y.mul(x).add(v.x.mul(q.z)).mul(gr)),y.add(h.mul(gr)),xz.y.add(v.x.negate().mul(x).add(v.y.mul(q.z)).mul(gr)))};
  vF.assign(select(h3.lessThan(.34),vec3(1,.80,.16),select(h3.lessThan(.60),vec3(.95,.95,.90),select(h3.lessThan(.82),vec3(.22,.42,.95),vec3(.92,.30,.07)))));normalLocal.assign(vec3(0,1,0));positionPrevious.assign(lage(U.zeit.sub(U.dt)));return lage(U.zeit)})();
 const c=mix(mix(vF.mul(vF).mul(.62),vec3(.035,.025,.02),smoothstep(.72,.90,vR)),vec3(.03,.025,.02),step(1.5,vR));m.colorNode=c;m.emissiveNode=c.mul(U.sonneFarbe).mul(.02);
 const me=new T.Mesh(g,m);me.name='Schmetterlinge';me.frustumCulled=false;szene.add(me);effekte.falter=me;W.takt.push(()=>{me.visible=(W.zeit==='mittag'||W.zeit==='morgen')&&U.dunst.value<.45});   // erst wenn der Nebel weg ist
}
// Goldene Funken fuer Funde und Truhen
const FN=90,fo=uniform(new T.Vector3()),ft=uniform(-99),fs=uniform(1);
export function funken(p,s=1){fo.value.copy(p);ft.value=W.t;fs.value=s;effekte.funken.visible=true}
function funkenBau(szene){
 const g=tafel(FN),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vFunkeU'),vA=varying(float(0),'vFunkeA');
 m.vertexNode=Fn(()=>{const i=instanceIndex,a=hash(i).mul(6.283),h2=hash(i.add(71)),h3=hash(i.add(733)),l=U.zeit.sub(ft).sub(h3.mul(.35)).div(mix(1.3,2.6,h2)).toVar(),t=clamp(l,0,1),r=mix(.25,1.35,h2).mul(fs).mul(float(1).sub(exp_(t.mul(-3.2)))),c=fo.add(vec3(cos(a.add(t.mul(2.2))).mul(r),t.mul(mix(1.2,3.1,h3)).mul(fs).sub(t.mul(t).mul(1.1)),sin(a.add(t.mul(2.2))).mul(r)));vU.assign(positionLocal.xy);vA.assign(step(0,l).mul(smoothstep(1,.55,l)).mul(sin(U.zeit.mul(17).add(h2.mul(40))).mul(.3).add(.7)));return cameraProjectionMatrix.mul(zurKamera(c,positionLocal.xy.mul(mix(.03,.075,h3))))})();
 m.colorNode=Fn(()=>{const u=abs(vU),st=max(float(1).sub(length(vU)),0),k=smoothstep(.16,0,min(u.x,u.y)).mul(st);return funkeln(vec3(1,.62,.20).mul(pow(st,3).mul(3).add(k.mul(1.5))).mul(vA).mul(U.sonneFarbe.r.mul(.18).add(.45)))})();
 const me=new T.Mesh(g,m);me.name='Funken';me.frustumCulled=false;me.renderOrder=31;me.visible=false;szene.add(me);effekte.funken=me;W.takt.push(()=>{if(me.visible&&W.t-ft.value>3.4)me.visible=false});
}
// Kurzer Feuerball oder Lichtblitz: knall(Ort, Groesse in m, Farbe, Dauer). Das Licht auf Haeusern und Leuten macht U.blitz
const KN=6,kn={o:uniformArray([...Array(KN)].map(()=>new T.Vector4(0,-500,0,-99)),'vec4'),f:uniformArray([...Array(KN)].map(()=>new T.Vector4(1,1,1,1)),'vec4'),nr:0,licht:0,d:1,h:0};
export function blitzLicht(p,farbe,d,h){kn.licht=W.t;kn.d=d;kn.h=h;U.blitz.value.set(p.x,p.y,p.z,0);U.blitzFarbe.value.set(...farbe)}
export function knall(p,r=1,farbe=[1,.45,.10],d=.7,licht=60){const i=kn.nr++%KN;kn.o.array[i].set(p.x,p.y,p.z,W.t);kn.f.array[i].set(...farbe,Math.round(r*10)*100+Math.min(d,9)*10);blitzLicht(p,farbe,d,licht);kn.mesh.visible=true;kn.an=W.t}
function knallBau(szene){
 const g=tafel(KN),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vKnU'),vF=varying(vec4(0),'vKnF');
 m.vertexNode=Fn(()=>{const i=instanceIndex.toInt(),M=kn.o.element(i).toVar(),F=kn.f.element(i).toVar(),a=F.w.div(100).floor(),r=a.div(10),re=F.w.sub(a.mul(100)).div(10),t=U.zeit.sub(M.w).div(re).toVar();vU.assign(positionLocal.xy);vF.assign(vec4(F.xyz,t));return cameraProjectionMatrix.mul(zurKamera(M.xyz,positionLocal.xy.mul(r.mul(1.5)).mul(step(0,t)).mul(step(t,1))))})();
 m.colorNode=Fn(()=>{const t=vF.w.toVar(),l=length(vU).toVar(),n=S.r.sample(vU.mul(.21).add(t.mul(.05))).r.sub(.5).mul(.65).add(S.r.sample(vU.mul(.6).sub(t.mul(.09))).g.sub(.5).mul(.4)),R=float(1).sub(exp_(t.mul(-9))).mul(.62),ball=smoothstep(R,R.mul(.25),l.add(n.mul(.55))).mul(pow(max(float(1).sub(t),0),1.6)),kern=exp_(l.mul(-4.5)).mul(exp_(t.mul(-7))),rand=smoothstep(1,.7,l);
  return funkeln(mix(vF.xyz,vec3(1,.93,.80),kern.mul(1.2).clamp(0,1)).mul(ball.mul(2.6).add(kern.mul(7))).mul(rand))})();
 const me=kn.mesh=new T.Mesh(g,m);me.name='Knall';me.frustumCulled=false;me.renderOrder=33;me.visible=false;szene.add(me);
 W.takt.push(()=>{const t=(W.t-kn.licht)/kn.d;U.blitz.value.w=t<1?kn.h*Math.pow(1-t,2.2)*(.85+.15*Math.sin(W.t*61)):0;if(me.visible&&W.t-kn.an>9)me.visible=false});
}
// Marktbrunnen: vier Wasserstrahlen und Ringe im Becken, wachsen mit U.brunnen
function brunnenBau(szene){
 const [cx,cy,cz,...L]=stadt.info.brunnen,P=[],E=[],I=[],n=12,k=7,v0=1.35,t1=.315;
 L.forEach(([x,y,z,dx,dy,dz],j)=>{const s=P.length/3;for(let i=0;i<=n;i++){const t=i/n*t1,r=.017+.010*i/n;for(let a=0;a<=k;a++){const w=a/k*6.283;P.push(x+dx*v0*t-dz*Math.cos(w)*r,y-4.905*t*t+Math.sin(w)*r,z+dz*v0*t+dx*Math.cos(w)*r);E.push(a/k,i/n,j,0)}}for(let i=0;i<n;i++)for(let a=0;a<k;a++){const q=s+i*(k+1)+a;I.push(q,q+1,q+k+1,q+1,q+k+2,q+k+1)}
  const q=P.length/3,lx=x+dx*v0*t1,lz=z+dz*v0*t1;for(const [a,b] of [[-1,-1],[1,-1],[1,1],[-1,1]]){P.push(lx+a*.42,cy+.892,lz+b*.42);E.push(a,b,j,1)}I.push(q,q+2,q+1,q,q+3,q+2)});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('ecke',new T.Float32BufferAttribute(E,4));g.setIndex(I);
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,side:T.DoubleSide}),q=varying(attribute('ecke','vec4'),'vBrE');
 m.colorNode=Fn(()=>{const t=U.zeit,hell=himmelGrob(vec3(0,1,0)).mul(.9).add(U.sonneFarbe.mul(.05)).add(vec3(1,.55,.25).mul(U.lampen).mul(.05)).toVar(),st=S.r.sample(vec2(q.x.mul(.35).add(q.z.mul(.3)),q.y.mul(.22).sub(t.mul(.55)))).r,strahl=smoothstep(.25,.75,st).mul(.55).add(.25).mul(smoothstep(U.brunnen.mul(1.3),U.brunnen.mul(1.3).sub(.2),q.y));
  const l=length(q.xy).toVar(),ring=sin(l.mul(24).sub(t.mul(10)).add(q.z.mul(2))).mul(.5).add(.5).mul(smoothstep(1,.35,l)).mul(.34).add(smoothstep(.30,.05,l.add(S.r.sample(q.xy.mul(.7).add(t.mul(.4))).r.sub(.5).mul(.35))).mul(.75)).mul(smoothstep(.75,1,U.brunnen));
  return vec4(hell.mul(mix(1.25,1.0,q.w)),mix(strahl,ring,q.w))})();
 const me=new T.Mesh(g,m);me.name='Brunnenstrahlen';me.renderOrder=12;szene.add(me);W.takt.push(()=>{me.visible=U.brunnen.value>.01});
}
// Futter fliegt im Bogen vom Forscher zum Stoffmon
let futter=null;const _m4=new T.Matrix4(),_v3=new T.Vector3(),_q4=new T.Quaternion(),_e3=new T.Euler(),_s3=new T.Vector3();
export function futterFlug(von,nach,farbe){futter.t=0;futter.von.copy(von);futter.nach.copy(nach);futter.mesh.material.color.set(farbe);futter.mesh.visible=true}
function futterBau(szene){
 const n=26,m=new T.InstancedMesh(new T.IcosahedronGeometry(1,0),new T.MeshStandardNodeMaterial({roughness:.55,flatShading:true}),n);m.frustumCulled=false;m.visible=false;m.name='Futter';m.castShadow=true;szene.add(m);futter={mesh:m,t:0,von:new T.Vector3(),nach:new T.Vector3()};const r=zufall(5),K=[...Array(n)].map(()=>[r()*.22,(r()-.5)*.17,(r()-.5)*.17,(r()-.5)*.17,.016+r()*.020,r()*9,r()*9]);
 W.takt.push(dt=>{const f=futter;if(!m.visible)return;f.t+=dt;if(f.t>1.5){m.visible=false;return}K.forEach((k,i)=>{const u=klemm_((f.t-k[0])/.62),w=1-Math.pow(1-u,1.4),h=Math.sin(u*Math.PI)*.42;_v3.lerpVectors(f.von,f.nach,w);_v3.x+=k[1]*u;_v3.y+=h+k[2]*u-Math.max(0,f.t-k[0]-.62)**2*4;_v3.z+=k[3]*u;const s=k[4]*(u<=0?0:1)*(f.t-k[0]>.62?Math.max(0,1-(f.t-k[0]-.62)*2.2):1);_q4.setFromEuler(_e3.set(k[5]*f.t*3,k[6]*f.t*2,0));m.setMatrixAt(i,_m4.compose(_v3,_q4,_s3.setScalar(Math.max(s,1e-5))))});m.instanceMatrix.needsUpdate=true});
}
const klemm_=v=>v<0?0:v>1?1:v;
// Feuerwerk zum Finale: Farben wie echte Salze (Natrium gelb, Kupfer gruenblau, Strontium rot, Calcium orange, Barium gruen)
const RAK=9,JE=132,fw={m:uniformArray([...Array(RAK)].map(()=>new T.Vector4(0,-500,0,-99)),'vec4'),f:uniformArray([...Array(RAK)].map(()=>new T.Vector3(1,1,1)),'vec3'),bis:0,naechste:0,nr:0};
const SALZ=[[1,.62,.10],[.12,.85,.55],[1,.13,.07],[1,.36,.08],[.30,1,.22],[.16,.42,1]];
export function feuerwerk(dauer=34){fw.bis=W.t+dauer;fw.naechste=W.t+.4;fw.mesh.visible=true}
function feuerwerkBau(szene){
 const n=RAK*JE,g=tafel(n),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vFwU'),vF=varying(vec3(0),'vFwF');
 m.vertexNode=Fn(()=>{
  const i=instanceIndex.toInt().toVar(),r=i.div(JE).toVar(),k=i.sub(r.mul(JE)).toFloat().toVar(),M=fw.m.element(r).toVar(),t=U.zeit.sub(M.w).toVar(),h1=hash(i.add(17)),h2=hash(i.add(4711)),h3=hash(i.add(977));
  const steig=step(t,0).mul(step(k,11.5)).toVar(),u0=t.add(1.15).sub(k.mul(.018)).div(1.15).clamp(0,1),auf=vec3(M.x.add(sin(u0.mul(9)).mul(.25)),M.y.mul(float(1).sub(pow(float(1).sub(u0),1.8))),M.z);
  const co=h1.mul(2).sub(1).toVar(),si=float(1).sub(co.mul(co)).max(0).sqrt(),w=h2.mul(6.283),ri=vec3(si.mul(cos(w)),co,si.mul(sin(w))),R=mix(10,13,h3).mul(M.y.mul(.0045).add(.85)),tp=t.max(0).toVar(),bu=M.xyz.add(ri.mul(R).mul(float(1).sub(exp_(tp.mul(-2.1))))).sub(vec3(0,tp.mul(tp).mul(.85),0));
  const P=mix(bu,auf,steig).toVar(),le=smoothstep(mix(1.7,2.7,h3),mix(.6,1.2,h3),tp),fl=sin(U.zeit.mul(mix(19,31,h1)).add(h2.mul(50))).mul(.45).add(.55),hell=select(steig.greaterThan(.5),float(.55).mul(step(.001,u0)).mul(float(1).sub(k.div(12))),step(0,t).mul(le).mul(mix(1,fl,smoothstep(.5,1.4,tp)))).toVar();
  vU.assign(positionLocal.xy);vF.assign(mix(mix(fw.f.element(r),vec3(1,.92,.8),exp_(tp.mul(-7))),vec3(1,.55,.2),steig).mul(hell));
  return cameraProjectionMatrix.mul(zurKamera(P,positionLocal.xy.mul(mix(.40,.26,smoothstep(0,2,tp)))))})();
 m.colorNode=Fn(()=>{const l=length(vU),a=pow(max(float(1).sub(l),0),2.2);return funkeln(vF.mul(a).mul(4.2).div(max(U.himmel.r,.12).mul(.8).add(.35)))})();
 const me=new T.Mesh(g,m);me.name='Feuerwerk';me.frustumCulled=false;me.renderOrder=32;me.visible=false;szene.add(me);fw.mesh=me;
 const r=zufall(29);W.takt.push(()=>{if(!me.visible)return;if(W.t>fw.bis+4){me.visible=false;return}if(W.t>fw.naechste&&W.t<fw.bis){const K=W.kamera,i=fw.nr++%RAK,f=SALZ[fw.nr%SALZ.length];K.getWorldDirection(_v3);const h=K.fov*Math.PI/360,w=Math.atan2(_v3.x,_v3.z)+(r()*2-1)*Math.atan(Math.tan(h)*K.aspect)*.82,d=58+r()*44;
  fw.m.array[i].set(K.position.x+Math.sin(w)*d,K.position.y+d*Math.tan(Math.asin(_v3.y)+h*(.12+r()*.6)),K.position.z+Math.cos(w)*d,W.t+1.15);fw.f.array[i].set(...f);fw.naechste=W.t+.26+r()*.5;effekte.rakete?.(W.kamera.position.distanceTo(_v3.set(fw.m.array[i].x,fw.m.array[i].y,fw.m.array[i].z)))}});
}
// Fledermaeuse: im Stollen immer, abends und nachts jagen sie auch im Zickzack um Laternen, Foerderturm und Fluss
function fledermaeuse(szene,orte,immer){
 const p=[],ix=[],t=l=>{const o=p.length/3;l.forEach(v=>p.push(...v));for(let i=1;i<l.length-1;i++)ix.push(o,o+i,o+i+1)};
 for(const s of [-1,1]){t([[s*.05,0,-.13],[s*.42,0,-.20],[s*.50,0,.12],[s*.30,0,.05],[s*.05,0,.15]]);t([[s*.42,0,-.20],[s,0,.02],[s*.74,0,.02],[s*.50,0,.12]])}   // Flughaut mit gezacktem Hinterrand
 t([[-.06,0,-.10],[0,.05,-.22],[.06,0,-.10],[.05,.01,.12],[0,0,.18],[-.05,.01,.12]]);t([[-.055,.02,-.16],[-.05,.11,-.17],[-.015,.04,-.18]]);t([[.055,.02,-.16],[.05,.11,-.17],[.015,.04,-.18]]);
 const enge=immer?.13:1,g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);
 const r=zufall(31),a=[],b=[];for(const [x,y,z,n] of orte)for(let i=0;i<n;i++){a.push(x+(r()-.5)*8*enge,y+(r()-.4)*3*enge,z+(r()-.5)*8*enge,4+r()*(immer?3:6));b.push(r()*6.28,(r()<.5?-1:1)*(.55+r()*.4),r()*6.28,.25+r()*.08)}
 inst(g,'ort',a,4);inst(g,'art',b,4);g.instanceCount=a.length/4;
 const m=new T.MeshStandardNodeMaterial({roughness:.9,metalness:0,side:T.DoubleSide}),o=attribute('ort','vec4'),k=attribute('art','vec4');
 m.positionNode=Fn(()=>{
  const bahn=z=>{const w=z.mul(k.y).add(k.x);return vec3(o.x.add(cos(w).mul(o.w).add(sin(z.mul(2.3).add(k.z)).mul(1.5)).mul(immer?.16:1)),o.y.add(sin(z.mul(1.7).add(k.x)).mul(immer?.28:1.1)).add(sin(z.mul(4.1).add(k.z)).mul(immer?.10:.32)),o.z.add(sin(w).mul(o.w)).add(cos(z.mul(1.9).add(k.x)).mul(1.5)))};
  const q=positionLocal.toVar(),sp=abs(q.x),lage=(z,n)=>{const c=bahn(z).toVar(),v=bahn(z.add(.06)).sub(c).toVar(),fw=normalize(vec3(v.x,v.y.mul(.5),v.z)).toVar(),re=normalize(vec3(fw.z.negate(),0,fw.x)).toVar(),ob=cross(re,fw).toVar(),s=z.mul(46).add(k.z.mul(7)),y=min(sp,.45).mul(sin(s).mul(.95).add(.12)).add(max(sp.sub(.45),0).mul(sin(s.sub(1.1)).mul(1.15)));if(n)normalLocal.assign(ob);
   return c.add(re.mul(q.x).add(ob.mul(q.y.add(y))).add(fw.mul(q.z.negate())).mul(k.w))};
  positionPrevious.assign(lage(U.zeit.sub(U.dt),false));return lage(U.zeit,true)})();
 m.colorNode=vec3(.10,.070,.062);m.emissiveNode=vec3(.10,.070,.062).mul(himmelGrob(vec3(0,1,0))).mul(1.6);const me=new T.Mesh(g,m);me.name='Fledermaeuse';me.frustumCulled=false;szene.add(me);W.takt.push(()=>{me.visible=immer||W.zeit==='abend'||W.zeit==='nacht'});
}
export function effekteBau(szene){rauch(szene);puffBau(szene);flammen(szene);glutflug(szene);spritzerBau(szene);dohlen(szene);fledermaeuse(szene,[[16,34,-28,5],[0,17,6,4],[45,13,14,4],[-36,24,42,3],[-46,20,-52,3]]);fledermaeuse(szene,[[-52.9,17.6,-70,7]],true);falter(szene);laub(szene);staub(szene);funkenBau(szene);knallBau(szene);brunnenBau(szene);futterBau(szene);feuerwerkBau(szene);szene.children.forEach(({material:m})=>{if(m?.vertexNode&&m.transparent&&!m.depthWrite)m.ohneBewegung=true});W.takt.push(()=>{effekte.nacht.value=W.zeit==='nacht'?1:0})}
