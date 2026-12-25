// Aussehen der Fenster des 2D-Spiels ("Kern"): gleiche Schrift und dunkles Glas wie die 3D-Seite. Texte, Ablauf und Wertung bleiben unveraendert.
// Zeichnungen haben dunkle Umrisse, deshalb liegen sie auf hellen Karten
const HELL='linear-gradient(180deg,#fbf4e6,#eadcc3)',GOLD='linear-gradient(180deg,#ffdfa6,#ffbf6b)';
export const fensterCss=`
:root{--ink:#fff1dc;--ink-2:#e8d9c0;--muted:#cdbfaa;--panel:#111a28;--panel-2:rgba(255,236,206,.085);--line:rgba(255,226,184,.22);--accent:#ffc97d;--accent-2:#ffd596;--sun:#ffc97d;--sun-2:rgba(255,201,125,.22);--ok:#86d99a;--ok-bg:rgba(88,190,120,.17);--bad:#ff9d86;--bad-bg:rgba(240,96,70,.18);--info-bg:rgba(255,226,184,.09);
 --f-display:ui-rounded,-apple-system,"SF Pro Rounded","Segoe UI",system-ui,sans-serif;--f-body:var(--f-display)}
body{color:var(--ink);font-size:17px}
:focus-visible{outline:2px solid #ffd596;outline-offset:2px}
.screen{background:rgba(6,10,18,.5);z-index:20}.screen.solid{background:rgba(6,10,18,.6)}
#screen:has(.wname){background:rgba(6,10,18,.5)}
.win{background:rgba(15,22,34,.955);border:1px solid var(--line);border-radius:24px;box-shadow:0 24px 80px rgba(0,0,0,.5);width:min(980px,100%);scrollbar-width:thin;scrollbar-color:rgba(255,226,184,.35) transparent}body[data-neu="1"] .win{animation:auf .22s ease-out}
@keyframes auf{from{opacity:0;transform:translateY(10px)}}
.win.narrow{width:min(660px,100%)}
.win-head{background:rgba(15,22,34,.97)!important;border-bottom:1px solid var(--line);padding:14px 16px 12px 24px;color:#ffeed4;border-radius:24px 24px 0 0}
.win-head h2{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;font-weight:400;font-size:23px;letter-spacing:.05em}
.win-head .wname{display:none}
.win-head .x,#win-tts{width:46px;height:46px;border-radius:50%;border:0;background:#22303d;color:#ffeed4;font-weight:600;display:grid;place-items:center;flex:none}
.win-body{padding:18px 24px 24px;gap:15px}
h3{font-weight:700;font-size:17.5px;color:#ffeed4}
.note{color:var(--muted);font-size:15px}.lead{line-height:1.5}.qq,.bq .qq{margin:6px 0 2px;font-size:17.5px;font-weight:650;color:#ffeed4}
.gbtn{min-height:48px;padding:9px 20px;border-radius:14px;border:1px solid var(--line);background:rgba(255,240,214,.11);color:var(--ink);font-weight:650;box-shadow:none;transition:background .12s}
.gbtn:active:not(:disabled){transform:none;box-shadow:none;filter:brightness(.92)}
.gbtn.white{background:rgba(255,240,214,.11);color:var(--ink)}
.gbtn.blue,.gbtn.green{background:${GOLD};color:#2b1a08;border-color:transparent}
.gbtn.big{min-height:54px;font-size:18px;padding-inline:26px}.gbtn.sm{min-height:44px;font-size:15px;padding:6px 15px}
#so-c,#so-p{flex:1 1 220px;background:rgba(255,201,125,.18);border-color:rgba(255,213,150,.6);color:var(--ink)}
.msg{border:1px solid transparent;border-radius:14px;padding:12px 15px 12px 48px;font-size:16.5px;line-height:1.45}
.msg::before{left:13px;top:12px;background:rgba(255,226,184,.9);color:#2b1a08}
.msg.ok{border-color:rgba(134,217,154,.4)}.msg.ok::before{background:#86d99a;color:#0d2613}.msg.bad{border-color:rgba(255,157,134,.4)}.msg.bad::before{background:#ff9d86;color:#3a0f06}
.tabs{gap:8px}
.tab,.toggle{min-height:44px;padding:6px 16px;border:1px solid var(--line);border-radius:999px;background:rgba(255,240,214,.07);font-weight:600;color:var(--ink)}
.tab[aria-selected="true"],.toggle[aria-pressed="true"]{background:${GOLD};color:#2b1a08;border-color:transparent}
.ask,.feedbox,.probe-panel{background:rgba(255,236,206,.06);border:1px solid rgba(255,226,184,.14);border-radius:18px;padding:16px 18px}
.opts{gap:9px}
.opt{min-height:50px;padding:11px 17px;border-radius:14px;border:1px solid rgba(255,226,184,.28);background:rgba(255,240,214,.10);color:var(--ink);font-weight:600;box-shadow:none;line-height:1.35}
.opt:hover:not(:disabled){background:rgba(255,214,150,.2)}
.opt.sel,.opt[aria-pressed="true"]{background:${GOLD};color:#2b1a08;border-color:transparent}
.opt.right{background:rgba(88,190,120,.3);border-color:#86d99a}.opt.wrong{background:rgba(240,96,70,.24);border-color:#ff9d86}
.opt svg,.opt .apic{background:${HELL};border-radius:10px}
.stoffs{gap:10px;grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}
.sbtn,.st-btn{min-height:58px;padding:9px 14px 9px 10px;border-radius:15px;border:1px solid rgba(255,226,184,.2);background:rgba(255,240,214,.08);color:var(--ink);font-weight:650;font-size:16px;line-height:1.25;gap:12px}
.sbtn small{font-weight:400;font-size:13.5px;color:#d8c9b0;margin-top:2px}
.sbtn:hover:not(:disabled){background:rgba(255,214,150,.17)}
.sbtn[aria-pressed="true"],.st-btn[aria-pressed="true"]{background:${GOLD};color:#2b1a08}.sbtn[aria-pressed="true"] small{color:#5b3d1c}
.sbtn:disabled{opacity:.45}.sbtn.locked{border:1px dashed var(--line);background:none}
.sbtn>svg{background:${HELL};border-radius:11px;padding:4px;width:44px;height:48px;box-sizing:border-box}
.sbtn svg.thumb{border:0;border-radius:9px;padding:0;width:78px;height:39px}
.stage{border:1px solid var(--line);border-radius:18px}
ol.stp{gap:7px;margin:2px 0 8px}ol.stp li{border:1px solid var(--line);background:none;font-weight:600;padding:5px 13px;color:var(--ink);opacity:.65}ol.stp li.ok{background:rgba(88,190,120,.22);border-color:rgba(134,217,154,.45);opacity:1}ol.stp li.cur{background:${GOLD};color:#2b1a08;border-color:transparent;opacity:1}
details.heft{border:1px solid var(--line);border-radius:16px;background:rgba(255,236,206,.06)}details.heft summary small{color:var(--muted)}
.tbl-wrap{border:1px solid var(--line);border-radius:16px;background:rgba(255,236,206,.045)}
table.dex th,table.dex td,table.res th,table.res td{border-bottom:1px solid rgba(255,226,184,.12);padding:9px 12px}
table.dex th,table.res th{background:#1b2636;color:#e9d7ba;letter-spacing:.05em;font-weight:650}
table.dex td.nm{font-weight:650;color:#ffeed4}
.q{background:rgba(255,236,206,.12)}
.typ{border:0;font-weight:700;padding:2px 11px}
.team{grid-template-columns:repeat(auto-fill,minmax(280px,1fr))}
.tcard,.tcard[class*=r-],.tcard.r-selten,.tcard.r-legendaer{border:1px solid var(--line);border-radius:18px;background:rgba(255,236,206,.06);box-shadow:none;padding:14px;animation:none}
.tcard[class*=r-]{border-color:color-mix(in srgb,var(--rc) 70%,#fff1dc)}
.tcard .mon,.dmon .mon,.pickcard .mon{background:radial-gradient(circle at 50% 38%,#fff9ec,#e3d2b2);border-radius:16px;padding:4px;box-sizing:border-box}
.tcard .wish{background:rgba(255,236,206,.08)}
.rar{border:0}
.lvl i,.rpbar i{border:1px solid rgba(255,226,184,.5);background:none}
.kbd{border:1px solid var(--line);background:rgba(255,240,214,.12)}
.quests li{background:rgba(255,236,206,.07);font-weight:500;border-radius:14px;padding:11px 14px}
.quests li::before{border:1.5px solid rgba(255,213,150,.6);background-color:transparent;border-radius:50%;width:24px;height:24px}.quests li.on{background:rgba(88,190,120,.13)}.quests li.on::before{background-color:#3f9a5c;border-color:#86d99a}
.data span{background:rgba(255,236,206,.10);font-weight:600}
.card3{border:1px solid rgba(255,213,150,.4);border-radius:18px;background:rgba(255,236,206,.09);padding:24px;font-size:21px;font-weight:600;text-align:center;line-height:1.4}
.slot{border:1px solid rgba(255,226,184,.3);background:rgba(255,240,214,.1);font-weight:600;border-radius:13px;min-height:48px}
.slot.blank{border:2px dashed #ffc97d;background:rgba(255,201,125,.12)}.slot.full,.slot.on{border-color:#ffc97d;background:rgba(255,201,125,.24)}
.plus,.arr{color:#ffc97d}
.an-row{font-weight:600}
.bar{border:1px solid rgba(255,226,184,.35);background:rgba(0,0,0,.35)}.bar>i{background:linear-gradient(90deg,#e08a45,#ffd596)}.bar.out>i{background:linear-gradient(90deg,#4fa66b,#9be3ae)}.bar .mark{background:#ff7a5c}
.an-pad{border:2px dashed rgba(255,213,150,.6);background:rgba(255,236,206,.07);font-weight:650;font-size:19px}
.berg{background:${HELL};border-radius:16px}
.amp,.badge,.badge.on,.sumlist li,.mp-list li,.gf-map span{border:1px solid var(--line);border-radius:15px;background:rgba(255,236,206,.06);color:var(--ink);font-weight:500}
.badge{border-style:dashed;opacity:.7}.badge.on{opacity:1;border-color:rgba(255,213,150,.6)}.badge svg{background:${HELL};border-radius:50%}
.pill{font-weight:650}.pill.half{background:rgba(255,201,125,.2)}
.field{color:#d8c9b0;font-weight:500}
.field input,.inp,.num-in,.codes-in,.code-out,.savecode{border:1px solid rgba(255,226,184,.35);background:#0b1118;color:#fff7ea;border-radius:13px;font-weight:600}
.drop{border:2px dashed rgba(255,213,150,.5)}
.linkish,.title-box .linkish{color:#ffd596}
.qrbox .qr,.qrcard .qr{background:#fff;border:0;border-radius:14px;padding:8px}
.cs,.lk-prev{border:1px solid var(--line);background:linear-gradient(#26304a,#161d2e);border-radius:18px}.cs-info{background:rgba(255,236,206,.06);border-width:1px}.cs-fig{border-width:2px}.sw{border:2px solid rgba(255,241,220,.7)}.lk-prev{padding:14px}
.toast{top:calc(20px + env(safe-area-inset-top,0px));background:rgba(12,18,26,.92);border:1px solid var(--line);color:var(--ink);font-weight:600;border-radius:26px;padding:12px 22px;width:max-content;box-sizing:border-box}
.confetti i{border:0}
/* Gespraech: gleiches Feld wie in der 3D-Seite */
.dialog,body.touch .dialog{bottom:calc(24px + env(safe-area-inset-bottom,0px));width:min(760px,calc(100% - 32px));padding:17px 24px 18px;border-radius:20px;background:rgba(12,18,26,.88);border:1px solid var(--line);box-shadow:0 18px 60px rgba(0,0,0,.45);font-size:20px;font-weight:400;line-height:1.42;min-height:0}
.dialog .who{position:static;display:block;background:none;border:0;padding:0;margin:0 0 6px;color:#ffd596;font-size:19px;font-weight:650}
.dialog p{max-width:none;min-height:2.84em;padding-bottom:4px}
.dialog .more{position:absolute;right:22px;bottom:12px;font-size:0;animation:none}.dialog .more::after{content:"Weiter ▸";font-size:16px;font-weight:600;color:#ffd596}
.dialog{padding-bottom:38px!important}
/* Begegnung: Das Stoffmon ist in der 3D-Welt zu sehen, das Fenster rueckt zur Seite */
.flash{background:radial-gradient(circle,#fff3d6,#ffbf6b);animation:weich .62s ease-out forwards}@keyframes weich{0%{opacity:0}35%{opacity:.7}100%{opacity:0}}
body:is([data-s=enc],[data-raum][data-s=lab6]) #screen{background:linear-gradient(90deg,transparent 40%,rgba(6,10,18,.45));place-items:center end}
body:is([data-s=enc],[data-raum][data-s=lab6]) .win{width:min(470px,46vw)}
.enc{display:block;margin:-18px -24px -24px}
.scene{min-height:0;display:block;background:none!important;border:0!important;padding:14px 24px 0}.scene .mon,.scene .jar,.scene .ground{display:none}
.scene .plate{position:static;background:none;border:0;padding:0;flex-direction:row;align-items:center;justify-content:space-between;font-weight:600;font-size:18px}.scene .bubble{margin:12px 0 0!important}
.hearts svg{width:24px;height:24px}
.encp{padding:14px 24px 22px}.encp .stoffs{grid-template-columns:1fr}
.bubble{border:0;border-radius:16px;background:rgba(255,236,206,.10)!important;color:var(--ink);font-weight:500;padding:14px 17px;line-height:1.45}.bubble b{background:none;color:#ffd596;padding:0}
@media (orientation:portrait){body:is([data-s=enc],[data-raum][data-s=lab6]) #screen{place-items:end center;background:linear-gradient(180deg,transparent 40%,rgba(6,10,18,.45))}body:is([data-s=enc],[data-raum][data-s=lab6]) .win{width:100%;max-height:52dvh}}
/* Periodensystem und Atom: helle Beschriftung und leuchtende Elektronen auf dunklem Grund */
svg[aria-label^="Periodensystem"]{overflow:visible}svg[aria-label^="Periodensystem"] text[font-size="11"]{fill:#d8c9b0}
svg[aria-label^="Atom mit"] circle[r="6"]{fill:#8fdcff;stroke:#0b1118;filter:drop-shadow(0 0 4px #38a8ff)}svg[aria-label^="Atom mit"] circle[stroke-dasharray]{stroke:#7c90b6}
/* Elementlabor: Der Versuch steht in 3D auf dem Tisch, die Zeichnung faellt weg. Waehrend er laeuft, ist das Fenster ganz weg */
body[data-raum] .screen{touch-action:none}body[data-raum] .win{touch-action:pan-y;overscroll-behavior:contain}body[data-raum][data-s=lab6] #screen{background:none}
body[data-raum][data-s=lab6] .stage{display:none}body[data-raum][data-s=lab6][data-p=run] .win{animation:hinaus .32s ease-in forwards;pointer-events:none}@keyframes hinaus{to{opacity:0;transform:translateX(12%)}}
body[data-raum][data-s=lab6] table.dex.wrap td{overflow-wrap:break-word;word-break:normal;hyphens:auto}body[data-raum][data-s=lab6] table.dex.wrap th{font-size:11px;letter-spacing:0;padding:8px 7px;hyphens:none;overflow-wrap:normal}body[data-raum][data-s=lab6] .stoffs{grid-template-columns:repeat(auto-fill,minmax(190px,1fr))}
@media (orientation:portrait){@keyframes hinaus{to{opacity:0;transform:translateY(20%)}}}
/* Liga-Kampf */
.bfield{border-bottom:1px solid var(--line);background:linear-gradient(#33405f 0,#6b5a72 46%,#4a4150 50%,#2b2836 100%)}
.hpcard{background:rgba(12,18,26,.86);border:1px solid var(--line);border-radius:14px;font-weight:600;padding:8px 13px 10px}.hpbar{border:0;background:rgba(0,0,0,.45);height:9px}
.dmon,.dmon.foe{border:1px solid var(--line);background:rgba(255,236,206,.07);color:var(--ink);box-shadow:none;border-radius:16px;padding:9px}.dmon b{font-weight:650}button.dmon{box-shadow:none}button.dmon[aria-pressed="true"]{background:rgba(255,201,125,.24);border-color:#ffc97d}
.evline{border:1px solid rgba(255,213,150,.5);background:rgba(255,201,125,.16);font-weight:600;border-radius:14px}
@media (max-width:640px){.tabs{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin:0 -16px;padding:0 16px}.tab{flex:none}ol.stp{gap:5px}ol.stp li{font-size:12.5px;padding:3px 9px}table.dex.wrap th{font-size:10.5px;letter-spacing:0;padding:8px 5px 8px 7px;hyphens:none;word-break:normal;overflow-wrap:normal}.win-head{padding:10px 12px 9px 18px}.win-head h2{font-size:20px}.win-body{padding:14px 16px 18px}.enc{margin:-14px -16px -18px}.scene{padding:12px 16px 0}.encp{padding:12px 16px 16px}.screen{padding:10px}.stoffs{grid-template-columns:1fr}.dialog,body.touch .dialog{padding:13px 16px;bottom:calc(12px + env(safe-area-inset-bottom,0px));width:calc(100% - 20px);font-size:17px}.dialog p{min-height:4.2em}.card3{padding:18px;font-size:19px}}
@media (max-height:460px){.win-head{padding:6px 10px 6px 18px}.win-head .x,#win-tts{width:40px;height:40px}.screen{padding:6px 12px}.dialog p{min-height:0}}
@media (prefers-reduced-motion:reduce){body .win{animation:none!important}}
`;
