// Vereinfacht die gescannten CC0-Modelle (Poly Haven) und legt sie als Rohnetze ab: scan_roh/<name>.json/.bin (P,N,UV,I)
import {createRequire} from 'module';import fs from 'fs';
const req=createRequire((process.env.NODE_ORT||process.cwd())+'/x.js'),{NodeIO}=req('@gltf-transform/core'),{ALL_EXTENSIONS}=req('@gltf-transform/extensions'),{MeshoptSimplifier:M}=req('meshoptimizer');await M.ready;M.useExperimentalFeatures=true;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);fs.mkdirSync('scan_roh',{recursive:true});
// name: [Quelle, Filter auf Material/Knoten, Zieldreiecke, Fehler (Anteil), Gewicht uv]
const L=process.env.LISTE?JSON.parse(fs.readFileSync(process.env.LISTE)).map(([a,b,c,d,e])=>[a,b,new RegExp(c),d,e]):[
 ['stumpf','tree_stump_01',/./,620,.08],['totholz','dead_tree_trunk_02',/./,820,.06],['block1','rock_09',/./,300,.12],['block2','rock_07',/./,360,.12],['block3','namaqualand_boulder_02',/./,460,.12],
 ['fels5','coast_rocks_05',/./,420,.12],['fels3','coast_land_rocks_03',/./,500,.13],['rundling','boulder_01',/./,420,.12],
 ['kiste1','wooden_crate_01',/./,320,.06],['kiste2','wooden_crate_02',/./,320,.06],['fass3','barrel_03',/./,520,.05],
 ['korb','wicker_basket_01',/./,700,.05],['giesskanne','watering_can_metal_01',/./,700,.05],['holzeimer','wooden_bucket_02',/./,620,.05],['besen','wooden_broom',/./,520,.05],
 ['vase','antique_ceramic_vase_01',/./,460,.04],['katzenstein','concrete_cat_statue',/./,900,.05],['weinfass','wine_barrel_01',/./,700,.05],['krug','jug_01',/./,460,.04],
];
const nur=process.argv.slice(2);
for(const [name,q,f,ziel,err] of L){if(nur.length&&!nur.includes(name))continue;
 const d='ph/'+q,doc=await io.read(d+'/'+fs.readdirSync(d).find(x=>x.endsWith('.gltf')));const P=[],N=[],U=[],I=[];let n=0;
 for(const nd of doc.getRoot().listNodes()){const me=nd.getMesh();if(!me)continue;const m=nd.getWorldMatrix();
  for(const p of me.listPrimitives()){if(!f.test((p.getMaterial()?.getName()||'')+' @'+nd.getName()))continue;const a=p.getAttribute('POSITION'),b=p.getAttribute('NORMAL'),c=p.getAttribute('TEXCOORD_0'),ix=p.getIndices(),v=[0,0,0],w=[0,0,0],u=[0,0],k=a.getCount();
   for(let i=0;i<k;i++){a.getElement(i,v);b.getElement(i,w);c.getElement(i,u);P.push(m[0]*v[0]+m[4]*v[1]+m[8]*v[2]+m[12],m[1]*v[0]+m[5]*v[1]+m[9]*v[2]+m[13],m[2]*v[0]+m[6]*v[1]+m[10]*v[2]+m[14]);const x=m[0]*w[0]+m[4]*w[1]+m[8]*w[2],y=m[1]*w[0]+m[5]*w[1]+m[9]*w[2],z=m[2]*w[0]+m[6]*w[1]+m[10]*w[2],l=Math.hypot(x,y,z)||1;N.push(x/l,y/l,z/l);U.push(u[0],u[1])}
   const s=ix.getArray();for(let i=0;i<s.length;i++)I.push(s[i]+n);n+=k}}
 if(!n){console.log(name,'nichts gefunden');continue}
 let pos=new Float32Array(P),at=new Float32Array(n*5),ind=new Uint32Array(I);for(let i=0;i<n;i++){at[i*5]=N[i*3];at[i*5+1]=N[i*3+1];at[i*5+2]=N[i*3+2];at[i*5+3]=U[i*2];at[i*5+4]=U[i*2+1]}
 const roh=ind.length/3;let [r,e]=M.simplifyWithAttributes(ind,pos,3,at,5,[.35,.35,.35,1.2,1.2],null,ziel*3,err,[]);let art='';
 if(r.length/3>ziel*1.25){const q2=M.simplifyWithAttributes(ind,pos,3,at,5,[.15,.15,.15,1,1],null,ziel*3,err*4,/fass|fels|block|rundling|korb|kanne|eimer|besen|katze/.test(name)?['Prune','Permissive']:['Prune']);if(q2[0].length<r.length){[r,e]=q2;art=' (nachgiebig)'}}
 const um=new Map(),ids=[],o=new Uint32Array(r.length);r.forEach((v,i)=>{if(!um.has(v)){um.set(v,ids.length);ids.push(v)}o[i]=um.get(v)});
 const F=new Float32Array(ids.length*8);const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];ids.forEach((v,i)=>{for(let k=0;k<3;k++){F[i*8+k]=pos[v*3+k];F[i*8+3+k]=N[v*3+k];lo[k]=Math.min(lo[k],pos[v*3+k]);hi[k]=Math.max(hi[k],pos[v*3+k])}F[i*8+6]=U[v*2];F[i*8+7]=U[v*2+1]});
 fs.writeFileSync(`scan_roh/${name}.bin`,Buffer.concat([Buffer.from(F.buffer),Buffer.from(o.buffer)]));fs.writeFileSync(`scan_roh/${name}.json`,JSON.stringify({nv:ids.length,ni:o.length,lo,hi,quelle:q}));
 console.log(name.padEnd(13),roh,'->',o.length/3,'Fehler',e.toFixed(4)+art,'Punkte',ids.length,'Mass',hi.map((h,k)=>(h-lo[k]).toFixed(1)).join('x'),'unten',lo[1].toFixed(2))}
