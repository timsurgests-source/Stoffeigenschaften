// Spielt alle 19 Auftraege vom neuen Spiel bis zum Abzeichen durch, mit den Knoepfen, die auch ein Mensch drueckt (ohne zu zeichnen). Danach Truhen, Alltagsfunde, Fang und alle Leute.
//   Q='&ohne=wasser,scan,baum,gras,pfuetzen' S=.2 L_=20000 node bau/pruefung/stueck.js 390 720 0 "durch|0|$(cat bau/pruefung/durch.js)"
const K=A.B,DOK=()=>A.core.contentDocument,ui=()=>K.ui(),ev=s=>K.ev(s),P=[],t00=performance.now(),sag=(...l)=>{P.push(((performance.now()-t00)/1000).toFixed(0)+' s  '+l.join(' '))};let fehler=0;const falsch=(...l)=>{fehler++;sag('!!! ',...l)};
B.kette.render=()=>{};W.R.render=()=>{};W.R.compute=()=>{};labor.warm=true;
const k=id=>{const e=DOK().getElementById(id);if(!e)throw Error('fehlt im Kern: '+id+' | '+wo());if(e.disabled)throw Error('gesperrt: '+id);e.click()},da=id=>!!DOK().getElementById(id),opt=(vor_,wahr)=>{const b=[...DOK().querySelectorAll('[id^="'+vor_+'"]')].find(b=>b.textContent.trim()===wahr);if(!b)throw Error('Antwort fehlt: '+wahr);b.click()};
const text=()=>[...DOK().querySelectorAll('.win .msg')].map(m=>m.textContent.trim()).join(' / ').slice(0,150);
const ergebnis=async()=>{for(let i=0;i<4;i++){vor(.05);await pause(10)}};
const stern=()=>spiel.dinge.find(d=>d.auf&&!A.wartet(d))?.id||'-',offen=()=>ev("TASKS4.find(t=>t.ch===Math.min(c4Ch(),5)&&!c4Done(t.id))?.id||'fertig'"),erledigt=()=>ev("TASKS4.filter(t=>c4Done(t.id)).length");
// Gespraech weiterklicken, bis ein Fenster aufgeht oder nichts mehr offen ist
const reden=async()=>{const t=[];for(;;){if(K.rede()){const s=K.rede().lines[K.rede().i].t;if(t.at(-1)!==s)t.push(s);K.a();continue}await ergebnis();if(!K.rede())return t}};
const start=async id=>{const r={fertig:false};spiel.tu(stell(id)).then(()=>{r.fertig=true},e=>falsch('bei',id,e.message));await warteAuf(()=>O.offen(),9000,'Ansprechen '+id);r.t=await reden();return r};
const schluss=async r=>{for(let i=0;i<9&&K.fenster();i++){k('win-close');await ergebnis()}await reden();if(K.fenster())falsch('Fenster bleibt offen',wo());await warteAuf(()=>!K.busy(),9000,'Kern ruht');if(r)await warteAuf(()=>r.fertig,9000,'Ende des Gespraechs');await ergebnis()};
const reise=async()=>{ // nach dem Schliessen: laeuft eine Kapitelszene?
 await ergebnis();vor(.4);if(!spiel.fahrt&&O.blende.style.opacity!=='1'&&ev('c4Ch()')<=stadt.info.kap)return;const n=stadt.info.kap,t=performance.now();await warteAuf(()=>spiel.fahrt,9000,'Szene beginnt');let s=0;while(spiel.fahrt||O.blende.style.opacity==='1'){vor(.2);s+=.2;await pause(6);if(s>90)throw Error('Szene endet nicht')}
 await warteAuf(()=>O.offen()||O.hud.classList.contains('an'),9000,'nach der Szene');const f=K.fenster()||'',z=await reden();sag('   Szene',n,'->',stadt.info.kap,'gespielte Zeit',s.toFixed(0)+' s,','danach:',f?'Fenster '+f:z.map(q=>q.slice(0,60)).join(' | ')||'nichts');if(stadt.info.kap!==Math.min(ev('c4Ch()'),6))falsch('Stadt zeigt Kapitel',stadt.info.kap)};
