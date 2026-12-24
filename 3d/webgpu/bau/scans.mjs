// Vereinfacht die gescannten CC0-Modelle (Poly Haven) und legt sie als Rohnetze ab: scan_roh/<name>.json/.bin (P,N,UV,I)
import {createRequire} from 'module';import fs from 'fs';
const req=createRequire((process.env.NODE_ORT||process.cwd())+'/x.js'),{NodeIO}=req('@gltf-transform/core'),{ALL_EXTENSIONS}=req('@gltf-transform/extensions'),{MeshoptSimplifier:M}=req('meshoptimizer');await M.ready;M.useExperimentalFeatures=true;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);fs.mkdirSync('scan_roh',{recursive:true});
// name: [Quelle, Filter auf Material/Knoten, Zieldreiecke, Fehler (Anteil), Gewicht uv]
const L=process.env.LISTE?JSON.parse(fs.readFileSync(process.env.LISTE)).map(([a,b,c,d,e])=>[a,b,new RegExp(c),d,e]):[
 ['gross_rumpf','dutch_ship_large_01',/hull/,34000,.004],['gross_takel','dutch_ship_large_01',/rigging/,11500,.01],['gross_segel','dutch_ship_large_01',/sails/,3200,.01],
 ['mittel_rumpf','dutch_ship_medium',/hull/,9000,.01],['mittel_takel','dutch_ship_medium',/rigging/,5000,.02],['mittel_segel','dutch_ship_medium',/sails/,1500,.02],
 ['klippe','coastal_cliff_02',/./,17000,.02],['fels5','coast_rocks_05',/./,700,.09],['fels2','coast_land_rocks_02',/./,950,.10],['fels3','coast_land_rocks_03',/./,950,.10],
 ['fass1','wooden_barrels_01',/barrel01/,800,.06],['fass2','wooden_barrels_01',/barrel02/,800,.06],['kiste1','wooden_crate_01',/./,480,.05],['kiste2','wooden_crate_02',/./,480,.05],['eimer','wooden_bucket_01',/./,420,.06],['truhe','treasure_chest',/./,3600,.01],['boje','ocean_buoy',/./,2600,.02],['ring','lifebuoy',/./,700,.02],['kanone','cannon_01',/./,1600,.05],
];
// Taue (lange, duenne Einzelteile, im Original nur einseitige Baender) herausnehmen: scan_roh/<name>_taue.json = [[Radius, x,y,z, ...Mittellinie], ...].
// scan.js zeichnet sie als Baender, die sich zur Kamera drehen. Ergebnis: Dreiecke ohne Taue
function taue(ind,pos,N,name){
 const ort=new Map(),w=new Uint32Array(pos.length/3);for(let i=0;i<w.length;i++){const k=[0,1,2].map(j=>Math.round(pos[i*3+j]*1e4)).join();if(!ort.has(k))ort.set(k,ort.size);w[i]=ort.get(k)}
 const ur=new Uint32Array(ort.size).map((_,i)=>i),wz=i=>{while(ur[i]!==i)i=ur[i]=ur[ur[i]];return i};for(let i=0;i<ind.length;i+=3){ur[wz(w[ind[i]])]=wz(w[ind[i+1]]);ur[wz(w[ind[i+1]])]=wz(w[ind[i+2]])}
 // gemeinsame runde Normalen je Ort: der Shader verdickt ferne Taue entlang der Normale, Seite fuer Seite getrennt ginge das nicht
 const G=new Float64Array(ort.size*3),h=(i,j)=>[0,1,2].map(k=>pos[j*3+k]-pos[i*3+k]),lg=a=>Math.hypot(...a)||1e-9;
 for(let i=0;i<ind.length;i+=3){const t=[ind[i],ind[i+1],ind[i+2]],e=h(t[0],t[1]),f=h(t[0],t[2]),n=[e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0]],l=lg(n);for(let c=0;c<3;c++){const u=h(t[c],t[(c+1)%3]),v=h(t[c],t[(c+2)%3]),wi=Math.acos(Math.max(-1,Math.min(1,(u[0]*v[0]+u[1]*v[1]+u[2]*v[2])/(lg(u)*lg(v)))));for(let k=0;k<3;k++)G[w[t[c]]*3+k]+=n[k]/l*wi}}
 for(let i=0;i<w.length;i++){const g=[0,1,2].map(k=>G[w[i]*3+k]),l=lg(g);if(l>1e-4)for(let k=0;k<3;k++)N[i*3+k]=g[k]/l}
 const T=new Map();for(let i=0;i<ind.length;i+=3){const k=wz(w[ind[i]]);if(!T.has(k))T.set(k,[]);T.get(k).push(ind[i],ind[i+1],ind[i+2])}
 const seil=[],rest=[];let n=0;for(const t of T.values()){const p=t.map(i=>[pos[i*3],pos[i*3+1],pos[i*3+2]]),ab=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]),fern=a=>p.reduce((m,x)=>ab(a,x)>ab(a,m)?x:m,p[0]),a=fern(p[0]),b=fern(a),l=ab(a,b),d=b.map((x,k)=>(x-a[k])/l);
  let quer=0;for(const x of p){const s=(x[0]-a[0])*d[0]+(x[1]-a[1])*d[1]+(x[2]-a[2])*d[2];quer=Math.max(quer,Math.hypot(...x.map((v,k)=>v-a[k]-d[k]*s)))}
  if(!(l>.45&&quer<l*.32)){rest.push(...t);continue}
  // Mittellinie: Punkte gleicher Lage entlang des Taus zusammenfassen, dann ueberfluessige Zwischenpunkte weglassen
  const q=[...new Map(p.map(x=>[x.map(v=>Math.round(v*1e4)).join(),x])).values()].map(x=>[(x[0]-a[0])*d[0]+(x[1]-a[1])*d[1]+(x[2]-a[2])*d[2],x]).sort((x,y)=>x[0]-y[0]),g=[];
  for(const [s,x] of q){const z=g.at(-1);if(z&&s-z.s<.05){z.p.push(x);z.s=s}else g.push({s,p:[x]})}
  if(g.length<2){rest.push(...t);continue}
  const c=g.map(z=>[0,1,2].map(k=>z.p.reduce((m,x)=>m+x[k],0)/z.p.length)),rr=g.map((z,i)=>Math.max(...z.p.map(x=>ab(x,c[i])))).sort((x,y)=>x-y),ra=rr[g.length>>1];
  if(ra>.05||rr.at(-1)>.10){rest.push(...t);continue}   // Masten, Rahen, Bloecke
  const duenn=(i,j)=>{let w=0,m=0;const L=ab(c[i],c[j]);for(let k=i+1;k<j;k++){const u=[0,1,2].map(e=>(c[j][e]-c[i][e])/L),s=[0,1,2].reduce((m,e)=>m+(c[k][e]-c[i][e])*u[e],0),h=Math.hypot(...[0,1,2].map(e=>c[k][e]-c[i][e]-u[e]*s));if(h>m){m=h;w=k}}return m>.025?[...duenn(i,w),...duenn(w,j)]:[c[j]]};
  const li=[c[0],...duenn(0,c.length-1)];if(seil.some(o=>o.li.length&&(ab(o.li[0],li[0])<.02&&ab(o.li.at(-1),li.at(-1))<.02||ab(o.li[0],li.at(-1))<.02&&ab(o.li.at(-1),li[0])<.02)))continue;
  seil.push({r:Math.max(.008,Math.min(.04,ra)),li})}
 fs.writeFileSync(`scan_roh/${name}_taue.json`,JSON.stringify(seil.map(o=>[o.r,...o.li.flat()].map(v=>+v.toFixed(3)))));
 console.log('   Taue',seil.length,'Abschnitte',seil.reduce((m,o)=>m+o.li.length-1,0),'Radius',Math.min(...seil.map(o=>o.r)).toFixed(3),'bis',Math.max(...seil.map(o=>o.r)).toFixed(3),'Rest',rest.length/3);return rest}
