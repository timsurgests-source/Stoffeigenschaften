// Figuren von Astra: je Figur ein Netz mit starren Knochen, alle teilen Material und Knochenspeicher
import * as T from 'three/webgpu';
import {Fn,If,attribute,varying,vec2,vec3,vec4,float,mat3,storage,uniform,positionLocal,positionPrevious,normalLocal,normalWorldGeometry,positionWorld,cameraPosition,cameraViewMatrix,normalize,dot,max,min,mix,pow,smoothstep,step,abs,clamp,reflect,length,uv,select,cameraProjectionMatrix} from 'three/tsl';
import {W,U,GLUT,lade} from './welt.js';
import {S} from './schichten.js';
import {netzLaden} from './netze.js';
import {bodenLicht} from './gelaende.js';
import {kreisWert,STAERKE} from './licht.js';
import {himmelFarbe,himmelGrob} from './himmel.js';
import {stadt} from './stadt.js';
import {spiegeln,ueberBoden,H as BODEN} from './spiegel.js';
export const figuren={liste:[],leucht:uniform(1),szene:null};   // szene = gerade gezeichneter Raum (Hafen oder Trennlabor)
const PLATZ=1536;let N,D,jetzt,vorher,JB,VB,mat,mat2,naechst=0,flecken;
const objekt=(v,k,art)=>uniform(v,art).onObjectUpdate(({object})=>object.userData[k]);
function material(){
 const m=new T.MeshStandardNodeMaterial(),ab=objekt(0,'ab','uint'),gr=objekt(1,'gr'),lam=objekt(new T.Vector4(0,1,0,0),'lampe'),platz=objekt(new T.Vector3(),'platz'),info=attribute('info','vec4'),vT=varying(attribute('ton','vec4'),'vTon'),vA=varying(info.y,'vStoff'),vL=varying(vec3(0),'vLage'),vOrt=varying(vec3(0),'vOrtLicht');
 const J=storage(jetzt,'mat4',PLATZ).toReadOnly(),V_=storage(vorher,'mat4',PLATZ).toReadOnly();
 m.positionNode=Fn(()=>{const k=info.x.mul(255).add(.5).toUint().add(ab).toVar(),M=J.element(k).toVar(),q=vec4(positionLocal,1).toVar();vL.assign(positionLocal.mul(gr));const L=select(platz.z.greaterThan(.5),bodenLicht(platz.xy,2).rgb,vec3(1,.74,.46).mul(lam.w)).mul(U.lampen.mul(STAERKE)).toVar();vOrt.assign(mix(L,vec3(dot(L,vec3(.30,.55,.15))),.22).div(max(max(L.r,max(L.g,L.b)).div(.42),1).pow(.72)));normalLocal.assign(normalize(mat3(M).mul(normalLocal)));positionPrevious.assign(V_.element(k).mul(q).xyz);return M.mul(q).xyz})();
 const art=vA.mul(255).toVar(),ist=k=>smoothstep(.75,.25,abs(art.sub(k))),NW=normalize(normalWorldGeometry),V=normalize(positionWorld.sub(cameraPosition)),nv=clamp(dot(NW,V).negate(),0,1);
 const korn=S.r.sample(vL.xy.mul(3.1).add(vL.z.mul(2.3))).toVar(),c=pow(vT.rgb,vec3(2.2)).mul(mix(float(1),korn.r.mul(.34).add(.84),ist(0).add(ist(3)).min(1))).toVar();
 m.colorNode=c.mul(mix(float(1),.35,ist(5).add(ist(6)).min(1)));m.metalnessNode=ist(4).mul(.95);m.aoNode=vT.a;
 m.roughnessNode=float(.88).sub(ist(1).mul(.36)).sub(ist(2).mul(.46)).sub(ist(3).mul(.36).mul(korn.g.mul(.6).add(.7))).sub(ist(4).mul(.58)).sub(ist(5).mul(.80)).sub(ist(7).mul(.74)).clamp(.06,1);
 m.emissiveNode=Fn(()=>{
  const rand=pow(float(1).sub(nv),4).toVar(),him=himmelGrob(normalize(NW.add(vec3(0,.35,0)))).toVar(),e=c.mul(him).mul(rand.mul(1.1)).mul(vT.a).toVar(); // Stoff faengt am Rand Licht
  e.addAssign(c.mul(vec3(1,.30,.16)).mul(him.mul(.10).add(U.sonneFarbe.mul(smoothstep(-.35,.5,dot(NW,U.sonne)).mul(.018)))).mul(ist(1)).mul(vT.a));              // Haut
  const R=reflect(V,NW).toVar();R.y.assign(abs(R.y));e.addAssign(himmelFarbe(R).mul(float(.04).add(pow(float(1).sub(nv),5).mul(.9))).mul(ist(5)));e.addAssign(c.mul(himmelGrob(NW.negate().add(vec3(0,.6,0)))).mul(.75).mul(ist(5)));
  e.addAssign(c.mul(ist(6)).mul(figuren.leucht));e.addAssign(c.mul(ist(7)).mul(figuren.leucht).mul(.22));
  // Lampenlicht: Farbe und Staerke aus dem Bodenlicht am Standort (dort sind Schatten schon eingerechnet), Richtung aus den Lampen in der Naehe. Dicht an Neonroehren gedaempft und etwas entfaerbt, damit man Gesichter und Eigenfarben erkennt
  e.addAssign(c.mul(max(dot(NW,lam.xyz),0).mul(1.35).add(.42)).mul(vOrt).mul(vT.a));return e})();
 return m;
}
// Figuren im Spiegelbild: grobes Netz, einfaches Licht
function spiegelMaterial(){
 const m=new T.MeshBasicNodeMaterial(),ab=objekt(0,'ab','uint'),platz=objekt(new T.Vector3(),'platz'),info=attribute('info','vec4'),J=storage(jetzt,'mat4',PLATZ).toReadOnly(),vT=varying(attribute('ton','vec4'),'vTon'),vA=varying(info.y,'vStoff'),vO=varying(vec3(0),'vOrtLicht');
 m.vertexNode=Fn(()=>{const p=J.element(info.x.mul(255).add(.5).toUint().add(ab)).mul(vec4(positionLocal,1)).toVar();p.y.assign(max(p.y,BODEN-.012));vO.assign(bodenLicht(platz.xy,2).rgb.mul(U.lampen.mul(STAERKE)).add(U.sonneFarbe.mul(.25)).add(.012));return cameraProjectionMatrix.mul(cameraViewMatrix.mul(vec4(p.xyz,1)))})();
 const gl=smoothstep(.75,.25,abs(vA.mul(255).sub(6)));m.colorNode=vec4(pow(vT.rgb,vec3(2.2)).mul(vO.mul(vT.a).add(gl.mul(figuren.leucht))),1);return m}
