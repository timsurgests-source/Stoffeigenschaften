// Spielt alle 23 Auftraege vom neuen Spiel bis zum Abzeichen durch, mit den Knoepfen, die auch ein Mensch drueckt (ohne zu zeichnen).
//   Q='&ohne=wasser,scan,baum,gras,pfuetzen' S=.2 L_=20000 node bau/pruefung/stueck.js 390 720 0 "durch|0|$(cat bau/pruefung/durch.js)"
const K=A.B,DOK=()=>A.core.contentDocument,ui=()=>K.ui(),ev=s=>K.ev(s),P=[],t00=performance.now(),sag=(...l)=>{P.push(((performance.now()-t00)/1000).toFixed(0)+' s  '+l.join(' '))};let fehler=0;const falsch=(...l)=>{fehler++;sag('!!! ',...l)};
B.kette.render=()=>{};W.R.render=()=>{};W.R.compute=()=>{};labor.warm=true;
const k=id=>{const e=DOK().getElementById(id);if(!e)throw Error('fehlt im Kern: '+id+' | '+wo());if(e.disabled)throw Error('gesperrt: '+id);e.click()},opt=(vor_,wahr)=>{const b=[...DOK().querySelectorAll('[id^="'+vor_+'"]')].find(b=>b.textContent.trim()===wahr);if(!b)throw Error('Antwort fehlt: '+wahr);b.click()};
const text=()=>[...DOK().querySelectorAll('.win .msg')].map(m=>m.textContent.trim()).join(' / ').slice(0,150);
const ergebnis=async()=>{for(let i=0;i<4;i++){vor(.05);await pause(10)}};
const stern=()=>spiel.dinge.find(d=>d.auf&&!A.wartet(d))?.id||'-',offen=()=>ev("TASKS7.find(t=>t.ch===Math.min(c7Ch(),5)&&!c7Done(t.id))?.id||'fertig'"),erledigt=()=>ev("TASKS7.filter(t=>c7Done(t.id)).length");
// Gespraech weiterklicken, bis ein Fenster aufgeht oder nichts mehr offen ist
const reden=async()=>{const t=[];for(;;){if(K.rede()){const s=K.rede().lines[K.rede().i].t;if(t.at(-1)!==s)t.push(s);K.a();continue}await ergebnis();if(!K.rede())return t}};
const start=async id=>{const r={fertig:false};spiel.tu(stell(id)).then(()=>{r.fertig=true},e=>falsch('bei',id,e.message));await warteAuf(()=>O.offen(),9000,'Ansprechen '+id);r.t=await reden();return r};
const schluss=async r=>{for(let i=0;i<9&&K.fenster();i++){k('win-close');await ergebnis()}await reden();if(K.fenster())falsch('Fenster bleibt offen',wo());await warteAuf(()=>!K.busy(),9000,'Kern ruht');if(r)await warteAuf(()=>r.fertig,9000,'Ende des Gespraechs');await ergebnis()};
const reise=async()=>{ // nach dem Schliessen: laeuft eine Kapitelszene?
 await ergebnis();vor(.4);if(!spiel.fahrt&&O.blende.style.opacity!=='1'&&ev('c7Ch()')<=stadt.info.kap)return;const n=stadt.info.kap;await warteAuf(()=>spiel.fahrt,9000,'Szene beginnt');let s=0;while(spiel.fahrt||O.blende.style.opacity==='1'){vor(.2);s+=.2;await pause(6);if(s>90)throw Error('Szene endet nicht')}
 await warteAuf(()=>O.offen()||O.hud.classList.contains('an'),9000,'nach der Szene');const f=K.fenster()||'',z=await reden();sag('   Szene',n,'->',stadt.info.kap,'gespielte Zeit',s.toFixed(0)+' s,','danach:',f?'Fenster '+f:z.map(q=>q.slice(0,60)).join(' | ')||'nichts');if(stadt.info.kap!==Math.min(ev('c7Ch()'),6))falsch('Stadt zeigt Kapitel',stadt.info.kap)};
