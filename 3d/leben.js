// ================= Leben in den Welten 3 bis 11 (wird von build_welt.py in welt.html eingesetzt) =================
// Astras Lieferung vom 20.12.2026: Wahrzeichen und Kulissen (3d/models/wahrzeichen/), Tiere und Wolken
// (3d/models/tiere/), Teilchenbilder für Effekte (3d/textures/effekte/).
// Teil 1 lädt die Dateien, Teil 2 baut sie ein. Fehlt eine Datei, bleibt an dieser Stelle die alte Grundform.
const LEB_WELT={3:'funkenstadt',4:'glutheim',5:'erzberg',6:'neonstadt',7:'kristalltal',8:'voltaburg',9:'wolkenfels',10:'sauerbrunn',11:'kettenstadt'}[W];
const LEB_TIER={3:'gluehwuermchen',4:'salamander',5:'maulwurf',6:'taube',7:'schneehase',8:'zitteraal',9:'adler',10:'frosch',11:'kuh'}[W];
const lebBytes={},lebBild={},FX_NAMEN='funke stern glitzer blase dampf flamme tropfen kristall blitz ring'.split(' ');
await Promise.all([
 ...(LEB_WELT?['wahrzeichen/'+LEB_WELT+'_wahrzeichen','wahrzeichen/'+LEB_WELT+'_kulisse']:[])
  .concat('vogel schmetterling fisch ente katze hase eichhoernchen wolke_1 wolke_2 wolke_3'.split(' ').concat(LEB_TIER||[]).map(n=>'tiere/'+n))
  .map(p=>fetch('./models/'+p+'.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)lebBytes[p.split('/')[1]]=b}).catch(()=>{})),
 ...FX_NAMEN.map(n=>new Promise(res=>{const im=new Image();im.onload=()=>{lebBild[n]=im;res()};im.onerror=()=>res();im.src='./textures/effekte/'+n+'.png'}))]);
//---TEIL 2---
// ---------- Modelle lesen: Knoten mit Lage, Drehung und Größe, Vertex-Farben, Animationen (Idle, Move) ----------
const lebCache={},lebMat=new T.MeshLambertMaterial({vertexColors:true}),lebHell=new T.MeshBasicMaterial({vertexColors:true});
function lebParse(n){
 if(n in lebCache)return lebCache[n];const buf=lebBytes[n];if(!buf)return lebCache[n]=null;
 try{
  const dv=new DataView(buf),len=dv.getUint32(12,true),gl=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,len))),off=20+len+8;
  const rd=i=>{const a=gl.accessors[i],b=gl.bufferViews[a.bufferView],k={SCALAR:1,VEC2:2,VEC3:3,VEC4:4}[a.type],
   Ty={5126:Float32Array,5125:Uint32Array,5123:Uint16Array,5121:Uint8Array}[a.componentType],s=off+(b.byteOffset||0)+(a.byteOffset||0),
   v=new Ty(buf.slice(s,s+a.count*k*Ty.BYTES_PER_ELEMENT));return a.normalized?Float32Array.from(v,x=>x/(a.componentType===5121?255:65535)):v};
  const geos=gl.meshes.map(m=>m.primitives.map(p=>{
   const g=new T.BufferGeometry(),at=p.attributes;g.setAttribute('position',new T.BufferAttribute(rd(at.POSITION),3));
   if(p.indices!=null)g.setIndex(new T.BufferAttribute(rd(p.indices),1));
   if(at.NORMAL!=null)g.setAttribute('normal',new T.BufferAttribute(rd(at.NORMAL),3));else g.computeVertexNormals();
   if(at.COLOR_0!=null){const ca=gl.accessors[at.COLOR_0],c=rd(at.COLOR_0),k=ca.type==='VEC4'?4:3,cnt=c.length/k,o=new Float32Array(cnt*3);
    for(let i=0;i<cnt;i++){o[i*3]=c[i*k];o[i*3+1]=c[i*k+1];o[i*3+2]=c[i*k+2]}g.setAttribute('color',new T.BufferAttribute(o,3))}
   const mt=(gl.materials||[])[p.material]||{};return [g,!!(mt.extensions&&mt.extensions.KHR_materials_unlit)||!!mt.emissiveFactor]}));
  const clips=(gl.animations||[]).map(a=>new T.AnimationClip(a.name,-1,a.channels.map(({sampler,target})=>{
   const s=a.samplers[sampler],p=target.path,Tr=p==='rotation'?T.QuaternionKeyframeTrack:T.VectorKeyframeTrack;
   return new Tr('n'+target.node+'.'+(p==='rotation'?'quaternion':p==='translation'?'position':'scale'),rd(s.input),rd(s.output),s.interpolation==='STEP'?T.InterpolateDiscrete:undefined)})));
  return lebCache[n]={gl,geos,clips};
 }catch(e){console.warn('Modell nicht lesbar:',n,e);return lebCache[n]=null}}
