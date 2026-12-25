//---TEIL 1---
// ===== Welten 1 und 2 (Kolbenhausen, Salzhafen): Bodenbilder, Bäume, Laternen, Tiere, Wolken und Effekte =====
// Eingesetzt von 3d/einbau_welt12.py (zwischen den Marken L12). Astras Dateien wie in den Welten 3 bis 11.
// Teil 1 lädt, Teil 2 macht Boden und Bäume (vor dem Einbacken), Teil 3 bringt Tiere, Wolken und Effekte.
var leben12Fn=null;
const B12_BILDER=['gras','weg','schnee','erde','fels','sand'],umg12Bytes={},bild12={},leb12Bytes={},FX12_NAMEN='funke stern glitzer blase dampf flamme tropfen kristall blitz ring'.split(' ');
const UMG12='laubbaum_1 laubbaum_2 laubbaum_3 nadelbaum_1 nadelbaum_2 nadelbaum_schnee laterne bank'.split(' ');
const WZ12=W12===1?['kolbenhausen_wahrzeichen','kolbenhausen_kulisse']:['salzhafen_wahrzeichen','salzhafen_kulisse','salzhafen_schiffe'];
const TIER12=('vogel schmetterling ente fisch katze hase eichhoernchen wolke_1 wolke_2 wolke_3 '+(W12===1?'frosch schneehase salamander maulwurf':'taube')).split(' ');
await Promise.all([
 ...UMG12.map(n=>fetch('./models/umgebung/'+n+'.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)umg12Bytes[n]=b}).catch(()=>{})),
 ...WZ12.map(n=>fetch('./models/wahrzeichen/'+n+'.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)leb12Bytes[n]=b}).catch(()=>{})),
 ...TIER12.map(n=>fetch('./models/tiere/'+n+'.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)leb12Bytes[n]=b}).catch(()=>{})),
 ...B12_BILDER.map(n=>new Promise(res=>{const im=new Image();im.onload=()=>{bild12[n]=im;res()};im.onerror=()=>res();im.src='./textures/'+n+'.jpg'})),
 ...FX12_NAMEN.map(n=>new Promise(res=>{const im=new Image();im.onload=()=>{bild12['fx_'+n]=im;res()};im.onerror=()=>res();im.src='./textures/effekte/'+n+'.png'}))]);
//---TEIL 2---
// ---------- Boden: Licht bleibt eingebacken, das Bodenbild kommt im Shader dazu ----------
// Fächer: 0 Gras, 1 Weg, 2 Schnee (in Salzhafen: Salzwiese), 3 Erde (Vulkanfeld), 4 Fels, 5 Sand
const BODEN12=!!R.isWebGLRenderer&&B12_BILDER.every(n=>bild12[n]);
function b12Hell(n){const c=document.createElement('canvas');c.width=c.height=32;const x=c.getContext('2d');x.drawImage(bild12[n],0,0,32,32);const d=x.getImageData(0,0,32,32).data;let s=0;for(let i=0;i<d.length;i+=4)s+=.3*d[i]+.59*d[i+1]+.11*d[i+2];s/=d.length/4*255;return Math.min(1.6,.58/Math.max(.2,s))}
function b12Tex(n){const t=new T.Texture(bild12[n]);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=Math.min(8,R.capabilities.getMaxAnisotropy());t.needsUpdate=true;return t}
function boden12W(x,z,y){
 const w=[1,0,0,0,0,0],put=(k,a)=>{if(!(a>0))return;a=Math.min(1,a);for(let i=0;i<6;i++)w[i]*=1-a;w[k]+=a};
 const weg=smooth(.7-(wayD(x,z)+.21*noise(x*6,z*5))*2.8);
 if(W12===1){
  const [s,m,a]=biome(x,z),dv=hypot(x-VOL[0],z-VOL[1]);
  put(4,m);put(3,a);put(4,smooth((19-dv)/6));put(2,s);put(1,weg*(1-.5*m));put(5,smooth((1.3-lakeD(x,z))/.16)*(1-s));
  const out=Math.max(Math.abs(x)-BX,Math.abs(z)-BZ);if(out>0)put(4,smooth((y-5.5)/3)*(1-s))}
 else{
  const [s,du,be]=biome(x,z);put(2,s);put(5,Math.max(du,be));put(1,weg*(1-be));
  const out=Math.max(Math.abs(x)-BX,-z-BZ);if(out>0)put(4,smooth((y-6.3)/2.5))}
 return w}
// Grundfarbe: hellgrau mit einem Hauch der alten Farbe; Lava, Krater und Unterwasser behalten ihre Farbe
function boden12Farbe(x,z,y,c0){
 let k=Math.max(.28,smooth(-y*1.5));
 if(W12===1){const dv=hypot(x-VOL[0],z-VOL[1]);k=Math.max(k,smooth((4.2-dv)/2.2),.9*smooth(1.75-lavaD(x,z)))}
 return tint(tone(0xd6d6d6,.9+.16*fb(x*.78,z*.82)),c0,k)}
const boden12Mat=BODEN12?new T.ShaderMaterial({
 uniforms:Object.assign(Object.fromEntries(B12_BILDER.map((n,k)=>['t'+k,{value:b12Tex(n)}])),{ka:{value:new T.Vector3(...B12_BILDER.slice(0,3).map(b12Hell))},kb:{value:new T.Vector3(...B12_BILDER.slice(3).map(b12Hell))}}),
 vertexShader:fogCode+`
attribute vec3 dye;attribute vec3 wa;attribute vec3 wb;
varying vec3 col;varying vec3 va;varying vec3 vb;varying vec2 bu;varying float fo;
void main(){vec4 eye=modelViewMatrix*vec4(position,1.);col=dye;va=wa;vb=wb;bu=position.xz;fo=aerial(-eye.z);gl_Position=projectionMatrix*eye;}`,
 fragmentShader:fogCode+`
uniform vec3 ka;uniform vec3 kb;uniform sampler2D t0;uniform sampler2D t1;uniform sampler2D t2;uniform sampler2D t3;uniform sampler2D t4;uniform sampler2D t5;
varying vec3 col;varying vec3 va;varying vec3 vb;varying vec2 bu;varying float fo;
void main(){
 vec3 a=va*ka,b=vb*kb;
 vec3 c=texture2D(t0,bu*.34).rgb*a.x+texture2D(t1,bu*.4).rgb*a.y+texture2D(t2,bu*.3).rgb*a.z
       +texture2D(t3,bu*.34).rgb*b.x+texture2D(t4,bu*.25).rgb*b.y+texture2D(t5,bu*.3).rgb*b.z;
 gl_FragColor=vec4(mix(col*c*1.25,fogColor,fo),1.);}`}):null;
if(boden12Mat)boden12Mat.color=new T.Color(0xffffff);
// In bake(): Bodenteile eines Landschaftsstücks bekommen das Bodenbild, der Rest bleibt wie er ist
function boden12Split(o,g){
 if(!boden12Mat)return;
 const land=[],rest=[],I=g.idx;let has=false;
 for(const [kind,a,b,i0,i1] of g.spans){const dst=kind==='land'?land:rest;for(let k=i0;k<i1;k++)dst.push(I[k]);if(kind==='land')has=true}
 if(!has)return;
 const geo=o.geometry,P=geo.attributes.position,wa=new Float32Array(P.count*3),wb=new Float32Array(P.count*3);
 for(const [kind,a,b] of g.spans)if(kind==='land')for(let v=a;v<b;v++){const w=boden12W(P.getX(v),P.getZ(v),P.getY(v));wa.set(w.slice(0,3),v*3);wb.set(w.slice(3),v*3)}
 geo.setIndex(new T.BufferAttribute(new Uint32Array(rest),1));
 const lg=new T.BufferGeometry();lg.setAttribute('position',P);lg.setAttribute('dye',geo.attributes.dye);
 lg.setAttribute('wa',new T.BufferAttribute(wa,3));lg.setAttribute('wb',new T.BufferAttribute(wb,3));lg.setIndex(new T.BufferAttribute(new Uint32Array(land),1));
 const m=new T.Mesh(lg,boden12Mat);m.userData.fixed=true;S.add(m)}
// ---------- Bäume und Laternen aus Astras Umgebungsmodellen (werden eingebacken wie die Grundformen) ----------
const umg12Cache={},disp12=x=>x<.0031308?12.92*x:1.055*Math.pow(x,1/2.4)-.055;
function umg12Geo(n,tnt){
 const key=n+'|'+(tnt??'');if(umg12Cache[key])return umg12Cache[key];
 const buf=umg12Bytes[n];if(!buf)return null;
 try{
  const dv=new DataView(buf),len=dv.getUint32(12,true),gl=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,len))),off=20+len+8;
  const rd=(i,Ty)=>{const a=gl.accessors[i],b=gl.bufferViews[a.bufferView],k={SCALAR:1,VEC3:3,VEC4:4}[a.type],s=off+(b.byteOffset||0)+(a.byteOffset||0);return new Ty(buf.slice(s,s+a.count*k*Ty.BYTES_PER_ELEMENT))};
  const pr=gl.meshes[0].primitives[0],at=pr.attributes,pos=rd(at.POSITION,Float32Array),nor=rd(at.NORMAL,Float32Array);
  const ca=gl.accessors[at.COLOR_0],c8=rd(at.COLOR_0,ca.componentType===5123?Uint16Array:Uint8Array),cs=ca.type==='VEC4'?4:3,mx=ca.componentType===5123?65535:255,cnt=pos.length/3,pig=new Float32Array(cnt*3);
  let tr,tg,tb,tl;if(tnt!=null){tr=(tnt>>16)/255;tg=(tnt>>8&255)/255;tb=(tnt&255)/255;tl=Math.max(.05,.3*tr+.59*tg+.11*tb)}
  for(let i=0;i<cnt;i++){
   let r=disp12(c8[i*cs]/mx),g=disp12(c8[i*cs+1]/mx),b=disp12(c8[i*cs+2]/mx);
   if(tnt!=null&&g>r*1.05&&g>b*1.05){const l=(.3*r+.59*g+.11*b)/tl;r=mix(r,Math.min(1,tr*l),.85);g=mix(g,Math.min(1,tg*l),.85);b=mix(b,Math.min(1,tb*l),.85)}
   pig[i*3]=r;pig[i*3+1]=g;pig[i*3+2]=b}
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.BufferAttribute(pos,3));geo.setAttribute('normal',new T.BufferAttribute(nor,3));geo.setAttribute('pigment',new T.BufferAttribute(pig,3));
  if(pr.indices!=null){const ia=gl.accessors[pr.indices];geo.setIndex(new T.BufferAttribute(rd(pr.indices,ia.componentType===5125?Uint32Array:Uint16Array),1))}
  return umg12Cache[key]=geo}catch(err){console.warn('Umgebungsmodell '+n,err);return null}}
function umg12(n,x,z,o={}){
 const geo=umg12Geo(n,o.tint);if(!geo)return null;
 const m=new T.Mesh(geo,solid);type(m,o.kind||'normal');m.position.set(x,o.y??H(x,z)-.03,z);m.rotation.y=o.rot??rand()*TAU;m.scale.setScalar(o.s||1);S.add(m);return m}
// Laubbaum statt tree2 (Blütenbäume bekommen rosa Laub), Nadelbaum statt pine
function baum12(x,z,h,bluete){
 const n='laubbaum_'+(1+Math.floor(hash(Math.round(x*7),Math.round(z*7))*3)%3);
 if(!umg12(n,x,z,{s:.75+h*.2,kind:'leaf',y:H(x,z)-.05,tint:bluete?0xf2a7c8:undefined}))return false;
 obstacles.push([x,z,.26*h]);return true}
function nadel12(x,z,h,snowy){
 const n=snowy?'nadelbaum_schnee':hash(Math.round(x*5),Math.round(z*5))<.5?'nadelbaum_1':'nadelbaum_2';
 if(!umg12(n,x,z,{s:.55+h*.2,kind:'leaf',y:H(x,z)-.05}))return false;
 obstacles.push([x,z,.3*h]);return true}
//---TEIL 3---
// ---------- Tiere, Wolken und Effekte (bewegte Teile, werden nicht eingebacken) ----------
const leb12Glas=new T.MeshLambertMaterial({vertexColors:true,transparent:true,opacity:.32,depthWrite:false,side:T.DoubleSide});
const leb12M=([g,h,gl])=>gl?leb12Glas:h?leb12Hell:leb12Mat;
const leb12Cache={},leb12Mat=new T.MeshLambertMaterial({vertexColors:true}),leb12Hell=new T.MeshBasicMaterial({vertexColors:true}),leb12Mixer=[],leb12Tick=[];
function leb12Parse(n){
 if(n in leb12Cache)return leb12Cache[n];const buf=leb12Bytes[n];if(!buf)return leb12Cache[n]=null;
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
   const mt=(gl.materials||[])[p.material]||{};return [g,!!(mt.extensions&&mt.extensions.KHR_materials_unlit)||!!mt.emissiveFactor,mt.alphaMode==='BLEND']}));
  const clips=(gl.animations||[]).map(a=>new T.AnimationClip(a.name,-1,a.channels.map(({sampler,target})=>{
   const s=a.samplers[sampler],p=target.path,Tr=p==='rotation'?T.QuaternionKeyframeTrack:T.VectorKeyframeTrack;
   return new Tr('n'+target.node+'.'+(p==='rotation'?'quaternion':p==='translation'?'position':'scale'),rd(s.input),rd(s.output),s.interpolation==='STEP'?T.InterpolateDiscrete:undefined)})));
  return leb12Cache[n]={gl,geos,clips};
 }catch(e){console.warn('Modell nicht lesbar:',n,e);return leb12Cache[n]=null}}
