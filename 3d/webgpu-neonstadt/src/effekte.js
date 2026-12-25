// Lebendige Kleinigkeiten: Rauch und Dampf, Flammen, Funkenflug, Blitze am Turm, Fledermaeuse, Motten, Schmetterlinge, Staub (nachts Gluehwuermchen), Futter, Feuerwerk
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,int,attribute,varying,positionLocal,positionPrevious,positionWorld,normalLocal,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,screenUV,mix,max,min,abs,sin,cos,fract,floor,smoothstep,pow,length,dot,normalize,clamp,hash,instanceIndex,step,select,uniform,uniformArray,mod,cross,exp as exp_} from 'three/tsl';
import {W,U,zufall,funkeln,schein} from './welt.js';
import {S} from './schichten.js';
import {TZ,tiefeZu} from './wasser.js';
import {G} from './gelaende.js';
import {himmelGrob,nebelFarbe,nebelMenge} from './himmel.js';
import {stadt} from './stadt.js';
const GRUPPEN=['immer','k1','k2','k3','k4','k5','-k3','tag'];
export const effekte={nacht:uniform(0),an:uniformArray([1,0,0,0,0,0,1,0],'float'),blitz:uniform(0),gruppe:(n,v)=>{effekte.an.array[GRUPPEN.indexOf(n)]=v}};   // an[gruppe] = 0..1: was ab welchem Kapitel raucht, brennt und funkt
const nr=g=>GRUPPEN.indexOf(g||'immer');
const tafel=n=>{const q=new T.InstancedBufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));q.setIndex([0,1,2,0,2,3]);q.instanceCount=n;return q};
const inst=(g,n,a,w)=>g.setAttribute(n,new T.InstancedBufferAttribute(new Float32Array(a),w));
// Tafel, die zur Kamera schaut: Mitte in Welt-, Ecken in Kamera-Koordinaten
const zurKamera=(mitte,ecke)=>{const c=cameraViewMatrix.mul(vec4(mitte,1)).toVar();c.xy.addAssign(ecke);return c};
// Rauch und Dampf: je Quelle eine Reihe Schwaden. Masse = [Steighoehe, Radius unten, Radius oben, Dauer], ton 0 = dunkler Rauch, 1 = weisser Dampf
function rauch(szene){
 const Q=[],M=[],A=[],r=zufall(3),R=stadt.info.rauch,an=(p,m,ton,dichte,g,n=14)=>{for(let i=0;i<n;i++){Q.push(p[0],p[1],p[2],nr(g));M.push(...m);A.push((i+r()*.6)/n,ton+Math.round(dichte*100)*2,r(),r())}};   // ton und Dichte teilen sich ein Feld
 const ka=(n,g,ton=.5,k=1)=>(R[n]||[]).slice(0,k).forEach(p=>an(p,[3.6,.24,1.35,10],ton,.20,g,11));
 ka('baeckerei','k1',.9,1);(R.schmiede||[]).slice(0,1).forEach(p=>an(p,[7,.5,2.6,13],.25,.30,'k2',16));
 for(const n of ['w1','w2','ne1','s1','s3','e1','o1','o3','o5','nw1','n1','rathaus','labor'])ka(n,'k3');
 R.fabrik.forEach(p=>an(p,[17,p[3]*.9,7.5,24],.62,.26,'k3',15));R.kraftwerk.forEach(p=>an(p,[64,p[3]*.72,30,46],1,.42,'k3',18));
 for(const p of [[-6,3.05,6.6],[30,3.05,2.4],[-43.4,3.05,19]])an(p,[1.7,.22,.85,6],1,.13,'immer',8);   // Dampf aus Gullideckeln
 const I=stadt.info;an([I.pfanne[0],I.pfanne[1]+.05,I.pfanne[2]],[.75,.06,.24,3],1,.16,'immer',7);an([I.glut[0],I.glut[1]+.2,I.glut[2]],[2.9,.12,.85,7],.4,.24,'immer',12);an([I.topf[0],I.topf[1],I.topf[2]],[.55,.05,.17,2.6],1,.15,'immer',7);
 const n=Q.length/4,g=tafel(n);inst(g,'quelle',Q,4);inst(g,'mass',M,4);inst(g,'art',A,4);
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false}),q=attribute('quelle','vec4'),ms=attribute('mass','vec4'),k=attribute('art','vec4'),vU=varying(vec2(0),'vRauchU'),vA=varying(vec4(0),'vRauchA'),vP=varying(vec3(0),'vRauchP'),vT=varying(vec2(0),'vRauchT');
 m.vertexNode=Fn(()=>{
  const da=effekte.an.element(q.w.toInt()).toVar(),l=fract(U.zeit.div(ms.w).add(k.x)).toVar(),w=U.wind.xz,h=l.mul(ms.x).mul(float(1).sub(l.mul(.28))),zug=l.mul(l).mul(ms.x.mul(.95)).add(l.mul(ms.x).mul(.12)),wb=vec2(sin(l.mul(7).add(k.z.mul(40)).add(U.zeit.mul(.5))),cos(l.mul(6).add(k.w.mul(40)).add(U.zeit.mul(.4)))).mul(l.mul(ms.z).mul(.42));
  const c=vec3(q.x.add(w.x.mul(zug)).add(wb.x),q.y.add(h),q.z.add(w.y.mul(zug)).add(wb.y)).toVar(),gr=mix(ms.y,ms.z,pow(l,.75)).mul(step(.01,da)),wi=k.z.mul(6.28).add(l.mul(k.w.sub(.5)).mul(2.6)),co=cos(wi),si=sin(wi),e=positionLocal.xy,ec=vec2(e.x.mul(co).sub(e.y.mul(si)),e.x.mul(si).add(e.y.mul(co))).mul(gr),v=zurKamera(c,ec).toVar();
  vU.assign(positionLocal.xy);vA.assign(vec4(l,k.y,k.z,k.w));vP.assign(c);vT.assign(vec2(v.z,da));return cameraProjectionMatrix.mul(v)})();
 const e=Fn(()=>{
  const l=vA.x,u=vU,d=dot(u,u),dichte=floor(vA.y.div(2)).div(100),ton=vA.y.mod(2),sp=vec2(vA.z,vA.w).mul(3),n1=S.r.sample(u.mul(.17).add(sp).add(vec2(0,l.mul(.20)))),n2=S.r.sample(u.mul(.46).add(sp.mul(1.7)).sub(vec2(0,l.mul(.42)))),nn=n1.r.mul(.5).add(n1.b.mul(.25)).add(n2.g.mul(.25)).toVar(),form=smoothstep(.62,-.25,d.mul(.92).add(nn.sub(.5).mul(2.3)));
  const weich=clamp(vT.x.sub(tiefeZu(TZ.sample(screenUV).level(0).r)).div(.9),0,1),al=form.mul(smoothstep(1,.55,d)).mul(smoothstep(0,.10,l)).mul(pow(float(1).sub(l),1.25)).mul(dichte).mul(vT.y).mul(weich);
  const V=normalize(vP.sub(cameraPosition)),gegen=pow(max(dot(V,U.sonne),0),4),li=U.sonneFarbe.mul(u.y.mul(.07).add(nn.sub(.5).mul(.22)).add(.13).add(gegen.mul(.45))).add(himmelGrob(vec3(0,1,0)).mul(1.35)).add(vec3(1,.62,.32).mul(U.lampen.mul(.35).add(U.strom.mul(.5))).mul(smoothstep(40,4,vP.y).mul(.8).add(.12)).mul(float(1).sub(u.y.mul(.5)))),far=mix(vec3(.16,.15,.15),vec3(.92,.93,.94),ton);
  return vec4(mix(far.mul(li).mul(.62),nebelFarbe(V),nebelMenge(vP,cameraPosition)),al)})().toVar();
 m.colorNode=e.rgb;m.opacityNode=e.a;Object.assign(m,{blending:T.CustomBlending,blendSrc:T.SrcAlphaFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.OneFactor,blendDstAlpha:T.OneFactor});   // Deckkraft zaehlt nach oben: Merkmal fuer die Glaettung
 const me=new T.Mesh(g,m);me.name='Rauch';me.frustumCulled=false;me.renderOrder=26;szene.add(me);effekte.rauch=me;
}
// Flammen: Tafeln, die sich um die Hochachse zur Kamera drehen; Funkenflug dazu
function feuer(szene){
 const F=stadt.info.flammen,Q=[],M=[],r=zufall(8);for(const f of F){Q.push(f[0],f[1],f[2],nr(f[5]));M.push(f[3],f[4],r(),r())}
 {const g=tafel(F.length),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending,side:T.DoubleSide}),q=attribute('quelle','vec4'),k=attribute('mass','vec4'),vU=varying(vec4(0),'vFlU');inst(g,'quelle',Q,4);inst(g,'mass',M,4);
  m.vertexNode=Fn(()=>{const da=effekte.an.element(q.w.toInt()),z=cameraPosition.sub(q.xyz).toVar(),re=normalize(vec3(z.z,0,z.x.negate())),h=positionLocal.y.mul(.5).add(.5),p=q.xyz.add(re.mul(positionLocal.x.mul(k.x))).add(vec3(0,h.mul(k.y),0)).add(normalize(vec3(z.x,0,z.z)).mul(.04)).toVar();p.xz.addAssign(U.wind.xz.mul(h.mul(h).mul(k.y).mul(.12)));vU.assign(vec4(positionLocal.x,h,k.z,da));return cameraProjectionMatrix.mul(cameraViewMatrix.mul(vec4(mix(q.xyz,p,step(.01,da)),1)))})();
  m.colorNode=Fn(()=>{const t=U.zeit,x=vU.x,h=vU.y,sd=vU.z.mul(7.3),n1=S.r.sample(vec2(x.mul(.11).add(sd),h.mul(.16).sub(t.mul(.31)))).rg.sub(.5),n2=S.r.sample(vec2(x.mul(.26).add(sd.mul(1.7)),h.mul(.31).sub(t.mul(.72))).add(n1.mul(.10))).ba.sub(.5),xx=x.add(n1.x.mul(1.1).add(n2.x.mul(.55)).mul(h.mul(1.3).add(.12))),br=mix(.80,.10,pow(h,.85)),k_=smoothstep(br,br.mul(.15),abs(xx)).mul(smoothstep(1,.55,h.add(n2.y.mul(.55)))).mul(smoothstep(0,.07,h)).toVar(),heiss=k_.mul(float(1.15).sub(h.mul(.75))).toVar();
   return funkeln(mix(vec3(.75,.10,.010),mix(vec3(1.9,.62,.09),vec3(2.4,1.65,.65),smoothstep(.55,1,heiss)),smoothstep(.12,.55,heiss)).mul(k_).mul(U.fensterHell.mul(1.7)).mul(vU.w))})();
  const me=new T.Mesh(g,m);me.name='Flammen';me.frustumCulled=false;me.renderOrder=25;szene.add(me);effekte.flammen=me}
 {const quellen=[...stadt.info.flammen.filter(f=>f[4]>.4)],N=9,g=tafel(quellen.length*N),q2=[],m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),q=attribute('quelle','vec4'),vU=varying(vec3(0),'vGfU');for(const f of quellen)for(let i=0;i<N;i++)q2.push(f[0],f[1]+.1,f[2],nr(f[5]));inst(g,'quelle',q2,4);
  m.vertexNode=Fn(()=>{const i=instanceIndex,h1=hash(i),h2=hash(i.add(97)),h3=hash(i.add(733)),da=effekte.an.element(q.w.toInt()),l=fract(U.zeit.mul(mix(.34,.62,h1)).add(h2)).toVar(),a=h3.mul(6.28).add(l.mul(3)),p=q.xyz.add(vec3(cos(a).mul(l.mul(.42).add(.08)),l.mul(mix(1.1,2.3,h2)),sin(a).mul(l.mul(.42).add(.08)))).add(vec3(U.wind.x,0,U.wind.z).mul(l.mul(l).mul(.6)));vU.assign(vec3(positionLocal.xy,l.oneMinus().mul(step(h3,.75)).mul(da)));return cameraProjectionMatrix.mul(zurKamera(p,positionLocal.xy.mul(mix(.010,.020,h3)).mul(step(.01,da))))})();
  m.colorNode=Fn(()=>funkeln(vec3(2.6,.95,.22).mul(smoothstep(1,.2,length(vU.xy))).mul(vU.z).mul(U.fensterHell.mul(1.6))))();const me=new T.Mesh(g,m);me.name='Funkenflug';me.frustumCulled=false;me.renderOrder=29;szene.add(me)}
}
// Blitze: von der Kugel des Funkenturms zu den vier Elektroden, kleine Entladungen auf der Kugel, lange Blitze in den Himmel. effekte.blitz = 0..1
function blitze(szene){
 const K=stadt.info.kugel,n=18,A=[],B=[],r=zufall(77),R=K[3],an=(a,b,z,art)=>{A.push(...a,z);B.push(...b,art)};
 stadt.info.elektroden.forEach((e,i)=>{for(let j=0;j<2;j++){const d=new T.Vector3(e[0]-K[0],(e[1]-K[1])*.35,e[2]-K[2]).normalize();an([K[0]+d.x*R,K[1]+d.y*R,K[2]+d.z*R],e,i*3.7+j*1.9,0)}});
 for(let i=0;i<14;i++){const d=new T.Vector3(r()-.5,r()-.4,r()-.5).normalize(),l=1.4+r()*2.6;an([K[0]+d.x*R,K[1]+d.y*R,K[2]+d.z*R],[K[0]+d.x*(R+l)+(r()-.5)*1.5,K[1]+d.y*(R+l)+(r()-.5)*1.5,K[2]+d.z*(R+l)+(r()-.5)*1.5],20+i*2.3,1)}
 for(let i=0;i<4;i++){const a=r()*6.28;an([K[0],K[1]+R,K[2]],[K[0]+Math.cos(a)*(9+r()*8),K[1]+15+r()*14,K[2]+Math.sin(a)*(9+r()*8)],70+i*5.1,2)}
 const p=[],ix=[];for(let i=0;i<=n;i++){p.push(i/n,-1,0,i/n,1,0);if(i)ix.push(i*2-2,i*2-1,i*2,i*2-1,i*2+1,i*2)}
 const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);inst(g,'von',A,4);inst(g,'bis',B,4);g.instanceCount=A.length/4;
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending,side:T.DoubleSide}),a=attribute('von','vec4'),b=attribute('bis','vec4'),vU=varying(vec3(0),'vBlU');
 m.vertexNode=Fn(()=>{
  const tk=floor(U.zeit.mul(select(b.w.lessThan(.5),float(17),float(13))).add(a.w)).toVar(),sd=a.w.mul(131).add(tk.mul(17)).toVar(),L=length(b.xyz.sub(a.xyz)).toVar(),ort=s=>{const i=floor(s.mul(n).add(.5)),h=k=>hash(sd.add(i.mul(7.0)).add(k).toUint()).sub(.5),z=sin(s.mul(3.1416)).mul(L).mul(.16);return mix(a.xyz,b.xyz,s).add(vec3(h(11),h(311),h(911)).mul(z).mul(1.6)).add(vec3(0,sin(s.mul(3.1416)).mul(L).mul(select(b.w.lessThan(.5),float(.10),float(0))),0))};
  const s=positionLocal.x,P=ort(s).toVar(),Q=ort(s.add(1/n)).sub(ort(s.sub(1/n))).toVar(),V=P.sub(cameraPosition).toVar(),q=normalize(cross(Q,V)),da=step(select(b.w.lessThan(.5),float(.30),select(b.w.lessThan(1.5),float(.45),float(.80))),hash(sd.add(5).toUint())).mul(effekte.blitz),w=float(.05).add(length(V).mul(.0021)).mul(select(b.w.greaterThan(1.5),float(1.7),float(1)));
  vU.assign(vec3(positionLocal.y,s,da));return cameraProjectionMatrix.mul(cameraViewMatrix.mul(vec4(P.add(q.mul(positionLocal.y.mul(w).mul(step(.02,da)).mul(3))),1)))})();
 m.colorNode=Fn(()=>{const x=abs(vU.x),k=smoothstep(.34,.05,x).mul(3.2).add(pow(max(float(1).sub(x),0),2.4).mul(.55));return funkeln(mix(vec3(.45,.55,1.5),vec3(1.5,1.6,1.9),smoothstep(.34,.05,x)).mul(k).mul(vU.z).mul(U.fensterHell.mul(1.6)))})();
 const me=new T.Mesh(g,m);me.name='Blitze';me.frustumCulled=false;me.renderOrder=31;szene.add(me);
 // Lichtschein der Kugel
 const m2=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),v2=varying(vec2(0),'vKuU'),o=uniform(new T.Vector3(K[0],K[1],K[2]));m2.vertexNode=Fn(()=>{const v=zurKamera(o,positionLocal.xy.mul(R*7)).toVar();v.z.addAssign(R*1.3);v2.assign(positionLocal.xy);return cameraProjectionMatrix.mul(v)})();
 m2.colorNode=Fn(()=>{const l=length(v2),f=float(1).add(sin(U.zeit.mul(23)).mul(.06)).add(sin(U.zeit.mul(37)).mul(.05)),k=smoothstep(.172,.155,l).mul(1.6).add(pow(max(float(1).sub(l),0),3).mul(.55)).add(pow(max(float(1).sub(l.mul(2.4)),0),2).mul(.8));return schein(mix(vec3(.55,.62,1.35),vec3(1.7,1.55,1.35),smoothstep(.22,.10,l)).mul(k).mul(f).mul(effekte.blitz).mul(U.fensterHell.mul(1.6)))})();
 const k2=new T.Mesh(new T.PlaneGeometry(2,2),m2);k2.name='Funkenkugel';k2.frustumCulled=false;k2.renderOrder=30;szene.add(k2);W.takt.push(()=>{me.visible=k2.visible=effekte.blitz.value>.01});effekte.blitze=me;
}
// Motten: kreisen um die sechs naechsten brennenden Lampen
function motten(szene){
 const NL=6,JE=7,la=uniformArray([...Array(NL)].map(()=>new T.Vector4(0,-99,0,0)),'vec4'),g=tafel(NL*JE),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec3(0),'vMoU');
 m.vertexNode=Fn(()=>{const i=instanceIndex.toInt(),L=la.element(i.div(JE)).toVar(),h1=hash(instanceIndex),h2=hash(instanceIndex.add(57)),h3=hash(instanceIndex.add(911)),t=U.zeit.mul(mix(1.6,3.4,h1)).add(h2.mul(40)),r=mix(.22,.75,h3).mul(sin(t.mul(.37).add(h1.mul(9))).mul(.35).add(1)),c=L.xyz.add(vec3(cos(t).mul(r),sin(t.mul(1.37).add(h3.mul(6))).mul(r).mul(.55).sub(.05),sin(t.mul(.91).add(h2.mul(5))).mul(r))),fl=abs(sin(U.zeit.mul(mix(31,44,h2)).add(h1.mul(20)))).mul(.7).add(.3);vU.assign(vec3(positionLocal.xy,L.w));return cameraProjectionMatrix.mul(zurKamera(c,positionLocal.xy.mul(vec2(mix(.014,.024,h3).mul(fl),.010)).mul(step(.02,L.w))))})();
 m.colorNode=Fn(()=>funkeln(vec3(1.0,.80,.52).mul(smoothstep(1,.2,length(vU.xy))).mul(vU.z).mul(U.fensterHell.mul(.9))))();const me=new T.Mesh(g,m);me.name='Motten';me.frustumCulled=false;me.renderOrder=29;szene.add(me);let z=0;
 W.takt.push(dt=>{if((z-=dt)>0)return;z=.4;const k=W.kamera.position,l=stadt.info.lampen.filter(l=>l[3]<3&&(l[4]?U.strom.value:U.lampen.value)>.12&&(l[0]-k.x)**2+(l[2]-k.z)**2<484).map(l=>[(l[0]-k.x)**2+(l[2]-k.z)**2,l]).sort((a,b)=>a[0]-b[0]);for(let i=0;i<NL;i++){const q=l[i]?.[1];la.array[i].set(q?.[0]??0,q?.[1]??-99,q?.[2]??0,q?1:0)}});
}
function voegel(szene){
 // Koerper + Fluegel aus wenigen Dreiecken; x = Spannweite (-1..1), Schlag im Vertex-Shader
 const p=[],f=[],ix=[],t=(l,ff)=>{const o=p.length/3;l.forEach(v=>p.push(...v));f.push(...ff);for(let i=1;i<l.length-1;i++)ix.push(o,o+i,o+i+1)};
 const W_=[.045,.040,.042],G_=[.040,.036,.040],S_=[.025,.022,.025],O=[.05,.04,.04];
 for(const s of [-1,1]){t([[s*.05,.02,-.10],[s*.05,.02,.10],[s*.48,.02,.07],[s*.48,.02,-.13]],[...G_,...G_,...G_,...G_]);t([[s*.48,.02,-.13],[s*.48,.02,.07],[s*.86,.02,.08]],[...G_,...G_,...G_]);t([[s*.48,.02,-.13],[s*.86,.02,.08],[s*1.0,.02,.13]],[...G_,...S_,...S_])}
 const kp=[[0,.0,-.30],[.055,.0,-.16],[.075,-.01,.0],[.04,0,.18],[0,0,.24]];for(const s of [-1,1])for(let i=0;i<4;i++){const a=kp[i],b=kp[i+1];t([[s*a[0],a[1],a[2]],[s*b[0],b[1],b[2]],[0,.055,b[2]],[0,.055,a[2]]],[...W_,...W_,...W_,...W_]);t([[s*a[0],a[1],a[2]],[0,-.075,a[2]],[0,-.075,b[2]],[s*b[0],b[1],b[2]]],[...W_,...W_,...W_,...W_])}
 t([[-.012,0,-.29],[.012,0,-.29],[0,-.008,-.37]],[...O,...O,...O]);t([[-.03,.01,.22],[.03,.01,.22],[.075,.01,.36],[-.075,.01,.36]],[...W_,...W_,...W_,...W_]);
 const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('feder',new T.Float32BufferAttribute(f,3));g.setIndex(ix);
 const r=zufall(12),bahn=[],art=[],O_=[[0,1,19,7],[-34,-20,10,5],[-28,42,8,6],[4,54,9,5],[52,-2,13,4],[-60,20,11,4]];for(const [x,z,h,n] of O_)for(let i=0;i<n;i++){bahn.push(x+(r()-.5)*16,h+(r()-.3)*9,z+(r()-.5)*16,5+r()*15);art.push(r()*6.28,(r()<.5?-1:1)*(6.5+r()*4),r(),.36+r()*.12)}
 inst(g,'bahn',bahn,4);inst(g,'art',art,4);g.instanceCount=bahn.length/4;
 const m=new T.MeshStandardNodeMaterial({roughness:.8,metalness:0,side:T.DoubleSide}),b=attribute('bahn','vec4'),k=attribute('art','vec4');
 m.positionNode=Fn(()=>{
  const t=U.zeit,w=k.x.add(t.mul(k.y).div(b.w)).toVar(),gl=smoothstep(-.35,.25,sin(t.mul(.42).add(k.z.mul(30)))),s=t.mul(23).add(k.x.mul(9)).toVar(),q=positionLocal.toVar(),sp=abs(q.x),hub=sin(s).mul(gl).mul(.55).add(.10),hub2=sin(s.sub(.9)).mul(gl).mul(.45).sub(.10);
  const y=min(sp,.48).mul(hub).add(max(sp.sub(.48),0).mul(hub.add(hub2)));q.y.addAssign(y.sub(sin(s).mul(gl).mul(.05)));q.mulAssign(k.w.mul(.66));
  const kipp=float(24).div(b.w).mul(.42).min(.75),vz=k.y.sign(),ck=cos(kipp),sk=sin(kipp).mul(vz),q1=vec3(q.x.mul(ck).sub(q.y.mul(sk)),q.x.mul(sk).add(q.y.mul(ck)),q.z);
  const fw=vec2(sin(w).negate(),cos(w)).mul(vz),re=vec2(fw.y,fw.x.negate()).negate(),c=vec3(b.x.add(cos(w).mul(b.w)),b.y.add(sin(t.mul(.37).add(k.x)).mul(1.4)),b.z.add(sin(w).mul(b.w)));
  const P=vec3(c.x.add(re.x.mul(q1.x)).sub(fw.x.mul(q1.z)),c.y.add(q1.y),c.z.add(re.y.mul(q1.x)).sub(fw.y.mul(q1.z))).toVar();normalLocal.assign(normalize(vec3(re.x.mul(sk.negate()),1,re.y.mul(sk.negate()))));positionPrevious.assign(P);return P})();
 const fa=varying(attribute('feder','vec3'),'vFeder');m.colorNode=fa.mul(.9);
 const me=new T.Mesh(g,m);me.name='Fledermaeuse';me.frustumCulled=false;szene.add(me);effekte.voegel=me;
}
function staub(szene){
 const n=260,g=tafel(n),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vStaub'),vH=varying(float(0),'vStaubH');
 m.vertexNode=Fn(()=>{const i=instanceIndex,h1=hash(i),h2=hash(i.add(911)),h3=hash(i.add(3777)),K=vec3(17,6,17),t=U.zeit,tl=t.mul(mix(1,.2,effekte.nacht)),dr=vec3(U.wind.x.mul(tl).mul(.42),sin(tl.mul(.35).add(h1.mul(40))).mul(.5),U.wind.z.mul(tl).mul(.42)).add(vec3(sin(tl.mul(.7).add(h2.mul(30))),0,cos(tl.mul(.6).add(h3.mul(30)))).mul(.35)),q=vec3(h1,h2,h3).mul(K).add(dr),c=mod(q.sub(cameraPosition),K).sub(K.mul(.5)).toVar(),d=length(c),v=zurKamera(cameraPosition.add(c),positionLocal.xy.mul(mix(.006,.013,h2).mul(mix(1,4.2,effekte.nacht)))).toVar();
  vU.assign(positionLocal.xy);const V=normalize(c),gegen=pow(max(dot(V,U.sonne),0),3).mul(1.5).add(.12),blink=smoothstep(.35,1,sin(t.mul(mix(.9,1.7,h3)).add(h1.mul(50))));vH.assign(mix(gegen,step(.62,h3).mul(blink).mul(1.4),effekte.nacht).mul(smoothstep(8.5,5.5,d)).mul(smoothstep(.5,1.4,d)));return cameraProjectionMatrix.mul(v)})();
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
  const i=instanceIndex,h1=hash(i.add(5)),h2=hash(i.add(311)),h3=hash(i.add(1777)),h4=hash(i.add(4099)),t=U.zeit.add(h4.mul(90)).toVar(),a1=t.mul(.34).add(h1.mul(50)),a2=t.mul(.93).add(h2.mul(40)),b1=t.mul(.29).add(h3.mul(60)),b2=t.mul(.81).add(h1.mul(30));
  const wo=vec2(h1,h2).mul(K).add(vec2(sin(a1).mul(1.7).add(sin(a2).mul(.75)),cos(b1).mul(1.7).add(sin(b2).mul(.75)))),rel=mod(wo.sub(cameraPosition.xz),K).sub(K/2).toVar(),xz=cameraPosition.xz.add(rel).toVar(),v=normalize(vec2(cos(a1).mul(.58).add(cos(a2).mul(.70)),sin(b1).mul(-.49).add(cos(b2).mul(.61))).add(1e-4)).toVar();
  const wiese=smoothstep(.22,.5,G.gras.sample(xz.add(128).div(256)).level(0).r),da=wiese.mul(smoothstep(K/2,K/2-3,length(rel))).mul(effekte.nacht.oneMinus()),gr=mix(.050,.078,h4).mul(da).toVar(),y=G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r.add(.42).add(sin(t.mul(.8).add(h3.mul(20))).mul(.28)).add(sin(t.mul(7.3)).mul(.05));
  const schlag=sin(t.mul(mix(36,48,h2))).mul(.5).add(.5).mul(smoothstep(-.75,-.35,sin(t.mul(1.1).add(h2.mul(9))))),w=mix(.12,1.32,schlag).toVar(),q=positionLocal.toVar(),x=q.x.mul(cos(w)),h=q.y.add(abs(q.x).mul(sin(w)));
  const P=vec3(xz.x.add(v.y.mul(x).add(v.x.mul(q.z)).mul(gr)),y.add(h.mul(gr)),xz.y.add(v.x.negate().mul(x).add(v.y.mul(q.z)).mul(gr))).toVar();
  vF.assign(select(h3.lessThan(.34),vec3(1,.80,.16),select(h3.lessThan(.60),vec3(.95,.95,.90),select(h3.lessThan(.82),vec3(.22,.42,.95),vec3(.92,.30,.07)))));normalLocal.assign(vec3(0,1,0));positionPrevious.assign(P);return P})();
 const c=mix(mix(vF.mul(vF).mul(.62),vec3(.035,.025,.02),smoothstep(.72,.90,vR)),vec3(.03,.025,.02),step(1.5,vR));m.colorNode=c;m.emissiveNode=c.mul(U.sonneFarbe).mul(.02);
 const me=new T.Mesh(g,m);me.name='Schmetterlinge';me.frustumCulled=false;szene.add(me);effekte.falter=me;W.takt.push(()=>{me.visible=W.zeit==='mittag'||W.zeit==='abendrot'});
}
// Goldene Funken fuer Siegel und Truhe
const FN=90,fo=uniform(new T.Vector3()),ft=uniform(-99),fs=uniform(1);
export function funken(p,s=1){fo.value.copy(p);ft.value=W.t;fs.value=s;effekte.funken.visible=true}
function funkenBau(szene){
 const g=tafel(FN),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vFunkeU'),vA=varying(float(0),'vFunkeA');
 m.vertexNode=Fn(()=>{const i=instanceIndex,a=hash(i).mul(6.283),h2=hash(i.add(71)),h3=hash(i.add(733)),l=U.zeit.sub(ft).sub(h3.mul(.35)).div(mix(1.3,2.6,h2)).toVar(),t=clamp(l,0,1),r=mix(.25,1.35,h2).mul(fs).mul(float(1).sub(exp_(t.mul(-3.2)))),c=fo.add(vec3(cos(a.add(t.mul(2.2))).mul(r),t.mul(mix(1.2,3.1,h3)).mul(fs).sub(t.mul(t).mul(1.1)),sin(a.add(t.mul(2.2))).mul(r)));vU.assign(positionLocal.xy);vA.assign(step(0,l).mul(smoothstep(1,.55,l)).mul(sin(U.zeit.mul(17).add(h2.mul(40))).mul(.3).add(.7)));return cameraProjectionMatrix.mul(zurKamera(c,positionLocal.xy.mul(mix(.03,.075,h3))))})();
 m.colorNode=Fn(()=>{const u=abs(vU),st=max(float(1).sub(length(vU)),0),k=smoothstep(.16,0,min(u.x,u.y)).mul(st);return funkeln(vec3(1,.62,.20).mul(pow(st,3).mul(3).add(k.mul(1.5))).mul(vA).mul(U.sonneFarbe.r.mul(.18).add(.45)))})();
 const me=new T.Mesh(g,m);me.name='Funken';me.frustumCulled=false;me.renderOrder=31;me.visible=false;szene.add(me);effekte.funken=me;W.takt.push(()=>{if(me.visible&&W.t-ft.value>3.4)me.visible=false});
}
// Lichtball mit Schweif: loest sich im Finale aus der Turmkugel und schwebt in einer Spirale um den Turm zum Ziel
const LN=170,LD=2.5,lz=uniform(new T.Vector3()),lp=uniform(new T.Vector2()),lt=uniform(-99);
export function lichtbahn(ziel){const k=stadt.info.kugel,x=ziel.x-k[0],z=ziel.z-k[2];lz.value.copy(ziel);lp.value.set(Math.atan2(x,z),Math.hypot(x,z));lt.value=W.t;effekte.bahn.visible=true}
function bahnBau(szene){
 const I=stadt.info.kugel,m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vBahnU'),vF=varying(vec3(0),'vBahnF');
 m.vertexNode=Fn(()=>{
  const i=instanceIndex,k=i.toFloat().div(LN).toVar(),spaet=k.mul(1.15).toVar(),t=U.zeit.sub(lt).sub(spaet).toVar(),u=clamp(t.div(LD),0,1),w=u.mul(u).mul(float(3).sub(u.mul(2))).toVar(),a=lp.x.add(float(1).sub(w).mul(7.6)),r=mix(3.3,lp.y,smoothstep(.5,1,w)),zu=vec3(hash(i.add(5)),hash(i.add(301)),hash(i.add(911))).sub(.5);
  const P=vec3(float(I[0]).add(sin(a).mul(r)),mix(float(I[1]),lz.y,w),float(I[2]).add(cos(a).mul(r))).add(zu.mul(spaet.mul(1.7).add(.04))).sub(vec3(0,spaet.mul(spaet).mul(.8),0)),kopf=step(k,.024);
  vU.assign(positionLocal.xy);vF.assign(mix(vec3(1,.90,.66),vec3(1,.50,.16),k).mul(step(0,t)).mul(smoothstep(LD+.7,LD,t)).mul(mix(pow(float(1).sub(k),1.6).mul(sin(U.zeit.mul(21).add(zu.x.mul(80))).mul(.4).add(.6)),.5,kopf)));
  return cameraProjectionMatrix.mul(zurKamera(P,positionLocal.xy.mul(mix(mix(.24,.09,k),.75,kopf))))})();
 m.colorNode=Fn(()=>funkeln(vF.mul(pow(max(float(1).sub(length(vU)),0),2.4)).mul(4.2)))();
 const me=new T.Mesh(tafel(LN),m);me.name='Lichtbahn';me.frustumCulled=false;me.renderOrder=32;me.visible=false;szene.add(me);effekte.bahn=me;W.takt.push(()=>{if(me.visible&&W.t-lt.value>LD+2.2)me.visible=false});
}
// Schlagfunken: spritzen bei jedem Hammerschlag flach zur Seite, fallen im Bogen und huepfen einmal auf dem Boden (zwei Schlaege gleichzeitig unterwegs)
const SF=70,so=uniform(new T.Vector3(0,-99,0)),sh=uniform(.9),st0=uniform(-99),st1=uniform(-99);let schlagNr=0;
export function schlagfunken(){(schlagNr++%2?st1:st0).value=W.t;effekte.schlag.visible=true}
function schlagBau(szene){
 const I=stadt.info.hammer;so.value.set(...I.p);sh.value=I.p[1]-3.03;
 const g=tafel(SF*2),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending,side:T.DoubleSide}),vU=varying(vec3(0),'vSchlag');
 m.vertexNode=Fn(()=>{
  const i=instanceIndex,b=i.toFloat().mod(2),h1=hash(i),h2=hash(i.add(171)),h3=hash(i.add(733)),h4=hash(i.add(2011)),l=U.zeit.sub(mix(st0,st1,b)).toVar(),d=mix(.28,.95,h2).toVar(),a=h1.mul(6.283),v=mix(1.3,4.6,h3).toVar(),vy=mix(-.2,2.5,h4.mul(h4)).toVar();
  const ort=t_=>{const t=max(t_,0),y=vy.mul(t).sub(t.mul(t).mul(4.9)).toVar(),tb=vy.add(vy.mul(vy).add(sh.mul(19.6)).sqrt()).div(9.8),n=max(t.sub(tb),0),hy=select(n.greaterThan(0),n.mul(1.5).sub(n.mul(n).mul(4.9)).max(0).sub(sh),y),r=v.mul(t.sub(n.mul(.55)));return so.add(vec3(cos(a).mul(r),hy.add(.02),sin(a).mul(r)))};
  const P=ort(l).toVar(),Q=ort(l.sub(.022)).toVar(),R=normalize(P.sub(Q).add(vec3(1e-4,1e-4,0))).toVar(),V=normalize(P.sub(cameraPosition)),q=normalize(cross(R,V)),an=step(0,l).mul(step(l,d)).toVar(),br=mix(.0045,.009,h4).add(length(P.sub(cameraPosition)).mul(.0007));
  vU.assign(vec3(positionLocal.xy,an.mul(float(1).sub(l.div(d)))));return cameraProjectionMatrix.mul(cameraViewMatrix.mul(vec4(mix(Q,P,positionLocal.y.mul(.5).add(.5)).add(q.mul(positionLocal.x.mul(br).mul(an))),1)))})();
 m.colorNode=Fn(()=>funkeln(mix(vec3(2.2,.55,.08),vec3(3.2,1.9,.75),vU.z).mul(smoothstep(1,.3,abs(vU.x))).mul(smoothstep(0,.35,vU.z)).mul(U.fensterHell.mul(1.6))))();
 const me=new T.Mesh(g,m);me.name='Schlagfunken';me.frustumCulled=false;me.renderOrder=29;me.visible=false;szene.add(me);effekte.schlag=me;W.takt.push(()=>{if(me.visible&&W.t-Math.max(st0.value,st1.value)>1.1)me.visible=false});
}
// Futter fliegt im Bogen vom Forscher zum Stoffmon
let futter=null;const _m4=new T.Matrix4(),_v3=new T.Vector3(),_q4=new T.Quaternion(),_e3=new T.Euler(),_s3=new T.Vector3();
export function futterFlug(von,nach,farbe){futter.t=0;futter.von.copy(von);futter.nach.copy(nach);futter.mesh.material.color.set(farbe);futter.mesh.visible=true}
function futterBau(szene){
 const n=26,m=new T.InstancedMesh(new T.IcosahedronGeometry(1,0),new T.MeshStandardNodeMaterial({roughness:.55,flatShading:true}),n);m.frustumCulled=false;m.visible=false;m.name='Futter';m.castShadow=true;szene.add(m);futter={mesh:m,t:0,von:new T.Vector3(),nach:new T.Vector3()};const r=zufall(5),K=[...Array(n)].map(()=>[r()*.22,(r()-.5)*.17,(r()-.5)*.17,(r()-.5)*.17,.016+r()*.020,r()*9,r()*9]);
 W.takt.push(dt=>{const f=futter;if(!m.visible)return;f.t+=dt;if(f.t>1.5){m.visible=false;return}K.forEach((k,i)=>{const u=klemm_((f.t-k[0])/.62),w=1-Math.pow(1-u,1.4),h=Math.sin(u*Math.PI)*.42;_v3.lerpVectors(f.von,f.nach,w);_v3.x+=k[1]*u;_v3.y+=h+k[2]*u-Math.max(0,f.t-k[0]-.62)**2*4;_v3.z+=k[3]*u;const s=k[4]*(u<=0?0:1)*(f.t-k[0]>.62?Math.max(0,1-(f.t-k[0]-.62)*2.2):1);_q4.setFromEuler(_e3.set(k[5]*f.t*3,k[6]*f.t*2,0));m.setMatrixAt(i,_m4.compose(_v3,_q4,_s3.setScalar(Math.max(s,1e-5))))});m.instanceMatrix.needsUpdate=true});
}
const klemm_=v=>v<0?0:v>1?1:v;
// Feuerwerk: Farben wie echte Salze (Natrium gelb, Kupfer gruenblau, Strontium rot, Calcium orange, Barium gruen). ort 'feld' = ueber dem Testfeld, 'foto' = niedriger und dahinter (Foto-Ort h_rakete), sonst im Blickfeld
const RAK=12,JE=132,fw={m:uniformArray([...Array(RAK)].map(()=>new T.Vector4(0,-500,0,-99)),'vec4'),f:uniformArray([...Array(RAK)].map(()=>new T.Vector3(1,1,1)),'vec3'),bis:0,naechste:0,nr:0,ort:'',takt:1};
const SALZ=[[1,.62,.10],[.12,.85,.55],[1,.13,.07],[1,.36,.08],[.30,1,.22],[.16,.42,1]];
export function feuerwerk(dauer=34,ort='',takt=1){fw.bis=W.t+dauer;fw.naechste=W.t+.4;fw.ort=ort;fw.takt=takt;fw.mesh.visible=true}
function feuerwerkBau(szene){
 const n=RAK*JE,g=tafel(n),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec4(0),'vFwU'),vF=varying(vec3(0),'vFwF');
 m.vertexNode=Fn(()=>{
  const i=instanceIndex.toInt().toVar(),r=i.div(JE).toVar(),k=i.sub(r.mul(JE)).toFloat().toVar(),M=fw.m.element(r).toVar(),t=U.zeit.sub(M.w).toVar(),h1=hash(i.add(17)),h2=hash(i.add(4711)),h3=hash(i.add(977));
  const steig=step(t,0).mul(step(k,11.5)).toVar(),co=h1.mul(2).sub(1).toVar(),si=float(1).sub(co.mul(co)).max(0).sqrt(),w=h2.mul(6.283),ri=vec3(si.mul(cos(w)),co,si.mul(sin(w))).mul(mix(10,13,h3).mul(M.y.mul(.0045).add(.85))).toVar();
  const lauf=z=>z.add(1.15).sub(k.mul(.013)).div(1.15).clamp(0,1),ort=z=>{const u=lauf(z).toVar(),p=z.max(0).toVar();return mix(M.xyz.add(ri.mul(float(1).sub(exp_(p.mul(-2.1))))).sub(vec3(0,p.mul(p).mul(.85),0)),vec3(M.x.add(sin(u.mul(9)).mul(.25)),mix(3,M.y,float(1).sub(pow(float(1).sub(u),1.8))),M.z),steig)};   // Ort zur Zeit z: steigende Rakete mit Schweif, danach die Funken
  const tp=t.max(0).toVar(),le=smoothstep(mix(1.7,2.7,h3),mix(.6,1.2,h3),tp),fl=sin(U.zeit.mul(mix(19,31,h1)).add(h2.mul(50))).mul(.45).add(.55),hell=select(steig.greaterThan(.5),float(.5).mul(step(.001,lauf(t))).mul(float(1).sub(k.div(12))),step(0,t).mul(le).mul(mix(1,fl,smoothstep(.5,1.4,tp)))).toVar(),gr=mix(mix(.36,.25,smoothstep(0,2,tp)),mix(.32,.16,k.div(12)),steig).toVar();
  vF.assign(mix(mix(fw.f.element(r),vec3(1,.92,.8),exp_(tp.mul(-7))),vec3(1,.55,.2),steig).mul(hell));
  // Lichtspur: vom Ort kurz davor bis jetzt, je schneller desto laenger
  const a=cameraViewMatrix.mul(vec4(ort(t.sub(mix(.085,.055,steig))),1)).toVar(),b=cameraViewMatrix.mul(vec4(ort(t),1)).toVar(),a_=a.xy.mul(b.z.div(a.z.min(-.3))).toVar(),d=b.xy.sub(a_).toVar(),l=length(d).toVar(),ri2=select(l.greaterThan(.001),d.div(l.max(.001)),vec2(0,1)).toVar(),L=l.mul(.5).div(gr).toVar(),y=positionLocal.y.mul(L.add(1)).toVar(),v=vec4(mix(a_,b.xy,.5),b.z,1).toVar();
  v.xy.addAssign(ri2.mul(y).add(vec2(ri2.y,ri2.x.negate()).mul(positionLocal.x)).mul(gr));vU.assign(vec4(positionLocal.x,y,select(steig.mul(k).greaterThan(.5),L.negate(),L),positionLocal.y.mul(.5).add(.5)));   // L negativ: Stueck im Schweif, an beiden Enden weich
  return cameraProjectionMatrix.mul(v)})();
 m.colorNode=Fn(()=>{const L=abs(vU.z),l=length(vec2(vU.x,max(abs(vU.y).sub(L),0))),a=pow(max(float(1).sub(l),0),2.2).mul(mix(float(1),select(vU.z.lessThan(0),vU.w.mul(vU.w.oneMinus()).mul(3).pow(2),vU.w.mul(vU.w).add(.04)),smoothstep(0,1.5,L)));return funkeln(vF.mul(a).mul(4.6).div(max(U.himmel.r,.12).mul(.8).add(.35)))})();
 const me=new T.Mesh(g,m);me.name='Feuerwerk';me.frustumCulled=false;me.renderOrder=32;me.visible=false;szene.add(me);fw.mesh=me;
 const r=zufall(29);W.takt.push(()=>{if(!me.visible)return;if(W.t>fw.bis+4){me.visible=false;return}if(W.t>fw.naechste&&W.t<fw.bis){const K=W.kamera,i=fw.nr++%RAK,f=SALZ[fw.nr%SALZ.length];
  if(fw.ort==='feld')fw.m.array[i].set(84+(r()-.5)*24,34+r()*20,50+(r()-.5)*20,W.t+1.15);else if(fw.ort==='foto')fw.m.array[i].set(108+(r()-.5)*12,17+r()*9,51.5+(r()-.5)*24,W.t+1.15);
  else{K.getWorldDirection(_v3);const h=K.fov*Math.PI/360,w=Math.atan2(_v3.x,_v3.z)+(r()*2-1)*Math.atan(Math.tan(h)*K.aspect)*.82,d=58+r()*44;fw.m.array[i].set(K.position.x+Math.sin(w)*d,Math.max(30+r()*9,K.position.y+d*Math.tan(Math.asin(_v3.y)+h*(.12+r()*.6))),K.position.z+Math.cos(w)*d,W.t+1.15)}
  fw.f.array[i].set(...f);fw.naechste=W.t+(.26+r()*.5)*fw.takt;effekte.rakete?.(W.kamera.position.distanceTo(_v3.set(fw.m.array[i].x,fw.m.array[i].y,fw.m.array[i].z)))}});
}
export function effekteBau(szene){rauch(szene);feuer(szene);blitze(szene);voegel(szene);motten(szene);falter(szene);staub(szene);funkenBau(szene);schlagBau(szene);bahnBau(szene);futterBau(szene);feuerwerkBau(szene);effekte.feuerwerk=feuerwerk;szene.children.forEach(({material:m})=>{if(m?.vertexNode&&m.transparent&&!m.depthWrite)m.ohneBewegung=true});W.takt.push(()=>{effekte.nacht.value=W.zeit==='nacht'?1:0})}