const frage=async()=>{const q=ui().q4;while(q.phase!=='end'){k('q4o'+q.qs[q.i].a);k('q4-next')}const t=text();k('q4-done');return t};
const L={
 luft4(){k('lu-0-0');k('lu-chk');const a=text();for(let i=0;i<4;i++)k(`lu-${i}-${i}`);k('lu-chk');k('luq-1');for(let i=0;i<4;i++)k('luq-0');const t=text();k('lu-ok');return a+' || '+t},
 sort4(){const r=[];for(const n of [0,1]){k('so4-'+n);const so=ui().so4;while(so.phase!=='end'){k('so4k-'+so.cards[so.i].k);k('so4-next')}r.push(text());k('so4-back')}return r.join(' || ')},
 oxid4(){const o=ui().ox4;while(o.phase!=='end'){const t=o.tasks[o.i];k('ox4a-Sauerstoff');k('ox4b-'+t.ox.replace(/[^a-z]/gi,''));k('ox4-chk');k('ox4-next')}return text()},
 async nw4(){const r=[];for(const [id,g] of [['glimm','Sauerstoff'],['knall','Wasserstoff'],['kalk','Kohlenstoffdioxid'],['watesmo','Wasser']]){k('nwd-'+id);await pause(60);K.ueberspringen();await pause(60);k('nwq-'+g);r.push(text());k('back3')}
  k('nw-t2');k('nwp-new');for(let n=0;n<3;n++){const T={glimm:'sauerstoff',knall:'wasserstoff',kalk:'co2'};let gas='stickstoff';for(const t in T){k('nwp-'+t);await pause(60);K.ueberspringen();await pause(60);const p=ui().nw.pr;if(ev('GAS4')[p.g][t]){gas=T[t];break}}k('nwn-'+gas);r.push(text());k('nwp-new')}return r.join(' || ')},
 atom4(){const q=ev('ATOMQ4'),r=[];q.forEach((x,i)=>{k('at-'+x.id);k('ato-'+x.a);r.push(text().slice(0,30));k('back3')});return r.join(' | ')},
 eins4(){const r=[];for(const s of ev('EINS4')){k('ei-'+s.id);k('eia-'+s.act.findIndex(a=>!a[1]));k('eia-'+s.act.findIndex(a=>a[1]));k('eiw-'+s.why.findIndex(a=>a[1]==='fakt'));r.push(text().slice(0,40));k('back3')}return r.join(' | ')},
 enrat4(){ev('ENRAT4').forEach((s,i)=>k(`er-${i}-${s[1]}`));k('er-chk');k('erq-0');const t=text();k('er-ok');return t},
 phlogo(){const p=ui().ph;while(p.phase==='run'){k('ph-o'+p.opts.findIndex(o=>o[1]==='f'))}const t=text();return t}
};
// Versuche im 3D-Labor: durch die Tuer, vermuten, starten, laufen lassen, deuten (einmal erst falsch), hinaus
const versuche=async(l,ab)=>{
 let r=null;if(ab)ab();else{const d=stell('brennlabor');spiel.tu(d).catch(e=>falsch('Labortuer',e.message))}await warteAuf(()=>labor.an&&O.lab.classList.contains('da')&&O.blende.style.opacity==='0',60000,'Labor offen');vor(.5);
 for(const id of l){const u=ui();k('x4-'+id);await ergebnis();if(u.l4.phase==='safety'){const s=ev('SAFE3').hot.ok;u.l4.sOpts.forEach((t,i)=>{if(s.includes(t))k('sf4-'+i)});k('sf4-ok');sag('   Sicherheit',u.l4.phase)}
  const e=K.versuche().find(e=>e.id===id);k('pd4-'+e.predOk);await ergebnis();k('l4-run');await warteAuf(()=>u.l4.p>.02||u.l4.phase!=='run',9000,'Versuch laeuft');const lief=labor.laeuft;K.ueberspringen();await warteAuf(()=>u.l4.phase==='obs',9000,'Beobachtung');vor(.3);k('l4-deut');await ergebnis();
  e.deut.forEach((d,n)=>opt(`dt4-${n}-`,d[1][1]));k('l4-check');const f=text();e.deut.forEach((d,n)=>opt(`dt4-${n}-`,d[1][0]));k('l4-check');await ergebnis();sag('   Versuch',id,lief?'':'(lief nicht in 3D)',u.l4.phase,'|',f.slice(0,40),'|',text().slice(0,90));if(u.l4.phase!=='done')falsch('Versuch nicht fertig',id);k('l4-more')}
 klick('#lab-zu');await warteAuf(()=>!labor.an&&O.blende.style.opacity==='0'||spiel.fahrt,20000,'aus dem Labor');await ergebnis();const h=spiel.held.pos;if(!spiel.frei_(h.x,h.z))falsch('steht nach dem Labor gesperrt',h.x,h.z)};