// Ein Exemplar bauen; Animationen laufen über lebTick (bewegte Teile werden nicht eingebacken)
const lebMixer=[];
function lebBau(n,x,y,z,s=1,rot=0,parent=S){
 const d=lebParse(n);if(!d)return null;const gl=d.gl;
 const objs=gl.nodes.map((nd,i)=>{let o;
  if(nd.mesh!=null){const ps=d.geos[nd.mesh];if(ps.length===1)o=new T.Mesh(ps[0][0],ps[0][1]?lebHell:lebMat);else{o=new T.Group();for(const [g,h] of ps)o.add(new T.Mesh(g,h?lebHell:lebMat))}}
  else o=new T.Group();
  o.name='n'+i;if(nd.translation)o.position.fromArray(nd.translation);if(nd.rotation)o.quaternion.fromArray(nd.rotation);if(nd.scale)o.scale.fromArray(nd.scale);
  o.traverse(c=>c.userData.moving=true);return o});
 gl.nodes.forEach((nd,i)=>(nd.children||[]).forEach(c=>objs[i].add(objs[c])));
 const root=new T.Group();for(const r of gl.scenes[gl.scene||0].nodes)root.add(objs[r]);
 root.position.set(x,y,z);root.scale.setScalar(s);root.rotation.order='YXZ';root.rotation.y=rot;root.userData.moving=root.userData.umg=1;parent.add(root);
 const act={};let mixer=null;
 if(d.clips.length){mixer=new T.AnimationMixer(root);for(const c of d.clips)act[c.name]=mixer.clipAction(c);lebMixer.push(mixer)}
 if(act.Idle)act.Idle.play();
 return {root,mixer,act,teil:name=>objs[gl.nodes.findIndex(nd=>nd.name===name)]}}
// Zwischen Ruhe (Idle) und Bewegung (Move) weich überblenden
function lebGang(o,lauf,dt){
 if(!o.act.Move||!o.act.Idle)return;if(!o.act.Move.isRunning())o.act.Move.play();
 o.w=(o.w||0)+((lauf?1:0)-(o.w||0))*(1-Math.exp(-dt*8));o.act.Move.setEffectiveWeight(o.w);o.act.Idle.setEffectiveWeight(1-o.w)}

// ---------- Wahrzeichen auf dem Marktplatz und Kulisse am Horizont ----------
let lebWZteil=null;
function lebWZ(){
 const hs=MAP.start?MAP.start():[B.S().x,B.S().y],o=lebBau(LEB_WELT+'_wahrzeichen',PX,PY,PZ,1,Math.atan2(WX(hs[0])-PX,WZ(hs[1])-PZ));if(!o)return false;
 // Sauerbrunn: Rotkohl-Wasser wechselt die Farbe (sauer rot über violett und blau bis alkalisch gelb)
 const w=W===10&&o.teil('wasser');
 if(w){const wm=new T.MeshBasicMaterial({color:0xd6336c}),PH=[0xd6336c,0x9c3fbf,0x3f6fd6,0x3fb56b,0xe8d23a].map(c=>new T.Color(c));w.traverse(c=>{if(c.isMesh)c.material=wm});
  lebTick.push((dt,t)=>{const n=PH.length,f=((t*.15)%n+n)%n,i=Math.floor(f)%n;wm.color.lerpColors(PH[i],PH[(i+1)%n],smooth(f-i))})}
 lebWZteil=o;return true}
