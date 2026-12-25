// Spielt Funkenstadt automatisch durch, mit echten Klicks in 3D-Seite und Fenstern:  node durch.js [von] [bis] [B H]   -> durch_<von><bis>.json (Texte und Spielstand nach jedem Schritt)
// von/bis: Kapitel 1 bis 5 (6 = Zusatz: uebrige Versuche, Truhen, Funde, Fotos, Tueren, Schilder, Raetselfaelle, Kampf, Bus). Beginnt es spaeter, wird der Spielstand passend gesetzt. Gezeichnet wird nicht, nur der Ablauf geprueft
const srv=require('./srv'),fs=require('fs'),{chromium}=require('playwright');const [,,VON='1',BIS='5',B_='390',H_='720']=process.argv;
const T=(id,p)=>['tu',id,p||{}],V=(...ids)=>['labor',ids],KAP={
 1:[['start'],T('buerg'),T('berta',{sort:1}),V('zucker','zuckerloes'),V('wachsschm','kerze'),T('kommissar',{spur:3})],
 2:[V('eisschwefel'),T('berta',{sort:2}),T('ferda',{schema:1}),T('ferda',{schema:2}),T('ferda',{schema:3})],
 3:[V('brause','handwaermer','leuchtstab','batterie'),T('volta',{energie:1}),T('volta',{bossV:1})],
 4:[V('rost'),T('flora',{anstoss:[0,1,2,3,4]}),T('flora',{berg:1}),T('flora',{bossF:1})],
 5:[['fotos',10],T('rita',{rat:4}),T('buerg'),T('inert')],
 6:[['rest'],V('@rest'),['fotos',99],['funde'],['proben'],T('kommissar',{raetsel:3}),T('t_rathaus'),T('t_schmiede'),T('s_wegweiser'),T('s_bus'),...['lena','eddi','paula','jo','inert','buerg'].map(i=>T(i)),['truhen'],['fang'],T('tr_f1',{kampf:1}),T('bus3')]};
