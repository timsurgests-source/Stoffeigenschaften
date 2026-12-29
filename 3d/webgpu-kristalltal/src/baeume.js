// Baeume und Straeucher im Winter: Zweigbilder mit Schnee auf Tafeln, Wind im Vertex-Shader, durchscheinendes Licht; ferner Wald als flache Tafeln
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,bool,attribute,varying,uv,mix,max,min,abs,dot,cross,smoothstep,clamp,normalize,cameraViewMatrix,cameraPosition,positionWorld,positionLocal,positionPrevious,normalLocal,sin,cos,dFdx,dFdy,log2,length,texture,interleavedGradientNoise,screenCoordinate,fract,sign,step} from 'three/tsl';
import {W,U,lade,zufall,klemm} from './welt.js';
import {S,nPack,ktxBild,stapel} from './schichten.js';
import {netzLaden,tangenten} from './netze.js';
import {G,LAMPE} from './gelaende.js';
export const baum={an:true,nah:36};
const bildTafel=(t,farbe)=>{t.colorSpace=farbe?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=T.ClampToEdgeWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=farbe?8:4;t.needsUpdate=true;return texture(t)};
const ort=()=>attribute('ort','vec4'),dreh=()=>attribute('dreh','vec4'),lampe=()=>attribute('lampe','vec4');
const drehe=(v,d)=>vec3(v.x.mul(d.x).add(v.z.mul(d.y)),v.y,v.z.mul(d.x).sub(v.x.mul(d.y)));
export const rauschStufe=()=>interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(7.13)).mul(217)));
// Lage mit Wind; auch die Lage im Bild davor ausrechnen, damit die Kantenglaettung (TAA) scharf bleibt
function stellung(blatt){return Fn(()=>{
 const o=ort().toVar(),d=dreh().toVar(),i=attribute('info','vec4').toVar(),p=drehe(positionLocal,d).mul(o.w).add(o.xyz).toVar(),n=drehe(normalLocal,d).toVar(),wv=U.wind.xz,ph=i.y.mul(6.2832).toVar();
 const wind=t=>{const g=S.r.sample(o.xz.mul(1/46).sub(wv.mul(t.mul(.055)))).level(0),boe=smoothstep(.25,.85,g.r.mul(.7).add(g.g.mul(.3))).mul(U.windStaerke).toVar(),wiege=wv.mul(boe.mul(.42).add(.06)).mul(sin(t.mul(1.15).add(d.w.mul(40))).mul(.3).add(.8)).mul(i.w.mul(i.w)),v=vec3(wiege.x,0,wiege.y);
  return blatt?v.add(vec3(sin(t.mul(2.3).add(ph)),sin(t.mul(3.1).add(ph.mul(2))).mul(.8),cos(t.mul(2.7).add(ph.mul(3)))).mul(boe.mul(.075).add(.014)).mul(i.w.mul(.7).add(.3))):v};
 normalLocal.assign(n);positionPrevious.assign(p.add(wind(U.zeit.sub(U.dt))));return p.add(wind(U.zeit))})()}
