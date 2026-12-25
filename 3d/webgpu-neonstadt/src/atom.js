// Das grosse Atommodell ueber der Atomschmiede: Schalen als Lichtringe, Elektronen (blau) laufen mit Schweif darauf, im Kern rote Protonen und graue Neutronen. Es leuchtet ab Kapitel 4 und zeigt nacheinander die sechs Atome aus dem Spiel; ist die Atomschmiede offen, zeigt es das Atom, das gerade gebaut wird
import * as T from 'three/webgpu';
import {Fn,vec3,vec4,float,attribute,varying,uv,dot,pow,clamp,exp,fract,max,min,mix,normalize,positionWorld,cameraPosition,normalWorldGeometry,uniformArray,uniform} from 'three/tsl';
import {W,U,GLUT,zufall,klemm} from './welt.js';
import {stadt} from './stadt.js';
import {spiegeln} from './spiegel.js';
import {himmelGrob} from './himmel.js';
import {beiKapitel} from './geschichte.js';
import {kachelForm,kachelStoff,kachelFeld} from './tafel.js';
import {K} from './anschluss.js';
const REIHE=[[1,0],[2,2],[3,4],[10,10],[11,12],[17,18]],PAUSE=13,NK=35,NE=18,schalen=e=>[Math.min(e,2),klemm(e-2,0,8),klemm(e-10,0,8)];   // Protonen, Neutronen: H He Li Ne Na Cl
export const atom={an:0,p:11,n:12,e:11,fest:null};   // an = 0..1; fest = {p,n,e}: Anzeige von aussen festhalten
const S=uniformArray([0,1,2].map(()=>new T.Vector4(0,0,0,0)),'vec4');   // je Schale: Zahl der Elektronen, Winkel des ersten, Helligkeit
function stoff(farbe,glanz){const m=new T.MeshBasicNodeMaterial();m.colorNode=Fn(()=>{const N=normalize(normalWorldGeometry),V=normalize(positionWorld.sub(cameraPosition)),co=clamp(dot(V,N).negate(),0,1);return vec4(min(farbe(co).mul(U.fensterHell).add(glanz.mul(himmelGrob(N).add(pow(max(dot(N,U.sonne),0),1).mul(U.sonneFarbe).mul(.3)).add(U.lampen.mul(.10)))),vec3(12)),1)})();return m}
export function atomBau(szene){
 const A=stadt.info.atom,R=[.38,.67,.96].map(r=>r*A.r),r=zufall(4),gruppe=new T.Group(),bild=new T.Group();gruppe.position.set(A.x,A.y,A.z);gruppe.name='Atommodell';szene.add(gruppe);atom.gruppe=gruppe;
 const zwei=(m,name)=>{m.frustumCulled=false;m.name=name;gruppe.add(m);const y=m.isInstancedMesh?new T.InstancedMesh(m.geometry,m.material,m.count):new T.Mesh(m.geometry,m.material);if(m.isInstancedMesh)y.instanceMatrix=m.instanceMatrix;y.frustumCulled=false;y.name='Spiegel '+name;spiegeln(y,m);paare.push([m,y]);return m},paare=[];
 // Schalen: duenne Glasroehren; hinter jedem Elektron leuchtet die Roehre heller
 const FA=[[.30,.80,1.],[.24,.42,1.],[.48,.22,1.]],ringe=R.map((ra,i)=>{const g=new T.TorusGeometry(ra,.15,8,120),s=attribute('schale','float');g.setAttribute('schale',new T.Float32BufferAttribute(new Float32Array(g.attributes.position.count).fill(i),1));
  const q=varying(S.element(s.toInt()),'vSchale');return zwei(new T.Mesh(g,stoff(co=>{const nah=fract(q.y.sub(uv().x).mul(max(q.x,1))).div(max(q.x,1)).mul(6.283),kern=vec3(...FA[i]);return kern.mul(exp(nah.mul(-2.6)).mul(3.4).mul(min(q.x,1)).add(1.15)).add(pow(co,3).mul(.35)).mul(q.z).mul(1.7)},vec3(.16,.17,.20))),'Schale '+(i+1))});
 const anE=uniform(0),kugel=new T.IcosahedronGeometry(1,2),elektron=zwei(new T.InstancedMesh(kugel,stoff(co=>mix(vec3(.10,.34,1.6),vec3(1.1,1.6,2.6),pow(co,2.2)).mul(anE).mul(2.4),vec3(.10,.12,.18)),NE),'Elektronen');
 // Kern: Kugeln dicht gepackt, von innen nach aussen gefuellt, Protonen und Neutronen gemischt
 const O=[];for(let i=0;i<NK;i++){const k=i+.5,h=1-2*k/NK,w=k*2.39996;O.push(new T.Vector3(Math.sqrt(1-h*h)*Math.cos(w),h,Math.sqrt(1-h*h)*Math.sin(w)))}
 const packe=n=>{const P=O.map((o,i)=>o.clone().multiplyScalar(.4+r()*.6)).slice(0,n);for(let s=0;s<90;s++){for(const p of P)p.multiplyScalar(.94);for(let k=0;k<3;k++)for(let i=0;i<n;i++)for(let j=0;j<i;j++){const d=P[i].clone().sub(P[j]),l=d.length()||.01;if(l<1){d.multiplyScalar((1-l)/l*.5);P[i].add(d);P[j].sub(d)}}}return P},gepackt={};
 const kf=new T.InstancedBufferAttribute(new Float32Array(NK),1),kg=new T.IcosahedronGeometry(1,2);kg.setAttribute('sorte',kf);const vS=varying(attribute('sorte','float'),'vSorte'),anK=uniform(0),kern=zwei(new T.InstancedMesh(kg,stoff(co=>mix(vec3(.26,.28,.33),vec3(1.0,.085,.035),vS).mul(pow(co,1.4).mul(1.3).add(.28)).mul(anK).mul(2.1),mix(vec3(.30,.31,.34),vec3(.42,.06,.05),vS)),NK),'Atomkern');
 // Kachel mit dem Zeichen des Elements auf einem Gestell am Dachrand
 const ka=kachelForm(),kF=new T.InstancedBufferAttribute(new Float32Array(3),3),fF=new T.InstancedBufferAttribute(new Float32Array(3),3),wF=new T.InstancedBufferAttribute(new Float32Array(2),2);ka.setAttribute('kachel',kF);ka.setAttribute('farbe',fF);ka.setAttribute('wert',wF);
 const M=new T.Matrix4(),Q=new T.Quaternion(),E=new T.Euler(),v=new T.Vector3(),g=new T.Vector3(),sch=new T.InstancedMesh(ka,kachelStoff(),1),sch2=new T.InstancedMesh(ka,kachelStoff(1),1);M.compose(v.set(A.x-7.6,A.y-A.r-.35,A.z),Q.setFromEuler(E.set(0,-Math.PI/2,0)),g.setScalar(2.9));for(const m of [sch,sch2]){m.setMatrixAt(0,M);m.frustumCulled=false}sch.name='Atomkachel';sch2.name='Spiegel Atomkachel';szene.add(sch);spiegeln(sch2,sch);
 let gezeigt='',ziel=0,uhr=0,nr=4,alt=[0,0,0],dreh=0;const hell=[0,0,0];
 const zeige=(p,n,e)=>{const s=p+'/'+n;atom.p=p;atom.n=n;atom.e=e;if(s===gezeigt)return;gezeigt=s;const z=Math.min(p+n,NK),P=gepackt[z]??=packe(z);let pr=0;   // Protonen gleichmaessig unter die Neutronen mischen
  for(let i=0;i<NK;i++){const da=i<z,ist=da&&Math.floor((i+1)*p/z)>pr;if(ist)pr++;kf.array[i]=ist?1:0;M.compose(da?v.copy(P[i]).multiplyScalar(.92):v.set(0,0,0),Q.identity(),g.setScalar(da?.52:1e-4));kern.setMatrixAt(i,M)}kern.instanceMatrix.needsUpdate=true;kf.needsUpdate=true;
  if(p>0){const f=kachelFeld(p),I=stadt.info.tafel;kF.array.set([...f,0]);fF.array.set(I.farbe[p-1]);kF.needsUpdate=fF.needsUpdate=true}};
 beiKapitel((n,sicht)=>{ziel=n>=4?1:0;if(!sicht)atom.an=ziel;else if(ziel&&atom.an<1)uhr=0});
 W.takt.push(dt=>{
  if(atom.an!==ziel)atom.an=klemm(atom.an+Math.sign(ziel-atom.an)*dt*.28,0,1);const a=atom.an;uhr+=dt;
  const b=atom.fest||K.da&&K.B.atom();if(b)zeige(b.p,b.n,b.e);else{if(uhr>PAUSE){uhr=0;nr=(nr+1)%REIHE.length}zeige(...REIHE[nr],REIHE[nr][0])}
  const c=schalen(atom.e);dreh+=dt;let k=0;
  for(let i=0;i<3;i++){const an=klemm(a*4-1-i*.8,0,1),soll=an*(c[i]?1:.16);hell[i]+=(soll-hell[i])*Math.min(1,dt*3.5);const w=dreh*(1.15-.28*i)%6.28318,q=S.array[i];alt[i]+=(c[i]-alt[i])*Math.min(1,dt*5);q.set(c[i],w/6.28318,hell[i],0);
   ringe[i].rotation.set(.20*Math.sin(dreh*.19+i*1.7),-Math.PI/2+.34*Math.sin(dreh*.21+i*2.1),0,'YXZ');ringe[i].updateMatrix();
   for(let j=0;j<c[i];j++){const x=w+j*6.28318/c[i];v.set(Math.cos(x)*R[i],Math.sin(x)*R[i],0).applyMatrix4(ringe[i].matrix);M.compose(v,Q.identity(),g.setScalar(Math.max(1e-4,.36*an)));elektron.setMatrixAt(k++,M)}}
  for(;k<NE;k++){M.makeScale(1e-4,1e-4,1e-4);elektron.setMatrixAt(k,M)}elektron.instanceMatrix.needsUpdate=true;
  const puls=.88+.12*Math.sin(dreh*2.1);anK.value=klemm(a*4,0,1)*puls;anE.value=klemm(a*3-1,0,1);wF.array[0]=klemm(a*4-3,0,1);wF.needsUpdate=true;kern.rotation.y=dreh*.23;kern.rotation.x=dreh*.11;
  const l=GLUT[0];l.p.value.set(A.x,A.y,A.z);l.e.value.set(0,0,99,34);l.f.value.setRGB(26,34,90).multiplyScalar(a*U.fensterHell.value*.9);
  gruppe.updateMatrixWorld(true);for(const [m,y] of paare){y.matrix.copy(m.matrixWorld);y.matrixWorldNeedsUpdate=true}});
}
