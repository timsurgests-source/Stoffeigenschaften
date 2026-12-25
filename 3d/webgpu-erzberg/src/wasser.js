// Bergbach: fliessendes Wasser (Band aus bau/bach.py), Wasserfall mit Gischt; dazu die Bildschirm-Spiegelung fuer Bach und Pfuetzen
import * as T from 'three/webgpu';
import {Fn,If,Loop,Break,vec2,vec3,vec4,float,texture,uniform,mix,max,min,dot,smoothstep,clamp,exp,pow,normalize,reflect,length,abs,fract,sin,positionLocal,positionWorld,positionView,positionPrevious,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,cameraNear,cameraFar,screenUV,screenSize,screenCoordinate,interleavedGradientNoise,viewportTexture,viewportDepthTexture,varying,struct,select,attribute,depthToViewZ} from 'three/tsl';
import {W,U,lade,entpacke} from './welt.js';
import {himmelGrob,himmelFarbe,nebelFarbe} from './himmel.js';
import {G,LAMPE,bodenSchatten} from './gelaende.js';
import {S} from './schichten.js';
const Erg=struct({licht:'vec3',n:'vec3',r:'float'},'Wasser');
export const wasser={hell:uniform(1)};
const tt=new T.DepthTexture(1,1);tt.type=T.FloatType;tt.name='Tiefe hinter dem Wasser';
export const SZ=viewportTexture(screenUV,null,new T.FramebufferTexture()),TZ=viewportDepthTexture(screenUV,null,tt);
export const tiefeZu=d=>depthToViewZ(d,cameraNear,cameraFar,W.kamera);
// Bildschirm-Spiegelung: Strahl im Bildraum verfolgen. Liefert rgb + Treffer
export const spiegelung=(P,Rv,rausch,schritte=16,weit=1.42)=>{
 const erg=vec4(0).toVar(),t=float(.35).add(rausch.mul(.3)).toVar(),letzt=float(0).toVar(),da=float(0).toVar();
 const zuUv=q=>{const c=cameraProjectionMatrix.mul(vec4(q,1));return vec3(c.xy.div(c.w).mul(vec2(.5,-.5)).add(.5),c.w)};
 Loop(schritte,()=>{
  const Q=P.add(Rv.mul(t)).toVar(),s=zuUv(Q).toVar();
  If(s.z.lessThan(.05).or(s.x.lessThan(0)).or(s.x.greaterThan(1)).or(s.y.lessThan(0)).or(s.y.greaterThan(1)),()=>{Break()});
  const z=tiefeZu(TZ.sample(s.xy).level(0).r).toVar(),diff=z.sub(Q.z).toVar(); // >0: Strahl ist hinter der Flaeche
  If(diff.greaterThan(0).and(diff.lessThan(t.sub(letzt).mul(1.6).add(.5))),()=>{da.assign(1);Break()});
  letzt.assign(t);t.assign(t.mul(weit).add(.12));
 });
 If(da.greaterThan(.5),()=>{
  const a=letzt.toVar(),b=t.toVar();
  Loop(5,()=>{const m=a.add(b).mul(.5).toVar(),Q=P.add(Rv.mul(m)).toVar(),s=zuUv(Q).toVar(),z=tiefeZu(TZ.sample(s.xy).level(0).r);If(z.greaterThan(Q.z),()=>{b.assign(m)}).Else(()=>{a.assign(m)})});
  const s=zuUv(P.add(Rv.mul(b))).xy.toVar(),rand=smoothstep(0,.07,s.x).mul(smoothstep(1,.93,s.x)).mul(smoothstep(0,.05,s.y)).mul(smoothstep(1,.96,s.y));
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
export async function wasserBau(szene){
 const [inf,bb,sb]=await Promise.all([lade('bach.json','json'),entpacke('bach.bin'),lade('schaum.webp','blob').then(b=>createImageBitmap(b,{colorSpaceConversion:'none',premultiplyAlpha:'none'}))]);
 const st=new T.Texture(sb);st.flipY=false;st.wrapS=st.wrapT=T.RepeatWrapping;st.minFilter=T.LinearMipmapLinearFilter;st.magFilter=T.LinearFilter;st.generateMipmaps=true;st.anisotropy=4;st.needsUpdate=true;const schaumT=texture(st),KR=wasser.kr=kraeusel();wasser.schaumT=schaumT;wasser.inf=inf;
 const [nv,ni]=inf.band,[fv,fi]=inf.fall,v=new Float32Array(bb,0,nv*10+fv*6);let o=(nv*10+fv*6)*4;
 const netz=(ab,n,k,teile,anz)=>{const ge=new T.BufferGeometry(),p=new T.InterleavedBuffer(v.slice(ab,ab+n*k),k);let q=0;for(const [na,w] of teile){ge.setAttribute(na,new T.InterleavedBufferAttribute(p,w,q));q+=w}ge.setIndex(new T.BufferAttribute(new Uint16Array(bb.slice(o,o+anz*2)),1));o+=anz*2;ge.computeBoundingSphere();return ge};
 const ge=netz(0,nv,10,[['position',3],['fluss',4],['art',3]],ni),gf=netz(nv*10,fv,6,[['position',3],['fall',3]],fi);
 const m=new T.MeshPhysicalNodeMaterial({metalness:0,ior:1.333,transparent:true,depthWrite:true});m.blending=T.NoBlending;m.color.setRGB(0,0,0);m.envMapIntensity=0;
 const vF=varying(attribute('fluss','vec4'),'vFluss'),vA=varying(attribute('art','vec3'),'vFlussArt'),grund=xz=>G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r;
 const bild=(t,s,dv,takt)=>{const a=fract(U.zeit.div(takt)),b=fract(a.add(.5)),w=abs(a.mul(2).sub(1)),q=k=>t.sample(s.sub(vec2(0,dv.mul(k.sub(.5)).mul(takt))));return mix(q(a),q(b).add(0),w)};    // zwei versetzte Phasen: das Muster fliesst, ohne sich zu verzerren
 const e=Fn(()=>{
  const P=positionWorld,xz=P.xz,V=normalize(P.sub(cameraPosition)).toVar(),dist=length(P.sub(cameraPosition)).toVar(),t=normalize(vF.xy).toVar(),s=vec2(vF.z,vF.w),v=vA.x,tief=P.y.sub(grund(xz)).max(0).toVar();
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
  const kante=smoothstep(.30,.0,weg).mul(.62).mul(smoothstep(.2,1.,v).mul(.8).add(.2)),strom=smoothstep(.55,.95,a.z.mul(.6).add(b.z.mul(.4))).mul(smoothstep(.7,1.9,v)).mul(.5),sm=clamp(vA.y.add(kante).add(strom),0,1).toVar(),sch=smoothstep(float(1).sub(sm).mul(.92).add(.06),float(1).sub(sm).mul(.92).add(.40),ff).mul(smoothstep(0,.15,sm)).toVar();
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
}