const zahl=(id,von,bis)=>{for(let i=von;i<bis;i++)k(id+'-p')};
const L={
 quiz7(){const q=ui().q7;while(q.phase!=='end'){k('q7o'+q.qs[q.i].a);k('q7-next')}const t=text();k('q7-done');return t},
 sort7(n){k('so7-'+n);const so=ui().so7;while(so.phase!=='end'){k('so7k-'+so.cards[so.i].k);k('so7-next')}const t=text();k('so7-back');return t},
 ionen7(){for(const t of ev('ION7')){k('io-'+t.s);k('io-chk');if(ui().io.step!==1)falsch('Atom gilt schon als Ion',t.s);for(let i=0;i<Math.abs(t.d);i++)k(t.d<0?'io-ab':'io-auf');k('io-chk');k('ion-1');k('ion-0');P.push('      '+text().slice(0,90));k('back3')}return ev('S.c7.p.ionen').toString(2)},
 formel7(){let t='';for(const [i,f] of ev('FORM7').entries()){k('fo-'+i);const g=(a,b)=>b?g(b,a%b):a,d=g(f.kq,f.aq);zahl('foK',1,f.aq/d);zahl('foA',1,f.kq/d);k('fo-chk');k('fof-1');k('fof-0');t=text();k('back3')}return t},
 gleich7(){let t='';for(const [i,g] of ev('GL7').entries()){k('gl-'+i);k('gl-chk');g.c.forEach((v,j)=>zahl('glC'+j,1,v));k('gl-chk');if(!ui().gl.done)falsch('Gleichung nicht fertig',g.name);t=text();k('back3')}return t},
 step7(){const S7=ev(`STEP7['${ui().sp7.k}']`);let t='';for(const a of S7.tasks){k('sp7-'+a.id);a.steps.forEach((_,i)=>{if(!i)k('spo-1');k('spo-0')});t=text();k('back3')}return t.slice(-110)},
 rat7(){ev('RAT7').forEach((r,i)=>k('ra-'+i+'-'+r[1]));k('ra-chk');k('raq-1');k('raq-0');const t=text();k('ra-ok');return t},
 kons7(){let t='';for(const s of ev('ENTS7')){k('k7-'+s.id);k('k7a-'+s.act.findIndex(a=>!a[1]));k('k7a-'+s.act.findIndex(a=>a[1]));k('k7w-'+s.why.findIndex(a=>a[1]==='meinung'));k('k7w-'+s.why.findIndex(a=>a[1]==='fakt'));t=text();k('back3')}return t},
 salv7(){const v=ui().sv;let n=0;while(v.phase==='run'&&n++<9)k('sv-o'+v.opts.findIndex(o=>o[1]==='f'));return v.phase+' '+text()}
};
// Versuche im 3D-Labor: durch die Tuer, vermuten, starten, laufen lassen, deuten (einmal erst falsch), hinaus
const versuche=async(l,ab)=>{
 if(ab)ab();else{const d=stell('salzlabor');spiel.tu(d).catch(e=>falsch('Labortuer',e.message))}await warteAuf(()=>labor.an&&O.lab.classList.contains('da')&&O.blende.style.opacity==='0',60000,'Labor offen');vor(.5);
 for(const id of l){const u=ui();if(u.l7.phase==='list')k('x7-'+id);await ergebnis();const e=K.versuche().find(e=>e.id===id);if(u.l7.phase==='safety'){const s=ev('SAFE3')[e.hot?'hot':'cold'].ok;u.l7.sOpts.forEach((t,i)=>{if(s.includes(t))k('sf7-'+i)});k('sf7-ok')}
  k('pd7-'+e.predOk);await ergebnis();await warteAuf(()=>O.blende.style.opacity==='0',30000,'Ortswechsel');k('l7-run');await warteAuf(()=>u.l7.p>.02||u.l7.phase!=='run',20000,'Versuch laeuft');const lief=labor.laeuft;K.ueberspringen();await warteAuf(()=>u.l7.phase==='obs',9000,'Beobachtung');vor(.3);k('l7-deut');await ergebnis();
  e.deut.forEach((d,n)=>opt(`dt7-${n}-`,d[1][1]));k('l7-check');const f=text();e.deut.forEach((d,n)=>opt(`dt7-${n}-`,d[1][0]));k('l7-check');await ergebnis();sag('   Versuch',id,lief?'':'(lief nicht in 3D)',u.l7.phase,'|',f.slice(0,40),'|',text().slice(0,90));if(u.l7.phase!=='done')falsch('Versuch nicht fertig',id);k('l7-more');await ergebnis()}
 await warteAuf(()=>O.blende.style.opacity==='0',30000,'Blende');klick('#lab-zu');await warteAuf(()=>!labor.an&&O.blende.style.opacity==='0'||spiel.fahrt,20000,'aus dem Labor');await ergebnis();const h=spiel.held.pos;if(!spiel.frei_(h.x,h.z))falsch('steht nach dem Labor gesperrt',h.x,h.z)};