function leb12Bau(n,x,y,z,s=1,rot=0){
 const d=leb12Parse(n);if(!d)return null;const gl=d.gl;
 const objs=gl.nodes.map((nd,i)=>{let o;
  if(nd.mesh!=null){const ps=d.geos[nd.mesh];if(ps.length===1)o=new T.Mesh(ps[0][0],leb12M(ps[0]));else{o=new T.Group();for(const q of ps)o.add(new T.Mesh(q[0],leb12M(q)))}}
  else o=new T.Group();
  o.name='n'+i;if(nd.translation)o.position.fromArray(nd.translation);if(nd.rotation)o.quaternion.fromArray(nd.rotation);if(nd.scale)o.scale.fromArray(nd.scale);
  o.traverse(c=>{c.userData.moving=true;if(c.material===leb12Glas)c.renderOrder=3});return o});
 gl.nodes.forEach((nd,i)=>(nd.children||[]).forEach(c=>objs[i].add(objs[c])));
 const root=new T.Group();for(const r of gl.scenes[gl.scene||0].nodes)root.add(objs[r]);
 root.position.set(x,y,z);root.scale.setScalar(s);root.rotation.order='YXZ';root.rotation.y=rot;root.userData.moving=1;S.add(root);
 const act={};if(d.clips.length){const mixer=new T.AnimationMixer(root);for(const c of d.clips)act[c.name]=mixer.clipAction(c);leb12Mixer.push(mixer)}
 if(act.Idle)act.Idle.play();
 return {root,act}}
