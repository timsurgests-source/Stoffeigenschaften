// Gras: die Grafikkarte waehlt jeden Halm selbst aus (Compute-Shader: Sichtfeld, Dichte, Entfernung) und zeichnet nur die sichtbaren (indirektes Zeichnen)
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,uint,ivec2,hash,floor,fract,length,smoothstep,mix,max,min,abs,sin,cos,normalize,cross,instancedArray,instanceIndex,atomicAdd,atomicStore,atomicLoad,storageStruct,struct,uniform,positionLocal,positionPrevious,varying,cameraViewMatrix,faceDirection,step,pow,dot,select,clamp,positionWorld} from 'three/tsl';
import {W,U} from './welt.js';
import {S} from './schichten.js';
import {G} from './gelaende.js';
import {STAERKE} from './licht.js';
export const gras={stufen:[],an:true};
const STUFEN=[{d:.13,n:292,r:18.2,seg:3,hm:5,max:21000,b:.0105,streu:.13},{d:.25,n:400,r:49,seg:2,hm:4,max:26000,b:.021,streu:.26},{d:.58,n:400,r:115,seg:1,hm:3,max:26000,b:.062,streu:.5},{d:.21,n:190,r:19,blume:1,max:2600}];
const vp=uniform(new T.Matrix4()),kam=uniform(new T.Vector3()),dichteU=uniform(1),HW=128;
// farbiges Bodenlicht am Halm in eine Zahl packen (je Farbe 6 Bit, wurzelkodiert) und wieder auspacken
const packe=c=>{const q=c.div(3).clamp(0,1).sqrt().mul(63).add(.5).floor();return q.x.add(q.y.mul(64)).add(q.z.mul(4096))},entpacke=w=>{const q=vec3(w.mod(64),w.div(64).floor().mod(64),w.div(4096).floor()).div(63);return q.mul(q).mul(3)};
const Args=struct({anzahl:'uint',instanzen:{type:'uint',atomic:true},ab:'uint',basis:'uint',erste:'uint'},'GrasArgs');
function halm(seg,hm){const p=[],ix=[],q=[];for(let k=0;k<hm;k++){const o=p.length/3;for(let i=0;i<seg;i++){p.push(-1,i/seg,k,1,i/seg,k)}p.push(0,1,k);for(let i=0;i<seg-1;i++){const a=o+i*2;ix.push(a,a+1,a+2,a+1,a+3,a+2)}const a=o+(seg-1)*2;ix.push(a,a+1,a+2)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);return g}
// Bluete: Stiel + 5 Blaetter; x,y = Lage in der Bluete, z = 0 Stiel unten, 1 Stiel oben, 2 Bluete, 3 Bluetenmitte
function bluete(){const p=[-1,0,0,1,0,0,0,0,1],ix=[0,1,2];for(let k=0;k<5;k++){const a=k*Math.PI*2/5,o=p.length/3,q=(r,w,z)=>p.push(Math.cos(a+w)*r,Math.sin(a+w)*r,z);q(.12,0,3);q(.72,-.42,2);q(1,-.14,2);q(1,.14,2);q(.72,.42,2);ix.push(o,o+1,o+2,o,o+2,o+3,o,o+3,o+4)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);return g}
// Das Neonfeld: die Rispen des hohen Grases glimmen von selbst, je nach Stelle rot-orange wie Neon, violett wie Argon oder gelbgruen wie Chlor. Boeen laufen als hellere Wellen hindurch
export const feldFarbe=xz=>{const a=S.r.sample(xz.mul(1/43).add(.13)).level(0).r,b=S.r.sample(xz.mul(1/29).add(.61)).level(0).r;return mix(mix(vec3(1.0,.16,.035),vec3(.34,.10,1.0),smoothstep(.44,.54,a)),vec3(.42,1.0,.10),smoothstep(.60,.70,b))};
const neonhalm=(xz,t,art,r,boe,k)=>{const p=sin(U.zeit.mul(.7).add(xz.x.mul(.31)).add(xz.y.mul(.23))).mul(.22).add(.78);return feldFarbe(xz).mul(pow(t,2.6)).mul(step(.5,art)).mul(r.mul(r).mul(1.5).add(.12)).mul(boe.mul(1.1).add(.45)).mul(p).mul(U.fensterHell.mul(U.lampen).mul(3.4*k))};
export function grasBau(szene){
 STUFEN.forEach((s,k)=>{const BL=!!s.blume;
  const D=instancedArray(s.max,'vec4'),E=instancedArray(s.max,'vec4'),g=BL?bluete():halm(s.seg,s.hm),args=new T.IndirectStorageBufferAttribute(new Uint32Array([g.index.count,0,0,0,0]),5);g.setIndirect(args);
  const A=storageStruct(args,Args),mitte=uniform(new T.Vector2()),innen=k&&!BL?STUFEN[k-1].r:0;
  const leeren=Fn(()=>{atomicStore(A.get('instanzen'),uint(0))})().compute(1),fertig=Fn(()=>{const n=atomicLoad(A.get('instanzen')).toVar();atomicStore(A.get('instanzen'),min(n,uint(s.max)))})().compute(1);
  const waehle=Fn(()=>{
   const i=instanceIndex,z=vec2(float(i.mod(uint(s.n))),float(i.div(uint(s.n)))).sub(s.n/2).add(mitte).toVar(),sd=uint(z.x.add(4096)).mul(8192).add(uint(z.y.add(4096))).toVar(),r1=hash(sd).toVar(),r2=hash(sd.add(77777777)).toVar(),r3=hash(sd.add(155555555)).toVar();
   const xz=z.add(vec2(r1,r2)).mul(s.d).toVar(),di=length(xz.sub(kam.xz)).toVar();
   If(di.lessThan(s.r).and(max(abs(xz.x),abs(xz.y)).lessThan(HW-1)),()=>{
    const uv=xz.add(HW).div(HW*2).toVar(),m=G.gras.sample(uv).level(0).rgb.toVar(),aus=smoothstep(s.r,s.r*.78,di),ein=innen?smoothstep(innen*.74,innen*.98,di):float(1);
    const bw=S.r.sample(xz.mul(1/19)).level(0).toVar(),bw2=S.r.sample(xz.mul(1/7.3)).level(0).toVar(),wiese=m.r.mul(.96),hafer=m.g.mul(smoothstep(.34,.62,bw2.b.mul(.7).add(bw2.r.mul(.3)))).mul(.62),dich=(BL?m.r.mul(smoothstep(.50,.74,bw.g.mul(.6).add(bw2.r.mul(.4)))).mul(.62):max(wiese,hafer)).mul(aus).mul(ein).mul(dichteU);
    If(r3.lessThan(dich),()=>{
     const y=G.hoeheT.sample(xz.add(HW+.25).div(HW*2+.5)).level(0).r.toVar(),c=vp.mul(vec4(xz.x,y.add(.2),xz.y,1)).toVar(),w=c.w.add(1.1);
     If(c.w.greaterThan(-.6).and(abs(c.x).lessThan(w)).and(abs(c.y).lessThan(w)),()=>{
      const q=atomicAdd(A.get('instanzen'),uint(1)).toVar();
      If(q.lessThan(uint(s.max)),()=>{
       const sch=G.licht.sample(uv).level(0).toVar(),gr=S.r.sample(xz.mul(1/61)).level(0).toVar(),fe=bw2,r4=hash(sd.add(911)).toVar();
       const istH=step(wiese,hafer),sorte=floor(bw.b.mul(1.7).add(r4.mul(.75)).mul(3)).toVar();
       const h=mix(mix(.20,.52,m.b).mul(mix(.62,1.25,fe.r)).mul(mix(.75,1.2,r4)),mix(.60,1.0,r4),BL?0:istH).toVar();
       D.element(q).assign(vec4(xz.x,y,xz.y,BL?h.add(sorte.mul(10)):h.add(istH.mul(10))));E.element(q).assign(vec4(sch.a,packe(sch.rgb),gr.b,r1.mul(.5).add(r2.mul(.5))));
      })})})})
  })().compute(s.n*s.n);
  if(BL){blumen(szene,g,D,E);gras.stufen.push({me:g.mesh,waehle,leeren,fertig,mitte,s,args});return}
  const m=new T.MeshSSSNodeMaterial({side:T.DoubleSide,roughness:.62,metalness:0});m.specularIntensity=.32;
  const vF=varying(vec4(0),'vGras'),vN=varying(vec3(0,1,0),'vGrasN'),vL=varying(vec4(0),'vGrasL'),vG=varying(vec4(0),'vGrasG');
  m.positionNode=Fn(()=>{
   const d=D.element(instanceIndex).toVar(),e=E.element(instanceIndex).toVar(),art=floor(d.w.div(10)).toVar(),h=d.w.sub(art.mul(10)).toVar(),o=d.xyz.toVar(),t=positionLocal.y.toVar(),x=positionLocal.x.toVar(),sd=uint(abs(o.x).mul(977)).mul(uint(7919)).add(uint(abs(o.z).mul(991))).add(uint(positionLocal.z).mul(uint(65537))),ph=hash(sd).mul(6.2832).toVar(),r=hash(sd.add(5)).toVar();o.xz.addAssign(vec2(cos(ph.mul(1.7)),sin(ph.mul(1.7))).mul(r.mul(s.streu)));h.mulAssign(mix(.62,1.12,hash(sd.add(9))));
   const f=vec2(cos(ph),sin(ph)).toVar(),wv=U.wind.xz,neigung=t=>{const w=S.r.sample(o.xz.mul(1/34).sub(wv.mul(t.mul(.055)))).level(0),b=smoothstep(.25,.85,w.r.mul(.7).add(w.g.mul(.3))).mul(U.windStaerke).toVar(),fl=sin(t.mul(5.5).add(ph.mul(3)).add(o.x.mul(1.7))).mul(.06).mul(b.add(.3));return [f.mul(r.mul(.55).add(.12)).add(wv.mul(b.mul(.85).add(.06))).add(vec2(f.y,f.x.negate()).mul(fl)),b]};
   const [le_,boe]=neigung(U.zeit),le=le_.toVar(),alt=k===0?neigung(U.zeit.sub(U.dt))[0].toVar():null; // Neigung am Halmende (Anteil der Hoehe)
   const hz=o.xz.sub(U.held.xz).toVar(),zu=hz.sub(U.gasse.mul(clamp(dot(hz,U.gasse).div(dot(U.gasse,U.gasse).max(.01)),0,1))).toVar(),zd=length(zu).div(U.druck),dr=smoothstep(.85,.15,zd).mul(smoothstep(1.4,.3,abs(o.y.sub(U.held.y))));h.mulAssign(float(1).sub(dr.mul(.92).mul(step(.1,length(U.gasse)))));le.assign(mix(le,zu.div(zd.max(.05)).mul(1.35),dr));if(alt)alt.assign(mix(alt,zu.div(zd.max(.05)).mul(1.35),dr));
   const l=length(le).min(1.5),hoch=h.mul(float(1).sub(l.mul(l).mul(.24))).toVar(),hf=step(.5,art).toVar();
   const y=t.mul(hoch),kr=h.mul(t.mul(t).mul(.72).add(t.mul(.28))).toVar(),aus=le.mul(kr);
   const br=float(s.b).mul(mix(1,.72,hf)).mul(mix(.75,1.3,r)).mul(float(1).sub(pow(t,1.7).mul(.92))).toVar();
   const quer=vec3(f.y.negate(),0,f.x),p=vec3(o.x.add(aus.x),o.y.add(y).sub(.02),o.z.add(aus.y)).add(quer.mul(x.mul(br))).toVar();
   const tan=normalize(vec3(le.x.mul(t.mul(1.44).add(.28)),hoch.div(h.max(.01)),le.y.mul(t.mul(1.44).add(.28)))),n=normalize(cross(quer,tan).add(quer.mul(x.mul(.55))));
   vN.assign(n);vF.assign(vec4(t,art,e.z,e.w));vL.assign(vec4(entpacke(e.y),e.x));vG.assign(vec4(o.xz,boe,ph));if(alt){const v=alt.sub(le).mul(kr);positionPrevious.assign(p.add(vec3(v.x,0,v.y)))}else positionPrevious.assign(p);return p;
  })();
  m.receivedShadowPositionNode=positionWorld.add(U.sonne.mul([.08,.6,1.8][k]));   // sonst wirft der grobe Bodenschatten bei tiefer Sonne dunkle Tupfen auf ferne Halme
  const farbe=Fn(()=>{
   const t=vF.x,art=vF.y,gr=vF.z,r=vF.w,hf=step(.5,art);
   const gruen=mix(vec3(.052,.070,.015),mix(vec3(.098,.142,.028),vec3(.160,.178,.046),r),pow(t,.8)),trocken=mix(vec3(.060,.058,.018),vec3(.255,.215,.095),t),c=mix(gruen,trocken,clamp(smoothstep(.45,.85,gr).mul(.55).add(step(.86,r).mul(.5)),0,1)).toVar();
   c.assign(mix(c,mix(vec3(.075,.085,.036),mix(vec3(.30,.33,.16),vec3(.52,.46,.26),r),t),hf));
   return c;
  })().toVar();
  m.colorNode=farbe;const N=normalize(vN.mul(faceDirection).mul([.75,.55,.25][k]).add(vec3(0,[.62,.78,.95][k],0)));m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);   // ferne Halme aehnlich beleuchtet wie der Boden
  m.aoNode=vL.w.mul(mix([.35,.5,.85][k],1,vF.x));m.emissiveNode=farbe.mul(vL.xyz.mul(U.lampen.mul(STAERKE*.8))).add(neonhalm(vG.xy,vF.x,vF.y,vF.w,vG.z,[1,1.1,1.5][k]));
  m.thicknessColorNode=farbe.mul(vec3(1.15,1.2,.55)).mul(smoothstep(.05,.7,vF.x));m.thicknessDistortionNode=float(.25);m.thicknessAmbientNode=float(.04);m.thicknessAttenuationNode=float(.9);m.thicknessPowerNode=float(3.2);m.thicknessScaleNode=float(1.35);
  const me=new T.Mesh(g,m);me.name='Gras '+k;me.frustumCulled=false;me.receiveShadow=true;me.castShadow=false;szene.add(me);
  gras.stufen.push({me,waehle,leeren,fertig,mitte,s,args});
 });
 gras.dichte=dichteU;const mm=new T.Matrix4();
 W.takt.push(()=>{const c=W.kamera;c.updateMatrixWorld();mm.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse);vp.value.copy(mm);kam.value.copy(c.position);
  for(const q of gras.stufen){if(!q.me.visible)continue;q.mitte.value.set(Math.floor(c.position.x/q.s.d),Math.floor(c.position.z/q.s.d));W.R.compute(q.leeren);W.R.compute(q.waehle);W.R.compute(q.fertig)}});
}

