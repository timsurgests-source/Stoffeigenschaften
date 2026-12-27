// Gelaende: Hoehen, Netz, Bodenmaterial (Schichten mischen nach Hoehe, Naesse, Pfuetzen), fernes Land
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,texture,mix,max,min,dot,smoothstep,clamp,positionWorld,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,select,step,sin,cos,length,abs,varying,struct,attribute,normalWorldGeometry,specularColor,specularColorBlended,specularF90} from 'three/tsl';
import {U,lade,entpacke} from './welt.js';
import {teilen} from './netze.js';
import {S,nPack} from './schichten.js';
async function bildTextur(name,linear=true){
 const bm=await createImageBitmap(await lade(name,'blob'),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
 const t=new T.Texture(bm);t.flipY=false;t.colorSpace=linear?T.NoColorSpace:T.SRGBColorSpace;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;
}
let H,N,mn,mx,HW=128;
export function hoehe(x,z){ // Gelaendehoehe am Punkt (ohne Treppen und Bruecken)
 let u=(x+HW)*2,v=(z+HW)*2;u=u<0?0:u>N-1.001?N-1.001:u;v=v<0?0:v>N-1.001?N-1.001:v;const i=u|0,j=v|0,a=u-i,b=v-j,q=j*N+i;
 return (H[q]*(1-a)+H[q+1]*a)*(1-b)+(H[q+N]*(1-a)+H[q+N+1]*a)*b;
}
export const G={};const Erg=struct({c:'vec3',r:'float',n:'vec3',pf:'float',w:'float',g:'vec3'},'Boden');
export async function gelaendeBau(szene){
 const [inf,hb,nb,fb,...t]=await Promise.all([lade('gelaende/gelaende.json','json'),entpacke('gelaende/hoehe.bin'),entpacke('gelaende/netz.bin'),entpacke('gelaende/fern.bin'),...['misch0','misch1','misch2','gras'].map(n=>bildTextur(`gelaende/${n}.webp`)),bildTextur('gelaende/schatten.webp')]);
 N=inf.n;mn=inf.min;mx=inf.max;const d=new Uint8Array(hb);H=new Float32Array(N*N);
 for(let j=0;j<N;j++){let v=0;for(let i=0;i<N;i++){const q=j*N+i;v=(v+d[q]+(d[N*N+q]<<8))&65535;H[q]=mn+v/65535*(mx-mn)}}
 const B=H.slice();inf.deckel[0].forEach((q,i)=>B[q]=mn+inf.deckel[1][i]/65535*(mx-mn));   // B = gezeichnete Hoehe: ueber dem Stollen liegt der Berg, gegangen wird darunter
 // Normalen + Naehe zum Wasser als Textur
 const nt=new Uint8Array(N*N*4);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=j*N+i,a=B[j*N+Math.max(0,i-1)],b=B[j*N+Math.min(N-1,i+1)],c=B[Math.max(0,j-1)*N+i],e=B[Math.min(N-1,j+1)*N+i],x=a-b,z=c-e,l=Math.hypot(x,2,z);
  nt[q*4]=(x/l*.5+.5)*255;nt[q*4+1]=(z/l*.5+.5)*255;nt[q*4+2]=255;nt[q*4+3]=255}
 const nm=new T.DataTexture(nt,N,N);nm.magFilter=T.LinearFilter;nm.minFilter=T.LinearMipmapLinearFilter;nm.generateMipmaps=true;nm.needsUpdate=true;
 const hf=new Uint16Array(N*N);for(let i=0;i<N*N;i++)hf[i]=T.DataUtils.toHalfFloat(H[i]);const ht=new T.DataTexture(hf,N,N,T.RedFormat,T.HalfFloatType);ht.magFilter=ht.minFilter=T.LinearFilter;ht.needsUpdate=true;G.hoeheT=texture(ht);
 G.misch=t.slice(0,3).map(x=>texture(x));G.gras=texture(t[3]);G.schatten=t[4]?texture(t[4]):null;G.normale=texture(nm);G.grasBild=t[3];G.bilder=t;
 const mat=bodenMaterial();G.mat=mat;G.kacheln=[];
 // 16 Kacheln
 const g=new T.Group();g.name='Gelaende';let o=0;const u32=new Uint32Array(nb,0,nb.byteLength>>2),u16=new Uint16Array(nb);let by=0;
 inf.kacheln.forEach(([nv,ni])=>{const ids=u32.length*4>=by+nv*4&&by%4===0?new Uint32Array(nb,by,nv):new Uint32Array(nb.slice(by,by+nv*4));by+=nv*4;const ix=new Uint16Array(nb.slice(by,by+ni*2));by+=ni*2;
  const p=new Float32Array(nv*3);for(let i=0;i<nv;i++){const q=ids[i];p[i*3]=(q%N)/2-HW;p[i*3+1]=B[q];p[i*3+2]=((q/N)|0)/2-HW}
  const ge=new T.BufferGeometry();ge.setAttribute('position',new T.BufferAttribute(p,3));ge.setIndex(new T.BufferAttribute(ix,1));ge.computeBoundingSphere();ge.computeBoundingBox();
  const m=new T.Mesh(ge,mat);m.receiveShadow=true;m.castShadow=true;m.matrixAutoUpdate=false;g.add(m);G.kacheln.push(m)});
 szene.add(g);schattenLand(szene);
 // fernes Land mit dem Stufenberg: je Punkt x y z, Wand, Berg
 const [fv,fi,rv]=inf.fern,o1=fv*20+fi*2,o2=o1+rv*12,fg=new T.BufferGeometry(),fp=new T.InterleavedBuffer(new Float32Array(fb.slice(0,fv*20)),5);fg.setAttribute('position',new T.InterleavedBufferAttribute(fp,3,0));fg.setAttribute('berg',new T.InterleavedBufferAttribute(fp,2,3));fg.setIndex(new T.BufferAttribute(new Uint16Array(fb.slice(fv*20,o1)),1));fg.computeVertexNormals();
 // Randstreifen: 8 m rund um die Karte, mit demselben Material wie der Boden darin
 const rg=new T.BufferGeometry(),rm=new T.Mesh(rg,mat);rg.setAttribute('position',new T.BufferAttribute(new Float32Array(fb.slice(o1,o2)),3));rg.setIndex(new T.BufferAttribute(new Uint16Array(fb.slice(o2)),1));rm.name='Randstreifen';rm.receiveShadow=true;rm.matrixAutoUpdate=false;szene.add(rm);
 const fm=fernMaterial();G.fern=fg;for(const q of Object.values(teilen(fg,(x,z)=>Math.floor(Math.atan2(z,x)*4/Math.PI)))){const m=new T.Mesh(q,fm);m.name='Fern';m.matrixAutoUpdate=false;szene.add(m)}   // acht Himmelsrichtungen
}
// Grobes Gelaende (2 m) nur fuer den fernen Schatten: je Punkt die tiefste Stelle der Umgebung, damit nichts ueber den echten Boden ragt; flaches Land wirft keinen Schatten und fehlt
function schattenLand(szene){
 const z=4,n=(N-1)/z+1,p=new Float32Array(n*n*3),hoch=new Float32Array(n*n),ix=[];
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){let a=1e9,b=-1e9;for(let v=Math.max(0,j*z-z);v<=Math.min(N-1,j*z+z);v++)for(let u=Math.max(0,i*z-z);u<=Math.min(N-1,i*z+z);u++){const h=H[v*N+u];a=Math.min(a,h);b=Math.max(b,h)}const q=j*n+i;hoch[q]=b-a;p.set([i*z/2-HW,a,j*z/2-HW],q*3)}
 for(let j=0;j<n-1;j++)for(let i=0;i<n-1;i++){const a=j*n+i;if(Math.max(hoch[a],hoch[a+1],hoch[a+n],hoch[a+n+1])>.5)ix.push(a,a+n,a+1,a+1,a+n,a+n+1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(ix);const m=new T.Mesh(g,new T.MeshBasicNodeMaterial());m.castShadow=true;m.layers.set(3);m.matrixAutoUpdate=false;m.name='Schatten Land';szene.add(m);
}
// Wo stehen Pfuetzen, wo ist das Pflaster nass? (gemeinsam fuer Boden und Spiegelschicht)
export function pfuetzenMaske(p,by,h,pfl,weg,gross,fein){
 const flach=smoothstep(.93,.985,by),senke=smoothstep(.60,.90,fein.r.mul(.52).add(gross.b.mul(.30)).add(gross.r.mul(.18)).add(U.nass.sub(.5).mul(.30))).mul(pfl.add(weg.mul(.55))).mul(flach).toVar();
 return {pf:smoothstep(.02,.16,senke.mul(1.15).sub(h.mul(.62)).sub(.12)).mul(pfl.add(weg)).min(1),nass:max(senke.mul(.85),pfl.mul(U.nass).mul(.55))};
}
// --- Boden: liefert Farbe, Rauheit, Welt-Normale fuer einen Weltpunkt. Fels (Schicht 4) wird an steilen Waenden von der Seite belegt, sonst zoege er Streifen
export function boden(p,basisN,opt={}){
 const xz=p.xz,uv=xz.add(HW).div(HW*2),m=G.misch.map(t=>t.sample(uv).rgb),w=[m[0].r,m[0].g,m[0].b,m[1].r,m[1].g,m[1].b,m[2].r,m[2].g];
 const i0=int(0).toVar(),i1=int(1).toVar(),w0=float(-1).toVar(),w1=float(-1).toVar();
 w.forEach((x,k)=>{const v=x.toVar();If(v.greaterThan(w0),()=>{w1.assign(w0);i1.assign(i0);w0.assign(v);i0.assign(k)}).ElseIf(v.greaterThan(w1),()=>{w1.assign(v);i1.assign(k)})});
 const gx=dFdx(p).toVar(),gy=dFdy(p).toVar(),dx=gx.xz,dy=gy.xz,wand=basisN.y.lessThan(.80).toVar(),quer=abs(basisN.x).add(S.r.sample(vec2(p.x.add(p.z),p.y).mul(1/2.7)).level(1).g.sub(.5).mul(.62)).greaterThan(abs(basisN.z)).toVar(),seite=v=>select(wand,select(quer,vec2(v.z,v.y.negate()),vec2(v.x,v.y.negate())),v.xz),pf_=seite(p).toVar(),fx=seite(gx).toVar(),fy=seite(gy).toVar();
 const s0=float(1).div(S.meter.element(i0)).toVar(),s1=float(1).div(S.meter.element(i1)).toVar();
 const gross=S.r.sample(xz.mul(1/61)).toVar(),fein=S.r.sample(xz.mul(1/13.7).add(.37)).toVar();
 const weich=mix(1,6,smoothstep(28,80,length(p.sub(cameraPosition)))).toVar(),g0=s0.mul(select(i0.equal(3),weich,float(1))).toVar(),g1=s1.mul(select(i1.equal(3),weich,float(1))).toVar();   // Waldboden: von weitem unscharf, sonst sieht man das Bild sich wiederholen
 const hole=(t,i,s,g)=>{const f=i.equal(4);return t.sample(select(f,pf_,xz).mul(s)).depth(i).grad(select(f,fx,dx).mul(g),select(f,fy,dy).mul(g))};
 const h0=hole(S.h,i0,s0,g0).r.toVar(),h1=hole(S.h,i1,s1,g1).r.toVar();
 const a0=w0.add(h0.mul(.55)).add(fein.r.sub(.5).mul(.25)),a1=w1.add(h1.mul(.55)),t=smoothstep(-.10,.10,a1.sub(a0)).mul(step(.02,w1)).toVar();
 const A=mix(hole(S.a,i0,s0,g0),hole(S.a,i1,s1,g1),t).toVar(),nn=mix(nPack(hole(S.n,i0,s0,g0)),nPack(hole(S.n,i1,s1,g1)),t).toVar(),h=mix(h0,h1,t).toVar();
 const ist=k=>mix(i0.equal(k).toFloat(),i1.equal(k).toFloat(),t);
 const pfl=ist(0).add(ist(7)).toVar(),wiese=ist(1).toVar(),halde=ist(2).toVar(),fels=ist(4).toVar(),kiesel=ist(6).toVar(),weg=ist(5).toVar(),wald=ist(3).toVar();
 const c=A.rgb.toVar(),r=mix(A.a,.95,halde.mul(.5)).toVar(),stark=float(1).toVar();
 // Naturboden: fleckweise dasselbe Bild gedreht und verschoben, dazu grosse Farbflecken; beides gegen sichtbare Wiederholung
 const dr=(v,g)=>vec2(v.y,v.x.negate()).mul(g.mul(.83));c.assign(mix(c,S.a.sample(dr(xz,s0).add(.37)).depth(i0).grad(dr(dx,g0),dr(dy,g0)).rgb,smoothstep(.42,.58,gross.g.mul(.45).add(fein.b.mul(.55))).mul(t.oneMinus()).mul(min(wiese.add(halde).add(wald).add(weg),1))));
 If(fels.greaterThan(.05),()=>{const s=1/17.3;c.assign(mix(c,c.mul(dot(S.a.sample(pf_.mul(s)).depth(int(4)).grad(fx.mul(s),fy.mul(s)).rgb,vec3(.24,.68,.08)).mul(6.6).add(.22)),fels.mul(.75)))});   // grosse Gesteinsbaender ueber den feinen
 c.mulAssign(mix(vec3(.72,.74,.78),vec3(1.26,1.22,1.14),gross.r.mul(.65).add(gross.g.mul(.35))));
 c.assign(mix(c,c.mul(vec3(1.45,1.18,.62)),wiese.mul(smoothstep(.45,.85,gross.b)).mul(.55)));c.mulAssign(mix(vec3(1),vec3(1.50,1.26,.92),wiese));
 // in der Ferne stehen die Halme lichter: dort bekommt der Boden die mittlere Farbe der Halme, sonst wirkt das Gras gepunktet
 const gm=G.gras.sample(uv).rgb,weit=smoothstep(12,48,length(xz.sub(cameraPosition.xz)));
 c.assign(mix(c,mix(vec3(.106,.108,.029),vec3(.178,.144,.056),smoothstep(.40,.80,gross.b).mul(.70).add(.12)),weit.mul(gm.r).mul(.85)));
 c.assign(mix(c,vec3(.27,.215,.105),weit.mul(gm.g).mul(gm.r.oneMinus()).mul(.5)));
 // Naesse: am Wasser und in Senken des Pflasters (die Spiegelung selbst macht pfuetzen.js)
 const ufer=smoothstep(.35,.85,m[2].r),k=pfuetzenMaske(p,basisN.y,h,pfl,weg,gross,fein),pf=k.pf.toVar();
 const nassheit=max(ufer.mul(.9),k.nass).toVar();
 c.mulAssign(mix(1,.50,nassheit));r.assign(mix(r,r.mul(.42),nassheit));
 c.mulAssign(mix(1,.80,pf));r.assign(mix(r,.62,pf));stark.assign(float(1).sub(pf.mul(.80)));
 nn.assign(normalize(vec3(nn.xy.mul(stark).mul(opt.relief??1.15),nn.z)));
 // Herbstlaub liegt lose obenauf, auch auf dem Pflaster: dieselben Blaetter wie im Wald, nur wo ihr Hoehenbild sie zeigt
 const lb=m[2].b.toVar();If(lb.greaterThan(.02),()=>{const s=1/1.7,u=xz.mul(s).add(.21),lx=dx.mul(weich.mul(s)),ly=dy.mul(weich.mul(s)),L=S.a.sample(u).depth(int(3)).grad(lx,ly).toVar(),q=S.h.sample(u).depth(int(3)).grad(lx,ly).r,k=smoothstep(0,.09,q.mul(.55).add(fein.g.mul(.26)).add(gross.a.mul(.16)).add(lb.mul(.40)).sub(.76)).mul(pf.oneMinus()).toVar();c.assign(mix(c,L.rgb.mul(mix(vec3(1.55,1.22,.60),vec3(1.05,.72,.42),gross.g)),k));r.assign(mix(r,.72,k));nn.assign(mix(nn,vec3(L.r.sub(L.g).sub(.12).mul(1.6),L.g.sub(.35).mul(.9),1).normalize(),k.mul(.7)))});
 const B=basisN,Ns=select(quer,vec3(0,nn.y,nn.x),vec3(nn.x,nn.y,0)),N2=normalize(select(wand.and(fels.greaterThan(.5)),B.mul(nn.z).add(Ns),vec3(B.x.add(nn.x.mul(B.y)),B.y.mul(nn.z),B.z.sub(nn.y.mul(B.y)))));
 return {c,r:clamp(r,.03,1),n:N2,h,pfuetze:pf,nass:nassheit,wiese:max(wiese,max(wald,halde).mul(.8)),glut:vec3(0)};
}
export function basisNormale(p){const n=G.normale.sample(p.xz.add(HW+.25).div(HW*2+.5)).rg.mul(2).sub(1);return vec3(n.x,n.x.mul(n.x).add(n.y.mul(n.y)).oneMinus().max(.0025).sqrt(),n.y)}
export const LAMPE=vec3(30,16.5,6.6);           // Farbe x Staerke des Laternenlichts
// Licht einer Lampe auf einer Flaeche der Farbe c. Gespeichert ist die Wurzel der Beleuchtung. Weiche Obergrenze fuer das zurueckgeworfene Licht, sonst brennen helle Waende neben den Lampen weiss aus
export const lampLicht=(w,c)=>{const l=w.mul(w),h=l.mul(dot(c,vec3(.3,.6,.1)));return l.div(h.mul(h).mul(1/.033**2).add(1).sqrt())};
// Laternen leuchten abends und nachts (U.lampen), die Grubenlampen im Stollen immer (U.grube)
export const lampenAn=P=>mix(U.lampen,U.grube,smoothstep(-61.4,-63.4,P.z).mul(smoothstep(-78,-75.8,P.z)).mul(step(abs(P.x.add(53.2)),5.4)).mul(step(abs(P.y.sub(17)),3.4)));
export const schalenLicht=(em,c,n,P,ao)=>{If(U.blitz.w.greaterThan(.005),()=>{const l=U.blitz.xyz.sub(P).toVar(),d2=dot(l,l);em.addAssign(c.mul(U.blitzFarbe).mul(max(dot(n,l).div(d2.sqrt().add(.01)),0).mul(.9).add(.1)).div(d2.add(2)).mul(U.blitz.w).mul(ao))});   // kurzes helles Licht: Magnesium, Knallgas
 If(U.schale.greaterThan(.005),()=>{   // Feuerschein der grossen Schale auf dem Markt, flackert
 const l=U.schaleOrt.sub(P).toVar(),d2=dot(l,l),t=U.zeit,fl=sin(t.mul(7.3)).mul(.07).add(sin(t.mul(12.7).add(1)).mul(.05)).add(sin(t.mul(3.1)).mul(.06)).add(1);
 em.addAssign(c.mul(vec3(1,.36,.09)).mul(max(dot(n,l).div(d2.sqrt().add(.01)),0).mul(.85).add(.15)).div(d2.add(3)).mul(U.schale.mul(95).mul(fl)).mul(ao))})};
export function bodenSchatten(p){return G.schatten?G.schatten.sample(p.xz.add(HW).div(HW*2)):vec4(1,0,0,1)}
function bodenMaterial(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),p=positionWorld;
 const e=Fn(()=>{const b=boden(p,basisNormale(p)),g=vec3(b.glut).toVar();schalenLicht(g,b.c,b.n,p,float(1));return Erg(b.c,b.r,b.n,b.pfuetze,b.wiese,g)})().toVar(),sl=bodenSchatten(p).toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.aoNode=sl.r;m.emissiveNode=e.get('c').mul(sl.g.mul(sl.g)).mul(LAMPE).mul(U.lampen).add(e.get('g'));
 m.setupSpecular=()=>{const g=mix(1,.22,e.get('w'));specularColor.assign(vec3(.04).mul(g));specularColorBlended.assign(vec3(.04).mul(g));specularF90.assign(g)};   // Wiese glaenzt nicht wie eine glatte Flaeche
 return m;
}
// Die beiden Feldwege laufen hinter der Karte in Boegen weiter (hier fuer die Baeume, im Bild unten dieselbe Formel)
export const wegMitte=x=>{const d=Math.abs(x)-HW;return x<0?79.65+24*(1-Math.cos(d/62)):44.5-.067*d-20*(1-Math.cos(d/58))};
// Fernes Land: Wiesen, bunter Herbstwald, in der Mitte der Stufenberg aus rotem Erz (berg.x = 1 an den Waenden; berg.y = Stufe + Anteil der Wandhoehe, -1 = kein Berg). Nach dem Finale leuchtet eine Goldader quer durch die Stufen
const hell=c=>dot(c,vec3(.24,.68,.08));
function fernMaterial(){
 const m=new T.MeshStandardNodeMaterial({roughness:.95,metalness:0});
 const F=Fn(()=>{const p=positionWorld,b_=varying(attribute('berg','vec2'),'vBerg').toVar(),n=normalWorldGeometry,a=S.r.sample(p.xz.mul(1/310)).toVar(),b=S.r.sample(p.xz.mul(1/74)).toVar(),f=S.r.sample(p.xz.mul(1/19)).toVar(),rand=smoothstep(52,7,max(abs(p.x),abs(p.z)).sub(HW).add(f.r.sub(.5).mul(22))).toVar(),wald=smoothstep(.34,.48,a.r.mul(.7).add(b.g.mul(.3)).add(p.y.mul(.0012))).mul(rand.oneMinus()).toVar();   // rand: 1 direkt hinter dem Randstreifen
  // Wald: Kronen aus demselben Laubbild, sehr gross gezogen; dunkle Fichten dazwischen
  const kr=S.a.sample(p.xz.mul(1/27)).depth(int(3)).rgb.toVar(),k=hell(kr),wiese=mix(vec3(.098,.092,.032),vec3(.150,.122,.050),b.r),laub=mix(mix(vec3(.30,.170,.035),vec3(.185,.080,.024),smoothstep(.35,.68,b.b)),vec3(.120,.110,.030),smoothstep(.50,.72,f.g)),nadel=vec3(.024,.034,.018),baum=mix(laub,nadel,smoothstep(.40,.62,b.a.mul(.5).add(f.r.mul(.5)))).mul(k.mul(6.2).add(.12));
  const qu=abs(n.x).greaterThan(abs(n.z)),uv=select(qu,vec2(p.z,p.y.negate()),vec2(p.x,p.y.negate())).toVar(),f1=S.a.sample(uv.mul(1/43)).depth(int(4)).rgb,f2=S.a.sample(uv.mul(vec2(1/19,1/12))).depth(int(4)).rgb;
  const st=b_.y.floor(),t=b_.y.sub(st).toVar(),lage=S.r.sample(vec2(st.mul(.137).add(.05),p.x.mul(1/900))).toVar(),fels=f2.mul(hell(f1).mul(5.4).add(.22)).mul(mix(vec3(.80,.84,.90),vec3(1.16,1.0,.88),lage.r)).toVar();
  const geroell=mix(S.a.sample(p.xz.mul(1/9.7)).depth(int(2)).rgb,S.a.sample(p.xz.mul(1/14)).depth(int(5)).rgb,b.g).toVar(),stufe=mix(geroell,mix(wiese,baum,smoothstep(.46,.58,f.r.mul(.5).add(b.b.mul(.5)))),smoothstep(.42,.58,b.r.mul(.6).add(f.g.mul(.4))).mul(.9));
  // am Fuss jeder Wand Geroell, an der Oberkante heller Bruch und ein Saum aus Gras
  const w1=smoothstep(.40,.04,t.add(f.b.sub(.5).mul(.34))),w2=smoothstep(.80,.96,t.add(f.r.sub(.5).mul(.18)));fels.assign(mix(fels,geroell.mul(1.12),w1.mul(.85)));fels.mulAssign(mix(.86,1.22,smoothstep(.25,.95,t)));fels.assign(mix(fels,wiese.mul(1.15),w2.mul(.7)));
  // am Rand gehen die Boeden der Karte weiter: Anteile der acht Schichten an der Grenze (die Bilder enden dort und halten ihren letzten Wert), Mittelfarbe je Schicht
  const uv0=p.xz.add(HW).div(HW*2),m0=G.misch[0].sample(uv0).rgb,m1=G.misch[1].sample(uv0).rgb,m2=G.misch[2].sample(uv0).rgb,gm=G.gras.sample(uv0).r,q1=S.r.sample(p.xz.mul(1/61)).toVar(),halme=mix(vec3(.106,.108,.029),vec3(.178,.144,.056),smoothstep(.40,.80,q1.b).mul(.70).add(.12)),nah=vec3(.150,.141,.131).mul(m0.r).add(mix(vec3(.098,.102,.024),halme,gm.mul(.85)).mul(m0.g)).add(vec3(.168,.092,.060).mul(m0.b)).add(vec3(.172,.108,.050).mul(m1.r)).add(vec3(.180,.101,.071).mul(m1.g)).add(vec3(.191,.097,.062).mul(m1.b)).add(vec3(.210,.190,.165).mul(m2.r)).add(vec3(.088,.092,.102).mul(m2.g)).mul(hell(S.a.sample(p.xz.mul(1/3.1)).depth(int(3)).rgb).mul(3.2).add(.62)).mul(mix(.80,1.20,q1.r));
  const land=mix(mix(mix(wiese,baum,wald),nah,rand),vec3(.165,.140,.118).mul(hell(f2).mul(4.5).add(.35)),smoothstep(.78,.60,n.y)),berg=mix(stufe,fels,smoothstep(.35,.65,b_.x)),dw=abs(p.x).sub(HW).toVar(),mitte=select(p.x.lessThan(0),cos(dw.div(62)).oneMinus().mul(24).add(79.65),float(44.5).sub(dw.mul(.067)).sub(cos(dw.div(58)).oneMinus().mul(20))),weg=smoothstep(4.2,2.4,abs(p.z.sub(mitte)).add(f.b.sub(.5).mul(2.4))).mul(step(0,dw)).mul(smoothstep(620,380,dw)),c=select(b_.y.lessThan(-.5),mix(land,vec3(.191,.097,.062).mul(mix(.80,1.15,b.r)),weg),berg).toVar();
  // Goldader: schraeg von rechts unten nach links oben, in Stuecken
  const q=S.r.sample(vec2(p.x,p.y).mul(1/53)).toVar(),q2=S.r.sample(vec2(p.x,p.y).mul(1/17)).toVar(),li=p.x.sub(float(74).sub(p.y.mul(.78)).add(q.r.sub(.5).mul(46)).add(q2.g.sub(.5).mul(15))),br=q2.b.mul(3.0).add(.5),g=smoothstep(br,br.mul(.35),abs(li)).mul(smoothstep(.34,.52,q.b)).mul(b_.x).mul(step(0,b_.y)).toVar();c.assign(mix(c,vec3(.50,.33,.09),g.mul(.7)));
  return vec4(c,g.mul(sin(U.zeit.mul(.8).add(q2.r.mul(20))).mul(.25).add(.75)))})().toVar();
 m.aoNode=mix(1,bodenSchatten(positionWorld).r,smoothstep(52,7,max(abs(positionWorld.x),abs(positionWorld.z)).sub(HW)));m.colorNode=F.rgb;m.emissiveNode=vec3(1.0,.62,.14).mul(F.a).mul(U.gold).mul(.85);
 m.setupSpecular=()=>{specularColor.assign(vec3(.009));specularColorBlended.assign(vec3(.009));specularF90.assign(.22)};   // sonst glaenzt das Land im Gegenlicht wie eine Strasse
 return m;
}
