// Eingescannte Modelle (Poly Haven, CC0): Felsbloecke, Totholz, Kisten, Oelfaesser, Pflanzkaesten, Hydranten, altes Werkzeug. Ein Texturstapel (1024)
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,dot,smoothstep,clamp,normalize,cameraViewMatrix,positionWorld,struct,select,texture} from 'three/tsl';
import {W,U} from './welt.js';
import {S,nPack,ktxBild,stapel,NAMEN} from './schichten.js';
import {netzLaden,netzSetzen,tangenten,zerlegen} from './netze.js';
import {LAMPE,schalenLicht} from './gelaende.js';
import {wechselDazu} from './stadt.js';
export const scan={teile:{}};const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Scan'),FELS=NAMEN.indexOf('fels'),BILDER=[0,1,2,3,4,5,7,10,11,13,15,16,17,18,19];   // Dateinummern der Lagen (Reihenfolge wie LAGE in bau/scan_tex.py)
function material(A_,N_,fels){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),P=positionWorld,vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(attribute('info','vec4'),'vInfo');
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),t=tangenten(q),a=A_.sample(q).depth(i).grad(t.dx,t.dy).toVar(),nn=nPack(N_.sample(q).depth(i).grad(t.dx,t.dy),1.1).toVar();
  const c=a.rgb.mul(vT.rgb).mul(2).toVar(),r=a.a.toVar(),n=t.neu(nn).toVar(),ao=vT.a.toVar(),em=vec3(0).toVar();
  if(fels){ // Feinzeichnung aus der Fels-Oberflaeche, Moos oben (Anteil je Stein), nasser Fuss am Bach
   const N=t.N,w=vec3(N.x.abs(),N.y.abs(),N.z.abs()).pow(vec3(3)).toVar(),su=w.x.add(w.y).add(w.z),z=select(w.x.greaterThan(w.z),P.zy,P.xy),uvd=select(w.y.div(su).greaterThan(.6),P.xz,z).mul(1/2.3).toVar(),d=S.a.sample(uvd).depth(int(FELS)).rgb.toVar(),dl=dot(d,vec3(.33)).div(.20).toVar();
   c.mulAssign(mix(1,clamp(dl,.35,1.9),.62));const g=S.r.sample(P.xz.mul(1/23).add(P.y.mul(.05))).toVar();c.mulAssign(mix(.82,1.16,g.g));
   const moos=smoothstep(.42,.80,n.y.add(g.r.sub(.5).mul(.9))).mul(vI.y);c.assign(mix(c,vec3(.070,.092,.024).mul(dl.mul(.6).add(.5)),moos.mul(.82)));r.assign(mix(r,.95,moos));
   c.assign(mix(c,c.mul(vec3(.38,.42,.34)),vI.w.mul(.9)));r.assign(mix(r,r.mul(.35),vI.w));
  }
  em.addAssign(c.mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen));schalenLicht(em,c,n,P,ao);
  return Erg(max(c,0),clamp(r,.08,1),n,em,ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
// Vereinfachte Netze, die nur im Schatten vorkommen: Ebene 2 sieht nur der nahe Schatten (bis 40 m), Ebene 3 nur der ferne (groebere Netze "name~", Kleinkram faellt dort weg)
let SN;const sm=new T.MeshBasicNodeMaterial();sm.colorNode=vec3(0);
export async function schattenLaden(){SN=zerlegen(await netzLaden('schatten.netz',.5),'klein','laternen')}
export function schattenDazu(m,n){const l=[];m.castShadow=false;const f=n.split(' ')[0]+'~';for(const [k,e] of [[n,2],[f,3]])if(SN[k]){const x=netzSetzen(new T.Mesh(SN[k],sm));x.castShadow=true;x.layers.set(e);x.name='Schatten '+k;x.matrixAutoUpdate=false;m.parent.add(x);l.push(x)}if(n!==f.slice(0,-1))delete SN[f];return l}
export async function scanBau(szene){
 const alle=e=>Promise.all(BILDER.map(i=>ktxBild(`scan/k${String(i).padStart(2,'0')}_${e}.ktx2`))),[N,ka,kn]=await Promise.all([netzLaden('scan.netz',3),alle('a'),alle('n')]);
 const A=texture(stapel(ka,T.SRGBColorSpace)),Nn=texture(stapel(kn,T.NoColorSpace)),fels=material(A,Nn,1),holz=material(A,Nn,0);
 for(const n in N){const x=scan.teile[n]=netzSetzen(new T.Mesh(N[n],/^fels/.test(n)?fels:holz));x.name='Scan '+n;x.castShadow=x.receiveShadow=true;x.matrixAutoUpdate=false;szene.add(x);wechselDazu(n,x,...schattenDazu(x,n))}
}