function lebKul(){
 const n=LEB_WELT+'_kulisse';if(!lebParse(n))return false;
 // Kulisse im Norden und gedreht im Süden, so breit, dass sie den Horizont füllt
 const s=Math.max(1.2,BX/32);
 for(const [z,r] of [[-BZ-14*s,0],[BZ+14*s,Math.PI]])lebBau(n,0,far(0,z,1),z,s,r);
 return true}

// ---------- Tiere ----------
const lebTick=[];
const lebFrei=(i,j,ok,r)=>{for(let v=-r;v<=r;v++)for(let u=-r;u<=r;u++)if(!ok(tile(i+u,j+v)))return false;return true};
// Plätze suchen: Feld (i,j), in dessen Umkreis r nur passende Kacheln liegen, nicht bei Leuten und Häusern
function lebPlaetze(n,ok,r,sd){
 const c=[];for(let j=r+1;j<MH-r-1;j++)for(let i=r+1;i<MW-r-1;i++)if(lebFrei(i,j,ok,r)&&!busyAt(i,j))c.push([i,j,hash(i*3+sd,j*5+sd)+(lebWegNah(i,j)?0:1)]);
 c.sort((a,b)=>a[2]-b[2]);const out=[];for(const p of c){if(out.every(o=>hypot(o[0]-p[0],o[1]-p[1])>=5))out.push(p);if(out.length>=n)break}return out}
// Nahe an Weg oder Platz (höchstens 5 Felder), damit man die Tiere beim Laufen auch sieht
const lebWegNah=(i,j)=>{for(let v=-5;v<=5;v++)for(let u=-5;u<=5;u++)if('=p'.includes(tile(i+u,j+v)))return true;return false};
// Weicher Schatten unter einem Tier
const lebSchMat=new T.MeshBasicMaterial({color:0x2a2a1e,transparent:true,opacity:.3,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2}),lebSchGeo=new T.CircleGeometry(1,18).rotateX(-Math.PI/2);
function lebSchatten(r){const m=new T.Mesh(lebSchGeo,lebSchMat);m.scale.setScalar(r);m.userData.moving=true;m.renderOrder=1;S.add(m);return m}
const lebGras=ch=>ch==='.'||ch==='=',lebNass=ch=>isWater(ch);
// Läufer: wandert im freien Gras umher, bleibt stehen, flieht vor dem Forscher (schnelle Tiere)
function lebLaeufer(n,anz,o={}){
 const P=lebPlaetze(anz,o.ok||lebGras,o.r||3,o.sd||n.length);
 for(const [i,j] of P){
  const hx=WX(i),hz=WZ(j),R=(o.r||3)*TS*.9,y0=o.y??0,t=lebBau(n,hx,H(hx,hz)+y0,hz,o.s||1,rand()*TAU);if(!t)return;
  let ziel=null,warte=rand()*4;const sch=lebSchatten(o.sch||.25);
  lebTick.push((dt)=>{
   const p=t.root.position;let v=o.v||1,flucht=false;
   if(o.flieht){try{const dx=p.x-hero.position.x,dz=p.z-hero.position.z,d=hypot(dx,dz);if(d<3.2){flucht=true;const a=Math.atan2(dx,dz);ziel=[hx+Math.sin(a)*R*.9,hz+Math.cos(a)*R*.9];v*=1.8}}catch(e){}}
   if(!ziel){warte-=dt;if(warte<=0){const a=rand()*TAU,r=R*(.3+.7*rand());ziel=[hx+Math.sin(a)*r,hz+Math.cos(a)*r]}}
   let lauf=false;
   if(ziel){const dx=ziel[0]-p.x,dz=ziel[1]-p.z,d=hypot(dx,dz);
    if(d<.08){ziel=null;warte=1.5+rand()*(o.ruhe||5)}
    else{lauf=true;const k=Math.min(d,v*dt);p.x+=dx/d*k;p.z+=dz/d*k;const want=Math.atan2(dx,dz);let dr=want-t.root.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));t.root.rotation.y+=dr*Math.min(1,dt*(flucht?14:7))}}
   const gy=H(p.x,p.z);p.y=gy+y0+(o.hops&&lauf?Math.abs(Math.sin(performance.now()/1000*9))*.12*(o.s||1):0);sch.position.set(p.x,gy+.035,p.z);
   lebGang(t,lauf,dt)})}}
