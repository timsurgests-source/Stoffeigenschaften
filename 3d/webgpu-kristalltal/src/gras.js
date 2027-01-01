// Halme und Kristallrasen: Trockene Halme ragen aus dem Schnee, am Ufer steht Schilf, in den Hallen des Salzbergs wachsen kleine Kristalle. Die Grafikkarte waehlt jedes Stueck selbst aus (Compute-Shader: Sichtfeld, Dichte, Entfernung) und zeichnet nur die sichtbaren (indirektes Zeichnen)
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,uint,hash,floor,length,smoothstep,mix,max,min,abs,sin,cos,normalize,cross,instancedArray,instanceIndex,atomicAdd,atomicStore,atomicLoad,storageStruct,struct,uniform,positionLocal,positionPrevious,varying,cameraViewMatrix,faceDirection,step,pow,clamp,positionWorld,normalLocal,cameraPosition,reflect,dot} from 'three/tsl';
import {W,U} from './welt.js';
import {S} from './schichten.js';
import {G,LAMPE} from './gelaende.js';
export const gras={stufen:[],an:true};
const STUFEN=[{d:.13,n:292,r:18.2,seg:3,hm:5,max:21000,b:.0105,streu:.13},{d:.25,n:400,r:49,seg:2,hm:4,max:26000,b:.021,streu:.26},{d:.58,n:400,r:115,seg:1,hm:3,max:26000,b:.062,streu:.5},{d:.30,n:170,r:25,kristall:1,max:1700}];
const vp=uniform(new T.Matrix4()),kam=uniform(new T.Vector3()),dichteU=uniform(1),HW=128;
const Args=struct({anzahl:'uint',instanzen:{type:'uint',atomic:true},ab:'uint',basis:'uint',erste:'uint'},'GrasArgs');
function halm(seg,hm){const p=[],ix=[],q=[];for(let k=0;k<hm;k++){const o=p.length/3;for(let i=0;i<seg;i++){p.push(-1,i/seg,k,1,i/seg,k)}p.push(0,1,k);for(let i=0;i<seg-1;i++){const a=o+i*2;ix.push(a,a+1,a+2,a+1,a+3,a+2)}const a=o+(seg-1)*2;ix.push(a,a+1,a+2)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);return g}
// Kleine Kristallgruppe: vier Saeulen und Wuerfel aus Steinsalz (je fuenf Flaechen), Hoehe der groessten = 1
function busch(){
 const p=[],n=[],ix=[],E=(x,y,z)=>new T.Vector3(x,y,z);
 for(const [x,z,b,h,kx,kz,d] of [[0,0,.15,1,.10,.06,.3],[.24,.10,.11,.62,.42,.20,1.1],[-.20,.17,.13,.42,-.35,.30,.7],[.02,-.25,.12,.24,.08,-.45,1.9]]){
  const a=E(kx,1,kz).normalize(),u=E(Math.cos(d),0,Math.sin(d)).cross(a).normalize(),v=a.clone().cross(u),o=E(x,-.06,z),P=(i,j,k)=>o.clone().addScaledVector(u,i*b).addScaledVector(v,j*b).addScaledVector(a,k*(h+.06)),f=(q,m)=>{const s=p.length/3;for(const w of q){p.push(w.x,w.y,w.z);n.push(m.x,m.y,m.z)}ix.push(s,s+1,s+2,s,s+2,s+3)},w=[[1,-1],[1,1],[-1,1],[-1,-1]];
  for(let i=0;i<4;i++){const [a0,a1]=w[i],[b0,b1]=w[(i+1)%4];f([P(b0,b1,0),P(a0,a1,0),P(a0,a1,1),P(b0,b1,1)],i%2?v.clone().multiplyScalar(i===1?1:-1):u.clone().multiplyScalar(i===0?1:-1))}
  f([P(1,-1,1),P(1,1,1),P(-1,1,1),P(-1,-1,1)].reverse(),a);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setIndex(ix);return g}
export function grasBau(szene){
 STUFEN.forEach((s,k)=>{const KR=!!s.kristall;
  const D=instancedArray(s.max,'vec4'),E=instancedArray(s.max,'vec4'),g=KR?busch():halm(s.seg,s.hm),args=new T.IndirectStorageBufferAttribute(new Uint32Array([g.index.count,0,0,0,0]),5);g.setIndirect(args);
  const A=storageStruct(args,Args),mitte=uniform(new T.Vector2()),innen=k&&!KR?STUFEN[k-1].r:0;
  const leeren=Fn(()=>{atomicStore(A.get('instanzen'),uint(0))})().compute(1),fertig=Fn(()=>{const n=atomicLoad(A.get('instanzen')).toVar();atomicStore(A.get('instanzen'),min(n,uint(s.max)))})().compute(1);
  const waehle=Fn(()=>{
   const i=instanceIndex,z=vec2(float(i.mod(uint(s.n))),float(i.div(uint(s.n)))).sub(s.n/2).add(mitte).toVar(),sd=uint(z.x.add(4096)).mul(8192).add(uint(z.y.add(4096))).toVar(),r1=hash(sd).toVar(),r2=hash(sd.add(77777777)).toVar(),r3=hash(sd.add(155555555)).toVar();
   const xz=z.add(vec2(r1,r2)).mul(s.d).toVar(),di=length(xz.sub(kam.xz)).toVar();
   If(di.lessThan(s.r).and(max(abs(xz.x),abs(xz.y)).lessThan(HW-1)),()=>{
    const uv=xz.add(HW).div(HW*2).toVar(),m=G.gras.sample(uv).level(0).rgb.toVar(),aus=smoothstep(s.r,s.r*.78,di),ein=innen?smoothstep(innen*.74,innen*.98,di):float(1);
    const bw=S.r.sample(xz.mul(1/19)).level(0).toVar(),bw2=S.r.sample(xz.mul(1/7.3)).level(0).toVar(),wiese=m.r.mul(.96),hafer=m.g.mul(smoothstep(.34,.62,bw2.b.mul(.7).add(bw2.r.mul(.3)))).mul(.62),berg=step(xz.y,-59.3).mul(step(xz.x,36)),dich=(KR?m.g.mul(berg).mul(smoothstep(.20,.62,bw2.r.mul(.6).add(bw.g.mul(.4)))).mul(.66):max(wiese,hafer).mul(berg.oneMinus())).mul(aus).mul(ein).mul(dichteU);
    If(r3.lessThan(dich),()=>{
     const y=G.hoeheT.sample(xz.add(HW+.25).div(HW*2+.5)).level(0).r.toVar(),c=vp.mul(vec4(xz.x,y.add(.2),xz.y,1)).toVar(),w=c.w.add(1.1);
     If(c.w.greaterThan(-.6).and(abs(c.x).lessThan(w)).and(abs(c.y).lessThan(w)),()=>{
      const q=atomicAdd(A.get('instanzen'),uint(1)).toVar();
      If(q.lessThan(uint(s.max)),()=>{
       const sch=G.schatten.sample(uv).level(0).toVar(),gr=S.r.sample(xz.mul(1/61)).level(0).toVar(),fe=bw2,r4=hash(sd.add(911)).toVar();
       const istH=step(wiese,hafer);
       const h=KR?mix(.10,.34,pow(r4,1.7)).mul(mix(.7,1.15,m.g)):mix(mix(.20,.52,m.b).mul(mix(.62,1.25,fe.r)).mul(mix(.75,1.2,r4)),mix(.60,1.0,r4),istH);
       D.element(q).assign(vec4(xz.x,y,xz.y,KR?h:h.add(istH.mul(10))));E.element(q).assign(vec4(sch.r,sch.g,gr.b,r1.mul(.5).add(r2.mul(.5))));
      })})})})
  })().compute(s.n*s.n);
  if(KR){kristalle(szene,g,D,E);gras.stufen.push({me:g.mesh,waehle,leeren,fertig,mitte,s,args});return}
  const m=new T.MeshSSSNodeMaterial({side:T.DoubleSide,roughness:.62,metalness:0});m.specularIntensity=.32;
  const vF=varying(vec4(0),'vGras'),vN=varying(vec3(0,1,0),'vGrasN'),vL=varying(vec4(0),'vGrasL');
  m.positionNode=Fn(()=>{
   const d=D.element(instanceIndex).toVar(),e=E.element(instanceIndex).toVar(),art=floor(d.w.div(10)).toVar(),h=d.w.sub(art.mul(10)).toVar(),o=d.xyz.toVar(),t=positionLocal.y.toVar(),x=positionLocal.x.toVar(),sd=uint(abs(o.x).mul(977)).mul(uint(7919)).add(uint(abs(o.z).mul(991))).add(uint(positionLocal.z).mul(uint(65537))),ph=hash(sd).mul(6.2832).toVar(),r=hash(sd.add(5)).toVar();o.xz.addAssign(vec2(cos(ph.mul(1.7)),sin(ph.mul(1.7))).mul(r.mul(s.streu)));h.mulAssign(mix(.62,1.12,hash(sd.add(9))));
   const f=vec2(cos(ph),sin(ph)).toVar(),wv=U.wind.xz,neigung=t=>{const w=S.r.sample(o.xz.mul(1/34).sub(wv.mul(t.mul(.055)))).level(0),b=smoothstep(.25,.85,w.r.mul(.7).add(w.g.mul(.3))).mul(U.windStaerke).toVar(),fl=sin(t.mul(5.5).add(ph.mul(3)).add(o.x.mul(1.7))).mul(.06).mul(b.add(.3));return [f.mul(r.mul(.55).add(.12)).add(wv.mul(b.mul(.85).add(.06))).add(vec2(f.y,f.x.negate()).mul(fl)),b]};
   const [le_,boe]=neigung(U.zeit),le=le_.toVar(),alt=k===0?neigung(U.zeit.sub(U.dt))[0].toVar():null; // Neigung am Halmende (Anteil der Hoehe)
   const zu=o.xz.sub(U.held.xz),zd=length(zu).div(U.druck),dr=smoothstep(.85,.15,zd).mul(smoothstep(1.4,.3,abs(o.y.sub(U.held.y))));le.assign(mix(le,zu.div(zd.max(.05)).mul(1.35),dr));if(alt)alt.assign(mix(alt,zu.div(zd.max(.05)).mul(1.35),dr));
   const l=length(le).min(1.5),hoch=h.mul(float(1).sub(l.mul(l).mul(.24))).toVar(),hf=step(.5,art).toVar();
   const y=t.mul(hoch),kr=h.mul(t.mul(t).mul(.72).add(t.mul(.28))).toVar(),aus=le.mul(kr);
   const br=float(s.b).mul(mix(1,.72,hf)).mul(mix(.75,1.3,r)).mul(float(1).sub(pow(t,1.7).mul(.92))).toVar();
   const quer=vec3(f.y.negate(),0,f.x),p=vec3(o.x.add(aus.x),o.y.add(y).sub(.02),o.z.add(aus.y)).add(quer.mul(x.mul(br))).toVar();
   const tan=normalize(vec3(le.x.mul(t.mul(1.44).add(.28)),hoch.div(h.max(.01)),le.y.mul(t.mul(1.44).add(.28)))),n=normalize(cross(quer,tan).add(quer.mul(x.mul(.55))));
   vN.assign(n);vF.assign(vec4(t,art,e.z,e.w));vL.assign(vec4(e.x,e.y,0,boe));if(alt){const v=alt.sub(le).mul(kr);positionPrevious.assign(p.add(vec3(v.x,0,v.y)))}else positionPrevious.assign(p);return p;
  })();
  m.receivedShadowPositionNode=positionWorld.add(U.sonne.mul([.08,.6,1.8][k]));   // sonst wirft der grobe Bodenschatten bei tiefer Sonne dunkle Tupfen auf ferne Halme
  const farbe=Fn(()=>{
   const t=vF.x,art=vF.y,gr=vF.z,r=vF.w,hf=step(.5,art);
   const gruen=mix(vec3(.054,.062,.015),mix(vec3(.108,.122,.028),vec3(.176,.160,.046),r),pow(t,.8)),trocken=mix(vec3(.062,.056,.018),vec3(.275,.215,.090),t),c=mix(gruen,trocken,clamp(smoothstep(.40,.80,gr).mul(.70).add(step(.78,r).mul(.55)),0,1)).toVar();
   c.assign(mix(c,mix(vec3(.075,.085,.036),mix(vec3(.36,.30,.14),vec3(.54,.42,.21),r),t),hf));
   return c;
  })().toVar();
  m.colorNode=farbe;const N=normalize(vN.mul(faceDirection).mul([.75,.55,.25][k]).add(vec3(0,[.62,.78,.95][k],0)));m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);   // ferne Halme aehnlich beleuchtet wie der Boden
  m.aoNode=vL.x.mul(mix([.35,.5,.85][k],1,vF.x));m.emissiveNode=farbe.mul(vL.y.mul(vL.y)).mul(LAMPE).mul(U.lampen).mul(.8);
  m.thicknessColorNode=farbe.mul(vec3(1.15,1.2,.55)).mul(smoothstep(.05,.7,vF.x));m.thicknessDistortionNode=float(.25);m.thicknessAmbientNode=float(.04);m.thicknessAttenuationNode=float(.9);m.thicknessPowerNode=float(3.2);m.thicknessScaleNode=float(1.35);
  const me=new T.Mesh(g,m);me.name='Gras '+k;me.frustumCulled=false;me.receiveShadow=true;me.castShadow=false;szene.add(me);
  gras.stufen.push({me,waehle,leeren,fertig,mitte,s,args});
 });
 gras.dichte=dichteU;const mm=new T.Matrix4();
 W.takt.push(()=>{const c=W.kamera;c.updateMatrixWorld();mm.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse);vp.value.copy(mm);kam.value.copy(c.position);
  for(const q of gras.stufen){if(!q.me.visible)continue;q.mitte.value.set(Math.floor(c.position.x/q.s.d),Math.floor(c.position.z/q.s.d));W.R.compute(q.leeren);W.R.compute(q.waehle);W.R.compute(q.fertig)}});
}

