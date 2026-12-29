// Figuren von Astra und Tiere: je Figur ein Netz. Jeder Punkt haengt an einem Knochen (Menschen, Stoffmon) oder weich an zweien (Gaemsen, Kuehe: uv = zweiter Knochen und sein Anteil). Alle teilen Material und Knochenspeicher
import * as T from 'three/webgpu';
import {Fn,attribute,varying,vec3,vec4,float,mat3,storage,uniform,positionLocal,positionPrevious,normalLocal,normalWorldGeometry,positionWorld,cameraPosition,normalize,dot,max,min,mix,pow,smoothstep,step,abs,clamp,reflect,length,uv} from 'three/tsl';
import {W,U,lade} from './welt.js';
import {S} from './schichten.js';
import {netzLaden} from './netze.js';
import {LAMPE,lampenAn,schalenLicht} from './gelaende.js';
import {himmelFarbe,himmelGrob} from './himmel.js';
import {stadt} from './stadt.js';
export const figuren={liste:[],leucht:uniform(1),szene:null};   // szene = gerade gezeichneter Raum (Stadt oder Labor)
const PLATZ=2048;let N,D,jetzt,vorher,JB,VB,mat,naechst=0,flecken;
const objekt=(v,k,art)=>uniform(v,art).onObjectUpdate(({object})=>object.userData[k]);
function material(){
 const m=new T.MeshStandardNodeMaterial(),ab=objekt(0,'ab','uint'),gr=objekt(1,'gr'),lam=objekt(new T.Vector4(0,1,0,0),'lampe'),info=attribute('info','vec4'),vT=varying(attribute('ton','vec4'),'vTon'),vA=varying(info.y,'vStoff'),vL=varying(vec3(0),'vLage');
 const J=storage(jetzt,'mat4',PLATZ).toReadOnly(),V_=storage(vorher,'mat4',PLATZ).toReadOnly();
 m.positionNode=Fn(()=>{const zw=attribute('uv','vec2'),k=info.x.mul(255).add(.5).toUint().add(ab).toVar(),l=zw.x.add(.5).toUint().add(ab).toVar(),w=zw.y,M=J.element(k).toVar(),L=J.element(l).toVar(),q=vec4(positionLocal,1).toVar();vL.assign(positionLocal.mul(gr));normalLocal.assign(normalize(mix(mat3(M).mul(normalLocal),mat3(L).mul(normalLocal),w)));positionPrevious.assign(mix(V_.element(k).mul(q).xyz,V_.element(l).mul(q).xyz,w));return mix(M.mul(q).xyz,L.mul(q).xyz,w)})();
 const art=vA.mul(255).toVar(),ist=k=>smoothstep(.75,.25,abs(art.sub(k))),NW=normalize(normalWorldGeometry),V=normalize(positionWorld.sub(cameraPosition)),nv=clamp(dot(NW,V).negate(),0,1);
 const korn=S.r.sample(vL.xy.mul(3.1).add(vL.z.mul(2.3))).toVar(),c=pow(vT.rgb,vec3(2.2)).mul(mix(float(1),korn.r.mul(.34).add(.84),ist(0).add(ist(3)).min(1))).toVar();
 m.colorNode=c.mul(mix(float(1),.35,ist(5).add(ist(6)).min(1)));m.metalnessNode=ist(4).mul(.95);
 const berg=smoothstep(-58.8,-60.4,positionWorld.z).mul(step(positionWorld.x,36)).toVar();m.aoNode=vT.a.mul(mix(1,.05,berg));   // im Salzberg kein Himmelslicht, dafuer der warme Schein der Grubenlampen (wie in stadt.js)
 m.roughnessNode=float(.88).sub(ist(1).mul(.36)).sub(ist(2).mul(.46)).sub(ist(3).mul(.36).mul(korn.g.mul(.6).add(.7))).sub(ist(4).mul(.58)).sub(ist(5).mul(.80)).sub(ist(7).mul(.74)).clamp(.06,1);
 m.emissiveNode=Fn(()=>{
  const rand=pow(float(1).sub(nv),4).toVar(),him=himmelGrob(normalize(NW.add(vec3(0,.35,0)))).mul(mix(1,.06,berg)).toVar(),e=c.mul(him).mul(rand.mul(1.1)).mul(vT.a).toVar(); // Stoff faengt am Rand Licht
  e.addAssign(c.mul(vec3(1,.30,.16)).mul(him.mul(.10).add(U.sonneFarbe.mul(smoothstep(-.35,.5,dot(NW,U.sonne)).mul(.018)))).mul(ist(1)).mul(vT.a));              // Haut
  const R=reflect(V,NW).toVar();R.y.assign(abs(R.y));e.addAssign(himmelFarbe(R).mul(float(.04).add(pow(float(1).sub(nv),5).mul(.9))).mul(ist(5)));e.addAssign(c.mul(himmelGrob(NW.negate().add(vec3(0,.6,0)))).mul(.75).mul(ist(5)));
  e.addAssign(c.mul(ist(6)).mul(figuren.leucht));e.addAssign(c.mul(ist(7)).mul(figuren.leucht).mul(.22));
  e.addAssign(c.mul(max(dot(NW,lam.xyz),0).mul(.85).add(.15)).mul(lam.w).mul(LAMPE).mul(lampenAn(positionWorld)).mul(vT.a));e.addAssign(c.mul(vT.a).mul(berg).mul(NW.y.mul(.22).add(.78)).mul(vec3(1.05,.77,.68).mul(U.grube.mul(.70)).add(vec3(.062,.066,.088).mul(U.fensterHell))));schalenLicht(e,c,NW,positionWorld,vT.a);return e})();
 return m;
}
export class Figur{
 constructor(name,o={}){
  const d=D[name];this.name=name;this.szene=o.szene||W.szene;this.hoehe=d.hoehe*(o.s||1);this.heb=d.fuss<-.1?-d.fuss:0;this.wurzel=new T.Group();this.wurzel.scale.setScalar(o.s||1);
  this.kn=d.knoten.map(k=>{const b=new T.Object3D();b.name=k.n;b.position.fromArray(k.t);if(k.r)b.quaternion.fromArray(k.r);if(k.s)b.scale.fromArray(k.s);return b});this.kn.forEach((b,i)=>(d.knoten[i].e<0?this.wurzel:this.kn[d.knoten[i].e]).add(b));
  this.ab=naechst;naechst+=this.kn.length;if(naechst>PLATZ)throw Error('zu viele Knochen');
  const g=N[name],k=g.userData;let zur=null;if(d.haut){const w=this.wurzel;w.updateMatrixWorld(true);zur=this.kn.map(b=>b.matrixWorld.clone().invert().multiply(w.matrixWorld))}
  const ent=k=>{const m=new T.Matrix4().compose(new T.Vector3(...k.mi),new T.Quaternion(),new T.Vector3(k.s,k.s,k.s));return this.kn.map((b,i)=>zur?zur[i].clone().multiply(m):m)};this.ent=ent(k);   // Netzpunkt -> Knochen
  const kug=new T.Sphere(new T.Vector3(),this.hoehe*.85),lampe=new T.Vector4(0,1,0,0),netz=(g,ab)=>{const m=new T.Mesh(g,mat);m.name='Figur '+name;m.receiveShadow=true;m.matrixAutoUpdate=false;m.boundingSphere=kug;m.userData={ab,gr:g.userData.s,lampe};this.szene.add(m);return m},m=this.netz=netz(g,this.ab);
  // grobe Stufe: fuer die Ferne und immer fuer den Schatten (Ebene 2 sieht nur der nahe Schatten)
  const g1=N[name+'_1'],k1=g1.userData;this.ab1=naechst;naechst+=this.kn.length;if(naechst>PLATZ)throw Error('zu viele Knochen');this.ent1=ent(k1);this.grob=netz(g1,this.ab1);this.grob.castShadow=true;this.grob.layers.set(2);this.wurf=o.wurf||60;this.sicht=true;
  this.misch=new T.AnimationMixer(this.wurzel);this.akt={};
  for(const c of d.clips){const spur=c.k.map(q=>q.p==='r'?new T.QuaternionKeyframeTrack(this.kn[q.b].name+'.quaternion',q.t,q.v):new T.VectorKeyframeTrack(this.kn[q.b].name+(q.p==='s'?'.scale':'.position'),q.t,q.v)),a=this.misch.clipAction(new T.AnimationClip(c.n,-1,spur));a.play();a.setEffectiveWeight(c.n==='Idle'?1:0);this.akt[c.n]=a}
  this.misch.update((o.ph??Math.random())*3);this.gew={};this.ziel='Idle';this.tempo=1;this.augen=this.kn.filter(b=>b.name.startsWith('Eye'));this.blink=Math.random()*5;this.pos=new T.Vector3();this.dreh=o.dreh||0;this.fern=o.fern||75;figuren.liste.push(this);this.neu=true;
 }
 umzug(s){this.szene=s;s.add(this.netz,this.grob);this.neu=true}                                   // in einen anderen Raum wechseln
 spiele(n){if(n!==this.ziel&&this.akt[n]){this.ziel=n;this.akt[n].reset().play()}}
 takt(dt){
  if(this.szene!==(figuren.szene||W.szene)){this.da=false;this.neu=true;return}
  const w=this.wurzel,k=W.kamera.position,weit=k.distanceTo(this.pos),da=weit<this.fern&&this.sicht;this.da=da;const nah=weit<(this.nah||15);this.netz.visible=da&&nah;this.grob.visible=da;this.grob.castShadow=weit<this.wurf;if(nah)this.grob.layers.disable(0);else this.grob.layers.enable(0);if(!da&&!this.neu)return;
  w.position.copy(this.pos);w.position.y+=this.heb*w.scale.y;w.rotation.y=this.dreh;   // Stoffmon haben ihren Nullpunkt in der Koerpermitte: auf die Fuesse stellen
  let s=0;for(const n in this.akt){const z=n===this.ziel?1:0,g=this.gew[n]=(this.gew[n]??(n==='Idle'?1:0))+((z-(this.gew[n]??(n==='Idle'?1:0)))*(1-Math.exp(-dt*(this.schnell||8))));this.akt[n].setEffectiveWeight(g);s+=g}
  if(this.akt[this.ziel])this.akt[this.ziel].timeScale=this.tempo;this.misch.update(dt);
  this.blink-=dt;const b=this.blink<.12?Math.max(.06,Math.abs(this.blink-.06)/.06):1;if(this.blink<0)this.blink=2+Math.random()*4;for(const a of this.augen)a.scale.y=b;
  w.updateMatrixWorld(true);const M=new T.Matrix4();this.kn.forEach((b,i)=>{M.multiplyMatrices(b.matrixWorld,this.ent[i]).toArray(JB,(this.ab+i)*16);M.multiplyMatrices(b.matrixWorld,this.ent1[i]).toArray(JB,(this.ab1+i)*16)});if(this.neu){for(const q of [this.ab,this.ab1]){const a=q*16;VB.set(JB.subarray(a,a+this.kn.length*16),a)}this.neu=false}
  this.netz.boundingSphere.center.copy(this.pos).y+=this.hoehe*.5;
  if((this.lz=(this.lz||0)-dt)<0){this.lz=.12+Math.random()*.05;const L=this.netz.userData.lampe,p=this.pos;let x=0,y=0,z=0,i=0;for(const l of stadt.info.lampen){const a=l[0]-p.x,b=l[1]-p.y-this.hoehe*.6,c=l[2]-p.z,q=a*a+b*b+c*c;if(q>180)continue;const e=l[3]/(q+.6)*(1-q/180)**2,r=Math.sqrt(q);x+=a/r*e;y+=b/r*e;z+=c/r*e;i+=e}const r=Math.hypot(x,y,z)||1;L.set(x/r,y/r,z/r,i/Math.hypot(1,i/.35))}   // ganz nah an einer Lampe nicht ueberstrahlen
 }
}
// Haltung auf der Rutsche: sitzt mit gestreckten Beinen und reisst vor Freude die Arme hoch
function rutschClip(d){
 const t=[0,.35,.7],x=(...w)=>w.flatMap(([a,b=0,c=0])=>{const q=new T.Quaternion().setFromEuler(new T.Euler(a,b,c));return[q.x,q.y,q.z,q.w].map(v=>+v.toFixed(4))}),k=(n,p,v)=>({b:d.knoten.findIndex(q=>q.n===n),p,t,v}),drei=(a,b=0,c=0,w=0)=>x([a,b,c],[a+w,b,c+w*.6],[a,b,c]);
 d.clips.push({n:'Rutsch',k:[k('Hips','t',[0,.20,0,0,.215,0,0,.20,0]),k('Hips','r',drei(-.16)),k('Torso','r',drei(-.06,0,0,.05)),k('Head','r',drei(.14,0,0,-.05)),
  ...[['R',-1],['L',1]].flatMap(([s,v])=>[k('Thigh'+s,'r',drei(-1.30,0,v*.10,.03)),k('Shin'+s,'r',drei(.16,0,0,.05)),k('Boot'+s,'r',drei(-.10)),k('Arm'+s,'r',drei(-2.55,0,v*.42,.12*v)),k('Cuff'+s,'r',drei(-.35,0,0,.10)),k('Hand'+s,'r',drei(.1))])]});
}
export async function figurenLaden(szene){
 const [a,b,c,d]=await Promise.all([netzLaden('figuren.netz',1),lade('figuren.json','json'),netzLaden('tiere.netz',.2),lade('tiere.json','json',.1)]);N={...a,...c};D={...b,...d};rutschClip(D.forscher);JB=new Float32Array(PLATZ*16);VB=new Float32Array(PLATZ*16);jetzt=new T.StorageBufferAttribute(JB,16);vorher=new T.StorageBufferAttribute(VB,16);mat=material();
 // weicher Schattenfleck unter den Fuessen
 const g=new T.PlaneGeometry(1,1);g.rotateX(-Math.PI/2);const fm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false});fm.colorNode=vec3(0);fm.opacityNode=Fn(()=>{const d=length(uv().sub(.5)).mul(2);return pow(max(float(1).sub(d),0),1.5).mul(.62)})();
 flecken=new T.InstancedMesh(g,fm,72);flecken.count=0;flecken.frustumCulled=false;flecken.renderOrder=17;flecken.name='Schattenflecken';szene.add(flecken);figuren.flecken=flecken;
}
// entwickelte Formen der Stoffmon: nur laden, wenn jemand eine im Team hat
let grosse;export const grosseLaden=()=>grosse||=Promise.all([netzLaden('figuren_gross.netz',.4),lade('figuren_gross.json','json')]).then(([a,b])=>{Object.assign(N,a);Object.assign(D,b)})
const _q=new T.Quaternion(),_o=new T.Vector3(0,1,0),_m=new T.Matrix4(),_s=new T.Vector3(),_p=new T.Vector3();
export function figurenTakt(dt){
 VB.set(JB);let n=0;for(const f of figuren.liste){f.takt(dt);if(f.da&&f.schatten!==0){const s=f.hoehe*(f.schatten||.55);_q.setFromUnitVectors(_o,f.boden||_o);_m.compose(_p.copy(f.pos).setY((f.fussY??f.pos.y)+.03),_q,_s.set(s,1,s));flecken.setMatrixAt(n++,_m)}}
 flecken.count=n;flecken.instanceMatrix.needsUpdate=true;jetzt.needsUpdate=vorher.needsUpdate=true;
}
