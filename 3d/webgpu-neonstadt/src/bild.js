// Bildkette: Szene -> Lichtstrahlen, Umgebungsverschattung -> zeitliche Hochskalierung -> Bluehen, Farbstimmung
import * as T from 'three/webgpu';
import {If,pass,mrt,output,velocity,uniform,Fn,vec2,vec3,vec4,float,mix,uv,screenUV,screenCoordinate,interleavedGradientNoise,smoothstep,max,min,dot,pow,Loop,texture,normalize,length,exp,select,rtt,luminance,fract,sin,clamp,renderOutput,acesFilmicToneMapping,agxToneMapping} from 'three/tsl';
import {taau} from 'three/addons/tsl/display/TAAUNode.js';
import {bloom} from 'three/addons/tsl/display/BloomNode.js';
import {W,U} from './welt.js';
export const B={};
const g={kontrast:uniform(1.08),satt:uniform(1.1),warm:uniform(new T.Vector3(1,1,1)),schatten:uniform(new T.Vector3(1,1,1)),bel:uniform(1),vig:uniform(.32),korn:uniform(.014),sonnenOrt:uniform(new T.Vector2()),strahl:uniform(0),tief:uniform(0),fokus:uniform(3)};
B.g=g;
export function bildBau(R,szene,kam){
 const p=pass(szene,kam);p.setMRT(mrt({output,velocity}));p.getTexture('velocity').format=T.RGFormat;B.pass=p;
 const farbe=p.getTextureNode('output'),tiefe=p.getTextureNode('depth'),bew=p.getTextureNode('velocity');
 const ta=taau(farbe,tiefe,bew,kam);B.taau=ta;const bild=ta.getTextureNode();
 // nach einem Schnitt oder Lichtwechsel: alte Bilder vergessen. Zweimal, denn im ersten Bild danach zeigen die Bewegungsvektoren noch auf die alte Kamera (aus Glutheim uebernommen)
 const leer=()=>ta._historyRenderTarget.setSize(1,1);let noch=0;B.neustart=()=>{leer();noch=2};B.takt=()=>{if(noch&&!--noch)leer()};
 const bl=bloom(bild,.055,.8,.0);bl.smoothWidth.value=1;B.bloom=bl;
 // Lichtstrahlen: freier Himmel um die Sonne wird vom Sonnenort weg verwischt (kleines Bild, reicht fuer weiches Licht)
 const strahlenT=rtt(Fn(()=>{
  const u=uv().toVar(),w=g.sonnenOrt.sub(u).toVar(),s=float(0).toVar(),se=vec2(kam.aspect,1);
  const N=26;Loop(N,({i})=>{const t=float(i).add(.5).div(N),q=u.add(w.mul(t.mul(.92))).toVar(),d=length(g.sonnenOrt.sub(q).mul(se)),frei=tiefe.sample(q).level(0).r.lessThan(1e-7).select(float(1),float(0)),drin=q.x.greaterThan(0).and(q.x.lessThan(1)).and(q.y.greaterThan(0)).and(q.y.lessThan(1)).select(float(1),float(.55));s.addAssign(frei.mul(drin).mul(exp(d.mul(-3.4))).mul(float(1).sub(t.mul(.55))))});
  return vec4(vec3(s.div(N)),1)})(),384,264,{type:T.HalfFloatType,depthBuffer:false});B.strahlenT=strahlenT;
 // Tiefenunschaerfe (nur im Gespraech): Hintergrund als weiche Lichtscheiben, die Person bleibt scharf
 const zu=d=>float(kam.near*kam.far).div(d.mul(kam.far-kam.near).add(kam.near)),coc=q=>{const z=zu(tiefe.sample(q).level(0).r);return clamp(z.sub(g.fokus).sub(.45).div(z).mul(1.12),0,1)};
 const weichT=rtt(Fn(()=>{
  const u=uv().toVar(),px=vec2(1/kam.aspect,1).mul(.021).toVar(),c0=coc(u).toVar(),rad=select(c0.lessThan(.03),float(.6),c0).toVar(),dr=interleavedGradientNoise(screenCoordinate).mul(6.283).toVar(),s=vec4(bild.sample(u).level(0).rgb.mul(c0.add(.001)),c0.add(.001)).toVar();
  const N=26;Loop(N,({i})=>{const f=float(i).add(.6),r=f.div(N).sqrt(),w=f.mul(2.39996).add(dr),q=u.add(vec2(w.cos(),w.sin()).mul(r.mul(rad)).mul(px)).toVar(),c=coc(q).toVar(),b=bild.sample(q).level(0).rgb.toVar(),g_=smoothstep(.02,.25,c).mul(luminance(b).min(6).mul(.45).add(1));s.addAssign(vec4(b,1).mul(g_))});
  return vec4(s.rgb.div(s.a),1)})(),null,null,{type:T.HalfFloatType,depthBuffer:false,resolutionScale:.25,autoUpdate:false});B.weichT=weichT;W.takt.push(()=>{if(g.tief.value>.01)weichT.textureNeedsUpdate=true});
 const fertig=Fn(()=>{
  const u=uv(),px=vec2(1).div(vec2(bild.size()));
  const m=bild.sample(u).rgb.toVar();
  If(g.tief.greaterThan(.01),()=>{
   const tp=vec2(1).div(vec2(tiefe.size())),a=float(0).toVar();for(const x of [-1,0,1])for(const y of [-1,0,1])a.addAssign(coc(u.add(tp.mul(vec2(x,y)))).mul((2-Math.abs(x))*(2-Math.abs(y))/16));
   const h=px.mul(2.2),w=weichT.sample(u.add(h)).level(0).rgb.add(weichT.sample(u.sub(h)).level(0).rgb).add(weichT.sample(u.add(h.mul(vec2(1,-1)))).level(0).rgb).add(weichT.sample(u.add(h.mul(vec2(-1,1)))).level(0).rgb).mul(.25);
   m.assign(mix(m,w,smoothstep(.10,.42,a).mul(g.tief)))});
  // leichte Schaerfung; nie viel dunkler als der dunkelste Nachbar, sonst bekommen Funken, Lampen und Blitze schwarze Raender
  const n=[vec2(px.x,0),vec2(px.x,0).negate(),vec2(0,px.y),vec2(0,px.y).negate()].map(d=>bild.sample(u.add(d)).rgb.toVar()),dunkel=n.reduce((a,b)=>min(a,b),m);
  m.assign(max(m.add(m.sub(n[0].add(n[1]).add(n[2]).add(n[3]).mul(.25)).clamp(-1,1).mul(float(.35).mul(g.tief.mul(.8).oneMinus()))),dunkel.mul(.75)));
  m.assign(m.mul(.93).add(bl.rgb));
  m.addAssign(U.sonneFarbe.mul(strahlenT.sample(u).r).mul(g.strahl));
  const v=u.sub(.5).mul(vec2(1.05,.9)),d=dot(v,v);m.mulAssign(smoothstep(.95,.12,d.mul(g.vig.mul(3.2))).mul(.35).add(.65));
  m.mulAssign(g.bel);
  // Farbstimmung vor der Tonwertkurve
  const l=luminance(m);m.assign(mix(vec3(l),m,g.satt).max(0));m.mulAssign(mix(vec3(g.schatten),vec3(g.warm),smoothstep(.02,.6,l)));
  m.assign(pow(m.div(.18).max(1e-5),vec3(g.kontrast)).mul(.18));
  // Anzeigewerte + ganz feines Korn (gegen Streifen im Himmel); erst nach der Gammakurve, sonst entstehen Muster in dunklen Flaechen
  const k=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(7.13)).mul(217))).sub(.5);
  return vec4(kurve(m).pow(vec3(1/2.2)).add(k.mul(g.korn)).clamp(0,1),1);
 });
 const _s=new T.Vector3(),_b=new T.Vector3();W.takt.push(()=>{const so=U.sonne.value;kam.updateMatrixWorld();kam.getWorldDirection(_b);const v=_b.dot(so);_s.copy(kam.position).addScaledVector(so,500).project(kam);g.sonnenOrt.value.set(_s.x*.5+.5,.5-_s.y*.5);const a=Math.max(Math.abs(_s.x),Math.abs(_s.y));g.strahl.value=v>.05?(W.z?.strahlen||0)*.115*Math.max(0,Math.min(1,(2.4-a)/1.2))*Math.min(1,(v-.05)*4):0});
 const P=new T.RenderPipeline(R);P.outputColorTransform=false;P.outputNode=fertig();B.kette=P;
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
