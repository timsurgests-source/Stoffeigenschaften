// Buendelt src/start.js mit three.js (WebGPU-Fassung) zu einer Datei. NODE_ORT = Ordner mit node_modules
import {createRequire} from 'module';import path from 'path';import fs from 'fs';import {fileURLToPath} from 'url';
const ort=process.env.NODE_ORT||process.cwd(),req=createRequire(ort+'/x.js'),esbuild=req('esbuild'),hier=path.dirname(fileURLToPath(import.meta.url)),nm=path.join(ort,'node_modules');
const eigen=fs.readdirSync(path.join(hier,'../assets'),{recursive:true,withFileTypes:true}).filter(d=>d.isFile()).map(d=>path.relative(path.join(hier,'../assets'),path.join(d.parentPath,d.name)));   // was die Stadt selbst hat, den Rest holt src/welt.js aus ../webgpu/assets
// Kleine Aenderungen an three.js. TAAUNode (Glaettung ueber mehrere Bilder) haelt feine, helle Punkte fest, gut fuer Draehte, aber Funken zerfallen dabei und Lichtscheine ziehen beim Gehen Linien. Deshalb nach den Merkmalen aus src/welt.js:
// funkeln (Deckkraft ab 16) wird frisch gezeigt und weich hochgerechnet, schein und Rauch (ab 1.05) werden beim Gehen nicht festgehalten. WebGPUPipelineUtils: Stoffe mit ohneBewegung schreiben keine Bewegungsdaten, sonst verwischt, was dahinter liegt
const flicken={'TAAUNode.js':[
  ['let centerColor, sampleMin, sampleMax;','let centerColor, sampleMin, sampleMax; const weich = vec4( 0 ).toVar();'],
  ['sumWeight.addAssign( w );','sumWeight.addAssign( w ); const nah = pIn.sub( tapCenter ).abs().oneMinus().max( 0 ); weich.addAssign( c.mul( nah.x.mul( nah.y ) ) );'],
  ['const currentColor = hasCoverage.select( filtered, centerColor );',`const historyColor = safeHalfFloat( historyNode.sample( historyUV ) ).toConst(), deck = centerColor.a.max( weich.a ).max( historyColor.a ).toConst(), licht = deck.smoothstep( 16, 48 ).toConst();
   const currentColor = mix( hasCoverage.select( filtered, centerColor ), weich, licht ).toConst();`],
  ['const historyColor = safeHalfFloat( historyNode.sample( historyUV ) );\n',''],
  ['const lock = canLock.select( thinFeature, float( 0 ) );','const schein = deck.smoothstep( 1.05, 1.3 ).mul( uvNode.sub( historyUV ).mul( inputSizeF ).length().smoothstep( .05, .5 ) ), lock = canLock.select( thinFeature.mul( licht.oneMinus() ).mul( schein.oneMinus() ), float( 0 ) );'],
  ['currentWeight.add( motionFactor ).saturate()','currentWeight.add( motionFactor ).add( licht.mul( .9 ) ).saturate()']],
 'WebGPUPipelineUtils.js':[['blend: blending,\n\t\t\t\t\twriteMask: colorWriteMask',"blend: blending,\n\t\t\t\t\twriteMask: texture.name === 'velocity' && material.ohneBewegung ? 0 : colorWriteMask"]],
 // Schattenkarten mit 16 statt 24 Bit Tiefe (1012 = UnsignedShortType): halb so viel Grafikspeicher und immer noch auf Millimeter genau
 'SunShadowNode.js':[['new DepthTexture( width, height )','new DepthTexture( width, height, 1012 )']],'ShadowNode.js':[['new DepthTexture( shadow.mapSize.width, shadow.mapSize.height )','new DepthTexture( shadow.mapSize.width, shadow.mapSize.height, 1012 )']]};
const dreiflicken={name:'dreiflicken',setup(b){b.onLoad({filter:/[/\\](TAAUNode|WebGPUPipelineUtils|SunShadowNode|ShadowNode)\.js$/},a=>{let s=fs.readFileSync(a.path,'utf8');for(const [alt,neu] of flicken[path.basename(a.path)]){if(s.split(alt).length!==2)throw Error('three.js hat sich geaendert: '+alt);s=s.replace(alt,neu)}return{contents:s}})}};
const r=await esbuild.build({define:{EIGENE:JSON.stringify(eigen)},entryPoints:[path.join(hier,'../src/start.js')],bundle:true,plugins:[dreiflicken],minify:!process.env.ROH,format:'esm',target:'es2022',outfile:process.env.AUS||path.join(hier,'../probe.js'),
 alias:{'three/webgpu':path.join(nm,'three/src/Three.WebGPU.js'),'three/tsl':path.join(nm,'three/src/Three.TSL.js'),'three':path.join(nm,'three/src/Three.WebGPU.js'),'three/addons':path.join(nm,'three/examples/jsm'),'qrcode-generator':path.join(nm,'qrcode-generator/dist/qrcode.mjs')},
 banner:{js:'/* Stoffmon Kolbenhausen (WebGPU). Enthaelt three.js r188 (MIT License, Copyright three.js authors) und qrcode-generator (MIT License, Copyright Kazuhiko Arase). Siehe ../webgpu/LIZENZEN.md */'},legalComments:'none',logLevel:'warning',metafile:true});
console.log('probe.js',Math.round(Object.values(r.metafile.outputs)[0].bytes/1024)+' KB');
