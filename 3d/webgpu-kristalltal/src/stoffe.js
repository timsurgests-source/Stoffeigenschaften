// Salzlabor: wie Glas, Kristalle, Fluessigkeiten, Koerner, Gas, Dampf und Flamme aussehen. Dazu Gefaesse, die ihren Inhalt selbst richtig hoch fuellen
import * as T from 'three/webgpu';
import {Fn,If,Loop,vec2,vec3,vec4,float,attribute,varying,uv,mix,max,min,dot,smoothstep,clamp,normalize,cameraViewMatrix,cameraProjectionMatrix,cameraPosition,positionWorld,positionLocal,positionView,normalWorldGeometry,normalLocal,faceDirection,pow,select,uniform,reflect,refract,length,abs,exp,sin,cos,fract,floor,hash,screenUV,atan,sqrt,step,vertexColor,dFdx,dFdy,struct,sign,modelWorldMatrix,modelWorldMatrixInverse,screenCoordinate,interleavedGradientNoise} from 'three/tsl';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {W,U,klemm,zufall} from './welt.js';
import {S} from './schichten.js';
import {SZ,TZ,tiefeZu} from './wasser.js';
import {spiegel,kasten,raumFarben as L} from './laborraum.js';
export const V=(x,y,z)=>new T.Vector3(x,y,z);const PI=Math.PI,MITTE=vec3(1.6,1.22,0);
const objekt=(v,k)=>uniform(v).onObjectUpdate(({object})=>object.userData[k]);
export const FARBE={eisen:[.070,.074,.084],schwefel:[.52,.375,.028],kies:[.33,.29,.25],sand:[.47,.34,.20],salz:[.60,.60,.62],kalk:[.80,.80,.77]};
// ---------- Formen ----------
// Drehkoerper aus einem Umriss [[Radius,Hoehe],…]; Knicke ueber 40 Grad bleiben scharf
export function dreh(pr,n=44){
 const P=[],N=[],I=[],D=[],q=[];for(let i=0;i<pr.length-1;i++){const a=pr[i],b=pr[i+1],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1e-9;q.push([(b[1]-a[1])/l,-(b[0]-a[0])/l])}
 const mit=(i,j)=>q[j]&&q[i][0]*q[j][0]+q[i][1]*q[j][1]>.76?[q[i][0]+q[j][0],q[i][1]+q[j][1]]:q[i],ring=(p,m,w)=>{const l=Math.hypot(...m);for(let k=0;k<=n;k++){const a=k/n*PI*2,s=Math.sin(a),c=Math.cos(a);P.push(p[0]*s,p[1],p[0]*c);N.push(m[0]/l*s,m[1]/l,m[0]/l*c);D.push(w)}};
 q.forEach((_,i)=>{const o=P.length/3,w=Math.hypot(pr[i+1][0]-pr[i][0],pr[i+1][1]-pr[i][1])<.0075?1:0;ring(pr[i],mit(i,i-1),w);ring(pr[i+1],mit(i,i+1),w);for(let k=0;k<n;k++){const a=o+k,b=a+1,c=a+n+1,d=c+1;I.push(a,b,c,b,d,c)}});
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('dick',new T.Float32BufferAttribute(D,1));g.setIndex(I);return g;
}
const M=(p,r)=>new T.Matrix4().compose(p||V(0,0,0),r?new T.Quaternion().setFromEuler(new T.Euler(...r)):new T.Quaternion(),V(1,1,1));
// Sammelt feste Teile (Farbe, Rauheit, Metall je Punkt) zu einem Netz
export class Bau{
 constructor(){this.g=[]}
 add(g,f,rau=.5,met=0,m){if(m)g.applyMatrix4(m);g.deleteAttribute('uv');g.deleteAttribute('dick');const n=g.attributes.position.count;if(!g.index)g.setIndex([...Array(n).keys()]);const c=new Float32Array(n*3),r=new Float32Array(n*2);for(let i=0;i<n;i++){c.set(f,i*3);r[i*2]=rau;r[i*2+1]=met}g.setAttribute('color',new T.BufferAttribute(c,3));g.setAttribute('rm',new T.BufferAttribute(r,2));this.g.push(g);return this}
 dreh(pr,p,f,rau,met,r,n){return this.add(dreh(pr,n),f,rau,met,M(p,r))}
 stab(a,b,r,f,rau,met,r2=r,n=14){const d=b.clone().sub(a),l=d.length(),g=new T.CylinderGeometry(r2,r,l,n,1);return this.add(g,f,rau,met,new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(V(0,1,0),d.divideScalar(l)),V(1,1,1)))}
 kiste(b,h,t,p,f,rau,met,r){return this.add(new T.BoxGeometry(b,h,t),f,rau,met,M(p,r))}
 ring(R,r,p,f,rau,met,w=[PI/2,0,0],bogen=PI*2){return this.add(new T.TorusGeometry(R,r,10,40,bogen),f,rau,met,M(p,w))}
 rohr(l,r,f,rau,met,n=28){return this.add(new T.TubeGeometry(new T.CatmullRomCurve3(l),n,r,9,false),f,rau,met)}
 netz(){const m=new T.Mesh(mergeGeometries(this.g),fest());m.castShadow=m.receiveShadow=true;return m}
}
// Dasselbe fuer Glasteile; dick 0 = duenne Wand, 1 = massiver Stab
export class Glasbau{
 constructor(){this.g=[]}
 add(g,dick,m){if(m)g.applyMatrix4(m);g.deleteAttribute('uv');if(dick!==undefined)g.setAttribute('dick',new T.BufferAttribute(new Float32Array(g.attributes.position.count).fill(dick),1));this.g.push(g);return this}
 dreh(pr,p,r,n){return this.add(dreh(pr,n),undefined,M(p,r))}
 stab(a,b,r,dick=1,n=14){const d=b.clone().sub(a),l=d.length();return this.add(new T.CylinderGeometry(r,r,l,n,1,dick<1),dick,new T.Matrix4().compose(a.clone().add(b).multiplyScalar(.5),new T.Quaternion().setFromUnitVectors(V(0,1,0),d.divideScalar(l)),V(1,1,1)))}
 rohr(l,r,dick=.35,n=44){return this.add(new T.TubeGeometry(new T.CatmullRomCurve3(l),n,r,14,false),dick)}
 netz(mat=glas()){const m=new T.Mesh(mergeGeometries(this.g),mat);m.renderOrder=26;return m}
}
// ---------- Feste Geraete: ein Material, Farbe/Rauheit/Metall je Punkt ----------
let _fest;export function fest(){if(_fest)return _fest;const m=_fest=new T.MeshStandardNodeMaterial(),q=attribute('rm','vec2'),k=S.r.sample(positionLocal.xy.mul(2.3).add(positionLocal.z.mul(3.1)));
 m.colorNode=vertexColor().rgb.mul(mix(.88,1.06,k.r));m.roughnessNode=q.x.mul(mix(.82,1.2,k.g)).clamp(.06,1);m.metalnessNode=q.y;return m}
