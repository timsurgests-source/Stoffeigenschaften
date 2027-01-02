// Prueft, dass Listen und Gespraeche der neuen Welt wortgleich mit dem alten Kolbenhausen sind und dass kern1.js noch zu ihm passt:  node bau/vergleich.mjs
import fs from 'fs';import os from 'os';import path from 'path';import {execFileSync} from 'child_process';import {fileURLToPath} from 'url';
const hier=path.dirname(fileURLToPath(import.meta.url)),lies=p=>fs.readFileSync(hier+p,'utf8'),alt=lies('/../../kolbenhausen.html'),neu=lies('/../src/regeln.js'),teil=(a,b)=>neu.split('// '+a+'\n')[1].split('\n// '+b)[0],schlecht=[];
// 1. ganze Zeilen
const z=teil('WORTGLEICH','ENDE WORTGLEICH').split('\n');for(const l of z)if(l.trim()&&!alt.includes('\n'+l+'\n'))schlecht.push('Zeile: '+l.slice(0,160));
// 2. jeder Text ab 12 Zeichen
const t=[...teil('TEXTE','ENDE TEXTE').matchAll(/'((?:[^'\\\n]|\\.)*)'/g)].map(m=>m[1]).filter(s=>s.trim().length>=12);for(const s of t)if(!alt.includes(s))schlecht.push('Text: '+s.slice(0,160));
// 3. herausgeholtes Labor noch aktuell?
const k=path.join(os.tmpdir(),'kern1_'+process.pid+'.js');execFileSync('node',[hier+'/kern1.mjs',k]);if(fs.readFileSync(k,'utf8')!==lies('/../src/kern1.js'))schlecht.push('src/kern1.js ist veraltet: node bau/kern1.mjs src/kern1.js');fs.unlinkSync(k);
if(schlecht.length){console.log('NICHT GLEICH:\n'+schlecht.join('\n'));process.exit(1)}console.log('gleich:',z.length,'Zeilen,',t.length,'Texte, Labor aktuell');
