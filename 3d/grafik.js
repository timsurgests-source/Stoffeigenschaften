// ===== Grafik-Stufen (alle Welten) =====
// Wird von build_welt.py in welt.html (Welten 3–11) und von einbau_welt12.py in Kolbenhausen und Salzhafen eingesetzt,
// jeweils nach dem Aufbau der Bild-Nachbearbeitung ("compositor").
// Stufe 2: volle Schärfe (bis 1,8-fache Pixeldichte), Kantenglättung, Leuchten, Farbstimmung, dichtes Gras
// Stufe 1: etwas geringere Schärfe, keine Kantenglättung, Leuchten, Farbstimmung, halbes Gras
// Stufe 0: wie bisher (kein Leuchten, keine Farbstimmung, kein Gras)
// Das Spiel misst die Bildrate und schaltet von selbst eine Stufe herunter, wenn es ruckelt.
// Zum Vergleichen: ?gfx=0, ?gfx=1 oder ?gfx=2 an die Adresse hängen (dann fest, ohne Messung).
const GFX_FEST=(location.search.match(/gfx=([012])/)||[])[1];
const GFX12=typeof W12!=='undefined',GFX_WELT=GFX12?W12:W;
const GFX_AN=!!compositor;
let gfxStufe=!GFX_AN?0:GFX_FEST!=null?+GFX_FEST:2;
// Farbstimmung je Welt: [Wärme rot, grün, blau], Sättigung, Kontrast, Leuchtstärke
const GFX_LOOK={3:[[1.035,1,.95],1.1,.12,.32],4:[[1.05,.99,.92],1.08,.12,.34],6:[[1.01,.98,1.04],1.12,.12,.4],7:[[.97,1,1.05],1.05,.1,.26],8:[[1.02,1,.96],1.08,.12,.34]}[GFX_WELT]||[[1.02,1,.97],1.07,.1,.28];

// --- Leuchten (Bloom): helle Stellen klein rechnen, weichzeichnen, wieder dazugeben ---
const gfxKlein=[new T.WebGLRenderTarget(1,1),new T.WebGLRenderTarget(1,1)];
const gfxQuad=new T.Mesh(new T.PlaneGeometry(2,2)),gfxSzene=new T.Scene();gfxQuad.frustumCulled=false;gfxSzene.add(gfxQuad);
const gfxVS='varying vec2 coord;void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}';
const gfxHell=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{bild:{value:null},texel:{value:new T.Vector2()}},vertexShader:gfxVS,
 fragmentShader:`varying vec2 coord;uniform sampler2D bild;uniform vec2 texel;
 void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(float(i-(i/2)*2)-.5,float(i/2)-.5)*texel*2.;c+=texture2D(bild,coord+o).rgb;}c*=.25;
  float l=dot(c,vec3(.3,.59,.11));gl_FragColor=vec4(c*smoothstep(.8,1.,l),1.);}`});
const gfxBlur=new T.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{bild:{value:null},schritt:{value:new T.Vector2()}},vertexShader:gfxVS,
 fragmentShader:`varying vec2 coord;uniform sampler2D bild;uniform vec2 schritt;
 void main(){vec3 c=texture2D(bild,coord).rgb*.227;
  c+=(texture2D(bild,coord+schritt*1.38).rgb+texture2D(bild,coord-schritt*1.38).rgb)*.316;
  c+=(texture2D(bild,coord+schritt*3.23).rgb+texture2D(bild,coord-schritt*3.23).rgb)*.07;gl_FragColor=vec4(c,1.);}`});
function gfxPass(mat,ziel){gfxQuad.material=mat;R.setRenderTarget(ziel);R.render(gfxSzene,compositor.lens)}
// aufgerufen in paint(), nachdem die Szene in compositor.buffer gezeichnet wurde
function gfxBloom(){
 if(gfxStufe<1)return;const [a,b]=gfxKlein;
 gfxHell.uniforms.bild.value=compositor.buffer.texture;gfxPass(gfxHell,a);
 for(let k=0;k<2;k++){gfxBlur.uniforms.bild.value=a.texture;gfxBlur.uniforms.schritt.value.set(1/a.width*(1+k),0);gfxPass(gfxBlur,b);
  gfxBlur.uniforms.bild.value=b.texture;gfxBlur.uniforms.schritt.value.set(0,1/a.height*(1+k));gfxPass(gfxBlur,a)}}
// Leuchten und Farbstimmung in das vorhandene Schlussbild einsetzen
if(GFX_AN){
 const e=compositor.effect,u=e.uniforms;
 Object.assign(u,{leuchten:{value:gfxKlein[0].texture},leuchtStark:{value:0},waerme:{value:new T.Vector3(1,1,1)},satt:{value:1},kontrast:{value:0}});
 e.fragmentShader=e.fragmentShader.replace('uniform vec2 texel;','uniform vec2 texel;uniform sampler2D leuchten;uniform float leuchtStark,satt,kontrast;uniform vec3 waerme;')
  .replace('gl_FragColor=vec4(c,1.);',`c+=texture2D(leuchten,coord).rgb*leuchtStark;
  c*=waerme;c=mix(vec3(dot(c,vec3(.299,.587,.114))),c,satt);
  c=mix(c,c*c*(3.-2.*c),kontrast);c=c/(1.+max(c-1.,0.));
  gl_FragColor=vec4(c,1.);`);
 e.needsUpdate=true}