// Flieger: kreisen in der Höhe (Vögel, Adler, Tauben)
function lebFlieger(n,anz,h0,h1,r0,r1,s=1){
 for(let k=0;k<anz;k++){
  const cx=(hash(k,n.length)-.5)*BX*1.4,cz=(hash(n.length,k)-.5)*BZ*1.4,r=r0+hash(k,7)*(r1-r0),h=h0+hash(k,9)*(h1-h0),sp=(.22+hash(k,3)*.15)*(k%2?1:-1)*6/r,ph=hash(k,5)*TAU;
  const t=lebBau(n,cx,h,cz,s);if(!t)return;lebGang(t,1,9);
  lebTick.push((dt,tt)=>{const a=ph+tt*sp,p=t.root.position;p.set(cx+Math.sin(a)*r,h+.8*Math.sin(tt*.5+ph),cz+Math.cos(a)*r);t.root.rotation.y=a+(sp>0?Math.PI/2:-Math.PI/2);t.root.rotation.z=sp>0?-.25:.25;lebGang(t,1,dt)})}}
// Gaukler: Schmetterlinge und Glühwürmchen tanzen über dem Gras
function lebGaukler(n,anz,s,hoch){
 for(const [i,j] of lebPlaetze(anz,lebGras,1,n.length*3)){
  const hx=WX(i),hz=WZ(j),ph=rand()*TAU,t=lebBau(n,hx,H(hx,hz)+hoch,hz,s);if(!t)return;lebGang(t,1,9);const sch=lebSchatten(.1);sch.material=lebSchMat.clone();sch.material.opacity=.15;
  lebTick.push((dt,tt)=>{const a=tt*.45+ph,p=t.root.position,x=hx+Math.sin(a)*1.6+.5*Math.sin(tt*1.3+ph),z=hz+Math.cos(a*1.3)*1.4;
   t.root.rotation.y=Math.atan2(x-p.x,z-p.z);const gy=H(x,z);p.set(x,gy+hoch+.25*Math.sin(tt*2.1+ph),z);sch.position.set(x,gy+.035,z);lebGang(t,1,dt)})}}
// Wasser: Enten und Zitteraale schwimmen an der Oberfläche, Fische springen ab und zu heraus
function lebSchwimmer(n,anz,o={}){
 for(const [i,j] of lebPlaetze(anz,lebNass,1,n.length*7)){
  const hx=WX(i),hz=WZ(j),R=TS*1.1,t=lebBau(n,hx,o.y??-.24,hz,o.s||1,rand()*TAU);if(!t)return;
  let a=rand()*TAU,sprung=-1,warte=2+rand()*5;
  lebTick.push((dt,tt)=>{const p=t.root.position;a+=dt*(o.v||.5)/R;const x=hx+Math.sin(a)*R,z=hz+Math.cos(a)*R;t.root.rotation.y=Math.atan2(x-p.x,z-p.z)||t.root.rotation.y;p.x=x;p.z=z;
   if(o.springt){warte-=dt;if(warte<0&&sprung<0){sprung=0;warte=4+rand()*7}
    if(sprung>=0){sprung+=dt/.9;p.y=-.7+1.25*Math.sin(Math.min(1,sprung)*Math.PI);t.root.rotation.x=-.9*Math.cos(Math.min(1,sprung)*Math.PI);if(sprung>=1){sprung=-1;lebFx('tropfen',x,-.1,z,6)}}
    else{p.y=-.7;t.root.rotation.x=0}}
   else p.y=(o.y??-.24)+.03*Math.sin(tt*2+a);
   lebGang(t,1,dt)})}}
// Wolken ziehen langsam über den Himmel
function lebWolken(anz){
 for(let k=0;k<anz;k++){
  const x0=(hash(k,1)*2-1)*(BX+30),z=(hash(k,2)*2-1)*(BZ+20),h=24+hash(k,3)*10,s=.8+hash(k,4)*.7,sp=.5+hash(k,5)*.4,L=BX+45;
  const t=lebBau('wolke_'+(k%3+1),x0,h,z,s,hash(k,6)*TAU);if(!t)return;
  lebTick.push((dt,tt)=>{t.root.position.x=((x0+L+tt*sp)%(2*L)+2*L)%(2*L)-L})}}

