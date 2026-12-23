// Anzeige: Ladebild, Knoepfe, Steuerkreuz, Gespraeche, Wegzeichen
import {TIPPS} from './texte.js';
const css=`
:root{--gold:#ffd596;--tinte:#0d141c;--glas:rgba(13,20,28,.62);--rand:rgba(255,232,196,.22)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;background:#0b1016;overflow:hidden;overscroll-behavior:none;font:500 17px/1.45 -apple-system,"SF Pro Text",system-ui,"Segoe UI",sans-serif;color:#fff7ea;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;touch-action:none}
canvas{display:block;touch-action:none;position:fixed;inset:0}
button{font:inherit;color:inherit;border:1px solid var(--rand);background:var(--glas);cursor:pointer;touch-action:manipulation}
button:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
.titelschrift{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;font-weight:400;letter-spacing:.22em;text-transform:uppercase}
#lade{position:fixed;inset:0;z-index:50;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:24px;background:radial-gradient(120% 90% at 50% 105%,#6d3f24 0,#2a2430 42%,#0b1016 80%);transition:opacity 1.2s}
#lade h1{margin:0;font-size:clamp(34px,7vw,74px);line-height:1.1;color:#ffeed4;text-indent:.22em}
#lade h2{margin:.7em 0 2.4em;font-size:clamp(13px,1.9vw,18px);letter-spacing:.3em;text-indent:.3em;color:var(--gold);opacity:.9}
#lade .bahn{width:min(420px,72vw);height:3px;border-radius:3px;background:rgba(255,255,255,.14);overflow:hidden}#lade .bahn i{display:block;height:100%;width:0;background:linear-gradient(90deg,#e79a4c,var(--gold));transition:width .35s}
#lade p{max-width:34em;margin:26px 0 0;color:#e9dcc8}#lade small{display:block;margin-top:12px;color:#b9ab98;min-height:1.4em}
#lade a{display:inline-block;margin-top:26px;padding:14px 26px;border-radius:30px;background:var(--gold);color:#2b1a08;font-weight:700;text-decoration:none}
#hud{position:fixed;inset:0;z-index:10;pointer-events:none;transition:opacity .5s;opacity:0;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}
#hud.an{opacity:1}#hud.an button,#hud.an #pad{pointer-events:auto}
#auftrag{position:absolute;left:calc(18px + env(safe-area-inset-left));top:calc(18px + env(safe-area-inset-top));max-width:min(360px,46vw);padding:12px 18px 13px;border-radius:16px;background:var(--glas);border:1px solid var(--rand)}
#auftrag b{display:block;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--gold);font-weight:600}#auftrag span{display:block;margin-top:2px}
#siegel{display:flex;gap:8px;margin-top:8px}#siegel i{width:26px;height:26px;border-radius:50%;border:1.5px solid rgba(255,213,150,.45);display:grid;place-items:center}#siegel i svg{width:15px;height:15px;opacity:.35}#siegel i.da{background:var(--gold);color:#3a2308}#siegel i.da svg{opacity:1}
#leiste{position:absolute;right:calc(18px + env(safe-area-inset-right));top:calc(18px + env(safe-area-inset-top));display:flex;gap:10px}
.rund{width:56px;height:56px;border-radius:50%;display:grid;place-items:center;padding:0}.rund svg{width:27px;height:27px}.rund:active,#tat:active{transform:scale(.94)}
#pad{position:absolute;left:calc(26px + env(safe-area-inset-left));bottom:calc(26px + env(safe-area-inset-bottom));width:150px;height:150px;border-radius:50%;background:radial-gradient(circle,rgba(255,240,215,.10) 0 55%,rgba(255,240,215,.20) 100%);border:1.5px solid rgba(255,238,212,.35);touch-action:none}
#knauf{position:absolute;left:50%;top:50%;width:64px;height:64px;margin:-32px;border-radius:50%;background:radial-gradient(circle at 38% 32%,#fff6e4,#e9c48c);box-shadow:0 3px 12px rgba(0,0,0,.35)}
#tat{position:absolute;right:calc(28px + env(safe-area-inset-right));bottom:calc(30px + env(safe-area-inset-bottom));width:116px;height:116px;border-radius:50%;background:radial-gradient(circle at 40% 30%,#ffe3b0,#eda85a);color:#38210a;border:2px solid rgba(255,246,228,.8);font-weight:700;font-size:17px;line-height:1.15;transition:opacity .25s,transform .15s;box-shadow:0 6px 22px rgba(0,0,0,.35)}#tat[hidden]{display:block;opacity:0;pointer-events:none!important}
#zeichen{position:absolute;left:0;top:0;transform:translate(-50%,-100%);text-align:center;will-change:transform;font-weight:600;font-size:14px;text-shadow:0 1px 5px rgba(0,0,0,.75);color:var(--gold)}#zeichen svg{display:block;margin:0 auto 1px;width:34px;height:34px;filter:drop-shadow(0 0 9px rgba(255,190,90,.9))}
#name{position:absolute;left:0;top:0;text-align:center;white-space:nowrap;text-shadow:0 1px 6px rgba(0,0,0,.85);transition:opacity .25s;opacity:0}#name b{display:block;font-weight:650}#name span{font-size:13px;opacity:.85}
#rede{position:fixed;z-index:20;left:50%;bottom:calc(24px + env(safe-area-inset-bottom));transform:translate(-50%,16px);width:min(760px,calc(100vw - 32px));padding:18px 24px 18px;border-radius:20px;background:rgba(12,18,26,.86);border:1px solid var(--rand);opacity:0;pointer-events:none;transition:opacity .25s,transform .25s;box-shadow:0 18px 60px rgba(0,0,0,.45)}
#rede.an{opacity:1;transform:translate(-50%,0);pointer-events:auto}#rede header b{color:var(--gold);font-size:19px}#rede header span{margin-left:10px;font-size:14px;color:#cdbfaa}
#rede p{margin:8px 0 0;font-size:20px;line-height:1.42;min-height:2.84em}#rede .weiter{margin-top:8px;text-align:right;color:var(--gold);font-weight:600}
#rede .wahl{display:grid;gap:9px;margin-top:12px}#rede .wahl button{padding:13px 18px;border-radius:14px;text-align:left;font-size:18px;background:rgba(255,240,214,.09)}#rede .wahl button.falsch{background:rgba(200,80,50,.35);border-color:#f0906e}#rede .wahl button.richtig{background:rgba(110,180,90,.38);border-color:#b5e08f}
#ort{position:fixed;inset:auto 0 17%;z-index:15;text-align:center;pointer-events:none;opacity:0;transition:opacity 1.4s;text-shadow:0 2px 22px rgba(0,0,0,.65)}#ort.an{opacity:1}#ort h1{margin:0;font-size:clamp(36px,7.4vw,80px);text-indent:.22em}#ort h2{margin:.35em 0 0;font-size:clamp(13px,1.9vw,19px);letter-spacing:.34em;text-indent:.34em;color:var(--gold)}
#tippen{position:fixed;z-index:15;right:26px;bottom:24px;opacity:0;transition:opacity .8s;font-size:15px;text-shadow:0 1px 6px #000;pointer-events:none}#tippen.an{opacity:.85}
#blende{position:fixed;inset:0;z-index:30;background:#0b0e13;opacity:0;pointer-events:none;transition:opacity .38s}
#tafel{position:fixed;inset:0;z-index:40;display:none;place-items:center;background:rgba(6,9,13,.55);padding:20px}#tafel.an{display:grid}#tafel>div{width:min(560px,100%);max-height:88vh;overflow:auto;padding:26px 28px;border-radius:24px;background:#131c26;border:1px solid var(--rand);text-align:center}#tafel h2{margin:0 0 6px;color:#ffeed4;font-size:26px;letter-spacing:.14em}
#tafel .reihe{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:16px 0}#tafel button{padding:14px;border-radius:14px;font-weight:600;background:rgba(255,240,214,.08)}#tafel button small{display:block;font-weight:400;opacity:.75}#tafel button.an{background:var(--gold);color:#2b1a08}#tafel button.voll{width:100%;background:var(--gold);color:#2b1a08}
#tafel ol{list-style:none;margin:18px 0;padding:0;display:grid;gap:10px;text-align:left}#tafel li{display:flex;gap:14px;align-items:center;padding:11px 14px;border-radius:14px;background:rgba(255,240,214,.07)}#tafel li i{flex:none;width:38px;height:38px;border-radius:50%;background:var(--gold);color:#3a2308;display:grid;place-items:center}#tafel li svg{width:21px;height:21px}#tafel li b{display:block;color:var(--gold)}
#mess{position:absolute;left:50%;top:calc(8px + env(safe-area-inset-top));transform:translateX(-50%);font:600 12px ui-monospace,Menlo,monospace;color:#ffe9c8;text-shadow:0 1px 3px #000;opacity:.8}
#tech{position:fixed;z-index:60;left:50%;bottom:calc(6px + env(safe-area-inset-bottom));transform:translateX(-50%);max-width:64vw;padding:6px 12px;border-radius:10px;background:rgba(11,16,22,.82);color:#ffd9b0;font:500 11px/1.35 ui-monospace,Menlo,monospace;overflow-wrap:anywhere}
.foto #auftrag,.foto #pad,.foto #tat,.foto #zeichen,.foto #name,.foto #mess,.foto #leiste button:not(#foto){display:none!important}
@media(max-width:700px),(max-height:520px){#pad{width:118px;height:118px;left:14px;bottom:14px}#knauf{width:50px;height:50px;margin:-25px}#tat{width:88px;height:88px;right:14px;bottom:16px;font-size:14px}.rund{width:46px;height:46px}#auftrag{font-size:14px;padding:9px 13px;left:10px;top:10px}#leiste{right:10px;top:10px;gap:7px}#rede{padding:13px 16px}#rede p{font-size:16px}#rede .wahl button{font-size:15px;padding:10px 13px}}
@media(prefers-reduced-motion:reduce){*{transition-duration:.01s!important}}
`;
const I={ // eigene Strichzeichen
 stern:'<path d="M12 1.5 14.8 9.2 22.5 12l-7.7 2.8L12 22.5l-2.8-7.7L1.5 12l7.7-2.8Z" fill="currentColor"/>',
 mittag:'<circle cx="12" cy="12" r="4.6"/><path d="M12 1.8v2.6M12 19.6v2.6M1.8 12h2.6M19.6 12h2.6M4.8 4.8l1.9 1.9M17.3 17.3l1.9 1.9M4.8 19.2l1.9-1.9M17.3 6.7l1.9-1.9"/>',
 abend:'<path d="M2 17.5h20M5.5 21h13M6.6 17.5a5.4 5.4 0 0 1 10.8 0M12 5v3.2M4.6 9.6l2 1.9M19.4 9.6l-2 1.9"/>',
 abendrot:'<path d="M2 15h20M4.5 18.5h15M8 22h8M7.4 15a4.6 4.6 0 0 1 9.2 0M12 2.5v5M9.6 5.4 12 7.8l2.4-2.4"/>',
 nacht:'<path d="M20.2 14.6A8.8 8.8 0 0 1 9.4 3.8a8.8 8.8 0 1 0 10.8 10.8Z"/>',
 foto:'<path d="M3 7.6h4l1.7-2.6h6.6L17 7.6h4v11.6H3Z"/><circle cx="12" cy="13" r="3.7"/>',
 zu:'<path d="M5 5l14 14M19 5 5 19"/>',regler:'<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
 saline:'<circle cx="12" cy="12" r="4.4" fill="currentColor"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2 2M16.7 16.7l2 2M5.3 18.7l2-2M16.7 7.3l2-2"/>',
 gradier:'<path d="M2.5 9h11a3 3 0 1 0-3-3M2.5 14h16a3 3 0 1 1-3 3M2.5 19h7"/>',
 siede:'<path d="M12 2.5c.6 4-4.8 6-4.8 11a4.8 4.8 0 0 0 9.6 0c0-2.2-1.2-3.4-1.7-5-.8 1-1.2 1.6-2 2 .3-3-.2-5.6-1.1-8Z" fill="currentColor"/>',
};
export const zeichen=(n,s='')=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" ${s}>${I[n]}</svg>`;
export const O={};const el=(t,id,html='',wo=document.body)=>{const e=document.createElement(t);if(id)e.id=id;e.innerHTML=html;wo.append(e);return e};
export function oberflaeche(){
 const s=document.createElement('style');s.textContent=css;document.head.append(s);
 O.lade=el('div','lade',`<h1 class="titelschrift">Salzhafen</h1><h2>Im Abendlicht</h2><div class="bahn"><i></i></div><p></p><small></small>`);O.balken=O.lade.querySelector('i');O.lade.querySelector('p').textContent=TIPPS[Math.random()*TIPPS.length|0];
 O.blende=el('div','blende');O.hud=el('div','hud');
 O.auftrag=el('div','auftrag','<b></b><span></span><div id="siegel"></div>',O.hud);O.siegel=O.auftrag.querySelector('#siegel');
 O.mess=el('div','mess','',O.hud);O.mess.hidden=true;
 O.leiste=el('div','leiste','',O.hud);const kn=(id,z,n)=>{const b=el('button',id,zeichen(z),O.leiste);b.className='rund';b.setAttribute('aria-label',n);b.title=n;return b};O.zeit=kn('zeit','abend','Tageszeit wechseln');O.foto=kn('foto','foto','Foto-Modus');O.regler=kn('regler','regler','Grafik einstellen');
 O.name=el('div','name','',O.hud);O.zeichen=el('div','zeichen',zeichen('stern')+'<span></span>',O.hud);O.pad=el('div','pad','<div id="knauf"></div>',O.hud);O.knauf=O.pad.firstChild;O.tat=el('button','tat','',O.hud);O.tat.hidden=true;
 O.rede=el('div','rede','<header><b></b><span></span></header><p></p><div class="wahl"></div><div class="weiter">Weiter ▸</div>');O.ort=el('div','ort','<h1 class="titelschrift">Salzhafen</h1><h2></h2>');O.tippen=el('div','tippen','Tippen zum Überspringen');O.tafel=el('div','tafel');O.tech=el('div','tech');O.tech.hidden=true;O.tech.onclick=()=>{O.tech.hidden=true};
 document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('gesturestart',e=>e.preventDefault());document.addEventListener('dblclick',e=>e.preventDefault());
}
export const ladeStand=v=>{O.balken.style.width=Math.round(v*100)+'%'};
export const ladeText=t=>{O.lade.querySelector('small').textContent=t};
export function ladeWeg(){O.lade.style.opacity=0;setTimeout(()=>O.lade.remove(),1300)}
export function hinweis(ueber,text,klein=''){if(!O.lade.isConnected)document.body.append(O.lade);O.lade.style.opacity=1;O.lade.querySelector('h2').textContent=ueber;O.lade.querySelector('.bahn').style.display='none';O.lade.querySelector('p').textContent=text;const s=O.lade.querySelector('small');s.textContent=klein;if(!O.lade.querySelector('a'))s.insertAdjacentHTML('afterend','<a href="../salzhafen.html">Zum normalen Salzhafen</a>')}
export const auftrag=(k,t)=>{O.auftrag.querySelector('b').textContent=k;O.auftrag.querySelector('span').textContent=t};
export function ort(unter,ms=5200){O.ort.querySelector('h2').textContent=unter;O.ort.classList.add('an');clearTimeout(ort.t);ort.t=setTimeout(()=>O.ort.classList.remove('an'),ms)}
export const warte=ms=>new Promise(r=>setTimeout(r,ms));
export async function blende(f){O.blende.style.opacity=1;await warte(400);try{await f()}finally{O.blende.style.opacity=0}}
export function tafel(html){O.tafel.innerHTML='<div role="dialog" aria-modal="true">'+html+'</div>';O.tafel.classList.add('an');return O.tafel}
export const tafelZu=()=>O.tafel.classList.remove('an');
O.offen=()=>O.rede.classList.contains('an')||O.tafel.classList.contains('an');
// Gespraech: Saetze nacheinander, am Ende auf Wunsch eine Frage. Liefert ein Versprechen, das am Ende eingeloest wird
let weiter=null;export const redeWeiter=()=>weiter&&weiter();
export async function rede(name,rolle,saetze,frage){
 const r=O.rede,p=r.querySelector('p'),w=r.querySelector('.wahl'),we=r.querySelector('.weiter');r.querySelector('header b').textContent=name;r.querySelector('header span').textContent=rolle||'';r.classList.add('an');O.hud.classList.remove('an');w.innerHTML='';
 const klick=()=>new Promise(o=>{const t0=performance.now();weiter=()=>{if(performance.now()-t0<220)return;weiter=null;r.onclick=null;o()};r.onclick=weiter});
 for(const s of saetze){p.textContent=s;we.style.visibility='visible';await klick()}
 if(frage){p.textContent=frage.f;we.style.visibility='hidden';const L=frage.a.map((a,i)=>({t:a[0],r:a[1],ok:i===0})).sort(()=>Math.random()-.5);
  await new Promise(o=>{L.forEach(a=>{const b=el('button','','',w);b.textContent=a.t;b.onclick=e=>{e.stopPropagation();p.textContent=a.r;if(a.ok){b.className='richtig';[...w.children].forEach(x=>{x.disabled=true;if(x!==b)x.style.display='none'});o()}else{b.className='falsch';b.disabled=true}}})});
  we.style.visibility='visible';await klick()}
 r.classList.remove('an');O.hud.classList.add('an');w.innerHTML='';
}