const laterne=(P,N)=>{const la=varying(lampe(),'vLampe'),l=la.xyz.sub(P),d2=dot(l,l),d=d2.div(225),h=la.w.mul(max(dot(N,l).div(d2.add(.01).sqrt()).mul(.65).add(.35),0)).div(d2.add(2.5)).mul(clamp(float(1).sub(d.mul(d)),0,1)).toVar();return h.div(h.mul(h).mul(1/.085**2).add(1).sqrt()).mul(LAMPE).mul(U.lampen)};   // weiche Obergrenze: Laub direkt neben der Laterne leuchtet sonst greller als die Lampe
// Stamm oder Laub genau zwischen Kamera und Figur wird durchsichtig, sonst steht man oft hinter einem Baum (U.loch: 0 = aus)
const loch=P=>{const h=U.held.add(vec3(0,1.1,0)).sub(cameraPosition),q=P.sub(cameraPosition),t=clamp(dot(q,h).div(dot(h,h)),0,.9);return mix(1,smoothstep(.32,.80,length(q.sub(h.mul(t)))).mul(.88).add(.12),U.loch)};
const deckung=(a,q,gr)=>{const x=dFdx(q.mul(gr)),y=dFdy(q.mul(gr)),l=max(log2(max(dot(x,x),dot(y,y))).mul(.5),0);return a.mul(l.sub(1).max(0).mul(.12).add(1))}; // sonst verschwinden Blaetter in der Ferne
function laubMaterial(A,N_){
 const m=new T.MeshSSSNodeMaterial({side:T.DoubleSide,roughness:.58,metalness:0});m.specularIntensity=.42;m.positionNode=stellung(true);
 const q=uv(),P=positionWorld,vT=varying(attribute('ton','vec4'),'vTonB'),vD=varying(dreh(),'vDreh'),a=A.sample(q).bias(-1.1).toVar(),nm=N_.sample(q).toVar(),t=tangenten(q);   // schaerfere Bildstufe: die Kantenglaettung sammelt ueber mehrere Bilder, sonst verschwimmen die Ruten zu Riesenblaettern
 const V=normalize(cameraPosition.sub(P)),ng=normalize(cross(dFdx(P),dFdy(P))),blick=dot(ng,V).mul(sign(ng.y)),schraeg=smoothstep(.06,.34,abs(blick)),al=deckung(a.a,q,vec2(2048,1024)).mul(schraeg);
 m.maskNode=al.mul(loch(P)).greaterThan(rauschStufe().mul(.42).add(.29));m.maskShadowNode=A.sample(q).a.greaterThan(.42);
 const g=S.r.sample(P.xz.mul(1/9).add(P.y.mul(.11))).toVar(),weiss=smoothstep(.16,.42,min(a.r,min(a.g,a.b))).mul(step(.5,q.y)),bild=mix(a.rgb,vec3(.040,.062,.056),weiss.mul(smoothstep(.12,-.10,blick)).mul(.92)),c=bild.mul(mix(vT.rgb.mul(2),vec3(1),weiss.mul(.7))).mul(mix(vec3(.90,.94,.97),vec3(1.06,1.04,1.0),g.g)).mul(mix(vD.z,1,weiss.mul(.8))).toVar();   // der Schnee liegt oben auf den Zweigen: von unten sieht man die dunklen Nadeln
 const N=normalize(t.T.mul(nm.x.mul(2).sub(1)).add(t.B.mul(nm.y.mul(2).sub(1)).negate()).mul(.62).add(t.N)).toVar(),ao=vT.a.mul(mix(.45,1,nm.z)).toVar();
 m.colorNode=c;m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);m.aoNode=ao;m.emissiveNode=c.mul(laterne(P,N)).mul(ao);
 m.thicknessColorNode=c.mul(vec3(1.02,1.02,1.0)).mul(ao.mul(.9).add(.1));m.thicknessDistortionNode=float(.35);m.thicknessAmbientNode=float(.05);m.thicknessAttenuationNode=float(.85);m.thicknessPowerNode=float(3);m.thicknessScaleNode=float(1.5);return m}