// ---------- Was man durch Glas oder Fluessigkeit sieht: Tisch, Raum oder Bildschirm in Richtung D ----------
const spiegelbild=(P,R,r=.04)=>spiegel(kasten(P,R),r);
const hinter=(X,D,h=.902)=>{const t=select(D.y.lessThan(-.001),float(h).sub(X.y).div(D.y.min(-.001)),float(99)).toVar(),q=kasten(X,D).add(MITTE).toVar(),B=select(t.lessThan(length(q.sub(X))),X.add(D.mul(t)),q).toVar(),c=cameraProjectionMatrix.mul(cameraViewMatrix.mul(vec4(B,1))).toVar(),u=c.xy.div(c.w.max(.01)).mul(vec2(.5,-.5)).add(.5).toVar();
 const drin=smoothstep(0,.05,u.x).mul(smoothstep(1,.95,u.x)).mul(smoothstep(0,.05,u.y)).mul(smoothstep(1,.95,u.y)).mul(step(.05,c.w));return mix(spiegel(B.sub(MITTE),.10),SZ.sample(u.clamp(.001,.999)).level(0).rgb,drin)};
// Durchgang durch einen runden Koerper: ku=0 Zylinder (Neigung bleibt), ku=1 Kugel. Liefert Richtung danach
const durch=(d,N,di,n,ku)=>{const h=normalize(di.xz.add(1e-5)),nz=N.xz.sub(h.mul(dot(N.xz,h).mul(2))),nX=normalize(mix(vec3(nz.x,N.y,nz.y),N.sub(di.mul(dot(N,di).mul(2))),ku)).toVar(),dr=refract(di,nX.negate(),float(n)).toVar();return select(dot(dr,dr).lessThan(.01),di,dr)};
// ---------- Glas: duenne Wand. Am Rand und an dicken Stellen (dick=1) sieht man die Umgebung stark verbogen, dazu Spiegelung und Glanzpunkte ----------
let _glas=[];export function glas(voll=0){if(_glas[voll])return _glas[voll];const m=_glas[voll]=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,fog:false,premultipliedAlpha:true}),dick=varying(attribute('dick','float'),'vDick');
 m.outputNode=Fn(()=>{const P=positionWorld,d=normalize(P.sub(cameraPosition)).toVar(),vorn=faceDirection.greaterThan(0),N=normalize(normalWorldGeometry).mul(faceDirection).toVar(),c=clamp(dot(N,d).negate(),.0,1).toVar(),R=reflect(d,N).toVar(),F=float(.05).add(pow(float(1).sub(c),4.5).mul(.80)).mul(float(1).sub(abs(N.y).mul(.55))).toVar();
  const s=spiegelbild(P,R).min(9).mul(F).toVar(),h=normalize(L.richtung.sub(d)),so=L.sonne.mul(pow(max(dot(N,h),0),700).mul(.55)).toVar(),b=max(dick,smoothstep(.36,.25,c)).mul(select(vorn,float(1),float(.35))).toVar();
  const bg=vec3(0).toVar();If(b.greaterThan(.01),()=>{const di=refract(d,N,float(.667)).toVar(),D=durch(d,N,di,1.5,0);bg.assign(hinter(P.add(di.mul(.004)),normalize(D)).min(6))});
  const a=b.mul(.88).toVar(),k=vec4(s.add(so).add(bg.mul(vec3(.80,.90,.87)).mul(a)).add(L.streu.mul(.012)),a.add(.02)).toVar();
  if(voll){const f=S.r.sample(vec2(P.z.mul(3).add(U.zeit.mul(.55)),P.y.mul(9))).r.mul(select(vorn,float(1),float(0))),v=f.mul(.22).add(.16).mul(select(vorn,float(1),float(.6)));k.assign(vec4(k.rgb.mul(float(1).sub(v)).add(L.streu.mul(vec3(.42,.72,.95)).mul(v)),k.a.add(v.mul(float(1).sub(k.a)))))}   // Kuehlwasser stroemt durch
  return k})();return m}
