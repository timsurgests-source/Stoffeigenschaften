// node packen.mjs <roh ohne Endung> <ziel.netz> [fehler] [nah] : quantisieren, doppelte Punkte zusammenlegen, sortieren, meshopt + gzip
// fehler (m): zusaetzlich eine sparsame Fassung fuer die Ferne, als zweiter Abschnitt im selben Index (gleiche Punkte)
// nah (m): so weit darf auch die nahe Fassung abweichen (0.004 = 4 mm, spart ein Achtel der Dreiecke, ohne dass man es sieht)
import {createRequire} from 'module';import fs from 'fs';import zlib from 'zlib';
const req=createRequire((process.env.NODE_ORT||process.cwd())+'/x.js'),{MeshoptEncoder:E,MeshoptSimplifier:Q}=req('meshoptimizer');await E.ready;await Q.ready;
const [,,ein,aus,fehler,nah]=process.argv,kopf=JSON.parse(fs.readFileSync(ein+'.json')),b=fs.readFileSync(ein+'.roh'),ab=b.buffer.slice(b.byteOffset,b.byteOffset+b.length);let o=0;const K=[],D=[];let l=0,vn=0,tn=0,fn=0;
const leg=u=>{const e=[l,u.length];D.push(Buffer.from(u));l+=u.length;const p=(4-l%4)%4;if(p){D.push(Buffer.alloc(p));l+=p}return e};
for(const t of kopf){
 const F=16,a=new Float32Array(ab,o,t.nv*F);o+=t.nv*F*4;const li=t.licht?new Uint8Array(ab,o,t.nv*18):null;if(li)o+=t.nv*18+(4-t.nv*18%4)%4;   // Stadtteile: 6 Lichtfarben je Punkt
 const I=new Uint32Array(ab,o,t.ni);o+=t.ni*4;
 const mi=[1e9,1e9,1e9],ma=[-1e9,-1e9,-1e9],um=[1e9,1e9],uM=[-1e9,-1e9];for(let i=0;i<t.nv;i++){for(let k=0;k<3;k++){const v=a[i*F+k];mi[k]=Math.min(mi[k],v);ma[k]=Math.max(ma[k],v)}for(let k=0;k<2;k++){const v=a[i*F+6+k];um[k]=Math.min(um[k],v);uM[k]=Math.max(uM[k],v)}}
 const s=Math.max(ma[0]-mi[0],ma[1]-mi[1],ma[2]-mi[2],1e-6),us=[Math.max(uM[0]-um[0],1e-6),Math.max(uM[1]-um[1],1e-6)],map=new Map(),rem=new Uint32Array(t.nv),P=[],N=[],U=[],C=[],X=[],Q_=[];let n=0;
 const q=(v,m)=>Math.max(0,Math.min(m,Math.round(v*m)));
 for(let i=0;i<t.nv;i++){const e=i*F,p=[0,1,2].map(k=>q((a[e+k]-mi[k])/s,65535)),nn=[0,1,2].map(k=>Math.max(-127,Math.min(127,Math.round(a[e+3+k]*127)))),u=[0,1].map(k=>q((a[e+6+k]-um[k])/us[k],65535)),c=[q(a[e+8]/2,255),q(a[e+9]/2,255),q(a[e+10]/2,255),q(a[e+11],255)],x=[a[e+13]|0,a[e+14]|0,li?a[e+12]|0:q(Math.sqrt(a[e+12]),255),q(a[e+15],255)],le=li?li.subarray(i*18,i*18+18):[];p.push(0);
  const h=p.join()+'|'+nn.join()+'|'+u.join()+'|'+c.join()+'|'+x.join()+'|'+le.join();let v=map.get(h);if(v===undefined){v=n++;map.set(h,v);P.push(...p);N.push(...nn,0);U.push(...u);C.push(...c);X.push(...x);if(li)Q_.push(...le,0,0)}rem[i]=v}
 let J=[];for(let i=0;i<t.ni;i+=3){const x=rem[I[i]],y=rem[I[i+1]],z=rem[I[i+2]];if(x!==y&&y!==z&&x!==z)J.push(x,y,z)}J=new Uint32Array(J);
 let Jf=null;if(fehler&&J.length>4500){const p=new Float32Array(n*3),z=new Float32Array(n*8);for(let i=0;i<n;i++){for(let k=0;k<3;k++){p[i*3+k]=P[i*4+k]/65535*s;z[i*8+k]=N[i*4+k]/127}z[i*8+3]=C[i*4+3]/255;if(li){let m=0;for(let k=0;k<18;k++)m=Math.max(m,Q_[i*20+k]);z[i*8+4]=m/255}else z[i*8+4]=X[i*4+2]/255;z[i*8+5]=C[i*4]/127.5;for(let k=0;k<2;k++)z[i*8+6+k]=U[i*2+k]/65535*us[k]}
  if(nah)J=Q.simplifyWithAttributes(J,p,3,z,8,[.04,.04,.04,.2,.4,.1,.3,.3],null,0,+nah,['ErrorAbsolute'])[0].slice();
  Jf=Q.simplifyWithAttributes(J,p,3,z,8,[.02,.02,.02,.2,.4,.1,0,0],null,0,+fehler,['ErrorAbsolute','Prune'])[0];if(Jf.length>J.length*.8)Jf=null}   // Gewichte: Richtung, Verschattung, Lampenlicht, Farbe, Lage der Oberflaeche
 const [re,uq]=E.reorderMesh(J,true,true);if(Jf){const c=Jf.slice(),[r2]=E.reorderMesh(c,true,true),iv=new Uint32Array(n);for(const v of Jf)iv[r2[v]]=v;const g=new Uint32Array(J.length+c.length);g.set(J);c.forEach((v,i)=>{g[J.length+i]=re[iv[v]]});Jf=c.length;J=g}const um2=(A,T,w)=>{const r=new T(uq*w);for(let i=0;i<n;i++){const z=re[i];if(z<uq)for(let k=0;k<w;k++)r[z*w+k]=A[i*w+k]}return new Uint8Array(r.buffer)};
 const st=[[um2(P,Uint16Array,4),8],[um2(N,Int8Array,4),4],[um2(U,Uint16Array,2),4],[um2(C,Uint8Array,4),4],[um2(X,Uint8Array,4),4],...(li?[[um2(Q_,Uint8Array,20),20]]:[])];
 const {name,nv,ni,...rest}=t,kurz=uq<65536;K.push({name,...rest,n:uq,i:J.length-(Jf||0),...(Jf&&{f:Jf}),mi:mi.map(v=>+v.toFixed(5)),s,um,us,b:st.map(([u,w])=>leg(E.encodeVertexBuffer(u,uq,w))),ib:leg(E.encodeIndexBuffer(kurz?new Uint8Array(new Uint16Array(J).buffer):new Uint8Array(J.buffer),J.length,kurz?2:4))});vn+=uq;tn+=(J.length-(Jf||0))/3;fn+=(Jf||J.length)/3}
const kj=Buffer.from(JSON.stringify(K)),h=Buffer.alloc(4);h.writeUInt32LE(kj.length);const g=zlib.gzipSync(Buffer.concat([h,kj,...D]),{level:9});fs.writeFileSync(aus+'.gz',g);console.log(aus,'Punkte',vn,'Dreiecke',tn,...(fehler?['fern',fn]:[]),Math.round(g.length/1024)+' KB');
