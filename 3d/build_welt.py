#!/usr/bin/env python3
"""Erzeugt 3d/welt.html: eine allgemeine 3D-Welt für die Welten 3 bis 11.

Die 3D-Technik (Gelände, Licht, Forscher, Kamera) stammt aus der ersten,
nur begehbaren Fassung von Salzhafen (Git-Stand 74591c3). Alles Inhaltliche
(Karte, Leute, Gespräche, Labore, Aufgaben, Team, Speichern) kommt zur
Laufzeit aus dem unveränderten 2D-Spiel (../index.html), das unsichtbar in
einem Rahmen mitläuft. Aufruf:  python3 3d/build_welt.py
"""
import subprocess, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
h = subprocess.check_output(['git', 'show', '74591c3:3d/salzhafen.html'], cwd=R).decode()

def rep(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:90])
    h = h.replace(a, b)
def cut(a, b, new, keep_b=True):
    """Ersetzt alles von a (einschließlich) bis b (ausschließlich) durch new."""
    global h
    assert h.count(a) == 1, (h.count(a), a[:90])
    i = h.index(a); j = h.index(b, i)
    h = h[:i] + new + h[j:]

# ---------- Brücke: wird in das 2D-Spiel eingesetzt (läuft in dessen Namensraum) ----------
BRIDGE = r"""
/* ===== Brücke zur 3D-Welt (wird von 3d/welt.html eingesetzt) ===== */
(function () {
  const ARR = { 2: c2Arrive, 3: c3Arrive, 4: c4Arrive, 5: c5Arrive, 6: c6Arrive, 7: c7Arrive, 8: c8Arrive, 9: c9Arrive, 10: c10Arrive, 11: c11Arrive };
  const STARTER = { 3: 'funki', 4: 'glimmi', 5: 'kupfi', 6: 'natri', 7: 'wuerfli', 8: 'donati', 9: 'lewi', 10: 'protoni', 11: 'methani' };
  window.B3D = {
    S: () => S, busy, world: () => WORLD, save,
    map: () => ({ M, MW, MH, B: BUILDINGS, N: NPCS, SG: SIGNS, walk: Array.from(WALK), enc: Object.keys(ENC), hots: WORLD === 3 ? HOTSP : [],
      chests: CHESTS.map((c, i) => ({ x: c.x, y: c.y, w: c.w, i })).filter(c => c.w === WORLD) }),
    chestOpen: i => hasBit(S.chest, i),
    chest(i) { if (!hasBit(S.chest, i)) openChest(i); },
    tileColor(ch) {
      try {
        const c = tileImg(ch, 0, 0, 0), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let r = 0, g = 0, b = 0, n = 0;
        for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 128) { r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
        return n ? [r / n, g / n, b / n] : null;
      } catch (e) { return null; }
    },
    pal: p => PALS[p] || PALS.player,
    step(x, y) { PL.x = PL.tx = x; PL.y = PL.ty = y; PL.moving = false; afterStep(); },
    interact(x, y) { PL.dir = y < PL.y ? 'up' : y > PL.y ? 'down' : x < PL.x ? 'left' : 'right'; interactAt(x, y); },
    a: pressA,
    menu() { ACT.openMenu(); }, lab() { ACT.openLab(); },
    labLabel: () => ($('#btn-lab').hidden ? '' : $('#btn-lab').textContent),
    hud: () => Array.from($('#hud-card').children).map(e => e.textContent.replace(/\s+/g, ' ').trim()).filter(Boolean).join(' · '),
    onTravel: null,
    boot(w, name, imp) {
      if (!S.started) {
        S = fresh(); S.name = name || 'Forscher'; S.started = true;
        S.flags = { starter: 1, firstExp: 1, caughtHint: 1 };
        S.world = w; S.x = ARRIVE[w].x; S.y = ARRIVE[w].y; S.dir = 'left';
      }
      S['c' + w].direct = 1;
      if (imp) {
        (imp.team || []).forEach(t => { if (!SPECIES[t.sp]) return; const o = S.team.find(m => m.sp === t.sp); if (o) o.lvl = Math.max(o.lvl, t.lvl || 1); else { const m = addMon(t.sp); m.lvl = t.lvl || 1; } });
        Object.assign(S.caught, imp.caught || {});
        Object.keys(imp.dex || {}).forEach(id => { if (STOFFE[id]) Object.assign(S.dex[id] || (S.dex[id] = {}), imp.dex[id]); });
        (imp.stoffe || []).forEach(id => { if (STOFFE[id] && S.stoffe.indexOf(id) < 0) S.stoffe.push(id); });
        if (imp.arenaWon) { S.arena.won = true; S.c2.unlocked = 1; }
        if (imp.c2medal) S.c2.medal = 1;
      }
      if (!S.team.length) { const m = addMon(STARTER[w]); m.lvl = 2; }
      if (S.world !== w) { S.world = w; S.x = ARRIVE[w].x; S.y = ARRIVE[w].y; S.dir = 'left'; }
      setWorld(w); save(); UI.screen = null; renderScreen(); placePlayer(); updateHUD(); applyLook();
      if (!S['c' + w].arrived) ARR[w]();
    }
  };
  // Busfahrten übernimmt die 3D-Seite (jede Welt ist eine eigene Seite)
  ACT.travelTo = w => { closeScreen(); if (window.B3D.onTravel) window.B3D.onTravel(+w); return 'keep'; };
})();
"""

