// Vereinfacht das 0,5-m-Hoehengitter in 16 Kacheln (Raender fest) und packt alle Gelaendedateien
import {createRequire} from 'module';import fs from 'fs';import zlib from 'zlib';
const req=createRequire((process.env.NODE_ORT||process.cwd())+'/x.js');const {MeshoptSimplifier:M}=req('meshoptimizer');await M.ready;
const Z=process.env.ZIEL||'welt_roh',A=process.env.AUS||'fertig/gelaende';fs.mkdirSync(A,{recursive:true});
const inf=JSON.parse(fs.readFileSync(Z+'/hoehe.json')),N=inf.n,b=fs.readFileSync(Z+'/hoehe.bin'),h=new Uint16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),y=i=>inf.min+h[i]/65535*(inf.max-inf.min);
const K=4,C=(N-1)/K,kopf=[],teile=[];let tri=0,vn=0;
for(let cz=0;cz<K;cz++)for(let cx=0;cx<K;cx++){
 const n=C+1,p=new Float32Array(n*n*3),id=new Uint32Array(n*n),ix=new Uint32Array(C*C*6);let k=0;
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){const g=(cz*C+j)*N+cx*C+i,v=j*n+i;id[v]=g;p[v*3]=i*.5;p[v*3+1]=y(g);p[v*3+2]=j*.5}
 for(let j=0;j<C;j++)for(let i=0;i<C;i++){const a=j*n+i,c=a+n;if((i+j)&1)ix.set([a,c,a+1,a+1,c,c+1],k);else ix.set([a,c,c+1,a,c+1,a+1],k);k+=6}
 const [r]=M.simplify(ix,p,3,900,.03,['LockBorder','ErrorAbsolute']);
 const um=new Map(),ids=[],o=new Uint16Array(r.length);r.forEach((v,q)=>{if(!um.has(v)){um.set(v,ids.length);ids.push(id[v])}o[q]=um.get(v)});
 kopf.push([ids.length,o.length]);teile.push(Buffer.from(new Uint32Array(ids).buffer),Buffer.from(o.buffer));tri+=o.length/3;vn+=ids.length}
const gz=(n,b)=>{const g=zlib.gzipSync(b,{level:9});fs.writeFileSync(`${A}/${n}.gz`,g);return n+' '+Math.round(g.length/1024)+' KB'};
const d=new Uint8Array(N*N*2);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=j*N+i,v=(h[q]-(i?h[q-1]:0))&65535;d[q]=v&255;d[N*N+q]=v>>8}
const FERN=['fern_v','fern_i','rand_v','rand_i'].map(n=>fs.readFileSync(`${Z}/${n}.bin`));   // fernes Land und Randstreifen
console.log('Dreiecke',tri,'Punkte',vn,gz('netz.bin',Buffer.concat(teile)),gz('hoehe.bin',Buffer.from(d)),gz('fern.bin',Buffer.concat(FERN)));
fs.writeFileSync(A+'/gelaende.json',JSON.stringify({...inf,kacheln:kopf,fern:FERN.map((b,i)=>b.length/[12,2,12,2][i])}));