// ---------- Fluessigkeiten ----------
// Volumen als geschlossenes Netz; alles ueber dem Pegel wird weggelassen, durch die Oeffnung sieht man dann die Oberflaeche. Der Hintergrund wird wie durch eine runde Linse gebrochen
let _fl;export function fluessig(){if(_fl)return _fl;const m=_fl=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:true,side:T.DoubleSide,fog:false});m.blending=T.NoBlending;
 // peg = Pegel (Welt), Schichtgrenze, Kochen, fester Radius | a1/a2 = Schluckvermoegen unten/oben + Truebung | tr = Farbe der Truebung + Hoehe, ab der es klar ist | ex = Emulsion, Wirbel, Schlieren, 1 = Kugelform
 const v4=()=>new T.Vector4(),peg=objekt(v4(),'peg'),a1=objekt(v4(),'a1'),a2=objekt(v4(),'a2'),tr=objekt(v4(),'tr'),ex=objekt(v4(),'ex'),lok=varying(positionLocal,'vFlLok');
 m.outputNode=Fn(()=>{const P=positionWorld,t_=U.zeit,win=atan(lok.x,lok.z).toVar(),n0=S.r.sample(P.xz.mul(7.1).add(vec2(t_.mul(.35),t_.mul(.27)))).toVar(),well=n0.g.sub(.5).mul(peg.z.mul(.012).add(ex.y.mul(.004)));P.y.greaterThan(peg.x.add(well)).discard();
  const d=normalize(P.sub(cameraPosition)).toVar(),vorn=faceDirection.greaterThan(0).toVar(),oben=vorn.not(),Eo=cameraPosition.add(d.mul(peg.x.sub(cameraPosition.y).div(d.y.min(-.0001)))).toVar(),E=select(oben,Eo,P).toVar();
  const rip=S.r.sample(Eo.xz.mul(5.3).add(vec2(t_.mul(.5),t_.mul(-.4)))).rg.sub(.5).mul(peg.z.mul(1.5).add(ex.y.mul(.5)).add(.03)),Ng=normalize(normalWorldGeometry).toVar(),N=select(oben,normalize(vec3(rip.x,1,rip.y)),Ng).toVar();
  const c=clamp(dot(N,d).negate(),.02,1).toVar(),F=float(.022).add(pow(float(1).sub(c),5).mul(.9)).toVar(),R0=select(peg.w.greaterThan(0),peg.w,length(lok.xz)).toVar(),di=refract(d,N,float(.752)).toVar(),dh=length(di.xz).max(.05),ti=select(oben,length(P.sub(Eo)),R0.mul(2).mul(clamp(dot(di,N).negate(),.02,1)).div(mix(dh.mul(dh),float(1),ex.w))).toVar();
  // liegt etwas Festes in der Fluessigkeit (Bodensatz, Glasstab)?
  const zP=length(E.sub(cameraPosition)).toVar(),kos=positionView.z.negate().div(length(P.sub(cameraPosition))),zS=tiefeZu(TZ.sample(screenUV).level(0).r).negate().div(kos).toVar(),nah=zS.lessThan(zP.add(ti.mul(1.03)).add(.002)).toVar();const weg=select(nah,zS.sub(zP).max(0),ti).toVar();
  const X=E.add(di.mul(ti)).toVar(),D=select(oben,d,durch(d,N,di,1.33,ex.w)).toVar();
  const bg=select(nah.or(oben),SZ.sample(screenUV.add(select(oben,rip.mul(.02),vec2(0)))).level(0).rgb,hinter(X,normalize(D))).toVar();
  // Schichten: unten a1, oben a2. Emulsion: Troepfchen, die sich zur Grenze hin sammeln
  const y=E.y.add(select(oben,float(-.0005),float(0))),ob=smoothstep(-.0006,.0006,y.sub(peg.y)).toVar(),a=mix(a1,a2,ob).toVar(),q=vec2(win.mul(.052),lok.y).toVar();
  const zelle=(k,v,s)=>{const p=q.mul(k).add(vec2(t_.mul(v).add(ex.y.mul(t_).mul(k*.05)),t_.mul(s))).toVar(),i=floor(p),f=fract(p).sub(.5),j=i.sub(floor(i.div(97)).mul(97)),h=hash(j.dot(vec2(1,97)).add(k)),o=vec2(h.sub(.5),fract(h.mul(17.3)).sub(.5)).mul(.5),r=mix(.10,.42,fract(h.mul(91.7)));return vec2(smoothstep(r,r.mul(.6),length(f.sub(o))),fract(h.mul(7.7)))};
  const em=ex.x.toVar(),tf=vec2(0).toVar();If(em.greaterThan(.004),()=>{const b1=zelle(95,.10,-.05),b2=zelle(210,-.13,.09);tf.assign(vec2(max(b1.x,b2.x),b1.y));const g=mix(vec4(1.3,3.2,15,34),vec4(1.1,3.2,18,9),tf.x);a.assign(mix(a,g,em))});
  // Schwebstoffe: ziehende Schlieren, oben zuerst klar
  const s1=S.r.sample(vec2(q.x.mul(6).add(ex.y.mul(t_).mul(.55)),q.y.mul(7).add(t_.mul(.02)))).toVar(),s2=S.r.sample(vec2(q.x.mul(17).add(ex.y.mul(t_).mul(1.1)),q.y.mul(13).sub(t_.mul(.05)))).toVar(),klar=smoothstep(tr.w.add(.012),tr.w.sub(.010),y.add(s1.g.sub(.5).mul(.016))),sig=a.w.mul(klar).mul(mix(.55,1.5,s1.r.mul(.6).add(s2.g.mul(.4)))).toVar();
  const korn=zelle(330,.05,.35),tief=exp(a.xyz.negate().mul(weg)).toVar(),st=float(1).sub(exp(sig.negate().mul(weg))).toVar(),tc=mix(tr.xyz,vec3(.80,.70,.42),em).mul(mix(1,1.32,korn.x.mul(korn.y).mul(st).mul(select(em.greaterThan(.01),float(0),float(1))))).mul(mix(float(1),float(.86).add(tf.x.mul(.22)),em)).toVar();
  const licht=L.streu.mul(mix(.75,1.15,s1.b)),aus=bg.mul(tief).mul(float(1).sub(st)).add(tc.mul(licht).mul(st).mul(mix(vec3(1),tief,.5))).toVar();
  // Salzschlieren beim Loesen, Dampfblasen beim Kochen
  aus.mulAssign(float(1).add(s2.r.sub(.5).mul(ex.z).mul(.9)));const bl=zelle(150,.02,-.62).x.mul(peg.z);aus.assign(mix(aus,spiegelbild(P,reflect(d,N),.3).mul(.8).add(aus.mul(.6)),bl.mul(.42)));
  // Schichtgrenze und Rand der Oberflaeche
  const gr=smoothstep(.0022,0,abs(y.sub(peg.y))).mul(float(1).sub(em)).mul(step(peg.y,peg.x.sub(.001))).mul(vorn.toFloat()),ra=smoothstep(.0030,.0004,peg.x.sub(P.y)).mul(vorn.toFloat());aus.mulAssign(float(1).sub(gr.mul(.45)));aus.assign(mix(aus,aus.mul(.55).add(L.streu.mul(.10)),ra));
  const sp=spiegelbild(E,reflect(d,N)).min(9).mul(F),so=L.sonne.mul(pow(max(dot(N,normalize(L.richtung.sub(d))),0),500).mul(.5));return vec4(aus.add(sp).add(so),1)})();return m}
// ---------- Blick durch eine Lupe: Was mit linse/achse gezeichnet wird, sieht man nur durch die runde Linse. linse = Mitte (Welt) + Radius (0 = ueberall sichtbar), achse = Blickrichtung der Lupe + Hoehe des Untergrunds (Welt) ----------
const lupenRand=(P,li,ax)=>{const d=P.sub(cameraPosition),t=dot(li.xyz.sub(cameraPosition),ax.xyz).div(dot(d,ax.xyz));return select(t.greaterThan(1),float(9),length(cameraPosition.add(d.mul(t)).sub(li.xyz)).div(li.w.max(.001)))};
const lupe=()=>({linse:new T.Vector4(0,0,0,0),achse:new T.Vector4(0,0,1,.902)});
// ---------- Salzkristall: Quader mit glatten Flaechen. Der Blick wird hineingebrochen und innen gespiegelt, bis er wieder hinausfindet ----------
const KRG=new RoundedBoxGeometry(2,2,2,2,.06);KRG.geteilt=true;let _kr;
function kristallStoff(){
 if(_kr)return _kr;const m=_kr=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:true,fog:false});m.blending=T.NoBlending;
 const kr=objekt(new T.Vector4(),'kr'),li=objekt(new T.Vector4(),'linse'),ax=objekt(new T.Vector4(),'achse'),lok=varying(positionLocal,'vKrLok'),zu=(v,w)=>modelWorldMatrixInverse.mul(vec4(v,w)).xyz;   // kr = Truebung, Farbe
 m.outputNode=Fn(()=>{
  const P=positionWorld;li.w.greaterThan(0).and(lupenRand(P,li,ax).greaterThan(1)).discard();
  const d=normalize(P.sub(cameraPosition)).toVar(),N=normalize(normalWorldGeometry).toVar(),c=clamp(dot(N,d).negate(),.02,1).toVar(),F=float(.046).add(pow(float(1).sub(c),5).mul(.85)).toVar();
  const X=P.toVar(),D=refract(d,N,float(1/1.54)).toVar(),aus=vec3(L.streu).mul(.35).toVar(),fertig=float(0).toVar(),kante=float(0).toVar();
  Loop(4,()=>{const o=zu(X,1).toVar(),e=zu(D,0).toVar(),i=vec3(1).div(select(abs(e).lessThan(1e-4),vec3(1e-4),e)).toVar(),t=max(vec3(-1).sub(o).mul(i),vec3(1).sub(o).mul(i)).toVar(),l=min(t.x,min(t.y,t.z)).max(0).toVar(),q=abs(o.add(e.mul(l))).toVar();
   const a=select(t.x.lessThanEqual(l),vec3(sign(i.x),0,0),select(t.y.lessThanEqual(l),vec3(0,sign(i.y),0),vec3(0,0,sign(i.z)))),n=normalize(modelWorldMatrix.mul(vec4(a,0)).xyz).toVar();
   kante.addAssign(smoothstep(.90,.99,q.x.add(q.y).add(q.z).sub(max(q.x,max(q.y,q.z))).sub(min(q.x,min(q.y,q.z)))).mul(float(1).sub(fertig)));X.addAssign(D.mul(l));
   const r=refract(D,n.negate(),float(1.54)).toVar(),raus=dot(r,r).greaterThan(.01).toVar();If(raus.and(fertig.lessThan(.5)),()=>{aus.assign(hinter(X.add(r.mul(.002)),normalize(r),ax.w).min(7));fertig.assign(1)});D.assign(select(raus,D,reflect(D,n.negate())))});
  // Schleier aus winzigen Einschluessen, helle Kanten, Glanz
  const w=S.r.sample(lok.xy.mul(.21).add(lok.z.mul(.13)).add(kr.x)).toVar(),w2=S.r.sample(lok.zy.mul(.57).add(lok.x.mul(.31))).toVar(),tr=clamp(kr.x.mul(smoothstep(.30,.85,w.r.mul(.65).add(w2.g.mul(.35))).mul(1.5).add(.35)),0,.96);
  const s=spiegelbild(P,reflect(d,N)).min(9).mul(F),so=L.sonne.mul(pow(max(dot(N,normalize(L.richtung.sub(d))),0),420).mul(.6)),weiss=vec3(L.streu).mul(vec3(.90,.95,1));
  return vec4(mix(aus.mul(kr.yzw),weiss.mul(.92),tr).add(weiss.mul(kante.min(2).mul(.16))).add(s).add(so),1)})();return m}