# ---------- Kopf und Bedienelemente ----------
rep('<b>Salzhafen</b>', '<b class="wname">Welt</b>', 3)
rep('<small>SALZHAFEN</small>', '<small class="wname">WELT</small>')
rep('<small>STOFFMON • SALZHAFEN</small>', '<small>STOFFMON</small>')
i = h.index('<button id="book"'); j = h.index('<button id="help"', i)
h = h[:i] + '<button id="menubtn">Menü</button><button id="labbtn" hidden>Labor</button>' + h[j:]
rep('</style>', '#core{position:fixed;inset:0;width:100%;height:100%;border:0;z-index:60;pointer-events:none;background:transparent}\n@media(max-width:680px){header{display:none}}\n</style>')

# ---------- Start: 2D-Spiel laden ----------
rep("async function openExpedition(){\n", r"""const WORLD_NAMES={3:'Funkenstadt',4:'Glutheim',5:'Erzberg',6:'Neonstadt',7:'Kristalltal',8:'Voltaburg',9:'Wolkenfels',10:'Sauerbrunn',11:'Kettenstadt'};
const BRIDGE=""" + repr(BRIDGE) + r""";
// Lädt das 2D-Spiel unsichtbar in einen Rahmen. Es liefert Karte, Gespräche, Labore, Aufgaben und den Spielstand.
async function loadCore(W){
 let html=await (await fetch('../index.html',{cache:'no-cache'})).text();
 const patch=(a,b)=>{if(!html.includes(a))throw Error('Das 2D-Spiel passt nicht mehr zur 3D-Welt ('+a.slice(0,30)+')');html=html.replace(a,b)};
 patch("store: 'stoffmon-v1'","store: 'stoffmon3d-kern'"); // eigener Spielstand, der 2D-Spielstand bleibt unberührt
 patch("if (!busy() || PL.moving) update(dt);","");        // gelaufen wird in 3D
 patch("if (!UI.screen) draw(now);","");                   // die 2D-Karte wird nicht gezeichnet
 // nur mit ?dbg (für automatische Tests): Zugriff auf das Innere des 2D-Spiels
 const DBG=/[?&]dbg/.test(location.search)?"window.B3D.ev=function(s){return eval(s)};\n":"";
 patch("requestAnimationFrame(loop);\n})();",BRIDGE+DBG+"requestAnimationFrame(loop);\n})();");
 patch('<canvas id="world"','<style>html,body{background:transparent!important}#world,#pad,#abtn,#hud{display:none!important}</style><canvas id="world"');
 const f=document.createElement('iframe');f.id='core';f.title='Spielfenster';
 const ready=new Promise(r=>f.onload=r);f.srcdoc=html;document.body.append(f);await ready;
 const B=f.contentWindow.B3D;if(!B)throw Error('Das 2D-Spiel konnte nicht gestartet werden');
 // Team und Wissen aus Kolbenhausen und Salzhafen (3D) mitnehmen
 let imp=null,name='';
 try{const k=JSON.parse(localStorage.getItem('stoffmon3d-kolbenhausen')),s=JSON.parse(localStorage.getItem('stoffmon3d-salzhafen'));
  if(k&&k.lab){name=k.name||'';imp={team:k.lab.team,caught:k.lab.caught,dex:k.lab.dex,stoffe:k.proben,arenaWon:!!(k.lab.flags&&k.lab.flags.arenaWon),c2medal:!!(s&&s.lab&&s.lab.c2&&s.lab.c2.medal)}}}catch(e){}
 if(!B.S().started&&!name)name=(prompt('Wie heißt du?','')||'').trim().slice(0,24);
 B.boot(W,name,imp);
 return {B,core:f}}
async function openExpedition(){
 const W=+new URLSearchParams(location.search).get('w')||3;
 if(W===1){location.replace('./kolbenhausen.html');return}
 if(W===2){location.replace('./salzhafen.html');return}
 if(!WORLD_NAMES[W])throw Error('Diese Welt gibt es nicht');
 document.title='Stoffmon 3D – '+WORLD_NAMES[W];for(let e of document.querySelectorAll('.wname'))e.textContent=e.tagName==='SMALL'?WORLD_NAMES[W].toUpperCase():WORLD_NAMES[W];
 const {B,core}=await loadCore(W);
 // Laborgebäude dieser Welt (Modell von Astra). Fehlt die Datei, steht dort ein gewöhnliches Haus.
 const LAB_ID={3:'reaktionslabor',4:'brennlabor',5:'huettenlabor',6:'elementlabor',7:'salzlabor',8:'redoxlabor',9:'molekuellabor',10:'saeurelabor',11:'kettenlabor'}[W];
 const labBytes=await fetch('./models/'+LAB_ID+'.glb').then(r=>r.ok?r.arrayBuffer():null).catch(()=>null);
""")
# Der Modell-Lader kann auch unbewegte Gebäude an eine beliebige Stelle setzen
rep("function makeResearcher(buffer){", "function makeResearcher(buffer,parent,scale=1.216){")
rep("const root=nodes[0];hero.add(root);\n root.scale.setScalar(1.216);", "const root=nodes[0];(parent||hero).add(root);\n root.scale.setScalar(scale);")
rep("const actions=gltf.animations.map(", "const actions=(gltf.animations||[]).map(")

