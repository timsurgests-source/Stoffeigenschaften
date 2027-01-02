// Gelaende: Hoehen, Netz, Bodenmaterial (Lavapflaster mit hellen Ringen, Wiese, Asche, Schnee, Kalksinter, Fels), Berge, Vulkan und Kueste rundum
import * as T from 'three/webgpu';
import {Fn,If,fract,floor,hash,pow,vec2,vec3,vec4,float,int,texture,mix,max,min,dot,smoothstep,clamp,positionWorld,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,select,step,sin,cos,length,abs,atan,struct,normalWorldGeometry,specularColor,specularColorBlended,specularF90,cross} from 'three/tsl';
import {U,lade,entpacke} from './welt.js';
import {teilen} from './netze.js';
import {S,nPack} from './schichten.js';
async function bildTextur(name,linear=true){
 const bm=await createImageBitmap(await lade(name,'blob'),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
 const t=new T.Texture(bm);t.flipY=false;t.colorSpace=linear?T.NoColorSpace:T.SRGBColorSpace;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;
}
// Bodenkarten: Die Dateien haben je drei Kanaele, im Grafikspeicher zaehlen aber immer vier. Darum liegen sie dort zu viert zusammen
async function bildDaten(name){const bm=await createImageBitmap(await lade(name,'blob'),{colorSpaceConversion:'none',premultiplyAlpha:'none'}),c=document.createElement('canvas');c.width=bm.width;c.height=bm.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(bm,0,0);bm.close();return x.getImageData(0,0,c.width,c.height).data}
function karteAus(n,...k){const f=k.length,d=new Uint8Array(n*n*f);k.forEach(([b,i],q)=>{const s=Math.sqrt(b.length/4)/n;for(let y=0,p=q;y<n;y++)for(let x=0;x<n;x++,p+=f)d[p]=b[(y*n*s+x)*s*4+i]});   // n = Kantenlaenge, k = [Bilddaten, Kanal]; aus groesseren Bildern nur jeder zweite Punkt
 const t=new T.DataTexture(d,n,n,f===2?T.RGFormat:T.RGBAFormat);t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t}
// Wo steht was in G.misch? Die acht Bodenarten [Bild, Kanal] in der Reihenfolge der Schichten, danach die Blumen. In den ersten drei Kanaelen des dritten Bildes liegt der Bewuchs (gras.js)
export const MISCH=[[0,0],[0,1],[0,2],[0,3],[1,0],[1,1],[1,2],[2,3],[1,3]];
let H,N,mn,mx,HW=128;
export function hoehe(x,z){ // Gelaendehoehe am Punkt (ohne Treppen und Bruecken)
 let u=(x+HW)*2,v=(z+HW)*2;u=u<0?0:u>N-1.001?N-1.001:u;v=v<0?0:v>N-1.001?N-1.001:v;const i=u|0,j=v|0,a=u-i,b=v-j,q=j*N+i;
 return (H[q]*(1-a)+H[q+1]*a)*(1-b)+(H[q+N]*(1-a)+H[q+N+1]*a)*b;
}
export const G={};const Erg=struct({c:'vec3',r:'float',n:'vec3',pf:'float',w:'float',g:'vec3'},'Boden');
export async function gelaendeBau(szene){
 const [inf,hb,nb,fb,...t]=await Promise.all([lade('gelaende/gelaende.json','json'),entpacke('gelaende/hoehe.bin'),entpacke('gelaende/netz.bin'),entpacke('gelaende/fern.bin'),...['misch0','misch1','misch2','gras'].map(n=>bildDaten(`gelaende/${n}.webp`)),bildDaten('gelaende/fern_n.webp'),bildDaten('gelaende/fern_h.webp'),bildDaten('gelaende/fern_m.webp'),bildDaten('gelaende/fern_w.webp'),bildTextur('gelaende/schatten.webp')]);
 N=inf.n;mn=inf.min;mx=inf.max;const d=new Uint8Array(hb);H=new Float32Array(N*N);
 for(let j=0;j<N;j++){let v=0;for(let i=0;i<N;i++){const q=j*N+i;v=(v+d[q]+(d[N*N+q]<<8))&65535;H[q]=mn+v/65535*(mx-mn)}}
 const B=H.slice();inf.deckel[0].forEach((q,i)=>B[q]=mn+inf.deckel[1][i]/65535*(mx-mn));   // B = gezeichnete Hoehe: ueber dem Stollen liegt der Berg, gegangen wird darunter
 // Normalen + Naehe zum Wasser als Textur
 const nt=new Uint8Array(N*N*2);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=j*N+i,a=B[j*N+Math.max(0,i-1)],b=B[j*N+Math.min(N-1,i+1)],c=B[Math.max(0,j-1)*N+i],e=B[Math.min(N-1,j+1)*N+i],x=a-b,z=c-e,l=Math.hypot(x,2,z);
  nt[q*2]=(x/l*.5+.5)*255;nt[q*2+1]=(z/l*.5+.5)*255}
 const nm=new T.DataTexture(nt,N,N,T.RGFormat);nm.magFilter=T.LinearFilter;nm.minFilter=T.LinearMipmapLinearFilter;nm.generateMipmaps=true;nm.needsUpdate=true;
 const hf=new Uint16Array(N*N);for(let i=0;i<N*N;i++)hf[i]=T.DataUtils.toHalfFloat(H[i]);const ht=new T.DataTexture(hf,N,N,T.RedFormat,T.HalfFloatType);ht.magFilter=ht.minFilter=T.LinearFilter;ht.needsUpdate=true;G.hoeheT=texture(ht);
 const [m0,m1,m2,gr,fn,fh,fm_,fw,sch]=t;G.bilder=[karteAus(1024,[m0,0],[m0,1],[m0,2],[m1,0]),karteAus(1024,[m1,1],[m1,2],[m2,0],[m2,2]),karteAus(1024,[gr,0],[gr,1],[gr,2],[m2,1]),karteAus(1024,[fn,0],[fn,1]),karteAus(512,[fh,0],[fh,1],[fh,2],[fn,2]),sch,karteAus(1024,[fm_,0],[fm_,1],[fm_,2],[fw,2]),karteAus(1024,[fw,0],[fw,1])];
 const k=G.bilder.map(x=>texture(x));G.misch=k.slice(0,3);[,,G.gras,G.fernN,G.fernH,G.schatten,G.fernM,G.fernW]=k;G.normale=texture(nm);
 const mat=bodenMaterial();G.mat=mat;G.kacheln=[];
 // 16 Kacheln
 const g=new T.Group();g.name='Gelaende';let o=0;const u32=new Uint32Array(nb,0,nb.byteLength>>2),u16=new Uint16Array(nb);let by=0;
 inf.kacheln.forEach(([nv,ni])=>{const ids=u32.length*4>=by+nv*4&&by%4===0?new Uint32Array(nb,by,nv):new Uint32Array(nb.slice(by,by+nv*4));by+=nv*4;const ix=new Uint16Array(nb.slice(by,by+ni*2));by+=ni*2;
  const p=new Float32Array(nv*3);for(let i=0;i<nv;i++){const q=ids[i];p[i*3]=(q%N)/2-HW;p[i*3+1]=B[q];p[i*3+2]=((q/N)|0)/2-HW}
  const ge=new T.BufferGeometry();ge.setAttribute('position',new T.BufferAttribute(p,3));ge.setIndex(new T.BufferAttribute(ix,1));ge.computeBoundingSphere();ge.computeBoundingBox();
  const m=new T.Mesh(ge,mat);m.receiveShadow=true;m.castShadow=true;m.matrixAutoUpdate=false;g.add(m);G.kacheln.push(m)});
 szene.add(g);schattenLand(szene);
 // Berge rundum: Gitterplatz (2 m) und Hoehe je Punkt
 const [fv,fi,rv,,y0,y1]=inf.fern,o1=fv*6+fi*2,o2=o1+rv*12,fg=new T.BufferGeometry(),fq=new Uint16Array(fb.slice(0,fv*6)),fp=new Float32Array(fv*3);for(let i=0;i<fv;i++){fp[i*3]=fq[i]*2-2048;fp[i*3+1]=y0+fq[fv*2+i]/65535*(y1-y0);fp[i*3+2]=fq[fv+i]*2-2048}
 fg.setAttribute('position',new T.BufferAttribute(fp,3));fg.setIndex(new T.BufferAttribute(new Uint16Array(fb.slice(fv*6,o1)),1));fg.computeVertexNormals();
 // Randstreifen: 8 m rund um die Karte, mit demselben Material wie der Boden darin. Ohne eigene Normalen gilt jede Wand als flach und der Fels zieht Streifen
 const rg=new T.BufferGeometry(),rm=new T.Mesh(rg,mat);rg.setAttribute('position',new T.BufferAttribute(new Float32Array(fb.slice(o1,o2)),3));rg.setIndex(new T.BufferAttribute(new Uint16Array(fb.slice(o2)),1));rg.computeVertexNormals();rm.name='Randstreifen';rm.receiveShadow=true;rm.matrixAutoUpdate=false;szene.add(rm);
 const fm=fernMaterial();G.fern=fg;G.fernNetze=[];for(const q of Object.values(teilen(fg,(x,z)=>Math.floor(Math.atan2(z,x)*4/Math.PI)))){const m=new T.Mesh(q,fm);m.name='Fern';m.matrixAutoUpdate=false;szene.add(m);G.fernNetze.push(m)}   // acht Himmelsrichtungen
}
// Grobes Gelaende (2 m) nur fuer den fernen Schatten: je Punkt die tiefste Stelle der Umgebung, damit nichts ueber den echten Boden ragt; flaches Land wirft keinen Schatten und fehlt
function schattenLand(szene){
 const z=4,n=(N-1)/z+1,p=new Float32Array(n*n*3),hoch=new Float32Array(n*n),ix=[];
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){let a=1e9,b=-1e9;for(let v=Math.max(0,j*z-z);v<=Math.min(N-1,j*z+z);v++)for(let u=Math.max(0,i*z-z);u<=Math.min(N-1,i*z+z);u++){const h=H[v*N+u];a=Math.min(a,h);b=Math.max(b,h)}const q=j*n+i;hoch[q]=b-a;p.set([i*z/2-HW,a,j*z/2-HW],q*3)}
 for(let j=0;j<n-1;j++)for(let i=0;i<n-1;i++){const a=j*n+i;if(Math.max(hoch[a],hoch[a+1],hoch[a+n],hoch[a+n+1])>.5)ix.push(a,a+n,a+1,a+1,a+n,a+n+1)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(ix);const m=new T.Mesh(g,new T.MeshBasicNodeMaterial());m.castShadow=true;m.layers.set(3);m.matrixAutoUpdate=false;m.name='Schatten Land';szene.add(m);
}
// Wo steht Wasser, wo ist das Pflaster nass? Nach einem kurzen Morgenschauer, in Senken des Pflasters (gemeinsam fuer Boden und Spiegelschicht)
export function pfuetzenMaske(p,by,h,pfl,weg,gross,fein){
 const flach=smoothstep(.93,.985,by),senke=smoothstep(.60,.90,fein.r.mul(.52).add(gross.b.mul(.30)).add(gross.r.mul(.18)).add(U.nass.sub(.5).mul(.30))).mul(pfl.add(weg.mul(.35))).mul(flach).toVar();
 return {pf:smoothstep(.02,.16,senke.mul(1.15).sub(h.mul(.62)).sub(.12)).mul(pfl.add(weg)).min(1),nass:max(senke.mul(.85),pfl.mul(U.nass).mul(.55))};
}
// Helle Ringe im Lavapflaster rund um den Grossen Kolben (Halbmesser, Breite wie RINGE in bau/plan.py), dazu ein heller Rahmen um den Dorfplatz
const RINGE=[[6.2,.62],[10.4,.50],[15.0,.50]],PLATZ=[-22,22,-18,20];
const ringe=xz=>{const r=length(xz).toVar();let m=float(0);for(const [a,b] of RINGE)m=max(m,smoothstep(b/2+.035,b/2-.035,abs(r.sub(a))));const d=min(min(xz.x.sub(PLATZ[0]),float(PLATZ[1]).sub(xz.x)),min(xz.y.sub(PLATZ[2]),float(PLATZ[3]).sub(xz.y)));return max(m,smoothstep(.215,.145,abs(d.sub(1.05))))};
// Glitzern: einzelne Eiskristalle im Schnee blitzen beim Vorbeigehen auf. Liefert einen Faktor fuer die Farbe, darum glitzert es nur, wo Licht hinfaellt
export const glitzern=(p,V,weit)=>{const z=p.xz.mul(34).toVar(),i=floor(z).toVar(),s=i.x.mul(12.9898).add(i.y.mul(78.233)).toVar(),h=k=>fract(sin(s.add(k)).mul(43758.5453)),pk=length(fract(z).sub(vec2(h(1),h(2)).mul(.5).add(.25)));
 return smoothstep(.30,.08,pk).mul(pow(max(sin(h(3).mul(6.283).add(dot(V,vec3(h(4),h(5),h(6)).sub(.5)).mul(38))),0),24)).mul(step(.80,h(7))).mul(smoothstep(24,8,weit))};
