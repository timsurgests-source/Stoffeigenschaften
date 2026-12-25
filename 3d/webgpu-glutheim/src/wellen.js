// Meereswellen: Wellenspektrum -> inverse FFT auf der Grafikkarte (Compute-Shader), 3 Groessenstufen
import * as T from 'three/webgpu';
import {Fn,vec2,vec4,float,uint,uvec2,int,cos,sin,storage,instancedArray,workgroupArray,workgroupBarrier,workgroupId,localId,globalId,textureStore,texture,uniform,dot} from 'three/tsl';
import {W,U,zufall} from './welt.js';
export const N=256,LOG=8;
export const STUFEN=[{L:109,von:0,bis:1.9,dreh:0,lam:1.0},{L:22.7,von:1.9,bis:10.5,dreh:.62,lam:.9},{L:4.9,von:10.5,bis:1e9,dreh:-.41,lam:.6}];
export const wellen={disp:[],stei:[]};
export function wellenBau(){
 const g=9.81,V=5.2,Lw=V*V/g,wr=Math.PI*.045,rnd=zufall(5),gau=()=>{let u=0;while(!u)u=rnd();return Math.sqrt(-2*Math.log(u))*Math.cos(6.28318*rnd())};
 const P=(kx,kz)=>{const k=Math.hypot(kx,kz);if(k<1e-6)return 0;const c=(kx*Math.cos(wr)+kz*Math.sin(wr))/k;const r=c>0?.18+.82*c*c:.18*.55;return Math.exp(-1/(k*Lw*k*Lw))/Math.pow(k,3.72)*r*Math.exp(-Math.pow(k*.006,2))};
 let s2=0,m2=0;const roh=STUFEN.map(s=>{const dk=2*Math.PI/s.L,a=new Float32Array(N*N*2),co=Math.cos(s.dreh),si=Math.sin(s.dreh);
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){const u=(i<N/2?i:i-N)*dk,v=(j<N/2?j:j-N)*dk,k=Math.hypot(u,v),q=(j*N+i)*2;if(k<s.von||k>=s.bis)continue;
   const p=P(u*co-v*si,u*si+v*co)*dk*dk;s2+=p;m2+=p*k*k;const m=Math.sqrt(p/2)*Math.SQRT1_2;a[q]=gau()*m;a[q+1]=gau()*m}return a});
 const ziel=.085,f=ziel/Math.sqrt(s2);wellen.info={hoehe:ziel,mss:m2*f*f};
 // Startspektrum: h0(k) und konjugiertes h0(-k)
 const n3=STUFEN.length,H0=new Float32Array(N*N*4*n3),K=new Float32Array(N*N*4*n3);
 STUFEN.forEach((s,c)=>{const dk=2*Math.PI/s.L,a=roh[c];for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=(j*N+i),r=(((N-j)%N)*N+(N-i)%N),o=(c*N*N+q)*4;H0[o]=a[q*2]*f;H0[o+1]=a[q*2+1]*f;H0[o+2]=a[r*2]*f;H0[o+3]=-a[r*2+1]*f;
  const u=(i<N/2?i:i-N)*dk,v=(j<N/2?j:j-N)*dk,k=Math.hypot(u,v);K[o]=u;K[o+1]=v;K[o+2]=k;K[o+3]=Math.sqrt(g*k*Math.tanh(k*4.5)+.000074*k*k*k)}});
 const ges=N*N*n3,h0=instancedArray(H0,'vec4'),kk=instancedArray(K,'vec4'),A=instancedArray(ges,'vec4'),C=instancedArray(ges,'vec2');
 const cm=(a,b)=>vec2(a.x.mul(b.x).sub(a.y.mul(b.y)),a.x.mul(b.y).add(a.y.mul(b.x)));
 const spektrum=Fn(()=>{
  const i=globalId.x,k=kk.element(i).toVar(),h=h0.element(i).toVar(),p=k.w.mul(U.zeit),e=vec2(cos(p),sin(p)).toVar();
  const hk=cm(h.xy,e).add(cm(h.zw,vec2(e.x,e.y.negate()))).toVar(),ik=float(1).div(k.z.max(1e-5)),mi=vec2(hk.y,hk.x.negate()).toVar(); // mi = -i*h
  const Dx=mi.mul(k.x.mul(ik)),Dz=mi.mul(k.y.mul(ik)),tr=hk.mul(k.z),Sx=mi.mul(k.x.negate()),Sz=mi.mul(k.y.negate());
  const mitI=(a,b)=>vec2(a.x.sub(b.y),a.y.add(b.x)); // a + i*b
  A.element(i).assign(vec4(mitI(hk,Dx),mitI(Dz,tr)));C.element(i).assign(mitI(Sx,Sz));
 })().computeKernel([64]);
 const fft=(senk)=>Fn(()=>{
  const a=workgroupArray('vec4',N),c=workgroupArray('vec2',N),z=workgroupId.x,l=localId.x;
  const ort=n=>senk?z.div(N).mul(N*N).add(n.mul(N)).add(z.mod(N)):z.mul(N).add(n);
  const rev=x=>{let r=uint(0);for(let b=0;b<LOG;b++)r=r.bitOr(x.shiftRight(b).bitAnd(1).shiftLeft(LOG-1-b));return r};
  for(let m=0;m<N/64;m++){const n=l.add(64*m).toVar(),r=rev(n).toVar(),o=ort(n).toVar();a.element(r).assign(A.element(o));c.element(r).assign(C.element(o))}
  workgroupBarrier();
  for(let s=0;s<LOG;s++){const h=1<<s;for(let m=0;m<2;m++){
    const b=l.add(64*m).toVar(),j=b.bitAnd(h-1).toVar(),i0=b.shiftRight(s).shiftLeft(s+1).bitOr(j).toVar(),i1=i0.add(h).toVar(),w=float(j).mul(Math.PI/h).toVar(),cs=cos(w).toVar(),sn=sin(w).toVar();
    const q=a.element(i1).toVar(),t=vec4(q.x.mul(cs).sub(q.y.mul(sn)),q.x.mul(sn).add(q.y.mul(cs)),q.z.mul(cs).sub(q.w.mul(sn)),q.z.mul(sn).add(q.w.mul(cs))).toVar(),p=a.element(i0).toVar();
    a.element(i0).assign(p.add(t));a.element(i1).assign(p.sub(t));
    const q2=c.element(i1).toVar(),t2=vec2(q2.x.mul(cs).sub(q2.y.mul(sn)),q2.x.mul(sn).add(q2.y.mul(cs))).toVar(),p2=c.element(i0).toVar();
    c.element(i0).assign(p2.add(t2));c.element(i1).assign(p2.sub(t2))}
   workgroupBarrier()}
  for(let m=0;m<N/64;m++){const n=l.add(64*m).toVar(),o=ort(n).toVar();A.element(o).assign(a.element(n));C.element(o).assign(c.element(n))}
 })().computeKernel([64]);
 const waag=fft(false),senk=fft(true);
 const neu=n=>{const t=new T.StorageTexture(N,N);t.name=n;t.type=T.HalfFloatType;t.format=T.RGBAFormat;t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;return t};
 const aus=STUFEN.map((s,c)=>{
  const d=neu('Wellen Lage '+c),e=neu('Wellen Neigung '+c);d.minFilter=T.LinearFilter;d.generateMipmaps=false;d.mipmapsAutoUpdate=false;e.minFilter=T.LinearMipmapLinearFilter;e.generateMipmaps=true;e.anisotropy=4;
  wellen.disp.push(d);wellen.stei.push(e);const co=Math.cos(s.dreh),si=Math.sin(s.dreh);
  return Fn(()=>{const p=globalId.xy,o=p.y.mul(N).add(p.x).add(c*N*N).toVar(),a=A.element(o).toVar(),b=C.element(o).toVar();
   // Verschiebung und Neigung zurueck in Weltrichtung drehen
   const D=vec2(a.y,a.z).mul(s.lam),D2=vec2(D.x.mul(co).sub(D.y.mul(si)),D.x.mul(si).add(D.y.mul(co))),S2=vec2(b.x.mul(co).sub(b.y.mul(si)),b.x.mul(si).add(b.y.mul(co))).toVar();
   textureStore(d,uvec2(p),vec4(D2.x,a.x,D2.y,a.w));textureStore(e,uvec2(p),vec4(S2,dot(S2,S2),a.w))
  })().computeKernel([8,8])});
 const R=W.R;let nr=0;
 wellen.rechne=()=>{R.compute(spektrum,[ges/64,1,1]);R.compute(waag,[N*n3,1,1]);R.compute(senk,[N*n3,1,1]);for(const k of aus)R.compute(k,[N/8,N/8,1])};
 wellen.uv=(xz,c)=>{const s=STUFEN[c],co=Math.cos(s.dreh),si=Math.sin(s.dreh);return vec2(xz.x.mul(co).add(xz.y.mul(si)),xz.y.mul(co).sub(xz.x.mul(si))).div(s.L)};
 W.takt.push(()=>wellen.rechne());
}