function holzMaterial(A,N_){
 const m=new T.MeshStandardNodeMaterial({metalness:0});m.positionNode=stellung(false);const q=uv().mul(vec2(1/1.1,1/1.4)),P=positionWorld,i=varying(attribute('info','vec4'),'vInfoH').x.mul(255).add(.5).floor().toInt(),vT=varying(attribute('ton','vec4'),'vTonH'),t=tangenten(q),a=A.sample(q).depth(i).toVar(),nn=nPack(N_.sample(q).depth(i),1.5),N=t.neu(nn).toVar();
 const g=S.r.sample(P.xz.mul(.9).add(P.y.mul(.35))).toVar(),schnee=max(smoothstep(.42,.70,N.y.mul(.85).add(g.g.sub(.5).mul(.5))),smoothstep(.66,.92,N.z.negate().mul(.35).add(g.g.mul(.85))).mul(.7)),c=mix(a.rgb.mul(vT.rgb).mul(1.35),vec3(.74,.77,.82),schnee.mul(.92)).toVar();   // Schnee auf den Aesten, Flugschnee an der Nordseite der Staemme
 m.colorNode=c;m.roughnessNode=clamp(a.a.mul(1.05),.4,1);m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);m.aoNode=vT.a;m.emissiveNode=c.mul(laterne(P,N)).mul(vT.a);
 m.maskNode=loch(P).greaterThan(rauschStufe().mul(.98).add(.01));m.maskShadowNode=bool(true);return m}
// ferner Wald: steht dort, wo auch die Berge Waldfarbe haben (fernWald in gelaende.js), dazu einzelne Fichten auf den Absaetzen
function fernwald(szene,A,N_,anzahl){
 const g=G.fern,p=g.attributes.position,ix=g.index,d=S.r.value.image.data,r=zufall(9),aus=[],info=[],rs=(x,z,m,k)=>{const f=v=>((v/m%1)+1)%1*256|0;return d[(f(z)*256+f(x))*4+k]/255},fl=[];let su=0;const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),n=new T.Vector3();
 for(let i=0;i<ix.count;i+=3){a.fromBufferAttribute(p,ix.getX(i));b.fromBufferAttribute(p,ix.getX(i+1));c.fromBufferAttribute(p,ix.getX(i+2));const w=Math.min(Math.hypot(a.x,a.z),Math.hypot(b.x,b.z),Math.hypot(c.x,c.z));n.copy(b).sub(a).cross(c.sub(a));const l=n.length();su+=l<.01||Math.min(a.y,b.y)<3.5||Math.abs(n.y)/l<.62||w>900?0:l*(w<260?1:260/w);fl.push(su)}
 for(let v=0;v<anzahl*24&&aus.length<anzahl*4;v++){const z=r()*su;let lo=0,hi=fl.length-1;while(lo<hi){const m=lo+hi>>1;fl[m]<z?lo=m+1:hi=m}a.fromBufferAttribute(p,ix.getX(lo*3));b.fromBufferAttribute(p,ix.getX(lo*3+1));c.fromBufferAttribute(p,ix.getX(lo*3+2));let u=r(),w=r();if(u+w>1){u=1-u;w=1-w}const x=a.x+(b.x-a.x)*u+(c.x-a.x)*w,y=a.y+(b.y-a.y)*u+(c.y-a.y)*w,zz=a.z+(b.z-a.z)*u+(c.z-a.z)*w;
  const q=rs(x,zz,310,0)*.5+rs(x,zz,83,1)*.5;if(y>290||r()>klemm((q-.36)/.20,.07,1))continue;const s=(8.5+r()*6.5)*(1-.3*klemm((y-120)/170,0,1))*(r()<.2?.6:1);aus.push(x,y-.3*s/12,zz,s);info.push(Math.floor(r()*8),.78+r()*.42,r()<.5?-1:1,r())}
 const q=new T.InstancedBufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute([-.5,0,0,.5,0,0,.5,1,0,-.5,1,0],3));q.setIndex([0,1,2,0,2,3]);q.setAttribute('ort',new T.InstancedBufferAttribute(new Float32Array(aus),4));q.setAttribute('dreh',new T.InstancedBufferAttribute(new Float32Array(info),4));q.instanceCount=aus.length/4;
 const m=new T.MeshStandardNodeMaterial({roughness:.9,metalness:0,side:T.DoubleSide}),vU=varying(vec2(0),'vFernU'),vR=varying(vec3(1,0,0),'vFernR'),vZ=varying(vec3(0,0,1),'vFernZ'),vI=varying(vec4(0),'vFernI');
 m.positionNode=Fn(()=>{const o=ort(),i=dreh(),z=cameraPosition.sub(o.xyz).toVar(),zz=normalize(vec3(z.x,0,z.z)).toVar(),re=vec3(zz.z,0,zz.x.negate()),k=i.x,x=positionLocal.x.mul(i.z);vU.assign(vec2(k.mod(4).add(x.mul(.985).add(.5)).div(4),k.div(4).floor().add(float(1).sub(positionLocal.y.mul(.985).add(.008))).div(2)));vR.assign(re.mul(i.z));vZ.assign(zz);vI.assign(i);const w=o.xyz.add(re.mul(positionLocal.x.mul(o.w))).add(vec3(0,positionLocal.y.mul(o.w),0));positionPrevious.assign(w);return w})();
 const f=A.sample(vU).bias(-1.2).toVar(),nn=N_.sample(vU).bias(-1.2).toVar(),nx=nn.x.mul(2).sub(1),ny=nn.y.mul(2).sub(1),nz=nx.mul(nx).add(ny.mul(ny)).oneMinus().max(.05).sqrt(),N=normalize(vR.mul(nx.mul(.6)).add(vec3(0,1,0).mul(ny.mul(.6).add(.55))).add(vZ.mul(nz.mul(.55))));   // weich wie die nahen Kronen, sonst wirken die Tafeln wie Saeulen. Schaerfere Bildstufe, sonst sieht man die Bloecke der Bildkompression
 m.maskNode=deckung(f.a,vU,vec2(2048,1024)).greaterThan(rauschStufe().mul(.5).add(.25));m.colorNode=f.rgb.mul(vI.y.mul(1.12)).mul(mix(vec3(.90,.95,1.0),vec3(1.08,1.04,.98),vI.w));m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);m.aoNode=nn.z.mul(.85);
 const me=new T.Mesh(q,m);me.name='Fernwald';me.frustumCulled=false;szene.add(me);baum.fern=me}
