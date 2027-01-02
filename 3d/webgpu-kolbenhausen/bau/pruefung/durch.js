// Spielt alle 21 Auftraege vom neuen Spiel bis zum Abzeichen durch, mit den Knoepfen, die auch ein Mensch drueckt (ohne zu zeichnen). Danach Truhen, Alltagsfunde, Fang und alle Leute.
//   Q='&ohne=wasser,scan,baum,gras,pfuetzen' S=.2 L_=20000 node bau/pruefung/stueck.js 390 720 0 "durch|0|$(cat bau/pruefung/durch.js)"
const K=A.B,DOK=()=>A.core.contentDocument,ui=()=>K.ui(),ev=s=>K.ev(s),P=[],t00=performance.now(),sag=(...l)=>{P.push(((performance.now()-t00)/1000).toFixed(0)+' s  '+l.join(' '))};let fehler=0;const falsch=(...l)=>{fehler++;sag('!!! ',...l)};
B.kette.render=()=>{};W.R.render=()=>{};W.R.compute=()=>{};labor.warm=true;
const k=id=>{const e=DOK().getElementById(id);if(!e)throw Error('fehlt im Kern: '+id+' | '+wo());if(e.disabled)throw Error('gesperrt: '+id);e.click()},da=id=>!!DOK().getElementById(id),opt=(vor_,wahr)=>{const b=[...DOK().querySelectorAll('[id^="'+vor_+'"]')].find(b=>b.textContent.trim()===wahr);if(!b)throw Error('Antwort fehlt: '+wahr);b.click()};
const text=()=>[...DOK().querySelectorAll('.win .msg')].map(m=>m.textContent.trim()).join(' / ').slice(0,150);
const ergebnis=async()=>{for(let i=0;i<4;i++){vor(.05);await pause(10)}};
const stern=()=>spiel.dinge.find(d=>d.auf&&!A.wartet(d))?.id||'-',offen=()=>ev("TASKS5.find(t=>t.ch===Math.min(c5Ch(),5)&&!c5Done(t.id))?.id||'fertig'"),erledigt=()=>ev("TASKS5.filter(t=>c5Done(t.id)).length");
// Gespraech weiterklicken, bis ein Fenster aufgeht oder nichts mehr offen ist
const reden=async()=>{const t=[];for(;;){if(K.rede()){const s=K.rede().lines[K.rede().i].t;if(t.at(-1)!==s)t.push(s);K.a();continue}await ergebnis();if(!K.rede())return t}};
const start=async id=>{const r={fertig:false};spiel.tu(stell(id)).then(()=>{r.fertig=true},e=>falsch('bei',id,e.message));await warteAuf(()=>O.offen(),9000,'Ansprechen '+id);r.t=await reden();return r};
const schluss=async r=>{for(let i=0;i<9&&K.fenster();i++){k('win-close');await ergebnis()}await reden();if(K.fenster())falsch('Fenster bleibt offen',wo());await warteAuf(()=>!K.busy(),9000,'Kern ruht');if(r)await warteAuf(()=>r.fertig,9000,'Ende des Gespraechs');await ergebnis()};
const reise=async()=>{ // nach dem Schliessen: laeuft eine Kapitelszene?
 await ergebnis();vor(.4);if(!spiel.fahrt&&O.blende.style.opacity!=='1'&&ev('c5Ch()')<=stadt.info.kap)return;const n=stadt.info.kap,t=performance.now();await warteAuf(()=>spiel.fahrt,9000,'Szene beginnt');let s=0;while(spiel.fahrt||O.blende.style.opacity==='1'){vor(.2);s+=.2;await pause(6);if(s>90)throw Error('Szene endet nicht')}
 await warteAuf(()=>O.offen()||O.hud.classList.contains('an'),9000,'nach der Szene');const f=K.fenster()||'',z=await reden();sag('   Szene',n,'->',stadt.info.kap,'gespielte Zeit',s.toFixed(0)+' s,','danach:',f?'Fenster '+f:z.map(q=>q.slice(0,60)).join(' | ')||'nichts');if(stadt.info.kap!==Math.min(ev('c5Ch()'),6))falsch('Stadt zeigt Kapitel',stadt.info.kap)};