(async()=>{const b=await chromium.launch({channel:'chromium',args:['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--use-vulkan=swiftshader','--enable-features=Vulkan','--use-angle=vulkan']});
 const cx=await b.newContext({viewport:{width:+B_,height:+H_},reducedMotion:'reduce',hasTouch:true}),p=await cx.newPage();let k=0,fehler=0;p.on('console',m=>{if(m.type()==='error'&&k++<20&&!/404|favicon/.test(m.text()))console.log('K',m.text().slice(0,500))});p.on('pageerror',e=>{fehler++;console.log('FEHLER',e.stack.slice(0,900))});p.on('dialog',d=>d.accept());const t0=Date.now(),z=()=>((Date.now()-t0)/1000).toFixed(0)+' s';
 await p.goto(await srv()+'/3d/webgpu-funkenstadt/index.html?test=1&spiel=1&px=1&s=.3&stufe=0&dbg=1');await p.waitForFunction(()=>window.BEREIT||window.FEHLER,null,{timeout:90000});console.log('geladen',z(),await p.evaluate(()=>window.FEHLER||''));
 await p.evaluate(von=>{
  labor.warm=true;B.kette.render=()=>{};W.R.render=()=>{};W.R.compute=()=>{};const echt=setTimeout.bind(window);window.setTimeout=(f,ms,...a)=>echt(f,(ms||0)/4,...a);          // ohne Zeichnen, Wartezeiten der Seite viermal so schnell
  const warte=ms=>new Promise(r=>echt(r,ms)),text=e=>e?e.textContent.replace(/\s+/g,' ').trim():'',doc=()=>K.rahmen.contentDocument,ev=s=>K.B.ev(s),ui=()=>K.B.ui();let aus=[],redeSeit=0,redeText='',plan={};
  const lauf=()=>{for(let i=0;i<8;i++){W.dt=1/30;W.t+=1/30;U.zeit.value=W.t;for(const f of (W.raum||W).takt)f(1/30)}};
  const k=s=>{const e=doc().querySelector(s);if(!e||e.disabled||!e.offsetParent)throw Error((!e?'fehlt: ':e.disabled?'gesperrt: ':'unsichtbar: ')+s+' in '+ui().screen);e.click()},zu=()=>{if(plan.auf)throw Error('Aufgabe nicht erledigt: '+JSON.stringify(plan));k('#win-close')},ab=n=>{const w=plan[n];plan[n]=0;return w};
  // Fuer jedes Fenster des 2D-Spiels genau ein richtiger Klick
  const zeiger=(e,art,x,y)=>e.dispatchEvent(new (K.rahmen.contentWindow.PointerEvent)(art,{bubbles:true,cancelable:true,clientX:x,clientY:y,pointerId:1,isPrimary:true}));let schieb=0;
  const LOESE={
   sort(){const so=ui().so;if(!so||so.phase==='pick')return plan.sort?k('#so-lv'+plan.sort):zu();if(so.phase==='run')return k(so.cards[so.i].c?'#so-c':'#so-p');if(so.phase==='fb')return k('#so-next');plan.sort=0;k('#so-back')},
   spur(){const sp=ui().sp,rf=ui().rf;if(sp.tab==='raet'){if(rf?.c&&!rf.done)return k('#rf-'+rf.c.t);if(plan.raetsel>0){plan.raetsel--;return k('#rf-new')}return zu()}if(plan.raetsel)return k('#sp-t2');
    if(sp.tab==='list'||!sp.id){if(plan.spur>0){plan.spur--;const b=[...doc().querySelectorAll('.sbtn')].find(b=>!b.disabled&&/offen/.test(b.textContent));return b?k('#'+b.id):zu()}return zu()}
    const c=ev('SPUR.find(x=>x.id===UI.sp.id)');if(sp.step==='obs')return k('#sp-o'+(c.proof<0?c.obs.length:c.proof));if(sp.step==='ver')return k(c.chem?'#sp-vc':'#sp-vp');k('.ask [data-act=spBack]')},
   schema(){const sc=ui().sc;if(!sc||sc.phase==='pick')return plan.schema?k('#sc-lv'+plan.schema):zu();if(sc.phase==='end'){plan.schema=0;return k('#sc-back')}const it=sc.items[sc.i];if(sc.stage===1)return k('#sc-o'+it.opts.indexOf(it.right));
    const s=ev(`SCHEMA3['${it.id}']`),soll=[...s.ed,...s.pr],da=[...it.ed,...it.pr],n=da.indexOf(-1);if(n<0)return k('#sc-chk');k('#sc-t'+it.bank.findIndex((t,i)=>t===soll[n]&&!da.includes(i)))},
   energie(){const en=ui().en;if(!en||en.phase==='pick'){if(ab('energie'))return k('#en-go');if(ab('bossV'))return k('#en-boss');return zu()}if(en.phase==='end')return k('#en-back');const f=ev('EN_FORMS');for(const x of ev('ENERGIE3.find(x=>x.id===UI.en.order[UI.en.i]).a'))if(!en.sel.includes(x))return k('#enf'+f.indexOf(x));k('#en-chk')},
   quiz3(){const q=ui().q3;if(q.phase==='ask')return k('#q3o'+q.qs[q.i].a);if(q.phase==='fb')return k('#q3-next');aus.push('PRUEFUNG '+q.kind+' '+q.right+'/'+q.qs.length);k('#q3-done')},
   anstoss(){const an=ui().an;if(an.tab==='list'){if(plan.anstoss?.length)return k('#an-s'+plan.anstoss.shift());if(ab('berg'))return k('#an-berg');if(ab('bossF'))return k('#an-boss');return zu()}
    const s=ev('ANST3')[an.idx];if(an.q)return k('#anq'+s.a);if(an.done)return k('.ask [data-act=anBack]');if(s.mode==='sofort'){if(!ev('AN.started'))k('#an-go');return}
    const e=doc().querySelector('#an-pad'),r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;if(!ev('AN.hold'))zeiger(e,'pointerdown',x,y);if(s.mode==='reiben')zeiger(e,'pointermove',x+(++schieb%2?70:-70),y)},
   hot(){const ho=ui().ho,r=ev('REAK_BY[HOT_BY[UI.ho.id].reak]');if(ho.step===1)return k(r.chem?'#ho-j':'#ho-n');if(ho.step===2){for(const x of r.en.length?r.en:['keine'])if(!ho.en.includes(x))return k(`[data-act=hoEn][data-arg="${x}"]`);return k('#ho-chk')}if(ho.step===4)throw Error('Foto verwackelt '+ho.id);k('#ho-ok')},
   rat(){const rt=ui().rt;if(rt.phase==='list'){if(plan.rat>0){const b=[...doc().querySelectorAll('.sbtn')].find(b=>!/✓/.test(b.textContent));plan.rat--;return b?k('#'+b.id):zu()}return zu()}const s=ev('RAT3.find(x=>x.id===UI.rt.id)');
    if(rt.phase==='facts'){const n=rt.order.findIndex(i=>s.facts[i][1]&&!rt.sel.includes(i));return k(n>=0?'#rt-f'+n:'#rt-fchk')}if(rt.phase==='dec')return k('#rt-d'+(plan.rat%2));if(rt.phase==='why')return k('#rt-r'+rt.rorder.findIndex(i=>s.dec[rt.dec].r[i][1]==='fakt'));k('.ask [data-act=rtBack]')},
   finale(){const fi=ui().fi;if(fi.phase==='win')return k('#fi-end');if(fi.phase==='lose')throw Error('Finale verloren');k('#fi-o'+fi.opts.findIndex(o=>o[1]==='f'))},
   c3end(){aus.push('ABZEICHEN '+text(doc().querySelector('.win h2')));k('#c3end-on')},
   lab3(){const L=ui().l3;if(L.phase==='list'){if(plan.proben?.length)return k('#ap-'+plan.proben.shift());if(ab('heft'))return k('[data-act=heftOpen]');const x=plan.versuche?.shift();if(x)aus.push('VERSUCH '+x);return x?k('#x-'+x):k('.win-head .x:last-child')}
    if(L.phase==='safety'){const n=ev('SAFE3[EXP3_BY[UI.l3.x].safety].ok.map(t=>UI.l3.sOpts.indexOf(t))').find(i=>!L.sel.includes(i));return k(n===undefined?'#sf-ok':'#sf-'+n)}if(L.phase==='pred')return k('#pd-'+ev('EXP3_BY[UI.l3.x].predOk'));if(L.phase==='ready')return k('#l3-run');if(L.phase==='run')return;
    if(L.phase==='obs'){const t=ev('EXP3_BY[UI.l3.x].tests')?.find(t=>!L.seen[t.id]);if(t)return k('#t-'+t.id);if(L.test&&L.tp<1)return;return k('#l3-proto')}
    if(L.phase==='proto'){const r=ev('REAK_BY[EXP3_BY[UI.l3.x].reak]'),a=L.ans,sc=ev('UI.l3.schOpts.length?UI.l3.schOpts.indexOf(schemaText(EXP3_BY[UI.l3.x].reak)):-1');if(a.neu===null)return k('#pa-neu-'+(r.chem?'ja':'nein'));for(const x of r.en.length?r.en:['keine'])if(!a.en.includes(x))return k(`[data-act=l3En][data-arg="${x}"]`);if(r.chem&&!a.start)return k('#pa-st-'+r.start);if(sc>=0&&!a.schema)return k('#pa-sc-'+sc);return k('#l3-check')}
    k('#l3-more')},
   enc(){const E=ui().enc;if(E.phase==='offer'){if(plan.weg){plan.weg=0;return k('#enc-flee')}const f=ev('REAK.filter(r=>S.c3.book[r.id]&&'+(plan.falsch?'!':'')+'(r.chem&&COND3[UI.enc.cond].f(r))).map(r=>r.id)');if(!f.length){aus.push('NICHTS PASST '+E.sp+' '+E.cond);return k('#enc-flee')}return k('#off-'+f[0])}if(E.phase==='catching')return;aus.push('FANG '+E.sp+' '+E.phase);k('#enc-ok')},
   duel(){const D=ui().duel;if(D.phase==='team'){if(!D.pick.length)return k('#dp-0');return k('#du-go')}if(D.phase==='act')return k('#du-typ');if(D.phase==='why')return k('#dw-'+D.why.findIndex(o=>+o[1]));if(D.phase==='event')return k('#de-'+D.evq.opts[0]);if(D.phase==='fb')return k('#du-next');if(D.phase==='pick')return k('[id^=dsw-]');aus.push('KAMPF '+D.phase);k('#du-end')},
   travel(){aus.push('BUS '+[...doc().querySelectorAll('.gbtn')].map(text).join(', '));k(doc().querySelector('#tr-no')?'#tr-no':'#win-close')},
   aprobe3d(){const a=ui().ap;if(a.ph==='run')return;if(a.ph==='deut'){const i=a.ans.findIndex(x=>x===null);return k(i<0?'#ap-check':`#apq-${i}-0`)}if(a.ph==='done')aus.push('PROBE '+a.id);k({pred:'#apd-0',ready:'#ap-run',obs:'#ap-deut',done:'#ap-more'}[a.ph])},
   heft3d(){aus.push('HEFT '+text(doc().querySelector('.lead')));k('[data-act=apBack]')},
  };
  // Ein Schritt weiter: Sprechblase der 3D-Welt, Tafel der 3D-Welt, Gespraech oder Fenster des Kerns
  const zustand=()=>JSON.stringify({rede:O.rede.classList.contains('an')&&redeText,tafel:O.tafel.classList.contains('an')&&text(O.tafel).slice(0,80),busy:K.B.busy(),fenster:ui().screen,rede2:ev('DLG?DLG.lines?.[DLG.i]?.t||"ja":""'),labor:labor.an,l3:ui().screen==='lab3'&&{...ui().l3,schOpts:0,sOpts:0,msgs:ui().l3.msgs?.length},blende:O.blende.style.opacity,plan});
  const schritt=()=>{const jetzt=performance.now();
   if(O.rede.classList.contains('an')){const s=text(O.rede.querySelector('p'));if(s!==redeText){redeText=s;redeSeit=jetzt;aus.push('3D: '+s)}else if(jetzt-redeSeit>300){O.rede.click();redeSeit=jetzt}return}redeText='';
   if(O.tafel.classList.contains('an')){const r=O.tafel.querySelector('[data-k="0"]'),v=r||O.tafel.querySelector('.voll');if(O.tafel.querySelector('#wername'))O.tafel.querySelector('#wername').value='Test';if(!r)aus.push('TAFEL '+text(O.tafel).slice(0,140));v.click();return}
   if(!K.B.busy()||K.rahmen.style.visibility==='hidden')return;if(ev('!!DLG')){const s=ev('DLG.lines?.[DLG.i]?.t||""');if(s&&aus.at(-1)!=='K: '+s)aus.push('K: '+s);K.B.a();return}
   const s=ui().screen;if(!s)return;if(s==='lab3'&&labor.an&&O.blende.style.opacity!=='0')return;if(!LOESE[s])throw Error('unbekanntes Fenster '+s);LOESE[s]()};
  const bis=async(f,was,ms=30000)=>{const t=performance.now();while(!f()){if(performance.now()-t>ms)throw Error('Zeit um: '+was+' '+zustand());lauf();schritt();await warte(20)}},ruhe=async()=>{let n=0;await bis(()=>{n=K.B.busy()||O.offen()||spiel.szene||labor.an||spiel.fahrt||O.blende.style.opacity==='1'?0:n+1;return n>12},'Ruhe')};
  const tun=async(d,q)=>{if(!d)throw Error('gibt es nicht');geh(d);let fertig=0,f=null;Promise.resolve((q||(()=>spiel.tu(d)))()).then(()=>fertig=1,e=>f=e);await bis(()=>{if(f)throw f;return fertig},'fertig mit '+d.id);await ruhe()};
  const geh=d=>{for(let r=1.2;r<d.r+1;r+=.2)for(let w=0;w<6.28;w+=.3){const x=d.pos.x+Math.sin(w)*r,z=d.pos.z+Math.cos(w)*r;if(spiel.frei_(x,z)){spiel.held.pos.set(x,spiel.steh(x,z),z);spiel.held.dreh=Math.atan2(d.pos.x-x,d.pos.z-z);return}}throw Error('kein Platz bei '+d.id)};
  const ding=id=>spiel.dinge.find(d=>d.id===id),lab=async l=>{plan={versuche:l.slice()};O.labor.click();await bis(()=>labor.an,'Labor an');await ruhe()};
  const setze=n=>ev(`(()=>{const n=${n},c=S.c3,p=c.p,b=c.book,x=l=>l.forEach(r=>b[r]=c.ex[r]=1);c.arrived=1;if(n>=1){p.met|=1;p.sort=1;x(['zucker','zuckerloes','wachsschm','kerze']);p.spur=7}if(n>=2){x(['eisschwefel']);p.sort=2;p.schema=3}if(n>=3){x(['brause','handwaermer','leuchtstab','batterie']);p.energ=p.bossV=1}if(n>=4){x(['rost']);p.anst=31;p.berg=p.bossF=1}if(n>=5){HOTSP.slice(0,10).forEach(h=>{c.fotos[h.id]=1;c.book[h.reak]=1});p.rat=15;p.exam=1;c.medal=1}c.chSeen=Math.min(n+1,5);c.news=[];save();updateHUD();return c3Ch()})()`);
  const MACH={
   async start(){spiel.neu=true;K.neu=true;let f=0;A.begruessung().then(()=>f=1);await bis(()=>f&&K.rahmen.style.visibility==='','Begruessung');await ruhe();aus.push('NAME '+K.B.S().name)},
   async tu(id,p){plan={...p};await tun(ding(id));for(const n of ['sort','spur','schema','energie','bossV','berg','bossF','rat','raetsel'])if(plan[n])throw Error('nicht erledigt: '+n+' '+zustand());if(plan.anstoss?.length)throw Error('Anstoss offen')},
   async labor(l){await lab(l[0]==='@rest'?K.B.exps().map(e=>e.id).filter(id=>!K.B.S().c3.ex[id]):l)},
   async fotos(n){for(let i=0;i<n;i++){const d=spiel.dinge.filter(d=>d.art==='foto'&&!K.B.fotos()[d.id])[0];if(!d)break;plan={};await tun(d);if(!K.B.fotos()[d.id])throw Error('Foto fehlt '+d.id);aus.push('FOTO '+d.id)}},
   async rest(){aus.push('Kapitel '+K.B.kap())},
   async funde(){for(const d of spiel.dinge.filter(d=>d.art==='alltag')){plan={};await tun(d);if(!d.da)throw Error('Fund fehlt '+d.id)}},
   async truhen(){for(const d of spiel.dinge.filter(d=>d.art==='truhe')){plan={};if(K.B.chestOpen(d.nr))continue;await tun(d);if(!K.B.chestOpen(d.nr))throw Error('Truhe zu '+d.id)}},
   async proben(){plan={versuche:[],proben:['apfel','backpulver','toast','schoko'],heft:1};O.labor.click();await bis(()=>labor.an,'Labor an');await ruhe()},
   async fang(){const l=spiel.dinge.filter(d=>d.art==='mon'&&!d.weg);aus.push('Stoffmon '+l.map(d=>d.id).join(' '));for(const d of l){plan={};await tun(d)}if(l[0]){plan={weg:1};await tun(l[0]);plan={falsch:1};await tun(l[0])}},
  };
  window.mach=async([art,...a])=>{aus=[];await MACH[art](...a);await ruhe();const c=K.B.S().c3;return{aus,kap:K.B.kap(),bild:geschichte.n,p:{...c.p},buch:Object.keys(c.book).length,fotos:Object.keys(c.fotos).length,medal:c.medal,ziel:document.querySelector('#auftrag span')?.textContent,beutel:K.B.beutel(),team:K.B.S().team.map(m=>m.sp+m.lvl).join(' '),fehler:W.fehler||''}};
  window.lage=zustand;window.ausgabe=()=>aus;if(von>1){setze(von-1);stadtSetzen(von-1);spiel.kapitel=von-1;K.rahmen.style.visibility='';K.B.los()}
 },+VON);
 if(process.env.NUR)KAP[VON]=JSON.parse(process.env.NUR);                                                   // zum Suchen von Fehlern: eigene Liste von Schritten, z. B. NUR='[["labor",["zucker"]]]'
 const l=[];for(let c=+VON;c<=+BIS;c++)for(const s of KAP[c]){try{const r=await Promise.race([p.evaluate(s=>mach(s),s),new Promise((_,n)=>setTimeout(()=>n(Error('Schritt dauert zu lange')),170000))]);l.push({c,s,...r});console.log(z(),'Kap',c,JSON.stringify(s).slice(0,90),'-> kap',r.kap,'Bild',r.bild,'Buch',r.buch,'Fotos',r.fotos,'|',r.ziel,r.fehler)}
  catch(e){fehler++;console.log('SCHRITT-FEHLER',z(),JSON.stringify(s),e.message.slice(0,900));const a=await p.evaluate(()=>[lage(),ausgabe().slice(-6)]).catch(()=>null);console.log('   Stand',JSON.stringify(a)?.slice(0,1200));l.push({c,s,fehler:e.message.slice(0,600),a});if(c<6){c=99;break}}finally{fs.writeFileSync(`durch_${VON}${BIS}.json`,JSON.stringify(l,null,1))}}
 const e=l.at(-1);console.log('ENDE',z(),'Fehler',fehler,JSON.stringify({kap:e?.kap,medal:e?.medal,p:e?.p,team:e?.team}));await b.close();process.exit(fehler?1:0)})().catch(e=>{console.log('ABBRUCH',e.message.slice(0,900));process.exit(1)});
