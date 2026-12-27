// Vereinfacht das 0,5-m-Hoehengitter und packt alle Gelaendedateien. Nur rechtwinklig-gleichschenklige Dreiecke (RTIN), fein nur, wo der Boden es braucht:
// keine schmalen Splitter (die fallen beim Zeichnen manchmal aus, dann sieht man den Himmel durch den Boden) und keine Risse zwischen den 16 Kacheln
import fs from 'fs';import zlib from 'zlib';
const Z=process.env.ZIEL||'welt_roh',A=process.env.AUS||'fertig/gelaende';fs.mkdirSync(A,{recursive:true});
const inf=JSON.parse(fs.readFileSync(Z+'/hoehe.json')),N=inf.n,b=fs.readFileSync(Z+'/hoehe.bin'),h=new Uint16Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),y=i=>inf.min+h[i]/65535*(inf.max-inf.min);
const hb=fs.readFileSync(Z+'/bild.bin'),hB=new Uint16Array(hb.buffer.slice(hb.byteOffset,hb.byteOffset+hb.length)),loch=fs.readFileSync(Z+'/loch.bin');   // gezeichnete Hoehe (Berg ueber dem Stollen) und Oeffnungen (0,25 m)
const K=4,T=N-1,C=T/K,kopf=[],teile=[],Y=Float32Array.from(hB,v=>inf.min+v/65535*(inf.max-inf.min)),F=new Float32Array(N*N),nT=T*T*2-2,co=new Uint16Array(nT*4);let tri=0,vn=0;
for(let j=0;j<N;j+=32)for(let i=0;i<N;i+=32)F[j*N+i]=1e9;                  // Gitter von 16 m bleibt immer, also auch die Raender der Kacheln
for(let j=2;j<N-2;j++)for(let i=2;i<N-2;i++){let m=0;for(let b=-2;b<3;b++)for(let a=-2;a<3;a++){const q=(j+b)*N+i+a;m|=h[q]!==hB[q]||loch[(j+b)*2*(2*N-1)+(i+a)*2]}if(m)F[j*N+i]=1e9}   // am Stollen volle Feinheit
for(let i=0;i<nT;i++){let id=i+2,ax=0,ay=0,bx=0,by=0,cx=0,cy=0;if(id&1)bx=by=cx=T;else ax=ay=cy=T;while((id>>=1)>1){const mx=(ax+bx)>>1,my=(ay+by)>>1;if(id&1){bx=ax;by=ay;ax=cx;ay=cy}else{ax=bx;ay=by;bx=cx;by=cy}cx=mx;cy=my}co.set([ax,ay,bx,by],i*4)}
for(let i=nT-1;i>=0;i--){const [ax,ay,bx,by]=co.subarray(i*4,i*4+4),mx=(ax+bx)>>1,my=(ay+by)>>1,cx=mx+my-ay,cy=my+ax-mx,m=my*N+mx;F[m]=Math.max(F[m],Math.abs((Y[ay*N+ax]+Y[by*N+bx])/2-Y[m]));
 if(i<nT-T*T)F[m]=Math.max(F[m],F[((ay+cy)>>1)*N+((ax+cx)>>1)],F[((by+cy)>>1)*N+((bx+cx)>>1)])}
const D=[...Array(K*K)].map(()=>[]),geh=(ax,ay,bx,by,cx,cy)=>{const mx=(ax+bx)>>1,my=(ay+by)>>1;if(Math.abs(ax-cx)+Math.abs(ay-cy)>1&&F[my*N+mx]>.03){geh(cx,cy,ax,ay,mx,my);geh(bx,by,cx,cy,mx,my);return}
 if(loch[Math.round((ay+by+cy)*2/3)*(2*N-1)+Math.round((ax+bx+cx)*2/3)])return;const a=ay*N+ax,b=by*N+bx,c=cy*N+cx,q=D[((ay+by+cy)/3/C|0)*K+((ax+bx+cx)/3/C|0)];(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)<0?q.push(a,b,c):q.push(a,c,b)};
geh(0,0,T,T,T,0);geh(T,T,0,0,0,T);
for(const r of D){const um=new Map(),ids=[],o=new Uint16Array(r.length);r.forEach((v,q)=>{if(!um.has(v)){um.set(v,ids.length);ids.push(v)}o[q]=um.get(v)});
 kopf.push([ids.length,o.length]);teile.push(Buffer.from(new Uint32Array(ids).buffer),Buffer.from(o.buffer));tri+=o.length/3;vn+=ids.length}
const gz=(n,b)=>{const g=zlib.gzipSync(b,{level:9});fs.writeFileSync(`${A}/${n}.gz`,g);return n+' '+Math.round(g.length/1024)+' KB'};
const d=new Uint8Array(N*N*2);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=j*N+i,v=(h[q]-(i?h[q-1]:0))&65535;d[q]=v&255;d[N*N+q]=v>>8}
const FERN=['fern_v','fern_i','rand_v','rand_i'].map(n=>fs.readFileSync(`${Z}/${n}.bin`));   // fernes Land (x y z Wand Berg) und Randstreifen (x y z)
console.log('Dreiecke',tri,'Punkte',vn,gz('netz.bin',Buffer.concat(teile)),gz('hoehe.bin',Buffer.from(d)),gz('fern.bin',Buffer.concat(FERN)));
fs.writeFileSync(A+'/gelaende.json',JSON.stringify({...inf,kacheln:kopf,deckel:[...h.keys()].reduce((a,q)=>(h[q]!==hB[q]&&(a[0].push(q),a[1].push(hB[q])),a),[[],[]]),fern:FERN.map((b,i)=>b.length/[20,2,12,2][i])}));
