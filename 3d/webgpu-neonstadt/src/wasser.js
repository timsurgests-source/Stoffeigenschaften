// Kanal und Teich: ruhiges Wasser mit kleinen Wellen aus dem Rauschbild, Brechung, Spiegelung (Himmel + Bildschirm). Dazu die Bildschirm-Spiegelung, die auch die Pfuetzen nutzen
import * as T from 'three/webgpu';
import {Fn,If,Loop,Break,vec2,vec3,vec4,float,mix,max,dot,sin,smoothstep,clamp,exp,pow,normalize,reflect,length,abs,fract,positionWorld,positionView,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,cameraNear,cameraFar,screenUV,screenSize,screenCoordinate,interleavedGradientNoise,viewportTexture,viewportDepthTexture,struct,select,depthToViewZ} from 'three/tsl';
import {W,U} from './welt.js';
import {himmelGrob,himmelFarbe,nebelFarbe,nebelMenge} from './himmel.js';
import {G,lampenlicht} from './gelaende.js';
import {S} from './schichten.js';
export const wasser={y:1.55,lage:p=>vec3(0,sin(p.x.mul(1.7).add(U.zeit.mul(1.5))).add(sin(p.y.mul(2.3).sub(U.zeit.mul(1.1)))).mul(.007),0)};   // lage: sanftes Schaukeln fuer Enten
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
export function wasserBau(szene){
 const g=new T.PlaneGeometry(25.5,193);g.rotateX(-Math.PI/2);g.translate(-28.75,wasser.y,-34.5);   // unter dem Land liegt die Flaeche verdeckt
 const m=new T.MeshBasicNodeMaterial({fog:false,transparent:true,depthWrite:true});m.blending=T.NoBlending;
 m.colorNode=Fn(()=>{
  const P=positionWorld,xz=P.xz,d=P.sub(cameraPosition).toVar(),dist=length(d).toVar(),V=d.div(dist).toVar(),t=U.zeit,uv=xz.add(128).div(256),sl=G.schatten.sample(uv).toVar(),tief=P.y.sub(G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r).max(0).toVar();
  const w1=S.r.sample(xz.mul(1/7.3).add(vec2(t.mul(.010),t.mul(.021)))).rg.sub(.5),w2=S.r.sample(xz.mul(1/2.9).sub(vec2(t.mul(.031),t.mul(-.024)))).gb.sub(.5),w3=S.r.sample(xz.mul(.93).add(vec2(t.mul(-.06),t.mul(.07)))).ba.sub(.5),boe=S.r.sample(xz.mul(1/41).add(vec2(t.mul(.008),0))).r.mul(1.2).add(.3),w=w1.mul(.050).add(w2.mul(.040)).add(w3.mul(.018).mul(smoothstep(40,8,dist))).mul(boe).toVar();
  const N=normalize(vec3(w.x,1,w.y)).toVar(),R=reflect(V,normalize(mix(N,vec3(0,1,0),smoothstep(15,120,dist).mul(.6)))).toVar();R.y.assign(abs(R.y).max(.006));R.assign(normalize(R));
  const co=clamp(dot(N,V.negate()),.02,1),F=float(.025).add(pow(float(1).sub(co),4.6).mul(.96)).toVar(),ign=interleavedGradientNoise(screenCoordinate.add(fract(t.mul(3.77)).mul(131))).toVar();
  const him=himmelFarbe(R).mul(mix(.45,1,smoothstep(.2,.8,sl.r))).toVar(),ss=vec4(0).toVar();If(dist.lessThan(170),()=>{ss.assign(spiegelung(positionView,normalize(cameraViewMatrix.mul(vec4(R,0)).xyz),ign,20,1.32))});him.assign(mix(him,ss.rgb,ss.a));
  // Brechung: was liegt unter der Oberflaeche
  const schub=w.mul(clamp(tief,0,1)).mul(1.1).div(dist.max(1.2)).mul(vec2(screenSize.y.div(screenSize.x),1)),z0=tiefeZu(TZ.sample(screenUV).level(0).r).toVar(),u1=clamp(screenUV.add(schub),.002,.998).toVar(),z1=tiefeZu(TZ.sample(u1).level(0).r).toVar(),ok=z1.lessThan(positionView.z.sub(.02)),uB=select(ok,u1,screenUV),zB=select(ok,z1,z0);
  const weg=positionView.z.sub(zB).max(0).mul(dist.div(positionView.z.negate().max(.1))).min(30).toVar(),dl=exp(vec3(1.05,.62,.60).mul(weg).negate()).toVar(),licht=U.sonneFarbe.mul(U.sonne.y.max(0).mul(.4).add(.05)).add(himmelGrob(vec3(0,1,0)).mul(2)).mul(sl.r).add(lampenlicht(sl.g,sl.b).mul(.5)),streu=U.see.mul(licht);
  const c=SZ.sample(uB).level(0).rgb.mul(dl).add(streu.mul(vec3(1).sub(dl))).mul(float(1).sub(F)).add(him.mul(F)).toVar();
  const saum=smoothstep(.10,.0,weg.mul(max(V.y.negate(),.15))).mul(smoothstep(60,20,dist)).mul(S.r.sample(xz.mul(.7).add(w.mul(2))).g.mul(.6).add(.2));c.assign(mix(c,licht.mul(.20),saum.mul(.35)));
  return vec4(mix(c,nebelFarbe(V),nebelMenge(P,cameraPosition)),1)})();
 const me=new T.Mesh(g,m);me.name='Kanal';me.renderOrder=20;szene.add(me);wasser.mesh=me;
}