function leb12Gang(o,lauf,dt){
 if(!o.act.Move||!o.act.Idle)return;if(!o.act.Move.isRunning())o.act.Move.play();
 o.w=(o.w||0)+((lauf?1:0)-(o.w||0))*(1-Math.exp(-dt*8));o.act.Move.setEffectiveWeight(o.w);o.act.Idle.setEffectiveWeight(1-o.w)}
// Freie Stelle: begehbar im Umkreis r, nicht bei Leuten und Stoffmon
const frei12=(x,z,r)=>valid(x,z)&&[0,1,2,3,4,5,6,7].every(k=>valid(x+Math.cos(k*.785)*r,z+Math.sin(k*.785)*r))&&!actors.some(a=>hypot(a.x-x,a.z-z)<3);
function plaetze12(n,ok,r){const out=[];for(let k=0;k<900&&out.length<n;k++){const x=(rand()*2-1)*BX*.95,z=(rand()*2-1)*BZ*.95;if((k>=600||wegNah12(x,z))&&ok(x,z)&&frei12(x,z,r)&&out.every(p=>hypot(p[0]-x,p[1]-z)>5))out.push([x,z])}return out}
// Nahe am Weg (dort kommt man vorbei)
const wegNah12=(x,z)=>{try{return wayD(x,z)<5}catch(e){return true}};
// Weicher Schatten unter einem Tier
const sch12Mat=new T.MeshBasicMaterial({color:0x2a2a1e,transparent:true,opacity:.3,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2}),sch12Geo=new T.CircleGeometry(1,18).rotateX(-Math.PI/2);
function schatten12(r,op){const m=new T.Mesh(sch12Geo,op?sch12Mat.clone():sch12Mat);if(op)m.material.opacity=op;m.scale.setScalar(r);m.userData.moving=true;m.renderOrder=1;S.add(m);return m}
const alle12=()=>true;
// Läufer: wandert umher, bleibt stehen, flieht vor dem Forscher (schnelle Tiere)
function laeufer12(n,anz,o={}){
 for(const [hx,hz] of plaetze12(anz,o.ok||alle12,o.r||2.5)){
  const R=o.r||2.5,y0=o.y||0,t=leb12Bau(n,hx,H(hx,hz)+y0,hz,o.s||1,rand()*TAU);if(!t)return;
  let ziel=null,warte=rand()*4;const sch=schatten12(o.sch||.25);
  leb12Tick.push(dt=>{
   const p=t.root.position;let v=o.v||1,flucht=false;
   if(o.flieht){const dx=p.x-hero.position.x,dz=p.z-hero.position.z;if(hypot(dx,dz)<3.2){flucht=true;const a=Math.atan2(dx,dz);ziel=[hx+Math.sin(a)*R*.9,hz+Math.cos(a)*R*.9];v*=1.8}}
   if(!ziel){warte-=dt;if(warte<=0){const a=rand()*TAU,r=R*(.3+.7*rand());ziel=[hx+Math.sin(a)*r,hz+Math.cos(a)*r]}}
   let lauf=false;
   if(ziel){const dx=ziel[0]-p.x,dz=ziel[1]-p.z,d=hypot(dx,dz);
    if(d<.08){ziel=null;warte=1.5+rand()*(o.ruhe||5)}
    else{lauf=true;const k=Math.min(d,v*dt);p.x+=dx/d*k;p.z+=dz/d*k;let dr=Math.atan2(dx,dz)-t.root.rotation.y;dr=Math.atan2(Math.sin(dr),Math.cos(dr));t.root.rotation.y+=dr*Math.min(1,dt*(flucht?14:7))}}
   const gy=H(p.x,p.z);p.y=gy+y0+(o.hops&&lauf?Math.abs(Math.sin(performance.now()/1000*9))*.12*(o.s||1):0);sch.position.set(p.x,gy+.035,p.z);
   leb12Gang(t,lauf,dt)})}}