# ---------- Gelände aus der 2D-Karte ----------
cut("// ================= Salzhafen =================", "// Der Boden besteht aus Kacheln", r"""// ================= Allgemeine Welt aus der Karte des 2D-Spiels =================
// Eine Kachel der 2D-Karte ist 1,5 Einheiten breit. Farben stammen aus den Kachelbildern des 2D-Spiels.
const MAP=B.map(),MW=MAP.MW,MH=MAP.MH,TS=1.5;
const WX=t=>(t+.5-MW/2)*TS,WZ=t=>(t+.5-MH/2)*TS,BX=MW*TS/2,BZ=MH*TS/2;
const TXI=x=>Math.floor(x/TS+MW/2),TZI=z=>Math.floor(z/TS+MH/2);
const tile=(i,j)=>i<0||j<0||i>=MW||j>=MH?'T':MAP.M[j][i];
const WALKS=new Set(MAP.walk),ENCS=new Set(MAP.enc),colCache={};
function tileRGB(ch){if(!(ch in colCache)){let c=B.tileColor(ch)||B.tileColor('.')||[108,194,74],f=Math.min(1,205/Math.max(...c));colCache[ch]=c.map(v=>v*f)}return colCache[ch]}
const rgbInt=([r,g,b])=>(r<<16)|(g<<8)|(b|0),hexInt=s=>parseInt(String(s).slice(1),16);
const blocked=ch=>!WALKS.has(ch)&&ch!=='B'&&ch!=='T';
const isWater=ch=>{let [r,g,b]=tileRGB(ch);return blocked(ch)&&b>r*1.25&&b>g*1.02};
const cr=new Float32Array(MW*MH),cg=new Float32Array(MW*MH),cb=new Float32Array(MW*MH),wet=new Float32Array(MW*MH),walkG=new Uint8Array(MW*MH);
for(let j=0;j<MH;j++)for(let i=0;i<MW;i++){
 let ch=tile(i,j),[r,g,b]=tileRGB(ch==='B'?'.':ch),k=j*MW+i;
 cr[k]=r;cg[k]=g;cb[k]=b;wet[k]=isWater(ch)?1:0;walkG[k]=WALKS.has(ch)?1:0}
function samp(a,x,z){
 let u=x/TS+MW/2-.5,v=z/TS+MH/2-.5,i=Math.floor(u),j=Math.floor(v),f=u-i,g=v-j;
 const at=(i,j)=>a[Math.max(0,Math.min(MH-1,j))*MW+Math.max(0,Math.min(MW-1,i))];
 return mix(mix(at(i,j),at(i+1,j),f),mix(at(i,j+1),at(i+1,j+1),f),g)}
const snowAt=()=>0;
// Farbstimmung je Welt: Laubfarben, Bodentönung (Farbe, Stärke), Anteil Nadelbäume, verschneit
const THEMES={3:[null,0xffe9a8,.1,.3,0],4:[[0x8a2f1c,0xc8552a,0xe8902a,0xf2c14a],0xd9783a,.28,.2,0],5:[[0x4d5b4a,0x6f7f5a,0x8f9a6a,0xa9b089],0x9a9aa3,.4,.7,0],6:[[0x2a6f7a,0x3fa7a0,0x7ad1c0,0xb5f0d8],0x8a7fe0,.22,.3,0],7:[[0x9fd0f5,0xcfe6ff,0xffffff,0xb7dcf7],0xe6f2ff,.55,.8,1],8:[[0x8a7a1c,0xb8a52a,0xe0c93a,0xf2e27a],0xf0d24a,.2,.3,0],9:[[0xb73366,0xe04480,0xff85ad,0xffb5cc],0xcfe4ff,.3,.2,0],10:[[0x6f8f24,0xa9c62d,0xd9e24a,0x5c9a2c],0xc8e05a,.2,.2,0],11:[[0x0f4a2a,0x1f6b34,0x3f8a3c,0x6fa84a],0x4a5a3a,.25,.5,0]};
const TH=THEMES[W];
function H(x,z){
 let y=.42+.5*(fb(x*.07+3.1,z*.07+7.7)-.5)+.12*(fb(x*.31,z*.29)-.5);
 y=mix(y,-1,smooth(samp(wet,x,z)*1.7-.35));
 let out=Math.max(Math.abs(x)-BX,Math.abs(z)-BZ);
 if(out>0)y+=smooth(out/9)*(2.2+4.5*fb(x*.11+2,z*.11))+.06*out;
 return y}
function ground(x,z){return Math.max(-.25,H(x,z))}
function landColor(x,z,y){
 let n=fb(x*.78,z*.82),c=(samp(cr,x,z)<<16)|(samp(cg,x,z)<<8)|(samp(cb,x,z)|0);
 c=tint(tone(c,.8+.36*n),TH[1],TH[2]*(.6+.6*n));
 c=tint(c,0x2c7c96,smooth(-y*1.3-.1));
 let out=Math.max(Math.abs(x)-BX,Math.abs(z)-BZ);
 if(out>0){c=tint(c,tint(0x2f6b3c,0x4f8a3a,n),.8*smooth(out/5));c=tint(c,0x8a8794,smooth((y-6.3)/2.5))}
 return tone(c,.86+.2*hash(Math.round(x*7.3),Math.round(z*7.3)))}
""")
rep("for(let cz=-36;cz<36;cz+=12)for(let cx=-48;cx<48;cx+=12){", "const GX=Math.ceil((BX+15)/12)*12,GZ=Math.ceil((BZ+15)/12)*12;\nfor(let cz=-GZ;cz<GZ;cz+=12)for(let cx=-GX;cx<GX;cx+=12){")
rep("if(y<.02||wayD(x,z)<-.1||occupied(x,z)||Object.values(spots).some(([a,b])=>hypot(x-a,z-b)<1.3))continue;", "if(y<.02||occupied(x,z))continue;")