const frage=async()=>{const q=ui().q5;while(q.phase!=='end'){k('q5o'+q.qs[q.i].a);k('q5-next')}const t=text();k('q5-done');return t};
const L={
 sort5(n){k('so5-'+n);const so=ui().so5;while(so.phase!=='end'){k('so5k-'+so.cards[so.i].k);k('so5-next')}const t=text();k('so5-back');return t},
 reihe5(){for(const m of ev('REIHE5'))k('rh-'+m.id);k('rh-chk');ev('REIHE5').forEach((m,i)=>k(`rhc-${i}-${m.edel}`));k('rh-chk2');ev('REIHEQ5').forEach(()=>k('rhq-0'));const t=text();k('rh-ok');return t},
 plan5(){const r=[];for(const t of ev('PLAN5')){k('pl-'+t.id);k('plp-'+t.opts.at(-1).replace(/[^a-z]/gi,''));k('plp-'+t.opts[0].replace(/[^a-z]/gi,''));k('plh-0');k('ple-0');r.push(text().slice(0,60));k('back3')}return r.join(' | ')},
 kugel5(){const r=[];for(const q of ev('UEBQ5')){k('ku-'+q.id);k('kuo-1');k('kuo-'+q.a);r.push(text().slice(0,24));k('back3')}return r.join(' | ')},
 ofen5(){for(const s of ev('HOFEN5')){k('of-s-'+s.id);k('of-i-'+s.a)}k('of-chk');ev('HOFQ5').forEach(()=>k('ofq-0'));const t=text();k('of-ok');return t},
 zeit5(){ev('ZEIT5').forEach((z,i)=>k('zt-'+i));k('zt-chk');ev('ZEITQ5').forEach(()=>k('ztq-0'));const t=text();k('zt-ok');return t},
 recy5(){ev('RECY5').forEach((s,i)=>k(`rc-${i}-${s[1]}`));k('rc-chk');k('rcq-0');const t=text();k('rc-ok');return t},
 ents5(){const r=[];for(const s of ev(`ENTS5_SET('${ui().en5.set}')`)){k('en5-'+s.id);k('en5a-'+s.act.findIndex(a=>!a[1]));k('en5a-'+s.act.findIndex(a=>a[1]));k('en5w-'+s.why.findIndex(a=>a[1]==='fakt'));r.push(text().slice(0,40));k('back3')}return r.join(' | ')},
 aurel5(){const p=ui().au;while(p.phase==='run'){k('au-o'+p.opts.findIndex(o=>o[1]==='f'))}return text()}
};
// Versuche im 3D-Labor: durch die Tuer, vermuten, starten, laufen lassen, deuten (einmal erst falsch), hinaus
const versuche=async(l,ab)=>{
 let r=null;if(ab)ab();else{const d=stell('huettenlabor');spiel.tu(d).catch(e=>falsch('Labortuer',e.message))}await warteAuf(()=>labor.an&&O.lab.classList.contains('da')&&O.blende.style.opacity==='0',60000,'Labor offen');vor(.5);
 for(const id of l){const u=ui();if(u.l5.phase==='list')k('x5-'+id);await ergebnis();if(u.l5.phase==='safety'){const s=ev('SAFE3').hot.ok;u.l5.sOpts.forEach((t,i)=>{if(s.includes(t))k('sf5-'+i)});k('sf5-ok');sag('   Sicherheit',u.l5.phase)}
  const e=K.versuche().find(e=>e.id===id);k('pd5-'+e.predOk);await ergebnis();k('l5-run');await warteAuf(()=>u.l5.p>.02||u.l5.phase!=='run',9000,'Versuch laeuft');const lief=labor.laeuft;K.ueberspringen();await warteAuf(()=>u.l5.phase==='obs',9000,'Beobachtung');vor(.3);k('l5-deut');await ergebnis();
  e.deut.forEach((d,n)=>opt(`dt5-${n}-`,d[1][1]));k('l5-check');const f=text();e.deut.forEach((d,n)=>opt(`dt5-${n}-`,d[1][0]));k('l5-check');await ergebnis();sag('   Versuch',id,lief?'':'(lief nicht in 3D)',u.l5.phase,'|',f.slice(0,40),'|',text().slice(0,90));if(u.l5.phase!=='done')falsch('Versuch nicht fertig',id);k('l5-more')}
 klick('#lab-zu');await warteAuf(()=>!labor.an&&O.blende.style.opacity==='0'||spiel.fahrt,20000,'aus dem Labor');await ergebnis();const h=spiel.held.pos;if(!spiel.frei_(h.x,h.z))falsch('steht nach dem Labor gesperrt',h.x,h.z)};