const nur=process.argv.slice(2);
for(const [name,q,f,ziel,err] of L){if(nur.length&&!nur.includes(name))continue;
 const d='ph/'+q,doc=await io.read(d+'/'+fs.readdirSync(d).find(x=>x.endsWith('.gltf')));const P=[],N=[],U=[],I=[];let n=0;
 for(const nd of doc.getRoot().listNodes()){const me=nd.getMesh();if(!me)continue;const m=nd.getWorldMatrix();
  for(const p of me.listPrimitives()){if(!f.test((p.getMaterial()?.getName()||'')+' @'+nd.getName()))continue;const a=p.getAttribute('POSITION'),b=p.getAttribute('NORMAL'),c=p.getAttribute('TEXCOORD_0'),ix=p.getIndices(),v=[0,0,0],w=[0,0,0],u=[0,0],k=a.getCount();
   for(let i=0;i<k;i++){a.getElement(i,v);b.getElement(i,w);c.getElement(i,u);P.push(m[0]*v[0]+m[4]*v[1]+m[8]*v[2]+m[12],m[1]*v[0]+m[5]*v[1]+m[9]*v[2]+m[13],m[2]*v[0]+m[6]*v[1]+m[10]*v[2]+m[14]);const x=m[0]*w[0]+m[4]*w[1]+m[8]*w[2],y=m[1]*w[0]+m[5]*w[1]+m[9]*w[2],z=m[2]*w[0]+m[6]*w[1]+m[10]*w[2],l=Math.hypot(x,y,z)||1;N.push(x/l,y/l,z/l);U.push(u[0],u[1])}
   const s=ix.getArray();for(let i=0;i<s.length;i++)I.push(s[i]+n);n+=k}}
 if(!n){console.log(name,'nichts gefunden');continue}
 let pos=new Float32Array(P),at=new Float32Array(n*5),ind=new Uint32Array(I);if(/takel/.test(name))ind=new Uint32Array(taue(ind,pos,N,name));for(let i=0;i<n;i++){at[i*5]=N[i*3];at[i*5+1]=N[i*3+1];at[i*5+2]=N[i*3+2];at[i*5+3]=U[i*2];at[i*5+4]=U[i*2+1]}
 const roh=ind.length/3;let [r,e]=M.simplifyWithAttributes(ind,pos,3,at,5,[.35,.35,.35,1.2,1.2],null,ziel*3,err,[]);let art='';
 if(r.length/3>ziel*1.25){const seil=/takel/.test(name),q2=M.simplifyWithAttributes(ind,pos,3,at,5,seil?[.2,.2,.2,.6,.6]:[.15,.15,.15,1,1],null,ziel*3,err*(seil?3:4),seil?['Prune','Permissive']:['Prune']);if(q2[0].length<r.length){[r,e]=q2;art=' (nachgiebig)'}}
 const um=new Map(),ids=[],o=new Uint32Array(r.length);r.forEach((v,i)=>{if(!um.has(v)){um.set(v,ids.length);ids.push(v)}o[i]=um.get(v)});
 const F=new Float32Array(ids.length*8);const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];ids.forEach((v,i)=>{for(let k=0;k<3;k++){F[i*8+k]=pos[v*3+k];F[i*8+3+k]=N[v*3+k];lo[k]=Math.min(lo[k],pos[v*3+k]);hi[k]=Math.max(hi[k],pos[v*3+k])}F[i*8+6]=U[v*2];F[i*8+7]=U[v*2+1]});
 fs.writeFileSync(`scan_roh/${name}.bin`,Buffer.concat([Buffer.from(F.buffer),Buffer.from(o.buffer)]));fs.writeFileSync(`scan_roh/${name}.json`,JSON.stringify({nv:ids.length,ni:o.length,lo,hi,quelle:q}));
 console.log(name.padEnd(13),roh,'->',o.length/3,'Fehler',e.toFixed(4)+art,'Punkte',ids.length,'Mass',hi.map((h,k)=>(h-lo[k]).toFixed(1)).join('x'),'unten',lo[1].toFixed(2))}