function flieger12(n,anz,h0,h1,r0,r1,s=1){
 for(let k=0;k<anz;k++){
  const cx=(hash(k,n.length)-.5)*BX*1.4,cz=(hash(n.length,k)-.5)*BZ*1.4,r=r0+hash(k,7)*(r1-r0),h=h0+hash(k,9)*(h1-h0),sp=(.22+hash(k,3)*.15)*(k%2?1:-1)*6/r,ph=hash(k,5)*TAU;
  const t=leb12Bau(n,cx,h,cz,s);if(!t)return;
  leb12Tick.push((dt,tt)=>{const a=ph+tt*sp;t.root.position.set(cx+Math.sin(a)*r,h+.8*Math.sin(tt*.5+ph),cz+Math.cos(a)*r);t.root.rotation.y=a+(sp>0?Math.PI/2:-Math.PI/2);t.root.rotation.z=sp>0?-.25:.25;leb12Gang(t,1,dt)})}}
function gaukler12(n,anz,s,hoch){
 for(const [hx,hz] of plaetze12(anz,alle12,1)){
  const ph=rand()*TAU,t=leb12Bau(n,hx,H(hx,hz)+hoch,hz,s);if(!t)return;const sch=schatten12(.1,.15);
  leb12Tick.push((dt,tt)=>{const a=tt*.45+ph,p=t.root.position,x=hx+Math.sin(a)*1.6+.5*Math.sin(tt*1.3+ph),z=hz+Math.cos(a*1.3)*1.4;
   t.root.rotation.y=Math.atan2(x-p.x,z-p.z);const gy=H(x,z);p.set(x,gy+hoch+.25*Math.sin(tt*2.1+ph),z);sch.position.set(x,gy+.035,z);leb12Gang(t,1,dt)})}}
