// ================= Boden und Umgebung der Welten 3 bis 11 (wird von build_welt.py in welt.html eingesetzt) =================
// Astras Lieferung (PR 36): Bodenbilder in 3d/textures/, Umgebungsmodelle in 3d/models/umgebung/.
// Teil 1 lädt die Dateien, Teil 2 baut sie ein. Fehlt eine Datei oder gibt es kein WebGL, bleibt der alte Boden
// bzw. die alte Grundform an dieser Stelle.
// Bodenfächer je Welt: 0 Gras, 1 Weg, 2 Platz, 3 Erde, 4 Fels, 5 Sand (in Kristalltal Schnee).
const BODEN_BILDER=(()=>{const s=['gras','weg','platz','erde','fels','sand'],v={3:{1:'weg_funkenstadt'},4:{0:'gras_glutheim'},5:{1:'weg_erzberg'},6:{2:'platz_neonstadt'},7:{4:'fels_kristalltal',5:'schnee'},8:{2:'platz_voltaburg'},9:{4:'fels_wolkenfels'},11:{1:'boden_kettenstadt'}}[W]||{};for(const k in v)s[k]=v[k];return s})();
const WASSER_BILD=W===10?'wasser_sauerbrunn':'wasser';
const UMG_NAMEN='bank blumen brunnen busch_1 busch_2 fass fels_gross fels_klein fels_mittel grasbueschel grillplatz_funkenstadt holzstapel_glutheim kiste kristallfelsen_kristalltal laterne laubbaum_1 laubbaum_2 laubbaum_3 leuchtreklame_neonstadt lore_erzberg nadelbaum_1 nadelbaum_2 nadelbaum_schnee oelfass_kettenstadt pipeline_kettenstadt quelle_sauerbrunn steg strommast_voltaburg uferstein wegweiser wolkenfelsen_wolkenfels zaun'.split(' '),umgBytes={},bodenImg={};
await Promise.all([...UMG_NAMEN.map(n=>fetch('./models/umgebung/'+n+'.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)umgBytes[n]=b}).catch(()=>{})),
 ...BODEN_BILDER.concat(WASSER_BILD).map(n=>new Promise(res=>{const im=new Image();im.onload=()=>{bodenImg[n]=im;res()};im.onerror=()=>res();im.src='./textures/'+n+'.jpg'}))]);
//---TEIL 2---
// Boden: Die Lichtwerte bleiben eingebacken (bake). Der Boden selbst ist dann hellgrau, das Bodenbild kommt im Shader dazu.
const BODEN_AN=!!R.isWebGLRenderer&&BODEN_BILDER.every(n=>bodenImg[n]);
// Helle Bilder (Platten, Schnee) etwas dämpfen, damit sie im Sonnenlicht nicht weiß ausbrennen
function bodenHell(n){const c=document.createElement('canvas');c.width=c.height=32;const x=c.getContext('2d');x.drawImage(bodenImg[n],0,0,32,32);const d=x.getImageData(0,0,32,32).data;let s=0;for(let i=0;i<d.length;i+=4)s+=.3*d[i]+.59*d[i+1]+.11*d[i+2];return Math.max(.72,Math.min(1.12,.6/(s/1024/255)))}
function bodenTex(n){const t=new T.Texture(bodenImg[n]);t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=Math.min(8,R.capabilities.getMaxAnisotropy());t.needsUpdate=true;return t}
function bodenFach(ch){
 if(ch==='=')return 1;if(ch==='p')return 2;
 if(ch==='d')return W===8?2:W===11?1:3; // Tankstellen: Platten bzw. Asphalt
 if('ahy'.includes(ch))return 3;if(ch==='^')return 4;if(ch==='e')return 5;
 if(isWater(ch))return 3;
 if(blocked(ch)&&ch!=='T'&&ch!=='B')return 4;
 if(W===7&&ch==='.')return 5; // Kristalltal: Schnee
 return 0}
const fachG=new Uint8Array(MW*MH);for(let j=0;j<MH;j++)for(let i=0;i<MW;i++)fachG[j*MW+i]=bodenFach(tile(i,j));
// Anteile der sechs Bodenbilder an einer Stelle (weich gemischt zwischen den Feldmitten)
function bodenW(x,z,y){
 const w=[0,0,0,0,0,0],sh=t=>sat((t-.5)*1.8+.5);
 let u=x/TS+MW/2-.5,v=z/TS+MH/2-.5,i=Math.floor(u),j=Math.floor(v),f=sh(u-i),g=sh(v-j);
 const at=(i,j)=>fachG[Math.max(0,Math.min(MH-1,j))*MW+Math.max(0,Math.min(MW-1,i))];
 w[at(i,j)]+=(1-f)*(1-g);w[at(i+1,j)]+=f*(1-g);w[at(i,j+1)]+=(1-f)*g;w[at(i+1,j+1)]+=f*g;
 const out=Math.max(Math.abs(x)-BX,Math.abs(z)-BZ);
 if(out>0){const r=smooth(out/4),rock=smooth((y-5.5)/2);for(let k=0;k<6;k++)w[k]*=1-r;w[W===7?5:0]+=r*(1-rock);w[4]+=r*rock}
 return w}
function bodenGrund(x,z,y){
 const n=fb(x*.78,z*.82);let c=tint(tone(0xd6d6d6,.9+.16*n),TH[1],TH[2]*.3);
 return tint(c,0x2c7c96,smooth(-y*1.3-.1))}
const bodenMat=BODEN_AN?new T.ShaderMaterial({
 uniforms:Object.assign(Object.fromEntries(BODEN_BILDER.map((n,k)=>['t'+k,{value:bodenTex(n)}])),{ka:{value:new T.Vector3(...BODEN_BILDER.slice(0,3).map(bodenHell))},kb:{value:new T.Vector3(...BODEN_BILDER.slice(3).map(bodenHell))}}),
 vertexShader:fogCode+`
attribute vec3 dye;attribute vec3 wa;attribute vec3 wb;
varying vec3 col;varying vec3 va;varying vec3 vb;varying vec2 bu;varying float fo;
void main(){vec4 eye=modelViewMatrix*vec4(position,1.);col=dye;va=wa;vb=wb;bu=position.xz;fo=aerial(-eye.z);gl_Position=projectionMatrix*eye;}`,
 fragmentShader:fogCode+`
uniform vec3 ka;uniform vec3 kb;uniform sampler2D t0;uniform sampler2D t1;uniform sampler2D t2;uniform sampler2D t3;uniform sampler2D t4;uniform sampler2D t5;
varying vec3 col;varying vec3 va;varying vec3 vb;varying vec2 bu;varying float fo;
void main(){
 vec3 a=va*ka,b=vb*kb;
 vec3 c=texture2D(t0,bu*.34).rgb*a.x+texture2D(t1,bu*.4).rgb*a.y+texture2D(t2,bu*.33).rgb*a.z
       +texture2D(t3,bu*.34).rgb*b.x+texture2D(t4,bu*.25).rgb*b.y+texture2D(t5,bu*.3).rgb*b.z;
 gl_FragColor=vec4(mix(col*c*1.25,fogColor,fo),1.);}`}):null;
if(bodenMat)bodenMat.color=new T.Color(0xffffff);
// In bake(): Bodenteile eines Landschaftsstücks bekommen das Bodenbild, der Rest bleibt wie er ist
function bodenSplit(o,g){
 if(!bodenMat)return;
 const land=[],rest=[],I=g.idx;let has=false;
 for(const [kind,a,b,i0,i1] of g.spans){const dst=kind==='land'?land:rest;for(let k=i0;k<i1;k++)dst.push(I[k]);if(kind==='land')has=true}
 if(!has)return;
 const geo=o.geometry,P=geo.attributes.position,wa=new Float32Array(P.count*3),wb=new Float32Array(P.count*3);
 for(const [kind,a,b] of g.spans)if(kind==='land')for(let v=a;v<b;v++){const w=bodenW(P.getX(v),P.getZ(v),P.getY(v));wa.set(w.slice(0,3),v*3);wb.set(w.slice(3),v*3)}
 geo.setIndex(new T.BufferAttribute(new Uint32Array(rest),1));
 const lg=new T.BufferGeometry();lg.setAttribute('position',P);lg.setAttribute('dye',geo.attributes.dye);
 lg.setAttribute('wa',new T.BufferAttribute(wa,3));lg.setAttribute('wb',new T.BufferAttribute(wb,3));lg.setIndex(new T.BufferAttribute(new Uint32Array(land),1));
 const m=new T.Mesh(lg,bodenMat);m.userData.fixed=true;S.add(m)}
// Wasser: Wasserbild, das sich langsam bewegt; die Wellen-Glanzlichter (wave) bleiben
function wasserBild(o){
 if(!BODEN_AN||!bodenImg[WASSER_BILD])return;
 const m=new T.ShaderMaterial({uniforms:{tw:{value:bodenTex(WASSER_BILD)},zeit:{value:0}},
  vertexShader:fogCode+`attribute vec3 dye;varying vec3 col;varying vec2 bu;varying float fo;
void main(){vec4 eye=modelViewMatrix*vec4(position,1.);col=dye;bu=position.xz;fo=aerial(-eye.z);gl_Position=projectionMatrix*eye;}`,
  fragmentShader:fogCode+`uniform sampler2D tw;uniform float zeit;varying vec3 col;varying vec2 bu;varying float fo;
void main(){vec3 a=texture2D(tw,bu*.2+vec2(zeit*.012,zeit*.007)).rgb,b=texture2D(tw,bu*.27-vec2(zeit*.009,-zeit*.011)).rgb;
 vec3 c=mix(col,(a+b)*.52,.62)+max(col-vec3(.9),0.);gl_FragColor=vec4(mix(c,fogColor,fo),1.);}`});
 m.color=new T.Color(0xffffff);o.material=m;movers.push(t=>m.uniforms.zeit.value=t)}

// ---------- Umgebungsmodelle ----------
// Die Modelle werden einmal gelesen und dann vielfach eingesetzt; bake() backt Licht und Schatten ein wie bei den Grundformen.
// tint färbt nur die grünen Teile (Laub, Gras) in die Farbe der Welt.
const umgGeoCache={},disp=x=>x<.0031308?12.92*x:1.055*Math.pow(x,1/2.4)-.055;
function umgGeo(n,tint){
 const key=n+'|'+(tint??'');if(umgGeoCache[key])return umgGeoCache[key];
 const buf=umgBytes[n];if(!buf)return null;
 try{
  const dv=new DataView(buf),len=dv.getUint32(12,true),gl=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,20,len))),off=20+len+8;
  const rd=(i,Ty)=>{const a=gl.accessors[i],b=gl.bufferViews[a.bufferView],k={SCALAR:1,VEC3:3,VEC4:4}[a.type],s=off+(b.byteOffset||0)+(a.byteOffset||0);return new Ty(buf.slice(s,s+a.count*k*Ty.BYTES_PER_ELEMENT))};
  const pr=gl.meshes[0].primitives[0],at=pr.attributes,pos=rd(at.POSITION,Float32Array),nor=rd(at.NORMAL,Float32Array);
  const ca=gl.accessors[at.COLOR_0],c8=rd(at.COLOR_0,ca.componentType===5123?Uint16Array:Uint8Array),cs=ca.type==='VEC4'?4:3,mx=ca.componentType===5123?65535:255,cnt=pos.length/3,pig=new Float32Array(cnt*3);
  let tr,tg,tb,tl;if(tint!=null){tr=(tint>>16)/255;tg=(tint>>8&255)/255;tb=(tint&255)/255;tl=Math.max(.05,.3*tr+.59*tg+.11*tb)}
  for(let i=0;i<cnt;i++){
   let r=disp(c8[i*cs]/mx),g=disp(c8[i*cs+1]/mx),b=disp(c8[i*cs+2]/mx);
   if(tint!=null&&g>r*1.05&&g>b*1.05){const l=(.3*r+.59*g+.11*b)/tl;r=mix(r,Math.min(1,tr*l),.85);g=mix(g,Math.min(1,tg*l),.85);b=mix(b,Math.min(1,tb*l),.85)}
   pig[i*3]=r;pig[i*3+1]=g;pig[i*3+2]=b}
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.BufferAttribute(pos,3));geo.setAttribute('normal',new T.BufferAttribute(nor,3));geo.setAttribute('pigment',new T.BufferAttribute(pig,3));
  if(pr.indices!=null){const ia=gl.accessors[pr.indices];geo.setIndex(new T.BufferAttribute(rd(pr.indices,ia.componentType===5125?Uint32Array:Uint16Array),1))}
  return umgGeoCache[key]=geo}catch(err){console.warn('Umgebungsmodell '+n,err);return null}}
