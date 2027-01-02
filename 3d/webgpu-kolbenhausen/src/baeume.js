// Baeume und Straeucher: Zweigbilder auf Tafeln, Wind im Vertex-Shader, durchscheinendes Licht; ferner Wald als flache Tafeln
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,bool,attribute,varying,uv,mix,max,min,abs,dot,cross,smoothstep,clamp,normalize,cameraViewMatrix,cameraPosition,positionWorld,positionLocal,positionPrevious,normalLocal,sin,cos,dFdx,dFdy,log2,length,step,texture,interleavedGradientNoise,screenCoordinate,fract} from 'three/tsl';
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
// Blueten gibt es in vier Farben (Sorte 0 bis 3: wie im Bild, rosa, weiss, lachsrot). Gruenes bleibt gruen
const blueten=(c,s)=>{const h=max(c.r,c.b).mul(1.05),b=smoothstep(.015,.09,max(c.r,c.b).sub(c.g)).mul(step(.5,s)),f=mix(vec3(1,.30,.46),mix(vec3(.96,.93,.88),vec3(1,.34,.16),step(2.5,s)),step(1.5,s));return mix(c,f.mul(h),b)};
function laubMaterial(A,N_){
 const m=new T.MeshSSSNodeMaterial({side:T.DoubleSide,roughness:.58,metalness:0});m.specularIntensity=.24;m.positionNode=stellung(true);
 const q=uv(),P=positionWorld,vT=varying(attribute('ton','vec4'),'vTonB'),vD=varying(dreh(),'vDreh'),a=A.sample(q).bias(-1.1).toVar(),nm=N_.sample(q).toVar(),t=tangenten(q);   // schaerfere Bildstufe: die Kantenglaettung sammelt ueber mehrere Bilder, sonst verschwimmen die Ruten zu Riesenblaettern
 const V=normalize(cameraPosition.sub(P)),ng=normalize(cross(dFdx(P),dFdy(P))),schraeg=smoothstep(.06,.34,abs(dot(ng,V))),al=deckung(a.a,q,vec2(2048,2048)).mul(schraeg);
 m.maskNode=al.mul(loch(P)).greaterThan(rauschStufe().mul(.42).add(.29));m.maskShadowNode=A.sample(q).a.greaterThan(.42);
 const g=S.r.sample(P.xz.mul(1/9).add(P.y.mul(.11))).toVar(),sorte=vD.z.div(4).floor().toVar(),c=blueten(a.rgb.mul(vT.rgb).mul(2).mul(mix(vec3(.86,.93,.90),vec3(1.16,1.08,.86),g.g)),sorte).mul(vD.z.sub(sorte.mul(4))).toVar();
 const N=normalize(t.T.mul(nm.x.mul(2).sub(1)).add(t.B.mul(nm.y.mul(2).sub(1)).negate()).mul(.62).add(t.N)).toVar(),ao=vT.a.mul(mix(.45,1,nm.z)).toVar();
 m.colorNode=c;m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);m.aoNode=ao;m.emissiveNode=c.mul(laterne(P,N)).mul(ao);
 // durch: helle Blueten und Zitronenlaub wuerden sonst gegen die Sonne grell strahlen
 const durch=min(1,float(.17).div(max(max(c.r,c.g),c.b).add(.02)));m.thicknessColorNode=c.mul(durch).mul(mix(vec3(1.25,1.22,.48),vec3(1.1,1,1.05),smoothstep(0,.06,max(c.r,c.b).sub(c.g)))).mul(ao.mul(.9).add(.1));m.thicknessDistortionNode=float(.35);m.thicknessAmbientNode=float(.05);m.thicknessAttenuationNode=float(.85);m.thicknessPowerNode=float(3);m.thicknessScaleNode=float(1.5);return m}
function holzMaterial(A,N_){
 const m=new T.MeshStandardNodeMaterial({metalness:0});m.positionNode=stellung(false);const q=uv().mul(vec2(1/1.1,1/1.4)),P=positionWorld,i=varying(attribute('info','vec4'),'vInfoH').x.mul(255).add(.5).floor().toInt(),vT=varying(attribute('ton','vec4'),'vTonH'),t=tangenten(q),a=A.sample(q).depth(i).toVar(),nn=nPack(N_.sample(q).depth(i),1.5),N=t.neu(nn).toVar();
 const g=S.r.sample(P.xz.mul(.9).add(P.y.mul(.35))).toVar(),moos=smoothstep(.45,.9,N.z.negate().mul(.35).add(g.g.mul(.8)).add(N.y.mul(.3))),c=mix(a.rgb.mul(vT.rgb).mul(1.35),vec3(.050,.066,.020),moos.mul(i.equal(0).select(.16,.55))).toVar();
 m.colorNode=c;m.roughnessNode=clamp(a.a.mul(1.05),.4,1);m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);m.aoNode=vT.a;m.emissiveNode=c.mul(laterne(P,N)).mul(vT.a);
 m.maskNode=loch(P).greaterThan(rauschStufe().mul(.98).add(.01));m.maskShadowNode=bool(true);return m}