// Wasser: Wasserspiegel bei -0,18; Enten schwimmen, Fische springen ab und zu heraus
function schwimmer12(n,orte,o={}){
 for(const [hx,hz] of orte){
  const R=o.r||1.6,t=leb12Bau(n,hx,-.24,hz,o.s||1,rand()*TAU);if(!t)return;
  let a=rand()*TAU,sprung=-1,warte=2+rand()*5;
  leb12Tick.push((dt,tt)=>{const p=t.root.position;a+=dt*(o.v||.5)/R;const x=hx+Math.sin(a)*R,z=hz+Math.cos(a)*R;t.root.rotation.y=Math.atan2(x-p.x,z-p.z)||t.root.rotation.y;p.x=x;p.z=z;
   if(o.springt){warte-=dt;if(warte<0&&sprung<0){sprung=0;warte=4+rand()*7}
    if(sprung>=0){sprung+=dt/.9;p.y=-.7+1.25*Math.sin(Math.min(1,sprung)*Math.PI);t.root.rotation.x=-.9*Math.cos(Math.min(1,sprung)*Math.PI);if(sprung>=1){sprung=-1;fx12('tropfen',x,-.1,z,6)}}
    else{p.y=-.7;t.root.rotation.x=0}}
   else p.y=-.25+.03*Math.sin(tt*2+a);
   leb12Gang(t,1,dt)})}}
