// Spiegelndes Eis und nasses Pflaster: durchsichtige Schicht knapp ueber dem Boden, die Berge, Haeuser, Laternen und Leute spiegelt
import * as T from 'three/webgpu';
import {Fn,Discard,min,uniform,vec2,vec3,vec4,float,int,positionWorld,positionView,positionLocal,positionPrevious,cameraPosition,cameraViewMatrix,normalize,reflect,length,dot,mix,max,abs,pow,smoothstep,clamp,interleavedGradientNoise,screenCoordinate,fract} from 'three/tsl';
import {U} from './welt.js';
import {S,METER,nPack} from './schichten.js';
import {G,pfuetzenMaske,basisNormale,geraeumt} from './gelaende.js';
import {spiegelung,spiegelbild} from './wasser.js';
import {himmelGrob,nebelFarbe,nebelMenge} from './himmel.js';
export const pfuetzen={weit:uniform(70),hell:uniform(.6),hell2:uniform(2.6)};
function material(){
 const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false});m.positionNode=Fn(()=>{const p=positionLocal.add(vec3(0,.012,0)).toVar();positionPrevious.assign(p);return p})();
 const e=Fn(()=>{
  const P=positionWorld,xz=P.xz,d=P.sub(cameraPosition).toVar(),dist=length(d).toVar(),V=d.div(dist).toVar(),uv=xz.add(128).div(256),m0=G.misch[0].sample(uv),decke=G.misch[1].sample(uv).a.toVar(),fein=S.r.sample(xz.mul(1/13.7).add(.37)).toVar(),korn=S.r.sample(xz.mul(1/3.3).add(.11));
  // Eis: blank, wo kein Schnee liegt; Reif und Risse sind matt
  const qe=xz.div(METER[2]),A=S.a.sample(qe).depth(int(2)),matt=smoothstep(.10,.42,A.a),eis=smoothstep(.55,.85,m0.b).mul(smoothstep(.30,.08,decke.add(korn.b.sub(.5).mul(.16)))).mul(matt.mul(.86).oneMinus()).toVar();
  // Strasse nach dem Streuen
  const pfl=smoothstep(.35,.65,m0.r).mul(geraeumt(xz)).toVar(),q=xz.div(METER[0]),h=S.h.sample(q).depth(int(0)).r,k=pfuetzenMaske(P,basisNormale(P).y,h,pfl,float(0),S.r.sample(xz.mul(1/61)),fein),pf=k.pf.toVar(),film=k.nass.mul(float(1).sub(pf)).mul(pfl).toVar(),nah=smoothstep(pfuetzen.weit,pfuetzen.weit.mul(.62),dist).toVar();
  const st=max(max(pf,film.mul(.62)),eis).mul(nah).toVar();Discard(st.lessThan(.015));
  const t=U.zeit,w1=S.r.sample(xz.mul(.9).add(vec2(t.mul(.05),t.mul(.03)))).ba.sub(.5),kn=nPack(S.n.sample(q).depth(int(0))).xy.mul(vec2(1,-1)),ke=nPack(S.n.sample(qe).depth(int(2))).xy.mul(vec2(1,-1)),n2=mix(mix(kn.mul(.16),w1.mul(.03),smoothstep(.2,.8,pf)),ke.mul(.05).add(fein.rg.sub(.5).mul(.012)),eis).toVar();
  const N=normalize(vec3(n2.x,1,n2.y)),R=reflect(V,N).toVar();R.y.assign(max(abs(R.y),.004));R.assign(normalize(R));const co=clamp(dot(V,N).negate(),.01,1),F=float(.02).add(pow(float(1).sub(co),5).mul(.98)).mul(1.35).add(.02).min(.94).toVar();
  const ign=interleavedGradientNoise(screenCoordinate.add(fract(t.mul(3.77)).mul(131))),c=mix(spiegelbild('see',P,R,float(1.2)),himmelGrob(normalize(R.add(vec3(0,.15,0)))).mul(.8),film.mul(.8)).toVar(),ss=spiegelung(positionView,normalize(cameraViewMatrix.mul(vec4(R,0)).xyz),ign,24,1.22).toVar();
  ss.rgb.mulAssign(min(1,mix(pfuetzen.hell,pfuetzen.hell2,smoothstep(.6,.95,max(pf,eis))).div(max(max(ss.r,ss.g),ss.b).max(.001))));   // Laternen auf feuchtem Stein: keine einzelnen grellen Punkte
  c.assign(mix(c,ss.rgb,ss.a));c.assign(mix(c,nebelFarbe(V),nebelMenge(P,cameraPosition)));return vec4(c,F.mul(st));
 })().toVar();
 m.colorNode=e.rgb;m.opacityNode=e.a;return m;
}
export function pfuetzenBau(szene){
 const g=new T.Group(),m=material(),kante=(b,x0,x1,z0,z1)=>b.max.x>x0&&b.min.x<x1&&b.max.z>z0&&b.min.z<z1;g.name='Pfuetzen';
 for(const k of G.kacheln){const b=k.geometry.boundingBox;if(!kante(b,-128,128,92,128)&&!kante(b,-3.5,3.5,19,80))continue;const x=new T.Mesh(k.geometry,m);x.renderOrder=19;g.add(x)}
 szene.add(g);pfuetzen.gruppe=g;
}
