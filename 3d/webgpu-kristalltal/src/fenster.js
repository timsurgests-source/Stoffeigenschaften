// Aussehen der Fenster aus dem 2D-Spiel (Gespraeche, Aufgaben, Menue): dunkles Glas und warmes Gold wie im neuen Salzhafen.
// Nur Gestaltung: Texte, Aufgaben und Ablauf bleiben, wie sie im 2D-Spiel sind. Wird von ablauf.js in den Rahmen des Kerns gesetzt.
export const FENSTER=`
:root{--gold:#ffd596;--dunkel:#2b1a08;--rand:rgba(255,232,196,.22);--feld:rgba(255,240,214,.075);--feld2:rgba(255,240,214,.13);
 --night:#0b1016;--ink:#fff3df;--ink-2:#eadcc6;--muted:#c9b99f;--panel:#141c26;--panel-2:rgba(255,240,214,.075);--line:rgba(255,232,196,.2);
 --accent:#ffd596;--accent-2:#ffd596;--sun:#ffd596;--sun-2:rgba(255,213,150,.2);--ok:#a6dc8c;--ok-bg:rgba(110,180,90,.24);--bad:#ffab8c;--bad-bg:rgba(205,84,52,.28);--info-bg:rgba(255,213,150,.10);
 --f-display:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;--f-body:-apple-system,"SF Pro Text",system-ui,"Segoe UI",sans-serif;color-scheme:light}   /* gleich wie die Seite, sonst malt der Browser den Rahmen undurchsichtig */
body{color:var(--ink);font-weight:500}
:focus-visible{outline-color:var(--gold)}
/* Gespraech unten */
.dialog,body.touch .dialog{left:50%;bottom:calc(24px + env(safe-area-inset-bottom,0px));width:min(760px,calc(100% - 32px));min-height:0;padding:18px 24px 14px;border:1px solid var(--rand);border-radius:20px;background:rgba(12,18,26,.88);box-shadow:0 18px 60px rgba(0,0,0,.45);font-size:20px;font-weight:500;line-height:1.42;animation:auf .22s ease-out}
.dialog .who{position:static;display:block;margin:0 0 6px;padding:0;border:0;background:none;color:var(--gold);font:650 19px/1.3 var(--f-body)}
.dialog p{max-width:none;min-height:2.84em}
.dialog .more,.dialog .more[hidden]{position:static;display:block!important;margin-top:4px;text-align:right;font-size:0;color:var(--gold);animation:none}.dialog .more::after{content:"Weiter ▸";font-size:16px;font-weight:600}.dialog .more[hidden]{visibility:hidden}
@keyframes auf{from{opacity:0;transform:translate(-50%,16px)}}
/* Fenster */
.screen,#screen:has(.wname){background:rgba(6,9,13,.42);padding:calc(16px + env(safe-area-inset-top,0px)) 18px calc(16px + env(safe-area-inset-bottom,0px));animation:sicht .25s ease-out}
.screen.solid{background:radial-gradient(120% 90% at 50% 105%,#6d3f24 0,#2a2430 42%,#0b1016 80%)}
@keyframes sicht{from{opacity:0}}
.win{width:min(960px,100%);border:1px solid var(--rand);border-radius:24px;background:rgba(17,24,33,.95);box-shadow:0 24px 80px rgba(0,0,0,.5);scrollbar-width:thin;scrollbar-color:rgba(255,213,150,.35) transparent}
.win.narrow{width:min(620px,100%)}
.win-head{padding:16px 14px 12px 26px;background:linear-gradient(100deg,#5d2417 0,#3a1f1c 30%,#1a2029 72%)!important;border-bottom:1px solid rgba(255,190,130,.22);color:#ffeed4}
.win-head h2{font-size:23px;font-weight:400;letter-spacing:.13em;text-transform:uppercase;line-height:1.2}
.win-head .wname{margin-left:12px;font:500 14px var(--f-body);letter-spacing:.02em;text-transform:none;color:var(--muted);opacity:1;white-space:nowrap}
.win-head .x,#win-tts{width:44px;height:44px;border:1px solid var(--rand);border-radius:50%;background:#22303d;color:var(--ink);font-size:17px;font-weight:600;display:grid;place-items:center;flex:none}
.win-body{padding:18px 26px 26px;gap:15px}
h3{font-size:18px;font-weight:650;color:#ffeed4}
.lead{max-width:none;line-height:1.5}
.note{color:var(--muted)}
b,strong{font-weight:680}
/* Knoepfe */
.gbtn,.gbtn.blue,.gbtn.green{min-height:48px;padding:10px 22px;border:1px solid transparent;border-radius:14px;background:var(--gold);color:var(--dunkel);font-weight:650;box-shadow:none;line-height:1.25;transition:transform .1s,filter .15s}
.gbtn:active:not(:disabled){transform:scale(.97);box-shadow:none}
.gbtn.white,.gbtn.green+.gbtn.blue,.row>.gbtn.big.blue:not(:only-child){background:var(--feld2);color:var(--ink);border-color:var(--rand)}
.gbtn.big{min-height:54px;font-size:18px;padding-inline:24px}.gbtn.sm{min-height:42px;padding:7px 16px;font-size:15px}.gbtn:disabled{opacity:.42}
.linkish{color:var(--gold)}
.tabs{gap:7px}.tab{min-height:42px;padding:6px 16px;border:1px solid var(--rand);border-radius:21px;background:var(--feld);font-weight:600}.tab[aria-selected="true"]{background:var(--gold);color:var(--dunkel);border-color:transparent}
/* Meldungen */
.msg{padding:12px 16px 12px 48px;border:1px solid transparent;border-radius:14px;background:var(--feld2);font-size:16.5px}.msg::before{left:14px;top:12px;background:var(--gold);color:var(--dunkel);font-weight:750}
.msg.ok{border-color:rgba(166,220,140,.35)}.msg.ok::before{color:#10240a}.msg.bad{border-color:rgba(255,171,140,.35)}.msg.bad::before{color:#3a1206}
.evline{border:1px solid rgba(255,213,150,.4);border-radius:14px;background:rgba(255,213,150,.14);font-weight:600}
/* Auswahl und Eingaben */
.ask{padding:0;border:0;border-radius:0;background:none;gap:13px}
.opts{gap:9px}.opt{min-height:50px;padding:12px 18px;border:1px solid var(--rand);border-radius:14px;background:var(--feld);font-weight:550;box-shadow:none;line-height:1.3;transition:background .15s}
.opt:hover:not(:disabled){background:var(--feld2)}.opt.sel,.opt[aria-pressed="true"],.opt.sel:hover:not(:disabled){background:var(--gold);color:var(--dunkel);border-color:transparent}
.opt.right{background:rgba(110,180,90,.38);border-color:#b5e08f}.opt.wrong{background:rgba(200,80,50,.35);border-color:#f0906e}
.qq,.bq .qq{font-size:18px;font-weight:620;margin:0}
.sbtn,.st-btn,.toggle,.dmon,.amp,.mp-list li{border:1px solid var(--rand);border-radius:14px;background:var(--feld);font-weight:600;box-shadow:none}
.sbtn{min-height:62px;padding:8px 14px 8px 9px;gap:11px;font-size:15.5px}.sbtn small{margin-top:2px;font-weight:500;color:var(--muted)}
.sbtn[aria-pressed="true"],.st-btn[aria-pressed="true"],.toggle[aria-pressed="true"],button.dmon[aria-pressed="true"]{background:var(--gold);color:var(--dunkel);border-color:transparent}.sbtn[aria-pressed="true"] small,button.dmon[aria-pressed="true"] small{color:#5c421f}
.sbtn.locked,.amp.locked{background:none;border-style:dashed}.sbtn.probe{border-color:var(--gold);box-shadow:none}
.sbtn svg:not(.thumb){background:radial-gradient(circle at 40% 30%,#fffaf0,#e9dcc2);border-radius:50%;padding:4px;box-sizing:content-box}
.sbtn:has(.thumb){flex-direction:column;align-items:stretch;gap:9px;padding:9px 9px 12px}.sbtn:has(.thumb)>span{padding:0 5px;hyphens:manual;-webkit-hyphens:manual}.sbtn svg.thumb{width:100%;height:auto;aspect-ratio:640/315;border:0;border-radius:9px}.stoffs:has(.thumb){grid-template-columns:repeat(auto-fill,minmax(168px,1fr))}
.stoffs{gap:10px}
.field{color:var(--ink-2);font-weight:600}.field input,.inp,.num-in{border:1px solid var(--rand);border-radius:12px;background:#0b1118;color:var(--ink);font-weight:600}
.code-out,.codes-in,.savecode{border:1px solid var(--rand);border-radius:12px;background:#0b1118;color:var(--ink)}
.slot,.slot.on{border:1px solid var(--rand);border-radius:12px;background:var(--feld2);font-weight:600}.slot.blank{border:1.5px dashed rgba(255,213,150,.6);background:var(--sun-2)}
.card3{border:1px solid var(--rand);border-radius:16px;background:var(--feld2);font-weight:620}.card3.okc{border-color:#b5e08f}.card3.badc{border-color:#f0906e}
.an-pad{border:2px dashed rgba(255,213,150,.5);background:var(--feld)}.bar{border:1px solid var(--rand);background:rgba(0,0,0,.35);height:20px}.bar>i{background:var(--gold)}.bar.out>i{background:#8fcf74}
.plus,.arr{color:var(--gold)}
/* Bilder und Zeichnungen haben dunkle Umrisse: sie liegen auf hellem Grund */
.stage{border:0;border-radius:18px;background:#f3eadb}.stage svg{max-height:46vh}
.apic{padding:5px 8px;border-radius:12px;background:#f6efe2;box-sizing:content-box}.opt .apic{height:44px}
.aleg{color:var(--ink-2)}.aleg i{border-color:#1d2340}
.mon{background:radial-gradient(circle at 42% 34%,#fffaf0,#ecdcbc);border-radius:50%;padding:7%}.title-mons .mon,.scene .mon,.bfield .mon{background:none;padding:0}
.win-body>svg,.win-body p>svg,.qrbox .qr,.qrcard{background:#f6efe2;border-radius:14px}
/* Tabellen und Listen */
.tbl-wrap{border:1px solid var(--rand);border-radius:16px;background:var(--feld)}
table.dex,table.res{font-size:15px}table.dex th,table.dex td,table.res th,table.res td{padding:9px 13px;border-bottom:1px solid rgba(255,232,196,.12)}
table.dex th,table.res th{background:#1d2732;color:var(--gold);font-size:12px;font-weight:600;letter-spacing:.09em}table.dex td.nm{font-weight:650}
/* Drei Spalten auf schmalen Handys: nie mitten im Wort umbrechen */
table.dex.wrap th,table.dex.wrap td{word-break:normal;overflow-wrap:break-word;hyphens:manual;-webkit-hyphens:manual}@media(max-width:480px){table.dex.wrap{font-size:14px}table.dex.wrap th,table.dex.wrap td{padding:8px 4px 8px 9px}table.dex.wrap th{font-size:11.5px;letter-spacing:0;text-transform:none}details.heft{padding:12px 13px}}
.v{font-weight:600}.v.yes{color:var(--ok)}.q{background:var(--feld2)}
.quests{gap:9px}.quests li{padding:12px 15px;border-radius:14px;background:var(--feld);font-weight:500;line-height:1.4}.quests li::before{width:21px;height:21px;border:1.5px solid rgba(255,213,150,.55);border-radius:50%;background:none}.quests li.on{background:rgba(110,180,90,.16);color:#dbe9cf}.quests li.on::before{border-color:transparent;background-color:#5fa648}
.sumlist li,.data span{background:var(--feld);font-weight:600}
.badge{border:1px dashed var(--rand);background:none}.badge.on{border:1px solid rgba(255,213,150,.45);background:rgba(255,213,150,.10)}
.badge svg{background:radial-gradient(circle at 40% 30%,#fffaf0,#e9dcc2);border-radius:50%;padding:4px}
.typ,.rar{border:0;padding:2px 11px;font-weight:650;color:#fff}.rar.r-legendaer{color:#3a2500}
.pill{font-weight:650}.pill.half{color:var(--gold)}
.lvl i{width:15px;height:9px;border:1px solid var(--rand);border-radius:5px;background:rgba(255,240,214,.08)}.lvl i.on{background:var(--gold)}
.pickcard,.tcard,.tcard[class*=r-],.tcard.r-selten,.tcard.r-legendaer{border:1px solid var(--rand);border-radius:18px;background:var(--feld);box-shadow:none;animation:none}.tcard{padding:14px 16px}.tcard[class*=r-]{border-color:color-mix(in srgb,var(--rc) 65%,transparent)}
.tcard .wish{background:rgba(0,0,0,.22)}.feedbox{border:1.5px dashed rgba(255,213,150,.5);background:rgba(255,213,150,.06)}
.rp{background:var(--feld)}.rpbar i{border:1px solid var(--rand);background:rgba(255,240,214,.08)}
.kbd{border:1px solid var(--rand);background:var(--feld2);font-weight:600}.keys dt{font-weight:650}
.drop{border:1.5px dashed rgba(255,213,150,.5);background:rgba(255,213,150,.06)}
.cs,.lk-prev{border:1px solid var(--rand);background:linear-gradient(#24303d,#18212b)}.cs-info{border-width:1.5px;background:var(--feld)}.sw{border:2px solid rgba(255,240,214,.6)}.cs-slot,.inv-it{background:#22303d;border-width:2px}
.gf-map span{border:1px solid var(--rand);background:var(--feld);color:var(--ink)}.gf-map small{color:var(--muted)}.mp-ask{border:1px solid var(--gold);background:#1b2530}.mp-dot{border-color:var(--ink)}
/* Labor-Schritte und Laborheft */
ol.stp{gap:7px;margin:0}ol.stp li{padding:6px 14px;border:1px solid var(--rand);background:none;font-weight:600;color:var(--ink-2);opacity:.75}ol.stp li.ok{background:rgba(110,180,90,.26);border-color:rgba(166,220,140,.45);color:var(--ink)}ol.stp li.cur{background:var(--gold);border-color:transparent;color:var(--dunkel)}
details.heft{border:1px solid var(--rand);border-radius:16px;background:var(--feld);padding:12px 18px}details.heft summary small{color:var(--muted)}
/* Begegnung und Wettstreit */
.bubble{border:1px solid var(--rand);background:var(--feld2);font-weight:550}.bubble b{background:rgba(255,213,150,.24);color:var(--gold)}
.scene .plate,.hpcard{border:1px solid var(--rand);border-radius:14px;background:rgba(12,18,26,.86);font-weight:650}.scene{border-color:var(--rand)}.bfield{border-bottom:1px solid var(--rand)}.hpbar{border:1px solid var(--rand);background:rgba(0,0,0,.4)}
.toast{top:calc(20px + env(safe-area-inset-top,0px));width:max-content;line-height:1.35;padding:13px 22px;border:1px solid var(--gold);border-radius:26px;background:rgba(12,18,26,.92);color:var(--ink);font-weight:550;box-shadow:0 10px 40px rgba(0,0,0,.4)}
.confetti i{border:0;border-radius:2px}
.flash{background:#ffe9c4;animation:hell .62s ease-in-out forwards}@keyframes hell{0%{opacity:0}26%,52%{opacity:1}to{opacity:0}}
.bubble{background:var(--feld2)!important;color:var(--ink)!important;border-color:var(--rand)!important}
/* Labor und Begegnung: das Fenster sitzt schmal am Rand. Den Versuch sieht man auf dem Tisch (labor.js), das Stoffmon in der Welt (fang.js) statt in der Zeichnung */
body.rand .screen,body.rand #screen:has(.wname){display:block;padding:0;background:none;animation:none}body.rand .win{width:100%;height:100%;max-height:none;border-radius:inherit;background:rgba(12,18,26,.88);box-shadow:none}
body.ofen .win-body>svg{display:none!important}   /* der Ofen steht nebenan in 3D (modellofen.js) */
body.rand .win-body>.stage{display:none}body.rand .win-body{padding:14px 18px 20px 20px;gap:12px}body.rand .win-head{padding:11px 10px 10px 20px}body.rand .win-head h2{font-size:19px;letter-spacing:.10em}body.rand .stoffs{grid-template-columns:repeat(auto-fill,minmax(142px,1fr))}body.rand .win th{font-size:10.5px;letter-spacing:0;white-space:nowrap}body.rand .win td{overflow-wrap:normal;word-break:normal;hyphens:auto}
body.fang .screen{display:flex;flex-direction:column}body.fang .win{height:auto;max-height:100%}@media(orientation:portrait){body.fang .screen{justify-content:flex-end}}
body.fang .enc{display:block}body.fang .scene{display:block;min-height:0;padding:16px 18px 0;border:0;background:none}body.fang .scene>:not(.plate){display:none}
body.fang .scene .plate{position:static;flex-direction:row;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:4px 12px;padding:9px 14px;background:var(--feld2)}body.fang .encp{padding:14px 18px 20px}body.fang .bubble{position:sticky;top:56px;z-index:2;background:#262d36!important;box-shadow:0 8px 18px rgba(12,18,26,.55)}body.fang .bubble,body.fang .msg{font-size:16px;line-height:1.35}body.fang .bubble{padding:9px 13px}body.fang .encp h3{font-size:16px;margin:0}
body.fang table.dex{min-width:0!important;display:block}body.fang .dex thead{display:none}body.fang .dex tbody{display:block}body.fang .dex tr{display:block;padding:9px 14px;border-bottom:1px solid rgba(255,232,196,.12);line-height:1.4}body.fang .dex tr:last-child{border:0}body.fang .dex td{display:inline;padding:0;border:0;white-space:normal}body.fang .dex td.nm{margin-right:8px;color:var(--gold)}body.fang .dex td:nth-child(n+3)::before{content:' · ';opacity:.6}body.fang .dex td:nth-child(5)::before{content:' · Nachweis: '}body.fang .scrollbox{max-height:none;padding:0;border:0}
/* schmale Bildschirme */
@media(max-width:700px),(max-height:520px){.dialog,body.touch .dialog{padding:13px 16px 11px;bottom:calc(12px + env(safe-area-inset-bottom,0px));font-size:16.5px}.dialog .who{font-size:17px}.dialog .more::after{font-size:15px}
 .screen,#screen:has(.wname){padding:calc(8px + env(safe-area-inset-top,0px)) 8px calc(8px + env(safe-area-inset-bottom,0px))}.win{border-radius:20px;font-size:16px}.win-head{padding:11px 10px 10px 17px}.win-head h2{font-size:18px;letter-spacing:.08em}.win-head .wname{display:none}.win-head .x,#win-tts{width:40px;height:40px}.win-body{padding:14px 16px 20px;gap:13px}
 .opt{padding:10px 14px;min-height:46px}.gbtn.big{font-size:17px}.msg{font-size:15.5px}.qq,.bq .qq{font-size:16.5px}ol.stp li{padding:4px 11px;font-size:13px}.stage svg{max-height:38vh}}
@media(prefers-reduced-motion:reduce){.dialog,.screen{animation:none!important}}
`;
