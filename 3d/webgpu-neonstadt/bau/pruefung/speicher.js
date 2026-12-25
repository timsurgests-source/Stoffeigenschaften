// Bleibt der Spielstand erhalten?  node bau/pruefung/speicher.js
// Neue Stadt -> neu laden -> bisherige 3D-Stadt (welt.html?w=6) -> dort etwas aendern -> zurueck in die neue Stadt. Ueberall muss derselbe Stand da sein.
const srv=require('./srv'),{chromium}=require('playwright');
(async()=>{const b=await chromium.launch({channel:'chromium',args:['--enable-unsafe-webgpu','--use-webgpu-adapter=swiftshader','--use-vulkan=swiftshader','--enable-features=Vulkan','--use-angle=vulkan','--enable-unsafe-swiftshader']});
 const cx=await b.newContext({viewport:{width:390,height:720},reducedMotion:'reduce',hasTouch:true}),ad=await srv(),t0=Date.now(),z=()=>((Date.now()-t0)/1000).toFixed(0)+' s';let schlecht=0;
 const NEU='/3d/webgpu-neonstadt/index.html?test=1&spiel=1&px=1&s=.3&stufe=0&dbg=1',ALT='/3d/welt.html?w=6&dbg=1';
 const auf=async adr=>{const p=await cx.newPage();p.on('pageerror',e=>{schlecht++;console.log('FEHLER',adr.slice(4,28),e.message.slice(0,200))});await p.goto(ad+adr);
  await p.waitForFunction(()=>window.FEHLER||[...document.querySelectorAll('iframe')].some(f=>f.contentWindow?.B3D?.ev&&f.contentWindow.B3D.S().team),null,{timeout:80000});return p};
 const ev=(p,s)=>p.evaluate(s=>[...document.querySelectorAll('iframe')].find(f=>f.contentWindow?.B3D).contentWindow.B3D.ev(s),s);
 const lies=p=>ev(p,`JSON.stringify({c6:S.c6,team:S.team,caught:S.caught,name:S.name,kapitel:c6Ch()})`).then(JSON.parse),lager=p=>p.evaluate(()=>Object.keys(localStorage).sort().map(k=>k+' '+localStorage.getItem(k).length).join(', '));
 const kurz=s=>`Kapitel ${s.kapitel}, Versuche ${Object.keys(s.c6.ex||{}).length}, Kartei ${Object.keys(s.c6.kart||{}).length}, Team ${s.team.map(m=>m.sp+' '+m.lvl).join(' / ')}`;
 const gleich=(wo,a,c)=>{const n=['c6','team','caught','name'].filter(k=>JSON.stringify(a[k])!==JSON.stringify(c[k]));if(n.length)schlecht++;console.log(wo+':',n.length?'ANDERS '+n:'gleich',z(),'|',kurz(c))};
 let p=await auf(NEU);await ev(p,`(()=>{const c=S.c6,q=c.p,x=l=>l.forEach(r=>{c.ex[r]=1;EXP6_BY[r].kart.forEach(k=>c.kart[k]=1)});c.arrived=1;q.met|=1;x(['schneiden','natrium_wasser','drei_wasser','flamme','halogene']);q.bossA=1;q.sort=1;S.started=true;S.name='Test';if(!S.team.some(m=>m.sp==='neoni'))addMon('neoni');S.team.at(-1).lvl=3;c.chSeen=2;c.news=[];save()})()`);
 const s1=await lies(p);console.log('gesetzt in der neuen Stadt',z(),'|',kurz(s1),'|',await lager(p));await p.close();
 p=await auf(NEU);gleich('neue Stadt neu geladen',s1,await lies(p));await p.close();
 p=await auf(ALT);await p.waitForTimeout(1500);gleich('bisherige 3D-Stadt',s1,await lies(p));await ev(p,`(()=>{S.c6.p.nutz=1;S.c6.ex.nacl=1;S.c6.kart.natriumchlorid=1;S.team.at(-1).lvl=4;save()})()`);const s2=await lies(p);await p.close();
 p=await auf(NEU);gleich('wieder in der neuen Stadt',s2,await lies(p));console.log(await lager(p));await b.close();console.log(schlecht?'NICHT IN ORDNUNG':'alles in Ordnung');process.exit(schlecht?1:0)})().catch(e=>{console.log('ABBRUCH',e.message.slice(0,400));process.exit(2)});