function umg(n,x,z,o={}){
 const geo=umgGeo(n,o.tint);if(!geo)return null;
 const m=new T.Mesh(geo,solid);type(m,o.kind||'normal');m.position.set(x,o.y??H(x,z)-.03,z);m.rotation.y=o.rot??rand()*TAU;m.scale.setScalar(o.s||1);S.add(m);return m}
// setzt ein Modell und macht es zum Hindernis
function umgSetz(n,x,z,r,o){const m=umg(n,x,z,o);if(m&&r)obstacles.push([x,z,r]);return !!m}
// Blickrichtung zum nächsten Weg oder Platz (Bank, Reklame, Rohrleitung)
function zumWeg(x,z){const i=TXI(x),j=TZI(z);for(const [u,v] of [[0,1],[0,-1],[1,0],[-1,0]])if('=p'.includes(tile(i+u,j+v)))return Math.atan2(u,v);return 0}
const LAUB=['laubbaum_1','laubbaum_2','laubbaum_3'],NADEL=['nadelbaum_1','nadelbaum_2'];
const laubFarbe=(i,j)=>!TH[4]&&TH[0]?TH[0][Math.floor(hash(j+3,i+11)*4)%4]:null;
function umgBaum(x,z,i,j){
 const h=hash(i*13+3,j*7+1);
 const n=TH[4]?'nadelbaum_schnee':hash(i+5,j+9)<TH[3]?NADEL[h<.5?0:1]:LAUB[Math.floor(h*3)%3];
 return umg(n,x,z,{s:.85+hash(i*3,j*5)*.3,tint:laubFarbe(i,j),kind:'leaf',y:H(x,z)-.05})}