// ---------- Effekte: kleine Teilchenbilder steigen auf, wirbeln und verblassen ----------
const FX_AN=!!R.isWebGLRenderer&&FX_NAMEN.every(n=>lebBild[n]),fxTex={},fxFrei=[],fxAktiv=[];
if(FX_AN)for(const n of FX_NAMEN){const t=new T.Texture(lebBild[n]);t.colorSpace=T.SRGBColorSpace;t.needsUpdate=true;fxTex[n]=t}
const FX_FARBE={funke:0xffb347,stern:0xffd23f,glitzer:0xfff3a8,blase:0x9fe8ff,dampf:0xffffff,flamme:0xff7a2a,tropfen:0x6fc3ff,kristall:0xc8e6ff,blitz:0xbfe8ff,ring:0xffffff};
function fxTeil(bild,x,y,z,o){
 if(!FX_AN||fxAktiv.length>320)return;
 let sp=fxFrei.pop();if(!sp){sp=new T.Sprite(new T.SpriteMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}));sp.userData.moving=true;sp.renderOrder=5;S.add(sp)}
 sp.material.map=fxTex[bild];sp.material.color.setHex(o.c??FX_FARBE[bild]);sp.material.rotation=rand()*TAU;sp.material.needsUpdate=true;
 sp.visible=false;sp.position.set(x,y,z);
 fxAktiv.push({sp,a:-(o.d||0),L:o.L||1.2,p:[x,y,z],v:o.v||[0,0,0],g:o.g||0,s0:o.s0??.3,s1:o.s1??.1,rot:o.rot||0,wirbel:o.wirbel||0})}
const rnd=(a,b)=>a+rand()*(b-a);
const kugel=sp=>{const a=rand()*TAU,b=Math.acos(rand()*2-1);return [Math.sin(b)*Math.cos(a)*sp,Math.cos(b)*sp,Math.sin(b)*Math.sin(a)*sp]};
// Muster je Moment: fang (Stoffmon gefangen), evo (Weiterentwicklung), glitzer (Truhe, Rätsel, Fund), abzeichen (Feuerwerk), futter (Füttern)
function lebFx(art,x,y,z,n){
 if(!FX_AN)return;
 if(x==null){try{x=hero.position.x;z=hero.position.z;y=hero.position.y+1.1}catch(e){return}}
 if(art==='fang'){fxTeil('ring',x,y,z,{L:.9,s0:.4,s1:4.5});fxTeil('ring',x,y,z,{L:1.1,d:.25,s0:.3,s1:3.2,c:0xffd23f});
  for(let k=0;k<16;k++){const v=kugel(rnd(2,3.5));v[1]=Math.abs(v[1])+1;fxTeil('stern',x,y,z,{v,g:-4,L:rnd(.9,1.4),s0:.45,s1:.1,rot:rnd(-4,4)})}}
 else if(art==='evo'){fxTeil('ring',x,y+.2,z,{L:1.6,s0:.3,s1:5,c:0xbfe8ff});
  for(let k=0;k<36;k++)fxTeil('glitzer',x,y-.9,z,{d:k*.04,L:1.6,wirbel:k*.7,v:[0,1.6,0],s0:.35,s1:.15,c:[0xffffff,0xfff3a8,0xbfe8ff][k%3]});
  for(let k=0;k<14;k++)fxTeil('stern',x,y+1.5,z,{d:1.5,v:kugel(rnd(1.5,3)),g:-2,L:1.2,s0:.4,s1:.05})}
 else if(art==='glitzer'){for(let k=0;k<(n||20);k++)fxTeil('glitzer',x+rnd(-.5,.5),y+rnd(-.4,.3),z+rnd(-.5,.5),{d:rnd(0,.5),v:[rnd(-.2,.2),rnd(.8,1.6),rnd(-.2,.2)],L:rnd(.9,1.5),s0:rnd(.2,.4),s1:.05,rot:rnd(-3,3)})}
 else if(art==='abzeichen'){for(let b=0;b<3;b++){const bx=x+rnd(-1.5,1.5),by=y+2.6+rnd(0,1),bz=z+rnd(-1.5,1.5),c=[0xffd23f,0xff6fae,0x7fd8ff][b];
   for(let k=0;k<20;k++)fxTeil(k%2?'stern':'funke',bx,by,bz,{d:b*.35,v:kugel(rnd(2.5,3.5)),g:-3,L:rnd(1,1.5),s0:.4,s1:.05,c})}}
 else if(art==='futter'){for(let k=0;k<12;k++)fxTeil(k%3?'blase':'tropfen',x+rnd(-.4,.4),y-.4,z+rnd(-.4,.4),{d:rnd(0,.6),v:[rnd(-.15,.15),rnd(.6,1.2),rnd(-.15,.15)],L:rnd(1,1.6),s0:.15,s1:.35})}
 else if(art==='tropfen'){for(let k=0;k<(n||8);k++)fxTeil('tropfen',x,y,z,{v:[rnd(-1,1),rnd(1.5,2.5),rnd(-1,1)],g:-9,L:.5,s0:.15,s1:.08})}}
