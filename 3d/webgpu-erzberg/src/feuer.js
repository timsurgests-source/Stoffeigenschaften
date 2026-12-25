// Brennlabor: Flammen, Lichtschein, Glut und Funken.
// Eine Flamme ist ein leuchtender Rauminhalt: In einem Kasten um sie herum wird der Blick in kleinen Schritten verfolgt. Farbe und Helligkeit haengen von der Hoehe und vom Abstand zur Mitte ab
import * as T from 'three/webgpu';
import {Fn,Loop,vec2,vec3,vec4,float,attribute,varying,uv,mix,max,min,smoothstep,clamp,normalize,cameraViewMatrix,cameraProjectionMatrix,cameraPosition,positionWorld,positionLocal,positionView,normalWorldGeometry,faceDirection,pow,select,uniform,length,abs,exp,fract,step,screenUV,screenCoordinate,interleavedGradientNoise} from 'three/tsl';
import {W,U,zufall,funkeln,schein} from './welt.js';
import {S} from './schichten.js';
import {TZ,tiefeZu} from './wasser.js';
export const objekt=(v,k)=>uniform(v).onObjectUpdate(({object})=>object.userData[k]);
const v4=(...a)=>new T.Vector4(...a),_v=new T.Vector3();
// form: Unruhe, Feinheit, Tempo | innen/aussen: Farbe + Helligkeit bzw. Kugelform (0 Tropfen, 1 Ball) | fuss: Blau am Fuss, dunkler Kern, Deckkraft (Russ), Breite am Fuss
const ARTEN={
 kerze:{form:[.10,2.2,.55],innen:[1,.68,.25,10],aussen:[1,.34,.045,0],fuss:[.70,.80,.55,.25]},
 holz:{form:[.80,2.6,.85],innen:[1,.50,.11,4.4],aussen:[1,.20,.018,0],fuss:[.25,.35,.60,.75]},
 span:{form:[.42,3.4,1.25],innen:[1,.80,.42,12],aussen:[1,.42,.08,0],fuss:[.25,.35,.45,.7]},
 zink:{form:[.70,3.6,.95],innen:[.74,1,.84,10],aussen:[.24,.80,.62,0],fuss:[.15,.05,.40,.85]},
 thermit:{form:[.95,2.2,1.9],innen:[1,.76,.36,15],aussen:[1,.40,.07,.10],fuss:[0,0,.55,1]},
 schwefel:{form:[.50,3.4,.42],innen:[.07,.15,1.0,1.7],aussen:[.045,.05,.85,0],fuss:[.9,.55,.10,.95]},
 wasserstoff:{form:[.10,2.0,1.6],innen:[.42,.42,.62,.42],aussen:[.30,.36,.70,0],fuss:[.30,.30,.0,.35]},
 magnesium:{form:[.55,5.0,1.3],innen:[1,.98,.95,40],aussen:[.86,.92,1,.45],fuss:[0,0,.2,.8]},
 ball:{form:[.95,1.6,.60],innen:[1,.56,.15,4.6],aussen:[1,.20,.015,.85],fuss:[0,0,.75,1]},
};
let flM=null;
function flammenStoff(){
 if(flM)return flM;const m=flM=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,depthTest:false,fog:false,premultipliedAlpha:true,side:T.BackSide});m.ohneBewegung=true;
 const o=objekt(v4(),'ort'),g=objekt(v4(),'mass'),f=objekt(v4(),'form'),a=objekt(v4(),'innen'),b=objekt(v4(),'aussen'),c=objekt(v4(),'fuss');   // ort = Fuss (Welt) + Staerke, mass = Radius, Hoehe, Neigung x/z
 m.outputNode=Fn(()=>{
  const V=positionWorld.sub(cameraPosition).toVar(),weit=length(V).toVar(),d=V.div(weit).toVar(),w=g.x.mul(1.75).add(max(abs(g.z),abs(g.w))),i=vec3(1).div(select(abs(d).lessThan(1e-5),vec3(1e-5),d)),ta=o.xyz.add(vec3(w.negate(),g.y.mul(-.08),w.negate())).sub(cameraPosition).mul(i),tb=o.xyz.add(vec3(w,g.y.mul(1.16),w)).sub(cameraPosition).mul(i),mn=min(ta,tb);
  const t0=max(max(mn.x,mn.y),max(mn.z,0)).toVar(),zS=tiefeZu(TZ.sample(screenUV).level(0).r).negate().mul(weit).div(positionView.z.negate()),l=min(weit,zS).sub(t0).toVar();l.lessThanEqual(0).discard();
  const N=18,dt=l.div(N).toVar(),j=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(3.77)).mul(131))).toVar(),sum=vec3(0).toVar(),al=float(0).toVar(),t=U.zeit.mul(f.z).add(f.w).toVar();
  Loop(N,({i})=>{
   const p=cameraPosition.add(d.mul(t0.add(dt.mul(float(i).add(j))))).sub(o.xyz).toVar(),y0=p.y.div(g.y).toVar(),k=f.y.div(g.y.mul(4)).toVar();
   const n1=S.r.sample(vec2(p.x.add(p.z.mul(.37)).mul(k).add(f.w),p.y.mul(k).mul(.62).sub(t))).level(0).toVar(),n2=S.r.sample(vec2(p.z.sub(p.x.mul(.41)).mul(k).add(f.w.mul(1.7)),p.y.mul(k).mul(.71).sub(t.mul(1.13)))).level(0).toVar();
   const y=y0.div(float(1).sub(f.x.mul(n1.b.mul(.6).add(n2.r.mul(.4))).mul(.52))).toVar(),q=p.xz.sub(g.zw.mul(y0.mul(y0))).add(vec2(n1.r.sub(.5),n2.g.sub(.5)).mul(f.x).mul(g.x).mul(2.3).mul(smoothstep(-.05,.5,y0)));
   const yy=clamp(y.add(c.w.mul(.18)),0,1),pr=mix(yy.sqrt().mul(pow(float(1).sub(yy),.85)).mul(2.42),float(1).sub(y.mul(2).sub(1).pow(2)).max(0).sqrt(),b.w),s=length(q).div(g.x.mul(pr).max(1e-5)).toVar();
   const drin=smoothstep(1,.66,s).mul(step(-.03,y)).mul(step(y,1)).toVar(),kern=smoothstep(.95,.25,s.add(n2.b.sub(.5).mul(f.x).mul(.5))).mul(smoothstep(1.02,.55,y.mul(mix(1,.8,b.w)))).toVar();
   const hell=mix(smoothstep(.03,.36,y).mul(mix(1,.62,y)),mix(.55,1,n1.g),b.w).mul(float(1).sub(c.y.mul(smoothstep(.40,.10,y)).mul(smoothstep(.85,.25,s)))),blau=exp(s.sub(.80).pow(2).mul(-26)).mul(smoothstep(.42,.0,y)).mul(smoothstep(-.06,.02,y)).mul(c.x);
   sum.addAssign(mix(b.xyz,a.xyz,kern).mul(hell).mul(drin).mul(a.w).mul(mix(.55,1.15,kern)).add(vec3(.035,.13,1).mul(blau)).mul(dt));al.addAssign(drin.mul(c.z).mul(hell).mul(dt))});
  const e=float(.5).div(g.x).toVar();return vec4(sum.mul(e).mul(o.w),clamp(al.mul(e).mul(o.w),0,1))})();return m}
