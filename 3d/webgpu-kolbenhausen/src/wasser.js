// Was fliesst: Bach mit Wasserfall, See, Meer und Lava; dazu die Spiegelungen: im Bild (Strahl) und fuer den See aus einem Wuerfelbild der Umgebung
import * as T from 'three/webgpu';
import {Discard,Fn,If,Loop,Break,vec2,vec3,vec4,float,texture,cubeTexture,uniform,mix,max,min,dot,smoothstep,clamp,exp,pow,normalize,reflect,length,abs,fract,sin,positionLocal,positionWorld,positionView,positionPrevious,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,cameraNear,cameraFar,screenUV,screenSize,screenCoordinate,interleavedGradientNoise,viewportTexture,viewportDepthTexture,varying,struct,select,attribute,depthToViewZ} from 'three/tsl';
import {W,U,lade,entpacke} from './welt.js';
import {himmelGrob,himmelFarbe} from './himmel.js';
import {G,LAMPE,bodenSchatten} from './gelaende.js';
import {S} from './schichten.js';
const Erg=struct({licht:'vec3',n:'vec3',r:'float'},'Wasser');
export const wasser={hell:uniform(1)};
export const Y_SEE=7,SEE={x:-86,z:8,a:27,b:33},Y_MEER=-14;                    // wie bau/plan.py
const tt=new T.DepthTexture(1,1);tt.type=T.FloatType;tt.name='Tiefe hinter dem Wasser';
export const SZ=viewportTexture(screenUV,null,new T.FramebufferTexture()),TZ=viewportDepthTexture(screenUV,null,tt);
export const tiefeZu=d=>depthToViewZ(d,cameraNear,cameraFar,W.kamera);
// Bildschirm-Spiegelung: Strahl im Bildraum verfolgen. Liefert rgb + Treffer.
// Verschwindet der Strahl hinter etwas, wird die Stelle genau gesucht: Liegt er dort weiter als etwa 1 m dahinter, ist er nur darunter durchgelaufen (Steg, Laternenmast) und laeuft weiter. Sonst gaebe es dort ein Punktmuster
export const spiegelung=(P,Rv,rausch,schritte=16,weit=1.42)=>{
 const erg=vec4(0).toVar(),t=float(.35).add(rausch.mul(.3)).toVar(),letzt=float(0).toVar(),da=float(0).toVar();
 const zuUv=q=>{const c=cameraProjectionMatrix.mul(vec4(q,1));return vec3(c.xy.div(c.w).mul(vec2(.5,-.5)).add(.5),c.w)};
 Loop(schritte,()=>{
  const Q=P.add(Rv.mul(t)).toVar(),s=zuUv(Q).toVar();
  If(s.z.lessThan(.05).or(s.x.lessThan(0)).or(s.x.greaterThan(1)).or(s.y.lessThan(0)).or(s.y.greaterThan(1)),()=>{Break()});
  const diff=tiefeZu(TZ.sample(s.xy).level(0).r).sub(Q.z).toVar(); // >0: Strahl ist hinter der Flaeche
  If(diff.greaterThan(0).and(diff.lessThan(t.sub(letzt).mul(1.6).add(.5))),()=>{
   const a=letzt.toVar(),b=t.toVar();
   Loop({start:0,end:5,type:'int',name:'fein'},()=>{const m=a.add(b).mul(.5).toVar(),q=P.add(Rv.mul(m)).toVar(),d=tiefeZu(TZ.sample(zuUv(q).xy).level(0).r).sub(q.z).toVar();If(d.greaterThan(0),()=>{b.assign(m);diff.assign(d)}).Else(()=>{a.assign(m)})});
   If(diff.lessThan(t.mul(.04).add(.9)),()=>{da.assign(b);Break()});
  });
  letzt.assign(t);t.assign(t.mul(weit).add(.12));
 });
 If(da.greaterThan(0),()=>{
  const s=zuUv(P.add(Rv.mul(da))).xy.toVar(),rand=smoothstep(0,.07,s.x).mul(smoothstep(1,.93,s.x)).mul(smoothstep(0,.05,s.y)).mul(smoothstep(1,.96,s.y));
  erg.assign(vec4(SZ.sample(s).level(0).rgb.min(vec3(24)),rand));
 });
 return erg;
};
// kachelbares Wellenbild: Neigung (rg) und Hoehe (b) aus vielen kleinen Sinuswellen
function kraeusel(n=256){
 const h=new Float32Array(n*n),gx=new Float32Array(n*n),gy=new Float32Array(n*n);let s=5;const r=()=>(s=Math.imul(s^s>>>15,2246822519)+0x9E3779B9|0,((s^s>>>13)>>>0)/4294967296),P=Math.PI*2/n,sinT=Float32Array.from({length:n*4},(_,i)=>Math.sin(i*P/4)),L=n*4-1;
 for(let k=0;k<54;k++){const f=2+Math.pow(r(),1.6)*20,w=r()*Math.PI*2,a=Math.round(Math.cos(w)*f),b=Math.round(Math.sin(w)*f*.72),l=Math.hypot(a,b)||1,am=1/Math.pow(l,1.15),ph=r()*n*4|0;for(let y=0;y<n;y++)for(let x=0,i=y*n;x<n;x++,i++){const p=(a*x+b*y)*4+ph&L;h[i]+=am*sinT[p];const c=am*sinT[p+n&L];gx[i]+=c*a;gy[i]+=c*b}}
 const d=new Uint8Array(n*n*4),q=v=>Math.max(0,Math.min(255,(v*.5+.5)*255));let m=0,mh=0;for(let i=0;i<n*n;i++){m+=gx[i]**2+gy[i]**2;mh+=h[i]**2}m=2.6*Math.sqrt(m/(2*n*n));mh=2.6*Math.sqrt(mh/(n*n));for(let i=0;i<n*n;i++){d[i*4]=q(gx[i]/m);d[i*4+1]=q(gy[i]/m);d[i*4+2]=q(h[i]/mh);d[i*4+3]=255}
 const t=new T.DataTexture(d,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return texture(t)}
// Wuerfelbild der Umgebung, von einem Punkt ueber dem See aufgenommen. Damit es auch neben dem Aufnahmeort stimmt, trifft der Strahl erst eine gedachte Kugel (Mitte C, Halbmesser r)
const kubus=n=>new T.CubeRenderTarget(n,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter});
const ORTE={see:{t:kubus(320),p:[SEE.x,Y_SEE+2.2,SEE.z],c:[SEE.x,Y_SEE+2,SEE.z],r:64,weit:4000},platz:{t:kubus(256),p:[0,15.5,0],c:[0,13,0],r:23,weit:3000}};   // platz: fuer das Glas des Grossen Kolbens
export const spiegelbild=(o,P,R,stufe)=>{const {t,p,c,r}=ORTE[o],q=P.sub(vec3(...c)).toVar(),b=dot(q,R).toVar(),s=b.negate().add(b.mul(b).sub(dot(q,q)).add(r*r).max(0).sqrt());return cubeTexture(t.texture,P.add(R.mul(s)).sub(vec3(...p))).level(stufe).rgb};
// Neu aufnehmen, wenn sich das Licht geaendert hat (Tageszeit, Etappe). weg = was nicht ins Bild gehoert
export function spiegelNeu(weg=[]){const an=[wasser.see,wasser.meer,...weg].filter(m=>m?.visible);for(const m of an)m.visible=false;for(const o of Object.values(ORTE)){const k=o.kamera||=new T.CubeCamera(.3,o.weit,o.t);k.position.set(...o.p);k.updateMatrixWorld();const h=W.kuppel&&W.kuppel.position.clone();W.kuppel?.position.set(...o.p);W.kuppel?.updateMatrixWorld();k.update(W.R,W.szene);if(h)W.kuppel.position.copy(h)}for(const m of an)m.visible=true}
function seeStoff(){
 const m=new T.MeshPhysicalNodeMaterial({metalness:0,ior:1.333,transparent:true,depthWrite:true});m.blending=T.NoBlending;m.color.setRGB(0,0,0);m.envMapIntensity=0;
 const KR=wasser.kr,grund=xz=>G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r;
 const e=Fn(()=>{
  const P=positionWorld,xz=P.xz,D=P.sub(cameraPosition).toVar(),dist=length(D).toVar(),V=D.div(dist).toVar(),t=U.zeit,tief=P.y.sub(grund(xz)).max(0).toVar();
  // Der See liegt fast still, in Flecken kraeuselt ihn der Wind
  const lauf=(k,x,z)=>KR.sample(xz.mul(k).add(vec2(x,z).mul(t))).xy.sub(.5),f=S.r.sample(xz.mul(1/90).add(vec2(t.mul(.0015),t.mul(.0009)))),f2=S.r.sample(xz.mul(1/27).sub(vec2(t.mul(.004),0))),wind=smoothstep(.42,.66,f.r.mul(.6).add(f2.g.mul(.4))).toVar(),rauh=mix(.035,.15,wind).add(smoothstep(20,200,dist).mul(.08)).toVar();
  const nn=lauf(1/9,.010,.016).mul(.55).add(lauf(1/3.1,-.024,.015)).add(lauf(1/1.3,.05,.03).mul(.6)).mul(mix(.022,.095,wind)).mul(smoothstep(0,.6,tief).mul(.8).add(.2)).toVar();
  const N=normalize(vec3(nn.x.negate(),1,nn.y.negate())).toVar(),Rf=reflect(V,N).toVar();Rf.y.assign(abs(Rf.y).add(.004));Rf.assign(normalize(Rf));const co=clamp(dot(N,V.negate()),.01,1),F=float(.02).add(float(.98).mul(pow(float(1).sub(co),5))).toVar();
  const him=spiegelbild('see',P,Rf,rauh.mul(14).min(5)).toVar(),ign=interleavedGradientNoise(screenCoordinate.add(fract(t.mul(3.77)).mul(131))).toVar(),ss=vec4(0).toVar();
  If(dist.lessThan(90),()=>{ss.assign(spiegelung(positionView,normalize(cameraViewMatrix.mul(vec4(Rf,0)).xyz),ign))});him.assign(mix(him,ss.rgb,ss.a.mul(smoothstep(90,60,dist))));
  const schub=vec2(dot(N.xz,cameraViewMatrix.mul(vec4(1,0,0,0)).xz.normalize()),dot(N.xz,vec2(V.x,V.z).negate().normalize())).mul(clamp(tief,0,1)).mul(.6).div(dist.max(1.2)).mul(vec2(screenSize.y.div(screenSize.x),1));
  const z0=tiefeZu(TZ.sample(screenUV).level(0).r).toVar(),u1=clamp(screenUV.add(schub),.002,.998).toVar(),z1=tiefeZu(TZ.sample(u1).level(0).r).toVar(),ok=z1.lessThan(positionView.z.sub(.02)),uB=select(ok,u1,screenUV),zB=select(ok,z1,z0),weg=positionView.z.sub(zB).max(0).mul(dist.div(positionView.z.negate().max(.1))).min(14).toVar();
  const unten=SZ.sample(uB).level(0).rgb,licht=U.sonneFarbe.mul(U.sonne.y.max(0).mul(.35).add(.03)).add(himmelGrob(vec3(0,1,0)).mul(2.2)).toVar(),la=bodenSchatten(P).g.toVar(),dl=exp(vec3(.70,.20,.19).mul(weg).negate()).toVar(),streu=vec3(.008,.046,.050).mul(licht.add(LAMPE.mul(la.mul(la)).mul(U.lampen).mul(1.4)));
  return Erg(unten.mul(dl).add(streu.mul(float(1).sub(dl))).mul(float(1).sub(F)).add(him.mul(F)).mul(wasser.hell),N,rauh.max(.05))})().toVar();
 m.emissiveNode=e.get('licht');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.roughnessNode=e.get('r');m.colorNode=vec3(0);m.aoNode=float(0);return m;   // ao 0: sonst kaeme das Himmelslicht der Umgebung noch einmal dazu
}
// Das Meer liegt weit weg: Himmel gespiegelt, lange Wellen, am Strand heller
function meerStoff(){
 const m=new T.MeshPhysicalNodeMaterial({metalness:0,ior:1.333});m.color.setRGB(0,0,0);m.envMapIntensity=0;const KR=wasser.kr;
 const e=Fn(()=>{const P=positionWorld,xz=P.xz,D=P.sub(cameraPosition).toVar(),dist=length(D).toVar(),V=D.div(dist),t=U.zeit,lauf=(k,x,z)=>KR.sample(xz.mul(k).add(vec2(x,z).mul(t))).xy.sub(.5),f=S.r.sample(xz.mul(1/520).add(vec2(t.mul(.0006),0))).toVar(),nn=lauf(1/61,.004,-.011).add(lauf(1/23,-.012,-.02).mul(.8)).mul(mix(.05,.13,f.g)).toVar(),N=normalize(vec3(nn.x.negate(),1,nn.y.negate())).toVar(),Rf=reflect(V,N).toVar();Rf.y.assign(abs(Rf.y).add(.02));
  const co=clamp(dot(N,V.negate()),.02,1),F=float(.02).add(float(.98).mul(pow(float(1).sub(co),5))).min(.72),licht=U.sonneFarbe.mul(U.sonne.y.max(0).mul(.35).add(.03)).add(himmelGrob(vec3(0,1,0)).mul(2.2)),k=U.see.mul(mix(.8,1.35,f.r));
  return Erg(k.mul(licht).mul(float(1).sub(F)).add(himmelGrob(normalize(Rf)).mul(F)),N,float(.34))})().toVar();
 m.emissiveNode=e.get('licht');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.roughnessNode=e.get('r');m.colorNode=vec3(0);m.aoNode=float(0);return m;
}
// Lava: zaehfluessig, 1000 bis 1200 Grad heiss. Oben schwimmt eine dunkle, erstarrte Haut in Schollen, in den Rissen sieht man die Glut; in der Mitte des Stroms reisst sie oefter auf als am Rand
function lavaStoff(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),vF=varying(attribute('fluss','vec4'),'vLava'),vA=varying(attribute('art','vec3'),'vLavaArt');
 const fluss=(s,k,v,takt)=>{const a=fract(U.zeit.div(takt)),b=fract(a.add(.5)),w=abs(a.mul(2).sub(1)),q=c=>S.r.sample(vec2(s.x,s.y.sub(v.mul(c.sub(.5)).mul(takt))).mul(k));return mix(q(a),q(b),w)};
 const e=Fn(()=>{const s=vec2(vF.z,vF.w),v=vA.x,r=vA.y,weit=smoothstep(-126,-150,positionWorld.z).toVar(),a=fluss(s,vec2(1/15,1/24),v,16).toVar(),b=fluss(s.add(7),vec2(1/5.2,1/9),v,9).toVar(),c=S.r.sample(positionWorld.xz.mul(1/3.3)).toVar();
  const riss=max(smoothstep(.050,.0,abs(a.b.sub(.5))),smoothstep(.045,.0,abs(b.g.sub(.5))).mul(.8)).mul(weit.mul(.6).oneMinus()).toVar(),offen=smoothstep(.52,.80,a.r.mul(.46).add(b.r.mul(.22)).add(r.mul(mix(.30,.46,weit)))).toVar(),h=max(riss.mul(smoothstep(0,.25,r).mul(.50).add(.26)),offen.mul(.84)).mul(c.g.mul(.35).add(.82)).clamp(0,1).toVar();
  const g=mix(mix(vec3(.05,.008,.002),vec3(1.3,.105,.008),smoothstep(.05,.32,h)),mix(vec3(5.2,.80,.045),vec3(11.,3.1,.30),smoothstep(.66,1,h)),smoothstep(.30,.70,h)).mul(sin(U.zeit.mul(.8).add(a.g.mul(18))).mul(.10).add(.95));
  return Erg(g.mul(U.lavaHell),normalize(vec3(a.r.sub(.5).add(b.r.sub(.5)).mul(.9),1,a.g.sub(.5).add(b.b.sub(.5)).mul(.9))),h)})().toVar();
 m.emissiveNode=e.get('licht');m.colorNode=vec3(.026,.021,.020);m.roughnessNode=float(.62);m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);return m;
}
export async function wasserBau(szene){
 const [inf,bb,sb]=await Promise.all([lade('bach.json','json'),entpacke('bach.bin'),lade('schaum.webp','blob').then(b=>createImageBitmap(b,{colorSpaceConversion:'none',premultiplyAlpha:'none'}))]);
 const st=new T.Texture(sb);st.flipY=false;st.wrapS=st.wrapT=T.RepeatWrapping;st.minFilter=T.LinearMipmapLinearFilter;st.magFilter=T.LinearFilter;st.generateMipmaps=true;st.anisotropy=4;st.needsUpdate=true;const schaumT=texture(st),KR=wasser.kr=kraeusel();wasser.schaumT=schaumT;wasser.inf=inf;
 const [nv,ni]=inf.band,[fv,fi]=inf.fall,[lv,li]=inf.lava,v=new Float32Array(bb,0,nv*10+fv*6+lv*10);let o=(nv*10+fv*6+lv*10)*4;
 const netz=(ab,n,k,teile,anz)=>{const ge=new T.BufferGeometry(),p=new T.InterleavedBuffer(v.slice(ab,ab+n*k),k);let q=0;for(const [na,w] of teile){ge.setAttribute(na,new T.InterleavedBufferAttribute(p,w,q));q+=w}ge.setIndex(new T.BufferAttribute(new Uint16Array(bb.slice(o,o+anz*2)),1));o+=anz*2;ge.computeBoundingSphere();return ge};
 const ge=netz(0,nv,10,[['position',3],['fluss',4],['art',3]],ni),gf=netz(nv*10,fv,6,[['position',3],['fall',3]],fi),gl=netz(nv*10+fv*6,lv,10,[['position',3],['fluss',4],['art',3]],li);
 const m=new T.MeshPhysicalNodeMaterial({metalness:0,ior:1.333,transparent:true,depthWrite:true});m.blending=T.NoBlending;m.color.setRGB(0,0,0);m.envMapIntensity=0;
 const vF=varying(attribute('fluss','vec4'),'vFluss'),vA=varying(attribute('art','vec3'),'vFlussArt'),grund=xz=>G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r;
 const bild=(t,s,dv,takt)=>{const a=fract(U.zeit.div(takt)),b=fract(a.add(.5)),w=abs(a.mul(2).sub(1)),q=k=>t.sample(s.sub(vec2(0,dv.mul(k.sub(.5)).mul(takt))));return mix(q(a),q(b).add(0),w)};    // zwei versetzte Phasen: das Muster fliesst, ohne sich zu verzerren
 const e=Fn(()=>{
  const P=positionWorld,xz=P.xz,V=normalize(P.sub(cameraPosition)).toVar(),dist=length(P.sub(cameraPosition)).toVar(),t=normalize(vF.xy).toVar(),s=vec2(vF.z,vF.w),v=vA.x,unten_=smoothstep(7.06,7.42,P.y).toVar();Discard(P.y.lessThan(S.r.sample(xz.mul(.11)).r.mul(.11).add(6.985)));   // unten_: am See laufen Schaum und Kraeusel aus, der Rand des Bachs ist unregelmaessig
  const tief=P.y.sub(grund(xz)).max(0).toVar();
  const a=bild(KR,s.mul(vec2(1,.55)).mul(1/3.4),v.mul(.55/3.4),2.6).toVar(),b=bild(KR,s.mul(vec2(1.25,.52)).mul(1/1.15).add(.3),v.mul(.62/1.15),1.4).toVar(),ruhig=smoothstep(.12,.8,v).mul(.8).add(.2),k=ruhig.mul(smoothstep(0,.35,tief).mul(.6).add(.4)).toVar(),nn=a.xy.sub(.5).mul(.40).add(b.xy.sub(.5).mul(.30)).mul(k).mul(mix(1,.42,smoothstep(8,45,dist))).toVar();
  const sl=vec2(t.y.negate(),t.x).mul(nn.x).add(t.mul(nn.y)).toVar(),N=normalize(vec3(sl.x.negate(),1,sl.y.negate())).toVar(),rauh=clamp(k.mul(.10).add(smoothstep(12,70,dist).mul(.16)).add(.05),.05,.4).toVar();
  const Rf=reflect(V,N).toVar();Rf.y.assign(abs(Rf.y).add(.02));Rf.assign(normalize(Rf));const co=clamp(dot(N,V.negate()),.02,1),F=float(.02).add(float(.98).mul(pow(float(1).sub(co),5))).toVar();
  const him=mix(himmelFarbe(Rf),himmelGrob(normalize(Rf.add(vec3(0,.12,0)))),smoothstep(.10,.34,rauh)).toVar(),ign=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(3.77)).mul(131))).toVar(),ss=vec4(0).toVar();
  If(dist.lessThan(90),()=>{ss.assign(spiegelung(positionView,normalize(cameraViewMatrix.mul(vec4(Rf,0)).xyz),ign))});him.assign(mix(him,ss.rgb,ss.a.mul(smoothstep(90,60,dist))));
  const schub=vec2(dot(N.xz,cameraViewMatrix.mul(vec4(1,0,0,0)).xz.normalize()),dot(N.xz,vec2(V.x,V.z).negate().normalize())).mul(clamp(tief,0,1)).mul(.42).div(dist.max(1.2)).mul(vec2(screenSize.y.div(screenSize.x),1));
  const z0=tiefeZu(TZ.sample(screenUV).level(0).r).toVar(),u1=clamp(screenUV.add(schub),.002,.998).toVar(),z1=tiefeZu(TZ.sample(u1).level(0).r).toVar(),ok=z1.lessThan(positionView.z.sub(.02)),uB=select(ok,u1,screenUV),zB=select(ok,z1,z0),weg=positionView.z.sub(zB).max(0).mul(dist.div(positionView.z.negate().max(.1))).min(12).toVar();
  const unten=SZ.sample(uB).level(0).rgb,dl=exp(vec3(.95,.42,.36).mul(weg).negate()).toVar(),so=U.sonne,licht=U.sonneFarbe.mul(so.y.max(0).mul(.35).add(.03)).add(himmelGrob(vec3(0,1,0)).mul(2.2)).toVar(),la=bodenSchatten(P).g.toVar();licht.addAssign(LAMPE.mul(la.mul(la)).mul(U.lampen).mul(1.4));
  const streu=vec3(.012,.030,.030).mul(licht),koerper=unten.mul(dl).add(streu.mul(float(1).sub(dl))).toVar();
  const f1=bild(schaumT,s.mul(vec2(1,.62)).mul(.42),v.mul(.62*.42),2.2).toVar(),f2=bild(schaumT,s.mul(vec2(1.3,.8)).mul(1.15).add(.4),v.mul(.92),1.1).toVar(),ff=f1.r.mul(.6).add(f2.g.mul(.4)).toVar();
  const kante=smoothstep(.30,.0,weg).mul(.62).mul(smoothstep(.2,1.,v).mul(.8).add(.2)),strom=smoothstep(.55,.95,a.z.mul(.6).add(b.z.mul(.4))).mul(smoothstep(.7,1.9,v)).mul(.5),sm=clamp(vA.y.add(kante).add(strom),0,1).mul(unten_).toVar(),sch=smoothstep(float(1).sub(sm).mul(.92).add(.06),float(1).sub(sm).mul(.92).add(.40),ff).mul(smoothstep(0,.15,sm)).toVar();
  return Erg(mix(koerper.mul(float(1).sub(F)).add(him.mul(F)),licht.mul(ff.mul(.20).add(.085)),sch.mul(.84)).mul(wasser.hell),N,mix(rauh,.8,sch));
 })().toVar();
 m.emissiveNode=e.get('licht');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.roughnessNode=e.get('r');m.colorNode=vec3(0);
 const me=new T.Mesh(ge,m);me.name='Bach';me.frustumCulled=false;me.receiveShadow=true;me.renderOrder=20;szene.add(me);wasser.mesh=me;
 // Wasserfall: fallende Straehnen
 const mf=new T.MeshStandardNodeMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,roughness:.5,metalness:0}),vS=varying(attribute('fall','vec3'),'vFall');
 mf.positionNode=Fn(()=>{const f=attribute('fall','vec3'),p=positionLocal.toVar(),w=sin(U.zeit.mul(5).add(f.x.mul(9)).add(f.y.mul(14)).add(f.z.mul(2))).mul(.05).mul(f.y);p.z.addAssign(w);p.x.addAssign(w.mul(.6));positionPrevious.assign(p);return p})();
 const q=Fn(()=>{const u=vS.x,t=vS.y,k=vS.z,lauf=U.zeit.mul(.92),y=pow(t.add(.02),.62),a=schaumT.sample(vec2(u.mul(.95).add(k.mul(.37)),y.mul(.62).sub(lauf.mul(.55)))).r,b=schaumT.sample(vec2(u.mul(2.4).add(k.mul(.7)),y.mul(.95).sub(lauf.mul(.9)))).g,c=S.r.sample(vec2(u.mul(1.3).add(k.mul(.21)),y.mul(.10).sub(lauf.mul(.07)))).b;
  // einzelne Straehnen, dazwischen schaut der Fels durch; unten reisst der Schleier zu Gischt auf
  const f=a.mul(.5).add(b.mul(.5)).toVar(),st=S.r.sample(vec2(u.mul(.23).add(k.mul(.31)).add(.07),t.mul(.03).add(k.mul(.5)))).g,fein=S.r.sample(vec2(u.mul(.85).add(k.mul(.13)),t.mul(.05).sub(lauf.mul(.02)))).r,strang=smoothstep(.30,.62,st.mul(.62).add(fein.mul(.38)).add(k.mul(.03))).toVar(),rand=smoothstep(1,.80,abs(u).add(c.sub(.5).mul(.35))),dicht=f.mul(.62).add(c.mul(.30)).add(strang.mul(.46)).sub(.30).toVar(),riss=smoothstep(.55,1.,t).mul(.24);
  const al=smoothstep(float(.16).add(riss),float(.56).add(riss),dicht).mul(rand).mul(smoothstep(0,.05,t)).mul(.95);
  return vec4(mix(vec3(.055,.085,.095),vec3(.40,.44,.46),smoothstep(.22,.86,dicht.add(f.sub(.5).mul(.5)))),al)})().toVar();
 mf.colorNode=q.rgb;mf.opacityNode=q.a;mf.normalNode=normalize(cameraViewMatrix.mul(vec4(normalize(vec3(vS.x.mul(.3),.55,1)),0)).xyz);
 const mw=new T.Mesh(gf,mf);mw.name='Wasserfall';mw.renderOrder=21;mw.receiveShadow=true;szene.add(mw);wasser.fall=mw;
 // Lava, See und Meer
 const ml=new T.Mesh(gl,lavaStoff());ml.name='Lava';ml.receiveShadow=true;ml.matrixAutoUpdate=false;szene.add(ml);wasser.lava=ml;
 const flach=(p,y,name,stoff)=>{const g=new T.BufferGeometry(),n=p.length;g.setAttribute('position',new T.Float32BufferAttribute(p.flatMap(([x,z])=>[x,y,z]),3));g.setAttribute('normal',new T.Float32BufferAttribute(p.flatMap(()=>[0,1,0]),3));g.setIndex([...Array(n-2).keys()].flatMap(i=>[0,i+2,i+1]));const m=new T.Mesh(g,stoff);m.name=name;m.receiveShadow=true;m.matrixAutoUpdate=false;szene.add(m);return m};
 wasser.see=flach([...Array(40).keys()].map(i=>{const w=i/40*Math.PI*2;return[SEE.x+Math.cos(w)*(SEE.a+3),SEE.z+Math.sin(w)*(SEE.b+3)]}),Y_SEE,'See',seeStoff());wasser.see.renderOrder=20;
 wasser.meer=flach([[-2400,240],[2400,240],[2400,2400],[-2400,2400]],Y_MEER,'Meer',meerStoff());wasser.meer.receiveShadow=false;
}