function fxSchritt(dt){
 for(let k=fxAktiv.length-1;k>=0;k--){const f=fxAktiv[k];f.a+=dt;if(f.a<0)continue;
  const q=f.a/f.L,sp=f.sp;if(q>=1){sp.visible=false;fxAktiv.splice(k,1);fxFrei.push(sp);continue}
  const a=f.a;let x=f.p[0]+f.v[0]*a,y=f.p[1]+f.v[1]*a+.5*f.g*a*a,z=f.p[2]+f.v[2]*a;
  if(f.wirbel){const w=f.wirbel+a*6,r=.9*(1-q*.6);x+=Math.cos(w)*r;z+=Math.sin(w)*r}
  sp.visible=true;sp.position.set(x,y,z);sp.scale.setScalar(f.s0+(f.s1-f.s0)*q);sp.material.opacity=Math.min(1,a*8)*(1-q*q);sp.material.rotation+=f.rot*dt}}
// Dauernder leiser Effekt am Wahrzeichen
const FX_WZ={3:['funke',6.2,.12],4:['flamme',3.4,.1],7:['kristall',5,.35],8:['blitz',5.9,.5],10:['dampf',4.6,.25]}[W];
let fxUhr=0;
function fxWahrzeichen(dt){
 if(!FX_WZ||!lebWZteil)return;fxUhr-=dt;if(fxUhr>0)return;fxUhr=FX_WZ[2]*(.6+rand()*.8);
 const [b,h]=FX_WZ,a=rand()*TAU,r=b==='flamme'?rand()*.9:rand()*.6;
 fxTeil(b,PX+Math.cos(a)*r,PY+h,PZ+Math.sin(a)*r,b==='dampf'?{v:[rnd(-.1,.1),.7,rnd(-.1,.1)],L:2.4,s0:.5,s1:1.6}:b==='flamme'?{v:[0,1.1,0],L:.7,s0:.5,s1:.1}:b==='kristall'?{v:[0,.5,0],L:1.4,s0:.25,s1:.05,rot:2}:{v:kugel(1.2),g:-1.5,L:.6,s0:.3,s1:.05})}

// ---------- Luft: Pollen, Funken, Schneeflocken oder Blasen schweben um den Forscher ----------
// [Bild, Farbe, Anzahl, Größe, Fallen(+)/Steigen(-), additiv]
const LUFT={4:['funke',0xffa040,34,.12,-.55,1],6:['glitzer',0xffb3e0,30,.16,-.08,1],7:['kristall',0xffffff,60,.14,.7,0],10:['blase',0xcff6ff,26,.2,-.35,0]}[W]||['funke',0xfff2b0,40,.08,-.03,0];
const luft=[];let luftHx=0,luftHz=0;
function lebLuft(){
 if(!FX_AN)return;const [b,c,n,gr,,add]=LUFT;
 for(let k=0;k<n;k++){const sp=new T.Sprite(new T.SpriteMaterial({map:fxTex[b],color:c,transparent:true,depthWrite:false,fog:false,opacity:add?.75:.55,blending:add?T.AdditiveBlending:T.NormalBlending}));
  sp.userData.moving=true;sp.renderOrder=4;sp.scale.setScalar(gr*(.7+rand()*.6));S.add(sp);
  luft.push({sp,x:rnd(-10,10),y:rnd(.2,4.5),z:rnd(-10,10),ph:rand()*TAU,w:.6+rand()*.8})}}