function gfxFit(){
 if(!GFX_AN)return;const v=R.getDrawingBufferSize(new T.Vector2()),w=Math.max(1,v.x>>2),h=Math.max(1,v.y>>2);
 for(const t of gfxKlein)t.setSize(w,h);gfxHell.uniforms.texel.value.set(1/v.x,1/v.y)}

// --- Gras: viele einzelne Halme mit einem einzigen Zeichenbefehl je Feldstück, wiegen sich im Wind und weichen dem Forscher aus ---
const gfxGras=[];
function gfxGrasBau(){
 const halm=new T.BufferGeometry();
 // ein Halm: 5 Ecken, 3 Dreiecke, unten breit, oben spitz (Höhe 1, wird je Halm skaliert)
 halm.setAttribute('position',new T.Float32BufferAttribute([-.5,0,0, .5,0,0, -.35,.5,0, .35,.5,0, 0,1,0],3));halm.setIndex([0,1,2, 2,1,3, 2,3,4]);
 // Farbe wie der Boden darunter: dasselbe Bodenbild an der Wurzel des Halms, mal der Feldfarbe
 const bm=GFX12?boden12Mat:bodenMat,bild=bm&&bm.uniforms.t0,hell=bm?bm.uniforms.ka.value.x*1.25:1;
 if(!bild)return;
 const basis=GFX12?null:tileRGB('.').map(v=>v/255*.92);
 const mat=new T.ShaderMaterial({defines:bild?{BODENBILD:1}:{},uniforms:{wind:painted.uniforms.wind,held:{value:new T.Vector3()},t0:bild||{value:null},hell:{value:hell},weit:{value:44}},
  vertexShader:fogCode+`
  attribute vec4 ort;attribute float boden;attribute vec3 farbe;varying vec3 col;uniform float wind;uniform vec3 held;uniform sampler2D t0;uniform float hell;uniform float weit;
  void main(){
   float hoch=position.y,s=ort.w*smoothstep(weit,weit-12.,distance(vec3(ort.x,boden,ort.z),cameraPosition));vec3 p=vec3(position.x*.055*s,hoch*.46*s,0.);
   float c=cos(ort.y*7.),si=sin(ort.y*7.);p=vec3(p.x*c,p.y,p.x*si);
   vec3 w=vec3(ort.x,boden,ort.z);
   float b=hoch*hoch;
   p.x+=b*(.11*sin(wind*1.6+w.x*.45+w.z*.3)+.05*sin(wind*3.7+ort.y*20.));p.z+=b*.07*cos(wind*1.3+w.z*.5);
   vec2 d=w.xz-held.xz;float n=length(d);if(n<.9){vec2 r=d/max(n,.01)*(1.-n/.9)*.45;p.xz+=r*b;p.y-=b*(1.-n/.9)*.18;}
   vec4 eye=modelViewMatrix*vec4(w+p,1.);
   vec3 g=farbe;
   #ifdef BODENBILD
   g*=texture2D(t0,w.xz*.34).rgb*hell;
   #endif
   vec3 c0=g*mix(.78,1.04,hoch);
   col=mix(c0,fogColor,aerial(-eye.z));
   gl_Position=projectionMatrix*eye;}`,
  fragmentShader:'varying vec3 col;void main(){gl_FragColor=vec4(col,1.);}',side:T.DoubleSide});
 // Halme auf allen freien Grasflächen, in Stücken zu 12 x 12 Feldern (damit Unsichtbares nicht gezeichnet wird)
 // Welten 3–11: Felder der Karte ('.'); Kolbenhausen und Salzhafen: Netz mit 1,5 m, Gras dort, wo das Bodenbild Gras ist
 const ST=12,proFeld=26,frei=(i,j)=>tile(i,j)==='.'&&!busyAt(i,j);
 const G=GFX12?1.5:TS,NX=GFX12?Math.ceil(2*BX/G):MW,NZ=GFX12?Math.ceil(2*BZ/G):MH,CX=GFX12?i=>-BX+(i+.5)*G:WX,CZ=GFX12?j=>-BZ+(j+.5)*G:WZ;
 for(let cj=0;cj<NZ;cj+=ST)for(let ci=0;ci<NX;ci+=ST){
  const ort=[],farbe=[],boden=[];
  for(let j=cj;j<Math.min(NZ,cj+ST);j++)for(let i=ci;i<Math.min(NX,ci+ST);i++){
   if(!GFX12&&!frei(i,j))continue;
   for(let k=0;k<proFeld;k++){const ox=hash(i*7+k,j*3)-.5,oz=hash(i*5,j*11+k)-.5,x=CX(i)+ox*G,z=CZ(j)+oz*G;
    if(!valid(x,z))continue;
    // am Rand zu Wegen und Häusern werden die Halme kürzer, damit keine harte Kante entsteht
    let rand=1,y=H(x,z),f=basis;
    if(GFX12){if(y<.05)continue;rand=Math.min(1,Math.max(0,(boden12W(x,z,y)[0]-.55)/.35));
     const c=landColor(x,z,y);f=[(c>>16)/255*.92,(c>>8&255)/255*.92,(c&255)/255*.92]}
    else{if(!frei(i+Math.sign(ox),j))rand*=1-2*Math.abs(ox);if(!frei(i,j+Math.sign(oz)))rand*=1-2*Math.abs(oz)}
    if(rand<.15)continue;
    // ort: x, Drehung, z, Größe; boden: Höhe des Geländes
    ort.push(x,hash(k,i+j*3),z,(.35+.4*hash(i+k*13,j))*(.4+.6*rand));boden.push(y);
    const v=.88+.2*hash(i*3+k,j*7),gelb=hash(k*5,i*j+3)*.06;farbe.push(f[0]*v+gelb,f[1]*v+gelb*.6,f[2]*v)}}
  if(!ort.length)continue;
  const n=boden.length,ig=new T.InstancedBufferGeometry();ig.index=halm.index;ig.setAttribute('position',halm.attributes.position);
  ig.setAttribute('ort',new T.InstancedBufferAttribute(new Float32Array(ort),4));ig.setAttribute('farbe',new T.InstancedBufferAttribute(new Float32Array(farbe),3));
  ig.setAttribute('boden',new T.InstancedBufferAttribute(new Float32Array(boden),1));ig.instanceCount=n;
  const mx=CX(ci+ST/2),mz=CZ(cj+ST/2);ig.boundingSphere=new T.Sphere(new T.Vector3(mx,H(mx,mz),mz),ST*G*.75+2);
  const m=new T.Mesh(ig,mat);m.userData.moving=true;m.userData.n=n;S.add(m);gfxGras.push(m)}
 gfxGras.mat=mat}
