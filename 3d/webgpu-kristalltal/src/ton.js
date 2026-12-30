// Ton: weiche Klaenge und leise Melodie (im Browser erzeugt), Geraeusche der Stadt (freie Aufnahmen, siehe LIZENZEN.md). Die Stimmen der Leute spielt das 2D-Spiel selbst
import {W,lade,klemm} from './welt.js';
import {O,zeichen} from './oberflaeche.js';
import {A} from './ablauf.js';
import {effekte} from './effekte.js';
import {G} from './gelaende.js';
import {gebaut} from './karte.js';
import {stadt} from './stadt.js';
import {GERAEUSCHE,HOLZ,SINGEN} from './orte.js';
import {betrieb} from './betrieb.js';
let c=null,aus=null,hall=null,musik=null,umw=null,haus=null,tisch=null,an=true;try{an=localStorage.getItem('stoffmon-ton')!=='0'}catch{}
export const Ton={get an(){return an},get bereit(){return !!probe},grund,spiel(n){if(an&&ac()&&K[n])try{K[n]()}catch{}},schritt,raum,geraete,tier,zisch(...a){if(an&&ac())zisch(...a)},probe(n,o){if(an&&probe)stueck(n,{ziel:aus,h:.15,...o})},
 // Knall, der dreimal leiser und dumpfer vom Salzberg zurueckkommt
 knall(v=1){if(!an||!ac())return;if(!berg){berg=c.createBiquadFilter();berg.type='lowpass';berg.frequency.value=720;berg.connect(aus);berg.connect(gain(.8,hall))}if(!probe)return zisch(0,.6,160,.7,.5*v,50,'lowpass');stueck('knall',{v:.9*v,h:.25,ziel:aus});[[.95,.42],[1.75,.22],[2.8,.11]].forEach(([t,a],i)=>stueck('knall',{v:a*v,k:.94-.05*i,pan:i%2?.5:-.5,t,ziel:berg}))}};let berg=null;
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
 click(){ton(880,0,.10,.045,'holz')},hit(){zisch(0,.16,900,1.4,.14,220);ton(262,0,.2,.10,'holz')},hurt(){zisch(0,.28,260,1.2,.16,90,'lowpass');ton(147,0,.35,.12,'holz')},tick(){folge([660,990],.08,.5,.10)},
 ok(){folge([523,659,784,1047],.075,.8,.10)},bad(){ton(233,0,.35,.16,'holz');ton(185,.13,.45,.16,'holz')},
 item(){folge([784,988,1175,1568],.08,.9,.10)},enc(){zisch(0,.5,500,1.2,.10,2400);folge([392,587,880],.10,.9,.09,'weich')},
 catch(){folge([523,659,784,659,784,1047,1319],.09,.9,.10)},fanfare(){folge([523,659,784],.11,.8,.10);for(const f of [523,784,1047])ton(f,.40,1.5,.08,'weich')},
 win(){folge([392,523,659,784,1047],.12,.9,.10);for(const f of [523,659,784,1047])ton(f,.68,2.2,.07,'weich')},lose(){folge([392,330,262],.2,.7,.10,'weich')},
 spark(){folge([1320,1760,2093],.05,.5,.05)},travel(){zisch(0,1.1,120,.8,.22,700);folge([196,262],.18,.6,.08,'weich')},
 tuer(){if(probe)stueck('tuer',{v:.55,ziel:aus,h:.15});else{zisch(0,.22,320,3,.20,160);ton(130,.16,.25,.18,'holz')}},rutsche(){if(probe)stueck('rutsche',{v:.75,ziel:aus,h:.35});else zisch(0,3.4,500,.6,.10,1900)},
 glas(){if(probe)stueck('klirren',{v:.7,ziel:aus,k:.95+Math.random()*.12});else K.tick()},
};
// Spricht im 2D-Spiel gerade jemand, werden Musik und Umgebung leiser
export const leiser=d=>{if(c){musik?.gain.setTargetAtTime(d?.10:.42,c.currentTime,.25);umw?.gain.setTargetAtTime(d?.45:1,c.currentTime,.25)}};
// ---------- Melodie: ruhiger Schlittschuhwalzer in D-Dur wie von einer Spieldose, darueber alle zwei Durchgaenge eine Glockenstimme; dazwischen Pausen ----------
// je Takt: Basston, sechs Achtel, Glockenton (Nummern wie auf dem Klavier, 60 = c')
const hz=n=>440*2**((n-69)/12),TAKTE=[[50,[69,74,78,81,78,74],90],[47,[66,71,74,78,74,71],86],[43,[67,71,74,79,74,71],91],[45,[69,73,76,81,76,73],88],[42,[69,73,78,81,78,73],85],[43,[71,74,79,83,79,74],86],[40,[67,71,74,79,76,74],83],[45,[67,73,76,79,76,73],85]];
let dann=0,takt=0;function melodie(){
 if(!c||c.state!=='running'||!an)return;if(!musik)musik=gain(.42,aus);if(dann<c.currentTime)dann=c.currentTime+.2;
 while(dann<c.currentTime+1.6){const p=takt%26,s=.31;if(p<16){const [b,l,g]=TAKTE[p%8],t=dann-c.currentTime;ton(hz(b),t,s*5.4,.080,'weich',musik);ton(hz(b+7),t+s*2,s*2.4,.032,'weich',musik);ton(hz(b+12),t+s*4,s*2.4,.032,'weich',musik);
  l.forEach((n,i)=>ton(hz(n),t+i*s+Math.random()*.010,1.4,i?.028:.042,'zupf',musik));if(p>7)ton(hz(g),t+.02,2.6,.024,'glocke',musik)}dann+=s*6;takt++}
}
// ---------- Aufnahmen: eine einzige Datei, die Tabelle nennt Anfang und Laenge jedes Stuecks (bau/klang.py) ----------
let probe=null,tab={},vor=0,holt=null;const zuletzt={};
async function proben(){
 const [j,b]=await Promise.all([lade('klang/klang.json','json',0),lade('klang/klang.mp3','arrayBuffer',0)]),p=await c.decodeAudioData(b),d=p.getChannelData(0);
 let i=0;while(i<d.length&&Math.abs(d[i])<.3)i++;vor=i/p.sampleRate;tab=j;probe=p;                    // Merkton am Anfang: Browser schneiden MP3-Dateien verschieden an
 for(const [n,,,k] of GERAEUSCHE)lauf[n]=schleife(n,umw,[0],k);lauf.uhr=schleife('uhr',haus,[.35]);for(const n in GERAET)lauf['g_'+n]=schleife(n,tisch,[0],GERAET[n][1]);
 raum(drin?'labor':'stadt');if(!drin)turm();
}
// Einzelklang: v Lautstaerke, k Tempo und Tonhoehe, h Hall
function stueck(n,{v=1,k=1,pan=0,t=0,h=0,ziel=umw}={}){
 if(!probe||!tab[n])return;const l=tab[n];let i=Math.random()*l.length|0;if(l.length>1&&i===zuletzt[n])i=(i+1)%l.length;zuletzt[n]=i;
 const s=c.createBufferSource(),p=c.createStereoPanner(),g=gain(v,p);s.buffer=probe;s.playbackRate.value=k;p.pan.value=klemm(pan,-1,1);s.connect(g);p.connect(ziel);if(h)p.connect(gain(h,hall));s.start(c.currentTime+t,vor+l[i][0],l[i][1]);
}
// Dauerklang: laeuft stumm mit und wird nur lauter und leiser gestellt. Zwei Stimmen an verschiedenen Stellen klingen breit
const lauf={};
function schleife(n,ziel,pan,k=1){
 const g=gain(0,ziel),[a,d]=tab[n][0],q=pan.map((x,i)=>{const s=c.createBufferSource(),p=c.createStereoPanner();s.buffer=probe;s.loop=true;s.loopStart=vor+a;s.loopEnd=vor+a+d;s.playbackRate.value=k;p.pan.value=x;s.connect(p);p.connect(g);s.start(0,vor+a+d*(i/pan.length+Math.random()*.2));return{s,p}});
 return{g,q,setze(v,traege=.6){g.gain.setTargetAtTime(v,c.currentTime,traege)}};
}
// ---------- Stadt: was man hoert, haengt davon ab, wo man steht. Je Geraeusch zaehlt die lauteste Quelle (Liste in orte.js) ----------
let blatt=null,drin=false;const imBerg=(x,y,z)=>z<-59.3&&x<36&&y<30;                        // Kaverne, Bergwerk und Stollen
// Seite, auf der ein Ort liegt (-1 links bis 1 rechts), von der Kamera aus gesehen
const seite=(x,z)=>{const e=W.kamera.matrixWorld.elements,l=Math.hypot(x,z)||1;return(e[0]*x+e[2]*z)/l};
function umgebung(){
 if(!probe||W.raum||!W.kamera)return;const {x,y,z}=W.kamera.position,nacht=W.zeit==='nacht',berg=imBerg(x,y,z);
 for(const [n,l,v,,quellen] of GERAEUSCHE){let best=0,px=0;for(const q of quellen(stadt.info)){if(!q)continue;const d=Math.hypot(q[0]-x,(q[1]-y)*.7,q[2]-z),r=q[3]||l,a=1/(1+(d/r*2)**2)*klemm((r*4-d)/r,0,1)*(q[4]??1)*(berg===imBerg(q[0],q[1],q[2])?1:.3);if(a>best){best=a;px=seite(q[0]-x,q[2]-z)*klemm(d/6,0,.8)}}lauf[n].setze(v*best);lauf[n].q[0].p.pan.setTargetAtTime(px,c.currentTime,.3)}
 const wald=klemm((Math.hypot(x,z)-45)/40,0,1);vonFern(nacht,wald,berg);
 if(!blatt){const q=rauschen(),f=c.createBiquadFilter();f.type='bandpass';f.frequency.value=380;f.Q.value=.5;blatt=gain(0,umw);q.connect(f);f.connect(blatt);q.start()}
 blatt.gain.setTargetAtTime((.012+.028*Math.random()**2)*(.6+.9*wald)*(berg?.2:1),c.currentTime,1.6);                    // kalte Luft zieht durch das Tal
}
// Schritte: Holz auf Stegen, Stein in Haeusern und auf Treppen, sonst je nach Boden
const BODEN=['stein','schnee','eis','schnee','stein','kies','kies','gras','schnee'];                              // Reihenfolge der Mischbilder: Pflaster, Schnee, Eis | Wald, Fels, Weg | Kiesel, Acker, Schneedecke
let bodenBild=null;
function grund(x,z){
 if(HOLZ.some(h=>x>h[0]&&x<h[1]&&z>h[2]&&z<h[3]))return'holz';if(gebaut(x,z))return'stein';
 if(!bodenBild)bodenBild=G.misch.map(t=>{const e=document.createElement('canvas');e.width=e.height=256;const q=e.getContext('2d',{willReadFrequently:true});q.drawImage(t.value.image,0,0,256,256);return q.getImageData(0,0,256,256).data});
 const i=((klemm(z+128,0,255)|0)*256+(klemm(x+128,0,255)|0))*4,w=BODEN.map((_,k)=>bodenBild[k/3|0][i+k%3]);return BODEN[w.indexOf(Math.max(...w))];
}
function schritt(x,z,tempo,fuss){if(!an||!probe)return;const n=grund(x,z);stueck(n,{v:{stein:.42,holz:.25,gras:.36,kies:.36,schnee:.40,eis:.30}[n]*(.55+.45*tempo/5.6)*(.85+.3*Math.random()),k:.95+.1*Math.random(),pan:fuss*.14,h:imBerg(x,12,z)?.45:0})}
// Tierlaute: [Lautstaerke, Meter bis zur halben Lautstaerke, Hall, Versatz im Bild der Bewegung]
const TIER={flattern:[.50,6,.04,0],dohle:[.40,10,.16,.12],vogel:[.30,16,.20,0],kuh:[.50,12,.10,.20],kuhglocke:[.24,6,.06,0],ente:[.34,9,.12,0],schlittschuh:[.34,8,.10,0],huf:[.30,8,.02,0,'schnee']};    // dazu, falls anders: Name der Aufnahme
function tier(n,x,z,weit,hoch=1){
 if(!an||!probe||W.raum||!W.kamera)return;const [l,q,h,t,name=n]=TIER[n],r=weit||q,p=W.kamera.position,d=Math.hypot(x-p.x,z-p.z),v=l/(1+(d/r)**2),pan=seite(x-p.x,z-p.z)*klemm(d/4,0,.8);if(v<.012)return;
 const o={v,pan,h,k:hoch*(.96+Math.random()*.08)};stueck(name,{...o,t});if(n==='dohle'&&Math.random()<.5)stueck(n,{...o,v:v*.8,t:t+.36})}
