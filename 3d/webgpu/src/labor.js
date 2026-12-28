// Trennlabor: betreten und verlassen, Bedientafel, Kamera und Beschriftung.
// Raum: laborraum.js · Versuche: geraete.js · Regeln und Zaehlung: regeln.js (Lab, gleiche Schritte wie im alten Salzhafen)
import * as T from 'three/webgpu';
import {texture,uv} from 'three/tsl';
import {W,U,klemm} from './welt.js';
import {B,stimmung} from './bild.js';
import {raum,raumBau,raumLicht,raumSpiegel,raumRuht} from './laborraum.js';
import {aufbau,reihe,einrahmen} from './geraete.js';
import {Lab,K2,GTYP,GT_ORDER,VERF,VERF_ORDER,EIG,EIG_ORDER,MISS,C,C2_SP,c2Items,compText} from './regeln.js';
import {S as SP} from './stand.js';
import {LEUTE} from './texte.js';
import {O,zeichen,glas,blende,melden,trenn} from './oberflaeche.js';
import {verfZeichen} from './buch.js';
import {figuren,figurenTakt} from './figuren.js';
import {spiel,schau} from './spiel.js';
import {Ton} from './ton.js';
import {himmelRuht} from './himmel.js';
import {G} from './gelaende.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),GRAD=Math.PI/180,$=s=>O.lab.querySelector(s),wer=id=>LEUTE.find(l=>l.id===id).k,kurz=e=>EIG[e].split(' (')[0],farben=v=>v.map(c=>K2[c.k].col),ruhig=matchMedia('(prefers-reduced-motion:reduce)').matches;
let tisch=null,A=null,schluessel='',p=0,laeuft=false,halten=false,ergebnis=null,liste=false,wegDamit=null;   // A = Versuch auf dem Tisch, p = Fortschritt, halten = letzter Versuch bleibt stehen
// ---------- Aussehen ----------
const CSS=`
#lab{position:fixed;inset:0;z-index:12;pointer-events:none;visibility:hidden}#lab.an{visibility:visible}#lab>*{transition:opacity .35s,transform .45s cubic-bezier(.3,.7,.3,1)}#lab:not(.da)>*{opacity:0!important;pointer-events:none!important}
#lab-zu{position:absolute;left:calc(18px + env(safe-area-inset-left));top:calc(18px + env(safe-area-inset-top));display:flex;align-items:center;gap:8px;padding:12px 20px 12px 13px;border-radius:30px;font-weight:650;pointer-events:auto}#lab-zu svg{width:22px;height:22px;color:var(--gold)}
#lab-tafel{position:absolute;right:calc(14px + env(safe-area-inset-right));top:calc(14px + env(safe-area-inset-top));bottom:calc(14px + env(safe-area-inset-bottom));width:min(420px,43vw);display:flex;flex-direction:column;border-radius:24px;background:rgba(12,18,26,.86);border:1px solid var(--rand);box-shadow:0 18px 60px rgba(0,0,0,.45);pointer-events:auto;overflow:hidden}
#lab-tafel header{display:flex;gap:12px;align-items:flex-start;padding:16px 18px 12px 20px;border-bottom:1px solid rgba(255,232,196,.13)}#lab-tafel header>div{flex:1;min-width:0}#lab-tafel header small{display:block;font-size:12.5px;letter-spacing:.08em;color:#cdbfaa}#lab-tafel header b{display:block;font-size:21px;line-height:1.2;color:#ffeed4}
#lab .ziel{display:flex;flex-wrap:wrap;gap:6px;margin-top:7px}#lab .ziel i{font-style:normal;font-size:13.5px;font-weight:600;padding:3px 10px;border-radius:12px;border:1px solid rgba(255,213,150,.5);color:var(--gold)}#lab .ziel i.da{background:var(--gold);color:#2b1a08}
#lab .klein{flex:none;padding:9px 14px;border-radius:14px;font-size:14.5px;font-weight:600;background:rgba(255,240,214,.09)}
#lab .inhalt{flex:1;overflow:auto;overscroll-behavior:contain;touch-action:pan-y;padding:14px 18px 18px 20px;scrollbar-width:thin;scrollbar-color:rgba(255,232,196,.3) transparent}#lab .inhalt>:first-child{margin-top:0}#lab p{margin:10px 0 0;line-height:1.42;font-size:16.5px}#lab .inhalt>.melde{margin-top:8px}#lab .leise{color:#d8c9b0}
#lab h3{margin:18px 0 0;font-size:13px;letter-spacing:.1em;text-transform:uppercase;font-weight:600;color:var(--gold)}
#lab .antwort{display:grid;gap:9px;margin-top:12px}#lab .antwort button{padding:13px 17px;border-radius:14px;text-align:left;font-size:17px;font-weight:600;background:rgba(255,240,214,.09)}#lab .antwort small{font-weight:400;opacity:.75}
#lab .gefaesse{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:9px;margin-top:9px}#lab .gefaesse button{display:flex;align-items:center;gap:10px;padding:8px 12px;border-radius:14px;text-align:left;font-size:15.5px;line-height:1.2;background:rgba(255,240,214,.09)}#lab .gefaesse svg{flex:none;width:30px;height:37px}#lab .gefaesse small{display:block;font-size:12.5px;opacity:.78;margin-top:2px}
#lab .verfahren{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-top:9px}#lab .verfahren button{display:flex;align-items:center;gap:10px;min-height:56px;padding:7px 10px 7px 8px;border-radius:15px;text-align:left;font-size:15.5px;font-weight:600;line-height:1.14;background:rgba(255,240,214,.09)}#lab .verfahren small{display:block;margin-top:2px;font-size:12px;font-weight:400;color:var(--gold)}
#lab button.an{background:rgba(255,205,130,.24);border-color:var(--gold);box-shadow:0 0 0 1px var(--gold)}#lab button:active{transform:scale(.98)}
#lab footer{padding:12px 18px 16px;border-top:1px solid rgba(255,232,196,.13)}#lab footer:empty{display:none}@media(orientation:landscape){#lab.leer #lab-tafel{bottom:auto}}@media(orientation:portrait){#lab.leer #lab-tafel{height:auto!important}}#lab footer .voll{display:block;width:100%;font-size:19px;padding:15px 20px}#lab footer .voll small{display:block;font-size:13.5px;font-weight:500;opacity:.8}#lab .knopf{display:block;width:100%;margin-top:9px;padding:12px 16px;border-radius:14px;font-size:16px;font-weight:600;background:rgba(255,240,214,.09)}
#lab .regal{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
#lab-lauf{position:absolute;left:50%;bottom:calc(22px + env(safe-area-inset-bottom));transform:translate(-50%,24px);opacity:0;width:max-content;max-width:calc(100vw - 32px);padding:12px 24px;border-radius:26px;background:rgba(12,18,26,.80);border:1px solid var(--rand);text-align:center;font-size:18px}#lab-lauf span{display:block;font-size:13.5px;opacity:.75}#lab.lauf #lab-lauf{opacity:1;transform:translate(-50%,0)}
#lab.lauf #lab-tafel{transform:translateX(108%);opacity:0;pointer-events:none}#lab.lauf #lab-zu{opacity:0;pointer-events:none}
#lab-marke{position:absolute;top:calc(20px + env(safe-area-inset-top));padding:9px 20px;border-radius:24px;font-weight:700;font-size:18px;transform:translate(-50%,-12px);opacity:0;background:#24733f;color:#f2ffe9;box-shadow:0 6px 24px rgba(0,0,0,.35)}#lab-marke.bad{background:#a03c25}#lab-marke.an{opacity:1;transform:translate(-50%,0)}
.schild{position:absolute;left:0;top:0;padding:4px 11px;border-radius:12px;background:rgba(12,18,26,.74);border:1px solid rgba(255,232,196,.22);font-size:14px;font-weight:600;white-space:nowrap;will-change:transform;animation:auf .4s}.schild.stoff{font-size:15.5px;background:rgba(255,213,150,.94);color:#2b1a08;border:0}#lab button.schild{pointer-events:auto;font-size:14.5px}@keyframes auf{from{opacity:0}}
#blende span{position:absolute;inset:0;display:grid;place-items:center;font-size:19px;color:#e9dcc8;opacity:0;transition:opacity .4s}#blende span.an{opacity:.9}
@media(orientation:portrait){#lab-tafel{left:calc(12px + env(safe-area-inset-left));right:calc(12px + env(safe-area-inset-right));top:auto;bottom:calc(12px + env(safe-area-inset-bottom));width:auto;height:min(50vh,50dvh,620px)}#lab.lauf #lab-tafel{transform:translateY(108%)}}
@media(orientation:portrait) and (min-width:701px){#lab .verfahren{grid-template-columns:repeat(4,1fr)}#lab .verfahren button{flex-direction:column;justify-content:flex-start;text-align:center;padding:10px 6px}#lab .antwort{grid-template-columns:1fr 1fr}}
@media(max-width:700px),(max-height:520px){#lab-zu{left:calc(10px + env(safe-area-inset-left));top:calc(10px + env(safe-area-inset-top));padding:9px 15px 9px 9px;font-size:15px}#lab-tafel{border-radius:20px}#lab-tafel header{padding:10px 12px 9px 15px;gap:9px}#lab-tafel header b{font-size:17.5px}#lab-tafel header small{font-size:11.5px}#lab .ziel{margin-top:5px}#lab .ziel i{font-size:12px;padding:2px 8px}#lab .klein{padding:7px 11px;font-size:13.5px}#lab .inhalt{padding:11px 13px 14px 15px}#lab p{font-size:15px;margin-top:8px}#lab h3{margin-top:13px;font-size:12px}#lab .antwort{gap:7px;margin-top:9px}#lab .antwort button{font-size:15.5px;padding:10px 13px}#lab .gefaesse{gap:7px;grid-template-columns:repeat(auto-fit,minmax(130px,1fr))}#lab .gefaesse button{font-size:14px;padding:6px 9px;gap:8px}#lab .gefaesse svg{width:24px;height:30px}#lab .verfahren{gap:7px}#lab .verfahren button{min-height:46px;font-size:14px;gap:8px;padding:5px 7px 5px 6px}.vz{width:33px;height:33px}.vz svg{width:22px;height:22px}#lab footer{padding:9px 13px 11px}#lab footer .voll{font-size:17px;padding:11px 16px}#lab .knopf{font-size:15px;padding:10px 13px}#lab-lauf{font-size:16px;padding:10px 18px}#lab-marke{font-size:15.5px;top:calc(12px + env(safe-area-inset-top))}.schild{font-size:12px;padding:3px 8px}.schild.stoff,#lab button.schild{font-size:13px}}
@media(orientation:portrait) and (max-width:700px){#lab-tafel{left:calc(8px + env(safe-area-inset-left));right:calc(8px + env(safe-area-inset-right));bottom:calc(8px + env(safe-area-inset-bottom));height:min(53vh,53dvh)}}
`;
function anzeigeBau(){
 const s=document.createElement('style');s.textContent=CSS;document.head.append(s);const e=O.lab=document.createElement('div');e.id='lab';
 e.innerHTML=`<div id="lab-schilder"></div><div id="lab-marke"></div><button id="lab-zu">${zeichen('zurueck')}<span>Zum Hafen</span></button><section id="lab-tafel" aria-label="Trennlabor"><header></header><div class="inhalt"></div><footer></footer></section><div id="lab-lauf" role="status"><b></b><span>Tippen zum Überspringen</span></div>`;document.body.append(e);
 O.blende.innerHTML='<span>Das Trennlabor wird aufgeschlossen …</span>';$('#lab-zu').onclick=()=>hinaus();addEventListener('resize',()=>{if(labor.an)malen()});
 e.addEventListener('click',k=>{const b=k.target.closest('[data-t]');if(!b||b.disabled||laeuft)return;TUN[b.dataset.t](b.dataset.a);buehne();malen()});finger();
}
// ---------- Was die Knoepfe tun ----------
const TUN={
 liste(){liste=!liste},auftrag(id){liste=halten=false;ergebnis=null;Lab.nimm(id);kreide()},typ(g){Lab.einordnen(g)},gefaess(i){if(Lab.phase==='prop')return;halten=false;Lab.gefaess(i);Ton.spiel('glas')},verfahren(v){if(Lab.phase==='prop')return;halten=false;Lab.verfahren(v)},
 neu(){halten=false;ergebnis=null;Lab.neu()},los(){Lab.trenne();starten()},nochmal(){starten()},eigenschaft(e){if(Lab.eigenschaft(e))geschafft()},hinaus(){hinaus()},
};
let resAlt=null;const fazit=r=>({ok:r.ok,verf:r.verf||Lab.verf,stay:r.view.stay,move:r.view.move,neu:r.fr?.[0]});
function starten(){ergebnis=null;p=ruhig?.999:0;laeuft=true;zieh.g=zieh.n=0;zieh.z=1}
function gelaufen(){ // Versuch ist zu Ende: zeigen, was wo gelandet ist, dann nach den Regeln weiter
 laeuft=false;p=1;A?.takt(1);const r=resAlt=Lab.res||resAlt;r.verf||=Lab.verf;ergebnis=fazit(r);
 if(Lab.phase==='run'){Lab.versuchEnde();geschafft()}malen()}
function geschafft(){if(Lab.phase==='res'&&Lab.res?.ok)Lab.verf=null;if(Lab.fertig())ende={id:Lab.mid,ves:Lab.ende};halten=Lab.phase!=='prop';kreide()}
let ende=null;const amEnde=()=>ende?.id===Lab.mid?ende.ves:Lab.auftrag().gives.map(x=>[C(x)]);   // Gefaesse eines erledigten Auftrags
// ---------- Bedientafel ----------
const knopf=(id,t,a,inhalt,klasse='',weiter='')=>`<button id="${id}" data-t="${t}" data-a="${a}" class="${klasse}" ${weiter}>${inhalt}</button>`,meldungen=()=>Lab.msgs.map(([a,t])=>`<p class="melde ${a}">${t}</p>`).join('');
function malen(){
 const m=Lab.auftrag(),l=MISS.filter(x=>SP.c2.m[x.id]),fertig=m&&Lab.fertig(),st=m&&!fertig&&Lab.stand(),i=st?klemm(Lab.ves,0,st.ves.length-1):0,rein=c2Items().filter(x=>!x.g),ziele=m?m.targets.map(k=>K2[k].n):[],fokus=document.activeElement?.id,box=$('.inhalt'),y=box.scrollTop,ph=[Lab.mid,Lab.phase,st?.kl,liste].join();
 $('header').innerHTML=`<div>${m?`<small>Auftrag von ${wer(m.npc)}</small><b>${m.g}</b><div class="ziel">${m.targets.map(k=>{const da=fertig||st?.ves.some(v=>v.length===1&&v[0].k===k&&v[0].ph!=='gelöst');return`<i class="${da?'da':''}">${da?'✓ ':'Ziel: '}${K2[k].n}</i>`}).join('')}</div>`:'<small>Salzhafen</small><b>Trennlabor</b>'}</div>${l.length?knopf('lab-liste','liste','',liste?'Zurück':'Aufträge','klein',`aria-expanded="${liste}"`):''}`;
 let h='',f='';
 if(liste)h=`<h3>Aufträge</h3><div class="regal">${l.map(x=>knopf('l2m-'+x.id,'auftrag',x.id,glas(farben(x.comps()),1)+`<span>${trenn(x.g)}<small>${SP.c2.m[x.id]===2?'✓ erledigt für ':'für '}${wer(x.npc)}</small></span>`,x.id===Lab.mid?'an':'')).join('')}</div><h3>Reinstoffe</h3>${rein.length?`<div class="regal">${rein.map(x=>`<div>${glas([K2[x.k].col])}<span>${x.n}</span></div>`).join('')}</div>`:'<p class="leise">Noch keine. Jeder erledigte Auftrag bringt dir Reinstoffe.</p>'}`;
 else if(!m){h='<p>Hier trennst du Gemische in ihre Bestandteile. Hol dir zuerst einen Auftrag von den Leuten im Hafen.</p>';f=knopf('lab-weg','hinaus','','Zum Hafen','voll')}
 else if(fertig){const o=l.find(x=>SP.c2.m[x.id]===1);h=Lab.msgs.length?meldungen():`<p class="melde ok">Auftrag erledigt! ${m.thanks}</p>`;if(halten&&A)h+=knopf('lab-nochmal','nochmal','','Versuch noch einmal ansehen','knopf');if(o)h+=knopf('l2m-'+o.id,'auftrag',o.id,`Nächster Auftrag: ${o.g}`,'knopf');f=knopf('lab-weg','hinaus','',m.id==='fin'?'Zum Hafenfest!':`Zum Hafen<small>${wer(m.npc)} wartet auf dich</small>`,'voll')}
 else if(!st.kl)h=`${meldungen()}<h3>Schritt 1: Einordnen</h3><p>Was für ein Gemisch ist „${m.g}“? <span class="leise">Bestandteile: ${compText(st.ves[0])}</span></p><div class="antwort">${GT_ORDER.map(g=>knopf('gt-'+g,'typ',g,`${GTYP[g].n} <small>(${GTYP[g].h})</small>`)).join('')}</div>`;
 else if(Lab.phase==='prop')h=`${meldungen()}<p><b>Welche Eigenschaft der Stoffe nutzt „${VERF[Lab.verf].n}“ aus?</b></p><div class="antwort">${EIG_ORDER.map(e=>knopf('eig-'+e,'eigenschaft',e,EIG[e])).join('')}</div>`;
 else{
  const wahl=st.ves.map((v,k)=>knopf('ves-'+k,'gefaess',k,glas(farben(v),v.length>1)+`<span>${compText(v)}<small>Gefäß ${k+1} · ${v.length===1?'Reinstoff ✓':'Gemisch'}</small></span>`,k===i?'an':'',`aria-pressed="${k===i}"`)).join('');
  h=`${meldungen()}${Lab.phase==='res'?knopf('lab-nochmal','nochmal','','Versuch noch einmal ansehen','knopf'):''}<h3>${st.ves.length>1?'Welches Gefäß?':'Dein Gefäß'}</h3><div class="gefaesse">${wahl}</div><h3>Welches Trennverfahren?</h3><div class="verfahren" role="group" aria-label="Trennverfahren">${VERF_ORDER.map(v=>knopf('vf-'+v,'verfahren',v,`<span class="vz">${verfZeichen(v)}</span><span>${VERF[v].n}${SP.c2.pa[v]?`<small>${kurz(VERF[v].prop)}</small>`:''}</span>`,Lab.verf===v?'an':'',`aria-pressed="${Lab.verf===v}"`)).join('')}</div><button id="l2-reset" data-t="neu" class="leise">Auftrag neu beginnen</button>`;
  if(Lab.verf&&Lab.phase==='pick')f=knopf('l2-run','los','',`Trennen!<small>${VERF[Lab.verf].n}: ${compText(st.ves[i])}</small>`,'voll')}
 box.innerHTML=h;$('footer').innerHTML=f;box.scrollTop=malen.ph===ph?y:0;malen.ph=ph;O.lab.classList.toggle('lauf',laeuft);O.lab.classList.toggle('leer',!m&&!liste);
 if(laeuft)$('#lab-lauf b').textContent=`${VERF[A.verf].n}: Beobachte genau!`;const k=$('#lab-marke');if(ergebnis){k.textContent=ergebnis.ok?(A.verf==='loesen'?'✓ gelöst':'✓ getrennt'):'✗ keine Trennung';k.classList.toggle('bad',!ergebnis.ok)}k.classList.toggle('an',!!ergebnis&&!laeuft);if(ergebnis&&!laeuft){const [a,b]=frei(),z=$('#lab-zu');k.style.left=Math.max((a+b)/2*innerWidth,z.offsetLeft+z.offsetWidth+10+k.offsetWidth/2)+'px'}
 if(fokus&&!laeuft)document.getElementById(fokus)?.focus({preventScroll:true});schilderNeu();
}
// Kreidetafel an der Wand: Auftrag und was man schon ueber die Verfahren weiss
function kreide(){const m=Lab.auftrag();if(!m)return raum.kreide.male('Gemische trennen',[['Welche Eigenschaft ist verschieden?'],['Korngröße · Magnetismus · Löslichkeit','#ffe9a8'],['Dichte · Siedetemperatur','#ffe9a8']]);
 raum.kreide.male(m.g,[['Auftrag von '+wer(m.npc)],['Ziel: '+m.targets.map(k=>K2[k].n).join(', '),'#ffe9a8'],...VERF_ORDER.filter(v=>SP.c2.pa[v]).slice(0,5).map(v=>[VERF[v].n+': '+kurz(VERF[v].prop),'#bfe3ff'])])}
// ---------- Was gerade auf dem Tisch steht ----------
function buehne(){
 const m=Lab.auftrag();let k='',f=null;if(laeuft||halten||Lab.phase==='prop')return;
 if(m&&Lab.fertig()){k='fertig '+m.id;f=()=>reihe(amEnde())}
 else if(m){const v=Lab.stand().ves,i=klemm(Lab.ves,0,v.length-1);if(Lab.verf&&Lab.eingeordnet()){k=[m.id,Lab.verf,JSON.stringify(v[i])].join(' ');const w=Lab.verf;f=()=>Object.assign(aufbau(w,v[i]),{verf:w})}else{k=m.id+JSON.stringify(v);f=()=>reihe(v)}if(A?.gef_)A.wahl=i;else if(k===schluessel&&p)p=0}
 if(k!==schluessel){schluessel=k;ergebnis=null;A?.weg();A=f&&f();p=0;zieh.g=zieh.n=0;zieh.z=1;if(A){tisch.add(A.gruppe);if(A.gef_)A.wahl=klemm(Lab.ves,0,A.gef_.length-1);tisch.updateMatrixWorld(true);A.takt(0)}}
}
// ---------- Schilder an den Geraeten und Stoffen ----------
let schilder=[];const _v=V(0,0,0);
function schilderNeu(){
 const w=$('#lab-schilder');w.innerHTML='';schilder=[];if(!A||laeuft)return;const dazu=(t,o,g,art)=>{const e=document.createElement(art==='wahl'?'button':'div');e.className='schild '+art;e.textContent=t;w.append(e);schilder.push({e,o:V(...o),g:g||A.gruppe,art,b:e.offsetWidth});return e};
 if(A.gef_){if(Lab.fertig()||Lab.eingeordnet())A.gef_.forEach(({q},i)=>{const v=Lab.fertig()?null:Lab.stand().ves[i],e=dazu(compText(v||amEnde()[i]),[0,0,.115],q.g,v?'wahl':'');if(v)Object.assign(e.dataset,{t:'gefaess',a:i})})}
 else if(ergebnis){const {ok,verf,stay,move,neu}=ergebnis;if(verf==='loesen')dazu(ok?compText(neu):'keine Trennung',A.orte.move,null,'stoff');else{if(stay.length)dazu(compText(stay),A.orte.stay,null,'stoff');if(move.length)dazu(compText(move)+(verf==='eindampfen'?' ist verdampft':''),A.orte.move,null,'stoff')}}
 else for(const [t,o,g] of A.teile)dazu(t,o,g,'teil');
}
function schilderTakt(){
 if(!schilder.length)return;const f=frei(),l=f[0]*innerWidth+6,r=f[1]*innerWidth-6,ob=f[2]*innerHeight+16,un=f[3]*innerHeight-10,mx=(l+r)/2;
 for(const s of schilder){_v.copy(s.o);s.g.localToWorld(_v).project(W.kamera);let x=(_v.x*.5+.5)*innerWidth;const y=klemm((.5-_v.y*.5)*innerHeight,ob,un);if(s.art==='teil'){s.links??=x<mx;x+=s.links?-s.b-12:12}else x-=s.b/2;s.e.style.transform=`translate(${klemm(x,l,Math.max(l,r-s.b)).toFixed(1)}px,${y.toFixed(1)}px) translateY(-50%)`}

}
// ---------- Kamera ----------
const zieh={g:0,n:0,z:1},kam={},kv={},TEILE=['x','y','z','g','n','d','q','r','f'];let traege=.45;
// Teil des Bildes, den die Tafel nicht verdeckt: [links, rechts, oben, unten]
function frei(){const t=$('#lab-tafel');if(laeuft)return[.03,.97,.05,.88];return innerWidth>innerHeight?[.02,t.offsetLeft/innerWidth-.02,.10,.95]:[.03,.97,.07,t.offsetTop/innerHeight-.02]}
function blickZiel(){
 const asp=innerWidth/innerHeight,hoch=asp<1,rahmen=A?A.rahmen:hoch?[-.85,.85,-.45,1.15]:[-1.30,1.30,-.35,1.15],[g,n]=A?A.blick:[0,.17],fov=A?34:hoch?62:50,r=einrahmen(rahmen,[g+zieh.g,klemm(n+zieh.n,.03,1.15)],fov,asp,frei());
 return{x:r.z.x,y:r.z.y,z:r.z.z,g:g+zieh.g,n:klemm(n+zieh.n,.03,1.15),d:Math.min(r.d*zieh.z,4.35),q:r.dreh[0],r:r.dreh[1],f:fov};
}
const daempf=(k,z,dt)=>{const w=2/traege,x=w*dt,e=1/(1+x+.48*x*x+.235*x*x*x),c=kam[k]-z,t=(kv[k]+w*c)*dt;kv[k]=(kv[k]-w*t)*e;kam[k]=z+(c+t)*e};
function kamera(dt){
 const z=blickZiel(),k=W.kamera;traege+=(.42-traege)*(1-Math.exp(-dt*.7));for(const t of TEILE)daempf(t,z[t],dt);
 const g=kam.g+Math.sin(W.t*.21)*.012,n=kam.n+Math.sin(W.t*.17)*.006;k.position.set(kam.x+Math.sin(g)*Math.cos(n)*kam.d,kam.y+Math.sin(n)*kam.d,kam.z+Math.cos(g)*Math.cos(n)*kam.d);tisch.localToWorld(k.position);_v.set(kam.x,kam.y,kam.z);k.lookAt(tisch.localToWorld(_v));k.rotateY(kam.q);k.rotateX(kam.r);if(Math.abs(k.fov-kam.f)>.001){k.fov=kam.f;k.updateProjectionMatrix()}k.updateMatrixWorld();
}
function kameraStart(){Object.assign(kam,{x:0,y:.30,z:-.6,g:-.10,n:.10,d:4.9,q:0,r:0,f:innerWidth<innerHeight?66:58});for(const t of TEILE)kv[t]=0;traege=1.25}
// Finger und Maus im Bild: drehen, naeher heran, Gefaess antippen, Versuch ueberspringen
function finger(){
 const c=W.R.domElement,z=new Map();let kneif=0,tipp=null;const nurHier=f=>e=>{if(labor.an&&O.lab.classList.contains('da'))f(e)};
 c.addEventListener('pointerdown',nurHier(e=>{z.set(e.pointerId,[e.clientX,e.clientY]);kneif=0;tipp=z.size===1?[e.clientX,e.clientY,performance.now()]:null}));
 c.addEventListener('pointermove',nurHier(e=>{const q=z.get(e.pointerId);if(!q||tipp&&Math.hypot(e.clientX-tipp[0],e.clientY-tipp[1])<9)return;tipp=null;const dx=e.clientX-q[0],dy=e.clientY-q[1];q[0]=e.clientX;q[1]=e.clientY;if(z.size===1){zieh.g=klemm(zieh.g-dx*.0052,-.75,.75);zieh.n=klemm(zieh.n+dy*.0040,-.45,.60)}else{const [a,b]=[...z.values()],d=Math.hypot(a[0]-b[0],a[1]-b[1]);if(kneif)zieh.z=klemm(zieh.z*kneif/d,.5,1.5);kneif=d}}));
 c.addEventListener('pointerup',nurHier(e=>{if(!tipp||performance.now()-tipp[2]>350)return;if(laeuft){gelaufen();return}if(A?.gef_&&!Lab.fertig()){let b=-1,bl=innerHeight*.12;A.gef_.forEach(({q},i)=>{_v.set(0,.05,0);q.g.localToWorld(_v).project(W.kamera);const d=Math.hypot((_v.x*.5+.5)*innerWidth-e.clientX,(.5-_v.y*.5)*innerHeight-e.clientY);if(d<bl){bl=d;b=i}});if(b>=0&&Lab.eingeordnet()){TUN.gefaess(b);buehne();malen()}}}));
 for(const n of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(n,e=>{z.delete(e.pointerId);kneif=0;if(n!=='pointerup')tipp=null});
 c.addEventListener('wheel',nurHier(e=>{zieh.z=klemm(zieh.z*(1+Math.sign(e.deltaY)*.08),.5,1.5)}),{passive:true});
}
// ---------- Takt ----------
function takt(dt){
 if(laeuft){p=Math.min(1,p+dt/A.dauer);if(p>=1)gelaufen()}
 if(A)A.takt(p);const an=new Set;if(laeuft)for(const [n,a,b] of A.klang)if(p>=a&&p<=b)an.add(n);Ton.geraete(an,p);
 kamera(dt);figurenTakt(dt);schilderTakt();
}
// ---------- Hinein und hinaus ----------
const LICHTER=['himmel','sonne','sonneFarbe','lampen'];let merk={},blitMat=null;
// Mehrere Bilder hintereinander zeichnen. three.js rechnet pro Bildnummer nur einmal, darum wird sie hier selbst weitergezaehlt
const zaehl=()=>W.R.updateFrame(),bilder=n=>{for(let i=0;i<n;i++){zaehl();W.bild(1/60)}};
// Ein frisches Bild des Hafens fuer den Blick aus dem Fenster (Kamera steht dafuer am Fenster des Labors)
function fensterBild(){
 const k=W.kamera,F=raum.foto,t=Math.max(Math.tan(32*GRAD),1/k.aspect);k.fov=2*Math.atan(t)/GRAD;k.position.set(16.55,7.4,3.2);k.up.set(0,1,0);k.lookAt(6.55,8.1,3.2);k.updateProjectionMatrix();k.updateMatrixWorld();
 B.neustart();bilder(6);
 F.M.value.multiplyMatrices(k.projectionMatrix,new T.Matrix4().makeRotationFromQuaternion(k.quaternion).invert());
 if(!blitMat){blitMat=new T.NodeMaterial();blitMat.quelle=texture(B.taau._resolveRenderTarget.texture);blitMat.colorNode=blitMat.quelle.sample(uv());blitMat.quad=new T.QuadMesh(blitMat)}blitMat.quelle.value=B.taau._resolveRenderTarget.texture;F.t.setSize(1280,800);W.R.setRenderTarget(F.t);blitMat.quad.render(W.R);W.R.setRenderTarget(null);
}
// alle Geraete einmal zeichnen, damit spaeter beim Auswaehlen nichts ruckelt
function vorwaermen(){
 const g=k=>C(k,'gelöst'),l=[...[['sieben','kies','sand'],['sieben','wasser','sand'],['magnet','eisen','schwefel'],['loesen','sand','salz'],['dekantieren','wasser','sand'],['filtrieren','wasser','sand'],['scheiden','wasser','oel']].map(([v,...s])=>aufbau(v,s.map(k=>C(k)))),...['eindampfen','destillieren'].map(v=>aufbau(v,[C('wasser'),g('salz')])),reihe([[C('wasser'),C('oel')],[C('kies')]])];
 for(const a of l){tisch.add(a.gruppe);tisch.updateMatrixWorld(true);a.takt(.55)}const m=[];raum.szene.traverse(o=>{m.push([o,o.visible,o.frustumCulled]);o.visible=true;o.frustumCulled=false});zaehl();B.kette.render();for(const [o,v,f] of m){o.visible=v;o.frustumCulled=f}for(const a of l)a.weg();
}
const PLAETZE={salzling:[2.52,.44,.88,.42,-2.0],sandkrab:[2.48,0,-.40,.52,-1.75],destillo:[2.35,0,-1.35,.62,-1.2],ferrox:[2.35,0,1.72,.55,-2.0]};   // x,y,z,Groesse,Blickrichtung
function umzug(hinein){
 const s=hinein?raum.szene:W.szene;figuren.szene=s;s.add(figuren.flecken);
 for(const f of [spiel.held,...C2_SP.map(k=>SP.caught[k]&&spiel.tiere.find(t=>t.sp===k)).filter(Boolean)]){
  if(hinein){merk[f.name]={pos:f.pos.clone(),dreh:f.dreh,s:f.wurzel.scale.x,h:f.hoehe,sicht:f.sicht};const q=f===spiel.held?[1.30,0,1.80,1,Math.PI-.35]:PLAETZE[f.sp],[x,y,z,g,d]=q;f.hoehe*=g/f.wurzel.scale.x;f.wurzel.scale.setScalar(g);f.pos.set(x,y,z);f.dreh=d;f.sicht=true;f.spiele('Idle')}
  else{const a=merk[f.name];f.wurzel.scale.setScalar(a.s);f.hoehe=a.h;f.pos.copy(a.pos);f.dreh=a.dreh;f.sicht=a.sicht}
  f.umzug(s)}
}
// Im Raum braucht die Stadt weder Schattenkarte noch Himmelsbild noch Bodenkarten: rund 95 MB weniger Grafikspeicher. Beim naechsten Bild der Stadt entsteht alles von selbst neu
const stadtRuht=()=>{W.sonne.shadow.map?.setSize(1,1);himmelRuht(true);for(const b of G.bilder){b.dispose();b.needsUpdate=true}},stadtWacht=()=>{W.sonne.shadow.needsUpdate=true;himmelRuht(false)};
async function rein(){
 fensterBild();for(const k of LICHTER)merk[k]=U[k].value.clone?.()??U[k].value;
 const s=raum.szene;raumLicht(W.zeit);U.himmel.value.multiplyScalar(.10);U.sonne.value.copy(raum.L.richtung.value);U.sonneFarbe.value.multiplyScalar(.15);U.lampen.value=0;
 if(!tisch){tisch=new T.Group();tisch.position.set(1.60,.90,0);tisch.rotation.y=Math.PI/2;s.add(tisch);tisch.updateMatrixWorld(true);raum.takt.push(takt);for(const l of [raum.sonne,raum.lampe])l.shadow.camera.layers.enable(1)}
 B.pass.scene=s;W.raum=raum;stimmung(raum.z);figuren.leucht.value=.8/raum.z.belichtung;B.g.strahl.value=B.g.tief.value=0;stadtRuht();raumSpiegel();umzug(true);
 schluessel='';halten=liste=laeuft=false;ergebnis=null;Lab.oeffne();
 if(Lab.phase==='prop'){A=Object.assign(aufbau(Lab.verf,Lab.resVes),{verf:Lab.verf});tisch.add(A.gruppe);tisch.updateMatrixWorld(true);p=1;ergebnis=fazit(Lab.res)}else{Lab.verf=null;Lab.phase='pick';Lab.msgs=[];buehne()}kreide();O.lab.classList.add('da');malen();kameraStart();
 if(!labor.warm){vorwaermen();labor.warm=true}B.neustart();bilder(3);await W.R.backend.device.queue.onSubmittedWorkDone();kameraStart();
}
function raus(){
 Ton.geraete(new Set,0);Ton.raum('hafen');A?.weg();A=null;schluessel='';O.lab.classList.remove('an','da');for(const k of LICHTER){const v=merk[k];if(v.copy)U[k].value.copy(v);else U[k].value=v}
 umzug(false);stadtWacht();raumRuht();W.raum=null;B.pass.scene=W.szene;W.zeitGesetzt(W.z);spiel.drin=false;schau(null,true);
}
function hinaus(){if(!wegDamit)return;if(laeuft)gelaufen();const f=wegDamit;wegDamit=null;f()}
// Betreten: loest sich auf, wenn man wieder draussen ist. imDunkeln laeuft beim Hinausgehen, solange das Bild noch schwarz ist
async function betreten(imDunkeln){
 if(labor.an)return;labor.an=true;if(!O.lab)anzeigeBau();O.lab.classList.add('an');O.hud.classList.remove('an');Ton.spiel('tuer');let gut=true;const s=O.blende.firstChild,uhr=setTimeout(()=>s.classList.add('an'),700);
 try{await blende(async()=>{try{await raumBau();spiel.drin=true;await rein();Ton.raum('labor')}catch(e){gut=false;console.error(e);if(spiel.drin&&W.raum)raus();spiel.drin=false}finally{clearTimeout(uhr);s.classList.remove('an')}});
  if(!gut){melden('Das Trennlabor lässt sich gerade nicht öffnen. Prüfe die Internetverbindung.','kolben');return}
  await new Promise(r=>{wegDamit=r;O.zuMachen=hinaus});O.zuMachen=null;Ton.spiel('tuer');await blende(async()=>{raus();await imDunkeln?.()});
 }finally{O.lab.classList.remove('an','da');O.hud.classList.add('an');labor.an=false}
}
export const labor={an:false,warm:false,betreten,vorladen:()=>raumBau().catch(()=>{}),get A(){return A},get p(){return p},get laeuft(){return laeuft},kam,zieh};