function umgBusch(x,z,i,j){return umg(hash(i,j*3)<.5?'busch_1':'busch_2',x,z,{s:.8+.4*hash(j,i),tint:laubFarbe(i,j),kind:'leaf'})}
function umgFels(x,z,i,j){
 const h=hash(i*5+2,j*3+7);let n=h<.35?'fels_gross':h<.75?'fels_mittel':'fels_klein';
 if(W===7&&h<.45)n='kristallfelsen_kristalltal';if(W===9&&h<.45)n='wolkenfelsen_wolkenfels';
 const m=umg(n,x,z,{s:n==='fels_klein'?1.6:n==='fels_gross'?.75:n.includes('_')&&!n.startsWith('fels')?.8:1.05,kind:'stone',y:H(x,z)-.06});
 if(m&&n==='fels_mittel')umg('fels_klein',x+.5,z+.35,{kind:'stone',y:H(x,z)-.04});
 return m}
function umgGras(x,z,c){if(!umgBytes.grasbueschel)return false;for(let k=0;k<4;k++)umg('grasbueschel',x+(rand()-.5)*1.25,z+(rand()-.5)*1.25,{s:1+rand()*.45,tint:c,kind:'leaf'});return true}
function umgBlumen(x,z){if(!umgBytes.blumen)return false;for(let k=0;k<2;k++)umg('blumen',x+(rand()-.5)*.9,z+(rand()-.5)*.9,{s:.9+rand()*.3,kind:'leaf'});return true}
function umgSchild(x,z){return umgSetz('wegweiser',x,z,.3,{rot:0,s:1.05})}
// Ortsbild: Bänke, Laternen, Kisten, Fässer, ein Brunnen und die Stücke der Welt an freien Wegrändern
function umgOrtsbild(){
 if(!Object.keys(umgBytes).length)return;
 const eigen={3:['grillplatz_funkenstadt','grillplatz_funkenstadt'],6:['leuchtreklame_neonstadt','leuchtreklame_neonstadt','leuchtreklame_neonstadt'],
  7:['kristallfelsen_kristalltal','kristallfelsen_kristalltal'],8:['strommast_voltaburg','strommast_voltaburg','strommast_voltaburg'],
  9:['wolkenfelsen_wolkenfels','wolkenfelsen_wolkenfels'],10:['quelle_sauerbrunn','quelle_sauerbrunn'],11:['pipeline_kettenstadt','oelfass_kettenstadt']}[W]||[];
 const list=eigen.concat(['bank','laterne','brunnen','kiste','bank','fass','laterne','bank','kiste']);
 const R0={bank:.5,laterne:.18,brunnen:1,kiste:.4,fass:.4,grillplatz_funkenstadt:.75,leuchtreklame_neonstadt:.3,kristallfelsen_kristalltal:.7,strommast_voltaburg:.45,wolkenfelsen_wolkenfels:.8,quelle_sauerbrunn:1,oelfass_kettenstadt:.4};
 edgeSpots(list.length,W*7+1).forEach(([x,z],k)=>{
  const n=list[k],r=zumWeg(x,z);
  if(n==='pipeline_kettenstadt'){const cx=Math.cos(r),cz=-Math.sin(r);for(const d of [-2.3,0,2.3])umgSetz(n,x+cx*d,z+cz*d,.45,{rot:r});return}
  const o={rot:['bank','leuchtreklame_neonstadt'].includes(n)?r:undefined,s:n==='strommast_voltaburg'?1.6:n==='kristallfelsen_kristalltal'?1.1:1};
  umgSetz(n,x,z,R0[n],o);
  if(n==='kiste')umgSetz('fass',x+.7*Math.cos(r),z-.7*Math.sin(r),.4)})}