// ferner Wald: steht dort, wo auch die Berge Waldfarbe haben (Karte aus bau/fern.py). Im Norden verschneite Fichten, in der Hoehe Bergkiefern, unten Pinien, Steineichen und Zypressen
const FERN={fichte:[6,7],kiefer:[5,5,3],tal:[0,1,0,3,4,2,3]};                    // Bilder in fern_a.webp (bau/baeume.py)
function fernwald(szene,A,N_,anzahl){
 const g=G.fern,p=g.attributes.position,ix=g.index,karte=G.bilder[6].image.data,r=zufall(9),aus=[],info=[],wert=(x,z,k)=>{const i=(x+640)*.8|0,j=(z+900)*.8|0;return i<0||j<0||i>1023||j>1023?0:karte[(j*1024+i)*4+k]/255},fl=[];let su=0;const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),n=new T.Vector3();
 for(let i=0;i<ix.count;i+=3){a.fromBufferAttribute(p,ix.getX(i));b.fromBufferAttribute(p,ix.getX(i+1));c.fromBufferAttribute(p,ix.getX(i+2));const mx=(a.x+b.x+c.x)/3,mz=(a.z+b.z+c.z)/3,w=Math.hypot(mx,mz);n.copy(b).sub(a).cross(c.sub(a));const l=n.length(),d=Math.max(wert(mx,mz,2),wert(a.x,a.z,2),wert(b.x,b.z,2));su+=l<.01||d<.08||w>720?0:l*d*(w<300?1:300/w);fl.push(su)}
 for(let v=0;v<anzahl*24&&aus.length<anzahl*4;v++){const z=r()*su;let lo=0,hi=fl.length-1;while(lo<hi){const m=lo+hi>>1;fl[m]<z?lo=m+1:hi=m}a.fromBufferAttribute(p,ix.getX(lo*3));b.fromBufferAttribute(p,ix.getX(lo*3+1));c.fromBufferAttribute(p,ix.getX(lo*3+2));let u=r(),w=r();if(u+w>1){u=1-u;w=1-w}const x=a.x+(b.x-a.x)*u+(c.x-a.x)*w,y=a.y+(b.y-a.y)*u+(c.y-a.y)*w,zz=a.z+(b.z-a.z)*u+(c.z-a.z)*w;
  const d=wert(x,zz,2),kalt=wert(x,zz,1);if(r()>d*1.25-.12||y<-11)continue;const K=kalt>.28||zz<-150&&x<20&&r()<.55?FERN.fichte:y>58||r()<.12?FERN.kiefer:FERN.tal,t=K[r()*K.length|0],s=(t===2?10.5:t<2?9.5:K===FERN.tal?7.2:9)*(.78+r()*.5);aus.push(x,y-.3*s/12,zz,s);info.push(t,.78+r()*.42,r()<.5?-1:1,r())}
 const q=new T.InstancedBufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute([-.5,0,0,.5,0,0,.5,1,0,-.5,1,0],3));q.setIndex([0,1,2,0,2,3]);q.setAttribute('ort',new T.InstancedBufferAttribute(new Float32Array(aus),4));q.setAttribute('dreh',new T.InstancedBufferAttribute(new Float32Array(info),4));q.instanceCount=aus.length/4;
 const m=new T.MeshPhysicalNodeMaterial({roughness:.95,metalness:0,side:T.DoubleSide,specularIntensity:.10}),vU=varying(vec2(0),'vFernU'),vR=varying(vec3(1,0,0),'vFernR'),vZ=varying(vec3(0,0,1),'vFernZ'),vI=varying(vec4(0),'vFernI');
 m.positionNode=Fn(()=>{const o=ort(),i=dreh(),z=cameraPosition.sub(o.xyz).toVar(),zz=normalize(vec3(z.x,0,z.z)).toVar(),re=vec3(zz.z,0,zz.x.negate()),k=i.x,x=positionLocal.x.mul(i.z);vU.assign(vec2(k.mod(4).add(x.mul(.985).add(.5)).div(4),k.div(4).floor().add(float(1).sub(positionLocal.y.mul(.985).add(.008))).div(2)));vR.assign(re.mul(i.z));vZ.assign(zz);vI.assign(i);const w=o.xyz.add(re.mul(positionLocal.x.mul(o.w))).add(vec3(0,positionLocal.y.mul(o.w),0));positionPrevious.assign(w);return w})();
 const f=A.sample(vU).bias(-1.2).toVar(),nn=N_.sample(vU).bias(-1.2).toVar(),nx=nn.x.mul(2).sub(1),ny=nn.y.mul(2).sub(1),nz=nx.mul(nx).add(ny.mul(ny)).oneMinus().max(.05).sqrt(),N=normalize(vR.mul(nx.mul(.6)).add(vec3(0,1,0).mul(ny.mul(.6).add(.55))).add(vZ.mul(nz.mul(.55))));   // weich wie die nahen Kronen, sonst wirken die Tafeln wie Saeulen. Schaerfere Bildstufe, sonst sieht man die Bloecke der Bildkompression
 m.maskNode=deckung(f.a,vU,vec2(2048,1024)).greaterThan(rauschStufe().mul(.5).add(.25));m.colorNode=f.rgb.mul(vI.y.mul(1.12)).mul(mix(vec3(.85,.95,.9),vec3(1.15,1.05,.85),vI.w));m.normalNode=normalize(cameraViewMatrix.mul(vec4(N,0)).xyz);m.aoNode=nn.z.mul(.85);
 const me=new T.Mesh(q,m);me.name='Fernwald';me.frustumCulled=false;szene.add(me);baum.fern=me}