function blumen(szene,g,D,E){
 const m=new T.MeshSSSNodeMaterial({side:T.DoubleSide,roughness:.7,metalness:0});m.specularIntensity=.25;const vA=varying(vec4(0),'vBlume'),vN=varying(vec3(0,1,0),'vBlumeN'),vL=varying(vec4(0),'vBlumeL');
 m.positionNode=Fn(()=>{
  const d=D.element(instanceIndex).toVar(),e=E.element(instanceIndex).toVar(),art=floor(d.w.div(10)).toVar(),h=d.w.sub(art.mul(10)).mul(1.12).add(.07).toVar(),q=positionLocal.toVar(),sd=uint(abs(d.x).mul(977)).mul(uint(7919)).add(uint(abs(d.z).mul(991))),ph=hash(sd).mul(6.2832).toVar(),r=hash(sd.add(5)).toVar();
  const wv=U.wind.xz,w=S.r.sample(d.xz.mul(1/34).sub(wv.mul(U.zeit.mul(.055)))).level(0),boe=smoothstep(.25,.85,w.r.mul(.7).add(w.g.mul(.3))).mul(U.windStaerke),le=vec2(cos(ph),sin(ph)).mul(.16).add(wv.mul(boe.mul(.42))).add(vec2(sin(U.zeit.mul(3.1).add(ph)),cos(U.zeit.mul(2.7).add(ph))).mul(.035)).toVar();
  const o=vec3(d.x.add(le.x.mul(h)),d.y.add(h),d.z.add(le.y.mul(h))).toVar(),n=normalize(vec3(le.x.mul(1.4).add(U.sonne.x.mul(.45)),1,le.y.mul(1.4).add(U.sonne.z.mul(.45)))).toVar(),a=normalize(cross(n,vec3(0,0,1))),b=cross(n,a),gr=mix(.016,.027,r).mul(select(art.equal(2),float(1.35),float(1)));
  const kopf=step(1.5,q.z),rad=length(q.xy),bl=o.add(a.mul(q.x).add(b.mul(q.y)).mul(gr)).add(n.mul(rad.mul(rad).mul(gr).mul(.35))),st=select(q.z.greaterThan(.5),o,vec3(d.x.add(q.x.mul(.0035)),d.y,d.z)),p=mix(st,bl,kopf).toVar();
  vA.assign(vec4(q.z,art,r,rad));vN.assign(mix(vec3(0,1,0),n,kopf));vL.assign(vec4(entpacke(e.y),e.x));positionPrevious.assign(p);return p;
 })();
 const farbe=Fn(()=>{const art=vA.y,k=step(1.5,vA.x),f=select(art.equal(0),vec3(.82,.80,.74),select(art.equal(1),vec3(.86,.58,.04),select(art.equal(2),vec3(.78,.075,.03),select(art.equal(3),vec3(.40,.20,.66),vec3(.78,.30,.46))))),mi=select(art.equal(2),vec3(.03,.02,.02),vec3(.75,.48,.05));return mix(vec3(.07,.12,.03),mix(f,mi,smoothstep(.42,.2,vA.w)),k)})().toVar();
 m.colorNode=farbe;m.normalNode=normalize(cameraViewMatrix.mul(vec4(normalize(vN.mul(faceDirection).add(vec3(0,.5,0))),0)).xyz);m.aoNode=vL.w;m.emissiveNode=farbe.mul(vL.xyz.mul(U.lampen.mul(STAERKE*.8)));
 m.thicknessColorNode=farbe;m.thicknessDistortionNode=float(.2);m.thicknessAmbientNode=float(.05);m.thicknessAttenuationNode=float(.9);m.thicknessPowerNode=float(2.5);m.thicknessScaleNode=float(1.1);
 const me=new T.Mesh(g,m);me.name='Blumen';me.frustumCulled=false;me.receiveShadow=true;szene.add(me);g.mesh=me;
}