// Zäune um Gärten, Höfe und Felder (Erde): nur an der Außenkante, mit Lücken, ohne Hindernis
function umgZaun(){
 if(!umgBytes.zaun)return;
 for(let j=1;j<MH-1;j++)for(let i=1;i<MW-1;i++){
  if(tile(i,j)!=='d'||fachG[j*MW+i]!==3)continue;
  for(const [u,v] of [[0,1],[0,-1],[1,0],[-1,0]]){
   if(!'.g'.includes(tile(i+u,j+v))||tile(i-u,j-v)!=='d'||busyAt(i+u,j+v)||hash(i*3+u+5,j*5+v+9)<.22)continue;
   umg('zaun',WX(i)+u*.72,WZ(j)+v*.72,{rot:u?Math.PI/2:0,s:.74})}}}
// Ufer: Ufersteine an der Wasserkante, Stege dort, wo ein Weg übers Wasser führt
function umgUfer(){
 if(!umgBytes.uferstein&&!umgBytes.steg)return;
 const wa=(i,j)=>isWater(tile(i,j));
 for(let j=1;j<MH-1;j++)for(let i=1;i<MW-1;i++){
  const ch=tile(i,j),x=WX(i),z=WZ(j);
  if(ch==='='&&((wa(i-1,j)&&wa(i+1,j))||(wa(i,j-1)&&wa(i,j+1)))){umg('steg',x,z,{rot:wa(i-1,j)?0:Math.PI/2,s:1,y:Math.max(H(x,z)-.4,-.52)});continue}
  if(wa(i,j)||'TBp='.includes(ch))continue; // gepflasterte Becken bekommen keine Ufersteine
  for(const [u,v] of [[0,1],[0,-1],[1,0],[-1,0]])if(wa(i+u,j+v)&&hash(i*7+u,j*3+v)>.45){const sx=x+u*.8,sz=z+v*.8;umg('uferstein',sx,sz,{s:1+hash(i+u,j+v)*.7,kind:'stone',y:Math.max(-.45,H(sx,sz)-.12)})}}}