// Quader b x h x t (Meter), Mitte im Ursprung. trueb 0 = glasklar, 1 = milchig
export function kristall(b,h,t,{trueb=.14,farbe=[1,1,1]}={}){const m=new T.Mesh(KRG,kristallStoff());m.scale.set(b/2,h/2,t/2);m.userData={kr:new T.Vector4(trueb,...farbe),...lupe()};m.castShadow=true;m.renderOrder=24.5;return m}
// schwarzer Untergrund, wie man ihn durch die Lupe sieht
let _ug;export function lupenGrund(b,t){_ug||=(()=>{const m=new T.MeshBasicNodeMaterial({fog:false,side:T.DoubleSide}),li=objekt(new T.Vector4(),'linse'),ax=objekt(new T.Vector4(),'achse');m.colorNode=Fn(()=>{const r=lupenRand(positionWorld,li,ax).toVar();r.greaterThan(1).discard();const p=positionWorld.xz,f=S.r.sample(p.mul(vec2(3.1,9.7))).r,k=S.r.sample(p.mul(23)).g;return vec3(L.streu).mul(vec3(.020,.024,.032)).mul(mix(.6,1.5,f)).mul(mix(.75,1.3,k)).mul(mix(1.7,.55,r.mul(r)))})();return m})();
 const g=new T.PlaneGeometry(b,t);g.rotateX(-PI/2);const m=new T.Mesh(g,_ug);m.userData=lupe();return m}
// Stahl durch die Lupe gesehen (Spitze einer Nadel)
let _ls;export function lupenStahl(g){_ls||=(()=>{const m=new T.MeshBasicNodeMaterial({fog:false}),li=objekt(new T.Vector4(),'linse'),ax=objekt(new T.Vector4(),'achse');m.colorNode=Fn(()=>{const P=positionWorld;lupenRand(P,li,ax).greaterThan(1).discard();const d=normalize(P.sub(cameraPosition)),N=normalize(normalWorldGeometry);return spiegelbild(P,reflect(d,N),.32).min(5).mul(vec3(.62,.64,.68)).add(vec3(L.streu).mul(.10))})();return m})();const m=new T.Mesh(g,_ls);m.userData=lupe();return m}
// ---------- Kleine Salzwuerfel: f(i,r) liefert [x,y,z,Kante,rx,ry,rz] oder null ----------
export class Wuerfelchen{
 constructor(n,farbe=[.84,.84,.86],rau=.26){const m=new T.MeshStandardNodeMaterial({roughness:rau,metalness:0});m.color.setRGB(...farbe);m.emissiveNode=vec3(...farbe).mul(U.himmel).mul(.45);this.n=n;this.m=new T.InstancedMesh(new T.BoxGeometry(1,1,1),m,n);this.m.frustumCulled=false;this.m.castShadow=this.m.receiveShadow=true;const r=zufall(29);this.r=[...Array(n)].map(()=>[r(),r(),r(),r()])}
 setze(f){let n=0;for(let i=0;i<this.n;i++){const q=f(i,this.r[i]);if(!q||q[3]<3e-5)continue;_m.compose(_p.set(q[0],q[1],q[2]),_q.setFromEuler(_e.set(q[4]||0,q[5]||0,q[6]||0)),_s.setScalar(q[3]));this.m.setMatrixAt(n++,_m)}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true}
}
// ---------- Farbiges Gas und Rauch in einem Zylinder: schlucken Licht (ga), streuen es zurueck (gs) ----------
let gasM=null;function gasStoff(){
 if(gasM)return gasM;const v4=()=>new T.Vector4(),ga=objekt(v4(),'ga'),gs=objekt(v4(),'gs'),gf=objekt(v4(),'gf'),gh=objekt(v4(),'gh');   // ga = Schluckvermoegen + Rauch | gs = Farbe des Rauchs + Zug nach oben | gf = Radius, unten, oben | gh = Dichte oben, Fuellhoehe, Ungleichheit
 const tau=Fn(()=>{const d=normalize(positionWorld.sub(cameraPosition)).toVar(),o=modelWorldMatrixInverse.mul(vec4(cameraPosition,1)).xyz.toVar(),e=modelWorldMatrixInverse.mul(vec4(d,0)).xyz.toVar(),A=dot(e.xz,e.xz).max(1e-6),B=dot(o.xz,e.xz),D=B.mul(B).sub(A.mul(dot(o.xz,o.xz).sub(gf.x.mul(gf.x)))).max(0).sqrt(),ey=select(abs(e.y).lessThan(1e-5),float(1e-5),e.y),a=gf.y.sub(o.y).div(ey),b=gf.z.sub(o.y).div(ey);
  const kos=positionView.z.negate().div(length(positionWorld.sub(cameraPosition))),zS=tiefeZu(TZ.sample(screenUV).level(0).r).negate().div(kos),t0=max(B.negate().sub(D).div(A),min(a,b)).toVar(),t1=min(min(B.negate().add(D).div(A),max(a,b)),zS).toVar(),l=t1.sub(t0).max(0).toVar(),j=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(5.7)).mul(91))),s=float(0).toVar();
  Loop(7,({i})=>{const p=o.add(e.mul(t0.add(l.mul(float(i).add(j).div(7))))).toVar(),h=p.y.sub(gf.y).div(gf.z.sub(gf.y)).toVar(),n=S.r.sample(vec2(p.x.add(p.z.mul(.6)).mul(7.5),p.y.mul(5).sub(U.zeit.mul(gs.w)))),m=S.r.sample(vec2(p.z.sub(p.x.mul(.4)).mul(17),p.y.mul(12).sub(U.zeit.mul(gs.w).mul(2.1)).add(.37)));s.addAssign(mix(float(1),gh.x,h).mul(smoothstep(gh.y.add(.06),gh.y.sub(.10),h.add(n.g.sub(.5).mul(.22)))).mul(mix(float(1),n.r.mul(1.25).add(m.r.mul(.75)),gh.z)))});return s.mul(l).div(7)});
 const bau=r=>{const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false});m.blending=T.CustomBlending;m.blendEquation=T.AddEquation;m.blendSrc=r?T.OneFactor:T.ZeroFactor;m.blendDst=r?T.OneFactor:T.SrcColorFactor;m.blendSrcAlpha=T.ZeroFactor;m.blendDstAlpha=T.OneFactor;m.ohneBewegung=true;return m},M1=bau(0),M2=bau(1);
 M1.outputNode=Fn(()=>{const t=tau().toVar();return vec4(exp(ga.xyz.mul(t).negate()).mul(exp(ga.w.mul(t).negate())),1)})();
 M2.outputNode=Fn(()=>vec4(gs.xyz.mul(L.streu).mul(float(1).sub(exp(ga.w.mul(tau()).negate()))),1))();return gasM=[M1,M2]}
