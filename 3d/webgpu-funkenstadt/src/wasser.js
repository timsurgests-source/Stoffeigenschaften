// Meer: Flaechennetz um die Kamera, Wellen aus wellen.js, Brechung, Spiegelung (Himmel + Bildschirm), Schaum, Sonnenglitzern
import * as T from 'three/webgpu';
import {Fn,If,Loop,Break,vec2,vec3,vec4,float,int,texture,uniform,mix,max,min,dot,smoothstep,clamp,exp,pow,normalize,reflect,length,abs,fract,sin,positionLocal,positionWorld,positionView,positionPrevious,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,cameraNear,cameraFar,screenUV,screenSize,screenCoordinate,interleavedGradientNoise,viewportTexture,viewportDepthTexture,varying,struct,saturate,select,mrt,velocity,output} from 'three/tsl';
import {depthToViewZ} from 'three/tsl';
import {W,U,lade} from './welt.js';
import {STUFEN,wellen,wellenBau} from './wellen.js';
import {himmelGrob,himmelFarbe,nebelFarbe} from './himmel.js';
import {G} from './gelaende.js';
import {S} from './schichten.js';
const Erg=struct({licht:'vec3',n:'vec3',r:'float',schaum:'float'},'Wasser');
export const wasser={oel:uniform(0)};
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
export async function wasserBau(szene){
 wellenBau();
 const sb=await createImageBitmap(await lade('schaum.webp','blob'),{colorSpaceConversion:'none',premultiplyAlpha:'none'}),st=new T.Texture(sb);st.flipY=false;st.wrapS=st.wrapT=T.RepeatWrapping;st.minFilter=T.LinearMipmapLinearFilter;st.magFilter=T.LinearFilter;st.generateMipmaps=true;st.anisotropy=4;st.needsUpdate=true;const schaumT=texture(st);
 // Strahlennetz: innen dicht, aussen weit
 const ringe=190,seg=168,p=[],ix=[];for(let r=0;r<=ringe;r++){const d=r===0?0:.6*Math.pow(3300/.6,(r-1)/(ringe-1));for(let s=0;s<seg;s++){const a=(s+(r&1)*.5)/seg*Math.PI*2;p.push(Math.cos(a)*d,0,Math.sin(a)*d)}}
 for(let r=0;r<ringe;r++)for(let s=0;s<seg;s++){const a=r*seg+s,b=r*seg+(s+1)%seg,c=a+seg,d=b+seg;if(r&1)ix.push(a,b,c,b,d,c);else ix.push(a,d,c,a,b,d)}
 const ge=new T.BufferGeometry();ge.setAttribute('position',new T.Float32BufferAttribute(p,3));ge.setIndex(ix);
 const m=new T.MeshPhysicalNodeMaterial({metalness:0,ior:1.333,transparent:true,depthWrite:true});m.blending=T.NoBlending;m.color.setRGB(0,0,0);m.envMapIntensity=0;m.specularIntensity=1;
 const mitte=uniform(new T.Vector2()),mitteVor=uniform(new T.Vector2()),L0=wellen.disp.map(t=>texture(t)),NE=wellen.stei.map(t=>texture(t));
 const grund=xz=>G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r;
 const lage=(xz)=>{const d=length(xz.sub(mitte)),w0=smoothstep(420,120,d),w1=smoothstep(60,14,d),tief=grund(xz).negate(),fl=smoothstep(-.1,1.6,tief).mul(.8).add(.2);
  const inn=max(abs(xz.x),abs(xz.y)).lessThan(127).select(fl,float(1));
  return L0[0].sample(wellen.uv(xz,0)).level(0).xyz.mul(w0).add(L0[1].sample(wellen.uv(xz,1)).level(0).xyz.mul(w1)).mul(inn)};
 wasser.lage=lage;const flach=varying(vec2(0),'vWasserXZ');
 m.positionNode=Fn(()=>{const xz=positionLocal.xz.add(mitte).toVar(),v=lage(xz).toVar();flach.assign(xz);const q=vec3(xz.x,0,xz.y).add(v);positionPrevious.assign(q);return q})();
 const e=Fn(()=>{
  const xz=flach,P=positionWorld,V=normalize(P.sub(cameraPosition)).toVar(),dist=length(P.sub(cameraPosition)).toVar(),gn=grund(xz).toVar(),drin=max(abs(xz.x),abs(xz.y)).lessThan(127).select(float(1),float(0)),tief=mix(float(6),P.y.sub(gn).max(0),drin).toVar();
  const ruhe=mix(1,smoothstep(0,1.5,tief).mul(.75).add(.25),drin);
  const a=NE[0].sample(wellen.uv(xz,0)).toVar(),b=NE[1].sample(wellen.uv(xz,1)).toVar(),c=NE[2].sample(wellen.uv(xz,2)).toVar();
  const boe=S.r.sample(xz.mul(1/210).add(vec2(U.zeit.mul(.0045),0))).r.mul(1.1).add(.42).toVar(); // Boen: glatte und rauhe Flecken
  const sl=a.xy.add(b.xy.mul(boe)).add(c.xy.mul(boe)).mul(ruhe).toVar();
  const varianz=a.z.sub(dot(a.xy,a.xy)).max(0).add(b.z.sub(dot(b.xy,b.xy)).max(0).mul(boe)).add(c.z.sub(dot(c.xy,c.xy)).max(0).mul(boe)).mul(ruhe).toVar();
  const N=normalize(vec3(sl.x.negate(),1,sl.y.negate())).toVar(),rauh=clamp(pow(varianz.mul(2).add(.0009),.25),.05,.6).toVar();
  // Spiegelrichtung; unter den Horizont zeigende Strahlen flach nach oben klappen
  const Rf=reflect(V,normalize(mix(N,vec3(0,1,0),smoothstep(20,400,dist).mul(.35)))).toVar();Rf.y.assign(abs(Rf.y).add(rauh.mul(.10)));Rf.assign(normalize(Rf));
  const co=clamp(dot(N,V.negate()),.02,1),F=float(.02).add(float(.98).mul(pow(float(1).sub(co),5.0)).mul(mix(1,.55,smoothstep(.12,.5,rauh)))).toVar();
  const him=mix(himmelFarbe(Rf),himmelGrob(normalize(Rf.add(vec3(0,.12,0)))),smoothstep(.10,.34,rauh)).toVar();
  const ign=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(3.77)).mul(131))).toVar();
  const ss=vec4(0).toVar();If(dist.lessThan(260),()=>{ss.assign(spiegelung(positionView,normalize(cameraViewMatrix.mul(vec4(Rf,0)).xyz),ign))});
  him.assign(mix(him,ss.rgb,ss.a.mul(smoothstep(260,180,dist))));
  // Brechung: was liegt unter der Oberflaeche
  const schub=vec2(dot(N.xz,cameraViewMatrix.mul(vec4(1,0,0,0)).xz.normalize()),dot(N.xz,vec2(V.x,V.z).negate().normalize())).mul(vec2(1,1)).mul(clamp(tief,0,1)).mul(.55).div(dist.max(1.2)).mul(vec2(screenSize.y.div(screenSize.x),1));
  const uv0=screenUV,z0=tiefeZu(TZ.sample(uv0).level(0).r).toVar(),u1=clamp(uv0.add(schub),.002,.998).toVar(),z1=tiefeZu(TZ.sample(u1).level(0).r).toVar();
  const ok=z1.lessThan(positionView.z.sub(.02)),uB=select(ok,u1,uv0),zB=select(ok,z1,z0),weg=positionView.z.sub(zB).max(0).mul(dist.div(positionView.z.negate().max(.1))).min(60).toVar();
  const unten=SZ.sample(uB).level(0).rgb,sig=vec3(.62,.155,.115),dl=exp(sig.mul(weg).negate()).toVar();
  const so=U.sonne,licht=U.sonneFarbe.mul(so.y.max(0).mul(.5).add(.05)).add(himmelGrob(vec3(0,1,0)).mul(2.2)),streu=U.see.mul(licht).mul(mix(1,1.5,smoothstep(3,.3,tief))).toVar();
  const kamm=P.y.mul(4).add(.35).clamp(0,1).mul(pow(max(dot(V,so),0),3)).mul(pow(float(1).sub(co),2));streu.addAssign(U.see.mul(U.sonneFarbe).mul(kamm).mul(2.2));
  const koerper=unten.mul(dl).add(streu.mul(float(1).sub(dl))).toVar();
  // Schaum: Brandungssaum am Strand, Saum an Koerpern, einzelne Kaemme
  const fu=xz.mul(.21),f1=schaumT.sample(fu.add(sl.mul(.10)).add(vec2(U.zeit.mul(.012),U.zeit.mul(.006)))).r,f2=schaumT.sample(fu.mul(2.3).sub(vec2(U.zeit.mul(.021),0))).g,ff=f1.mul(.62).add(f2.mul(.38)).toVar();
  const ns=S.r.sample(xz.mul(1/17)).r,wo=fract(tief.mul(1.15).add(ns.mul(1.3)).add(U.zeit.mul(.085))).toVar(),saum=smoothstep(.0,.10,wo).mul(smoothstep(1,.30,wo)).mul(smoothstep(.95,.05,tief)).mul(drin);
  const kante=smoothstep(.16,.0,tief).mul(drin),koerperNah=smoothstep(.42,.0,weg.mul(max(V.y.negate(),.12))).mul(.55).mul(smoothstep(90,30,dist));
  const kaemme=smoothstep(.30,.62,a.w.mul(-1).add(b.w.mul(-.25))).mul(boe).mul(.4);
  const sm=clamp(saum.mul(1.05).add(kante).add(koerperNah).add(kaemme),0,1).toVar(),schaum=smoothstep(float(1).sub(sm).mul(.92).add(.06),float(1).sub(sm).mul(.92).add(.36),ff).mul(smoothstep(0,.12,sm)).toVar();
  const l=mix(koerper.mul(float(1).sub(F)).add(him.mul(F)),licht.mul(.24),schaum.mul(.88)).toVar();
  // Oelfilm (Auftrag von Ole): duenne Schicht, die je nach Dicke und Blickwinkel in Regenbogenfarben schillert
  If(wasser.oel.greaterThan(.01).and(length(xz.sub(vec2(-50.5,8.6))).lessThan(9)),()=>{const zi=U.zeit,o=xz.add(sl.mul(.25)),n1=S.r.sample(o.mul(.043).add(vec2(zi.mul(.0021),zi.mul(-.0016)))).toVar(),n2=S.r.sample(o.mul(.16).add(n1.rg.mul(.35)).add(vec2(zi.mul(-.004),0))).toVar(),r_=length(xz.sub(vec2(-50.5,8.6)).mul(vec2(1,.82)));
   const fl=smoothstep(.40,.56,n1.r.mul(.62).add(n2.g.mul(.38)).add(smoothstep(7.5,1.5,r_).mul(.34)).sub(.17)).mul(smoothstep(8.2,5.5,r_)).mul(wasser.oel).mul(float(1).sub(schaum)).toVar(),dick=n2.r.mul(2.1).add(n1.b.mul(1.7)).add(fl.mul(.9)).mul(mix(1,.72,pow(float(1).sub(co),2))).mul(6.283).toVar(),far=vec3(sin(dick),sin(dick.add(2.1)),sin(dick.add(4.2))).mul(.5).add(.5);
   l.assign(mix(l,mix(koerper.mul(vec3(.62,.56,.46)),him,clamp(F.mul(1.7).add(.05),0,1)).add(him.add(licht.mul(.05)).mul(far.sub(.32)).mul(.34)).max(0),fl))});
  return Erg(l,N,mix(rauh,.8,schaum),schaum);
 })().toVar();
 m.emissiveNode=e.get('licht');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.roughnessNode=e.get('r');m.colorNode=vec3(0);
 const me=new T.Mesh(ge,m);me.name='Meer';me.frustumCulled=false;me.receiveShadow=true;me.renderOrder=20;szene.add(me);wasser.mesh=me;
 W.takt.push(()=>{mitteVor.value.copy(mitte.value);mitte.value.set(W.kamera.position.x,W.kamera.position.z)});
}
