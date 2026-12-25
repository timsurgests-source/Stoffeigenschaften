// Ton: weiche Klaenge und leise Melodie (im Browser erzeugt), Stadt- und Laborgeraeusche (freie Aufnahmen, siehe LIZENZEN.md). Stimmen spricht der Kern
import {W,U,lade,klemm} from './welt.js';
import {O,zeichen} from './oberflaeche.js';
import {K as Kern} from './anschluss.js';
import {effekte} from './effekte.js';
import {G,hoehe} from './gelaende.js';
import {gebaut} from './karte.js';
import {stadt} from './stadt.js';
import {geschichte,beiKapitel} from './geschichte.js';
import {tafel} from './tafel.js';
import {KATZEN} from './tiere.js';
let c=null,aus=null,hall=null,musik=null,umw=null,haus=null,tisch=null,an=true;try{an=localStorage.getItem('stoffmon-ton')!=='0'}catch{}
export const Ton={get an(){return an},get bereit(){return !!probe},grund,spiel(n){if(an&&ac()&&K[n])try{K[n]()}catch{}},schritt,raum,geraete,tier};
// ---------- Grundgeruest ----------
function ac(){
 if(!c){const A=window.AudioContext||window.webkitAudioContext;if(!A)return null;try{c=new A()}catch{return null}
  aus=c.createDynamicsCompressor();aus.threshold.value=-14;aus.ratio.value=4;const g=c.createGain();g.gain.value=.8;aus.connect(g);g.connect(c.destination);
  // Nachhall aus abklingendem Rauschen
  const n=c.sampleRate*1.9|0,b=c.createBuffer(2,n,c.sampleRate);for(let k=0;k<2;k++){const d=b.getChannelData(k);let t=0;for(let i=0;i<n;i++){t+=(Math.random()*2-1-t)*.45;d[i]=t*Math.pow(1-i/n,3.2)}}hall=c.createConvolver();hall.buffer=b;const h=c.createGain();h.gain.value=.55;hall.connect(h);h.connect(aus)}
 if(c.state!=='running'&&!document.hidden)c.resume().catch(()=>{});return c}
