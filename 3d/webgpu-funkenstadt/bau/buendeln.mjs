// Buendelt src/start.js mit three.js (WebGPU-Fassung) zu einer Datei. NODE_ORT = Ordner mit node_modules
import {createRequire} from 'module';import path from 'path';import fs from 'fs';import {fileURLToPath} from 'url';
const ort=process.env.NODE_ORT||process.cwd(),req=createRequire(ort+'/x.js'),esbuild=req('esbuild'),hier=path.dirname(fileURLToPath(import.meta.url)),nm=path.join(ort,'node_modules');
const eigen=fs.readdirSync(path.join(hier,'../assets'),{recursive:true,withFileTypes:true}).filter(d=>d.isFile()).map(d=>path.relative(path.join(hier,'../assets'),path.join(d.parentPath,d.name)));   // was die Stadt selbst hat, den Rest holt src/welt.js aus ../webgpu/assets
const r=await esbuild.build({define:{EIGENE:JSON.stringify(eigen)},entryPoints:[path.join(hier,'../src/start.js')],bundle:true,minify:!process.env.ROH,format:'esm',target:'es2022',outfile:process.env.AUS||path.join(hier,'../probe.js'),
 alias:{'three/webgpu':path.join(nm,'three/src/Three.WebGPU.js'),'three/tsl':path.join(nm,'three/src/Three.TSL.js'),'three':path.join(nm,'three/src/Three.WebGPU.js'),'three/addons':path.join(nm,'three/examples/jsm'),'qrcode-generator':path.join(nm,'qrcode-generator/dist/qrcode.mjs')},
 banner:{js:'/* Stoffmon Funkenstadt (WebGPU). Enthaelt three.js r188 (MIT License, Copyright three.js authors) und qrcode-generator (MIT License, Copyright Kazuhiko Arase). Siehe ../webgpu/LIZENZEN.md */'},legalComments:'none',logLevel:'warning',metafile:true});
console.log('probe.js',Math.round(Object.values(r.metafile.outputs)[0].bytes/1024)+' KB');