# ---------- Häuser, Bäume, Felsen, hohes Gras ----------
cut("// ---------- Hafenort ----------", "bake();", r"""// ---------- Landschaft aus der Karte ----------
const ROOFS=[0xc8453a,0x3f7fbf,0xf05528,0x4f9a5b,0x8e5bd9,0xd9a300],labs=[];
MAP.B.forEach((b,k)=>{
 let x=WX(b.x+(b.w-1)/2),z=WZ(b.y+(b.h-1)/2)-.15;
 let w=b.w*TS-.6,d=Math.max(2.4,b.h*TS-1.5);
 if(b.id===LAB_ID&&labBytes){labs.push([x,H(x,z)+.05,z]);obstacles.push([x-w*.24,z,d*.56],[x+w*.24,z,d*.56]);return}
 house(x,z,H(x,z)+.05,b.roof?hexInt(b.roof):ROOFS[(k+W)%6],cream,w,d,!!TH[4])});
for(let s of MAP.SG)signpost(WX(s.x),WZ(s.y));
for(let j=0;j<MH;j++)for(let i=0;i<MW;i++){
 let ch=tile(i,j),x=WX(i),z=WZ(j);
 if(ch==='T'){
  let edge=false;for(let v=-1;v<=1;v++)for(let u=-1;u<=1;u++)if(tile(i+u,j+v)!=='T')edge=true;
  if(!edge&&hash(i*3+1,j*7+2)>.3)continue;
  let [r,g,b]=tileRGB('T'),X=x+rand()*.4-.2,Z=z+rand()*.4-.2;
  if(TH[4]||hash(i+5,j+9)<TH[3])pine(X,Z,1.7+rand()*.6,!!TH[4]);else tree2(X,Z,1.25+rand()*.5,TH[0]||foliage,4,3,6)}
 else if(blocked(ch)&&!wet[j*MW+i]){
  let c=rgbInt(tileRGB(ch));obstacles.push([x,z,.6]);
  stone(S,tone(c,.9),x+rand()*.3-.15,H(x,z)+.22,z+rand()*.3-.15,.5+rand()*.2,.4+rand()*.3,.5+rand()*.2)}
 else if(ENCS.has(ch)){let c=rgbInt(tileRGB(ch));tuft(x-.7,x+.7,z-.7,z+.7,3,.5,[tone(c,.75),c,tone(c,1.2),tone(c,.9)],.08,9)}
 else if(ch==='f')for(let k=0;k<3;k++)flower(x+rand()-.5,z+rand()-.5,bloom[(i+j+k)%5],.25+rand()*.1)}
""")
rep(" let x=(u-.5)*132,z=8.5+v*64;\n return [x,-.184,z,tint(0x2ad9e2,0x0a5fa0,sat((z-12.5)/16))]}));", " let x=(u-.5)*(2*BX+30),z=(v-.5)*(2*BZ+30);\n return [x,-.184,z,0x2ab4d2]}));")
cut("const air=group(S,11,8.52,-16);", "function face(g,y,z,s)", r"""for(let i=0;i<40;i++){let x=(rand()*2-1)*BX,z=(rand()*2-1)*BZ;sparkle(x,ground(x,z)+.45+rand()*2.2,z,0xffed92,.006+rand()*.015)}
function animateWorld(t){
 wave(t);
 for(let [o,r,b] of glimmers){
  let q=Math.pow(Math.max(0,cos(t*3+b)),5)*r;
  o.visible=q>.001;o.scale.setScalar(q);o.position.y+=.001*sin(t+b)}}
""")
rep("const hero=group(S,17.6,0,5.25);", "const hero=group(S,WX(B.S().x),0,WZ(B.S().y));")
rep("const animateResearcher=makeResearcher(modelBytes);", "const animateResearcher=makeResearcher(modelBytes);\nfor(let [x,y,z] of labs)makeResearcher(labBytes,group(S,x,y,z),1);")

