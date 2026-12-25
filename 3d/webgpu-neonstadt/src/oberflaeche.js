// Anzeige: Ladebild, Knoepfe, Steuerkreuz, eigene Fenster, kurze Szenentexte, Wegzeichen. Gespraeche und Aufgaben zeigt der Kern (fenster.js)
const TIPPS=['Elemente mit ähnlichen Eigenschaften bilden eine Familie. Im Periodensystem stehen sie untereinander.','Jedes Edelgas leuchtet unter Spannung in seiner eigenen Farbe: Neon rot-orange, Argon violett, Helium rosa.','Die Ordnungszahl verrät, wie viele Protonen ein Atom im Kern hat.','Lithium färbt eine Flamme karminrot, Natrium gelb, Kalium violett.','Aus dem gefährlichen Metall Natrium und dem giftigen Gas Chlor wird Kochsalz.','Ein Atom ist fast leer. In der Mitte sitzt ein winziger Kern mit fast der ganzen Masse.','Halogen heißt „Salzbildner“, Alkali ist ein altes Wort für Lauge.'];
const css=`
:root{--gold:#ffc97d;--tinte:#0b1220;--glas:rgba(11,18,31,.64);--rand:rgba(255,226,184,.22)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;height:100%;background:#0a101c;overflow:hidden;overscroll-behavior:none;font:500 17px/1.45 -apple-system,"SF Pro Text",system-ui,"Segoe UI",sans-serif;color:#fff7ea;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;touch-action:none}
canvas{display:block;touch-action:none;position:fixed;inset:0}
button{font:inherit;color:inherit;border:1px solid var(--rand);background:var(--glas);cursor:pointer;touch-action:manipulation}
button:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
.titelschrift{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;font-weight:400;letter-spacing:.22em;text-transform:uppercase}
#lade{position:fixed;inset:0;z-index:50;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:24px;background:radial-gradient(52% 46% at 24% 30%,rgba(255,84,44,.26) 0,rgba(255,84,44,.07) 48%,transparent 74%),radial-gradient(50% 48% at 78% 26%,rgba(150,92,255,.30) 0,rgba(150,92,255,.08) 48%,transparent 74%),radial-gradient(120% 80% at 50% 112%,#233a66 0,#121b34 46%,#070b15 84%);transition:opacity 1.2s}
#lade h1{margin:0;font-size:clamp(34px,7vw,74px);line-height:1.1;color:#fff0ea;text-indent:.22em;text-shadow:0 0 6px rgba(255,150,110,.9),0 0 22px rgba(255,84,44,.75),0 0 60px rgba(255,64,40,.45)}
#lade h2{margin:.7em 0 2.4em;font-size:clamp(13px,1.9vw,18px);letter-spacing:.3em;text-indent:.3em;color:var(--gold);opacity:.9}
#lade .bahn{width:min(420px,72vw);height:3px;border-radius:3px;background:rgba(255,255,255,.14);overflow:hidden}#lade .bahn i{display:block;height:100%;width:0;background:linear-gradient(90deg,#ff5a2c,#ff8fc0 55%,#a37bff);box-shadow:0 0 12px rgba(255,120,150,.8);transition:width .35s}
#lade p{max-width:34em;margin:26px 0 0;color:#e9dcc8}#lade small{display:block;margin-top:12px;color:#b9ab98;min-height:1.4em}
#lade a{display:inline-block;margin-top:26px;padding:14px 26px;border-radius:30px;background:var(--gold);color:#2b1a08;font-weight:700;text-decoration:none}
#hud{position:fixed;inset:0;z-index:10;pointer-events:none;transition:opacity .5s;opacity:0;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}
#hud.an{opacity:1}#hud.an button,#hud.an #pad,#hud.an #name{pointer-events:auto}
#links{position:absolute;left:calc(18px + env(safe-area-inset-left));top:calc(18px + env(safe-area-inset-top));max-width:min(350px,46vw);display:grid;gap:10px;justify-items:start}
#auftrag{padding:12px 18px 12px;border-radius:18px;background:var(--glas);border:1px solid var(--rand)}
#auftrag b{display:block;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--gold);font-weight:600}#auftrag>span{display:block;margin-top:2px}
#fort{display:flex;gap:16px;margin-top:9px;font-size:14px;font-weight:600;color:#f3e3c6}#fort span{display:flex;align-items:center;gap:5px;white-space:nowrap}#fort svg{width:18px;height:18px;color:var(--gold)}
#labor{display:flex;align-items:center;gap:9px;padding:11px 20px 11px 15px;border-radius:30px;font-weight:650}#labor[hidden]{display:none}#labor svg{width:23px;height:23px;color:var(--gold)}#labor:active{transform:scale(.96)}
#labor.neu{background:linear-gradient(180deg,#ffe0a8,#efab5e);color:#38210a;border-color:rgba(255,246,228,.8);animation:lockt 2.6s ease-in-out infinite}#labor.neu svg{color:#7a4310}@keyframes lockt{50%{box-shadow:0 0 0 9px rgba(255,200,120,.20)}}
#leiste{position:absolute;right:calc(18px + env(safe-area-inset-right));top:calc(18px + env(safe-area-inset-top));display:flex;gap:10px}
.rund{width:56px;height:56px;border-radius:50%;display:grid;place-items:center;padding:0}.rund[hidden]{display:none}.rund svg{width:27px;height:27px}.rund:active,#tat:active{transform:scale(.94)}
#pad{position:absolute;left:calc(26px + env(safe-area-inset-left));bottom:calc(26px + env(safe-area-inset-bottom));width:150px;height:150px;border-radius:50%;background:radial-gradient(circle,rgba(255,240,215,.10) 0 55%,rgba(255,240,215,.20) 100%);border:1.5px solid rgba(255,238,212,.35);touch-action:none}
#knauf{position:absolute;left:50%;top:50%;width:64px;height:64px;margin:-32px;border-radius:50%;background:radial-gradient(circle at 38% 32%,#fff6e4,#e9c48c);box-shadow:0 3px 12px rgba(0,0,0,.35)}
#tat{position:absolute;right:calc(28px + env(safe-area-inset-right));bottom:calc(30px + env(safe-area-inset-bottom));width:116px;height:116px;border-radius:50%;background:radial-gradient(circle at 40% 30%,#ffe3b0,#eda85a);color:#38210a;border:2px solid rgba(255,246,228,.8);font-weight:700;font-size:17px;line-height:1.15;transition:opacity .25s,transform .15s;box-shadow:0 6px 22px rgba(0,0,0,.35)}#tat[hidden]{display:block;opacity:0;pointer-events:none!important}
#zeichen{position:absolute;left:0;top:0;transform:translate(-50%,-100%);padding:6px 12px 2px;border:0;background:none;text-align:center;will-change:transform;font-weight:600;font-size:14px;text-shadow:0 1px 5px rgba(0,0,0,.75);color:var(--gold)}#zeichen svg{display:block;margin:0 auto 1px;width:34px;height:34px;filter:drop-shadow(0 0 9px rgba(255,190,90,.9))}
#name{position:absolute;left:0;top:0;padding:4px 10px;cursor:pointer;text-align:center;white-space:nowrap;text-shadow:0 1px 6px rgba(0,0,0,.85);transition:opacity .25s;opacity:0}#name b{display:block;font-weight:650}#name span{font-size:13px;opacity:.85}
.marke{position:absolute;left:0;top:0;width:34px;height:34px;padding:0;border:2px solid #fff3dc;border-radius:50% 50% 50% 8px;background:linear-gradient(180deg,#ffd98f,#ee9f4a);color:#3a1d04;font:800 20px/1 system-ui,sans-serif;box-shadow:0 3px 12px rgba(0,0,0,.4);will-change:transform}
#rede{position:fixed;z-index:20;left:50%;bottom:calc(24px + env(safe-area-inset-bottom));transform:translate(-50%,16px);width:min(760px,calc(100vw - 32px));padding:18px 24px 18px;border-radius:20px;background:rgba(12,18,26,.86);border:1px solid var(--rand);opacity:0;pointer-events:none;transition:opacity .25s,transform .25s;box-shadow:0 18px 60px rgba(0,0,0,.45)}
#rede.an{opacity:1;transform:translate(-50%,0);pointer-events:auto}#rede header b{color:var(--gold);font-size:19px}#rede header span{margin-left:10px;font-size:14px;color:#cdbfaa}
#rede p{margin:8px 0 0;font-size:20px;line-height:1.42;min-height:2.84em}#rede .weiter{margin-top:8px;text-align:right;color:var(--gold);font-weight:600}
#ort{position:fixed;inset:auto 0 17%;z-index:15;text-align:center;pointer-events:none;opacity:0;transition:opacity 1.4s;text-shadow:0 2px 22px rgba(0,0,0,.65)}#ort.an{opacity:1}#ort h1{margin:0;font-size:clamp(36px,7.4vw,80px);text-indent:.22em;text-shadow:0 0 6px rgba(255,150,110,.85),0 0 26px rgba(255,84,44,.7)}#ort h2{margin:.35em 0 0;font-size:clamp(13px,1.9vw,19px);letter-spacing:.34em;text-indent:.34em;color:var(--gold)}
#tippen{position:fixed;z-index:15;right:26px;bottom:24px;opacity:0;transition:opacity .8s;font-size:15px;text-shadow:0 1px 6px #000;pointer-events:none}#tippen.an{opacity:.85}
#blende{position:fixed;inset:0;z-index:30;background:#0b0e13;opacity:0;pointer-events:none;transition:opacity .38s}
#tafel{position:fixed;inset:0;z-index:40;display:none;place-items:center;background:rgba(6,9,13,.55);padding:20px}#tafel.an{display:grid}#tafel>div{position:relative;width:min(560px,100%);max-height:min(88vh,88dvh);overflow:auto;overscroll-behavior:contain;touch-action:pan-y;padding:26px 28px;border-radius:24px;background:#131c26;border:1px solid var(--rand);text-align:center}#tafel.seite{place-items:center end;background:linear-gradient(90deg,transparent 40%,rgba(6,9,13,.5))}#tafel.seite>div{width:min(470px,46vw)}@media(orientation:portrait){#tafel.seite{place-items:end center;background:linear-gradient(180deg,transparent 40%,rgba(6,9,13,.5))}#tafel.seite>div{width:100%;max-height:54dvh}}#tafel h2{margin:0 0 6px;color:#ffeed4;font-size:26px;letter-spacing:.14em}
#tafel>div.gross{width:min(860px,100%);text-align:left}#tafel>div.gross h2{text-align:left;padding-right:60px}#tafel .x{position:sticky;top:0;float:right;z-index:2;width:46px;height:46px;margin:-8px -10px 0 0;padding:0;border-radius:50%;background:#22303d;display:grid;place-items:center}#tafel .x svg{width:22px;height:22px}
#tafel p{margin:.5em 0;line-height:1.5}#tafel .leise{color:#d8c9b0}
#tafel .reihe{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:16px 0}#tafel button{padding:14px;border-radius:14px;font-weight:600;background:rgba(255,240,214,.08)}#tafel button small{display:block;font-weight:400;opacity:.75}#tafel button.an{background:var(--gold);color:#2b1a08}#tafel button.voll{width:100%;background:var(--gold);color:#2b1a08}#tafel div+button.voll{margin-top:14px}
#tafel ol{list-style:none;margin:18px 0;padding:0;display:grid;gap:10px;text-align:left}#tafel li{display:flex;gap:14px;align-items:center;padding:11px 14px;border-radius:14px;background:rgba(255,240,214,.07)}#tafel li i{flex:none;width:38px;height:38px;border-radius:50%;background:var(--gold);color:#3a2308;display:grid;place-items:center}#tafel li svg{width:21px;height:21px}#tafel li b{display:block;color:var(--gold)}#tafel li.zu{opacity:.55}#tafel li.zu i{background:none;border:1.5px solid rgba(255,213,150,.45);color:var(--gold)}#tafel li small{display:block;color:#d8c9b0;line-height:1.4}
.vz{flex:none;width:40px;height:40px;border-radius:50%;background:radial-gradient(circle at 40% 30%,#fffaf0,#e9dcc2);display:grid;place-items:center}.vz svg{width:26px;height:26px}#tafel li i.vz{background:radial-gradient(circle at 40% 30%,#fffaf0,#e9dcc2);border:0}#tafel li i.vz svg{width:26px;height:26px}
#tafel h3{margin:22px 0 8px;font-size:16px;letter-spacing:.04em;color:#ffeed4;display:flex;justify-content:space-between;gap:12px}#tafel h3 span{color:var(--gold);white-space:nowrap}#tafel .zeiten{grid-template-columns:repeat(4,minmax(0,1fr))}#tafel .zeiten button{padding:12px 4px}#tafel .zeiten small{font-size:12px;margin-top:3px}#tafel .zwei{margin:10px 0;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr))}
#tafel .qr{width:min(330px,74vw);margin:14px auto;padding:10px;border-radius:14px;background:#fff}#tafel .qr svg{display:block;width:100%;height:auto}
#tafel input{width:100%;margin:6px 0 14px;padding:13px 16px;border-radius:12px;border:1px solid var(--rand);background:#0b1118;color:#fff7ea;font:inherit;-webkit-user-select:text;user-select:text;touch-action:auto}
.voll{padding:14px 20px;border-radius:14px;border-color:transparent;font-weight:650;background:var(--gold);color:#2b1a08}
#meldung{position:fixed;z-index:25;left:50%;top:calc(20px + env(safe-area-inset-top));transform:translate(-50%,-14px);max-width:min(560px,88vw);display:flex;align-items:center;gap:12px;padding:13px 22px;border-radius:26px;background:rgba(12,18,26,.9);border:1px solid var(--gold);opacity:0;pointer-events:none;transition:.4s}#meldung.an{opacity:1;transform:translate(-50%,0)}#meldung svg{flex:none;width:26px;height:26px;color:var(--gold)}
#mess{position:absolute;left:50%;top:calc(8px + env(safe-area-inset-top));transform:translateX(-50%);font:600 12px ui-monospace,Menlo,monospace;color:#ffe9c8;text-shadow:0 1px 3px #000;opacity:.8}
#tech{position:fixed;z-index:60;left:50%;bottom:calc(6px + env(safe-area-inset-bottom));transform:translateX(-50%);max-width:64vw;padding:6px 12px;border-radius:10px;background:rgba(11,16,22,.82);color:#ffd9b0;font:500 11px/1.35 ui-monospace,Menlo,monospace;overflow-wrap:anywhere}
.kern #hud{opacity:0!important}.kern #hud *{pointer-events:none!important}#hud.still #pad,#hud.still #tat,#hud.still #links,#hud.still #leiste,#hud.still .marke,#hud.still #name,#hud.still #zeichen{opacity:0!important;pointer-events:none!important}
.marke.fund{width:15px;height:15px;border-radius:50%;border:0;background:radial-gradient(circle at 40% 35%,#fff6d8,#ffc24e 55%,rgba(255,170,50,0) 72%);box-shadow:0 0 16px 5px rgba(255,190,80,.5)}.marke.mon{width:30px;height:30px;border-radius:50%;background:linear-gradient(180deg,#bfe6ff,#5aa6dc);color:#0d2a44}.marke.mon svg{width:18px;height:18px}
#lampen{display:flex;gap:9px;margin-top:9px}#lampen i{width:22px;height:22px;color:rgba(255,226,184,.32)}#lampen i svg{width:22px;height:22px;display:block}#lampen i.an{color:#ffb7a0;filter:drop-shadow(0 0 7px rgba(255,96,54,.95))}
#tafel ul.funde{list-style:none;margin:12px 0;padding:0;display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr))}#tafel ul.funde li{padding:9px 13px}#tafel .antworten{display:grid;gap:10px;margin-top:16px}#tafel .antworten button{text-align:left}
.foto #links,.foto #pad,.foto #tat,.foto #zeichen,.foto #name,.foto #mess,.foto .marke,.foto #leiste button:not(#foto){display:none!important}
@media(max-width:700px),(max-height:520px){#pad{width:118px;height:118px;left:14px;bottom:14px}#knauf{width:50px;height:50px;margin:-25px}#tat{width:88px;height:88px;right:14px;bottom:16px;font-size:14px}.rund{width:46px;height:46px}#links{left:calc(10px + env(safe-area-inset-left));top:calc(10px + env(safe-area-inset-top));max-width:min(300px,calc(100vw - 182px));gap:8px}#auftrag{font-size:14px;line-height:1.35;padding:9px 13px;border-radius:15px}#auftrag b{font-size:11px}#fort{gap:11px;font-size:13px;margin-top:6px}#fort svg{width:15px;height:15px}#labor{padding:9px 15px 9px 11px;font-size:15px}#leiste{right:calc(10px + env(safe-area-inset-right));top:calc(10px + env(safe-area-inset-top));gap:7px}#rede{padding:13px 16px;bottom:calc(12px + env(safe-area-inset-bottom))}#rede p{font-size:16.5px}#tafel{padding:10px}#tafel>div{padding:18px 17px;border-radius:20px}#tafel h2{font-size:21px;letter-spacing:.09em}#tafel h3{margin:14px 0 6px}#tafel .reihe{gap:8px;margin:10px 0}#tafel button{padding:11px 10px}}
@media(max-width:520px) and (orientation:portrait){#links{max-width:none}#auftrag{max-width:min(310px,calc(100vw - 20px))}#labor{order:-1;height:46px;padding:0 13px 0 9px;font-size:14px;gap:6px}#links:has(#labor[hidden]) #auftrag{margin-top:54px}}   /* Handy hochkant: Labor-Knopf neben die runden Knoepfe, Auftrag darunter */
@media(max-width:385px){.rund{width:42px;height:42px}#leiste{gap:4px}}
@media(max-height:430px){#rede p{min-height:0}}
@media(prefers-reduced-motion:reduce){*{transition-duration:.01s!important}}
`;
const I={ // eigene Strichzeichen
 stern:'<path d="M12 1.5 14.8 9.2 22.5 12l-7.7 2.8L12 22.5l-2.8-7.7L1.5 12l7.7-2.8Z" fill="currentColor"/>',
 mittag:'<circle cx="12" cy="12" r="4.6"/><path d="M12 1.8v2.6M12 19.6v2.6M1.8 12h2.6M19.6 12h2.6M4.8 4.8l1.9 1.9M17.3 17.3l1.9 1.9M4.8 19.2l1.9-1.9M17.3 6.7l1.9-1.9"/>',
 abend:'<path d="M2 17.5h20M5.5 21h13M6.6 17.5a5.4 5.4 0 0 1 10.8 0M12 5v3.2M4.6 9.6l2 1.9M19.4 9.6l-2 1.9"/>',
 abendrot:'<path d="M2 15h20M4.5 18.5h15M8 22h8M7.4 15a4.6 4.6 0 0 1 9.2 0M12 2.5v5M9.6 5.4 12 7.8l2.4-2.4"/>',
 nacht:'<path d="M20.2 14.6A8.8 8.8 0 0 1 9.4 3.8a8.8 8.8 0 1 0 10.8 10.8Z"/>',
 foto:'<path d="M3 7.6h4l1.7-2.6h6.6L17 7.6h4v11.6H3Z"/><circle cx="12" cy="13" r="3.7"/>',
 zurueck:'<path d="M14.5 5 7.5 12l7 7"/>',
 zu:'<path d="M5 5l14 14M19 5 5 19"/>',regler:'<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/>',
 lampe:'<path d="M9 18.2h6M9.8 21h4.4M8.2 15.6A6.6 6.6 0 1 1 15.8 15.6c-.6.5-.9 1.2-.9 2H9.1c0-.8-.3-1.5-.9-2Z"/>',kamera:'<path d="M3 7.6h4l1.7-2.6h6.6L17 7.6h4v11.6H3Z"/><circle cx="12" cy="13" r="3.7"/>',fund:'<path d="M12 2.8 14.7 8.6 21 9.4l-4.6 4.3 1.2 6.3L12 16.9 6.4 20l1.2-6.3L3 9.4l6.3-.8Z"/>',
 kolben:'<path d="M9 2.6h6M10 2.6v6.1L4.7 18.1a2.2 2.2 0 0 0 1.9 3.3h10.8a2.2 2.2 0 0 0 1.9-3.3L14 8.7V2.6M7.3 14.4h9.4"/>',
 auftrag:'<path d="M9 2.6h6M10 2.6v6.1L4.7 18.1a2.2 2.2 0 0 0 1.9 3.3h10.8a2.2 2.2 0 0 0 1.9-3.3L14 8.7V2.6M7.3 14.4h9.4"/>',
 mon:'<g fill="currentColor" stroke="none"><path d="M12 11.6c3 0 5.6 3 5.6 5.7 0 2-1.4 3-3 3-1 0-1.7-.5-2.6-.5s-1.6.5-2.6.5c-1.6 0-3-1-3-3 0-2.7 2.6-5.7 5.6-5.7Z"/><circle cx="4.9" cy="11.2" r="2.1"/><circle cx="9.1" cy="6.5" r="2.2"/><circle cx="14.9" cy="6.5" r="2.2"/><circle cx="19.1" cy="11.2" r="2.1"/></g>',
 beutel:'<path d="M8.2 7.6h7.6M9 7.6 7.6 3.5c1.5.9 2.9.4 4.4-.4 1.5.8 2.9 1.3 4.4.4L15 7.6c3.2 2.3 4.9 5.5 4.9 8.5 0 3.3-2.4 5.2-7.9 5.2s-7.9-1.9-7.9-5.2c0-3 1.7-6.2 4.9-8.5"/>',
 buch:'<path d="M12 6.2C10 4.7 7 4.2 3.2 4.4v14.2c3.8-.2 6.8.3 8.8 1.8 2-1.5 5-2 8.8-1.8V4.4C17 4.2 14 4.7 12 6.2ZM12 6.2v14.2"/>',
 ton:'<path d="M3.5 9.5v5h3.6l4.7 4v-13l-4.7 4ZM15.2 9.2a4 4 0 0 1 0 5.6M17.8 6.6a7.6 7.6 0 0 1 0 10.8"/>',stumm:'<path d="M3.5 9.5v5h3.6l4.7 4v-13l-4.7 4ZM15.6 9.6l5 5M20.6 9.6l-5 5"/>',
 menue:'<path d="M4 7h16M4 12h16M4 17h16"/>',leute:'<circle cx="12" cy="7.6" r="3.9"/><path d="M4.4 20.6c.5-4.4 3.6-6.7 7.6-6.7s7.1 2.3 7.6 6.7"/>',
 hilfe:'<circle cx="12" cy="12" r="9.6"/><path d="M9 9.3a3 3 0 1 1 4.4 2.7c-1 .5-1.4 1.1-1.4 2.2M12 17.3v.1"/>',neu:'<path d="M19.4 12a7.4 7.4 0 1 1-2.2-5.3M19.6 3.4v4h-4"/>',haken:'<path d="M4.5 12.5l5 5L19.5 7"/>',
 laufen:'<circle cx="12" cy="12" r="9.5"/><circle cx="12" cy="12" r="3.2" fill="currentColor"/><path d="M12 4.7v1.5M12 17.8v1.5M4.7 12h1.5M17.8 12h1.5"/>',schauen:'<path d="M2.5 12c2.7-4.3 6-6.4 9.5-6.4s6.8 2.1 9.5 6.4c-2.7 4.3-6 6.4-9.5 6.4S5.2 16.3 2.5 12Z"/><circle cx="12" cy="12" r="2.9"/>',qr:'<path d="M4 4h6v6H4ZM14 4h6v6h-6ZM4 14h6v6H4ZM14 14h2.5v2.5M20 14v6h-6"/>',
 atom:'<circle cx="12" cy="12" r="1.9" fill="currentColor"/><ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(120 12 12)"/>',
 siede:'<path d="M12 2.5c.6 4-4.8 6-4.8 11a4.8 4.8 0 0 0 9.6 0c0-2.2-1.2-3.4-1.7-5-.8 1-1.2 1.6-2 2 .3-3-.2-5.6-1.1-8Z" fill="currentColor"/>',
};
export const zeichen=(n,s='')=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" ${s}>${I[n]}</svg>`;
export const O={};const el=(t,id,html='',wo=document.body)=>{const e=document.createElement(t);if(id)e.id=id;e.innerHTML=html;wo.append(e);return e};
export function oberflaeche(){
 const s=document.createElement('style');s.textContent=css;document.head.append(s);
 O.lade=el('div','lade',`<h1 class="titelschrift">Neonstadt</h1><h2>Bring Ordnung in die Elemente</h2><div class="bahn"><i></i></div><p></p><small></small>`);O.balken=O.lade.querySelector('i');O.lade.querySelector('p').textContent=TIPPS[Math.random()*TIPPS.length|0];
 O.blende=el('div','blende');O.hud=el('div','hud');
 const li=el('div','links','',O.hud);O.auftrag=el('div','auftrag','<b></b><span></span><div id="lampen" role="img"></div><div id="fort"></div>',li);O.labor=el('button','labor',zeichen('kolben')+'<span>Elementlabor</span>',li);O.labor.hidden=true;
 O.mess=el('div','mess','',O.hud);O.mess.hidden=true;
 O.leiste=el('div','leiste','',O.hud);const kn=(id,z,n)=>{const b=el('button',id,zeichen(z),O.leiste);b.className='rund';b.setAttribute('aria-label',n);b.title=n;return b};O.buch=kn('buch','buch','Team, Elementkartei und Aufträge');O.funde=kn('funde','fund','Alltagsfunde');O.ton=kn('ton','ton','Ton');O.menue=kn('menue','menue','Menü');O.foto=kn('foto','zu','Foto-Modus beenden');O.foto.hidden=true;
 O.name=el('div','name','',O.hud);O.zeichen=el('button','zeichen',zeichen('stern')+'<span></span>',O.hud);O.zeichen.setAttribute('aria-label','Zum Ziel laufen');O.pad=el('div','pad','<div id="knauf"></div>',O.hud);O.knauf=O.pad.firstChild;O.tat=el('button','tat','',O.hud);O.tat.hidden=true;
 O.rede=el('div','rede','<header><b></b></header><p></p><div class="weiter">Weiter ▸</div>');O.ort=el('div','ort','<h1 class="titelschrift">Neonstadt</h1><h2></h2>');O.tippen=el('div','tippen','Tippen zum Überspringen');O.tafel=el('div','tafel');O.meldung=el('div','meldung');O.tech=el('div','tech');O.tech.hidden=true;O.tech.onclick=()=>{O.tech.hidden=true};
 document.addEventListener('contextmenu',e=>e.preventDefault());document.addEventListener('gesturestart',e=>e.preventDefault());document.addEventListener('dblclick',e=>e.preventDefault());
}
export const ladeStand=v=>{O.balken.style.width=Math.round(v*100)+'%'};
export const ladeText=t=>{O.lade.querySelector('small').textContent=t};
export function ladeWeg(){O.lade.style.opacity=0;setTimeout(()=>O.lade.remove(),1300)}
export function hinweis(ueber,text,klein=''){if(!O.lade.isConnected)document.body.append(O.lade);O.lade.style.opacity=1;O.lade.querySelector('h2').textContent=ueber;O.lade.querySelector('.bahn').style.display='none';O.lade.querySelector('p').textContent=text;const s=O.lade.querySelector('small');s.textContent=klein;if(!O.lade.querySelector('a'))s.insertAdjacentHTML('afterend','<a href="../welt.html?w=6">Zum normalen Neonstadt</a>')}
export const auftrag=(k,t)=>{O.auftrag.querySelector('b').textContent=k;O.auftrag.querySelector('span').textContent=t};
export function ort(unter,ms=5200){O.ort.querySelector('h2').textContent=unter;O.ort.classList.add('an');clearTimeout(ort.t);ort.t=setTimeout(()=>O.ort.classList.remove('an'),ms)}
export const warte=ms=>new Promise(r=>setTimeout(r,ms));
export async function blende(f){O.blende.style.opacity=1;await warte(400);try{await f()}finally{O.blende.style.opacity=0}}
// ---------- Fenster ----------
export function tafel(html,o={}){O.tafel.classList.toggle('seite',!!o.seite);O.tafel.innerHTML=`<div role="dialog" aria-modal="true" class="${o.gross?'gross':''}">${o.zu?`<button class="x" aria-label="Schließen">${zeichen('zu')}</button>`:''}${html}</div>`;O.tafel.classList.add('an');O.zuMachen=tafelZu;const x=O.tafel.querySelector('.x');if(x)x.onclick=()=>O.schliessen();return O.tafel}
export const tafelZu=()=>{O.tafel.classList.remove('an');O.zuMachen=null};
const an=k=>!!O[k]?.classList.contains('an');
O.fremd=()=>an('tafel')||document.body.classList.contains('kern');                                            // etwas liegt ueber der Welt: Ziehen dreht dann nicht die Kamera
O.offen=()=>an('rede')||O.fremd();
O.schliessen=()=>{if(O.zuMachen)O.zuMachen();else if(an('tafel'))tafelZu();else redeWeiter()};
O.marke=()=>{const b=el('button','','',O.hud);b.className='marke';return b};
const MARKEN={auf:['!','Hier geht es weiter',''],fund:['','Alltagsfund','fund'],mon:['mon','Stoffmon','mon']};
O.markeArt=(b,a)=>{const [z,n,k]=MARKEN[a];b.className='marke '+k;b.innerHTML=I[z]?zeichen(z):z;b.setAttribute('aria-label',n)};
export function melden(t,z='haken'){O.meldung.innerHTML=zeichen(I[z]?z:'haken')+'<span></span>';O.meldung.lastChild.textContent=t;O.meldung.classList.add('an');clearTimeout(melden.t);melden.t=setTimeout(()=>O.meldung.classList.remove('an'),4200)}
export function fortschrittZeigen(l,n){O.auftrag.querySelector('#fort').innerHTML=l.map(([z,w,t])=>`<span aria-label="${t}: ${w}" title="${t}">${zeichen(z)}${w}</span>`).join('');const e=O.auftrag.querySelector('#lampen');e.innerHTML=[1,2,3,4,5].map(i=>`<i class="${n>=i?'an':''}">${zeichen('atom')}</i>`).join('');e.setAttribute('aria-label',n+' von 5 Kapiteln geschafft')}
// ---------- Kurze Szene mit Erzaehler: Saetze nacheinander, weiter durch Antippen oder Taste ----------
let weiter=null;export const redeWeiter=()=>weiter&&weiter();
export async function rede(name,saetze){
 const r=O.rede,p=r.querySelector('p'),vorher=O.hud.classList.contains('an');r.querySelector('header b').textContent=name;r.classList.add('an');O.hud.classList.remove('an');
 try{for(const t of saetze){p.textContent=t;await new Promise(o=>{const t0=performance.now();weiter=()=>{if(performance.now()-t0<220)return;weiter=null;r.onclick=null;o()};r.onclick=weiter})}}
 finally{r.classList.remove('an');O.hud.classList.toggle('an',vorher)}
}
