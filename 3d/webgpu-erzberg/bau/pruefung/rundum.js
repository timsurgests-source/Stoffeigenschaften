// Spricht alles einmal an, was nicht zu den 21 Auftraegen gehoert: Leute, Liga-Trainer, Tueren, Schilder, Truhen, Alltagsfunde, Stoffmon (fangen und fuettern), Menues. Ohne zu zeichnen.
//   Q='&ohne=wasser,scan,baum,gras,pfuetzen' S=.2 L_=20000 node bau/pruefung/stueck.js 390 720 6 "rundum|0|$(cat bau/pruefung/rundum.js)"
const T0=performance.now(),K=A.B,DOK=()=>A.core.contentDocument,ui=()=>K.ui(),ev=s=>K.ev(s),P=[];let fehler=0;const sag=(...l)=>P.push(l.join(' ')),falsch=(...l)=>{fehler++;sag('!!! ',...l)};
B.kette.render=()=>{};W.R.render=()=>{};W.R.compute=()=>{};
const k=id=>{const e=DOK().getElementById(id);if(!e)throw Error('fehlt im Kern: '+id+' | '+wo());if(e.disabled)throw Error('gesperrt: '+id);e.click()},da=id=>!!DOK().getElementById(id);
const kurz=async(n=4)=>{for(let i=0;i<n;i++){vor(.05);await pause(10)}},box=()=>O.rede.classList.contains('an'),knoepfe=()=>[...O.rede.querySelectorAll('.wahl button:not(:disabled)')];
const reden=async()=>{const t=[];for(;;){if(K.rede()){const s=K.rede().lines[K.rede().i];if(t.at(-1)!==s.t)t.push(s.t);K.a();continue}await kurz();if(!K.rede())return t}};
// ansprechen, bis etwas offen ist; q wird erfuellt, wenn alles wieder zu ist
const an=async id=>{const d=stell(id),h={fertig:false};h.q=spiel.tu(d).then(()=>{h.fertig=true},e=>falsch(id,e.message));await warteAuf(()=>O.offen()||h.fertig,9000,'Ansprechen '+id);return h},aus=async(h,was)=>{await warteAuf(()=>h.fertig,9000,'Ende von '+was);await kurz();if(O.offen())falsch(was,'noch offen',wo());if(!O.hud.classList.contains('an'))falsch(was,'Anzeige bleibt weg');const b=W.kamera.position;if(![b.x,b.y,b.z].every(isFinite))falsch(was,'Kamera kaputt')};
const teil=async(name,f)=>{try{sag(name+':',await f()||'gut')}catch(e){falsch(name,e.message);await zu();const x=DOK().getElementById('du-quit');if(x)x.click()}};
// ---------- Leute, Tueren, Schilder ----------
for(const id of ['mira','aurelius','ben','lea'])await teil(id,async()=>{const h=await an(id),t=await reden();await aus(h,id);return t.join(' ').slice(0,110)});
for(const d of spiel.dinge.filter(d=>d.art==='tuer'&&d.id!=='huettenlabor'))await teil('Tuer '+d.id,async()=>{const h=await an(d.id),t=box()?O.rede.innerText.replace(/\s+/g,' '):(await reden()).join(' ');if(box())await zu();await aus(h,d.id);if(!t)throw Error('kein Text');return t.slice(0,90)});
for(const d of spiel.dinge.filter(d=>d.art==='schild'))await teil('Schild '+d.name,async()=>{const h=await an(d.id),t=box()?O.rede.innerText.replace(/\s+/g,' '):(await reden()).join(' ');if(box())await zu();await aus(h,d.id);if(!t)throw Error('kein Text');return t.slice(0,150)});
// ---------- Ottos Schnittmodell: vor der Aufgabe verweist es auf Otto, danach erklaert es sich und zeigt die Beschriftung ----------
for(const f of [0,1])await teil('Schnittmodell '+(f?'fertig':'still'),async()=>{
 const p=K.S().c5.p,alt=p.ofen;p.ofen=f;vor(4);const h=await an('modell');await kurz(24);const n=[...document.querySelectorAll('#anschluesse button')].filter(b=>!b.classList.contains('weg')).length,t=[];for(let i=0;i<9&&box();i++){t.push(O.rede.innerText.replace(/\s+/g,' '));await pause(230);O.rede.click();await kurz()}
 await aus(h,'Modell');vor(1);if(n!==5*f)falsch(n+' Schilder am Modell');if(document.getElementById('anschluesse'))falsch('Beschriftung bleibt stehen');if(!!modell.geloest()!==!!f)falsch('geloest?');p.ofen=alt;return t.length+' Seiten | '+t.join(' ').slice(0,130)});
