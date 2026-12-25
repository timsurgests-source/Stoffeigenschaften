// Holt die Bruecke zum unveraenderten 2D-Spiel (Auftraege, Gespraeche, Labor, Team, Spielstand) aus 3d/welt.html und schreibt sie als src/kern.js:  node bau/kern.mjs
// Im Spiel:  import {loadCore} from './kern.js';  const {B,core}=await loadCore(3,zusatz,css);   B ist window.B3D, die Bedeutung aller Funktionen steht in 3d/build_welt.py (BRIDGE)
// zusatz = eigener Code, der im Namensraum des 2D-Spiels laeuft (dort sind S, UI, ACT, EXPS3 ... sichtbar), css = eigenes Aussehen seiner Fenster
import fs from 'fs';
const s=fs.readFileSync(new URL('../../welt.html',import.meta.url),'utf8'),a=s.indexOf('const BRIDGE='),b=s.indexOf('async function openExpedition(){');if(a<0||b<a)throw Error('Stelle in welt.html nicht gefunden');
let k=s.slice(a,b);const rep=(x,y)=>{if(k.split(x).length!==2)throw Error('Stelle in welt.html passt nicht mehr: '+x);k=k.replace(x,()=>y)};
rep("fetch('../index.html',","fetch(new URL('../../index.html',document.baseURI),");
rep('f.srcdoc=html;',"f.style.cssText='position:fixed;inset:0;width:100%;height:100%;border:0;z-index:60;pointer-events:none;background:transparent';f.srcdoc=html.replace('<head>',()=>'<head><base href=\"'+new URL('../',document.baseURI).href+'\">');");   // Adressen wie in 3d/welt.html (audio/, models/)
rep('async function loadCore(W){',"export async function loadCore(W,zusatz='',css=''){");rep('BRIDGE+LABX+DBG+','BRIDGE+LABX+DBG+zusatz+');rep("+RAR_CSS+'</style>","+RAR_CSS+css+'</style>");
fs.writeFileSync(new URL('../src/kern.js',import.meta.url),'// Automatisch aus 3d/welt.html geholt (bau/kern.mjs), nicht von Hand aendern\n'+k);console.log('src/kern.js',Math.round(k.length/1024)+' KB');