function wolken12(anz){
 for(let k=0;k<anz;k++){
  const x0=(hash(k,1)*2-1)*(BX+30),z=(hash(k,2)*2-1)*(BZ+20),h=24+hash(k,3)*10,s=.8+hash(k,4)*.7,sp=.5+hash(k,5)*.4,L=BX+45;
  const t=leb12Bau('wolke_'+(k%3+1),x0,h,z,s,hash(k,6)*TAU);if(!t)return;
  leb12Tick.push((dt,tt)=>{t.root.position.x=((x0+L+tt*sp)%(2*L)+2*L)%(2*L)-L})}}
// Effekte: kleine Teilchenbilder steigen auf, wirbeln und verblassen (nur mit WebGL)
const FX12_AN=!!R.isWebGLRenderer&&FX12_NAMEN.every(n=>bild12['fx_'+n]),fx12Tex={},fx12Frei=[],fx12Aktiv=[];
if(FX12_AN)for(const n of FX12_NAMEN){const t=new T.Texture(bild12['fx_'+n]);t.colorSpace=T.SRGBColorSpace;t.needsUpdate=true;fx12Tex[n]=t}
const FX12_FARBE={funke:0xffb347,stern:0xffd23f,glitzer:0xfff3a8,blase:0x9fe8ff,dampf:0xffffff,flamme:0xff7a2a,tropfen:0x6fc3ff,kristall:0xc8e6ff,blitz:0xbfe8ff,ring:0xffffff};
function fx12Teil(bild,x,y,z,o){
 if(!FX12_AN||fx12Aktiv.length>320)return;
 let sp=fx12Frei.pop();if(!sp){sp=new T.Sprite(new T.SpriteMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}));sp.userData.moving=true;sp.renderOrder=5;S.add(sp)}
 sp.material.map=fx12Tex[bild];sp.material.color.setHex(o.c??FX12_FARBE[bild]);sp.material.rotation=rand()*TAU;sp.material.needsUpdate=true;sp.visible=false;sp.position.set(x,y,z);
 fx12Aktiv.push({sp,a:-(o.d||0),L:o.L||1.2,p:[x,y,z],v:o.v||[0,0,0],g:o.g||0,s0:o.s0??.3,s1:o.s1??.1,rot:o.rot||0,wirbel:o.wirbel||0})}