if(/dbg/.test(location.search))window.UMG_GEO=umgGeoCache; // Test: welche Modelle stehen in dieser Welt

// ---------- Alltagsgegenstände und Möbel (Astra, models/alltag/) ----------
// Die alten Grundformen werden gezeichnet wie bisher (Hindernisse bleiben), dann entfernt; das Modell nimmt ihren Raum ein.
// Dateiname = id des Alltagsorts (Sauerbrunn: m); Voltaburg-Silber heißt silber_voltaburg. Geladen wird nur, was diese Welt braucht.
const MOEBEL='kuechenzeile herd spuele kuehlschrank tisch stuhl sofa regal theke vitrine werkbank dusche toilette waschbecken putzschrank'.split(' ');
const altDatei=it=>W===8&&it.id==='silber'?'silber_voltaburg':(it.m||it.id);
await Promise.all([...new Set((MAP.alltag||[]).map(altDatei).concat(MOEBEL))].map(n=>fetch('./models/alltag/'+n+'.glb').then(r=>r.ok?r.arrayBuffer():null).then(b=>{if(b)umgBytes['a:'+n]=b}).catch(()=>{})));
const _bb=new T.Box3();
function bbOf(objs){const b=new T.Box3();for(const o of objs){o.updateMatrixWorld(true);_bb.setFromObject(o);if(!_bb.isEmpty())b.union(_bb)}return b}
function modelBox(n){const g=umgGeo('a:'+n);if(!g)return null;if(!g.boundingBox)g.computeBoundingBox();const b=g.boundingBox;return [b.max.x-b.min.x,b.max.y-b.min.y,b.max.z-b.min.z]}
// Modell n in den Raum der Grundformen objs setzen (gleich groß, Fuß unten); o.kachel: Theken o. Ä. der Länge nach aneinanderreihen
function altEinpassen(n,objs,x,y,z,o={}){
 const mb=modelBox(n);if(!mb)return false;const [mw,mh,md]=mb;
 if(!objs.length){const m=umg('a:'+n,x,z,{y,rot:o.rot??0,s:o.s||1});if(m)m.userData.umg=1;return !!m}
 const b=bbOf(objs);for(const ob of objs)ob.removeFromParent();
 const bw=b.max.x-b.min.x,bd=b.max.z-b.min.z,bh=Math.max(.02,b.max.y-b.min.y),cx=(b.min.x+b.max.x)/2,cz=(b.min.z+b.max.z)/2,by=o.y??b.min.y;
 const rot=o.rot??((bd>bw*1.25)!==(md>mw*1.25)?Math.PI/2:0),rw=rot?bd:bw,rd=rot?bw:bd;
 const put=(px,pz,sx,sy,sz)=>{const m=umg('a:'+n,px,pz,{y:by,rot,s:1});if(m){m.scale.set(sx,sy,sz);m.userData.umg=1}return m};
 if(o.kachel){
  const k=Math.max(1,Math.round(rw/mw)),sx=rw/(k*mw),sy=Math.min(1.3,Math.max(.8,bh/mh)),sz=Math.min(1.6,Math.max(.8,rd/md));
  const ax=rot?0:1,az=rot?1:0;for(let i=0;i<k;i++){const u=-rw/2+(i+.5)*rw/k;put(cx+ax*u,cz+az*u,sx,sy,sz)}return true}
 const s=o.s??Math.min(o.max??2.5,Math.max(.6,(Math.max(rw/mw,rd/md)+bh/mh)/2));
 put(cx,cz,s,s,s);return true}
