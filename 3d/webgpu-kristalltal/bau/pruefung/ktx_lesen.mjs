// KTX2 -> PNG (ueber den Basis-Umwandler von three), im Arbeitsordner: node bau/pruefung/ktx_lesen.mjs ein.ktx2=aus.png ...
import {createRequire} from 'module';import fs from 'fs';import {execFileSync} from 'child_process';
const req=createRequire(process.cwd()+'/x.js'),d='node_modules/three/examples/jsm/libs/basis/',src=fs.readFileSync(d+'basis_transcoder.js','utf8');fs.writeFileSync('_basis.cjs',src+'\nmodule.exports=BASIS;');
const BASIS=req('./_basis.cjs'),B=await BASIS({wasmBinary:fs.readFileSync(d+'basis_transcoder.wasm')});B.initializeBasis();
for(const a of process.argv.slice(2)){const [ein,aus]=a.split('='),f=new B.KTX2File(new Uint8Array(fs.readFileSync(ein)));if(!f.isValid())throw new Error('ungueltig '+ein);const w=f.getWidth(),h=f.getHeight();f.startTranscoding();const n=f.getImageTranscodedSizeInBytes(0,0,0,13),o=new Uint8Array(n);if(!f.transcodeImage(o,0,0,0,13,0,-1,-1))throw new Error('Fehler '+ein);
 fs.writeFileSync('_r.rgba',o);execFileSync('convert',['-size',`${w}x${h}`,'-depth','8','rgba:_r.rgba','PNG32:'+aus]);console.log(ein.split('/').pop(),w,h,'Alpha',f.getHasAlpha(),'Stufen',f.getLevels())}
