// Baeume und Straeucher: Zweigbilder auf Tafeln, Wind im Vertex-Shader, durchscheinendes Licht
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,int,bool,attribute,varying,uv,mix,max,min,abs,dot,cross,smoothstep,clamp,normalize,cameraViewMatrix,cameraPosition,positionWorld,positionLocal,positionPrevious,normalLocal,normalWorldGeometry,sin,cos,step,pow,dFdx,dFdy,log2,length,texture,interleavedGradientNoise,screenCoordinate,fract,faceDirection} from 'three/tsl';
import {W,U,lade,zufall} from './welt.js';
import {S,nPack,ktxBild,stapel} from './schichten.js';
import {netzLaden,tangenten} from './netze.js';
import {G,bodenLicht} from './gelaende.js';
import {STAERKE} from './licht.js';
export const baum={an:true,nah:36};
const bildTafel=(t,farbe)=>{t.colorSpace=farbe?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=farbe?8:4;t.needsUpdate=true;return texture(t)};
const ort=()=>attribute('ort','vec4'),dreh=()=>attribute('dreh','vec4');
const drehe=(v,d)=>vec3(v.x.mul(d.x).add(v.z.mul(d.y)),v.y,v.z.mul(d.x).sub(v.x.mul(d.y)));
export const rauschStufe=()=>interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(7.13)).mul(217)));
// Lage mit Wind; auch die Lage im Bild davor ausrechnen, damit die Kantenglaettung (TAA) scharf bleibt
function stellung(blatt){return Fn(()=>{
 const o=ort().toVar(),d=dreh().toVar(),i=attribute('info','vec4').toVar(),p=drehe(positionLocal,d).mul(o.w).add(o.xyz).toVar(),n=drehe(normalLocal,d).toVar(),wv=U.wind.xz,ph=i.y.mul(6.2832).toVar();
 const wind=t=>{const g=S.r.sample(o.xz.mul(1/46).sub(wv.mul(t.mul(.055)))).level(0),boe=smoothstep(.25,.85,g.r.mul(.7).add(g.g.mul(.3))).mul(U.windStaerke).toVar(),wiege=wv.mul(boe.mul(.42).add(.06)).mul(sin(t.mul(1.15).add(d.w.mul(40))).mul(.3).add(.8)).mul(i.w.mul(i.w)),v=vec3(wiege.x,0,wiege.y);
  return blatt?v.add(vec3(sin(t.mul(2.3).add(ph)),sin(t.mul(3.1).add(ph.mul(2))).mul(.8),cos(t.mul(2.7).add(ph.mul(3)))).mul(boe.mul(.075).add(.014)).mul(i.w.mul(.7).add(.3))):v};
 normalLocal.assign(n);positionPrevious.assign(p.add(wind(U.zeit.sub(U.dt))));return p.add(wind(U.zeit))})()}
// Lampenlicht am Baum: das Bodenlicht rund um den Stamm (grob gemittelt) und an der Stelle des Blatts
const laterne=(P,N)=>{const o=varying(bodenLicht(ort().xz,4).rgb,'vBaumL');return o.mul(.55).add(bodenLicht(P.xz,3).rgb.mul(.65)).mul(U.lampen.mul(STAERKE)).mul(N.y.mul(-.25).add(.75))};
const deckung=(a,q,gr)=>{const x=dFdx(q.mul(gr)),y=dFdy(q.mul(gr)),l=max(log2(max(dot(x,x),dot(y,y))).mul(.5),0);return a.mul(l.mul(.12).add(1))}; // sonst verschwinden Blaetter in der Ferne
// Stamm oder Laub genau zwischen Kamera und Figur wird durchsichtig, sonst steht man oft hinter einem Baum (U.loch: 0 = aus)
const loch=P=>{const h=U.held.add(vec3(0,1.1,0)).sub(cameraPosition),q=P.sub(cameraPosition),t=clamp(dot(q,h).div(dot(h,h)),0,.9);return mix(1,smoothstep(.32,.80,length(q.sub(h.mul(t)))).mul(.88).add(.12),U.loch)};
function laubMaterial(A,N_){
 const m=new T.MeshSSSNodeMaterial({side:T.DoubleSide,roughness:.58,metalness:0});m.specularIntensity=.42;m.positionNode=stellung(true);
 const q=uv(),P=positionWorld,vT=varying(attribute('ton','vec4'),'vTonB'),vD=varying(dreh(),'vDreh'),a=A.sample(q).toVar(),nm=N_.sample(q).toVar(),t=tangenten(q);
 const V=normalize(cameraPosition.sub(P)),ng=normalize(cross(dFdx(P),dFdy(P))),schraeg=smoothstep(.06,.34,abs(dot(ng,V))),al=deckung(a.a,q,vec2(2048,1024)).mul(schraeg);
 m.maskNode=al.mul(loch(P)).greaterThan(rauschStufe().mul(.42).add(.29));m.maskShadowNode=A.sample(q).a.greaterThan(.42);
 const g=S.r.sample(P.xz.mul(1/9).add(P.y.mul(.11))).toVar(),c=a.rgb.mul(vT.rgb).mul(2).mul(mix(vec3(.86,.93,.90),vec3(1.16,1.08,.86),g.g)).mul(vD.z).toVar();
 const N=normalize(t.T.mul(nm.x.mul(2).sub(1)).add(t.B.mul(nm.y.mul(2).sub(1)).negate()).mul(.62).add(t.N)).toVar(),ao=vT.a.mul(mix(.45,1,nm.z)).toVar();
 m.colorNode=c;m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);m.aoNode=ao;m.emissiveNode=c.mul(laterne(P,N)).mul(ao);
 m.thicknessColorNode=c.mul(vec3(1.25,1.22,.48)).mul(ao.mul(.9).add(.1));m.thicknessDistortionNode=float(.35);m.thicknessAmbientNode=float(.05);m.thicknessAttenuationNode=float(.85);m.thicknessPowerNode=float(3);m.thicknessScaleNode=float(1.5);return m}