export async function baumBau(szene){
 const [N,J,za,zn,fa,fn_,r0a,r1a,r0n,r1n]=await Promise.all([netzLaden('baum.netz'),lade('baum.json','json'),...['zweig_a','zweig_n','fern_a','fern_n','rinde0_a','rinde1_a','rinde0_n','rinde1_n'].map(n=>ktxBild(`baum/${n}.ktx2`))]);
 const laub=laubMaterial(bildTafel(za,1),bildTafel(zn,0)),holz=holzMaterial(texture(stapel([r0a,r1a],T.SRGBColorSpace)),texture(stapel([r0n,r1n],T.NoColorSpace))),r=zufall(5);
 const meter=g=>{const k=g.userData,P=g.attributes.position.array,p=new Float32Array(k.n*3);for(let i=0;i<k.n;i++)for(let j=0;j<3;j++)p[i*3+j]=P[i*4+j]/65535*k.s+k.mi[j];g.setAttribute('position',new T.BufferAttribute(p,3));return g};
 const O=J.orte.map(o=>({a:o[0],p:new T.Vector3(o[1],o[2],o[3]),s:o[4],d:[Math.cos(o[5]),Math.sin(o[5]),.86+r()*.3,r()],l:o.slice(6)})),gruppen=[];
 J.arten.forEach((n,a)=>{const L=O.filter(o=>o.a===a),baumArt=!!N[n+'_h0'];if(!L.length)return;
  // Listen: im Bild 0 nah, 1 mittel, 2 fern; nur im Schatten 3 nah (Ebene 2) und 4 fern (Ebene 3, siehe scan.js)
  const teil={},netz=q=>teil[q]??=meter(N[`${n}_${q}`]),st=[[0],[1],[2],[1,2],[2,3]].map(([s,eb=0],nr)=>{if(!N[`${n}_l${s}`])return null;const bf=new T.InstancedInterleavedBuffer(new Float32Array(L.length*12),12);bf.setUsage(T.DynamicDrawUsage);const at=['ort','dreh','lampe'].map((k,i)=>[k,new T.InterleavedBufferAttribute(bf,4,i*4)]);
   const me=(baumArt?['l','h']:['l']).filter(t=>nr<4||t==='l'||n.startsWith('birke')).map(t=>{const g=netz(t+s),ig=new T.InstancedBufferGeometry();ig.index=g.index;for(const k of ['position','normal','uv','ton','info'])ig.setAttribute(k,g.attributes[k]);for(const [k,a] of at)ig.setAttribute(k,a);ig.instanceCount=0;const m=new T.Mesh(ig,t==='l'?laub:holz);m.name=`Baum ${n} ${t}${s}${['',' Schatten',' Schatten fern'][eb&&eb-1]}`;m.frustumCulled=false;m.castShadow=eb>0;m.receiveShadow=true;m.layers.set(eb);m.visible=false;szene.add(m);return m});return {bf,me,n:0}});
  gruppen.push({L,st,r:J.masse[a][0],h:J.masse[a][1],nah:baumArt?1:.62,baumArt})});
 fernwald(szene,bildTafel(fa,1),bildTafel(fn_,0),baum.fernAnzahl||5600);baum.gruppen=gruppen;
 // Auswahl: was ist sichtbar (oder wirft einen Schatten ins Bild), nah = feine Stufe
 const F=new T.Frustum(),M=new T.Matrix4(),K=new T.Sphere(),letzt=new T.Vector3(1e9,0,0),blick=new T.Quaternion();let zaehl=0;
 W.takt.push(()=>{const c=W.kamera;if(zaehl++%3&&letzt.distanceToSquared(c.position)<4&&1-Math.abs(blick.dot(c.quaternion))<.0004)return;letzt.copy(c.position);blick.copy(c.quaternion);
  F.setFromProjectionMatrix(M.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse),T.WebGPUCoordinateSystem,true);const so=U.sonne.value,lang=Math.min(1/Math.max(.08,so.y),6);
  const dazu=(z,o)=>{if(!z)return;const i=z.n++*12,A=z.bf.array;A[i]=o.p.x;A[i+1]=o.p.y;A[i+2]=o.p.z;A[i+3]=o.s;A.set(o.d,i+4);A.set(o.l,i+8)};
  for(const g of gruppen){for(const z of g.st)if(z)z.n=0;const nah=baum.nah*g.nah;
   for(const o of g.L){const d=o.p.distanceTo(c.position),R=g.r*o.s,w=g.h*2*o.s*lang,sx=-so.x*w,sz=-so.z*w;K.center.set(o.p.x,o.p.y+g.h*o.s,o.p.z);K.radius=R;
    let si=d<R*2||F.intersectsSphere(K);if(si)dazu(g.st[d<nah?0:d>nah*2.2&&g.st[2]?2:1],o);
    // Schatten: faellt er ins Bild? Und wie nah kommt er der Kamera (naechster Punkt der Linie vom Stamm zur Schattenspitze)?
    if(!si&&d<130)for(let k=1;k<4&&!si;k++){K.center.set(o.p.x+sx*k/3,o.p.y,o.p.z+sz*k/3);si=F.intersectsSphere(K)}if(!si)continue;
    const x=c.position.x-o.p.x,y=c.position.z-o.p.z,t=klemm((x*sx+y*sz)/(sx*sx+sz*sz+1e-6),0,1);if(Math.hypot(x-sx*t,y-sz*t)-R<54)dazu(g.st[3],o);if(d+w>36&&d<170)dazu(g.st[4],o)}
   for(const z of g.st)if(z){for(const m of z.me){m.visible=baum.an&&z.n>0;m.geometry.instanceCount=z.n}if(z.n)z.bf.needsUpdate=true}}});
}