// Am Westufer ist die Schneeschicht warmweisser Kalksinter (Bild 9), sonst Schnee
const sinterHier=p=>step(p.x,-96).mul(step(-34,p.z));
// --- Boden: liefert Farbe, Rauheit, Welt-Normale fuer einen Weltpunkt. Fels (Schicht 4) wird an steilen Waenden von der Seite belegt, sonst zoege er Streifen
export function boden(p,basisN,opt={}){
 const xz=p.xz,uv=xz.add(HW).div(HW*2),m=G.misch.map(t=>t.sample(uv).toVar()),aus=step(HW-.3,max(abs(p.x),abs(p.z))).mul(smoothstep(.82,.62,basisN.y)),w=MISCH.slice(0,8).map(([b,i],k)=>{const x=m[b]['rgba'[i]];return k===4?max(x,aus):x.mul(aus.oneMinus())});   // aus: der Streifen am Kartenrand hat keine eigene Mischung
 const i0=int(0).toVar(),i1=int(1).toVar(),w0=float(-1).toVar(),w1=float(-1).toVar();
 w.forEach((x,k)=>{const v=x.toVar();If(v.greaterThan(w0),()=>{w1.assign(w0);i1.assign(i0);w0.assign(v);i0.assign(k)}).ElseIf(v.greaterThan(w1),()=>{w1.assign(v);i1.assign(k)})});
 const gx=dFdx(p).toVar(),gy=dFdy(p).toVar(),dx=gx.xz,dy=gy.xz,wand=basisN.y.lessThan(.80).toVar(),quer=abs(basisN.x).add(S.r.sample(vec2(p.x.add(p.z),p.y).mul(1/2.7)).level(1).g.sub(.5).mul(.62)).greaterThan(abs(basisN.z)).toVar(),seite=v=>select(wand,select(quer,vec2(v.z,v.y.negate()),vec2(v.x,v.y.negate())),v.xz),pf_=seite(p).toVar(),fx=seite(gx).toVar(),fy=seite(gy).toVar();
 const s0=float(1).div(S.meter.element(i0)).toVar(),s1=float(1).div(S.meter.element(i1)).toVar(),D=p.sub(cameraPosition).toVar(),fern=length(D).toVar(),sint=sinterHier(p).toVar();
 const gross=S.r.sample(xz.mul(1/61)).toVar(),fein=S.r.sample(xz.mul(1/13.7).add(.37)).toVar();
 const weich=mix(1,5,smoothstep(28,80,fern)).toVar(),g0=s0.mul(select(i0.equal(3),weich,float(1))).toVar(),g1=s1.mul(select(i1.equal(3),weich,float(1))).toVar();   // Waldboden: von weitem unscharf, sonst sieht man das Bild sich wiederholen
 const bild=i=>select(i.equal(7).and(sint.greaterThan(.5)),int(9),i),hole=(t,i,s,g,j=i)=>{const f=i.equal(4);return t.sample(select(f,pf_,xz).mul(s)).depth(j).grad(select(f,fx,dx).mul(g),select(f,fy,dy).mul(g))},b0=bild(i0).toVar(),b1=bild(i1).toVar();
 const h0=hole(S.h,i0,s0,g0).r.toVar(),h1=hole(S.h,i1,s1,g1).r.toVar();
 const a0=w0.add(h0.mul(.50)).add(fein.r.sub(.5).mul(.25)),a1=w1.add(h1.mul(.50)),t=smoothstep(-.10,.10,a1.sub(a0)).mul(step(.02,w1)).toVar();
 const A=mix(hole(S.a,i0,s0,g0,b0),hole(S.a,i1,s1,g1,b1),t).toVar(),nn=mix(nPack(hole(S.n,i0,s0,g0,b0)),nPack(hole(S.n,i1,s1,g1,b1)),t).toVar(),h=mix(h0,h1,t).toVar();
 const ist=k=>mix(i0.equal(k).toFloat(),i1.equal(k).toFloat(),t);
 const pfl=ist(0).toVar(),wiese=ist(1).toVar(),asche=ist(2).toVar(),wald=ist(3).toVar(),fels=ist(4).toVar(),weg=ist(5).toVar(),kiesel=ist(6).toVar(),weiss=ist(7).toVar(),schnee=weiss.mul(sint.oneMinus()).toVar();
 const c=A.rgb.mul(mix(vec3(1),select(sint.greaterThan(.5),vec3(.80,.69,.53),vec3(.62,.65,.70)),weiss)).toVar(),r=float(A.a).toVar(),stark=mix(float(1),float(.80),schnee).toVar();
 // Naturboden: fleckweise dasselbe Bild gedreht und verschoben, dazu grosse Farbflecken; beides gegen sichtbare Wiederholung
 const dr=(v,g)=>vec2(v.y,v.x.negate()).mul(g.mul(.83));c.assign(mix(c,S.a.sample(dr(xz,s0).add(.37)).depth(b0).grad(dr(dx,g0),dr(dy,g0)).rgb,smoothstep(.42,.58,gross.g.mul(.45).add(fein.b.mul(.55))).mul(t.oneMinus()).mul(min(wiese.add(asche).add(wald).add(weg).add(weiss),1))));
 If(fels.greaterThan(.05),()=>{const s=1/17.3;c.assign(mix(c,c.mul(dot(S.a.sample(pf_.mul(s)).depth(int(4)).grad(fx.mul(s),fy.mul(s)).rgb,vec3(.24,.68,.08)).mul(2.1).add(.22)),fels.mul(.75)))});   // grosse Gesteinsbaender ueber den feinen
 c.mulAssign(mix(mix(vec3(.74,.76,.80),vec3(1.24,1.20,1.12),gross.r.mul(.65).add(gross.g.mul(.35))),vec3(1),weiss.mul(.85)));
 // Fruehlingswiese: saftig gruen, stellenweise trockener
 c.assign(mix(c,c.mul(vec3(1.30,1.12,.62)),wiese.mul(smoothstep(.50,.85,gross.b)).mul(.5)));c.mulAssign(mix(vec3(1),vec3(1.18,1.30,.78),wiese));
 const gm=G.gras.sample(uv).rgb,weit=smoothstep(12,48,length(xz.sub(cameraPosition.xz)));   // in der Ferne stehen die Halme lichter: dort bekommt der Boden die mittlere Farbe der Halme, sonst wirkt das Gras gepunktet
 c.assign(mix(c,mix(vec3(.082,.118,.024),vec3(.150,.150,.046),smoothstep(.40,.80,gross.b).mul(.70).add(.12)),weit.mul(gm.r).mul(.85)));
 const rg=ringe(xz).mul(pfl).toVar();If(rg.greaterThan(.01),()=>{const q=S.a.sample(xz.mul(1/1.9)).depth(int(19)).grad(dx.mul(1/1.9),dy.mul(1/1.9)).toVar(),a=atan(xz.y,xz.x).mul(45/6.28319),fu=smoothstep(.030,.012,abs(fract(a).sub(.5))).mul(smoothstep(40,16,fern));c.assign(mix(c,q.rgb.mul(vec3(1.42,1.36,1.24)).mul(mix(.80,1.12,hash(floor(a.add(.5))))).mul(fu.mul(.55).oneMinus()),rg));r.assign(mix(r,.80,rg));nn.assign(mix(nn,vec3(0,0,1),rg.mul(.6)))});
 // Naesse: am Wasser und in Senken des Pflasters (die Spiegelung selbst macht pfuetzen.js)
 const ufer=smoothstep(.35,.85,m[MISCH[6][0]]['rgba'[MISCH[6][1]]]),k=pfuetzenMaske(p,basisN.y,h,pfl,weg,gross,fein),pf=k.pf.toVar();
 const nassheit=max(ufer.mul(.9),k.nass).toVar();
 c.mulAssign(mix(1,.50,nassheit));r.assign(mix(r,r.mul(.42),nassheit));
 c.mulAssign(mix(1,.80,pf));r.assign(mix(r,.62,pf));stark.assign(stark.mul(pf.mul(.80).oneMinus()));
 nn.assign(normalize(vec3(nn.xy.mul(stark).mul(opt.relief??1.15),nn.z)));
 const B=basisN,Ns=select(quer,vec3(0,nn.y,nn.x),vec3(nn.x,nn.y,0)),N2=normalize(select(wand.and(fels.greaterThan(.5)),B.mul(nn.z).add(Ns),vec3(B.x.add(nn.x.mul(B.y)),B.y.mul(nn.z),B.z.sub(nn.y.mul(B.y))))).toVar();
 If(schnee.greaterThan(.3).and(fern.lessThan(26)),()=>{c.addAssign(vec3(9.,9.3,10.).mul(glitzern(p,D.div(fern),fern)).mul(schnee))});
 return {c,r:clamp(r,.03,1),n:N2,h,pfuetze:pf,nass:nassheit,wiese:max(wiese,max(wald,max(asche.mul(.6),schnee)).mul(.8)),glut:vec3(0)};
}
export function basisNormale(p){const n=G.normale.sample(p.xz.add(HW+.25).div(HW*2+.5)).rg.mul(2).sub(1);return vec3(n.x,n.x.mul(n.x).add(n.y.mul(n.y)).oneMinus().max(.0025).sqrt(),n.y)}
export const LAMPE=vec3(30,16.5,6.6);           // Farbe x Staerke des Laternenlichts
// Licht einer Lampe auf einer Flaeche der Farbe c. Gespeichert ist die Wurzel der Beleuchtung. Weiche Obergrenze fuer das zurueckgeworfene Licht, sonst brennen helle Waende neben den Lampen weiss aus
export const lampLicht=(w,c)=>{const l=w.mul(w),h=l.mul(dot(c,vec3(.3,.6,.1)));return l.div(h.mul(h).mul(1/.033**2).add(1).sqrt())};
// Laternen leuchten abends und nachts (U.lampen), die Grubenlampen im Stollen immer (U.grube)
export const lampenAn=P=>mix(U.lampen,U.grube,smoothstep(-105.6,-107.6,P.z).mul(step(abs(P.x.sub(20.5)),7)).mul(step(P.y,23)));
// Die Lava leuchtet, weil sie heiss ist: Schein auf Boden und Waenden, gespeichert wie das Laternenlicht
export const LAVALICHT=vec3(26,6.2,.95);export const lavaSchein=w=>LAVALICHT.mul(w.mul(w)).mul(sin(U.zeit.mul(1.7)).mul(.06).add(sin(U.zeit.mul(.63).add(1)).mul(.07)).add(.95)).mul(U.lavaHell);
export const schalenLicht=(em,c,n,P,ao)=>{If(U.blitz.w.greaterThan(.005),()=>{const l=U.blitz.xyz.sub(P).toVar(),d2=dot(l,l);em.addAssign(c.mul(U.blitzFarbe).mul(max(dot(n,l).div(d2.sqrt().add(.01)),0).mul(.9).add(.1)).div(d2.add(2)).mul(U.blitz.w).mul(ao))});   // kurzes helles Licht: Magnesium, Knallgas
 If(U.schale.greaterThan(.005),()=>{   // Feuerschein der Esse oder der Pfannenfeuer (betrieb.js), flackert; er reicht bis an die Waende des Hauses
 const l=U.schaleOrt.sub(P).toVar(),d2=dot(l,l),t=U.zeit,fl=sin(t.mul(7.3)).mul(.07).add(sin(t.mul(12.7).add(1)).mul(.05)).add(sin(t.mul(3.1)).mul(.06)).add(1);
 em.addAssign(c.mul(vec3(1,.36,.09)).mul(max(dot(n,l).div(d2.sqrt().add(.01)),0).mul(.85).add(.15)).div(d2.add(3)).mul(U.schale.mul(95).mul(fl)).mul(smoothstep(58,26,d2)).mul(ao))})};
