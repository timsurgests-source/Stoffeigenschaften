// Was gehoert zu einer Welt (3 bis 11) des bisherigen Spiels?  node 3d/webgpu/bau/inventar.mjs 3   -> Liste als Markdown: Auftraege, Versuche, Leute, Orte, Stoffmon, Alltagsgegenstaende
// Mit zweitem Namen (node … 3 daten.json) zusaetzlich die Daten als JSON: Alltagsgegenstaende mit Text, Frage und Antworten (die erste ist richtig), Leute, Tueren, Schilder, Truhen und Foto-Orte mit ihren Feldern im 2D-Spiel
import fs from 'fs';import path from 'path';import {createRequire} from 'module';import {fileURLToPath} from 'url';
const req=createRequire(import.meta.url),{chromium}=req('playwright'),srv=req('./pruefung/srv.js'),W=+process.argv[2],R=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../../..');
if(!(W>2&&W<12)){console.log('Welt 3 bis 11 angeben');process.exit(1)}
const b=await chromium.launch({channel:'chromium',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await (await b.newContext({viewport:{width:360,height:270}})).newPage();
await p.goto(await srv(R)+`/3d/welt.html?w=${W}&dbg&gfx=0`);await p.waitForFunction(()=>window.K?.MAP&&[...document.querySelectorAll('iframe')].some(f=>f.contentWindow.B3D),null,{timeout:100000});await p.waitForTimeout(2500);
const d=await p.evaluate(W=>{const B=[...document.querySelectorAll('iframe')].find(f=>f.contentWindow.B3D).contentWindow.B3D,v=n=>{try{return B.ev(n)}catch(e){return null}},M=K.MAP,ohne=t=>String(t??'').replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim(),S=v('SPECIES'),A=B.labX?.AP?.[W]||B.labX?.AP?.['w'+W];
 return{kap:(v('CH'+W)||[]).filter(Boolean).map(c=>ohne(c.n)),auf:v('TASKS'+W).map(t=>[t.id,t.ch,ohne(t.t)]),opt:(v('OPT'+W)||[]).map(o=>ohne(o[0])),ver:(v('EXPS'+W)||[]).map(e=>[e.id,e.ch,ohne(e.n),e.v||e.sc||e.scene||'']),leute:v('NPCS').map(n=>[n.id,n.name]),haus:v('BUILDINGS').map(h=>[h.id,h.kind]),
  mon:(v('SP'+W)||[]).map(s=>[s,S[s].n,S[s].evo,S[s].typ,S[s].hab]),wild:Object.values(v('ENC'+W)||{}).flat().map(e=>e[0]),all:(M.alltag||[]).map(a=>ohne(a.n)+(a.ort?` (${ohne(a.ort)})`:'')),fotos:(M.hots||[]).map(h=>ohne(h.n)),thema:ohne(M.topic),truhen:(M.chests||[]).length,karte:[M.MW,M.MH],proben:A?(Array.isArray(A)?A:Object.values(A)).map(a=>ohne(a.n||a.t||a.id)):[],
  daten:B.ev(`(${(n=>{const o=[];for(const k of ['QS','RAT','INERT','CARDS','ENERGIE','ANST','SCHEMA','COND','KART','SORT','OXID','LUFT','LUFTQ','NWDEMO','GAS','PARTNER','FALL','FEUER','LOESCH','DREIECK','MASSE','RG','PSI','BRAND','CASES','SPUR','QUIZ','DUELL'])try{const x=eval(k+n);o.push([k+n,Array.isArray(x)?x.length:Object.keys(x).length])}catch(e){}return o}).toString()})(${W})`)}},W);
if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify(await p.evaluate(()=>{const M=K.MAP,B=K.B.map(),o=(l,...f)=>(l||[]).map(e=>Object.fromEntries(f.filter(k=>e[k]!==undefined).map(k=>[k,e[k]])));
 return{thema:M.topic,tipp:M.tip,alltag:o(M.alltag,'id','n','ort','text','q','a','why'),leute:o(B.N,'id','name','x','y'),haeuser:o(B.B,'id','kind','door'),schilder:o(B.SG,'x','y','t'),truhen:o(B.chests,'x','y','i'),foto:(B.hots||[]).map(h=>({...h}))}}),null,1));
await b.close();
const L=[],z=(...a)=>L.push(...a),da=f=>fs.existsSync(path.join(R,'3d',f));
z(`**Thema:** ${d.thema} · **Karte bisher:** ${d.karte.join(' × ')} Felder · **Truhen:** ${d.truhen}`,'','**Aufträge**');
d.kap.forEach((k,i)=>z(`${i+1}. „${k}“: `+d.auf.filter(a=>a[1]===i+1).map(a=>`${a[2]} (\`${a[0]}\`)`).join(' · ')));
if(d.opt.length)z('','**Freiwillig:** '+d.opt.join(' · '));
z('',`**Laborversuche (${d.ver.length}):** `+d.ver.map(e=>`${e[2]} (\`${e[0]}\`${e[3]?', Aufbau \`'+e[3]+'\`':''}, Kap. ${e[1]})`).join(' · '));
if(d.proben.length)z('',`**Alltagsproben im Labor (${d.proben.length}):** `+d.proben.join(' · '));
z('','**Leute** (Figur `3d/models/<id>.glb`): '+d.leute.map(l=>`${l[1]} (\`${l[0]}\`${l[0]==='mia'&&W===4?', Datei `mia_glutheim.glb`':l[0].startsWith('bus')?', Datei `bodo_hafen.glb`':da('models/'+l[0]+'.glb')?'':', Datei heißt anders'})`).join(' · '));
z('','**Gebäude im Kern:** '+d.haus.map(h=>`\`${h[0]}\``).join(', '));
z('',`**Stoffmon (${d.mon.length}):** `+d.mon.map(m=>`${m[1]} → ${m[2]||'–'} (${m[3]}, ${d.wild.includes(m[0])?'im Gras':'selten'}, \`${m[0]}\`)`).join(' · '));
z('',`**Alltagsgegenstände (${d.all.length}):** `+d.all.join(' · '));
if(d.fotos.length)z('',`**Foto-Orte (${d.fotos.length}):** `+d.fotos.join(' · '));
z('','**Weitere Daten im Kern** (Name, Anzahl): '+d.daten.map(x=>`\`${x[0]}\` ${x[1]}`).join(', '));
const au=fs.readdirSync(path.join(R,'3d/audio')).filter(f=>f.startsWith(`w${W}_`));z('',`**Stimmen:** ${au.length} Aufnahmen \`3d/audio/w${W}_*.mp3\``);
console.log(L.join('\n'));process.exit(0);
