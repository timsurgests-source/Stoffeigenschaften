// Elementlabor: wie Glas, Fluessigkeiten, Gase, Dampf, Alkalimetalle, Iod und Flammen aussehen. Dazu Gefaesse, die ihren Inhalt selbst richtig hoch fuellen
import * as T from 'three/webgpu';
import {Fn,If,Loop,vec2,vec3,vec4,float,attribute,varying,uv,mix,max,min,dot,smoothstep,clamp,normalize,cameraViewMatrix,cameraProjectionMatrix,cameraPosition,positionWorld,positionLocal,positionView,normalWorldGeometry,normalLocal,modelWorldMatrix,modelWorldMatrixInverse,interleavedGradientNoise,screenCoordinate,luminance,faceDirection,pow,select,uniform,reflect,refract,length,abs,exp,sin,cos,fract,floor,hash,screenUV,atan,sqrt,step,vertexColor,dFdx,dFdy,struct} from 'three/tsl';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {W,U,klemm,zufall,funkeln} from './welt.js';
import {S} from './schichten.js';
import {SZ,TZ,tiefeZu} from './tiefe.js';
import {spiegel,kasten,raumFarben as L} from './laborraum.js';
export const V=(x,y,z)=>new T.Vector3(x,y,z);const PI=Math.PI,MITTE=vec3(1.6,1.22,0);
const objekt=(v,k)=>uniform(v).onObjectUpdate(({object})=>object.userData[k]);
export const FARBE={eisen:[.070,.074,.084],schwefel:[.56,.49,.085],kies:[.33,.29,.25],sand:[.47,.34,.20],salz:[.60,.60,.62]};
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
const hinter=(X,D)=>{const t=select(D.y.lessThan(-.001),float(.902).sub(X.y).div(D.y.min(-.001)),float(99)).toVar(),q=kasten(X,D).add(MITTE).toVar(),B=select(t.lessThan(length(q.sub(X))),X.add(D.mul(t)),q).toVar(),c=cameraProjectionMatrix.mul(cameraViewMatrix.mul(vec4(B,1))).toVar(),u=c.xy.div(c.w.max(.01)).mul(vec2(.5,-.5)).add(.5).toVar();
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
 const v4=()=>new T.Vector4(),peg=objekt(v4(),'peg'),a1=objekt(v4(),'a1'),a2=objekt(v4(),'a2'),tr=objekt(v4(),'tr'),ex=objekt(v4(),'ex'),fk=objekt(v4(),'fk'),fa=objekt(v4(),'fa'),lok=varying(positionLocal,'vFlLok');   // fk = Farbwolke: Ort x/z (Welt), Groesse, Staerke | fa = was sie schluckt, w = wie ungleich die Farbe verteilt ist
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
  // Farbe, die sich gerade erst verteilt: Wolke um einen Ort und Schlieren
  const Fo=E.xz.add(di.xz.mul(weg.min(.09).mul(.5))).toVar(),w1=S.r.sample(Fo.mul(8.5).add(vec2(t_.mul(.05),t_.mul(-.04)))).toVar(),w2=S.r.sample(Fo.mul(23).add(w1.rg.mul(.35))).toVar(),ab_=Fo.sub(fk.xy).add(w2.rg.sub(.5).mul(.045)).div(fk.z.max(.001)),wo=exp(dot(ab_,ab_).negate()).mul(fk.w);
  a.assign(vec4(a.xyz.mul(float(1).add(w1.r.mul(.65).add(w2.g.mul(.35)).sub(.5).mul(3.2).mul(fa.w)).max(.04)).add(fa.xyz.mul(wo)),a.w));
  // Schwebstoffe: ziehende Schlieren, oben zuerst klar
  const s1=S.r.sample(vec2(q.x.mul(6).add(ex.y.mul(t_).mul(.55)),q.y.mul(7).add(t_.mul(.02)))).toVar(),s2=S.r.sample(vec2(q.x.mul(17).add(ex.y.mul(t_).mul(1.1)),q.y.mul(13).sub(t_.mul(.05)))).toVar(),klar=smoothstep(tr.w.add(.012),tr.w.sub(.010),y.add(s1.g.sub(.5).mul(.016))),sig=a.w.mul(klar).mul(mix(.55,1.5,s1.r.mul(.6).add(s2.g.mul(.4)))).toVar();
  const korn=zelle(330,.05,.35),tief=exp(a.xyz.negate().mul(weg)).toVar(),st=float(1).sub(exp(sig.negate().mul(weg))).toVar(),tc=mix(tr.xyz,vec3(.80,.70,.42),em).mul(mix(1,1.32,korn.x.mul(korn.y).mul(st).mul(select(em.greaterThan(.01),float(0),float(1))))).mul(mix(float(1),float(.86).add(tf.x.mul(.22)),em)).toVar();
  const licht=L.streu.mul(mix(.75,1.15,s1.b)),aus=bg.mul(tief).mul(float(1).sub(st)).add(tc.mul(licht).mul(st).mul(mix(vec3(1),tief,.5))).toVar();
  // Salzschlieren beim Loesen, Dampfblasen beim Kochen
  aus.mulAssign(float(1).add(s2.r.sub(.5).mul(ex.z).mul(.9)));const bl=zelle(150,.02,-.62).x.mul(peg.z);aus.assign(mix(aus,spiegelbild(P,reflect(d,N),.3).mul(.8).add(aus.mul(.6)),bl.mul(.42)));
  // Schichtgrenze und Rand der Oberflaeche
  const gr=smoothstep(.0022,0,abs(y.sub(peg.y))).mul(float(1).sub(em)).mul(step(peg.y,peg.x.sub(.001))).mul(vorn.toFloat()),ra=smoothstep(.0030,.0004,peg.x.sub(P.y)).mul(vorn.toFloat());aus.mulAssign(float(1).sub(gr.mul(.45)));aus.assign(mix(aus,aus.mul(.55).add(L.streu.mul(.10)),ra));
  const sp=spiegelbild(E,reflect(d,N)).min(9).mul(F),so=L.sonne.mul(pow(max(dot(N,normalize(L.richtung.sub(d))),0),500).mul(.5));return vec4(aus.add(sp).add(so),1)})();return m}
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
const kreis=(r,y,a,b,n)=>[...Array(n+1).keys()].map(i=>{const w=a+(b-a)*i/n;return[r*Math.sin(w),y-r*Math.cos(w)]});
const FORM={ // innen = Hohlraum, aussen = sichtbare Wand
 becher:{innen:[[0,.005],[.045,.005],[.050,.009],[.052,.016],[.052,.019],[.052,.138]],aussen:[[0,0],[.047,0],[.0528,.004],[.0545,.012],[.0545,.137],[.0575,.1415],[.0572,.143],[.0525,.1385],[.0522,.016],[.045,.0052],[0,.0052]],tuelle:1},
 erlen:{innen:[[0,.005],[.048,.005],[.053,.010],[.051,.020],[.022,.105],[.019,.118],[.019,.146]],aussen:[[0,0],[.050,0],[.0555,.006],[.0535,.021],[.0243,.107],[.0212,.119],[.0212,.146],[.0245,.149],[.0240,.1505],[.019,.147]]},
 schale:{innen:[[0,.005],[.079,.005],[.084,.010],[.085,.056]],aussen:[[0,0],[.081,0],[.0865,.004],[.0875,.012],[.0878,.055],[.0900,.0575],[.0892,.059],[.0852,.056],[.0845,.010],[.079,.0052],[0,.0052]]},
 porzellan:{innen:[[0,.0115],[.02,.0130],[.04,.0195],[.056,.0305],[.068,.045],[.0745,.056]],fest:[[.17,.215,.26],.14],aussen:[[0,.006],[.028,.006],[.030,.0],[.033,.0],[.036,.0085],[.052,.019],[.066,.034],[.0755,.050],[.079,.0575],[.0775,.0595],[.0745,.0565],[.068,.0455],[.056,.031],[.04,.0200],[.02,.0135],[0,.0120]],tuelle:1},
 schuessel:{innen:[[0,.008],[.066,.009],[.096,.022],[.116,.048],[.124,.076]],fest:[[.30,.37,.40],.26],aussen:[[0,.004],[.055,.004],[.058,0],[.066,0],[.070,.005],[.100,.018],[.120,.045],[.129,.076],[.133,.079],[.131,.082],[.1245,.077],[.116,.0485],[.096,.0225],[.066,.0095],[0,.0085]]},
 reagenz:{innen:[...kreis(.0164,.0182,0,PI/2,9),[.0164,.199]],aussen:[...kreis(.0180,.0180,0,PI/2,12),[.0180,.198],[.0203,.2022],[.0203,.2040],[.0165,.2042]]},
 kolben:{innen:[...kreis(.057,.060,0,PI*.905,18),[.0165,.122],[.0165,.186]],aussen:[...kreis(.060,.060,0,PI*.90,20),[.0190,.124],[.0188,.186],[.0215,.189],[.0210,.191],[.0168,.187]]},
 scheide:{innen:[[0,0],[.0045,.0005],[.009,.018],[.026,.050],[.048,.090],[.0605,.130],[.0605,.156],[.049,.182],[.028,.200],[.016,.212],[.0155,.236]],aussen:[[.0045,-.012],[.0070,-.001],[.0115,.017],[.0285,.049],[.0505,.089],[.0632,.130],[.0632,.157],[.0512,.184],[.030,.2025],[.0185,.214],[.0180,.236],[.0205,.239],[.0155,.238]]},
 trichter:{innen:[[0,.0005],[.003,.002],[.0555,.080]],aussen:[[.0045,-.100],[.0050,-.0995],[.0062,-.012],[.0085,-.002],[.0655,.088],[.0675,.0885],[.0670,.0905],[.0635,.0885]]},
 // Standzylinder fuer Gase, Weithalsflasche fuer Natrium in Petroleum, flache Wanne fuer Versuche mit Wasser
 zylinder:{innen:[[0,.0065],[.0335,.0065],[.0340,.0085],[.0340,.199]],aussen:[[0,0],[.0465,0],[.0480,.0025],[.0470,.0065],[.0385,.0095],[.0366,.0150],[.0366,.1910],[.0445,.1950],[.0445,.2000],[.0343,.2000],[.0340,.0068],[0,.0064]]},
 weithals:{innen:[[0,.005],[.0310,.005],[.0330,.010],[.0330,.070],[.0260,.080],[.0225,.085],[.0225,.098]],aussen:[[0,0],[.0330,0],[.0355,.0040],[.0355,.0710],[.0275,.0830],[.0247,.0870],[.0247,.0940],[.0272,.0955],[.0272,.0990],[.0227,.0995]]},
 wanne:{innen:[[0,.005],[.0920,.005],[.0970,.010],[.0980,.060]],aussen:[[0,0],[.0940,0],[.1005,.0050],[.1012,.0120],[.1015,.0580],[.1040,.0605],[.1030,.0625],[.0985,.0605],[.0975,.0100],[.0920,.0052],[0,.0052]]},
};
export const EINHEIT=1.25e-4;                                            // 1 Mengeneinheit = 125 ml
const MASS={eisen:.55,schwefel:1,kies:1.1,sand:1,salz:.8};
export const zustand=v=>{const z={};for(const c of v)if(c.ph==='fest')z[c.k]=MASS[c.k];else if(c.ph==='gelöst')z.gel=(z.gel||0)+MASS[c.k];else z[c.k]=c.k==='oel'?1.6:3.6;return z};
export const FEST=['eisen','schwefel','sand','salz'];const rad=(pr,y)=>{for(let i=1;i<pr.length;i++)if(y<=pr[i][1]&&pr[i][1]>pr[i-1][1])return pr[i-1][0]+(pr[i][0]-pr[i-1][0])*klemm((y-pr[i-1][1])/(pr[i][1]-pr[i-1][1]),0,1);return pr.at(-1)[0]};
// Hoehe der Innenwand bei Radius r (fuer Kristalle)
export const yBei=(art,r)=>{const pr=FORM[art].innen;for(let i=1;i<pr.length;i++)if(r<=pr[i][0])return pr[i-1][1]+(pr[i][1]-pr[i-1][1])*klemm((r-pr[i-1][0])/(pr[i][0]-pr[i-1][0]||1),0,1);return pr.at(-1)[1]};
let kiesG=null,kiesM=null,wuerfelM=null;const _m=new T.Matrix4(),_q=new T.Quaternion(),_e=new T.Euler(),_s=V(1,1,1),_p=V(0,0,0),_c=new T.Color();
function kieselForm(){if(kiesG)return kiesG;const g=new T.IcosahedronGeometry(1,3),p=g.attributes.position,v=V(0,0,0);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const k=1+.10*Math.sin(v.x*3.1+1)+.08*Math.sin(v.y*4.3+v.z*2.2);p.setXYZ(i,v.x*k,v.y*k*.72,v.z*k*.86)}g.computeVertexNormals();g.deleteAttribute('uv');return kiesG=g}
export class Gefaess{
 constructor(art,o={}){
  const f=FORM[art];this.art=art;this.f=f;this.g=new T.Group();this.g.userData.gef=this;this.teiler=o.teiler||1;const pr=f.innen,ymax=this.ymax=pr.at(-1)[1],y0=this.y0=pr[0][1];
  // Rauminhalt bis zur Hoehe y, dazu gleichmaessig verteilte Punkte fuer den schraeg gehaltenen Zustand
  const n=this.n=80;this.vol=[0];for(let i=1;i<=n;i++){const r=rad(pr,y0+(ymax-y0)*(i-.5)/n);this.vol.push(this.vol[i-1]+PI*r*r*(ymax-y0)/n)}
  if(f.aussen){const g=dreh(f.aussen,56);if(art==='reagenz'){const p=g.attributes.position,d=g.attributes.dick;for(let i=0;i<d.count;i++)if(p.getY(i)<.197)d.setX(i,0)}if(f.tuelle){const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),r=Math.hypot(x,z),a=Math.atan2(z,x),k=Math.exp(-((a/.30)**2))*klemm((y-ymax+.022)/.022,0,1);if(r>.03&&k>.001){p.setXYZ(i,x+k*.0095,y-k*.002,z*(1-.25*k))}}g.computeVertexNormals&&0}
   if(f.fest){const b=new Bau();b.add(g,f.fest[0],f.fest[1],0);this.wand=b.netz()}else{this.wand=new T.Mesh(g,glas());this.wand.renderOrder=26}this.g.add(this.wand)}
  const fg=dreh(pr.map(([r,y])=>[Math.max(0,r-.0006),y+.0002]),48);this.fl=new T.Mesh(fg,fluessig());this.fl.renderOrder=24;this.fl.userData={peg:new T.Vector4(),a1:new T.Vector4(),a2:new T.Vector4(),tr:new T.Vector4(),ex:new T.Vector4(),fk:new T.Vector4(0,0,1,0),fa:new T.Vector4()};this.fl.visible=false;this.g.add(this.fl);
  // Schuettgut: Seitenringe + Deckel, Hoehe wird bei Bedarf neu gesetzt
  const S_=40,R_=17,p=new Float32Array((S_+1)*R_*3),ix=[];for(let r=0;r<R_-1;r++)for(let s=0;s<S_;s++){const a=r*(S_+1)+s,b=a+1,c=a+S_+1,d=c+1;ix.push(a,b,c,b,d,c)}const kg=new T.BufferGeometry();kg.setAttribute('position',new T.BufferAttribute(p,3));kg.setAttribute('normal',new T.BufferAttribute(new Float32Array(p.length),3));kg.setIndex(ix);
  this.ko=new T.Mesh(kg,korn());this.ko.userData={k1:new T.Vector4(),k2:new T.Vector4(),k3:new T.Vector4(),kg:new T.Vector4()};this.ko.castShadow=this.ko.receiveShadow=true;this.ko.frustumCulled=false;this.ko.visible=false;this.g.add(this.ko);
  if(!o.ohneFuss){this.fu=new T.Mesh(flaeche(),fuss());this.fu.scale.setScalar(4*(f.aussen?Math.max(...f.aussen.filter(q=>q[1]<.02).map(q=>q[0]),.02):.1));this.fu.position.y=.0012;this.fu.renderOrder=22;this.fu.userData={fuss:new T.Vector4()};this.g.add(this.fu)}
  this.haufen=o.haufen??.10;this.sch={porzellan:13,schale:8,schuessel:9}[art]||2.4;this.saat=o.saat||3;this.z={};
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
  if(this.fu)this.fu.visible=!kipp;
  // Fluessigkeit
  this.fl.visible=fluss>.012;if(this.fl.visible){
   const g=this.g,wy=g.getWorldPosition(_p).y,v=fluss+vk*(z.kies||vf?.75:0),hv=kipp?this.kippPegel(v,kipp):this.hoehe(v),hw=z.oel&&z.wasser?this.hoehe(z.wasser+vk*.75):z.oel?-9:99;this.pegel=wy+hv;
   T_.peg.set(wy+hv,z.oel&&z.wasser?wy+hw:z.oel?-9:99,z.kocht||0,0);const alle=FEST.reduce((a,k)=>a+(k==='salz'?0:z[k]||0),0),st=alle*(z.klar!==undefined?.9:sw),tb=st/fluss*150,f=[0,0,0];if(alle>.001)for(const k of FEST)if(k!=='salz'&&z[k])FARBE[k].forEach((c,i)=>{f[i]+=c*z[k]/alle});
   const sch=this.sch,ga=tb+sch,mi=i=>(f[i]*.85*tb+[.34,.62,.80][i]*sch)/ga;T_.a1.set(5.5,1.9,.9,ga);T_.a2.set(1.1,4.2,26,tb);T_.tr.set(mi(0),mi(1),mi(2),z.klar!==undefined?wy+this.y0+(hv+.03-this.y0)*(1-z.klar):99);T_.ex.set(z.em||0,z.wirbel||0,z.schlieren||0,this.art==='kolben'?1:0);
   if(z.saft){const q=z.saft;T_.a1.set(...q.a,q.trueb||0);T_.a2.copy(T_.a1);T_.tr.set(...(q.tr||[.6,.6,.6]),99);T_.fk.set(...(q.wolke||[0,0,1,0]));T_.fa.set(...(q.wa||[0,0,0]),q.ungleich||0)}                                        // eigene Farbe: Schluckvermoegen, Truebung und deren Farbe
   if(this.fu)this.fu.userData.fuss.set(...(z.oel?[1,.72,.22]:[.92,.98,1]),Math.max(0,1-st*.8-(z.em||0)))}
  else if(this.fu)this.fu.userData.fuss.set(1,1,1,this.f.fest?0:.35);
 }
 kiesel(m,h){
  const n=Math.round(m*46);if(!this.ki){if(!n)return;kiesM||=(()=>{const q=new T.MeshStandardNodeMaterial({roughness:.72,metalness:0});return q})();this.ki=new T.InstancedMesh(kieselForm(),kiesM,60);this.ki.castShadow=this.ki.receiveShadow=true;this.ki.frustumCulled=false;const r=zufall(17);this.kiW=[...Array(60)].map(()=>[r(),r(),r(),r(),r(),r()]);this.kiW.forEach((w,i)=>{const g=.20+w[5]*.28;this.ki.setColorAt(i,_c.setRGB(g*1.05,g*(.92+w[4]*.1),g*(.78+w[3]*.16)))});this.g.add(this.ki)}
  this.ki.count=n;const y=h??this.y0;for(let i=0;i<n;i++){const w=this.kiW[i],lage=h===null?Math.floor(i/17):0,s=.0062+w[0]*.0052,R=rad(this.f.innen,y+.01)-s*1.15,r=Math.sqrt((i%17+.5)/17)*R*(h===null?1-lage*.22:.96),a=i*2.39996+lage*.8+w[1]*.5;_m.compose(_p.set(Math.sin(a)*r,y+s*(h===null?.62:.15+w[2]*.4)+lage*.0085+(h!==null?this.haufen*R*(1-(r/R)**2)*.8:0),Math.cos(a)*r),_q.setFromEuler(_e.set(w[3]*3,w[4]*6,w[5]*3)),_s.setScalar(s));this.ki.setMatrixAt(i,_m)}this.ki.instanceMatrix.needsUpdate=true;
 }
}
// Kochsalzkristalle: kleine Wuerfel, die auf einer Schale oder am Kolbenboden wachsen
export class Kristalle{
 constructor(n,ort){wuerfelM||=(()=>{const q=new T.MeshStandardNodeMaterial({roughness:.16,metalness:0});q.colorNode=vec3(.93,.94,.96);q.emissiveNode=L.streu.mul(.10);return q})();const r=zufall(5);this.m=new T.InstancedMesh(new T.BoxGeometry(1,1,1),wuerfelM,n);this.m.castShadow=this.m.receiveShadow=true;this.m.frustumCulled=false;this.l=[...Array(n)].map((_,i)=>({p:ort(r,i),d:[r()*6,r()*6,r()*6],s:.0024+r()**2*.0058,t:r()}))}
 setze(w){let n=0;for(const k of this.l){const s=k.s*klemm((w*1.35-k.t*.35)*1.6,0,1);if(s<1e-4)continue;_m.compose(k.p,_q.setFromEuler(_e.set(...k.d)),_s.setScalar(s));this.m.setMatrixAt(n++,_m)}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true}
}
// Iod: duenne, dunkle Blaettchen mit Metallglanz
let iodM=null;export class Blaettchen{
 constructor(n,ort,gr=[.0035,.0052]){iodM||=new T.MeshStandardNodeMaterial({color:0x2b2633,metalness:.72,roughness:.24});const r=zufall(11),g=new T.CylinderGeometry(1,1,.16,6,1);{const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setXYZ(i,p.getX(i)*1.45,p.getY(i),p.getZ(i)*.72)}g.computeVertexNormals();this.m=new T.InstancedMesh(g,iodM,n);this.m.castShadow=this.m.receiveShadow=true;this.m.frustumCulled=false;this.l=[...Array(n)].map((_,i)=>{const o=ort(r,i);return{p:o.p,d:o.d,s:gr[0]+r()**1.6*gr[1],t:r()}})}
 setze(w){let n=0;for(const k of this.l){const s=k.s*klemm((w*1.35-k.t*.35)*1.5,0,1);if(s<2e-4)continue;_m.compose(k.p,_q.setFromEuler(_e.set(...k.d)),_s.setScalar(s));this.m.setMatrixAt(n++,_m)}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true}
}
// Fliegende Koerner: f(i) liefert [x,y,z,Groesse] oder null
let koernerM=null;export class Koerner{
 constructor(n,farben){this.n=n;this.fl=farben;const m=koernerM||=new T.MeshStandardNodeMaterial({roughness:.6,metalness:0});this.m=new T.InstancedMesh(new T.IcosahedronGeometry(1,0),m,n);this.m.castShadow=true;this.m.frustumCulled=false;const r=zufall(31);this.r=[...Array(n)].map(()=>[r(),r(),r(),r()]);this.r.forEach((w,i)=>{const f=farben[i%farben.length],k=.75+w[3]*.5;this.m.setColorAt(i,_c.setRGB(f[0]*k,f[1]*k,f[2]*k))})}
 setze(f){let n=0;for(let i=0;i<this.n;i++){const q=f(i,this.r[i]);if(!q)continue;_m.compose(_p.set(q[0],q[1],q[2]),_q.setFromEuler(_e.set(this.r[i][0]*9+q[1]*40,this.r[i][1]*9,0)),q[4]?_s.set(q[3]*.5,q[3]*2.6,q[3]*.5):_s.setScalar(q[3]));this.m.setMatrixAt(n,_m);this.m.instanceColor&&this.m.setColorAt(n,_c.setRGB(...this.fa(i)));n++}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true;if(this.m.instanceColor)this.m.instanceColor.needsUpdate=true}
 farben(l){this.fl=l;return this}
 fa(i){const f=this.fl[i%this.fl.length],k=.75+this.r[i][3]*.5;return[f[0]*k,f[1]*k,f[2]*k]}
}
// Strahl: duenner Fluessigkeitsfaden entlang einer Bahn; Tropfen: kleine Kugeln aus demselben Stoff
const _a=V(0,0,0),_b=V(0,0,0),_t=V(0,0,0),_n=V(0,0,0),_u=V(0,0,1);
const stoffDaten=o=>({peg:new T.Vector4(99,99,0,o.r||.003),a1:new T.Vector4(9,3,1.5,26),a2:new T.Vector4(9,3,1.5,26),tr:new T.Vector4(.42,.66,.80,99),ex:new T.Vector4(0,0,0,0),fk:new T.Vector4(0,0,1,0),fa:new T.Vector4()});
export class Strahl{
 constructor(r=.0032){this.R=20;this.S=9;const p=new Float32Array(this.R*(this.S+1)*3),ix=[];for(let i=0;i<this.R-1;i++)for(let s=0;s<this.S;s++){const a=i*(this.S+1)+s,b=a+1,c=a+this.S+1,d=c+1;ix.push(a,c,b,b,c,d)}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(new Float32Array(p.length),3));g.setIndex(ix);this.m=new T.Mesh(g,fluessig());this.m.renderOrder=25;this.m.frustumCulled=false;this.m.visible=false;this.r=r;this.m.userData=stoffDaten({r:.006})}
 stoff(z){const st=FEST.reduce((a,k)=>a+(z[k]||0)*(z.sw||0),0),D=this.m.userData;if(z.oel&&!z.wasser)D.a1.set(6,22,130,0);else{D.a1.set(9,3,1.5,26);D.tr.set(.42,.66,.80,99)}if(z.em){D.a1.set(4,10,60,90);D.tr.set(.80,.70,.42,99)}if(st>.01){D.a1.w=160;const f=[0,0,0];for(const k of FEST)if(k!=='salz'&&z[k])FARBE[k].forEach((c,i)=>{f[i]+=c*z[k]*z.sw/st});D.tr.set(...f,99)}D.a2.copy(D.a1);return this}
 // bahn(t) mit t 0…1, d = Dicke 0…1
 setze(bahn,d){this.m.visible=d>.02;if(!this.m.visible)return;const p=this.m.geometry.attributes.position,n=this.m.geometry.attributes.normal;for(let i=0;i<this.R;i++){const t=i/(this.R-1);bahn(t,_a);bahn(Math.min(1,t+.02),_b);bahn(Math.max(0,t-.02),_t);_t.subVectors(_b,_t).normalize();_n.crossVectors(_t,_u).normalize();_b.crossVectors(_n,_t);const r=this.r*d*(1-.42*t)*(1+.10*Math.sin(t*38-W.t*26));for(let s=0;s<=this.S;s++){const w=s/this.S*PI*2,c=Math.cos(w),q=Math.sin(w),k=i*(this.S+1)+s,nx=_n.x*c+_b.x*q,ny=_n.y*c+_b.y*q,nz=_n.z*c+_b.z*q;p.setXYZ(k,_a.x+nx*r,_a.y+ny*r,_a.z+nz*r);n.setXYZ(k,nx,ny,nz)}}p.needsUpdate=n.needsUpdate=true}
}
export class Tropfen{
 constructor(n,r=.0034){this.m=new T.InstancedMesh(new T.SphereGeometry(1,12,9),fluessig(),n);this.m.frustumCulled=false;this.m.renderOrder=25;this.m.visible=false;this.n=n;this.r=r;this.m.userData=stoffDaten({r:.008})}
 setze(f){let n=0;for(let i=0;i<this.n;i++){const q=f(i);if(!q)continue;const s=q[3]||this.r;_m.compose(_p.set(q[0],q[1],q[2]),_q.identity(),_s.set(s,s*1.12,s));this.m.setMatrixAt(n++,_m)}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true}
}
// Dampf: weiche Woelkchen, die aufsteigen und sich aufloesen
let dampfM=null;export class Dampf{
 constructor(n=26){this.n=n;this.o=new Float32Array(n*4);this.a=new Float32Array(n*2);const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));this.oA=new T.InstancedBufferAttribute(this.o,4);this.aA=new T.InstancedBufferAttribute(this.a,2);g.setAttribute('ort',this.oA);g.setAttribute('al',this.aA);g.instanceCount=n;const o=attribute('ort','vec4'),ton=objekt(new T.Vector3(1,1,1),'ton'),al=varying(attribute('al','vec2'),'vDampf'),neu=!dampfM,m=dampfM||=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,premultipliedAlpha:true});if(neu){
  m.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(o.xyz,1)).toVar();c.xy.addAssign(attribute('position','vec3').xy.mul(o.w));return cameraProjectionMatrix.mul(c)})();
  m.outputNode=Fn(()=>{const q=uv().sub(.5).mul(2),n=S.r.sample(uv().mul(.45).add(al.y.mul(7.3)).add(vec2(0,U.zeit.mul(-.03)))).toVar(),d=length(q).add(n.g.sub(.5).mul(.9)),a=smoothstep(.95,.05,d).mul(smoothstep(1,.7,length(q))).mul(al.x).toVar();return vec4(L.streu.mul(.80).add(L.sonne.mul(.030)).mul(ton).mul(a),a)})()}
  this.m=new T.Mesh(g,m);this.m.userData={ton:new T.Vector3(1,1,1)};this.m.frustumCulled=false;this.m.renderOrder=32;this.m.visible=false;const r=zufall(3);this.w=[...Array(n)].map(()=>[r(),r(),r(),r()])}
 // entlang einer Bahn f(t,w) (Weltpunkte), Groesse gr
 bahn(f,st,gr,tempo=.35){this.m.visible=st>.01;if(!this.m.visible)return;for(let i=0;i<this.n;i++){const w=this.w[i],t=(W.t*tempo*(.8+w[0]*.4)+w[1])%1,p=f(t,w);this.o.set([p.x,p.y,p.z,gr*(.8+w[2]*.5)],i*4);this.a.set([st*.34*Math.min(1,t*5)*Math.min(1,(1-t)*4),w[3]],i*2)}this.oA.needsUpdate=this.aA.needsUpdate=true}
 // quelle(i) liefert Weltpunkt; st = Staerke, h = Steighoehe
 setze(quelle,st,h=.34,breit=1){this.m.visible=st>.01;if(!this.m.visible)return;for(let i=0;i<this.n;i++){const w=this.w[i],t=(W.t*(.20+w[0]*.07)+w[1])%1,p=quelle(w);this.o.set([p.x+Math.sin(W.t*.7+w[2]*9)*.03*t+(w[2]-.5)*.05*t,p.y+t*h,p.z+Math.cos(W.t*.6+w[3]*9)*.03*t,(.045+t*.15)*breit],i*4);this.a.set([st*.55*Math.min(1,t*7)*(1-t)**1.4,w[3]],i*2)}this.oA.needsUpdate=this.aA.needsUpdate=true}
}
// Brennerflamme: blauer Mantel mit hellem Innenkegel. userData.st = Staerke, fa = Farbe eines Salzes darin + Anteil
let flammeM=null;export function flamme(h=.074){
 const g=dreh([[.0065,0],[.0085,.10*h],[.0105,.30*h],[.0100,.52*h],[.0072,.76*h],[.0030,.93*h],[0,h]],24);
 if(!flammeM){const m=flammeM=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,premultipliedAlpha:true,side:T.DoubleSide}),st=objekt(0,'st'),fa=objekt(new T.Vector4(),'fa'),lok=varying(positionLocal,'vFlamme');
 m.positionNode=Fn(()=>{const y=positionLocal.y.div(h),t=U.zeit,q=sin(t.mul(17).add(y.mul(6))).mul(.5).add(sin(t.mul(29).add(y.mul(11))).mul(.5)).mul(y.mul(y)).mul(.0022);return vec3(positionLocal.x.mul(mix(.7,1,st)).add(q),positionLocal.y.mul(st.mul(.85).add(.15)),positionLocal.z.mul(mix(.7,1,st)).add(q.mul(.6)))})();
 m.outputNode=Fn(()=>{const N=normalize(normalWorldGeometry),d=normalize(positionWorld.sub(cameraPosition)),c=abs(dot(N,d)).toVar(),y=lok.y.div(h).toVar(),rand=pow(float(1).sub(c),1.4).toVar(),kern=smoothstep(.52,.36,y).mul(smoothstep(.10,.9,c)),aus=smoothstep(1.02,.45,y);
  const f=vec3(.05,.16,1.0).mul(rand.mul(.85).add(.20)).mul(aus).add(vec3(.10,.55,1.15).mul(kern.mul(.55))).add(vec3(.9,.30,.10).mul(smoothstep(.6,1,y)).mul(.07)).toVar(),salz=smoothstep(.34,.66,y).mul(fa.w).toVar();f.assign(mix(f,fa.xyz.mul(rand.mul(.9).add(.75)).mul(smoothstep(1.04,.80,y)),salz));return vec4(f.mul(st).mul(.75),mix(rand.mul(.5).add(.22).mul(aus),float(.45),salz).mul(st).mul(.55))})()}
 const x=new T.Mesh(g,flammeM);x.userData={st:0,fa:new T.Vector4()};x.renderOrder=33;x.frustumCulled=false;return x;
}
// ---------- Farbige Flamme (Flammenfaerbung, Kalium auf Wasser, Natrium in Chlor): immer zur Kamera gedreht, Farbe je Flamme ----------
let farbM=null;export function farbflamme(h,b,farbe,hell=1.35){
 const g=new T.PlaneGeometry(1,1);g.translate(0,.5,0);
 if(!farbM){const m=farbM=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,premultipliedAlpha:true,side:T.DoubleSide}),fl=objekt(new T.Vector4(),'fl'),fa=objekt(new T.Vector4(),'fa');   // Hoehe, Breite, Staerke, Phase | Farbe, Helligkeit
  m.vertexNode=Fn(()=>{const p=attribute('position','vec3'),c=cameraViewMatrix.mul(modelWorldMatrix.mul(vec4(0,0,0,1))).toVar(),o=cameraViewMatrix.mul(vec4(0,1,0,0)).xyz;c.xyz.addAssign(o.mul(p.y.mul(fl.x)));c.x.addAssign(p.x.mul(fl.y).mul(2.6));return cameraProjectionMatrix.mul(c)})();
  m.outputNode=Fn(()=>{const u=uv(),y=u.y.toVar(),t=U.zeit.add(fl.w.mul(7)).toVar(),n=S.r.sample(vec2(u.x.mul(.36).add(fl.w.mul(3.1)),y.mul(.30).sub(t.mul(.50)))).toVar(),n2=S.r.sample(vec2(u.x.mul(1.0).sub(fl.w),y.mul(.75).sub(t.mul(1.05)))).toVar();
   const x=u.x.sub(.5).mul(2.6).add(n.r.sub(.5).mul(y).mul(.95)).add(n2.g.sub(.5).mul(y).mul(.40)).toVar(),b=pow(y.max(.0001),.40).mul(pow(float(1).sub(y).max(0),.66)).mul(1.16).max(.0001),d=abs(x).div(b).add(n2.r.sub(.5).mul(.55).mul(y)).toVar();
   const k=smoothstep(1.06,.42,d).mul(smoothstep(0,.07,y)).mul(smoothstep(1,.72,y)).toVar(),kern=smoothstep(.70,.05,d).mul(smoothstep(.02,.18,y)).mul(smoothstep(.98,.35,y)).toVar();
   return vec4(fa.xyz.mul(k.mul(.62).add(kern.mul(.95))).add(vec3(.16).mul(kern.mul(kern)).mul(luminance(fa.xyz))).mul(fa.w).mul(fl.z),k.mul(.42).add(kern.mul(.38)).mul(fl.z).clamp(0,1))})()}
 const x=new T.Mesh(g,farbM);x.userData={fl:new T.Vector4(h,b,0,Math.random()),fa:new T.Vector4(...farbe,hell)};x.frustumCulled=false;x.renderOrder=34;x.visible=false;
 x.setze=(s,gr=1)=>{x.visible=s>.01;const w=1+.06*Math.sin(W.t*10.3+x.userData.fl.w*9)+.05*Math.sin(W.t*16.7);x.userData.fl.set(h*gr*w*(.35+.65*Math.min(1,s)),b*gr*(.6+.4*Math.min(1,s)),Math.min(1,s),x.userData.fl.w)};return x;
}
// ---------- Farbige Gase und Rauch in einem Zylinder: schlucken Licht (ga), streuen es zurueck (gs) ----------
let gasM=null;function gasStoff(){
 if(gasM)return gasM;const v4=()=>new T.Vector4(),ga=objekt(v4(),'ga'),gs=objekt(v4(),'gs'),gf=objekt(v4(),'gf'),gh=objekt(v4(),'gh');   // ga = Schluckvermoegen + Rauch | gs = Farbe des Rauchs + Zug nach oben | gf = Radius, unten, oben | gh = Dichte oben, Fuellhoehe, Ungleichheit
 const tau=Fn(()=>{const d=normalize(positionWorld.sub(cameraPosition)).toVar(),o=modelWorldMatrixInverse.mul(vec4(cameraPosition,1)).xyz.toVar(),e=modelWorldMatrixInverse.mul(vec4(d,0)).xyz.toVar(),A=dot(e.xz,e.xz).max(1e-6),B=dot(o.xz,e.xz),D=B.mul(B).sub(A.mul(dot(o.xz,o.xz).sub(gf.x.mul(gf.x)))).max(0).sqrt(),ey=select(abs(e.y).lessThan(1e-5),float(1e-5),e.y),a=gf.y.sub(o.y).div(ey),b=gf.z.sub(o.y).div(ey);
  const kos=positionView.z.negate().div(length(positionWorld.sub(cameraPosition))),zS=tiefeZu(TZ.sample(screenUV).level(0).r).negate().div(kos),t0=max(B.negate().sub(D).div(A),min(a,b)).toVar(),t1=min(min(B.negate().add(D).div(A),max(a,b)),zS).toVar(),l=t1.sub(t0).max(0).toVar(),j=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(5.7)).mul(91))),s=float(0).toVar();
  Loop(7,({i})=>{const p=o.add(e.mul(t0.add(l.mul(float(i).add(j).div(7))))).toVar(),h=p.y.sub(gf.y).div(gf.z.sub(gf.y)).toVar(),n=S.r.sample(vec2(p.x.add(p.z.mul(.6)).mul(7.5),p.y.mul(5).sub(U.zeit.mul(gs.w)))),m=S.r.sample(vec2(p.z.sub(p.x.mul(.4)).mul(17),p.y.mul(12).sub(U.zeit.mul(gs.w).mul(2.1)).add(.37)));s.addAssign(mix(float(1),gh.x,h).mul(smoothstep(gh.y.add(.06),gh.y.sub(.10),h.add(n.g.sub(.5).mul(.22)))).mul(mix(float(1),n.r.mul(1.25).add(m.r.mul(.75)),gh.z)))});return s.mul(l).div(7)});
 const bau=(r)=>{const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false});m.blending=T.CustomBlending;m.blendEquation=T.AddEquation;m.blendSrc=r?T.OneFactor:T.ZeroFactor;m.blendDst=r?T.OneFactor:T.SrcColorFactor;m.blendSrcAlpha=T.ZeroFactor;m.blendDstAlpha=T.OneFactor;m.ohneBewegung=true;return m},M1=bau(0),M2=bau(1);
 M1.outputNode=Fn(()=>{const t=tau().toVar();return vec4(exp(ga.xyz.mul(t).negate()).mul(exp(ga.w.mul(t).negate())),1)})();
 M2.outputNode=Fn(()=>vec4(gs.xyz.mul(L.streu).mul(float(1).sub(exp(ga.w.mul(tau()).negate()))),1))();return gasM=[M1,M2]}