function gain(v,ziel){const g=c.createGain();g.gain.value=v;g.connect(ziel);return g}
// Glockenton: Grundton + schnell verklingender Oberton, dazu etwas Hall
function ton(f,t=0,d=.6,v=.12,art='glocke',ziel=aus){
 const n=c.currentTime+t,teile=art==='glocke'?[[1,1,1],[2.76,.28,.35],[5.4,.10,.16]]:art==='holz'?[[1,1,.55],[3.9,.35,.12]]:[[1,1,1],[2,.22,.6]];
 for(const [m,s,l] of teile){const o=c.createOscillator(),g=c.createGain();o.type=art==='weich'?'triangle':'sine';o.frequency.value=f*m;g.gain.setValueAtTime(1e-4,n);g.gain.exponentialRampToValueAtTime(Math.max(v*s,2e-4),n+(art==='weich'?.03:.006));g.gain.exponentialRampToValueAtTime(1e-4,n+d*l);o.connect(g);g.connect(ziel);const w=c.createGain();w.gain.value=.4;g.connect(w);w.connect(hall);o.start(n);o.stop(n+d*l+.05)}
}
const folge=(l,s,d,v,a)=>l.forEach((f,i)=>ton(f,i*s,d,v,a));
let weiss=null;function rauschen(){if(!weiss){const n=c.sampleRate*2|0;weiss=c.createBuffer(1,n,c.sampleRate);const d=weiss.getChannelData(0);for(let i=0;i<n;i++)d[i]=Math.random()*2-1}const s=c.createBufferSource();s.buffer=weiss;s.loop=true;s.loopStart=0;return s}
export function zisch(t,d,f,q,v,f2,art='bandpass'){const n=c.currentTime+t,s=rauschen(),b=c.createBiquadFilter(),g=c.createGain();b.type=art;b.frequency.setValueAtTime(f,n);if(f2)b.frequency.exponentialRampToValueAtTime(f2,n+d);b.Q.value=q;g.gain.setValueAtTime(1e-4,n);g.gain.linearRampToValueAtTime(v,n+Math.min(.05,d*.2));g.gain.exponentialRampToValueAtTime(1e-4,n+d);s.connect(b);b.connect(g);g.connect(aus);s.start(n,Math.random());s.stop(n+d+.05)}
const K={
 klick(){ton(880,0,.12,.05,'holz')},tick(){folge([660,990],.08,.5,.10)},
 ok(){folge([523,659,784,1047],.075,.8,.10)},bad(){ton(233,0,.35,.16,'holz');ton(185,.13,.45,.16,'holz')},
 item(){folge([784,988,1175,1568],.08,.9,.10)},enc(){zisch(0,.5,500,1.2,.10,2400);folge([392,587,880],.10,.9,.09,'weich')},
 catch(){folge([523,659,784,659,784,1047,1319],.09,.9,.10)},fanfare(){folge([523,659,784],.11,.8,.10);for(const f of [523,784,1047])ton(f,.40,1.5,.08,'weich')},
 win(){folge([392,523,659,784,1047],.12,.9,.10);for(const f of [523,659,784,1047])ton(f,.68,2.2,.07,'weich')},lose(){folge([392,330,262],.2,.7,.10,'weich')},
 spark(){folge([1320,1760,2093],.05,.5,.05)},travel(){zisch(0,1.1,120,.8,.22,700);folge([196,262],.18,.6,.08,'weich')},
 klopfen(){for(const t of [0,.19,.38]){ton(148,t,.16,.20,'holz');zisch(t,.05,900,1.4,.07)}},foto(){zisch(0,.035,3200,1.6,.16);zisch(.075,.05,2100,1.6,.13);zisch(.13,.30,5200,.9,.018)},
 strom(){zisch(0,.9,90,2.2,.20,240);for(const f of [50,100,150])ton(f,0,1.7,.07,'weich');for(let i=0;i<7;i++)zisch(.1+Math.random()*.9,.03+Math.random()*.05,2600+Math.random()*2600,3,.07);folge([392,523,659,784],.13,1.2,.06,'weich')},
 tuer(){if(probe)stueck('tuer',{v:.55,ziel:aus,h:.15});else{zisch(0,.22,320,3,.20,160);ton(130,.16,.25,.18,'holz')}},glas(){if(probe)stueck('klirren',{v:.7,ziel:aus,k:.95+Math.random()*.12});else K.tick()},
};
// ---------- Waehrend im Kern jemand spricht, werden Musik und Geraeusche leiser ----------
const leiser=d=>{if(c){musik?.gain.setTargetAtTime(d?.10:.42,c.currentTime,.25);umw?.gain.setTargetAtTime(d?.45:1,c.currentTime,.25)}};
Kern.laut=leiser;
// ---------- Nachtmelodie: ruhiger Viervierteltakt, weiche Akkorde wie Licht hinter Fenstern, darueber einzelne helle Toene wie blinkende Reklamen. Acht Takte nachdenklich (d-Moll), acht helle (F-Dur) ab dem ersten geschafften Kapitel, dann acht Takte Pause ----------
const hz=n=>440*2**((n-69)/12),
 // je Takt: Bass, Akkord, Melodie als [Achtel, Ton, Laenge in Achteln]
 TAKTE=[[38,[57,60,64,65],[[1,76,2],[4,74,3]]],[34,[57,58,62,65],[[1,74,2],[5,69,3]]],[41,[57,60,64,67],[[2,72,2],[5,76,2]]],[36,[55,60,62,64],[[1,74,4]]],[38,[57,60,64,65],[[1,76,2],[4,81,3]]],[43,[58,62,65,69],[[1,79,2],[4,77,3]]],[45,[55,60,61,64],[[2,76,2],[5,73,2]]],[38,[57,60,64,65],[[1,74,6]]],
  [34,[57,58,62,65],[[0,77,1],[1,81,2],[4,86,3]]],[36,[58,60,64,67],[[0,79,1],[1,84,2],[5,88,2]]],[41,[57,60,64,67],[[0,81,1],[1,84,2],[4,81,1],[5,79,2]]],[38,[57,60,64,65],[[1,77,2],[4,76,3]]],[43,[58,62,65,69],[[0,74,1],[1,77,2],[4,81,1],[5,82,2]]],[36,[58,60,64,67],[[0,81,1],[1,79,2],[4,76,3]]],[41,[57,60,65,67],[[1,77,2],[3,81,1],[4,84,4]]],[41,[57,60,64,65],[[2,81,5]]]];
