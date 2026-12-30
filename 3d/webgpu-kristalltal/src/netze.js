// Laedt gepackte Netze (bau/packen.mjs): je Teil eine BufferGeometry mit position, normal, uv (Meter), ton (Farbe + Verschattung), info (Schicht, Art, Laternenlicht, frei)
import * as T from 'three/webgpu';
import {MeshoptDecoder as M} from 'three/addons/libs/meshopt_decoder.module.js';
import {normalWorldGeometry,positionWorld,normalize,dFdx,dFdy,sign,dot,vec3} from 'three/tsl';
import {entpacke} from './welt.js';
export async function netzLaden(name,gewicht=1){
 const [ab]=await Promise.all([entpacke(name,gewicht),M.ready]),kl=new DataView(ab).getUint32(0,true),K=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,4,kl))),o=4+kl,aus={};
 for(const k of K){
  const st=(i,w)=>{const z=new Uint8Array(k.n*w);M.decodeVertexBuffer(z,k.n,w,new Uint8Array(ab,o+k.b[i][0],k.b[i][1]));return z};
  const g=new T.BufferGeometry(),kurz=k.n<65536,L=[[k.i,k.ib],...(k.g||[])],ix=new Uint8Array(L.reduce((s,l)=>s+l[0],0)*(kurz?2:4));let z_=0;k.stufen=L.map(([n,b])=>{const a=z_;M.decodeIndexBuffer(ix.subarray(a*(kurz?2:4),(a+n)*(kurz?2:4)),n,kurz?2:4,new Uint8Array(ab,o+b[0],b[1]));z_+=n;return[a,n]});
  const q=new Uint16Array(st(2,4).buffer),uv=new Float32Array(k.n*2);for(let i=0;i<k.n;i++){uv[i*2]=k.um[0]+q[i*2]/65535*k.us[0];uv[i*2+1]=k.um[1]+q[i*2+1]/65535*k.us[1]}
  const P=new Uint16Array(st(0,8).buffer),N=new Int8Array(st(1,4).buffer);
  g.setAttribute('position',new T.BufferAttribute(P,4,true));g.setAttribute('normal',new T.BufferAttribute(N,4,true));g.setAttribute('uv',new T.BufferAttribute(uv,2));g.setAttribute('ton',new T.BufferAttribute(st(3,4),4,true));g.setAttribute('info',new T.BufferAttribute(st(4,4),4,true));
  g.setIndex(new T.BufferAttribute(kurz?new Uint16Array(ix.buffer):new Uint32Array(ix.buffer),1));
  const b=new T.Box3();for(let i=0;i<k.n;i++)b.expandByPoint(new T.Vector3(P[i*4]/65535,P[i*4+1]/65535,P[i*4+2]/65535));g.boundingBox=b;g.boundingSphere=b.getBoundingSphere(new T.Sphere());
  g.setDrawRange(0,k.i);g.userData=k;aus[k.name]=g}
 return aus;
}
// Zerlegt Netze, die ueber die ganze Stadt reichen, in Felder: gleiche Punkte, eigene Dreieckslisten. So wird nur gezeichnet, was im Bild ist
export function teilen(g,feld){
 const p=g.attributes.position,k=g.userData,s=k.s??1,mi=k.mi??[0,0,0],ix=g.index.array,l={},v=new T.Vector3(),st=k.stufen||[[0,ix.length]];
 st.forEach(([a,n],e)=>{for(let i=a;i<a+n;i+=3){let x=0,z=0;for(let j=0;j<3;j++){x+=p.getX(ix[i+j]);z+=p.getZ(ix[i+j])}((l[feld(x/3*s+mi[0],z/3*s+mi[2])]??=st.map(()=>[]))[e]).push(ix[i],ix[i+1],ix[i+2])}});
 return Object.fromEntries(Object.entries(l).filter(e=>e[1][0].length).map(([n,Q])=>{const q=Q[0];const h=new T.BufferGeometry(),b=h.boundingBox=new T.Box3();for(const a in g.attributes)h.setAttribute(a,g.attributes[a]);let a=0;h.setIndex(new T.BufferAttribute(new ix.constructor(Q.flat()),1));h.setDrawRange(0,q.length);h.userData={...k,stufen:Q.map(z=>[(a+=z.length)-z.length,z.length])};for(const i of q)b.expandByPoint(v.fromBufferAttribute(p,i));h.boundingSphere=b.getBoundingSphere(new T.Sphere());return[n,h]}));
}
export const zerlegen=(N,...namen)=>{for(const n of namen)if(N[n]){const t=teilen(N[n],(x,z)=>n+' '+Math.round(x/64)+' '+Math.round(z/64));delete N[n];Object.assign(N,t)}return N};
export function netzSetzen(m){const k=m.geometry.userData;m.scale.setScalar(k.s);m.position.set(...k.mi);m.updateMatrix();return m}
// Weit weg reicht die grobe Dreiecksliste (bau/packen.mjs): ab weit.ab[0] m die mittlere, ab weit.ab[1] m die grobe, gemessen bis zur naechsten Ecke des Teils (nah < 1: frueher). Bleibt von einem Teil (Eiszapfen) in der Ferne nichts uebrig, wird es gar nicht gezeichnet
export const weit={ab:[32,105],mal:1},FERN=[];
export function weitDazu(m,nah=1){const s=m.geometry.userData.stufen;if(s?.length>1)FERN.push({m,ebene:m.layers.mask,g:m.geometry,s,b:m.geometry.boundingBox.clone().applyMatrix4(m.matrix),i:0,nah});return m}
export function weitTakt(p){for(const f of FERN){const d=f.b.distanceToPoint(p)/weit.mal/f.nah;let i=0;while(i<weit.ab.length&&d>weit.ab[i]*(f.i>i?1:1.06))i++;i=Math.min(i,f.s.length-1);if(i!==f.i){f.i=i;f.g.setDrawRange(...f.s[i]);f.m.layers.mask=f.s[i][1]?f.ebene:0}}}
// Tangenten aus den Bildschirm-Ableitungen: T entlang u, B entlang v (im Bild nach unten). q = Texturkoordinate (toVar)
export function tangenten(q){
 const N=normalize(normalWorldGeometry).toVar(),dx=dFdx(q).toVar(),dy=dFdy(q).toVar(),px=dFdx(positionWorld).toVar(),py=dFdy(positionWorld).toVar(),sg=sign(dx.x.mul(dy.y).sub(dx.y.mul(dy.x))).toVar();
 const t=px.mul(dy.y).sub(py.mul(dx.y)).mul(sg).add(vec3(1e-7,0,0)).toVar(),T_=normalize(t.sub(N.mul(dot(N,t)))).toVar(),b=py.mul(dx.x).sub(px.mul(dy.x)).mul(sg).add(vec3(0,1e-7,0)).toVar(),B=normalize(b.sub(N.mul(dot(N,b)))).toVar();
 return {N,T:T_,B,dx,dy,neu:n=>normalize(T_.mul(n.x).sub(B.mul(n.y)).add(N.mul(n.z)))};
}
