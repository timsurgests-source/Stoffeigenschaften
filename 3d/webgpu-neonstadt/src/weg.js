// Hinlaufen: sucht auf der Laufkarte einen Weg (A* in 0,5-m-Schritten) und zieht ihn danach gerade
import {frei,steh} from './karte.js';
const N=512,Z=new Uint8Array(N*N),H=new Float32Array(N*N),X=i=>i*.5-128+.25;   // Z: 0 = noch nicht geprueft, 1 = frei, 2 = gesperrt
const R=.24,gut=k=>{if(!Z[k]){const x=X(k%N),z=X(k/N|0);let f=frei(x,z);for(let a=0;f&&a<8;a++)f=frei(x+Math.cos(a*Math.PI/4)*R,z+Math.sin(a*Math.PI/4)*R);Z[k]=f?1:2;if(f)H[k]=steh(x,z)}return Z[k]===1};
const zelle=(x,z)=>Math.max(0,Math.min(N-1,Math.floor((x+128)*2)))+N*Math.max(0,Math.min(N-1,Math.floor((z+128)*2)));
function sichtweg(a,b,sperr){const L=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(L/.2);let h=null;for(let i=0;i<=n;i++){const t=i/n,x=a[0]+(b[0]-a[0])*t,z=a[1]+(b[1]-a[1])*t;if(!gut(zelle(x,z))||!frei(x,z)||sperr(x,z))return false;const y=steh(x,z);if(h!==null&&Math.abs(y-h)>.28)return false;h=y}return true}
// liefert Punkte [x,z] vom Start bis auf "nah" Meter ans Ziel heran, oder null. hindernisse: [x,z,r]
export function weg(x0,z0,x1,z1,nah=1.6,hindernisse=[]){
 const sperr=(x,z)=>hindernisse.some(h=>(h[0]-x)**2+(h[1]-z)**2<h[2]*h[2]),kosten=new Float32Array(N*N).fill(1e9),von=new Int32Array(N*N).fill(-1),fest=new Uint8Array(N*N),hk=[],hv=[];
 const rein=(k,v)=>{let i=hk.length;hk.push(k);hv.push(v);while(i){const p=i-1>>1;if(hv[p]<=v)break;hk[i]=hk[p];hv[i]=hv[p];i=p}hk[i]=k;hv[i]=v};
 const raus=()=>{const k=hk[0],lk=hk.pop(),lv=hv.pop(),n=hk.length;if(n){let i=0;for(;;){let c=2*i+1;if(c>=n)break;if(c+1<n&&hv[c+1]<hv[c])c++;if(hv[c]>=lv)break;hk[i]=hk[c];hv[i]=hv[c];i=c}hk[i]=lk;hv[i]=lv}return k};
 let s=zelle(x0,z0);if(!gut(s)){let best=1e9,b=-1;for(let j=-4;j<=4;j++)for(let i=-4;i<=4;i++){const k=s+i+j*N;if(k>=0&&k<N*N&&gut(k)&&i*i+j*j<best){best=i*i+j*j;b=k}}if(b<0)return null;s=b}
 const luft=k=>Math.hypot(X(k%N)-x1,X(k/N|0)-z1);kosten[s]=0;rein(s,luft(s));let ziel=-1,bk=s,bl=luft(s),n=0;
 while(hk.length){const k=raus();if(fest[k])continue;fest[k]=1;const l=luft(k);if(l<bl){bl=l;bk=k}if(l<=nah){ziel=k;break}if(++n>120000)break;const x=k%N,z=k/N|0;
  for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++){if(!dx&&!dz)continue;const u=x+dx,w=z+dz;if(u<0||w<0||u>=N||w>=N)continue;const q=w*N+u;if(fest[q]||!gut(q)||Math.abs(H[q]-H[k])>.55||sperr(X(u),X(w)))continue;if(dx&&dz&&(!gut(z*N+u)||!gut(w*N+x)))continue;
   const c=kosten[k]+(dx&&dz?.7071:.5)*(1+Math.abs(H[q]-H[k]));if(c<kosten[q]-1e-6){kosten[q]=c;von[q]=k;rein(q,c+luft(q))}}}
 if(ziel<0){if(bl>luft(s)-1.5)return null;ziel=bk}   // so nah wie moeglich
 const p=[];for(let k=ziel;k>=0;k=von[k])p.push([X(k%N),X(k/N|0)]);p.push([x0,z0]);p.reverse();
 const aus=[p[0]];let i=0;while(i<p.length-1){let j=Math.min(p.length-1,i+60);while(j>i+1&&!sichtweg(p[i],p[j],sperr))j--;aus.push(p[j]);i=j}
 return aus;
}