const auftrag_=async(name,f)=>{const o=offen(),s=stern(),n=erledigt();try{const t=await f();await reise();sag(name,'| offen war',o,'| Stern',s,'| erledigt',n,'->',erledigt(),'| Kapitel',ev('c4Ch()'),'|',t||'','| naechster',offen(),stern())}catch(e){falsch(name,e.message);throw Error(P.join('\n'))}};
const mit=(id,win,knopf)=>async()=>{const r=await start(id);if(knopf!=null){if(K.fenster()!=='svc4')throw Error('kein Auswahlfenster: '+wo());k('svc4-'+knopf);await ergebnis()}if(K.fenster()!==win)throw Error('falsches Fenster '+K.fenster()+' statt '+win);if(win==='oxid4'&&!ui().ox4)k('ox4-go');await ergebnis();const t=await (win==='quiz4'?frage():L[win]());await ergebnis();await schluss(win==='phlogo'?null:r);return(r.t.length?r.t.length+' Saetze, ':'')+t};
// ---------- los: neues Spiel ----------
await warteAuf(()=>O.tafel.classList.contains('an'),9000,'Namensfrage');document.getElementById('wername').value='Test';klick('#tafel .voll');await ergebnis();sag('Anfang:',(await reden()).map(t=>t.slice(0,70)).join(' | '));await ergebnis();sag('dann:',wo().slice(0,90));await zu();
await auftrag_('Feo',async()=>{const r=await start('feo');await schluss(r);return r.t.length+' Saetze'});
await auftrag_('Lu',mit('lu','luft4'));
await auftrag_('Labor 1',()=>versuche(['kerzeglas','zerteil','zuend']));
await auftrag_('Elementa',mit('elementa','sort4'));
await auftrag_('Labor 2',()=>versuche(['magnesium','eisenwolle']));
await auftrag_('Oxid-Schmiede',mit('oskar','oxid4',1));
await auftrag_('Gustav Nachweise',mit('gustav','nw4',0));
await auftrag_('Labor 3 ueber Oskar',async()=>{const r=await start('oskar');await versuche(['kohle'],()=>k('svc4-0'))});
await auftrag_('Gustav Pruefung',mit('gustav','quiz4',1));
await auftrag_('Labor 4 ueber den Knopf',()=>versuche(['waage_eisen','waage_kerze'],()=>{if(O.labor.hidden)falsch('Laborknopf fehlt');O.labor.click()}));
await auftrag_('Dalia Werkstatt',mit('dalia','atom4',0));
await auftrag_('Dalia Pruefung',mit('dalia','quiz4',1));
await auftrag_('Labor 5',()=>versuche(['analyse','synthese']));
await auftrag_('Wanda Energie-Rat',mit('wanda','enrat4',1));
await auftrag_('Fred Einsaetze',mit('fred','eins4'));
await auftrag_('Feo Pruefung',mit('feo','quiz4'));
await auftrag_('Dr. Phlogo',async()=>{const r=await start('phlogo');if(K.fenster()!=='phlogo')throw Error('kein Streitgespraech: '+wo());const t=L.phlogo();k('ph-end');await ergebnis();return t+' | danach '+(K.fenster()||'-')});
sag('Ende: Fenster',K.fenster()||'-','| Abzeichen',K.S().c4.medal,'| Kugeli',+K.inTeam('kugeli'),'Oxygenia',+K.inTeam('oxygenia'),'| Zeit',W.zeit,'| Stadt',stadt.info.kap);
if(K.fenster()==='c4end'){k('c4end-on');await ergebnis()}await zu();sag('Auftragszeile:',document.querySelector('#auftrag')?.innerText.replace(/\s+/g,' ')||O.hud.innerText.replace(/\s+/g,' ').slice(0,160),'| Anzeige an',O.hud.classList.contains('an'));
return 'Fehler: '+fehler+'\n'+P.join('\n');
