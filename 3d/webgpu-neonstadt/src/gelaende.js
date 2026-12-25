// Gelaende: Hoehen, Netz, Bodenmaterial (Schichten mischen, Strassenlinien, Naesse, Pfuetzen mit Spiegelbild), farbiges Bodenlicht, fernes Land
import * as T from 'three/webgpu';
import {Fn,If,vec2,vec3,vec4,float,int,texture,mix,max,min,dot,smoothstep,clamp,positionWorld,normalize,screenCoordinate,mod,fract,pow,dFdx,dFdy,cameraViewMatrix,cameraPosition,select,step,sin,length,abs,varying,uniform,struct,specularColor,specularColorBlended,specularF90} from 'three/tsl';
import {W,U,GLUT,lade,entpacke} from './welt.js';
import {S,nPack} from './schichten.js';
import {KREIS,WELLE,kreisLicht,STAERKE,EMAX} from './licht.js';
import {spiegelung,spiegel} from './spiegel.js';
async function bildTextur(name,linear=true){
 const bm=await createImageBitmap(await lade(name,'blob'),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
 const t=new T.Texture(bm);t.flipY=false;t.colorSpace=linear?T.NoColorSpace:T.SRGBColorSpace;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t;
}
let H,N,mn,mx,HW=128;
export function hoehe(x,z){ // Gelaendehoehe am Punkt
 let u=(x+HW)*2,v=(z+HW)*2;u=u<0?0:u>N-1.001?N-1.001:u;v=v<0?0:v>N-1.001?N-1.001:v;const i=u|0,j=v|0,a=u-i,b=v-j,q=j*N+i;
 return (H[q]*(1-a)+H[q+1]*a)*(1-b)+(H[q+N]*(1-a)+H[q+N+1]*a)*b;
}
export const G={};const Erg=struct({c:'vec3',r:'float',n:'vec3',ns:'vec2',pf:'float',nass:'float',w:'float'},'Boden');
export async function gelaendeBau(szene){
 const [inf,hb,nb,fb,...t]=await Promise.all([lade('gelaende/gelaende.json','json'),entpacke('gelaende/hoehe.bin'),entpacke('gelaende/netz.bin'),entpacke('gelaende/fern.bin'),...['misch0','misch1','misch2','gras','himmel','licht0','licht1','licht2','licht3','licht4','licht5'].map(n=>bildTextur(`gelaende/${n}.webp`))]);
 N=inf.n;mn=inf.min;mx=inf.max;const d=new Uint8Array(hb);H=new Float32Array(N*N);
 for(let j=0;j<N;j++){let v=0;for(let i=0;i<N;i++){const q=j*N+i;v=(v+d[q]+(d[N*N+q]<<8))&65535;H[q]=mn+v/65535*(mx-mn)}}
 // Normalen + Naehe zum Wasser als Textur
 const nt=new Uint8Array(N*N*4);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const q=j*N+i,a=H[j*N+Math.max(0,i-1)],b=H[j*N+Math.min(N-1,i+1)],c=H[Math.max(0,j-1)*N+i],e=H[Math.min(N-1,j+1)*N+i],x=a-b,z=c-e,l=Math.hypot(x,2,z);
  nt[q*4]=(x/l*.5+.5)*255;nt[q*4+1]=(z/l*.5+.5)*255;nt[q*4+2]=255;nt[q*4+3]=255}
 const nm=new T.DataTexture(nt,N,N);nm.magFilter=T.LinearFilter;nm.minFilter=T.LinearMipmapLinearFilter;nm.generateMipmaps=true;nm.needsUpdate=true;
 const hf=new Uint16Array(N*N);for(let i=0;i<N*N;i++)hf[i]=T.DataUtils.toHalfFloat(H[i]);const ht=new T.DataTexture(hf,N,N,T.RedFormat,T.HalfFloatType);ht.magFilter=ht.minFilter=T.LinearFilter;ht.needsUpdate=true;G.hoeheT=texture(ht);
 G.misch=t.slice(0,3).map(x=>texture(x));G.gras=texture(t[3]);G.normale=texture(nm);G.grasBild=t[3];lichtBild(t[4],t.slice(5));
 const mat=bodenMaterial();G.mat=mat;G.kacheln=[];
 // 16 Kacheln
 const g=new T.Group();g.name='Gelaende';let o=0;const u32=new Uint32Array(nb,0,nb.byteLength>>2),u16=new Uint16Array(nb);let by=0;
 inf.kacheln.forEach(([nv,ni])=>{const ids=u32.length*4>=by+nv*4&&by%4===0?new Uint32Array(nb,by,nv):new Uint32Array(nb.slice(by,by+nv*4));by+=nv*4;const ix=new Uint16Array(nb.slice(by,by+ni*2));by+=ni*2;
  const p=new Float32Array(nv*3);for(let i=0;i<nv;i++){const q=ids[i];p[i*3]=(q%N)/2-HW;p[i*3+1]=H[q];p[i*3+2]=((q/N)|0)/2-HW}
  const ge=new T.BufferGeometry();ge.setAttribute('position',new T.BufferAttribute(p,3));ge.setIndex(new T.BufferAttribute(ix,1));ge.computeBoundingSphere();ge.computeBoundingBox();
  const m=new T.Mesh(ge,mat);m.receiveShadow=true;m.matrixAutoUpdate=false;g.add(m);G.kacheln.push(m)});
 szene.add(g);
 // fernes Land
 const [fv,fi]=inf.fern,fg=new T.BufferGeometry();fg.setAttribute('position',new T.BufferAttribute(new Float32Array(fb.slice(0,fv*12)),3));fg.setIndex(new T.BufferAttribute(new Uint16Array(fb.slice(fv*12)),1));fg.computeVertexNormals();
 const fm=G.fern=new T.Mesh(fg,fernMaterial());fm.name='Fern';fm.frustumCulled=false;fm.receiveShadow=false;szene.add(fm);
}
// Farbiges Bodenlicht: sechs vorgerechnete Bilder (je Stromkreis eins) werden zu einem zusammengezaehlt, sobald sich ein Regler bewegt. rgb = Licht, a = Sicht zum Himmel
const LB=1024,lichtRT=new T.RenderTarget(LB,LB,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,depthBuffer:false});lichtRT.texture.name='Bodenlicht';
function lichtBild(himmel,l){
 for(const x of [himmel,...l]){x.generateMipmaps=false;x.minFilter=T.LinearFilter}
 const m=new T.MeshBasicNodeMaterial({depthTest:false,depthWrite:false}),q=screenCoordinate.div(LB),p=q.mul(HW*2).sub(HW);
 m.colorNode=Fn(()=>{const s=vec3(0).toVar();l.forEach((x,k)=>{const f=texture(x,q).rgb;s.addAssign(f.mul(f).mul(kreisLicht(k,p.x,p.y)))});return vec4(s.mul(EMAX),texture(himmel,q).r)})();
 const quad=new T.QuadMesh(m);let alt='';G.licht=texture(lichtRT.texture);
 W.takt.push(()=>{const n=KREIS.array.map(v=>v.toFixed(3)).join()+WELLE.value.toFixed(3);if(n===alt)return;alt=n;const R=W.R,v=R.getRenderTarget(),mr=R.getMRT();R.setMRT(null);R.setRenderTarget(lichtRT);quad.render(R);R.setRenderTarget(v);R.setMRT(mr)});
}
const luv=xz=>xz.add(HW).div(HW*2);
export const bodenLicht=(xz,stufe)=>stufe===undefined?G.licht.sample(luv(xz)):G.licht.sample(luv(xz)).level(stufe);
// Wo stehen Pfuetzen, wo ist das Pflaster nur feucht?
function pfuetzenMaske(p,by,h,pfl,gross,fein){
 const flach=smoothstep(.985,.997,by),senke=smoothstep(.52,.80,fein.r.mul(.50).add(gross.b.mul(.32)).add(gross.r.mul(.18)).add(U.nass.sub(.5).mul(.34))).mul(pfl).mul(flach).toVar();
 return {pf:smoothstep(.02,.15,senke.mul(1.2).sub(h.mul(.55)).sub(.10)).mul(pfl).min(1),nass:max(senke.mul(.9),pfl.mul(U.nass).mul(.95)).min(1).mul(flach)};
}
// Weisse Linien auf dem Asphalt: Zebrastreifen [x0,x1,z0,z1, Streifen laufen entlang z?] und gestrichelte Mittellinien [Lage, Anfang, Ende, entlang z?]
const ZEBRA=[[-4,4,24.6,27.8,1],[-4,4,88,91.4,1],[27,30,.6,5.4,0],[-30,-27,.6,5.4,0],[-26,-22.8,91.7,102.3,0],[14.5,17.7,91.7,102.3,0]],MITTE=[[0,30,86,1],[97,-140,140,0],[-78.5,-140,140,0],[-105.5,-140,140,0]];
const linien=xz=>{const s=float(0).toVar(),in_=(v,a,b,w=.05)=>smoothstep(a-w,a+w,v).mul(smoothstep(b+w,b-w,v));for(const [a,b,c,d,z] of ZEBRA)s.addAssign(in_(xz.x,a,b).mul(in_(xz.y,c,d)).mul(in_(fract((z?xz.x.sub(a):xz.y.sub(c)).div(1.0).add(.25)),.25,.75,.04)));
 for(const [l,a,b,z] of MITTE){const q=z?xz.x:xz.y,o=z?xz.y:xz.x;s.addAssign(in_(q,l-.07,l+.07,.02).mul(in_(o,a,b)).mul(in_(fract(o.div(z?4:6)),.12,.62,.01)))}return s.min(1)};
