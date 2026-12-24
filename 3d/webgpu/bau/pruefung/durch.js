// Spielt die ganze Welt automatisch durch, mit denselben Klicks im alten und im neuen Salzhafen:  node durch.js alt|neu [B H]   -> durch_<welt>.json (Meldungen und Spielstand nach jedem Schritt)
const srv=require('./srv'),fs=require('fs'),{chromium}=require('playwright');const [,,WELT,B_='360',H_='270',TEIL='']=process.argv,neu=WELT==='neu';
const L=(...k)=>['labor',...k],M=(id,...k)=>['mon',id,...k];
let PLAN=[
 ['rede','finn'],['rede','hanne'],['rede','hanne'],M('salzling','weg'),
 ['rede','finn'],['rede','finn'],L('gt-suspension','gt-gemenge','vf-sieben','los','vf-magnet','los','eig-dichte','eig-mag'),['rede','finn'],
 M('sandkrab','eisen','schwefel'),M('ferrox','schwefel','schwefel','schwefel'),M('ferrox','eisen'),M('ferrox','eisen'),
 ['rede','kira'],L('gt-gemenge','vf-magnet','los','vf-sieben','los','eig-korn'),
 ['rede','lotte'],['rede','jorge'],L('l2m-m3','gt-emulsion','gt-loesung','vf-filtrieren','los','vf-eindampfen','los','eig-sdp','l2m-m4','gt-loesung','vf-destillieren','los','eig-korn','eig-sdp'),
 M('destillo','m5','salz','wasser'),M('salzling','sand','salz'),
 ['rede','hanne'],['rede','ole'],M('destillo','oelgemisch'),L('gt-emulsion','vf-dekantieren','los','vf-scheiden','los','eig-dichte'),
 ['rede','hanne'],['rede','hanne'],['rede','mia'],['rede','sami'],
 L('l2m-m6','gt-suspension','vf-filtrieren','los','eig-korn','l2m-m7','gt-gemenge','vf-loesen','los','eig-loes','l2-reset','gt-gemenge','vf-loesen','los','vf-filtrieren','los','ves-0','ves-1','vf-eindampfen','los'),
 L('l2m-fin','gt-suspension','vf-dekantieren','los','eig-dichte','ves-0','ves-1','vf-magnet','los','vf-filtrieren','los','ves-2','vf-eindampfen','los','vf-magnet','los'),
 L('l2-reset','gt-suspension','vf-magnet','los','vf-filtrieren','los','vf-eindampfen','los'),
 ['rede','hanne'],['rede','sami'],['rede','ole'],M('sandkrab','sand'),
];
let START=process.env.STAND?JSON.parse(fs.readFileSync(process.env.STAND,'utf8')):null;
if(TEIL){const [a,b]=TEIL.split('-').map(Number);PLAN=PLAN.slice(a,b||undefined);if(a)START=JSON.parse(fs.readFileSync('durch_alt.json','utf8'))[a-1].lager}   // Teilstueck: beginnt mit dem Spielstand, den der alte Salzhafen an dieser Stelle hatte
(async()=>{const b=await chromium.launch({channel:'chromium',args:neu?['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--use-vulkan=swiftshader','--enable-features=Vulkan','--use-angle=vulkan']:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const cx=await b.newContext({viewport:{width:+B_,height:+H_},reducedMotion:'reduce'}),p=await cx.newPage();let k=0;p.on('console',m=>{if(m.type()==='error'&&k++<20&&!/404|favicon/.test(m.text()))console.log('K',m.text().slice(0,500))});p.on('pageerror',e=>console.log('FEHLER',e.stack.slice(0,900)));p.on('dialog',d=>d.accept());const t0=Date.now(),z=()=>((Date.now()-t0)/1000).toFixed(0)+' s';
 if(START)await p.addInitScript(s=>{if(!sessionStorage.da){sessionStorage.da=1;for(const [k,v] of Object.entries(s))if(v)localStorage.setItem(k,JSON.stringify(v))}},START);
 await p.goto(await srv()+(neu?'/webgpu/index.html?test=1&spiel=1&px=1&s=.3&stufe=0':'/salzhafen.html?dbg&gfx=0'));
 await p.waitForFunction(neu?()=>window.BEREIT||window.FEHLER:()=>window.K&&window.Trenn?.host,null,{timeout:90000});console.log(WELT,'geladen',z());
 await p.evaluate(neu=>{if(neu){labor.warm=true;B.kette.render=()=>{};W.R.render=()=>{};W.R.compute=()=>{}}   // nur der Ablauf, ohne Zeichnen: Software-WebGPU braucht sonst Minuten
  const $=s=>document.querySelector(s),t=e=>e.textContent.replace(/\s+/g,' ').trim(),warte=ms=>new Promise(r=>setTimeout(r,ms)),bis=async(f,was,ms=40000)=>{const a=performance.now();while(!f()){if(performance.now()-a>ms)throw Error('Zeit um: '+was+' '+JSON.stringify(neu?[O.offen(),O.labor.hidden,labor.an,!!W.raum,O.lab?.className,O.blende.style.opacity,O.rede.className,O.tafel.className,O.fang.className]:0));if(neu)schritt();await warte(30)}};
  const schritt=()=>{for(let i=0;i<8;i++){W.dt=1/30;W.t+=1/30;U.zeit.value=W.t;for(const f of (W.raum||W).takt)f(1/30)}};
  const lager=()=>Object.fromEntries(['stoffmon3d-salzhafen','stoffmon3d-kolbenhausen','stoffmon3d-pflege'].map(k=>[k,JSON.parse(localStorage.getItem(k))]));
  const offers=a=>({m5:['Öl-Wasser'],oelgemisch:['Öl-Wasser']}[a]);
  window.mach=async([art,...a])=>{const aus=[];
   if(neu){
    const d=id=>spiel.dinge.find(x=>x.id===id),reden=async()=>{ // Saetze einsammeln, bis das Gespraech zu Ende ist
     let alt='';for(;;){await warte(20);schritt();if(O.tafel.classList.contains('an')){aus.push('TAFEL '+t($('#tafel h2'))+' | '+[...document.querySelectorAll('#tafel p')].map(t).join(' '));$('#tafel .voll').click();continue}if(!O.rede.classList.contains('an'))return;const s=t(O.rede.querySelector('p'));if(s!==alt){alt=s;aus.push(s)}O.rede.click();await warte(120)}};
    if(art==='rede'){let fertig=false;const q=spiel.tu(d(a[0]));Promise.resolve(q).then(()=>{fertig=true});await bis(()=>O.rede.classList.contains('an')||fertig,'Rede');while(!fertig){await reden();await warte(30);schritt()}}
    if(art==='mon'){let fertig=false;Promise.resolve(spiel.tu(d(a[0]))).then(()=>{fertig=true});await bis(()=>O.fang.classList.contains('an'),'Fang');
     for(const x of a.slice(1)){if(x==='weg'){$('#fang [data-f]').click();aus.push([...document.querySelectorAll('#fang .melde')].map(t));continue}const b=[...document.querySelectorAll('#fang [data-i]')].find(b=>b.dataset.i.includes(x)||offers(x)?.some(y=>t(b).includes(y)));if(!b){aus.push('FEHLT '+x+' in '+[...document.querySelectorAll('#fang [data-i]')].map(b=>b.dataset.i));continue}b.click();await warte(60);await bis(()=>!O.fang.classList.contains('wartet'),'Futter');aus.push([...document.querySelectorAll('#fang .melde')].map(t))}
     const g=$('#fang [data-w]');if(g)g.click();else $('#fang [data-f]').click(),$('#fang [data-w]').click();await bis(()=>fertig,'Fang zu Ende')}
    if(art==='labor'){let fertig=false,q=(O.labor.hidden?spiel.tu(d('labor')):(O.labor.click(),null));await bis(()=>O.lab?.classList.contains('da')&&O.blende.style.opacity==='0','Labor');
     for(const x of a){const e=$('#'+(x==='los'?'l2-run':x));if(!e&&x.startsWith('l2m')&&$('#lab-liste')){$('#lab-liste').click()}const e2=$('#'+(x==='los'?'l2-run':x));if(!e2){aus.push('FEHLT '+x);continue}e2.click();if(x==='los'){await bis(()=>!labor.laeuft,'Versuch')}aus.push([x,...[...document.querySelectorAll('#lab .melde')].map(t),...[...document.querySelectorAll('#lab [id^=ves-] span')].map(e=>e.firstChild.textContent)])}
     $('#lab-zu').click();await bis(()=>!labor.an,'hinaus');for(let i=0;i<4;i++){await reden();await bis(()=>O.blende.style.opacity==='0','Blende');await warte(450);schritt()}}
   }else{
    const d=id=>K.actors.find(x=>x.id===id),reden=async()=>{while($('#modal').open){const s=[...document.querySelectorAll('#panel p')].map(t).join(' ');aus.push(s);[...document.querySelectorAll('#panel button')][0].click();await warte(20)}};
    if(art==='rede'){K.meet(d(a[0]));await reden()}
    if(art==='mon'){K.meet(d(a[0]));await warte(20);
     for(const x of a.slice(1)){if(x==='weg'){$('#enc-flee').click();aus.push([...document.querySelectorAll('#lab .msg.info,#lab .msg.ok,#lab .msg.bad')].map(t));continue}const b=[...document.querySelectorAll('#lab [id^=off-]')].find(b=>b.id.includes(x)||offers(x)?.some(y=>t(b).includes(y)));if(!b){aus.push('FEHLT '+x+' in '+[...document.querySelectorAll('#lab [id^=off-]')].map(b=>b.id.slice(4)));continue}b.click();aus.push([...document.querySelectorAll('#lab .msg.info,#lab .msg.ok,#lab .msg.bad')].map(t))}
     const g=$('#enc-end');if(g)g.click();else $('#enc-flee').click(),$('#enc-end').click()}
    if(art==='labor'){Trenn.open();for(const x of a){const e=$('#'+(x==='los'?'l2-run':x));if(!e){aus.push('FEHLT '+x);continue}e.click();aus.push([x,...[...document.querySelectorAll('#lab .msg.info,#lab .msg.ok,#lab .msg.bad')].map(t),...[...document.querySelectorAll('#lab [id^=ves-]')].map(e=>t(e).replace(/^Gefäß \d+: /,'').replace(/ \((Reinstoff|Gemisch)\)$/,''))])}
     await warte(150);const m=$('#c2end-on');if(m){aus.push('TAFEL '+t($('#lab h2')||m.closest('.win'))+' | '+[...document.querySelectorAll('#lab .lead')].map(t).join(' '));m.click()}else document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape'}))}
   }
   return{aus,lager:lager()}}},neu);
 const log=[];for(const s of PLAN){try{const r=await Promise.race([p.evaluate(s=>mach(s),s),new Promise((_,n)=>setTimeout(()=>n(Error('Schritt dauert zu lange')),80000))]);log.push({s,...r});console.log(WELT,z(),s.slice(0,2).join(' '))}catch(e){console.log(WELT,'SCHRITT-FEHLER',s.join(' '),e.message.slice(0,400));await p.screenshot({path:`durch_${WELT}_fehler.png`});log.push({s,fehler:e.message.slice(0,300)});break}finally{fs.writeFileSync(`durch_${WELT}${TEIL}.json`,JSON.stringify(log))}}
 await b.close();process.exit(0)})().catch(e=>{console.log('ABBRUCH',e.message.slice(0,600));process.exit(1)});
