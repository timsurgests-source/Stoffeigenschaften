// Wegsuche ohne Browser pruefen: Laufkarte + Hoehen laden, Wege zwischen allen Zielen suchen, Punkte pruefen
import fs from 'fs';import os from 'os';import zlib from 'zlib';
const Q=new URL('../../',import.meta.url).pathname,lies=n=>fs.readFileSync(fs.existsSync(Q+'assets/'+n)?Q+'assets/'+n:Q+'../webgpu/assets/'+n),karte=zlib.gunzipSync(lies('karte.gz')),v=new Uint16Array(new Uint8Array(karte).buffer,0,1<<20);
const inf=JSON.parse(lies('gelaende/gelaende.json')),hb=zlib.gunzipSync(lies('gelaende/hoehe.bin.gz')),N=inf.n,H=new Float32Array(N*N);for(let j=0;j<N;j++){let w=0;for(let i=0;i<N;i++){const q=j*N+i;w=(w+hb[q]+(hb[N*N+q]<<8))&65535;H[q]=inf.min+w/65535*(inf.max-inf.min)}}
const hoehe=(x,z)=>{let u=(x+128)*2,w=(z+128)*2;u=u<0?0:u>N-1.001?N-1.001:u;w=w<0?0:w>N-1.001?N-1.001:w;const i=u|0,j=w|0,a=u-i,b=w-j,q=j*N+i;return(H[q]*(1-a)+H[q+1]*a)*(1-b)+(H[q+N]*(1-a)+H[q+N+1]*a)*b};
let k=fs.readFileSync(Q+'src/karte.js','utf8').replace(/import .*\n/g,'').replace(/export async function karteLaden.*\n/,'');
const T=fs.mkdtempSync(os.tmpdir()+'/weg-');fs.writeFileSync(T+'/_karte.mjs','export let hoehe;export const setz=(f,v)=>{hoehe=f;karte.v=v};'+k);
fs.writeFileSync(T+'/_weg.mjs',fs.readFileSync(Q+'src/weg.js','utf8').replace("'./karte.js'","'./_karte.mjs'"));
const K=await import('file://'+T+'/_karte.mjs');K.setz(hoehe,v);const {weg}=await import('file://'+T+'/_weg.mjs');
// Ziele aus src/orte.js: Ort und wie nah man heran muss (wie in spiel.js)
const o=await import('file://'+Q+'src/orte.js'),stadt=JSON.parse(lies('stadt.json')),O={start:[o.START[0],o.START[1],1.7]};
for(const l of o.LEUTE)O[l.id]=[l.x,l.z,2.9];for(const h in o.HAEUSER){const t=stadt.tueren[h];O['Tuer '+h]=[t[0]+t[3]*1.1,t[2]+t[4]*1.1,.9]}for(const h of o.SCHILDER)O[h.n]=[h.x+h.d[0]*1.5,h.z+h.d[1]*1.5,.9];
o.TRUHEN.forEach((h,i)=>O['Truhe '+i]=[h.x+h.d[0],h.z+h.d[1],1]);for(const m of o.MON)O[m.sp]=[m.x,m.z,m.selten?1.7:3.2];for(const a of o.ALLTAG){const p=a.p(stadt);O['Alltag '+a.id]=[p[0],p[2],a.r||2.2]}
// vom Start zu jedem Ziel und zurueck, dazu von jedem Ziel (dort, wo der Weg hin aufhoert) zu fuenf anderen
const L=Object.entries(O),n=L.length;let schlecht=0,mx=0,zahl=0,su=0;
const pruef=([a,p],[b,q])=>{const t=performance.now(),w=weg(...(p[3]||p).slice(0,2),q[0],q[1],Math.min(q[2],1.6)),ms=performance.now()-t;mx=Math.max(mx,ms);su+=ms;zahl++;const e=w&&w.at(-1),r=w?Math.hypot(e[0]-q[0],e[1]-q[1]):99;if(e&&!q[3])q[3]=e;if(r>q[2]){schlecht++;console.log(a,'->',b,w?'endet '+r.toFixed(1)+' m davor (noetig '+q[2]+')':'kein Weg')}};
for(let i=1;i<n;i++){pruef(L[0],L[i]);pruef(L[i],L[0]);for(let k=1;k<=5;k++){const j=1+(i*7+k*11)%(n-1);if(j!==i)pruef(L[i],L[j])}}
console.log('Ziele',n-1,'Wege',zahl,'schlecht',schlecht,'mittlere Suche',(su/zahl).toFixed(0)+' ms, laengste',mx.toFixed(0)+' ms');
