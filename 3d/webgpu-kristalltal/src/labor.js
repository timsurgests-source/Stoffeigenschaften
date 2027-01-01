// Salzlabor: betreten und verlassen, Aufgabenfenster am Rand, Kamera und Beschriftung.
// Raum: laborraum.js · Versuche: versuche.js · Schritte, Texte und Wertung kommen aus dem 2D-Spiel (dort das Fenster "lab7"). Hier wird jedes Bild nachgesehen, wo es gerade steht
import * as T from 'three/webgpu';
import {texture,uv} from 'three/tsl';
import {W,U,klemm} from './welt.js';
import {B,stimmung} from './bild.js';
import {raum,raumBau,raumLicht,raumHell,raumSpiegel,raumRuht} from './laborraum.js';
import {VERSUCHE,einrahmen} from './versuche.js';
import {O,zeichen,blende,melden} from './oberflaeche.js';
import {figuren,figurenTakt} from './figuren.js';
import {himmelRuht} from './himmel.js';
import {G} from './gelaende.js';
import {scan} from './scan.js';
import {spiel,schau} from './spiel.js';
import {A as K} from './ablauf.js';
import {Ton} from './ton.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),GRAD=Math.PI/180,$=s=>O.lab.querySelector(s);
let tisch=null,hof=null,ort=null,wechselt=false,A=null,p=0,k={ph:'list'},zu=null,war='';   // A = Versuch auf dem Tisch, p = Fortschritt, k = Stand des 2D-Spiels (gleich in lesen), ort = Platz in der Stadt, an dem der Versuch steht (null = Laborraum)
const platz=()=>ort?hof:tisch,ortVon=x=>VERSUCHE[x]?.hof||null;
// ---------- Aussehen ----------
const CSS=`
#lab{position:fixed;inset:0;z-index:12;pointer-events:none;visibility:hidden}#lab.an{visibility:visible}#lab>*{transition:opacity .35s,transform .45s cubic-bezier(.3,.7,.3,1)}#lab:not(.da)>*{opacity:0!important;pointer-events:none!important}
#lab-zu{position:absolute;left:calc(18px + env(safe-area-inset-left));top:calc(18px + env(safe-area-inset-top));display:flex;align-items:center;gap:8px;padding:12px 20px 12px 13px;border-radius:30px;font-weight:650;pointer-events:auto}#lab-zu svg{width:22px;height:22px;color:var(--gold)}#lab.lauf #lab-zu{opacity:0;pointer-events:none}
#lab-lauf{position:absolute;left:50%;bottom:calc(22px + env(safe-area-inset-bottom));transform:translate(-50%,24px);opacity:0;width:max-content;max-width:calc(100vw - 32px);padding:12px 24px;border-radius:26px;background:rgba(12,18,26,.80);border:1px solid var(--rand);text-align:center;font-size:18px}#lab-lauf span{display:block;font-size:13.5px;opacity:.75}#lab.lauf #lab-lauf{opacity:1;transform:translate(-50%,0)}
.schild{position:absolute;left:0;top:0;padding:4px 11px;border-radius:12px;background:rgba(12,18,26,.74);border:1px solid rgba(255,232,196,.22);font-size:14px;font-weight:600;white-space:nowrap;will-change:transform;animation:lab-auf .4s}.schild.stoff{font-size:15px;background:rgba(255,213,150,.94);color:#2b1a08;border:0}@keyframes lab-auf{from{opacity:0}}
#blende span{position:absolute;inset:0;display:grid;place-items:center;font-size:19px;color:#e9dcc8;opacity:0;transition:opacity .4s}#blende span.an{opacity:.9}
#core{transition:opacity .3s}
#core.lauf{opacity:0;pointer-events:none!important}
@media(max-width:700px),(max-height:520px){#lab-zu{left:calc(10px + env(safe-area-inset-left));top:calc(10px + env(safe-area-inset-top));padding:9px 15px 9px 9px;font-size:15px}#lab-lauf{font-size:16px;padding:10px 18px}.schild{font-size:12px;padding:3px 8px}.schild.stoff{font-size:13px}}
`;
function anzeigeBau(){
 const s=document.createElement('style');s.textContent=CSS;document.head.append(s);const e=O.lab=document.createElement('div');e.id='lab';
 e.innerHTML=`<div id="lab-schilder"></div><button id="lab-zu">${zeichen('zurueck')}<span>Zum Marktplatz</span></button><div id="lab-lauf" role="status"><b></b><span>Tippen zum Überspringen</span></div>`;document.body.append(e);
 O.blende.innerHTML=`<span>${AUF}</span>`;$('#lab-zu').onclick=()=>K.taste({key:'Escape'});finger();
}
// ---------- Wo steht das 2D-Spiel gerade? ----------
function lesen(){if(labor.fest)return labor.fest;const s=K.B.fenster(),l=K.B.ui().l7||{},an=s==='lab7';return{an,x:an?l.x||'':k.x||'',ph:an?l.phase:k.ph,p:l.phase==='run'?l.p:/obs|deut|done/.test(l.phase)?1:0}}
function folgen(){
 k=lesen();const laeuft=k.an&&k.ph==='run',c=K.core;c.classList.toggle('rand',k.an);c.classList.toggle('lauf',laeuft);c.contentDocument.body.classList.toggle('rand',k.an);O.lab.classList.toggle('lauf',laeuft);O.lab.classList.toggle('fern',!k.an);
 if(k.x!==A?.id&&ortVon(k.x)!==ort){if(zu&&!wechselt)wechsel(ortVon(k.x));if(ort)return}
 else if(k.x!==A?.id){A?.weg();A=null;zieh.g=zieh.n=0;zieh.z=1;if(VERSUCHE[k.x]){A=VERSUCHE[k.x]();A.id=k.x;platz().add(A.gruppe);platz().updateMatrixWorld(true)}}
 p=k.p;if(laeuft){const t=c.contentDocument.querySelector('#l7-svg>text:last-of-type')?.textContent;if(t)$('#lab-lauf b').textContent=t}
 const n=[k.x,k.ph,innerWidth,innerHeight].join();if(n!==war){war=n;if(laeuft){zieh.g=zieh.n=0;zieh.z=1}schilderNeu();kreide()}
 labor.laeuft=laeuft;
}
// Kreidetafel an der Wand: welcher Versuch, welche Schritte sind geschafft
const SCHRITTE=[['safety','Sicherheit'],['pred','Vermutung'],['ready run','Versuch'],['obs','Beobachtung'],['deut','Deutung']];
function kreide(){
 if(!raum.kreide)return;const e=A&&K.B.versuche().find(e=>e.id===A.id);if(!e)return raum.kreide.male('Salzlabor',[['Erst die Sicherheit,'],['dann eine Vermutung,','#ffe9a8'],['dann beobachten und deuten.']]);
 const i=k.ph==='done'?9:SCHRITTE.findIndex(s=>s[0].includes(k.ph));raum.kreide.male(e.n.replace(' ★',''),SCHRITTE.map(([,n],j)=>[(j<i?'✓ ':j===i?'→ ':'    ')+n,j<i?'#c9f0b4':j===i?'#ffe9a8':'#ffffff']));
}
// ---------- Schilder an den Geraeten und Stoffen ----------
let schilder=[];const _v=V(0,0,0);
function schilderNeu(){
 const w=$('#lab-schilder');w.innerHTML='';schilder=[];if(!A||k.ph==='run')return;
 for(const [t,o,g] of (p>=1?A.ende:A.teile)||[]){const e=document.createElement('div');e.className='schild '+(p>=1?'stoff':'');e.textContent=t;w.append(e);schilder.push({e,o:V(...o),g:g||A.gruppe,b:e.offsetWidth})}
}
function schilderTakt(){
 if(!schilder.length)return;const f=frei(),l=f[0]*innerWidth+6,r=f[1]*innerWidth-6,ob=f[2]*innerHeight+16,un=f[3]*innerHeight-10,mx=(l+r)/2,da=[];
 for(const s of schilder){_v.copy(s.o);s.g.localToWorld(_v).project(W.kamera);let x=(_v.x*.5+.5)*innerWidth,y=klemm((.5-_v.y*.5)*innerHeight,ob,un);s.links??=x<mx;x=klemm(x+(s.links?-s.b-12:12),l,Math.max(l,r-s.b));
  for(const d of da)if(x<d[0]+d[2]+4&&d[0]<x+s.b+4&&Math.abs(y-d[1])<27)y=d[1]+(y<d[1]?-28:28);da.push([x,y,s.b]);s.e.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translateY(-50%)`}
}
// ---------- Kamera ----------
const zieh={g:0,n:0,z:1},kam={},kv={},TEILE=['x','y','z','g','n','d','q','r','f'];let traege=.45;
// Teil des Bildes, den das Aufgabenfenster nicht verdeckt: [links, rechts, oben, unten]
function frei(){if(pruefen.frei)return pruefen.frei;if(k.ph==='run')return[.03,.97,.05,.88];const c=K.core;if(!c||!k.an)return[0,1,0,1];return innerWidth>innerHeight?[.02,c.offsetLeft/innerWidth-.02,.10,.95]:[.03,.97,.07,c.offsetTop/innerHeight-.02]}
function blickZiel(){
 const asp=innerWidth/innerHeight,hoch=asp<1,rahmen=A?A.rahmen:hoch?[-2.10,.45,-.45,1.50]:[-2.50,.75,-.55,1.52],[g,n]=A?A.blick:[-.10,.15],ecke=[g+zieh.g,klemm(n+zieh.n,.03,1.15)],weit=A?.weit||4.35;let fov=A?34:hoch?66:56,r=einrahmen(rahmen,ecke,fov,asp,frei());
 // Ist hinter der Kamera eine Wand (A.weit), schaut sie von naeher mit weiterem Winkel
 if(A?.weit&&r.d>weit){fov=Math.min(78,2*Math.atan(Math.tan(fov/2*GRAD)*r.d/weit)/GRAD);r=einrahmen(rahmen,ecke,fov,asp,frei())}
 return{x:r.z.x,y:r.z.y,z:r.z.z,g:ecke[0],n:ecke[1],d:Math.min(r.d*zieh.z,weit),q:r.dreh[0],r:r.dreh[1],f:fov};
}
const daempf=(t,z,dt)=>{const w=2/traege,x=w*dt,e=1/(1+x+.48*x*x+.235*x*x*x),c=kam[t]-z,v=(kv[t]+w*c)*dt;kv[t]=(kv[t]-w*v)*e;kam[t]=z+(c+v)*e};
function kamera(dt){
 const z=blickZiel(),c=W.kamera;traege+=(.42-traege)*(1-Math.exp(-dt*.7));for(const t of TEILE)daempf(t,z[t],dt);
 const g=kam.g+Math.sin(W.t*.21)*.012,n=kam.n+Math.sin(W.t*.17)*.006;c.position.set(kam.x+Math.sin(g)*Math.cos(n)*kam.d,kam.y+Math.sin(n)*kam.d,kam.z+Math.cos(g)*Math.cos(n)*kam.d);platz().localToWorld(c.position);_v.set(kam.x,kam.y,kam.z);c.lookAt(platz().localToWorld(_v));c.rotateY(kam.q);c.rotateX(kam.r);if(Math.abs(c.fov-kam.f)>.001){c.fov=kam.f;c.updateProjectionMatrix()}c.updateMatrixWorld();
}
function kameraStart(){Object.assign(kam,{x:0,y:.42,z:-.6,g:-.16,n:.10,d:4.9,q:0,r:0,f:innerWidth<innerHeight?66:60});for(const t of TEILE)kv[t]=0;traege=1.25}
// Finger und Maus im Bild: drehen, naeher heran, laufenden Versuch ueberspringen
function finger(){
 const c=W.R.domElement,z=new Map();let kneif=0,tipp=null;const nurHier=f=>e=>{if(O.lab.classList.contains('da'))f(e)};
 c.addEventListener('pointerdown',nurHier(e=>{z.set(e.pointerId,[e.clientX,e.clientY]);kneif=0;tipp=z.size===1?[e.clientX,e.clientY,performance.now()]:null}));
 c.addEventListener('pointermove',nurHier(e=>{const q=z.get(e.pointerId);if(!q||tipp&&Math.hypot(e.clientX-tipp[0],e.clientY-tipp[1])<9)return;tipp=null;const dx=e.clientX-q[0],dy=e.clientY-q[1];q[0]=e.clientX;q[1]=e.clientY;if(z.size===1){zieh.g=klemm(zieh.g-dx*.0052,-.75,.75);zieh.n=klemm(zieh.n+dy*.0040,-.45,.60)}else{const [a,b]=[...z.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(kneif)zieh.z=klemm(zieh.z*kneif/d,.5,1.5);kneif=d}}));
 c.addEventListener('pointerup',nurHier(()=>{if(tipp&&performance.now()-tipp[2]<350&&k.ph==='run')K.B.ueberspringen()}));
 for(const n of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(n,e=>{z.delete(e.pointerId);kneif=0;if(n!=='pointerup')tipp=null});
 c.addEventListener('wheel',nurHier(e=>{zieh.z=klemm(zieh.z*(1+Math.sign(e.deltaY)*.08),.5,1.5)}),{passive:true});
}
// ---------- Takt ----------
function takt(dt){
 folgen();if(raum.brenner)raum.brenner.intensity=0;const l=k.ph==='run';if(A){A.hell=1;A.takt(p)}const an=new Set;if(l&&A)for(const [n,a,b] of A.klang)if(p>=a&&p<=b)an.add(n);Ton.geraete(an,p);
 if(!ort)raumHell(raum.hell+((A?.hell??1)-raum.hell)*(1-Math.exp(-dt*2.2)));kamera(dt);figurenTakt(dt);schilderTakt();
 K.takt();if(zu&&!K.B.busy()){const f=zu;zu=null;f()}                                                                            // Fenster im 2D-Spiel ist zu: hinaus
}
// ---------- Hinein und hinaus ----------
const LICHTER=['himmel','sonne','sonneFarbe','lampen'];let merk={},blitMat=null;
// Mehrere Bilder hintereinander zeichnen. three.js rechnet pro Bildnummer nur einmal, darum wird sie hier selbst weitergezaehlt
const zaehl=()=>W.R.updateFrame(),bilder=n=>{for(let i=0;i<n;i++){zaehl();W.bild(1/60)}};
// Ein frisches Bild vom Marktplatz fuer den Blick aus dem Fenster (Kamera steht dafuer am Fenster des Labors)
function fensterBild(){
 const c=W.kamera,F=raum.foto,t=Math.max(Math.tan(32*GRAD),1/c.aspect);c.fov=2*Math.atan(t)/GRAD;c.position.set(17.5,12.0,-19.2);c.up.set(0,1,0);c.lookAt(17.5,12.5,-9.2);c.updateProjectionMatrix();c.updateMatrixWorld();
 B.neustart();bilder(6);
 F.M.value.multiplyMatrices(c.projectionMatrix,new T.Matrix4().makeRotationFromQuaternion(new T.Quaternion().setFromAxisAngle(V(0,1,0),-Math.PI/2).multiply(c.quaternion)).invert());   // Die Fenster schauen nach Sueden, im Raum ist das die Richtung -x
 if(!blitMat){blitMat=new T.NodeMaterial();blitMat.quelle=texture(B.taau._resolveRenderTarget.texture);blitMat.colorNode=blitMat.quelle.sample(uv());blitMat.quad=new T.QuadMesh(blitMat)}blitMat.quelle.value=B.taau._resolveRenderTarget.texture;F.t.setSize(1280,800);W.R.setRenderTarget(F.t);blitMat.quad.render(W.R);W.R.setRenderTarget(null);
}
// alle Versuche einmal zeichnen, damit spaeter beim Auswaehlen nichts ruckelt
function vorwaermen(){
 const l=Object.values(VERSUCHE).filter(f=>!f.hof).map(f=>f());for(const a of l){tisch.add(a.gruppe);tisch.updateMatrixWorld(true);a.takt(.55)}const m=[];raum.szene.traverse(o=>{m.push([o,o.visible,o.frustumCulled]);o.visible=true;o.frustumCulled=false});zaehl();B.kette.render();for(const [o,v,f] of m){o.visible=v;o.frustumCulled=f}for(const a of l)a.weg();
}
// Licht der Stadt und Platz der Figur merken, beim Verlassen kommt beides zurueck
function merken(){for(const l of LICHTER)merk[l]=U[l].value.clone?.()??U[l].value;const f=spiel.held;merk.held={pos:f.pos.clone(),dreh:f.dreh}}
const stadtLicht=()=>{for(const l of LICHTER){const v=merk[l];if(v.copy)U[l].value.copy(v);else U[l].value=v}};
function raumAn(){raumLicht(W.zeit);U.himmel.value.multiplyScalar(.10);U.sonne.value.copy(raum.L.richtung.value);U.sonneFarbe.value.multiplyScalar(.15);U.lampen.value=0;B.pass.scene=raum.szene;W.raum=raum;stimmung(raum.z);figuren.leucht.value=.8/raum.z.belichtung;B.g.strahl.value=B.g.tief.value=0}
// Versuch an seinem Ort in der Stadt (Siedehaus, Bernds Hof): Dort steht schon alles bereit, und wer da arbeitet, hilft mit
async function hin(H){
 A?.weg();A=null;Ton.geraete(new Set,0);if(ort)ortEnde();if(W.raum)raumRuht();
 if(!hof){hof=new T.Group();W.szene.add(hof);W.takt.unshift(dt=>{if(ort)takt(dt)})}hof.position.set(...H.ort());hof.rotation.y=H.dreh;hof.updateMatrixWorld(true);
 ort=H;stadtLicht();stadtWacht();W.raum=null;B.pass.scene=W.szene;W.zeitGesetzt(W.z);U.loch.value=0;Ton.raum('stadt');figuren.szene=W.szene;W.szene.add(figuren.flecken);
 const h=spiel.dinge.find(d=>d.id===H.wer).f;merk.mit={f:h,pos:h.pos.clone(),dreh:h.dreh};for(const [f,[x,z]] of [[spiel.held,H.leute.held],[h,H.leute.wer]]){hof.localToWorld(f.pos.set(x,0,z));f.pos.y=spiel.steh(f.pos.x,f.pos.z);f.dreh=Math.atan2(hof.position.x-f.pos.x,hof.position.z-f.pos.z);f.neu=true;f.spiele('Idle')}spiel.held.umzug(W.szene);U.held.value.copy(spiel.held.pos);
 war='';O.lab.classList.add('da');folgen();kameraStart();Object.assign(kam,blickZiel(),{d:H.anflug});B.neustart();bilder(3);await W.R.backend.device.queue.onSubmittedWorkDone();
}
function ortEnde(){ort=null;const {f,pos,dreh}=merk.mit;f.pos.copy(pos);f.dreh=dreh;f.neu=true}
const AUF='Das Salzlabor wird aufgeschlossen …';
function wechsel(H){wechselt=true;const s=O.blende.firstChild;s.textContent=H?H.wo:'Zurück ins Salzlabor …';s.classList.add('an');let gut=true;blende(async()=>{if(zu)try{await(H?hin(H):rein())}catch(e){gut=false;console.error(e)}}).finally(()=>{wechselt=false;s.classList.remove('an');setTimeout(()=>{s.textContent=AUF},500);if(!gut&&zu){kaputt();const f=zu;zu=null;f()}})}
const kaputt=()=>{labor.kaputt=true;melden('Der Laborraum lässt sich gerade nicht laden. Du kannst hier trotzdem forschen.','kolben')};
// Im Raum braucht die Stadt weder Schattenkarte noch Himmelsbild noch Bodenkarten: 80 MB weniger Grafikspeicher. Beim naechsten Bild der Stadt entsteht alles von selbst neu
const stadtRuht=()=>{W.sonne.shadow.map?.setSize(1,1);himmelRuht(true);for(const b of [...G.bilder,...scan.bilder||[]]){b.dispose();b.needsUpdate=true}},stadtWacht=()=>{W.sonne.shadow.needsUpdate=true;himmelRuht(false)};
// In den Laborraum, von draussen oder vom Versuch in der Stadt
async function rein(){
 await raumBau();A?.weg();A=null;if(ort)ortEnde();fensterBild();const s=raum.szene,f=spiel.held;
 if(!tisch){tisch=new T.Group();tisch.position.set(1.60,.90,0);tisch.rotation.y=Math.PI/2;s.add(tisch);tisch.updateMatrixWorld(true);raum.takt.push(takt);for(const l of [raum.sonne,raum.lampe])l.shadow.camera.layers.enable(2)}
 raumAn();stadtRuht();raumSpiegel();figuren.szene=s;s.add(figuren.flecken);f.pos.set(1.02,0,1.66);f.dreh=2.62;f.spiele('Idle');f.umzug(s);Ton.raum('labor');war='';O.lab.classList.add('da');kameraStart();
 if(!labor.warm){vorwaermen();labor.warm=true}B.neustart();bilder(3);await W.R.backend.device.queue.onSubmittedWorkDone();kameraStart();
}
function raus(){
 Ton.geraete(new Set,0);Ton.raum('stadt');A?.weg();A=null;k={ph:'list'};O.lab.classList.remove('an','da','lauf');const c=K.core,f=spiel.held;c.classList.remove('rand','lauf');c.contentDocument.body.classList.remove('rand');if(ort)ortEnde();stadtLicht();
 figuren.szene=W.szene;W.szene.add(figuren.flecken);f.pos.copy(merk.held.pos);f.dreh=merk.held.dreh;f.umzug(W.szene);stadtWacht();raumRuht();W.raum=null;B.pass.scene=W.szene;W.zeitGesetzt(W.z);spiel.drin=false;schau(null,true);
}
// Betreten, sobald das 2D-Spiel sein Laborfenster oeffnet. Laesst sich der Raum nicht laden, bleibt das Fenster des 2D-Spiels: Forschen geht dann trotzdem
async function betreten(){
 if(labor.an)return;labor.an=true;if(!O.lab)anzeigeBau();const c=K.core,s=O.blende.firstChild,H=ortVon(lesen().x);if(H)s.textContent=H.wo;const uhr=setTimeout(()=>s.classList.add('an'),700);O.lab.classList.add('an');O.hud.classList.remove('an');c.style.opacity=0;Ton.spiel('tuer');let gut=true;
 try{
  await blende(async()=>{try{merken();spiel.drin=true;await(H?hin(H):rein())}catch(e){gut=false;console.error(e);if(W.raum||ort)raus();spiel.drin=false}finally{clearTimeout(uhr);s.classList.remove('an')}});s.textContent=AUF;c.style.opacity='';
  if(!gut)return kaputt();
  await new Promise(r=>zu=r);Ton.spiel('tuer');await blende(raus);
 }finally{c.style.opacity='';O.lab.classList.remove('an','da');labor.an=false;if(!O.offen()&&!spiel.fahrt)O.hud.classList.add('an')}
}
// Nur zum Pruefen (bau/pruefung/labor.js): einen Versuch ohne Stadt und 2D-Spiel zeigen. x = Versuch, q = Fortschritt, bild = freier Bildteil
async function pruefen(x,q,zeit,bild){
 await raumBau();if(!tisch){tisch=new T.Group();tisch.position.set(1.60,.90,0);tisch.rotation.y=Math.PI/2;raum.szene.add(tisch);tisch.updateMatrixWorld(true);W.raum=raum;B.pass.scene=raum.szene;for(const l of [raum.sonne,raum.lampe])l.shadow.camera.layers.enable(2);figuren.leucht.value=.8;raum.takt.push(dt=>{raum.brenner.intensity=0;if(A){A.hell=1;A.takt(p)}raumHell(A?.hell??1);kamera(dt)})}
 raumLicht(zeit);U.himmel.value.set(.05,.05,.05);U.sonneFarbe.value.setScalar(0);U.sonne.value.copy(raum.L.richtung.value);U.lampen.value=0;stimmung(raum.z);B.g.strahl.value=B.g.tief.value=0;if(pruefen.zeit!==zeit){pruefen.zeit=zeit;A?.weg();A=null;raumSpiegel()}
 A?.weg();A=VERSUCHE[x]?.()||null;if(A){tisch.add(A.gruppe);tisch.updateMatrixWorld(true);for(let i=0;i<=20;i++)A.takt(q*i/20)}p=q;pruefen.frei=bild?.length===4?bild:null;zieh.g=zieh.n=0;zieh.z=1;kameraStart();for(let i=0;i<9;i++)kamera(1);B.neustart();
}
export const labor={an:false,warm:false,laeuft:false,fest:null,   // fest = Stand zum Pruefen, z. B. {an:true,x:'streusalz',ph:'run',p:.4}
 betreten,pruefen,get A(){return A},get p(){return p},kam,zieh};
