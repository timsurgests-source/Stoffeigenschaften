// Lebendige Kleinigkeiten: Rauch und Dampf, Moewen, Leuchtfeuer, schwebender Staub (nachts Gluehwuermchen)
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,attribute,varying,positionLocal,positionPrevious,positionView,positionWorld,normalLocal,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,screenUV,mix,max,min,abs,sin,cos,fract,floor,smoothstep,pow,length,dot,normalize,clamp,hash,instanceIndex,step,select,uniform,mod} from 'three/tsl';
import {W,U,zufall} from './welt.js';
import {S} from './schichten.js';
import {TZ,tiefeZu} from './wasser.js';
import {himmelGrob,nebelFarbe,nebelMenge} from './himmel.js';
import {stadt} from './stadt.js';
export const effekte={nacht:uniform(0)};
const tafel=n=>{const q=new T.InstancedBufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));q.setIndex([0,1,2,0,2,3]);q.instanceCount=n;return q};
const inst=(g,n,a,w)=>g.setAttribute(n,new T.InstancedBufferAttribute(new Float32Array(a),w));
// Tafel, die zur Kamera schaut: Mitte in Welt-, Ecken in Kamera-Koordinaten
const zurKamera=(mitte,ecke)=>{const c=cameraViewMatrix.mul(vec4(mitte,1)).toVar();c.xy.addAssign(ecke);return c};
function rauch(szene){
 const Q=[],r=zufall(3),inf=stadt.info,an=(p,art,s)=>{const n=art===2?9:art?16:11;for(let i=0;i<n;i++)Q.push(p[0],p[1],p[2],s,(i+r()*.6)/n,art,r(),r())};
 (inf.schlote||[]).forEach((p,i)=>{const gross=p[3]>.9;if(gross)an(p,1,1.25);else if(i%2===0)an(p,0,p[3])});
 for(const p of [[30,11.0,52.6],[30,11.0,56.8]])an(p,1,1.0);for(const p of [[30.2,3.0,53.8],[32.0,3.0,56.2]])an(p,2,.62);   // Schwaden aus dem Dach der Siederei
 const n=Q.length/8,g=tafel(n),a=[],b=[];for(let i=0;i<n;i++){a.push(...Q.slice(i*8,i*8+4));b.push(...Q.slice(i*8+4,i*8+8))}inst(g,'quelle',a,4);inst(g,'art',b,4);
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false}),q=attribute('quelle','vec4'),k=attribute('art','vec4'),vU=varying(vec2(0),'vRauchU'),vA=varying(vec4(0),'vRauchA'),vP=varying(vec3(0),'vRauchP'),vT=varying(float(0),'vRauchT');
 m.vertexNode=Fn(()=>{
  const innen=k.y.sub(1).max(0),kd=k.y.min(1),dauer=mix(9,13,kd),l=fract(U.zeit.div(dauer).add(k.x)).toVar(),w=U.wind.xz,h=l.mul(mix(4.2,8.5,kd)).mul(float(1).sub(l.mul(.35))),zug=l.mul(l).mul(mix(6.5,8,kd)).add(l.mul(1.0)).mul(innen.mul(.93).oneMinus()),wb=vec2(sin(l.mul(7).add(k.z.mul(40)).add(U.zeit.mul(.6))),cos(l.mul(6).add(k.w.mul(40)).add(U.zeit.mul(.5)))).mul(l.mul(.75));
  const c=vec3(q.x.add(w.x.mul(zug)).add(wb.x),q.y.add(h),q.z.add(w.y.mul(zug)).add(wb.y)).toVar(),gr=mix(.26,1.95,pow(l,.75)).mul(mix(1,1.7,kd)).mul(q.w.mul(.5).add(.6)),wi=k.z.mul(6.28).add(l.mul(k.w.sub(.5)).mul(2.6)),co=cos(wi),si=sin(wi),e=positionLocal.xy,ec=vec2(e.x.mul(co).sub(e.y.mul(si)),e.x.mul(si).add(e.y.mul(co))).mul(gr),v=zurKamera(c,ec).toVar();
  vU.assign(positionLocal.xy);vA.assign(vec4(l,k.y,k.z,k.w));vP.assign(c);vT.assign(v.z);return cameraProjectionMatrix.mul(v)})();
 const e=Fn(()=>{
  const l=vA.x,u=vU,d=dot(u,u),sp=vec2(vA.z,vA.w).mul(3),n1=S.r.sample(u.mul(.17).add(sp).add(vec2(0,l.mul(.20)))),n2=S.r.sample(u.mul(.46).add(sp.mul(1.7)).sub(vec2(0,l.mul(.42)))),nn=n1.r.mul(.5).add(n1.b.mul(.25)).add(n2.g.mul(.25)).toVar(),form=smoothstep(.62,-.25,d.mul(.92).add(nn.sub(.5).mul(2.3)));
  const weich=clamp(vT.sub(tiefeZu(TZ.sample(screenUV).level(0).r)).div(.9),0,1),al=form.mul(smoothstep(1,.55,d)).mul(smoothstep(0,.10,l)).mul(pow(float(1).sub(l),1.35)).mul(mix(.20,.34,vA.y.min(1))).mul(weich);
  const V=normalize(vP.sub(cameraPosition)),gegen=pow(max(dot(V,U.sonne),0),4),li=U.sonneFarbe.mul(u.y.mul(.07).add(nn.sub(.5).mul(.22)).add(.13).add(gegen.mul(.45))).add(himmelGrob(vec3(0,1,0)).mul(1.35)),in_=vA.y.sub(1).max(0),far=mix(vec3(.34,.32,.31),vec3(.92,.93,.94),vA.y.min(1)).mul(mix(vec3(1),vec3(.34,.24,.16),in_));
  return vec4(mix(far.mul(li).mul(.62),nebelFarbe(V),nebelMenge(vP,cameraPosition)),al)})().toVar();
 m.colorNode=e.rgb;m.opacityNode=e.a;const me=new T.Mesh(g,m);me.name='Rauch';me.frustumCulled=false;me.renderOrder=26;szene.add(me);effekte.rauch=me;
}
function moewen(szene){
 // Koerper + Fluegel aus wenigen Dreiecken; x = Spannweite (-1..1), Schlag im Vertex-Shader
 const p=[],f=[],ix=[],t=(l,ff)=>{const o=p.length/3;l.forEach(v=>p.push(...v));f.push(...ff);for(let i=1;i<l.length-1;i++)ix.push(o,o+i,o+i+1)};
 const W_=[.95,.95,.94],G_=[.55,.58,.62],S_=[.06,.06,.07],O=[.95,.55,.10];
 for(const s of [-1,1]){t([[s*.05,.02,-.10],[s*.05,.02,.10],[s*.48,.02,.07],[s*.48,.02,-.13]],[...G_,...G_,...G_,...G_]);t([[s*.48,.02,-.13],[s*.48,.02,.07],[s*.86,.02,.08]],[...G_,...G_,...G_]);t([[s*.48,.02,-.13],[s*.86,.02,.08],[s*1.0,.02,.13]],[...G_,...S_,...S_])}
 const kp=[[0,.0,-.30],[.055,.0,-.16],[.075,-.01,.0],[.04,0,.18],[0,0,.24]];for(const s of [-1,1])for(let i=0;i<4;i++){const a=kp[i],b=kp[i+1];t([[s*a[0],a[1],a[2]],[s*b[0],b[1],b[2]],[0,.055,b[2]],[0,.055,a[2]]],[...W_,...W_,...W_,...W_]);t([[s*a[0],a[1],a[2]],[0,-.075,a[2]],[0,-.075,b[2]],[s*b[0],b[1],b[2]]],[...W_,...W_,...W_,...W_])}
 t([[-.012,0,-.29],[.012,0,-.29],[0,-.008,-.37]],[...O,...O,...O]);t([[-.03,.01,.22],[.03,.01,.22],[.075,.01,.36],[-.075,.01,.36]],[...W_,...W_,...W_,...W_]);
 const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('feder',new T.Float32BufferAttribute(f,3));g.setIndex(ix);
 const r=zufall(12),bahn=[],art=[],O_=[[-40,10,15,8],[-23,3,19,6],[-30,-97,33,6],[-60,-10,14,5],[4,-20,17,4]];for(const [x,z,h,n] of O_)for(let i=0;i<n;i++){bahn.push(x+(r()-.5)*16,h+(r()-.3)*9,z+(r()-.5)*16,9+r()*24);art.push(r()*6.28,(r()<.35?-1:1)*(4.6+r()*2.4),r(),.8+r()*.35)}
 inst(g,'bahn',bahn,4);inst(g,'art',art,4);g.instanceCount=bahn.length/4;
 const m=new T.MeshStandardNodeMaterial({roughness:.8,metalness:0,side:T.DoubleSide}),b=attribute('bahn','vec4'),k=attribute('art','vec4');
 m.positionNode=Fn(()=>{
  const t=U.zeit,w=k.x.add(t.mul(k.y).div(b.w)).toVar(),gl=smoothstep(-.35,.25,sin(t.mul(.42).add(k.z.mul(30)))),s=t.mul(9.5).add(k.x.mul(9)).toVar(),q=positionLocal.toVar(),sp=abs(q.x),hub=sin(s).mul(gl).mul(.55).add(.10),hub2=sin(s.sub(.9)).mul(gl).mul(.45).sub(.10);
  const y=min(sp,.48).mul(hub).add(max(sp.sub(.48),0).mul(hub.add(hub2)));q.y.addAssign(y.sub(sin(s).mul(gl).mul(.05)));q.mulAssign(k.w.mul(.66));
  const kipp=float(24).div(b.w).mul(.42).min(.75),vz=k.y.sign(),ck=cos(kipp),sk=sin(kipp).mul(vz),q1=vec3(q.x.mul(ck).sub(q.y.mul(sk)),q.x.mul(sk).add(q.y.mul(ck)),q.z);
  const fw=vec2(sin(w).negate(),cos(w)).mul(vz),re=vec2(fw.y,fw.x.negate()).negate(),c=vec3(b.x.add(cos(w).mul(b.w)),b.y.add(sin(t.mul(.37).add(k.x)).mul(1.4)),b.z.add(sin(w).mul(b.w)));
  const P=vec3(c.x.add(re.x.mul(q1.x)).sub(fw.x.mul(q1.z)),c.y.add(q1.y),c.z.add(re.y.mul(q1.x)).sub(fw.y.mul(q1.z))).toVar();normalLocal.assign(normalize(vec3(re.x.mul(sk.negate()),1,re.y.mul(sk.negate()))));positionPrevious.assign(P);return P})();
 const fa=varying(attribute('feder','vec3'),'vFeder');m.colorNode=fa.mul(.9);m.emissiveNode=fa.mul(U.sonneFarbe).mul(.035);
 const me=new T.Mesh(g,m);me.name='Moewen';me.frustumCulled=false;szene.add(me);effekte.moewen=me;W.takt.push(()=>{me.visible=W.zeit!=='nacht'});
}
function leuchtfeuer(szene){
 const L=stadt.info.leuchtfeuer,o=uniform(new T.Vector3(...L)),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending,side:T.DoubleSide}),g=new T.CylinderGeometry(1,.02,1,28,1,true);g.rotateX(Math.PI/2);g.translate(0,0,.5);
 const vL=varying(float(0),'vStrahl'),n=100,ma=new T.Group();ma.position.set(...L);for(const s of [0,Math.PI]){const x=new T.Mesh(g,m);x.scale.set(5.2,3.6,n);x.rotation.y=s;x.frustumCulled=false;x.renderOrder=28;ma.add(x)}
 m.positionNode=Fn(()=>{vL.assign(positionLocal.z);return positionLocal})();
 m.colorNode=Fn(()=>{const V=normalize(positionWorld.sub(cameraPosition)),l=vL;const nn=normalize(cross_(positionWorld)),f=pow(abs(dot(nn,V)),3);return vec4(vec3(1,.80,.50).mul(f).mul(pow(float(1).sub(l),2.2)).mul(smoothstep(0,.02,l)).mul(U.lampen.mul(U.lampen)).mul(.085),1)})();
 szene.add(ma);W.takt.push(dt=>{ma.rotation.y+=dt*.42;ma.visible=U.lampen.value>.3});effekte.feuer=ma;
}
import {dFdx,dFdy,cross,exp as exp_} from 'three/tsl';
const cross_=p=>cross(dFdx(p),dFdy(p));
function staub(szene){
 const n=260,g=tafel(n),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vStaub'),vH=varying(float(0),'vStaubH');
 m.vertexNode=Fn(()=>{const i=instanceIndex,h1=hash(i),h2=hash(i.add(911)),h3=hash(i.add(3777)),K=vec3(17,6,17),t=U.zeit,tl=t.mul(mix(1,.2,effekte.nacht)),dr=vec3(U.wind.x.mul(tl).mul(.42),sin(tl.mul(.35).add(h1.mul(40))).mul(.5),U.wind.z.mul(tl).mul(.42)).add(vec3(sin(tl.mul(.7).add(h2.mul(30))),0,cos(tl.mul(.6).add(h3.mul(30)))).mul(.35)),q=vec3(h1,h2,h3).mul(K).add(dr),c=mod(q.sub(cameraPosition),K).sub(K.mul(.5)).toVar(),d=length(c),v=zurKamera(cameraPosition.add(c),positionLocal.xy.mul(mix(.006,.013,h2).mul(mix(1,4.2,effekte.nacht)))).toVar();
  vU.assign(positionLocal.xy);const V=normalize(c),gegen=pow(max(dot(V,U.sonne),0),3).mul(1.5).add(.12),blink=smoothstep(.35,1,sin(t.mul(mix(.9,1.7,h3)).add(h1.mul(50))));vH.assign(mix(gegen,step(.62,h3).mul(blink).mul(1.4),effekte.nacht).mul(smoothstep(8.5,5.5,d)).mul(smoothstep(.5,1.4,d)));return cameraProjectionMatrix.mul(v)})();
 m.colorNode=Fn(()=>{const l=length(vU),a=mix(smoothstep(1,.1,l),pow(max(float(1).sub(l),0),3),effekte.nacht);return vec4(mix(U.sonneFarbe.mul(.24),vec3(.85,1.3,.22),effekte.nacht).mul(a).mul(vH),1)})();
 const me=new T.Mesh(g,m);me.name='Staub';me.frustumCulled=false;me.renderOrder=29;szene.add(me);effekte.staub=me;
}
// Goldene Funken fuer Siegel und Truhe
const FN=90,fo=uniform(new T.Vector3()),ft=uniform(-99),fs=uniform(1);
export function funken(p,s=1){fo.value.copy(p);ft.value=W.t;fs.value=s;effekte.funken.visible=true}
function funkenBau(szene){
 const g=tafel(FN),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),vU=varying(vec2(0),'vFunkeU'),vA=varying(float(0),'vFunkeA');
 m.vertexNode=Fn(()=>{const i=instanceIndex,a=hash(i).mul(6.283),h2=hash(i.add(71)),h3=hash(i.add(733)),l=U.zeit.sub(ft).sub(h3.mul(.35)).div(mix(1.3,2.6,h2)).toVar(),t=clamp(l,0,1),r=mix(.25,1.35,h2).mul(fs).mul(float(1).sub(exp_(t.mul(-3.2)))),c=fo.add(vec3(cos(a.add(t.mul(2.2))).mul(r),t.mul(mix(1.2,3.1,h3)).mul(fs).sub(t.mul(t).mul(1.1)),sin(a.add(t.mul(2.2))).mul(r)));vU.assign(positionLocal.xy);vA.assign(step(0,l).mul(smoothstep(1,.55,l)).mul(sin(U.zeit.mul(17).add(h2.mul(40))).mul(.3).add(.7)));return cameraProjectionMatrix.mul(zurKamera(c,positionLocal.xy.mul(mix(.03,.075,h3))))})();
 m.colorNode=Fn(()=>{const u=abs(vU),st=max(float(1).sub(length(vU)),0),k=smoothstep(.16,0,min(u.x,u.y)).mul(st);return vec4(vec3(1,.62,.20).mul(pow(st,3).mul(3).add(k.mul(1.5))).mul(vA).mul(U.sonneFarbe.r.mul(.18).add(.45)),1)})();
 const me=new T.Mesh(g,m);me.name='Funken';me.frustumCulled=false;me.renderOrder=31;me.visible=false;szene.add(me);effekte.funken=me;W.takt.push(()=>{if(me.visible&&W.t-ft.value>3.4)me.visible=false});
}
export function effekteBau(szene){rauch(szene);moewen(szene);leuchtfeuer(szene);staub(szene);funkenBau(szene);W.takt.push(()=>{effekte.nacht.value=W.zeit==='nacht'?1:0})}