export async function baumBau(szene){
 const [N,J,za,zn,fa,fn_,r0a,r1a,r0n,r1n]=await Promise.all([netzLaden('baum.netz'),lade('baum.json','json'),...['zweig_a','zweig_n','fern_a','fern_n','rinde0_a','rinde1_a','rinde0_n','rinde1_n'].map(n=>ktxBild(`baum/${n}.ktx2`))]);
 const laub=laubMaterial(bildTafel(za,1),bildTafel(zn,0)),holz=holzMaterial(texture(stapel([r0a,r1a],T.SRGBColorSpace)),texture(stapel([r0n,r1n],T.NoColorSpace))),r=zufall(5);
 const meter=g=>{const k=g.userData,P=g.attributes.position.array,p=new Float32Array(k.n*3);for(let i=0;i<k.n;i++)for(let j=0;j<3;j++)p[i*3+j]=P[i*4+j]/65535*k.s+k.mi[j];g.setAttribute('position',new T.BufferAttribute(p,3));return g};
 const O=J.orte.map(o=>({a:o[0],p:new T.Vector3(o[1],o[2],o[3]),s:o[4],d:[Math.cos(o[5]),Math.sin(o[5]),.86+r()*.3+4*(o[10]||0),r()],l:o.slice(6,10)})),gruppen=[];
 J.arten.forEach((n,a)=>{const L=O.filter(o=>o.a===a),baumArt=!!N[n+'_h0'];if(!L.length)return;
  // Listen: im Bild 0 nah, 1 mittel, 2 fern; nur im Schatten 3 nah (Ebene 2) und 4 fern (Ebene 3, siehe scan.js)
  const teil={},netz=q=>teil[q]??=meter(N[`${n}_${q}`]),st=[[0],[1],[2],[1,2],[2,3]].map(([s,eb=0],nr)=>{if(!N[`${n}_l${s}`])return null;const bf=new T.InstancedInterleavedBuffer(new Float32Array(L.length*12),12);bf.setUsage(T.DynamicDrawUsage);const at=['ort','dreh','lampe'].map((k,i)=>[k,new T.InterleavedBufferAttribute(bf,4,i*4)]);
   const me=(baumArt?['l','h']:['l']).filter(t=>nr<4||t==='l'||/^(pinie|olive|mandel|kiefer)/.test(n)).map(t=>{const g=netz(t+s),ig=new T.InstancedBufferGeometry();ig.index=g.index;for(const k of ['position','normal','uv','ton','info'])ig.setAttribute(k,g.attributes[k]);for(const [k,a] of at)ig.setAttribute(k,a);ig.instanceCount=0;const m=new T.Mesh(ig,t==='l'?laub:holz);m.name=`Baum ${n} ${t}${s}${['',' Schatten',' Schatten fern'][eb&&eb-1]}`;m.frustumCulled=false;m.castShadow=eb>0;m.receiveShadow=true;m.layers.set(eb);m.visible=false;szene.add(m);return m});return {bf,me,n:0}});
  gruppen.push({L,st,r:J.masse[a][0],h:J.masse[a][1],nah:baumArt?1:.62,baumArt})});
 fernwald(szene,bildTafel(fa,1),bildTafel(fn_,0),baum.fernAnzahl||2600);baum.gruppen=gruppen;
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