# ---------- Leute, Schilder, Türen, Foto-Orte, Truhen ----------
cut("const MONS={salzling:", "let target=null,near=null", "")
rep("for(let id in spots)placeMon(id,...spots[id],.82,id==='sandkrab'?.08:id==='salzling'?.03:0);\n", "")
cut("placeNpc('hanne','Hafenmeisterin Hanne'", "const heroShadow=", r"""const hx=c=>c?hexInt(c):undefined;
for(let n of MAP.N){
 let x=WX(n.x),z=WZ(n.y),g=group(S,x,ground(x,z),z),p=B.pal(n.pal);
 person(g,{skin:hx(p.skin),top:hx(p.coat),legs:hx(p.pants),hair:hx(p.hair)});
 if(p.hat)cyl(g,hx(p.hat),0,1.76,0,.25,.12,.95,12);
 g.rotation.y=DIR[n.dir]||0;obstacles.push([x,z,.42]);drop(blob(.95,.7),x,z);
 actor('npc',n.id,n.name,x,z,{g,dir:DIR[n.dir]||0,top:2.45,label:n.name.split(' ').pop(),tx:n.x,ty:n.y})}
MAP.SG.forEach((s,i)=>actor('sign','s'+i,'Schild',WX(s.x),WZ(s.y),{top:1.75,see:9,reach:1.9,label:'Schild',tx:s.x,ty:s.y}));
const DN={baeckerei:'Bäckerei',buergerforum:'Bürgerforum',gaertnerei:'Gärtnerei',hoehle:'Höhle',huette:'Hütte',huettenlabor:'Hüttenlabor',molekuellabor:'Moleküllabor',muehle:'Mühle',pruefstand:'Prüfstand',pruefstelle:'Prüfstelle',saeurelabor:'Säurelabor',sanitaetsstation:'Sanitätsstation',home:'Zuhause',lab:'Labor',oma:'Omas Haus',hof:'Bernds Hof',wetter:'Wetterstation',verbraucher:'Verbraucherberatung',batterie:'Batteriewerkstatt',beratung:'Energieberatung',feuerwerk:'Feuerwerksfabrik',fischer:'Fischerhaus'};
for(let b of MAP.B)actor('door','d_'+b.id,DN[b.id]||b.id[0].toUpperCase()+b.id.slice(1),WX(b.door.x),WZ(b.door.y)+.55,{top:2.6,see:12,reach:2.3,label:'Tür',tx:b.door.x,ty:b.door.y});
for(let q of MAP.hots){
 let x=WX(q.x),z=WZ(q.y),g=group(S,x,0,z);box(g,0x2a2f4a,0,0,0,.36,.26,.2);orb(g,0x8fd6ff,0,0,.12,.09);box(g,0xffd23f,.1,.16,0,.1,.06,.1);
 obstacles.push([x,z,.4]);actor('hot',q.id,'Foto-Ort',x,z,{g,top:1.2,see:11,label:'Foto',tx:q.x,ty:q.y})}
for(let c of MAP.chests){
 if(B.chestOpen(c.i))continue;
 let x=WX(c.x),z=WZ(c.y),g=group(S,x,0,z);box(g,0x8a5a2b,0,0,0,.46,.34,.34);box(g,0xffd23f,0,.02,.18,.1,.12,.03);box(g,0x6b4630,0,.18,0,.5,.06,.38);
 actor('chest','c'+c.i,'Truhe',x,z,{g,top:1.1,see:10,reach:1.9,ci:c.i})}
""")