let dann=0,takt=0;function melodie(){
 if(!c||c.state!=='running'||!an)return;if(!musik)musik=gain(.42,aus);if(dann<c.currentTime)dann=c.currentTime+.2;
 const s=.36;while(dann<c.currentTime+1.6){const p=takt%24,hell=p>7;
  if(p<8||p<16&&geschichte.n>0){const [b,l,m]=TAKTE[p],t=dann-c.currentTime;ton(hz(b),t,s*7.5,.080,'weich',musik);if(hell)ton(hz(b+12),t+s*3,s*2,.040,'weich',musik);
   l.forEach((n,i)=>ton(hz(n),t+i*.035,s*7.8,.020,'weich',musik));for(const [a,n,d] of m)ton(hz(n),t+a*s+Math.random()*.012,Math.max(1.1,d*s*1.6),hell?.034:.028,'zupf',musik)}
  dann+=s*8;takt++}
}
// ---------- Aufnahmen: eine einzige Datei, die Tabelle nennt Anfang und Laenge jedes Stuecks (bau/klang.py) ----------
let probe=null,tab={},vor=0,holt=null;const zuletzt={};
async function proben(){
 const [j,b]=await Promise.all([lade('klang/klang.json','json',0),lade('klang/klang.mp3','arrayBuffer',0)]),p=await c.decodeAudioData(b),d=p.getChannelData(0);
 let i=0;while(i<d.length&&Math.abs(d[i])<.3)i++;vor=i/p.sampleRate;tab=j;probe=p;                    // Merkton am Anfang: Browser schneiden MP3-Dateien verschieden an
 lauf.stadt=schleife('stadt',umw,[-.65,.65]);for(const o of ORTE)o.l=schleife(o.n,umw,[0],o.k||1);lauf.uhr=schleife('uhr',haus,[.35]);for(const n in GERAET)lauf['g_'+n]=schleife(GERAET[n][2]||n,tisch,[0],GERAET[n][1]);
 raum(drin?'labor':'stadt');
}
// Einzelklang: v Lautstaerke, k Tempo und Tonhoehe, h Hall, zu = Seite, zu der er waehrenddessen wandert
function stueck(n,{v=1,k=1,pan=0,zu=null,t=0,h=0,ziel=umw}={}){
 if(!probe)return;const l=tab[n];let i=Math.random()*l.length|0;if(l.length>1&&i===zuletzt[n])i=(i+1)%l.length;zuletzt[n]=i;
 const s=c.createBufferSource(),p=c.createStereoPanner(),g=gain(v,p);s.buffer=probe;s.playbackRate.value=k;p.pan.value=klemm(pan,-1,1);if(zu!==null){p.pan.setValueAtTime(klemm(pan,-1,1),c.currentTime+t);p.pan.linearRampToValueAtTime(klemm(zu,-1,1),c.currentTime+t+l[i][1]/k)}s.connect(g);p.connect(ziel);if(h)p.connect(gain(h,hall));s.start(c.currentTime+t,vor+l[i][0],l[i][1]);
}
// Dauerklang: laeuft stumm mit und wird nur lauter und leiser gestellt. Zwei Stimmen an verschiedenen Stellen klingen breit
const lauf={};
function schleife(n,ziel,pan,k=1){
 const g=gain(0,ziel),[a,d]=tab[n][0],q=pan.map((x,i)=>{const s=c.createBufferSource(),p=c.createStereoPanner();s.buffer=probe;s.loop=true;s.loopStart=vor+a;s.loopEnd=vor+a+d;s.playbackRate.value=k;p.pan.value=x;s.connect(p);p.connect(g);s.start(0,vor+a+d*(i/pan.length+Math.random()*.2));return{s,p}});
 return{g,q,setze(v,traege=.6){g.gain.setTargetAtTime(v,c.currentTime,traege)}};
}
// ---------- Stadt: was man hoert, haengt davon ab, wo man steht und welche Lichter schon wieder brennen ----------
// Geraeusch n, Ort p (fest oder beweglich), Reichweite w, Lautstaerke v, Tempo k; an() = laeuft es gerade?
const ab=n=>()=>geschichte.n>=n,abends=()=>W.zeit==='nacht'||W.zeit==='abend',o=(n,x,z,w,v,k,an)=>({n,p:()=>[x,0,z],w,v,k,an});
const ORTE=[
 // Leuchtroehren surren: grosse Tafel, Leuchtwerk, Elektroladen, Elementlabor, Lichterstrasse, Neonfeld, Kernlabor, Atommodell
 o('summen',0,-23,15,.16,1,ab(3)),o('summen',-26,-10,9,.15,.98),o('summen',-26,12,7,.11,1.03),o('summen',26,-8,9,.13,1.05),o('summen',-6.5,63,9,.13,.97),o('summen',6.5,40,9,.12,1.02),o('summen',6.5,74,9,.12,1.06),o('summen',58,51,17,.17,.76),o('summen',62,-37,8,.11,1.04),o('summen',83,3,16,.17,.62,ab(4)),
 // Flammenschalen, Dampf aus Gullys und ueber der Saline, Wasser im Becken und im Schwimmbad, Grillen im Gras, schnurrende Katzen
 ...[-17,-10,-3].map((z,i)=>o('feuer',23.4,z,5,.30,[1,.9,1.08][i],ab(1))),...[[-1.6,34],[1.8,71],[38,3.4],[-52.5,3.2]].map(([x,z],i)=>o('dampf',x,z,2.8,.12,1-i*.04)),o('dampf',-61.5,-6,10,.13,.86),
 o('wasser',0,-13,8,.22,.95),o('bad',-44.5,56,13,.62,.9),...[[58,51,20],[-48,82,16],[-76,-44,18],[84,-34,18]].map(([x,z,w],i)=>o('grillen',x,z,w,.24,1-i*.02,abends)),...[0,2].map(i=>({n:'schnurren',p:()=>[KATZEN[i][1],0,KATZEN[i][3]],w:1.5,v:.5,k:1-i*.05}))];