// ---------- Fenster der Leute, wenn alles geschafft ist ----------
for(const [id,w] of [['hugo','svc5'],['sina','sort5'],['jasper','svc5'],['ada','svc5'],['otto','svc5'],['hedda','zeit5'],['frida','svc5'],['rudi','svc5'],['bus5','travel']])await teil(id,async()=>{const h=await an(id);await reden();const f=K.fenster(),t=DOK().querySelector('#screen h2')?.textContent;if(f!==w)throw Error('Fenster '+f);k('win-close');await aus(h,id);return t});
// ---------- Liga-Trainer: Kampf bis zum Ende ----------
for(const id of ['tr_e1','tr_e2','tr_e3'])await teil(id,async()=>{
 ev("['tropfi','magnetix','frosti'].forEach(s=>{if(!S.team.some(m=>m.sp===s))S.team.push({sp:s,lvl:5})});S.team.forEach(m=>m.lvl=5);0");
 const h=await an(id),t=await reden();if(K.fenster()!=='duel')throw Error('kein Kampf: '+wo());const D=ui().duel;for(let i=0;i<3&&D.pick.length<3;i++)if(!D.pick.includes(i))k('dp-'+i);k('du-go');let n=0;
 while(!['won','lost'].includes(D.phase)&&n++<200){if(D.phase==='act')k('du-typ');else if(D.phase==='why')k('dw-'+D.why.findIndex(o=>o[1]==='1'));else if(D.phase==='event')k('de-'+D.evq.right);else if(D.phase==='fb')k('du-next');else if(D.phase==='pick')k('dsw-'+D.mine.findIndex((m,i)=>m.hp>0&&i!==D.mi));else throw Error('Phase '+D.phase)}
 k('du-end');await reden();await aus(h,id);return t.join(' ').slice(0,60)+' | '+D.phase+' nach '+n+' Zuegen'});
// ---------- Truhen ----------
for(const i of [0,1,2])await teil('Truhe '+i,async()=>{const d=D('truhe'+i);const h=await an('truhe'+i);await warteAuf(()=>K.rede()||K.fenster(),9000,'Truhe geht auf');const t=(await reden()).join(' ');if(K.fenster())throw Error('Fenster '+K.fenster());await aus(h,'Truhe');if(!d.weg||!K.chestOpen(d.nr))falsch('Truhe nicht gemerkt');return t});
// ---------- Alltagsfunde: erst einmal falsch, dann richtig ----------
const F=spiel.dinge.filter(d=>d.art==='alltag');let nr=0;for(const d of F)await teil('Fund '+d.it.n,async()=>{
 const h=await an(d.id);await kurz();await pause(230);O.rede.click();await kurz();const b=knoepfe();if(b.length<3)throw Error('nur '+b.length+' Antworten');if(nr++%3===0){b.find(b=>b.textContent!==d.it.a[0]).click();await kurz()}knoepfe().find(b=>b.textContent===d.it.a[0]).click();await kurz();const r=O.rede.querySelectorAll('p')[1].textContent;await pause(230);O.rede.click();await kurz();for(let i=0;i<6&&!knoepfe().length;i++){await pause(230);O.rede.click();await kurz()}
 const w=knoepfe();if(!w.length)throw Error('kein Weiter');const letzt=nr===F.length;w[letzt?1:0].click();await kurz();let x='';if(letzt){await warteAuf(()=>O.tafel.classList.contains('an'),5000,'Liste');x=' | '+O.tafel.innerText.replace(/\s+/g,' ').slice(0,260);klick('#tafel .voll')}await aus(h,'Fund');if(d.kugel)falsch('Kugel bleibt');return r+x});
await teil('Fund noch einmal',async()=>{const h=await an(F[0].id);await kurz();const t=O.rede.innerText.replace(/\s+/g,' ');await pause(230);O.rede.click();await aus(h,'Fund');return t.slice(0,120)});
// ---------- Stoffmon: ablehnen, dann fangen ----------
sag('Team:',K.S().team.map(m=>m.sp+' '+m.lvl).join(', '));ev("KART5.forEach(x=>S.c5.kart[x.id]=1);save();0");
for(const id of ['rosti','kupfi','erzi','zinki','alumi','schlacki'])await teil('Fang '+id,async()=>{
 let h=await an(id);await kurz();if(!knoepfe().length){const t=O.rede.innerText.replace(/\s+/g,' ').slice(0,90);await zu();await aus(h,id);return 'schon entwickelt: '+t}knoepfe().at(-1).click();await aus(h,id+' ablehnen');h=await an(id);await kurz();knoepfe()[0].click();await warteAuf(()=>K.fenster()==='enc',12000,'Begegnung');vor(1.6);const e=ui().enc,al=[];let n=0;
 while(e.phase==='offer'&&n++<8){const c=ev('COND5')[e.cond],g=[...DOK().querySelectorAll('[id^=off-]:not(:disabled)')].map(b=>b.id.slice(4)),gut=g.find(s=>c.f(ev('KART5_BY')[s]));if(!gut)throw Error('kein Futter fuer '+e.cond+' unter '+g);al.push(gut);k('off-'+gut);await warteAuf(()=>ui().enc?.phase!=='catching',12000,'Fang laeuft')}
 vor(1);const p=e.phase;await kurz();if(p==='caught'||p==='fled')k('enc-ok');await reden();await aus(h,id);return e.sp+' '+p+' mit '+al+', im Team '+K.inTeam(id)});