function holzMaterial(A,N_){
 const m=new T.MeshStandardNodeMaterial({metalness:0});m.positionNode=stellung(false);const q=uv().mul(vec2(1/1.1,1/1.4)),P=positionWorld,i=varying(attribute('info','vec4'),'vInfoH').x.mul(255).add(.5).floor().toInt(),vT=varying(attribute('ton','vec4'),'vTonH'),t=tangenten(q),a=A.sample(q).depth(i).toVar(),nn=nPack(N_.sample(q).depth(i),1.5),N=t.neu(nn).toVar();
 m.maskNode=loch(P).greaterThan(rauschStufe().mul(.98).add(.01));m.maskShadowNode=bool(true);
 const g=S.r.sample(P.xz.mul(.9).add(P.y.mul(.35))).toVar(),moos=smoothstep(.45,.9,N.z.negate().mul(.35).add(g.g.mul(.8)).add(N.y.mul(.3))),c=mix(a.rgb.mul(vT.rgb).mul(1.35),vec3(.050,.066,.020),moos.mul(.55)).toVar();
 m.colorNode=c;m.roughnessNode=clamp(a.a.mul(1.05),.4,1);m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);m.aoNode=vT.a;m.emissiveNode=c.mul(laterne(P,N)).mul(vT.a);return m}
export async function baumBau(szene){
 const [N,J,za,zn,r0a,r1a,r0n,r1n]=await Promise.all([netzLaden('baum.netz'),lade('baum.json','json'),...['zweig_a','zweig_n','rinde0_a','rinde1_a','rinde0_n','rinde1_n'].map(n=>ktxBild(`baum/${n}.ktx2`))]);
 const laub=laubMaterial(bildTafel(za,1),bildTafel(zn,0)),holz=holzMaterial(texture(stapel([r0a,r1a],T.SRGBColorSpace)),texture(stapel([r0n,r1n],T.NoColorSpace))),r=zufall(5);
 const meter=g=>{const k=g.userData,P=g.attributes.position.array,p=new Float32Array(k.n*3);for(let i=0;i<k.n;i++)for(let j=0;j<3;j++)p[i*3+j]=P[i*4+j]/65535*k.s+k.mi[j];g.setAttribute('position',new T.BufferAttribute(p,3));return g};
 const O=J.orte.map(o=>({a:o[0],p:new T.Vector3(o[1],o[2],o[3]),s:o[4],d:[Math.cos(o[5]),Math.sin(o[5]),.86+r()*.3,r()]})),gruppen=[];
 J.arten.forEach((n,a)=>{const L=O.filter(o=>o.a===a),baumArt=!!N[n+'_h0'];if(!L.length)return;
  const st=[0,1].map(s=>{const at={};for(const k of ['ort','dreh']){at[k]=new T.InstancedBufferAttribute(new Float32Array(L.length*4),4);at[k].setUsage(T.DynamicDrawUsage)}
   const me=(baumArt?['l','h']:['l']).map(t=>{const g=meter(N[`${n}_${t}${s}`]),ig=new T.InstancedBufferGeometry();ig.index=g.index;for(const k of ['position','normal','uv','ton','info'])ig.setAttribute(k,g.attributes[k]);for(const k in at)ig.setAttribute(k,at[k]);ig.instanceCount=0;const m=new T.Mesh(ig,t==='l'?laub:holz);m.name=`Baum ${n} ${t}${s}`;m.frustumCulled=false;m.castShadow=m.receiveShadow=true;m.visible=false;szene.add(m);return m});return {at,me,n:0}});
  gruppen.push({L,st,r:baumArt?6.5:1.6,h:baumArt?5.5:.7,nah:baumArt?1:.62,baumArt})});
 baum.gruppen=gruppen;
 // Auswahl: was ist sichtbar (oder wirft einen Schatten ins Bild), nah = feine Stufe
 const F=new T.Frustum(),M=new T.Matrix4(),K=new T.Sphere(),letzt=new T.Vector3(1e9,0,0),blick=new T.Quaternion();let zaehl=0;
 W.takt.push(()=>{const c=W.kamera;if(zaehl++%3&&letzt.distanceToSquared(c.position)<4&&1-Math.abs(blick.dot(c.quaternion))<.0004)return;letzt.copy(c.position);blick.copy(c.quaternion);
  F.setFromProjectionMatrix(M.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse),T.WebGPUCoordinateSystem,true);const so=U.sonne.value,lang=Math.min(1/Math.max(.08,so.y),6);
  for(const g of gruppen){g.st[0].n=g.st[1].n=0;
   for(const o of g.L){const d=o.p.distanceTo(c.position),R=g.r*o.s;let si=d<R*2;if(!si){K.center.set(o.p.x,o.p.y+g.h*o.s,o.p.z);K.radius=R;si=F.intersectsSphere(K);if(!si&&d<130)for(let k=1;k<4&&!si;k++){const w=g.h*2*o.s*lang*k/3.;K.center.set(o.p.x-so.x*w,o.p.y,o.p.z-so.z*w);si=F.intersectsSphere(K)}}if(!si)continue;
    const s=d<baum.nah*g.nah?0:1,z=g.st[s],i=z.n++*4;z.at.ort.array.set([o.p.x,o.p.y,o.p.z,o.s],i);z.at.dreh.array.set(o.d,i)}
   for(const z of g.st){for(const m of z.me){m.visible=baum.an&&z.n>0;m.geometry.instanceCount=z.n}if(z.n)for(const k in z.at)z.at[k].needsUpdate=true}}});
}
