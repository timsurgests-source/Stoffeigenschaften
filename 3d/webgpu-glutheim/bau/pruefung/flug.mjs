// Fuehrt der Anflug (src/spiel.js, P_) durch eine Baumkrone?   Im Arbeitsordner, nach jedem "neu.sh ... baum":   node bau/pruefung/flug.mjs
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';
const T=await import(path.resolve('node_modules/three/build/three.module.js')),G=path.join(path.dirname(fileURLToPath(import.meta.url)),'../..'),b=JSON.parse(fs.readFileSync(G+'/assets/baum.json'));
const P=[...fs.readFileSync(G+'/src/spiel.js','utf8').match(/const P_=\[(.*?)\],Z=/)[1].matchAll(/V\(([^)]*)\)/g)].map(m=>new T.Vector3(...m[1].split(',').map(Number))),weg=new T.CatmullRomCurve3(P,false,'centripetal');let n=[1e9];
for(let i=0;i<=200;i++){const p=weg.getPoint(i/200);for(const q of b.orte){const [r,h]=b.masse[q[0]],s=q[4],e=Math.hypot(p.x-q[1],p.y-q[2]-h*s,p.z-q[3])-r*s;if(e<n[0])n=[e,p.toArray().map(v=>v.toFixed(1)).join(','),b.arten[q[0]]+' bei '+q[1]+','+q[3]]}}
console.log('Anflug ueber '+P.length+' Punkte, naechste Baumkrone '+n[0].toFixed(1)+' m ('+n[2]+') an '+n[1]+(n[0]<1.2?'  -> SCHLECHT':'  -> gut'));
