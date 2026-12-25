// Elementlabor: betreten und verlassen, Kamera, Beschriftung. Raum: laborraum.js · Versuche: geraete.js
// Auswahl, Sicherheit, Vermutung, Deutung und Wertung liefert das Fenster des 2D-Spiels; hier wird nur gelesen, was dort gerade laeuft (K.B.ui().l6)
import * as T from 'three/webgpu';
import {texture,uv} from 'three/tsl';
import {W,U,klemm} from './welt.js';
import {B,stimmung} from './bild.js';
import {raum,raumBau,raumLicht,raumSpiegel} from './laborraum.js';
import {GERAETE,aufbau,einrahmen} from './geraete.js';
import {K,kernTakt,kernFrei} from './anschluss.js';
import {O,blende} from './oberflaeche.js';
import {figuren,figurenTakt} from './figuren.js';
import {spiel,schau} from './spiel.js';
import {mon} from './stoffmon.js';
import {Ton} from './ton.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),GRAD=Math.PI/180;
let tisch=null,A=null,schluessel='',p=0,lage={ph:'list'};   // A = Versuch auf dem Tisch, p = Fortschritt, lage = was das Spiel gerade zeigt
// ---------- Aussehen ----------
const CSS=`
#lab{position:fixed;inset:0;z-index:12;pointer-events:none;visibility:hidden}#lab.an{visibility:visible}
#lab-lauf{position:absolute;left:0;bottom:calc(26px + env(safe-area-inset-bottom));display:flex;align-items:center;gap:14px;width:max-content;max-width:calc(100vw - 32px);padding:13px 24px;border-radius:26px;background:rgba(12,18,26,.82);border:1px solid var(--rand);font-size:20px;font-weight:600;line-height:1.25;opacity:0;transition:opacity .35s}#lab-lauf.an{opacity:1}
.schild{position:absolute;left:0;top:0;padding:4px 11px;border-radius:12px;background:rgba(12,18,26,.76);border:1px solid rgba(255,232,196,.24);font-size:15px;font-weight:600;white-space:nowrap;will-change:transform;animation:auf .4s}@keyframes auf{from{opacity:0}}
#blende span{position:absolute;inset:0;display:grid;place-items:center;font-size:19px;color:#e9dcc8;opacity:0;transition:opacity .4s}#blende span.an{opacity:.9}
@media(max-width:700px),(max-height:520px){#lab-lauf{font-size:16.5px;padding:10px 17px;gap:10px;bottom:calc(16px + env(safe-area-inset-bottom))}.schild{font-size:12.5px;padding:3px 8px}}
`;
const $=s=>O.lab.querySelector(s);
function anzeigeBau(){
 const s=document.createElement('style');s.textContent=CSS;document.head.append(s);const e=O.lab=document.createElement('div');e.id='lab';e.innerHTML='<div id="lab-schilder"></div><div id="lab-lauf" role="status"><span></span></div>';document.body.append(e);
 O.blende.innerHTML='<span>Das Elementlabor wird aufgeschlossen …</span>';finger();
}
// Bildtexte wie in der Zeichnung des 2D-Spiels (dort in elScene): [ab wann, Text]
const TEXTE={
 schneiden:[[0,'Ein Stück Natrium aus dem Petroleum'],[.15,'Das Messer gleitet hindurch wie durch Butter'],[.5,'Die Schnittfläche glänzt silbrig'],[.7,'Nach kurzer Zeit wird sie matt und grau']],
 natrium_wasser:[[0,'Ein Stück Natrium auf Wasser mit Indikator'],[.12,'Es schmilzt zur Kugel und flitzt zischend umher'],[.5,'Das Wasser färbt sich pink – eine Lauge!'],[.9,'Das Natrium ist aufgebraucht']],
 drei_wasser:[[0,'Drei Alkalimetalle, drei Wannen mit Wasser'],[.15,'Lithium sprudelt, Natrium flitzt, Kalium brennt!'],[.6,'Je weiter unten in der Gruppe, desto heftiger']],
 flamme:[[0,'Ein Magnesiastäbchen mit Salz in die Flamme …'],[.1,'Lithium: karminrot'],[.35,'Natrium: gelb'],[.6,'Kalium: violett']],
 halogene:[[0,'Fluor ist zu gefährlich – nur in der Tabelle'],[.2,'Chlor: ein gelbgrünes Gas'],[.4,'Brom: eine rotbraune Flüssigkeit mit Dampf'],[.6,'Iod: dunkle Kristalle, violetter Dampf']],
 iod:[[0,'Iodkristalle werden vorsichtig erwärmt'],[.2,'Violetter Dampf – ohne Flüssigkeit!'],[.6,'Am kalten Uhrglas wachsen neue Kristalle']],
 nacl:[[0,'Geschmolzenes Natrium wird in Chlorgas getaucht'],[.2,'Grell gelbe Flamme!'],[.6,'Weißer Rauch: Natriumchlorid – Kochsalz']],
 edelgase:[[0,'Drei Röhren mit Edelgasen'],[.15,'Unter Spannung leuchtet jedes Gas anders'],[.75,'Helium rosa, Neon rot-orange, Argon violett']],
 rutherford:[[0,'Alpha-Teilchen werden auf eine hauchdünne Goldfolie geschossen'],[.1,'Die meisten fliegen geradeaus hindurch …'],[.6,'… einige werden abgelenkt, ganz wenige prallen zurück!']]};