// --- Boden: liefert Farbe, Rauheit, Welt-Normale fuer einen Weltpunkt
export function boden(p,basisN,opt={}){
 const xz=p.xz,uv=luv(xz),m=G.misch.map(t=>t.sample(uv).rgb),w=[m[0].r,m[0].g,m[0].b,m[1].r,m[1].g,m[1].b,m[2].r,m[2].g];
 const i0=int(0).toVar(),i1=int(1).toVar(),w0=float(-1).toVar(),w1=float(-1).toVar();
 w.forEach((x,k)=>{const v=x.toVar();If(v.greaterThan(w0),()=>{w1.assign(w0);i1.assign(i0);w0.assign(v);i0.assign(k)}).ElseIf(v.greaterThan(w1),()=>{w1.assign(v);i1.assign(k)})});
 const dx=dFdx(xz).toVar(),dy=dFdy(xz).toVar(),s0=float(1).div(S.meter.element(i0)).toVar(),s1=float(1).div(S.meter.element(i1)).toVar();
 const gross=S.r.sample(xz.mul(1/61)).toVar(),fein=S.r.sample(xz.mul(1/13.7).add(.37)).toVar();
 const hole=(t,i,s)=>t.sample(xz.mul(s)).depth(i).grad(dx.mul(s),dy.mul(s));
 const h0=hole(S.h,i0,s0).r.toVar(),h1=hole(S.h,i1,s1).r.toVar();
 const a0=w0.add(h0.mul(.55)).add(fein.r.sub(.5).mul(.25)),a1=w1.add(h1.mul(.55)),t=smoothstep(-.10,.10,a1.sub(a0)).mul(step(.02,w1)).toVar();
 const A=mix(hole(S.a,i0,s0),hole(S.a,i1,s1),t).toVar(),nn=mix(nPack(hole(S.n,i0,s0)),nPack(hole(S.n,i1,s1)),t).toVar(),h=mix(h0,h1,t).toVar();
 const ist=k=>mix(i0.equal(k).toFloat(),i1.equal(k).toFloat(),t);
 const asphalt=ist(3).toVar(),pfl=ist(0).add(ist(2).mul(.85)).add(asphalt).add(ist(4).mul(.85)).add(ist(5).add(ist(7)).mul(.35)).toVar(),wiese=ist(1).toVar();
 const c=A.rgb.toVar(),r=A.a.toVar();
 // grosse Farbflecken gegen sichtbare Wiederholung
 c.mulAssign(mix(vec3(.76,.77,.80),vec3(1.22,1.20,1.16),gross.r.mul(.65).add(gross.g.mul(.35))));
 c.assign(mix(c,c.mul(vec3(1.45,1.18,.62)),wiese.mul(smoothstep(.45,.85,gross.b)).mul(.55)));c.mulAssign(mix(vec3(1),vec3(1.55,1.50,1.15),wiese));
 const li=linien(xz).mul(asphalt).mul(smoothstep(.18,.42,fein.g.mul(.6).add(h.mul(.5)))).toVar();c.assign(mix(c,vec3(.42,.42,.40),li.mul(.85)));
 // in der Ferne stehen die Halme lichter: dort bekommt der Boden die mittlere Farbe der Halme, sonst wirkt das Gras gepunktet
 const gm=G.gras.sample(uv).rgb,weit=smoothstep(12,48,length(xz.sub(cameraPosition.xz)));
 c.assign(mix(c,mix(vec3(.096,.121,.028),vec3(.157,.136,.056),smoothstep(.45,.85,gross.b).mul(.55).add(.07)),weit.mul(gm.r).mul(.85)));
 c.assign(mix(c,vec3(.24,.235,.12),weit.mul(gm.g).mul(gm.r.oneMinus()).mul(.5)));
 // Naesse nach dem Regen: feuchter Film auf allem Pflaster, Pfuetzen in den Senken
 const k=pfuetzenMaske(p,basisN.y,h,pfl,gross,fein),pf=k.pf.toVar(),nass=k.nass.toVar(),relief=float(1).sub(pf.mul(.94)).toVar();
 c.mulAssign(mix(1,.52,nass));r.assign(mix(r,r.mul(.55),nass));c.mulAssign(mix(1,.72,pf));
 const ns=nn.xy.mul(vec2(1,-1)).mul(relief).toVar(),t_=U.zeit,w1_=S.r.sample(xz.mul(.9).add(vec2(t_.mul(.05),t_.mul(.03)))).ba.sub(.5),w2=S.r.sample(xz.mul(2.3).sub(vec2(t_.mul(.07),t_.mul(-.045)))).ab.sub(.5);
 nn.assign(normalize(vec3(nn.xy.mul(relief).mul(opt.relief??1.15),nn.z)));
 const B=basisN,N2=normalize(vec3(B.x.add(nn.x.mul(B.y)),B.y.mul(nn.z),B.z.sub(nn.y.mul(B.y))));
 return {c,r:clamp(r,.03,1),n:N2,h,pfuetze:pf,nass,wiese,ns:ns.mul(.10).add(w1_.add(w2).mul(.011).mul(U.windStaerke).mul(pf))};
}
export function basisNormale(p){const n=G.normale.sample(p.xz.add(HW+.25).div(HW*2+.5)).rg.mul(2).sub(1);return vec3(n.x,n.x.mul(n.x).add(n.y.mul(n.y)).oneMinus().max(.0025).sqrt(),n.y)}
// Bewegtes Licht (Atommodell, Finale) auf allem in der Naehe
export const glutLicht=(P,n)=>{const s=vec3(0).toVar();for(const q of GLUT){const l=q.p.sub(P).toVar(),d2=dot(l,l).toVar(),R=q.e.w,x=d2.div(R.mul(R)),v=max(dot(n,l).div(d2.sqrt().add(.01)),0).mul(.86).add(.14),h=smoothstep(-.15,.35,l.x.mul(q.e.x).add(l.z.mul(q.e.y)).negate().add(q.e.z));s.addAssign(q.f.mul(v.mul(h).div(d2.add(.7)).mul(clamp(float(1).sub(x.mul(x)),0,1))))}return s};
function bodenMaterial(){
 const m=new T.MeshStandardNodeMaterial({metalness:0}),p=positionWorld;
 const e=Fn(()=>{const b=boden(p,basisNormale(p));return Erg(b.c,b.r,b.n,b.ns,b.pfuetze,b.nass,b.wiese)})().toVar(),sl=bodenLicht(p.xz).toVar();
 m.colorNode=e.get('c');m.roughnessNode=e.get('r');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.aoNode=sl.a;
 m.emissiveNode=Fn(()=>{
  const V=normalize(p.sub(cameraPosition)).toVar(),na=e.get('nass').toVar(),pf=e.get('pf').toVar(),eben=smoothstep(2.93,2.985,p.y).mul(smoothstep(3.09,3.03,p.y)).mul(spiegel.an).toVar(),em=e.get('c').mul(sl.rgb.mul(U.lampen.mul(STAERKE)).add(glutLicht(p,e.get('n')).mul(sl.a))).toVar();
  If(na.mul(eben).greaterThan(.02),()=>{
   const co=clamp(V.y.negate(),.01,1),F=float(.030).add(pow(float(1).sub(co),4.2).mul(.90)).toVar(),st=max(pf,na.mul(.80)).mul(eben).toVar(),s=spiegelung(p,e.get('ns'),mix(float(.058),float(.003),smoothstep(.25,.75,pf)),V).toVar();
   em.assign(em.mul(float(1).sub(F.mul(st).mul(.8))).add(s.mul(F.mul(st).mul(1.35).min(.92))))});
  return em})();
 m.setupSpecular=()=>{const g=mix(1,.22,e.get('w'));specularColor.assign(vec3(.04).mul(g));specularColorBlended.assign(vec3(.04).mul(g));specularF90.assign(g)};   // Wiese glaenzt nicht wie eine glatte Flaeche
 return m;
}
// Fernes Land: dunkle Stadtflaeche mit Strassenlichtern, weit draussen Huegel
function fernMaterial(){
 const m=new T.MeshStandardNodeMaterial({roughness:.95,metalness:0});
 m.colorNode=Fn(()=>{const p=positionWorld,a=S.r.sample(p.xz.mul(1/310)),b=S.r.sample(p.xz.mul(1/74)),wald=smoothstep(9,16,p.y);return mix(mix(vec3(.045,.045,.052),vec3(.085,.082,.085),b.r),mix(vec3(.014,.024,.010),vec3(.040,.052,.018),a.b),wald)})();
 m.emissiveNode=Fn(()=>{const p=positionWorld,q=abs(mod(p.xz,vec2(46,38)).sub(vec2(23,19))),s=smoothstep(4.2,1.2,min(q.x,q.y)),l=S.r.sample(p.xz.mul(1/53)).g;return vec3(1,.52,.18).mul(s.mul(l).mul(U.lampen).mul(.16)).mul(smoothstep(9,4,p.y))})();
 return m;
}
