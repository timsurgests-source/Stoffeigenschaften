// Was sich in Kolbenhausen bewegt: Kuppel mit Fernrohr, Magnetkran in der Mine, Windmesser, Ruderboot, Fahnen der Arena, Papierdrachen, Ballons und Bodos Bus
// Was davon schon laeuft, haengt an der Geschichte (stadt.info.etappe 0 bis 4 und stadt.info.da: Set der gefangenen Stoffmon; gesetzt in geschichte.js)
import * as T from 'three/webgpu';
import {Fn,vec2,vec3,vec4,float,attribute,varying,mix,smoothstep,sin,abs,normalize,cross,dFdx,dFdy,positionWorld,positionLocal,positionPrevious,cameraViewMatrix,step} from 'three/tsl';
import {W,U,klemm,misch,sanft} from './welt.js';
import {stadt} from './stadt.js';
import {hoehe} from './gelaende.js';
import {puff,funken} from './effekte.js';
export const betrieb={klang:null,warte(){}};
const V=(x,y,z)=>new T.Vector3(x,y,z),da=n=>stadt.info.da?.has(n),ton=(n,p,v=1)=>betrieb.klang?.(n,p,v);   // ton.js haengt sich an klang(Name, Ort, Staerke)
// Faehrt an dieser Stelle gerade der Bus? (spiel.js: niemand laeuft hindurch)
betrieb.belegt=(x,z,r=.32)=>{const b=betrieb.bus;if(!b)return false;const g=b.g,dx=x-g.position.x,dz=z-g.position.z;if(dx*dx+dz*dz>30)return false;const c=Math.cos(g.rotation.y),s=Math.sin(g.rotation.y),l=Math.abs(dx*c-dz*s),q=Math.abs(dx*s+dz*c);return l<2.9+r&&q<1.15+r};
// ---------- Fahnen der Arena: haengen erst zusammengerollt am Mast, mit Etappe 2 steigen sie auf ----------
function fahnen(szene){
 const F_=[[.72,.045,.03],[.05,.20,.62],[.88,.50,.05],[.06,.36,.18]],nx=14,ny=6,L=1.9,H=1.05,p=[],u=[],ix=[];for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){p.push(0,0,0);u.push(i/nx,j/ny)}for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=j*(nx+1)+i;ix.push(a,a+nx+1,a+1,a+1,a+nx+1,a+nx+2)}
 const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.setIndex(ix);const O=stadt.info.fahnen;g.instanceCount=O.length;
 g.setAttribute('ort',new T.InstancedBufferAttribute(new Float32Array(O.flatMap((o,i)=>[...o,i*1.7])),4));g.setAttribute('farbe',new T.InstancedBufferAttribute(new Float32Array(O.flatMap((o,i)=>F_[i%4])),3));
 const m=new T.MeshStandardNodeMaterial({side:T.DoubleSide,roughness:.85,metalness:0}),o=attribute('ort','vec4'),e=attribute('uv','vec2'),vF=varying(attribute('farbe','vec3'),'vFaF'),vU=varying(e,'vFaU');
 const lage=t_=>{const s=e.x.toVar(),h=e.y,t=t_.add(o.w.mul(3)),w=normalize(vec3(U.wind.x,0,U.wind.z)),q=vec3(w.z.negate(),0,w.x),a=sin(s.mul(8).sub(t.mul(6.2)).add(h.mul(.9))).mul(s.mul(.17).add(.015)).add(sin(s.mul(17).sub(t.mul(10))).mul(s).mul(.04)),boe=sin(t_.mul(.5).add(o.w)).mul(.5).add(.5).mul(.35).add(.65).toVar();
  const weht=w.mul(s.mul(L).mul(boe.mul(.16).add(.80))).add(q.mul(a)).add(vec3(0,h.mul(H).negate().sub(s.mul(s).mul(float(1.05).sub(boe)).mul(1.1)),0)),matt=w.mul(s.mul(.10).add(.04)).add(vec3(0,h.mul(H*.5).negate().sub(s.mul(L*.55)),0)),auf=U.k2;
  return o.xyz.add(mix(matt,weht,smoothstep(.75,1,auf))).add(vec3(0,mix(float(1.5),float(3.12),smoothstep(0,.8,auf)),0))};
 m.positionNode=Fn(()=>{positionPrevious.assign(lage(U.zeit.sub(U.dt)));return lage(U.zeit)})();
 const P=positionWorld;m.normalNode=normalize(cameraViewMatrix.mul(vec4(normalize(cross(dFdx(P),dFdy(P))),0)).xyz);m.colorNode=Fn(()=>{const d=vU.sub(vec2(.42,.5)).mul(vec2(L/H,1)).length(),k=smoothstep(.235,.225,d),kol=smoothstep(.02,.0,abs(vU.x.sub(.42)).mul(L/H).sub(mix(.045,.14,smoothstep(.42,.66,vU.y)))).mul(step(.33,vU.y)).mul(step(vU.y,.66));return mix(mix(vF,vec3(.86,.83,.74),k),vF.mul(.7),kol.mul(k))})();   // heller Kreis mit einem kleinen Kolben
 const x=new T.Mesh(g,m);x.name='Fahnen';x.castShadow=true;x.frustumCulled=false;szene.add(x);
}
// ---------- Weg des Busses entlang der Landstrasse nach Osten ----------
let BP,BL;const busOrt=(s,p,r)=>{let i=0;s=klemm(s,0,BL[BL.length-1]);while(i<BL.length-2&&BL[i+1]<s)i++;const t=(s-BL[i])/(BL[i+1]-BL[i]),a=BP[i],b=BP[i+1];p.set(misch(a[0],b[0],t),misch(a[1],b[1],t),misch(a[2],b[2],t));return p};
const _a=V(),_b=V(),_c=V();
function busBau(){
 BP=stadt.info.busweg;BL=[0];for(let i=1;i<BP.length;i++)BL.push(BL[i-1]+Math.hypot(...[0,1,2].map(j=>BP[i][j]-BP[i-1][j])));
 const g=stadt.lose('bus',BP[0]),sm=stadt.mesh('busschmuck');g.add(sm);sm.visible=false;const b=betrieb.bus={g,s:0,v:0,an:false,schmuck:sm,sitz:V()};
 betrieb.busStell=s=>{b.s=s;b.v=0;b.an=false;setz()};betrieb.busLos=()=>{b.an=true};
 const setz=()=>{busOrt(b.s-1.5,_a);busOrt(b.s+1.5,_b);if(b.s<1.5){_a.set(...BP[0]);busOrt(.01,_b);_c.subVectors(V(...BP[1]),V(...BP[0])).normalize();_b.copy(_a).addScaledVector(_c,1)}busOrt(b.s,g.position);_c.subVectors(_b,_a).normalize();g.rotation.set(0,Math.atan2(-_c.z,_c.x),Math.asin(klemm(_c.y,-.5,.5)),'YXZ')};
 let rauch=0;W.takt.push(dt=>{if(!b.an)return;b.v=Math.min(9.5,b.v+dt*(b.v<2?1.1:1.9));b.s+=b.v*dt;setz();g.position.y+=Math.sin(W.t*13)*.006*Math.min(1,b.v);if((rauch-=dt)<0){rauch=.35;_c.set(-2.9,.35,.5).applyQuaternion(g.quaternion).add(g.position);puff(_c,{s:.34,art:2,d:2.4})}if(b.s>BL[BL.length-1]-.5)b.an=false});
 setz();
}
export function betriebBau(szene){
 const i=stadt.info,lose=stadt.lose;i.da||=new Set();i.etappe??=0;
 fahnen(szene);busBau();
 // Kuppel mit Fernrohr: sucht langsam den Himmel ab
 const ku=lose('kuppel',i.kuppel);W.takt.push(()=>{const t=W.t*.05;ku.rotation.y=.44+.55*(Math.sin(t)+.35*Math.sin(t*2.3))});
 // Magnetkran: nach Magnetix hebt er Eisenerz von der Halde in den Wagen
 const ar=lose('kranarm',i.kran),mg=lose('magnet'),la=lose('last'),se=new T.Mesh(new T.CylinderGeometry(.026,.026,1,6),new T.MeshStandardNodeMaterial({color:0x1b1b1d,roughness:.5}));se.castShadow=true;szene.add(se);
 const wi=p=>Math.atan2(p[2]-i.kran[2],p[0]-i.kran[0]),HOL=wi(i.erzhaufen),AB_=wi(i.erzwagen),tief=i.kran[1]+3.05-i.erzhaufen[1]-1.35,K=[[0,HOL,3.2,0],[4,HOL,tief-1.0,0],[5.2,HOL,tief-1.0,1],[9.5,HOL,3.2,1],[18,AB_,3.2,1],[21.5,AB_,tief-2.3,1],[22.5,AB_,tief-2.3,0],[26,AB_,3.2,0],[35,HOL,3.2,0]],f=betrieb.kran={t:0,winkel:AB_+.9,seil:4.2,ort:mg.position,last:false,frei:false};
 W.takt.push(dt=>{if(!f.frei){if(da('magnetix')){f.t=(f.t+dt)%35;let j=0;while(K[j+1][0]<=f.t)j++;const a=K[j],b=K[j+1],u=sanft(a[0],b[0],f.t);f.winkel=misch(a[1],b[1],u);f.seil=misch(a[2],b[2],u);const l=!!a[3];if(l!==f.last)ton(l?'magnet':'schrott',mg.position);f.last=l;i.kranAn=1}else{f.winkel=AB_+.9+Math.sin(W.t*.05)*.02;f.seil=4.2;f.last=false;i.kranAn=0}}
  const c=Math.cos(f.winkel),s=Math.sin(f.winkel),px=i.kran[0]+c*8.3+s*.55,pz=i.kran[2]+s*8.3-c*.55,py=i.kran[1]+3.05,w=Math.sin(W.t*1.1)*.012*f.seil/5;ar.rotation.y=-f.winkel;mg.position.set(px+w,py-f.seil,pz+w*.6);la.position.copy(mg.position);la.position.y-=1.36;la.rotation.y=mg.rotation.y=-f.winkel;la.visible=f.last;se.position.set(px+w/2,py-f.seil/2,pz+w*.3);se.scale.y=f.seil});
 // Wetterstation
 const wr=lose('windrad',i.windrad),wf=lose('windfahne',i.windfahne);W.takt.push(dt=>{wr.rotation.y-=dt*(2.6+1.2*Math.sin(W.t*.31)+(da('flaumi')?1.6:0));wf.rotation.y=Math.atan2(U.wind.value.z,-U.wind.value.x)+Math.sin(W.t*.43)*.16+Math.sin(W.t*1.7)*.04});
 // Ruderboot am Steg
 const bo=lose('boot',i.boot.slice(0,3));betrieb.boot=bo;W.takt.push(()=>{const t=W.t;bo.position.y=i.boot[1]+Math.sin(t*.9)*.018+Math.sin(t*1.7)*.008;bo.rotation.set(Math.sin(t*.8)*.022,i.boot[3]+Math.sin(t*.21)*.03,Math.sin(t*.67+1)*.014)});
 // Papierdrachen ueber der Blumenwiese und zwei Heissluftballons am Himmel: kommen mit Flaumi
 const seil=new T.MeshStandardNodeMaterial({color:0xe8e2d0,roughness:.9}),DR=[[50,94,0],[59,99.5,2.1],[67,95,4.4],[43.6,99,5.6]].map(([x,z,p])=>{const g=lose('drachen'),s=new T.Mesh(new T.CylinderGeometry(.011,.011,1,4),seil);szene.add(s);return{g,s,a:V(x,hoehe(x,z)+1.0,z),p}}),BA=[0,1].map(k=>{const g=lose('ballon');g.scale.setScalar(1.7);return{g,p:k*2.6+.6,r:118+k*34,h:50+k*19}});let fl=0;
 W.takt.push(dt=>{fl=klemm(fl+(da('flaumi')?dt*.25:-1),0,1);const an=fl>.001;
  for(const q of DR){q.g.visible=q.s.visible=an;if(!an)continue;const t=W.t+q.p*9,w=U.wind.value,l=(9.5+Math.sin(q.p)*2)*sanft(0,1,fl),h=l*(1.05+.10*Math.sin(t*.37))+Math.sin(t*.9)*.4;q.g.position.set(q.a.x+w.x*l+Math.sin(t*.53)*1.5,q.a.y+h,q.a.z+w.z*l+Math.cos(t*.47)*1.3);q.g.rotation.set(.55,Math.atan2(-w.x,-w.z),Math.sin(t*1.3)*.22+Math.sin(t*.53)*.25,'YXZ');q.s.position.lerpVectors(q.a,q.g.position,.5);_a.subVectors(q.g.position,q.a);q.s.scale.y=_a.length();q.s.quaternion.setFromUnitVectors(_b.set(0,1,0),_a.normalize())}
  for(const q of BA){q.g.visible=an;if(!an)continue;const a=q.p+W.t*.0035;q.g.position.set(20+Math.cos(a)*q.r,q.h*sanft(0,1,fl)+Math.sin(W.t*.11+q.p)*2.5,60+Math.sin(a)*q.r*.9);q.g.rotation.y=W.t*.02+q.p}});
}
