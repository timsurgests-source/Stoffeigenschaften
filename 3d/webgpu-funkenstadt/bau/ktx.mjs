// Packt Bilder als KTX2 (Basis ETC1S/UASTC). Aufruf: node ktx.mjs auftrag.json [teil/anzahl]
// Auftrag: [{ein, aus, art:'farbe'|'normal'|'daten', q, groesse, lin}]  - vorhandene, neuere Dateien und fehlende Quellbilder werden uebersprungen
import {encodeToKTX2} from 'ktx2-encoder';import sharp from 'sharp';import fs from 'fs';import path from 'path';
const log=console.log;console.log=()=>{};
const J=JSON.parse(fs.readFileSync(process.argv[2])),[t,n]=(process.argv[3]||'0/1').split('/').map(Number);
for(let i=t;i<J.length;i+=n){const a=J[i];if(!fs.existsSync(a.ein)){log('fehlt, uebersprungen:',a.ein);continue}if(fs.existsSync(a.aus)&&fs.statSync(a.aus).mtimeMs>fs.statSync(a.ein).mtimeMs)continue;
 fs.mkdirSync(path.dirname(a.aus),{recursive:true});
 let s=sharp(a.ein);if(a.groesse)s=s.resize(a.groesse,a.groesse,{fit:'fill',kernel:'lanczos3'});
 const {data,info}=await s.ensureAlpha().raw().toBuffer({resolveWithObject:true});
 const o=a.art==='uastc'?{isUASTC:true,uastcLDRQualityLevel:1,enableRDO:true,rdoQualityLevel:a.q||2,needSupercompression:true}:{isUASTC:false,qualityLevel:a.q||160,compressionLevel:2,isNormalMap:a.art==='normal'};
 const f=a.art==='farbe';
 const r=await encodeToKTX2(new Uint8Array(4),{isKTX2File:true,generateMipmap:true,isPerceptual:f,isSetKTX2SRGBTransferFunc:f,imageDecoder:async()=>({width:info.width,height:info.height,data:new Uint8Array(data)}),...o});
 fs.writeFileSync(a.aus,r);log(path.basename(a.aus),info.width,Math.round(r.length/1024)+' KB')}