let naechsterVogel=2,naechsteBahn=14,naechsterTropfen=1,naechsterFunke=6,blatt=null,drin=false;
// Seite, auf der ein Ort liegt (-1 links bis 1 rechts), von der Kamera aus gesehen
const seite=(x,z)=>{const e=W.kamera.matrixWorld.elements,l=Math.hypot(x,z)||1;return(e[0]*x+e[2]*z)/l};
const fern=(x,z,w)=>{const p=W.kamera.position,d=Math.hypot(x-p.x,z-p.z);return[1/(1+(d/w*2)**2)*klemm((w*4-d)/w,0,1),seite(x-p.x,z-p.z)*klemm(d/6,0,.8),d]};
function stadtklang(){
 if(!probe||W.raum||!W.kamera)return;const {x,z}=W.kamera.position,t=c.currentTime,hoehle=((x+96)/15.5)**2+((z+1)/11.5)**2<1.1,zuf=(a,b)=>a+Math.random()*(b-a);
 lauf.stadt.setze(hoehle?.05:.34+.20*klemm((z-70)/25,0,1),1.5);                     // ferner Verkehr, an der grossen Strasse etwas naeher
 for(const o of ORTE){if(o.an&&!o.an()){o.l.setze(0,.8);continue}const p=o.p(),[v,q]=fern(p[0],p[2],o.w);o.l.setze(v*o.v);o.l.q[0].p.pan.setTargetAtTime(q,t,.3)}
 if(!blatt){const q=rauschen(),f=c.createBiquadFilter();f.type='bandpass';f.frequency.value=380;f.Q.value=.5;blatt=gain(0,umw);q.connect(f);f.connect(blatt);q.start()}
 blatt.gain.setTargetAtTime(hoehle?.002:.007+.014*Math.random()**2,t,1.8);                    // Wind zwischen den Haeusern
 if(t>naechsterTropfen){naechsterTropfen=t+(hoehle?zuf(.5,2.4):zuf(.35,2.6)/(.35+U.nass.value));if(hoehle||U.nass.value>.2)stueck('tropfen',{v:hoehle?zuf(.16,.40):zuf(.04,.17),k:hoehle?zuf(.55,.95):zuf(.8,1.5),pan:zuf(-.8,.8),h:hoehle?.9:.22})}   // nach dem Regen tropft es von Daechern und Schildern, in der Salzhoehle hallt es
 if(t>naechsteBahn){naechsteBahn=t+zuf(55,130);const r=Math.random()<.5?-1:1;if(!hoehle)stueck('bahn',{v:zuf(.26,.42),k:zuf(.92,1.05),pan:-.8*r,zu:.8*r,h:.35})}   // die ferne Bahn zieht von einer Seite zur anderen
 if(t>naechsterFunke){naechsterFunke=t+zuf(5,14);if(geschichte.n<3){const [v,q]=fern(-6,-23,14);if(v>.04)stueck('funke',{v:.30*v,k:zuf(.9,1.2),pan:q,h:.15})}}   // die kaputte Tafel knistert, bis sie wieder richtig haengt
 if(t>naechsterVogel){naechsterVogel=t+zuf(3,12);if(!abends()&&!hoehle)stueck('vogel',{v:zuf(.08,.24),k:zuf(.86,1.02),pan:zuf(-.8,.8),h:.25})}
}
// Jede Kachel der grossen Tafel rastet mit einem Klick ein, bei einem neuen Kapitel zuenden Leuchtroehren
let letzterKlick=0;tafel.klick=()=>{if(!an||!probe||W.raum||!W.kamera||c.currentTime-letzterKlick<.05)return;letzterKlick=c.currentTime;const [v,q]=fern(0,-23,26);stueck('schalter',{v:.5*v,k:.85+Math.random()*.4,pan:q+Math.random()*.4-.2,h:.2})};
beiKapitel((n,weich)=>{if(!weich||!an||!probe||!c)return;for(let i=0;i<(n===2?6:4);i++)stueck('roehre',{v:.34-.03*i,k:.85+Math.random()*.3,pan:Math.random()*1.4-.7,t:.1+i*(.22+Math.random()*.25),h:.15})});
// Schritte: je nach Boden (Reihenfolge der acht Bodenschichten wie in schichten.js)
const BODEN=['stein','gras','stein','stein','stein','kies','kies','gras'];let bodenBild=null;
function grund(x,z){
 if(gebaut(x,z)||hoehe(x,z)<-90)return'stein';
 if(!bodenBild)bodenBild=G.misch.map(t=>{const e=document.createElement('canvas');e.width=e.height=256;const q=e.getContext('2d',{willReadFrequently:true});q.drawImage(t.value.image,0,0,256,256);return q.getImageData(0,0,256,256).data});
 const i=((klemm(z+128,0,255)|0)*256+(klemm(x+128,0,255)|0))*4,w=[0,1,2,3,4,5,6,7].map(k=>bodenBild[k/3|0][i+k%3]);return BODEN[w.indexOf(Math.max(...w))];
}
function schritt(x,z,tempo,fuss){if(!an||!probe)return;const n=grund(x,z),l=(.55+.45*tempo/5.6)*(.85+.3*Math.random()),k=.95+.1*Math.random(),pan=fuss*.14;stueck(n,{v:{stein:.40,gras:.36,kies:.36}[n]*l,k,pan});
 if(n==='stein'&&!gebaut(x,z)&&U.nass.value>.2)stueck('nass',{v:.36*l*U.nass.value*(Math.random()<.4?1:.4),k:.92+.2*Math.random(),pan})}   // nasser Asphalt schmatzt leise, ab und zu tritt man in eine Pfuetze