const rnd12=(a,b)=>a+rand()*(b-a),kugel12=sp=>{const a=rand()*TAU,b=Math.acos(rand()*2-1);return [Math.sin(b)*Math.cos(a)*sp,Math.cos(b)*sp,Math.sin(b)*Math.sin(a)*sp]};
// fang (Stoffmon gefangen), evo (Weiterentwicklung), glitzer (Truhe, Fund), abzeichen (Feuerwerk), futter (Füttern), tropfen (Fisch)
function fx12(art,x,y,z,n){
 if(!FX12_AN)return;
 if(x==null){x=hero.position.x;z=hero.position.z;y=hero.position.y+1.1}
 if(art==='fang'){fx12Teil('ring',x,y,z,{L:.9,s0:.4,s1:4.5});fx12Teil('ring',x,y,z,{L:1.1,d:.25,s0:.3,s1:3.2,c:0xffd23f});
  for(let k=0;k<16;k++){const v=kugel12(rnd12(2,3.5));v[1]=Math.abs(v[1])+1;fx12Teil('stern',x,y,z,{v,g:-4,L:rnd12(.9,1.4),s0:.45,s1:.1,rot:rnd12(-4,4)})}}
 else if(art==='evo'){fx12Teil('ring',x,y+.2,z,{L:1.6,s0:.3,s1:5,c:0xbfe8ff});
  for(let k=0;k<36;k++)fx12Teil('glitzer',x,y-.9,z,{d:k*.04,L:1.6,wirbel:k*.7,v:[0,1.6,0],s0:.35,s1:.15,c:[0xffffff,0xfff3a8,0xbfe8ff][k%3]});
  for(let k=0;k<14;k++)fx12Teil('stern',x,y+1.5,z,{d:1.5,v:kugel12(rnd12(1.5,3)),g:-2,L:1.2,s0:.4,s1:.05})}
 else if(art==='glitzer'){for(let k=0;k<(n||20);k++)fx12Teil('glitzer',x+rnd12(-.5,.5),y+rnd12(-.4,.3),z+rnd12(-.5,.5),{d:rnd12(0,.5),v:[rnd12(-.2,.2),rnd12(.8,1.6),rnd12(-.2,.2)],L:rnd12(.9,1.5),s0:rnd12(.2,.4),s1:.05,rot:rnd12(-3,3)})}
 else if(art==='abzeichen'){for(let b=0;b<3;b++){const bx=x+rnd12(-1.5,1.5),by=y+2.6+rnd12(0,1),bz=z+rnd12(-1.5,1.5),c=[0xffd23f,0xff6fae,0x7fd8ff][b];
   for(let k=0;k<20;k++)fx12Teil(k%2?'stern':'funke',bx,by,bz,{d:b*.35,v:kugel12(rnd12(2.5,3.5)),g:-3,L:rnd12(1,1.5),s0:.4,s1:.05,c})}}
 else if(art==='futter'){for(let k=0;k<12;k++)fx12Teil(k%3?'blase':'tropfen',x+rnd12(-.4,.4),y-.4,z+rnd12(-.4,.4),{d:rnd12(0,.6),v:[rnd12(-.15,.15),rnd12(.6,1.2),rnd12(-.15,.15)],L:rnd12(1,1.6),s0:.15,s1:.35})}
 else if(art==='tropfen'){for(let k=0;k<(n||8);k++)fx12Teil('tropfen',x,y,z,{v:[rnd12(-1,1),rnd12(1.5,2.5),rnd12(-1,1)],g:-9,L:.5,s0:.15,s1:.08})}}
function fx12Schritt(dt){
 for(let k=fx12Aktiv.length-1;k>=0;k--){const f=fx12Aktiv[k];f.a+=dt;if(f.a<0)continue;
  const q=f.a/f.L,sp=f.sp;if(q>=1){sp.visible=false;fx12Aktiv.splice(k,1);fx12Frei.push(sp);continue}
  const a=f.a;let x=f.p[0]+f.v[0]*a,y=f.p[1]+f.v[1]*a+.5*f.g*a*a,z=f.p[2]+f.v[2]*a;
  if(f.wirbel){const w=f.wirbel+a*6,r=.9*(1-q*.6);x+=Math.cos(w)*r;z+=Math.sin(w)*r}
  sp.visible=true;sp.position.set(x,y,z);sp.scale.setScalar(f.s0+(f.s1-f.s0)*q);sp.material.opacity=Math.min(1,a*8)*(1-q*q);sp.material.rotation+=f.rot*dt}}
// Luft: Pollen schweben um den Forscher
const luft12=[];
if(FX12_AN)for(let k=0;k<40;k++){const sp=new T.Sprite(new T.SpriteMaterial({map:fx12Tex.funke,color:0xfff2b0,transparent:true,depthWrite:false,fog:false,opacity:.55}));
 sp.userData.moving=true;sp.renderOrder=4;sp.scale.setScalar(.08*(.7+rand()*.6));S.add(sp);luft12.push({sp,x:rnd12(-10,10),y:rnd12(.2,4.5),z:rnd12(-10,10),ph:rand()*TAU,w:.6+rand()*.8})}
function luft12Schritt(dt,t){
 const hx=hero.position.x,hz=hero.position.z,hy=hero.position.y;
 for(const f of luft12){
  f.y+=.03*f.w*dt;f.x+=(Math.sin(t*.7*f.w+f.ph)*.35+.12)*dt;f.z+=Math.cos(t*.5*f.w+f.ph*1.3)*.3*dt;if(f.y>4.6)f.y-=4.6;
  if(f.x-hx>10)f.x-=20;if(f.x-hx<-10)f.x+=20;if(f.z-hz>10)f.z-=20;if(f.z-hz<-10)f.z+=20;
  f.sp.position.set(f.x,hy+f.y,f.z);f.sp.material.rotation=f.ph+t*.3*f.w;f.sp.material.opacity=.55*Math.min(1,f.y*2,(4.6-f.y)*2)*(.6+.4*Math.sin(t*2*f.w+f.ph))}}
