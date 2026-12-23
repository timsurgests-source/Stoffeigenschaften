// Bildkette: Szene -> Lichtstrahlen, Umgebungsverschattung -> zeitliche Hochskalierung -> Bluehen, Farbstimmung
import * as T from 'three/webgpu';
import {pass,mrt,output,velocity,uniform,Fn,vec2,vec3,vec4,float,mix,uv,screenUV,screenCoordinate,interleavedGradientNoise,smoothstep,max,min,dot,pow,Loop,texture,normalize,length,exp,select,rtt,luminance,fract,sin,clamp,renderOutput,acesFilmicToneMapping,agxToneMapping} from 'three/tsl';
import {taau} from 'three/addons/tsl/display/TAAUNode.js';
import {bloom} from 'three/addons/tsl/display/BloomNode.js';
import {W,U} from './welt.js';
export const B={};
const g={kontrast:uniform(1.08),satt:uniform(1.1),warm:uniform(new T.Vector3(1,1,1)),schatten:uniform(new T.Vector3(1,1,1)),bel:uniform(1),vig:uniform(.32),korn:uniform(.018)};
B.g=g;
export function bildBau(R,szene,kam){
 const p=pass(szene,kam);p.setMRT(mrt({output,velocity}));p.getTexture('velocity').format=T.RGFormat;B.pass=p;
 const farbe=p.getTextureNode('output'),tiefe=p.getTextureNode('depth'),bew=p.getTextureNode('velocity');
 const ta=taau(farbe,tiefe,bew,kam);B.taau=ta;const bild=ta.getTextureNode();
 const bl=bloom(bild,.055,.8,.0);bl.smoothWidth.value=1;B.bloom=bl;
 const fertig=Fn(()=>{
  const u=uv(),px=vec2(1).div(vec2(bild.size()));
  const m=bild.sample(u).rgb.toVar();
  // leichte Schaerfung
  const n=bild.sample(u.add(vec2(px.x,0))).rgb.add(bild.sample(u.sub(vec2(px.x,0))).rgb).add(bild.sample(u.add(vec2(0,px.y))).rgb).add(bild.sample(u.sub(vec2(0,px.y))).rgb).mul(.25);
  m.assign(max(m.add(m.sub(n).clamp(-1,1).mul(.35)),0));
  m.assign(m.mul(.93).add(bl.rgb));
  const v=u.sub(.5).mul(vec2(1.05,.9)),d=dot(v,v);m.mulAssign(smoothstep(.95,.12,d.mul(g.vig.mul(3.2))).mul(.35).add(.65));
  m.mulAssign(g.bel);
  // Farbstimmung vor der Tonwertkurve
  const l=luminance(m);m.assign(mix(vec3(l),m,g.satt).max(0));m.mulAssign(mix(vec3(g.schatten),vec3(g.warm),smoothstep(.02,.6,l)));
  m.assign(pow(m.div(.18).max(1e-5),vec3(g.kontrast)).mul(.18));
  const t=kurve(m);
  const k=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(7.13)).mul(217))).sub(.5);
  return vec4(t.add(k.mul(g.korn).mul(float(1).sub(luminance(t)).mul(.7).add(.3))).max(0),1);
 });
 const P=new T.RenderPipeline(R);P.outputColorTransform=false;P.outputNode=Fn(()=>vec4(fertig().rgb.pow(vec3(1/2.2)),1))();B.kette=P;
 return B;
}
// Tonwertkurve nach Uchimura (kraeftige, filmische Kurve) mit sanftem Ausbleichen sehr heller Farben
const kurve=Fn(([x0])=>{
 const l=max(x0.r,max(x0.g,x0.b)),x=mix(x0,vec3(l),smoothstep(1.2,9,l).mul(.55));
 const P=1.0,a=1.0,m=.22,l0=(P-m)*.4/a,S0=m+l0,S1=m+a*l0,C2=(a*P)/(P-S1),CP=-C2/P,c=1.33;
 const w0=float(1).sub(smoothstep(0,m,x)),w2=x.greaterThan(m+l0).select(vec3(1),vec3(0)),w1=vec3(1).sub(w0).sub(w2);
 const T0=pow(x.div(m).max(0),vec3(c)).mul(m),L=x.sub(m).mul(a).add(m),Sx=float(P).sub(exp(x.sub(S0).mul(CP)).mul(P-S1));
 return T0.mul(w0).add(L.mul(w1)).add(Sx.mul(w2)).clamp(0,1);
});
export function stimmung(z){g.kontrast.value=z.grad.kontrast;g.satt.value=z.grad.satt;g.warm.value.set(...z.grad.warm);g.schatten.value.set(...z.grad.schatten);g.bel.value=z.belichtung}