// Kreidetafel: ein Merksatz je geschafftem Versuch
const SATZ={schneiden:'Natrium: weich, an der Luft matt',natrium_wasser:'Natrium + Wasser → Natronlauge + Wasserstoff',drei_wasser:'Li → Na → K: immer heftiger',flamme:'Li karminrot, Na gelb, K violett',halogene:'Cl Gas, Br flüssig, I fest',iod:'Iod sublimiert: fest → gasförmig',nacl:'Natrium + Chlor → Natriumchlorid',edelgase:'Edelgase reagieren kaum',rutherford:'Atom: winziger Kern, fast leere Hülle'};
// ---------- Was gerade auf dem Tisch steht ----------
const text=(l,p)=>{let t='';for(const [a,s] of l||[])if(p>=a)t=s;return t};
function lesen(){
 const im=K.B.screen()==='lab6',L=im&&K.B.ui().l6||null,e=L?.x?K.B.exps().find(e=>e.id===L.x):null;
 return{e,ph:im?L?.phase||'list':'neben',p:!e?0:L.phase==='run'?L.p:['safety','pred','ready'].includes(L.phase)?0:1};
}
function buehne(){
 const k=lage.e?lage.e.id:lage.ph==='neben'?schluessel:'';if(k===schluessel)return;
 schluessel=k;A?.weg();A=k&&GERAETE[k]?aufbau(k):null;if(A){tisch.add(A.gruppe);tisch.updateMatrixWorld(true)}
}
// im Ueberblick die Merksaetze der schon ausgewerteten Versuche, sonst der Name des Versuchs
function kreide(){
 const e=lage.e,ok=K.B.exps().filter(e=>K.B.erledigt(e.id)).slice(-4).map(e=>[SATZ[e.id],'#ffe9a8']);
 raum.kreide.male(e?e.n.replace(' ★','').replace(/ \(.*/,''):'Elementfamilien',e?[['1. Vermuten'],['2. Genau beobachten'],['3. Deuten'],['Zu welcher Familie gehört es?','#ffe9a8'],...lage.ph==='done'?[[SATZ[e.id],'#bfe3ff']]:[]]:ok.length?ok:[['Alkalimetalle: Li, Na, K','#ffe9a8'],['Halogene: F, Cl, Br, I'],['Edelgase: He, Ne, Ar'],['Was haben sie gemeinsam?']]);
}
// ---------- Schilder an den Geraeten und Stoffen ----------
let schilder=[];const _v=V(0,0,0);
function schilderNeu(){const w=$('#lab-schilder');w.innerHTML='';schilder=[];if(!A||!['pred','ready'].includes(lage.ph))return;for(const [t,o] of A.teile){const e=document.createElement('div');e.className='schild';e.textContent=t;w.append(e);schilder.push({e,o:V(...o),b:e.offsetWidth})}}
function schilderTakt(){
 if(!schilder.length)return;const l=fr[0]*innerWidth+6,r=fr[1]*innerWidth-6,mx=(l+r)/2,ys=[];
 for(const s of schilder){_v.copy(s.o);A.gruppe.localToWorld(_v).project(W.kamera);let x=(_v.x*.5+.5)*innerWidth,y=klemm((.5-_v.y*.5)*innerHeight,fr[2]*innerHeight+14,fr[3]*innerHeight-10);s.links??=x<mx;x=klemm(x+(s.links?-s.b-12:12),l,Math.max(l,r-s.b));for(const q of ys)if(Math.abs(q[1]-y)<26&&x<q[0]+q[2]+4&&q[0]<x+s.b+4)y=q[1]+(y<q[1]?-27:27);ys.push([x,y,s.b]);s.e.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translateY(-50%)`}
}
// Text unter dem laufenden Versuch: was man gerade sieht
let zeile='';function anzeige(){
 const e=lage.e,l=$('#lab-lauf'),an=!!e&&lage.ph==='run';l.classList.toggle('an',an);if(!an)return;
 const s=text(TEXTE[e.id],p);if(s!==zeile){zeile=s;l.lastChild.textContent=s}
 l.style.transform=`translateX(${klemm((fr[0]+fr[1])/2*innerWidth-l.offsetWidth/2,10,Math.max(10,innerWidth-l.offsetWidth-10)).toFixed(0)}px)`;
}
// ---------- Kamera ----------
const zieh={g:0,n:0,z:1},kam={},kv={},TEILE=['x','y','z','g','n','d','q','r','f'];let traege=.45,fr=[.03,.97,.07,.93];
// Teil des Bildes, den das Fenster des Spiels nicht verdeckt: [links, rechts, oben, unten]
function frei(){
 const w=K.rahmen.contentDocument.querySelector('#screen .win');if(lage.ph==='run'||!w||lage.ph==='neben')return[.04,.96,.07,.84];
 return innerWidth>innerHeight?[.02,Math.max(.3,w.offsetLeft/innerWidth-.02),.06,.94]:[.03,.97,.05,Math.max(.25,w.offsetTop/innerHeight-.02)];
}
function blickZiel(){
 const asp=innerWidth/innerHeight,hoch=asp<1,sicher=lage.ph==='safety',nah=A&&lage.ph!=='neben';
 const rahmen=!nah?hoch?[-.80,.80,-.40,1.10]:[-1.25,1.25,-.35,1.10]:sicher?[-.93,.34,-.05,.48]:['pred','ready'].includes(lage.ph)?A.rahmen:A.nah,[g,n]=!nah?[-.05,.16]:sicher?[-.10,.24]:A.blick,fov=!nah?hoch?60:50:sicher?40:34;
 const G=g+zieh.g,N=klemm(n+zieh.n,.03,1.15),r=einrahmen(rahmen,[G,N],fov,asp,fr);return{x:r.z.x,y:r.z.y,z:r.z.z,g:G,n:N,d:Math.min(r.d*zieh.z,4.7),q:r.dreh[0],r:r.dreh[1],f:fov};
}
const daempf=(k,z,dt)=>{const w=2/traege,x=w*dt,e=1/(1+x+.48*x*x+.235*x*x*x),c=kam[k]-z,t=(kv[k]+w*c)*dt;kv[k]=(kv[k]-w*t)*e;kam[k]=z+(c+t)*e};
function kamera(dt){
 const z=blickZiel(),k=W.kamera;traege+=(.42-traege)*(1-Math.exp(-dt*.7));for(const t of TEILE)daempf(t,z[t],dt);
 const g=kam.g+Math.sin(W.t*.21)*.012,n=kam.n+Math.sin(W.t*.17)*.006;k.position.set(kam.x+Math.sin(g)*Math.cos(n)*kam.d,kam.y+Math.sin(n)*kam.d,kam.z+Math.cos(g)*Math.cos(n)*kam.d);tisch.localToWorld(k.position);_v.set(kam.x,kam.y,kam.z);k.lookAt(tisch.localToWorld(_v));k.rotateY(kam.q);k.rotateX(kam.r);if(Math.abs(k.fov-kam.f)>.001){k.fov=kam.f;k.updateProjectionMatrix()}k.updateMatrixWorld();
}
function kameraStart(){Object.assign(kam,{x:0,y:.30,z:-.6,g:-.10,n:.10,d:4.9,q:0,r:0,f:innerWidth<innerHeight?66:58});for(const t of TEILE)kv[t]=0;traege=1.25}
// Finger und Maus neben dem Fenster: drehen und naeher heran. Das Fenster des Spiels liegt ueber dem ganzen Bild, also dort zuhoeren
function finger(){
 const d=K.rahmen.contentDocument,z=new Map();let kneif=0;const hier=e=>W.raum&&!e.target.closest?.('.win,.dialog,button');
 d.addEventListener('pointerdown',e=>{if(hier(e))z.set(e.pointerId,[e.clientX,e.clientY]);kneif=0});
 d.addEventListener('pointermove',e=>{const q=z.get(e.pointerId);if(!q)return;const dx=e.clientX-q[0],dy=e.clientY-q[1];q[0]=e.clientX;q[1]=e.clientY;if(z.size===1){zieh.g=klemm(zieh.g-dx*.0052,-.75,.75);zieh.n=klemm(zieh.n+dy*.0040,-.45,.60)}else{const [a,b]=[...z.values()],l=Math.hypot(a[0]-b[0],a[1]-b[1]);if(kneif)zieh.z=klemm(zieh.z*kneif/l,.5,1.5);kneif=l}});
 for(const n of ['pointerup','pointercancel'])d.addEventListener(n,e=>{z.delete(e.pointerId);kneif=0});
 d.addEventListener('wheel',e=>{if(hier(e))zieh.z=klemm(zieh.z*(1+Math.sign(e.deltaY)*.08),.5,1.5)},{passive:true});
}
// ---------- Takt ----------
let zuletzt='',uhr=0;
function takt(dt){
 kernTakt(dt);if(K.B.busy())lage=lesen();const k=[lage.e?.id,lage.ph].join();
 if(k!==zuletzt){const alt=schluessel;zuletzt=k;buehne();if(schluessel!==alt||!A)zieh.g=zieh.n=0,zieh.z=1;kreide();schilderNeu();uhr=0}
 if((uhr-=dt)<=0){uhr=.4;fr=frei()}
 p=lage.p;if(A)A.takt(p);const an=new Set;if(A&&lage.ph==='run')for(const [n,a,b] of A.klang)if(p>=a&&p<=b)an.add(n);Ton.geraete(an,p);
 const weich=raum.L.weich;weich.value+=((A&&lage.ph!=='neben'?1:.12)-weich.value)*(1-Math.exp(-dt*3));kamera(dt);figurenTakt(dt);schilderTakt();anzeige();
}
// ---------- Hinein und hinaus ----------
const LICHTER=['himmel','sonne','sonneFarbe','lampen'];let merk={},blitMat=null;
// Mehrere Bilder hintereinander zeichnen. three.js rechnet pro Bildnummer nur einmal, darum wird sie hier selbst weitergezaehlt
const zaehl=()=>W.R.updateFrame(),bilder=n=>{for(let i=0;i<n;i++){zaehl();W.bild(1/60)}};
// Ein frisches Bild vom Platz fuer den Blick aus dem Fenster: Die Kamera steht dafuer hoch ueber dem Platz und schaut zur grossen Tafel
const FOTO=[[16,9,8],[0,13,-24]];
function fensterBild(){
 const k=W.kamera,F=raum.foto,t=Math.max(Math.tan(32*GRAD),1/k.aspect);k.fov=2*Math.atan(t)/GRAD;k.position.set(...FOTO[0]);k.up.set(0,1,0);k.lookAt(...FOTO[1]);k.updateProjectionMatrix();k.updateMatrixWorld();
 B.neustart();bilder(6);
 const v=new T.PerspectiveCamera();v.lookAt(-Math.hypot(FOTO[1][0]-FOTO[0][0],FOTO[1][2]-FOTO[0][2]),FOTO[1][1]-FOTO[0][1],0);F.M.value.multiplyMatrices(k.projectionMatrix,new T.Matrix4().makeRotationFromQuaternion(v.quaternion).invert());   // im Raum liegt die Tafel genau hinter der Fenstermitte
 if(!blitMat){blitMat=new T.NodeMaterial();blitMat.quelle=texture(B.taau._resolveRenderTarget.texture);blitMat.colorNode=blitMat.quelle.sample(uv());blitMat.quad=new T.QuadMesh(blitMat)}blitMat.quelle.value=B.taau._resolveRenderTarget.texture;W.R.setRenderTarget(F.t);blitMat.quad.render(W.R);W.R.setRenderTarget(null);
}
// alle Geraete einmal zeichnen, damit spaeter beim Auswaehlen nichts ruckelt
function vorwaermen(){
 const l=Object.keys(GERAETE).map(aufbau);for(const a of l){tisch.add(a.gruppe);tisch.updateMatrixWorld(true);a.takt(.55)}
 const m=[];raum.szene.traverse(o=>{m.push([o,o.visible,o.frustumCulled]);o.visible=true;o.frustumCulled=false});zaehl();B.kette.render();for(const [o,v,f] of m){o.visible=v;o.frustumCulled=f}for(const a of l)a.weg();
}
const PLAETZE=[[1.45,0,-1.80,.56,.45],[2.15,0,-1.88,.50,.10],[2.02,0,1.88,.50,Math.PI-.25]];   // x, y, z, Groesse, Blickrichtung: bis zu drei Stoffmon aus dem Team schauen zu
let gaeste=[];
function umzug(hinein){
 const s=hinein?raum.szene:W.szene;figuren.szene=s;s.add(figuren.flecken);if(hinein)gaeste=[spiel.held,...mon.liste.filter(m=>K.B.inTeam(m.sp)).slice(0,3).map(m=>m.f)];
 gaeste.forEach((f,i)=>{
  if(hinein){merk[f.name]={pos:f.pos.clone(),dreh:f.dreh,s:f.wurzel.scale.x,h:f.hoehe,hub:f.hub,sicht:f.sicht,fy:f.fussY,neig:f.wurzel.rotation.z};const [x,y,z,g,d]=i?PLAETZE[i-1]:[1.28,0,1.80,1,Math.PI-.35],q=g/f.wurzel.scale.x;f.hoehe*=q;f.hub*=q;f.wurzel.scale.setScalar(g);f.wurzel.rotation.z=0;f.pos.set(x,y,z);f.fussY=y;f.dreh=d;f.sicht=true;f.spiele('Idle')}
  else{const a=merk[f.name];f.wurzel.scale.setScalar(a.s);f.wurzel.rotation.z=a.neig;f.hoehe=a.h;f.hub=a.hub;f.pos.copy(a.pos);f.fussY=a.fy;f.dreh=a.dreh;f.sicht=a.sicht}
  f.umzug(s)});
}
const imKern=an=>{if(an)K.rahmen.contentDocument.body.dataset.raum=1;else delete K.rahmen.contentDocument.body.dataset.raum};
async function rein(){
 fensterBild();for(const k of LICHTER)merk[k]=U[k].value.clone?.()??U[k].value;
 const s=raum.szene;raumLicht(W.zeit);U.himmel.value.multiplyScalar(.10);U.sonne.value.copy(raum.L.richtung.value);U.sonneFarbe.value.multiplyScalar(.15);U.lampen.value=0;
 if(!tisch){tisch=new T.Group();tisch.position.set(1.60,.90,0);tisch.rotation.y=Math.PI/2;s.add(tisch);tisch.updateMatrixWorld(true);raum.takt.push(takt);for(const l of [raum.sonne,raum.lampe])l.shadow.camera.layers.enable(1)}
 B.pass.scene=s;W.raum=raum;stimmung(raum.z);figuren.leucht.value=.8/raum.z.belichtung;B.g.strahl.value=B.g.tief.value=0;raumSpiegel();umzug(true);
 schluessel=zuletzt='';A=null;lage=lesen();imKern(true);O.lab.classList.add('an');kameraStart();
 if(!labor.warm){vorwaermen();labor.warm=true}B.neustart();bilder(3);await W.R.backend.device.queue.onSubmittedWorkDone();kameraStart();
}
function raus(){
 Ton.geraete(new Set,0);Ton.raum('stadt');A?.weg();A=null;schluessel='';O.lab.classList.remove('an');for(const k of LICHTER){const v=merk[k];if(v.copy)U[k].value.copy(v);else U[k].value=v}
 umzug(false);W.raum=null;B.pass.scene=W.szene;W.zeitGesetzt(W.z);spiel.drin=false;imKern(false);schau(null,true);
}
// Betreten: loest sich auf, wenn man wieder draussen ist. Klappt der Raum nicht, bleibt das Fenster mit den gezeichneten Versuchen
async function betreten(){
 if(labor.an)return;labor.an=true;if(!O.lab)anzeigeBau();K.rahmen.style.visibility='hidden';O.hud.classList.remove('an');Ton.spiel('tuer');let gut=true;const s=O.blende.firstChild,uhr=setTimeout(()=>s.classList.add('an'),700);
 try{await blende(async()=>{try{await raumBau();spiel.drin=true;await rein();Ton.raum('labor')}catch(e){gut=false;console.error(e);if(W.raum)raus();spiel.drin=false}finally{clearTimeout(uhr);s.classList.remove('an');K.rahmen.style.visibility=''}});
  await kernFrei();if(gut){Ton.spiel('tuer');await blende(async()=>raus())}
 }finally{O.hud.classList.add('an');labor.an=false}
}
let gang=null;export const labor={an:false,warm:false,betreten:()=>gang=betreten(),fertig:()=>gang,vorladen:()=>raumBau().catch(()=>{}),get A(){return A},get p(){return p},get lage(){return lage},kam,zieh};
