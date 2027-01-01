// Verbindung zum 2D-Spiel, dem "Kern": Es laeuft unsichtbar in einem Rahmen mit und liefert Gespraeche, Aufgaben, Raetsel, Fang und Spielstand.
// Hier steht: was beim Ansprechen passiert, wohin der goldene Stern zeigt, die Alltagsfunde, die Truhen und was sich mit den Kapiteln in der Stadt aendert.
import {grubeSetzen,sonnenstand,umgebungslicht} from './himmel.js';
import * as T from 'three/webgpu';
import {W,U} from './welt.js';
import {grenze,stand as standDerSonne} from './licht.js';
import {loadCore} from './kern.js';
import {FENSTER} from './fenster.js';
import {N,sichern,lies,funde,punkte,fundDazu,urne,teamZurueck} from './stand.js';
import {ALLTAG,TIPP,THEMA,HOCHGRAS,MODELL} from './orte.js';
import {O,auftrag,fortschrittZeigen,tafel,tafelZu,rede,warte,punkt,zeichen} from './oberflaeche.js';
import {hilfe} from './buch.js';
import {spiel,schau,nahSehen,formen} from './spiel.js';
import {stadt,wechselSetzen} from './stadt.js';
import {betrieb} from './betrieb.js';
import {kapitelSzene,szenenTakt} from './szenen.js';
import {funken} from './effekte.js';
import {Ton,leiser} from './ton.js';
import {labor} from './labor.js';
import {fangTakt} from './fang.js';
export const A={B:null,g:null,neu:false};const V=(x,y,z)=>new T.Vector3(x,y,z);
let B=null,core=null,frei=false,war=false,z=null,fertig=[],feld=null,gesehen=0,szene=false;   // gesehen = Kapitel, das die Stadt gerade zeigt
// Laeuft im Innern des 2D-Spiels: Stand der Welt 7 herausgeben, Toene und Stimmen nach draussen melden (das 2D-Spiel selbst bleibt unveraendert)
const ZUSATZ=`(function(){
const B=window.B3D,ruf=(n,v)=>{try{B[n]&&B[n](v)}catch(e){console.warn(e)}};
window.AudioContext=window.webkitAudioContext=undefined;
SFX.play=n=>{if(SFX.on)ruf('onTon',n)};
B.ton=v=>{if(SFX.on!==v)SFX.toggle();if(!v)TTS.stop()};
const p0=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){if(!this.gemeldet){this.gemeldet=1;this.addEventListener('playing',()=>ruf('onStimme',true));for(const e of['pause','ended','error'])this.addEventListener(e,()=>ruf('onStimme',false))}return p0.apply(this,arguments)};
const f0=c7Flush;c7Flush=()=>{if(!(B.halt&&B.halt()))f0()};B.flush=()=>f0();B.urkunde=()=>openScreen('c7end');   // neues Kapitel erst ansagen, wenn die 3D-Szene gelaufen ist
ACT.svEnd=()=>{UI.screen=null;renderScreen();if(!(B.halt&&B.halt()))openScreen('c7end');return 'keep'};
B.rede=()=>DLG;B.fenster=()=>UI.screen;B.ui=()=>UI;B.versuche=()=>EXPS7;B.ueberspringen=()=>finishAnim();
B.begegne=sp=>{for(const ch in ENC){const l=encTable(ch).filter(e=>e[0]===sp);if(l.length){startEncounter(ch,l);return true}}return false};   // ein bestimmtes Stoffmon anlocken; false = noch kein passendes Futter in der Salzkartei
B.stand=()=>{const k=c7Ch(),t=TASKS7.find(t=>t.ch===k&&!c7Done(t.id));return{kap:k,titel:CH7[Math.min(k,5)].n,kart:kart7Count(),kartN:KART7.length,mon:caughtC7(),monN:SP7.length,medal:S.c7.medal,wer:t?t.npc:''}};
})();
`;
export async function kernLaden(){
 A.neu=!lies('stoffmon3d-kern')?.c7?.arrived;const frag=window.prompt;window.prompt=()=>'';                                     // nach dem Namen fragt die neue Stadt selbst (begruessung)
 try{({B,core}=await loadCore(7,ZUSATZ,FENSTER))}finally{window.prompt=frag}
 A.B=B;A.core=core;core.style.visibility='hidden';                                                                              // erst nach dem Anflug zu sehen
 B.halt=()=>frei&&gesehen&&B.stand().kap>gesehen;B.onTon=n=>Ton.spiel(n);B.onStimme=leiser;B.ton(Ton.an);
 B.onTravel=w=>{teamZurueck(B.S().team);spiel.merken();O.blende.style.opacity=1;setTimeout(()=>{location.href=w===1?'../kolbenhausen.html':w===2?'../salzhafen.html':'../welt.html?w='+w},450)};
}
O.kern=()=>frei&&B.busy();                                                                                                      // gerade ist ein Gespraech oder Fenster des Kerns offen
// ---------- Jedes Bild: oeffnet oder schliesst sich im Kern etwas? ----------
A.takt=()=>{
 if(!B)return;szenenTakt(W.dt);fangTakt(W.dt);if(frei&&!szene&&A.g.kap>gesehen&&!O.offen()&&!spiel.S.redet&&!spiel.fahrt&&!spiel.foto&&!labor.an)neuesKapitel();
 if(frei&&!labor.an&&B.fenster()==='lab7'&&!labor.kaputt)labor.betreten();
 const b=O.kern();if(b===war&&(b||!fertig.length))return;war=b;core.style.pointerEvents=b?'auto':'none';   // zweite Bedingung: Gespraech ging zwischen zwei Bildern auf und wieder zu
 if(b){O.hud.classList.remove('an');return}
 labor.kaputt=false;window.focus();teamZurueck(B.S().team);stand();formen();for(const f of fertig.splice(0))f();if(!O.offen()&&!spiel.fahrt&&!szene&&!labor.an)O.hud.classList.add('an');
};
// Ein Kapitel ist geschafft: erst zeigt eine kurze Szene, was sich in der Stadt getan hat, dann spricht das 2D-Spiel weiter
async function neuesKapitel(){
 szene=true;const k=A.g.kap;try{await kapitelSzene(k-1,B.S().name,()=>{gesehen=N.kap=k;sichern();stand()})}catch(e){console.warn(e)}finally{gesehen=k;szene=false;if(k>5)B.urkunde();else B.flush();if(B.busy())A.takt();else O.hud.classList.add('an')}
}
const ruhe=()=>B.busy()?new Promise(r=>fertig.push(r)):0;
A.taste=e=>{const k=e.key.toLowerCase();if(e.repeat)return;if(B.rede()){if([' ','enter','e'].includes(k)){e.preventDefault();B.a()}}else if(k==='escape')core.contentDocument.getElementById('win-close')?.click();else core.contentWindow.focus()};
// ---------- Wohin zeigt der goldene Stern, wer hat ein Ausrufezeichen? ----------
const weitWeg=d=>Math.hypot(d.pos.x-spiel.held.pos.x,d.pos.z-spiel.held.pos.z);
A.wartet=d=>d.auf&&d!==z;
export const ziel=()=>z;
export function stand(){
 if(!B)return;const g=A.g=B.stand(),m=B.marks(),n=Object.keys(funde()).length;for(const d of spiel.dinge){d.auf=m.some(f=>f.x===d.fx&&f.y===d.fy);if(d.selten)d.f.sicht=!(d.weg=!B.inTeam(d.id))}
 const l=spiel.dinge.filter(d=>d.auf);z=l.find(d=>d.id===g.wer)||l.sort((a,b)=>weitWeg(a)-weitWeg(b))[0]||null;
 if(g.medal)auftrag('Salzmeister:in von Kristalltal',n<ALLTAG.length?'Finde die letzten Alltagsfunde oder fahr mit Bodo weiter.':'Fahr mit Bodo weiter oder erkunde Kristalltal.');else auftrag(`Kapitel ${Math.min(g.kap,5)} · ${g.titel}`,B.next());
 fortschrittZeigen([['karte',g.kart+'/'+g.kartN,'Salzkartei'],['mon',g.mon+'/'+g.monN,'Stoffmon gefangen'],['fund',n+'/'+ALLTAG.length,'Alltagsfunde'],['beutel',B.beutel(),'Futterbeutel']]);
 O.labor.hidden=!B.labLabel();gesehen||=N.kap&&N.kap<g.kap?N.kap:g.kap;if(!szene||gesehen===g.kap)stadtbild(gesehen);
}
// Die Stadt aendert sich mit jedem geschafften Kapitel (kap = laufendes Kapitel 1 bis 5, 6 = alles geschafft). Morgens sinkt dabei die Schattengrenze, bis die Sonne den Markt erreicht
function stadtbild(kap){
 stadt.info.kap=kap;for(let k=1;k<=5;k++)wechselSetzen('k'+k,kap>k);[U.k1,U.k2,U.k3,U.k4,U.frei].forEach((u,k)=>u.value=+(kap>k+1));W.kap=kap;if(W.z){grubeSetzen();sonnenstand(standDerSonne(W.zeit,kap));if(W.umgebungBei!==W.stand)umgebungslicht()}U.grenze.value=grenze(W.zeit,kap);W.spiegeln?.();
}
// ---------- Etwas ansprechen ----------
A.tu=async d=>{
 if(d.art==='alltag')return fund(d);if(d.art==='mon')return stoffmon(d);if(d.art==='truhe')return truhe(d);if(d.art==='modell')return gitterModell(d);
 if(d.text){nahSehen(d);try{await rede(d.name,d.text)}finally{schau(null)}return}
 if(d.f){spiel.S.redet=d.f;d.f.spiele('Explain')}else if(d.art==='schild')nahSehen(d);
 try{B.interact(d.fx,d.fy);await ruhe()}finally{if(d.art==='schild')schau(null)}
};
A.insLabor=async()=>{B.lab();await ruhe()};                                                                                      // der 3D-Raum oeffnet sich von selbst, sobald im 2D-Spiel das Laborfenster offen ist (labor.js)
async function stoffmon(d){
 const m=d.mon,f=d.f;f.fest=true;f.spiele(d.gruss||'Idle');spiel.S.redet=f;
 let ja='';const unter=`Typ: ${m.typ}${m.rare?' · '+m.rare:''}`,wild=!d.selten&&f.name===m.sp;
 try{
  if(!wild)await rede(d.name,[d.selten?`${m.n} gehört zu deinem Team und wartet hier auf dich.`:`${d.name} hat sich aus ${m.n} entwickelt. Lebensraum: ${m.hab}.`],{unter});
  else ja=await rede(d.name,[`Lebensraum: ${m.hab}. ${B.inTeam(m.sp)?'Eins davon ist schon in deinem Team.':'Es schaut dich neugierig an.'} Möchtest du ihm Futter anbieten?`],{unter,wahl:[['Futter anbieten','ja'],['Weitergehen','']]});
  if(ja&&!B.begegne(m.sp))await rede(d.name,[`${m.n} schnuppert, aber du hast noch kein passendes Futter dabei. Untersuche erst Stoffe im Salzlabor.`],{unter});
 }finally{f.fest=false}
}
async function truhe(d){
 nahSehen(d);try{Ton.spiel('tuer');d.oeffnen();await warte(650);funken(V(d.pos.x,d.pos.y+.7,d.pos.z));B.chest(d.nr);await ruhe();d.weg=true}finally{schau(null)}
}
// ---------- Gittermodell im Gitterwerk: mit dem Finger drehen (spiel.js), Schichten trennen ----------
async function gitterModell(d){
 const m=betrieb.modell;m.an=true;nahSehen(d);
 try{while(await rede(d.name,[m.auf?MODELL.i:MODELL.t],{unter:MODELL.u,bleibt:1,wahl:[[m.auf?'Schichten zusammen':'Schichten trennen','auf'],['Weitergehen','']]})){m.auf=!m.auf;nahSehen(d);Ton.spiel('tick')}}
 finally{m.an=m.auf=false;O.rede.classList.remove('an');O.hud.classList.add('an');schau(null)}
}
// ---------- Alltagsfunde: Gegenstand ansehen, Frage beantworten, sammeln ----------
async function fund(d){
 const it=d.it,da=funde()[it.id];nahSehen(d);
 try{
  if(da)return void await rede('✓ '+it.n,[it.why],{unter:`Gesammelt (${da} Punkte) · ${it.ort}`});
  const frage={f:it.q,a:it.a,falsch:`Das stimmt leider nicht. Lies dir die Frage noch einmal genau durch. Tipp: ${TIPP} Wenn du’s jetzt richtig hast, gibt es noch 5 Punkte.`,richtig:n=>`Richtig! +${n?5:10} Punkte`,klang:n=>Ton.spiel(n)};
  await rede(it.n,[it.text],{unter:it.ort,frage,bleibt:1});fundDazu(it.id,frage.fehler?5:10);d.kugel=false;funken(V(d.pos.x,d.pos.y+.5,d.pos.z));Ton.spiel('item');stand();
  const n=Object.keys(funde()).length,L=[it.why];let t=`„${it.n}“ ist jetzt in deinen Funden (${n} von ${ALLTAG.length}, ${punkte()} Punkte).`;if(urne()){B.gift(1);t+=' Glück gehabt: 1 Futterbeutel!'}if(n===ALLTAG.length){B.gift(1);t+=' Bonus: 1 Futterbeutel! Du hast alle Alltagsgegenstände dieser Welt gefunden. Stark!'}
  if(await rede(it.n,[...L,t],{unter:it.ort,wahl:[['Weiter',''],['Alle Funde','liste']]}))await fundListe();
 }finally{schau(null)}
}
export function fundListe(){
 const w=funde(),t=tafel(`<h2 class="titelschrift">Alltagsfunde</h2><p>Hier findest du ${THEMA} im Alltag. Goldene Kugeln zeigen, wo noch etwas zu entdecken ist. Manchmal gibt es dafür auch einen Futterbeutel.</p><h3>Gefunden <span>${Object.keys(w).length} von ${ALLTAG.length} · ${punkte()} Punkte</span></h3>
 <ol class="zwei">${ALLTAG.map(i=>w[i.id]?punkt(zeichen('haken'),i.n,`${i.ort}<small>${w[i.id]} Punkte</small>`):punkt(zeichen('stern'),'noch nicht gefunden',i.ort,1)).join('')}</ol><button class="voll">Weiter spielen</button>`,{gross:1,zu:1});
 return new Promise(r=>{const zu=()=>{tafelZu();r()};t.querySelector('.voll').onclick=zu;O.zuMachen=zu});
}
// ---------- Hallen im Salzberg: dort koennen wilde Stoffmon auftauchen. Der Kern zaehlt Schritte auf einem ruhigen Feld derselben Grasart ----------
A.schritt=(x,z)=>{
 if(!frei||O.offen())return;
 if(!feld){const m=B.map(),at=(i,j)=>m.M[j]?.[i],voll=new Set([...m.N,...m.SG,...m.chests].map(o=>o.x+','+o.y));feld={};for(const c of ['z','k','.','p']){let b=-1;for(let j=1;j<m.MH-1;j++)for(let i=1;i<m.MW-1;i++){if(at(i,j)!==c||voll.has(i+','+j))continue;let n=0;for(let v=-1;v<2;v++)for(let u=-1;u<2;u++)n+=at(i+u,j+v)===c;if(n>b){b=n;feld[c]=[i,j]}}}}
 const art=Object.keys(HOCHGRAS).find(k=>HOCHGRAS[k].some(([a,b,r])=>Math.hypot(x-a,z-b)<r)),f=feld[art]||feld.p||feld['.'];B.step(...f);
};
// ---------- Nach dem Anflug: beim ersten Mal nach dem Namen fragen, dann beginnt das 2D-Spiel zu sprechen ----------
A.begruessung=async()=>{
 if(!B)return;
 if(A.neu&&B.S().name==='Forscher'){
  const t=tafel(`<h2 class="titelschrift">Kristalltal</h2><p>Wie heißt du?</p><input id="wername" maxlength="24" autocomplete="off" enterkeyhint="done" placeholder="Dein Name"><button class="voll">Los geht’s!</button>`),i=t.querySelector('input');
  O.hud.classList.remove('an');await new Promise(r=>{O.zuMachen=r;t.querySelector('.voll').onclick=r;i.onkeydown=e=>{e.stopPropagation();if(e.key==='Enter')r()};if(matchMedia('(hover:hover)').matches)i.focus()});
  B.S().name=i.value.trim().slice(0,24)||'Forscher';B.save();tafelZu();
 }
 frei=true;core.style.visibility='';stand();if(A.neu){A.neu=false;A.takt();await ruhe();hilfe(true)}else if(!O.offen())O.hud.classList.add('an');
};
Object.assign(A,{ruhe,zeige(k){gesehen=k;stadtbild(k)}});   // zeige: Stadt eines Kapitels ohne Szene (zum Pruefen)