// Alltagsort mit eigener Zeichnung d(): zeichnen, dann durch das Modell ersetzen
function altZeichne(it,draw,x,y,z){const n0=S.children.length;draw(x,y,z);const objs=S.children.slice(n0);altEinpassen(altDatei(it),objs,x,y,z)}
// Nach der Ausstattung einer Welt: Möbel (aus MB und Sonderliste) und die großen Alltagsorte ohne d() ersetzen
function altNachDeco(n0,ohneD,extra=[]){
 const L=S.children.slice(n0).filter(o=>!o.userData.umg).map(o=>{o.updateMatrixWorld(true);const b=new T.Box3().setFromObject(o);return {o,b,c:b.getCenter(new T.Vector3())}}).filter(e=>!e.b.isEmpty());
 const frei=e=>e.o.parent;
 const imRechteck=(x0,z0,x1,z1)=>L.filter(e=>frei(e)&&e.c.x>=x0&&e.c.x<=x1&&e.c.z>=z0&&e.c.z<=z1&&e.b.max.y-e.b.min.y<3.2).map(e=>e.o);
 const moebel=(n,x,z,w,d,o={})=>{o={max:1.25,...o};if(n==='tisch'||n==='stuhl')o.s??=1;const objs=imRechteck(x-w/2-.08,z-d/2-.08,x+w/2+.08,z+d/2+.08);if(objs.length)altEinpassen(n,objs,x,0,z,o);return objs.length};
 for(const [n,x,z,w,d,o] of extra)moebel(n,x,z,w,d,o);
 for(const [n,x,z,w,d,o] of MOEBEL_PLAN){if(moebel(n,x,z,w,d,o)&&n==='tisch')for(const s of [-1,1])altEinpassen('stuhl',[],x+s*(w/2+.35),MOEBEL_FY(x,z),z,{rot:-s*Math.PI/2})}
 for(const it of ohneD){
  if(ALT_SKIP.has(it.id))continue;
  const x=WX(it.x),z=WZ(it.y),y=ground(x,z)+(it.h||0),ort=(ALT_ORT[W]||{})[it.id];
  if(ort){const [ox,oz,w,d,o]=ort(WX,WZ);const objs=L.filter(e=>frei(e)&&Math.abs(e.c.x-ox)<=w/2&&Math.abs(e.c.z-oz)<=d/2&&e.b.max.y-e.b.min.y<8).map(e=>e.o);altEinpassen(altDatei(it),objs,ox,y,oz,{max:1.6,...o});continue}
  const objs=L.filter(e=>frei(e)&&Math.hypot(e.c.x-x,e.c.z-z)<(ALT_R[it.id]||2.2)&&e.b.max.x-e.b.min.x<5.5&&e.b.max.z-e.b.min.z<5.5&&e.b.max.y-e.b.min.y<7&&!duenn(e.b)).map(e=>e.o);
  altEinpassen(altDatei(it),objs,x,y,z,{max:1.6})}}
