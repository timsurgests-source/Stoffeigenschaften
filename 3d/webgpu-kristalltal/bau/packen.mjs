// node packen.mjs <roh ohne Endung> <ziel.netz> [Abweichungen in m, z.B. .06,.15] : quantisieren, doppelte Punkte zusammenlegen, sortieren, meshopt + gzip
// Mit Abweichungen bekommt jedes groessere Teil zusaetzliche, grobe Dreieckslisten fuer die Ferne (gleiche Punkte, siehe src/netze.js: weitDazu)
import {createRequire} from 'module';import fs from 'fs';import zlib from 'zlib';
const req=createRequire((process.env.NODE_ORT||process.cwd())+'/x.js'),{MeshoptEncoder:E,MeshoptSimplifier:Q}=req('meshoptimizer');await E.ready;await Q.ready;
const [,,ein,aus,grob]=process.argv,GROB=grob?grob.split(',').map(Number):[],kopf=JSON.parse(fs.readFileSync(ein+'.json')),b=fs.readFileSync(ein+'.roh'),ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);let o=0;const K=[],D=[];let l=0,vn=0,tn=0;
const leg=u=>{const e=[l,u.length];D.push(Buffer.from(u));l+=u.length;const p=(4-l%4)%4;if(p){D.push(Buffer.alloc(p));l+=p}return e};
// grobe Liste: Schicht und Art (X[0], X[1]) duerfen sich nie mischen, darum sind Punkte an solchen Grenzen geschuetzt
const fern=(J,n,P,N,U,C,X,s,us,e)=>{const p=new Float32Array(n*3),a=new Float32Array(n*10),l=new Uint8Array(n),o=new Map();for(let v=0;v<n;v++){for(let k=0;k<3;k++){p[v*3+k]=P[v*4+k]/65535*s;a[v*10+k]=N[v*4+k]/127;a[v*10+5+k]=C[v*4+k]/127.5}a[v*10+3]=U[v*2]/65535*us[0];a[v*10+4]=U[v*2+1]/65535*us[1];a[v*10+8]=C[v*4+3]/255;a[v*10+9]=X[v*4+2]/255;const h=P[v*4]*4294967296+P[v*4+1]*65536+P[v*4+2],q=X[v*4]*256+X[v*4+1],z=o.get(h);if(!z)o.set(h,[q,false,[v]]);else{z[2].push(v);if(z[0]!==q)z[1]=true}}
 for(const [,g,vs] of o.values())if(g)for(const v of vs)l[v]=2;
 const [r]=Q.simplifyWithAttributes(J,p,3,a,10,[.03,.03,.03,.1,.1,.12,.12,.12,.12,.12],l,0,e,['ErrorAbsolute','Prune','Permissive']),z=new Uint32Array(r),[m]=E.reorderMesh(z,true,false),w=new Uint32Array(n);for(let v=0;v<n;v++)if(m[v]<n)w[m[v]]=v;return z.map(v=>w[v])};
let gn=0;for(const t of kopf){
 const F=16,a=new Float32Array(ab,o,t.nv*F);o+=t.nv*F*4;const I=new Uint32Array(ab,o,t.ni);o+=t.ni*4;
 const mi=[1e9,1e9,1e9],ma=[-1e9,-1e9,-1e9],um=[1e9,1e9],uM=[-1e9,-1e9];for(let i=0;i<t.nv;i++){for(let k=0;k<3;k++){const v=a[i*F+k];mi[k]=Math.min(mi[k],v);ma[k]=Math.max(ma[k],v)}for(let k=0;k<2;k++){const v=a[i*F+6+k];um[k]=Math.min(um[k],v);uM[k]=Math.max(uM[k],v)}}
 const s=Math.max(ma[0]-mi[0],ma[1]-mi[1],ma[2]-mi[2],1e-6),us=[Math.max(uM[0]-um[0],1e-6),Math.max(uM[1]-um[1],1e-6)],map=new Map(),rem=new Uint32Array(t.nv),P=[],N=[],U=[],C=[],X=[];let n=0;
 const q=(v,m)=>Math.max(0,Math.min(m,Math.round(v*m)));
 for(let i=0;i<t.nv;i++){const e=i*F,p=[0,1,2].map(k=>q((a[e+k]-mi[k])/s,65535)),nn=[0,1,2].map(k=>Math.max(-127,Math.min(127,Math.round(a[e+3+k]*127)))),u=[0,1].map(k=>q((a[e+6+k]-um[k])/us[k],65535)),c=[q(a[e+8]/2,255),q(a[e+9]/2,255),q(a[e+10]/2,255),q(a[e+11],255)],x=[a[e+13]|0,a[e+14]|0,q(Math.sqrt(a[e+12]),255),q(a[e+15],255)];p.push(0);
  const h=p.join()+'|'+nn.join()+'|'+u.join()+'|'+c.join()+'|'+x.join();let v=map.get(h);if(v===undefined){v=n++;map.set(h,v);P.push(...p);N.push(...nn,0);U.push(...u);C.push(...c);X.push(...x)}rem[i]=v}
 let J=[];for(let i=0;i<t.ni;i+=3){const x=rem[I[i]],y=rem[I[i+1]],z=rem[I[i+2]];if(x!==y&&y!==z&&x!==z)J.push(x,y,z)}J=new Uint32Array(J);
 const [re,uq]=E.reorderMesh(J,true,true);const um2=(A,T,w)=>{const r=new T(uq*w);for(let i=0;i<n;i++){const z=re[i];if(z<uq)for(let k=0;k<w;k++)r[z*w+k]=A[i*w+k]}return new Uint8Array(r.buffer)};
 const st=[[um2(P,Uint16Array,4),8],[um2(N,Int8Array,4),4],[um2(U,Uint16Array,2),4],[um2(C,Uint8Array,4),4],[um2(X,Uint8Array,4),4]];
 const {name,nv,ni,...rest}=t,kurz=uq<65536,ixb=j=>leg(E.encodeIndexBuffer(kurz?new Uint8Array(new Uint16Array(j).buffer):new Uint8Array(j.buffer),j.length,kurz?2:4));
 if(GROB.length&&J.length>900){const l=(b,T)=>new T(b.buffer),[p_,n_,u_,c_,x_]=[l(st[0][0],Uint16Array),l(st[1][0],Int8Array),l(st[2][0],Uint16Array),st[3][0],st[4][0]];rest.g=GROB.map(e=>fern(J,uq,p_,n_,u_,c_,x_,s,us,e)).map(j=>(gn+=j.length/3,[j.length,ixb(j)]))}
 K.push({name,...rest,n:uq,i:J.length,mi:mi.map(v=>+v.toFixed(5)),s,um,us,b:st.map(([u,w])=>leg(E.encodeVertexBuffer(u,uq,w))),ib:ixb(J)});vn+=uq;tn+=J.length/3}
const kj=Buffer.from(JSON.stringify(K)),h=Buffer.alloc(4);h.writeUInt32LE(kj.length);const g=zlib.gzipSync(Buffer.concat([h,kj,...D]),{level:9});fs.writeFileSync(aus+'.gz',g);console.log(aus,'Punkte',vn,'Dreiecke',tn,...(gn?['+ grob',gn]:[]),Math.round(g.length/1024)+' KB');