function gfxGrasTakt(){
 if(!gfxGras.length)return;const hp=hero.position;gfxGras.mat.uniforms.held.value.copy(hp);
 for(const m of gfxGras){const s=m.geometry.boundingSphere.center,d=Math.hypot(s.x-hp.x,s.z-hp.z);
  const weit=gfxStufe>1?44:32;gfxGras.mat.uniforms.weit.value=weit;m.visible=gfxStufe>0&&d<weit+14;m.geometry.instanceCount=gfxStufe>1?m.userData.n:m.userData.n>>1}}

// --- Stufe einstellen ---
function gfxSetze(st){
 gfxStufe=st;const look=GFX_LOOK,u=GFX_AN&&compositor.effect.uniforms;
 if(u){u.leuchtStark.value=st>0?look[3]:0;u.waerme.value.set(...(st>0?look[0]:[1,1,1]));u.satt.value=st>0?look[1]:1;u.kontrast.value=st>0?look[2]:0}
 const groesse=Math.max(innerWidth,innerHeight);
 R.setPixelRatio(st>1?Math.min(devicePixelRatio,1.8,2400/groesse):st>0?Math.min(devicePixelRatio,1.6,2000/groesse):Math.min(devicePixelRatio,1.6,1760/groesse));
 if(GFX_AN){const s=st>1?4:0;if(compositor.buffer.samples!==s){compositor.buffer.samples=s;compositor.buffer.dispose()}}
 R.setSize(innerWidth,innerHeight);fitEffects()}
// Bildrate messen: nach 4 s Anlauf je 3 s Mittelwert; unter etwa 45 Bilder je Sekunde eine Stufe herunter
let gfxAlt=0,gfxSumme=0,gfxZahl=0,gfxAnlauf=4;
function gfxMessen(now){
 const dt=(now-gfxAlt)/1000;gfxAlt=now;if(!(dt>0)||dt>.25)return;
 if(gfxAnlauf>0){gfxAnlauf-=dt;return}
 gfxSumme+=dt;gfxZahl++;if(gfxSumme<3)return;
 const mittel=gfxSumme/gfxZahl;gfxSumme=gfxZahl=0;
 if(GFX_FEST==null&&gfxStufe>0&&mittel>1/45){gfxSetze(gfxStufe-1);gfxAnlauf=2}}
if(GFX_AN){gfxGrasBau();gfxSetze(gfxStufe);if(!GFX12)movers.push(()=>gfxGrasTakt())}
window.GFX_BEREIT=1;
if(/dbg/.test(location.search))window.GFX={stufe:()=>gfxStufe,setze:gfxSetze,gras:gfxGras};