// Zäune, Beckenränder und Linien (lang und dünn) gehören nicht zum Gegenstand; einzelne Orte suchen enger
const duenn=b=>{const w=b.max.x-b.min.x,d=b.max.z-b.min.z;return Math.max(w,d)>2.2&&Math.min(w,d)<.3},ALT_R={infusion:.75,becken:.8};
// Große Alltagsorte, deren alte Form weiter weg steht: dort wird genau diese Form ersetzt (Mitte x, z und Größe in Metern)
const ALT_ORT={5:{hochofen:(X,Z)=>[X(58.6),Z(29.6),2.2,2.2],bruecke:(X,Z)=>[(X(44)+X(45))/2,Z(25),4.6,1.9,{kachel:true}]},
 7:{stollen:(X,Z)=>[X(53),Z(8)-.1,3.4,1.6],gradier:(X,Z)=>[(X(22)+X(36))/2,Z(38.5),X(36)-X(22)+1,1.5,{kachel:true}]},
 9:{tropfen:(X,Z)=>[X(53),Z(6.4)+.4,1.8,2.2]},
 11:{tanke:(X,Z)=>[X(53),Z(28.2)+.6,2.8,.8],kuehe:(X,Z)=>[(X(57.5)+X(59))/2,(Z(10.4)+Z(12.2))/2,4,4]}};
// Schon in der Ausstattung ersetzt (Laternen, Eisschollen, Ölfilm, Wasserläufer) oder Teil eines Gebäudes bzw. Wahrzeichens (Museumsdach, Periodensystem): kein zweites Modell
const ALT_SKIP=new Set(['laterne','eis','oel','wasserlaeufer','kupferdach','atom']);
// Modell an einen Ort setzen (eingebacken) bzw. als bewegtes Teil (nicht eingebacken, Farben aus den Ecken)
function altHier(n,x,y,z,o={}){return altEinpassen(n,[],x,y,z,o)}
const vcMat=new T.MeshLambertMaterial({vertexColors:true});
function altLive(n,x,y,z,s=1,rot=0){
 const g0=umgGeo('a:'+n);if(!g0)return null;let g=g0.userData.vc;
 if(!g){g=g0.clone();const p=g0.attributes.pigment.array,c=new Float32Array(p.length);for(let i=0;i<p.length;i++){const v=p[i];c[i]=v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4)}g.setAttribute('color',new T.BufferAttribute(c,3));g0.userData.vc=g}
 const m=new T.Mesh(g,vcMat);m.position.set(x,y,z);m.rotation.y=rot;m.scale.setScalar(s);m.userData.moving=true;m.userData.umg=1;S.add(m);return m}
const MOEBEL_FY=(x,z)=>{const f=MAP.floorAt&&MAP.floorAt(x,z);return f!=null?f:H(x,z)};