const auftrag_=async(name,f)=>{const o=offen(),s=stern(),n=erledigt();try{const t=await f();await reise();sag(name,'| offen war',o,'| Stern',s,'| erledigt',n,'->',erledigt(),'| Kapitel',ev('c5Ch()'),'|',t||'','| naechster',offen(),stern())}catch(e){falsch(name,e.message);throw Error(P.join('\n'))}};
const mit=(id,win,knopf,mehr)=>async()=>{const r=await start(id);if(knopf!=null){if(K.fenster()!=='svc5')throw Error('kein Auswahlfenster: '+wo());k('svc5-'+knopf);await ergebnis()}if(K.fenster()!==win)throw Error('falsches Fenster '+K.fenster()+' statt '+win);const t=await (win==='quiz5'?frage():L[win](mehr));await ergebnis();await schluss(r);return(r.t.length?r.t.length+' Saetze, ':'')+t};
// ---------- los: neues Spiel ----------
await warteAuf(()=>O.tafel.classList.contains('an'),9000,'Namensfrage');document.getElementById('wername').value='Test';klick('#tafel .voll');await ergebnis();sag('Anfang:',(await reden()).map(t=>t.slice(0,70)).join(' | '));await ergebnis();sag('dann:',wo().slice(0,90));await zu();
await auftrag_('Mira',async()=>{const r=await start('mira');await schluss(r);return r.t.length+' Saetze'});
await auftrag_('Labor 1',()=>versuche(['silberoxid','cuo_heiss']));
await auftrag_('Sina Stufe 1',mit('sina','sort5',null,0));
await auftrag_('Labor 2',()=>versuche(['metalle','zink']));
await auftrag_('Jasper Metall-Reihe',mit('jasper','reihe5',0));
await auftrag_('Jasper Pruefung',mit('jasper','quiz5',1));
await auftrag_('Labor 3 ueber Hugo',async()=>{await start('hugo');await versuche(['cuo_c','cuo_fe','cuo_ag'],()=>k('svc5-0'))});
await auftrag_('Hugo Versuchsplaner',mit('hugo','plan5',1));
await auftrag_('Ada Modell-Werkstatt',mit('ada','kugel5',0));
await auftrag_('Sina Stufe 2',mit('sina','sort5',null,1));
await auftrag_('Ada Pruefung',mit('ada','quiz5',1));
await auftrag_('Otto Hochofen',mit('otto','ofen5',0));
await auftrag_('Labor 4 ueber den Knopf',()=>versuche(['thermit'],()=>{if(O.labor.hidden)falsch('Laborknopf fehlt');O.labor.click()}));
await auftrag_('Hedda Zeitstrahl',mit('hedda','zeit5'));
await auftrag_('Otto Pruefung',mit('otto','quiz5',1));
await auftrag_('Frida Magnesium-Versuch',async()=>{await start('frida');await versuche(['mgco2'],()=>k('svc5-0'))});
await auftrag_('Frida Einsaetze',mit('frida','ents5',1));
await auftrag_('Rudi Recycling-Rat',mit('rudi','recy5',0));
await auftrag_('Rudi Mein Konsum',mit('rudi','ents5',1));
await auftrag_('Mira Bergmeister-Pruefung',mit('mira','quiz5'));
await auftrag_('Aurelius',async()=>{const r=await start('aurelius');if(K.fenster()!=='aurel5')throw Error('kein Streitgespraech: '+wo());const t=L.aurel5();k('au-end');await ergebnis();return t+' | danach '+(K.fenster()||'-')});
sag('Ende: Fenster',K.fenster()||'-','| Abzeichen',K.S().c5.medal,'| Thermi',+K.inTeam('thermi'),'Aurix',+K.inTeam('aurix'),'| Kartei',K.stand().kart+'/'+K.stand().kartN,'| Zeit',W.zeit,'| Stadt',stadt.info.kap);
if(K.fenster()==='c5end'){k('c5end-on');await ergebnis()}await zu();sag('Auftragszeile:',document.querySelector('#auftrag')?.innerText.replace(/\s+/g,' ')||O.hud.innerText.replace(/\s+/g,' ').slice(0,160),'| Anzeige an',O.hud.classList.contains('an'));
return 'Fehler: '+fehler+'\n'+P.join('\n');
