// Figuren von Astra (3d/models/*.glb) fuer die WebGPU-Welt aufbereiten: Teile zusammenfassen, vereinfachen, Skelett + Bewegungen als JSON
// Je Punkt 14 Zahlen: Lage, Normale, Farbe, Art, Teil, Knochen 1, Knochen 2, Anteil von Knochen 2 (nur bei durchgehender Haut, _HAUT)
// node figuren.mjs <ordner mit glb> name:dreiecke ... -> fig_roh/<name>.bin + .json
import {MeshoptSimplifier as Q} from 'meshoptimizer';import fs from 'fs';await Q.ready;
const [,,dir,...L]=process.argv;fs.mkdirSync('fig_roh',{recursive:true});const TY={5126:Float32Array,5123:Uint16Array,5121:Uint8Array,5125:Uint32Array},NK={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
// name:dreiecke:dreiecke_fern -> <name> und <name>_1
for(const a0 of L.flatMap(a=>{const [n,z,f]=a.split(':');return f?[[n,z,0],[n,f,1]]:[[n,z,0]]})){const [n,z,STUFE]=a0,b=fs.readFileSync(`${dir}/${n}.glb`),ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.length),jl=new DataView(ab).getUint32(12,true),J=JSON.parse(new TextDecoder().decode(new Uint8Array(ab,20,jl))),off=jl+28;
 const lies=i=>{const c=J.accessors[i],v=J.bufferViews[c.bufferView],A=TY[c.componentType];return new A(ab.slice(off+(v.byteOffset||0)+(c.byteOffset||0)),0,c.count*NK[c.type])};
 const eltern=J.nodes.map(()=>-1);J.nodes.forEach((x,i)=>(x.children||[]).forEach(c=>eltern[c]=i));
 const teile=[];let ges=0;J.nodes.forEach((x,i)=>{if(x.mesh===undefined)return;const p=J.meshes[x.mesh].primitives[0],t=p.attributes;teile.push({i,P:lies(t.POSITION),N:lies(t.NORMAL),C:lies(t.COLOR_0),F:lies(t._FINISH),H:t._HAUT===undefined?null:lies(t._HAUT),I:Uint32Array.from(lies(p.indices))});ges+=teile.at(-1).I.length/3});
 const q=Math.min(1,+z/ges),V=[],I=[];let vn=0,tn=0;
 for(const t of teile){const nv=t.P.length/3,map=new Map(),re=new Uint32Array(nv),P=[],A=[],HB=[];let n2=0;
  for(let v=0;v<nv;v++){const c=[0,1,2].map(k=>t.C[v*4+k]/65535),k=[0,1,2].map(k=>t.P[v*3+k].toFixed(5)).join()+'|'+[0,1,2].map(k=>t.N[v*3+k].toFixed(2)).join()+'|'+c.map(x=>x.toFixed(3)).join()+'|'+t.F[v*4];let m=map.get(k);if(m===undefined){m=n2++;map.set(k,m);P.push(t.P[v*3],t.P[v*3+1],t.P[v*3+2]);A.push(t.N[v*3],t.N[v*3+1],t.N[v*3+2],...c.map(x=>Math.pow(x,1/2.2)),t.F[v*4]);HB.push(...(t.H?[t.H[v*3],t.H[v*3+1],t.H[v*3+2]]:[t.i,0,0]))}re[v]=m}
  let ix=t.I.map(v=>re[v]);const pf=new Float32Array(P),af=new Float32Array(A),klein=t.I.length/3<(STUFE?40:160);
  if(q<1&&!klein){const [r]=Q.simplifyWithAttributes(ix,pf,3,af,7,[.35,.35,.35,.9,.9,.9,.6],null,Math.floor(ix.length*q/3)*3,STUFE?.09:.02,STUFE?['Prune']:[]);ix=r}
  const um=new Map();const jx=[];for(const v of ix){let m=um.get(v);if(m===undefined){m=um.size;um.set(v,m);V.push(pf[v*3],pf[v*3+1],pf[v*3+2],af[v*7],af[v*7+1],af[v*7+2],af[v*7+3],af[v*7+4],af[v*7+5],af[v*7+6],t.i,HB[v*3],HB[v*3+1],HB[v*3+2])}jx.push(m+vn)}vn+=um.size;tn+=jx.length/3;for(const v of jx)I.push(v)}
 const r5=v=>+v.toFixed(5),clips=(J.animations||[]).map(c=>({n:c.name,k:c.channels.map(h=>{const s=c.samplers[h.sampler];return{b:h.target.node,p:h.target.path[0],t:[...lies(s.input)].map(r5),v:[...lies(s.output)].map(v=>+v.toFixed(4))}})}));
 const n_=n+(STUFE?'_1':'');fs.writeFileSync(`fig_roh/${n_}.bin`,Buffer.concat([Buffer.from(new Float32Array(V).buffer),Buffer.from(new Uint32Array(I).buffer)]));fs.writeFileSync(`fig_roh/${n_}.json`,JSON.stringify({nv:vn,...(teile.some(t=>t.H)?{haut:1}:{}),ni:I.length,knoten:J.nodes.map((x,i)=>({n:x.name,e:eltern[i],t:(x.translation||[0,0,0]).map(r5),...(x.rotation?{r:x.rotation.map(r5)}:{}),...(x.scale?{s:x.scale.map(r5)}:{})})),clips}));console.log(n_,ges,'->',tn)}