// Meldungen aus dem Spiel (Fangen, Stufe, Meister-Stern, Abzeichen)
window.FX12=(k,t)=>{try{if(k==='toast'){t=String(t);if(/: Stufe 3$/.test(t))fx12('evo');else if(/: Stufe \d$|Meister-Stern/.test(t))fx12('futter');else if(/Abzeichen/.test(t))fx12('abzeichen');return}fx12(k)}catch(e){}};
// Wahrzeichen auf dem Platz, Kulisse hinter dem Kartenrand, in Salzhafen Segelschiffe auf dem Meer (Astras Lieferung, PR 45)
const WZ12_ORT=W12===1?{wz:[2.8,3.4],kul:[BX+14,0,-Math.PI/2]}:{wz:[4,.8],kul:[0,-BZ-20,0,1.5],schiffe:[-4,19]};
let wz12Teil=null;
function wahrzeichen12(){
 const n=W12===1?'kolbenhausen':'salzhafen',o=WZ12_ORT,[x,z]=o.wz;
 wz12Teil=leb12Bau(n+'_wahrzeichen',x,H(x,z)-.03,z,1,Math.atan2(hero.position.x-x,hero.position.z-z));
 if(wz12Teil)obstacles.push([x,z,1.9]);
 // Fuß etwas eingesenkt, damit am Hang keine Kante in der Luft hängt
 const [kx,kz,kr,ky]=o.kul;leb12Bau(n+'_kulisse',kx,ky??H(kx,kz)-2.5,kz,1.15,kr);
 if(o.schiffe)leb12Bau('salzhafen_schiffe',o.schiffe[0],-.34,o.schiffe[1],1,Math.PI)}

// Alles einsetzen
try{wahrzeichen12()}catch(e){console.warn('Wahrzeichen',e)}
try{
 wolken12(7);flieger12('vogel',7,5,11,6,14,1.6);gaukler12('schmetterling',12,3,.9);
 laeufer12('katze',2,{v:.9,ruhe:9,sch:.3});laeufer12('hase',4,{v:2,flieht:true,hops:true,sch:.28});laeufer12('eichhoernchen',3,{v:1.6,flieht:true,sch:.2});
 if(W12===1){
  const see=[0,1,2,3].map(k=>{const a=k*1.6+.4,r=.45;return [LAKE[0]+Math.cos(a)*LAKE[2]*r,LAKE[1]+Math.sin(a)*LAKE[3]*r]});
  schwimmer12('ente',see.slice(0,2),{v:.45});schwimmer12('fisch',see.slice(2),{v:.8,s:2.2,springt:true});
  laeufer12('frosch',3,{v:.8,s:2.5,hops:true,r:1.2,ok:(x,z)=>lakeD(x,z)<1.6});
  laeufer12('schneehase',2,{v:2,flieht:true,hops:true,ok:(x,z)=>biome(x,z)[0]>.6});
  laeufer12('salamander',2,{v:.5,s:3,r:1.5,ok:(x,z)=>lavaD(x,z)<3});
  laeufer12('maulwurf',2,{v:.4,s:3,r:1.5,ruhe:8,ok:(x,z)=>biome(x,z)[1]>.5})}
 else{
  const meer=[[-14,14],[-4,16],[15,15],[22,13.5],[-22,15]].filter(([x,z])=>H(x,z)<-.6&&!onPier(x,z));
  schwimmer12('ente',meer.slice(0,2),{v:.45,r:2});schwimmer12('fisch',meer.slice(2),{v:.8,s:2.2,springt:true,r:2});
  laeufer12('taube',4,{v:.6,r:1.5,ok:(x,z)=>wayD(x,z)<.6})}
}catch(e){console.warn('Tiere der Welt',e)}
let alt12=null;
leben12Fn=t=>{const dt=alt12==null?0:Math.min(.1,Math.max(0,t-alt12));alt12=t;for(const m of leb12Mixer)m.update(dt);for(const f of leb12Tick)f(dt,t);fx12Schritt(dt);luft12Schritt(dt,t)};
if(location.search.includes('dbg'))window.LEB12={wz:()=>wz12Teil,luft12,fx12,leb12Mixer,fx12Aktiv,leb12Bytes,umg12Bytes,BODEN12};