for(const id of ['thermi','aurix'])await teil(id,async()=>{const h=await an(id);await kurz();const t=O.rede.innerText.replace(/\s+/g,' ');await zu();await aus(h,id);return t.slice(0,110)});
// ---------- Im Team-Fenster fuettern, bis sich alle entwickeln: die Stadt zeigt dann die neue Form ----------
await teil('Fuettern und Entwickeln',async()=>{
 K.gift(60);ev("S.team=S.team.filter(m=>SPECIES[m.sp].c5);S.team.forEach(m=>m.lvl=1);save();0");O.buch.click();await kurz();k('mt-team');await kurz(1);const n=K.S().team.length;
 for(let i=0;i<n;i++)for(let v=0;v<40&&K.S().team[i].lvl<3;v++){k('feed-'+i);const b=[...DOK().querySelectorAll('#feedbox button')].filter(b=>!b.disabled);if(!b.length)throw Error('kein Futter: '+DOK().querySelector('#feedbox').textContent.slice(0,90));b[v%b.length].click()}
 k('win-close');await kurz();await reden();await pause(1500);await kurz();const M=spiel.dinge.filter(d=>d.art==='mon'),alt=M.filter(d=>K.S().team.some(m=>m.sp===d.id&&m.lvl>=3)&&d.name!==d.mon.evo),kn=figuren.liste.reduce((s,f)=>s+2*f.kn.length,0);
 if(alt.length)falsch('nicht entwickelt',alt.map(d=>d.id));if(kn>1950)falsch('Platz fuer Knochen wird knapp',kn);return n+' gefuettert: '+M.map(d=>d.name).join(', ')+' | Knochen '+kn+' von 2048'});
// ---------- Menues ----------
await teil('Buch',async()=>{O.buch.click();await kurz();const r=[];for(const b of [...DOK().querySelectorAll('[role=tab]')].map(b=>b.id)){k(b);await kurz(1);r.push(DOK().getElementById(b)?.textContent.trim()+' '+(DOK().querySelector('.win').innerText.length))}k('win-close');await kurz();return r.join(', ')});
await teil('Menue',async()=>{const r=[];for(const a of ['funde','grafik','hilfe','foto']){O.menue.click();await kurz();klick(`#tafel [data-a=${a}]`);await kurz();r.push(a+': '+(a==='foto'?'Foto-Modus '+spiel.foto+' Knopf '+!O.foto.hidden:O.tafel.innerText.replace(/\s+/g,' ').slice(0,60)));if(a==='foto')O.foto.click();else await zu();await kurz()}return r.join(' | ')});
for(const z of ['nacht','mittag','abend','morgen'])await teil('Zeit '+z,async()=>{O.menue.click();await kurz();klick(`#tafel [data-z=${z}]`);await warteAuf(()=>W.zeit===z&&O.blende.style.opacity==='0',30000,'Zeitwechsel');await pause(400);return W.zeit});
await teil('Laborheft und Alltagsproben',async()=>{
 labor.warm=true;O.labor.click();await warteAuf(()=>labor.an&&O.lab.classList.contains('da')&&O.blende.style.opacity==='0',60000,'Labor offen');const r=[],A_=[...DOK().querySelectorAll('[id^=ap-]')].map(b=>b.id);
 for(const id of A_){k(id);await kurz(2);if(K.fenster()!=='aprobe3d'||!O.lab.classList.contains('fern'))throw Error('Probe nicht offen: '+wo());k('apd-0');k('ap-run');await kurz(3);K.ueberspringen();await kurz(2);k('ap-deut');for(const b of [...DOK().querySelectorAll('[id^=apq-]')].filter(b=>/-0$/.test(b.id)).map(b=>b.id))k(b);k('ap-check');r.push(id+' '+ui().ap.ph);if(ui().ap.ph!=='done')falsch(id,'nicht fertig');k('ap-more');await kurz(2);if(K.fenster()!=='lab5'||O.lab.classList.contains('fern'))falsch('nach der Probe nicht im Labor')}
 k('heft-open');await kurz(2);r.push('Heft: '+DOK().querySelectorAll('details.heft').length+' Seiten');k('win-close');await warteAuf(()=>!labor.an&&!K.fenster()&&O.blende.style.opacity==='0',20000,'hinaus');await kurz();if(!O.hud.classList.contains('an'))falsch('Anzeige fehlt nach dem Labor');return r.join(' | ')});
return Math.round((performance.now()-T0)/1000)+" s, Fehler: "+fehler+'\n'+P.join('\n');
