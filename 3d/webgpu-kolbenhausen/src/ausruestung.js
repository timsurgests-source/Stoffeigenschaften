// Ausruestung am Helden: ../outfit.js (unveraendert, 61 Teile) arbeitet an einer Zerlegung des Heldennetzes in seine Knochen, danach wird alles wieder ein einziges Netz.
// outfit.js muss geladen sein, sein Auswahlfeld kommt in das Element #studio. Rueckgabe: dieses Feld mit hasItem, itemCount, findItems, wearItems
import * as T from 'three/webgpu';
export function ausruestung(held,gesicht=()=>{}){
 const v=new T.Vector3(),NM=new T.Matrix3(),stoff=new T.MeshBasicMaterial(),groesse=o=>new T.Matrix4().makeScale(o.scale.x,o.scale.y,o.scale.z);
 // gepacktes Netz -> je Knochen eine Geometrie in Metern, mit den Merkmalen, die outfit.js erwartet
 const zerlege=(g,ent)=>{
  const {position:P,normal:N,ton:C,info:F}=g.attributes,ix=g.index.array,[a,n]=g.userData.stufen[0],l=held.kn.map(()=>({p:[],n:[],c:[],f:[],ao:[],i:[],m:new Map()}));
  for(let j=a;j<a+n;j++){const q=ix[j],b=Math.round(F.getX(q)*255),t=l[b];let z=t.m.get(q);
   if(z===undefined){t.m.set(q,z=t.f.length);t.p.push(...v.fromBufferAttribute(P,q).applyMatrix4(ent[b]));t.n.push(N.getX(q),N.getY(q),N.getZ(q));t.c.push(C.getX(q),C.getY(q),C.getZ(q));t.ao.push(C.getW(q));t.f.push(Math.round(F.getY(q)*255))}t.i.push(z)}
  return l.map(t=>{const h=new T.BufferGeometry(),s=(n,w,k)=>h.setAttribute(n,new T.Float32BufferAttribute(w,k));s('position',t.p,3);s('normal',t.n,3);s('pigment',t.c,3);s('finish',t.f,1);s('ao',t.ao,1);h.setIndex(t.i);return h})};
 const nah=zerlege(held.netz.geometry,held.ent),fern=zerlege(held.grob.geometry,held.ent1),wurzel=new T.Group(),kn=held.kn.map((b,i)=>{const o=new T.Mesh(nah[i],stoff);o.name=b.name;return o});
 held.kn.forEach((b,i)=>(kn[held.kn.indexOf(b.parent)]||wurzel).add(kn[i]));held.ent=held.ent1=held.kn.map(()=>new T.Matrix4());
 const verschmelze=(m,basis)=>{
  const l=kn.flatMap((o,i)=>o.visible?[{g:basis[i],i,m:groesse(o)},...o.children.filter(c=>!kn.includes(c)).map(c=>({g:c.geometry,i,m:groesse(o).multiply(new T.Matrix4().compose(c.position,c.quaternion,c.scale))}))]:[]);
  let nv=0,ni=0,a=0,z=0;for(const {g} of l){nv+=g.attributes.position.count;ni+=g.index.count}
  const P=new Float32Array(nv*3),N=new Float32Array(nv*3),K=new Float32Array(nv*2),C=new Uint8ClampedArray(nv*4),F=new Uint8Array(nv*4),I=new Uint32Array(ni);
  for(const {g,i,m} of l){const A=g.attributes,n=A.position.count;NM.getNormalMatrix(m);
   for(let q=0;q<n;q++,a++){v.fromBufferAttribute(A.position,q).applyMatrix4(m).toArray(P,a*3);v.fromBufferAttribute(A.normal,q).applyMatrix3(NM).normalize().toArray(N,a*3);K[a*2]=i;C.set([A.pigment.getX(q)*255,A.pigment.getY(q)*255,A.pigment.getZ(q)*255,(A.ao?A.ao.getX(q):1)*255],a*4);F.set([i,A.finish.getX(q)],a*4)}
   for(let q=0;q<g.index.count;q++)I[z++]=g.index.getX(q)+a-n}
  const h=new T.BufferGeometry(),s=(n,w,k,o)=>h.setAttribute(n,new T.BufferAttribute(w,k,o));s('position',P,3);s('normal',N,3);s('uv',K,2);s('ton',new Uint8Array(C.buffer),4,true);s('info',F,4,true);h.setIndex(new T.BufferAttribute(I,1));h.userData={eigen:1,s:1};
  if(m.geometry.userData.eigen)m.geometry.dispose();m.geometry=h;m.userData.gr=1};
 const bauen=()=>{verschmelze(held.netz,nah);verschmelze(held.grob,fern);held.neu=true};
 const feld=installOutfit(T,wurzel,stoff,gesicht),wahl=feld.querySelectorAll('select')[1],um=wahl.onchange,an=feld.wearItems;
 wahl.onchange=e=>{um(e);bauen()};feld.wearItems=l=>{an(l);bauen()};addEventListener('storage',bauen);bauen();return feld;
}
