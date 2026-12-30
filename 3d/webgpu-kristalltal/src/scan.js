// Eingescannte Modelle (Poly Haven, CC0): Felsbloecke, Totholz, Kisten, Oelfaesser, Pflanzkaesten, Hydranten. Ein Texturstapel (1024)
import * as T from 'three/webgpu';
import {Fn,If,length,cameraPosition,vec3,vec4,float,int,attribute,varying,uv,mix,max,dot,smoothstep,clamp,normalize,cameraViewMatrix,positionWorld,struct,select,texture} from 'three/tsl';
import {W,U} from './welt.js';
import {S,nPack,ktxBild,stapel,NAMEN} from './schichten.js';
import {netzLaden,netzSetzen,tangenten,zerlegen,weitDazu,weitTakt} from './netze.js';
import {LAMPE,lampLicht,schalenLicht,glitzern} from './gelaende.js';
import {wechselDazu} from './stadt.js';
export const scan={teile:{}};const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Scan'),FELS=NAMEN.indexOf('fels'),BILDER=[0,1,2,3,4,5,7,10,11,13,15,17,18];   // Dateinummern der Lagen (Reihenfolge wie LAGE in bau/scan_tex.py)
function material(A_,N_,fels){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),P=positionWorld,vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(attribute('info','vec4'),'vInfo');
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),t=tangenten(q),a=A_.sample(q).depth(i).grad(t.dx,t.dy).toVar(),nn=nPack(N_.sample(q).depth(i).grad(t.dx,t.dy),1.1).toVar();
  const c=a.rgb.mul(vT.rgb).mul(2).toVar(),r=a.a.toVar(),n=t.neu(nn).toVar(),ao=vT.a.toVar(),em=vec3(0).toVar();
  if(fels){ // Feinzeichnung aus der Fels-Oberflaeche, nasser Fuss am See
   const N=t.N,w=vec3(N.x.abs(),N.y.abs(),N.z.abs()).pow(vec3(3)).toVar(),su=w.x.add(w.y).add(w.z),z=select(w.x.greaterThan(w.z),P.zy,P.xy),uvd=select(w.y.div(su).greaterThan(.6),P.xz,z).mul(1/2.3).toVar(),d=S.a.sample(uvd).depth(int(FELS)).rgb.toVar(),dl=dot(d,vec3(.33)).div(.20).toVar();
   c.mulAssign(mix(1,clamp(dl,.35,1.9),.62));const g=S.r.sample(P.xz.mul(1/23).add(P.y.mul(.05))).toVar();c.mulAssign(mix(.82,1.16,g.g));
   c.assign(mix(c,c.mul(vec3(.44,.45,.47)),vI.w.mul(.9)));r.assign(mix(r,r.mul(.35),vI.w));
  }
  const z_=S.r.sample(P.xz.mul(1/5.3)).toVar(),D=P.sub(cameraPosition),weit=length(D).toVar(),schnee=smoothstep(fels?.40:.60,fels?.62:.84,mix(t.N.y,n.y,.3).add(z_.r.sub(.5).mul(.5))).mul(smoothstep(.40,.72,ao)).mul(vI.y).mul(vI.w.oneMinus()).toVar();   // Schnee obenauf (Anteil je Stueck)
  c.assign(mix(c,vec3(.755,.780,.825).mul(mix(.93,1.04,z_.g)),schnee));r.assign(mix(r,.86,schnee));n.assign(normalize(mix(n,t.N,schnee.mul(.5))));If(schnee.greaterThan(.3).and(weit.lessThan(26)),()=>{c.addAssign(vec3(9.,9.3,10.).mul(glitzern(P,D.div(weit),weit)).mul(schnee))});
  em.addAssign(c.mul(lampLicht(vI.z,c)).mul(LAMPE).mul(U.lampen));schalenLicht(em,c,n,P,ao);
  return Erg(max(c,0),clamp(r,.08,1),n,em,ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
// Vereinfachte Netze, die nur im Schatten vorkommen: Ebene 2 sieht nur der nahe Schatten (bis 40 m), Ebene 3 nur der ferne (immer die grobe Dreiecksliste, Kleinkram faellt dort weg)
let SN;const FEST=[],sm=new T.MeshBasicNodeMaterial();sm.colorNode=vec3(0);
export async function schattenLaden(){SN=zerlegen(await netzLaden('schatten.netz',.5),'klein','laternen')}
export function schattenDazu(m,n){m.castShadow=false;const g=SN[n];if(!g)return[];const mach=(g,e)=>{const x=netzSetzen(new T.Mesh(g,sm));x.castShadow=true;x.layers.set(e);x.name='Schatten '+n+(e>2?' fern':'');x.matrixAutoUpdate=false;m.parent.add(x);return x},l=[mach(g,2)];if(m.parent.isScene)weitDazu(l[0]);
 if(g.userData.fern&&m.parent.isScene)FEST.push(g);else if(g.userData.fern){const f=new T.BufferGeometry(),s=g.userData.stufen;for(const a in g.attributes)f.setAttribute(a,g.attributes[a]);f.setIndex(g.index);f.setDrawRange(...s[s.length-1]);f.boundingBox=g.boundingBox;f.boundingSphere=g.boundingSphere;f.userData=g.userData;l.push(mach(f,3))}return l}
// Alle festen Teile des fernen Schattens in ein einziges Netz: spart rund 40 Zeichenbefehle
export function schattenFertig(szene){const P=[],I=[];for(const g of FEST){const p=g.attributes.position,k=g.userData,[a,n]=k.stufen[k.stufen.length-1],ix=g.index.array,m=new Map();for(let i=a;i<a+n;i++){let z=m.get(ix[i]);if(z===undefined){m.set(ix[i],z=P.length/3);P.push(p.getX(ix[i])*k.s+k.mi[0],p.getY(ix[i])*k.s+k.mi[1],p.getZ(ix[i])*k.s+k.mi[2])}I.push(z)}}
 if(!I.length)return;const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);const x=new T.Mesh(g,sm);x.castShadow=true;x.layers.set(3);x.name='Schatten fern';x.matrixAutoUpdate=false;szene.add(x)}
export async function scanBau(szene){
 const alle=e=>Promise.all(BILDER.map(i=>ktxBild(`scan/k${String(i).padStart(2,'0')}_${e}.ktx2`))),[N,ka,kn]=await Promise.all([netzLaden('scan.netz',3),alle('a'),alle('n')]);
 const A=texture(stapel(ka,T.SRGBColorSpace)),Nn=texture(stapel(kn,T.NoColorSpace)),fels=material(A,Nn,1),holz=material(A,Nn,0);scan.bilder=[A.value,Nn.value];
 for(const n in N){const x=scan.teile[n]=weitDazu(netzSetzen(new T.Mesh(N[n],/^fels/.test(n)?fels:holz)));x.name='Scan '+n;x.castShadow=x.receiveShadow=true;x.matrixAutoUpdate=false;szene.add(x);wechselDazu(n,x,...schattenDazu(x,n))}
 W.takt.push(()=>weitTakt(W.kamera.position));
}
