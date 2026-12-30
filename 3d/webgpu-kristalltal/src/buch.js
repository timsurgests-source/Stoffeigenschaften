// Menue, Hilfe und die Knoepfe am oberen Rand. Team, Salzkartei, Auftraege und Speicher-Code zeigt das Menue des 2D-Spiels (Buch-Knopf)
import {W} from './welt.js';
import {ZEITEN,REIHE} from './licht.js';
import {O,zeichen,tafel,tafelZu,punkt} from './oberflaeche.js';
import {gueteTafel} from './guete.js';
import {A,fundListe} from './ablauf.js';
import {foto,zeitWechsel} from './spiel.js';
import {tonWechsel,tonZeigen} from './ton.js';
export function menue(){
 const t=tafel(`<h2 class="titelschrift">Menü</h2><h3>Tageszeit</h3><div class="reihe zeiten">${REIHE.map(z=>`<button data-z="${z}" class="${W.zeit===z?'an':''}">${zeichen(z,'width="26" height="26"')}<small>${ZEITEN[z].name}</small></button>`).join('')}</div>
 <div class="reihe"><button data-a="funde">Alltagsfunde<small>Salze in deiner Umgebung</small></button><button data-a="foto">Foto-Modus<small>ohne Knöpfe umsehen</small></button><button data-a="grafik">Grafik<small>Schönheit oder Tempo</small></button><button data-a="hilfe">Hilfe<small>So spielst du</small></button></div><button class="voll">Weiter spielen</button><a href="../welt.html?w=7">Zum bisherigen Kristalltal (gleicher Spielstand)</a>`,{zu:1});
 t.querySelectorAll('[data-z]').forEach(b=>b.onclick=()=>{tafelZu();zeitWechsel(b.dataset.z)});t.querySelector('.voll').onclick=tafelZu;
 const wahl={funde:fundListe,foto(){tafelZu();foto(true)},grafik:gueteTafel,hilfe:()=>hilfe()};t.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>wahl[b.dataset.a]());
}
export function hilfe(erst){
 const t=tafel(`<h2 class="titelschrift">${erst?'So spielst du':'Hilfe'}</h2><ol>${[
  ['laufen','Laufen','Steuerkreis links unten. Am Computer: W A S D oder die Pfeiltasten.'],
  ['schauen','Umsehen','Zieh mit einem Finger über das Bild. Mit zwei Fingern kommst du näher heran.'],
  ['stern','Hinlaufen','Tippe auf den Stern, auf Leute, Türen oder Stoffmon. Dann läufst du von allein hin.'],
  ['kolben','Forschen','Im Salzlabor findest du heraus, wie Salze aufgebaut sind und was sie können. Deine Stoffe kommen in die Salzkartei.'],
  ['mon','Fangen','Wilde Stoffmon leben tief im Salzberg: in der Kaverne und im Bergwerk.'],
  ['fund','Entdecken','Goldene Kugeln zeigen Dinge aus dem Alltag, bei denen es um Salze geht.']].map(([z,b,x])=>punkt(zeichen(z),b,x)).join('')}</ol><button class="voll">Los geht’s!</button>`);
 t.querySelector('.voll').onclick=tafelZu;
}
export function knoepfe(){
 const nur=f=>()=>{if(!O.offen())f()};O.buch.onclick=nur(()=>A.B.menu());O.menue.onclick=nur(menue);O.labor.onclick=nur(()=>A.insLabor());O.ton.onclick=tonWechsel;tonZeigen();
}
