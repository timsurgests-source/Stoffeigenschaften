import * as T from 'three/webgpu';
import {SunLight} from 'three/addons/lights/SunLight.js';
import {SunLightNode} from 'three/addons/lights/SunLightNode.js';
import {positionWorld,vec3} from 'three/tsl';
import {W,U,sonneAuf,fortschritt} from './welt.js';
import {ZEITEN,grenze} from './licht.js';
import {N} from './stand.js';
import {himmelBau,zeitSetzen,nebelKnoten} from './himmel.js';
import {schichtenLaden,rauschBild} from './schichten.js';
import {gelaendeBau,G,sonneFern} from './gelaende.js';
import {wasserBau,wasser,spiegelNeu} from './wasser.js';
import {stadtBau,stadt} from './stadt.js';
import {scanBau,scan,schattenLaden,schattenFertig} from './scan.js';
import {weit} from './netze.js';
import {grasBau,gras} from './gras.js';
import {baumBau,baum} from './baeume.js';
import {pfuetzenBau,pfuetzen} from './pfuetzen.js';
import {effekteBau,effekte,funken} from './effekte.js';
import {betriebBau,betrieb} from './betrieb.js';
import {bildBau,stimmung,B} from './bild.js';
import {figuren} from './figuren.js';
import {spielBau,spiel,fahrt,titel} from './spiel.js';
import {kernLaden,A} from './ablauf.js';
import {labor} from './labor.js';import {fang} from './fang.js';import {tierwelt} from './tiere.js';
import {raum} from './laborraum.js';
import {Ton} from './ton.js';
import {oberflaeche,O,ladeStand,ladeText,ladeWeg,hinweis} from './oberflaeche.js';
import {gueteSetzen,gueteTakt,guete} from './guete.js';
const q=W.q;
// Grafikfehler merken und klein anzeigen, damit man sie vom iPad als Bildschirmfoto weitergeben kann
const laut=console.error;console.error=(...a)=>{laut(...a);W.fehler.push(a.map(x=>x&&x.message||x).join(' '));if(O.tech){O.tech.textContent='Grafikmeldung: '+W.fehler[0].slice(0,220);O.tech.hidden=false}};
async function start(){
 if(!navigator.gpu)throw Object.assign(new Error('kein WebGPU'),{art:'gpu'});
 const R=new T.WebGPURenderer({antialias:false,depth:false,reversedDepthBuffer:true,powerPreference:'high-performance'});W.R=R;
 R.setPixelRatio(+q.get('px')||Math.min(devicePixelRatio,1.3));R.setSize(innerWidth,innerHeight);document.getElementById('bild').append(R.domElement);await R.init();
 if(!R.backend.isWebGPUBackend)throw Object.assign(new Error('kein WebGPU'),{art:'gpu'});
 // aeltere Browser melden die Kernfaehigkeiten nicht, haben sie aber: ohne diese Zeile bliebe das Bild im Sparmodus von three.js schwarz
 if(R.backend.compatibilityMode&&await navigator.gpu.requestAdapter())R.backend.compatibilityMode=false;
 const ab=R.onDeviceLost;R.onDeviceLost=i=>{ab.call(R,i);R.setAnimationLoop(null);hinweis('Kurz unterbrochen','Das Gerät hat die Grafik beendet, meist weil der Speicher voll war. Schließe andere Apps und lade die Seite neu.',String(i.message).slice(0,140))};
 R.toneMapping=T.NoToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;SunLight.registerNode(SunLightNode);
 const szene=W.szene=new T.Scene(),kam=W.kamera=new T.PerspectiveCamera(52,innerWidth/innerHeight,.12,4000);
 const sonne=W.sonne=new SunLight(0xffffff,1);sonne.castShadow=true;sonne.shadow.camera.far=+q.get('sf')||150;sonne.shadow.camera.near=.5;sonne.shadow.mapSize.setScalar(+q.get('sm')||2048);sonne.shadow.normalBias=.04;sonne.shadow.radius=1.6;szene.add(sonne);
 sonne.shadow.autoUpdate=false;let nr=0;W.schattenTakt=1;W.takt.push(()=>{if(nr++%W.schattenTakt===0)sonne.shadow.needsUpdate=true});
 rauschBild();ladeText('Stadt, Berge und Himmel werden geladen …');const ohne=(q.get('ohne')||'').split(','),mit=(n,f,x)=>ohne.includes(n)?0:f(szene,x),kern=mit('spiel',kernLaden);   // ?ohne=stadt,baum,... laesst zum Pruefen Teile weg
 await Promise.all([himmelBau(szene,R),schichtenLaden()]);await Promise.all([gelaendeBau(szene),schattenLaden()]);sonne.colorNode=vec3(U.sonneFarbe).mul(sonneAuf(positionWorld)).mul(sonneFern(positionWorld));   // Schattengrenze des Berges am Morgen
 sonne.shadow._cameras[0].layers.enable(2);sonne.shadow._cameras[1].layers.set(3);   // naher und ferner Schatten zeichnen verschiedene Netze (scan.js)
 await Promise.all([mit('wasser',wasserBau),mit('stadt',stadtBau),mit('scan',scanBau),mit('baum',baumBau)]);schattenFertig(szene);mit('gras',grasBau);mit('pfuetzen',pfuetzenBau);mit('effekte',effekteBau);if(stadt.info)mit('betrieb',betriebBau);await mit('spiel',spielBau,kern);
 szene.fogNode=nebelKnoten();
 bildBau(R,szene,kam);W.spiegeln=()=>{W.spiegelt=2};W.takt.push(()=>{if(W.spiegelt&&!--W.spiegelt&&!W.raum)spiegelNeu([gras.gruppe,pfuetzen.gruppe])});   // Spiegelbilder von See und Halle neu aufnehmen
 W.zeitGesetzt=z=>{stimmung(z);U.grenze.value=q.has('grenze')?+q.get('grenze'):grenze(W.zeit,stadt.info?.kap||1);B.neustart();W.spiegeln();figuren.leucht.value=(W.zeit==='nacht'?1.1:.8)/z.belichtung};
 const zeit=[q.get('zeit'),N.zeit].find(z=>ZEITEN[z])||'morgen';await zeitSetzen(zeit,szene);
 spiel.frei=q.has('kam')||q.has('test')&&!q.has('spiel');if(q.has('kam')){const K=q.get('kam').split(',').map(Number);kam.position.set(K[0],K[1],K[2]);kam.lookAt(K[3],K[4],K[5])}
 let t=performance.now();
 const bild=W.bild=dt=>{W.dt=dt;W.t+=dt;U.zeit.value=W.t;U.dt.value=dt;for(const f of (W.raum||W).takt)f(dt);B.takt();B.kette.render()};   // W.raum = Salzlabor, wenn man gerade drin ist
 if(q.has('s'))B.pass.setResolutionScale(+q.get('s'));
 Object.assign(window,{weit,ZEITEN,W,T,B,U,G,zeitSetzen,wasser,stadt,scan,gras,baum,pfuetzen,effekte,figuren,spiel,guete,funken,betrieb,O,A,Ton,labor,raum,fang,tierwelt,fahrt});
 if(q.has('test')){if(q.has('stufe'))gueteSetzen(+q.get('stufe'));O.lade.remove();R.info.autoReset=false;window.lauf=async n=>{const z=[];for(let i=0;i<n;i++){const a=performance.now();R.info.reset();bild(1/30);await R.backend.device.queue.onSubmittedWorkDone();z.push(Math.round(performance.now()-a))}return z};window.BEREIT=1;return}
 gueteSetzen(q.has('stufe')?+q.get('stufe'):guete.stufe);if(q.has('stufe'))guete.auto=false;
 addEventListener('resize',()=>{kam.aspect=innerWidth/innerHeight;kam.updateProjectionMatrix();gueteSetzen(guete.stufe)});
 ladeText('Licht und Schatten werden vorbereitet …');await new Promise(r=>setTimeout(r,60));
 if(!spiel.frei)fahrt();
 for(let i=0;i<4;i++){
  // erstes Bild zeichnet wirklich alles, auch was gerade nicht zu sehen ist: dann ruckelt es spaeter nicht
  const m=[];if(i===0){for(const f of W.takt)f(1/60);sonne.shadow.needsUpdate=true;szene.traverse(o=>{m.push([o,o.visible,o.frustumCulled]);o.visible=true;o.frustumCulled=false});B.kette.render()}else bild(1/60);for(const [o,v,f] of m){o.visible=v;o.frustumCulled=f}
  await R.backend.device.queue.onSubmittedWorkDone();ladeStand(.9+.025*(i+1));await new Promise(r=>setTimeout(r,20))}
 ladeStand(1);ladeWeg();if(spiel.fahrt)titel();t=performance.now();
 R.setAnimationLoop(()=>{const n=performance.now(),ms=n-t,dt=Math.min(.05,ms/1000);t=n;bild(dt);if(!W.raum)gueteTakt(ms)});
}
oberflaeche();
fortschritt((a,b)=>ladeStand(.9*a/Math.max(24,b)));
start().catch(e=>{console.error(e);window.FEHLER=String(e&&e.stack||e);
 if(e.art==='gpu')hinweis('Neuere Software nötig','Das neue Kristalltal nutzt die Grafiktechnik WebGPU. Auf dem iPad geht das ab iPadOS 26 in Safari, am Computer in einem aktuellen Chrome oder Edge. Bis dahin kannst du im bisherigen Kristalltal spielen: Dein Spielstand ist derselbe.','Einstellungen → Allgemein → Softwareupdate');
 else hinweis('Das hat nicht geklappt','Beim Laden ist etwas schiefgegangen. Lade die Seite bitte noch einmal neu.',String(e&&e.message||e).slice(0,140))});
