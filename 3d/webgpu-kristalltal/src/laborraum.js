// Salzlabor: der Raum. Eigene Szene mit eingerechnetem Licht (bau/labor.py), echter Sonne durch die Fenster, Lampe unter der Haube, Flammenlicht und Spiegelungen
// Koordinaten: x vom Fenster in den Raum, y hoch, Boden y=0, Tischplatte y=0,90. In der Stadt schauen die Fenster nach Sueden: x zeigt nach Norden, z nach Osten
import * as T from 'three/webgpu';
import {Fn,If,Loop,vec2,vec3,vec4,float,attribute,varying,uv,mix,max,min,dot,smoothstep,clamp,normalize,cameraViewMatrix,cameraPosition,positionWorld,positionView,struct,pow,select,texture,uniform,uniformArray,reflect,length,abs,cubeTexture,exp,sin,fract,screenCoordinate,screenUV,interleavedGradientNoise,luminance} from 'three/tsl';
import {W,U,lade} from './welt.js';
import {S,nPack,ktxBild,stapel,METER} from './schichten.js';
import {netzLaden,netzSetzen,tangenten} from './netze.js';
import {TZ,tiefeZu} from './wasser.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),GRAD=Math.PI/180;
export const raum={szene:null,takt:[],brenner:null,info:null,hell:1};
// Licht je Tageszeit: Sonnenstand (Himmelsrichtung im Raum = Stadt + 90 Grad), Farben, Lampen, Faktor fuer den Blick aus dem Fenster, Belichtung, Farbstimmung
export const LICHT={
 morgen:{az:146,hoehe:22,sonne:[.9,.80,.80],him:[5.6,6.3,7.7],lampe:.92,draussen:.62,strahl:.5,belichtung:1.4,grad:{kontrast:1.06,satt:1.10,warm:[1.02,1,.98],schatten:[.97,1,1.04]}},   // der Markt liegt noch im Schatten des Berges
 sonnig:{az:146,hoehe:25,sonne:[9.0,7.2,5.2],him:[6.2,6.7,7.8],lampe:.55,draussen:.50,strahl:.8,belichtung:1.4,grad:{kontrast:1.07,satt:1.12,warm:[1.02,1,.98],schatten:[.98,1,1.03]}},   // Morgen, wenn die Geschichte geschafft ist: Sonne auf dem Markt
 mittag:{az:172,hoehe:29,sonne:[8.4,7.9,7.0],him:[7.2,8.1,9.4],lampe:.40,draussen:.50,strahl:.4,belichtung:1.4,grad:{kontrast:1.06,satt:1.12,warm:[1.01,1,.99],schatten:[.98,1,1.03]}},
 abend:{az:215,hoehe:20,sonne:[.55,.28,.24],him:[3.6,2.7,3.3],lampe:1.0,draussen:.55,strahl:.5,belichtung:1.4,grad:{kontrast:1.08,satt:1.10,warm:[1.02,1,.98],schatten:[.97,1,1.04]}},   // Abendrot nur oben am Berg
 nacht:{az:172,hoehe:30,sonne:[.60,.80,1.15],him:[.16,.22,.34],lampe:1.05,draussen:1.8,strahl:1,belichtung:1.4,grad:{kontrast:1.05,satt:1.05,warm:[1.02,1,.97],schatten:[.97,1,1.04]}},
};
const L={him:uniform(new T.Color()),sonne:uniform(new T.Color()),lampe:uniform(new T.Color()),richtung:uniform(V(-1,.2,.3)),strahl:uniform(1),draussen:uniform(1),streu:uniform(new T.Color()),spiegel:uniform(1),glut:uniform(1)};raum.L=L;   // streu = Licht, das ein weisses Ding mitten auf dem Tisch zurueckwirft; spiegel = wie hell die Spiegelbilder sind; glut = Ofenfeuer
const LAMPE=new T.Color(1,.63,.33);
let skala;
// Wuerfelbild des Raums (von der Tischmitte aus): d = Richtung von dort, r = Rauheit
const leer=new T.CubeTexture();leer.isRenderTargetTexture=true;const KT=cubeTexture(leer),kLod=uniform(5);
export const spiegel=(d,r)=>{const q=float(r).clamp(0,1);return KT.sample(d).level(kLod.mul(q).mul(float(2).sub(q))).rgb.mul(L.spiegel)};
class Glanz extends T.LightingNode{static get type(){return 'LaborGlanz'}constructor(n){super();this.n=n}setup(b){b.context.radiance.addAssign(this.n)}}
// Strahl im Raum bis zur Wand verfolgen: so sitzen die Spiegelungen an der richtigen Stelle
const MITTE=V(1.6,1.22,0);
export const kasten=(P,R)=>{const r=select(abs(R).lessThan(1e-4),vec3(1e-4),R),i=vec3(1).div(r),a=vec3(-.34,0,-2.6).sub(P).mul(i),b=vec3(6.4,3.46,2.6).sub(P).mul(i),t=max(a,b);return P.add(R.mul(min(t.x,min(t.y,t.z)))).sub(vec3(MITTE))};
const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',me:'float',li:'vec3',sp:'vec3'},'Labor');
function wandMaterial(A_,N_,tafelT){
 const m=new T.MeshStandardNodeMaterial(),P=positionWorld,vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(attribute('info','vec4'),'vInfo'),sk=skala;
 const meter=uniformArray([...METER.slice(0,24),.62,2,1,1,1,1,1,1,1,1,1,.6,1],'float');
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),art=vI.y.mul(255).add(.5).floor().toInt().toVar(),t=tangenten(q),me=float(0).toVar(),c=vT.rgb.mul(2).toVar(),r=float(.85).toVar(),n=t.N.toVar(),em=vec3(0).toVar();
  const V_=normalize(P.sub(cameraPosition)).toVar(),f=S.r.sample(P.xz.mul(.37).add(P.y.mul(.21))).toVar();
  If(art.greaterThanEqual(64),()=>{me.assign(select(art.greaterThanEqual(128),art.sub(128),art.sub(64)).toFloat().div(63))});
  If(art.equal(0).or(art.greaterThanEqual(64).and(art.lessThan(128))),()=>{
   const s=float(1).div(meter.element(i)).toVar(),u=q.mul(s).toVar(),gx=t.dx.mul(s).toVar(),gy=t.dy.mul(s).toVar(),a=vec4(0).toVar(),nn=vec3(0,0,1).toVar();
   If(i.lessThan(24),()=>{a.assign(S.a.sample(u).depth(i).grad(gx,gy));nn.assign(nPack(S.n.sample(u).depth(i).grad(gx,gy),1.1))}).Else(()=>{a.assign(A_.sample(u).depth(i.sub(24)).grad(gx,gy));nn.assign(nPack(N_.sample(u).depth(i.sub(24)).grad(gx,gy),1.1))});
   c.mulAssign(a.rgb);r.assign(a.a);n.assign(t.neu(nn));
   // Tischplatte: geoelt, mit Wasserraendern und Kratzern
   If(i.equal(24),()=>{const w=S.r.sample(P.xz.mul(1.7)).toVar();r.assign(mix(r.mul(.80),r.mul(1.05),w.g).max(.40));c.assign(mix(vec3(luminance(c)),c,.80).mul(mix(.95,1.25,w.r)))});
   // Putz: leicht fleckig; Dielen: abgelaufen und etwas blank; Kacheln: Glasur glaenzt
   If(i.equal(11),()=>{const g=S.r.sample(vec2(P.x.add(P.z).mul(.19),P.y.mul(.23))).toVar();c.mulAssign(mix(vec3(.86,.85,.83),vec3(1.04),smoothstep(.2,.8,g.r.mul(.6).add(g.g.mul(.4)))))});
   If(i.equal(25),()=>{r.assign(r.mul(mix(.66,1.0,f.g)).max(.30));c.mulAssign(mix(.80,1.08,f.r))});If(i.equal(35),()=>{r.assign(mix(r.mul(.55),r,f.g.mul(.4)).max(.10))})})
  .ElseIf(art.equal(1),()=>{r.assign(.13);c.mulAssign(.8)})
  .ElseIf(art.equal(5),()=>{r.assign(mix(.34,.62,f.g));c.mulAssign(mix(.86,1.03,f.r.mul(.5).add(f.b.mul(.5))))})
  .ElseIf(art.equal(3),()=>{em.assign(c.mul(L.lampe).mul(5.2));r.assign(.3)})
  .ElseIf(art.equal(4),()=>{const k=tafelT.sample(q).grad(t.dx,t.dy).toVar(),w=S.r.sample(q.mul(vec2(1.4,.8))).toVar();c.assign(mix(c.mul(mix(.75,1.6,w.r.mul(w.g).mul(1.6))),vec3(.82,.82,.76).mul(k.rgb.add(.15)),k.a.mul(mix(.55,1,w.b))));r.assign(.86)})
  // Arbeitsplatte aus Stahl: blaugrau, mit Wischspuren, feinen Kratzern und dunklen Stellen vom Loeten; Ofenglut flackert
  .ElseIf(art.equal(6),()=>{const w=S.r.sample(P.xz.mul(.83).add(.31)).toVar(),w2=S.r.sample(vec2(P.x.mul(.61).add(P.z.mul(1.13)),P.z.mul(.67).sub(P.x.mul(1.21)))).toVar(),k=S.r.sample(vec2(P.x.mul(.7).add(P.z.mul(.12)),P.z.mul(9.3))).toVar(),k2=S.r.sample(vec2(P.z.mul(.9).sub(P.x.mul(.4)),P.x.mul(11.7))).toVar();me.assign(.35);c.mulAssign(mix(.62,1.22,w.r.mul(.55).add(w2.g.mul(.45))));c.addAssign(vec3(.030,.031,.034).mul(smoothstep(.72,.95,k.g).mul(smoothstep(.45,.75,w.b)).add(smoothstep(.80,.98,k2.b).mul(smoothstep(.55,.80,w2.b)).mul(.6))));r.assign(mix(.46,.70,w2.r.mul(.6).add(k.r.mul(.4))))})
  .ElseIf(art.equal(7),()=>{const k=S.r.sample(vec2(P.z.mul(1.7).add(P.x),P.y.mul(1.4).add(P.x.mul(1.6)).sub(U.zeit.mul(.10)))).toVar(),k2=S.r.sample(vec2(P.z.mul(4.1).add(U.zeit.mul(.05)),P.y.mul(3.6).add(P.x.mul(4.3)).sub(U.zeit.mul(.31)))).toVar(),g=smoothstep(.25,.85,k.r.mul(.6).add(k2.g.mul(.5)));em.assign(mix(vec3(.35,.030,.004),vec3(5.2,1.9,.36),g).mul(L.glut).mul(1.6).mul(c.r));c.assign(vec3(.01));r.assign(.9)})
  .ElseIf(art.greaterThanEqual(128),()=>{r.assign(mix(.20,.46,f.b.mul(.6).add(f.g.mul(.4))));c.mulAssign(mix(.80,1.06,f.r))});
  r.assign(mix(r,r.mul(.72),me));
  // eingerechnetes Licht, mit der Richtung zum Fenster und zur Tischlampe auf die feine Oberflaeche uebertragen
  const lf=normalize(vec3(-.25,2.05,clamp(P.z,-2,2)).sub(P)).toVar(),ll=normalize(vec3(1.6,1.99,0).sub(P)).toVar(),fein=l=>clamp(dot(n,l).add(.42).div(max(dot(t.N,l).add(.42),.22)),.35,1.8);
  const hi=vT.a.mul(vT.a).mul(sk.x).mul(fein(lf)),so=vI.w.mul(vI.w).mul(sk.y),la=vI.z.mul(vI.z).mul(sk.z).mul(fein(ll)),li=L.him.mul(hi).add(L.sonne.mul(so)).add(L.lampe.mul(la)).toVar();
  // Spiegelung aus dem Wuerfelbild vom Tisch aus, in dunklen Ecken schwaecher
  const R=reflect(V_,n).toVar(),hell=luminance(li).div(luminance(L.him).mul(.045).add(luminance(L.lampe).mul(.12)).add(.0004));
  const sp=spiegel(kasten(P,normalize(mix(R,n,pow(r,4)))),r).mul(clamp(hell,.12,1.15)).toVar();
  return Erg(max(c,0),clamp(r,.06,1),n,em,me,li.mul(Math.PI),sp);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.metalnessNode=e.get('me');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.lightMapNode=e.get('li');m.setupEnvironment=()=>new Glanz(e.get('sp'));return m;
}
// ---------- Fensterform: 1 innen, 0 aussen, weicher Rand w. p = (z,y) in der Fensterebene ----------
export const fensterMaske=(z,y,w)=>{let s=float(0);for(const [m,b] of raum.info.fenster){const d=z.sub(m),{br,fh,st}=raum.info,r=(b*b/4+st*st)/(2*st),my=br+fh-r;
 s=s.add(smoothstep(w,w.negate(),abs(d).sub(b/2-.05)).mul(smoothstep(w.negate(),w,y.sub(br+.05))).mul(smoothstep(w,w.negate(),length(vec2(d,y.sub(my))).sub(r-.05))))}return s};