# ---------- Spielablauf ----------
cut("// ---------- Spielablauf ----------", "$('use').onclick=action;", r"""// ---------- Spielablauf: Inhalte kommen aus dem 2D-Spiel ----------
function refresh(){
 for(let a of actors)a.tag.innerHTML='<i>'+(a.kind==='sign'||a.kind==='door'?'▪':'◆')+'</i> '+a.name;
 $('hint').textContent=B.hud();
 let l=B.labLabel();$('labbtn').hidden=!l;if(l)$('labbtn').textContent=l}
function stop(){keys={};target=null;joy=[0,0];drag=null;$('stick').style.transform=''}
function show(title,body,actions=[]){stop();let p=$('panel');p.innerHTML='<h2>'+title+'</h2>'+body;for(let [label,fn] of actions){let b=document.createElement('button');b.textContent=label;b.onclick=fn;p.append(b)}if(!$('modal').open)$('modal').showModal()}
const closePanel=()=>$('modal').close();$('close').onclick=closePanel;
$('help').onclick=()=>show(WORLD_NAMES[W],'<p>Laufe mit dem Steuerkreis, WASD oder den Pfeiltasten. Ziehe über die Landschaft, um dich umzusehen. Mit zwei Fingern oder dem Mausrad zoomst du. ◎ richtet die Kamera aus.</p><p>Tippe auf einen Namen, um hinzulaufen. Mit E oder der Taste unten rechts sprichst du Leute an, liest Schilder und gehst durch Türen. Im hohen Gras tauchen wilde Stoffmon auf.</p><p>Unter „Menü“ findest du Team, Aufträge, Abzeichen und die Abgabe. Dein Spielstand wird in diesem Browser gespeichert.</p>',[['Los geht’s',closePanel]]);
$('menubtn').onclick=()=>{stop();B.menu()};$('labbtn').onclick=()=>{stop();B.lab()};
function meet(a){stop();if(a.kind==='chest')B.chest(a.ci);else B.interact(a.tx,a.ty)} // Truhen öffnen sich schon aus der Nähe, nicht erst genau auf dem Feld
function go(a){target=a;aim=true;route(a)}
function action(){if(near)meet(near)}
// Stufen der Stoffmon zurück in den Kolbenhausen-Spielstand schreiben (nur Arten, die es dort gibt)
function syncBack(){
 try{const K='stoffmon3d-kolbenhausen',o=JSON.parse(localStorage.getItem(K));if(!o||!o.lab||!o.lab.team)return;
  for(let m of B.S().team){let t=o.lab.team.find(t=>t.sp===m.sp);if(t&&m.lvl>t.lvl)t.lvl=m.lvl}
  localStorage.setItem(K,JSON.stringify(o))}catch(e){}}
B.onTravel=w=>{syncBack();location.href=w===1?'./kolbenhausen.html':w===2?'./salzhafen.html':'./welt.html?w='+w};
let shown=0,wasBusy=null,lastTile=[TXI(hero.position.x),TZI(hero.position.z)];

""")
rep("window.onkeydown=e=>{if($('modal').open)return;", "window.onkeydown=e=>{if(B.busy()){if(['e','enter',' '].includes(e.key.toLowerCase())&&!e.repeat)B.a();return}if($('modal').open)return;")
rep("function valid(x,z){return Math.abs(x)<BX&&z>-BZ&&(z<9||onPier(x,z)||H(x,z)>-.1)&&!obstacles.some(([a,b,r])=>hypot(x-a,z-b)<r)}",
    "function valid(x,z){let i=TXI(x),j=TZI(z);return i>=0&&j>=0&&i<MW&&j<MH&&walkG[j*MW+i]===1&&!obstacles.some(([a,b,r])=>r<1.6&&hypot(x-a,z-b)<r)}")