function luftSchritt(dt,t){
 if(!luft.length)return;let hx=0,hz=0,hy=0;try{hx=hero.position.x;hz=hero.position.z;hy=hero.position.y}catch(e){}
 const fall=LUFT[4];
 for(const f of luft){
  f.y-=fall*f.w*dt;f.x+=(Math.sin(t*.7*f.w+f.ph)*.35+.12)*dt;f.z+=Math.cos(t*.5*f.w+f.ph*1.3)*.3*dt;
  if(f.y<0)f.y+=4.6;if(f.y>4.6)f.y-=4.6;
  let rx=f.x-hx,rz=f.z-hz;if(rx>10)f.x-=20;if(rx<-10)f.x+=20;if(rz>10)f.z-=20;if(rz<-10)f.z+=20;
  f.sp.position.set(f.x,hy+f.y,f.z);f.sp.material.rotation=f.ph+t*.3*f.w;
  const rand_=Math.min(1,f.y*2,(4.6-f.y)*2);f.sp.material.opacity=(LUFT[5]?.75:.55)*rand_*(.6+.4*Math.sin(t*2*f.w+f.ph))}}

// ---------- Alles einsetzen (aufgerufen von welt_gepraege.js nach dem Gepräge der Welt) ----------
function lebStart(){
 lebWolken(W===9?12:7);
 lebFlieger('vogel',7,5,11,6,14,1.6);
 lebGaukler('schmetterling',12,3,.9);
 lebLaeufer('katze',2,{v:.9,ruhe:9,sch:.3});
 lebLaeufer('hase',4,{v:2,flieht:true,hops:true,sd:11,sch:.28});
 lebLaeufer('eichhoernchen',3,{v:1.6,flieht:true,sd:23,sch:.2});
 lebSchwimmer('ente',2,{v:.45,y:-.26});
 lebSchwimmer('fisch',3,{v:.8,s:2.2,springt:true});
 ({3:()=>lebGaukler('gluehwuermchen',4,1.6,1.3),4:()=>lebLaeufer('salamander',3,{v:.5,s:3,r:2,sd:41}),5:()=>lebLaeufer('maulwurf',2,{v:.4,s:3,r:2,ruhe:8,sd:43}),
   6:()=>{lebLaeufer('taube',4,{v:.6,ok:ch=>ch==='p'||ch==='=',r:1,sd:47});lebFlieger('taube',2,5,8,5,9)},7:()=>lebLaeufer('schneehase',3,{v:2,flieht:true,hops:true,ok:ch=>ch==='.'||ch==='e'||ch==='=',sd:53}),
   8:()=>lebSchwimmer('zitteraal',2,{v:.35,y:-.3}),9:()=>lebFlieger('adler',2,20,28,18,26,1.3),10:()=>lebLaeufer('frosch',3,{v:.8,s:2.5,hops:true,r:1,ok:ch=>ch==='.'||isWater(ch),sd:59}),
   11:()=>lebLaeufer('kuh',2,{v:.5,r:3,ruhe:10,sd:61})}[W]||(()=>{}))();
 // Effekte aus dem 2D-Spiel (Fangen, Weiterentwicklung, Abzeichen, Füttern, Truhe)
 B.onFx=k=>lebFx(k);
 lebLuft();
 let alt=null;
 movers.push(t=>{const dt=alt==null?0:Math.min(.1,Math.max(0,t-alt));alt=t;for(const m of lebMixer)m.update(dt);for(const f of lebTick)f(dt,t);fxWahrzeichen(dt);fxSchritt(dt);luftSchritt(dt,t)})}
if(/dbg/.test(location.search))window.LEB={luft,lebFx,lebBytes,lebMixer,fxAktiv,lebParse,wz:()=>lebWZteil,BX,BZ};
