// Laedt gepackte Netze (bau/packen.mjs): je Teil eine BufferGeometry mit position, normal, uv (Meter), ton (Farbe + Verschattung), info (Schicht, Art, Lichtgruppe, frei); Stadtteile dazu li0..li4: farbiges Licht fuer 6 Stromkreise (src/licht.js)
import * as T from 'three/webgpu';
import {MeshoptDecoder as M} from 'three/addons/libs/meshopt_decoder.module.js';
import {normalWorldGeometry,positionWorld,normalize,dFdx,dFdy,sign,dot,vec3} from 'three/tsl';
import {W,entpacke} from './welt.js';
// Ab 35 m Abstand (beim Heranzoomen entsprechend mehr) zeichnet ein Teil nur noch seine sparsame Fassung: zweiter Abschnitt im selben Index
const ferne=[];W.takt.push(()=>{const k=W.kamera,z=16.5/Math.tan(k.fov*Math.PI/360);for(const f of ferne){const w=f.box.distanceToPoint(k.position)>z*(f.fern?1:1.1);if(w!==f.fern){f.fern=w;f.g.setDrawRange(...(w?f.weit:f.nah))}}});
export async function netzLaden(name,gewicht=1){
 const [ab]=await Promise.all([entpacke(name,gewicht),M.ready]),kl=new DataView(ab).getUint32(0,true),K=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,4,kl))),o=4+kl,aus={};
 for(const k of K){
  const st=(i,w)=>{const z=new Uint8Array(k.n*w);M.decodeVertexBuffer(z,k.n,w,new Uint8Array(ab,o+k.b[i][0],k.b[i][1]));return z};
  const g=new T.BufferGeometry(),kurz=k.n<65536,ni=k.i+(k.f||0),ix=new Uint8Array(ni*(kurz?2:4));M.decodeIndexBuffer(ix,ni,kurz?2:4,new Uint8Array(ab,o+k.ib[0],k.ib[1]));
  const q=new Uint16Array(st(2,4).buffer),uv=new Float32Array(k.n*2);for(let i=0;i<k.n;i++){uv[i*2]=k.um[0]+q[i*2]/65535*k.us[0];uv[i*2+1]=k.um[1]+q[i*2+1]/65535*k.us[1]}
  const P=new Uint16Array(st(0,8).buffer),N=new Int8Array(st(1,4).buffer);
  g.setAttribute('position',new T.BufferAttribute(P,4,true));g.setAttribute('normal',new T.BufferAttribute(N,4,true));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setAttribute('ton',new T.BufferAttribute(st(3,4),4,true));g.setAttribute('info',new T.BufferAttribute(st(4,4),4,true));
  if(k.b[5]){const ib=new T.InterleavedBuffer(st(5,20),20);for(let i=0;i<5;i++)g.setAttribute('li'+i,new T.InterleavedBufferAttribute(ib,4,i*4,true))}
  g.setIndex(new T.BufferAttribute(kurz?new Uint16Array(ix.buffer):new Uint32Array(ix.buffer),1));
  const b=new T.Box3();for(let i=0;i<k.n;i++)b.expandByPoint(new T.Vector3(P[i*4]/65535,P[i*4+1]/65535,P[i*4+2]/65535));g.boundingBox=b;g.boundingSphere=b.getBoundingSphere(new T.Sphere());
  if(k.f){const e=new T.Box3(b.min.clone(),b.max.clone()),m=new T.Vector3(...k.mi);e.min.multiplyScalar(k.s).add(m);e.max.multiplyScalar(k.s).add(m);g.setDrawRange(0,k.i);ferne.push({g,box:e,fern:false,nah:[0,k.i],weit:[k.i,k.f]})}
  g.userData=k;aus[k.name]=g}
 return aus;
}
export function netzSetzen(m){const k=m.geometry.userData;m.scale.setScalar(k.s);m.position.set(...k.mi);m.updateMatrix();return m}
// Tangenten aus den Bildschirm-Ableitungen: T entlang u, B entlang v (im Bild nach unten). q = Texturkoordinate (toVar)
export function tangenten(q){
 const N=normalize(normalWorldGeometry).toVar(),dx=dFdx(q).toVar(),dy=dFdy(q).toVar(),px=dFdx(positionWorld).toVar(),py=dFdy(positionWorld).toVar(),sg=sign(dx.x.mul(dy.y).sub(dx.y.mul(dy.x))).toVar();
 const t=px.mul(dy.y).sub(py.mul(dx.y)).mul(sg).add(vec3(1e-7,0,0)).toVar(),T_=normalize(t.sub(N.mul(dot(N,t)))).toVar(),b=py.mul(dx.x).sub(px.mul(dy.x)).mul(sg).add(vec3(0,1e-7,0)).toVar(),B=normalize(b.sub(N.mul(dot(N,b)))).toVar();
 return {N,T:T_,B,dx,dy,neu:n=>normalize(T_.mul(n.x).sub(B.mul(n.y)).add(N.mul(n.z)))};
}