export class Gas{
 constructor(r,y0,y1){const g=new T.CylinderGeometry(r,r,y1-y0,40,1);g.translate(0,(y0+y1)/2,0);g.deleteAttribute('uv');this.m=new T.Group();const D={ga:new T.Vector4(),gs:new T.Vector4(1,1,1,.05),gf:new T.Vector4(r,y0,y1,0),gh:new T.Vector4(1,2,.5,0)};this.D=D;gasStoff().forEach((q,i)=>{const m=new T.Mesh(g,q);m.userData=D;m.renderOrder=25+i*.1;this.m.add(m)});this.t=this.m.children}
 // a = Schluckvermoegen je Meter [r,g,b], rauch = Truebung je Meter, farbe des Rauchs
 setze(a,rauch=0,farbe=[1,1,1],{oben=1,hoch=2,ungleich=.5,zug=.05}={}){this.D.ga.set(...a,rauch);this.D.gs.set(...farbe,zug);this.D.gh.set(oben,hoch,ungleich,0);this.t[0].visible=rauch>.01||Math.max(...a)>.01;this.t[1].visible=rauch>.01}
}
// ---------- Koerner: Schuettgut mit bis zu drei Stoffen ----------
const KornErg=struct({c:'vec3',n:'vec2',me:'float'},'Korn');
let _korn;export function korn(){if(_korn)return _korn;const m=_korn=new T.MeshStandardNodeMaterial({side:T.DoubleSide}),v4=()=>new T.Vector4(),k1=objekt(v4(),'k1'),k2=objekt(v4(),'k2'),k3=objekt(v4(),'k3'),kg=objekt(v4(),'kg'),lok=varying(positionLocal,'vKoLok'),ln=varying(normalLocal,'vKoN');   // k = Farbe + aufsummierter Anteil; kg = Korngroesse, Naesse, Metall von k1, Glitzern
 const e=Fn(()=>{const n=abs(normalize(ln)).toVar(),q=select(n.y.greaterThan(.55),lok.xz,vec2(atan(lok.x,lok.z).mul(.06),lok.y)).div(kg.x).toVar(),i0=floor(q).toVar(),f=fract(q).toVar(),best=float(9).toVar(),id=float(0).toVar(),vo=vec2(0).toVar();
  for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++){const g=vec2(x,y),h=hash(i0.add(g).add(vec2(300)).dot(vec2(1,661))),o=g.add(vec2(fract(h.mul(13.7)),fract(h.mul(57.3)))).sub(f),d=dot(o,o);const b=d.lessThan(best);best.assign(select(b,d,best));id.assign(select(b,h,id));vo.assign(select(b,o,vo))}
  const w=fract(id.mul(7.77)),h2=fract(id.mul(31.3)),k=w.lessThan(k1.w).toVar(),kk=w.lessThan(k2.w),me=select(k,kg.z,float(0)).toVar(),c=select(k,k1.xyz,select(kk,k2.xyz,k3.xyz)).mul(mix(.70,1.25,h2)).mul(smoothstep(1.0,.25,best.sqrt()).mul(.45).add(.55)).toVar(),fw=length(dFdx(q)).add(length(dFdy(q))),nah=smoothstep(1.6,.35,fw);
  const mittel=k1.xyz.mul(k1.w).add(k2.xyz.mul(k2.w.sub(k1.w))).add(k3.xyz.mul(float(1).sub(k2.w))).mul(.86);c.assign(mix(mix(mittel,c,.45),c,nah));c.mulAssign(mix(1,.55,kg.y));
  return KornErg(c,vo.mul(nah),me)})().toVar();
 const me=e.get('me'),vx=e.get('n').x,vy=e.get('n').y;
 m.colorNode=e.get('c');m.metalnessNode=me.mul(.12);m.roughnessNode=mix(mix(float(.88),float(.82),me),float(.22),kg.y.mul(.7)).sub(kg.w.mul(.35)).max(.12);
 m.normalNode=normalize(cameraViewMatrix.mul(vec4(normalize(normalWorldGeometry.mul(faceDirection).add(vec3(vx,vy.mul(.4),vy).mul(-.85))),0)).xyz);return m}
// ---------- Schatten und Lichtfleck unter einem Gefaess ----------
let _fuss;function fuss(){if(_fuss)return _fuss;const m=_fuss=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,premultipliedAlpha:true}),f=objekt(new T.Vector4(),'fuss');   // Farbe des Lichtflecks + Staerke
 m.outputNode=Fn(()=>{const q=uv().sub(.5).mul(4).toVar(),r=length(q),s=smoothstep(1.22,.82,r).mul(.42).add(smoothstep(1.0,.94,r).mul(smoothstep(.86,.93,r)).mul(.22)),l=q.sub(vec2(-.22,-1.15)).div(vec2(.62,.72)),k=exp(dot(l,l).mul(-2.4)).add(exp(dot(l,l).mul(-14)).mul(1.5)).mul(smoothstep(.92,1.04,r)).mul(f.w);return vec4(L.streu.mul(f.xyz).mul(k).mul(.16),s)})();return m}