export class Gas{
 constructor(r,y0,y1){const g=new T.CylinderGeometry(r,r,y1-y0,40,1);g.translate(0,(y0+y1)/2,0);g.deleteAttribute('uv');this.m=new T.Group();const D={ga:new T.Vector4(),gs:new T.Vector4(1,1,1,.05),gf:new T.Vector4(r,y0,y1,0),gh:new T.Vector4(1,2,.5,0)};this.D=D;this.t=gasStoff().map((q,i)=>{const m=new T.Mesh(g,q);m.userData=D;m.renderOrder=25+i*.1;this.m.add(m);return m})}
 // a = Schluckvermoegen je Meter [r,g,b], rauch = Truebung je Meter, farbe des Rauchs
 setze(a,rauch=0,farbe=[1,1,1],{oben=1,hoch=2,ungleich=.5,zug=.05}={}){this.D.ga.set(...a,rauch);this.D.gs.set(...farbe,zug);this.D.gh.set(oben,hoch,ungleich,0);this.t[0].visible=rauch>.01||Math.max(...a)>.01;this.t[1].visible=rauch>.01}
}
// ---------- Leuchtende Flaeche und leuchtendes Gas in einer Roehre: Farbe und Staerke je Teil ----------
let feldM=null;export function leuchtfeld(b,h,farbe=[.80,.90,1]){feldM||=(()=>{const m=new T.MeshBasicNodeMaterial({fog:false}),q=objekt(new T.Vector4(),'le'),a=uv().sub(.5).abs().mul(2);m.colorNode=q.xyz.mul(q.w).mul(mix(1,.72,pow(a.x,4))).mul(mix(1,.72,pow(a.y,4))).add(vec3(.012,.015,.018));return m})();const m=new T.Mesh(new T.PlaneGeometry(b,h),feldM);m.userData={le:new T.Vector4(...farbe,0)};m.hell=s=>{m.userData.le.w=s*.62};return m}
let roehM=null;export function leuchtgas(g,farbe){roehM||=(()=>{const m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),q=objekt(new T.Vector4(),'le');m.colorNode=Fn(()=>{const c=abs(dot(normalize(normalWorldGeometry),normalize(positionWorld.sub(cameraPosition)))).mul(mix(1.7,.62,smoothstep(.0028,.0080,length(positionLocal.xz)))).toVar(),f=S.r.sample(vec2(positionLocal.y.mul(3).add(U.zeit.mul(.9)),U.zeit.mul(.31))).r;return vec4(q.xyz.mul(q.w).mul(mix(.35,1.25,c)).mul(f.mul(.3).add(.85)).add(vec3(.22).mul(smoothstep(.75,1,c)).mul(q.w).mul(luminance(q.xyz))),1)})();m.ohneBewegung=true;return m})();const m=new T.Mesh(g,roehM);m.userData={le:new T.Vector4(...farbe,0)};m.renderOrder=25.5;m.visible=false;m.hell=s=>{m.userData.le.w=s;m.visible=s>.01};return m}
// ---------- Alkalimetall: matte graue Kruste, frische Schnittflaeche silbrig. userData.matt 0 = glaenzt, 1 = angelaufen ----------
let naM=null;function naStoff(){if(naM)return naM;const m=naM=new T.MeshStandardNodeMaterial(),matt=objekt(0,'matt'),sch=varying(attribute('schnitt','float'),'vSchnitt'),f=S.r.sample(positionLocal.xy.mul(19).add(positionLocal.z.mul(13))),g=S.r.sample(vec2(positionLocal.x.mul(9),positionLocal.y.mul(150))),k=S.r.sample(positionLocal.xz.mul(41).add(positionLocal.y.mul(29))),an=smoothstep(f.r.mul(.75),f.r.mul(.75).add(.30),matt.mul(1.05)),q=mix(float(1),an,sch);
 m.colorNode=mix(vec3(.95,.94,.92),mix(vec3(.24,.24,.235),vec3(.47,.455,.40),f.g.mul(.65).add(k.r.mul(.35))),q);m.metalnessNode=float(.55).mul(float(1).sub(q));m.roughnessNode=mix(mix(.13,.30,g.r),float(.88),q);return m}
