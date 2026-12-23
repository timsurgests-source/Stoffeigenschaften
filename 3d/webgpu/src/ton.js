// Ton: Stimmen (vorhandene Aufnahmen), weiche Klaenge und leise Melodie (im Browser erzeugt), Hafengeraeusche (freie Aufnahmen, siehe LIZENZEN.md)
import {W,BASIS,klemm} from './welt.js';
import {H} from './regeln.js';
import {O,Stimme,zeichen} from './oberflaeche.js';
import {effekte} from './effekte.js';
let c=null,aus=null,hall=null,musik=null,umw=null,an=true;try{an=localStorage.getItem('stoffmon-ton')!=='0'}catch{}
export const Ton={get an(){return an},spiel(n){if(an&&ac()&&K[n])try{K[n]()}catch{}},schritt(){},raum(){}};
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
 tuer(){zisch(0,.22,320,3,.20,160);ton(130,.16,.25,.18,'holz')},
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
// ---------- Hafengeraeusche ----------
export const umgebung=()=>umw;
function los(){if(!an||!ac())return;if(!umw)umw=gain(1,aus);melodie();if(!los.uhr)los.uhr=setInterval(melodie,400)}
effekte.rakete=l=>{if(!an||!c)return;const t=1.15+l/340;zisch(t,.9,150,.7,.5*klemm(60/l,.2,1),50,'lowpass');zisch(t+.35,.9,3400,.6,.05*klemm(60/l,.2,1),1800)};
export const tonZeigen=()=>{O.ton.innerHTML=zeichen(an?'ton':'stumm');O.ton.setAttribute('aria-pressed',an);O.ton.title=an?'Ton ist an':'Ton ist aus';O.ton.style.opacity=an?1:.6};
export function tonWechsel(){an=!an;try{localStorage.setItem('stoffmon-ton',an?'1':'0')}catch{}if(an){los();Ton.spiel('ok')}else{Stimme.still();c?.suspend()}tonZeigen()}
for(const e of ['pointerup','keydown','touchend'])addEventListener(e,()=>{if(an)los()},{passive:true});
document.addEventListener('visibilitychange',()=>{if(document.hidden){stimme.pause();c?.suspend()}else if(an)c?.resume()});