// Solange man draussen ist, gibt der Raum Oberflaechen und Schattenkarten frei (55 MB). Beim naechsten Betreten entstehen sie von selbst neu
export function raumRuht(){if(raum.szene){for(const t of raum.bilder){t.dispose();t.needsUpdate=true}for(const l of [raum.sonne,raum.lampe])l.shadow.map?.setSize(1,1);raum.foto.t.setSize(1,1)}}
// ---------- Aufbau ----------
let bau=null;export const raumBau=()=>bau||=bauen().catch(e=>{bau=null;throw e});
async function bauen(){
 const nr=i=>String(i).padStart(2,'0'),alle=e=>Promise.all([...Array(13).keys()].map(i=>ktxBild(`labor/${nr(i)}_${e}.ktx2`,.3)));
 const [N,inf,a,n]=await Promise.all([netzLaden('labor.netz',1),lade('labor.json','json'),alle('a'),alle('n')]);raum.info=inf;skala=vec3(...inf.skala);
 const s=raum.szene=new T.Scene();s.name='Salzlabor';s.background=new T.Color(0);
 raum.kreide=kreideTafel();const b=raum.bilder=[stapel(a,T.SRGBColorSpace),stapel(n,T.NoColorSpace)],mat=wandMaterial(texture(b[0]),texture(b[1]),texture(raum.kreide.t));
 const m=netzSetzen(new T.Mesh(N.raum,mat));m.castShadow=m.receiveShadow=true;m.matrixAutoUpdate=false;m.name='Laborraum';s.add(m);raum.netz=m;raum.tischLicht=tischLicht(m,inf.skala);
 // Sonne durch die Fenster, Tischlampe, Brennerflamme
 const so=raum.sonne=new T.DirectionalLight(0xffffff,1);so.castShadow=true;so.shadow.mapSize.setScalar(2048);so.shadow.radius=2.2;so.shadow.normalBias=.012;so.shadow.bias=-.0004;Object.assign(so.shadow.camera,{near:.5,far:14});so.target.position.set(1.9,1.0,0);s.add(so,so.target);
 const sp=raum.lampe=new T.SpotLight(LAMPE,1,4,62*GRAD,.75,2);sp.position.set(1.6,1.985,0);sp.target.position.set(1.6,0,0);sp.castShadow=true;sp.shadow.mapSize.setScalar(1024);sp.shadow.radius=3;sp.shadow.normalBias=.008;sp.shadow.camera.near=.12;sp.shadow.camera.far=3;s.add(sp,sp.target);
 const br=raum.brenner=new T.PointLight(new T.Color(1,.62,.30),0,9,2);br.position.set(1.6,1.1,0);s.add(br);
 so.shadow.autoUpdate=sp.shadow.autoUpdate=false;let k=0;raum.takt.push(()=>{if(k++%W.schattenTakt===0)so.shadow.needsUpdate=sp.shadow.needsUpdate=true});
 // Blick aus dem Fenster: ein Bild vom Marktplatz, nach Blickrichtung abgetastet (Abstand etwa 35 m)
 const F=raum.foto={t:new T.RenderTarget(1280,800,{type:T.HalfFloatType,depthBuffer:false}),ort:V(0,0,0),M:uniform(new T.Matrix4()),bild:null};F.t.texture.name='Fensterblick';const fT=F.bild=texture(F.t.texture);
 const fm=new T.MeshBasicNodeMaterial({fog:false});fm.colorNode=Fn(()=>{const d=normalize(positionWorld.sub(cameraPosition)),Q=cameraPosition.add(d.mul(35)).sub(vec3(0,1.7,0)),p=F.M.mul(vec4(Q,1)).toVar(),u=p.xy.div(p.w).mul(vec2(.5,-.5)).add(.5).clamp(.002,.998);return vec4(fT.sample(u).level(0).rgb.mul(L.draussen),1)})();
 const f=new T.Mesh(new T.PlaneGeometry(14,9),fm);f.rotation.y=Math.PI/2;f.position.set(-1.3,1.7,0);f.name='Stadtblick';f.layers.enable(0);s.add(f);raum.fern=f;
 // Lichtstrahlen in der Luft: entlang des Blicks zurueck zum Fenster verfolgt
 const lm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,depthTest:false,fog:false,blending:T.AdditiveBlending,side:T.BackSide});
 lm.colorNode=Fn(()=>{const V_=positionWorld.sub(cameraPosition).toVar(),weit=length(V_).toVar(),d=V_.div(weit).toVar(),z=tiefeZu(TZ.sample(screenUV).level(0).r).negate().mul(weit).div(positionView.z.negate()).toVar(),l=min(weit,z).toVar(),sd=L.richtung,j=interleavedGradientNoise(screenCoordinate.add(fract(U.zeit.mul(3.77)).mul(131))),sum=float(0).toVar();
  Loop(14,({i})=>{const p=cameraPosition.add(d.mul(l.mul(float(i).add(j).div(14)))).toVar(),w=p.x.add(.21).div(sd.x.negate()).max(0).toVar(),y=p.y.add(sd.y.mul(w)),zz=p.z.add(sd.z.mul(w)),st=S.r.sample(vec2(p.x.add(U.zeit.mul(.011)),p.y.add(p.z)).mul(.42)).r.mul(.9).add(.55);sum.addAssign(fensterMaske(zz,y,w.mul(.012).add(.012)).mul(st).mul(exp(w.mul(-.16))))});
  const ph=pow(max(dot(d,sd),0),5).mul(1.6).add(.42);return vec4(L.sonne.mul(sum.div(14)).mul(l).mul(ph).mul(L.strahl).mul(.0062*64),1/64)})();lm.ohneBewegung=true;
 const lb=new T.Mesh(new T.BoxGeometry(6.4,3.46,5.2),lm);lb.position.set(3.2,1.73,0);lb.renderOrder=40;lb.name='Lichtstrahlen';s.add(lb);raum.strahlen=lb;
 staub(s);return raum;
}
// eingerechnetes Licht mitten auf der Tischplatte: Himmel, zurueckgeworfene Sonne, Lampen
function tischLicht(m,k){const {position:p,ton:t,info:i}=m.geometry.attributes,s=[0,0,0],v=V(0,0,0);m.updateMatrixWorld();let n=0;for(let j=0;j<p.count;j++){v.fromBufferAttribute(p,j).applyMatrix4(m.matrixWorld);if(Math.abs(v.y-.90)<.006&&Math.abs(v.x-1.6)<.45&&Math.abs(v.z)<.7){s[0]+=t.getW(j)**2*k[0];s[1]+=i.getW(j)**2*k[1];s[2]+=i.getZ(j)**2*k[2];n++}}return s.map(q=>q/(n||1))}
// Staubkoernchen, die nur im Sonnenlicht aufleuchten
function staub(s){
 const n=170,p=new Float32Array(n*4);for(let i=0;i<n;i++)p.set([Math.random()*4.2,.5+Math.random()*2.1,(Math.random()-.5)*4.6,Math.random()],i*4);
 const g=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1));g.setAttribute('ort',new T.InstancedBufferAttribute(p,4));g.instanceCount=n;const o=attribute('ort','vec4'),m=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false,blending:T.AdditiveBlending});
 const P=vec3(o.x.add(sin(U.zeit.mul(.13).add(o.w.mul(40))).mul(.22)),o.y.add(sin(U.zeit.mul(.09).add(o.w.mul(71))).mul(.18)),o.z.add(sin(U.zeit.mul(.11).add(o.w.mul(23))).mul(.22)));
 const w=P.x.add(.21).div(L.richtung.x.negate()),hell=varying(fensterMaske(P.z.add(L.richtung.z.mul(w)),P.y.add(L.richtung.y.mul(w)),float(.05)),'vStaub');
 m.vertexNode=Fn(()=>{const c=cameraViewMatrix.mul(vec4(P,1)).toVar();c.xy.addAssign(attribute('position','vec3').xy.mul(o.w.mul(.0026).add(.0022)));return T.TSL.cameraProjectionMatrix.mul(c)})();
 m.colorNode=Fn(()=>{const d=length(uv().sub(.5)).mul(2);return vec4(L.sonne.mul(smoothstep(1,.1,d)).mul(hell).mul(.10),1)})();const x=new T.Mesh(g,m);x.frustumCulled=false;x.renderOrder=41;x.name='Staub';s.add(x);
}
// ---------- Schultafel mit Kreide ----------
function kreideTafel(){
 const c=document.createElement('canvas');c.width=1024;c.height=592;const x=c.getContext('2d'),t=new T.CanvasTexture(c);t.colorSpace=T.NoColorSpace;t.flipY=false;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;
 const male=(kopf,zeilen)=>{x.clearRect(0,0,1024,592);x.fillStyle=x.strokeStyle='#fff';x.lineCap='round';x.textBaseline='alphabetic';const schrift=(s,g)=>{x.font=`${g?'700 ':''}${s}px "Chalkboard SE","Bradley Hand","Segoe Print","Comic Sans MS",cursive`};
  schrift(56,1);x.fillText(kopf,58,92,900);x.lineWidth=4;x.beginPath();x.moveTo(56,114);x.bezierCurveTo(300,104,520,122,Math.min(960,70+x.measureText(kopf).width),110);x.stroke();schrift(38);zeilen.forEach((z,i)=>{x.fillStyle=z[1]||'#fff';x.fillText(z[0],62,176+i*56,900)});
  // Kreideabrieb: feine Luecken in der Schrift
  x.globalCompositeOperation='destination-out';for(let i=0;i<9000;i++){x.fillStyle=`rgba(0,0,0,${Math.random()*.6})`;x.fillRect(Math.random()*1024,Math.random()*592,1.6,1.6)}x.globalCompositeOperation='source-over';t.needsUpdate=true};
 male('Salzlabor',[]);return{t,male};
}
// ---------- Licht nach Tageszeit ----------
export function raumLicht(n){
 const z=raum.z=LICHT[n==='morgen'&&W.kap>5?'sonnig':n]||LICHT.morgen,h=z.hoehe*GRAD,az=z.az*GRAD,d=L.richtung.value.set(Math.cos(az)*Math.cos(h),Math.sin(h),Math.sin(az)*Math.cos(h));
 raum.sonne.position.copy(raum.sonne.target.position).addScaledVector(d,7);const s=Math.max(...z.sonne);raum.sonne.color.setRGB(...z.sonne.map(v=>v/s));L.strahl.value=z.strahl;raumHell(1);
 // Schattenkarte so gross wie der Raum aus Sicht der Sonne
 const c=raum.sonne.shadow.camera,m=raum.sonne.target.position,q=V(0,1,0).cross(d).normalize(),o=d.clone().cross(q),b=[9,-9,9,-9];for(const x of [-.5,6.45])for(const y of [0,3.55])for(const v of [-2.65,2.65]){const p=V(x,y,v).sub(m),e=p.dot(q),f=p.dot(o);b[0]=Math.min(b[0],e);b[1]=Math.max(b[1],e);b[2]=Math.min(b[2],f);b[3]=Math.max(b[3],f)}
 Object.assign(c,{left:b[0],right:b[1],bottom:b[2],top:b[3]});c.updateProjectionMatrix();
}
// Raum abdunkeln, damit man Flammen gut sieht: 1 = normal, 0 = finster. Alle Lichter und Spiegelbilder gehen gemeinsam zurueck, das Licht der Flamme kommt dazu
const flamme=new T.Color();
export function raumHell(f){
 const z=raum.z;raum.hell=f;raum.sonne.intensity=Math.max(...z.sonne)*f;L.sonne.value.setRGB(...z.sonne).multiplyScalar(f);L.him.value.setRGB(...z.him).multiplyScalar(f);const l=z.lampe*2.4*f;
 L.lampe.value.copy(LAMPE).multiplyScalar(l);raum.lampe.intensity=3.2*l;L.draussen.value=z.draussen*f;L.spiegel.value=f;raum.szene.environmentIntensity=f;
 const [a,b,c]=raum.tischLicht,br=raum.brenner;flamme.copy(br.color).multiplyScalar(br.intensity*1.1);for(const q of ['r','g','b'])L.streu.value[q]=L.him.value[q]*a+L.sonne.value[q]*(b+.05)+L.lampe.value[q]*c+flamme[q];
}
// Wuerfelbild vom Tisch aus: Spiegelungen fuer Glas, Metall und Tischplatte (bei vollem Licht aufnehmen)
let pm=null,rt=null;
export function raumSpiegel(weg=[]){
 if(!rt){pm=new T.PMREMGenerator(W.R);const l=new T.Scene();l.background=new T.Color(.03,.024,.018);rt=pm.fromScene(l,0,.05,1,{size:256});KT.value=rt.texture;kLod.value=rt.texture.mipmaps.length-1}
 const v=[raum.strahlen,...weg].map(o=>[o,o.visible]);v.forEach(([o])=>{o.visible=false});raum.sonne.shadow.needsUpdate=raum.lampe.shadow.needsUpdate=true;
 pm.fromScene(raum.szene,0,.05,30,{size:256,position:MITTE,renderTarget:rt});v.forEach(([o,s])=>{o.visible=s});raum.szene.environment=rt.texture;
}
export {L as raumFarben};