rep("window.K={steer2,field,cells,GW,pos,valid,actors,H,obstacles,biome,wayD,onPier,ground,landColor,go,meet,", "window.K={B,WX,WZ,TXI,TZI,steer2,field,cells,GW,pos,valid,actors,H,obstacles,ground,landColor,go,meet,")
rep("if($('modal').open){requestAnimationFrame(frame);return}", r"""let bz=B.busy();
if(bz!==wasBusy){wasBusy=bz;core.style.pointerEvents=bz?'auto':'none';if(bz)stop();else{window.focus();refresh();syncBack()}}
if((bz||$('modal').open)&&shown>2){requestAnimationFrame(frame);return}
shown++;""")
rep("pos.y=ground(pos.x,pos.z);drop(heroShadow,pos.x,pos.z);", "pos.y=ground(pos.x,pos.z);drop(heroShadow,pos.x,pos.z);\n{let ti=TXI(pos.x),tj=TZI(pos.z);if(ti!==lastTile[0]||tj!==lastTile[1]){lastTile=[ti,tj];B.step(ti,tj)}}")
rep(" if(!a.done&&d<a.reach&&d<best){best=d;near=a}", " if(a.kind==='chest'&&B.chestOpen(a.ci)){a.gone=true;a.g.visible=false;a.tag.hidden=true;return}\n if(d<a.reach&&d<best){best=d;near=a}")
rep("let label=near?near.label:'Suchen';", "let label=near?near.label:'–';")
rep("let yaw=Math.PI/2,pitch=.102,zoom=3.03,aim=false;", "let yaw=0,pitch=.16,zoom=3.6,aim=false;")

open(os.path.join(R, '3d', 'welt.html'), 'w').write(h)
print('welt.html geschrieben:', len(h), 'Zeichen')