// Kristallrasen in den Hallen: hier verstecken sich die Stoffmon. Wo der Forscher geht, leuchten die Kristalle auf
function kristalle(szene,g,D,E){
 const m=new T.MeshBasicNodeMaterial({side:T.DoubleSide}),vK=varying(vec4(0),'vKristall'),vN=varying(vec3(0,1,0),'vKristallN'),vL=varying(vec2(0),'vKristallL');
 m.positionNode=Fn(()=>{
  const d=D.element(instanceIndex).toVar(),e=E.element(instanceIndex).toVar(),sd=uint(abs(d.x).mul(977)).mul(uint(7919)).add(uint(abs(d.z).mul(991))),w=hash(sd).mul(6.2832).toVar(),r=hash(sd.add(5)).toVar(),c=cos(w),s=sin(w),h=d.w,dreh=v=>vec3(v.x.mul(c).sub(v.z.mul(s)),v.y,v.x.mul(s).add(v.z.mul(c))),q=dreh(positionLocal);
  const p=d.xyz.add(vec3(q.x.mul(h.mul(.8).add(.05)),q.y.mul(h),q.z.mul(h.mul(.8).add(.05)))).toVar();
  vN.assign(dreh(normalLocal));vK.assign(vec4(positionLocal.y,r,hash(sd.add(9)),length(d.xyz.sub(U.held)).sub(.35)));vL.assign(e.xy);positionPrevious.assign(p);return p;
 })();
 m.colorNode=Fn(()=>{
  const N=normalize(vN),V=normalize(positionWorld.sub(cameraPosition)),R=reflect(V,N).toVar(),co=clamp(dot(V,N).negate(),0,1),t=clamp(vK.x,0,1),a=vK.z.mul(6.283),r=vK.y;
  const c=mix(mix(vec3(.94,.84,.80),vec3(.95,.60,.51),step(.38,r)),vec3(.90,.42,.33),step(.80,r)).toVar(),warm=vec3(1.05,.77,.68).mul(U.grube),l=warm.mul(N.y.mul(.30).add(.62).add(t.mul(t).mul(.55))).add(vec3(22,16.4,11).mul(U.grube).mul(vL.y.mul(vL.y)).mul(N.y.mul(.35).add(.65))).add(vec3(.062,.066,.088).mul(U.fensterHell));
  const blitz=pow(max(dot(R,normalize(vec3(cos(a),1.2,sin(a)))),0),90).mul(1.6).add(pow(co.oneMinus(),4).mul(.34)).mul(warm),nah=smoothstep(1.9,.1,vK.w).mul(sin(U.zeit.mul(3.1).add(a)).mul(.18).add(.82));
  return c.mul(l).mul(t.mul(.75).add(.40)).add(blitz.mul(t.mul(.7).add(.3))).add(c.mul(vec3(1.25,.86,.72)).mul(nah).mul(t.mul(.8).add(.35)).mul(U.fensterHell).mul(1.5))})();
 const me=new T.Mesh(g,m);me.name='Kristallrasen';me.frustumCulled=false;szene.add(me);g.mesh=me;
}