export class Figur{
 constructor(name,o={}){
  const d=D[name];this.name=name;this.szene=o.szene||W.szene;this.hoehe=d.hoehe*(o.s||1);this.fuss=d.fuss*(o.s||1);this.hub=0;this.wurzel=new T.Group();this.wurzel.scale.setScalar(o.s||1);
  this.kn=d.knoten.map(k=>{const b=new T.Object3D();b.name=k.n;b.position.fromArray(k.t);if(k.r)b.quaternion.fromArray(k.r);if(k.s)b.scale.fromArray(k.s);return b});this.kn.forEach((b,i)=>(d.knoten[i].e<0?this.wurzel:this.kn[d.knoten[i].e]).add(b));
  this.ab=naechst;naechst+=this.kn.length;if(naechst>PLATZ)throw Error('zu viele Knochen');
  const g=N[name],k=g.userData;this.ent=new T.Matrix4().compose(new T.Vector3(...k.mi),new T.Quaternion(),new T.Vector3(k.s,k.s,k.s));
  const kug=new T.Sphere(new T.Vector3(),this.hoehe*.85),lampe=new T.Vector4(0,1,0,0),platz=this.platz=new T.Vector3(),netz=(g,ab)=>{const m=new T.Mesh(g,mat);m.name='Figur '+name;m.receiveShadow=true;m.matrixAutoUpdate=false;m.boundingSphere=kug;m.userData={ab,gr:g.userData.s,lampe,platz};this.szene.add(m);return m},m=this.netz=netz(g,this.ab);
  // grobe Stufe: fuer die Ferne und immer fuer den Schatten (Ebene 1 sieht nur die Schattenkamera)
  const g1=N[name+'_1'],k1=g1.userData;this.ab1=naechst;naechst+=this.kn.length;if(naechst>PLATZ)throw Error('zu viele Knochen');this.ent1=new T.Matrix4().compose(new T.Vector3(...k1.mi),new T.Quaternion(),new T.Vector3(k1.s,k1.s,k1.s));this.grob=netz(g1,this.ab1);this.grob.castShadow=true;this.grob.layers.set(1);this.sicht=true;
  if(this.szene===W.szene){const b=this.bild=spiegeln(new T.Mesh(g1,mat2));b.name='Spiegel '+name;b.frustumCulled=false;b.userData=this.grob.userData}
  this.misch=new T.AnimationMixer(this.wurzel);this.akt={};
  for(const c of d.clips){const spur=c.k.map(q=>q.p==='r'?new T.QuaternionKeyframeTrack(this.kn[q.b].name+'.quaternion',q.t,q.v):new T.VectorKeyframeTrack(this.kn[q.b].name+(q.p==='s'?'.scale':'.position'),q.t,q.v)),a=this.misch.clipAction(new T.AnimationClip(c.n,-1,spur));a.play();a.setEffectiveWeight(c.n==='Idle'?1:0);this.akt[c.n]=a}
  this.misch.update((o.ph??Math.random())*3);this.gew={};this.ziel='Idle';this.tempo=1;this.augen=this.kn.filter(b=>b.name.startsWith('Eye'));this.blink=Math.random()*5;this.pos=new T.Vector3();this.dreh=o.dreh||0;this.fern=o.fern||75;figuren.liste.push(this);this.neu=true;
 }
 umzug(s){this.szene=s;s.add(this.netz,this.grob);this.neu=true}                                   // in einen anderen Raum wechseln
 spiele(n){if(n!==this.ziel&&this.akt[n]){this.ziel=n;this.akt[n].reset().play()}}
 takt(dt){
  if(this.szene!==(figuren.szene||W.szene)){this.da=false;this.neu=true;return}
  const w=this.wurzel,k=W.kamera.position,weit=k.distanceTo(this.pos),da=weit<this.fern&&this.sicht;this.da=da;const nah=weit<(this.nah||15);this.netz.visible=da&&nah;this.grob.visible=da;if(this.bild)this.bild.visible=da&&weit<32&&this.pos.y<BODEN+4;if(nah)this.grob.layers.disable(0);else this.grob.layers.enable(0);if(!da&&!this.neu)return;
  w.position.copy(this.pos);w.position.y+=this.hub;w.rotation.y=this.dreh;this.platz.set(this.pos.x,this.pos.z,this.szene===W.szene?1:0);
  let s=0;for(const n in this.akt){const z=n===this.ziel?1:0,g=this.gew[n]=(this.gew[n]??(n==='Idle'?1:0))+((z-(this.gew[n]??(n==='Idle'?1:0)))*(1-Math.exp(-dt*(this.schnell||8))));this.akt[n].setEffectiveWeight(g);s+=g}
  if(this.akt[this.ziel])this.akt[this.ziel].timeScale=this.tempo;this.misch.update(dt);
  this.blink-=dt;const b=this.blink<.12?Math.max(.06,Math.abs(this.blink-.06)/.06):1;if(this.blink<0)this.blink=2+Math.random()*4;for(const a of this.augen)a.scale.y=b;
  w.updateMatrixWorld(true);const M=new T.Matrix4();this.kn.forEach((b,i)=>{M.multiplyMatrices(b.matrixWorld,this.ent).toArray(JB,(this.ab+i)*16);M.multiplyMatrices(b.matrixWorld,this.ent1).toArray(JB,(this.ab1+i)*16)});if(this.neu){for(const q of [this.ab,this.ab1]){const a=q*16;VB.set(JB.subarray(a,a+this.kn.length*16),a)}this.neu=false}
  this.netz.boundingSphere.center.copy(this.pos).y+=this.hoehe*.5;
  if((this.lz=(this.lz||0)-dt)<0&&this.szene===W.szene){this.lz=.15+Math.random()*.08;const L=this.netz.userData.lampe,p=this.pos;let x=0,y=.02,z=0;
   for(const l of stadt.info.lampen){const a=l[0]-p.x,c=l[2]-p.z,h=a*a+c*c;if(h>150)continue;const b=l[1]-p.y-this.hoehe*.6,q=h+b*b;if(q>150)continue;const e=l[3]*Math.max(l[4],l[5],l[6])*kreisWert(l[7],l[8])/(q+.6)*(1-q/150)**2/Math.sqrt(q+.01);x+=a*e;y+=b*e;z+=c*e}
   for(const l of GLUT){const g=l.p.value,a=g.x-p.x,b=g.y-p.y-this.hoehe*.6,c=g.z-p.z,q=a*a+b*b+c*c,R=l.e.value.w**2;if(q>R)continue;const e=Math.max(l.f.value.r,l.f.value.b)/60/(q+.7)*(1-q/R)**2/Math.sqrt(q);x+=a*e;y+=b*e;z+=c*e}
   const r=Math.hypot(x,y,z)||1;L.set(x/r,y/r,z/r,0)}
 }
}
export async function figurenLaden(szene){
 const [a,b,c,d]=await Promise.all([netzLaden('figuren.netz',1),lade('figuren.json','json'),netzLaden('tiere.netz',.2),lade('tiere.json','json',.1)]);N={...a,...c};D={...b,...d};JB=new Float32Array(PLATZ*16);VB=new Float32Array(PLATZ*16);jetzt=new T.StorageBufferAttribute(JB,16);vorher=new T.StorageBufferAttribute(VB,16);mat=material();mat2=spiegelMaterial();
 // weicher Schattenfleck unter den Fuessen
 const g=new T.PlaneGeometry(1,1);g.rotateX(-Math.PI/2);const fm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false});fm.colorNode=vec3(0);fm.opacityNode=Fn(()=>{const d=length(uv().sub(.5)).mul(2);return pow(max(float(1).sub(d),0),1.5).mul(.62)})();
 flecken=new T.InstancedMesh(g,fm,56);flecken.count=0;flecken.frustumCulled=false;flecken.renderOrder=17;flecken.name='Schattenflecken';szene.add(flecken);figuren.flecken=flecken;
}
// entwickelte Formen der Kuesten-Stoffmon: nur laden, wenn jemand eine im Team hat
export async function grosseLaden(){const [a,b]=await Promise.all([netzLaden('figuren_gross.netz',.4),lade('figuren_gross.json','json')]);Object.assign(N,a);Object.assign(D,b)}
const _q=new T.Quaternion(),_o=new T.Vector3(0,1,0),_m=new T.Matrix4(),_s=new T.Vector3(),_p=new T.Vector3();
export function figurenTakt(dt){
 VB.set(JB);let n=0;for(const f of figuren.liste){f.takt(dt);if(f.da&&f.schatten!==0){const s=f.hoehe*(f.schatten||.55);_q.setFromUnitVectors(_o,f.boden||_o);_m.compose(_p.copy(f.pos).setY((f.fussY??f.pos.y)+.03),_q,_s.set(s,1,s));flecken.setMatrixAt(n++,_m)}}
 flecken.count=n;flecken.instanceMatrix.needsUpdate=true;jetzt.needsUpdate=vorher.needsUpdate=true;
}
