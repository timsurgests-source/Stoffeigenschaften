// Pfuetzen und nasses Pflaster: durchsichtige Schicht knapp ueber dem Boden, die Haeuser, Laternen und Himmel spiegelt
import * as T from 'three/webgpu';
import {Fn,Discard,min,uniform,vec2,vec3,vec4,float,int,positionWorld,positionView,positionLocal,positionPrevious,cameraPosition,cameraViewMatrix,normalize,reflect,length,dot,mix,max,abs,pow,smoothstep,clamp,interleavedGradientNoise,screenCoordinate,fract,select} from 'three/tsl';
import {U} from './welt.js';
import {S,nPack} from './schichten.js';
import {G,pfuetzenMaske,basisNormale} from './gelaende.js';
import {spiegelung} from './wasser.js';
import {himmelFarbe,himmelGrob,nebelFarbe,nebelMenge} from './himmel.js';
export const pfuetzen={weit:uniform(70),hell:uniform(.6),hell2:uniform(2.6)};
function material(){
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false});m.positionNode=Fn(()=>{const p=positionLocal.add(vec3(0,.014,0)).toVar();positionPrevious.assign(p);return p})();
 const e=Fn(()=>{
  const P=positionWorld,xz=P.xz,d=P.sub(cameraPosition).toVar(),dist=length(d).toVar(),V=d.div(dist).toVar(),uv=xz.add(128).div(256),m0=G.misch[0].sample(uv).toVar(),m1=G.misch[1].sample(uv).toVar(),hart=m0.r.add(m0.b.mul(.8)).add(m1.r).add(m1.g).toVar(),pfl=smoothstep(.35,.65,hart).mul(mix(1,.8,m0.b)).toVar();
  Discard(pfl.lessThan(.02).or(dist.greaterThan(pfuetzen.weit)));
  const a=max(m0.r,m0.b),b=max(m1.r,m1.g),i=select(a.greaterThan(b),select(m0.r.greaterThan(m0.b),int(0),int(2)),select(m1.r.greaterThan(m1.g),int(3),int(4))).toVar();   // welcher Belag liegt hier
  const by=basisNormale(P).y,q=xz.div(S.meter.element(i)).toVar(),h=S.h.sample(q).depth(i).r,gross=S.r.sample(xz.mul(1/61)),fein=S.r.sample(xz.mul(1/13.7).add(.37)),k=pfuetzenMaske(P,by,h,pfl,gross,fein),pf=k.pf.toVar(),film=k.nass.mul(float(1).sub(pf)).mul(pfl).toVar(),nah=smoothstep(pfuetzen.weit,pfuetzen.weit.mul(.62),dist).toVar();
  const st=max(pf,film.mul(.62)).mul(nah).toVar();Discard(st.lessThan(.015));
  const t=U.zeit,w1=S.r.sample(xz.mul(.9).add(vec2(t.mul(.05),t.mul(.03)))).ba.sub(.5),w2=S.r.sample(xz.mul(2.3).sub(vec2(t.mul(.07),t.mul(-.045)))).ab.sub(.5),kn=nPack(S.n.sample(q).depth(i)).xy.mul(vec2(1,-1)),n2=mix(kn.mul(.16),w1.add(w2).mul(.030).mul(U.windStaerke),smoothstep(.2,.8,pf)).toVar();
  const N=normalize(vec3(n2.x,1,n2.y)),R=reflect(V,N).toVar();R.y.assign(max(abs(R.y),.004));R.assign(normalize(R));const co=clamp(dot(V,N).negate(),.01,1),F=float(.02).add(pow(float(1).sub(co),5).mul(.98)).mul(1.35).add(.02).min(.94).toVar();
  const ign=interleavedGradientNoise(screenCoordinate.add(fract(t.mul(3.77)).mul(131))),c=mix(himmelFarbe(R),himmelGrob(normalize(R.add(vec3(0,.15,0)))).mul(.8),film.mul(.8)).toVar(),ss=spiegelung(positionView,normalize(cameraViewMatrix.mul(vec4(R,0)).xyz),ign,24,1.22).toVar();
  ss.rgb.mulAssign(min(1,mix(pfuetzen.hell,pfuetzen.hell2,smoothstep(.6,.95,pf)).div(max(max(ss.r,ss.g),ss.b).max(.001))));   // Laternen auf feuchtem Stein: keine einzelnen grellen Punkte
  c.assign(mix(c,ss.rgb,ss.a));c.assign(mix(c,nebelFarbe(V),nebelMenge(P,cameraPosition)));return vec4(c,F.mul(st));
 })().toVar();
 m.colorNode=e.rgb;m.opacityNode=e.a;return m;
}
export function pfuetzenBau(szene){
 const g=new T.Group(),m=material(),kante=(b,x0,x1,z0,z1)=>b.max.x>x0&&b.min.x<x1&&b.max.z>z0&&b.min.z<z1;g.name='Pfuetzen';
 for(const k of G.kacheln){if(!kante(k.geometry.boundingBox,-62,124,-55,42))continue;const x=new T.Mesh(k.geometry,m);x.renderOrder=19;g.add(x)}
 szene.add(g);pfuetzen.gruppe=g;
}