const flaeche=()=>{const g=new T.PlaneGeometry(1,1);g.rotateX(-PI/2);return g};
// ---------- Gefaesse ----------
const FORM={ // innen = Hohlraum, aussen = sichtbare Wand
 becher:{innen:[[0,.005],[.045,.005],[.050,.009],[.052,.016],[.052,.019],[.052,.138]],aussen:[[0,0],[.047,0],[.0528,.004],[.0545,.012],[.0545,.137],[.0575,.1415],[.0572,.143],[.0525,.1385],[.0522,.016],[.045,.0052],[0,.0052]],tuelle:1},
 // Standzylinder fuer Gase
 zylinder:{innen:[[0,.0065],[.0335,.0065],[.0340,.0085],[.0340,.199]],aussen:[[0,0],[.0465,0],[.0480,.0025],[.0470,.0065],[.0385,.0095],[.0366,.0150],[.0366,.1910],[.0445,.1950],[.0445,.2000],[.0343,.2000],[.0340,.0068],[0,.0064]]},
 porzellan:{innen:[[0,.0115],[.02,.0130],[.04,.0195],[.056,.0305],[.068,.045],[.0745,.056]],fest:[[.17,.215,.26],.14],aussen:[[0,.006],[.028,.006],[.030,.0],[.033,.0],[.036,.0085],[.052,.019],[.066,.034],[.0755,.050],[.079,.0575],[.0775,.0595],[.0745,.0565],[.068,.0455],[.056,.031],[.04,.0200],[.02,.0135],[0,.0120]],tuelle:1},
};
export const EINHEIT=1.25e-4;                                            // 1 Mengeneinheit = 125 ml
export const FEST=['eisen','schwefel','sand','salz','kalk'];const rad=(pr,y)=>{for(let i=1;i<pr.length;i++)if(y<=pr[i][1]&&pr[i][1]>pr[i-1][1])return pr[i-1][0]+(pr[i][0]-pr[i-1][0])*klemm((y-pr[i-1][1])/(pr[i][1]-pr[i-1][1]),0,1);return pr.at(-1)[0]};
let kiesG=null,kiesM=null;const _m=new T.Matrix4(),_q=new T.Quaternion(),_e=new T.Euler(),_s=V(1,1,1),_p=V(0,0,0),_c=new T.Color();
function kieselForm(){if(kiesG)return kiesG;const g=new T.IcosahedronGeometry(1,3),p=g.attributes.position,v=V(0,0,0);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const k=1+.10*Math.sin(v.x*3.1+1)+.08*Math.sin(v.y*4.3+v.z*2.2);p.setXYZ(i,v.x*k,v.y*k*.72,v.z*k*.86)}g.computeVertexNormals();g.deleteAttribute('uv');return kiesG=g}
export class Gefaess{
 constructor(art,o={}){
  const f=FORM[art];this.art=art;this.f=f;this.g=new T.Group();this.g.userData.gef=this;this.teiler=o.teiler||1;const pr=f.innen,ymax=this.ymax=pr.at(-1)[1],y0=this.y0=pr[0][1];
  // Rauminhalt bis zur Hoehe y, dazu gleichmaessig verteilte Punkte fuer den schraeg gehaltenen Zustand
  const n=this.n=80;this.vol=[0];for(let i=1;i<=n;i++){const r=rad(pr,y0+(ymax-y0)*(i-.5)/n);this.vol.push(this.vol[i-1]+PI*r*r*(ymax-y0)/n)}
  if(f.aussen){const g=dreh(f.aussen,56);if(f.tuelle){const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),r=Math.hypot(x,z),a=Math.atan2(z,x),k=Math.exp(-((a/.30)**2))*klemm((y-ymax+.022)/.022,0,1);if(r>.03&&k>.001){p.setXYZ(i,x+k*.0095,y-k*.002,z*(1-.25*k))}}g.computeVertexNormals&&0}
   if(f.fest){const b=new Bau();b.add(g,f.fest[0],f.fest[1],0);this.wand=b.netz()}else{this.wand=new T.Mesh(g,glas());this.wand.renderOrder=26}this.g.add(this.wand)}
  const fg=dreh(pr.map(([r,y])=>[Math.max(0,r-.0006),y+.0002]),48);this.fl=new T.Mesh(fg,fluessig());this.fl.renderOrder=24;this.fl.userData={peg:new T.Vector4(),a1:new T.Vector4(),a2:new T.Vector4(),tr:new T.Vector4(),ex:new T.Vector4()};this.fl.visible=false;this.g.add(this.fl);
  // Schuettgut: Seitenringe + Deckel, Hoehe wird bei Bedarf neu gesetzt
  const S_=40,R_=17,p=new Float32Array((S_+1)*R_*3),ix=[];for(let r=0;r<R_-1;r++)for(let s=0;s<S_;s++){const a=r*(S_+1)+s,b=a+1,c=a+S_+1,d=c+1;ix.push(a,b,c,b,d,c)}const kg=new T.BufferGeometry();kg.setAttribute('position',new T.BufferAttribute(p,3));kg.setAttribute('normal',new T.BufferAttribute(new Float32Array(p.length),3));kg.setIndex(ix);
  this.ko=new T.Mesh(kg,korn());this.ko.userData={k1:new T.Vector4(),k2:new T.Vector4(),k3:new T.Vector4(),kg:new T.Vector4()};this.ko.castShadow=this.ko.receiveShadow=true;this.ko.frustumCulled=false;this.ko.visible=false;this.g.add(this.ko);
  if(!o.ohneFuss){this.fu=new T.Mesh(flaeche(),fuss());this.fu.scale.setScalar(4*(f.aussen?Math.max(...f.aussen.filter(q=>q[1]<.02).map(q=>q[0]),.02):.1));this.fu.position.y=.0012;this.fu.renderOrder=22;this.fu.userData={fuss:new T.Vector4()};this.g.add(this.fu)}
  this.haufen=o.haufen??.10;this.sch=art==='porzellan'?13:2.4;this.saat=o.saat||3;this.z={};
 }
 hoehe(v){const w=v*EINHEIT/this.teiler;let i=1;while(i<this.n&&this.vol[i]<w)i++;const a=this.vol[i-1],b=this.vol[i];return this.y0+(this.ymax-this.y0)*(i-1+klemm((w-a)/(b-a||1),0,1))/this.n}
 // Pegel im gekippten Zustand: so hoch, dass die Menge stimmt
 _punkte(){if(!this.pk){const r=zufall(9),l=[];while(l.length<700){const x=(r()-.5)*.14,z=(r()-.5)*.14,y=this.y0+r()*(this.ymax-this.y0);if(Math.hypot(x,z)<rad(this.f.innen,y))l.push([x,y,z])}this.pk=l}return this.pk}
 kippPegel(v,w){const s=Math.sin(w),c=Math.cos(w),l=this._punkte().map(p=>p[1]*c-p[0]*s).sort((a,b)=>a-b),f=klemm(v*EINHEIT/this.teiler/this.vol[this.n],0,.999)*(l.length-1),i=Math.floor(f);return l[i]+(l[Math.min(i+1,l.length-1)]-l[i])*(f-i)}   // Hoehe ueber dem Drehpunkt (Fuss)
 kippWinkel(v){if(!this.kw){this.kw=[];const r=this.f.innen.at(-1)[0]+.008,h=this.ymax;for(let i=0;i<=20;i++){const vv=i/20*6;let a=.2,b=1.95;for(let k=0;k<14;k++){const m=(a+b)/2,lip=h*Math.cos(m)-r*Math.sin(m);if(this.kippPegel(vv,m)<lip)a=m;else b=m}this.kw.push(b)}}const q=klemm(v/6,0,1)*20,i=Math.min(19,Math.floor(q));return this.kw[i]+(this.kw[i+1]-this.kw[i])*(q-i)}
 // Inhalt setzen. z: Mengen der Stoffe, dazu sw (Anteil in der Schwebe), klar (0…1 von oben her klar), em (Emulsion), wirbel, kocht, schlieren, nass
 menge(z){let f=0;for(const k of FEST)f+=(z[k]||0)*(1-(k==='salz'?0:z.sw||0));const kies=z.kies||0;return(z.wasser||0)+(z.oel||0)+(f>.05?f+kies*.35:kies*.85)*.75}
 setze(z,kipp=0){
  this.z=z;const sw=z.sw||0,T_=this.fl.userData,fluss=(z.wasser||0)+(z.oel||0),fv=FEST.map(k=>[k,(z[k]||0)*(1-(k==='salz'?0:sw))]).filter(x=>x[1]>.004),kies=z.kies||0,vf=fv.reduce((a,x)=>a+x[1],0),vk=vf>.05?vf+kies*.35:kies*.85,hf=this.hoehe(vk);
  // Schuettgut
  const zeig=vf>.004&&this.f.innen;this.ko.visible=!!zeig;if(zeig&&(Math.abs(vk-(this._vk??-9))>.002||this._sorten!==fv.length)){this._vk=vk;const p=this.ko.geometry.attributes.position,S_=40,R_=17,pr=this.f.innen,ke=this.art==='schale'&&fluss<.05&&!kies&&vk<.6?.0657*Math.cbrt(vk):0,hu=this.haufen*(fluss>.05?.15:1)*Math.min(1,vf),R=rad(pr,hf),rn=zufall(this.saat);
   const wel=[...Array(6)].map(()=>[rn()*6.3,rn()*3+2]);for(let r=0;r<R_;r++){const seite=r<9,t=seite?r/8:(r-8)/8,y=seite?this.y0+(hf-this.y0)*t:hf,rr=seite?rad(pr,y)-.0008:(R-.0008)*(1-t);for(let s=0;s<=S_;s++){const a=s/S_*PI*2,q=1-t,buck=seite?(r===8?0:0):hu*R*(1-q*q)*(1+.10*Math.sin(a*2+wel[0][0]))+.0016*Math.sin(a*3+wel[1][0]+q*7)*(1-q);if(ke){const u=1-r/(R_-1),w=ke*u*(1+.07*Math.sin(a*3+wel[2][0])+.05*Math.sin(a*5+wel[3][0]));p.setXYZ(r*(S_+1)+s,w*Math.sin(a),this.y0+.0004+ke*.42*(1-u**1.5)*(1+.10*Math.sin(a*4+u*9)*u),w*Math.cos(a))}else p.setXYZ(r*(S_+1)+s,rr*Math.sin(a),y+buck,rr*Math.cos(a))}}p.needsUpdate=true;this.ko.geometry.computeVertexNormals();const no=this.ko.geometry.attributes.normal;for(let s=0;s<=S_;s++)no.setXYZ((R_-1)*(S_+1)+s,0,1,0)}
  if(zeig){let s=0;const K=this.ko.userData,l=fv.map(([k,m])=>{s+=m/vf;return[...FARBE[k],s]});while(l.length<3)l.push([...l.at(-1)]);l[2][3]=1;if(fv.length<3)l[1][3]=1;K.k1.set(...l[0]);K.k2.set(...l[1]);K.k3.set(...l[2]);const salz=(z.salz||0)/vf;K.kg.set(fv.length===1&&fv[0][0]==='schwefel'?.0016:.0025,z.nass??(fluss>.05?.8:0),fv[0][0]==='eisen'?1:0,salz)}
  this.kiesel(kies,vf>.05?hf:null);
  if(this.fu)this.fu.visible=!kipp&&this.g.position.y<.004;
  // Fluessigkeit
  this.fl.visible=fluss>.012;if(this.fl.visible){
   const g=this.g,wy=g.getWorldPosition(_p).y,v=fluss+vk*(z.kies||vf?.75:0),hv=kipp?this.kippPegel(v,kipp):this.hoehe(v),hw=z.oel&&z.wasser?this.hoehe(z.wasser+vk*.75):z.oel?-9:99;this.pegel=wy+hv;
   T_.peg.set(wy+hv,z.oel&&z.wasser?wy+hw:z.oel?-9:99,z.kocht||0,0);const alle=FEST.reduce((a,k)=>a+(k==='salz'?0:z[k]||0),0),st=alle*(z.klar!==undefined?.9:sw),tb=st/fluss*150,f=[0,0,0];if(alle>.001)for(const k of FEST)if(k!=='salz'&&z[k])FARBE[k].forEach((c,i)=>{f[i]+=c*z[k]/alle});
   const sch=this.sch,ga=tb+sch,mi=i=>(f[i]*.85*tb+[.34,.62,.80][i]*sch)/ga;T_.a1.set(5.5,1.9,.9,ga);T_.a2.set(1.1,4.2,26,tb);T_.tr.set(mi(0),mi(1),mi(2),z.klar!==undefined?wy+this.y0+(hv+.03-this.y0)*(1-z.klar):99);T_.ex.set(z.em||0,z.wirbel||0,z.schlieren||0,0);
   if(this.fu)this.fu.userData.fuss.set(...(z.oel?[1,.72,.22]:[.92,.98,1]),Math.max(0,1-st*.8-(z.em||0)))}
  else if(this.fu)this.fu.userData.fuss.set(1,1,1,this.f.fest?0:.35);
 }
 kiesel(m,h){
  const n=Math.round(m*46);if(!this.ki){if(!n)return;kiesM||=(()=>{const q=new T.MeshStandardNodeMaterial({roughness:.72,metalness:0});return q})();this.ki=new T.InstancedMesh(kieselForm(),kiesM,60);this.ki.castShadow=this.ki.receiveShadow=true;this.ki.frustumCulled=false;const r=zufall(17);this.kiW=[...Array(60)].map(()=>[r(),r(),r(),r(),r(),r()]);this.kiW.forEach((w,i)=>{const g=.20+w[5]*.28;this.ki.setColorAt(i,_c.setRGB(g*1.05,g*(.92+w[4]*.1),g*(.78+w[3]*.16)))});this.g.add(this.ki)}
  this.ki.count=n;const y=h??this.y0;for(let i=0;i<n;i++){const w=this.kiW[i],lage=h===null?Math.floor(i/17):0,s=.0062+w[0]*.0052,R=rad(this.f.innen,y+.01)-s*1.15,r=Math.sqrt((i%17+.5)/17)*R*(h===null?1-lage*.22:.96),a=i*2.39996+lage*.8+w[1]*.5;_m.compose(_p.set(Math.sin(a)*r,y+s*(h===null?.62:.15+w[2]*.4)+lage*.0085+(h!==null?this.haufen*R*(1-(r/R)**2)*.8:0),Math.cos(a)*r),_q.setFromEuler(_e.set(w[3]*3,w[4]*6,w[5]*3)),_s.setScalar(s));this.ki.setMatrixAt(i,_m)}this.ki.instanceMatrix.needsUpdate=true;
 }
}
// Fliegende Koerner: f(i) liefert [x,y,z,Groesse] oder null
let koernerM=null;export class Koerner{
 constructor(n,farben){this.n=n;this.fl=farben;const m=koernerM||=new T.MeshStandardNodeMaterial({roughness:.6,metalness:0});this.m=new T.InstancedMesh(new T.IcosahedronGeometry(1,0),m,n);this.m.castShadow=true;this.m.frustumCulled=false;const r=zufall(31);this.r=[...Array(n)].map(()=>[r(),r(),r(),r()]);this.r.forEach((w,i)=>{const f=farben[i%farben.length],k=.75+w[3]*.5;this.m.setColorAt(i,_c.setRGB(f[0]*k,f[1]*k,f[2]*k))})}
 setze(f){let n=0;for(let i=0;i<this.n;i++){const q=f(i,this.r[i]);if(!q)continue;_m.compose(_p.set(q[0],q[1],q[2]),_q.setFromEuler(_e.set(this.r[i][0]*9+q[1]*40,this.r[i][1]*9,0)),q[4]?_s.set(q[3]*.5,q[3]*2.6,q[3]*.5):_s.setScalar(q[3]));this.m.setMatrixAt(n,_m);this.m.instanceColor&&this.m.setColorAt(n,_c.setRGB(...this.fa(i)));n++}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true;if(this.m.instanceColor)this.m.instanceColor.needsUpdate=true}
 farben(l){this.fl=l;return this}
 fa(i){const f=this.fl[i%this.fl.length],k=.75+this.r[i][3]*.5;return[f[0]*k,f[1]*k,f[2]*k]}
}
// Tropfen: kleine Kugeln aus Fluessigkeit
const stoffDaten=o=>({peg:new T.Vector4(99,99,0,o.r||.003),a1:new T.Vector4(9,3,1.5,26),a2:new T.Vector4(9,3,1.5,26),tr:new T.Vector4(.42,.66,.80,99),ex:new T.Vector4(0,0,0,0)});
export class Tropfen{
 constructor(n,r=.0034){this.m=new T.InstancedMesh(new T.SphereGeometry(1,12,9),fluessig(),n);this.m.frustumCulled=false;this.m.renderOrder=25;this.m.visible=false;this.n=n;this.r=r;this.m.userData=stoffDaten({r:.008})}
 setze(f){let n=0;for(let i=0;i<this.n;i++){const q=f(i);if(!q)continue;const s=q[3]||this.r;_m.compose(_p.set(q[0],q[1],q[2]),_q.identity(),_s.set(s,s*1.12,s));this.m.setMatrixAt(n++,_m)}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true}
}
// Dampf: weiche Woelkchen, die aufsteigen und sich aufloesen
let dampfM=null;export class Dampf{
 constructor(n=26){this.n=n;this.o=new Float32Array(n*4);this.a=new Float32Array(n*2);const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));this.oA=new T.InstancedBufferAttribute(this.o,4);this.aA=new T.InstancedBufferAttribute(this.a,2);g.setAttribute('ort',this.oA);g.setAttribute('al',this.aA);g.instanceCount=n;const o=attribute('ort','vec4'),al=varying(attribute('al','vec2'),'vDampf'),neu=!dampfM,m=dampfM||=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,premultipliedAlpha:true});if(neu){
  m.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(o.xyz,1)).toVar();c.xy.addAssign(attribute('position','vec3').xy.mul(o.w));return cameraProjectionMatrix.mul(c)})();
  m.outputNode=Fn(()=>{const q=uv().sub(.5).mul(2),n=S.r.sample(uv().mul(.45).add(al.y.mul(7.3)).add(vec2(0,U.zeit.mul(-.03)))).toVar(),d=length(q).add(n.g.sub(.5).mul(.9)),a=smoothstep(.95,.05,d).mul(smoothstep(1,.7,length(q))).mul(al.x).toVar();return vec4(L.streu.mul(.80).add(L.sonne.mul(.030)).mul(a),a)})()}
  this.m=new T.Mesh(g,m);this.m.frustumCulled=false;this.m.renderOrder=32;this.m.visible=false;const r=zufall(3);this.w=[...Array(n)].map(()=>[r(),r(),r(),r()])}
 // entlang einer Bahn f(t,w) (Weltpunkte), Groesse gr
 bahn(f,st,gr,tempo=.35){this.m.visible=st>.01;if(!this.m.visible)return;for(let i=0;i<this.n;i++){const w=this.w[i],t=(W.t*tempo*(.8+w[0]*.4)+w[1])%1,p=f(t,w);this.o.set([p.x,p.y,p.z,gr*(.8+w[2]*.5)],i*4);this.a.set([st*.34*Math.min(1,t*5)*Math.min(1,(1-t)*4),w[3]],i*2)}this.oA.needsUpdate=this.aA.needsUpdate=true}
 // quelle(i) liefert Weltpunkt; st = Staerke, h = Steighoehe
 setze(quelle,st,h=.34,breit=1){this.m.visible=st>.01;if(!this.m.visible)return;for(let i=0;i<this.n;i++){const w=this.w[i],t=(W.t*(.20+w[0]*.07)+w[1])%1,p=quelle(w);this.o.set([p.x+Math.sin(W.t*.7+w[2]*9)*.03*t+(w[2]-.5)*.05*t,p.y+t*h,p.z+Math.cos(W.t*.6+w[3]*9)*.03*t,(.045+t*.15)*breit],i*4);this.a.set([st*.55*Math.min(1,t*7)*(1-t)**1.4,w[3]],i*2)}this.oA.needsUpdate=this.aA.needsUpdate=true}
}
// Brennerflamme: blauer Mantel mit hellem Innenkegel
let flammeM=null;export function flamme(h=.074){
 const g=dreh([[.0065,0],[.0085,.10*h],[.0105,.30*h],[.0100,.52*h],[.0072,.76*h],[.0030,.93*h],[0,h]],24),neu=!flammeM,m=flammeM||=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,premultipliedAlpha:true,side:T.DoubleSide}),st=objekt(0,'staerke'),lok=varying(positionLocal,'vFlamme');
 if(neu){m.positionNode=Fn(()=>{const y=positionLocal.y.div(h),t=U.zeit,q=sin(t.mul(17).add(y.mul(6))).mul(.5).add(sin(t.mul(29).add(y.mul(11))).mul(.5)).mul(y.mul(y)).mul(.0022);return vec3(positionLocal.x.mul(mix(.7,1,st)).add(q),positionLocal.y.mul(st.mul(.85).add(.15)),positionLocal.z.mul(mix(.7,1,st)).add(q.mul(.6)))})();
 m.outputNode=Fn(()=>{const N=normalize(normalWorldGeometry),d=normalize(positionWorld.sub(cameraPosition)),c=abs(dot(N,d)).toVar(),y=lok.y.div(h).toVar(),rand=pow(float(1).sub(c),1.4),kern=smoothstep(.52,.36,y).mul(smoothstep(.10,.9,c)),aus=smoothstep(1.02,.45,y);
  const f=vec3(.05,.16,1.0).mul(rand.mul(.85).add(.20)).mul(aus).add(vec3(.10,.55,1.15).mul(kern.mul(.55))).add(vec3(.9,.30,.10).mul(smoothstep(.6,1,y)).mul(.07));return vec4(f.mul(st).mul(.75),rand.mul(.5).add(.22).mul(aus).mul(st).mul(.55))})()}
 const x=new T.Mesh(g,m);x.renderOrder=33;x.frustumCulled=false;x.userData.staerke=0;return x;
}
