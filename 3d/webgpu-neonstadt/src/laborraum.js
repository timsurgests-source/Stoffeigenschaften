// Elementlabor: Glasfliesen, Edelstahl, Leuchtroehren und ein breites Fenster zur grossen Tafel. Eigene Szene mit eingerechnetem Licht (bau/labor.py), dazu Licht durch das Fenster, Tischlampe und Spiegelungen
// Koordinaten: x vom Fenster in den Raum, y hoch, z nach links im Blick; Boden y=0, Tischplatte y=0,90
import * as T from 'three/webgpu';
import {Fn,If,Loop,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,min,dot,smoothstep,clamp,normalize,cameraViewMatrix,cameraPosition,positionWorld,positionView,normalWorldGeometry,struct,step,pow,select,texture,uniform,uniformArray,reflect,length,abs,cubeTexture,exp,sin,fract,floor,hash,sign,screenCoordinate,screenUV,interleavedGradientNoise,mat3,luminance} from 'three/tsl';
import {W,U,lade} from './welt.js';
import {S,nPack,ktxBild,stapel,METER} from './schichten.js';
import {netzLaden,netzSetzen,tangenten} from './netze.js';
import {TZ,tiefeZu} from './tiefe.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),GRAD=Math.PI/180;
export const raum={szene:null,takt:[],an:false,flammen:[],info:null,umgebung:uniform(1)};
// Licht je Tageszeit: Sonnenhoehe, Farben, Raumleuchten, Tischlampe, Faktor fuer den Blick aus dem Fenster, Belichtung, Farbstimmung
export const LICHT={
 nacht:{hoehe:22,sonne:[.62,.22,.42],him:[.62,.34,.80],lampe:.42,tisch:.95,draussen:1.6,strahl:.55,belichtung:1.4,grad:{kontrast:1.06,satt:1.08,warm:[1.01,1,.99],schatten:[.97,.99,1.05]}},
 abend:{hoehe:11,sonne:[1.7,.74,.44],him:[1.5,1.35,2.0],lampe:.40,tisch:.90,draussen:1.0,strahl:1.2,belichtung:1.4,grad:{kontrast:1.07,satt:1.08,warm:[1.01,1,.98],schatten:[.97,1,1.05]}},
 mittag:{hoehe:34,sonne:[8.0,7.6,6.8],him:[4.6,5.2,5.9],lampe:.16,tisch:.40,draussen:1.05,strahl:.35,belichtung:1.3,grad:{kontrast:1.06,satt:1.12,warm:[1.01,1,.99],schatten:[.99,1,1.02]}},
 abendrot:{hoehe:8,sonne:[3.6,1.45,.55],him:[2.2,1.5,1.5],lampe:.36,tisch:.85,draussen:.55,strahl:.7,belichtung:1.4,grad:{kontrast:1.06,satt:1.08,warm:[1.02,1,.97],schatten:[1,.99,1.03]}},
};
const L={him:uniform(new T.Color()),sonne:uniform(new T.Color()),lampe:uniform(new T.Color()),tisch:uniform(new T.Color()),richtung:uniform(V(-1,.2,.3)),strahl:uniform(1),draussen:uniform(1),streu:uniform(new T.Color()),dimm:uniform(1),weich:uniform(0)};raum.L=L;   // streu = Licht, das ein weisses Ding mitten auf dem Tisch zurueckwirft
const ROEHREN=new T.Color(.74,.88,1),LAMPE=new T.Color(1,.93,.84);   // kuehles Licht der Deckenroehren, neutrales Licht ueber dem Tisch
let skala;
// Wuerfelbild des Raums (von der Tischmitte aus): d = Richtung von dort, r = Rauheit
const leer=new T.CubeTexture();leer.isRenderTargetTexture=true;const KT=cubeTexture(leer),kLod=uniform(5);
export const spiegel=(d,r)=>{const q=float(r).clamp(0,1);return KT.sample(d).level(kLod.mul(q).mul(float(2).sub(q))).rgb.mul(L.dimm)};
class Glanz extends T.LightingNode{static get type(){return 'LaborGlanz'}constructor(n){super();this.n=n}setup(b){b.context.radiance.addAssign(this.n)}}
// Strahl im Raum bis zur Wand verfolgen: so sitzen die Spiegelungen an der richtigen Stelle
const MITTE=V(1.6,1.22,0);
export const kasten=(P,R)=>{const r=select(abs(R).lessThan(1e-4),vec3(1e-4),R),i=vec3(1).div(r),a=vec3(-.32,0,-3.1).sub(P).mul(i),b=vec3(7.0,3.5,3.1).sub(P).mul(i),t=max(a,b);return P.add(R.mul(min(t.x,min(t.y,t.z)))).sub(vec3(MITTE))};
const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',me:'float',li:'vec3',sp:'vec3'},'Labor');
function wandMaterial(A_,N_,tafelT){
 const m=new T.MeshStandardNodeMaterial(),P=positionWorld,vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(attribute('info','vec4'),'vInfo'),sk=skala;
 const meter=uniformArray([...METER,1,1,1,1],'float');
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),art=vI.y.mul(255).add(.5).floor().toInt().toVar(),t=tangenten(q),me=float(0).toVar(),c=vT.rgb.mul(2).toVar(),r=float(.85).toVar(),n=t.N.toVar(),em=vec3(0).toVar();
  // glasierte Fliesen: Fugen, gewoelbte Kanten und je Fliese etwas andere Neigung und Farbe
  const fliese=(q,gr,ver,fuge,rund,wellen)=>{const r=q.div(gr).toVar();r.x.addAssign(fract(floor(r.y).mul(.5)).mul(2*ver));const z=floor(r).toVar(),l=fract(r).sub(.5).toVar(),e=vec2(gr).mul(.5).sub(abs(l).mul(gr)).toVar(),px=max(length(t.dx),length(t.dy)).mul(.7).toVar(),m=min(e.x,e.y),fg=smoothstep(float(fuge).add(px),float(fuge).sub(px).max(0),m).toVar(),h=hash(z.dot(vec2(1,57)).add(311)).toVar(),h2=fract(h.mul(37.7)).toVar(),k=smoothstep(rund,fuge,e).mul(sign(l)).mul(smoothstep(rund*1.6,rund*.4,px));
   const w=S.r.sample(q.mul(1.9).add(vec2(h,h2))).rg.sub(.5).mul(wellen);return{fg,h,h2,z,l,n:normalize(vec3(k.x.mul(.55).add(h.sub(.5).mul(.05)).add(w.x),k.y.mul(-.55).add(h2.sub(.5).mul(.05)).add(w.y),1))}};
  const V_=normalize(P.sub(cameraPosition)).toVar(),f=S.r.sample(P.xz.mul(.37).add(P.y.mul(.21))).toVar();
  If(art.greaterThanEqual(64),()=>{me.assign(select(art.greaterThanEqual(128),art.sub(128),art.sub(64)).toFloat().div(63))});
  If(art.equal(0).or(art.greaterThanEqual(64).and(art.lessThan(128))),()=>{
   const s=float(1).div(meter.element(i)).toVar(),u=q.mul(s).toVar(),gx=t.dx.mul(s).toVar(),gy=t.dy.mul(s).toVar(),a=vec4(0).toVar(),nn=vec3(0,0,1).toVar();
   If(i.lessThan(24),()=>{a.assign(S.a.sample(u).depth(i).grad(gx,gy));nn.assign(nPack(S.n.sample(u).depth(i).grad(gx,gy),1.1))}).Else(()=>{a.assign(A_.sample(u).depth(i.sub(24)).grad(gx,gy));nn.assign(nPack(N_.sample(u).depth(i.sub(24)).grad(gx,gy),1.1))});
   c.mulAssign(a.rgb);r.assign(a.a);n.assign(t.neu(nn));})
  .ElseIf(art.equal(1),()=>{r.assign(.13);c.mulAssign(.8)})
  .ElseIf(art.equal(5),()=>{r.assign(mix(.34,.62,f.g));c.mulAssign(mix(.86,1.03,f.r.mul(.5).add(f.b.mul(.5))))})
  .ElseIf(art.equal(3),()=>{em.assign(c.mul(L.tisch).mul(6).mul(L.dimm));r.assign(.3)})
  .ElseIf(art.equal(4),()=>{const k=tafelT.sample(q).grad(t.dx,t.dy).toVar();em.assign(k.rgb.mul(k.a).mul(1.15).mul(L.dimm));r.assign(mix(.05,.16,f.g))})   // schwarzes Glas, mit Leuchtstift beschrieben
  .ElseIf(art.equal(6),()=>{const k=fliese(q,vec2(.20,.10),.5,.0016,.007,.10);c.assign(mix(c.mul(mix(.72,1.35,k.h)).mul(mix(.85,1.1,f.g)),vec3(.12,.155,.165).mul(mix(.6,1.1,f.r)),k.fg));r.assign(mix(mix(.10,.24,k.h2),.9,k.fg));n.assign(t.neu(k.n))})
  .ElseIf(art.equal(7),()=>{const k=fliese(q,vec2(.60),0,.0016,.004,.012),d=S.r.sample(P.xz.mul(.9)).toVar();c.assign(mix(c.mul(mix(.86,1.10,k.h)).mul(mix(.86,1.06,d.r)),vec3(.030,.036,.044),k.fg));r.assign(mix(mix(.11,.30,d.g),.9,k.fg));n.assign(t.neu(k.n))})   // grosse, glatte Bodenplatten
  .ElseIf(art.equal(8),()=>{const g=P.xz.add(P.y.mul(.7)),a=S.r.sample(g.mul(3.1)).toVar(),b=S.r.sample(g.mul(29)).toVar();c.mulAssign(mix(.93,1.05,a.r).mul(mix(1,.76,smoothstep(.70,.82,b.b))).mul(mix(1,1.22,smoothstep(.72,.84,b.a))));r.assign(mix(.24,.40,a.g))})   // Keramikplatte mit feinen Punkten
  .ElseIf(art.equal(9),()=>{const v=abs(dot(t.N,V_)).toVar();em.assign(c.mul(mix(.9,3.4,pow(v,1.6))).add(vec3(.5).mul(smoothstep(.80,1,v)).mul(luminance(c))).mul(L.dimm));c.assign(vec3(.03));r.assign(.10)})   // Leuchtroehre
  .ElseIf(art.equal(10),()=>{const v=abs(dot(t.N,V_)).toVar();em.assign(c.mul(mix(.16,.62,v)).mul(mix(.8,1.15,f.r)).mul(L.dimm));c.mulAssign(.10);r.assign(.05)})   // leuchtende Loesung im Glas
  .ElseIf(art.greaterThanEqual(128),()=>{r.assign(mix(.20,.42,f.b))});
  r.assign(mix(r,r.mul(.72),me));
  // eingerechnetes Licht, mit der Richtung zum Fenster und zur Tischlampe auf die feine Oberflaeche uebertragen
  const lf=normalize(vec3(-.25,1.95,clamp(P.z,-2.4,2.4)).sub(P)).toVar(),ll=normalize(vec3(P.x.mul(.6).add(1.2),3.3,P.z.mul(.55)).sub(P)).toVar(),fein=l=>clamp(dot(n,l).add(.42).div(max(dot(t.N,l).add(.42),.22)),.35,1.8);
  const hi=vT.a.mul(vT.a).mul(sk.x).mul(fein(lf)),so=vI.w.mul(vI.w).mul(sk.y),la=vI.z.mul(vI.z).mul(sk.z).mul(fein(ll)),li=L.him.mul(hi).add(L.sonne.mul(so)).add(L.lampe.mul(la)).mul(L.dimm).toVar();
  // Spiegelung aus dem Wuerfelbild vom Tisch aus, in dunklen Ecken schwaecher
  const R=reflect(V_,n).toVar(),hell=luminance(li).div(L.dimm.max(.01)).div(luminance(L.him).mul(.09).add(luminance(L.lampe).mul(.24)).add(.001));
  const sp=spiegel(kasten(P,normalize(mix(R,n,pow(r,4)))),r).mul(clamp(hell,.12,1.15)).toVar();
  return Erg(max(c,0),clamp(r,.06,1),n,em,me,li.mul(Math.PI),sp);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.metalnessNode=e.get('me');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.lightMapNode=e.get('li');m.setupEnvironment=()=>new Glanz(e.get('sp'));return m;
}
// ---------- Fensterform: 1 innen, 0 aussen, weicher Rand w. p = (z,y) in der Fensterebene ----------
export const fensterMaske=(z,y,w)=>{const [b,u,o,r,k,...sp]=raum.info.fenster,q=vec2(abs(z),abs(y.sub((u+o)/2))).sub(vec2(b-r,(o-u)/2-r)),d=length(max(q,0)).sub(r-.055),st=x=>smoothstep(w.negate(),w,abs(x).sub(.021)).mul(.9).add(.1);let s=smoothstep(w,w.negate(),d).mul(st(y.sub(k)));for(const m of sp)s=s.mul(st(z.sub(m)));return s};
// ---------- Aufbau ----------
let bau=null;export const raumBau=()=>bau||=bauen().catch(e=>{bau=null;throw e});
async function bauen(){
 const nr=i=>String(i).padStart(2,'0'),alle=e=>Promise.all([0,1].map(i=>ktxBild(`labor/${nr(i)}_${e}.ktx2`,.3)));
 const [N,inf,a,n]=await Promise.all([netzLaden('labor.netz',1),lade('labor.json','json'),alle('a'),alle('n')]);raum.info=inf;skala=vec3(...inf.skala);
 const s=raum.szene=new T.Scene();s.name='Elementlabor';s.background=new T.Color(0);
 raum.kreide=kreideTafel();const mat=wandMaterial(texture(stapel(a,T.SRGBColorSpace)),texture(stapel(n,T.NoColorSpace)),texture(raum.kreide.t));
 const m=netzSetzen(new T.Mesh(N.raum,mat));m.castShadow=m.receiveShadow=true;m.matrixAutoUpdate=false;m.name='Laborraum';s.add(m);raum.netz=m;raum.tischLicht=tischLicht(m,inf.skala);
 // Direktes Licht durch das Fenster, Tischlampe, drei Lichter fuer Flammen und Roehren im Versuch
 const so=raum.sonne=new T.DirectionalLight(0xffffff,1);so.castShadow=true;so.shadow.mapSize.setScalar(2048);so.shadow.radius=7;so.shadow.normalBias=.012;so.shadow.bias=-.0004;Object.assign(so.shadow.camera,{left:-3.4,right:3.4,top:3.0,bottom:-2.6,near:.5,far:14});so.target.position.set(1.9,1.2,0);s.add(so,so.target);
 const sp=raum.lampe=new T.SpotLight(LAMPE,1,4.4,58*GRAD,.8,2);sp.position.set(1.6,2.20,0);sp.target.position.set(1.6,0,0);sp.castShadow=true;sp.shadow.mapSize.setScalar(1024);sp.shadow.radius=3;sp.shadow.normalBias=.008;sp.shadow.camera.near=.12;sp.shadow.camera.far=3;s.add(sp,sp.target);
 raum.flammen=[0,1,2].map(i=>{const l=new T.PointLight(new T.Color(1,.62,.30),0,2.4,2);l.position.set(1.6,1.1,(1-i)*.2);s.add(l);return l});
 so.shadow.autoUpdate=sp.shadow.autoUpdate=false;let k=0;raum.takt.push(()=>{if(k++%W.schattenTakt===0)so.shadow.needsUpdate=sp.shadow.needsUpdate=true});
 // Blick aus dem Fenster: ein Bild vom Platz mit der grossen Tafel, nach Blickrichtung abgetastet (Abstand etwa 35 m)
 const F=raum.foto={t:new T.RenderTarget(1280,800,{type:T.HalfFloatType,depthBuffer:false}),ort:V(0,0,0),M:uniform(new T.Matrix4()),bild:null};F.t.texture.name='Fensterblick';const fT=F.bild=texture(F.t.texture);
 const fm=new T.MeshBasicNodeMaterial({fog:false});fm.colorNode=Fn(()=>{const d=normalize(positionWorld.sub(cameraPosition)),Q=cameraPosition.add(d.mul(35)).sub(vec3(0,1.7,0)),p=F.M.mul(vec4(Q,1)).toVar(),u=p.xy.div(p.w).mul(vec2(.5,-.5)).add(.5).toVar(),r=L.weich.mul(.016).toVar(),s=vec4(0).toVar(),dr=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(7.13)).mul(217))).mul(6.283);   // waehrend eines Versuchs unscharf wie auf einem Foto
  Loop(14,({i})=>{const f=float(i).add(.5),w=f.mul(2.39996).add(dr),b=fT.sample(u.add(vec2(w.cos().mul(.62),w.sin()).mul(f.div(14).sqrt().mul(r))).clamp(.002,.998)).level(0).rgb.toVar(),g=luminance(b).min(5).mul(.5).add(1);s.addAssign(vec4(b,1).mul(g))});return vec4(s.rgb.div(s.a).mul(L.draussen),1)})();
 const f=new T.Mesh(new T.PlaneGeometry(18,11),fm);f.rotation.y=Math.PI/2;f.position.set(-1.3,2.1,0);f.name='Platzblick';f.layers.enable(0);s.add(f);raum.fern=f;
 // Fensterscheibe: spiegelt den Raum schwach
 const gm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending});gm.colorNode=Fn(()=>{const d=normalize(positionWorld.sub(cameraPosition)),c=d.x.negate().clamp(0,1);return vec4(spiegel(kasten(positionWorld,vec3(d.x.negate(),d.y,d.z)),.03).min(4).mul(float(.05).add(pow(float(1).sub(c),5).mul(.75))),1)})();
 const gs=new T.Mesh(new T.PlaneGeometry(5.2,2.1),gm);gs.rotation.y=Math.PI/2;gs.position.set(-.155,2.01,0);gs.renderOrder=20;gs.name='Scheibe';s.add(gs);raum.scheibe=gs;
 leuchtbild(s,'pse',1408,832,periodensystem,1.25);leuchtbild(s,'schirm',512,412,messbild,1.5);
 // Lichtstrahlen in der Luft: entlang des Blicks zurueck zum Fenster verfolgt
 const lm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,depthTest:false,fog:false,blending:T.AdditiveBlending,side:T.BackSide});
 lm.colorNode=Fn(()=>{const V_=positionWorld.sub(cameraPosition).toVar(),weit=length(V_).toVar(),d=V_.div(weit).toVar(),z=tiefeZu(TZ.sample(screenUV).level(0).r).negate().mul(weit).div(positionView.z.negate()).toVar(),l=min(weit,z).toVar(),sd=L.richtung,j=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(3.77)).mul(131))),sum=float(0).toVar();
  Loop(14,({i})=>{const p=cameraPosition.add(d.mul(l.mul(float(i).add(j).div(14)))).toVar(),w=p.x.add(.25).div(sd.x.negate()).max(0).toVar(),y=p.y.add(sd.y.mul(w)),zz=p.z.add(sd.z.mul(w)),st=S.r.sample(vec2(p.x.add(U.zeit.mul(.011)),p.y.add(p.z)).mul(.42)).r.mul(.9).add(.55);sum.addAssign(fensterMaske(zz,y,w.mul(.012).add(.012)).mul(st).mul(exp(w.mul(-.16))))});
  const ph=pow(max(dot(d,sd),0),5).mul(1.6).add(.42);return vec4(L.sonne.mul(sum.div(14)).mul(l).mul(ph).mul(L.strahl).mul(.0062*64),1/64)})();lm.ohneBewegung=true;
 const lb=new T.Mesh(new T.BoxGeometry(7.0,3.9,6.2),lm);lb.position.set(3.5,1.95,0);lb.renderOrder=40;lb.name='Lichtstrahlen';s.add(lb);raum.strahlen=lb;
 staub(s);return raum;
}
// eingerechnetes Licht mitten auf der Tischplatte: Himmel, zurueckgeworfene Sonne, Lampen
function tischLicht(m,k){const {position:p,ton:t,info:i}=m.geometry.attributes,s=[0,0,0],v=V(0,0,0);m.updateMatrixWorld();let n=0;for(let j=0;j<p.count;j++){v.fromBufferAttribute(p,j).applyMatrix4(m.matrixWorld);if(Math.abs(v.y-.90)<.006&&Math.abs(v.x-1.6)<.45&&Math.abs(v.z)<.7){s[0]+=t.getW(j)**2*k[0];s[1]+=i.getW(j)**2*k[1];s[2]+=i.getZ(j)**2*k[2];n++}}return s.map(q=>q/(n||1))}
// Staubkoernchen, die nur im Sonnenlicht aufleuchten
function staub(s){
 const n=170,p=new Float32Array(n*4);for(let i=0;i<n;i++)p.set([Math.random()*4.4,.5+Math.random()*2.6,(Math.random()-.5)*5.6,Math.random()],i*4);
 const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));g.setAttribute('ort',new T.InstancedBufferAttribute(p,4));g.instanceCount=n;const o=attribute('ort','vec4'),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending});
 const P=vec3(o.x.add(sin(U.zeit.mul(.13).add(o.w.mul(40))).mul(.22)),o.y.add(sin(U.zeit.mul(.09).add(o.w.mul(71))).mul(.18)),o.z.add(sin(U.zeit.mul(.11).add(o.w.mul(23))).mul(.22)));
 const w=P.x.add(.25).div(L.richtung.x.negate()),hell=varying(fensterMaske(P.z.add(L.richtung.z.mul(w)),P.y.add(L.richtung.y.mul(w)),float(.05)),'vStaub');
 m.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(P,1)).toVar();c.xy.addAssign(attribute('position','vec3').xy.mul(o.w.mul(.0026).add(.0022)));return T.TSL.cameraProjectionMatrix.mul(c)})();
 m.colorNode=Fn(()=>{const d=length(uv().sub(.5)).mul(2);return vec4(L.sonne.mul(smoothstep(1,.1,d)).mul(hell).mul(.10),1)})();const x=new T.Mesh(g,m);x.frustumCulled=false;x.renderOrder=41;x.name='Staub';s.add(x);
}
// ---------- Leuchtende Bilder: Periodensystem an der Wand, Bildschirm auf dem Tisch ----------
function leuchtbild(s,name,b,h,male,st){
 const c=document.createElement('canvas');c.width=b;c.height=h;male(c.getContext('2d'),b,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;const m=new T.MeshBasicNodeMaterial({fog:false}),q=raum.info[name],p=q.length===5?[[q[0],q[2],q[4]],[q[1],q[2],q[4]],[q[1],q[3],q[4]],[q[0],q[3],q[4]]]:q;   // Rechteck an der Nordwand oder vier Ecken
 m.colorNode=texture(t).rgb.mul(st).mul(L.dimm);const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p.flat(),3));g.setAttribute('normal',new T.Float32BufferAttribute([0,0,1,0,0,1,0,0,1,0,0,1],3));g.setAttribute('uv',new T.Float32BufferAttribute([0,0,1,0,1,1,0,1],2));g.setIndex([0,1,2,0,2,3]);const x=new T.Mesh(g,m);x.name=name;s.add(x);
}
const SYMBOLE='H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og'.split(' ');
function periodensystem(x,b,h){
 x.fillStyle='#050b18';x.fillRect(0,0,b,h);const z=b/18.9,F=(g,f)=>{x.font=`${g?'700 ':'500 '}${f}px "Segoe UI",system-ui,sans-serif`};x.textAlign='center';F(1,40);x.fillStyle='#cfeaff';x.fillText('Periodensystem der Elemente',b*.44,66);
 SYMBOLE.forEach((s,i)=>{const n=i+1;let r,g;if(n>=57&&n<=71){r=8.35;g=n-57+3}else if(n>=89&&n<=103){r=9.33;g=n-89+3}else{const k=[0,2,10,18,36,54,86,118];let p=1;while(n>k[p])p++;r=p;const q=n-k[p-1],l=k[p]-k[p-1];g=p===1?(n===1?1:18):q<=2?q:18-(l-q)}
  const alk=g===1&&n>1&&r<8,hal=g===17&&r<8,ede=g===18&&r<8,f=alk?'#ff6a3a':hal?'#a8dc3c':ede?'#b48cff':g===2&&r<8?'#7a5a30':n===1?'#6f9fc0':r>7?'#2b4a58':g<13?'#28486c':'#2e5a5e',X=z*(g-.05),Y=h*.12+(r-1)*z*.98;x.fillStyle=f;x.beginPath();x.roundRect(X-z*.46,Y,z*.92,z*.90,7);x.fill();x.fillStyle=alk||hal||ede?'#0a0e18':'#d8e8f2';F(1,z*.42);x.fillText(s,X,Y+z*.66);F(0,z*.19);x.fillText(n,X-z*.27,Y+z*.24)});
 F(1,30);x.textAlign='left';[['#ff6a3a','Alkalimetalle'],['#a8dc3c','Halogene'],['#b48cff','Edelgase']].forEach(([f,t],i)=>{const X=b*.18+[0,.20,.35][i]*b,Y=h*.215;x.fillStyle=f;x.beginPath();x.roundRect(X,Y-22,26,26,5);x.fill();x.fillText(t,X+36,Y)});
}
function messbild(x,b,h){                                             // Linienspektren der drei Edelgase
 x.fillStyle='#06101c';x.fillRect(0,0,b,h);x.fillStyle='#9fe3ff';x.font='700 30px "Segoe UI",system-ui,sans-serif';x.fillText('Spektrometer',22,44);
 [['He',[[447,'#4a5cff'],[502,'#20e0b0'],[588,'#ffd030'],[668,'#ff3020']]],['Ne',[[540,'#7cff30'],[585,'#ffd830'],[603,'#ffa020'],[616,'#ff7a20'],[633,'#ff5020'],[640,'#ff4020'],[650,'#ff3020'],[667,'#f02818']]],['Ar',[[415,'#6a3cff'],[420,'#6a40ff'],[434,'#5a50ff'],[451,'#4a60ff'],[549,'#90ff30'],[603,'#ffa020'],[642,'#ff4020'],[696,'#c01810']]]].forEach(([n,l],i)=>{const y=70+i*112;x.fillStyle='#000';x.fillRect(80,y,b-100,88);x.fillStyle='#e6f4ff';x.fillText(n,22,y+54);for(const [w,f] of l){x.fillStyle=f;x.fillRect(80+(w-400)/310*(b-100),y+2,5,84)}});
}
// ---------- Schreibtafel mit Leuchtstift ----------
function kreideTafel(){
 const c=document.createElement('canvas');c.width=1024;c.height=594;const x=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.NoColorSpace;t.flipY=false;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;
 const male=(kopf,zeilen)=>{x.clearRect(0,0,1024,592);x.fillStyle=x.strokeStyle='#9fe3ff';x.lineCap='round';x.textBaseline='alphabetic';const schrift=(s,g)=>{x.font=`${g?'700 ':''}${s}px "Chalkboard SE","Bradley Hand","Segoe Print","Comic Sans MS",cursive`};x.shadowBlur=14;x.shadowColor='rgba(90,190,255,.9)';
  schrift(56,1);x.fillText(kopf,58,92,900);x.lineWidth=4;x.beginPath();x.moveTo(56,114);x.bezierCurveTo(300,104,520,122,Math.min(960,70+x.measureText(kopf).width),110);x.stroke();schrift(38);zeilen.forEach((z,i)=>{x.fillStyle=z[1]||'#fff';x.fillText(z[0],62,176+i*56,900)});
  t.needsUpdate=true};
 return{t,male};
}
// ---------- Licht nach Tageszeit ----------
export function raumLicht(n){
 const z=raum.z=LICHT[n]||LICHT.abend,h=z.hoehe*GRAD,az=138*GRAD,d=L.richtung.value.set(Math.cos(az)*Math.cos(h),Math.sin(h),Math.sin(az)*Math.cos(h));
 raum.sonne.position.copy(raum.sonne.target.position).addScaledVector(d,7);const s=Math.max(...z.sonne);raum.sonne.color.setRGB(...z.sonne.map(v=>v/s));L.sonne.value.setRGB(...z.sonne);L.him.value.setRGB(...z.him);
 L.lampe.value.copy(ROEHREN).multiplyScalar(z.lampe*2.4);L.tisch.value.copy(LAMPE).multiplyScalar(z.tisch);L.strahl.value=z.strahl;L.draussen.value=z.draussen;
 const [a,b,c]=raum.tischLicht;for(const q of ['r','g','b'])L.streu.value[q]=L.him.value[q]*a+L.sonne.value[q]*(b+.02)+L.lampe.value[q]*c+L.tisch.value[q]*.42;raum.streu0=L.streu.value.clone();raum.s0=s;raumDimmen(1,1);
}
// Licht waehrend eines Versuchs aendern: innen = alles im Raum, tag = Sonne und Blick aus dem Fenster (Zeitraffer beim Rosten)
export function raumDimmen(innen,tag){
 const z=raum.z;L.dimm.value=innen;raum.sonne.intensity=raum.s0*innen*tag;raum.lampe.intensity=4.6*z.tisch*innen;L.strahl.value=z.strahl*innen*tag;L.draussen.value=z.draussen*Math.max(.10,innen)*tag;L.streu.value.copy(raum.streu0).multiplyScalar(innen);raum.szene.environmentIntensity=innen;
}
// Wuerfelbild vom Tisch aus: Spiegelungen fuer Glas, Metall und Tischplatte
let pm=null,rt=null;
export function raumSpiegel(weg=[]){
 if(!rt){pm=new T.PMREMGenerator(W.R);const l=new T.Scene();l.background=new T.Color(.03,.024,.018);rt=pm.fromScene(l,0,.05,1,{size:256});KT.value=rt.texture;kLod.value=rt.texture.mipmaps.length-1}
 const v=[raum.strahlen,...weg].map(o=>[o,o.visible]);v.forEach(([o])=>{o.visible=false});raum.sonne.shadow.needsUpdate=raum.lampe.shadow.needsUpdate=true;
 pm.fromScene(raum.szene,0,.05,30,{size:256,position:MITTE,renderTarget:rt});v.forEach(([o,s])=>{o.visible=s});raum.szene.environment=rt.texture;
}
export {L as raumFarben};