// Riegel entlang z von z0 bis z1; die Schnittflaeche liegt bei z0 (seite -1) oder z1 (seite 1), das andere Ende ist rund
export function natriumStueck(b,h,z0,z1,seite=1,saat=1){
 const r=zufall(saat),w=[...Array(8)].map(()=>r()*6.3),P=[],D=[],I=[],n=36,K=16,q=(a,m)=>Math.sign(m)*Math.abs(m)**.62,rund=t=>Math.sqrt(Math.max(0,1-(1-Math.min(1,t/.16))**2)),ring=(z,s,sch)=>{for(let i=0;i<=n;i++){const a=i/n*PI*2,j=1+.035*Math.sin(a*3+w[0]+z*260)+.030*Math.sin(a*5+w[1]-z*190)+.02*Math.sin(a*2+w[2]+z*90);P.push(q(0,Math.sin(a))*b/2*s*j,h/2+q(0,Math.cos(a))*h/2*s*j,z);D.push(sch)}};
 for(let k=0;k<=K;k++){const t=k/K,u=seite>0?t:1-t;ring(z0+(z1-z0)*t,.25+.75*rund(u*1.0+.004),0)}
 for(let k=0;k<K;k++)for(let i=0;i<n;i++){const a=k*(n+1)+i,c=a+n+1;I.push(a,c,a+1,a+1,c,c+1)}
 const zs=seite>0?z1:z0;for(const s of [1,.75,.5,.25,.001]){ring(zs,s,1)}const o=(K+1)*(n+1);for(let k=0;k<4;k++)for(let i=0;i<n;i++){const a=o+k*(n+1)+i,c=a+n+1;seite>0?I.push(a,c,a+1,a+1,c,c+1):I.push(a,a+1,c,a+1,c+1,c)}
 const e=seite>0?0:K*(n+1),m=P.length/3;P.push(0,h/2,seite>0?z0:z1);D.push(0);for(let i=0;i<n;i++)seite>0?I.push(m,e+i,e+i+1):I.push(m,e+i+1,e+i);
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('schnitt',new T.Float32BufferAttribute(D,1));g.setIndex(I);g.computeVertexNormals();const x=new T.Mesh(g,naStoff());x.userData={matt:0};x.castShadow=x.receiveShadow=true;return x;
}
// geschmolzene Kugel, spiegelt wie Quecksilber
let perleM=null;export function perle(){perleM||=new T.MeshStandardNodeMaterial({color:0xf4f3ee,metalness:.62,roughness:.10});const m=new T.Mesh(new T.SphereGeometry(1,28,20),perleM);m.castShadow=true;return m}
// ---------- Feste Fuellung, die reagiert: bis zu drei Kornsorten, eine Reaktionsfront, darunter der neue Stoff, an der Front Glut ----------
const MasseErg=struct({c:'vec3',n:'vec3',r:'float',e:'vec3',me:'float'},'Masse');
let _masse;export function masse(){if(_masse)return _masse;const m=_masse=new T.MeshStandardNodeMaterial({side:T.DoubleSide}),v4=()=>new T.Vector4(),k1=objekt(v4(),'k1'),k2=objekt(v4(),'k2'),k3=objekt(v4(),'k3'),vor=objekt(v4(),'vor'),neu=objekt(v4(),'neu'),nach=objekt(v4(),'nach'),front=objekt(v4(),'front'),glut=objekt(v4(),'glut'),lok=varying(positionLocal,'vMaLok'),ln=varying(normalLocal,'vMaN');
 // k = Farbe + aufsummierter Anteil | vor/nach = Korngroesse, Koernigkeit, Metall, Rauheit bzw. Bewegung | neu = Farbe + Rauheit danach | front = Hoehe, Breite, Schweif, Umkehr | glut = Farbe + Staerke
 const e=Fn(()=>{const N=normalize(ln).toVar(),R=length(lok.xz).toVar(),oben=abs(N.y).greaterThan(.62),q0=select(oben,lok.xz,vec2(atan(lok.x,lok.z).mul(R),lok.y)).toVar(),ra=S.r.sample(q0.mul(34)).toVar(),y=lok.y.add(ra.r.sub(.5).mul(front.y).mul(1.8)).toVar(),d=y.sub(front.x).mul(front.w).toVar(),ab=smoothstep(front.y,front.y.negate(),d).toVar();
  const zelle=(g,s)=>{const q=q0.div(g).add(vec2(0,s)).toVar(),i0=floor(q).toVar(),f=fract(q).toVar(),best=float(9).toVar(),id=float(0).toVar(),vo=vec2(0).toVar();for(let y=-1;y<=1;y++)for(let x=-1;x<=1;x++){const g_=vec2(x,y),h=hash(i0.add(g_).add(vec2(300)).dot(vec2(1,661))),o=g_.add(vec2(fract(h.mul(13.7)),fract(h.mul(57.3)))).sub(f),w=dot(o,o),b=w.lessThan(best);best.assign(select(b,w,best));id.assign(select(b,h,id));vo.assign(select(b,o,vo))}return{best,id,vo,nah:smoothstep(1.5,.3,length(dFdx(q)).add(length(dFdy(q)))).toVar()}};
  const a=zelle(vor.x,float(0)),b=zelle(nach.x,U.zeit.mul(nach.w).negate()),w=fract(a.id.mul(7.77)),h=fract(a.id.mul(31.3)),ist1=w.lessThan(k1.w).toVar(),gr=x=>smoothstep(1.0,.2,x.best.sqrt()).mul(.5).add(.5);
  const misch=k1.xyz.mul(k1.w).add(k2.xyz.mul(k2.w.sub(k1.w))).add(k3.xyz.mul(float(1).sub(k2.w))).toVar(),c1=select(ist1,k1.xyz,select(w.lessThan(k2.w),k2.xyz,k3.xyz)).mul(mix(.72,1.25,h)).mul(gr(a)).toVar();c1.assign(mix(misch,mix(misch,c1,a.nah.mul(.75).add(.25)),vor.y));
  const c2=neu.xyz.mul(mix(float(1),mix(.55,1.35,fract(b.id.mul(31.3))).mul(gr(b)),nach.y)).mul(mix(.8,1.15,ra.b)).toVar();
  const t=select(d.greaterThan(0),exp(d.div(front.y).mul(d.div(front.y)).mul(-1.6)),exp(d.div(front.z))).mul(mix(.35,1.35,ra.g)).mul(glut.w).toVar(),em=vec3(1,.085,.006).mul(t.mul(t.sqrt()).mul(1.6)).add(glut.xyz.mul(t.mul(t).mul(t).mul(7))).toVar();
  const vx=mix(a.vo.mul(a.nah).mul(vor.y),b.vo.mul(b.nah).mul(nach.y),ab),n=normalize(normalWorldGeometry.mul(faceDirection).add(vec3(vx.x,vx.y.mul(.4),vx.y).mul(-.85)));
  return MasseErg(mix(c1,c2,ab),n,mix(vor.w,neu.w,ab),em,mix(select(ist1,vor.z,float(0)),nach.z,ab))})().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r').clamp(.05,1);m.metalnessNode=e.get('me');m.emissiveNode=e.get('e');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);return m}
const masseDaten=()=>({k1:new T.Vector4(.5,.5,.5,1),k2:new T.Vector4(.5,.5,.5,1),k3:new T.Vector4(.5,.5,.5,1),vor:new T.Vector4(.002,1,0,.85),neu:new T.Vector4(.1,.1,.1,.8),nach:new T.Vector4(.002,1,0,0),front:new T.Vector4(-9,.004,.02,1),glut:new T.Vector4(1,.5,.12,0)});
// stoffe = [[Farbe,Anteil],…]
export function masseSetzen(m,o){const D=m.userData;if(o.stoffe){let s=0;const l=o.stoffe.map(([f,a])=>[...f,s+=a]);while(l.length<3)l.push([...l.at(-1)]);l[2][3]=1;if(o.stoffe.length<3)l[1][3]=1;D.k1.set(...l[0]);D.k2.set(...l[1]);D.k3.set(...l[2])}for(const k of ['vor','neu','nach','front','glut'])if(o[k])D[k].set(...o[k]);return m}
export const mitMasse=(g,o)=>{const m=new T.Mesh(g,masse());m.userData=masseDaten();m.castShadow=m.receiveShadow=true;return masseSetzen(m,o)};
// Fuellung eines Gefaesses bis zur Hoehe h (m ueber dem Gefaessboden), hu = Haufen in der Mitte, kl = Klumpen an der Oberflaeche
export class Fuellung{
 constructor(art,o={}){this.pr=FORM[art].innen;const S_=40,R_=24,p=new Float32Array((S_+1)*R_*3),ix=[];for(let r=0;r<R_-1;r++)for(let s=0;s<S_;s++){const a=r*(S_+1)+s,b=a+1,c=a+S_+1,d=c+1;ix.push(a,b,c,b,d,c)}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(new Float32Array(p.length),3));g.setIndex(ix);this.m=mitMasse(g,o);this.m.frustumCulled=false;const q=zufall(o.saat||4);this.w=[...Array(8)].map(()=>q()*6.3)}
 setze(h,{hu=.12,kl=0,unten=0}={}){this.m.visible=h>.0006;const k=h+hu*7+kl*31+unten*3;if(!this.m.visible||Math.abs(k-(this.k??-9))<2e-5)return this;this.k=k;const p=this.m.geometry.attributes.position,S_=40,R_=24,pr=this.pr,y0=pr[0][1]+unten,h1=y0+h,R=rad(pr,h1)-.0004,w=this.w;
  for(let r=0;r<R_;r++){const seite=r<13,t=seite?r/12:(r-12)/11,y=seite?y0+h*t*t:h1,rr=seite?rad(pr,y)-.0004:R*(1-t),q=1-t;for(let s=0;s<=S_;s++){const a=s/S_*PI*2,b=seite?0:hu*R*(1-q*q)*(1+.12*Math.sin(a*2+w[0]))+kl*R*Math.min(1,t*3)*(Math.sin(a*3+w[1]+q*7)*q+Math.sin(a*5+w[2]-q*9)*.6*q+Math.sin(q*8+w[3])*.5);p.setXYZ(r*(S_+1)+s,rr*Math.sin(a),y+b,rr*Math.cos(a))}}
  p.needsUpdate=true;this.m.geometry.computeVertexNormals();const no=this.m.geometry.attributes.normal;for(let s=0;s<=S_;s++)no.setXYZ((R_-1)*(S_+1)+s,0,1,0);return this}
}
// ---------- Leuchtende Flamme (Kerze, Streichholz): immer zur Kamera gedreht, unten blau, innen dunkel, aussen hell ----------
let kerzM=null;export function kerzenflamme(h=.034,b=.0125){
 const neu=!kerzM,m=kerzM||=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,premultipliedAlpha:true,side:T.DoubleSide}),g=new T.PlaneGeometry(1,1);g.translate(0,.5,0);
 if(neu){const st=objekt(new T.Vector4(),'fl');                                                       // Hoehe, Breite, Staerke, Phase
  m.vertexNode=Fn(()=>{const p=attribute('position','vec3'),c=cameraViewMatrix.mul(modelWorldMatrix.mul(vec4(0,0,0,1))).toVar(),o=cameraViewMatrix.mul(vec4(0,1,0,0)).xyz;c.xyz.addAssign(o.mul(p.y.mul(st.x)));c.x.addAssign(p.x.mul(st.y).mul(2.6));return cameraProjectionMatrix.mul(c)})();
  m.outputNode=Fn(()=>{const u=uv(),y=u.y.toVar(),t=U.zeit.add(st.w.mul(7)),wa=sin(t.mul(7.1).add(y.mul(3.4))).mul(.55).add(sin(t.mul(12.7).add(y.mul(6.1))).mul(.3)).mul(y.mul(y)).mul(.11),x=u.x.sub(.5).mul(2.6).add(wa).toVar(),b=pow(y.max(.0001),.46).mul(pow(float(1).sub(y).max(0),.72)).mul(.98).max(.0001),d=abs(x).div(b).toVar(),k=smoothstep(1.02,.50,d).mul(smoothstep(0,.03,y)).toVar();
   const hell=smoothstep(.16,.46,y).mul(smoothstep(1.0,.80,y)).toVar(),kern=smoothstep(.95,.15,d),dunkel=smoothstep(.40,.12,y).mul(smoothstep(.9,.2,d)).toVar(),blau=smoothstep(.34,.02,y).mul(smoothstep(.25,.95,d)).mul(smoothstep(1.12,.92,d));
   const c=mix(vec3(3.4,1.15,.16),vec3(9.5,6.2,2.5),kern.mul(hell)).mul(k).mul(hell.mul(.92).add(.08)).toVar();c.addAssign(vec3(.10,.28,1.35).mul(blau).mul(.9));c.addAssign(vec3(.8,.26,.05).mul(dunkel).mul(.35));const a=k.mul(mix(.42,.93,hell));return vec4(c.mul(st.z),a.mul(st.z).clamp(0,1))})()}
 const x=new T.Mesh(g,m);x.userData={fl:new T.Vector4(h,b,0,Math.random())};x.frustumCulled=false;x.renderOrder=34;x.visible=false;
 x.setze=(s,gr=1)=>{x.visible=s>.01;const w=1+.05*Math.sin(W.t*9.3+x.userData.fl.w*9)+.04*Math.sin(W.t*15.1);x.userData.fl.set(h*gr*w*(.35+.65*Math.min(1,s)),b*gr*(.6+.4*Math.min(1,s)),Math.min(1,s),x.userData.fl.w)};return x;
}
// ---------- Gasblasen in einer Fluessigkeit: kleine silbrige Kugeln (von der Fluessigkeit gebrochen gezeichnet) ----------
let blasenM=null;export class Blasen{
 constructor(n){blasenM||=new T.MeshStandardNodeMaterial({metalness:1,roughness:.16,color:0xe8f4ff});this.n=n;const r=zufall(41);this.r=[...Array(n)].map(()=>[r(),r(),r(),r()]);this.m=new T.InstancedMesh(new T.SphereGeometry(1,10,8),blasenM,n);this.m.frustumCulled=false;this.m.visible=false}
 setze(f){let n=0;for(let i=0;i<this.n;i++){const q=f(i,this.r[i]);if(!q)continue;_m.compose(_p.set(q[0],q[1],q[2]),_q.identity(),_s.set(q[3],q[3]*.86,q[3]));this.m.setMatrixAt(n++,_m)}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true}
}
// ---------- Leuchtpunkte: Funken, Lichtschein um Lampe und Glut ----------
let glimmM=null;export class Glimmer{
 constructor(n){this.n=n;this.o=new Float32Array(n*4);this.f=new Float32Array(n*4);const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));this.oA=new T.InstancedBufferAttribute(this.o,4);this.fA=new T.InstancedBufferAttribute(this.f,4);g.setAttribute('ort',this.oA);g.setAttribute('schein',this.fA);const o=attribute('ort','vec4'),c=varying(attribute('schein','vec4'),'vSchein'),neu=!glimmM,m=glimmM||=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending});
  if(neu){m.vertexNode=Fn(()=>{const q=cameraViewMatrix.mul(vec4(o.xyz,1)).toVar();q.xy.addAssign(attribute('position','vec3').xy.mul(o.w));return cameraProjectionMatrix.mul(q)})();m.colorNode=Fn(()=>{const d=length(uv().sub(.5)).mul(2).toVar();const f=c.rgb.mul(mix(exp(d.mul(d).mul(-16)),pow(smoothstep(1,0,d),3).mul(.8),c.a));return select(c.a.lessThan(.5),funkeln(f),vec4(f,1))})()}      // a = 0: scharfer Funke, 1: weicher Schein
  this.m=new T.Mesh(g,m);this.m.frustumCulled=false;this.m.renderOrder=35;this.m.visible=false;const r=zufall(13);this.r=[...Array(n)].map(()=>[r(),r(),r(),r()])}
 setze(f){let n=0;for(let i=0;i<this.n;i++){const q=f(i,this.r[i]);if(!q)continue;this.o.set(q[0].toArray(),n*4);this.o[n*4+3]=q[1];this.f.set([...q[2],q[3]||0],n*4);n++}this.m.geometry.instanceCount=n;this.m.visible=n>0;this.oA.needsUpdate=this.fA.needsUpdate=true}
}
// ---------- Stahlwolle: viele duenne gekraeuselte Draehte; rost 0…1 ----------
let wolleM=null;export function stahlwolle(n=250,gr=[.041,.025,.036]){
 const r=zufall(23),P=[],N=[],Z=[],I=[],v=V(0,0,0),d=V(0,0,0),ax=V(0,0,0),a=V(0,0,0),b=V(0,0,0);
 for(let i=0;i<n;i++){const u=r()*PI*2,w=Math.acos(2*r()-1),q=Math.cbrt(.15+.85*r());v.set(Math.sin(w)*Math.cos(u)*gr[0]*q,Math.cos(w)*gr[1]*q,Math.sin(w)*Math.sin(u)*gr[2]*q);d.set(r()-.5,(r()-.5)*.6,r()-.5).normalize();ax.set(r()-.5,r()-.5,r()-.5).normalize();const dreh=.10+.24*r(),dk=.00036+.00034*r()*r(),zu=r(),o=P.length/3,L_=30;
  for(let k=0;k<=L_;k++){a.set(0,1,0).cross(d);if(a.lengthSq()<1e-4)a.set(1,0,0);a.normalize();b.crossVectors(d,a);for(let j=0;j<3;j++){const c=Math.cos(j*2.094),s=Math.sin(j*2.094),x=a.x*c+b.x*s,y=a.y*c+b.y*s,z=a.z*c+b.z*s;P.push(v.x+x*dk,v.y+y*dk,v.z+z*dk);N.push(x,y,z);Z.push(zu*.55+.45*r())}
   if(k<L_)for(let j=0;j<3;j++){const e=o+k*3+j,f=o+k*3+(j+1)%3;I.push(e,e+3,f,f,e+3,f+3)}
   v.addScaledVector(d,.0036);d.applyAxisAngle(ax,dreh);const l=(v.x/gr[0])**2+(v.y/gr[1])**2+(v.z/gr[2])**2;if(l>1)d.addScaledVector(v,-14*(l-.9)).normalize();ax.x+=(r()-.5)*.5;ax.y+=(r()-.5)*.5;ax.normalize()}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('zeit',new T.Float32BufferAttribute(Z,1));g.setIndex(I);
 if(!wolleM){const m=wolleM=new T.MeshStandardNodeMaterial(),ro=objekt(0,'rost'),z=varying(attribute('zeit','float'),'vZeit'),q=smoothstep(z.mul(.8),z.mul(.8).add(.28),ro.mul(1.15)),f=S.r.sample(positionLocal.xz.mul(23).add(positionLocal.y.mul(17)));m.colorNode=mix(vec3(.46,.51,.58),mix(vec3(.27,.075,.017),vec3(.13,.034,.012),f.r),q);m.metalnessNode=float(1).sub(q);m.roughnessNode=mix(float(.34),float(.95),q)}
 const m=new T.Mesh(g,wolleM);m.userData={rost:0};m.castShadow=m.receiveShadow=true;return m;
}