const kiste=new T.BoxGeometry(1,1,1);
export class Flamme{
 constructor(art){const a=ARTEN[art],s=Flamme.nr=(Flamme.nr||0)+.217;this.m=new T.Mesh(kiste,flammenStoff());this.m.renderOrder=33;this.m.frustumCulled=false;this.m.visible=false;this.m.userData={ort:v4(),mass:v4(),form:v4(...a.form,s%7),innen:v4(...a.innen),aussen:v4(...a.aussen),fuss:v4(...a.fuss)}}
 // Fuss (x,y,z), Staerke, Hoehe, Radius, Neigung der Spitze nach x und z (Meter, wie im Aufbau: der Tisch steht um 90 Grad gedreht)
 setze(x,y,z,st,h,r,nx=0,nz=0){
  const m=this.m,D=m.userData;m.visible=st>.012&&h>.0015;if(!m.visible)return this;_v.set(x,y,z);m.parent.localToWorld(_v);D.ort.set(_v.x,_v.y,_v.z,st);D.mass.set(r,h,nz,-nx);const w=2*(r*1.75+Math.max(Math.abs(nx),Math.abs(nz)));m.position.set(x,y+.54*h,z);m.scale.set(w,1.24*h,w);return this}
}
// ruhiges Flackern: 1 im Mittel
export const flacker=(s=0,st=1)=>1+st*(.055*Math.sin(W.t*11.3+s*3)+.040*Math.sin(W.t*17.9+s*7)+.030*Math.sin(W.t*5.1+s));
// ---------- Lichtschein: weicher Fleck, der zur Kamera zeigt. Um kleine Flammen ein Hauch, beim Magnesium blendet er ----------
let schM=null;export class Schein{
 constructor(){if(!schM){const m=schM=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,depthTest:false,fog:false,blending:T.AdditiveBlending}),q=objekt(v4(),'schein');
   m.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(positionWorld.mul(0).add(q.xyz),1)).toVar();c.xy.addAssign(attribute('position','vec3').xy.mul(q.w));return cameraProjectionMatrix.mul(c)})();const f=objekt(v4(),'farbe');
   m.colorNode=Fn(()=>{const r=length(uv().sub(.5)).mul(2).toVar(),s=float(1).sub(r).max(0);return schein(f.xyz.mul(s.mul(s).mul(.35).add(exp(r.mul(-7)).mul(s))))})();m.ohneBewegung=true}
  this.m=new T.Mesh(new T.PlaneGeometry(2,2),schM);this.m.frustumCulled=false;this.m.renderOrder=34;this.m.visible=false;this.m.userData={schein:v4(),farbe:v4()}}
 setze(x,y,z,r,f,st){const m=this.m;m.visible=st>.002;if(!m.visible)return;_v.set(x,y,z);m.parent.localToWorld(_v);m.userData.schein.set(_v.x,_v.y,_v.z,r);m.userData.farbe.set(f[0]*st,f[1]*st,f[2]*st,1)}
}
// ---------- Brenngut: jeder Punkt kennt den Zeitpunkt zt, zu dem ihn die Glut erreicht. Davor Farbe c0, danach c1, dazwischen glueht er ----------
// c0.w = Anlauffarben beim Uebergang (blankes Metall) | brenn: Fortschritt, Breite der Glutzone, Helligkeit, Koernung | wegab: ab wann (nach der Glut) der Stoff verschwindet, 0 = nie | rm: Rauheit und Metall vorher, nachher
let brM=null;export function brennStoff(){
 if(brM)return brM;const m=brM=new T.MeshStandardNodeMaterial({side:T.DoubleSide}),b=objekt(v4(),'brenn'),c0=objekt(v4(),'c0'),c1=objekt(v4(),'c1'),rm=objekt(v4(),'rm'),gl=objekt(v4(),'glut'),zt=varying(attribute('zt','float'),'vZt'),lok=varying(positionLocal,'vBrLok');
 const n=S.r.sample(lok.xy.add(lok.z.mul(.7)).mul(b.w)).toVar(),n2=S.r.sample(lok.zy.add(lok.x.mul(.6)).mul(b.w.mul(2.7))).toVar(),q=b.x.sub(zt).add(n.r.sub(.5).mul(b.y).mul(1.2)).div(b.y).toVar(),aus=smoothstep(-.5,.35,q).toVar();
 m.colorNode=Fn(()=>{const w=c1.w;q.sub(w).mul(step(.001,w)).greaterThan(n2.g.mul(1.2)).discard();const f=mix(c0.xyz.mul(mix(.72,1.18,n.g)),c1.xyz.mul(mix(.55,1.35,n2.r)),aus).toVar(),anl=smoothstep(-.62,-.18,q).mul(smoothstep(.42,.05,q)).mul(c0.w);return mix(f,mix(vec3(.62,.16,.07),mix(vec3(.30,.07,.26),vec3(.09,.13,.34),smoothstep(-.12,.14,q)),smoothstep(-.42,-.12,q)),anl)})();
 m.roughnessNode=mix(rm.x,rm.z,aus).clamp(.05,1);m.metalnessNode=mix(rm.y,rm.w,aus);
 // Glut: am heissesten an der Front, dahinter kuehlt sie ab; feine dunkle Flecken aus Asche
 m.emissiveNode=Fn(()=>{const h=smoothstep(-.35,.1,q).mul(exp(q.max(0).mul(gl.w.negate()))).mul(mix(.35,1.25,n2.g)).toVar();return mix(vec3(.75,.045,.004),gl.xyz,smoothstep(.15,.85,h)).mul(h).mul(b.z)})();return m}
