// Fuer Kolbenhausen (Welt 1, hat keinen Kern im 2D-Spiel): holt Labor, Raetselproben, Begegnung, Team und Arena unveraendert aus 3d/kolbenhausen.html
//   node 3d/webgpu/bau/kern1.mjs 3d/webgpu-kolbenhausen/src/kern1.js          Anleitung: ../AUFTRAG_KOLBENHAUSEN.md, Teil D
import fs from 'fs';
const ziel=process.argv[2];if(!ziel)throw Error('Ziel fehlt, zum Beispiel 3d/webgpu-kolbenhausen/src/kern1.js');
const s=fs.readFileSync(new URL('../../kolbenhausen.html',import.meta.url),'utf8'),teil=(a,b)=>{const i=s.indexOf(a),j=s.indexOf(b,i+a.length);if(i<0||j<0)throw Error('Stelle in kolbenhausen.html nicht gefunden: '+a.slice(0,40));return s.slice(i+a.length,j)};
const css=teil('<style>\n#lab{font','</style>\n<div id="lab"'),qr=teil('<script>/* QR Code Generator','</script>'),lab=teil('<script>(()=>{\n// Labor: Code aus dem 2D-Spiel','})();</script>');
if(lab.split('window.Labor={').length!==2)throw Error('window.Labor passt nicht mehr');
const innen='innen:{S,UI,ACT,STOFFE,ORDER,PROPS,PNAME,EXPS,EXP_ORDER,SPECIES,RARITY,COND,GROUPS,labS,obs,obsKey,expDoneL,known,monName,finishAnim,renderScreen,openScreen,closeScreen,propVal,SFX},';
// Regeln ohne den Vorsatz "#lab ", damit das Aussehen der neuen Staedte (src/fenster.js) darueber passt wie beim 2D-Spiel
const CSS=('#lab{font'+css).replace(/#lab(?=\{)/g,':root').replace(/#lab /g,''),QR='/* QR Code Generator'+qr,LAB='(()=>{\n// Labor: Code aus dem 2D-Spiel'+lab.replace('window.Labor={',()=>'/*ZUSATZ*/\nwindow.Labor={\n '+innen)+'})();';
fs.writeFileSync(ziel,`// Automatisch aus 3d/kolbenhausen.html geholt (3d/webgpu/bau/kern1.mjs), nicht von Hand aendern
const CSS=${JSON.stringify(CSS)};
const QR=${JSON.stringify(QR)};
const LAB=${JSON.stringify(LAB)};
const RAHMEN='position:fixed;inset:0;width:100%;height:100%;border:0;z-index:60;background:transparent',ENDE='</scr'+'ipt>';
const laden=(f,html)=>new Promise(r=>{f.onload=r;f.srcdoc=html;document.body.append(f)});
// Labor, Begegnung, Team, Arena. host = {has(id),say(wer,saetze,i,fertig),stop(),refresh(),buddy(id),save(),figure(id)} wie in 3d/kolbenhausen.html, zusatz = eigener Code im Namensraum des Labors, css = eigenes Aussehen der Fenster
export async function loadLabor(host,zusatz='',css=''){
 const f=document.createElement('iframe');f.id='core';f.title='Spielfenster';f.style.cssText=RAHMEN+';pointer-events:none';
 await laden(f,'<!doctype html><html lang="de"><head><meta charset="utf-8"><style>html,body{margin:0;background:transparent!important}*{box-sizing:border-box}'+CSS+css+'</style></head><body><div id="lab" lang="de"><div class="screen" id="screen" hidden></div><div class="toast" id="toast" role="status" hidden></div></div><button id="labbtn" hidden></button><button id="teambtn" hidden></button><script>'+QR+ENDE+'<script>'+LAB.replace('/*ZUSATZ*/',()=>zusatz)+ENDE+'</body></html>');
 const L=f.contentWindow.Labor;if(!L)throw Error('Das Labor konnte nicht gestartet werden');L.host=host;return{L,core:f,qrcode:f.contentWindow.qrcode};
}
// Finale: Fenster "Gipfeltreffen" aus dem 2D-Spiel (Spielstand der 3D-Welten). Endet, wenn das Fenster wieder zu ist, und meldet, ob es gewonnen wurde
let fin=null;
export async function gipfel(css=''){
 if(!fin){
  let html=await (await fetch(new URL('../../index.html',document.baseURI),{cache:'no-cache'})).text();const tausch=(a,b)=>{if(!html.includes(a))throw Error('Das 2D-Spiel passt nicht mehr ('+a.slice(0,30)+')');html=html.replace(a,()=>b)};
  tausch("store: 'stoffmon-v1'","store: 'stoffmon3d-kern'");tausch("if (!busy() || PL.moving) update(dt);","");tausch("if (!UI.screen) draw(now);","");
  tausch("requestAnimationFrame(loop);\\n})();","window.GF3D={open(){UI.screen=null;openScreen('gipfel')},screen:()=>UI.screen};\\nrequestAnimationFrame(loop);\\n})();");
  tausch('<canvas id="world"','<style>html,body{background:transparent!important}#world,#pad,#abtn,#hud{display:none!important}'+css+'</style><canvas id="world"');
  tausch('<head>','<head><base href="'+new URL('../',document.baseURI).href+'">');
  const f=document.createElement('iframe');f.title='Gipfeltreffen';f.style.cssText=RAHMEN;await laden(f,html);fin=f;
 }
 const G=fin.contentWindow.GF3D;fin.hidden=false;G.open();await new Promise(r=>{const t=setInterval(()=>{if(!G.screen()){clearInterval(t);r()}},300)});fin.hidden=true;
 return !!JSON.parse(localStorage.getItem('stoffmon3d-kern')||'{}').c12?.medal;
}
`);console.log(ziel,Math.round(fs.statSync(ziel).size/1024)+' KB');