// Tiere: Tauben fliegen auf oder gurren
function tier(n,x,z){
 if(!an||!probe||W.raum||!W.kamera)return;const [v,pan]=fern(x,z,12);if(v<.03)return;
 if(tab[n])stueck(n,{v:({flattern:.45,gurren:.40}[n]||.4)*v,k:.95+Math.random()*.1,pan,h:.05});
}
// ---------- Elementlabor: die Stadt klingt nur noch gedaempft durch das Fenster ----------
// Dauerklang: [Lautstaerke, Tempo, Aufnahme (sonst wie der Name)]
const GERAET={flamme:[.26,1.2],sprudeln:[.60,1],zischen:[.26,1.6,'dampf'],klicken:[.55,1],summen:[.50,1.02]},EINMAL={zuenden:.8,zischen:.7,platsch:.8,schalter:.8};let bisher=new Set;
function raum(n){
 drin=n==='labor';if(!c||!umw)return;const t=c.currentTime;umw.dumpf.frequency.setTargetAtTime(drin?430:18000,t,.12);umw.tuer.gain.setTargetAtTime(drin?.42:.95,t,.15);if(probe)lauf.uhr.setze(drin?.4:0,.2);
}
function geraete(jetzt){
 if(!c||!probe||!an)return;
 for(const n of jetzt)if(!bisher.has(n)){if(EINMAL[n])stueck(n,{v:EINMAL[n],ziel:tisch,h:.06});lauf['g_'+n]?.setze(GERAET[n][0],n==='summen'?.4:.09)}
 for(const n of bisher)if(!jetzt.has(n))lauf['g_'+n]?.setze(0,.10);
 bisher=jetzt;
}
function los(){
 if(!an||!ac())return;
 if(!umw){umw=c.createGain();umw.dumpf=c.createBiquadFilter();umw.dumpf.type='lowpass';umw.dumpf.frequency.value=18000;umw.dumpf.Q.value=.3;umw.tuer=gain(.95,aus);umw.connect(umw.dumpf);umw.dumpf.connect(umw.tuer);haus=gain(1,aus);tisch=gain(1.5,aus);tisch.connect(gain(.07,hall))}
 melodie();if(!los.uhr)los.uhr=setInterval(()=>{melodie();stadtklang()},300);holt??=proben().catch(e=>{console.warn('Geräusche fehlen',e)});
}
effekte.rakete=l=>{if(!an||!c)return;const t=1.15+l/340,v=klemm(60/l,.2,1),pan=Math.random()*1.2-.6;zisch(.05,1,500,2.5,.018*v,2600);
 if(probe){stueck('knall',{v:.95*v,k:.85+Math.random()*.3,pan,t,h:.5});stueck('prasseln',{v:.55*v,k:.9+Math.random()*.25,pan,t:t+.30,h:.12})}else{zisch(t,.9,150,.7,.5*v,50,'lowpass');zisch(t+.35,.9,3400,.6,.05*v,1800)}};
export const tonZeigen=()=>{O.ton.innerHTML=zeichen(an?'ton':'stumm');O.ton.setAttribute('aria-pressed',an);O.ton.title=an?'Ton ist an':'Ton ist aus';O.ton.style.opacity=an?1:.6};
export function tonWechsel(){an=!an;try{localStorage.setItem('stoffmon-ton',an?'1':'0')}catch{}if(an){los();Ton.spiel('ok')}else c?.suspend();Kern.B?.ton(an);tonZeigen()}
for(const e of ['pointerup','keydown','touchend'])addEventListener(e,()=>{if(an)los()},{passive:true});
document.addEventListener('visibilitychange',()=>{if(document.hidden)c?.suspend();else if(an)c?.resume()});