export function bodenSchatten(p){return G.schatten?G.schatten.sample(p.xz.add(HW).div(HW*2)):vec4(1,0,0,1)}
function bodenMaterial(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),p=positionWorld;
 const sl=bodenSchatten(p).toVar(),e=Fn(()=>{const b=boden(p,select(max(abs(p.x),abs(p.z)).greaterThan(HW),normalWorldGeometry,basisNormale(p))),g=vec3(b.glut).toVar();schalenLicht(g,b.c,b.n,p,float(1));
  If(sl.b.greaterThan(.01),()=>{const r1=S.r.sample(p.xz.mul(1/4.1)).b,r2=S.r.sample(p.xz.mul(1/1.3).add(.3)).a,riss=smoothstep(.055,.012,abs(r1.mul(.6).add(r2.mul(.4)).sub(.5))).mul(smoothstep(.55,.95,sl.b));g.addAssign(b.c.mul(lavaSchein(sl.b)));g.addAssign(vec3(7.,1.1,.10).mul(riss).mul(sin(U.zeit.mul(.9).add(r1.mul(30))).mul(.3).add(.7)))});   // dicht an der Lava gluehen Risse im Boden
  return Erg(b.c,b.r,b.n,b.pfuetze,b.wiese,g)})().toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.aoNode=sl.r;m.emissiveNode=e.get('c').mul(sl.g.mul(sl.g)).mul(LAMPE).mul(U.lampen).add(e.get('g'));
 m.setupSpecular=()=>{const g=mix(1,.25,e.get('w'));specularColor.assign(vec3(.04).mul(g));specularColorBlended.assign(vec3(.04).mul(g));specularF90.assign(g)};   // Wiese und Schnee glaenzen nicht wie eine glatte Flaeche
 return m;
}
// Trifft die Sonne die Berge? Gespeichert ist je Tageszeit, wie hoch das Land davor ragt (tan des Winkels)
export const sonneFern=P=>{const u=P.xz.sub(vec2(-640,-900)).div(1280).toVar(),drin=smoothstep(0,.04,min(min(u.x,u.y),min(u.x.oneMinus(),u.y.oneMinus()))),h=dot(G.fernH.sample(u).rgb,U.fernSonne);return mix(1,smoothstep(-.035,.035,U.sonneTan.sub(h)),drin.mul(smoothstep(126,138,max(abs(P.x),abs(P.z)))))};
// Berge rundum: Anteile von Asche, Schnee, Wald und Fels aus bau/fern.py, dazwischen Wiesen; im Sueden Strand und Meer. Der Lavastrom leuchtet, die Landstrasse laeuft weiter
const hell=c=>dot(c,vec3(.24,.68,.08));
export const fernUV=P=>P.xz.sub(vec2(-640,-900)).div(1280);
export const fernWald=xz=>{const u=xz.sub(vec2(-640,-900)).div(1280);return G.fernM.sample(u).level(0).b};
function fernMaterial(){
 const m=new T.MeshStandardNodeMaterial({roughness:.95,metalness:0}),Erg2=struct({c:'vec3',n:'vec3',ao:'float',g:'vec3'},'Fernland');
 const F=Fn(()=>{const p=positionWorld,u=fernUV(p).toVar(),drin=smoothstep(0,.03,min(min(u.x,u.y),min(u.x.oneMinus(),u.y.oneMinus()))).toVar(),q=G.fernN.sample(u).rg.toVar(),nx=q.r.mul(2).sub(1),nz=q.g.mul(2).sub(1),n=normalize(mix(normalWorldGeometry,vec3(nx,nx.mul(nx).add(nz.mul(nz)).oneMinus().max(.01).sqrt(),nz),drin)).toVar(),ao=mix(float(.92),G.fernH.sample(u).a,drin);
  const a=S.r.sample(p.xz.mul(1/310)).toVar(),b=S.r.sample(p.xz.mul(1/74)).toVar(),f=S.r.sample(p.xz.mul(1/19)).toVar(),k=mix(vec4(0,0,smoothstep(.40,.58,a.r.mul(.6).add(b.g.mul(.4))),smoothstep(.80,.62,n.y)),G.fernM.sample(u),drin).toVar(),w=G.fernW.sample(u).rg.mul(drin).toVar(),dist=length(p.sub(cameraPosition)).toVar();
  const qu=abs(n.x).greaterThan(abs(n.z)),uv=select(qu,vec2(p.z,p.y.negate()),vec2(p.x,p.y.negate())).toVar(),f1=hell(S.a.sample(uv.mul(1/43)).depth(int(4)).rgb),f2=S.a.sample(uv.mul(vec2(1/19,1/13))).depth(int(4)).rgb.toVar();
  // Wiesen und Felder: gruen, gelbgruen, dazwischen helle Aecker; Wald aus runden Kronen (dasselbe Laubbild, sehr gross gezogen)
  const feld=S.r.sample(floor(p.xz.add(vec2(b.r,b.g).mul(26)).div(vec2(46,34))).mul(vec2(.137,.213))).level(0).toVar(),wiese=mix(mix(vec3(.118,.160,.036),vec3(.175,.170,.052),b.r),mix(vec3(.190,.165,.060),vec3(.105,.155,.030),feld.g),smoothstep(.52,.60,feld.r).mul(smoothstep(60,26,p.y)).mul(.75)).mul(f.r.sub(.5).mul(.35).add(1)).toVar();
  const kr=hell(S.a.sample(p.xz.mul(1/27)).depth(int(3)).rgb),wald=mix(mix(vec3(.050,.082,.020),vec3(.078,.108,.028),b.b),vec3(.030,.055,.026),smoothstep(.45,.65,b.a.mul(.6).add(smoothstep(40,90,p.y).mul(.5)))).mul(kr.mul(6.5).add(.25)).toVar();
  const fels=f2.mul(f1.mul(1.6).add(.45)).mul(mix(vec3(.86,.88,.92),vec3(1.12,1.04,.94),b.r)).mul(1.12).toVar(),lava=mix(vec3(.050,.043,.042),vec3(.105,.080,.072),smoothstep(.35,.70,f1.mul(1.3).add(b.r.sub(.5).mul(.5)))).mul(f2.g.mul(1.6).add(.45)).toVar(),schnee=vec3(.470,.510,.580).mul(mix(.90,1.04,b.r)).toVar();
  const c=mix(wiese,wald,smoothstep(.35,.62,k.b.add(f.g.sub(.5).mul(.35)))).toVar();c.assign(mix(c,fels,smoothstep(.34,.60,k.a.add(f1.sub(.35).mul(.5)).add(f.b.sub(.5).mul(.2)))));c.assign(mix(c,lava,smoothstep(.30,.66,k.r.add(f.r.sub(.5).mul(.3)))));
  c.assign(mix(c,schnee,smoothstep(.34,.62,k.g.add(b.a.sub(.5).mul(.62).add(f.g.sub(.5).mul(.50)).mul(smoothstep(.02,.35,k.g))).sub(f1.sub(.35).mul(.45)))));   // am Rand liegt der Schnee nur noch in Flecken
  c.assign(mix(c,vec3(.52,.43,.29).mul(f.r.mul(.3).add(.85)),smoothstep(-10.2,-12.2,p.y.add(f.g.sub(.5).mul(1.6))).mul(step(p.y,-4))));c.mulAssign(mix(1,.55,smoothstep(-13.3,-13.9,p.y)));   // Strand, am Wasser nass
  c.assign(mix(c,mix(vec3(.150,.138,.128),vec3(.215,.195,.170),f.g),smoothstep(.35,.60,w.g)));
  const g=smoothstep(.10,.55,w.r.add(f.a.sub(.5).mul(.25))).toVar();c.assign(mix(c,vec3(.034,.028,.027),g));   // verbrannter Rand am Lavastrom (der Strom selbst ist ein Netz, siehe wasser.js) und sein Schein
  return Erg2(c,n,ao,vec3(.62,.075,.008).mul(smoothstep(.0,.55,w.r)).mul(c.add(.05)).mul(7).mul(U.lavaHell))})().toVar();
 m.colorNode=F.get('c');m.aoNode=F.get('ao');m.normalNode=normalize(cameraViewMatrix.mul(vec4(F.get('n'),0)).xyz);m.emissiveNode=F.get('g');
 m.setupSpecular=()=>{specularColor.assign(vec3(.010));specularColorBlended.assign(vec3(.010));specularF90.assign(.22)};   // sonst glaenzt das Land im Gegenlicht wie eine Strasse
 return m;
}
