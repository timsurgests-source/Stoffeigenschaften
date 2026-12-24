// Ton: Stimmen (vorhandene Aufnahmen), weiche Klaenge und leise Melodie (im Browser erzeugt), Hafengeraeusche (freie Aufnahmen, siehe LIZENZEN.md)
import {W,BASIS,lade,klemm} from './welt.js';
import {H} from './regeln.js';
import {O,Stimme,zeichen} from './oberflaeche.js';
import {effekte} from './effekte.js';
import {G,hoehe} from './gelaende.js';
import {frei,gebaut} from './karte.js';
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
 tuer(){if(probe)stueck('tuer',{v:.55,ziel:aus,h:.15});else{zisch(0,.22,320,3,.20,160);ton(130,.16,.25,.18,'holz')}},glas(){if(probe)stueck('klirren',{v:.7,ziel:aus,k:.95+Math.random()*.12});else K.tick()},
};
// ---------- Stimmen: ein einziges Audio-Element, weil iPads nur ein freigeschaltetes weiterspielen lassen ----------
const VO={
 "Ahoi! Beim Sturm ist ein Sack Eisenspäne in meinen Schwefel gekippt.":"finn_1",
 "Ich brauche den Schwefel wieder sauber. Kannst du das im Trennlabor trennen?":"finn_2",
 "Danke! Mit sauberem Schwefel kann ich weiterarbeiten.":"finn_3",
 "Ich baue eine Sandburg für das Hafenfest – aber im Sand sind lauter Kieselsteine!":"kira_1",
 "Ich brauche feinen Sand ohne Kies.":"kira_2",
 "Perfekter Sand! Das wird die schönste Sandburg im Hafen.":"kira_3",
 "Ich koche Fischsuppe, aber das Salz ist ausgegangen.":"lotte_1",
 "Im Meerwasser ist doch Salz! Kannst du mir daraus Salz gewinnen?":"lotte_2",
 "Hmm, lecker – mit echtem Meersalz!":"lotte_3",
 "Mein Trinkwasser ist alle, und ich muss bald auslaufen.":"jorge_1",
 "Meerwasser kann man nicht trinken – viel zu salzig. Ich brauche reines Wasser daraus!":"jorge_2",
 "Reines Wasser! Jetzt kann ich in See stechen.":"jorge_3",
 "Aus einem Boot ist Öl ins Hafenbecken gelaufen. Die Wellen haben alles durchgeschüttelt.":"ole_1",
 "Hier ist ein Eimer davon. Hol das Öl aus dem Wasser, bevor es den Stoffmon schadet!":"ole_2",
 "Super, das Öl ist raus! Die Stoffmon im Hafen sind dir dankbar.":"ole_3",
 "Der Sturm hat Sand in unseren Brunnen gespült. Das Wasser ist ganz trüb!":"mia_1",
 "Wie bekomme ich das Wasser wieder klar?":"mia_2",
 "Klares Wasser! Vielen Dank.":"mia_3",
 "Ich bin Salzsieder. In mein Salzlager ist Sand geweht.":"sami_1",
 "Salz und Sand sehen ähnlich aus und sind beide fein – Sieben klappt nicht. Kannst du das Salz trotzdem zurückgewinnen? Tipp: Das geht in mehreren Schritten.":"sami_2",
 "Mein Salz ist wieder rein. Du bist ein echter Trennprofi!":"sami_3",
 "Jetzt kommt meine große Prüfung: der Hafenschlamm!":"hanne_6",
 "Darin stecken Eisenspäne, Sand und gelöstes Salz in Wasser. Gewinne Eisen, Sand und Salz zurück – jeden Stoff rein!":"hanne_7",
 "Hervorragend! Du bist offiziell Trennmeister von Salzhafen!":"hanne_8",
 "Willkommen in Salzhafen! Ich bin Hanne, die Hafenmeisterin.":"hanne_1",
 "Der Sturm hat alles durcheinandergewirbelt: Sand im Salz, Öl im Wasser, Eisen im Schwefel … lauter Gemische!":"hanne_2",
 "Unsere Küsten-Stoffmon fressen nur Reinstoffe. Ein Gemisch rühren sie nicht an.":"hanne_3",
 "Sprich mit den Leuten im Hafen. Ihre Gemische kannst du im Trennlabor trennen – oben im Haus mit dem orangen Dach.":"hanne_4",
 "Wenn du 5 Leuten geholfen hast, wartet meine große Prüfung auf dich.":"hanne_5",
 "Moin, Trennmeister! Linie 7 fährt zurück nach Kolbenhausen – und für dich jetzt auch weiter nach Funkenstadt. Dort geht es um chemische Reaktionen.":"bus_4",
 "Moin! Linie 7 fährt zurück nach Kolbenhausen. Nach Funkenstadt nehme ich nur Trennmeister mit – besteh zuerst Hannes große Prüfung.":"bus_5",
};
const stimme=new Audio();stimme.preload='auto';stimme.onended=()=>leiser(false);
const leiser=d=>{if(c){musik?.gain.setTargetAtTime(d?.10:.42,c.currentTime,.25);umw?.gain.setTargetAtTime(d?.45:1,c.currentTime,.25)}};
Stimme.still=()=>{stimme.pause();leiser(false)};
Stimme.sprich=t=>{Stimme.still();const n=VO[t];if(!n||!an)return;leiser(true);stimme.src=new URL('../../audio/'+n+'.mp3',BASIS).href;stimme.play().catch(()=>leiser(false))};
Stimme.klang=H.klang=n=>Ton.spiel(n);
// ---------- Melodie: Akkorde und Zupfmuster aus dem alten Salzhafen, hier weich gezupft und mit Pausen ----------
const hz=n=>440*2**((n-69)/12),TAKTE=[[48,[64,67,72,67,76,72,67,72]],[45,[64,69,72,69,76,72,69,72]],[41,[65,69,72,69,77,72,69,72]],[43,[62,67,71,67,74,71,67,74]],[48,[72,76,79,76,72,67,64,67]],[45,[72,76,81,76,72,69,64,69]],[41,[69,72,77,72,69,65,60,65]],[43,[67,71,74,71,79,74,71,67]]];
let dann=0,takt=0;function melodie(){
 if(!c||c.state!=='running'||!an)return;if(!musik)musik=gain(.42,aus);if(dann<c.currentTime)dann=c.currentTime+.2;
 while(dann<c.currentTime+1.6){const p=takt%24;if(p<16){const [b,l]=TAKTE[p%8],t=dann-c.currentTime,s=.36;ton(hz(b),t,s*7,.085,'weich',musik);ton(hz(b+7),t+s*4,s*4,.045,'weich',musik);l.forEach((n,i)=>{if(p<8||i%2===0||p%2)ton(hz(n),t+i*s+Math.random()*.012,1.5,(i%4?.030:.048)*(p<8?1:.85),'zupf',musik)})}dann+=.36*8;takt++}
}
// ---------- Aufnahmen: eine einzige Datei, die Tabelle nennt Anfang und Laenge jedes Stuecks (bau/klang.py) ----------
let probe=null,tab={},vor=0,holt=null;const zuletzt={};
async function proben(){
 const [j,b]=await Promise.all([lade('klang/klang.json','json',0),lade('klang/klang.mp3','arrayBuffer',0)]),p=await c.decodeAudioData(b),d=p.getChannelData(0);
 let i=0;while(i<d.length&&Math.abs(d[i])<.3)i++;vor=i/p.sampleRate;tab=j;probe=p;                    // Merkton am Anfang: Browser schneiden MP3-Dateien verschieden an
 for(const n of ['wasser','strand','grillen'])lauf[n]=schleife(n,umw,[-.65,.65]);for(const [n,x,z,w,v,k] of ORTE)lauf[n+x]=schleife(n,umw,[0],k);lauf.uhr=schleife('uhr',haus,[.35]);for(const n in GERAET)lauf['g_'+n]=schleife(n,tisch,[0],GERAET[n][1]);
 raum(drin?'labor':'hafen');if(!drin)stueck('glocke',{v:.22,pan:-.3,h:.35});
}
// Einzelklang: v Lautstaerke, k Tempo und Tonhoehe, h Hall
function stueck(n,{v=1,k=1,pan=0,t=0,h=0,ziel=umw}={}){
 if(!probe)return;const l=tab[n];let i=Math.random()*l.length|0;if(l.length>1&&i===zuletzt[n])i=(i+1)%l.length;zuletzt[n]=i;
 const s=c.createBufferSource(),p=c.createStereoPanner(),g=gain(v,p);s.buffer=probe;s.playbackRate.value=k;p.pan.value=klemm(pan,-1,1);s.connect(g);p.connect(ziel);if(h)p.connect(gain(h,hall));s.start(c.currentTime+t,vor+l[i][0],l[i][1]);
}
// Dauerklang: laeuft stumm mit und wird nur lauter und leiser gestellt. Zwei Stimmen an verschiedenen Stellen klingen breit
const lauf={};
function schleife(n,ziel,pan,k=1){
 const g=gain(0,ziel),[a,d]=tab[n][0],q=pan.map((x,i)=>{const s=c.createBufferSource(),p=c.createStereoPanner();s.buffer=probe;s.loop=true;s.loopStart=vor+a;s.loopEnd=vor+a+d;s.playbackRate.value=k;p.pan.value=x;s.connect(p);p.connect(g);s.start(0,vor+a+d*(i/pan.length+Math.random()*.2));return{s,p}});
 return{g,q,setze(v,traege=.6){g.gain.setTargetAtTime(v,c.currentTime,traege)}};
}
// ---------- Hafen: was man hoert, haengt davon ab, wo man steht ----------
const ORTE=[['kochen',11.4,12.2,7,.50,.82],['flamme',11.4,12.2,6,.30,.8],['kochen',30,55,11,.45,.62],['rieseln',94,78,14,.22,.8]];   // Geraeusch, x, z, Reichweite, Lautstaerke, Tempo: Suppenkessel, Siedehaus, Gradierwerk
const SCHWARM=[[-40,10],[-23,3],[-30,-97],[-60,-10],[4,-20]],SCHIFF=[-23,3];let naechsteMoewe=3,naechstesKnarren=6,blatt=null,drin=false;
// Seite, auf der ein Ort liegt (-1 links bis 1 rechts), von der Kamera aus gesehen
const seite=(x,z)=>{const e=W.kamera.matrixWorld.elements,l=Math.hypot(x,z)||1;return(e[0]*x+e[2]*z)/l};
function hafen(){
 if(!probe||W.raum||!W.kamera)return;const {x,z}=W.kamera.position,nacht=W.zeit==='nacht';let s=0,a=0,b=0;
 for(let i=0;i<12;i++){const w=i*Math.PI/6,u=Math.cos(w),v=Math.sin(w);for(const r of [3,7,13,22]){const X=x+u*r,Z=z+v*r;if(hoehe(X,Z)<0&&!frei(X,Z)){s+=1/r;a+=u/r;b+=v/r;break}}}
 const nah=Math.min(1,s/1.7),kai=klemm((22-x)/10,0,1)*klemm((56-Math.abs(z))/10,0,1),pan=seite(a,b)*Math.min(1,Math.hypot(a,b))*.55;
 lauf.wasser.setze((.10+.80*nah)*kai);lauf.strand.setze((.16+.75*nah)*(1-.75*kai));for(const n of ['wasser','strand'])lauf[n].q.forEach((q,i)=>q.p.pan.setTargetAtTime(klemm(pan+(i?.6:-.6),-1,1),c.currentTime,.5));
 lauf.grillen.setze(nacht?.30*(1-.8*nah):0,1.5);
 for(const [n,ox,oz,w,v] of ORTE){const d=Math.hypot(ox-x,oz-z),l=lauf[n+ox];l.setze(v/(1+(d/w*2)**2)*klemm((w*4-d)/w,0,1));l.q[0].p.pan.setTargetAtTime(seite(ox-x,oz-z)*klemm(d/6,0,.8),c.currentTime,.3)}
 if(!blatt){const q=rauschen(),f=c.createBiquadFilter();f.type='bandpass';f.frequency.value=520;f.Q.value=.5;blatt=gain(0,umw);q.connect(f);f.connect(blatt);q.start()}
 blatt.gain.setTargetAtTime((.010+.020*Math.random()**2)*(1.25-.7*nah),c.currentTime,1.6);                    // Wind in den Blaettern
 const t=c.currentTime;
 if(t>naechsteMoewe){naechsteMoewe=t+4+Math.random()*13;if(!nacht){const [ox,oz]=SCHWARM.map(o=>[...o,Math.hypot(o[0]-x,o[1]-z)*(.5+Math.random())]).sort((p,q)=>p[2]-q[2])[0],d=Math.hypot(ox-x,oz-z),v=.42*Math.min(1,22/d),k=.94+Math.random()*.12,p=seite(ox-x,oz-z)*.8;for(let i=0,w=0;i<1+Math.random()*2.6;i++,w+=.75+Math.random()*.8)stueck('moewe',{v:v*(1-.2*i),k:k*(1-.02*i),pan:p,t:w,h:.10+.22*Math.min(1,d/70)})}}
 if(t>naechstesKnarren){naechstesKnarren=t+7+Math.random()*12;const d=Math.hypot(SCHIFF[0]-x,SCHIFF[1]-z),v=.50/(1+(d/13)**2);if(v>.03)stueck('knarren',{v,k:.80+Math.random()*.15,pan:seite(SCHIFF[0]-x,SCHIFF[1]-z)*.7,h:.08})}
}
// Schritte: Holz auf dem Pier, Stein auf Kai und Pflaster, sonst je nach Boden
const BODEN=['stein','gras','gras','gras','kies','kies','kies','gras'];let bodenBild=null;
function grund(x,z){
 if(gebaut(x,z))return x<-.3?'holz':'stein';if(x>0&&x<17&&z>-48&&z<44)return'stein';
 if(!bodenBild)bodenBild=G.misch.map(t=>{const e=document.createElement('canvas');e.width=e.height=256;const q=e.getContext('2d',{willReadFrequently:true});q.drawImage(t.value.image,0,0,256,256);return q.getImageData(0,0,256,256).data});
 const i=((klemm(z+128,0,255)|0)*256+(klemm(x+128,0,255)|0))*4,w=[0,1,2,3,4,5,6,7].map(k=>bodenBild[k/3|0][i+k%3]);return BODEN[w.indexOf(Math.max(...w))];
}
function schritt(x,z,tempo,fuss){if(!an||!probe)return;const n=grund(x,z);stueck(n,{v:{stein:.42,holz:.25,gras:.36,kies:.36}[n]*(.55+.45*tempo/5.6)*(.85+.3*Math.random()),k:.95+.1*Math.random(),pan:fuss*.14})}
// Tiere: Fluegelschlagen (schnelle, helle Grasschritte), Platschen, Moewenruf vom Pfahl
function tier(n,x,z){
 if(!an||!probe||W.raum||!W.kamera)return;const p=W.kamera.position,d=Math.hypot(x-p.x,z-p.z),v=1/(1+(d/6)**2),pan=seite(x-p.x,z-p.z)*klemm(d/4,0,.8);if(v<.03)return;
 if(n==='flattern')for(let i=0;i<8;i++)stueck('gras',{v:.42*v*(1-i*.1),k:1.9+Math.random()*.3,pan,t:i*.09+Math.random()*.02});
 else if(n==='platsch'){stueck('tropfen',{v:.8*v,k:.55+Math.random()*.1,pan,h:.05});stueck('gras',{v:.3*v,k:1.4,pan,t:.02})}
 else stueck('moewe',{v:.42*v,k:.98+Math.random()*.1,pan,h:.10});
}
// ---------- Trennlabor: der Hafen klingt nur noch gedaempft durch das Fenster ----------
const GERAET={giessen:[.42,1],kochen:[.34,1.3],flamme:[.26,1.2],schuetteln:[.40,1],rieseln:[.36,1],klicken:[.55,1],ruehren:[.50,1]};let bisher=new Set,seit={},naechsterTropfen=0;
function raum(n){
 drin=n==='labor';if(!c||!umw)return;const t=c.currentTime;umw.dumpf.frequency.setTargetAtTime(drin?430:18000,t,.12);umw.tuer.gain.setTargetAtTime(drin?.26:.55,t,.15);if(probe)lauf.uhr.setze(drin?.4:0,.2);
}
function geraete(jetzt,p){
 if(!c||!probe||!an)return;const t=c.currentTime;
 for(const n of jetzt)if(!bisher.has(n)){seit[n]=p;if(n==='zuenden')stueck(n,{v:.8,ziel:tisch});if(n==='drehen')stueck(n,{v:.5,ziel:tisch});lauf['g_'+n]?.setze(GERAET[n][0],n==='kochen'?.9:.09)}
 for(const n of bisher)if(!jetzt.has(n))lauf['g_'+n]?.setze(0,.10);
 if(jetzt.has('giessen'))for(const q of lauf.g_giessen.q)q.s.playbackRate.setTargetAtTime(.92+.45*(p-seit.giessen),t,.1);      // ein volleres Gefaess klingt hoeher
 if(jetzt.has('tropfen')&&t>naechsterTropfen){naechsterTropfen=t+.42+Math.random()*.30;stueck('tropfen',{v:.34+Math.random()*.16,k:1.05+Math.random()*.18,pan:.1,h:.06,ziel:tisch})}
 bisher=jetzt;
}
function los(){
 if(!an||!ac())return;
 if(!umw){umw=c.createGain();umw.dumpf=c.createBiquadFilter();umw.dumpf.type='lowpass';umw.dumpf.frequency.value=18000;umw.dumpf.Q.value=.3;umw.tuer=gain(.55,aus);umw.connect(umw.dumpf);umw.dumpf.connect(umw.tuer);haus=gain(1,aus);tisch=gain(1.5,aus);tisch.connect(gain(.07,hall))}
 melodie();if(!los.uhr)los.uhr=setInterval(()=>{melodie();hafen()},300);holt??=proben().catch(e=>{console.warn('Geräusche fehlen',e)});
}
effekte.rakete=l=>{if(!an||!c)return;const t=1.15+l/340,v=klemm(60/l,.2,1),pan=Math.random()*1.2-.6;zisch(.05,1,500,2.5,.018*v,2600);
 if(probe){stueck('knall',{v:.95*v,k:.85+Math.random()*.3,pan,t,h:.5});stueck('prasseln',{v:.55*v,k:.9+Math.random()*.25,pan,t:t+.30,h:.12})}else{zisch(t,.9,150,.7,.5*v,50,'lowpass');zisch(t+.35,.9,3400,.6,.05*v,1800)}};
export const tonZeigen=()=>{O.ton.innerHTML=zeichen(an?'ton':'stumm');O.ton.setAttribute('aria-pressed',an);O.ton.title=an?'Ton ist an':'Ton ist aus';O.ton.style.opacity=an?1:.6};
export function tonWechsel(){an=!an;try{localStorage.setItem('stoffmon-ton',an?'1':'0')}catch{}if(an){los();Ton.spiel('ok')}else{Stimme.still();c?.suspend()}tonZeigen()}
for(const e of ['pointerup','keydown','touchend'])addEventListener(e,()=>{if(an)los()},{passive:true});
document.addEventListener('visibilitychange',()=>{if(document.hidden){stimme.pause();c?.suspend()}else if(an)c?.resume()});
