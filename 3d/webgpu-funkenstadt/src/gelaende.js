// Gelaende: Hoehen, Netz, Bodenmaterial (Schichten mischen nach Hoehe, Naesse, Pfuetzen), fernes Land
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,texture,mix,max,min,dot,smoothstep,clamp,positionWorld,normalize,dFdx,dFdy,cameraViewMatrix,cameraPosition,select,step,sin,length,abs,varying,uniform,struct,specularColor,specularColorBlended,specularF90} from 'three/tsl';
import {W,U,GLUT,lade,entpacke} from './welt.js';
import {S,nPack} from './schichten.js';
async function bildTextur(name,linear=true){
 const bm=await createImageBitmap(await lade(name,'blob'),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
 const t=new T.Texture(bm);t.flipY=false;t.colorSpace=linear?T.NoColorSpace:T.SRGBColorSpace;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;
}
let H,N,mn,mx,HW=128;
export function hoehe(x,z){ // Gelaendehoehe am Punkt
 let u=(x+HW)*2,v=(z+HW)*2;u=u<0?0:u>N-1.001?N-1.001:u;v=v<0?0:v>N-1.001?N-1.001:v;const i=u|0,j=v|0,a=u-i,b=v-j,q=j*N+i;
 return (H[q]*(1-a)+H[q+1]*a)*(1-b)+(H[q+N]*(1-a)+H[q+N+1]*a)*b;
}
export const G={};const Erg=struct({c:'vec3',r:'float',n:'vec3',pf:'float',w:'float'},'Boden');
export async function gelaendeBau(szene){
 const [inf,hb,nb,fb,...t]=await Promise.all([lade('gelaende/gelaende.json','json'),entpacke('gelaende/hoehe.bin'),entpacke('gelaende/netz.bin'),entpacke('gelaende/fern.bin'),...['misch0','misch1','misch2','gras'].map(n=>bildTextur(`gelaende/${n}.webp`)),bildTextur('gelaende/schatten.webp')]);
 N=inf.n;mn=inf.min;mx=inf.max;const d=new Uint8Array(hb);H=new Float32Array(N*N);
 for(let j=0;j<N;j++){let v=0;for(let i=0;i<N;i++){const q=j*N+i;v=(v+d[q]+(d[N*N+q]<<8))&65535;H[q]=mn+v/65535*(mx-mn)}}
 // Normalen + Naehe zum Wasser als Textur
 const nt=new Uint8Array(N*N*4);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=j*N+i,a=H[j*N+Math.max(0,i-1)],b=H[j*N+Math.min(N-1,i+1)],c=H[Math.max(0,j-1)*N+i],e=H[Math.min(N-1,j+1)*N+i],x=a-b,z=c-e,l=Math.hypot(x,2,z);
  nt[q*4]=(x/l*.5+.5)*255;nt[q*4+1]=(z/l*.5+.5)*255;nt[q*4+2]=255;nt[q*4+3]=255}
 const nm=new T.DataTexture(nt,N,N);nm.magFilter=T.LinearFilter;nm.minFilter=T.LinearMipmapLinearFilter;nm.generateMipmaps=true;nm.needsUpdate=true;
 const hf=new Uint16Array(N*N);for(let i=0;i<N*N;i++)hf[i]=T.DataUtils.toHalfFloat(H[i]);const ht=new T.DataTexture(hf,N,N,T.RedFormat,T.HalfFloatType);ht.magFilter=ht.minFilter=T.LinearFilter;ht.needsUpdate=true;G.hoeheT=texture(ht);
 G.misch=t.slice(0,3).map(x=>texture(x));G.gras=texture(t[3]);G.schatten=t[4]?texture(t[4]):null;G.normale=texture(nm);G.grasBild=t[3];
 const mat=bodenMaterial();G.mat=mat;G.kacheln=[];
 // 16 Kacheln
 const g=new T.Group();g.name='Gelaende';let o=0;const u32=new Uint32Array(nb,0,nb.byteLength>>2),u16=new Uint16Array(nb);let by=0;
 inf.kacheln.forEach(([nv,ni])=>{const ids=u32.length*4>=by+nv*4&&by%4===0?new Uint32Array(nb,by,nv):new Uint32Array(nb.slice(by,by+nv*4));by+=nv*4;const ix=new Uint16Array(nb.slice(by,by+ni*2));by+=ni*2;
  const p=new Float32Array(nv*3);for(let i=0;i<nv;i++){const q=ids[i];p[i*3]=(q%N)/2-HW;p[i*3+1]=H[q];p[i*3+2]=((q/N)|0)/2-HW}
  const ge=new T.BufferGeometry();ge.setAttribute('position',new T.BufferAttribute(p,3));ge.setIndex(new T.BufferAttribute(ix,1));ge.computeBoundingSphere();ge.computeBoundingBox();
  const m=new T.Mesh(ge,mat);m.receiveShadow=true;m.castShadow=true;m.matrixAutoUpdate=false;g.add(m);G.kacheln.push(m)});
 szene.add(g);
 // fernes Land
 const [fv,fi]=inf.fern,fg=new T.BufferGeometry();fg.setAttribute('position',new T.BufferAttribute(new Float32Array(fb.slice(0,fv*12)),3));fg.setIndex(new T.BufferAttribute(new Uint16Array(fb.slice(fv*12)),1));fg.computeVertexNormals();
 const fm=new T.Mesh(fg,fernMaterial());fm.name='Fern';fm.frustumCulled=false;fm.receiveShadow=false;szene.add(fm);G.fern=fm;
}
// Wo stehen Pfuetzen, wo ist das Pflaster nass? (gemeinsam fuer Boden und Spiegelschicht)
export function pfuetzenMaske(p,by,h,pfl,gross,fein){
 const flach=smoothstep(.93,.985,by),senke=smoothstep(.55,.86,fein.r.mul(.52).add(gross.b.mul(.30)).add(gross.r.mul(.18)).add(U.nass.sub(.5).mul(.30))).mul(pfl).mul(flach).toVar();
 return {pf:smoothstep(.02,.16,senke.mul(1.15).sub(h.mul(.62)).sub(.12)).mul(pfl).min(1),nass:max(senke.mul(.85),pfl.mul(U.nass).mul(.55))};
}
// --- Boden: liefert Farbe, Rauheit, Welt-Normale fuer einen Weltpunkt
export function boden(p,basisN,opt={}){
 const xz=p.xz,uv=xz.add(HW).div(HW*2),m=G.misch.map(t=>t.sample(uv).rgb),w=[m[0].r,m[0].g,m[0].b,m[1].r,m[1].g,m[1].b,m[2].r,m[2].g];
 const i0=int(0).toVar(),i1=int(1).toVar(),w0=float(-1).toVar(),w1=float(-1).toVar();
 w.forEach((x,k)=>{const v=x.toVar();If(v.greaterThan(w0),()=>{w1.assign(w0);i1.assign(i0);w0.assign(v);i0.assign(k)}).ElseIf(v.greaterThan(w1),()=>{w1.assign(v);i1.assign(k)})});
 const dx=dFdx(xz).toVar(),dy=dFdy(xz).toVar(),s0=float(1).div(S.meter.element(i0)).toVar(),s1=float(1).div(S.meter.element(i1)).toVar();
 const gross=S.r.sample(xz.mul(1/61)).toVar(),fein=S.r.sample(xz.mul(1/13.7).add(.37)).toVar();
 const hole=(t,i,s)=>t.sample(xz.mul(s)).depth(i).grad(dx.mul(s),dy.mul(s));
 const h0=hole(S.h,i0,s0).r.toVar(),h1=hole(S.h,i1,s1).r.toVar();
 const a0=w0.add(h0.mul(.55)).add(fein.r.sub(.5).mul(.25)),a1=w1.add(h1.mul(.55)),t=smoothstep(-.10,.10,a1.sub(a0)).mul(step(.02,w1)).toVar();
 const A=mix(hole(S.a,i0,s0),hole(S.a,i1,s1),t).toVar(),nn=mix(nPack(hole(S.n,i0,s0)),nPack(hole(S.n,i1,s1)),t).toVar(),h=mix(h0,h1,t).toVar();
 const ist=k=>mix(i0.equal(k).toFloat(),i1.equal(k).toFloat(),t);
 const pfl=ist(0).add(ist(2).mul(.8)).add(ist(3)).add(ist(4)).toVar(),wiese=ist(1).toVar();
 const c=A.rgb.toVar(),r=A.a.toVar(),stark=float(1).toVar();
 // grosse Farbflecken gegen sichtbare Wiederholung
 c.mulAssign(mix(vec3(.72,.74,.78),vec3(1.26,1.22,1.14),gross.r.mul(.65).add(gross.g.mul(.35))));
 c.assign(mix(c,c.mul(vec3(1.45,1.18,.62)),wiese.mul(smoothstep(.45,.85,gross.b)).mul(.55)));c.mulAssign(mix(vec3(1),vec3(1.55,1.50,1.15),wiese));
 // Kies etwas dunkler, Laufbahn auf dem Sportplatz aus roter Asche
 const kies=ist(6).toVar();c.mulAssign(mix(1,.52,kies));c.assign(mix(c,c.mul(vec3(1.42)),kies.mul(step(abs(xz.x.sub(7)),23)).mul(step(abs(xz.y.sub(92)),15.6))));c.assign(mix(c,c.mul(vec3(1.55,.60,.40)),kies.mul(step(abs(xz.x.sub(7)),23)).mul(step(abs(xz.y.sub(92)),15.6))));
 // in der Ferne stehen die Halme lichter: dort bekommt der Boden die mittlere Farbe der Halme, sonst wirkt das Gras gepunktet
 const gm=G.gras.sample(uv).rgb,weit=smoothstep(12,48,length(xz.sub(cameraPosition.xz)));
 c.assign(mix(c,mix(vec3(.096,.121,.028),vec3(.157,.136,.056),smoothstep(.45,.85,gross.b).mul(.55).add(.07)),weit.mul(gm.r).mul(.85)));
 c.assign(mix(c,vec3(.24,.235,.12),weit.mul(gm.g).mul(gm.r.oneMinus()).mul(.5)));
 // Naesse: am Wasser und in Senken des Pflasters (die Spiegelung selbst macht pfuetzen.js)
 const ufer=smoothstep(1.98,1.50,p.y.add(gross.g.sub(.5).mul(.5))),k=pfuetzenMaske(p,basisN.y,h,pfl,gross,fein),pf=k.pf.toVar();   // Ufer von Teich und Kanal
 const nassheit=max(ufer.mul(.9),k.nass).toVar();
 c.mulAssign(mix(1,.50,nassheit));r.assign(mix(r,r.mul(.42),nassheit));
 c.mulAssign(mix(1,.80,pf));r.assign(mix(r,.62,pf));stark.assign(float(1).sub(pf.mul(.80)));
 nn.assign(normalize(vec3(nn.xy.mul(stark).mul(opt.relief??1.15),nn.z)));
 const B=basisN,N2=normalize(vec3(B.x.add(nn.x.mul(B.y)),B.y.mul(nn.z),B.z.sub(nn.y.mul(B.y))));
 return {c,r:clamp(r,.03,1),n:N2,h,pfuetze:pf,nass:nassheit,wiese};
}
export function basisNormale(p){const n=G.normale.sample(p.xz.add(HW+.25).div(HW*2+.5)).rg.mul(2).sub(1);return vec3(n.x,n.x.mul(n.x).add(n.y.mul(n.y)).oneMinus().max(.0025).sqrt(),n.y)}
export const LAMPE=vec3(30,16.5,6.6),STROM=vec3(27,20,12.2);           // Farbe x Staerke: Gaslaternen und Notlicht, elektrische Bogenlampen (ab Kapitel 3)
export const lampenlicht=(g,s)=>LAMPE.mul(g.mul(g)).mul(U.lampen).add(STROM.mul(s.mul(s)).mul(U.strom));
// Schein von Backofen, Esse, Grill und Funkenkugel auf allem in der Naehe
export const glutLicht=(P,n)=>{const s=vec3(0).toVar();for(const q of GLUT){const l=q.p.sub(P).toVar(),d2=dot(l,l).toVar(),R=q.e.w,x=d2.div(R.mul(R)),v=max(dot(n,l).div(d2.sqrt().add(.01)),0).mul(.86).add(.14),h=smoothstep(-.15,.35,l.x.mul(q.e.x).add(l.z.mul(q.e.y)).negate().add(q.e.z));s.addAssign(q.f.mul(v.mul(h).div(d2.add(.7)).mul(clamp(float(1).sub(x.mul(x)),0,1))))}return s};
export function bodenSchatten(p){return G.schatten?G.schatten.sample(p.xz.add(HW).div(HW*2)):vec4(1,0,0,1)}
function bodenMaterial(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),p=positionWorld;
 const e=Fn(()=>{const b=boden(p,basisNormale(p));return Erg(b.c,b.r,b.n,b.pfuetze,b.wiese)})().toVar(),sl=bodenSchatten(p).toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.aoNode=sl.r;m.emissiveNode=e.get('c').mul(lampenlicht(sl.g,sl.b).add(Fn(()=>glutLicht(p,e.get('n')))().mul(sl.r)));
 m.setupSpecular=()=>{const g=mix(1,.22,e.get('w'));specularColor.assign(vec3(.04).mul(g));specularColorBlended.assign(vec3(.04).mul(g));specularF90.assign(g)};   // Wiese glaenzt nicht wie eine glatte Flaeche
 return m;
}
function fernMaterial(){
 const m=new T.MeshStandardNodeMaterial({roughness:.95,metalness:0});
 m.colorNode=Fn(()=>{const p=positionWorld,a=S.r.sample(p.xz.mul(1/310)),b=S.r.sample(p.xz.mul(1/74)),wald=smoothstep(.42,.60,a.r.mul(.7).add(b.g.mul(.3)).add(p.y.mul(.004))).mul(smoothstep(3.6,6,p.y));
  const wiese=mix(vec3(.070,.085,.028),vec3(.125,.115,.045),b.r),baum=mix(vec3(.014,.024,.010),vec3(.040,.052,.018),b.b);
  const fe=S.r.sample(p.xz.mul(vec2(1/520,1/300))).toVar(),feld=mix(vec3(.150,.120,.050),vec3(.060,.045,.030),smoothstep(.45,.55,fe.b)),w2=mix(wiese,feld,smoothstep(.52,.56,fe.r).mul(smoothstep(8,4,p.y)).mul(.8));   // Ebene im Osten: Wiesen und Felder
  return mix(w2,baum,wald)})();
 return m;
}