// Betrieb: Loren, Hammer in der Ionenschmiede, Glocken [Aufnahme, Lautstaerke, Meter bis zur halben Lautstaerke, Hall]. Der Schall braucht seine Zeit: Von fern sieht man den Hammer, bevor man ihn hoert
const WERK={laden:['laden',.62,17,.2],kippen:['kippen',.55,18,.2],hammer:['hammer',.80,20,.25],glocke:['glocke',.60,58,.35],signal:['signal',.34,20,.2]};
betrieb.klang=(n,ort,staerke=1)=>{
 if(!an||!probe||W.raum||!W.kamera||!WERK[n])return;const [name,l,r,h]=WERK[n],p=W.kamera.position,x=ort.x-p.x,z=ort.z-p.z,d=Math.hypot(x,(ort.y-p.y)*.7,z),berg=imBerg(p.x,p.y,p.z),da=imBerg(ort.x,ort.y,ort.z),v=l*staerke/(1+(d/r)**2)*(berg===da?1:.35);
 if(v>.01)stueck(name,{v,k:.96+Math.random()*.08,pan:seite(x,z)*klemm(d/8,0,.8),h:berg&&da?.6:h*klemm(d/r,.3,1.4),t:d/340})};
// Von weit her: Turmuhr, Dohlen am Salinenturm, das singende Eis auf dem See und nachts eine Eule im Wald. Im Berg: Wassertropfen und eine Spitzhacke tief im Stollen
function turm(n='glocke',mal=1){const [x,,z]=stadt.info.uhr,p=W.kamera.position,d=Math.hypot(x-p.x,z-p.z);for(let i=0;i<mal;i++)stueck(n,{v:.42/(1+(d/60)**2)*(n==='glocke'?1:.5),pan:seite(x-p.x,z-p.z)*.6,h:.5,t:i*2.6})}
let singT=3,uhrT=90,fernT=4,eisT=12,tropfT=1,hackT=5,hackN=0;
function vonFern(nacht,wald,berg){
 if(berg){if((tropfT-=.3)<0){tropfT=.5+Math.random()*2.6;stueck('tropfen',{v:.10+.12*Math.random(),k:.8+Math.random()*.5,pan:Math.random()*1.6-.8,h:.9})}
  if((hackT-=.3)<0){if(!hackN)hackN=4+Math.random()*5|0;hackT=--hackN?1.5+Math.random()*.3:12+Math.random()*16;stueck('hacke',{v:.16,k:.86+Math.random()*.06,pan:-.5,h:.9})}return}
 if(!nacht&&(singT-=.3)<0){singT=3+Math.random()*6;const p=W.kamera.position,l=SINGEN.map(([x,z],i)=>[x,z,i]).filter(q=>Math.hypot(q[0]-p.x,q[1]-p.z)<48),q=l[Math.random()*l.length|0];q&&tier('vogel',q[0],q[1],0,.93+.05*(q[2]%4))}   // jeder Baum hat seinen eigenen Vogel
 if((eisT-=.3)<0){eisT=16+Math.random()*34;const p=W.kamera.position,x=-34+(Math.random()-.5)*44,z=108+Math.random()*16,d=Math.hypot(x-p.x,z-p.z),v=.34/(1+(d/34)**2);if(v>.02)stueck('seeeis',{v,k:.85+Math.random()*.3,pan:seite(x-p.x,z-p.z)*.8,h:.9})}   // lange Risse laufen durch das Eis
 if((uhrT-=.3)<0){uhrT=170+Math.random()*170;turm('glocke',2)}
 if((fernT-=.3)<0){if(nacht){fernT=14+Math.random()*26;stueck('eule',{v:.07+.16*wald,pan:Math.random()*1.4-.7,h:.6})}else{fernT=4+Math.random()*12;const [x,,z]=stadt.info.turm;tier('dohle',x,z+6,24)}}
}
// ---------- Salzlabor: die Stadt klingt nur noch gedaempft durch das Fenster ----------
const GERAET={kochen:[.34,1.3],flamme:[.26,1.2],rieseln:[.36,1],zischen:[.34,1.1]};let bisher=new Set;
function raum(n){
 drin=n==='labor';if(!c||!umw)return;const t=c.currentTime;umw.dumpf.frequency.setTargetAtTime(drin?430:18000,t,.12);umw.tuer.gain.setTargetAtTime(drin?.26:.55,t,.15);if(probe)lauf.uhr.setze(drin?.4:0,.2);
}
function geraete(jetzt){
 if(!c||!probe||!an)return;
 for(const n of jetzt)if(!bisher.has(n)){if(n==='zuenden')stueck(n,{v:.8,ziel:tisch});lauf['g_'+n]?.setze(GERAET[n][0],n==='kochen'?.9:.09)}
 for(const n of bisher)if(!jetzt.has(n))lauf['g_'+n]?.setze(0,.10);
 bisher=jetzt;
}
function los(){
 if(!an||!ac())return;
 if(!umw){umw=c.createGain();umw.dumpf=c.createBiquadFilter();umw.dumpf.type='lowpass';umw.dumpf.frequency.value=18000;umw.dumpf.Q.value=.3;umw.tuer=gain(.55,aus);umw.connect(umw.dumpf);umw.dumpf.connect(umw.tuer);haus=gain(1,aus);tisch=gain(1.5,aus);tisch.connect(gain(.07,hall))}
 melodie();if(!los.uhr)los.uhr=setInterval(()=>{melodie();umgebung()},300);holt??=proben().catch(e=>{console.warn('Geräusche fehlen',e)});
}
// Schnee rutscht von einem Dach in der Naehe
effekte.rutscht=v=>{if(!an||!probe||W.raum)return;const p=W.kamera.position,d=Math.hypot(v.x-p.x,v.z-p.z);stueck('dachschnee',{v:.55/(1+(d/14)**2),pan:seite(v.x-p.x,v.z-p.z)*klemm(d/6,0,.8),h:.12,k:.92+Math.random()*.16})};
effekte.rakete=l=>{if(!an||!c)return;const t=1.15+l/340,v=klemm(60/l,.2,1),pan=Math.random()*1.2-.6;zisch(.05,1,500,2.5,.018*v,2600);
 if(probe){stueck('knall',{v:.95*v,k:.85+Math.random()*.3,pan,t,h:.5});stueck('prasseln',{v:.55*v,k:.9+Math.random()*.25,pan,t:t+.30,h:.12})}else{zisch(t,.9,150,.7,.5*v,50,'lowpass');zisch(t+.35,.9,3400,.6,.05*v,1800)}};
export const tonZeigen=()=>{O.ton.innerHTML=zeichen(an?'ton':'stumm');O.ton.setAttribute('aria-pressed',an);O.ton.title=an?'Ton ist an':'Ton ist aus';O.ton.style.opacity=an?1:.6};
export function tonWechsel(){an=!an;try{localStorage.setItem('stoffmon-ton',an?'1':'0')}catch{}A.B?.ton(an);if(an){los();Ton.spiel('ok')}else c?.suspend();tonZeigen()}
for(const e of ['pointerup','keydown','touchend'])addEventListener(e,()=>{if(an)los()},{passive:true});
document.addEventListener('visibilitychange',()=>{if(document.hidden)c?.suspend();else if(an)c?.resume()});
