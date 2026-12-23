// Gescannte Modelle: Schiffe, Klippen, Felsen, Fracht. Zwei Texturstapel (gross 2048, klein 1024)
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,attribute,varying,uv,mix,max,dot,smoothstep,clamp,normalize,cameraViewMatrix,cameraPosition,positionWorld,struct,step,pow,faceDirection,select,texture,uniform,positionLocal,positionPrevious,normalLocal,length,modelWorldMatrix} from 'three/tsl';
import {W,U} from './welt.js';
import {S,nPack,ktxBild,stapel,NAMEN} from './schichten.js';
import {netzLaden,netzSetzen,tangenten} from './netze.js';
import {LAMPE} from './gelaende.js';
export const scan={pix:uniform(.0014)};const Erg=struct({c:'vec3',r:'float',n:'vec3',e:'vec3',ao:'float'},'Scan'),FELS=NAMEN.indexOf('fels');
function material(A_,N_,opt={}){
 const m=new T.MeshStandardNodeMaterial({metalness:0,side:opt.stoff?T.DoubleSide:T.FrontSide}),P=positionWorld,vT=varying(attribute('ton','vec4'),'vTon'),vI=varying(attribute('info','vec4'),'vInfo');
 // Duenne Seile nie schmaler als etwa ein Bildpunkt werden lassen
 if(opt.seil)m.positionNode=Fn(()=>{const d=length(modelWorldMatrix.mul(vec4(positionLocal,1)).xyz.sub(cameraPosition)),p=positionLocal.add(normalize(normalLocal).mul(d.mul(scan.pix).mul(opt.seil).min(.10)).div(length(modelWorldMatrix.mul(vec4(0,1,0,0)).xyz))).toVar();positionPrevious.assign(p);return p})();
 const e=Fn(()=>{
  const q=uv().toVar(),i=vI.x.mul(255).add(.5).floor().toInt().toVar(),t=tangenten(q),a=A_.sample(q).depth(i).grad(t.dx,t.dy).toVar(),nn=nPack(N_.sample(q).depth(i).grad(t.dx,t.dy),opt.relief??1.1).toVar();
  const c=a.rgb.mul(vT.rgb).mul(2).toVar(),r=a.a.toVar(),n=t.neu(nn).toVar(),ao=vT.a.toVar(),em=vec3(0).toVar();
  if(opt.fels){ // Feinzeichnung aus der Fels-Oberflaeche, Moos oben, nasser Fuss mit Algen
   const N=t.N,w=vec3(N.x.abs(),N.y.abs(),N.z.abs()).pow(vec3(3)).toVar(),su=w.x.add(w.y).add(w.z),z=select(w.x.greaterThan(w.z),P.zy,P.xy),uvd=select(w.y.div(su).greaterThan(.6),P.xz,z).mul(1/2.3).toVar(),d=S.a.sample(uvd).depth(int(FELS)).rgb.toVar(),dl=dot(d,vec3(.33)).div(.20);
   c.mulAssign(mix(1,clamp(dl,.35,1.9),.62));const g=S.r.sample(P.xz.mul(1/23).add(P.y.mul(.05))).toVar();c.mulAssign(mix(.82,1.16,g.g));
   const moos=smoothstep(.55,.85,n.y.add(g.r.sub(.5).mul(.6))).mul(smoothstep(1.6,3.4,P.y)).mul(opt.fels);c.assign(mix(c,vec3(.075,.095,.028).mul(dl.mul(.6).add(.5)),moos.mul(.72)));
   if(opt.fels===1){const o=smoothstep(.55,.82,N.y).mul(smoothstep(4.5,6.5,P.y.add(g.r.sub(.5).mul(2)))).toVar(),wi=S.a.sample(P.xz.mul(1/2.4)).depth(int(NAMEN.indexOf('wiese')));c.assign(mix(c,wi.rgb.mul(vec3(1.25,1.12,.95)),o));r.assign(mix(r,.9,o));n.assign(normalize(mix(n,N,o.mul(.6))))}
   const hh=P.y.add(g.b.sub(.5).mul(1.1)),na=smoothstep(1.0,.25,hh).toVar();c.assign(mix(c,c.mul(vec3(.36,.42,.27)),na.mul(.9)));r.assign(mix(r,r.mul(.35),smoothstep(.7,.1,hh)));
  }
  if(opt.schiff){const hh=P.y.add(S.r.sample(P.xz.mul(.13)).r.sub(.5).mul(.35)),na=smoothstep(.75,.2,hh);c.assign(mix(c,c.mul(vec3(.42,.50,.34)),na.mul(.85)));r.assign(mix(r,.22,na));c.mulAssign(1.25)}
  if(opt.stoff){ // Segeltuch: Licht scheint durch
   const V=normalize(cameraPosition.sub(P)),rueck=max(dot(n.negate().mul(faceDirection),U.sonne),0),vor=pow(max(dot(V.negate(),U.sonne),0),3);c.assign(mix(c,vec3(dot(c,vec3(.33))),.35).mul(vec3(2.05,1.95,1.75)).min(.82));em.addAssign(c.mul(vec3(1.05,.92,.72)).mul(U.sonneFarbe).mul(rueck.mul(.13).mul(vor.mul(1.6).add(.7))));n.assign(n.mul(faceDirection))}
  em.addAssign(c.mul(vI.z.mul(vI.z)).mul(LAMPE).mul(U.lampen));
  return Erg(max(c,0),clamp(r,.08,1),n,em,ao);
 })().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.emissiveNode=e.get('e');m.aoNode=e.get('ao');return m;
}
const gr=new T.Vector2();
// Vereinfachte Netze, die nur im Schatten vorkommen (Ebene 1 sieht nur die Schattenkamera)
let SN;const sm=new T.MeshBasicNodeMaterial();sm.colorNode=vec3(0);
export async function schattenLaden(){SN=await netzLaden('schatten.netz',.5)}
export function schattenDazu(m,n){if(!SN[n])return m;m.castShadow=false;const x=netzSetzen(new T.Mesh(SN[n],sm));x.castShadow=true;x.layers.set(1);x.name='Schatten '+n;x.matrixAutoUpdate=false;const p=m.parent;if(p)p.add(x);return x}
export async function scanBau(szene){W.takt.push(()=>{const h=W.R.getDrawingBufferSize(gr).y*(W.stufe||.6);scan.pix.value=2*Math.tan(W.kamera.fov*Math.PI/360)/h});
 const nr=i=>String(i).padStart(2,'0'),alle=(b,e,n)=>{const l=[...Array(n).keys()].map(i=>b==='k'&&(i===3||i===4)?null:ktxBild(`scan/${b}${nr(i)}_${e}.ktx2`));return Promise.all(l.map((p,i)=>p||l[i-3]))}; // k03/k04 sind dieselben Bilder wie k00/k01
 const [N,ka,kn,ga,gn]=await Promise.all([netzLaden('scan.netz',3),alle('k','a',17),alle('k','n',17),alle('g','a',2),alle('g','n',2)]);
const [kA,gA]=[ka,ga].map(l=>texture(stapel(l,T.SRGBColorSpace))),[kN,gN]=[kn,gn].map(l=>texture(stapel(l,T.NoColorSpace)));
 const stoff=material(kA,kN,{stoff:1}),holz=material(kA,kN,{}),fe=material(kA,kN,{fels:.35}),M={gross_rumpf:material(gA,gN,{schiff:1}),klippen:material(gA,gN,{fels:1}),gross_oben:material(kA,kN,{seil:.55}),gross_segel:stoff,mittel:material(kA,kN,{schiff:1,seil:.4}),felsen_n:fe,felsen_s:fe,kram:holz,boje:holz};
 const mesh=n=>{const x=netzSetzen(new T.Mesh(N[n],M[n]));x.name='Scan '+n;x.castShadow=x.receiveShadow=true;return x};scan.teile={};
 for(const n in N)scan.teile[n]=mesh(n);
 for(const n of ['klippen','felsen_n','felsen_s','kram']){scan.teile[n].matrixAutoUpdate=false;szene.add(scan.teile[n]);schattenDazu(scan.teile[n],n)}
 // Schiffe wiegen sich leicht um ihre Schwimmlage
 const wiege=(l,x,z,a,ph)=>{const g=new T.Group(),i=new T.Group();g.position.set(x,0,z);i.position.set(-x,0,-z);l.forEach(n=>{i.add(scan.teile[n]);schattenDazu(scan.teile[n],n)});g.add(i);szene.add(g);W.takt.push(()=>{const t=W.t*.55+ph;g.position.y=Math.sin(t)*.045*a;g.rotation.set(Math.sin(t*.83+1)*.0085*a,0,Math.sin(t*.61)*.004*a)});return g};
 scan.schiff=wiege(['gross_rumpf','gross_oben','gross_segel'],-23,2.9,1,0);scan.fern=wiege(['mittel'],-66,-31,2.2,2);
 const b=new T.Group();b.add(scan.teile.boje);schattenDazu(scan.teile.boje,'boje');b.position.set(-41,0,-20);szene.add(b);scan.boje=b;W.takt.push(()=>{const t=W.t;b.position.y=Math.sin(t*1.1)*.09-.1;b.rotation.set(Math.sin(t*.9)*.09,t*.05,Math.cos(t*1.27)*.08)});
}