const auftrag_=async(name,f)=>{const o=offen(),s=stern(),n=erledigt();try{const t=await f();await reise();sag(name,'| offen war',o,'| Stern',s,'| erledigt',n,'->',erledigt(),'| Kapitel',ev('c7Ch()'),'|',t||'','| naechster',offen(),stern())}catch(e){falsch(name,e.message);throw Error(P.join('\n'))}};
const mit=(id,win,knopf,mehr)=>async()=>{const r=await start(id);if(knopf!=null){if(K.fenster()!=='svc7')throw Error('kein Auswahlfenster: '+wo());k('svc7-'+knopf);await ergebnis()}if(K.fenster()!==win)throw Error('falsches Fenster '+K.fenster()+' statt '+win);const t=await L[win](mehr);await ergebnis();await schluss(r);return(r.t.length?r.t.length+' Saetze, ':'')+t};
const lab=(id,knopf,l)=>async()=>{await start(id);await versuche(l,()=>k('svc7-'+knopf))};
// ---------- los: neues Spiel ----------
await warteAuf(()=>O.tafel.classList.contains('an'),9000,'Namensfrage');document.getElementById('wername').value='Test';klick('#tafel .voll');await ergebnis();sag('Anfang:',(await reden()).map(t=>t.slice(0,70)).join(' | '));await ergebnis();sag('dann:',wo().slice(0,90));await zu();
await auftrag_('Halina',async()=>{const r=await start('halina');await schluss(r);return r.t.length+' Saetze'});
await auftrag_('Labor durch die Tuer',()=>versuche(['kristalle']));
await auftrag_('Labor ueber Kris',lab('kris',0,['leitfest','schmelze']));
await auftrag_('Kris Stufe 1',mit('kris','sort7',1,0));
await auftrag_('Kris Pruefung',mit('kris','quiz7',2));
await auftrag_('Ina Ionenschmiede',mit('ina','ionen7',0));
await auftrag_('Ina Natrium und Chlor',lab('ina',1,['nacl7']));
await auftrag_('Ina Energie',mit('ina','step7',2));
await auftrag_('Ina Pruefung',mit('ina','quiz7',3));
await auftrag_('Gitta Hammer',lab('gitta',0,['hammer']));
await auftrag_('Gitta Formeln',mit('gitta','formel7',1));sag('Leiti im Team',+K.inTeam('leiti'));
await auftrag_('Gitta Gleichungen',mit('gitta','gleich7',2));
await auftrag_('Kris Stufe 2',mit('kris','sort7',1,1));
await auftrag_('Gitta Pruefung',mit('gitta','quiz7',3));
await auftrag_('Konrad Waage',lab('konrad',0,['mgwaage']));
await auftrag_('Konrad Verhaeltnis',mit('konrad','step7',1));
await auftrag_('Sola Eindampfen',lab('sola',0,['eindampf']));
await auftrag_('Sola Gehalt',mit('sola','step7',1));
await auftrag_('Sola Pruefung',mit('sola','quiz7',2));
await auftrag_('Mina Etiketten',mit('mina','step7',0));
await auftrag_('Bernd Salz-Rat',mit('bernd','rat7',0));
await auftrag_('Bernd Salz-Alltag',mit('bernd','kons7',1));
await auftrag_('Bernd Salz auf Eis (Zusatz)',lab('bernd',2,['streusalz']));
await auftrag_('Halina Salzmeister-Pruefung',mit('halina','quiz7'));
await auftrag_('Salvatore',async()=>{const r=await start('salvatore');if(K.fenster()!=='salv7')throw Error('kein Streitgespraech: '+wo());const t=L.salv7();k('sv-end');await ergebnis();return t+' | danach '+(K.fenster()||'-')});
sag('Ende: Fenster',K.fenster()||'-','| Abzeichen',K.S().c7.medal,'| Leiti',+K.inTeam('leiti'),'Halitor',+K.inTeam('halitor'),'| Kartei',K.stand().kart+'/'+K.stand().kartN,'| Zeit',W.zeit,'| Stadt',stadt.info.kap);
if(K.fenster()==='c7end'){k('c7end-on');await ergebnis()}await zu();sag('Auftragszeile:',document.querySelector('#auftrag')?.innerText.replace(/\s+/g,' ')||O.hud.innerText.replace(/\s+/g,' ').slice(0,160),'| Anzeige an',O.hud.classList.contains('an'));
return 'Fehler: '+fehler+'\n'+P.join('\n');
