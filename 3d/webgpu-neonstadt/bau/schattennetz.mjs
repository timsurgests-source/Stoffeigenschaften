// Vereinfachte Netze nur fuer den Schattenwurf: welt_roh/{stadt,scan} -> welt_roh/schatten.{json,roh} (danach packen.mjs)
import {MeshoptSimplifier as Q} from 'meshoptimizer';import fs from 'fs';await Q.ready;
const FEHLER=n=>n.startsWith('nb_')?.35:.06,AUS=new Set(['schein']),FREI=new Set([4,5,10,11,15,16]);   // Schein, Wasser, Leuchtflaechen, Schirme, Roehren und Bilder werfen keinen Schatten
const kopf=[],roh=[];let v0=0,n0=0;
for(const f of ['stadt','scan']){const K=JSON.parse(fs.readFileSync(`welt_roh/${f}.json`)),b=fs.readFileSync(`welt_roh/${f}.roh`),ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);let o=0;
 for(const k of K){const a=new Float32Array(ab,o,k.nv*16);o+=k.nv*64;if(k.licht)o+=k.nv*18+(4-k.nv*18%4)%4;const I=new Uint32Array(ab,o,k.ni);o+=k.ni*4;if(AUS.has(k.name))continue;
  const map=new Map(),re=new Uint32Array(k.nv),P=[];for(let i=0;i<k.nv;i++){const p=[a[i*16],a[i*16+1],a[i*16+2]],h=p.map(v=>Math.round(v*2000)).join();let v=map.get(h);if(v===undefined){v=P.length/3;map.set(h,v);P.push(...p)}re[i]=v}
  let ix=[];for(let i=0;i<k.ni;i+=3){const x=re[I[i]],y=re[I[i+1]],z=re[I[i+2]];if(x!==y&&y!==z&&x!==z&&!FREI.has(a[I[i]*16+14]))ix.push(x,y,z)}ix=new Uint32Array(ix);const pf=new Float32Array(P);
  const [r]=Q.simplify(ix,pf,3,0,FEHLER(k.name),['ErrorAbsolute','Prune','Permissive'].filter(x=>x!=='Permissive'));
  const um=new Map(),V=[],J=[];for(const v of r){let m=um.get(v);if(m===undefined){m=um.size;um.set(v,m);V.push(pf[v*3],pf[v*3+1],pf[v*3+2],0,1,0,...Array(10).fill(0))}J.push(m)}
  kopf.push({name:k.name,nv:um.size,ni:J.length});roh.push(Buffer.from(new Float32Array(V).buffer),Buffer.from(new Uint32Array(J).buffer));v0+=k.ni/3;n0+=J.length/3;console.log(k.name,k.ni/3,'->',J.length/3)}}
fs.writeFileSync('welt_roh/schatten.json',JSON.stringify(kopf));fs.writeFileSync('welt_roh/schatten.roh',Buffer.concat(roh));console.log('gesamt',v0,'->',n0);
