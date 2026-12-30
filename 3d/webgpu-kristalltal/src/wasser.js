// Bergsee mit offenem Wasser und Solesee in der Salzkaverne; dazu die Spiegelungen: im Bild (Strahl) und aus Wuerfelbildern der Berge und der Halle
import * as T from 'three/webgpu';
import {Fn,If,Loop,Break,vec2,vec3,vec4,float,texture,cubeTexture,uniform,mix,max,min,dot,smoothstep,clamp,exp,pow,normalize,reflect,length,abs,fract,sin,positionWorld,positionView,cameraPosition,cameraViewMatrix,cameraProjectionMatrix,cameraNear,cameraFar,screenUV,screenSize,screenCoordinate,interleavedGradientNoise,viewportTexture,viewportDepthTexture,struct,select,depthToViewZ} from 'three/tsl';
import {W,U,sonneAuf} from './welt.js';
import {himmelGrob} from './himmel.js';
import {G,LAMPE,bodenSchatten} from './gelaende.js';
import {S} from './schichten.js';
const Erg=struct({licht:'vec3',n:'vec3',r:'float'},'Wasser');
export const wasser={hell:uniform(1)};
export const Y_SEE=2.2,SOLESEE={x:-52,z:-96.6,a:10.4,b:6.2,y:11.72};                    // wie bau/plan.py
const tt=new T.DepthTexture(1,1);tt.type=T.FloatType;tt.name='Tiefe hinter dem Wasser';
export const SZ=viewportTexture(screenUV,null,new T.FramebufferTexture()),TZ=viewportDepthTexture(screenUV,null,tt);
export const tiefeZu=d=>depthToViewZ(d,cameraNear,cameraFar,W.kamera);
// Bildschirm-Spiegelung: Strahl im Bildraum verfolgen. Liefert rgb + Treffer.
// Verschwindet der Strahl hinter etwas, wird die Stelle genau gesucht: Liegt er dort weiter als etwa 1 m dahinter, ist er nur darunter durchgelaufen (Steg, Laternenmast) und laeuft weiter. Sonst gaebe es dort ein Punktmuster
export const spiegelung=(P,Rv,rausch,schritte=16,weit=1.42)=>{
 const erg=vec4(0).toVar(),t=float(.35).add(rausch.mul(.3)).toVar(),letzt=float(0).toVar(),da=float(0).toVar();
 const zuUv=q=>{const c=cameraProjectionMatrix.mul(vec4(q,1));return vec3(c.xy.div(c.w).mul(vec2(.5,-.5)).add(.5),c.w)};
 Loop(schritte,()=>{
  const Q=P.add(Rv.mul(t)).toVar(),s=zuUv(Q).toVar();
  If(s.z.lessThan(.05).or(s.x.lessThan(0)).or(s.x.greaterThan(1)).or(s.y.lessThan(0)).or(s.y.greaterThan(1)),()=>{Break()});
  const diff=tiefeZu(TZ.sample(s.xy).level(0).r).sub(Q.z).toVar(); // >0: Strahl ist hinter der Flaeche
  If(diff.greaterThan(0).and(diff.lessThan(t.sub(letzt).mul(1.6).add(.5))),()=>{
   const a=letzt.toVar(),b=t.toVar();
   Loop({start:0,end:5,type:'int',name:'fein'},()=>{const m=a.add(b).mul(.5).toVar(),q=P.add(Rv.mul(m)).toVar(),d=tiefeZu(TZ.sample(zuUv(q).xy).level(0).r).sub(q.z).toVar();If(d.greaterThan(0),()=>{b.assign(m);diff.assign(d)}).Else(()=>{a.assign(m)})});
   If(diff.lessThan(t.mul(.04).add(.9)),()=>{da.assign(b);Break()});
  });
  letzt.assign(t);t.assign(t.mul(weit).add(.12));
 });
 If(da.greaterThan(0),()=>{
  const s=zuUv(P.add(Rv.mul(da))).xy.toVar(),rand=smoothstep(0,.07,s.x).mul(smoothstep(1,.93,s.x)).mul(smoothstep(0,.05,s.y)).mul(smoothstep(1,.96,s.y));
  erg.assign(vec4(SZ.sample(s).level(0).rgb.min(vec3(24)),rand));
 });
 return erg;
};
// kachelbares Wellenbild: Neigung (rg) und Hoehe (b) aus vielen kleinen Sinuswellen
function kraeusel(n=256){
 const h=new Float32Array(n*n),gx=new Float32Array(n*n),gy=new Float32Array(n*n);let s=5;const r=()=>(s=Math.imul(s^s>>>15,2246822519)+0x9E3779B9|0,((s^s>>>13)>>>0)/4294967296),P=Math.PI*2/n,sinT=Float32Array.from({length:n*4},(_,i)=>Math.sin(i*P/4)),L=n*4-1;
 for(let k=0;k<54;k++){const f=2+Math.pow(r(),1.6)*20,w=r()*Math.PI*2,a=Math.round(Math.cos(w)*f),b=Math.round(Math.sin(w)*f*.72),l=Math.hypot(a,b)||1,am=1/Math.pow(l,1.15),ph=r()*n*4|0;for(let y=0;y<n;y++)for(let x=0,i=y*n;x<n;x++,i++){const p=(a*x+b*y)*4+ph&L;h[i]+=am*sinT[p];const c=am*sinT[p+n&L];gx[i]+=c*a;gy[i]+=c*b}}
 const d=new Uint8Array(n*n*4),q=v=>Math.max(0,Math.min(255,(v*.5+.5)*255));let m=0,mh=0;for(let i=0;i<n*n;i++){m+=gx[i]**2+gy[i]**2;mh+=h[i]**2}m=2.6*Math.sqrt(m/(2*n*n));mh=2.6*Math.sqrt(mh/(n*n));for(let i=0;i<n*n;i++){d[i*4]=q(gx[i]/m);d[i*4+1]=q(gy[i]/m);d[i*4+2]=q(h[i]/mh);d[i*4+3]=255}
 const t=new T.DataTexture(d,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return texture(t)}
// Wuerfelbilder der Umgebung: See = Berge, Himmel und Stadt von einem Punkt ueber dem Wasser, Halle = Salzkaverne. Damit sie auch neben dem Aufnahmeort stimmen, trifft der Strahl erst eine gedachte Kugel (Mitte C, Halbmesser r)
const kubus=n=>new T.CubeRenderTarget(n,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter});
const ORTE={see:{t:kubus(512),p:[0,5,190],c:[0,0,340],r:480,weit:4000},halle:{t:kubus(256),p:[-47,16,-92],c:[-46,11.7,-92],r:18,weit:60}};
export const spiegelbild=(o,P,R,stufe)=>{const {t,p,c,r}=ORTE[o],q=P.sub(vec3(...c)).toVar(),b=dot(q,R).toVar(),s=b.negate().add(b.mul(b).sub(dot(q,q)).add(r*r).max(0).sqrt());return cubeTexture(t.texture,P.add(R.mul(s)).sub(vec3(...p))).level(stufe).rgb};
// Neu aufnehmen, wenn sich das Licht geaendert hat (Tageszeit, Kapitel). weg = was nicht ins Bild gehoert
export function spiegelNeu(weg=[]){const an=[wasser.see,wasser.sole,...weg].filter(m=>m?.visible);for(const m of an)m.visible=false;for(const m of W.hallen||[])m.visible=true;for(const o of Object.values(ORTE)){const k=o.kamera||=new T.CubeCamera(.3,o.weit,o.t);k.position.set(...o.p);k.updateMatrixWorld();const h=W.kuppel&&W.kuppel.position.clone();W.kuppel?.position.set(...o.p);W.kuppel?.updateMatrixWorld();k.update(W.R,W.szene);if(h)W.kuppel.position.copy(h)}for(const m of an)m.visible=true}
function material(sole){
 const m=new T.MeshPhysicalNodeMaterial({metalness:0,ior:1.333,transparent:true,depthWrite:true});m.blending=T.NoBlending;m.color.setRGB(0,0,0);m.envMapIntensity=0;
 const KR=wasser.kr,grund=xz=>G.hoeheT.sample(xz.add(128.25).div(256.5)).level(0).r;
 const e=Fn(()=>{
  const P=positionWorld,xz=P.xz,D=P.sub(cameraPosition).toVar(),dist=length(D).toVar(),V=D.div(dist).toVar(),t=U.zeit,tief=P.y.sub(grund(xz)).max(0).toVar();
  // Der See liegt fast still, nur in einzelnen Flecken kraeuselt ihn der Wind; die Sole in der Kaverne ist spiegelglatt, bis ein Tropfen faellt
  const lauf=(k,x,z)=>KR.sample(xz.mul(k).add(vec2(x,z).mul(t))).xy.sub(.5),nn=vec2(0).toVar(),rauh=float(.03).toVar();
  if(sole)nn.assign(lauf(1/2.6,.010,.014).add(lauf(1/1.1,-.02,.013)).mul(.006));
  else{const f=S.r.sample(xz.mul(1/170).add(vec2(t.mul(.0011),t.mul(.0006)))),f2=S.r.sample(xz.mul(1/47).sub(vec2(t.mul(.003),0))),wind=smoothstep(.44,.66,f.r.mul(.62).add(f2.g.mul(.38))).toVar();nn.assign(lauf(1/9,.010,.016).mul(.55).add(lauf(1/3.1,-.024,.015)).add(lauf(1/1.3,.05,.03).mul(.6)).mul(mix(.020,.085,wind)).mul(smoothstep(0,.6,tief).mul(.8).add(.2)));rauh.assign(mix(.03,.16,wind).add(smoothstep(20,260,dist).mul(.10)))}
  const N=normalize(vec3(nn.x.negate(),1,nn.y.negate())).toVar(),Rf=reflect(V,N).toVar();Rf.y.assign(abs(Rf.y).add(.004));Rf.assign(normalize(Rf));const co=clamp(dot(N,V.negate()),.01,1),F=float(.02).add(float(.98).mul(pow(float(1).sub(co),5))).toVar();
  const him=spiegelbild(sole?'halle':'see',P,Rf,rauh.mul(sole?4:14).min(5)).toVar(),ign=interleavedGradientNoise(screenCoordinate.add(fract(t.mul(3.77)).mul(131))).toVar(),ss=vec4(0).toVar();
  If(dist.lessThan(90),()=>{ss.assign(spiegelung(positionView,normalize(cameraViewMatrix.mul(vec4(Rf,0)).xyz),ign))});him.assign(mix(him,ss.rgb,ss.a.mul(smoothstep(90,60,dist))));
  const schub=vec2(dot(N.xz,cameraViewMatrix.mul(vec4(1,0,0,0)).xz.normalize()),dot(N.xz,vec2(V.x,V.z).negate().normalize())).mul(clamp(tief,0,1)).mul(.6).div(dist.max(1.2)).mul(vec2(screenSize.y.div(screenSize.x),1));
  const z0=tiefeZu(TZ.sample(screenUV).level(0).r).toVar(),u1=clamp(screenUV.add(schub),.002,.998).toVar(),z1=tiefeZu(TZ.sample(u1).level(0).r).toVar(),ok=z1.lessThan(positionView.z.sub(.02)),uB=select(ok,u1,screenUV),zB=select(ok,z1,z0),weg=positionView.z.sub(zB).max(0).mul(dist.div(positionView.z.negate().max(.1))).min(14).toVar();
  const unten=SZ.sample(uB).level(0).rgb,licht=U.sonneFarbe.mul(sonneAuf(P)).mul(U.sonne.y.max(0).mul(.35).add(.03)).add(himmelGrob(vec3(0,1,0)).mul(2.2)).toVar(),la=bodenSchatten(P).g.toVar();
  const dl=exp((sole?vec3(.62,.13,.17):vec3(.72,.27,.25)).mul(weg).negate()).toVar(),streu=sole?vec3(.030,.150,.150).mul(U.grube):vec3(.010,.031,.040).mul(licht.add(LAMPE.mul(la.mul(la)).mul(U.lampen).mul(1.4)));
  return Erg(unten.mul(dl).add(streu.mul(float(1).sub(dl))).mul(float(1).sub(F)).add(him.mul(F)).mul(wasser.hell),N,rauh.max(.05))})().toVar();
 m.emissiveNode=e.get('licht');m.normalNode=normalize(cameraViewMatrix.mul(vec4(e.get('n'),0)).xyz);m.roughnessNode=e.get('r');m.colorNode=vec3(0);m.aoNode=float(0);return m;   // ao 0: sonst kaeme das Himmelslicht der Umgebung noch einmal dazu, auch in der Kaverne
}
export function wasserBau(szene){
 wasser.kr=kraeusel();
 const netz=(p,y,name,sole)=>{const g=new T.BufferGeometry(),n=p.length;g.setAttribute('position',new T.Float32BufferAttribute(p.flatMap(([x,z])=>[x,y,z]),3));g.setAttribute('normal',new T.Float32BufferAttribute(p.flatMap(()=>[0,1,0]),3));g.setIndex([...Array(n-2).keys()].flatMap(i=>[0,i+2,i+1]));const m=new T.Mesh(g,material(sole));m.name=name;m.renderOrder=20;m.receiveShadow=true;m.matrixAutoUpdate=false;szene.add(m);return m};
 wasser.see=netz([[-440,93],[470,93],[470,900],[-440,900]],Y_SEE,'See',0);
 const {x,z,a,b,y}=SOLESEE;wasser.sole=netz([...Array(40).keys()].map(i=>{const w=i/40*Math.PI*2;return[x+Math.cos(w)*(a+1.6),z+Math.sin(w)*(b+1.6)]}),y,'Solesee',1);
}
