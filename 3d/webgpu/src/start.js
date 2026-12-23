import * as T from 'three/webgpu';
import {SunLight} from 'three/addons/lights/SunLight.js';
import {SunLightNode} from 'three/addons/lights/SunLightNode.js';
import {W,U,fortschritt} from './welt.js';
import {ZEITEN,REIHE} from './licht.js';
import {himmelBau,zeitSetzen,nebelKnoten} from './himmel.js';
import {schichtenLaden,rauschBild} from './schichten.js';
import {gelaendeBau,hoehe,G} from './gelaende.js';
import {wasserBau,wasser} from './wasser.js';
import {wellen} from './wellen.js';
import {stadtBau,stadt} from './stadt.js';
import {scanBau,scan} from './scan.js';
import {bildBau,stimmung,B} from './bild.js';
const q=W.q;
async function start(){
 if(!navigator.gpu)throw Object.assign(new Error('kein WebGPU'),{art:'gpu'});
 const R=new T.WebGPURenderer({antialias:false,reversedDepthBuffer:true,powerPreference:'high-performance'});W.R=R;
 R.setPixelRatio(+q.get('px')||Math.min(devicePixelRatio,2));R.setSize(innerWidth,innerHeight);document.getElementById('bild').append(R.domElement);await R.init();
 if(!R.backend.isWebGPUBackend)throw Object.assign(new Error('kein WebGPU'),{art:'gpu'});
 R.toneMapping=T.NoToneMapping;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;SunLight.registerNode(SunLightNode);
 const szene=W.szene=new T.Scene(),kam=W.kamera=new T.PerspectiveCamera(52,innerWidth/innerHeight,.12,4000);
 const sonne=W.sonne=new SunLight(0xffffff,1);sonne.castShadow=true;sonne.shadow.camera.far=+q.get('sf')||150;sonne.shadow.camera.near=.5;sonne.shadow.mapSize.setScalar(+q.get('sm')||2048);sonne.shadow.normalBias=.04;sonne.shadow.radius=1.6;szene.add(sonne);
 rauschBild();
 await Promise.all([himmelBau(szene,R),schichtenLaden()]);await gelaendeBau(szene);await Promise.all([wasserBau(szene),stadtBau(szene),scanBau(szene)]);
 szene.fogNode=nebelKnoten();
 bildBau(R,szene,kam);W.zeitGesetzt=stimmung;
 await zeitSetzen(q.get('zeit')||'abend',szene);
 const K=(q.get('kam')||'9,4.2,26,-30,3,-60').split(',').map(Number);kam.position.set(K[0],K[1],K[2]);kam.lookAt(K[3],K[4],K[5]);
 let t=performance.now(),fest=0;
 const bild=dt=>{W.dt=dt;W.t+=dt;U.zeit.value=W.t;U.dt.value=dt;for(const f of W.takt)f(dt);B.kette.render()};
 B.pass.setResolutionScale(+q.get('s')||.6);
 if(q.has('test')){window.lauf=async n=>{const z=[];for(let i=0;i<n;i++){const a=performance.now();bild(1/30);await R.backend.device.queue.onSubmittedWorkDone();z.push(Math.round(performance.now()-a))}return z};window.BEREIT=1}
 else R.setAnimationLoop(()=>{const n=performance.now(),dt=Math.min(.05,(n-t)/1000);t=n;bild(dt)});
 Object.assign(window,{W,T,B,U,G,zeitSetzen,wellen,wasser,stadt,scan});
}
fortschritt((a,b)=>{const e=document.getElementById('balken');if(e)e.style.width=(100*a/Math.max(1,b))+'%'});
start().catch(e=>{console.error(e);window.FEHLER=String(e&&e.stack||e)});