export class Brenngut{
 constructor(geo,{c0,c1,rm=[.8,0,.95,0],glut=[1,.42,.08],nach=1.1,koern=9,weg=0,band=.10,anlauf=0}){this.band=band;this.koern=koern;this.m=new T.Mesh(geo,brennStoff());this.m.castShadow=this.m.receiveShadow=true;this.m.userData={brenn:v4(-9,band,0,koern),c0:v4(...c0,anlauf),c1:v4(...c1,weg),rm:v4(...rm),glut:v4(...glut,nach)}}
 setze(q,hell=1){this.m.userData.brenn.set(q,this.band,hell,this.koern);return this}
}
// zt je Punkt aus einer Funktion der Lage bestimmen
export function mitZeit(g,f){const p=g.attributes.position,z=new Float32Array(p.count);for(let i=0;i<p.count;i++)z[i]=f(p.getX(i),p.getY(i),p.getZ(i),i);g.setAttribute('zt',new T.BufferAttribute(z,1));g.deleteAttribute('uv');return g}
// ---------- Funken und Blaeschen: viele kleine Punkte, die zur Kamera zeigen. f(i,r) liefert [x,y,z,Groesse,Helligkeit] oder null ----------
let fuM=null;export class Glutfunken{
 constructor(n,farbe=[1,.45,.10]){this.n=n;this.o=new Float32Array(n*4);this.a=new Float32Array(n*3);this.farbe=farbe;const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));this.oA=new T.InstancedBufferAttribute(this.o,4);this.aA=new T.InstancedBufferAttribute(this.a,3);g.setAttribute('ort',this.oA);g.setAttribute('fa',this.aA);g.instanceCount=n;
  if(!fuM){const m=fuM=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending}),o=attribute('ort','vec4');m.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(o.xyz,1)).toVar();c.xy.addAssign(attribute('position','vec3').xy.mul(o.w));return cameraProjectionMatrix.mul(c)})();m.colorNode=Fn(()=>{const r=length(uv().sub(.5)).mul(2);return funkeln(varying(attribute('fa','vec3'),'vFu').mul(exp(r.mul(r).mul(-7)).mul(smoothstep(1,.7,r))))})();m.ohneBewegung=true}
  this.m=new T.Mesh(g,fuM);this.m.frustumCulled=false;this.m.renderOrder=35;this.m.visible=false;const r=zufall(41);this.r=[...Array(n)].map(()=>[r(),r(),r(),r()])}
 setze(f,an=true){const m=this.m;m.visible=an;if(!an)return;for(let i=0;i<this.n;i++){const q=f(i,this.r[i]);if(!q){this.o[i*4+3]=0;continue}_v.set(q[0],q[1],q[2]);m.parent.localToWorld(_v);this.o.set([_v.x,_v.y,_v.z,q[3]],i*4);this.a.set(this.farbe.map(c=>c*q[4]),i*3)}this.oA.needsUpdate=this.aA.needsUpdate=true}
}
// Gasblaeschen im Wasser: heller Rand, durchsichtige Mitte
let blM=null;const _m=new T.Matrix4(),_q=new T.Quaternion(),_s=new T.Vector3();export class Blasen{
 constructor(n){if(!blM){const m=blM=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,depthTest:false,fog:false,premultipliedAlpha:true});m.outputNode=Fn(()=>{const N=normalize(normalWorldGeometry),d=normalize(positionWorld.sub(cameraPosition)),c=abs(N.dot(d)),r=pow(float(1).sub(c),1.6).toVar(),l=pow(max(N.y,0),6);return vec4(objekt(v4(),'licht').xyz.mul(r.mul(.9).add(l.mul(.7)).add(.04)),r.mul(.55).add(.05))})()}
  this.m=new T.InstancedMesh(new T.SphereGeometry(1,10,8),blM,n);this.m.frustumCulled=false;this.m.renderOrder=27;this.m.visible=false;this.m.userData={licht:v4(1,1,1,1)};this.n=n;const r=zufall(23);this.r=[...Array(n)].map(()=>[r(),r(),r(),r()])}
 setze(f,licht){let n=0;for(let i=0;i<this.n;i++){const q=f(i,this.r[i]);if(q){_m.compose(_v.set(q[0],q[1],q[2]),_q.identity(),_s.setScalar(q[3]));this.m.setMatrixAt(n++,_m)}}this.m.count=n;this.m.visible=n>0;this.m.instanceMatrix.needsUpdate=true;if(licht)this.m.userData.licht.set(licht.r,licht.g,licht.b,1)}
}
