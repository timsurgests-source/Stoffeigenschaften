// Prueft, dass die Trenn-Regeln und Texte der neuen Welt wortgleich mit dem alten Salzhafen sind:  node bau/vergleich.mjs
import fs from 'fs';import path from 'path';import {fileURLToPath} from 'url';
const hier=path.dirname(fileURLToPath(import.meta.url)),alt=fs.readFileSync(hier+'/../../salzhafen.html','utf8'),neu=fs.readFileSync(hier+'/../src/regeln.js','utf8').split('// WORTGLEICH\n')[1].split('\n// ENDE WORTGLEICH')[0];
const fehlt=neu.split('\n').filter(z=>z.trim()&&!alt.includes('\n'+z+'\n'));
if(fehlt.length){console.log('NICHT GLEICH, '+fehlt.length+' Zeilen:\n'+fehlt.map(z=>'  '+z.slice(0,160)).join('\n'));process.exit(1)}console.log('gleich:',neu.split('\n').length,'Zeilen');
