// Gescannte Gegenstaende (Autos, Kisten, Herd, Kuchen …): ein Material, zwei Texturstapel (gross 1024, klein 512; Schicht >= 128 = klein). Dazu die Schatten-Netze
import * as T from 'three/webgpu';
import {Fn,If,vec3,vec4,float,int,attribute,varying,uv,max,normalize,clamp,cameraViewMatrix,cameraProjectionMatrix,positionWorld,struct,faceDirection,texture,uniform} from 'three/tsl';
import {W,U,lade} from './welt.js';
import {nPack,ktxBild,stapel} from './schichten.js';
import {netzLaden,netzSetzen,tangenten} from './netze.js';
import {glutLicht} from './gelaende.js';
import {stadtLicht,STAERKE} from './licht.js';
import {spiegeln,sparNetz,ueberBoden} from './spiegel.js';
import {wechselDazu} from './stadt.js';
export const scan={pix:uniform(.0014)};const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Scan');
function material(gA,gN,kA,kN){
 const m=new T.MeshStandardNodeMaterial({metalness:0,side:T.DoubleSide}),vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(attribute('info','vec4'),'vInfo'),vL=stadtLicht();   // beidseitig: manche Scans sind duenne Schalen
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),t=tangenten(q),a=vec4(0).toVar(),b=vec4(0).toVar();
  If(i.greaterThanEqual(128),()=>{const k=i.sub(128);a.assign(kA.sample(q).depth(k).grad(t.dx,t.dy));b.assign(kN.sample(q).depth(k).grad(t.dx,t.dy))}).Else(()=>{a.assign(gA.sample(q).depth(i).grad(t.dx,t.dy));b.assign(gN.sample(q).depth(i).grad(t.dx,t.dy))});
  const c=a.rgb.mul(vT.rgb).mul(2).toVar(),n=t.neu(nPack(b,1.1)).mul(faceDirection).toVar(),r=a.a.toVar(),na=U.nass.mul(.5).mul(clamp(n.y,0,1)).mul(clamp(vT.a.sub(.6).mul(4),0,1));c.mulAssign(float(1).sub(na.mul(.5)));r.mulAssign(float(1).sub(na.mul(.8)));
  return Erg(max(c,0),clamp(r,.08,1),n,c.mul(vL.mul(U.lampen.mul(STAERKE)).add(glutLicht(positionWorld,n).mul(vT.a))),vT.a)})().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
// Dieselben Gegenstaende im Spiegelbild des nassen Bodens (src/spiegel.js)
function spiegelMaterial(gA,kA){
 const m=new T.MeshBasicNodeMaterial({side:T.DoubleSide}),vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(attribute('info','vec4'),'vInfo'),vL=stadtLicht();m.vertexNode=Fn(()=>cameraProjectionMatrix.mul(cameraViewMatrix.mul(ueberBoden())))();
 m.colorNode=Fn(()=>{const q=uv(),i=vI.x.mul(255).add(.5).floor().toInt(),a=vec3(0).toVar();If(i.greaterThanEqual(128),()=>{a.assign(kA.sample(q).depth(i.sub(128)).level(3).rgb)}).Else(()=>{a.assign(gA.sample(q).depth(i).level(4).rgb)});return vec4(a.mul(vT.rgb).mul(2).mul(vL.mul(U.lampen.mul(STAERKE)).add(U.sonneFarbe.mul(.2)).add(.01)),1)})();return m}
// Vereinfachte Netze, die nur im Schatten vorkommen (Ebene 1 sieht nur die Schattenkamera)
const gr=new T.Vector2();let SN;const sm=new T.MeshBasicNodeMaterial();sm.colorNode=vec3(0);
export async function schattenLaden(){SN=await netzLaden('schatten.netz',.5)}
export function schattenDazu(m,n){if(!SN[n])return m;m.castShadow=false;const x=netzSetzen(new T.Mesh(SN[n],sm));x.castShadow=true;x.layers.set(1);x.name='Schatten '+n;x.matrixAutoUpdate=false;const p=m.parent;if(p)p.add(x);return x}
export async function scanBau(szene){
 W.takt.push(()=>{const h=W.R.getDrawingBufferSize(gr).y*(W.stufe||.6);scan.pix.value=2*Math.tan(W.kamera.fov*Math.PI/360)/h});   // Breite eines Bildpunkts in 1 m Entfernung (duenne Dinge werden nie schmaler)
 const [N,inf]=await Promise.all([netzLaden('scan.netz',2),lade('stadt.json','json',.1)]),alle=(l,e)=>Promise.all(l.map(n=>ktxBild(`scan/${n}_${e}.ktx2`,.3))),[ga,gn,ka,kn]=await Promise.all([alle(inf.scans?.g||[],'a'),alle(inf.scans?.g||[],'n'),alle(inf.scans?.k||[],'a'),alle(inf.scans?.k||[],'n')]);scan.teile={};if(!ga.length)return;
 const [gA,kA]=[ga,ka].map(l=>texture(stapel(l,T.SRGBColorSpace))),[gN,kN]=[gn,kn].map(l=>texture(stapel(l,T.NoColorSpace))),mat=material(gA,gN,kA,kN),sm_=spiegelMaterial(gA,kA);
 for(const n in N){const x=scan.teile[n]=netzSetzen(new T.Mesh(N[n],mat));x.name='Scan '+n;x.castShadow=x.receiveShadow=true;x.matrixAutoUpdate=false;szene.add(x);const s=schattenDazu(x,n);wechselDazu(n,x,s===x?null:s);
  const y=new T.Mesh(sparNetz(N[n]),sm_);y.name='Spiegel '+x.name;y.position.copy(x.position);y.scale.copy(x.scale);spiegeln(y,x)}
}
